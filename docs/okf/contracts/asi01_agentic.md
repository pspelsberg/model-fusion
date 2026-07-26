---
type: SecurityRuleSet
title: OWASP Agentic ASI01-ASI10 Safety Guards
description: Prevention of autonomous LLM tool misuse, prompt injection, and infinite loops.
resource: "/contracts/asi01_agentic.md"
timestamp: "2026-07-26T12:30:33.069592+00:00"
tags: [security, agentic, asi01, prompt-injection, sandboxing]
---

# OWASP Agentic ASI01-ASI10 Safety Guards

- **ASI01: Goal Alignment & Task Bounding:** Limit recursive agent sub-tasks and loop iterations.
- **ASI02: Tool Misuse Prevention:** Enforce explicit path verification before file read/write operations.
- **ASI05: Indirect Prompt Injection:** Neutralize unauthenticated external web inputs before LLM ingestion.
