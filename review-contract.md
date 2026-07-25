# CodeUltra Review Contract

**The single source of truth for what gets designed-for and what gets reviewed.**

This file is cited by *both* sides of the system so they cannot drift:

- **Greenfield / design** — each Predictive Review Gate DERIVES its criteria from
  this contract (see §4), instead of listing them freehand.
- **Brownfield / review** — each review checks against these same criteria at the
  same tier.

If design and review both derive from one contract, the code a Greenfield task
produces passes the Brownfield review *by construction*. That is the whole point:
you should not design something you already know the first review will reject.

---

## Contents

1. Core principle — derive, don't recall
2. Severity & scoring (shared)
3. The criteria catalog (two tiers)
4. **The derivation table — file archetype → mandatory criteria**
5. JSON findings schema (shared)
6. How each side consumes this contract

---

## 1. Core principle — derive, don't recall

The failure mode this contract prevents: a model (especially a small one)
listing "what this file is at risk from" *from memory*, and silently omitting a
criterion that applies — most dangerously A01/IDOR on a controller. Recall is
unreliable; derivation is not.

**Rule for every task and every review:** identify the file's **archetype**
(§4), then take **every** criterion that archetype maps to at the active tier.
You do not choose which criteria feel relevant — the archetype chooses them for
you. Omitting an applicable criterion is a contract violation, not a judgment
call.

---

## 2. Severity & scoring (shared, verbindlich)

| Level | Definition |
|-------|-----------|
| **[KRITISCH]** | Currently exploitable, high impact (RCE, auth bypass, data exfiltration, injection with DB access). Fix immediately. |
| **[WARNUNG]** | Conditionally exploitable or missing defense-in-depth (no rate limit, weak error handling). |
| **[OPTIMIERUNG]** | Quality/performance/maintainability, no direct security impact. |
| **[Guter Standard]** | Deliberately well done. Name 1–2 positive findings where present. |

**Overall score (X/10):** 1–3 = ≥1 KRITISCH · 4–6 = several WARNUNG, no
KRITISCH · 7–8 = only OPTIMIERUNG · 9–10 = production-ready.

**Every security finding carries a CWE-ID and the OWASP-2025 category.** These
are cheap and shared across tiers.

**CVSS / EPSS / KEV** — full tier attaches a CVSS base score to every security
finding (KRITISCH ≥9.0 or live PoC · WARNUNG 4.0–8.9 · OPTIMIERUNG <4.0);
CISA-KEV → immediately KRITISCH regardless of score; EPSS orders equally-severe
findings. **Small tier:** CVSS optional (add only for a genuine KRITISCH that
needs a ticket); EPSS/KEV omitted.

---

## 3. The criteria catalog (two tiers)

Each criterion has a stable **ID**, its **CWE(s)**, its **OWASP-2025** code, and
a **tier**. The *Core* tier is exactly the "Small Six" — the Haiku/`small` path
uses Core only. The *Full* tier is Core **plus** the Full-only rows — the
Opus/`codeultra` path uses everything.

### Core tier (= the Small Six; both paths use these)

| ID | Criterion | CWE | OWASP-2025 |
|----|-----------|-----|-----------|
| **C-AC** | Broken Access Control / IDOR — object-ownership check on every read & write | CWE-639, CWE-862 | A01:2025 |
| **C-INJ** | Injection — parameterized queries, context-correct output encoding (XSS) | CWE-89, CWE-79 | A05:2025 |
| **C-VAL** | Input validation at the boundary — typed schema, reject bad shapes early | CWE-20 | A05:2025 (adjacent) |
| **C-AUTH** | Authentication — session/token handling, cookie flags, login rate-limit, CSRF *(only if the app has accounts)* | CWE-287, CWE-352 | A07:2025 |
| **C-CFG** | Security misconfiguration — headers (CSP/HSTS/etc.), cookie flags, no debug/stack leak, no default creds, tight CORS | CWE-16 | A02:2025 |
| **C-LOG** | Safe logging — log security events, never log secrets/tokens/PII | CWE-532, CWE-778 | A09:2025 |

### Full-only tier (Opus path adds these on top of Core)

| ID | Criterion | CWE | OWASP-2025 |
|----|-----------|-----|-----------|
| **F-SC** | Software supply chain — dep pinning, lockfile integrity, SBOM, no typosquat/confusion | CWE-1104, CWE-1357 | A03:2025 |
| **F-CRY** | Cryptographic failures — bcrypt/argon2, no ECB, CSPRNG, TLS enforced, no home-grown crypto | CWE-327, CWE-256, CWE-338 | A04:2025 |
| **F-DES** | Insecure design — threat model (STRIDE), rate-limit/brute-force at auth | CWE-1173 | A06:2025 |
| **F-INT** | Integrity — safe deserialization, signed updates/plugins/CI artifacts | CWE-502, CWE-345, CWE-494 | A08:2025 |
| **F-EXC** | Exceptional conditions — no swallowed exceptions, no stack traces to users, consistent error state | CWE-755, CWE-209, CWE-636 | A10:2025 |
| **F-PATH** | Path traversal / unsafe file handling | CWE-22 | — |
| **F-MASS** | Mass assignment | CWE-915 | — |
| **F-RED** | Open redirect | CWE-601 | — |
| **F-TOC** | Race condition / TOCTOU | CWE-367 | — |
| **F-SEC** | Hardcoded secrets / key management | CWE-798 | — |
| **F-DOS** | Resource exhaustion / DoS — ReDoS, XML-entity expansion, unbounded bodies, missing pagination, zip bombs | CWE-400, CWE-776, CWE-1333 | — |
| **F-LLM** | LLM Top 10 — prompt injection, sensitive-info disclosure, output handling, excessive agency, system-prompt leakage, unbounded consumption *(only if an LLM is in the data flow)* | — | LLM01–LLM10 |
| **F-ASI** | Agentic ASI01–ASI10 — goal hijack, tool misuse, identity/privilege, agentic supply chain, unexpected code exec, memory poisoning, inter-agent comms, cascading failures, trust exploitation, rogue agents; incl. Lethal-Trifecta check *(only if the system is agentic)* | — | ASI01–ASI10 |
| **F-CMP** | Compliance — EU AI Act (Art. 50, watermarking, Annex IV), DSGVO (boundary anonymization, EU hosting, deletable vectors), CRA (SBOM, reporting deadlines) *(only when a compliance trigger fired)* | — | — |

---

## 4. The derivation table — file archetype → mandatory criteria

**This is the mechanism.** Classify the file into an archetype, then apply every
mapped criterion at the active tier. "Applies (Core)" is what the Haiku/`small`
path must cover; the Opus/`full` path additionally covers "Adds (Full)".

| File archetype | Applies (Core) | Adds (Full) |
|----------------|----------------|-------------|
| **HTTP controller / route handler** (user input → logic) | C-AC, C-INJ, C-VAL, C-CFG | F-EXC, F-MASS, F-RED, F-DOS (rate-limit) |
| **DB repository / DAO / query layer** | C-INJ, C-AC (ownership *in the query*) | F-TOC |
| **Auth / session / token module** | C-AUTH, C-AC, C-CFG | F-CRY (password hashing), F-INT (JWT), F-DES (lockout) |
| **Input DTO / schema / validator** | C-VAL, C-INJ | F-MASS |
| **External API / outbound HTTP client** | C-AC (SSRF target), C-LOG | F-CRY (TLS/cert), F-INT (response), F-DOS (timeout) |
| **Background job / worker / scheduler** | C-LOG | F-INT, F-DOS, F-LLM/F-ASI (if agentic) |
| **Config / bootstrap / env loader** | C-CFG, C-SEC*→* (secrets) | F-SC (deps), F-CRY (key mgmt), F-SEC |
| **Logging / observability middleware** | C-LOG | — |
| **File upload / download handler** | C-VAL, C-AC | F-PATH, F-DOS (zip bomb) |
| **Template / view / HTML renderer** | C-INJ (XSS), C-CFG (CSP) | F-RED |
| **Deserialization / parser / import** | C-VAL | F-INT (CWE-502), F-DOS (XXE/ReDoS) |
| **LLM / agent orchestration** | C-AC, C-VAL | F-LLM, F-ASI, F-CMP |

Notes on use:
- **C-STK-ALIGN (Project Stack Alignment):** All generated code (controllers, schemas, specs, repositories) MUST match the project's native stack (`package.json`). For TypeScript VSA projects, use Express, Zod for validation, and Vitest for testing specs — do NOT inject alien framework dependencies (e.g. NestJS testing modules or Joi) unless explicitly configured.
- **C-VAL-ZOD (Zod Strict Boundary Validation):** Input schemas must strictly use `z.object({...}).strict()` to prevent mass assignment (F-MASS) and unexpected property injection.
- *In Core, `C-SEC` (hardcoded secrets) is folded into `C-CFG` for config files —
  the small path still forbids hardcoded keys, it just doesn't carry the full
  key-management criterion.*
- A file may match more than one archetype (e.g. a controller that also renders
  HTML). Apply the **union** of all matching rows.
- **C-AUTH applies only if the app has accounts.** F-LLM/F-ASI/F-CMP apply only
  when the corresponding router trigger fired. Everything else in a matched row
  is mandatory.
- If a file genuinely fits no archetype, fall back to Core = {C-VAL, C-LOG} and
  reason explicitly about what else its surface exposes — but this should be rare.

---

## 5. JSON findings schema (shared)

```json
{
  "schema_version": "3.2",
  "summary": { "score": 6, "critical": 0, "warning": 2, "optimization": 1 },
  "findings": [
    {
      "id": "F-001",
      "severity": "WARNUNG",
      "contract_id": "C-AC",
      "category": "Broken Access Control",
      "cwe": "CWE-639",
      "owasp_2025": "A01:2025",
      "asi_2026": null,
      "cvss": null,
      "kev": false,
      "epss": null,
      "location": "basket.controller.ts:42",
      "title": "Fehlender Ownership-Check beim Lesen des Warenkorbs",
      "impact": "Nutzer A kann den Warenkorb von Nutzer B über die listId abrufen",
      "fix": "owner_id gegen Session prüfen: WHERE id = ? AND owner_id = ?",
      "status": "open"
    }
  ]
}
```

`contract_id` is new in schema 3.2 and is what ties a finding back to the exact
contract criterion — so a reviewer can confirm the design gate for that file
*should* have covered it. `cvss`/`epss`/`kev` may be null on the small tier;
`asi_2026` is null unless F-ASI applied.

---

## 6. How each side consumes this contract

**Greenfield Predictive Review Gate** — for the file the task builds:
1. Classify its archetype (§4).
2. Pull every applicable criterion at the active tier (Core, or Core+Full).
3. For **each** one, emit a per-file-specific preventive code block that names
   the concrete input and sink in *this* file — never a generic "use prepared
   statements". The gate is complete only when every applicable criterion has a
   block.

**Brownfield review** — for the file under review: derive the same applicable
set from §4, then check each. A finding cites its `contract_id`. Because both
sides derive from the same rows, a correctly-gated Greenfield file has nothing
left for the review to flag.

**Tier pinning (router's job).** The active tier — Core (small/Haiku) vs
Core+Full (full/Opus) — is fixed once per project by `codeultra_router` and
applies to **both** design and review of that project. Never design at Full and
review at Core, or vice versa: the two sides would derive different sets and
force a needless rebuild even though the design was correct.
