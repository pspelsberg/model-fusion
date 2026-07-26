---
type: SecurityRuleSet
title: OWASP Top 10 (2025 Enforcement)
description: Hardened web crypto, input sanitization, and SSRF prevention guards.
resource: "/contracts/owasp_top10.md"
timestamp: "2026-07-26T12:30:33.069592+00:00"
tags: [security, owasp, web-crypto, xss, ssrf]
---

# OWASP Top 10 (2025 Enforcement Rules)

- **A01: Broken Access Control:** Enforce JWT/Session token authorization on all non-public endpoints.
- **A02: Cryptographic Failures:** Require AES-256-GCM or AES-256-CTR with HMAC SHA-256 authentication for vault secrets.
- **A03: Injection & XSS:** Mandate strict HTML sanitization and parametrized query bindings.
- **A10: Server-Side Request Forgery (SSRF):** Enforce private IP and loopback blocklists on outbound HTTP requests.
