---
type: SecurityContract
title: CodeUltra Review Contract (Master)
description: Single source of truth for Greenfield design gates and Brownfield security audits.
resource: "/contracts/review_contract.md"
timestamp: "2026-07-26T12:30:33.069592+00:00"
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
