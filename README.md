# MODEL FUSION — Agent Harness v1.0

> **Enterprise Software Manufacturing Powered by Vertical Slice Architecture (VSA), Dual-Model Fusion & Hardened CodeUltra Security Contracts.**

---
## Table of Contents

1. [Overview & Core Concept](#overview--core-concept)
2. [The 12-Step Dual-Fusion Workflow](#the-12-step-dual-fusion-workflow)
3. [Key Features & Architecture](#key-features--architektur)
   - [Adaptive Grill-Me AI Security Auditor](#adaptive-grill-me-ai-security-auditor-5-15-questions)
   - [Perplexity Sonar Live Threat Research & Contract Audit](#perplexity-sonar-live-threat-research--contract-audit)
   - [3-Zone Architecture Evaluation Matrix](#3-zone-architecture-evaluation-matrix)
   - [Hugging Face GGUF Model Auto-Downloader](#hugging-face-gguf-model-auto-downloader)
   - [Anti-Timeline Vector Memory (LanceDB)](#anti-timeline-vector-memory-lancedb)
   - [Multilingual LLM Response Control](#multilingual-llm-response-control-english--deutsch)
   - [Ultra-Thinking Mode](#ultra-thinking-mode-multi-perspective-self-refinement--context-guard)
   - [GPU Locking Queue & Concurrency Manager](#gpu-locking-queue--concurrency-manager)
4. [Security Architecture & CodeUltra Contracts](#security-architecture--codeultra-contracts)
5. [Model Library & Multi-Provider Ecosystem](#model-library--multi-provider-ecosystem)
6. [Hardware, VRAM & Execution Strategy](#hardware-vram--execution-strategy)
7. [Installation & Quickstart](#installation--quickstart)
8. [Web Command Center Dashboard & REST API](#web-command-center-dashboard--rest-api)
9. [Project Structure](#project-structure)
10. [License](#license)

---

## Overview & Core Concept

**Model Fusion** bridges high-tier cloud frontier models (Google Gemini 3.6 Flash, OpenAI GPT-5.6, Anthropic Claude 5, Devstral 2, Kimi k3, GLM 5.2, Perplexity Sonar) and fast local VRAM models (llama.cpp hosting DeepSeek-R1-14B and Qwen 2.5 Coder 14B) into an **automated, enterprise-grade software engineering harness**.

By combining **Dual Architectural Drafts**, **3-Zone Evaluation Matrices**, **Adaptive Grill-Me Interrogations (5–15 questions)**, **Perplexity Sonar Live Threat Intelligence**, and deterministically derived **CodeUltra Security Review Contracts**, Model Fusion systematically eliminates LLM blind spots, subjective security assumptions, and hallucinated code patterns.

---

## The 12-Step Dual-Fusion Workflow

Every feature slice (Use-Case) follows a strict 12-phase automated pipeline with Git branch isolation:

```text
┌──────────────────────────────────────────────────────────────────────────────────┐
│ PHASE 1 & 2: BRAINSTORMING & ADAPTIVE GRILL-ME                                   │
│ 1. Brainstorming: Open ideation dialogue between developer & AI.                 │
│ 2. Grill-Me (Gemini 3.6 Flash): Adaptive auditor asks up to 15 questions.        │
│    -> Automatically evaluates from question #5 if context is sufficient.         │
└────────────────────────────────────────┬─────────────────────────────────────────┘
                                         │
                                         ▼
┌──────────────────────────────────────────────────────────────────────────────────┐
│ PHASE 3: ARCHITECTURE DUAL-FUSION                                                │
│ 3. Draft A (Gemini 3.6 Flash): Web standards, API-first design, broad knowledge. │
│ 4. Draft B (DeepSeek-R1-14B): Deep reasoning in <think> mode, edge-case coverage.│
│ 5. Judge (Gemini 3.6 Flash): Synthesizes an anonymized 3-Zone Matrix.            │
│ 6. Fusion: Merges [Good Zone] & [Discussion Zone] into a unified Spec Markdown.  │
└────────────────────────────────────────┬─────────────────────────────────────────┘
                                         │
                                         ▼
┌──────────────────────────────────────────────────────────────────────────────────┐
│ PHASE 4 & 5: LOCAL CODE IMPLEMENTATION & VITEST EXECUTION                         │
│ 7. CodeMonkey (Qwen 2.5 Coder 14B via llama.cpp): Codes according to Fused Spec.  │
│ 8. Vitest Engineer: Executes unit & security tests in a Docker sandbox.         │
└────────────────────────────────────────┬─────────────────────────────────────────┘
                                         │
                                         ▼
┌──────────────────────────────────────────────────────────────────────────────────┐
│ PHASE 6 & LOOP: REVIEW FUSION & FALLBACK ESCALATION                              │
│ 9. Review A (Gemini) & Review B (DeepSeek): Audit code independently.            │
│ 10. Review Judge: Deduplicates findings, verifies CWE / OWASP / CVSS metrics.   │
│ 11. Review Fusion: Produces a SINGLE consolidated Fix-Catalog for CodeMonkey.    │
│ 12. Fallback Escalation: Claude Sonnet takes over as referee from attempt #2.    │
│ Post-Phase: Persists lessons to LanceDB & merges Git branch to main.             │
└────────────────────────────────────────┬─────────────────────────────────────────┘
```

---

## Key Features & Architecture

### Adaptive Grill-Me AI Security Auditor (5–15 Questions)
- Asks up to **15 critical questions** covering edge cases, architectural assumptions, race conditions, and boundary validations.
- **Dynamic Auto-Stop Evaluation:** Starting at question #5, the auditor evaluates after each question whether sufficient clarity exists. If enough context is collected, the interrogation stops automatically.

### Perplexity Sonar Live Threat Research & Contract Audit
- Powered by Perplexity Sonar models (`sonar-deep-research`, `sonar-reasoning`, `sonar`) via OpenRouter integration.
- Performs real-time web research to scan for emerging 2025/2026 CVEs, zero-day vulnerabilities, and OWASP updates.
- **Automated Contract Evaluation:** Compares live threat research against [`review-contract.md`](review-contract.md), generates Markdown diff proposals, and allows 1-click updates to `review-contract.md` and LanceDB memory.

### 3-Zone Architecture Evaluation Matrix
Rather than generating code blindly, the Judge synthesizes Draft A and Draft B into a structured matrix:
- **1. GOOD ZONE:** Validated best practices & security design patterns.
- **2. DISCUSSION ZONE:** Architectural trade-offs & justified decisions (e.g., Redis vs In-Memory rate limiting).
- **3. BAD ZONE:** Rejected unsafe patterns accompanied by CWE/OWASP justifications.

### Hugging Face GGUF Model Auto-Downloader
- Integrated Hugging Face GGUF model downloader directly accessible via the Hardware tab or REST API.
- Accepts Hugging Face GGUF URLs or short repository handles (e.g., `bartowski/Llama-3.2-3B-Instruct-GGUF/Llama-3.2-3B-Instruct-Q4_K_M.gguf`).
- Real-time progress tracking with percentage, download speed (MB/s), and total size metrics. Automatically registers downloaded `.gguf` files into local model dropdowns.

### Anti-Timeline Vector Memory (LanceDB)
Keeps total prompt context strictly below **8,000 tokens**:
- `code_state` (Upsert Mode): Stores only the latest vector segment per file to eliminate duplicate context.
- `lessons_learned` (Append-Only Mode): Stores anonymized security lessons learned from failing review cycles.
- **Causal Metadata Filter:** Queries filter strictly using `updated_at_slice <= current_slice` (preventing future code leakage).

### Multilingual LLM Response Control (English / Deutsch)
- Global header toggle (`LLM Response Language: English | Deutsch`, Default: English).
- Automatically injects language directives into system prompts across all 10 pipeline roles (`[LANGUAGE DIRECTIVE]: Respond strictly in English` / `Antworte strikt auf Deutsch`).

### Ultra-Thinking Mode (Multi-Perspective Self-Refinement & Context Guard)
- **Multi-Turn Critique Loop:** Optional self-refinement mode for Part A drafts (`arch_draft_a`, `review_draft_a`) and Judge roles (`arch_judge`, `review_judge`).
- **Alternative Perspective Re-Interrogation:** The LLM receives its previous thinking/output, examines it critically from alternative architectural and defensive security angles (identifying edge cases, hidden assumptions, race conditions, missing error handlers), and refines the draft up to 3 LLM calls before passing it forward.
- **Automated 8,000 Token Context Window Safety Guard:** Continuously tracks accumulated input prompt and generated output tokens. If the context window limit (default: 8,000 tokens) is reached after Call #1 or #2, the engine halts early and returns the current response immediately so the pipeline proceeds without running out of context.

### GPU Locking Queue & Concurrency Manager
- **Parallel Cloud Dispatching:** Executes concurrent Cloud API calls (Gemini, Claude, OpenRouter) asynchronously without blocking execution.
- **Local GPU Mutex Lock:** Enforces a single-process GPU lock for local `llama.cpp` model loads to prevent VRAM memory fragmentation or allocation collisions when multiple jobs run simultaneously.
- **Real-Time Terminal Queue Status:** Displays active parallel cloud jobs alongside `llama.cpp` lock state (`🔒 BUSY` / `🟢 IDLE`) in the live dashboard terminal logs.

---

## Security Architecture & CodeUltra Contracts

The system enforces the **"Derive, Don't Recall"** security principle as specified in [`review-contract.md`](review-contract.md):

| File Path / Archetype | Mandatory Core Criteria | Mandatory Full Criteria |
| --- | --- | --- |
| **HTTP Controller / Route Handler** | `C-AC` (IDOR), `C-INJ` (SQLi/XSS), `C-VAL` (Zod Boundary), `C-CFG` | `F-EXC` (Leaks), `F-MASS`, `F-RED`, `F-DOS` (Rate Limits) |
| **DB Repository / DAO Layer** | `C-INJ` (Parameterized Queries), `C-AC` (Ownership in Query) | `F-TOC` (TOCTOU / Race Conditions) |
| **Auth / Session / Token Module** | `C-AUTH` (Token Handling), `C-AC`, `C-CFG` | `F-CRY` (Argon2/AES-GCM), `F-INT` (JWT), `F-DES` |
| **LLM / Agent Orchestration** | `C-AC`, `C-VAL` | `F-LLM` (LLM01–10), `F-ASI` (ASI01–10), `F-CMP` (EU AI Act) |

### Hardened Application Security (Security Score 10/10)
- **Local Secret Vault (`crypto_vault.py`):** API keys are encrypted locally using **AES-256-CTR + HMAC-SHA256 (Encrypt-then-MAC)** stored in `.harness_secrets.enc` with `.master.key` secured under `chmod 0600`.
- **Zero Secret Exposure & Key Deletion:** `GET /api/keys` returns masked strings only (`sk-or-v1-...abcd`), never exposing raw plaintext keys across HTTP. Supports 1-click key deletion (`DELETE /api/keys`).
- **CSRF & Origin Protection:** Strict Origin/Referer verification (`localhost` / `127.0.0.1` restriction) and process-specific 256-Bit `X-CSRF-Token` headers for mutating POST and DELETE endpoints.
- **SSRF Safety Guard (`is_safe_url`):** Validates HTTP/HTTPS schemes and resolves IPv4/IPv6 addresses to block requests to loopback, private RFC1918 ranges, or cloud metadata endpoints.
- **In-Memory Rate Limiting (CWE-400 / F-DOS):** Sliding-window rate limiter restricting POST/DELETE requests (max 30 requests per 10 seconds).
- **Agentic Docker Sandboxing (OWASP ASI05):** Test runners execute inside isolated, unprivileged Docker containers (`node:20-alpine`) with strict network isolation.
- **Path Traversal Protection (CWE-22):** Strict regex validation (`validate_slice_name`) and absolute path checks prevent directory traversal.

---

## Model Library & Multi-Provider Ecosystem

Model Fusion supports flexible assignment of Cloud APIs and Local GGUF models across **10 distinct pipeline roles**:

- **OpenRouter Thinking & Cloud Models:** `thinkingmachines/inkling`, `perplexity/sonar-deep-research`, `perplexity/sonar-reasoning`, `perplexity/sonar`, `google/gemini-3.6-flash-thinking`, `anthropic/claude-5-sonnet-thinking`
- **Google Gemini (Thinking & Native):** `gemini-3.6-flash`, `gemini-3.5-flash-lite`, `gemini-2.0-flash`, `gemini-1.5-pro`
- **OpenAI (GPT-5.6 & o-Series):** `gpt-5.6-sol`, `gpt-5.6-terra`, `gpt-5.6-luna`, `gpt-4o`, `o3-mini`
- **Anthropic Claude:** `claude-5-sonnet`, `claude-4.5-haiku`, `claude-5-opus`, `fable-5`
- **Mistral AI:** `mistral-4-small`, `devstral-2`, `codestral`
- **Moonshot, Zhipu, Laguna & MiniMax:** `kimi-k3`, `glm-5.2`, `laguna-s-2.1`, `laguna-xs-2.1`, `minimax-m3`
- **RunPod Hosted Models:** Custom Ollama/vLLM endpoints hosted on RunPod Serverless or Dedicated GPU Pods.
- **🇪🇺 DSGVO Cloud Providers (EU Datacenters):**
  - **Nebius AI Studio:** High-performance EU inference endpoints & GPU Cloud (Netherlands & Finland datacenters).
  - **Scaleway Generative AI:** European Cloud endpoints & GPU instances (Paris, Amsterdam, Warsaw datacenters).
  - **Genesis Cloud:** Green GPU Cloud Provider headquartered in Germany (EU & Iceland datacenters, 100% green energy).
- **Local GGUF Models (llama.cpp):** `deepseek-r1-14b.gguf`, `qwen2.5-coder-14b.gguf`, `llama-3.1-8b-instruct.gguf`, or any custom `.gguf` file downloaded via the Hugging Face manager.

---

## Hardware, VRAM & Execution Strategy

Model Fusion provides fine-grained control over GPU hardware and execution modes:

- **GPU Targeting:** Binds directly to high-performance GPUs (e.g., **AMD Radeon RX 9060 XT** / NVIDIA GPUs) using `HIP_VISIBLE_DEVICES=0` and `ROCR_VISIBLE_DEVICES=0`.
- **Dynamic VRAM Hot-Swapping:** Switches GGUF models in ~2 seconds by unloading the existing model from VRAM before loading the next.
- **Zero-Swap Optimization:** Shared model configurations (e.g., using the same model for Draft A and Judge) incur 0 seconds delay as the model remains resident in VRAM.
- **Execution Strategy Modes:**
  - **Local-First (Default):** 100% local execution using VRAM hot-swapping (0€ cloud API cost).
  - **Hybrid Cloud Routing:** Offloads secondary reasoning drafts (Draft B, Review B) to cloud APIs or RunPod endpoints when GPU VRAM is constrained.

---

## Installation & Quickstart

### Prerequisites
- Python 3.10+
- Node.js v18+ (for Vitest execution)
- `llama-server` / `llama.cpp` (optional for local GGUF models)
- Docker (optional for isolated container sandboxing)

### 1. Clone & Setup Repository
```bash
git clone https://github.com/your-org/model-fusion.git
cd model-fusion
```

### 2. Docker Container Deployment (v0.1)

Run Model Fusion inside Docker container:
```bash
# Using Docker Compose (Recommended)
docker compose up -d

# Or using the included launcher script
./docker-run.sh

# Or build and run directly via Docker CLI
docker build -t model-fusion:0.1 .
docker run -d -p 8000:8000 --name model-fusion-app model-fusion:0.1
```

### 3. CLI Commands & Parameters

| CLI Flag | Description |
| --- | --- |
| `python master_harness.py --setup` | Interactive CLI setup wizard for API keys and role mappings |
| `python master_harness.py --web [--port 8000]` | Starts the Web Command Center Dashboard & REST API server |
| `python master_harness.py --slice <name>` | Runs the 12-step pipeline for a single specified slice |
| `python master_harness.py --all` | Sequentially processes all open slices in `docs/active_task.md` |
| `python master_harness.py --non-interactive` | Executes setup in default non-interactive mode |
| `python master_harness.py --reset-config` | Deletes `.harness_config.json` and resets system settings |

---

## Web Command Center Dashboard & REST API

Launch the Web Dashboard:
```bash
python master_harness.py --web --port 8000
```
Then open your browser at **http://localhost:8000**.

### Dashboard Interface (9 Tab Panes)
1. **12-Step Pipeline:** Live workflow visualization, phase cards, and Master Harness terminal console output.
2. **VSA Slice Manager:** Parse `docs/active_task.md`, toggle slice completion states, create new slices via modal, and trigger runs.
3. **3-Zone Matrix Spec:** Interactive side-by-side matrix viewer (Good, Discussion, Bad) and generated specification Markdown preview.
4. **CodeUltra Contracts:** Predictive Review Gate Simulator for file classification and security contract rules catalog.
5. **Hardware & Engines:** Live VRAM memory monitor, VRAM Swap Strategy selector, Hugging Face GGUF Auto-Downloader, and 10 role model configuration grid with Ultra-Thinking toggles.
6. **LanceDB Memory:** Inspector for `code_state` (Upsert mode) and `lessons_learned` (Append-only mode) tables and context hygiene statistics.
7. **Grill-Me Auditor:** Interactive security interrogation wizard triggering Gemini 3.6 Flash.
8. **Sonar Threat Research:** Perplexity Sonar web research engine and automated `review-contract.md` audit studio.
9. **API Keys & Settings:** Encrypted local vault key management with key deletion and live API testing for OpenRouter, Gemini, OpenAI, Claude, Mistral, Moonshot, RunPod, Nebius, Scaleway, and Genesis Cloud.

### REST API Reference

#### GET Endpoints
- `GET /api/csrf` – Returns process-bound 256-Bit CSRF token.
- `GET /api/status` – Returns system status, VRAM usage metrics, slice progress, and active harness state.
- `GET /api/slices` – Returns list of active VSA slices from `docs/active_task.md`.
- `GET /api/slice_spec?name=<slice_name>` – Returns content of the generated specification file or live preview.
- `GET /api/config` – Returns active role-to-model configuration.
- `GET /api/keys` – Returns secret vault status (masked keys only, zero plaintext exposure).
- `GET /api/archetypes` – Returns archetype classification rules and CodeUltra security criteria.
- `GET /api/logs` – Streams real-time execution logs from the Master Harness terminal.
- `GET /api/models` – Returns available local `.gguf` files and model presets grouped by provider.
- `GET /api/models/download_status` – Returns real-time Hugging Face download progress metrics.
- `GET /api/lancedb` – Returns LanceDB vector memory tables and context hygiene metrics.

#### POST Endpoints (CSRF & Origin Protected)
- `POST /api/slices/toggle` – Toggles slice completion state (Open / Completed).
- `POST /api/slices/add` – Adds a new slice entry to `docs/active_task.md`.
- `POST /api/classify_file` – Simulates archetype classification and generates predictive review gates.
- `POST /api/config` – Saves updated role configuration to `.harness_config.json`.
- `POST /api/keys` – Encrypts and saves API keys via AES-256-CTR + HMAC to `.harness_secrets.enc`.
- `POST /api/test_key` – Validates API keys live against provider endpoints with SSRF safety checks.
- `POST /api/run` – Launches background pipeline execution for a single slice or all open slices.
- `POST /api/grill_me` – Triggers Gemini 3.6 Flash adaptive security interrogation.
- `POST /api/models/download` – Initiates asynchronous Hugging Face GGUF model download.
- `POST /api/research_threats` – Executes Perplexity Sonar web research and LLM contract evaluation.
- `POST /api/apply_contract_update` – Appends proposed threat intelligence rules to `review-contract.md` and LanceDB.

#### DELETE Endpoints (CSRF & Origin Protected)
- `DELETE /api/keys` – Securely deletes an API key or provider endpoint URL from `.harness_secrets.enc`.

---

## Project Structure

```text
Model Fusion/
├── master_harness.py      # Master CLI & Orchestration entry point (--slice, --all, --web, --setup)
├── server.py              # Hardened REST API backend server & static web host
├── review-contract.md     # Single Source of Truth for CodeUltra Security Contracts
├── brainstorming.md       # Open ideation & notes file for Phase 1
├── .harness_config.json   # Dynamic role & pipeline model mapping configuration
├── .harness_secrets.enc   # AES-256-CTR + HMAC encrypted secret vault for API keys
├── .master.key            # Local cryptographic master key (chmod 0600)
├── .lancedb/              # LanceDB Anti-Timeline vector memory database
├── harness/
│   ├── archetypes.py      # Archetype classifier & predictive review gate generator
│   ├── config.py          # Configuration manager & CLI setup wizard
│   ├── crypto_vault.py    # Authenticated AES-256-CTR + HMAC secret vault
│   ├── lancedb_memory.py  # Anti-Timeline vector memory with causal filtering
│   ├── llama_runner.py    # llama-server lifecycle manager & GPU targeting (RX 9060 XT)
│   ├── pipeline.py        # 12-Step pipeline orchestrator & Docker sandbox manager
│   └── router.py          # Unified Cloud API dispatcher (Gemini, Anthropic, OpenAI, OpenRouter)
├── docs/
│   ├── active_task.md     # Active VSA feature slices queue
│   └── slices/            # Generated fused slice specifications
└── web/                   # Web Command Center Single Page Application
    ├── index.html         # Main dashboard HTML structure & tabs
    ├── css/styles.css     # Glassmorphism & Cyber-Enterprise design system
    └── js/app.js          # SPA frontend logic & live API controller
```

---

## License

This project is licensed under the **MIT License**.
