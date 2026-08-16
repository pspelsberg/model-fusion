# MODEL FUSION — Agent Harness v1.0

> **Enterprise Software Manufacturing Powered by Vertical Slice Architecture (VSA), Dual-Model Fusion & Hardened CodeUltra Security Contracts.**

---
## Table of Contents

1. [Overview & Core Concept](#overview--core-concept)
2. [The 12-Step Dual-Fusion Workflow](#the-12-step-dual-fusion-workflow)
3. [Key Features & Architecture](#key-features--architektur)
   - [Open Knowledge Format (OKF v0.2) Knowledge Graph](#open-knowledge-format-okf-v02-knowledge-graph)
   - [Architectural Advantages: Legacy vs. OKF v0.2](#architectural-advantages-legacy-vs-okf-v02)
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

By combining **Open Knowledge Format (OKF v0.2) Graph Bundles**, **Dual Architectural Drafts**, **3-Zone Evaluation Matrices**, **Adaptive Grill-Me Interrogations (5–15 questions)**, **Perplexity Sonar Live Threat Intelligence**, and deterministically derived **CodeUltra Security Review Contracts**, Model Fusion systematically eliminates LLM blind spots, subjective security assumptions, and hallucinated code patterns.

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
│ 6. Fusion: Merges [Good Zone] & [Discussion Zone] into OKF Spec Concept.          │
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
│ Post-Phase: Syncs lessons to OKF Bundle & LanceDB, merges Git branch to main.   │
└────────────────────────────────────────┬─────────────────────────────────────────┘
```

---

## Key Features & Architecture

### Open Knowledge Format (OKF v0.2) Knowledge Graph
Model Fusion integrates Google Cloud's **Open Knowledge Format (OKF v0.2)** open standard for vendor-neutral, machine-parseable, and human-readable knowledge representation:
- **Concept Directory Bundle (`/docs/okf/`):** Organizes all system specifications, security contracts, and historical lessons as individual Markdown concept files with structured YAML frontmatter (`type`, `title`, `description`, `timestamp`, `tags`, `zones`, `verified_by`).
- **Interoperability & Zero Lock-in:** Completely decoupled from proprietary SDKs or runtime lock-in. Any AI model, CLI tool, or platform (Obsidian, Notion, Google Knowledge Catalog, BigQuery) can parse the entire knowledge graph natively.
- **Git-Versioned Knowledge Persistence:** All lessons learned, Fused Specs, and modular security contracts are stored as pure text in Git, ensuring all learned harness intelligence is preserved when cloning or collaborating across teams.
- **Embedded Interactive Graph Visualizer:** Includes a zero-dependency HTML canvas network renderer (`docs/okf/visualizer.html` & `GET /api/okf/visualizer`) displaying real-time connections between VSA Slices, OWASP/CWE contracts, and Anti-Timeline lessons.

### Architectural Advantages: Legacy vs. OKF v0.2

| Feature / Metric | Legacy Architecture (Before) | OKF v0.2 Architecture (Current) |
| :--- | :--- | :--- |
| **Knowledge Format** | Isolated binary/SQLite vector DB (`.lancedb`) + unformatted Markdown. | Standardized **OKF Bundle** (`/docs/okf/`) with YAML frontmatter & markdown cross-links. |
| **Interoperability** | Locked into local Python scripts; external LLMs/tools could not parse data directly. | **Universal Open Standard:** Readable by Gemini, GPT-5, Claude, local GGUFs, Git, and Enterprise Catalogs. |
| **Context Window Hygiene** | Large monolithic contract files (`review-contract.md`) had to be injected into prompts. | **Granular Concept Slicing:** Models load only relevant concept files (`owasp_top10.md`, `asi01_agentic.md`). |
| **Persistence across Clones** | Vectors in `.lancedb` were ignored in Git (`.gitignore`); learned lessons were lost on new clones. | **100% Git-Versioned:** All lessons and specs reside in `/docs/okf/` and travel with every Git commit and PR. |
| **Provenance & Trust** | Opaque log entries made tracking model decision authors difficult. | Explicit frontmatter provenance (`verified_by`, `zones`, `updated_at_slice`, `timestamp`). |
| **System Visualization** | Plain text terminal logs and folder trees. | **Interactive 2D Knowledge Graph Visualizer** integrated into the Web Dashboard UI. |

### Adaptive Grill-Me AI Security Auditor (5–15 Questions) & Auto-Slice Generator
- Asks up to **15 critical questions** covering edge cases, architectural assumptions, race conditions, and boundary validations.
- **Dynamic Auto-Stop Evaluation:** Starting at question #5, the auditor evaluates after each question whether sufficient clarity exists. If enough context is collected, the interrogation stops automatically.
- **Automated VSA Feature Slice Decomposition:** With 1 click (`POST /api/grill_me/generate_slices`), the engine synthesizes the interrogation findings and automatically decomposes the application requirements into modular, actionable VSA feature slices, directly writing them to `docs/active_task.md`.

### Perplexity Sonar Live Threat Research & Contract Audit
- Powered by Perplexity Sonar models (`sonar-deep-research`, `sonar-reasoning`, `sonar`) via OpenRouter integration.
- Performs real-time web research to scan for emerging 2025/2026 CVEs, zero-day vulnerabilities, and OWASP updates.
- **Automated Contract Evaluation:** Compares live threat research against [`review-contract.md`](review-contract.md), generates Markdown diff proposals, and allows 1-click updates to `review-contract.md`, OKF security contracts, and LanceDB memory.

### 3-Zone Architecture Evaluation Matrix
Rather than generating code blindly, the Judge synthesizes Draft A and Draft B into a structured matrix:
- **1. GOOD ZONE:** Validated best practices & security design patterns.
- **2. DISCUSSION ZONE:** Architectural trade-offs & justified decisions (e.g., Redis vs In-Memory rate limiting).
- **3. BAD ZONE:** Rejected unsafe patterns accompanied by CWE/OWASP justifications.

### Hugging Face GGUF Model Auto-Downloader
- Integrated Hugging Face GGUF model downloader directly accessible via the Hardware tab or REST API.
- Accepts Hugging Face GGUF URLs or short repository handles (e.g., `bartowski/Llama-3.2-3B-Instruct-GGUF/Llama-3.2-3B-Instruct-Q4_K_M.gguf`).
- Real-time progress tracking with percentage, download speed (MB/s), and total size metrics. Automatically registers downloaded `.gguf` files into local model dropdowns.

### Anti-Timeline Vector Memory (LanceDB & OKF Sync)
Keeps total prompt context strictly below **8,000 tokens**:
- `code_state` (Upsert Mode): Stores only the latest vector segment per file to eliminate duplicate context.
- `lessons_learned` (Append-Only Mode): Stores anonymized security lessons learned from failing review cycles and automatically syncs them as OKF concept files (`/docs/okf/lessons/`).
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
- **Local Secret Vault (`crypto_vault.py`):** API keys are encrypted locally using **AES-256-GCM authenticated encryption** stored in `.harness_secrets.enc` with `.master.key` secured under `chmod 0600`.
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
- Docker (required for isolated Vitest sandboxing)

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

| CLI Flag / Script | Description |
| --- | --- |
| `python master_harness.py --setup` | Interactive CLI setup wizard for API keys, project workspace path, and role mappings |
| `python master_harness.py --web [--port 8000]` | Starts the Web Command Center Dashboard & REST API server |
| `python master_harness.py --project-dir <path>` | Target a specific custom project directory on disk for VSA Slices, Specs & Code generation |
| `python master_harness.py --slice <name>` | Runs the 12-step pipeline for a single specified slice |
| `python master_harness.py --all` | Sequentially processes all open slices in `docs/active_task.md` |
| `python master_harness.py --non-interactive` | Executes setup in default non-interactive mode |
| `python master_harness.py --reset-config` | Deletes `.harness_config.json` and resets system settings |
| `python3 test_run_demo.py` | Runs autonomous Local LLM code generation, unittest suite creation & verification |

### Authentication for protected feature APIs

Protected feature endpoints require an externally issued HMAC token in the form `Bearer MF1.<base64url-json-claims>.<base64url-signature>`, signed with `AUTH_TOKEN_SECRET` (minimum 32 characters). Claims must contain `sub` and an unexpired numeric `exp`. In production, `AUTH_TOKEN_SECRET` is mandatory.

### 4. Custom Target Project Workspace (`project_dir`)

Model Fusion allows you to target any custom project directory on your local filesystem:
- **Web UI Configuration:** Set your target project path anytime under **Tab 9 (Project Workspace & Cloud API Settings)** or view the active project in the top header bar (`📁 Project: [path]`).
- **CLI Flag:** Pass `--project-dir /path/to/my-project` when launching `master_harness.py`.
- **Persistent Configuration:** Saved in `.harness_config.json` under `"project_dir"`.
- **Dynamic Resolution:** Automatically creates and targets `docs/active_task.md`, `docs/slices/`, `brainstorming.md`, and generated source code inside your specified project directory.

---

## Web Command Center Dashboard & REST API

Launch the Web Dashboard:
```bash
python master_harness.py --web --port 8000
```
Then open your browser at **http://localhost:8000**.

### Dashboard Interface (10 Tab Panes)
1. **12-Step Pipeline:** Live workflow visualization, phase cards, and Master Harness terminal console output.
2. **VSA Slice Manager:** Parse `docs/active_task.md`, toggle slice completion states, create new slices via modal, and trigger runs.
3. **3-Zone Matrix Spec:** Interactive side-by-side matrix viewer (Good, Discussion, Bad) and generated specification Markdown preview.
4. **CodeUltra Contracts:** Predictive Review Gate Simulator for file classification and security contract rules catalog.
5. **Hardware & Engines:** Live VRAM memory monitor, VRAM Swap Strategy selector, Hugging Face GGUF Auto-Downloader, and 10 role model configuration grid with Ultra-Thinking toggles.
6. **LanceDB Memory:** Inspector for `code_state` (Upsert mode) and `lessons_learned` (Append-only mode) tables and context hygiene statistics.
7. **Grill-Me Auditor:** Interactive security interrogation wizard triggering Gemini 3.6 Flash & 1-Click VSA Feature Slice Decomposition generator.
8. **Sonar Threat Research:** Perplexity Sonar web research engine and automated `review-contract.md` audit studio.
9. **Project Workspace & API Keys:** Configurable Target Project Directory (`project_dir`) on disk with automatic folder creation, absolute path display, encrypted local vault key management with key deletion and live API testing for OpenRouter, Gemini, OpenAI, Claude, Mistral, Moonshot, RunPod, Nebius, Scaleway, and Genesis Cloud.
10. **Open Knowledge Graph (OKF v0.2):** Interactive 2D HTML Canvas network visualizer and concept node stats for VSA Specs, Security Contracts, and Anti-Timeline lessons.

### REST API Reference

#### GET Endpoints
- `GET /api/csrf` – Returns process-bound 256-Bit CSRF token.
- `GET /api/status` – Returns system status, VRAM usage metrics, slice progress, configured project directory (`project_dir`, `abs_project_dir`), and active harness state.
- `GET /api/slices` – Returns list of active VSA slices from `docs/active_task.md` in the target project directory.
- `GET /api/slice_spec?name=<slice_name>` – Returns content of the generated specification file or live preview.
- `GET /api/config` – Returns active role-to-model configuration, `project_dir`, and resolved absolute project workspace path.
- `GET /api/keys` – Returns secret vault status (masked keys only, zero plaintext exposure).
- `GET /api/archetypes` – Returns archetype classification rules and CodeUltra security criteria.
- `GET /api/logs` – Streams real-time execution logs from the Master Harness terminal.
- `GET /api/models` – Returns available local `.gguf` files and model presets grouped by provider.
- `GET /api/models/download_status` – Returns real-time Hugging Face download progress metrics.
- `GET /api/lancedb` – Returns LanceDB vector memory tables and context hygiene metrics.
- `GET /api/okf` – Returns nodes, edges, and frontmatter metadata for the OKF v0.2 bundle graph.
- `GET /api/okf/visualizer` – Serves the standalone, zero-dependency interactive HTML graph visualizer.

#### POST Endpoints (CSRF & Origin Protected)
- `POST /api/slices/toggle` – Toggles slice completion state (Open / Completed).
- `POST /api/slices/add` – Adds a new slice entry to `docs/active_task.md`.
- `POST /api/slices/delete` – Removes a slice entry from `docs/active_task.md` and deletes its spec file.
- `POST /api/classify_file` – Simulates archetype classification and generates predictive review gates.
- `POST /api/config` – Saves updated role configuration and target project directory (`project_dir`) to `.harness_config.json`.
- `POST /api/keys` – Encrypts and saves API keys via AES-256-GCM to `.harness_secrets.enc`.
- `POST /api/test_key` – Validates API keys live against provider endpoints with SSRF safety checks.
- `POST /api/run` – Launches background pipeline execution for a single slice or all open slices.
- `POST /api/grill_me` – Triggers Gemini 3.6 Flash adaptive security interrogation.
- `POST /api/grill_me/generate_slices` – Automatically decomposes Grill-Me interrogation insights into VSA feature slices and appends them to `docs/active_task.md`.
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
├── test_run_demo.py       # Autonomous Local LLM test harness & verification script
├── review-contract.md     # Single Source of Truth for CodeUltra Security Contracts
├── brainstorming.md       # Open ideation & notes file for Phase 1
├── .harness_config.json   # Dynamic role & pipeline model mapping configuration
├── .harness_secrets.enc   # AES-256-GCM encrypted secret vault for API keys
├── .master.key            # Local cryptographic master key (chmod 0600)
├── .lancedb/              # LanceDB Anti-Timeline vector memory database
├── demo_project/          # Autonomous Local LLM test project output directory
│   ├── rate_limiter.py    # Generated thread-safe TokenBucketRateLimiter module
│   └── test_rate_limiter.py # Generated unittest suite for RateLimiter
├── harness/
│   ├── archetypes.py      # Archetype classifier & predictive review gate generator
│   ├── config.py          # Configuration manager & CLI setup wizard
│   ├── crypto_vault.py    # Authenticated AES-256-GCM secret vault
│   ├── lancedb_memory.py  # Anti-Timeline vector memory with causal filtering & OKF sync
│   ├── llama_runner.py    # llama-server lifecycle manager & GPU targeting (RX 9060 XT)
│   ├── okf_bundle.py      # OKF v0.2 Knowledge Bundle Manager & Visualizer Generator
│   ├── pipeline.py        # 12-Step pipeline orchestrator & Docker sandbox manager
│   └── router.py          # Unified Cloud API dispatcher (Gemini, Anthropic, OpenAI, OpenRouter)
├── docs/
│   ├── active_task.md     # Active VSA feature slices queue
│   ├── slices/            # Generated fused slice specifications
│   └── okf/               # Open Knowledge Format (OKF v0.2) Bundle
│       ├── index.md       # Main OKF bundle root concept index
│       ├── log.md         # Chronological knowledge change history
│       ├── specs/         # VSA Fused Specs with OKF YAML Frontmatter
│       ├── contracts/     # Modular OKF Security Contracts (OWASP, ASI01, CWE)
│       ├── lessons/       # Git-versioned Anti-Timeline Lessons Learned
│       └── visualizer.html# Standalone interactive 2D HTML Canvas visualizer
└── web/                   # Web Command Center Single Page Application
    ├── index.html         # Main dashboard HTML structure & 10 tab panes
    ├── css/styles.css     # Glassmorphism & Cyber-Enterprise design system
    └── js/app.js          # SPA frontend logic & live API controller
```

---

## License

This project is licensed under the **MIT License**.
