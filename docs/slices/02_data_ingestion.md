### 3-Zone Evaluation Matrix: CONCEPT_1 vs. CONCEPT_2

---

### **1. GUTER BEREICH (Bestätigte Patterns)**
✅ **Sicherheitsarchitektur**:
- Beide Konzepte priorisieren **Zero-Trust**, **OWASP-Compliance** und **explizite Vertrauensgrenzen**.
- **Idempotenz** wird in beiden durch **Idempotency Keys** und **DB-Constraints** gelöst.
- **Schema-Validation** wird durch **JSON Schema** und **Whitelist-Prinzip** abgesichert.

✅ **Datenquellenklassifizierung**:
- Klare **3-Stufen-Einteilung** (Low/Border/High-Trust) in beiden Konzepten.
- **TrustBoundary.yaml**-Registry (CONCEPT_2) und **Tabellenübersicht** (CONCEPT_1) sind äquivalent.

✅ **Secrets Management**:
- **HashiCorp Vault** wird in beiden als zentrale Lösung genannt.
- **Automatische Rotation** und **Least-Privilege-Prinzip** sind in beiden verankert.

✅ **State Management & Rollback**:
- **State Machines** und **Transactional Outbox** (CONCEPT_2) entsprechen den **Saga Patterns** und **Savepoints** (CONCEPT_1).

✅ **Technologie-Stack**:
- Ähnliche Empfehlungen für **PostgreSQL**, **Kafka**, **Redis** und **API-Gateways** (Kong/Apigee).

---

### **2. DISKUSSIONSBEREICH (Konflikte & Entscheidungen)**
⚠ **Idempotenz-Mechanismen**:
- **CONCEPT_1** setzt auf **Redis-Cache** für Idempotency Keys (einfach, aber zusätzlicher Service).
- **CONCEPT_2** nutzt **Bloom Filter in Redis + DB-Constraints** (skalierbarer, aber komplexer).
  → **Entscheidung**: Redis-Cache ist ausreichend für die meisten Use Cases. Bloom Filter lohnt nur bei extrem hohem Durchsatz (>10k req/s).

⚠ **Schema-Registry vs. JSON Schema**:
- **CONCEPT_1** empfiehlt **JSON Schema** mit `ajv` (flexibel, aber langsam in der Validierung).
- **CONCEPT_2** erwähnt **Schema Registry mit Avro/Protobuf** (performanter, aber starre Schema-Evolution).
  → **Entscheidung**: **JSON Schema** für einfache APIs, **Avro** für Hochleistungs-Pipelines (z. B. IoT).

⚠ **Rollback-Strategien**:
- **CONCEPT_1** beschreibt **Saga Pattern** und **Compensating Transactions** (komplex, aber robust).
- **CONCEPT_2** setzt auf **Transactional Outbox** (einfacher, aber weniger granular).
  → **Entscheidung**: **Transactional Outbox** ist ausreichend für die meisten Anwendungsfälle.

⚠ **Secrets-Injection in Kubernetes**:
- **CONCEPT_1** erwähnt **Sealed Secrets** und **External Secrets Operator**.
- **CONCEPT_2** geht nicht auf Kubernetes-Integration ein.
  → **Entscheidung**: **External Secrets Operator** ist die moderne Wahl für K8s.

⚠ **Monitoring & Observability**:
- **CONCEPT_1** schlägt **Prometheus + Grafana + ELK** vor.
- **CONCEPT_2** hat keine konkreten Empfehlungen.
  → **Entscheidung**: **Prometheus + Grafana** sind Standard, **ELK** kann durch **Loki** ersetzt werden.

---
### **3. SCHLECHTER BEREICH (Verworfene Ansätze)**
❌ **CONCEPT_1**:
- **WASM für Validierung**: Überkomplex für die meisten Use Cases. **JSON Schema + AJV** reicht aus.
- **Two-Phase Commit (2PC)**: Veraltet und fehleranfällig. **Saga Pattern** ist die moderne Alternative.

❌ **CONCEPT_2**:
- **Keine explizite Nennung von WAF** (OWASP Core Ruleset) → Sicherheitslücke für API-Angriffe.
- **Keine DB-Level-Constraints** (z. B. `NOT NULL`, `UNIQUE`) → Inkonsistenzen möglich.
- **Keine detaillierte Kubernetes-Integration** → Limitation für Cloud-native Umgebungen.

---
---
# FINAL FUSED SLICE SPECIFICATION
**Slice Name**: 02_data_ingestion

---

### **Architektur-Übersicht**
Der **Data Ingestion Controller & DB Repository Slice** folgt einer **API-first**, **modularen** und **sicheren** Pipeline-Architektur mit klaren Vertrauensgrenzen. Die Lösung integriert **Idempotenz**, **Schema-Validation**, **Secrets Management** und **Rollback-Strategien** nach Best Practices.

---

### **1. Datenquellen & Vertrauensgrenzen**
| **Quellentyp**       | **Vertrauensstufe** | **Vertrauensgrenze**               | **Authentifizierung**          | **Beispiel**               |
|----------------------|---------------------|------------------------------------|--------------------------------|----------------------------|
| Interne APIs         | Hoch                | Trusted Network (VPN/mTLS)         | mTLS, JWT                      | Microservice-Kommunikation |
| Externe APIs         | Mittel              | API-Gateway mit WAF               | OAuth2, API-Keys (rotierend)   | Public APIs                |
| Files (Upload)       | Niedrig             | DMZ mit Sandboxing (Capsule8)      | Signed Uploads (HMAC)          | CSV/JSON-Uploads          |
| IoT-Geräte           | Niedrig             | Edge-Device mit Zertifikat         | MQTT mit TLS + JWT             | Sensoren                   |
| DB-Replikation       | Hoch                | Physisch isoliertes Netzwerk       | Dedizierte Replikations-User   | Kafka → PostgreSQL         |

- **Vertrauensgrenze-Registry**:
  Eine `TrustBoundary.yaml`-Datei definiert für jede Datenquelle:
  - Zugriffsebene (Read/Write),
  - Datenmaskierungsregeln (PII-Filterung),
  - Protokoll- und Verschlüsselungsanforderungen (z. B. TLS 1.3).

---

### **2. Idempotenz & Race Conditions**
- **Idempotency Keys**:
  Jeder Datensatz erhält eine **UUIDv4-basierte `ingestion_id`** (z. B. `SHA256(source_id + timestamp + payload_hash)`).
  - **Redis-Cache** speichert Keys für 24h zur Duplikatsprüfung.
  - **DB-Constraints**: Eindeutiger Index auf `ingestion_id` + `ON CONFLICT DO NOTHING`.
- **Race-Condition-Handling**:
  - **Pessimistic Locking**: `SELECT ... FOR UPDATE` für kritische Operationen.
  - **Optimistic Concurrency**: E-Tags oder `@version`-Spalte für nicht-kritische Pfade.

---
### **3. Datenvalidierung & Schema-Escape**
- **Whitelist-basierte Validierung**:
  - **JSON Schema Validation** (z. B. mit `ajv` für Node.js) mit `additionalProperties: false`.
  - **SQL-Injection-Prävention**:
    - **Prepared Statements** (z. B. `pg-promise` für PostgreSQL),
    - **ORM mit Explicit Mapping** (z. B. TypeORM, Prisma),
    - **Metazeichen-Handling**: `sanitize_input()` für Strings (z. B. `htmlspecialchars`).
- **Schema-Registry** (optional):
  - **Avro/Protobuf** für Hochleistungs-Pipelines (z. B. IoT).

---
### **4. Secrets & Credential Management**
- **Dynamische Secrets**:
  - **HashiCorp Vault** oder **AWS Secrets Manager** für:
    - DB-Credentials (rotierend alle 30 Tage),
    - API-Keys (TTL: 1h),
    - TLS-Zertifikate (automatische Rotation).
  - **Kubernetes-Integration**:
    - **External Secrets Operator** für Secrets-Injection in Pods.
- **Rotation**:
  - Automatisiert via Vault (z. B. `vault read -field=password db/creds/ingest`).
  - **DB-Passwortrotation**: Zero-Downtime-Switching via PgBouncer.

---
### **5. State Transitions & Rollback-Strategie**
- **State Machine**:
  - **Zustände**: `QUEUED` → `VALIDATING` → `TRANSFORMING` → `PERSISTING` → `COMMITTED`.
  - **Transition-Logik**: Protokollierung in `ingestion_states`-Tabelle.
- **Rollback-Mechanismen**:
  - **Transactional Outbox**: Bei Fehlern → `ROLLBACK` + Dead Letter Queue (DLQ).
  - **Compensation-Transaktionen**: Für teilweisen Erfolg (z. B. `DELETE FROM ... WHERE ingestion_id = X`).
- **Crash-Recovery**:
  - **IngestionReconciler**-Service startet bei Neustart und verarbeitet unvollendete Zustände.

---
### **6. Technologie-Stack**
| **Komponente**           | **Technologie**               | **Begründung**                     |
|--------------------------|-------------------------------|------------------------------------|
| API-Gateway              | Kong / Apigee                 | WAF, Rate-Limiting, Authentifizierung |
| Ingestion Controller     | Node.js (Express) / Go        | Performant, gute Schema-Validation-Libs |
| Datenvalidierung         | AJV (JSON Schema)             | Hohe Performance                   |
| Transient Storage        | Apache Kafka                  | Skalierbar, persistente Offsets     |
| Datenbank                | PostgreSQL (mit TimescaleDB)  | ACID-Compliance, JSONB-Support     |
| Secrets Management       | HashiCorp Vault / AWS SM      | Enterprise-Grade, Audit-Logs       |
| Kubernetes-Integration   | External Secrets Operator     | Moderne Secrets-Verwaltung          |
| Monitoring               | Prometheus + Grafana          | Standard für Observability         |
| Security-Testing         | OWASP ZAP Proxy               | Automatisierte API-Sicherheitstests|

---
### **7. Security-Maßnahmen (OWASP/CWE)**
| **Angriffsvektor**       | **Gegenmaßnahme**                          | **Technologie**               |
|--------------------------|--------------------------------------------|-------------------------------|
| Schema-Injection         | JSON Schema Validation + Prepared Statements | AJV, pg-promise               |
| SQL-Injection            | Prepared Statements + ORM                  | TypeORM, Prisma               |
| Duplikate/Race Conditions| Idempotency Keys + Pessimistic Locking    | Redis, PostgreSQL             |
| Secrets-Leak             | Vault + External Secrets Operator         | HashiCorp Vault, K8s Operator |
| State Inconsistency      | State Machine + Transactional Outbox      | Kafka, PostgreSQL WAL         |
| API-Angriffe             | WAF (OWASP Core Ruleset) + OAuth2          | Kong, Keycloak                |

---
### **8. Next Steps für die Umsetzung**
1. **Proof of Concept (PoC)**:
   - Minimal-Stack mit Kong + Go-Controller + PostgreSQL.
   - Testfälle:
     - Schema-Injection (z. B. SQLi in JSON),
     - Race Condition (gleiche `ingestion_id`),
     - Secrets-Rotation (Vault + DB).

2. **Sicherheitsaudit**:
   - **OWASP ZAP Proxy** für API-Tests.
   - **Penetrationstest** (z. B. Burp Suite).

3. **Skalierung**:
   - **Horizontal Scaling** für Controller (K8s HPA).
   - **Sharding** für PostgreSQL (z. B. nach `user_id`).

---
### **9. Freigabeempfehlung**
✅ **Go-Live** nach:
- Bestehen des PoC,
- Abschluss des Sicherheitsaudits,
- Dokumentation der State Machine und Trust Boundaries.