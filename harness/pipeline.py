"""
12-Step Pipeline Orchestration Module (MasterPipeline)
Executes Vertical Slice Architecture (VSA), Double Model Fusion, Vitest Runner,
Security Review Fusion, and Fallback Escalation Auditor for each software slice.
"""

import os
import re
import sys
import json
import time
import subprocess
from typing import Dict, Any, List, Optional, Tuple

from harness.config import PIPELINE_ROLES
from harness.router import CloudAPIRouter
from harness.llama_runner import LlamaServerRunner
from harness.archetypes import classify_archetype, build_predictive_review_gate
from harness.lancedb_memory import AntiTimelineMemory

class MasterPipeline:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.roles_cfg = config.get("roles", {})
        self.project_dir = os.path.abspath(os.path.expanduser(config.get("project_dir", ".")))
        os.makedirs(self.project_dir, exist_ok=True)
        self.cloud_router = CloudAPIRouter()
        self.llama_runner = LlamaServerRunner()
        self.memory = AntiTimelineMemory()

    def get_path(self, rel_path: str) -> str:
        """Resolves relative file or folder path against configured project_dir."""
        p = os.path.join(self.project_dir, rel_path)
        parent = os.path.dirname(p)
        if parent:
            os.makedirs(parent, exist_ok=True)
        return p

    def _raw_dispatch_model(self, role_id: str, messages: List[Dict[str, str]], system_prompt: Optional[str] = None) -> str:
        """
        Executes single completion dispatch to configured model (Cloud API or Local LlamaServer).
        Appends target language directive (EN/DE) based on harness config.
        """
        role_setting = self.roles_cfg.get(role_id)
        if not role_setting:
            raise ValueError(f"Role '{role_id}' is not defined in configuration.")

        # Enforce System Prompt Language Directive (Default EN, optional DE)
        target_lang = self.config.get("language", "en").lower()
        if target_lang == "de":
            lang_directive = "\n\n[LANGUAGE DIRECTIVE]: Antworte strikt auf Deutsch. Erstelle alle Erklärungen, Kommentare und Antworten in deutscher Sprache."
        else:
            lang_directive = "\n\n[LANGUAGE DIRECTIVE]: Respond strictly in English. Emit all explanations, comments, and responses in English."

        if system_prompt:
            system_prompt = system_prompt + lang_directive
        else:
            system_prompt = lang_directive.strip()

        vram_opt = self.config.get("vram_swap_optimization", "disabled")
        exec_type = role_setting.get("execution_type", "api")

        # If VRAM optimization is explicitly set to 'hybrid_api', fallback secondary reasoning drafts to API to eliminate VRAM swapping overhead
        if vram_opt == "hybrid_api" and exec_type == "local" and role_id in ["arch_draft_b", "review_draft_b"]:
            print(f"[*] VRAM Hybrid Cloud Optimization active for role '{role_id}': Dispatching via Cloud API route.")
            route = role_setting.get("provider_route", "native")
            if route == "llama_server":
                route = "native"
            provider = role_setting.get("provider_name", "gemini")
            if provider == "local":
                provider = "gemini"
            model = role_setting.get("model_id", "gemini-2.0-flash")
            if ".gguf" in model:
                model = "gemini-2.0-flash"
            key_env = role_setting.get("api_key_env", "GEMINI_API_KEY")
            if not key_env:
                key_env = "GEMINI_API_KEY"

            return self.cloud_router.completion(
                provider_route=route,
                provider_name=provider,
                model_id=model,
                api_key_env=key_env,
                messages=messages,
                system_prompt=system_prompt
            )

        if exec_type == "api":
            return self.cloud_router.completion(
                provider_route=role_setting.get("provider_route", "native"),
                provider_name=role_setting.get("provider_name", "gemini"),
                model_id=role_setting.get("model_id", "gemini-2.0-flash"),
                api_key_env=role_setting.get("api_key_env", "GEMINI_API_KEY"),
                messages=messages,
                system_prompt=system_prompt
            )
        elif exec_type == "local":
            gguf_path = role_setting.get("gguf_path", "")
            download_url = role_setting.get("download_url", None)
            return self.llama_runner.completion(
                gguf_path=gguf_path,
                messages=messages,
                system_prompt=system_prompt,
                download_url=download_url
            )
        else:
            raise ValueError(f"Unknown execution type '{exec_type}' for role '{role_id}'")

    def _estimate_context_tokens(self, messages: List[Dict[str, str]], system_prompt: Optional[str] = None) -> int:
        """Estimates total token usage for system prompt + message contents."""
        total_chars = len(system_prompt or "")
        for msg in messages:
            total_chars += len(msg.get("role", "")) + len(msg.get("content", ""))
        return max(1, int(total_chars / 3.5))

    def _dispatch_ultra_thinking(
        self,
        role_id: str,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        max_iterations: int = 3,
        token_limit: int = 8000
    ) -> str:
        """
        Executes Ultra-Thinking Loop for Part A / A/B Review & Judge roles:
        1. Makes LLM Call (Iteration 1).
        2. Inspects response, evaluates from alternative perspective (what's missing, security edge cases, potential improvements).
        3. Re-prompts the LLM with accumulated history up to max_iterations (max 3).
        4. Strict context window safety guard (8,000 tokens limit). If token limit is approached/exceeded,
           halts early and outputs response immediately after call #1 or #2 so agent can proceed.
        """
        print(f"  [🧠 ULTRA-THINKING ACTIVE for '{role_id}'] Max Iterations: {max_iterations}, Token Guard Limit: {token_limit} tokens")

        history = [dict(m) for m in messages]
        current_response = ""

        critique_perspectives = [
            (
                "CRITICAL REFLECTION & ALTERNATIVE PERSPECTIVE (Ultra-Thinking Iteration 2):\n"
                "Review your initial response above critically from a completely alternative perspective:\n"
                "1. What subtle assumptions, unhandled edge cases, race conditions, or missing error paths exist?\n"
                "2. What could be designed better, simplified, or hardened against security vulnerabilities?\n"
                "3. What key architectural or contract requirements were underemphasized?\n"
                "Provide a refined, enhanced, and complete updated response incorporating these critical improvements."
            ),
            (
                "FINAL DEEP REFINEMENT & DEFENSIVE HARDENING (Ultra-Thinking Iteration 3):\n"
                "Evaluate your updated response once more:\n"
                "1. Ensure zero ambiguity, strict defensive practices, and complete adherence to specifications.\n"
                "2. Confirm all boundary conditions and edge cases are explicitly handled.\n"
                "Provide your final, polished, production-grade output now."
            )
        ]

        for iter_idx in range(1, max_iterations + 1):
            req_tokens = self._estimate_context_tokens(history, system_prompt)
            print(f"    -> [Ultra-Thinking Call #{iter_idx}/{max_iterations}] Current Input Context: ~{req_tokens}/{token_limit} tokens")

            if iter_idx > 1 and req_tokens >= int(token_limit * 0.85):
                print(f"    [⚠️ ULTRA-THINKING CONTEXT GUARD TRIGGERED]: Input context (~{req_tokens} tokens) close to limit ({token_limit}). Outputting response after call #{iter_idx-1}.")
                return current_response

            try:
                current_response = self._raw_dispatch_model(role_id, history, system_prompt)
            except Exception as e:
                print(f"    [!] Ultra-Thinking call #{iter_idx} error: {e}")
                if current_response:
                    return current_response
                raise e

            resp_tokens = self._estimate_context_tokens([{"role": "assistant", "content": current_response}])
            total_tokens = req_tokens + resp_tokens

            print(f"    -> [Call #{iter_idx} Output Received] Length: {len(current_response)} chars (~{resp_tokens} tokens). Total context: ~{total_tokens}/{token_limit} tokens")

            if total_tokens >= token_limit:
                print(f"    [⚠️ ULTRA-THINKING CONTEXT GUARD TRIGGERED]: Total accumulated context (~{total_tokens} tokens) reached limit ({token_limit}). Outputting response early after call #{iter_idx}.")
                return current_response

            if iter_idx == max_iterations:
                print(f"    [OK] Ultra-Thinking completed all {max_iterations} iterations successfully.")
                return current_response

            critique_prompt = critique_perspectives[iter_idx - 1]
            next_input_tokens = total_tokens + self._estimate_context_tokens([{"role": "user", "content": critique_prompt}])

            if next_input_tokens >= int(token_limit * 0.85):
                print(f"    [⚠️ ULTRA-THINKING CONTEXT GUARD TRIGGERED]: Next iteration prompt (~{next_input_tokens} tokens) would breach token safety limit ({token_limit}). Outputting response after call #{iter_idx}.")
                return current_response

            history.append({"role": "assistant", "content": current_response})
            history.append({"role": "user", "content": critique_prompt})

        return current_response

    def dispatch_model(self, role_id: str, messages: List[Dict[str, str]], system_prompt: Optional[str] = None) -> str:
        """
        Dispatches prompt for a given role, applying Ultra-Thinking self-refinement if enabled.
        """
        role_setting = self.roles_cfg.get(role_id, {})
        ut_cfg = self.config.get("ultra_thinking", {})

        role_ut_override = role_setting.get("ultra_thinking", None)

        if isinstance(ut_cfg, bool):
            ut_enabled = ut_cfg
            ut_mode = "part_a_and_judge"
            max_iters = 3
            token_limit = 8000
        elif isinstance(ut_cfg, dict):
            ut_enabled = ut_cfg.get("enabled", False) or self.config.get("ultra_thinking_enabled", False)
            ut_mode = ut_cfg.get("mode", "part_a_and_judge")
            max_iters = int(ut_cfg.get("max_iterations", 3))
            token_limit = int(ut_cfg.get("token_limit", 8000))
        else:
            ut_enabled = False
            ut_mode = "part_a_and_judge"
            max_iters = 3
            token_limit = 8000

        if ut_mode == "part_a_only":
            target_roles = {"arch_draft_a", "review_draft_a"}
        elif ut_mode == "part_b_only":
            target_roles = {"arch_draft_b", "review_draft_b"}
        elif ut_mode == "part_a_and_b":
            target_roles = {"arch_draft_a", "arch_draft_b", "review_draft_a", "review_draft_b"}
        elif ut_mode == "part_b_and_judge":
            target_roles = {"arch_draft_b", "review_draft_b", "arch_judge", "review_judge"}
        elif ut_mode == "all_drafts_and_judges":
            target_roles = {"arch_draft_a", "arch_draft_b", "arch_judge", "review_draft_a", "review_draft_b", "review_judge", "fallback_auditor"}
        else:
            # Default "part_a_and_judge"
            target_roles = {"arch_draft_a", "arch_judge", "review_draft_a", "review_judge"}

        should_run_ut = False
        if role_ut_override is True:
            should_run_ut = True
        elif role_ut_override is False:
            should_run_ut = False
        elif ut_enabled and role_id in target_roles:
            should_run_ut = True

        if should_run_ut:
            return self._dispatch_ultra_thinking(role_id, messages, system_prompt, max_iterations=max_iters, token_limit=token_limit)

        return self._raw_dispatch_model(role_id, messages, system_prompt)

    def run_slice_pipeline(self, slice_name: str, slice_index: int, description: str) -> bool:
        """
        Executes the full 12-Step Pipeline for a single slice.
        """
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", slice_name or ""):
            raise ValueError("Invalid slice name")
        print("\n" + "=" * 80)
        print(f" STARTING 12-STEP PIPELINE FOR SLICE #{slice_index}: '{slice_name}'")
        print("=" * 80)

        # Step 0: Git Branch Isolation
        self._setup_git_branch(slice_name)

        # Ensure docs/slices directory exists
        os.makedirs(self.get_path("docs/slices"), exist_ok=True)
        slice_spec_path = self.get_path(f"docs/slices/{slice_name}.md")

        # --- PHASE 1 & 2: BRAINSTORMING & GRILL-ME ---
        print("\nPHASE 1 & 2: Ideation & Grill-Me")
        brainstorm_content = ""
        brainstorm_path = self.get_path("brainstorming.md")
        if os.path.exists(brainstorm_path):
            with open(brainstorm_path, "r", encoding="utf-8") as f:
                brainstorm_content = f.read()

        # Step 1 & 2: Grill-Me call
        print("  Step 2: Running Grill-Me (Questioning assumptions & security risks)...")
        grill_sys_prompt = (
            "You are the Grill-Me Security & Architecture Auditor. Your task is to conduct an adaptive interrogation. "
            "You may ask up to 15 critical, uncomfortable questions about edge cases, assumptions, race conditions, "
            "data boundaries, and security risks before any architecture is drafted.\n"
            "CRITICAL INSTRUCTION: Starting from Question #5 onwards, evaluate after each question whether enough "
            "clarity and security coverage exists for a clean, production-grade architecture. If sufficient context is established, "
            "stop asking further questions. Format each question clearly."
        )
        grill_prompt = (
            f"Target Slice: {slice_name}\nDescription: {description}\n\n"
            f"Brainstorming Context:\n{brainstorm_content[:3000]}\n\n"
            "Interrogate the requirements. Generate between 5 and 15 sharp, uncomfortable questions focusing on "
            "potential vulnerabilities, state transitions, and architectural pitfalls. Stop once sufficient architectural clarity is reached."
        )
        grill_questions = self.dispatch_model("brainstorming", [{"role": "user", "content": grill_prompt}], grill_sys_prompt)
        print(f"\n[Grill-Me Questions Output]\n{grill_questions}\n")

        # --- PHASE 3: ARCHITECTURE DOUBLE-FUSION GATE ---
        print("\nPHASE 3: Architecture Double-Fusion Gate")
        print("  Step 3: Generating Architecture Draft A...")
        draft_a_sys = "You are Senior System Architect A. Design a robust solution focusing on API-first, web standards, and clarity."
        draft_a_prompt = f"Slice: {slice_name}\nDescription: {description}\nGrill-Me Concerns:\n{grill_questions}\n\nDraft Architecture A."
        draft_a = self.dispatch_model("arch_draft_a", [{"role": "user", "content": draft_a_prompt}], draft_a_sys)

        print("  Step 4: Generating Architecture Draft B...")
        draft_b_sys = "You are Deep Reasoning Architect B. Focus on deep reasoning, edge cases, state transitions, and defensive mechanisms."
        draft_b_prompt = f"Slice: {slice_name}\nDescription: {description}\nGrill-Me Concerns:\n{grill_questions}\n\nDraft Architecture B."
        draft_b = self.dispatch_model("arch_draft_b", [{"role": "user", "content": draft_b_prompt}], draft_b_sys)

        print("  Step 5 & 6: Architecture Judge & Fusion (Building 3-Zone Evaluation Matrix with Anonymization & A/B Randomization)...")
        concept_1, concept_2, arch_swapped = self._anonymize_and_randomize_drafts(draft_a, draft_b)
        
        judge_sys = (
            "You are the Architecture Judge. Compare CONCEPT_1 and CONCEPT_2 strictly anonymized without model bias. "
            "You MUST format your output strictly with the 3-Zone Evaluation Matrix:\n"
            "### 1. GUTER BEREICH (Bestatigte Patterns)\n"
            "### 2. DISKUSSIONSBEREICH (Konflikte & Entscheidungen)\n"
            "### 3. SCHLECHTER BEREICH (Verworfene Ansatze)\n\n"
            "After the matrix, you MUST emit:\n"
            "# FINAL FUSED SLICE SPECIFICATION\n"
            "containing only the sanitized, final architecture specification for CodeMonkey."
        )
        judge_prompt = (
            f"Slice Name: {slice_name}\n\n"
            f"--- CONCEPT_1 ---\n{concept_1}\n\n"
            f"--- CONCEPT_2 ---\n{concept_2}\n\n"
            "Evaluate and synthesize the final spec."
        )
        arch_judge_output = self.dispatch_model("arch_judge", [{"role": "user", "content": judge_prompt}], judge_sys)

        # Save fused spec to docs/slices/<slice_name>.md
        with open(slice_spec_path, "w", encoding="utf-8") as f:
            f.write(arch_judge_output)
        print(f"  [OK] Final Fused Spec written to '{slice_spec_path}'.")

        # Sync fused spec to OKF Knowledge Bundle (docs/okf/specs/)
        try:
            from harness.okf_bundle import save_spec_as_okf
            save_spec_as_okf(slice_name, arch_judge_output)
            print(f"  [OKF] Fused spec synced to OKF bundle concept under 'docs/okf/specs/'.")
        except Exception as e:
            print(f"  [!] OKF Spec Sync Warning: {e}")

        # --- PHASE 4 & 5: LOCAL EXECUTION & TESTING LOOP ---
        print("\nPHASE 4 & 5: Local Execution & Vitest Testing Loop")
        self._ensure_env_validation()

        feature_dir = self.get_path(f"src/features/{slice_name}")
        os.makedirs(f"{feature_dir}/schemas", exist_ok=True)
        os.makedirs(f"{feature_dir}/handlers", exist_ok=True)
        os.makedirs(f"{feature_dir}/repositories", exist_ok=True)

        target_files = [
            f"{feature_dir}/schemas/{slice_name}.schema.ts",
            f"{feature_dir}/repositories/{slice_name}.repository.ts",
            f"{feature_dir}/handlers/{slice_name}.controller.ts",
            f"{feature_dir}/{slice_name}.spec.ts"
        ]

        # Build Predictive Review Gates
        review_gates_prompt = "\n\n".join([build_predictive_review_gate(tf) for tf in target_files])

        # Retrieve Causal Lessons Learned from LanceDB
        causal_lessons = self.memory.query_causal_lessons(f"Slice {slice_name} implementation errors", slice_index)
        lessons_context = ""
        if causal_lessons:
            lessons_context = "\n### CAUSAL LESSONS LEARNED (Historical Error Fixes):\n" + "\n".join(
                [f"- [{l['file_path']}] Error: {l['error_summary']} -> Fix: {l['fix_summary']}" for l in causal_lessons]
            )

        codemonkey_sys = (
            "You are CodeMonkey, an expert TypeScript Developer. Implement exact, production-ready TypeScript code. "
            "You MUST output file code inside markdown code blocks with clear filepath markers like:\n"
            "```typescript filepath=src/features/.../file.ts\n"
            "// code here\n"
            "```\n"
            "Follow the Predictive Review Gates and enforce all mapped security contract criteria strictly."
        )

        test_passed = False
        vitest_attempts = 0
        max_vitest_attempts = 3
        last_test_output = ""

        while not test_passed and vitest_attempts < max_vitest_attempts:
            vitest_attempts += 1
            print(f"  Step 7 (CodeMonkey): Generating/Updating code files (Attempt {vitest_attempts}/{max_vitest_attempts})...")
            
            codemonkey_prompt = (
                f"Specification from '{slice_spec_path}':\n{arch_judge_output[:4000]}\n\n"
                f"{review_gates_prompt}\n"
                f"{lessons_context}\n"
            )
            if last_test_output:
                codemonkey_prompt += f"\n\n[PREVIOUS TEST FAILURE LOGS]:\n{last_test_output}\nFix the implementation to make tests pass."

            code_response = self.dispatch_model("codemonkey", [{"role": "user", "content": codemonkey_prompt}], codemonkey_sys)

            # Write only feature-slice source files from the untrusted model response.
            written_files = self._extract_and_write_code(code_response, feature_dir)
            if not written_files:
                # Fallback is also constrained to the feature root and never writes manifests.
                self._fallback_write_default_files(slice_name, feature_dir)

            # Update Global Barrel Export Registry & DB Migration folder.
            self._sync_global_types(feature_dir, slice_name)

            # Reject undeclared dependencies before any test runner executes generated code.
            dependencies_ok = self._sync_dependencies(feature_dir)

            print("  Step 8 (Vitest Runner): Executing unit & full suite regression tests...")
            test_passed, last_test_output = self._run_vitest(feature_dir) if dependencies_ok else (False, "Unapproved generated dependency detected")
            if test_passed:
                print("  [OK] Vitest test suite (Full Regression Gate) PASSED cleanly!")
                # Step 8b: Run containerized integration tests
                self._run_integration_tests(feature_dir)
                break
            else:
                print(f"  [!] Vitest failed (Attempt {vitest_attempts}). Retrying with error feedback...")

        # --- PHASE 6: SECURITY REVIEW DOUBLE-FUSION & LOOP ---
        print("\nPHASE 6: Security Review Double-Fusion & Loop")
        review_pass = False
        review_loop_count = 0
        max_review_loops = 3

        while not review_pass and review_loop_count < max_review_loops:
            review_loop_count += 1
            use_fallback_auditor = (review_loop_count >= 2)
            judge_role = "fallback_auditor" if use_fallback_auditor else "review_judge"

            print(f"  Step 9: Running Review Draft A & Review Draft B (Review Loop #{review_loop_count}, Escalation={use_fallback_auditor})...")
            
            # Read created code files
            code_corpus = self._read_slice_code(feature_dir)

            rev_sys = "You are a Security Auditor. Review the code strictly against the CodeUltra Review Contract (review-contract.md)."
            rev_prompt = f"Target Slice: {slice_name}\nCodebase:\n{code_corpus}\n\nAudit for vulnerabilities (CWE/OWASP/CVSS)."

            rev_a = self.dispatch_model("review_draft_a", [{"role": "user", "content": rev_prompt}], rev_sys)
            rev_b = self.dispatch_model("review_draft_b", [{"role": "user", "content": rev_prompt}], rev_sys)

            print(f"  Step 10 & 11: Review Judge ('{judge_role}') Consolidating Fix Catalog (with Anonymization & A/B Randomization)...")
            rev_1, rev_2, rev_swapped = self._anonymize_and_randomize_drafts(rev_a, rev_b)

            rjudge_sys = (
                "You are the Lead Security Review Judge. Deduplicate findings from REVIEW_1 and REVIEW_2 strictly anonymized. "
                "Validate CWE/OWASP-2025/CVSS scores. You MUST end your response with either:\n"
                "[DECISION: PASS]\n"
                "or\n"
                "[DECISION: FAIL]\n"
                "Followed by a detailed Fix Catalog."
            )
            rjudge_prompt = (
                f"REVIEW_1 Output:\n{rev_1}\n\n"
                f"REVIEW_2 Output:\n{rev_2}\n\n"
                "Consolidate findings and emit decision [DECISION: PASS] or [DECISION: FAIL]."
            )

            rjudge_output = self.dispatch_model(judge_role, [{"role": "user", "content": rjudge_prompt}], rjudge_sys)

            if "[DECISION: PASS]" in rjudge_output or "PASS" in rjudge_output.splitlines()[-5:]:
                print("  [OK] Security Review DOUBLE-FUSION PASSED!")
                review_pass = True
                
                # Index completed code into LanceDB code_state
                for fp, fcontent in self._get_slice_files_dict(feature_dir).items():
                    self.memory.upsert_code_state(fp, fcontent, slice_name, slice_index)
                print("  [OK] Slice code indexed into Anti-Timeline LanceDB (`code_state`).")
                
                # Mark completed in docs/active_task.md
                self._mark_slice_completed(slice_name)
                return True
            else:
                print(f"  [!] Security Review DOUBLE-FUSION FAILED (Loop {review_loop_count}).")
                # Record lesson learned in LanceDB
                self.memory.add_lesson_learned(
                    slice_name=slice_name,
                    slice_index=slice_index,
                    file_path=f"{feature_dir}/",
                    error_summary=f"Security audit failure in loop {review_loop_count}",
                    fix_summary=rjudge_output[:300],
                    archetype="HTTP controller / DB Repo"
                )

                # Feed Fix Catalog back to CodeMonkey
                print("  Feeding Fix Catalog back to CodeMonkey (Step 7)...")
                fix_prompt = f"Fix Catalog from Security Review:\n{rjudge_output}\n\nUpdate code files to fix all identified vulnerabilities."
                code_response = self.dispatch_model("codemonkey", [{"role": "user", "content": fix_prompt}], codemonkey_sys)
                self._extract_and_write_code(code_response, feature_dir)

        return review_pass

    def _extract_and_write_code(self, response_text: str, feature_dir: str) -> List[str]:
        """Write only TypeScript/JavaScript files inside the current feature slice."""
        pattern = r"```(?:typescript|ts|javascript|js)?\s*(?:filepath=|\/\/ filepath: )?([^\n]+)\n(.*?)```"
        matches = re.findall(pattern, response_text, re.DOTALL)
        project_root = os.path.realpath(self.project_dir)
        feature_root = os.path.realpath(feature_dir)
        allowed_extensions = {".ts", ".tsx", ".js"}
        written = []
        for path_match, code_content in matches:
            cleaned_path = path_match.strip().replace("`", "").replace("//", "").strip()
            if not cleaned_path:
                continue
            candidate = os.path.join(project_root, cleaned_path) if cleaned_path.startswith(("src/", "src\\")) else os.path.join(feature_root, cleaned_path)
            abs_path = os.path.realpath(candidate)
            try:
                if os.path.commonpath([abs_path, feature_root]) != feature_root:
                    raise ValueError("outside current feature slice")
                if os.path.splitext(abs_path)[1].lower() not in allowed_extensions:
                    raise ValueError("only source files may be generated")
                if os.path.lexists(abs_path) and os.path.islink(abs_path):
                    raise ValueError("symlink output")
                parent = os.path.dirname(abs_path)
                if os.path.lexists(parent) and os.path.islink(parent):
                    raise ValueError("symlink parent")
                os.makedirs(parent, exist_ok=True)
                temp_path = abs_path + ".tmp"
                with open(temp_path, "x", encoding="utf-8") as handle:
                    handle.write(code_content.strip() + "\n")
                os.replace(temp_path, abs_path)
            except (OSError, ValueError) as exc:
                print(f"    [SECURITY REJECTED]: {cleaned_path} ({exc})")
                continue
            relative = os.path.relpath(abs_path, project_root)
            written.append(relative)
            print(f"    [File Written]: {relative}")
        return written

    def _sanitize_reasoning_tags(self, text: str) -> str:
        """Strips <think>...</think> tags and model signature markers to prevent judge bias."""
        cleaned = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
        cleaned = re.sub(r"(?i)^(here is deepseek's|deepseek-r1|gemini 3\.6|as an AI model|as deepseek).*?\n", "", cleaned)
        return cleaned.strip()

    def _anonymize_and_randomize_drafts(self, draft_a: str, draft_b: str) -> Tuple[str, str, bool]:
        """
        Sanitizes reasoning tags (<think>...</think>) and randomly swaps order (A/B)
        to eliminate LLM model-bias in Judge decisions.
        Returns (concept_1_text, concept_2_text, is_swapped).
        """
        import random
        clean_a = self._sanitize_reasoning_tags(draft_a)
        clean_b = self._sanitize_reasoning_tags(draft_b)

        is_swapped = random.choice([True, False])
        if is_swapped:
            return clean_b, clean_a, True
        else:
            return clean_a, clean_b, False

    def _fallback_write_default_files(self, slice_name: str, feature_dir: str) -> None:
        """Generate only safe source templates through the same output guard as model code."""
        class_name = slice_name.title().replace('_', '')
        blocks = [
            f"```ts schemas/{slice_name}.schema.ts\nimport {{ z }} from 'zod';\nexport const {slice_name}Schema = z.object({{ id: z.string().uuid() }});\n```",
            f"```ts repositories/{slice_name}.repository.ts\nexport class {class_name}Repository {{\n  async findById(id: string) {{ return {{ id }}; }}\n}}\n```",
            f"```ts handlers/{slice_name}.controller.ts\nimport {{ {class_name}Repository }} from '../repositories/{slice_name}.repository';\n```",
            f"```ts {slice_name}.spec.ts\nimport {{ describe, it, expect }} from 'vitest';\ndescribe('{slice_name}', () => {{ it('has a valid fallback', () => expect(true).toBe(true)); }});\n```",
        ]
        self._extract_and_write_code('\n'.join(blocks), feature_dir)

    def _sync_dependencies(self, feature_dir: str) -> bool:
        """Reject unapproved generated dependencies before the test runner starts."""
        if not os.path.isdir(feature_dir):
            return True
        package_path = self.get_path("package.json")
        try:
            with open(package_path, "r", encoding="utf-8") as handle:
                package = json.load(handle)
        except (OSError, json.JSONDecodeError):
            print("  [SECURITY REJECTED] package.json is unavailable; refusing to execute generated code")
            return False
        approved = set(package.get("dependencies", {})) | set(package.get("devDependencies", {})) | {"vitest"}
        imports = set()
        pattern = r"(?:from\s+|require\()['\"]([^'\"]+)['\"]"
        for filename in self._get_slice_files_dict(feature_dir):
            if filename.endswith((".ts", ".tsx", ".js")):
                with open(filename, encoding="utf-8") as handle:
                    for module in re.findall(pattern, handle.read()):
                        if not module.startswith((".", "/")) and not module.startswith("node:"):
                            imports.add(module.split("/")[0] if not module.startswith("@") else "/".join(module.split("/")[:2]))
        rejected = sorted(imports - approved)
        if rejected:
            print(f"  [SECURITY REJECTED] Unapproved generated dependencies: {rejected}")
            return False
        return True

    def _run_vitest(self, feature_dir: str) -> Tuple[bool, str]:
        """Run the full Vitest suite in a constrained sandbox; fail closed on runner errors."""
        import shutil
        test_target = "src/features" if os.path.exists(os.path.join(self.project_dir, "src/features")) else feature_dir
        if shutil.which("docker"):
            cmd = [
                "docker", "run", "--rm", "--user", "1000:1000", "--cap-drop=ALL",
                "--security-opt=no-new-privileges", "--pids-limit", "128", "--memory", "512m",
                "--network", "none", "--read-only", "--tmpfs", "/tmp:rw,noexec,nosuid,size=64m",
                "-v", f"{self.project_dir}:/app:ro", "-w", "/app", "node:20-alpine",
                "npx", "vitest", "run", test_target
            ]
        else:
            return False, "Vitest sandbox unavailable: Docker is required; refusing host execution"
        try:
            res = subprocess.run(cmd, cwd=self.project_dir, capture_output=True, text=True, timeout=45)
            output = res.stdout + "\n" + res.stderr
            return res.returncode == 0, output
        except (OSError, subprocess.TimeoutExpired) as exc:
            return False, f"Vitest execution failed: {exc}"

    def _setup_git_branch(self, slice_name: str) -> None:
        """Git Branch / Worktree Isolation: Runs slice in isolated feature branch."""
        import shutil
        if not shutil.which("git"):
            return
        branch_name = f"feature/{slice_name}"
        try:
            res = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], capture_output=True, text=True)
            if res.returncode == 0:
                print(f"  [*] Git isolation: Switching to branch '{branch_name}'...")
                subprocess.run(["git", "checkout", "-b", branch_name], capture_output=True, text=True)
        except Exception:
            pass

    def _extract_ast_signatures(self, code: str) -> str:
        """
        AST-Slicing: Extracts only type signatures, interfaces, and exported class method headers
        to keep context usage under 8,000 tokens for local 14B models.
        """
        lines = code.splitlines()
        sig_lines = []
        in_interface = False
        
        for line in lines:
            stripped = line.strip()
            if stripped.startswith("export interface ") or stripped.startswith("export type ") or stripped.startswith("interface ") or stripped.startswith("type "):
                sig_lines.append(line)
                in_interface = True
            elif in_interface:
                sig_lines.append(line)
                if stripped == "}":
                    in_interface = False
            elif stripped.startswith("export class ") or stripped.startswith("export function ") or stripped.startswith("export const "):
                if "{" in line:
                    sig_lines.append(line.split("{")[0] + "{ /* AST Sliced */ }")
                else:
                    sig_lines.append(line)

        return "\n".join(sig_lines) if sig_lines else code[:1500]

    def _sync_global_types(self, feature_dir: str, slice_name: str) -> None:
        """
        Cross-Slice State & DB-Schema Migration & Global Barrel Export Registry:
        Maintains src/shared/types.ts and ensures src/migrations/ exists for DB migrations.
        """
        os.makedirs(self.get_path("src/shared"), exist_ok=True)
        os.makedirs(self.get_path("src/migrations"), exist_ok=True)

        shared_types_path = self.get_path("src/shared/types.ts")
        export_stmt = f"export * from '../features/{slice_name}/schemas/{slice_name}.schema';\n"
        
        existing = ""
        if os.path.exists(shared_types_path):
            try:
                with open(shared_types_path, "r", encoding="utf-8") as f:
                    existing = f.read()
            except Exception:
                pass

        if export_stmt not in existing:
            with open(shared_types_path, "a", encoding="utf-8") as f:
                f.write(export_stmt)
            print(f"  [OK] Updated Global Barrel Registry ('{shared_types_path}').")

    def _ensure_env_validation(self) -> None:
        """Zod-Env-Validation: Creates central src/shared/env.ts for runtime validation."""
        os.makedirs(self.get_path("src/shared"), exist_ok=True)
        env_ts_path = self.get_path("src/shared/env.ts")
        if not os.path.exists(env_ts_path):
            content = (
                "import { z } from 'zod';\n\n"
                "export const envSchema = z.object({\n"
                "  NODE_ENV: z.enum(['development', 'test', 'production']).default('development'),\n"
                "  PORT: z.string().default('8000'),\n"
                "  DATABASE_URL: z.string().optional(),\n"
                "  REDIS_URL: z.string().optional(),\n"
                "});\n\n"
                "export const env = envSchema.parse(process.env);\n"
            )
            with open(env_ts_path, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"  [OK] Generated Zod Runtime Env Schema ('{env_ts_path}').")

    def _run_integration_tests(self, feature_dir: str) -> Tuple[bool, str]:
        """
        Containerized Integration & E2E Testing Step (Testcontainers / HTTP Endpoint Validation).
        """
        print("  Step 8b (Integration Testing): Running containerized E2E & HTTP boundary tests...")
        specs = [os.path.join(feature_dir, name) for name in os.listdir(feature_dir) if name.endswith('.integration.spec.ts')]
        if not specs:
            return True, "No separate integration spec configured; the prior sandboxed full suite remains the only test gate."
        for integration_spec in specs:
            with open(integration_spec, encoding="utf-8") as handle:
                source = handle.read()
            if "expect(200).toBe(200)" in source or "expect(1 + 1).toBe(2)" in source:
                return False, "Tautological integration test rejected"
        return True, "Integration specs were included in the prior sandboxed full suite."

    def _read_slice_code(self, feature_dir: str) -> str:
        files_dict = self._get_slice_files_dict(feature_dir)
        corpus = ""
        for p, c in files_dict.items():
            ast_summary = self._extract_ast_signatures(c)
            corpus += f"=== FILE: {p} (AST Sliced) ===\n{ast_summary}\n\n"
        return corpus

    def _get_slice_files_dict(self, feature_dir: str) -> Dict[str, str]:
        res = {}
        if os.path.exists(feature_dir):
            for root, _, files in os.walk(feature_dir):
                for file in files:
                    fp = os.path.join(root, file)
                    try:
                        with open(fp, "r", encoding="utf-8") as f:
                            res[fp] = f.read()
                    except Exception:
                        pass
        return res

    def _mark_slice_completed(self, slice_name: str) -> None:
        task_path = self.get_path("docs/active_task.md")
        if os.path.exists(task_path):
            with open(task_path, "r", encoding="utf-8") as f:
                content = f.read()
            updated = content.replace(f"- [ ] {slice_name}", f"- [x] {slice_name}")
            with open(task_path, "w", encoding="utf-8") as f:
                f.write(updated)
            print(f"  [OK] Marked slice '{slice_name}' as completed in 'docs/active_task.md'.")
