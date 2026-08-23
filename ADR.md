# ADR: Model Fusion – Enterprise Software Manufacturing via Dual-Model Fusion & OKF v0.2

- **Status:** Angenommen (Accepted)
- **Datum:** 2026-08-21
- **Kontext:** Model Fusion (Agent Harness v1.0) – Enterprise Software Engineering Plattform mit Dual-Model Fusion (Cloud + Local GGUF), Open Knowledge Format (OKF v0.2) und gehärteten CodeUltra-Sicherheitskontrakten
- **Entscheidungsträger:** Architecture & Security Board (CodeUltra Full Tier)

---

## 1. Kontext & Problemstellung

Die Entwicklung produktionsreifer Software mit KI-Modellen steht vor drei Kernproblemen:
1. **Modell-Blindflecken & Halluzinationen:** Ein einzelnes KI-Modell neigt zu subjektiven Architektur- und Sicherheitsannahmen und übersieht Randfälle.
2. **Proprietärer Wissens-Lock-in:** Kontext wird oft in undokumentierten Vektordatenbanken oder monolithischen Megaprompts gespeichert, die bei Git-Clones verloren gehen.
3. **Mangelnde Security-Governance:** Generierter Code entspricht selten OWASP-, CWE- und DSGVO-Standards, weil formale Review- und Schiedsrichter-Mechanismen fehlen.

**Ziel von Model Fusion:** Ein robuster 12-stufiger Software-Engineering-Harness, der führende Cloud-Modelle (Gemini 3.6 Flash, Claude Sonnet, GPT-5, Perplexity Sonar) mit schnellen lokalen VRAM-Modellen (DeepSeek-R1-14B, Qwen 2.5 Coder 14B via `llama.cpp`) über eine strukturierte **Dual-Model Fusion** und standardisierte **OKF v0.2 Knowledge Bundles** verbindet.

---

## 2. Entscheidungstreiber & Qualitätsziele

* **Dual-Model Synthese & 3-Zonen-Matrix:** Vergleicht Entwürfe zweier unabhängiger KI-Modelle in eine *Good Zone*, *Bad Zone* und *Discussion Zone* zur Vermeidung von Fehlentscheidungen.
* **Open Knowledge Format (OKF v0.2):** Standardisierte, Git-versionierte Markdown-Konzepte (`/docs/okf/`) mit YAML-Frontmatter für maximale Transparenz und Zero-Lock-in.
* **Deterministische CodeUltra-Sicherheitsverträge:** Einhaltung von OWASP Top 10:2025, OWASP Agentic ASI01–ASI10, CWE und DSGVO vor jedem Commit.
* **Hybrid Hardware Strategy:** Lokale Code-Generierung auf der GPU (VRAM-Management mit GPU Locking Queue) kombiniert mit Cloud-Audits.
* **Automatisierte Test- und Review-Schleifen:** Vitest-Ausführung in Docker-Sandbox und konsolidierte Review-Kataloge mit Schiedsrichter-Eskalation (Claude Sonnet ab Versuch #2).

---

## 3. Betrachtete Alternativen & Trade-offs

| Option | Bewertung | Grund für die Ablehnung / Wahl |
| :--- | :--- | :--- |
| **Reines Single-Cloud-LLM Setup** | Schneller Einstieg, aber hohe laufende Kosten, Datenschutzrisiken bei Code-Generierung und Halluzinationsrisiko. | Verwurfen zugunsten lokaler CodeMonkey-Generierung mit Cloud-Auditing. |
| **Monolithische Megaprompts (`review-contract.md`)** | Bläht das Kontextfenster auf und führt zu Aufmerksamkeitsverlust bei LLMs. | Verwurfen zugunsten granular geschnittener OKF-Konzepte (`/docs/okf/`). |
| **Dual-Fusion Pipeline mit OKF v0.2 & VSA (Gewählt)** | Kombiniert Reasoning (DeepSeek-R1), Schnelligkeit (Qwen Coder) und Cloud-Auditierung (Gemini/Claude) in deterministischen Phasen. | **Angenommen:** Höchste Code- und Architekturgüte bei voller Nachvollziehbarkeit im Git-Repository. |

---

## 4. Architekturentscheidung

Model Fusion basiert auf einer 12-phasigen Pipeline, die jede Feature-Slice in isolierten Git-Branches umsetzt.

```mermaid
flowchart TD
    subgraph Phase 1 & 2: Ideation & Adaptive Grill-Me
        REQ[Feature Request / User Idea] --> GRILL[Adaptive Grill-Me AI Auditor\nGemini 3.6 Flash (5-15 Fragen)]
        GRILL --> SPEC_INIT[Geklärtes Feature-Requirement]
    end

    subgraph Phase 3: Architecture Dual-Fusion
        SPEC_INIT --> DRAFT_A[Draft A: Gemini 3.6 Flash\n(API & Web Standards)]
        SPEC_INIT --> DRAFT_B[Draft B: DeepSeek-R1-14B\n(Deep Reasoning <think>)]
        DRAFT_A & DRAFT_B --> JUDGE[3-Zone Architecture Judge]
        JUDGE --> FUSED_SPEC[Fused Architecture Spec\n(OKF v0.2 Concept)]
    end

    subgraph Phase 4 & 5: Local Code Generation & Test
        FUSED_SPEC --> CODE_GEN[CodeMonkey: Qwen 2.5 Coder 14B\nvia llama.cpp & GPU Queue]
        CODE_GEN --> VITEST[Vitest Execution in Docker Sandbox]
    end

    subgraph Phase 6: Dual Review & Escalation
        VITEST --> REV_A[Review A: Gemini 3.6 Flash]
        VITEST --> REV_B[Review B: DeepSeek-R1-14B]
        REV_A & REV_B --> REV_JUDGE[Review Judge: CWE / OWASP / CVSS Deduplication]
        REV_JUDGE --> FIX_CATALOG[Consolidated Fix-Catalog]
        FIX_CATALOG -->|Fix nötig (Max 2)| CODE_GEN
        FIX_CATALOG -->|Eskalation ab Versuch 2| CLAUDE[Referee: Claude Sonnet]
        FIX_CATALOG -->|Erfolgreich| MERGE[Git Branch Merge & OKF Sync]
    end
```

### 4.1 Technologie-Stack
* **Pipeline & Backend:** Python 3.11+, FastAPI (`server.py`, `master_harness.py`), Pydantic v2.
* **Frontend:** Web Command Center Dashboard (`web/index.html`), Vanilla JS, CSS, Canvas-Graph-Visualizer.
* **Lokale Modell-Inferenz:** `llama.cpp` Server mit GPU Locking Queue für GGUF-Modelle (DeepSeek-R1-14B, Qwen 2.5 Coder 14B).
* **Cloud-LLM API Anbindungen:** Google Gemini 3.6 Flash, Anthropic Claude 3.5/5, OpenAI GPT-5, Perplexity Sonar.
* **Knowledge & Vector Layer:** Open Knowledge Format (OKF v0.2 in `/docs/okf/`), `lancedb` (Anti-Timeline Memory).
* **Testing & Sandbox:** Vitest Test-Runner, gehärtete Docker Container.

### 4.2 Kern-Architekturmuster

1. **Adaptive Grill-Me Auditor (Phase 2):**
   - Stellt 5 bis 15 adaptive Fragen, um Unklarheiten und Fehlannahmen vor dem Coding auszuschließen.
   - Bewertet ab Frage #5 automatisch, ob genügend Kontext für die Spezifikation vorliegt.

2. **3-Zonen-Architekturmatrix:**
   - **Good Zone:** Unstrittige, von beiden Modellen empfohlene Best Practices.
   - **Bad Zone:** Verworfene Anti-Patterns oder Sicherheitsrisiken.
   - **Discussion Zone:** Widersprüchliche Punkte, die vom Judge nachweisbar entschieden werden.

3. **OKF v0.2 Knowledge Graph Bundle:**
   - Alle Spezifikationen, OWASP-Richtlinien und "Lessons Learned" werden als Markdown-Dateien mit YAML-Metadaten versioniert.
   - Ein nativer HTML5-Canvas-Visualizer stellt Verbindungen zwischen Slices, Bedrohungen und Tests dar.

4. **GPU Locking Queue:**
   - Verhindert VRAM-Überläufe auf lokalen Grafikkarten durch serialisierte Inferenz-Locks beim Wechsel zwischen DeepSeek-R1 und Qwen Coder.

---

## 5. Sicherheit & CodeUltra Verträge

* **Deterministische Audit-Verträge:** Validierung gegen OWASP Web Top 10:2025, OWASP LLM Top 10 2025 und OWASP Agentic ASI01–ASI10.
* **Live Threat Research:** Anbindung an Perplexity Sonar zur Echtzeit-Prüfung bekannter CVEs und Bibliotheksschwachstellen.
* **Docker-Sandbox-Isolation:** Keine direkte Ausführung von Test-Skripten auf dem Host-System.

---

## 6. Konsequenzen & Trade-offs

### Positive Auswirkungen
* **Extrem hohe Software-Güte:** Dual-Drafts und Dual-Reviews filtern Halluzinationen und Designfehler vor der Code-Generierung heraus.
* **Git-Persistenz & Teamfähigkeit:** Das gesamte Architekturwissen bleibt im Repository erhalten und geht bei Klonen nicht verloren.
* **Kosten- und Datenkontrolle:** Massiver Code-Durchsatz läuft lokal und kostenlos auf der GPU; Cloud-APIs werden zielgerichtet für Audits eingesetzt.

### Risiken & Gegenmaßnahmen
* **Hardware-Anforderungen:** Für lokale 14B-Modelle werden mindestens 12–16 GB VRAM empfohlen.  
  *Gegenmaßnahme:* Automatischer Hugging Face GGUF-Downloader mit wählbaren Quantisierungsstufen (Q4_K_M, Q8_0) oder vollständiger Cloud-Modus als Fallback.

---

## 7. Verwandte Dokumente
* [`README.md`](./README.md) – Vollständiges Projekthandbuch
* [`review-contract.md`](./review-contract.md) – CodeUltra Security & Compliance Kontrakt
* [`codeultra.md`](./codeultra.md) – Spezifikation der Architektur- und Sicherheitsregeln
