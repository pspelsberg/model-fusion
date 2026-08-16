"""
Archetype Derivation & CodeUltra Review Contract Mapping Module
Derives mandatory security criteria and Predictive Review Gates from file paths/archetypes.
"""

import os
from typing import List, Dict, Set, Tuple

# Definitions for Security Criteria Details
CRITERIA_MAP = {
    "C-AC": {"name": "Broken Access Control / IDOR", "cwe": "CWE-639, CWE-862", "owasp": "A01:2025", "tier": "Core"},
    "C-INJ": {"name": "Injection (SQLi/XSS/Command)", "cwe": "CWE-89, CWE-79", "owasp": "A05:2025", "tier": "Core"},
    "C-VAL": {"name": "Input Validation at Boundary", "cwe": "CWE-20", "owasp": "A05:2025", "tier": "Core"},
    "C-AUTH": {"name": "Authentication & Session Handling", "cwe": "CWE-287, CWE-352", "owasp": "A07:2025", "tier": "Core"},
    "C-CFG": {"name": "Security Misconfiguration & Secrets", "cwe": "CWE-16, CWE-798", "owasp": "A02:2025", "tier": "Core"},
    "C-LOG": {"name": "Safe Logging & Auditing", "cwe": "CWE-532, CWE-778", "owasp": "A09:2025", "tier": "Core"},
    "C-SEC": {"name": "Hardcoded Secrets / Key Management", "cwe": "CWE-798", "owasp": "A02:2025", "tier": "Core"},
    "F-SC": {"name": "Software Supply Chain Security", "cwe": "CWE-1104", "owasp": "A03:2025", "tier": "Full"},
    "F-CRY": {"name": "Cryptographic Failures (Argon2/AES-GCM)", "cwe": "CWE-327", "owasp": "A04:2025", "tier": "Full"},
    "F-DES": {"name": "Insecure Design / Lockout Policies", "cwe": "CWE-1173", "owasp": "A06:2025", "tier": "Full"},
    "F-INT": {"name": "Integrity & Safe Deserialization", "cwe": "CWE-502", "owasp": "A08:2025", "tier": "Full"},
    "F-EXC": {"name": "Exceptional Conditions & Exception Handling", "cwe": "CWE-755", "owasp": "A10:2025", "tier": "Full"},
    "F-PATH": {"name": "Path Traversal & Safe File Operations", "cwe": "CWE-22", "owasp": "N/A", "tier": "Full"},
    "F-MASS": {"name": "Mass Assignment Protection", "cwe": "CWE-915", "owasp": "N/A", "tier": "Full"},
    "F-RED": {"name": "Open Redirect Protection", "cwe": "CWE-601", "owasp": "N/A", "tier": "Full"},
    "F-TOC": {"name": "Race Condition / TOCTOU", "cwe": "CWE-367", "owasp": "N/A", "tier": "Full"},
    "F-DOS": {"name": "Resource Exhaustion & DoS / Rate Limit", "cwe": "CWE-400", "owasp": "N/A", "tier": "Full"},
    "F-LLM": {"name": "LLM Top 10 (Prompt Injection / Leakage)", "cwe": "LLM01-10", "owasp": "LLM Top 10", "tier": "Full"},
    "F-ASI": {"name": "Agentic ASI01-10 (Goal Hijack / Tool Misuse)", "cwe": "ASI01-10", "owasp": "Agentic Top 10", "tier": "Full"},
    "F-CMP": {"name": "Compliance (EU AI Act / DSGVO / GDPR)", "cwe": "N/A", "owasp": "N/A", "tier": "Full"},
    "F-FIT": {"name": "Architectural Fitness & VSA Drift", "cwe": "CWE-1061, CWE-1173", "owasp": "N/A", "tier": "Full"},
    "F-MCP": {"name": "Model Context Protocol & Disclosure", "cwe": "CWE-200, CWE-1188", "owasp": "N/A", "tier": "Full"},
    "F-RLM": {"name": "Recursive Language Models & REPL Safety", "cwe": "CWE-94, CWE-400", "owasp": "ASI02, LLM01", "tier": "Full"},
}

ARCHETYPE_RULES = [
    {
        "name": "HTTP Controller / Route Handler",
        "matchers": ["controller", "handler", "route", "api", "/handlers/"],
        "core": ["C-AC", "C-INJ", "C-VAL", "C-CFG"],
        "full": ["F-EXC", "F-MASS", "F-RED", "F-DOS", "F-FIT"]
    },
    {
        "name": "DB Repository / DAO Layer",
        "matchers": ["repository", "dao", "query", "database", "/repositories/"],
        "core": ["C-INJ", "C-AC"],
        "full": ["F-TOC", "F-FIT"]
    },
    {
        "name": "Auth / Session / Token Module",
        "matchers": ["auth", "session", "token", "jwt", "login", "password"],
        "core": ["C-AUTH", "C-AC", "C-CFG"],
        "full": ["F-CRY", "F-INT", "F-DES"]
    },
    {
        "name": "Input DTO / Schema Validator",
        "matchers": ["schema", "dto", "validator", "validation", "/schemas/"],
        "core": ["C-VAL", "C-INJ"],
        "full": ["F-MASS"]
    },
    {
        "name": "External API / Outbound Client",
        "matchers": ["client", "outbound", "fetcher", "http_client"],
        "core": ["C-AC", "C-LOG"],
        "full": ["F-CRY", "F-INT", "F-DOS"]
    },
    {
        "name": "Background Job / Worker / Scheduler",
        "matchers": ["worker", "job", "queue", "scheduler", "cron"],
        "core": ["C-LOG"],
        "full": ["F-INT", "F-DOS", "F-LLM", "F-ASI", "F-FIT"]
    },
    {
        "name": "Config / Bootstrap / Env Loader",
        "matchers": ["config", "env", "bootstrap", "setting"],
        "core": ["C-CFG", "C-SEC"],
        "full": ["F-SC", "F-CRY", "F-SEC"]
    },
    {
        "name": "Logging / Observability",
        "matchers": ["logger", "logging", "metric", "tracer"],
        "core": ["C-LOG"],
        "full": []
    },
    {
        "name": "File Upload / Download Handler",
        "matchers": ["upload", "download", "storage", "file_service"],
        "core": ["C-VAL", "C-AC"],
        "full": ["F-PATH", "F-DOS"]
    },
    {
        "name": "Template / View / HTML Renderer",
        "matchers": ["view", "template", "render", "component", "ui"],
        "core": ["C-INJ", "C-CFG"],
        "full": ["F-RED"]
    },
    {
        "name": "Deserialization / Parser / Import",
        "matchers": ["parser", "import", "deserialize", "xml", "json_parser"],
        "core": ["C-VAL"],
        "full": ["F-INT", "F-DOS"]
    },
    {
        "name": "LLM / Agent Orchestration",
        "matchers": ["agent", "llm", "prompt", "chain", "rag", "fusion"],
        "core": ["C-AC", "C-VAL"],
        "full": ["F-LLM", "F-ASI", "F-CMP", "F-MCP", "F-RLM", "F-FIT"]
    }
]

def classify_archetype(filepath: str) -> Tuple[List[str], List[str], List[str]]:
    """
    Classifies a filepath into archetypes and returns (archetype_names, core_criteria, full_criteria).
    """
    path_lower = filepath.lower()
    matched_names = []
    core_set = set()
    full_set = set()

    for rule in ARCHETYPE_RULES:
        if any(m in path_lower for m in rule["matchers"]):
            matched_names.append(rule["name"])
            core_set.update(rule["core"])
            full_set.update(rule["full"])

    if not matched_names:
        matched_names = ["General Module"]
        core_set = {"C-VAL", "C-LOG"}
        full_set = {"F-EXC"}

    return matched_names, sorted(list(core_set)), sorted(list(full_set))

def build_predictive_review_gate(filepath: str, tier: str = "Full") -> str:
    """
    Builds a mandatory Predictive Review Gate markdown block for a given file path
    to inject into LLM CodeMonkey / Specification prompts.
    """
    matched_names, core_criteria, full_criteria = classify_archetype(filepath)
    active_criteria = core_criteria + (full_criteria if tier.lower() == "full" else [])
    
    gate_md = f"### PREDICTIVE REVIEW GATE (Mandatory Contract IDs for `{os.path.basename(filepath)}`)\n"
    gate_md += f"**Detected Archetype(s):** {', '.join(matched_names)}\n"
    gate_md += f"**Active Contract Tier:** {tier}\n\n"
    gate_md += "The code generated for this file MUST explicitly enforce defensive logic for every single mapped Contract ID:\n"
    
    for cid in active_criteria:
        info = CRITERIA_MAP.get(cid, {"name": cid, "cwe": "N/A", "owasp": "N/A"})
        gate_md += f"- `[{cid}]` **{info['name']}** (CWE: {info['cwe']}, OWASP: {info['owasp']})\n"
        
    gate_md += "\n*Requirement: CodeMonkey must not omit any of the above criteria in implementation.*"
    return gate_md

if __name__ == "__main__":
    test_paths = [
        "src/features/user_auth/handlers/login.controller.ts",
        "src/features/user_auth/repositories/user.repository.ts",
        "src/features/user_auth/schemas/login.schema.ts"
    ]
    for p in test_paths:
        print("="*60)
        print(build_predictive_review_gate(p))
