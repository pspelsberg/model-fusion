"""
Open Knowledge Format (OKF v0.2) Bundle Manager (harness/okf_bundle.py)
Provides vendor-neutral, agent- and human-friendly knowledge graph export,
concept linking, LanceDB sync, and interactive graph visualization.
"""

import os
import re
import time
import json
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional

OKF_BASE_DIR = "./docs/okf"
SPECS_DIR = os.path.join(OKF_BASE_DIR, "specs")
CONTRACTS_DIR = os.path.join(OKF_BASE_DIR, "contracts")
LESSONS_DIR = os.path.join(OKF_BASE_DIR, "lessons")
REVIEWS_DIR = os.path.join(OKF_BASE_DIR, "reviews")

INDEX_PATH = os.path.join(OKF_BASE_DIR, "index.md")
LOG_PATH = os.path.join(OKF_BASE_DIR, "log.md")
VISUALIZER_PATH = os.path.join(OKF_BASE_DIR, "visualizer.html")


def init_okf_bundle() -> None:
    """Initializes OKF directory hierarchy and reserved files (index.md, log.md)."""
    for folder in [OKF_BASE_DIR, SPECS_DIR, CONTRACTS_DIR, LESSONS_DIR, REVIEWS_DIR]:
        os.makedirs(folder, exist_ok=True)

    # Initialize main bundle index.md if absent
    if not os.path.exists(INDEX_PATH):
        content = """---
type: OKFBundleRoot
title: Model Fusion Open Knowledge Bundle
description: Interoperable knowledge graph of VSA Specs, Security Contracts, and Anti-Timeline Lessons.
version: "0.2"
timestamp: "{ts}"
tags: [model-fusion, okf, vsa, security]
---

# Model Fusion Open Knowledge Graph

Welcome to the **Model Fusion Open Knowledge Format (OKF v0.2)** bundle.
This directory contains machine-parseable and human-readable concept markdown files.

## Navigation Sections

- [VSA Architecture Specs](/specs/index.md)
- [CodeUltra Security Contracts](/contracts/index.md)
- [Anti-Timeline Memory Lessons](/lessons/index.md)
- [Review Findings & Audit Trails](/reviews/index.md)

---
*Generated automatically by Model Fusion OKF Engine.*
""".format(ts=datetime.now(timezone.utc).isoformat())
        with open(INDEX_PATH, "w", encoding="utf-8") as f:
            f.write(content)

    # Initialize log.md if absent
    if not os.path.exists(LOG_PATH):
        content = """---
type: OKFLog
title: Model Knowledge Change Log
description: Chronological record of spec fusion, security updates, and lesson persistence.
timestamp: "{ts}"
---

# Knowledge Change Log

| Timestamp | Action | Concept Path | Summary |
|-----------|--------|--------------|---------|
| {ts} | INIT | `/index.md` | Initialized OKF v0.2 bundle structure. |
""".format(ts=datetime.now(timezone.utc).isoformat())
        with open(LOG_PATH, "w", encoding="utf-8") as f:
            f.write(content)

    # Ensure section indexes exist
    _ensure_section_indexes()


def _ensure_section_indexes() -> None:
    sections = [
        (SPECS_DIR, "VSASpecIndex", "VSA Architecture Specifications Index", "specs"),
        (CONTRACTS_DIR, "SecurityContractIndex", "Security & Compliance Contracts Index", "contracts"),
        (LESSONS_DIR, "LessonIndex", "Anti-Timeline Lessons Learned Index", "lessons"),
        (REVIEWS_DIR, "ReviewIndex", "Review Fusion & Security Audit Index", "reviews")
    ]
    ts = datetime.now(timezone.utc).isoformat()
    for folder, ctype, title, tag in sections:
        idx_file = os.path.join(folder, "index.md")
        if not os.path.exists(idx_file):
            content = f"""---
type: {ctype}
title: {title}
description: Concept index for {tag}.
timestamp: "{ts}"
tags: [{tag}, index]
---

# {title}

Browse active concepts in this section:

*(Concepts listed dynamically)*
"""
            with open(idx_file, "w", encoding="utf-8") as f:
                f.write(content)


def append_okf_log(action: str, concept_path: str, summary: str) -> None:
    """Appends an entry to the OKF log.md history file."""
    init_okf_bundle()
    ts = datetime.now(timezone.utc).isoformat()
    line = f"| {ts} | {action} | `{concept_path}` | {summary} |\n"
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(line)
    except Exception as e:
        print(f"[!] OKF Log Append Warning: {e}")


def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r'[^\w\s-]', '', text)
    return re.sub(r'[\s_-]+', '_', text)


def save_spec_as_okf(slice_name: str, fused_spec_content: str, zones_dict: Optional[Dict[str, Any]] = None) -> str:
    """
    Saves a VSA fused spec as an OKF Concept file with rich YAML frontmatter.
    """
    init_okf_bundle()
    slug = slugify(slice_name)
    file_path = os.path.join(SPECS_DIR, f"{slug}.md")
    ts = datetime.now(timezone.utc).isoformat()

    good_zones = json.dumps(zones_dict.get("good", []) if zones_dict else [])
    disc_zones = json.dumps(zones_dict.get("discussion", []) if zones_dict else [])
    bad_zones = json.dumps(zones_dict.get("bad", []) if zones_dict else [])

    yaml_frontmatter = f"""---
type: VSAArchitectureSpec
title: "Spec: {slice_name}"
description: "Fused 3-Zone Architecture Specification for {slice_name}."
resource: "/specs/{slug}.md"
slice_name: "{slice_name}"
timestamp: "{ts}"
tags: [vsa, spec, fused, architecture]
verified_by: "Gemini 3.6 Flash & DeepSeek R1 Dual Fusion"
zones:
  good: {good_zones}
  discussion: {disc_zones}
  bad: {bad_zones}
contracts_referenced:
  - "/contracts/review_contract.md"
  - "/contracts/owasp_top10.md"
---

# VSA Specification: {slice_name}

> **Linked Security Contracts:** [CodeUltra Review Contract](/contracts/review_contract.md) | [OWASP Top 10](/contracts/owasp_top10.md)

{fused_spec_content}
"""

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(yaml_frontmatter)

    append_okf_log("SPEC_SAVED", f"/specs/{slug}.md", f"Saved fused spec for slice '{slice_name}'")
    _update_section_index(SPECS_DIR, "VSA Architecture Specifications Index", "VSASpecIndex")
    return file_path


def sync_lesson_to_okf(lesson_id: int, slice_name: str, archetype: str, error_summary: str, fix_summary: str, updated_at_slice: int) -> str:
    """
    Persists a LanceDB Lesson Learned as an OKF Concept Markdown document.
    """
    init_okf_bundle()
    file_name = f"lesson_{lesson_id:04d}_{slugify(archetype)}.md"
    file_path = os.path.join(LESSONS_DIR, file_name)
    ts = datetime.now(timezone.utc).isoformat()

    yaml_frontmatter = f"""---
type: LessonLearned
title: "Lesson #{lesson_id}: {archetype}"
description: "Causal Anti-Timeline Lesson learned during slice {slice_name}."
resource: "/lessons/{file_name}"
lesson_id: {lesson_id}
slice_name: "{slice_name}"
updated_at_slice: {updated_at_slice}
archetype: "{archetype}"
timestamp: "{ts}"
tags: [lesson, anti-timeline, memory, {slugify(archetype)}]
---

# Lesson #{lesson_id}: {archetype}

- **Slice Context:** {slice_name} (Slice Index #{updated_at_slice})
- **Archetype:** `{archetype}`
- **Timestamp:** {ts}

## Error Pattern & Root Cause
{error_summary}

## Proven Fix Strategy
{fix_summary}

---
*Linked from [LanceDB Memory Index](/lessons/index.md)*
"""

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(yaml_frontmatter)

    append_okf_log("LESSON_SYNCED", f"/lessons/{file_name}", f"Synced lesson #{lesson_id} ({archetype})")
    _update_section_index(LESSONS_DIR, "Anti-Timeline Lessons Learned Index", "LessonIndex")
    return file_path


def export_review_contract_to_okf() -> List[str]:
    """
    Modularizes review-contract.md into OKF concepts under docs/okf/contracts/.
    """
    init_okf_bundle()
    ts = datetime.now(timezone.utc).isoformat()
    generated_files = []

    # Main Contract Overview Concept
    main_contract_path = os.path.join(CONTRACTS_DIR, "review_contract.md")
    main_content = f"""---
type: SecurityContract
title: CodeUltra Review Contract (Master)
description: Single source of truth for Greenfield design gates and Brownfield security audits.
resource: "/contracts/review_contract.md"
timestamp: "{ts}"
tags: [security, codeultra, contract, owasp]
modules:
  - "/contracts/owasp_top10.md"
  - "/contracts/asi01_agentic.md"
  - "/contracts/cwe_guards.md"
---

# CodeUltra Review Contract (Master Concept)

This master security contract governs all Predictive Review Gates in Model Fusion.

## Related Security Sub-Modules

- [OWASP Top 10 (2025 Rules)](/contracts/owasp_top10.md)
- [OWASP Agentic ASI01-ASI10 Guards](/contracts/asi01_agentic.md)
- [CWE Vulnerability & Tamper Guards](/contracts/cwe_guards.md)

## Core Principles

1. **Derive, Don't Recall:** Design gates derive criteria directly from this contract.
2. **Deterministic Tiering:** Mandatory checks enforced based on file archetype.
"""
    with open(main_contract_path, "w", encoding="utf-8") as f:
        f.write(main_content)
    generated_files.append(main_contract_path)

    # OWASP Top 10 Concept
    owasp_path = os.path.join(CONTRACTS_DIR, "owasp_top10.md")
    owasp_content = f"""---
type: SecurityRuleSet
title: OWASP Top 10 (2025 Enforcement)
description: Hardened web crypto, input sanitization, and SSRF prevention guards.
resource: "/contracts/owasp_top10.md"
timestamp: "{ts}"
tags: [security, owasp, web-crypto, xss, ssrf]
---

# OWASP Top 10 (2025 Enforcement Rules)

- **A01: Broken Access Control:** Enforce JWT/Session token authorization on all non-public endpoints.
- **A02: Cryptographic Failures:** Require AES-256-GCM or AES-256-CTR with HMAC SHA-256 authentication for vault secrets.
- **A03: Injection & XSS:** Mandate strict HTML sanitization and parametrized query bindings.
- **A10: Server-Side Request Forgery (SSRF):** Enforce private IP and loopback blocklists on outbound HTTP requests.
"""
    with open(owasp_path, "w", encoding="utf-8") as f:
        f.write(owasp_content)
    generated_files.append(owasp_path)

    # Agentic ASI01-ASI10 Concept
    asi_path = os.path.join(CONTRACTS_DIR, "asi01_agentic.md")
    asi_content = f"""---
type: SecurityRuleSet
title: OWASP Agentic ASI01-ASI10 Safety Guards
description: Prevention of autonomous LLM tool misuse, prompt injection, and infinite loops.
resource: "/contracts/asi01_agentic.md"
timestamp: "{ts}"
tags: [security, agentic, asi01, prompt-injection, sandboxing]
---

# OWASP Agentic ASI01-ASI10 Safety Guards

- **ASI01: Goal Alignment & Task Bounding:** Limit recursive agent sub-tasks and loop iterations.
- **ASI02: Tool Misuse Prevention:** Enforce explicit path verification before file read/write operations.
- **ASI05: Indirect Prompt Injection:** Neutralize unauthenticated external web inputs before LLM ingestion.
"""
    with open(asi_path, "w", encoding="utf-8") as f:
        f.write(asi_content)
    generated_files.append(asi_path)

    # CWE Guards Concept
    cwe_path = os.path.join(CONTRACTS_DIR, "cwe_guards.md")
    cwe_content = f"""---
type: SecurityRuleSet
title: CWE Vulnerability & File DoS Guards
description: Memory bounds, safe path traversal, and anti-deadlock thread locks.
resource: "/contracts/cwe_guards.md"
timestamp: "{ts}"
tags: [security, cwe, path-traversal, dos, thread-safety]
---

# CWE Vulnerability Guards

- **CWE-22 (Path Traversal):** Disallow parent directory escapes (`..`) in user-supplied file paths.
- **CWE-400 (Resource Exhaustion / File DoS):** Enforce strict file size limits and stream chunking.
- **CWE-835 (Infinite Loop / Deadlock):** Mandate timeout limits on all synchronous network/thread waits.
"""
    with open(cwe_path, "w", encoding="utf-8") as f:
        f.write(cwe_content)
    generated_files.append(cwe_path)

    _update_section_index(CONTRACTS_DIR, "Security & Compliance Contracts Index", "SecurityContractIndex")
    append_okf_log("CONTRACTS_EXPORTED", "/contracts/", "Exported modular OKF security contracts")
    return generated_files


def _update_section_index(folder_path: str, title: str, ctype: str) -> None:
    idx_file = os.path.join(folder_path, "index.md")
    ts = datetime.now(timezone.utc).isoformat()

    files = [f for f in os.listdir(folder_path) if f.endswith(".md") and f != "index.md"]
    links = []
    for f in sorted(files):
        path = os.path.join(folder_path, f)
        frontmatter = parse_okf_frontmatter(path)
        ftitle = frontmatter.get("title", f)
        rel_path = f"/{os.path.basename(folder_path)}/{f}"
        links.append(f"- [{ftitle}]({rel_path}) — *{frontmatter.get('description', 'OKF Concept')}*")

    links_str = "\n".join(links) if links else "*(No active concepts yet)*"

    content = f"""---
type: {ctype}
title: {title}
description: Concept index for {os.path.basename(folder_path)}.
timestamp: "{ts}"
---

# {title}

Browse active concepts in this section:

{links_str}
"""
    with open(idx_file, "w", encoding="utf-8") as f:
        f.write(content)


def parse_okf_frontmatter(file_path: str) -> Dict[str, Any]:
    """Parses YAML frontmatter block from an OKF Markdown concept file."""
    if not os.path.exists(file_path):
        return {}

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            text = f.read()

        match = re.match(r'^---\s*\n(.*?)\n---\s*\n', text, re.DOTALL)
        if not match:
            return {}

        yaml_text = match.group(1)
        data = {}
        for line in yaml_text.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if ":" in line:
                key, val = line.split(":", 1)
                key = key.strip()
                val = val.strip()
                if val.startswith('"') and val.endswith('"'):
                    val = val[1:-1]
                elif val.startswith("'") and val.endswith("'"):
                    val = val[1:-1]
                elif val.startswith("[") and val.endswith("]"):
                    try:
                        val = json.loads(val)
                    except Exception:
                        pass
                data[key] = val
        return data
    except Exception:
        return {}


def get_okf_graph_data() -> Dict[str, Any]:
    """
    Crawls the OKF directory and builds a node/edge network graph structure
    for API endpoints and Web UI visualization.
    """
    init_okf_bundle()
    nodes = []
    edges = []
    node_id_map = {}

    all_files = []
    for root, _, files in os.walk(OKF_BASE_DIR):
        for f in files:
            if f.endswith(".md") and not f.startswith("visualizer"):
                full_p = os.path.join(root, f)
                rel_p = "/" + os.path.relpath(full_p, OKF_BASE_DIR)
                all_files.append((full_p, rel_p))

    # Phase 1: Create nodes
    for full_p, rel_p in all_files:
        fm = parse_okf_frontmatter(full_p)
        title = fm.get("title", os.path.basename(full_p))
        ctype = fm.get("type", "OKFConcept")
        tags = fm.get("tags", [])

        node_id = rel_p
        node_id_map[rel_p] = True
        nodes.append({
            "id": node_id,
            "label": title,
            "type": ctype,
            "path": rel_p,
            "description": fm.get("description", ""),
            "timestamp": fm.get("timestamp", ""),
            "tags": tags if isinstance(tags, list) else [str(tags)]
        })

    # Phase 2: Extract Markdown links `[text](/path)` to form edges
    link_pattern = re.compile(r'\[([^\]]+)\]\((/[^\)]+)\)')

    for full_p, rel_p in all_files:
        try:
            with open(full_p, "r", encoding="utf-8") as f:
                content = f.read()

            for match in link_pattern.finditer(content):
                target_link = match.group(2)
                if target_link in node_id_map and target_link != rel_p:
                    edges.append({
                        "source": rel_p,
                        "target": target_link,
                        "label": match.group(1)
                    })
        except Exception:
            pass

    return {
        "version": "0.2",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total_nodes": len(nodes),
        "total_edges": len(edges),
        "nodes": nodes,
        "edges": edges
    }


def generate_okf_visualizer_html() -> str:
    """
    Generates a standalone, zero-dependency HTML interactive graph visualizer.
    """
    graph_data = get_okf_graph_data()
    graph_json = json.dumps(graph_data).replace("</", "<\\/").replace("<", "\\u003c")

    html_template = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Model Fusion OKF Knowledge Graph Visualizer</title>
    <style>
        :root {
            --bg-color: #0b0f19;
            --card-bg: #131b2e;
            --text-color: #e2e8f0;
            --accent-cyan: #38bdf8;
            --accent-purple: #c084fc;
            --accent-green: #4ade80;
            --accent-orange: #fb923c;
            --border-color: #1e293b;
        }
        body {
            margin: 0;
            padding: 0;
            background: var(--bg-color);
            color: var(--text-color);
            font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
            display: flex;
            height: 100vh;
            overflow: hidden;
        }
        #sidebar {
            width: 320px;
            background: var(--card-bg);
            border-right: 1px solid var(--border-color);
            padding: 16px;
            box-sizing: border-box;
            overflow-y: auto;
        }
        #main-canvas-container {
            flex: 1;
            position: relative;
        }
        canvas {
            width: 100%;
            height: 100%;
            display: block;
        }
        h2 {
            font-size: 1.1rem;
            margin-top: 0;
            color: var(--accent-cyan);
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 8px;
        }
        .node-card {
            background: rgba(255,255,255,0.03);
            border: 1px solid var(--border-color);
            border-radius: 6px;
            padding: 10px;
            margin-bottom: 10px;
            font-size: 0.85rem;
        }
        .badge {
            display: inline-block;
            padding: 2px 6px;
            border-radius: 4px;
            font-size: 0.7rem;
            font-weight: bold;
            background: var(--accent-purple);
            color: #fff;
        }
    </style>
</head>
<body>
    <div id="sidebar">
        <h2>OKF Knowledge Graph</h2>
        <div id="graph-stats">Loading nodes...</div>
        <hr style="border:0;border-top:1px solid var(--border-color);margin:16px 0;">
        <div id="node-details">
            <p style="color:#94a3b8;">Click on any concept node in the graph to view details and links.</p>
        </div>
    </div>
    <div id="main-canvas-container">
        <canvas id="graphCanvas"></canvas>
    </div>

    <script>
        function escapeHtml(str) {
            if (str === null || str === undefined) return '';
            return String(str)
                .replace(/&/g, '&amp;')
                .replace(/</g, '&lt;')
                .replace(/>/g, '&gt;')
                .replace(/"/g, '&quot;')
                .replace(/'/g, '&#039;');
        }

        const graphData = {GRAPH_JSON};
        const canvas = document.getElementById('graphCanvas');
        const ctx = canvas.getContext('2d');
        let width, height;

        function resize() {
            width = canvas.width = canvas.clientWidth;
            height = canvas.height = canvas.clientHeight;
        }
        window.addEventListener('resize', resize);
        resize();

        document.getElementById('graph-stats').innerHTML = `
            <strong>Nodes:</strong> ${escapeHtml(graphData.total_nodes)}<br>
            <strong>Edges:</strong> ${escapeHtml(graphData.total_edges)}<br>
            <strong>Standard:</strong> OKF v0.2
        `;

        const nodes = graphData.nodes.map((n, idx) => ({
            ...n,
            x: Math.random() * (width - 200) + 100,
            y: Math.random() * (height - 200) + 100,
            vx: 0, vy: 0
        }));

        let selectedNode = null;

        canvas.addEventListener('click', (e) => {
            const rect = canvas.getBoundingClientRect();
            const cx = e.clientX - rect.left;
            const cy = e.clientY - rect.top;

            selectedNode = null;
            nodes.forEach(n => {
                const dist = Math.hypot(n.x - cx, n.y - cy);
                if (dist < 18) selectedNode = n;
            });

            renderDetails();
        });

        function renderDetails() {
            const detailsDiv = document.getElementById('node-details');
            if (!selectedNode) {
                detailsDiv.innerHTML = '<p style="color:#94a3b8;">Click on any concept node in the graph to view details and links.</p>';
                return;
            }
            detailsDiv.innerHTML = `
                <div class="node-card">
                    <span class="badge">${escapeHtml(selectedNode.type)}</span>
                    <h3 style="margin:8px 0 4px;font-size:0.95rem;color:var(--accent-cyan);">${escapeHtml(selectedNode.label)}</h3>
                    <p style="color:#cbd5e1;margin:4px 0;">${escapeHtml(selectedNode.description || 'No description')}</p>
                    <small style="color:#64748b;">Path: ${escapeHtml(selectedNode.path)}</small>
                </div>
            `;
        }

        function animate() {
            ctx.clearRect(0, 0, width, height);

            ctx.strokeStyle = 'rgba(56, 189, 248, 0.25)';
            ctx.lineWidth = 1.5;
            graphData.edges.forEach(e => {
                const src = nodes.find(n => n.id === e.source);
                const tgt = nodes.find(n => n.id === e.target);
                if (src && tgt) {
                    ctx.beginPath();
                    ctx.moveTo(src.x, src.y);
                    ctx.lineTo(tgt.x, tgt.y);
                    ctx.stroke();
                }
            });

            nodes.forEach(n => {
                ctx.beginPath();
                ctx.arc(n.x, n.y, selectedNode === n ? 12 : 8, 0, Math.PI * 2);
                ctx.fillStyle = n.type.includes('Spec') ? '#38bdf8' : (n.type.includes('Security') ? '#fb923c' : '#c084fc');
                ctx.fill();
                ctx.strokeStyle = '#fff';
                ctx.lineWidth = 1;
                ctx.stroke();

                ctx.fillStyle = '#94a3b8';
                ctx.font = '11px sans-serif';
                ctx.fillText(n.label.substring(0, 24), n.x + 12, n.y + 4);
            });

            requestAnimationFrame(animate);
        }
        animate();
    </script>
</body>
</html>
"""
    html = html_template.replace("{GRAPH_JSON}", graph_json)

    with open(VISUALIZER_PATH, "w", encoding="utf-8") as f:
        f.write(html)

    return VISUALIZER_PATH


if __name__ == "__main__":
    init_okf_bundle()
    export_review_contract_to_okf()
    generate_okf_visualizer_html()
    print("[+] OKF Bundle successfully initialized and exported!")
