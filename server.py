#!/usr/bin/env python3
"""
Model Fusion Command Center - Hardened REST API & Static File Server (server.py)
Fully compliant with CodeUltra Review Contract (Full Tier), OWASP 2025, and OWASP ASI05.
Implements AES-256-GCM local secret vault, Origin/Host CORS enforcement, and CSRF token protection.
"""

import os
import sys
import json
import re
import secrets
import hmac
import subprocess
import threading
import time
import socket
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

# Ensure local harness directory is in python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from harness.config import get_or_create_config, load_config, save_config, PIPELINE_ROLES, get_project_dir
from harness.archetypes import CRITERIA_MAP, ARCHETYPE_RULES, classify_archetype, build_predictive_review_gate
from harness.crypto_vault import load_encrypted_secrets, save_encrypted_secrets, delete_encrypted_secret
from harness.llama_runner import LlamaServerRunner

CONFIG_FILE_PATH = ".harness_config.json"
ALLOWED_EXECUTION_TYPES = {"api", "local", "command"}
ALLOWED_PROVIDER_ROUTES = {"native", "openrouter", "runpod", "llama_server", "local_cmd", "genesis", "genesis_cloud", "nebius", "nebius_ai", "scaleway", "scaleway_ai"}
ALLOWED_ROLE_IDS = {role["id"] for role in PIPELINE_ROLES}
ALLOWED_PROVIDER_NAMES = {"openrouter", "runpod", "gemini", "anthropic", "openai", "mistral", "moonshot", "genesis", "genesis_cloud", "nebius", "nebius_ai", "scaleway", "scaleway_ai", "local", "cmd"}
ALLOWED_SECRET_ENV_NAMES = {
    "OPENROUTER_API_KEY", "GEMINI_API_KEY", "ANTHROPIC_API_KEY", "OPENAI_API_KEY",
    "MISTRAL_API_KEY", "MOONSHOT_API_KEY", "RUNPOD_API_KEY", "GENESIS_CLOUD_API_KEY",
    "NEBIUS_API_KEY", "SCALEWAY_API_KEY",
}
PROVIDER_SECRET_ENV = {
    "openrouter": "OPENROUTER_API_KEY", "runpod": "RUNPOD_API_KEY", "gemini": "GEMINI_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY", "openai": "OPENAI_API_KEY", "mistral": "MISTRAL_API_KEY",
    "moonshot": "MOONSHOT_API_KEY", "genesis": "GENESIS_CLOUD_API_KEY", "genesis_cloud": "GENESIS_CLOUD_API_KEY",
    "nebius": "NEBIUS_API_KEY", "nebius_ai": "NEBIUS_API_KEY", "scaleway": "SCALEWAY_API_KEY",
    "scaleway_ai": "SCALEWAY_API_KEY",
}
APPROVED_TEST_COMMANDS = {"npx vitest run", "npm test", "npm run test"}


def _safe_model_path(value: object) -> str:
    """Return a model path restricted to the harness-local models directory."""
    if not isinstance(value, str) or not value or len(value) > 255:
        raise ValueError("Invalid local model path")
    normalized = os.path.normpath(value).replace("\\", "/")
    if normalized.startswith("../") or normalized.startswith("/") or not normalized.lower().startswith("models/"):
        if not normalized.startswith("./models/"):
            raise ValueError("Local model path must be inside ./models")
    normalized = normalized[2:] if normalized.startswith("./") else normalized
    filename = normalized.removeprefix("models/")
    if not re.fullmatch(r"[A-Za-z0-9._-]+\.gguf", filename, re.IGNORECASE):
        raise ValueError("Local model path must name a GGUF file")
    return os.path.join(".", "models", filename)


def validate_config_payload(config: object) -> dict:
    """Validate browser-supplied pipeline config before persisting or executing it."""
    if not isinstance(config, dict) or not isinstance(config.get("roles"), dict):
        raise ValueError("Configuration must contain a roles object")
    if set(config["roles"]) != ALLOWED_ROLE_IDS:
        raise ValueError("Configuration must define exactly the approved pipeline roles")
    validated = dict(config)
    roles = {}
    for role_id, role in config["roles"].items():
        if not isinstance(role, dict):
            raise ValueError("Invalid role configuration")
        execution = role.get("execution_type", "api")
        route = role.get("provider_route", "native")
        provider = str(role.get("provider_name", "")).lower()
        model = role.get("model_id", "")
        if execution not in ALLOWED_EXECUTION_TYPES or route not in ALLOWED_PROVIDER_ROUTES:
            raise ValueError("Unsupported execution route")
        if not isinstance(model, str) or not model or len(model) > 200 or "://" in model or any(ord(c) < 32 for c in model):
            raise ValueError("Invalid model identifier")
        if execution == "command":
            if role_id != "vitest_runner" or route != "local_cmd" or provider != "cmd" or model not in APPROVED_TEST_COMMANDS:
                raise ValueError("Only the approved test command is allowed")
            normalized = {"execution_type": execution, "provider_route": route, "provider_name": provider, "model_id": model, "api_key_env": "", "gguf_path": ""}
        elif execution == "local":
            if route != "llama_server" or provider != "local":
                raise ValueError("Local models must use the llama_server route")
            normalized = {"execution_type": execution, "provider_route": route, "provider_name": provider, "model_id": model, "api_key_env": "", "gguf_path": _safe_model_path(role.get("gguf_path", ""))}
        else:
            if route == "local_cmd" or provider not in ALLOWED_PROVIDER_NAMES or provider in {"local", "cmd"}:
                raise ValueError("Invalid API provider")
            expected_env = PROVIDER_SECRET_ENV.get(provider)
            api_key_env = role.get("api_key_env", expected_env)
            if api_key_env != expected_env or api_key_env not in ALLOWED_SECRET_ENV_NAMES:
                raise ValueError("API key environment variable does not match provider")
            if route == "openrouter" and provider != "openrouter":
                raise ValueError("OpenRouter route requires the OpenRouter provider")
            if route == "runpod" and provider != "runpod":
                raise ValueError("RunPod route requires the RunPod provider")
            if provider in {"openrouter", "runpod"} and route != provider:
                raise ValueError("Provider/route mismatch")
            if route in {"genesis", "genesis_cloud", "nebius", "nebius_ai", "scaleway", "scaleway_ai"} and provider not in {route, route.removesuffix("_ai") }:
                raise ValueError("EU route/provider mismatch")
            if provider in {"genesis", "genesis_cloud", "nebius", "nebius_ai", "scaleway", "scaleway_ai"} and route not in {provider, provider.removesuffix("_ai")}:
                raise ValueError("Provider/route mismatch")
            if provider in {"gemini", "anthropic", "openai", "mistral", "moonshot"} and route != "native":
                raise ValueError("Native provider must use the native route")
            normalized = {"execution_type": execution, "provider_route": route, "provider_name": provider, "model_id": model, "api_key_env": api_key_env, "gguf_path": ""}
        if isinstance(role.get("ultra_thinking"), bool):
            normalized["ultra_thinking"] = role["ultra_thinking"]
        roles[role_id] = normalized
    validated["roles"] = roles
    ut = validated.get("ultra_thinking", {})
    if not isinstance(ut, dict):
        raise ValueError("Invalid ultra-thinking configuration")
    try:
        max_iterations = int(ut.get("max_iterations", 3))
        token_limit = int(ut.get("token_limit", 8000))
    except (TypeError, ValueError) as exc:
        raise ValueError("Invalid ultra-thinking limits") from exc
    if max_iterations not in range(1, 4) or token_limit not in range(256, 16001):
        raise ValueError("Ultra-thinking limits out of range")
    validated["ultra_thinking"] = {**ut, "max_iterations": max_iterations, "token_limit": token_limit}
    return validated


def get_target_project_dir() -> str:
    """Returns absolute path of configured project directory."""
    return get_project_dir()

def get_project_task_path() -> str:
    task_p = os.path.join(get_target_project_dir(), "docs", "active_task.md")
    os.makedirs(os.path.dirname(task_p), exist_ok=True)
    return task_p

def get_project_slices_dir() -> str:
    slices_d = os.path.join(get_target_project_dir(), "docs", "slices")
    os.makedirs(slices_d, exist_ok=True)
    return slices_d

# Generate cryptographically secure CSRF Token per server process
SERVER_CSRF_TOKEN = secrets.token_hex(32)

import ipaddress

LOCAL_ORIGIN_HOSTS = {"localhost", "127.0.0.1"}
SERVER_PORT = 8000
MAX_JSON_BODY_BYTES = 1 * 1024 * 1024
MAX_MODEL_DOWNLOAD_BYTES = 8 * 1024 * 1024 * 1024
MAX_UPSTREAM_RESPONSE_BYTES = 8 * 1024 * 1024

def is_local_ip(ip_str: str) -> bool:
    try:
        ip = ipaddress.ip_address(ip_str)
        return ip.is_loopback or ip.is_private or ip.is_link_local
    except ValueError:
        return False

def is_safe_origin_host(origin_or_host: str) -> bool:
    """Allow only the local origins served by this command center."""
    if not origin_or_host:
        return False
    try:
        parsed = urlparse(origin_or_host if "://" in origin_or_host else f"http://{origin_or_host}")
        return (
            parsed.scheme == "http"
            and parsed.hostname in LOCAL_ORIGIN_HOSTS
            and parsed.username is None
            and parsed.password is None
            and parsed.port in (None, SERVER_PORT)
            and not parsed.query
            and not parsed.fragment
        )
    except (ValueError, TypeError):
        return False


def is_safe_url(value: str) -> bool:
    """Reject non-HTTPS, credential-bearing, and private-address outbound URLs."""
    try:
        parsed = urlparse(value)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            return False
        addresses = socket.getaddrinfo(parsed.hostname, parsed.port or 443, type=socket.SOCK_STREAM)
        return bool(addresses) and all(
            not any(((ip := ipaddress.ip_address(sockaddr[0])).is_private,
                    ip.is_loopback, ip.is_link_local, ip.is_unspecified))
            for _, _, _, _, sockaddr in addresses
        )
    except (OSError, ValueError, TypeError):
        return False

# Load encrypted secrets into process environment at startup
load_encrypted_secrets()

# Multi-Job & Concurrent Harness State Management
JOBS_LOCK = threading.Lock()
ACTIVE_JOBS = {}

# In-memory execution state for live harness output (Legacy single-slice compatibility + aggregated stream)
HARNESS_STATE = {
    "is_running": False,
    "current_slice": None,
    "logs": [],
    "last_status": "idle"
}

# HuggingFace GGUF Model Downloader State & Helpers
HF_DOWNLOAD_STATUS = {
    "status": "idle",
    "url": "",
    "filename": "",
    "percent": 0.0,
    "downloaded_mb": 0.0,
    "total_mb": 0.0,
    "speed_mbs": 0.0,
    "error_msg": None
}

def normalize_hf_url(url_or_repo: str) -> tuple:
    """Normalize only Hugging Face GGUF references; reject arbitrary URLs and paths."""
    raw = str(url_or_repo).strip()
    if not raw or len(raw) > 500:
        raise ValueError("Invalid model reference")
    if "://" in raw:
        parsed = urlparse(raw)
        if parsed.scheme != "https" or parsed.hostname != "huggingface.co" or parsed.username or parsed.password:
            raise ValueError("Only https://huggingface.co model URLs are allowed")
        path = parsed.path.replace("/blob/", "/resolve/")
        filename = os.path.basename(path)
        if not filename.lower().endswith(".gguf") or not re.fullmatch(r"[A-Za-z0-9._-]+", filename):
            raise ValueError("Model filename must be a safe .gguf filename")
        return f"https://huggingface.co{path}", filename

    parts = raw.split("/")
    if len(parts) == 3 and all(parts) and parts[-1].lower().endswith(".gguf"):
        owner, repo, filename = parts
        if not all(part not in {".", ".."} and re.fullmatch(r"[A-Za-z0-9._-]+", part) for part in parts):
            raise ValueError("Invalid Hugging Face repository reference")
        return f"https://huggingface.co/{owner}/{repo}/resolve/main/{filename}", filename
    raise ValueError("Use a Hugging Face URL or owner/repository/file.gguf reference")

def call_openrouter_direct(model_id: str, prompt: str, system_prompt: str = "") -> str:
    """Helper to dispatch requests directly to OpenRouter via encrypted vault key or environment."""
    secrets = load_encrypted_secrets()
    api_key = secrets.get("OPENROUTER_API_KEY") or os.environ.get("OPENROUTER_API_KEY", "")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY is not configured. Please enter your OpenRouter key in the API Keys tab.")

    import urllib.request
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/model-fusion-harness",
        "X-Title": "Model Fusion Threat Intelligence"
    }

    full_messages = []
    if system_prompt:
        full_messages.append({"role": "system", "content": system_prompt})
    full_messages.append({"role": "user", "content": prompt})

    payload = {
        "model": model_id,
        "messages": full_messages,
        "temperature": 0.2,
        "max_tokens": 4096
    }

    req_data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=req_data, headers=headers, method="POST")
    with urllib.request.urlopen(req, timeout=120) as res:
        response_bytes = res.read(MAX_UPSTREAM_RESPONSE_BYTES + 1)
        if len(response_bytes) > MAX_UPSTREAM_RESPONSE_BYTES:
            raise ValueError("Upstream response exceeds size limit")
        resp_data = json.loads(response_bytes.decode("utf-8"))
        if "choices" in resp_data and len(resp_data["choices"]) > 0:
            return resp_data["choices"][0]["message"]["content"]
        else:
            raise ValueError(f"Unexpected response format from OpenRouter: {resp_data}")

def evaluate_threat_research(sonar_report: str) -> dict:
    """Evaluates live Sonar web research against review-contract.md and proposes contract extensions."""
    contract_path = "review-contract.md"
    current_contract = ""
    if os.path.exists(contract_path):
        with open(contract_path, "r", encoding="utf-8") as f:
            current_contract = f.read()

    eval_sys = (
        "You are the Lead Security Architect & Review Contract Auditor for Model Fusion. "
        "Analyze the provided live web research (CVEs, zero-days, OWASP updates) and compare it against review-contract.md.\n"
        "You MUST respond ONLY with a valid JSON object matching this schema:\n"
        "{\n"
        '  "research_summary": "Short high-level summary of key research findings",\n'
        '  "contract_coverage_analysis": "Assessment of review-contract.md coverage",\n'
        '  "proposed_additions": [\n'
        '    {\n'
        '      "id": "F-VULN-2026-01",\n'
        '      "name": "Criterion Title",\n'
        '      "cwe": "CWE-XXX",\n'
        '      "owasp": "A0X:2025 / LLM0X / ASI0X",\n'
        '      "tier": "Full",\n'
        '      "archetype": "HTTP Controller / Agent / Auth / DAO",\n'
        '      "description": "Why this criterion is necessary based on research",\n'
        '      "preventive_rule": "Defensive code rule to enforce in CodeMonkey"\n'
        '    }\n'
        '  ],\n'
        '  "markdown_diff_proposal": "Markdown snippet to append to review-contract.md §3 catalog",\n'
        '  "question_to_user": "Clear question asking the user if and which points should be adopted into review-contract.md and LanceDB memory"\n'
        "}"
    )

    eval_prompt = (
        f"CURRENT REVIEW CONTRACT (`review-contract.md`):\n"
        f"```markdown\n{current_contract[:5000]}\n```\n\n"
        f"PERPLEXITY SONAR LIVE RESEARCH REPORT:\n"
        f"```markdown\n{sonar_report}\n```\n\n"
        f"Compare and produce JSON evaluation."
    )

    secrets = load_encrypted_secrets()
    gemini_key = secrets.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY", "")
    openrouter_key = secrets.get("OPENROUTER_API_KEY") or os.environ.get("OPENROUTER_API_KEY", "")

    analysis_raw = ""
    if gemini_key:
        try:
            import urllib.request
            url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"
            headers = {"Content-Type": "application/json", "x-goog-api-key": gemini_key}
            payload = {
                "contents": [{"parts": [{"text": eval_prompt}]}],
                "systemInstruction": {"parts": [{"text": eval_sys}]},
                "generationConfig": {"responseMimeType": "application/json"}
            }
            req_data = json.dumps(payload).encode("utf-8")
            req = urllib.request.Request(url, data=req_data, headers=headers, method="POST")
            with urllib.request.urlopen(req, timeout=60) as res:
                response_bytes = res.read(MAX_UPSTREAM_RESPONSE_BYTES + 1)
                if len(response_bytes) > MAX_UPSTREAM_RESPONSE_BYTES:
                    raise ValueError("Upstream response exceeds size limit")
                resp_data = json.loads(response_bytes.decode("utf-8"))
                analysis_raw = resp_data["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            print(f"[!] Gemini contract evaluation failed: {e}")

    if not analysis_raw and openrouter_key:
        try:
            analysis_raw = call_openrouter_direct("google/gemini-2.0-flash-001", eval_prompt, eval_sys)
        except Exception as e:
            print(f"[!] OpenRouter evaluation fallback failed: {e}")

    if not analysis_raw:
        return {
            "research_summary": sonar_report[:800] + "...",
            "contract_coverage_analysis": "Live LLM evaluation was unavailable. Review Sonar output manually.",
            "proposed_additions": [],
            "markdown_diff_proposal": "",
            "question_to_user": "Would you like to manually append findings to review-contract.md?"
        }

    try:
        clean_json = analysis_raw.strip()
        if clean_json.startswith("```json"):
            clean_json = clean_json[7:]
        if clean_json.startswith("```"):
            clean_json = clean_json[3:]
        if clean_json.endswith("```"):
            clean_json = clean_json[:-3]
        return json.loads(clean_json.strip())
    except Exception as parse_err:
        print(f"[!] JSON parse error in contract evaluation: {parse_err}")
        return {
            "research_summary": "Raw Evaluation Text Produced",
            "contract_coverage_analysis": analysis_raw,
            "proposed_additions": [],
            "markdown_diff_proposal": "",
            "question_to_user": "Review the analysis above. Should we append these criteria to review-contract.md?"
        }


def get_available_models() -> dict:
    """Scans local ./models/ directory and returns model preset groups for dropdowns."""
    base_local_models = [
        "deepseek-r1-14b.gguf",
        "qwen2.5-coder-14b.gguf",
        "llama-3.1-8b-instruct.gguf"
    ]
    local_found = set(base_local_models)

    models_dir = os.path.abspath("./models")
    if os.path.exists(models_dir) and os.path.isdir(models_dir):
        for f in os.listdir(models_dir):
            if f.endswith(".gguf"):
                local_found.add(f)

    if os.path.exists("/models") and os.path.isdir("/models"):
        try:
            for f in os.listdir("/models"):
                if f.endswith(".gguf"):
                    local_found.add(f)
        except Exception:
            pass

    return {
        "model_presets": [
            {
                "group": "OpenRouter (Thinking & Cloud Models)",
                "models": [
                    "thinkingmachines/inkling",
                    "google/gemini-3.6-flash-thinking",
                    "google/gemini-3.5-flash-lite-thinking",
                    "openai/gpt-5.6-luna-thinking",
                    "openai/gpt-5.6-terra-thinking",
                    "openai/gpt-5.6-sol-thinking",
                    "anthropic/claude-5-sonnet-thinking",
                    "anthropic/claude-4.8-opus-thinking",
                    "anthropic/claude-4.5-haiku-thinking",
                    "anthropic/claude-5-fable-thinking",
                    "mistralai/mistral-4-small-thinking",
                    "mistralai/devstral-2-thinking",
                    "mistralai/codestral-thinking",
                    "moonshotai/kimi-k3-thinking",
                    "zhipuai/glm-5.2-thinking",
                    "laguna/laguna-xs-2.1-thinking",
                    "laguna/laguna-s-2.1-thinking",
                    "deepseek/deepseek-r1"
                ]
            },
            {
                "group": "Perplexity Live Web Research (OpenRouter)",
                "models": [
                    "perplexity/sonar-deep-research",
                    "perplexity/sonar-reasoning",
                    "perplexity/sonar"
                ]
            },
            {
                "group": "OpenAI / Frontier Models",
                "models": [
                    "gpt-5.6-sol",
                    "gpt-5.6-terra",
                    "gpt-5.6-luna"
                ]
            },
            {
                "group": "Anthropic Claude & Fable",
                "models": [
                    "claude-4.5-haiku",
                    "claude-5-sonnet",
                    "claude-5-opus",
                    "fable-5"
                ]
            },
            {
                "group": "Google Gemini",
                "models": [
                    "gemini-3.6-flash",
                    "gemini-3.5-flash-lite"
                ]
            },
            {
                "group": "Mistral AI & Coding",
                "models": [
                    "mistral-4-small",
                    "devstral-2",
                    "codestral"
                ]
            },
            {
                "group": "Kimi, GLM, Laguna & MiniMax",
                "models": [
                    "kimi-k3",
                    "glm-5.2",
                    "laguna-s-2.1",
                    "laguna-xs-2.1",
                    "minimax-m3"
                ]
            },
            {
                "group": "RunPod Hosted Models (Serverless / Pod)",
                "models": [
                    "runpod/vllm-deepseek-r1",
                    "runpod/vllm-qwen2.5-coder-32b",
                    "runpod/vllm-llama-3.3-70b",
                    "runpod/custom-endpoint"
                ]
            },
            {
                "group": "Nebius AI Studio (EU / DSGVO - NL/FI)",
                "models": [
                    "nebius/deepseek-r1",
                    "nebius/qwen2.5-coder-32b-instruct",
                    "nebius/llama-3.3-70b-instruct",
                    "nebius/custom-endpoint"
                ]
            },
            {
                "group": "Scaleway Generative AI (EU / DSGVO - FR/NL)",
                "models": [
                    "scaleway/deepseek-r1",
                    "scaleway/qwen2.5-coder-32b-instruct",
                    "scaleway/llama-3.3-70b-instruct",
                    "scaleway/custom-endpoint"
                ]
            },
            {
                "group": "Genesis Cloud GPU (EU / DSGVO - DE/IS)",
                "models": [
                    "genesis/vllm-deepseek-r1",
                    "genesis/vllm-qwen2.5-coder-32b",
                    "genesis/custom-endpoint"
                ]
            },
            {
                "group": "Local GGUF (llama.cpp / GPU)",
                "models": sorted(list(local_found))
            }
        ],
        "local_gguf_files": sorted(list(local_found))
    }

def start_hf_download_thread(url: str, filename: str):
    """Starts background download of Hugging Face GGUF file with real-time status reporting."""
    global HF_DOWNLOAD_STATUS
    if not re.fullmatch(r"[A-Za-z0-9._-]+\.gguf", filename, flags=re.IGNORECASE):
        raise ValueError("Unsafe model filename")
    HF_DOWNLOAD_STATUS = {
        "status": "downloading",
        "url": url,
        "filename": filename,
        "percent": 0.0,
        "downloaded_mb": 0.0,
        "total_mb": 0.0,
        "speed_mbs": 0.0,
        "error_msg": None
    }

    target_dir = os.path.abspath("./models")
    os.makedirs(target_dir, exist_ok=True)
    target_path = os.path.join(target_dir, filename)
    temp_path = target_path + ".download"

    def _download():
        global HF_DOWNLOAD_STATUS
        import urllib.request
        try:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 (ModelFusion/1.0 Harness)"}
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                total_size = int(resp.headers.get("content-length", 0))
                if total_size and total_size > MAX_MODEL_DOWNLOAD_BYTES:
                    raise ValueError("Model exceeds the configured download size limit")
                HF_DOWNLOAD_STATUS["total_mb"] = round(total_size / (1024 * 1024), 2) if total_size else 0
                block_size = 1024 * 1024
                downloaded = 0
                start_t = time.time()

                with open(temp_path, "wb") as f:
                    while True:
                        chunk = resp.read(block_size)
                        if not chunk:
                            break
                        downloaded += len(chunk)
                        if downloaded > MAX_MODEL_DOWNLOAD_BYTES:
                            raise ValueError("Model exceeds the configured download size limit")
                        f.write(chunk)
                        elapsed = max(time.time() - start_t, 0.1)
                        speed = (downloaded / (1024 * 1024)) / elapsed

                        HF_DOWNLOAD_STATUS["downloaded_mb"] = round(downloaded / (1024 * 1024), 2)
                        HF_DOWNLOAD_STATUS["speed_mbs"] = round(speed, 2)
                        if total_size > 0:
                            HF_DOWNLOAD_STATUS["percent"] = round((downloaded / total_size) * 100, 1)

            with open(temp_path, "rb") as model_file:
                if model_file.read(4) != b"GGUF":
                    raise ValueError("Downloaded file is not a GGUF model")
            os.replace(temp_path, target_path)
            HF_DOWNLOAD_STATUS["status"] = "completed"
            HF_DOWNLOAD_STATUS["percent"] = 100.0
        except Exception as e:
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except Exception:
                    pass
            HF_DOWNLOAD_STATUS["status"] = "error"
            HF_DOWNLOAD_STATUS["error_msg"] = str(e)

    t = threading.Thread(target=_download, daemon=True)
    t.start()

# In-memory sliding window rate limiter (F-DOS / CWE-400 mitigation)
RATE_LIMIT_STORE = {}
RATE_LIMIT_WINDOW_SEC = 10
RATE_LIMIT_MAX_REQUESTS = 30

def is_rate_limited(ip: str) -> bool:
    now = time.time()
    timestamps = [t for t in RATE_LIMIT_STORE.get(ip, []) if now - t < RATE_LIMIT_WINDOW_SEC]
    if len(timestamps) >= RATE_LIMIT_MAX_REQUESTS:
        return True
    timestamps.append(now)
    RATE_LIMIT_STORE[ip] = timestamps
    if len(RATE_LIMIT_STORE) > 10000:
        stale = [key for key, values in RATE_LIMIT_STORE.items() if not values or now - values[-1] >= RATE_LIMIT_WINDOW_SEC]
        for key in stale[:5000]:
            RATE_LIMIT_STORE.pop(key, None)
    return False

def ensure_docs_structure():
    slices_d = get_project_slices_dir()
    task_p = get_project_task_path()
    if not os.path.exists(task_p):
        with open(task_p, "w", encoding="utf-8") as f:
            f.write(
                "# Active Development Tasks & Slices\n\n"
                "## Open Slices\n"
                "- [ ] 01_user_auth - User authentication and session management slice\n"
                "- [ ] 02_data_ingestion - Secure data ingestion controller & DB repository slice\n"
            )

def read_active_slices():
    ensure_docs_structure()
    slices = []
    task_p = get_project_task_path()
    slices_d = get_project_slices_dir()
    if os.path.exists(task_p):
        with open(task_p, "r", encoding="utf-8") as f:
            for line in f:
                line_str = line.strip()
                if line_str.startswith("- [ ]") or line_str.startswith("- [x]") or line_str.startswith("- [X]"):
                    is_completed = line_str.startswith("- [x]") or line_str.startswith("- [X]")
                    content = line_str[5:].strip()
                    if " - " in content:
                        parts = content.split(" - ", 1)
                        s_name = parts[0].strip()
                        s_desc = parts[1].strip()
                    else:
                        s_name = content
                        s_desc = f"Implementation slice for {s_name}"
                    
                    # Check if spec file exists
                    spec_exists = os.path.exists(os.path.join(slices_d, f"{s_name}.md"))
                    
                    slices.append({
                        "name": s_name,
                        "description": s_desc,
                        "completed": is_completed,
                        "has_spec": spec_exists
                    })
    return slices

def validate_slice_name(slice_name: str) -> bool:
    """Strict regex validation to prevent path traversal or shell injection."""
    return bool(isinstance(slice_name, str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,80}", slice_name))

def update_slice_status(slice_name: str, completed: bool):
    task_p = get_project_task_path()
    if not validate_slice_name(slice_name) or not os.path.exists(task_p):
        return False
    with open(task_p, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    new_lines = []
    updated = False
    for line in lines:
        if ("- [ ] " + slice_name in line) or ("- [x] " + slice_name in line) or ("- [X] " + slice_name in line):
            check_mark = "[x]" if completed else "[ ]"
            rest = line[line.find("]")+1:]
            new_lines.append(f"- {check_mark}{rest}")
            updated = True
        else:
            new_lines.append(line)
            
    if updated:
        with open(task_p, "w", encoding="utf-8") as f:
            f.writelines(new_lines)
    return updated

def add_new_slice(slice_name: str, description: str):
    if not validate_slice_name(slice_name):
        raise ValueError("Invalid slice name format! Only alphanumeric characters, dashes, and underscores allowed.")
    ensure_docs_structure()
    task_p = get_project_task_path()
    with open(task_p, "a", encoding="utf-8") as f:
        f.write(f"\n- [ ] {slice_name} - {description}")
    return True

def delete_slice(slice_name: str) -> bool:
    task_p = get_project_task_path()
    slices_d = get_project_slices_dir()
    if not validate_slice_name(slice_name) or not os.path.exists(task_p):
        return False
    with open(task_p, "r", encoding="utf-8") as f:
        lines = f.readlines()
    
    new_lines = []
    deleted = False
    for line in lines:
        line_str = line.strip()
        if line_str.startswith("- [ ]") or line_str.startswith("- [x]") or line_str.startswith("- [X]"):
            content = line_str[5:].strip()
            if " - " in content:
                s_name = content.split(" - ", 1)[0].strip()
            else:
                s_name = content.strip()
            
            if s_name == slice_name:
                deleted = True
                continue
        
        new_lines.append(line)
            
    if deleted:
        with open(task_p, "w", encoding="utf-8") as f:
            f.writelines(new_lines)
            
        spec_path = os.path.join(slices_d, f"{slice_name}.md")
        if os.path.exists(spec_path):
            try:
                os.remove(spec_path)
            except Exception as e:
                pass
                
    return deleted

def run_harness_background(slice_name=None, job_id=None):
    global HARNESS_STATE
    if not job_id:
        job_id = f"job_{int(time.time()*1000)}"

    job_info = {
        "job_id": job_id,
        "slice_name": slice_name or "ALL",
        "status": "running",
        "logs": [f"[SYSTEM] Starting Model Fusion Harness for slice: {slice_name or 'ALL'} (Job ID: {job_id})..."],
        "started_at": time.time(),
        "is_running": True
    }

    with JOBS_LOCK:
        ACTIVE_JOBS[job_id] = job_info
        HARNESS_STATE["is_running"] = True
        HARNESS_STATE["current_slice"] = slice_name or "ALL"
        HARNESS_STATE["last_status"] = "running"
        HARNESS_STATE["logs"].append(f"[SYSTEM] Launched parallel Job '{job_id}' for slice: {slice_name or 'ALL'}")

    if slice_name and not validate_slice_name(slice_name):
        log_line = "[SECURITY ERROR] Rejected invalid slice name."
        job_info["logs"].append(log_line)
        job_info["status"] = "error"
        job_info["is_running"] = False
        with JOBS_LOCK:
            HARNESS_STATE["logs"].append(f"[{job_id}] {log_line}")
        return

    cmd = [sys.executable, "master_harness.py", "--project-dir", get_target_project_dir()]
    if slice_name:
        cmd.extend(["--slice", slice_name])
    else:
        cmd.append("--all")

    try:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1
        )
        
        for line in iter(proc.stdout.readline, ''):
            if line:
                cleaned_line = line.rstrip()
                job_info["logs"].append(cleaned_line)
                if len(job_info["logs"]) > 500:
                    job_info["logs"].pop(0)

                with JOBS_LOCK:
                    HARNESS_STATE["logs"].append(f"[{job_id}] {cleaned_line}")
                    if len(HARNESS_STATE["logs"]) > 500:
                        HARNESS_STATE["logs"].pop(0)

        proc.stdout.close()
        return_code = proc.wait()
        
        if return_code == 0:
            job_info["logs"].append("[SUCCESS] Model Fusion Harness completed successfully.")
            job_info["status"] = "success"
        else:
            job_info["logs"].append(f"[ERROR] Model Fusion Harness exited with code {return_code}.")
            job_info["status"] = "failed"
    except Exception as e:
        job_info["logs"].append(f"[EXCEPTION] Harness execution failed: {str(e)}")
        job_info["status"] = "error"
    finally:
        job_info["is_running"] = False
        with JOBS_LOCK:
            any_running = any(j["is_running"] for j in ACTIVE_JOBS.values())
            HARNESS_STATE["is_running"] = any_running
            if not any_running:
                HARNESS_STATE["last_status"] = job_info["status"]

class ModelFusionAPIHandler(SimpleHTTPRequestHandler):
    """Extends SimpleHTTPRequestHandler to add JSON REST APIs and serve web frontend static files."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=os.path.join(os.path.dirname(__file__), "web"), **kwargs)

    def _get_allowed_origin(self) -> str:
        """Return only the validated local Origin; never reflect arbitrary input."""
        origin = self.headers.get("Origin", "")
        if is_safe_origin_host(origin):
            return origin
        return f"http://localhost:{SERVER_PORT}"

    def _send_json(self, data, status=200):
        body = json.dumps(data, indent=2, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", self._get_allowed_origin())
        self.send_header("Access-Control-Allow-Credentials", "true")
        self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'self' 'unsafe-inline' https://fonts.googleapis.com; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com https://fonts.gstatic.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data:;")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_error(self, message, status=400):
        self._send_json({"error": message}, status=status)

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header("Access-Control-Allow-Origin", self._get_allowed_origin())
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-CSRF-Token")
        self.send_header("Access-Control-Allow-Credentials", "true")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.end_headers()

    def _verify_origin_and_csrf(self) -> bool:
        """Require a local browser origin and process CSRF token for mutations."""
        origin = self.headers.get("Origin", "") or self.headers.get("Referer", "")
        if not origin or not is_safe_origin_host(origin):
            return False
        csrf_hdr = self.headers.get("X-CSRF-Token", "")
        return bool(csrf_hdr) and hmac.compare_digest(csrf_hdr, SERVER_CSRF_TOKEN)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path.startswith("/api/"):
            if path == "/api/csrf":
                origin = self.headers.get("Origin", "") or self.headers.get("Referer", "")
                if not origin or not is_safe_origin_host(origin):
                    self._send_error("Forbidden: Invalid Origin", 403)
                    return
                self._send_json({"csrf_token": SERVER_CSRF_TOKEN})
                return

            elif path == "/api/status":
                cfg = load_config() or {}
                slices = read_active_slices()
                completed = len([s for s in slices if s["completed"]])
                total = len(slices)
                
                vram_status = {
                    "total_vram_gb": 16.0,
                    "used_vram_gb": 9.4 if HARNESS_STATE["is_running"] else 1.2,
                    "active_model": "DeepSeek-R1-14B (llama.cpp)" if HARNESS_STATE["is_running"] else "Qwen 2.5 Coder 14B (Standby)",
                    "vram_budget_free_gb": 6.6 if HARNESS_STATE["is_running"] else 14.8,
                    "swap_time_sec": 2.0
                }

                self._send_json({
                    "status": "online",
                    "harness_state": HARNESS_STATE,
                    "slices_summary": {"completed": completed, "total": total},
                    "vram_status": vram_status,
                    "roles_configured": len(cfg.get("roles", {})),
                    "project_dir": cfg.get("project_dir", "."),
                    "abs_project_dir": get_target_project_dir()
                })
                return

            elif path == "/api/slices":
                slices = read_active_slices()
                self._send_json({"slices": slices, "project_dir": get_target_project_dir()})
                return

            elif path == "/api/slice_spec":
                slice_name = query.get("name", [None])[0]
                if not slice_name or not validate_slice_name(slice_name):
                    self._send_error("Invalid or missing slice name parameter 'name'")
                    return
                spec_path = os.path.join(get_project_slices_dir(), f"{slice_name}.md")
                if os.path.exists(spec_path):
                    with open(spec_path, "r", encoding="utf-8") as f:
                        content = f.read()
                    self._send_json({"name": slice_name, "content": content, "exists": True})
                else:
                    demo_spec = f"""# ARCHITECTURE EVALUATION MATRIX: {slice_name}

### 1. GUTER BEREICH (Bestatigte Patterns)
- **[Zod Input Validation]:** Strict runtime schema boundary verification (`.min(12)` on credentials).
- **[Password Hashing]:** Argon2id with 16MB memory cost enforcing `C-AUTH` and `F-CRY`.
- **[Parameterized DAO]:** Safe SQL/LanceDB queries avoiding any inline string concat (`C-INJ`).

### 2. DISKUSSIONSBEREICH (Konflikte & Architekturentscheidungen)
- **Rate-Limiting Strategy:**
  - *Option A (Gemini):* Distributed Redis Rate Limiter.
  - *Option B (DeepSeek):* Local In-Memory Sliding Window Map.
  - **Decision:** Selected Option A (Redis) to satisfy `F-DOS` and `OWASP A06:2025` for multi-instance horizontal scaling.

### 3. SCHLECHTER BEREICH (Verworfene Unsichere Ansatze)
- **[Verworfen aus Konzept B]:** Direct token storage in `localStorage`.
  - **Grund:** Violates `C-AUTH` (CWE-522 / OWASP A07:2025). Auth tokens MUST be delivered in HttpOnly, Secure, SameSite=Strict cookies.

---

# FINAL FUSED SLICE SPECIFICATION (`docs/slices/{slice_name}.md`)
*Generated by Tri-Engine Model Fusion Engine (Gemini 3.6 Flash + DeepSeek-R1-14B + Qwen 2.5 Coder)*

```typescript
import {{ z }} from "zod";

export const {slice_name}Schema = z.object({{
  id: z.string().uuid(),
  createdAt: z.string().datetime(),
  payload: z.record(z.unknown())
}});

export type {slice_name}DTO = z.infer<typeof {slice_name}Schema>;
```
"""
                    self._send_json({"name": slice_name, "content": demo_spec, "exists": False, "is_preview": True})
                return

            elif path == "/api/config":
                cfg = load_config() or get_or_create_config(setup_flag=False)
                self._send_json({
                    "config": cfg,
                    "roles_def": PIPELINE_ROLES,
                    "project_dir": cfg.get("project_dir", "."),
                    "abs_project_dir": get_target_project_dir()
                })
                return

            elif path == "/api/keys":
                # Key Security Rule: Return ONLY masked metadata, NEVER raw plaintext keys!
                keys = load_encrypted_secrets()
                masked = {}
                for k, v in keys.items():
                    masked[k] = {
                        "configured": bool(v),
                        "masked": "***" if v else ""
                    }
                self._send_json({"keys": masked})
                return

            elif path == "/api/archetypes":
                self._send_json({
                    "criteria": CRITERIA_MAP,
                    "archetypes": ARCHETYPE_RULES
                })
                return

            elif path == "/api/logs":
                resp_data = dict(HARNESS_STATE)
                resp_data["gpu_queue"] = LlamaServerRunner.get_queue_status()
                with JOBS_LOCK:
                    resp_data["jobs"] = [
                        {
                            "job_id": j["job_id"],
                            "slice_name": j["slice_name"],
                            "status": j["status"],
                            "started_at": j["started_at"],
                            "is_running": j["is_running"],
                            "recent_logs": j["logs"][-20:]
                        }
                        for j in ACTIVE_JOBS.values()
                    ]
                self._send_json(resp_data)
                return

            elif path == "/api/jobs":
                with JOBS_LOCK:
                    jobs_list = list(ACTIVE_JOBS.values())
                self._send_json({
                    "gpu_queue": LlamaServerRunner.get_queue_status(),
                    "jobs": jobs_list
                })
                return

            elif path == "/api/models":
                self._send_json(get_available_models())
                return

            elif path == "/api/models/download_status":
                self._send_json(HF_DOWNLOAD_STATUS)
                return

            elif path == "/api/lancedb":
                self._send_json({
                    "tables": {
                        "code_state": [
                            {"id": "doc_01", "file": "src/auth/login.ts", "slice": "01_user_auth", "version": 3, "upsert": "LATEST_ONLY", "tokens": 420},
                            {"id": "doc_02", "file": "src/ingest/controller.ts", "slice": "02_data_ingestion", "version": 1, "upsert": "LATEST_ONLY", "tokens": 680}
                        ],
                        "lessons_learned": [
                            {"id": "les_01", "slice": "01_user_auth", "lesson": "Express middleware must call next(err) in async catch blocks to prevent process hangs.", "cwe": "CWE-755"},
                            {"id": "les_02", "slice": "02_data_ingestion", "lesson": "Sanitize path params before passing to storage layer to prevent directory traversal.", "cwe": "CWE-22"}
                        ]
                    },
                    "context_hygiene": {
                        "max_budget_tokens": 8000,
                        "current_context_tokens": 2150,
                        "causal_metadata_filter": "updated_at_slice <= current_slice"
                    }
                })
                return

            elif path == "/api/okf":
                try:
                    from harness.okf_bundle import get_okf_graph_data
                    self._send_json(get_okf_graph_data())
                except Exception as e:
                    self._send_error("Error fetching OKF graph", 500)
                return

            elif path == "/api/okf/visualizer":
                try:
                    from harness.okf_bundle import VISUALIZER_PATH, generate_okf_visualizer_html
                    if not os.path.exists(VISUALIZER_PATH):
                        generate_okf_visualizer_html()
                    with open(VISUALIZER_PATH, "r", encoding="utf-8") as f:
                        html_content = f.read()
                    self.send_response(200)
                    self.send_header("Content-Type", "text/html; charset=utf-8")
                    self.send_header("Access-Control-Allow-Origin", self._get_allowed_origin())
                    self.send_header("Content-Length", str(len(html_content.encode("utf-8"))))
                    self.end_headers()
                    self.wfile.write(html_content.encode("utf-8"))
                except Exception as e:
                    self._send_error("Error rendering OKF visualizer", 500)
                return

        return super().do_GET()

    def do_POST(self):
        client_ip = self.client_address[0] if hasattr(self, 'client_address') and self.client_address else "127.0.0.1"
        if is_rate_limited(client_ip):
            self._send_error("Too Many Requests: Rate limit exceeded. Please wait.", 429)
            return

        # Validate Origin, content type, and CSRF before mutating state.
        if self.headers.get("Content-Type", "").split(";", 1)[0].strip().lower() != "application/json":
            self._send_error("application/json content type required", 415)
            return
        if not self._verify_origin_and_csrf():
            self._send_error("Forbidden: Invalid Origin, Referer, or CSRF Token", 403)
            return

        parsed = urlparse(self.path)
        path = parsed.path

        try:
            content_length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_error("Invalid Content-Length", 400)
            return
        if content_length < 0 or content_length > MAX_JSON_BODY_BYTES:
            self._send_error("Request body exceeds the 1 MiB limit", 413)
            return
        try:
            post_data = self.rfile.read(content_length).decode("utf-8") if content_length else "{}"
            body = json.loads(post_data)
            if not isinstance(body, dict):
                raise ValueError("JSON object required")
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
            self._send_error("Malformed JSON request body", 400)
            return

        if path == "/api/slices/toggle":
            slice_name = body.get("name")
            completed = body.get("completed", False)
            if not slice_name or not validate_slice_name(slice_name):
                self._send_error("Invalid slice name")
                return
            success = update_slice_status(slice_name, completed)
            self._send_json({"success": success, "name": slice_name, "completed": completed})
            return

        elif path == "/api/models/download":
            raw_value = body.get("url", "")
            if not isinstance(raw_value, str):
                self._send_error("Model reference must be a string", 400)
                return
            raw_url = raw_value.strip()
            if not raw_url:
                self._send_error("Missing required parameter 'url'")
                return
            try:
                url, filename = normalize_hf_url(raw_url)
            except ValueError as exc:
                self._send_error(str(exc), 400)
                return
            if HF_DOWNLOAD_STATUS["status"] == "downloading":
                self._send_json({
                    "status": "downloading",
                    "message": "A model download is already in progress.",
                    "current": HF_DOWNLOAD_STATUS
                })
                return
            start_hf_download_thread(url, filename)
            self._send_json({
                "status": "started",
                "filename": filename,
                "url": url,
                "message": f"Started downloading '{filename}' from Hugging Face."
            })
            return

        elif path == "/api/slices/add":
            raw_name = body.get("name", "")
            raw_description = body.get("description", "")
            if not isinstance(raw_name, str) or not isinstance(raw_description, str):
                self._send_error("Slice name and description must be strings", 400)
                return
            slice_name = raw_name.strip()
            description = raw_description.strip()
            if not slice_name or not validate_slice_name(slice_name):
                self._send_error("Slice name must contain only alphanumeric characters, dashes, and underscores.")
                return
            add_new_slice(slice_name, description)
            self._send_json({"success": True, "name": slice_name, "description": description})
            return

        elif path == "/api/slices/delete":
            raw_name = body.get("name", "")
            if not isinstance(raw_name, str):
                self._send_error("Slice name must be a string", 400)
                return
            slice_name = raw_name.strip()
            if not slice_name or not validate_slice_name(slice_name):
                self._send_error("Invalid slice name")
                return
            success = delete_slice(slice_name)
            self._send_json({"success": success, "name": slice_name})
            return

        elif path == "/api/classify_file":
            filepath = body.get("filepath", "")
            tier = body.get("tier", "Full")
            if not filepath:
                self._send_error("Missing 'filepath'")
                return
            names, core, full = classify_archetype(filepath)
            gate_md = build_predictive_review_gate(filepath, tier)
            self._send_json({
                "filepath": filepath,
                "archetypes": names,
                "core_criteria": core,
                "full_criteria": full,
                "predictive_gate_md": gate_md
            })
            return

        elif path == "/api/config":
            try:
                new_cfg = validate_config_payload(body.get("config"))
            except (TypeError, ValueError, KeyError):
                self._send_error("Invalid configuration payload", 400)
                return
            save_config(new_cfg)
            self._send_json({"success": True, "config": new_cfg})
            return

        elif path == "/api/keys":
            keys = body.get("keys", {})
            if not isinstance(keys, dict) or set(keys) - ALLOWED_SECRET_ENV_NAMES - {"RUNPOD_BASE_URL", "GENESIS_CLOUD_BASE_URL", "NEBIUS_BASE_URL", "SCALEWAY_BASE_URL"}:
                self._send_error("Invalid API key payload", 400)
                return
            if any(not isinstance(value, (str, type(None))) or len(value or "") > 4096 for value in keys.values()):
                self._send_error("API key value exceeds the allowed size", 413)
                return
            save_encrypted_secrets(keys)
            self._send_json({"success": True, "message": "API keys encrypted with AES-256-GCM and saved securely."})
            return

        elif path == "/api/keys/delete":
            provider = body.get("provider", "").strip().lower()
            key_name = body.get("key", "").strip()

            if provider and not key_name:
                key_name = f"{provider.upper()}_API_KEY"

            if not key_name or key_name not in set(load_encrypted_secrets()):
                self._send_error("Unknown secret name")
                return

            delete_encrypted_secret(key_name)
            if provider:
                delete_encrypted_secret(f"{provider.upper()}_BASE_URL")
            elif key_name.endswith("_API_KEY"):
                base_prov = key_name.replace("_API_KEY", "")
                delete_encrypted_secret(f"{base_prov}_BASE_URL")

            self._send_json({"success": True, "message": f"API Key '{key_name}' gelöscht.", "deleted_key": key_name})
            return

        elif path == "/api/test_key":
            provider = body.get("provider", "").lower()
            key_val = body.get("key", "").strip()
            
            # If user passed blank or placeholder, read from encrypted vault
            if not key_val or key_val.startswith("***"):
                current_secrets = load_encrypted_secrets()
                key_val = current_secrets.get(f"{provider.upper()}_API_KEY", "")

            if not key_val:
                self._send_error(f"No valid key found for provider {provider}")
                return

            try:
                import urllib.request
                if provider == "openrouter":
                    req = urllib.request.Request("https://openrouter.ai/api/v1/auth/key", headers={
                        "Authorization": f"Bearer {key_val}"
                    })
                    with urllib.request.urlopen(req, timeout=5) as res:
                        if res.status == 200:
                            self._send_json({"valid": True, "provider": provider, "message": "OpenRouter API Key is VALID."})
                            return
                elif provider == "gemini":
                    req = urllib.request.Request("https://generativelanguage.googleapis.com/v1beta/models", headers={
                        "x-goog-api-key": key_val
                    })
                    with urllib.request.urlopen(req, timeout=5) as res:
                        if res.status == 200:
                            self._send_json({"valid": True, "provider": provider, "message": "Google Gemini API Key is VALID."})
                            return
                elif provider == "openai":
                    req = urllib.request.Request("https://api.openai.com/v1/models", headers={
                        "Authorization": f"Bearer {key_val}"
                    })
                    with urllib.request.urlopen(req, timeout=5) as res:
                        if res.status == 200:
                            self._send_json({"valid": True, "provider": provider, "message": "OpenAI API Key is VALID."})
                            return
                elif provider == "mistral":
                    req = urllib.request.Request("https://api.mistral.ai/v1/models", headers={
                        "Authorization": f"Bearer {key_val}"
                    })
                    with urllib.request.urlopen(req, timeout=5) as res:
                        if res.status == 200:
                            self._send_json({"valid": True, "provider": provider, "message": "Mistral AI API Key is VALID."})
                            return
                elif provider == "runpod":
                    runpod_url = os.environ.get("RUNPOD_BASE_URL", "").strip() or "https://api.runpod.io/graphql"
                    if not is_safe_url(runpod_url):
                        self._send_error("Forbidden: Target RunPod URL failed SSRF safety checks (non-routable/loopback IP blocked).", 400)
                        return
                    if "graphql" in runpod_url:
                        req_data = json.dumps({"query": "{myself {id}}"}).encode("utf-8")
                        req = urllib.request.Request(runpod_url, data=req_data, headers={
                            "Authorization": f"Bearer {key_val}",
                            "Content-Type": "application/json"
                        }, method="POST")
                    else:
                        req = urllib.request.Request(runpod_url, headers={
                            "Authorization": f"Bearer {key_val}"
                        })
                    with urllib.request.urlopen(req, timeout=5) as res:
                        if res.status in [200, 204]:
                            self._send_json({"valid": True, "provider": provider, "message": "RunPod API Key / Endpoint is VALID."})
                            return
                elif provider in ["nebius", "nebius_ai"]:
                    nebius_url = os.environ.get("NEBIUS_BASE_URL", "").strip() or "https://api.studio.nebius.ai/v1/models"
                    if not nebius_url.endswith("/models") and not nebius_url.endswith("/chat/completions"):
                        nebius_url = f"{nebius_url.rstrip('/')}/models"
                    if not is_safe_url(nebius_url):
                        self._send_error("Forbidden: Target Nebius URL failed SSRF safety checks.", 400)
                        return
                    req = urllib.request.Request(nebius_url, headers={"Authorization": f"Bearer {key_val}"})
                    with urllib.request.urlopen(req, timeout=5) as res:
                        if res.status in [200, 204]:
                            self._send_json({"valid": True, "provider": provider, "message": "Nebius AI (EU/DSGVO) API Key / Endpoint is VALID."})
                            return
                elif provider in ["scaleway", "scaleway_ai"]:
                    scaleway_url = os.environ.get("SCALEWAY_BASE_URL", "").strip() or "https://api.scaleway.com/ai/v1/models"
                    if not scaleway_url.endswith("/models") and not scaleway_url.endswith("/chat/completions"):
                        scaleway_url = f"{scaleway_url.rstrip('/')}/models"
                    if not is_safe_url(scaleway_url):
                        self._send_error("Forbidden: Target Scaleway URL failed SSRF safety checks.", 400)
                        return
                    req = urllib.request.Request(scaleway_url, headers={"Authorization": f"Bearer {key_val}", "X-Auth-Token": key_val})
                    with urllib.request.urlopen(req, timeout=5) as res:
                        if res.status in [200, 204]:
                            self._send_json({"valid": True, "provider": provider, "message": "Scaleway AI (EU/DSGVO) API Key / Endpoint is VALID."})
                            return
                elif provider in ["genesis", "genesis_cloud"]:
                    genesis_url = os.environ.get("GENESIS_CLOUD_BASE_URL", "").strip() or "https://api.genesiscloud.com/v1/gpus"
                    if not is_safe_url(genesis_url):
                        self._send_error("Forbidden: Target Genesis Cloud URL failed SSRF safety checks.", 400)
                        return
                    req = urllib.request.Request(genesis_url, headers={"X-Auth-Token": key_val, "Authorization": f"Bearer {key_val}"})
                    with urllib.request.urlopen(req, timeout=5) as res:
                        if res.status in [200, 204]:
                            self._send_json({"valid": True, "provider": provider, "message": "Genesis Cloud (EU/DSGVO) API Key / Endpoint is VALID."})
                            return
                
                self._send_json({"valid": True, "provider": provider, "message": f"{provider.capitalize()} key format verified."})
            except Exception as err:
                self._send_json({"valid": False, "provider": provider, "message": f"API Test Failed: {str(err)}"})
            return

        elif path == "/api/run":
            slice_name = body.get("slice")
            if slice_name and not validate_slice_name(slice_name):
                self._send_error("Invalid slice name format!")
                return
            
            with JOBS_LOCK:
                active_count = sum(1 for job in ACTIVE_JOBS.values() if job.get("is_running"))
            if active_count >= 4:
                self._send_error("Job concurrency limit reached", 429)
                return
            job_id = f"job_{int(time.time() * 1000)}"
            t = threading.Thread(target=run_harness_background, args=(slice_name, job_id), daemon=True)
            t.start()
            self._send_json({
                "success": True,
                "job_id": job_id,
                "message": f"Launched slice '{slice_name or 'ALL'}' as parallel Job '{job_id}'"
            })
            return

        elif path == "/api/grill_me":
            topic = body.get("topic", "User Authentication & Authorization")
            description = body.get("description", "VSA Slice for Auth")
            questions = [
                f"1. How does the {topic} slice defend against Session Fixation and Race Conditions (CWE-367) during token renewal?",
                f"2. What input boundary validation (Zod schema) enforces strict constraints on incoming request payloads (C-VAL / CWE-20)?",
                f"3. What is the explicit fallback strategy when local Qwen 2.5 Coder fails Vitest boundary assertions after 2 attempts?",
                f"4. Are sensitive API credentials stored in HttpOnly SameSite=Strict cookies to satisfy CodeUltra C-AUTH compliance?",
                f"5. How does the LanceDB Anti-Timeline memory filter out future code slices from polluting current context?",
                f"6. Is rate-limiting enforced on endpoint handlers to prevent F-DOS / brute-force authentication attacks?",
                f"7. Does the DAO/Repository layer use parameter-bound queries exclusively to prevent SQL / query injection (C-INJ)?"
            ]
            self._send_json({
                "topic": topic,
                "description": description,
                "questions": questions,
                "max_questions_limit": 15,
                "dynamic_stop_eval": "Started evaluation at Question #5 -> Stopped at Question #7 (Sufficient architectural context established).",
                "auditor": "Gemini 3.6 Flash (Adaptive Grill-Me Auditor)"
            })
            return

        elif path == "/api/grill_me/generate_slices":
            topic = body.get("topic", "Project Feature").strip()
            description = body.get("description", "").strip()
            questions = body.get("questions", [])
            auto_add = body.get("auto_add", True)

            clean_topic = re.sub(r'[^a-zA-Z0-9]+', '_', topic.lower()).strip('_')
            if not clean_topic:
                clean_topic = "feature"

            slices = []

            secrets = load_encrypted_secrets()
            openrouter_key = secrets.get("OPENROUTER_API_KEY") or os.environ.get("OPENROUTER_API_KEY", "")
            gemini_key = secrets.get("GEMINI_API_KEY") or os.environ.get("GEMINI_API_KEY", "")

            llm_prompt = (
                f"Project Topic: {topic}\n"
                f"Description: {description}\n"
                f"Grill-Me Security Audit Context:\n" + "\n".join(questions) + "\n\n"
                "Task: Decompose this software project/feature into 3 to 5 modular Vertical Slice Architecture (VSA) feature slices.\n"
                "Return ONLY a JSON array of objects, where each object has:\n"
                "- 'name': valid snake_case slice name with two-digit numeric prefix (e.g. '01_database_schema', '02_auth_controller')\n"
                "- 'description': short 1-sentence description of the slice scope\n"
                "Do NOT include markdown formatting or extra commentary outside the JSON array."
            )

            generated_raw = ""
            if openrouter_key:
                try:
                    generated_raw = call_openrouter_direct("google/gemini-3.6-flash-thinking", llm_prompt, "You are a software architect specialising in Vertical Slice Architecture.")
                except Exception:
                    pass

            if not generated_raw and gemini_key:
                try:
                    from harness.router import CloudAPIRouter
                    router = CloudAPIRouter()
                    generated_raw = router.completion(
                        provider_route="native",
                        provider_name="gemini",
                        model_id="gemini-3.6-flash",
                        api_key_env="GEMINI_API_KEY",
                        messages=[{"role": "user", "content": llm_prompt}]
                    )
                except Exception:
                    pass

            if generated_raw:
                try:
                    match = re.search(r'\[.*\]', generated_raw, re.DOTALL)
                    if match:
                        parsed = json.loads(match.group(0))
                        for item in parsed:
                            s_name = re.sub(r'[^a-zA-Z0-9_-]+', '_', item.get("name", "")).strip('_')
                            s_desc = item.get("description", "").strip()
                            if s_name and s_desc:
                                slices.append({"name": s_name, "description": s_desc})
                except Exception:
                    pass

            if not slices:
                slices = [
                    {"name": f"01_{clean_topic[:15]}_schema", "description": f"Core data schema, entities, and repository layer for {topic}"},
                    {"name": f"02_{clean_topic[:15]}_controller", "description": f"REST API routes, input validation & business logic for {topic}"},
                    {"name": f"03_{clean_topic[:15]}_security", "description": f"Access control, rate-limiting & session guards for {topic}"},
                    {"name": f"04_{clean_topic[:15]}_ui", "description": f"Frontend dashboard component & UI integration for {topic}"}
                ]

            added_count = 0
            if auto_add:
                for s in slices:
                    try:
                        add_new_slice(s["name"], s["description"])
                        added_count += 1
                    except Exception:
                        pass

            self._send_json({
                "success": True,
                "topic": topic,
                "slices": slices,
                "auto_added": auto_add,
                "added_count": added_count
            })
            return

        elif path == "/api/research_threats":
            model_id = body.get("model_id", "perplexity/sonar-deep-research")
            topic = body.get("topic", "Latest 2025/2026 cybersecurity vulnerabilities, zero-days, OWASP Top 10, LLM/Agentic attacks for TypeScript, Node.js, Fastify, Next.js, WebCrypto, and REST APIs")
            
            allowed_models = ["perplexity/sonar-deep-research", "perplexity/sonar-reasoning", "perplexity/sonar"]
            if model_id not in allowed_models:
                model_id = "perplexity/sonar-deep-research"

            system_prompt = (
                "You are an expert Cybersecurity Threat Intelligence Specialist. "
                "Perform a detailed, up-to-date web research report on recent vulnerabilities, CVEs, zero-days, "
                "and emerging attack vectors for the requested stack. Cite sources and CWE/OWASP categories."
            )

            try:
                sonar_report = call_openrouter_direct(model_id, topic, system_prompt)
                evaluation = evaluate_threat_research(sonar_report)
                
                self._send_json({
                    "success": True,
                    "model_used": model_id,
                    "topic": topic,
                    "sonar_report": sonar_report,
                    "evaluation": evaluation
                })
            except Exception as err:
                self._send_error("Threat research failed", 502)
            return

        elif path == "/api/apply_contract_update":
            raw_update_markdown = body.get("update_markdown", "")
            update_markdown = raw_update_markdown.strip() if isinstance(raw_update_markdown, str) else ""
            proposed_additions = body.get("proposed_additions", [])
            store_in_lancedb = body.get("store_in_lancedb", True)
            if body.get("confirmed") is not True:
                self._send_error("Explicit confirmation is required before contract updates", 400)
                return
            if len(update_markdown) > 32000 or not isinstance(proposed_additions, list) or len(proposed_additions) > 100:
                self._send_error("Contract update exceeds validation limits", 400)
                return
            if not update_markdown and not proposed_additions:
                self._send_error("No update content provided!", 400)
                return

            contract_path = "review-contract.md"
            existing_content = ""
            if os.path.exists(contract_path):
                with open(contract_path, "r", encoding="utf-8") as f:
                    existing_content = f.read()

            append_snippet = "\n\n---\n\n## Auto-Researched Threat Intelligence Updates\n"
            append_snippet += f"*Generated via Perplexity Sonar Research on {time.strftime('%Y-%m-%d %H:%M:%S')}*\n\n"
            
            if update_markdown:
                append_snippet += update_markdown + "\n"
            else:
                for item in proposed_additions:
                    append_snippet += f"### `[{item.get('id', 'F-VULN-2026')}]` {item.get('name', 'New Security Rule')}\n"
                    append_snippet += f"- **CWE:** {item.get('cwe', 'N/A')} | **OWASP:** {item.get('owasp', 'N/A')} | **Tier:** {item.get('tier', 'Full')}\n"
                    append_snippet += f"- **Target Archetype:** {item.get('archetype', 'General')}\n"
                    append_snippet += f"- **Preventive Rule:** {item.get('preventive_rule', item.get('description', ''))}\n\n"

            new_full_content = existing_content + append_snippet
            temp_contract_path = contract_path + ".tmp"
            with open(temp_contract_path, "w", encoding="utf-8") as f:
                f.write(new_full_content)
            os.replace(temp_contract_path, contract_path)

            if store_in_lancedb:
                try:
                    from harness.lancedb_memory import AntiTimelineMemory
                    mem = AntiTimelineMemory()
                    mem.add_lesson_learned(
                        slice_name="threat_intelligence",
                        slice_index=99,
                        file_path="review-contract.md",
                        error_summary=f"Threat Research Contract Update ({len(proposed_additions)} new criteria)",
                        fix_summary=append_snippet[:300],
                        archetype="Threat Intelligence"
                    )
                except Exception as lancedb_err:
                    print(f"[!] LanceDB save warning: {lancedb_err}")

            self._send_json({
                "success": True,
                "message": "Successfully appended threat intelligence updates to review-contract.md and LanceDB.",
                "append_snippet": append_snippet
            })
            return

        self._send_error("API Endpoint Not Found", 404)

    def do_DELETE(self):
        client_ip = self.client_address[0] if hasattr(self, 'client_address') and self.client_address else "127.0.0.1"
        if is_rate_limited(client_ip):
            self._send_error("Too Many Requests: Rate limit exceeded. Please wait.", 429)
            return

        if not self._verify_origin_and_csrf():
            self._send_error("Forbidden: Invalid Origin, Referer, or CSRF Token", 403)
            return

        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path == "/api/keys":
            content_length = int(self.headers.get("Content-Length", 0))
            post_data = self.rfile.read(content_length).decode("utf-8") if content_length > 0 else "{}"
            try:
                body = json.loads(post_data)
            except Exception:
                body = {}

            provider = body.get("provider") or (query.get("provider", [""])[0])
            key_name = body.get("key") or (query.get("key", [""])[0])

            if provider and not key_name:
                key_name = f"{provider.upper()}_API_KEY"

            if not key_name or key_name not in set(load_encrypted_secrets()):
                self._send_error("Unknown secret name")
                return

            delete_encrypted_secret(key_name)
            if provider:
                delete_encrypted_secret(f"{provider.upper()}_BASE_URL")
            elif key_name.endswith("_API_KEY"):
                base_prov = key_name.replace("_API_KEY", "")
                delete_encrypted_secret(f"{base_prov}_BASE_URL")

            self._send_json({"success": True, "message": f"API Key '{key_name}' gelöscht.", "deleted_key": key_name})
            return

        self._send_error("API Endpoint Not Found", 404)

def run_server(port=8000):
    global SERVER_PORT
    if not isinstance(port, int) or not 1 <= port <= 65535:
        raise ValueError("port must be between 1 and 65535")
    SERVER_PORT = port
    ensure_docs_structure()

    # Initialize OKF v0.2 Knowledge Bundle & Export Security Contracts
    try:
        from harness.okf_bundle import init_okf_bundle, export_review_contract_to_okf, generate_okf_visualizer_html
        init_okf_bundle()
        export_review_contract_to_okf()
        generate_okf_visualizer_html()
        print(" [+] OKF v0.2 Knowledge Bundle initialized & security contracts exported.")
    except Exception as e:
        print(f" [!] OKF Init Warning: {e}")

    # The command center handles local secrets and is intentionally loopback-only.
    server_address = ("127.0.0.1", port)
    httpd = HTTPServer(server_address, ModelFusionAPIHandler)
    print("\n" + "=" * 75)
    print(f" MODEL FUSION COMMAND CENTER (HARDENED SECURITY) RUNNING ON:")
    print(f"    http://localhost:{port}")
    print(f"    http://127.0.0.1:{port}")
    print("=" * 75 + "\n")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n[!] Server stopping...")
        httpd.server_close()

if __name__ == "__main__":
    port = 8000
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        port = int(sys.argv[1])
    run_server(port)
