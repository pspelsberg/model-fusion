#!/usr/bin/env python3
"""
Test Project Harness: Local LLM Autonomous Code & Test Generator
Model: Qwen2.5-Coder-14B (GGUF Q4_K_M) via llama-server
"""

import os
import sys
import time
import json
import re
import subprocess
import urllib.request
import urllib.error

MODEL_PATH = os.path.abspath("models/qwen2.5-coder-14b.gguf")
SERVER_PORT = 8080
BASE_URL = f"http://127.0.0.1:{SERVER_PORT}"
DEMO_DIR = os.path.abspath("demo_project")

def check_server_health():
    try:
        req = urllib.request.Request(f"{BASE_URL}/health", method="GET")
        with urllib.request.urlopen(req, timeout=2) as resp:
            if resp.status == 200:
                data = json.loads(resp.read().decode("utf-8"))
                return data.get("status") in ["ok", "healthy", "ready"] or resp.status == 200
    except Exception:
        return False
    return False

def wait_for_server(proc, timeout=60):
    start = time.time()
    print("⏳ Warte auf llama-server Startup & VRAM Initialisierung...", end="", flush=True)
    while time.time() - start < timeout:
        if proc.poll() is not None:
            print("\n❌ Server-Prozess unerwartet beendet!")
            return False
        if check_server_health():
            print(" ✅ Bereit!")
            return True
        print(".", end="", flush=True)
        time.sleep(1.5)
    print(" ❌ Timeout!")
    return False

def query_local_llm(messages, system_prompt=None, max_tokens=2048, temperature=0.2):
    full_messages = []
    if system_prompt:
        full_messages.append({"role": "system", "content": system_prompt})
    full_messages.extend(messages)

    payload = {
        "messages": full_messages,
        "temperature": temperature,
        "max_tokens": max_tokens
    }

    req = urllib.request.Request(
        f"{BASE_URL}/v1/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    t0 = time.time()
    with urllib.request.urlopen(req, timeout=120) as resp:
        resp_data = json.loads(resp.read().decode("utf-8"))
        elapsed = time.time() - t0
        content = resp_data["choices"][0]["message"]["content"]
        usage = resp_data.get("usage", {})
        gen_tokens = usage.get("completion_tokens", len(content.split()))
        tps = gen_tokens / max(elapsed, 0.1)
        return content, elapsed, gen_tokens, tps

def extract_code_block(text, language="python"):
    pattern = r"```(?:python)?\s*\n(.*?)```"
    matches = re.findall(pattern, text, re.DOTALL)
    if matches:
        # Return the largest code block
        return max(matches, key=len).strip()
    # Fallback if no markdown fence
    lines = [line for line in text.splitlines() if not line.startswith("```")]
    return "\n".join(lines).strip()

def main():
    print("=" * 70)
    print("🚀 LOCAL LLM TEST RUN: Code Generation & Unit Test Verification")
    print(f"📦 Modell: {os.path.basename(MODEL_PATH)}")
    print(f"📁 Zielordner: {DEMO_DIR}")
    print("=" * 70)

    if not os.path.exists(MODEL_PATH):
        print(f"❌ Modell-Datei nicht gefunden unter {MODEL_PATH}")
        sys.exit(1)

    os.makedirs(DEMO_DIR, exist_ok=True)
    init_py = os.path.join(DEMO_DIR, "__init__.py")
    with open(init_py, "w") as f:
        f.write("# Demo package\n")

    # Start llama-server
    cmd = [
        "llama-server",
        "-m", MODEL_PATH,
        "-c", "8192",
        "--port", str(SERVER_PORT),
        "--host", "127.0.0.1"
    ]

    print("\n[1/5] Starte lokalen LLM Server (llama-server)...")
    server_proc = subprocess.Popen(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL
    )

    try:
        if not wait_for_server(server_proc):
            print("❌ Server konnte nicht gestartet werden.")
            sys.exit(1)

        # Step 2: Code Generation
        print("\n[2/5] Generiere Python-Modul 'RateLimiter' mit local LLM...")
        sys_prompt = "Du bist ein führender Senior Software Engineer. Antworte ausschließlich mit sauberem, produktionsbereitem Python-Code."
        code_prompt = """Implementiere ein thread-sicheres Rate-Limiting-Modul in Python basierend auf dem Token-Bucket-Algorithmus.
Anforderungen:
1. Klasse `TokenBucketRateLimiter(rate: float, capacity: float)`
2. Methode `allow_request(tokens: float = 1.0) -> bool`: Gibt True zurück, wenn genug Tokens da sind, sonst False.
3. Methode `get_tokens() -> float`: Gibt die aktuell verfügbaren Tokens zurück.
4. Thread-Sicherheit mit `threading.Lock`.
5. Korrekte Berechnung des Token-Refills basierend auf der vergangenen Zeit (`time.monotonic()`).

Gib nur den vollständigen Python-Code im Codeblock ```python zurück, ohne weiteren Erklärungstext.
"""
        code_resp, t_code, tokens_code, tps_code = query_local_llm(
            messages=[{"role": "user", "content": code_prompt}],
            system_prompt=sys_prompt
        )
        print(f"  ✅ Code generiert in {t_code:.2f}s ({tokens_code} Tokens | {tps_code:.1f} Tokens/s)")

        code_clean = extract_code_block(code_resp)
        module_path = os.path.join(DEMO_DIR, "rate_limiter.py")
        with open(module_path, "w", encoding="utf-8") as f:
            f.write(code_clean + "\n")
        print(f"  📄 Modul gespeichert in: {module_path}")

        # Step 3: Test Generation
        print("\n[3/5] Generiere unittest Testsuite mit local LLM...")
        test_prompt = f"""Hier ist die Python-Implementierung eines TokenBucketRateLimiter:

```python
{code_clean}
```

Schreibe eine umfassende `unittest.TestCase` Testsuite für dieses Modul in der Klasse `TestTokenBucketRateLimiter`.
Das Modul kann mit `from demo_project.rate_limiter import TokenBucketRateLimiter` importiert werden.
WICHTIG für Zeit- und Fließkommavergleiche: Da `get_tokens()` automatisch ein Refill basierend auf `time.monotonic()` durchführt, vergehen während `time.sleep()` oder Funktionsaufrufen Bruchteile von Sekunden. Verwende für Token-Vergleiche `self.assertAlmostEqual(a, b, delta=0.25)` (nur assertAlmostEqual unterstützt delta) oder `self.assertGreaterEqual(a, b)` ohne delta Argument!

Testfälle:
1. `test_initial_capacity`: Prüft, ob initial die volle Kapazität vorhanden ist.
2. `test_allow_request_success`: Prüft erfolgreiche Anfragen innerhalb der Kapazität.
3. `test_rate_limit_exceeded`: Prüft, dass Anfragen abgelehnt werden, wenn die Kapazität erschöpft ist.
4. `test_token_refill`: Prüft, dass Tokens nach einer kurzen Wartezeit (`time.sleep`) neu aufgefüllt werden.
5. `test_thread_safety`: Prüft die Thread-Sicherheit mit mehreren parallelen Threads (`threading.Thread`).

Gib nur den vollständigen Python-Code der Testsuite im Codeblock ```python zurück.
"""
        test_resp, t_test, tokens_test, tps_test = query_local_llm(
            messages=[{"role": "user", "content": test_prompt}],
            system_prompt=sys_prompt
        )
        print(f"  ✅ Testsuite generiert in {t_test:.2f}s ({tokens_test} Tokens | {tps_test:.1f} Tokens/s)")

        test_clean = extract_code_block(test_resp)
        test_file_path = os.path.join(DEMO_DIR, "test_rate_limiter.py")
        with open(test_file_path, "w", encoding="utf-8") as f:
            f.write(test_clean + "\n")
        print(f"  📄 Testsuite gespeichert in: {test_file_path}")

        # Step 4: Run Tests
        print("\n[4/5] Führe automatisierten Testlauf aus (python3 -m unittest)...")
        test_cmd = [sys.executable, "-m", "unittest", "discover", "-s", DEMO_DIR, "-p", "test_*.py"]
        test_res = subprocess.run(test_cmd, capture_output=True, text=True)

        print("-" * 50)
        print("STDOUT:")
        print(test_res.stdout.strip())
        print("STDERR:")
        print(test_res.stderr.strip())
        print("-" * 50)

        if test_res.returncode == 0:
            print("🎉 ALL UNIT TESTS PASSED SUCCESSFULLY!")
        else:
            print("⚠️ TEST RUN FAILURE (Exit Code:", test_res.returncode, ")")

        # Step 5: Summary Report
        print("\n[5/5] Zusammenfassender Performance-Bericht:")
        print("=" * 70)
        print(f"• LLM Modell          : Qwen2.5-Coder-14B-Instruct (GGUF Q4_K_M)")
        print(f"• Generierte Zeilen  : Modul: {len(code_clean.splitlines())} Zeilen | Tests: {len(test_clean.splitlines())} Zeilen")
        print(f"• Code Generation     : {t_code:.2f}s ({tps_code:.1f} t/s)")
        print(f"• Test Generation     : {t_test:.2f}s ({tps_test:.1f} t/s)")
        print(f"• Testlauf-Ergebnis   : {'PASSED (100% Erfolgreich)' if test_res.returncode == 0 else 'FAILED'}")
        print("=" * 70)

    finally:
        print("\n🧹 Stoppe llama-server...")
        server_proc.terminate()
        try:
            server_proc.wait(timeout=5)
        except Exception:
            server_proc.kill()
        print("✨ Testlauf abgeschlossen.")

if __name__ == "__main__":
    main()
