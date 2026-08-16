"""
Local Model Runner (LlamaServerRunner)
Manages llama-server process lifecycle, dynamic VRAM swapping, health polling, and local completion calls.
"""

import os
import sys
import time
import signal
import subprocess
import json
import urllib.request
import urllib.error
import threading
from urllib.parse import urlparse
from typing import List, Dict, Any, Optional

MAX_MODEL_DOWNLOAD_BYTES = 8 * 1024 * 1024 * 1024
MAX_RESPONSE_BYTES = 8 * 1024 * 1024
MODEL_DIRECTORY = os.path.realpath(os.path.join(os.path.dirname(__file__), "..", "models"))

class LlamaServerRunner:
    # Class-level GPU Lock shared across all pipeline instances & threads for single local GPU VRAM safety
    _gpu_lock = threading.Lock()
    _active_queue_count = 0
    _queue_count_lock = threading.Lock()

    @classmethod
    def get_queue_status(cls) -> Dict[str, Any]:
        with cls._queue_count_lock:
            waiters = max(0, cls._active_queue_count - 1)
            is_busy = cls._gpu_lock.locked()
            return {
                "gpu_busy": is_busy,
                "active_local_requests": cls._active_queue_count,
                "queued_waiters": waiters
            }

    def __init__(self, host: str = "127.0.0.1", port: int = 8080, context_size: int = 8192):
        self.host = host
        self.port = port
        self.context_size = context_size
        self.process: Optional[subprocess.Popen] = None
        self.current_gguf_path: Optional[str] = None
        self.base_url = f"http://{host}:{port}"

    KNOWN_MODEL_URLS: Dict[str, str] = {
        "deepseek-r1-14b.gguf": "https://huggingface.co/unsloth/DeepSeek-R1-Distill-Qwen-14B-GGUF/resolve/main/DeepSeek-R1-Distill-Qwen-14B-Q4_K_M.gguf",
        "qwen2.5-coder-14b.gguf": "https://huggingface.co/Qwen/Qwen2.5-Coder-14B-Instruct-GGUF/resolve/main/qwen2.5-coder-14b-instruct-q4_k_m.gguf",
        "llama-3.1-8b-instruct.gguf": "https://huggingface.co/bartowski/Meta-Llama-3.1-8B-Instruct-GGUF/resolve/main/Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf",
    }

    @staticmethod
    def _validated_model_path(gguf_path: str) -> str:
        resolved_path = os.path.realpath(os.path.abspath(gguf_path))
        try:
            if os.path.commonpath([resolved_path, MODEL_DIRECTORY]) != MODEL_DIRECTORY:
                raise ValueError("Local model path must be inside the harness models directory")
        except (OSError, ValueError) as exc:
            raise ValueError("Unsafe local model path") from exc
        if not os.path.basename(resolved_path).lower().endswith('.gguf'):
            raise ValueError("Unsafe GGUF model filename")
        return resolved_path

    def download_model(self, gguf_path: str, download_url: Optional[str] = None) -> str:
        """
        Downloads a missing GGUF model file automatically with real-time progress output.
        Returns the resolved local path of the downloaded model.
        """
        gguf_path = self._validated_model_path(gguf_path)
        filename = os.path.basename(gguf_path)
        url = download_url or self.KNOWN_MODEL_URLS.get(filename.lower())

        if not url:
            for key, val in self.KNOWN_MODEL_URLS.items():
                if key in filename.lower() or filename.lower() in key:
                    url = val
                    break

        if not url:
            raise FileNotFoundError(
                f"[!] GGUF model file not found at path: '{gguf_path}'. "
                f"No automatic download URL known for '{filename}'. "
                f"Auto-downloadable models: {list(self.KNOWN_MODEL_URLS.keys())}. "
                "Please download the model manually or specify a custom download URL."
            )
        parsed_url = urlparse(url)
        if parsed_url.scheme != "https" or parsed_url.hostname != "huggingface.co" or parsed_url.username or parsed_url.password:
            raise ValueError("Model downloads are restricted to HTTPS Hugging Face URLs")
        if not filename.lower().endswith(".gguf") or os.path.basename(filename) != filename:
            raise ValueError("Unsafe GGUF model filename")

        target_dir = os.path.dirname(gguf_path)
        if target_dir:
            try:
                os.makedirs(target_dir, exist_ok=True)
            except PermissionError:
                # Fallback to workspace ./models directory if target_dir (e.g. /models) is not writable
                target_dir = os.path.abspath("./models")
                os.makedirs(target_dir, exist_ok=True)
                gguf_path = os.path.join(target_dir, filename)
                print(f"[!] Target directory not writable. Falling back to local workspace path: '{gguf_path}'")
        else:
            target_dir = os.path.abspath("./models")
            os.makedirs(target_dir, exist_ok=True)
            gguf_path = os.path.join(target_dir, filename)

        temp_path = gguf_path + ".download"
        print(f"\n[*] GGUF Model Auto-Downloader Triggered")
        print(f"    Model File : {filename}")
        print(f"    Target Path: {gguf_path}")
        print(f"    Source URL : {url}")
        print(f"[*] Downloading GGUF model from HuggingFace (this may take a few minutes depending on connection speed)...")

        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 (ModelFusion/1.0 Harness)"}
            )
            with urllib.request.urlopen(req, timeout=30) as response:
                total_size = int(response.headers.get("content-length", 0))
                if total_size and total_size > MAX_MODEL_DOWNLOAD_BYTES:
                    raise ValueError("Model exceeds configured download size limit")
                block_size = 1024 * 1024  # 1 MB chunks
                downloaded = 0
                start_time = time.time()

                with open(temp_path, "wb") as out_file:
                    while True:
                        chunk = response.read(block_size)
                        if not chunk:
                            break
                        downloaded += len(chunk)
                        if downloaded > MAX_MODEL_DOWNLOAD_BYTES:
                            raise ValueError("Model exceeds configured download size limit")
                        out_file.write(chunk)

                        elapsed = max(time.time() - start_time, 0.1)
                        speed_mb = (downloaded / (1024 * 1024)) / elapsed

                        if total_size > 0:
                            percent = (downloaded / total_size) * 100
                            mb_down = downloaded / (1024 * 1024)
                            mb_total = total_size / (1024 * 1024)
                            sys.stdout.write(
                                f"\r    Progress: [{percent:5.1f}%] {mb_down:6.1f} MB / {mb_total:6.1f} MB ({speed_mb:4.1f} MB/s)"
                            )
                        else:
                            mb_down = downloaded / (1024 * 1024)
                            sys.stdout.write(
                                f"\r    Downloaded: {mb_down:6.1f} MB ({speed_mb:4.1f} MB/s)"
                            )
                        sys.stdout.flush()

            print("\n[OK] Download complete! Finalizing file...")
            with open(temp_path, "rb") as model_file:
                if model_file.read(4) != b"GGUF":
                    raise ValueError("Downloaded file is not a GGUF model")
            os.replace(temp_path, gguf_path)
            print(f"[OK] Model successfully verified and saved to '{gguf_path}'.\n")
            return gguf_path

        except Exception as e:
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except Exception:
                    pass
            raise RuntimeError(f"[!] Auto-download failed for '{url}': {e}")

    def ensure_model_running(self, gguf_path: str, download_url: Optional[str] = None) -> str:
        """
        Ensures llama-server is running with the specified GGUF model.
        Performs Dynamic VRAM Swapping if a different model is currently loaded.
        Automatically downloads missing GGUF models from Hugging Face if needed.
        """
        gguf_path = self._validated_model_path(gguf_path)
        if not os.path.exists(gguf_path):
            gguf_path = self.download_model(gguf_path, download_url=download_url)

        if self.process is not None and self.current_gguf_path == gguf_path:
            # Check if process is still alive and healthy
            if self.process.poll() is None and self.health_check():
                return
            print("[*] Local llama-server process died or lost health. Restarting...")

        # Dynamic VRAM Swap: Stop old process if running
        if self.process is not None:
            print(f"[*] Dynamic VRAM Swap: Terminating old llama-server model ({os.path.basename(self.current_gguf_path or '')})...")
            self.stop_server()

        print(f"[*] Spawning llama-server for model: {os.path.basename(gguf_path)}...")
        cmd = [
            "llama-server",
            "-m", gguf_path,
            "-c", str(self.context_size),
            "-ngl", "99",
            "-fa", "auto",
            "--host", self.host,
            "--port", str(self.port)
        ]

        try:
            env = os.environ.copy()
            # Force ROCm / HIP to use discrete High-Performance GPU (AMD Radeon RX 9060 XT)
            env["HIP_VISIBLE_DEVICES"] = "0"
            env["ROCR_VISIBLE_DEVICES"] = "0"

            self.process = subprocess.Popen(
                cmd,
                env=env,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            self.current_gguf_path = gguf_path
            
            # Wait for server health
            if not self.wait_for_health(timeout=45):
                self.stop_server()
                raise RuntimeError(f"llama-server failed health check on {self.base_url}/health within timeout.")
            print(f"[OK] llama-server ready on {self.base_url} (VRAM loaded).")
        except FileNotFoundError:
            raise RuntimeError(
                "Executable 'llama-server' (or llama.cpp) was not found in PATH! "
                "Please install llama.cpp or ensure 'llama-server' is in PATH."
            )

    def health_check(self) -> bool:
        """Polls http://127.0.0.1:8080/health"""
        url = f"{self.base_url}/health"
        try:
            req = urllib.request.Request(url, method="GET")
            with urllib.request.urlopen(req, timeout=2) as resp:
                if resp.status == 200:
                    data = json.loads(resp.read().decode("utf-8"))
                    status = data.get("status", "")
                    return status in ["ok", "healthy", "loading", "ready"] or resp.status == 200
        except Exception:
            return False
        return False

    def wait_for_health(self, timeout: int = 45) -> bool:
        """Polls health check endpoint until ready or timeout."""
        start_time = time.time()
        print(f"  Waiting for {self.base_url}/health to return ready...", end="", flush=True)
        while time.time() - start_time < timeout:
            if self.health_check():
                print(" Ready!")
                return True
            print(".", end="", flush=True)
            time.sleep(1.0)
        print(" Timed out!")
        return False

    def stop_server(self) -> None:
        """Gracefully stops the server process with SIGTERM, then SIGKILL if needed."""
        if self.process is None:
            return

        try:
            if self.process.poll() is None:
                self.process.terminate() # SIGTERM
                try:
                    self.process.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    print("  [!] Process did not terminate in 8s. Sending SIGKILL...")
                    self.process.kill() # SIGKILL
                    self.process.wait(timeout=3)
        except Exception as e:
            print(f"  [!] Exception stopping process: {e}")
        finally:
            self.process = None
            self.current_gguf_path = None
            time.sleep(2.0) # VRAM cleanup pause

    def completion(
        self,
        gguf_path: str,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096,
        download_url: Optional[str] = None
    ) -> str:
        """
        Ensures model is loaded and issues OpenAI-compatible /v1/chat/completions request.
        Thread-safe: Uses class-level _gpu_lock to queue concurrent local llama.cpp requests.
        """
        filename = os.path.basename(gguf_path)
        with LlamaServerRunner._queue_count_lock:
            LlamaServerRunner._active_queue_count += 1
            current_waiters = LlamaServerRunner._active_queue_count - 1

        if current_waiters > 0:
            print(f"[*] [GPU Queue] Local llama.cpp request for '{filename}' placed in queue (Position #{current_waiters}). Waiting for GPU lock...")

        try:
            with LlamaServerRunner._gpu_lock:
                if current_waiters > 0:
                    print(f"[*] [GPU Lock Acquired] Processing local llama.cpp completion for '{filename}'...")
                
                gguf_path = self.ensure_model_running(gguf_path, download_url=download_url)
                
                url = f"{self.base_url}/v1/chat/completions"
                headers = {"Content-Type": "application/json"}

                full_messages = []
                if system_prompt:
                    full_messages.append({"role": "system", "content": system_prompt})
                full_messages.extend(messages)

                payload = {
                    "messages": full_messages,
                    "temperature": temperature,
                    "max_tokens": max_tokens
                }

                data_bytes = json.dumps(payload).encode("utf-8")
                req = urllib.request.Request(url, data=data_bytes, headers=headers, method="POST")

                with urllib.request.urlopen(req, timeout=180) as resp:
                    response_bytes = resp.read(MAX_RESPONSE_BYTES + 1)
                    if len(response_bytes) > MAX_RESPONSE_BYTES:
                        raise ValueError("Model response exceeds size limit")
                    resp_data = json.loads(response_bytes.decode("utf-8"))
                    return resp_data["choices"][0]["message"]["content"]
        finally:
            with LlamaServerRunner._queue_count_lock:
                LlamaServerRunner._active_queue_count -= 1
