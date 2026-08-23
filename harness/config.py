"""
Harness Configuration & Interactive Setup Wizard
Manages loading, validating, interactive setup, and saving of .harness_config.json.
"""

import os
import json
import sys
from typing import Dict, Any, Optional

CONFIG_FILE_PATH = ".harness_config.json"

PIPELINE_ROLES = [
    {
        "id": "brainstorming",
        "title": "1. Brainstorming & Grill-Me",
        "default_type": "api",
        "default_provider_route": "native",
        "default_provider": "gemini",
        "default_model": "gemini-2.0-flash",
        "default_key_env": "GEMINI_API_KEY"
    },
    {
        "id": "arch_draft_a",
        "title": "2. Architecture Draft A",
        "default_type": "api",
        "default_provider_route": "native",
        "default_provider": "gemini",
        "default_model": "gemini-2.0-flash",
        "default_key_env": "GEMINI_API_KEY"
    },
    {
        "id": "arch_draft_b",
        "title": "3. Architecture Draft B",
        "default_type": "local",
        "default_provider_route": "llama_server",
        "default_provider": "local",
        "default_model": "deepseek-r1-14b.gguf",
        "default_key_env": "",
        "default_gguf_path": "./models/deepseek-r1-14b.gguf"
    },
    {
        "id": "arch_judge",
        "title": "4. Architecture Judge & Fusion",
        "default_type": "api",
        "default_provider_route": "native",
        "default_provider": "gemini",
        "default_model": "gemini-2.0-flash",
        "default_key_env": "GEMINI_API_KEY"
    },
    {
        "id": "codemonkey",
        "title": "5. CodeMonkey (Implementation)",
        "default_type": "local",
        "default_provider_route": "llama_server",
        "default_provider": "local",
        "default_model": "qwen2.5-coder-14b.gguf",
        "default_key_env": "",
        "default_gguf_path": "./models/qwen2.5-coder-14b.gguf"
    },
    {
        "id": "vitest_runner",
        "title": "6. Vitest Test Runner",
        "default_type": "command",
        "default_provider_route": "local_cmd",
        "default_provider": "cmd",
        "default_model": "npx vitest run",
        "default_key_env": ""
    },
    {
        "id": "review_draft_a",
        "title": "7. Review Draft A",
        "default_type": "api",
        "default_provider_route": "native",
        "default_provider": "gemini",
        "default_model": "gemini-2.0-flash",
        "default_key_env": "GEMINI_API_KEY"
    },
    {
        "id": "review_draft_b",
        "title": "8. Review Draft B",
        "default_type": "local",
        "default_provider_route": "llama_server",
        "default_provider": "local",
        "default_model": "deepseek-r1-14b.gguf",
        "default_key_env": "",
        "default_gguf_path": "./models/deepseek-r1-14b.gguf"
    },
    {
        "id": "review_judge",
        "title": "9. Review Judge & Fusion",
        "default_type": "api",
        "default_provider_route": "native",
        "default_provider": "gemini",
        "default_model": "gemini-2.0-flash",
        "default_key_env": "GEMINI_API_KEY"
    },
    {
        "id": "fallback_auditor",
        "title": "10. Fallback Escalation Auditor",
        "default_type": "api",
        "default_provider_route": "openrouter",
        "default_provider": "openrouter",
        "default_model": "anthropic/claude-3.5-sonnet",
        "default_key_env": "OPENROUTER_API_KEY"
    }
]

NATIVE_KEYS_MAP = {
    "gemini": "GEMINI_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
    "openai": "OPENAI_API_KEY",
    "mistral": "MISTRAL_API_KEY",
    "moonshot": "MOONSHOT_API_KEY",
    "runpod": "RUNPOD_API_KEY",
    "genesis_cloud": "GENESIS_CLOUD_API_KEY",
    "nebius": "NEBIUS_API_KEY",
    "scaleway": "SCALEWAY_API_KEY"
}

def load_config() -> Optional[Dict[str, Any]]:
    """Loads config from .harness_config.json if it exists."""
    if os.path.exists(CONFIG_FILE_PATH):
        try:
            with open(CONFIG_FILE_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            print(f"[!] Warning: Could not read {CONFIG_FILE_PATH}: {e}")
    return None

def save_config(config_data: Dict[str, Any]) -> None:
    """Saves config dictionary to .harness_config.json."""
    with open(CONFIG_FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(config_data, f, indent=2, ensure_ascii=False)
    print(f"[*] Configuration successfully saved to '{CONFIG_FILE_PATH}'.")

def get_project_dir(cfg: Optional[Dict[str, Any]] = None) -> str:
    """Returns absolute path to target project directory, ensuring it exists."""
    if cfg is None:
        cfg = load_config() or {}
    p_dir = cfg.get("project_dir", ".").strip()
    if not p_dir:
        p_dir = "."
    abs_dir = os.path.abspath(os.path.expanduser(p_dir))
    os.makedirs(abs_dir, exist_ok=True)
    return abs_dir

def generate_default_config() -> Dict[str, Any]:
    """Generates default config without prompt (useful for non-interactive / testing)."""
    cfg = {
        "language": "en",
        "project_dir": ".",
        "vram_swap_optimization": "disabled",
        "ultra_thinking": {
            "enabled": False,
            "mode": "part_a_and_judge",
            "max_iterations": 3,
            "token_limit": 8000
        },
        "roles": {},
        "version": "1.0.0"
    }
    for r in PIPELINE_ROLES:
        role_cfg = {
            "execution_type": r["default_type"],
            "provider_route": r["default_provider_route"],
            "provider_name": r["default_provider"],
            "model_id": r["default_model"],
            "api_key_env": r.get("default_key_env", ""),
            "gguf_path": r.get("default_gguf_path", "")
        }
        cfg["roles"][r["id"]] = role_cfg
    return cfg

def run_cli_wizard(interactive: bool = True) -> Dict[str, Any]:
    """
    Runs the Interactive CLI Setup Wizard for each of the 10 roles in the pipeline.
    """
    if not interactive:
        cfg = generate_default_config()
        save_config(cfg)
        return cfg

    print("\n" + "=" * 70)
    print(" MODEL FUSION AGENT HARNESS - INTERACTIVE SETUP WIZARD")
    print("=" * 70)
    print("Configure model execution & routing for each pipeline step.\n")

    print("--- Target Project Directory ---")
    p_dir_input = input("  Target Project Workspace Directory [Default: .]: ").strip()
    project_dir = p_dir_input if p_dir_input else "."

    print("\n--- VRAM Optimization Settings ---")
    print("  Select VRAM & Local Model Optimization Strategy:")
    print("    [1] Local-First (Default: 100% Local VRAM Hot-Swapping, 0€ Cloud Cost)")
    print("    [2] Hybrid Cloud Routing (Optional: Route heavy reasoning roles to Cloud/RunPod API)")
    vram_opt_choice = input("  Choice [Default: 1]: ").strip()
    vram_swap_opt = "hybrid_api" if vram_opt_choice == "2" else "disabled"

    print("\n--- Ultra-Thinking Mode (Multi-Perspective Self-Refinement) ---")
    print("  Enable Ultra-Thinking (up to 3 LLM calls per draft/judge with 8,000 Token Guard)?")
    print("    [1] Disabled (Default: Single LLM call)")
    print("    [2] Part A & Judge Roles (Draft A, Arch Judge, Review Draft A, Review Judge)")
    print("    [3] All Drafts & Judges")
    ut_choice = input("  Choice [Default: 1]: ").strip()
    if ut_choice == "2":
        ut_cfg = {"enabled": True, "mode": "part_a_and_judge", "max_iterations": 3, "token_limit": 8000}
    elif ut_choice == "3":
        ut_cfg = {"enabled": True, "mode": "all_drafts_and_judges", "max_iterations": 3, "token_limit": 8000}
    else:
        ut_cfg = {"enabled": False, "mode": "disabled", "max_iterations": 3, "token_limit": 8000}

    config_data = {
        "language": "en",
        "project_dir": project_dir,
        "vram_swap_optimization": vram_swap_opt,
        "ultra_thinking": ut_cfg,
        "roles": {},
        "version": "1.0.0"
    }

    for r in PIPELINE_ROLES:
        role_id = r["id"]
        role_title = r["title"]

        if role_id == "vitest_runner":
            # Command runner role
            print(f"\n--- {role_title} ---")
            print(f"  Default command: '{r['default_model']}'")
            cmd_in = input("  Enter test runner command [Press Enter for default]: ").strip()
            cmd = cmd_in if cmd_in else r["default_model"]
            config_data["roles"][role_id] = {
                "execution_type": "command",
                "provider_route": "local_cmd",
                "provider_name": "cmd",
                "model_id": cmd,
                "api_key_env": "",
                "gguf_path": ""
            }
            continue

        print(f"\n" + "-" * 60)
        print(f" CONFIGURING ROLE: {role_title}")
        print("-" * 60)
        print("  Select Execution Type:")
        print("    [1] Cloud API")
        print("    [2] Local Model (llama-server / GGUF)")

        exec_choice = input(f"  Choice [Default: {'1' if r['default_type'] == 'api' else '2'}]: ").strip()
        is_cloud = (exec_choice == "1" or (exec_choice == "" and r["default_type"] == "api"))

        if is_cloud:
            print("\n  Select API Route Provider:")
            print("    [A] OpenRouter API")
            print("    [B] Native API Provider (Gemini / Anthropic / OpenAI / Mistral / Moonshot)")
            print("    [C] RunPod Hosted Model API")

            default_route = "A" if r["default_provider_route"] == "openrouter" else "B"
            route_choice = input(f"  Route Provider [Default: {default_route}]: ").strip().upper()

            if route_choice == "A" or (route_choice == "" and default_route == "A"):
                provider_route = "openrouter"
                provider_name = "openrouter"
                api_key_env = "OPENROUTER_API_KEY"

                default_m = r["default_model"] if "openrouter" in r.get("default_provider_route", "") else "google/gemini-2.0-flash-001"
                model_id = input(f"  OpenRouter Model Slug [Default: {default_m}]: ").strip()
                if not model_id:
                    model_id = default_m

            elif route_choice == "C":
                provider_route = "runpod"
                provider_name = "runpod"
                api_key_env = "RUNPOD_API_KEY"

                default_m = "runpod/vllm-deepseek-r1"
                model_id = input(f"  RunPod Model ID / Endpoint ID [Default: {default_m}]: ").strip()
                if not model_id:
                    model_id = default_m

            else: # Native Provider
                provider_route = "native"
                print("\n  Select Native Provider:")
                print("    [1] Google Gemini")
                print("    [2] Anthropic Claude")
                print("    [3] OpenAI")
                print("    [4] Mistral AI")
                print("    [5] Moonshot AI")

                native_p = input("    Native Provider Choice [1-5, Default 1]: ").strip()
                provider_map = {"1": "gemini", "2": "anthropic", "3": "openai", "4": "mistral", "5": "moonshot"}
                provider_name = provider_map.get(native_p, "gemini")
                api_key_env = NATIVE_KEYS_MAP[provider_name]

                default_m = r["default_model"] if r["default_provider"] == provider_name else f"{provider_name}-latest"
                model_id = input(f"  Native Model String [Default: {default_m}]: ").strip()
                if not model_id:
                    model_id = default_m

            # Key validation / prompt
            current_key = os.environ.get(api_key_env, "")
            if current_key:
                print(f"  [OK] Environment variable {api_key_env} detected.")
            else:
                entered_key = input(f"  [!] {api_key_env} not found in env. Enter Key (or press Enter to skip): ").strip()
                if entered_key:
                    os.environ[api_key_env] = entered_key

            config_data["roles"][role_id] = {
                "execution_type": "api",
                "provider_route": provider_route,
                "provider_name": provider_name,
                "model_id": model_id,
                "api_key_env": api_key_env,
                "gguf_path": ""
            }

        else: # Local Model
            default_gguf = r.get("default_gguf_path", f"/models/{r['default_model']}")
            gguf_path = input(f"  Path to GGUF file [Default: {default_gguf}]: ").strip()
            if not gguf_path:
                gguf_path = default_gguf

            model_name = os.path.basename(gguf_path)
            config_data["roles"][role_id] = {
                "execution_type": "local",
                "provider_route": "llama_server",
                "provider_name": "local",
                "model_id": model_name,
                "api_key_env": "",
                "gguf_path": gguf_path
            }

    save_config(config_data)
    print("\n[OK] Setup complete!")
    return config_data

def get_or_create_config(setup_flag: bool = False, interactive: Optional[bool] = None) -> Dict[str, Any]:
    """Gets existing config or runs interactive setup if missing or setup requested."""
    if interactive is None:
        interactive = sys.stdin.isatty() and os.environ.get("HARNESS_NON_INTERACTIVE", "").lower() not in ("1", "true", "yes")

    if setup_flag:
        return run_cli_wizard(interactive=interactive)

    existing = load_config()
    if existing:
        return existing
    
    # First run
    print("[*] No configuration file found (.harness_config.json). Launching setup wizard...")
    return run_cli_wizard(interactive=interactive)
