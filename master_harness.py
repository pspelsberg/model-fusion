#!/usr/bin/env python3
"""
Tri-Engine Model-Fusion Agent Harness (master_harness.py)
Automated software development based on Vertical Slice Architecture (VSA),
Double Model Fusion, and strict CodeUltra Security Contracts.
"""

import os
import sys
import argparse
import signal
import json
import re
from typing import List, Tuple

from harness.config import get_or_create_config, run_cli_wizard, get_project_dir, CONFIG_FILE_PATH
from harness.pipeline import MasterPipeline

def ensure_workspace_files(project_dir: str):
    """Ensures basic workspace files exist in project_dir for seamless execution."""
    abs_pdir = os.path.abspath(os.path.expanduser(project_dir))
    slices_d = os.path.join(abs_pdir, "docs", "slices")
    active_task_p = os.path.join(abs_pdir, "docs", "active_task.md")
    brainstorm_p = os.path.join(abs_pdir, "brainstorming.md")

    os.makedirs(slices_d, exist_ok=True)
    
    if not os.path.exists(active_task_p):
        with open(active_task_p, "w", encoding="utf-8") as f:
            f.write(
                "# Active Development Tasks & Slices\n\n"
                "## Open Slices\n"
                "- [ ] 01_user_auth - User authentication and session management slice\n"
                "- [ ] 02_data_ingestion - Secure data ingestion controller & DB repository slice\n"
            )
        print(f"[*] Created initial '{active_task_p}'.")

    if not os.path.exists(brainstorm_p):
        with open(brainstorm_p, "w", encoding="utf-8") as f:
            f.write(
                "# Brainstorming Notes\n\n"
                "Focus on building high-performance, secure TypeScript modules following "
                "Vertical Slice Architecture and strict OWASP/CWE contract rules.\n"
            )
        print(f"[*] Created initial '{brainstorm_p}'.")

def parse_active_slices(project_dir: str) -> List[Tuple[str, str]]:
    """Parses uncompleted slices (- [ ] slice_name - description) from active_task.md in project_dir."""
    abs_pdir = os.path.abspath(os.path.expanduser(project_dir))
    active_task_path = os.path.join(abs_pdir, "docs", "active_task.md")
    slices = []
    if not os.path.exists(active_task_path):
        return slices

    with open(active_task_path, "r", encoding="utf-8") as f:
        for line in f:
            line_str = line.strip()
            if line_str.startswith("- [ ]"):
                content = line_str[5:].strip()
                if " - " in content:
                    parts = content.split(" - ", 1)
                    s_name = parts[0].strip()
                    s_desc = parts[1].strip()
                else:
                    s_name = content
                    s_desc = f"Implementation slice for {s_name}"
                slices.append((s_name, s_desc))
    return slices

def main():
    parser = argparse.ArgumentParser(description="Tri-Engine Model-Fusion Agent Harness")
    parser.add_argument("--setup", action="store_true", help="Launch interactive CLI setup wizard")
    parser.add_argument("--web", action="store_true", help="Launch Model Fusion Command Center Web UI & API Server")
    parser.add_argument("--port", type=int, default=8000, help="Port for Web UI (default: 8000)")
    parser.add_argument("--project-dir", type=str, help="Target project workspace folder path")
    parser.add_argument("--slice", type=str, help="Specify a single slice name to process")
    parser.add_argument("--all", action="store_true", help="Process all open slices in docs/active_task.md")
    parser.add_argument("--non-interactive", action="store_true", help="Run setup in non-interactive default mode")
    parser.add_argument("--reset-config", action="store_true", help="Reset configuration file")

    args = parser.parse_args()

    # Load or setup configuration
    if args.setup:
        config = run_cli_wizard(interactive=not args.non_interactive)
    else:
        config = get_or_create_config(setup_flag=False)

    if args.project_dir:
        config["project_dir"] = args.project_dir

    p_dir = config.get("project_dir", ".")
    ensure_workspace_files(p_dir)

    if args.web:
        from server import run_server
        run_server(args.port)
        return

    if args.reset_config and os.path.exists(CONFIG_FILE_PATH):
        os.remove(CONFIG_FILE_PATH)
        print(f"[*] Removed {CONFIG_FILE_PATH}.")

    pipeline = MasterPipeline(config)

    # Clean shutdown handler for local processes
    def cleanup_signal(sig, frame):
        print("\n[!] Shutdown signal received. Stopping local servers...")
        try:
            pipeline.llama_runner.stop_server()
        except Exception:
            pass
        sys.exit(0)

    signal.signal(signal.SIGINT, cleanup_signal)
    signal.signal(signal.SIGTERM, cleanup_signal)

    if args.slice:
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", args.slice):
            parser.error("slice must contain only alphanumeric characters, dashes, and underscores")
        # Run specific slice
        slice_name = args.slice
        slice_desc = f"Target slice {slice_name}"
        success = pipeline.run_slice_pipeline(slice_name, 1, slice_desc)
        status_str = "SUCCESS" if success else "FAILED"
        print(f"\n[SUMMARY] Slice '{slice_name}' completed with status: {status_str}")

    else:
        # Run open slices from docs/active_task.md
        open_slices = parse_active_slices(p_dir)
        if not open_slices:
            print("[*] No open slices found in 'docs/active_task.md'.")
            print("    To run a specific slice, use: python master_harness.py --slice <slice_name>")
            sys.exit(0)

        print(f"\n[*] Found {len(open_slices)} open slice(s) to process:")
        for idx, (s_name, s_desc) in enumerate(open_slices, 1):
            print(f"    {idx}. {s_name}: {s_desc}")

        for idx, (s_name, s_desc) in enumerate(open_slices, 1):
            success = pipeline.run_slice_pipeline(s_name, idx, s_desc)
            if not success:
                print(f"\n[!] Pipeline stopped: Slice '{s_name}' failed after maximum retries.")
                break

    # Final cleanup
    pipeline.llama_runner.stop_server()
    print("\nMaster Harness execution finished.")

if __name__ == "__main__":
    main()
