---
type: SecurityRuleSet
title: CWE Vulnerability & File DoS Guards
description: Memory bounds, safe path traversal, and anti-deadlock thread locks.
resource: "/contracts/cwe_guards.md"
timestamp: "2026-07-26T11:04:50.428112+00:00"
tags: [security, cwe, path-traversal, dos, thread-safety]
---

# CWE Vulnerability Guards

- **CWE-22 (Path Traversal):** Disallow parent directory escapes (`..`) in user-supplied file paths.
- **CWE-400 (Resource Exhaustion / File DoS):** Enforce strict file size limits and stream chunking.
- **CWE-835 (Infinite Loop / Deadlock):** Mandate timeout limits on all synchronous network/thread waits.
