# Software Requirements Specification: Keylime Monitoring Dashboard

* **Source Document:** `slides/20260226-Keylime-Monitoring-Tool`
* **Initial Date:** 2026-04-13
* **Methodology:** Spec-Driven Development (SDD)
* **RFC 2119 Keywords:** MUST, MUST NOT, SHALL, SHALL NOT, SHOULD, SHOULD NOT, RECOMMENDED, MAY, OPTIONAL

---

> ## Inline Review Summary
>
> **Reviewer:** Principal QA Architect & SDD Agile Coach | **Review Date:** 2026-04-09
>
> * **Non-deterministic assertions resolved (6 instances):** Gherkin scenarios using "MUST be disabled or hidden" — an ambiguous assertion preventing deterministic test automation — have been corrected. RBAC-denied actions now assert "MUST NOT be rendered" (feature absent for unauthorized role); state-based restrictions assert "MUST be disabled" (control present but precondition unmet).
> * **Multi-action scenarios decomposed (3 instances):** FR-020 (IMA Log), FR-035 (Policy Diff), and SR-003 (Operator RBAC) each contained multiple When/Then blocks in a single scenario. Each has been split into atomic scenarios per BDD single-outcome principle.
> * **RFC 2119 negation normalized:** "no X MUST be sent" rewritten to "the System MUST NOT send X" for consistency with RFC 2119 standard negation form (FR-004).
> * **Cross-references added:** SR-014 (PoP Token Privacy) now explicitly cross-references SR-013 (Data Minimization) to clarify their relationship and prevent redundant test coverage.

---

## 1. Core Objective

The Keylime Monitoring Dashboard (the "System") is a web-based security operations platform that provides centralized monitoring, management, and compliance capabilities for Keylime remote attestation infrastructure. It consumes Keylime's existing Verifier and Registrar REST APIs (v2 pull-mode and v3 push-mode) via mTLS without requiring any modification to Keylime components. The System targets Security Operations (SecOps) teams, System Administrators, Compliance Officers, and DevSecOps engineers.

The System transforms Keylime from a CLI-driven security tool into a visual operations platform, reducing mean time to detect (MTTD) attestation failures from hours to seconds, centralizing policy and certificate lifecycle management, and providing tamper-evident audit trails for compliance reporting.

**Technical Architecture:** React.js + TypeScript SPA frontend, Rust (Axum) async backend, TimescaleDB for production time-series storage (SQLite supported for development and small deployments), Redis for production caching (in-memory fallback when unavailable), mTLS + rustls for Keylime API communication. A hexagonal repository abstraction (`Arc<dyn Trait>`) decouples business logic from storage, enabling backend portability across database and cache implementations. An alternative Cockpit plugin frontend (`cockpit-keylime`) — built with React + PatternFly 6 + esbuild — MAY be deployed as a Cockpit-native plugin running inside Cockpit (:9090), communicating with the same backend through `cockpit-bridge` (FR-088 through FR-094). The standalone SPA and the Cockpit plugin are parallel deployment options; the backend API remains unchanged.

---

## 2. Requirements Inventory Table

<!-- CHANGED: Added Status column to all Section 2 inventory tables, mirroring SDD Section 6 (the source of truth) with identical semantics; update both columns in the same change whenever a requirement's implementation state changes -->

**Status semantics:** The `Status` column records implementation state and MUST be updated whenever a requirement's implementation state changes. It mirrors the `Status` column of the SDD Section 6 traceability matrix, which is the source of truth; `scripts/implementation_status.py` rejects any disagreement between the two:

* `Implemented` — functional path shipped in the deployment mode(s) the requirement targets
* `Partial` — surface exists but a core path is stub, placeholder, synthetic, or config-only
* `Not implemented` — no functional path yet (design only)
* `Removed` — requirement withdrawn from the SRS
* `Unused` — identifier reserved but never assigned (excluded from denominators, like `Removed`)

Status records implementation, not verification: a requirement is *verified* only via its Gherkin scenarios in this SRS and the corresponding BDD tags in `keylime-webtool-test`.

### 2.1 Functional Requirements

| Req ID | Description | RFC Level | Traceability Source | Status |
|--------|-------------|-----------|---------------------|----------|
| FR-001 | Fleet overview KPI dashboard | MUST | Dashboard - Key Performance Indicators | Implemented |
| FR-002 | KPI data auto-refresh with configurable interval | MUST | Dashboard - Key Performance Indicators | Partial |
| FR-003 | Sidebar navigation with core modules | MUST | Dashboard - Navigation Structure | Implemented |
| FR-004 | Global agent search by UUID, IP, or hostname | MUST | Dashboard - Navigation Structure | Implemented |
| FR-005 | Time range selector for data filtering | MUST | Dashboard - Navigation Structure | Implemented |
| FR-006 | Auto-refresh toggle for live updates | MUST | Dashboard - Navigation Structure | Implemented |
| FR-007 | CSV/JSON data export for compliance reporting | MUST | Dashboard - Navigation Structure | Partial |
| FR-008 | Dark/Light mode theme preference | MAY | Dashboard - Navigation Structure | Implemented |
| FR-009 | In-app notification system with badge count | MUST | Dashboard - Navigation Structure | Implemented |
| FR-010 | Email/Slack integration for critical alerts | SHOULD | Dashboard - Navigation Structure | Partial |
| FR-011 | Configurable alert severity thresholds | MUST | Dashboard - Key Performance Indicators | Partial |
| FR-012 | Agent fleet list view with sortable columns | MUST | Agent Fleet - List View | Implemented |
| FR-013 | Agent list pagination | MUST | Agent Fleet - List View | Implemented |
| FR-014 | Advanced multi-criteria agent filtering | MUST | Agent Fleet - Filtering and Search | Implemented |
| FR-015 | IP address filtering with CIDR range support | MUST | Agent Fleet - Filtering and Search | Partial |
| FR-016 | Bulk operations on selected agents | MUST | Agent Fleet - Filtering and Search | Implemented |
| FR-017 | Topology/map view for agent distribution | MAY | Agent Fleet - Map and Topology View | Not implemented |
| FR-018 | Agent detail view with info cards | MUST | Agent Detail - Overview Panel | Implemented |
| FR-019 | Agent actions (Reactivate, Stop, Delete, Force Attest) | MUST | Agent Detail - Overview Panel | Implemented |
| FR-020 | Agent detail six-tab deep-dive | MUST | Agent Detail - Tabs and Sub-Views | Implemented |
| FR-021 | PCR values monitoring with diff and expected vs actual | MUST | Agent Detail - PCR Values View | Implemented |
| FR-022 | PCR change detection with acknowledge/investigate | MUST | Agent Detail - PCR Values View | Not implemented |
| FR-023 | Cross-tab navigation (PCR→IMA, cert→Certificates) | SHOULD | Agent Detail - Tabs and Sub-Views (2/2) | Partial |
| FR-024 | Attestation analytics overview (volume, failures, latency) | MUST | Attestation Analytics - Overview Dashboard | Implemented |
| FR-025 | Failure categorization by type and severity | MUST | Attestation Analytics - Failure Analysis | Implemented |
| FR-026 | Automatic failure correlation across agents | MUST | Attestation Analytics - Automatic Correlation | Partial |
| FR-027 | Root cause suggestion and recommended actions (distinct from FR-026 grouping) | MUST | Attestation Analytics - Actionable Insights | Partial |
| FR-028 | One-click policy rollback from incident view | SHOULD | Attestation Analytics - Actionable Insights | Partial |
| FR-029 | Push mode (v3 API) attestation analytics | MUST | Attestation Analytics - Push Mode | Implemented |
| FR-030 | Verification pipeline stage visualization | MUST | Verification Pipeline - Flow Visualization | Partial |
| FR-031 | Per-stage verification timing and metrics | MUST | Verification Pipeline - Stage Metrics | Partial |
| FR-032 | IMA quote progress tracking with gap detection | MUST | Verification Pipeline - Quote Progress Tracking | Not implemented |
| FR-033 | Unified policy list view (IMA & MB) with kind discriminator | MUST | Policy Management - IMA Policies | Implemented |
| FR-034 | Policy CRUD with inline editor and syntax highlighting | MUST | Policy Management - Policy Editor | Implemented |
| FR-035 | Policy versioning with change history and rollback | MUST | Policy Management - Policy Editor | Implemented |
| FR-036 | Measured boot policy management | MUST | Policy Management - Policy Editor | Partial |
| FR-037 | Policy assignment matrix | MUST | Policy Management - Policy Editor | Implemented |
| FR-038 | Pre-update policy impact analysis | MUST | Policy Management - Impact Analysis | Implemented |
<!-- CHANGED: FR-039 removed — Admin authorization alone is sufficient for policy changes; two-person rule dropped -->
| ~~FR-039~~ | ~~Two-person rule for policy changes~~ | ~~MUST~~ | ~~Removed — Admin permissions suffice without a second approval~~ | Removed |
| FR-040 | *(Unused)* | — | — | Unused |
| FR-041 | Change management integration (ServiceNow, Jira) | MAY | Policy Management - Change Management Integration | Not implemented |
| FR-042 | Security audit event log with filtering | MUST | Security Audit - Event Log Dashboard | Implemented |
| FR-043 | Authorization tracking by action and identity type | MUST | Security Audit - Authorization Tracking | Partial |
| FR-044 | Identity verification event monitoring | MUST | Security Audit - Identity Verification Events | Not implemented |
| FR-045 | Anomaly detection on authorization patterns | SHOULD | Security Audit - Authorization Tracking | Not implemented |
| FR-046 | Revocation notification channel monitoring | MUST | Revocation - Notification Channels | Partial |
| FR-047 | Alert management dashboard with lifecycle workflow | MUST | Revocation - Alert Workflow | Implemented |
| FR-048 | Alert auto-escalation after SLA timeout | SHOULD | Revocation - Alert Workflow | Implemented |
| FR-049 | Alert auto-resolve on successful re-attestation | MUST | Revocation - Alert Workflow | Partial |
| FR-050 | Unified certificate view (EK, AK, mTLS) | MUST | Certificate Management - Overview | Implemented |
| FR-051 | Certificate expiry dashboard with tiered warnings | MUST | Certificate Management - Expiry Dashboard | Implemented |
| FR-052 | Certificate detail inspection (EK, AK, mTLS) and chain visualization | MUST | Certificate Management - Operations | Partial |
| ~~FR-053~~ | ~~Automated certificate renewal workflow~~ | ~~SHOULD~~ | ~~Removed — no Keylime API for renewal~~ | Removed |
| FR-054 | Pull mode attestation monitoring | MUST | Attestation Modes - Pull Mode Monitoring | Implemented |
| FR-055 | Push mode attestation monitoring | MUST | Attestation Modes - Push Mode Monitoring | Implemented |
| FR-056 | Mixed mode unified views | MUST | Attestation Modes - Comparative View | Partial |
| FR-057 | Backend connectivity status dashboard | MUST | Integration Status - Backend Connectivity | Implemented |
| FR-058 | Durable attestation backend monitoring | MUST | Integration Status - Durable Attestation | Partial |
| FR-059 | Compliance framework mapping reports | MUST | Compliance - Framework Mapping | Implemented |
| FR-060 | One-click compliance report export (PDF/CSV) | MUST | Compliance - Framework Mapping | Partial |
| FR-061 | Tamper-evident hash-chained audit logging | MUST | Compliance - Tamper-Evident Audit Logging | Partial |
| FR-062 | Incident response ticketing integration | SHOULD | Incident Response - Integration | Not implemented |
| FR-063 | SIEM integration (Syslog, Splunk HEC, ECS, Prometheus, OpenTelemetry) | MUST | Incident Response - Integration | Partial |
| FR-064 | Verifier reachability, latency, and capacity monitoring | MUST | System Performance - Verifier Metrics | Implemented |
| FR-065 | Database connection pool monitoring (dashboard backend) | MUST | System Performance - Verifier Metrics | Partial |
| FR-066 | API response time tracking | MUST | System Performance - Verifier Metrics | Partial |
| FR-067 | Live configuration view with drift detection | MUST | System Performance - Configuration Monitoring | Partial |
| FR-068 | Capacity planning projections | SHOULD | System Performance - Key Metrics | Partial |
| FR-069 | Agent state machine visualization (pull + push) | MUST | Keylime - Agent State Machine / Push Mode | Implemented |
| FR-070 | API version distribution visualization | MUST | Integration Status - Backend Connectivity | Not implemented |
| FR-071 | AI Assistant with Keylime MCP integration | SHOULD | AI Assistant - Conversational Interface | Not implemented |
| FR-072 | Runtime Keylime connection URL configuration | MUST | Settings - Keylime Connection | Implemented |
| FR-073 | mTLS certificate configuration UI | MUST | Settings - Certificate Configuration | Implemented |
| FR-074 | Mock/Production environment toggle | MUST | Settings - Environment Switching | Implemented |
| FR-075 | Hierarchical TOML configuration with env override (Rust agent parity) | MUST | Settings - Configuration Persistence | Implemented |
| FR-076 | Sidebar visibility toggle (hamburger button) | MUST | Dashboard - Navigation Structure | Implemented |
| FR-077 | Webtool backend health check with polling | MUST | Integration Status - Backend Connectivity | Implemented |
| FR-078 | Timezone selection with auto-detect | SHOULD | Settings - Visualization | Implemented |
| FR-079 | Date format selection for timestamp rendering | MUST | Settings - Visualization | Implemented |
| FR-080 | Time format selection (12h/24h) for timestamp rendering | MUST | Settings - Visualization | Implemented |
| FR-081 | Sidebar alert indicator for integration service outages | MUST | Dashboard - Navigation Structure | Implemented |
| FR-082 | Agent ID hyperlinks in failure categorization list | MUST | Attestation Analytics - Failure Categorization | Implemented |
| FR-083 | Copy-to-clipboard button in Raw Data source selector toolbar | MUST | Agent Detail - Raw Data | Implemented |
| FR-084 | Fleet Overview KPI card drill-down navigation | SHOULD | Dashboard - Key Performance Indicators | Implemented |
| FR-085 | Alert Center distribution pie charts (by severity, type, state) | MUST | Revocation - Alert Workflow | Implemented |
| FR-086 | Integrations topology view with SSH connect (Production mode only) | SHOULD | Integration Status - Backend Connectivity | Implemented |
| FR-087 | Background attestation observation recording independent of frontend | MUST | Attestation Analytics - Overview Dashboard | Implemented |
| FR-088 | Cockpit plugin manifest and sidebar registration | MUST | Cockpit Plugin - Deployment Model | Implemented |
| FR-089 | REST communication via cockpit.http() bridge proxy | MUST | Cockpit Plugin - Communication | Implemented |
| FR-090 | Real-time WebSocket via websocket-stream1 raw channel | MUST | Cockpit Plugin - Communication | Implemented |
| FR-091 | mTLS certificate configuration via cockpit-bridge tls options | MUST | Cockpit Plugin - Security | Partial |
| FR-092 | PAM-based authentication for Cockpit deployments | MUST | Cockpit Plugin - Authentication | Implemented |
| FR-093 | RPM packaging and /usr/share/cockpit/ installation | MUST | Cockpit Plugin - Packaging | Implemented |
| FR-094 | Conditional plugin visibility via manifest conditions | SHOULD | Cockpit Plugin - Deployment Model | Implemented |
| FR-095 | Registrar reachability, latency, and registration monitoring | MUST | System Performance - Registrar Metrics | Partial |
| FR-096 | Revocation notification ingestion, persistence, and history | MUST | Revocation - Notification Channels | Implemented |
| FR-097 | Verifier webhook notification receiver endpoint | SHOULD | Revocation - Notification Channels | Implemented |
| FR-098 | Keylime severity and event mapping into dashboard alerts | MUST | Revocation - Alert Workflow | Implemented |
| FR-099 | Agent detail last failure event context (severity_level, last_event_id) | MUST | Agent Detail - Overview Panel | Implemented |
| FR-100 | Real-time notification delivery via WebSocket notifications channel with toast | MUST | Dashboard - Navigation Structure | Implemented |
| FR-101 | Externally deleted agent detection via reconciliation | SHOULD | Revocation - Alert Workflow | Implemented |
| FR-102 | Direct Mode activation via environment segmented control (Mock/Production/Direct), production-only | MUST | Settings - Environment Switching | Implemented |
| FR-103 | Direct Mode browser-side connection persistence and backend surface suppression | MUST | Settings - Configuration Persistence | Implemented |
| FR-104 | Direct Mode fleet and agent reads directly from Verifier/Registrar APIs via polling | MUST | Agent Fleet - List View | Implemented |
| FR-105 | Direct Mode agent management operations against Verifier/Registrar (add, reactivate, delete) | MUST | Agent Detail - Overview Panel | Implemented |
| FR-106 | Direct Mode capability gating with persistent mode indicator | MUST | Dashboard - Navigation Structure | Implemented |
| FR-107 | Direct Mode mTLS client certificate handling without proxy (browser/OS keystore) | MUST | Security - mTLS | Implemented |
| FR-108 | Direct Mode Verifier/Registrar reachability, error handling, and stale-data marking | MUST | Integration Status - Backend Connectivity | Implemented |
| FR-109 | Chained delete: optional Registrar registration removal offered in the delete confirmation dialog | MUST | Agent Detail - Overview Panel | Implemented |
| FR-110 | Attestation Analytics KPI result filtering via clickable Failed and Timed Out cards | MUST | Attestation Analytics - Overview Dashboard | Implemented |
| FR-111 | Paginated failure categorization list with entries-per-page selector on the Attestations view | MUST | Attestation Analytics - Failure Analysis | Implemented |
| FR-112 | Server-side pagination on the failure list API (page and page size parameters) | MUST | Attestation Analytics - Failure Analysis | Implemented |
| FR-113 | "Show All" reset control clearing the Attestation Analytics result filter | MUST | Attestation Analytics - Overview Dashboard | Implemented |
| FR-114 | Unified paginated Failures list on the Attestation Analytics view replacing the failure categorization and stored-records lists | MUST | Attestation Analytics - Failure Analysis | Implemented |
| FR-115 | Unified alert generation and deduplication across polling, notifications, thresholds, and domain conditions | MUST | Revocation - Alert Workflow | Partial |
| FR-116 | Admin-configurable backend hierarchical settings surface (env > file > default) | MUST | Settings - Configuration Persistence | Not implemented |
| FR-117 | Paginated Alert Center list with entries-per-page selector | MUST | Revocation - Alert Workflow | Implemented |
| FR-118 | Server-side pagination on the alert list API (page and page size parameters) | MUST | Revocation - Alert Workflow | Implemented |
| FR-119 | Agent fleet source reconciliation (Verifier ∪ Registrar) with unmanaged-registration surfacing | MUST | Agent Fleet - List View | Not implemented |
| FR-120 | Registrar/Verifier registration drift detection via reconciliation | SHOULD | Revocation - Alert Workflow | Not implemented |
| FR-121 | Paginated correlated incident list with entries-per-page selector on the Attestations view | MUST | Attestation Analytics - Automatic Correlation | Not implemented |
| FR-122 | Server-side pagination on the correlated incident list API (page and page size parameters) | MUST | Attestation Analytics - Automatic Correlation | Not implemented |
| FR-123 | Differentiated alarm color palette per alert type (orange, brown, black tones) | MUST | Dashboard - Alert Visual Encoding | Not implemented |
| FR-124 | Bulk notification selection and mark-as-read (select all, mark all read) | MUST | Dashboard - Navigation Structure | Not implemented |

<!-- CHANGED: Added FR-124 for bulk notification selection and mark-as-read — notification panel supports per-row checkboxes, header select-all (tri-state), and bulk mark-as-read via the bulk read API so operators can clear 48+ unread notifications without per-row clicks -->

<!-- CHANGED: Added FR-123 for differentiated alarm color palette — alert types MUST use distinct hues across red, orange, brown, and black/grey tones instead of uniform red, with light/dark theme variants and WCAG 2.1 AA contrast, so Service Down, Attestation Failure, and other alarm categories are instantly distinguishable -->

<!-- CHANGED: Added FR-121 and FR-122 for paginating the correlated incident list on the Attestations view — the frontend renders the incident list in pages with an entries-per-page selector and the backend incident list endpoint accepts page and page size parameters, mirroring the Attestation Analytics pagination scheme (FR-111, FR-112) and the Alert Center scheme (FR-117, FR-118), so Attestations page load time no longer scales with the total incident count -->

<!-- CHANGED: Added FR-117 and FR-118 for paginating the alert list on the Alert Center view — the frontend renders the list in pages with an entries-per-page selector and the backend alert list endpoint accepts page and page size parameters, mirroring the Attestation Analytics pagination scheme (FR-111, FR-112), so Alert Center page load time no longer scales with the total alert count -->

<!-- CHANGED: Marked FR-117 and FR-118 Implemented — paginated alert list shipped in keylime-webtool-backend (FR-118 API) and keylime-webtool-frontend (FR-117 view); verified against the FR-117/FR-118 Gherkin scenarios (backend alerts_pagination integration tests and frontend Alerts/ListPagination tests pass) -->

<!-- CHANGED: Added FR-116 for an Admin-only backend environment settings surface — environment-variable-backed configuration was invisible to the frontend and required env edits plus a restart to change -->

<!-- CHANGED: Added FR-115 for unified alert generation and deduplication across polling observations (FR-087), ingested notifications (FR-098), thresholds (FR-011), and domain conditions — previously no normative path existed from a polling-detected failure to an FR-047 alert, so failing/timing-out agents could exist with zero alerts -->

<!-- CHANGED: Added FR-114 for a single unified "Failures" list on the Attestation Analytics view, replacing the two parallel lists (the FR-025 failure categorization list and the unbounded FR-087 stored-records list) — duplicate lists whose unbounded half made Attestations page load time scale linearly with the total failure count; the unified list is served solely by the paginated failure list API (FR-112) -->

<!-- CHANGED: Added FR-102 through FR-108 for Direct Mode — backend-less frontend operating directly against Verifier/Registrar APIs -->

<!-- CHANGED: Added FR-113 for a "Show All" button on the Attestation Analytics view — clicking the active Failed/Timed Out card (FR-110) already clears the filter, but an explicit reset control makes restoring the unfiltered graphs discoverable -->

<!-- CHANGED: Added FR-111 and FR-112 for paginating the failure categorization list — the frontend renders the list in pages with an entries-per-page selector and the backend failure list endpoint accepts page and page size parameters, so Attestations page load time no longer scales with the total failure count -->

<!-- CHANGED: Added FR-109 for chained delete — the delete confirmation dialog offers an optional Registrar registration removal step, mirroring the separate delete/regdelete semantics of upstream keylime_tenant -->

<!-- CHANGED: Added FR-110 for clickable Failed and Timed Out KPI cards on the Attestation Analytics view — the cards act as in-page result filters instead of static text boxes -->

<!-- CHANGED: Added FR-119 and FR-120 for agent-fleet source reconciliation and registration drift detection — the agent list/search unions the Verifier and Registrar UUID lists (tagging each row verifier/registrar/both), surfaces Registrar-only "unmanaged" registrations behind an off-by-default filter chip without fabricating attestation data, and reports one-source UUIDs from the NFR-020 sweep as info-level notifications plus audit entries, mirroring FR-101 -->

### 2.2 Non-Functional Requirements

| Req ID | Description | RFC Level | Traceability Source | Status |
|--------|-------------|-----------|---------------------|----------|
| NFR-001 | KPI data refresh within 30 seconds | MUST | Dashboard - Key Performance Indicators | Implemented |
| NFR-002 | Support Keylime API v2 and v3 simultaneously | MUST | Keylime - Data Model Overview | Implemented |
| NFR-003 | API-first, non-invasive architecture (zero Keylime modifications) | MUST | Technical Architecture - System Design | Implemented |
| NFR-004 | SPA frontend with client-side routing (<3s initial load on 10 Mbps) | MUST | Technical Architecture - Data Flow | Implemented |
| NFR-005 | Async backend supporting 10K concurrent WebSocket connections (<100ms p99) | MUST | Technical Architecture - Why Rust | Partial |
| NFR-006 | Event-driven ingestion as primary data path | MUST | Technical Architecture - Event-Driven Ingestion | Partial |
| NFR-007 | Polling fallback with adaptive backpressure | MUST | Technical Architecture - Event-Driven Ingestion | Partial |
| NFR-008 | Scale to 100K+ agents under event-driven mode | SHOULD | Scalability - Ingestion Model Comparison | Partial |
| NFR-009 | Scale to ~1,000 agents under polling fallback | MUST | Scalability - Ingestion Model Comparison | Partial |
| NFR-010 | Active/Passive HA with <30s RTO and 0 RPO | MUST | High Availability - Architecture | Not implemented |
| NFR-011 | Active/Active HA for 5K+ agents | SHOULD | High Availability - Architecture | Not implemented |
| NFR-012 | Air-gapped deployment with no external dependencies | MUST | Deployment - Offline & Air-Gapped | Partial |
| NFR-013 | Self-contained packaging (no CDN, single binary) | MUST | Deployment - Offline & Air-Gapped | Partial |
| NFR-014 | WCAG 2.1 Level AA accessibility compliance | MUST | Deployment - Offline & Air-Gapped | Partial |
| NFR-015 | Container (OCI), Kubernetes (Helm), RPM, systemd deployment options | MUST | Technical Architecture - Deployment | Partial |
| NFR-016 | Graceful degradation when components are unavailable | MUST | High Availability - Architecture | Implemented |
| NFR-017 | Circuit breaker on Verifier API latency | MUST | Technical Architecture - Event-Driven Ingestion | Implemented |
| NFR-018 | Per-user and global request rate limiting | MUST | Technical Architecture - IMA Log & Data Decoupling | Not implemented |
| NFR-019 | Cache TTLs: agent list 10s, detail 30s, policies 60s, certs 300s | MUST | Scalability - Cache Invalidation | Implemented |
| NFR-020 | Periodic reconciliation sweep every 5 minutes | MUST | Technical Architecture - Event-Driven Ingestion | Implemented |
| NFR-021 | WebSocket real-time updates for UI | MUST | Technical Architecture - Data Flow | Partial |
| NFR-022 | Signed update packages with SBOM for offline updates | MUST | Deployment - Offline & Air-Gapped | Not implemented |
| NFR-023 | Maximum 5 parallel concurrent log fetches to Verifier | MUST | Technical Architecture - IMA Log & Data Decoupling | Implemented |
| NFR-024 | AI Assistant query performance and rate limiting | SHOULD | AI Assistant - Conversational Interface | Not implemented |
| NFR-025 | Zero-configuration development setup with storage backend portability | MUST | Technical Architecture - Repository Abstraction | Partial |
| NFR-026 | PatternFly 6 visual consistency with Cockpit core pages | MUST | Cockpit Plugin - UI Consistency | Implemented |
| NFR-027 | iframe isolation with no cross-plugin shared state | MUST | Cockpit Plugin - Isolation | Implemented |
| NFR-028 | cockpit-bridge as mandatory proxy for all backend communication | MUST | Cockpit Plugin - Communication Architecture | Implemented |
| NFR-029 | Notification processing and delivery latency | MUST | Technical Architecture - Event-Driven Ingestion | Implemented |
| NFR-030 | Direct Mode same-origin deployment topology; CORS-free operation; polling within NFR-009 scale | MUST | Deployment - Offline & Air-Gapped | Implemented |

<!-- CHANGED: Added NFR-030 for Direct Mode deployment topology and browser origin constraints -->

### 2.3 Security Requirements

| Req ID | Description | RFC Level | Traceability Source | Status |
|--------|-------------|-----------|---------------------|----------|
| SR-001 | OIDC/SAML authentication for privileged operations; config-gated anonymous Viewer | MUST | Dashboard Authentication - User Identity | Implemented |
| SR-002 | MFA mandatory for Admin role | MUST | Dashboard Authentication - User Identity | Partial |
| SR-003 | Three-tier RBAC (Viewer, Operator, Admin) | MUST | Dashboard RBAC - Role Definitions | Implemented |
| SR-004 | mTLS for all Keylime API communication | MUST | Threat Model - Trust Boundaries | Implemented |
| SR-005 | mTLS private key MUST NEVER be stored on disk in cleartext | MUST | Secret Management - Credential Lifecycle | Partial |
| SR-006 | HSM or Vault-backed private key storage | MUST | Secret Management - Credential Lifecycle | Not implemented |
| SR-007 | TLS encryption on all network connections (no cleartext paths) | MUST | Transport Security - Encrypted Data Paths | Partial |
| SR-008 | Browser→API: TLS 1.3 minimum | MUST | Transport Security - Encrypted Data Paths | Implemented |
| SR-009 | API→Keylime: TLS 1.2+ minimum | MUST | Transport Security - Encrypted Data Paths | Partial |
| SR-010 | Short-lived JWT session tokens (15 min) with refresh rotation | MUST | Dashboard Authentication - User Identity | Implemented |
| SR-011 | Server-side session revocation | MUST | Dashboard Authentication - User Identity | Implemented |
| SR-012 | CSP headers and input sanitization (XSS/injection prevention) | MUST | Threat Model - Threat Catalog | Partial |
| SR-013 | Never cache or store raw TPM quotes, IMA logs, boot logs | MUST | Threat Model - Data Classification | Implemented |
| SR-014 | Never display or cache raw PoP tokens | MUST | Attestation Modes - Comparative View | Implemented |
| SR-015 | Tamper-evident hash-chained audit log with RFC 3161 anchoring | MUST | Compliance - Tamper-Evident Audit Logging | Partial |
| SR-016 | SSRF protection on webhook URLs (allowlist, block RFC 1918) | MUST | Revocation - Alert Workflow | Not implemented |
<!-- CHANGED: SR-017 and SR-018 removed — Admin authorization alone is sufficient for policy changes; two-person rule dropped -->
| ~~SR-017~~ | ~~Two-person approval for policy changes (N-of-M quorum)~~ | ~~MUST~~ | ~~Removed — Admin permissions suffice without a second approval~~ | Removed |
| ~~SR-018~~ | ~~Approver cannot be the same as drafter~~ | ~~MUST~~ | ~~Removed — Admin permissions suffice without a second approval~~ | Removed |
| SR-019 | Multi-tenancy isolation (cross-tenant data never mixed) | MUST | Dashboard RBAC - Multi-Tenancy | Partial |
| SR-020 | Data classification enforcement (SECRET, CONFIDENTIAL, INTERNAL) | MUST | Threat Model - Data Classification | Not implemented |
| SR-021 | Write operations blocked at proxy for non-Admin roles | MUST | Dashboard RBAC - Role Definitions | Partial |
| SR-022 | mTLS sidecar option (Envoy/Ghostunnel) | MAY | Transport Security - mTLS Sidecar Option | Not implemented |
| SR-023 | `#![forbid(unsafe_code)]` on dashboard Rust crate | MUST | Technical Architecture - Why Rust | Implemented |
| SR-024 | Signed cache entries with TTLs to mitigate cache poisoning | MUST | Threat Model - Threat Catalog | Partial |
| SR-025 | Identity alert on TPM key change during re-registration | MUST | Security Audit - Identity Verification Events | Partial |
| SR-026 | Audit log minimum retention of 1 year for compliance | MUST | Compliance - Tamper-Evident Audit Logging | Partial |
<!-- CHANGED: SR-027 removed — emergency bypass existed solely to skip the removed two-person workflow -->
| ~~SR-027~~ | ~~Emergency bypass with break-glass audit trail~~ | ~~MUST~~ | ~~Removed — two-person rule removed; Admin permissions suffice~~ | Removed |
| SR-028 | Configurable idle session timeout | MUST | Dashboard Authentication - User Identity | Partial |
| SR-029 | Rate limiting on dashboard session creation endpoint | MUST | Attestation Modes - Comparative View | Not implemented |
| SR-030 | PAM authentication replaces OIDC/JWT in Cockpit deployment mode | MUST | Cockpit Plugin - Authentication | Implemented |
| SR-031 | Keylime notification signature verification on ingestion | MUST | Revocation - Notification Channels | Implemented |
| SR-032 | Direct Mode browser-held mTLS client key in browser/OS keystore — scoped SR-005 deviation | MUST | Secret Management - Credential Lifecycle | Implemented |

<!-- CHANGED: Added SR-032 for the Direct Mode browser-held mTLS client key (scoped SR-005 deviation) -->

---

## 3. Detailed Functional Requirements

### FR-001: Fleet Overview KPI Dashboard

**Description:** The System MUST display a fleet overview dashboard presenting computed KPIs derived from the Keylime Verifier and Registrar APIs. The dashboard MUST show: Total Active Agents, Failed Agents (states 7, 9, 10), Attestation Success Rate, Average Attestation Latency, Certificate Expiry Warnings, Active IMA Policies, Revocation Events (24h), Consecutive Failures per agent, and Registration Count. The Attestation Success Rate visualization MUST distinguish Timeout agents (displayed in orange) from Failed agents (displayed in red) to differentiate agents that stopped responding from agents that explicitly failed attestation.

**Trace:** Dashboard - Key Performance Indicators; Dashboard - Main Screen Layout

```gherkin
Feature: Fleet Overview KPI Dashboard

  Scenario: Display fleet health KPIs
    Given the dashboard backend is connected to the Verifier API via mTLS
    And the Verifier reports 247 agents in GET_QUOTE state
    And 3 agents are in FAILED state
    When the user navigates to the Fleet Overview Dashboard
    Then the dashboard MUST display "247" as Active Agents
    And the dashboard MUST display "3" as Failed Agents
    And the Attestation Success Rate MUST be computed from attestation history
    And Certificate Expiry Warnings MUST reflect certificates expiring within 30 days

  Scenario: Verifier API unreachable
    Given the dashboard backend cannot connect to the Verifier API
    When the user navigates to the Fleet Overview Dashboard
    Then the dashboard MUST display cached KPI data with a staleness indicator
    And a banner MUST warn "Verifier API unreachable — data may be stale"

  Scenario: Attestation Success Rate distinguishes Timeout from Fail
    Given the fleet contains 240 agents in PASS or GET_QUOTE state
    And 5 agents are in FAILED or FAIL state
    And 2 push-mode agents are in TIMEOUT (103) state
    When the user views the Attestation Success Rate on the Fleet Overview Dashboard
    Then the rate MUST be computed as ((247 - 5 - 2) / 247) * 100
    And failed agents MUST be rendered in red
    And timed-out agents MUST be rendered in orange
    And the visualization MUST allow the user to distinguish Timeout from Fail at a glance

  Scenario: Failed agent threshold alert
    Given the alert threshold for Failed Agents is configured to "any count > 0"
    When 1 or more agents enter state 7 (FAILED), 9 (INVALID_QUOTE), or 10 (TENANT_FAILED)
    Then the Failed Agents KPI MUST display in critical color
    And an alert MUST be raised in the notification system
```

### FR-002: KPI Data Auto-Refresh

**Description:** The System MUST refresh KPI data at a configurable interval. The default refresh interval MUST be 30 seconds. The System MUST support both HTTP polling and WebSocket push as refresh mechanisms.

**Trace:** Dashboard - Key Performance Indicators

```gherkin
Feature: KPI Data Auto-Refresh

  Scenario: Default KPI refresh interval
    Given the auto-refresh toggle is enabled
    And the refresh interval is set to the default of 30 seconds
    When 30 seconds elapse
    Then the System MUST fetch updated KPI data from the Verifier API
    And the dashboard MUST re-render all KPI values

  Scenario: KPI refresh via WebSocket
    Given the backend supports WebSocket push
    And a WebSocket connection is established
    When the backend receives an agent state change event
    Then the updated KPI data MUST be pushed to the browser
    And the dashboard MUST re-render affected KPI values

  Scenario: WebSocket connection lost
    Given a WebSocket connection was established
    When the connection drops unexpectedly
    Then the System MUST fall back to HTTP polling at the configured interval
    And a connection status indicator MUST show "reconnecting"
```

### FR-003: Sidebar Navigation

**Description:** The System MUST provide a persistent sidebar navigation with the following modules: Dashboard (Fleet overview), Agents (Fleet management), Attestations (Analytics), Policies (IMA & MB), Certificates (TLS/TPM certs), Alerts (Alert lifecycle), Performance (System metrics), Audit Log (Security events), Integrations (Backend status), Settings (Configuration), and AI Assistant (Keylime MCP conversational interface). The sidebar MUST be collapsible via a hamburger toggle button in the top bar (FR-076), with a smooth CSS transition animation.

**Trace:** Dashboard - Navigation Structure

```gherkin
Feature: Sidebar Navigation

  Scenario: Navigate between core modules
    Given the user is authenticated and viewing the dashboard
    When the user clicks "Agents" in the sidebar
    Then the Agent Fleet Management view MUST be displayed
    And the sidebar MUST highlight the "Agents" entry as active

  Scenario: All core modules accessible
    Given the user is authenticated
    Then the sidebar MUST display navigation entries for all 11 core modules
    And each entry MUST route to its corresponding view

  Scenario: Unauthenticated user cannot access sidebar
    Given the user is not authenticated
    When the user attempts to access any dashboard view
    Then the System MUST redirect the user to the login page
    And no sidebar navigation MUST be rendered

  Scenario: Toggle sidebar visibility
    Given the user is authenticated and the sidebar is visible
    When the user clicks the hamburger button in the top bar
    Then the sidebar MUST slide out of view with a smooth transition
    And the main content area MUST expand to fill the available width

  Scenario: Restore sidebar visibility
    Given the sidebar is hidden
    When the user clicks the hamburger button in the top bar
    Then the sidebar MUST slide back into view with a smooth transition
```

### FR-004: Global Agent Search

**Description:** The System MUST provide a global search bar that allows searching agents by UUID (exact or partial match), IP address (including CIDR range support), or hostname.

**Trace:** Dashboard - Navigation Structure; Agent Fleet - Filtering and Search

```gherkin
Feature: Global Agent Search

  Scenario: Search agent by partial UUID
    Given the agent fleet contains an agent with UUID "a1b2c3d4-e5f6-7890-abcd-ef1234567890"
    When the user types "a1b2c3" in the global search bar
    Then the search results MUST include agent "a1b2c3d4-e5f6-7890-abcd-ef1234567890"

  Scenario: Search agent by CIDR range
    Given the fleet contains agents at IPs 192.168.1.10, 192.168.1.11, 192.168.2.10
    When the user searches for "192.168.1.0/24"
    Then the search results MUST include agents at 192.168.1.10 and 192.168.1.11
    And the results MUST NOT include the agent at 192.168.2.10

  Scenario: Search returns no results
    Given the agent fleet contains 250 agents
    When the user searches for "nonexistent-uuid-xyz"
    Then the search results MUST display an empty state with message "No agents found"

  Scenario: Invalid CIDR notation
    Given the user enters "192.168.1.0/99" in the search bar
    When the search is submitted
    Then the System MUST display a validation error indicating invalid CIDR notation
    And the System MUST NOT send a search request to the backend

> **Reviewer Note:** Rephrased from "no search request MUST be sent" to standard RFC 2119 negation form "the System MUST NOT send." The original syntax is ambiguous — "no" could modify "search request" or "MUST be sent."
```

### FR-005: Time Range Selector

**Description:** The System MUST provide a time range selector allowing users to filter displayed data by predefined intervals: 1h, 6h, 24h, 7d, 30d, and a custom date range picker.

**Trace:** Dashboard - Navigation Structure

```gherkin
Feature: Time Range Selector

  Scenario: Filter attestation data by time range
    Given the user is viewing the Attestation Analytics view
    When the user selects the "24h" time range
    Then only attestation data from the last 24 hours MUST be displayed
    And charts and tables MUST update to reflect the selected range

  Scenario: Custom date range
    Given the user selects "Custom" in the time range selector
    When the user specifies a start date of "2026-02-20" and end date of "2026-02-25"
    Then only data within that date range MUST be displayed

  Scenario: Invalid date range rejected
    Given the user selects "Custom" in the time range selector
    When the user specifies a start date later than the end date
    Then the System MUST display a validation error "Start date must be before end date"
    And the previous time range MUST remain active
```

### FR-006: Auto-Refresh Toggle

**Description:** The System MUST provide a toggle control that enables or disables live automatic updates of dashboard data. When enabled, the auto-refresh setting and configurable interval MUST be wired to the data fetching layer (TanStack React Query `refetchInterval`) so that all queries automatically poll the backend. When disabled, `refetchInterval` MUST be set to `false`, stopping all automatic polling, and the refresh interval configuration control MUST be disabled (non-interactive) since it has no effect while auto-refresh is off. The auto-refresh interval MUST be configurable via the Settings page visualization settings.

**Trace:** Dashboard - Navigation Structure

```gherkin
Feature: Auto-Refresh Toggle

  Scenario: Disable auto-refresh
    Given auto-refresh is currently enabled
    When the user toggles auto-refresh off
    Then dashboard data MUST stop refreshing automatically
    And the displayed data MUST remain static until manually refreshed or re-enabled
    And the refresh interval configuration control MUST be disabled

  Scenario: Enable auto-refresh
    Given auto-refresh is currently disabled
    When the user toggles auto-refresh on
    Then dashboard data MUST begin refreshing at the configured interval
    And the refresh interval configuration control MUST be enabled

  Scenario: Auto-refresh interval drives all queries
    Given auto-refresh is enabled with a 10-second interval
    When the user navigates to any data-driven page
    Then all data queries on that page MUST poll the backend every 10 seconds
    And stale data MUST be automatically replaced with fresh data
```

### FR-007: Data Export

**Description:** The System MUST provide CSV and JSON export functionality for compliance reporting. Export MUST be available for agent fleet data, attestation analytics, audit logs, and certificate data.

**Trace:** Dashboard - Navigation Structure

```gherkin
Feature: Data Export

  Scenario: Export agent fleet data as CSV
    Given the user has the Operator or Admin role
    And the agent fleet list is displayed with active filters
    When the user clicks "Export" and selects "CSV"
    Then the System MUST generate a CSV file containing the filtered agent data
    And the file MUST be downloaded to the user's browser

  Scenario: Viewer cannot export
    Given the user has the Viewer role
    When the user views the agent fleet list
    Then the Export action MUST NOT be rendered for the Viewer role

> **Reviewer Note:** Changed "MUST be disabled or hidden" to "MUST NOT be rendered" — RBAC-denied features must be absent from the UI, not merely grayed out. A disabled control implies the feature exists but is temporarily unavailable; an absent control implies the user lacks the capability, which is the correct RBAC semantic. Also changed the When step from "looks for the Export button" (user intent, not a testable action) to "views the agent fleet list" (observable state).

  Scenario: Export with empty filter result
    Given the user has applied filters that match zero agents
    When the user views the Export action
    Then the Export action MUST be disabled
    And a message MUST indicate "No data to export"

> **Reviewer Note:** Changed "MUST be disabled or display" to two deterministic assertions: the action is disabled AND a message explains why. Each Then step is independently verifiable.
```

### FR-008: Dark/Light Mode

**Description:** The System MUST provide a theme toggle button in the top bar allowing users to switch between dark and light visual modes. The theme MUST apply consistently across all pages, including top bar inputs, agent lists, alert tables, policy views, and all form controls. The preference MUST persist across sessions via localStorage.

**Trace:** Dashboard - Navigation Structure

```gherkin
Feature: Dark/Light Mode

  Scenario: Switch to dark mode
    Given the user is viewing the dashboard in light mode
    When the user clicks the theme toggle button in the top bar
    Then the entire dashboard UI MUST render with a dark color scheme
    And the preference MUST persist across sessions via localStorage

  Scenario: Switch to light mode
    Given the user is viewing the dashboard in dark mode
    When the user clicks the theme toggle button in the top bar
    Then the entire dashboard UI MUST render with the default light color scheme

  Scenario: Dark mode text visibility
    Given the user has selected dark mode
    When the user navigates to any page
    Then all text, form inputs, table headers, and chart labels MUST be visible against the dark background
    And top bar search input text MUST be legible
```

> **Cockpit Deployment Note:** In Cockpit deployments, theming is controlled at the OS level by Cockpit itself; individual plugins do not provide per-app theme toggles. The theme toggle button in the top bar MUST NOT be rendered when the plugin runs inside Cockpit. The plugin MUST inherit Cockpit's active theme via PatternFly 6 CSS variables (NFR-026). See FR-088.

### FR-009: In-App Notification System

**Description:** The System MUST provide an in-app notification bell displaying an unread notification badge count. Notifications MUST include attestation failures, certificate expiry warnings, policy updates, agent registration events, and revocation events. Severity thresholds for generating notifications MUST be configurable. The notification severity threshold MUST gate only bell/toast/external delivery of a notification; it MUST NOT suppress creation of the corresponding alert, which is governed exclusively by the generation rules in FR-115.

**Trace:** Dashboard - Navigation Structure

```gherkin
Feature: In-App Notification System

  Scenario: Display notification badge count
    Given there are 3 unread critical notifications and 2 unread warnings
    When the user views the dashboard header
    Then the notification bell MUST display a badge count of 5

  Scenario: Mark notification as read
    Given the user has unread notifications
    When the user opens the notification panel and clicks a notification
    Then the notification MUST be marked as read
    And the badge count MUST decrement by 1

  Scenario: No notifications available
    Given there are zero unread notifications
    When the user opens the notification panel
    Then the panel MUST display an empty state with message "No new notifications"
    And the notification bell MUST NOT display a badge count
```

> **Cockpit Deployment Note:** Cockpit provides its own notification API for surfacing alerts to the system administrator. In Cockpit deployments, the plugin MAY delegate critical notifications to Cockpit's notification system instead of rendering a standalone notification bell. When delegating, the plugin MUST use `cockpit.transport.control()` or the PatternFly `Alert` component to surface notifications within the Cockpit UI paradigm.

### FR-010: External Alert Integration

**Description:** The System SHOULD support sending critical alert notifications to external channels including Email and Slack. Alert routing MUST be configurable by severity threshold.

**Trace:** Dashboard - Navigation Structure

```gherkin
Feature: External Alert Integration

  Scenario: Send critical alert to Slack
    Given Slack webhook integration is configured
    And the alert severity threshold for Slack is set to "CRITICAL"
    When a CRITICAL attestation failure is detected
    Then the System SHOULD send a notification to the configured Slack channel
    And the notification MUST include the agent ID, failure type, and timestamp

  Scenario: External integration endpoint unreachable
    Given Slack webhook integration is configured
    When the System attempts to send a notification and the webhook endpoint is unreachable
    Then the System MUST retry delivery according to the configured retry policy
    And the System MUST log the delivery failure in the audit log
```

### FR-011: Configurable Alert Thresholds

**Description:** The System MUST allow administrators to configure alert thresholds per deployment. Configurable thresholds MUST include: attestation success rate floor (default: 99%), average latency ceiling (default: 2x quote_interval), certificate expiry warning window (default: 30 days), consecutive failure count (default: 3), consecutive timeout count (default: 3), and revocation event count within a rolling 24-hour window (default: 5). Thresholds MUST be evaluated by the backend — never by the frontend — on every FR-087 background observation cycle and whenever an FR-115 generation event occurs; when no custom value is configured, the defaults in this requirement MUST apply. The success-rate floor MUST be evaluated over the current fleet snapshot using the FR-001 computation (total agents minus agents in failed states 7/9/10 or push-mode FAIL 101, minus agents in push-mode TIMEOUT 103, divided by total agents), MUST NOT be evaluated when the fleet is empty, and is breached only when the computed rate is strictly below the floor. The latency ceiling MUST be evaluated over the average latency of the agents' latest attestation results in the same snapshot. Consecutive failure and timeout counts MUST be tracked per agent over consecutive FR-087 observations (a pass observation resets both counters; a timeout observation increments only the timeout counter, a failure observation only the failure counter). Threshold alerts are edge-triggered per FR-115: entering a breach creates or updates exactly one fleet- or agent-scoped alert, continued breach increments its occurrence count without creating duplicates, and the alert auto-resolves per FR-049 when the evaluated value returns within bounds.

**Trace:** Dashboard - Key Performance Indicators

```gherkin
Feature: Configurable Alert Thresholds

  Scenario: Configure attestation rate threshold
    Given the user has the Admin role
    When the admin sets the attestation success rate threshold to 98%
    Then the System MUST raise an alert only when the rate falls below 98%
    And the previous threshold of 99% MUST no longer trigger alerts

  Scenario: Default thresholds applied
    Given no custom thresholds are configured
    When the attestation success rate falls below 99%
    Then the System MUST raise an alert using the default threshold

  Scenario: Non-Admin cannot configure thresholds
    Given the user has the Operator role
    When the user attempts to change the attestation success rate threshold
    Then the System MUST deny the action with an insufficient permissions error
    And the threshold MUST remain unchanged

  Scenario: Success-rate breach creates one edge-triggered fleet alert
    Given the fleet contains 20 agents and the success-rate floor is 99% (default)
    And 1 agent is in FAILED state, giving a computed rate of 95%
    When the backend evaluates thresholds on the next FR-087 observation cycle
    Then exactly one fleet-scoped success-rate alert MUST be created per FR-115
    And subsequent cycles while the rate remains below 99% MUST NOT create additional success-rate alerts
    And when the rate returns to 100% the alert MUST auto-resolve per FR-049

  Scenario: Consecutive timeouts upgrade the agent alert
    Given agent "agent-017" has recorded 2 consecutive TIMEOUT (103) observations
    When the next FR-087 observation records a third consecutive timeout
    Then the agent's agent-unresponsive alert MUST be updated per FR-115 (occurrence count incremented, consecutive-timeout threshold breach audit-logged)
    And no duplicate alert for the same agent and condition MUST be created
```

### FR-012: Agent Fleet List View

**Description:** The System MUST display agents in a sortable, paginated table with columns: Agent ID, IP Address, Operational State, Last Attestation time, Assigned Policy, Failure Count, and Actions. Rows for agents in FAILED or INVALID_QUOTE states MUST be visually highlighted. Rows for agents in RETRY state MUST be highlighted with a warning indicator. For push-mode (v3 API) agents, rows in FAIL (101) state MUST be highlighted with a critical indicator; rows in TIMEOUT (103) state MUST be highlighted with a warning indicator to distinguish unresponsive agents from explicitly failed attestations, consistent with FR-001. The System MUST recognize all Keylime operational states including `Start` (1) and `Saved` (2) for pull mode, and `Pass` (100), `Fail` (101), `Pending` (102), and `Timeout` (103) for push mode. When the agent list fails to load, the System MUST display a descriptive error message instead of an empty table.

**Trace:** Agent Fleet - List View

```gherkin
Feature: Agent Fleet List View

  Scenario: Display agent list with state-based highlighting
    Given the Verifier reports agents in various states
    When the user navigates to the Agent Fleet view
    Then agents in GET_QUOTE state MUST display with a success indicator
    And agents in FAILED state MUST display with a critical/danger indicator
    And agents in RETRY state MUST display with a warning indicator
    And agents in START or SAVED state MUST display with an informational indicator
    And push-mode agents in PASS state MUST display with a success indicator
    And push-mode agents in FAIL state MUST display with a critical indicator
    And push-mode agents in TIMEOUT state MUST display with a warning indicator
    And push-mode agents in PENDING state MUST display with an informational indicator
    And each row MUST show Agent ID, IP, State, Last Attest, Policy, Failures, and Actions

  Scenario: Verifier API unavailable for agent list
    Given the dashboard backend cannot connect to the Verifier API
    When the user navigates to the Agent Fleet view
    Then the System MUST display cached agent data with a staleness indicator
    And a banner MUST warn that the agent list may not reflect current state

  Scenario: Agent list API returns error
    Given the backend API returns an error when fetching the agent list
    When the user navigates to the Agent Fleet view
    Then the System MUST display a descriptive error message explaining the failure
    And the System MUST NOT display an empty table without explanation

  Scenario: Filter agents by policy via Policies page link
    Given the user is viewing the Policies page
    When the user clicks the agent count link for policy "production-v2"
    Then the System MUST navigate to the Agents page with a policy filter applied
    And only agents assigned to "production-v2" MUST be displayed
```

### FR-013: Agent List Pagination

**Description:** The System MUST paginate the agent fleet list. The System MUST display the current page range, total agent count, and total page count. Page size SHOULD be configurable.

**Trace:** Agent Fleet - List View

```gherkin
Feature: Agent List Pagination

  Scenario: Navigate to next page
    Given the agent fleet contains 250 agents with a page size of 25
    And the user is viewing page 1
    When the user clicks "Next Page"
    Then agents 26-50 MUST be displayed
    And the footer MUST show "Showing 26-50 of 250 agents | Page 2 of 10"

  Scenario: Navigate beyond last page
    Given the agent fleet contains 250 agents with a page size of 25
    And the user is viewing page 10 (the last page)
    When the user clicks "Next Page"
    Then the "Next Page" button MUST be disabled
    And page 10 MUST remain displayed
```

### FR-014: Advanced Multi-Criteria Agent Filtering

**Description:** The System MUST allow filtering the agent fleet by multiple criteria simultaneously: Agent UUID (exact or partial), IP Address (CIDR range), Operational State (multi-select), Verifier Assignment, IMA Policy, MB Policy, Last Attestation time range, Failure Count (min/max), Registration Date range, and API Version. The Operational State filter MUST present all pull-mode states (Get Quote, Provide V, Registered, Failed, Retry, Terminated, Invalid Quote, Tenant Failed) and all push-mode states (Pass, Fail, Pending, Timeout) grouped by mode.

**Trace:** Agent Fleet - Filtering and Search

```gherkin
Feature: Advanced Agent Filtering

  Scenario: Filter by state and policy simultaneously
    Given the fleet contains agents in various states with different policies
    When the user selects state filter "FAILED" and policy filter "production-v2"
    Then only agents in FAILED state assigned to "production-v2" MUST be displayed
    And agents in other states or with other policies MUST be hidden

  Scenario: Filter returns no matching agents
    Given the fleet contains 250 agents
    When the user selects state filter "TERMINATED" and no agents are in that state
    Then the agent list MUST display an empty state with message "No agents match the selected filters"
    And a "Clear Filters" button MUST be available

  Scenario: Filter by push-mode Timeout state
    Given the fleet contains push-mode agents in PASS, FAIL, PENDING, and TIMEOUT states
    When the user selects state filter "TIMEOUT" from the Push Mode group
    Then only agents in TIMEOUT (103) state MUST be displayed
    And pull-mode agents MUST be hidden

  Scenario: Filter by failure count threshold
    Given the fleet contains agents with failure counts 0, 1, 3, 5
    When the user sets the failure count minimum to 3
    Then only agents with 3 or more failures MUST be displayed
```

### FR-015: IP Address CIDR Filtering

**Description:** The System MUST support filtering agents by IP address using CIDR notation (e.g., 192.168.1.0/24) in addition to exact IP match.

**Trace:** Agent Fleet - Filtering and Search

```gherkin
Feature: CIDR IP Filtering

  Scenario: Filter agents by subnet
    Given the fleet contains agents at IPs 10.0.1.5, 10.0.1.20, 10.0.2.15
    When the user enters IP filter "10.0.1.0/24"
    Then agents at 10.0.1.5 and 10.0.1.20 MUST be displayed
    And the agent at 10.0.2.15 MUST NOT be displayed

  Scenario: Invalid CIDR in filter
    Given the user enters "10.0.1.0/33" in the IP filter
    When the filter is applied
    Then the System MUST display a validation error indicating invalid CIDR notation
    And the agent list MUST remain unfiltered
```

### FR-016: Bulk Operations

**Description:** The System MUST support selecting multiple agents via checkboxes and performing bulk operations: Reactivate (resume monitoring), Stop (pause monitoring), Delete (remove from verifier; the confirmation dialog MUST offer the optional chained Registrar registration removal defined in FR-109), Reassign Policy (change IMA/MB policy), and Export (download agent data as CSV).

**Trace:** Agent Fleet - Filtering and Search

```gherkin
Feature: Bulk Agent Operations

  Scenario: Bulk reactivate stopped agents
    Given the user has selected 5 agents that are in a stopped state
    And the user has the Operator or Admin role
    When the user clicks "Reactivate"
    Then the System MUST send reactivation requests for all 5 agents to the Verifier API
    And each agent's state MUST update upon successful reactivation

  Scenario: Bulk operations denied for Viewer role
    Given the user has the Viewer role
    When the user selects agents in the fleet list
    Then the Reactivate, Stop, Delete, and Reassign Policy buttons MUST be disabled

  Scenario: Partial failure in bulk reactivation
    Given the user has selected 5 agents for reactivation
    When the System sends reactivation requests and 2 agents fail to reactivate
    Then the System MUST display a summary: "3 succeeded, 2 failed"
    And each failed agent MUST show the failure reason
    And the 3 successful agents MUST update their state
```

### FR-017: Topology/Map View

**Description:** The System MAY provide an optional topology/map view visualizing agent distribution across infrastructure. Agents MUST be groupable by datacenter, rack, or subnet. The view MUST show verifier-to-agent assignment mapping and registrar connection status. Interactive features MUST include click-to-drill-down on datacenters, hover for agent summary, and color-coded health indicators.

**Trace:** Agent Fleet - Map and Topology View

```gherkin
Feature: Topology View

  Scenario: Drill down into datacenter
    Given the topology view shows 3 datacenters: DC-East (120 agents), DC-West (85 agents), DC-EU (45 agents)
    When the user clicks on "DC-East"
    Then the view MUST expand to show individual agents within DC-East
    And failed agents MUST be indicated with a danger color

  Scenario: Hover for agent summary
    Given the topology view is displayed
    When the user hovers over an agent node
    Then a tooltip MUST display the agent UUID, IP, state, and last attestation time
```

### FR-018: Agent Detail View

**Description:** The System MUST display an agent detail page containing: Agent Information card (UUID, IP, Verifier assignment, Registration date), Attestation Statistics card (total attestations, last successful, consecutive failures, boot time), Cryptographic Details card (hash algorithm, encryption, signing, IMA PCRs), and Policy Assignment card (IMA policy, MB policy, TPM policy with a "Change Policy" action).

**Trace:** Agent Detail - Overview Panel

```gherkin
Feature: Agent Detail View

  Scenario: Display agent information
    Given agent "a1b2c3d4-e5f6-7890" exists in the Verifier
    When the user navigates to the agent detail page
    Then the Agent Information card MUST display UUID, IP address, assigned Verifier, and registration date
    And the Attestation Statistics card MUST display total attestations, last successful time, and consecutive failures
    And the Cryptographic Details card MUST display hash algorithm, encryption, and signing algorithms
    And the Policy Assignment card MUST display assigned IMA and MB policies

  Scenario: Agent not found
    Given no agent with UUID "nonexistent-uuid" exists in the Verifier
    When the user navigates to the agent detail page for "nonexistent-uuid"
    Then the System MUST display a "404 — Agent Not Found" error page
    And a link to return to the Agent Fleet view MUST be available
```

### FR-019: Agent Actions

**Description:** The System MUST provide the following actions on an individual agent detail page: Reactivate (resume monitoring), Stop (pause monitoring), Delete (remove from verifier; the confirmation dialog MUST offer the optional chained Registrar registration removal defined in FR-109), Force Attest (trigger immediate attestation), View Quotes (display raw TPM quote data), and Export (download agent data). Actions MUST be restricted by RBAC role.

**Trace:** Agent Detail - Overview Panel

```gherkin
Feature: Agent Detail Actions

  Scenario: Force attestation on an agent
    Given the user has the Operator or Admin role
    And the user is viewing agent detail for "a1b2c3d4"
    When the user clicks "Force Attest"
    Then the System MUST trigger an immediate attestation cycle for agent "a1b2c3d4"
    And the attestation result MUST update on the Timeline tab

  Scenario: Delete agent requires Admin role
    Given the user has the Operator role
    When the user views the agent detail page
    Then the "Delete" action MUST NOT be rendered for the Operator role

> **Reviewer Note:** Changed "MUST be disabled or hidden" to "MUST NOT be rendered" — consistent with RBAC semantic: the Operator role lacks the delete capability entirely, so the control should be absent.

  Scenario: Force attestation fails due to agent unreachable
    Given the user has the Operator role
    And agent "a1b2c3d4" is unreachable by the Verifier
    When the user clicks "Force Attest"
    Then the System MUST display an error "Agent unreachable — attestation could not be initiated"
    And the agent state MUST remain unchanged
```

> **Direct Mode Note:** In Direct Mode these actions are performed directly against the Keylime APIs (FR-105): Reactivate and Delete invoke the Verifier, adding an agent and deleting the Registrar registration are supported, and Delete additionally chains the Registrar registration deletion when the FR-109 option is checked. Export is limited to data derivable from live Verifier/Registrar responses. RBAC restrictions (SR-003) do not apply (SR-032); destructive actions SHOULD require confirmation because no dashboard audit trail (FR-042) exists in this mode.

### FR-020: Agent Detail Six-Tab Deep-Dive

**Description:** The System MUST provide six specialized tabs on the agent detail page: (1) Timeline — attestation success/failure history with zoomable time range; (2) PCR Values — current PCR bank values with change history and diffs; (3) IMA Log — measurement list entries with policy match/mismatch indicators and search by file path or hash; (4) Boot Log — UEFI event log entries with measured boot validation; (5) Certificates — EK, AK, mTLS certificate details and expiry countdown; (6) Raw Data — JSON view with source selector offering three views: Backend Data (merged agent summary computed by the dashboard), Registrar Data (raw JSON from the Keylime Registrar API), and Verifier Data (raw JSON from the Keylime Verifier API), with a copy-to-clipboard button inline with the source selector (FR-083).

**IMA Log Entry Schema:** Each IMA log entry returned by the backend MUST include: `pcr` (PCR index, typically 10), `template_hash` (SHA-256 hash of the template data), `template_name` (IMA template type, e.g., `ima-ng`), `filedata_hash` (hash of the measured file content), and `filename` (absolute path of the measured file).

**Boot Log Entry Schema:** Each boot log entry returned by the backend MUST include: `pcr` (PCR index associated with the event), `event_type` (UEFI event type identifier, e.g., `EV_EFI_VARIABLE_DRIVER_CONFIG`), `digest` (hash digest of the event data), and `event_data` (human-readable description of the event).

**Trace:** Agent Detail - Tabs and Sub-Views

```gherkin
Feature: Agent Detail Tabs

  Scenario: View IMA log entries
    Given the user is viewing agent "a1b2c3d4" detail page
    When the user selects the "IMA Log" tab
    Then the IMA measurement list entries MUST be displayed
    And each entry MUST indicate policy match or mismatch

> **Reviewer Note:** Split from original "View IMA log with search" scenario which contained two When/Then blocks. Each BDD scenario MUST have exactly one When/Then pair to maintain test isolation and deterministic pass/fail.

  Scenario: Search IMA log by file path
    Given the user is viewing the IMA Log tab for agent "a1b2c3d4"
    When the user searches for "/usr/bin/bash"
    Then only IMA entries for that file path MUST be shown

  Scenario: View attestation timeline
    Given the user is viewing agent "a1b2c3d4" detail page
    When the user selects the "Timeline" tab
    Then the attestation success/failure history MUST be displayed chronologically
    And each entry MUST show timestamp, result (pass/fail), and failure reason if applicable
    And the timeline MUST support zoomable time range navigation

  Scenario: View PCR values with change history
    Given the user is viewing agent "a1b2c3d4" detail page
    When the user selects the "PCR Values" tab
    Then the current PCR bank values MUST be displayed with expected vs. actual comparison
    And changed PCR values MUST be highlighted with a "Changed" indicator

  Scenario: View boot log with measured boot validation
    Given the user is viewing agent "a1b2c3d4" detail page
    When the user selects the "Boot Log" tab
    Then the UEFI event log entries MUST be displayed
    And each entry MUST show measured boot validation status (compliant/non-compliant)

  Scenario: View agent certificates with expiry countdown
    Given the user is viewing agent "a1b2c3d4" detail page
    When the user selects the "Certificates" tab
    Then EK, AK, and mTLS certificate details MUST be displayed
    And each certificate MUST show an expiry countdown (days remaining)

  Scenario: View raw data with source selector
    Given the user is viewing agent "a1b2c3d4" detail page
    When the user selects the "Raw Data" tab
    Then a source selector MUST be displayed with options "Backend Data", "Registrar Data", and "Verifier Data"
    And the default selection MUST display all three sources combined

  Scenario: View raw backend data
    Given the user is viewing the "Raw Data" tab for agent "a1b2c3d4"
    When the user selects the "Backend Data" source
    Then the merged agent summary JSON computed by the dashboard backend MUST be displayed

  Scenario: View raw registrar data
    Given the user is viewing the "Raw Data" tab for agent "a1b2c3d4"
    When the user selects the "Registrar Data" source
    Then the full agent JSON record from the Keylime Registrar API MUST be displayed

  Scenario: View raw verifier data
    Given the user is viewing the "Raw Data" tab for agent "a1b2c3d4"
    When the user selects the "Verifier Data" source
    Then the full agent JSON record from the Keylime Verifier API MUST be displayed

  Scenario: Tab data unavailable due to API error
    Given the user is viewing agent "a1b2c3d4" detail page
    And the Verifier API returns an error for IMA log data
    When the user selects the "IMA Log" tab
    Then the tab MUST display an error message "Unable to load IMA log data"
    And a "Retry" button MUST be available
```

### FR-021: PCR Values Monitoring

**Description:** The System MUST display current PCR bank values (SHA-256) for each agent with an expected vs. actual comparison. Each PCR MUST show its description, status (Match/Changed), and last changed date. The System MUST support PCR banks across SHA-1, SHA-256, SHA-384, and SHA-512.

**Trace:** Agent Detail - PCR Values View

```gherkin
Feature: PCR Values Monitoring

  Scenario: Display PCR comparison table
    Given agent "a1b2c3d4" has PCR values reported by the Verifier
    When the user views the PCR Values tab
    Then a table MUST display each PCR index, description, match status, and last changed date
    And PCR 10 (IMA measurements) MUST show "Match" with a recent timestamp
    And any PCR with a value differing from expected MUST show "Changed"

  Scenario: PCR data unavailable for agent
    Given agent "a1b2c3d4" has not yet completed an attestation cycle
    When the user views the PCR Values tab
    Then the tab MUST display "No PCR data available — awaiting first attestation"
```

### FR-022: PCR Change Detection

**Description:** The System MUST monitor PCR values for each agent and detect changes relative to expected baseline values. When a PCR value changes, the System MUST highlight the changed PCR, display the last changed timestamp, and allow the administrator to acknowledge the change or initiate an investigation. The System MUST alert if the IMA policy needs updating for legitimate changes.

**Trace:** Agent Detail - PCR Values View

```gherkin
Feature: PCR Change Detection

  Scenario: Detect PCR drift from baseline
    Given agent "a1b2c3d4" has a policy-defined expected value for PCR 8
    And the agent's current PCR 8 value differs from the expected value
    When the user views the PCR Values tab for agent "a1b2c3d4"
    Then PCR 8 MUST display with a "Changed" indicator
    And the last changed date MUST be displayed
    And "Acknowledge" and "Investigate" action buttons MUST be available

  Scenario: PCR change acknowledgement denied for Viewer
    Given the user has the Viewer role
    When the user views a PCR with a "Changed" indicator
    Then the "Acknowledge" and "Investigate" actions MUST NOT be rendered for the Viewer role

> **Reviewer Note:** Changed "MUST be disabled or hidden" to "MUST NOT be rendered" — Viewer role lacks the capability to acknowledge or investigate PCR changes, so the controls should be absent.
```

### FR-023: Cross-Tab Navigation

**Description:** The System SHOULD interconnect agent detail tabs so that clicking a PCR value in the PCR Values tab navigates to the corresponding IMA entries in the IMA Log tab, and certificate warnings link directly to the Certificates tab for renewal.

**Trace:** Agent Detail - Tabs and Sub-Views (2/2)

```gherkin
Feature: Cross-Tab Navigation

  Scenario: Navigate from PCR to IMA entries
    Given the user is viewing the PCR Values tab for agent "a1b2c3d4"
    And PCR 10 is highlighted with a "Changed" status
    When the user clicks on the PCR 10 value
    Then the view MUST switch to the IMA Log tab
    And the IMA entries corresponding to PCR 10 measurements MUST be displayed

  Scenario: Navigate from cert warning to Certificates tab
    Given the user sees a certificate expiry warning on the overview
    When the user clicks the warning link
    Then the view MUST switch to the Certificates tab
    And the expiring certificate MUST be highlighted
```

### FR-024: Attestation Analytics Overview

<!-- CHANGED: Amended FR-024 — the former "top failing agents" ranked list is superseded by the single unified Failures list (FR-114), which renders individual failure events ordered newest-first rather than agents ranked by failure count; FR-024 no longer requires a separate ranked list -->

<!-- CHANGED: Amended FR-024 — the hourly attestation volume bar chart MUST be vertically centered in its container panel; its vertical position was previously unspecified, so the chart was top-aligned and concentrated all surplus panel space below it when the panel was taller than the chart (e.g. when the adjacent unified Failures list (FR-114) stretches the row) -->

**Description:** The System MUST provide an attestation analytics overview displaying: total successful attestations, total failed attestations, total timed-out attestations, average latency, and success rate as summary KPIs; an hourly attestation volume bar chart; a failure reason breakdown (donut chart); a latency distribution histogram; and a single unified Failures list per FR-114. The System MUST NOT render a separate "top failing agents" ranked list: that notion is superseded by FR-114, whose chronological per-event ordering semantics are defined there. The hourly attestation volume bar chart MUST render three visually distinct categories: successful (green), failed (red), and timed-out (orange). Timed-out attestations represent push-mode agents that stopped submitting attestations (TIMEOUT state 103), as distinguished from agents that explicitly failed attestation (FAIL state 101). The hourly attestation volume bar chart MUST be vertically centered within its container panel on the Attestation Analytics view: when the panel is taller than the chart content — for example when the adjacent unified Failures list (FR-114) stretches the row the panel sits in — the chart, including its legend, MUST be centered in the available vertical space below the panel title, with the surplus space distributed above and below the chart rather than concentrated below it (top-aligned). The "Hourly Volume" panel title MUST remain at the top of the panel. Centering MUST also apply to the empty-state placeholder that replaces the chart when no timeline data is available for the selected period. Centering is a layout-only property: it MUST NOT change the chart's data, categories, colours, legend content, height, or the FR-110 result-filter series scoping, and it introduces no backend change.

**Trace:** Attestation Analytics - Overview Dashboard; FR-114 (Unified Failures List)

```gherkin
Feature: Attestation Analytics Overview

  Scenario: Display attestation summary KPIs
    Given there were 12,450 successful, 33 failed, and 5 timed-out attestations in the last 24 hours
    When the user navigates to the Attestation Analytics view
    Then the summary MUST show "12,450" successful, "33" failed, "5" timed-out, and the computed average latency
    And the success rate MUST display as "99.7%"

  Scenario: Hourly bar chart distinguishes Timeout from Fail
    Given the hourly attestation volume includes successful, failed, and timed-out attestations
    When the user views the hourly attestation volume bar chart
    Then successful attestations MUST be rendered in green
    And failed attestations MUST be rendered in red
    And timed-out attestations MUST be rendered in orange
    And the chart legend MUST display all three categories

  Scenario: Hourly volume chart is vertically centered in a taller panel
    Given the "Hourly Volume" panel is taller than the chart it contains, e.g. because the adjacent unified Failures list (FR-114) is taller
    When the user views the Attestation Analytics view
    Then the hourly attestation volume bar chart, including its legend, MUST be vertically centered in the available space below the panel title
    And the surplus vertical space MUST be distributed above and below the chart rather than concentrated below it
    And the "Hourly Volume" panel title MUST remain at the top of the panel
    And the chart data, categories, colours, and legend content MUST be unchanged

  Scenario: Empty hourly volume state is vertically centered
    Given no hourly attestation data is available for the selected period
    And the "Hourly Volume" panel is taller than its content
    When the user views the Attestation Analytics view
    Then the empty-state placeholder MUST be vertically centered in the available space below the panel title
    And the "Hourly Volume" panel title MUST remain at the top of the panel

  Scenario: Display unified Failures list
    Given multiple agents have recorded attestation failures at different times
    When the user views the Attestation Analytics
    Then the single unified Failures list (FR-114) MUST display the individual failure entries
    And the entries MUST be ordered newest first by timestamp, not ranked by per-agent failure count
    And no separate "Top Failing Agents" ranked list MUST be displayed

  Scenario: No attestation data available
    Given no attestation data has been collected yet
    When the user navigates to the Attestation Analytics view
    Then the summary KPIs MUST display zeroes
    And charts MUST display an empty state with message "No attestation data for the selected period"
```

### FR-025: Failure Categorization

<!-- CHANGED: Added cross-reference to FR-111 (paginated failure categorization list) and FR-112 (paginated failure list API) so the list no longer loads the full failure set -->

<!-- CHANGED: Amended FR-025 — the failure categorization taxonomy is unchanged, but its list presentation is now the single unified Failures list (FR-114), which replaced the former standalone failure categorization list -->

**Description:** The System MUST categorize attestation failures by type and severity: Quote Invalid (Critical), Policy Violation (Critical), Evidence Chain broken (Critical), Boot Violation (High), Timeout (Medium), PCR Mismatch (Medium), and Clock Skew (Low). Each failure type MUST include a description and common cause. The unified Failures list (FR-114) MUST display each categorized failure entry, MUST be displayed paginated with an entries-per-page selector per FR-111, and MUST be served page by page by the paginated failure list API per FR-112.

**Trace:** Attestation Analytics - Failure Analysis; FR-114 (Unified Failures List)

```gherkin
Feature: Failure Categorization

  Scenario: Classify failure by type
    Given agent "agent-042" fails with a TPM quote signature mismatch
    When the failure is processed by the analytics engine
    Then the failure MUST be categorized as "Quote Invalid"
    And the severity MUST be set to "Critical"
    And the common cause MUST indicate "TPM hardware issue, key mismatch"

  Scenario: Failure with unknown type
    Given agent "agent-099" fails with an unrecognized error code from the Verifier
    When the failure is processed by the analytics engine
    Then the failure MUST be categorized as "Unknown"
    And the severity MUST default to "High"
    And the raw error details MUST be preserved for manual review
```

### FR-026: Automatic Failure Correlation

**Description:** The System MUST automatically correlate attestation failures across agents using four correlation dimensions: Temporal (failures within the same time window), Causal (same failure reason across agents), Topological (failures grouped by datacenter, subnet, or verifier), and Policy-linked (failures matching a recent policy update). Correlated failures MUST be grouped into a single incident.

**Trace:** Attestation Analytics - Automatic Correlation; Attestation Analytics - Actionable Insights

```gherkin
Feature: Automatic Failure Correlation

  Scenario: Correlate failures after policy update
    Given IMA policy "production-v2" was updated 3 minutes ago
    And 15 agents sharing policy "production-v2" report IMA policy violation within a 2-minute window
    When the System processes these failure events
    Then the System MUST group all 15 failures into a single correlated incident
    And the suggested root cause MUST reference the recent policy update
    And the incident view MUST provide a one-click rollback option

  Scenario: Distinguish targeted attack from mass failure
    Given a single agent fails with a unique IMA hash mismatch
    And no other agents share the same failure reason or timing
    When the System processes the failure
    Then the System MUST NOT correlate it with other incidents
    And the alert MUST indicate "warrants immediate investigation"
```

### FR-027: Root Cause Suggestion and Recommended Actions

**Description:** For each correlated incident created by FR-026, the System MUST generate a suggested root cause by analyzing the triggering event (e.g., recent policy change, certificate expiry, infrastructure outage). The System MUST provide a recommended action (e.g., "rollback policy", "renew certificate", "investigate agent"). The System MUST automatically link the incident to the triggering change in the audit log.

**Trace:** Attestation Analytics - Actionable Insights

```gherkin
Feature: Root Cause Suggestion

  Scenario: Suggest root cause from policy change
    Given a correlated incident exists grouping 15 IMA policy violation failures
    And IMA policy "production-v2" was updated 3 minutes before the first failure
    When the System analyzes the incident
    Then the suggested root cause MUST reference the policy update to "production-v2"
    And the recommended action MUST include "Rollback policy to previous version"
    And the incident MUST link to the policy change audit log entry

  Scenario: Suggest root cause from certificate expiry
    Given a correlated incident exists grouping 5 mTLS handshake failures
    And the Verifier's server certificate expired 10 minutes before the first failure
    When the System analyzes the incident
    Then the suggested root cause MUST reference the expired certificate
    And the recommended action MUST include "Renew Verifier server certificate"

  Scenario: No root cause identified
    Given a correlated incident exists but no recent policy, certificate, or infrastructure change is found
    When the System analyzes the incident
    Then the suggested root cause MUST display "Unknown — manual investigation required"
    And the recommended action MUST include "Escalate to security team"
```

### FR-028: One-Click Policy Rollback from Incident

**Description:** The System SHOULD provide a one-click rollback option from the incident view that reverts a policy to its previous version when a policy update is identified as the root cause of correlated failures.

**Trace:** Attestation Analytics - Actionable Insights

```gherkin
Feature: Policy Rollback from Incident

  Scenario: Rollback policy from incident view
    Given an incident is open with suggested root cause "policy update to production-v2"
    And the user has the Admin role
    When the user clicks "Rollback Policy" on the incident
    Then the System SHOULD revert "production-v2" to its previous version
    And the rollback MUST be recorded in the audit log

  Scenario: Admin applies rollback directly
    Given an incident suggests policy rollback
    And the user has the Admin role
    When the Admin clicks "Rollback Policy"
    Then the System SHOULD apply the rollback without requiring a second approval
    And the rollback MUST be recorded in the audit log
```

### FR-029: Push Mode (v3 API) Attestation Analytics

**Description:** The System MUST provide analytics specific to push-mode attestation including: attestation submission rate per agent, nonce expiry tracking, challenge lifetime compliance, evidence evaluation duration, rate limit violations per IP/agent. Push-mode alerts MUST include: agent not submitting attestations, nonce expired before evidence, repeated evaluation failures, rate limit threshold reached, and session token expiry warnings.

**Trace:** Attestation Analytics - Push Mode

```gherkin
Feature: Push Mode Analytics

  Scenario: Track nonce expiry rate
    Given the deployment operates in push mode (v3 API)
    And 10% of nonces expired before evidence was submitted
    When the user views push mode analytics
    Then the nonce expiry rate MUST be displayed as 10%
    And a warning alert MUST be raised for high nonce expiry

  Scenario: Alert on silent agent
    Given agent "agent-100" has not submitted attestation evidence for 10 minutes
    And the expected submission interval is 2 minutes
    When the System evaluates push mode agent activity
    Then the System MUST raise an alert indicating "agent not submitting attestations"

  Scenario: Push mode analytics unavailable in pull-only deployment
    Given the deployment operates exclusively in pull mode (v2 API)
    When the user navigates to the Push Mode Analytics view
    Then the System MUST display "Push mode is not enabled in this deployment"
    And no push-specific metrics MUST be shown
```

### FR-030: Verification Pipeline Visualization

**Description:** The System MUST visualize the multi-stage verification pipeline showing each stage: Receive Quote + Logs, Validate TPM Quote, Check PCR Values, Verify IMA Log, and Verify Measured Boot. Each stage MUST show pass/fail status and timing. The visualization MUST indicate where in the pipeline a failure occurred.

**Trace:** Verification Pipeline - Flow Visualization

```gherkin
Feature: Verification Pipeline Visualization

  Scenario: Display pipeline with failure point
    Given agent "agent-042" failed at the "Verify IMA Log" stage
    When the user views the verification pipeline for the latest attestation
    Then stages "Receive", "Validate TPM Quote", and "Check PCR Values" MUST show pass indicators
    And stage "Verify IMA Log" MUST show a fail indicator
    And subsequent stages MUST be shown as not reached

  Scenario: Pipeline data unavailable for agent
    Given agent "agent-042" has not yet completed any attestation cycle
    When the user views the verification pipeline
    Then the System MUST display "No pipeline data available — awaiting first attestation"
```

### FR-031: Per-Stage Verification Metrics

**Description:** The System MUST track timing and success rates for each verification stage independently: Quote Validation (signature, nonce freshness), PCR Check (replay time, bank coverage), IMA Verification (entries processed, allowlist hit/miss ratio, excludelist matches, TOMTOU errors), and Measured Boot (event log entries, compliance rate, firmware update detections).

**Trace:** Verification Pipeline - Stage Metrics

```gherkin
Feature: Per-Stage Verification Metrics

  Scenario: Display IMA verification depth metrics
    Given the Verifier has processed attestations for agent "a1b2c3d4"
    When the user views verification stage metrics
    Then IMA stage MUST show entries processed count
    And IMA stage MUST show allowlist hit/miss ratio
    And IMA stage MUST show average processing time

  Scenario: Metrics unavailable for new deployment
    Given the System has just been deployed and no attestations have been processed
    When the user views verification stage metrics
    Then all metrics MUST display "N/A" or zero values
    And a message MUST indicate "Insufficient data — metrics will populate after attestation activity"
```

### FR-032: IMA Quote Progress Tracking

**Description:** The System MUST track the gap between total IMA measurement entries and verified entries per agent. If the gap exceeds a configurable threshold (default: 1000 entries or 5 minutes of growth), the System MUST raise an alert indicating potential network issues, agent overload, or intentional evasion.

**Trace:** Verification Pipeline - Quote Progress Tracking

```gherkin
Feature: IMA Quote Progress Tracking

  Scenario: Alert on IMA verification lag
    Given agent "agent-042" has 50,000 total IMA entries
    And only 48,500 entries have been verified
    And the gap threshold is configured at 1,000 entries
    When the System evaluates IMA progress for "agent-042"
    Then the System MUST raise an alert for IMA verification lag
    And the alert MUST display the gap size (1,500 entries)

  Scenario: IMA progress tracking disabled for push-mode agent
    Given agent "agent-042" operates in push mode (v3 API)
    And push mode does not expose incremental IMA progress
    When the user views IMA quote progress for "agent-042"
    Then the System MUST display "IMA progress tracking not available for push mode agents"
```

### FR-033: Policy List View and Management

**Description:** The System MUST display a unified list of all runtime policies — both IMA and Measured Boot — in a single view. Each policy row MUST show: Policy Name, Kind (IMA or Measured Boot), number of assigned Agents, Entry count, Checksum, Last Updated date, and Edit/View actions. A search bar MUST allow filtering policies by name. New Policy and Import buttons MUST be available.

**Trace:** Policy Management - IMA Policies

```gherkin
Feature: Unified Policy List View

  Scenario: Display unified policy list with kind column
    Given the Verifier has 3 IMA policies and 2 Measured Boot policies configured
    When the user navigates to the Policy Management view
    Then all 5 policies MUST be listed with name, kind, agent count, entry count, checksum, and last updated date
    And each policy MUST display its kind as "IMA" or "Measured Boot"
    And each policy MUST have "Edit" and "View" action links

  Scenario: Search policies by name
    Given policies named "production-v2", "staging-v3", "minimal" exist
    When the user types "prod" in the policy search bar
    Then only "production-v2" MUST be displayed

  Scenario: No policies configured
    Given the Verifier has zero policies configured
    When the user navigates to the Policy Management view
    Then the list MUST display an empty state with message "No policies configured"
    And a "New Policy" button MUST be prominently available
```

### FR-034: Policy CRUD with Editor

**Description:** The System MUST provide full CRUD operations for IMA runtime policies via the dashboard. The editor MUST support: file upload for allowlist, inline editing with syntax highlighting, hash algorithm selection (SHA-256, SHA-384), exclude list configuration, IMA signature key management, policy validation before save, and automatic checksum computation.

**Trace:** Policy Management - Policy Editor

```gherkin
Feature: Policy Editor

  Scenario: Create new IMA policy via upload
    Given the user has the Admin role
    When the user clicks "New Policy" and uploads an allowlist file
    Then the System MUST parse and validate the file
    And the System MUST compute and display the checksum
    And the user MUST be able to save the policy

  Scenario: Validate policy before save
    Given the user is editing a policy with an invalid hash format
    When the user clicks "Save"
    Then the System MUST display a validation error
    And the policy MUST NOT be saved until errors are corrected

  Scenario: Concurrent edit conflict
    Given Admin A is editing policy "production-v2" at version 3
    And Admin B saves a change to "production-v2" creating version 4
    When Admin A attempts to save their changes
    Then the System MUST reject the save with a conflict error
    And Admin A MUST be prompted to reload the latest version before editing
```

### FR-035: Policy Versioning

**Description:** The System MUST maintain a version history for each policy with change diffs. The System MUST support rollback to any previous version. An audit trail MUST record who changed what and when. A side-by-side comparison view MUST be available.

**Trace:** Policy Management - Policy Editor

```gherkin
Feature: Policy Versioning

  Scenario: View policy version history
    Given policy "production-v2" has been updated 3 times
    When the user views the change history
    Then the System MUST list all 3 versions with timestamps and authors

> **Reviewer Note:** Split from original "View policy change diff" scenario which contained two When/Then blocks. Version listing and version comparison are distinct user actions that MUST be independently testable.

  Scenario: Compare policy versions
    Given the user is viewing the change history for policy "production-v2"
    When the user selects two versions for comparison
    Then a side-by-side diff MUST highlight added, removed, and modified entries

  Scenario: Rollback to previous version
    Given the user has the Admin role
    And policy "production-v2" is at version 3
    When the user selects "Rollback to version 2"
    Then the policy MUST revert to version 2 content
    And a new version 4 MUST be created reflecting the rollback

  Scenario: Rollback denied for non-Admin
    Given the user has the Operator role
    And policy "production-v2" is at version 3
    When the user attempts to select "Rollback to version 2"
    Then the rollback action MUST NOT be rendered for the Operator role

> **Reviewer Note:** Changed "MUST be disabled or hidden" to "MUST NOT be rendered" — rollback is an Admin-only capability, so Operators should not see the control at all.
```

### FR-036: Measured Boot Policy Management

**Description:** The System MUST support managing measured boot (MB) policies: list all policies, create from reference boot log, edit rules and constraints, associate with agent groups, and validate against known event logs.

**Trace:** Policy Management - Policy Editor

```gherkin
Feature: Measured Boot Policy Management

  Scenario: Create MB policy from reference boot log
    Given the user has the Admin role
    When the user uploads a reference UEFI event log
    Then the System MUST generate a measured boot policy from the log
    And the user MUST be able to edit and save the generated policy

  Scenario: Invalid boot log upload rejected
    Given the user has the Admin role
    When the user uploads a file that is not a valid UEFI event log
    Then the System MUST display a validation error "Invalid boot log format"
    And no policy MUST be generated
```

### FR-037: Policy Assignment Matrix

**Description:** The System MUST display a matrix view showing which agents are assigned to which policies. The System MUST support batch reassignment, orphan policy detection (policies not assigned to any agent), impact analysis before changes, and preview of policy effect on agents.

**Trace:** Policy Management - Policy Editor

```gherkin
Feature: Policy Assignment Matrix

  Scenario: Detect orphan policies
    Given policy "dev-old" is not assigned to any agent
    When the user views the policy assignment matrix
    Then "dev-old" MUST be flagged as an orphan policy

  Scenario: Batch reassign agents to new policy
    Given 15 agents are assigned to policy "staging-v2"
    When the admin selects all 15 agents and assigns them to "staging-v3"
    Then all 15 agents MUST be reassigned to "staging-v3"
    And the assignment change MUST be recorded in the audit log

  Scenario: Batch reassignment partial failure
    Given 15 agents are assigned to policy "staging-v2"
    When the admin reassigns all 15 agents to "staging-v3" and 3 agents fail to update
    Then the System MUST display a summary: "12 succeeded, 3 failed"
    And each failed agent MUST show the failure reason
```

### FR-038: Pre-Update Policy Impact Analysis

**Description:** The System MUST perform an impact analysis before applying policy changes. The analysis MUST categorize affected agents into three groups: Unaffected (no files match changes), Affected (have modified files), and Will Fail (removed hash currently in use). The System MUST display a recommendation and provide Submit for Approval, Staged Rollout, and Cancel actions.

**Trace:** Policy Management - Impact Analysis

```gherkin
Feature: Policy Impact Analysis

  Scenario: Analyze impact of IMA policy update
    Given IMA policy "production-v2" is assigned to 185 agents
    And the proposed update adds 45 hashes, removes 12 hashes, and modifies 8 hashes
    When the administrator requests impact analysis for the proposed change
    Then the System MUST display the number of unaffected agents
    And the System MUST display the number of affected agents
    And the System MUST display the number of agents that will fail
    And a recommendation MUST be provided based on the analysis

  Scenario: Impact analysis with Verifier API unavailable
    Given the Verifier API is unreachable
    When the administrator requests impact analysis for a proposed change
    Then the System MUST display an error "Unable to perform impact analysis — Verifier API unavailable"
    And the "Submit for Approval" action MUST be disabled
```

<!-- CHANGED: FR-039 removed — a user with Admin permissions may perform any operation, including policy changes, without a second approval -->
### ~~FR-039: Two-Person Rule for Policy Changes~~ (Removed)

**Status:** Removed. The two-person approval workflow, configurable quorum, drafter-approver separation, and approval-window expiry are no longer required. A user with Admin permissions (SR-003, SR-021) is sufficient to draft, approve, and apply any policy change without a second approval. Every applied change MUST still be recorded in the audit log (FR-042). Optional gating via external change-management systems remains available under FR-041.

### FR-041: Change Management Integration

**Description:** The System MAY integrate with external change management systems. Integration options MUST include: optionally gating policy push on ServiceNow Change Request approval, auto-creating Jira tickets for policy review, and linking CR numbers in the audit log.

**Trace:** Policy Management - Change Management Integration

```gherkin
Feature: Change Management Integration

  Scenario: Gate policy push on ServiceNow CR
    Given ServiceNow integration is enabled
    And Admin A drafts a policy change
    When the change is submitted for approval
    Then a ServiceNow Change Request MUST be auto-created
    And the policy push MUST be blocked until the CR is approved in ServiceNow

  Scenario: ServiceNow integration unavailable
    Given ServiceNow integration is enabled
    And the ServiceNow API endpoint is unreachable
    When the change is submitted for approval
    Then the System MUST display a warning "ServiceNow unreachable — CR not created"
    And the policy change MUST remain in draft state until the CR can be created
```

### FR-042: Security Audit Event Log

**Description:** The System MUST maintain a searchable security audit event log. Each event MUST include severity level (CRITICAL, WARNING, INFO), timestamp, source component, action performed, and acting user identity. The log MUST be filterable by severity, category, and date range. An Export function MUST be available.

**Trace:** Security Audit - Event Log Dashboard

```gherkin
Feature: Security Audit Event Log

  Scenario: Filter audit log by severity
    Given the audit log contains events of various severities
    When the user selects severity filter "CRITICAL"
    Then only events with CRITICAL severity MUST be displayed
    And WARNING and INFO events MUST be hidden

  Scenario: Audit log captures attestation failure
    Given agent "a1b2c3d4" fails attestation with an IMA policy violation
    When the verifier reports the failure
    Then a CRITICAL audit event MUST be logged
    And the event MUST include the source (verifier ID), action (VERIFY_EVIDENCE), agent ID, and failure reason

  Scenario: Audit log search returns no results
    Given the audit log contains events from the past 30 days
    When the user filters by severity "CRITICAL" and date range with no matching events
    Then the log view MUST display an empty state with message "No events match the selected filters"
```

### FR-043: Authorization Tracking

**Description:** The System MUST track all authorization decisions made by Keylime's authorization provider. Tracked actions MUST include: Agent Management (CREATE, READ, UPDATE, DELETE by admin mTLS), Attestation (SUBMIT, READ, LIST by agent PoP token), Policy Management (CREATE, READ, UPDATE, DELETE by admin mTLS), Sessions (CREATE, EXTEND by agent), Verification (VERIFY_IDENTITY, VERIFY_EVIDENCE by admin mTLS), and Registration (REGISTER, ACTIVATE, DELETE by agent/admin).

**Trace:** Security Audit - Authorization Tracking

```gherkin
Feature: Authorization Tracking

  Scenario: Track admin policy update
    Given admin "admin@example.com" updates IMA policy "production-v2"
    When the authorization event is recorded
    Then the audit log MUST contain action "UPDATE" in category "Policy Management"
    And the identity type MUST be "admin (mTLS)"
    And the actor MUST be "admin@example.com"

  Scenario: Authorization tracking for denied action
    Given user "viewer@example.com" with Viewer role attempts to delete an agent
    When the authorization decision is recorded
    Then the audit log MUST contain action "DELETE" with result "DENIED"
    And the identity MUST be "viewer@example.com"
```

### FR-044: Identity Verification Event Monitoring

**Description:** The System MUST monitor agent identity verification events including: new agent registration (with identity type: ek_cert, iak_idevid, default), agent re-registration (regcount tracking), EK certificate validation results, and TPM key changes between registrations.

**Trace:** Security Audit - Identity Verification Events

```gherkin
Feature: Identity Verification Events

  Scenario: Track new agent registration
    Given a new agent registers with identity type "iak_idevid"
    When the registration event is processed
    Then the audit log MUST record action "REGISTER_AGENT"
    And the identity type MUST be "iak_idevid"

  Scenario: Alert on re-registration from different IP
    Given agent "agent-042" was originally registered from IP 10.0.1.5
    When agent "agent-042" re-registers from IP 10.0.2.10
    Then the System MUST raise a WARNING alert
    And the alert MUST indicate the IP change from 10.0.1.5 to 10.0.2.10

  Scenario: Agent registration with invalid EK certificate
    Given a new agent attempts to register with an EK certificate not in the trusted CA list
    When the registration event is processed
    Then the audit log MUST record action "REGISTER_AGENT" with result "REJECTED"
    And a CRITICAL alert MUST be raised indicating "untrusted EK certificate"
```

### FR-045: Anomaly Detection

**Description:** The System SHOULD detect anomalous authorization patterns including: unusual authorization sequences, failed authorization attempts, privilege escalation attempts, and off-hours administrative actions.

**Trace:** Security Audit - Authorization Tracking

```gherkin
Feature: Anomaly Detection

  Scenario: Detect off-hours admin action
    Given the organization's business hours are 08:00-18:00
    When admin "admin@example.com" deletes an agent at 03:00
    Then the System SHOULD flag the action as an off-hours anomaly
    And a WARNING alert SHOULD be raised for security review

  Scenario: Multiple failed authorization attempts
    Given user "unknown@example.com" attempts 5 failed authorization requests in 1 minute
    When the System evaluates authorization patterns
    Then the System SHOULD flag the activity as a potential brute-force attempt
    And a CRITICAL alert SHOULD be raised for immediate investigation
```

### FR-046: Revocation Notification Channel Monitoring

**Description:** The System MUST monitor all revocation notification channels: Agent (REST) direct notification with delivery status and latency, ZeroMQ notification with connection state and queue depth, and Webhook notification with HTTP status and retry count.

**Trace:** Revocation - Notification Channels

```gherkin
Feature: Revocation Channel Monitoring

  Scenario: Monitor webhook delivery failure
    Given a revocation webhook is configured for "hooks.slack.com"
    And a revocation event triggers for agent "agent-042"
    When the webhook delivery fails with HTTP 503
    Then the System MUST display "failed (retry 1)" for the webhook channel
    And the System MUST retry delivery according to the configured retry policy

  Scenario: All revocation channels unavailable
    Given all configured revocation notification channels are in a failed state
    When a new revocation event occurs
    Then the System MUST raise a CRITICAL alert "All notification channels unavailable"
    And the revocation event MUST be queued for delivery once a channel recovers

  Scenario: Monitor ZeroMQ connection state
    Given ZeroMQ is configured on port 8992
    When the ZeroMQ connection is active
    Then the integration status MUST show "connected" with current queue depth
```

### FR-047: Alert Lifecycle Workflow

<!-- CHANGED: Amended FR-047 — the alert list on the Alert Center page is now displayed paginated with an entries-per-page selector per FR-117 and served page by page by the paginated alert list API per FR-118 -->

**Description:** The System MUST implement an alert lifecycle: New → Acknowledged → Under Investigation → Resolved or Dismissed. Operators MUST be able to acknowledge alerts, assign them to team members, add investigation notes, reactivate agents after fix, update policies for false positives, and escalate to security teams. Alerts MUST be created exclusively by the generation rules in FR-115 (polling observations per FR-087, ingested notifications per FR-098, threshold breaches per FR-011, and the domain-specific conditions in FR-046, FR-051, FR-054, FR-055, and SR-025); no other code path MAY create an alert record, and every alert MUST record its originating source. The alert list on the Alert Center page MUST be displayed paginated per FR-117 and MUST be served page by page by the paginated alert list API per FR-118.

**Trace:** Revocation - Alert Workflow; FR-117 (Paginated Alert Center List); FR-118 (Paginated Alert List API)

```gherkin
Feature: Alert Lifecycle Workflow

  Scenario: Acknowledge a critical alert
    Given a new critical alert exists for agent "agent-042"
    And the user has the Operator role
    When the operator clicks "Acknowledge" on the alert
    Then the alert state MUST change to "Acknowledged"

  Scenario: Move acknowledged alert to investigation
    Given an acknowledged alert exists for agent "agent-042"
    And the user has the Operator role
    When the operator assigns the alert and clicks "Investigate"
    Then the alert state MUST change to "Under Investigation"

  Scenario: Auto-resolve on re-attestation
    Given agent "agent-042" has an active alert for attestation failure
    When agent "agent-042" passes a subsequent attestation cycle
    Then the System MUST automatically resolve the alert per FR-049
    And the resolution reason MUST indicate "auto-resolved on successful re-attestation"

  Scenario: Alert created from polling observation without any notification
    Given no notification channel has delivered an event for agent "agent-042"
    And agent "agent-042" transitions from GET_QUOTE to FAILED in an FR-087 observation
    When the backend evaluates alert generation for that observation
    Then an alert MUST be created in the "New" state per FR-115 with source "polling"
    And the alert MUST list "agent-042" in affected_agents

  Scenario: Alert Center KPI cards use consistent summary data
    Given the alert summary endpoint returns critical=2, warnings=2, info=2
    When the user views the Alert Center page
    Then all three KPI cards (Critical, Warnings, Info) MUST display values from the summary endpoint
    And the KPI values MUST NOT change when table filters are applied
```

### FR-048: Alert Auto-Escalation

**Description:** The System SHOULD automatically escalate alerts that remain unacknowledged after a configurable SLA timeout. Escalation MUST follow a defined escalation chain. The escalation chain MUST be an administrator-configured ordered list of recipients per severity; when no chain is configured for an alert's severity, the escalation attempt MUST still be recorded in the audit log and a CRITICAL meta-alert MUST be raised. Default SLA timeouts MUST be: CRITICAL 15 minutes, WARNING 60 minutes, INFO no automatic escalation unless configured.

**Trace:** Revocation - Alert Workflow

```gherkin
Feature: Alert Auto-Escalation

  Scenario: Escalate unacknowledged critical alert
    Given a CRITICAL alert has been in "New" state for 30 minutes
    And the SLA timeout for critical alerts is configured at 15 minutes
    When the SLA timeout is exceeded
    Then the System SHOULD escalate the alert to the next level in the escalation chain
    And a notification SHOULD be sent to the escalation recipient

  Scenario: Escalation chain exhausted
    Given all levels in the escalation chain have been notified
    And the alert remains unacknowledged
    When the System attempts further escalation
    Then the System SHOULD raise a CRITICAL meta-alert "Escalation chain exhausted — alert unresolved"
    And the audit log MUST record all escalation attempts
```

### FR-049: Alert Auto-Resolve

**Description:** The System MUST automatically resolve an alert when its FR-115 clearing condition is met — for attestation-failure and agent-unresponsive alerts, when the agent records a pass observation (FR-087) or a successful attestation after an ingested notification; for threshold alerts, when the evaluated value returns within bounds; for service alerts, when the monitored service recovers — unless the alert has been manually escalated. Auto-resolve MUST apply only to alerts in New, Acknowledged, or Under Investigation state and MUST set the resolution reason and the auto-resolved flag. The System MUST implement notification deduplication and severity auto-adjustment exactly as specified in FR-115 (single active alert per dedup key, occurrence counting, highest severity wins).

**Trace:** Revocation - Alert Workflow

```gherkin
Feature: Alert Auto-Resolve

  Scenario: Auto-resolve on successful attestation
    Given agent "agent-067" has an active warning alert for boot violation
    When agent "agent-067" completes a successful attestation
    Then the System MUST change the alert state to "Resolved"
    And the resolution MUST be marked as "auto-resolved"

  Scenario: Auto-resolve suppressed for manually escalated alert
    Given an alert has been manually escalated to the security team
    When the underlying condition clears
    Then the System MUST NOT auto-resolve the alert
    And the alert MUST remain in its current state until manually resolved
```

### FR-050: Unified Certificate View

**Description:** The System MUST provide a unified read-only view of the three certificate types that Keylime currently exposes via its APIs: EK Certificate (TPM vendor), AK Certificate (Keylime CA), and mTLS Certificate (Agent↔Verifier). IAK Certificate, IDevID Certificate, and Server Certificates are out of scope until Keylime APIs expose them; they MAY be added in a future revision.

**Trace:** Certificate Management - Overview

```gherkin
Feature: Unified Certificate View

  Scenario: Display all certificate types
    Given agents have EK, AK, and mTLS certificates
    When the user navigates to the Certificate Management view
    Then EK, AK, and mTLS certificate types MUST be listed in a unified view
    And each certificate MUST show its type, associated entity, and validity status

  Scenario: Agent with missing certificate data
    Given agent "agent-099" has no EK certificate recorded in the Registrar
    When the user views the Certificate Management view
    Then the entry for "agent-099" MUST display "EK Certificate: Not Available"
```

### FR-051: Certificate Expiry Dashboard

**Description:** The System MUST display a certificate expiry dashboard showing summary counts (Expired, Expiring within 30 days, Valid, Total) and a detailed list of certificates requiring attention. The System MUST display a 90-day certificate expiry timeline. Alert thresholds MUST be tiered: 90-day informational, 30-day action required, 7-day critical, 1-day emergency, and expired. This is a derived view: the backend iterates registered agents, parses their EK, AK, and mTLS certificates obtained from Keylime APIs, and computes expiry status. No dedicated Keylime expiry API is required.

**Trace:** Certificate Management - Expiry Dashboard; Certificate Management - Operations

```gherkin
Feature: Certificate Expiry Dashboard

  Scenario: Display certificate expiry summary
    Given the fleet has 1 expired certificate, 5 certificates expiring within 30 days, and 244 valid certificates
    When the user navigates to the Certificate Expiry Dashboard
    Then the summary MUST show "Expired: 1", "Expiring <30d: 5", "Valid: 244", "Total: 250"

  Scenario: Certificate expiry alert at 7-day threshold
    Given agent "agent-015" has an mTLS certificate expiring in 7 days
    When the System evaluates certificate validity
    Then a critical alert MUST be raised for agent "agent-015"
    And the alert MUST indicate the certificate type and expiry date

  Scenario: No certificates expiring
    Given all certificates in the fleet are valid with more than 90 days remaining
    When the user navigates to the Certificate Expiry Dashboard
    Then the summary MUST show "Expired: 0", "Expiring <30d: 0"
    And the timeline MUST display no upcoming expirations
```

### FR-052: Certificate Detail Inspection

**Description:** The System MUST provide a detailed certificate inspection view for the three Keylime-exposed certificate types (EK, AK, mTLS), showing: Subject and Issuer DN, serial number, validity period (Not Before/After), public key algorithm and size, signature algorithm, Subject Alternative Names (SANs), Key Usage / Extended Key Usage, certificate chain visualization, and PEM/DER export options. For EK certificates, the System MUST verify the TPM vendor and validate the chain against known CAs.

**Trace:** Certificate Management - Operations

```gherkin
Feature: Certificate Detail Inspection

  Scenario: Inspect EK certificate
    Given agent "a1b2c3d4" has an EK certificate issued by a TPM vendor
    When the user views the certificate detail for the EK cert
    Then the Subject DN, Issuer DN, serial number, and validity period MUST be displayed
    And the certificate chain visualization MUST show the chain to the root CA
    And PEM export MUST be available

  Scenario: Certificate chain validation failure
    Given agent "a1b2c3d4" has an EK certificate issued by an unknown CA
    When the System validates the EK certificate chain
    Then the chain validation MUST display "INVALID — issuer not in trusted CA list"
    And a WARNING MUST be displayed on the certificate detail view

  Scenario: Validate EK certificate chain
    Given the TPM vendor CA certificates are pre-loaded
    When the System validates agent "a1b2c3d4"'s EK certificate
    Then the chain validation result MUST be displayed (valid/invalid)
```

### ~~FR-053: Automated Certificate Renewal~~ (Removed)

**Status:** Removed. Keylime does not expose an API to trigger certificate renewal. Automated renewal workflows (approval, batch scheduling, pre-renewal validation, rollback) cannot be implemented without upstream API support. This requirement MAY be reintroduced if Keylime adds certificate lifecycle management APIs in a future release.

### FR-054: Pull Mode Attestation Monitoring

**Description:** The System MUST provide monitoring specific to pull-mode (v2 API) attestation including: quote polling frequency compliance, agent response time distribution, state transition timeline, retry count and backoff status, V-key delivery tracking, and concurrent agent polling load. Alerts MUST include: agent unresponsive, quote interval drift, exponential backoff triggered, max retries exceeded, verifier overloaded, and agent stuck in RETRY state.

**Trace:** Attestation Modes - Pull Mode Monitoring

```gherkin
Feature: Pull Mode Monitoring

  Scenario: Alert on max retries exceeded
    Given agent "agent-042" has exceeded the configured max_retries of 5
    When the System evaluates pull mode agent health
    Then a WARNING alert MUST be raised indicating "max retries exceeded"

  Scenario: Detect verifier overload
    Given the verifier's pending verification queue is growing
    And the queue depth exceeds the configured threshold
    When the System monitors pull mode metrics
    Then a WARNING alert MUST indicate "verifier overloaded (queue growing)"
```

### FR-055: Push Mode Attestation Monitoring

**Description:** The System MUST provide monitoring specific to push-mode (v3 API) attestation including: agent submission frequency, nonce expiry rate, evidence evaluation time, session token lifecycle, challenge lifetime utilization, and capabilities negotiation outcomes. Alerts MUST include: agent silent, high nonce expiry rate, rate limit violations, session creation failures, verification timeout exceeded, and evidence chain broken.

**Trace:** Attestation Modes - Push Mode Monitoring

```gherkin
Feature: Push Mode Monitoring

  Scenario: Alert on rate limit violations
    Given agent "agent-100" exceeds the per-agent rate limit for attestation submissions
    When the rate limit violation is detected
    Then a WARNING alert MUST be raised
    And the alert MUST indicate the agent ID and the limit threshold

  Scenario: Push mode monitoring in pull-only deployment
    Given the deployment operates exclusively in pull mode (v2 API)
    When the user navigates to push mode monitoring
    Then the System MUST display "Push mode is not enabled in this deployment"

  Scenario: Track session token lifecycle
    Given push mode sessions are active
    When the user views push mode monitoring
    Then each session MUST show creation time, expiry time, and associated agent UUID
```

### FR-056: Mixed Mode Unified Views

**Description:** In deployments with both pull-mode and push-mode agents, the System MUST provide unified views that normalize metrics across modes. The System MUST also offer mode-specific drill-down views. The dashboard MUST adapt its displays based on the configured attestation mode.

**Trace:** Attestation Modes - Comparative View

```gherkin
Feature: Mixed Mode Unified Views

  Scenario: Unified fleet view with mixed modes
    Given the deployment has 200 agents in pull mode (v2 API) and 50 agents in push mode (v3 API)
    When the user views the Fleet Overview Dashboard
    Then all 250 agents MUST appear in the unified agent list
    And each agent MUST indicate its attestation mode
    And KPIs MUST aggregate across both modes

  Scenario: Mode-specific drill-down
    Given the dashboard detects agents operating in push mode
    When the user navigates to the Attestation Analytics view
    Then a mode toggle MUST allow switching between unified, pull-only, and push-only views

  Scenario: Single-mode deployment hides mode toggle
    Given the deployment operates exclusively in pull mode (v2 API)
    When the user views the Fleet Overview Dashboard
    Then the mode toggle MUST NOT be displayed
    And all views MUST default to pull-mode data
```

### FR-057: Backend Connectivity Status Dashboard

**Description:** The System MUST display a real-time connectivity status dashboard for all backend services. Monitored services MUST include: Webtool Backend (the dashboard's own backend) with UP/DOWN status via settings endpoint probe (FR-077); Core Services (Verifier, Registrar) with their configured endpoint URLs, UP/DOWN/HIGH LOAD status, and uptime; Database Backends (Verifier DB, Registrar DB) with average query time and migration revision; Durable Attestation Backends (Rekor, Redis, RFC 3161 TSA) with latency and connection state; and Notification Channels (ZeroMQ, Webhook, Agent notifications) with delivery status. Each service MUST display a health indicator (green/yellow/red). Core Services health checks MUST use lightweight HTTP probes that bypass the circuit breaker to reflect real connectivity status even when the circuit breaker is open. The connectivity status endpoint MUST report the real configured service URLs instead of placeholder values. The Integrations page header MUST display the active environment mode (FR-074/FR-102) as `Integrations (Mock)`, `Integrations (Production)`, or `Integrations (Direct)`.

**Trace:** Integration Status - Backend Connectivity

```gherkin
Feature: Backend Connectivity Status

  Scenario: Display webtool backend connectivity
    Given the webtool backend is running at http://localhost:8080
    When the user navigates to the Integration Status view
    Then the "Webtool Backend" section MUST show status "UP" with a green indicator
    And the backend URL MUST be displayed

  Scenario: Webtool backend unreachable
    Given the webtool backend is not reachable
    When the user navigates to the Integration Status view
    Then the "Webtool Backend" section MUST show status "DOWN" with a red indicator
    And the Core Services, Attestation Backends, and Notification Channels sections MUST be disabled

  Scenario: Display core service connectivity
    Given the Verifier is running at 10.0.0.1:8881 with 45 days uptime
    And a second Verifier at 10.0.0.3:8881 is under HIGH LOAD at 72%
    When the user navigates to the Integration Status view
    Then the Verifier (10.0.0.1:8881) MUST show status "UP" with uptime "45d"
    And the Verifier-02 (10.0.0.3:8881) MUST show status "HIGH LOAD" with a yellow indicator

  Scenario: Core service health check bypasses circuit breaker
    Given the Verifier circuit breaker is in OPEN state
    And the Verifier service has recovered and is now reachable
    When the Integration Status view polls the connectivity endpoint
    Then the Verifier MUST show status "UP"
    And the probe MUST NOT be blocked by the circuit breaker

  Scenario: Alert on backend service failure
    Given the RFC 3161 TSA at tsa.example.com is configured
    When the TSA connection times out
    Then the TSA entry MUST show status "TIMEOUT" with a red indicator
    And a WARNING alert MUST be raised indicating TSA unavailability

  Scenario: All backend services healthy
    Given all configured backend services are operational
    When the user navigates to the Integration Status view
    Then all services MUST show green health indicators
    And no alerts MUST be displayed for backend connectivity

  Scenario: Auto-recover when backend comes back
    Given the webtool backend was previously unreachable
    And the Core Services sections were disabled
    When the backend becomes reachable again
    Then the "Webtool Backend" section MUST show status "UP"
    And the Core Services sections MUST be re-enabled automatically

  Scenario: Integrations header displays active environment mode
    Given the active environment mode is "Mock"
    When the user navigates to the Integration Status view
    Then the page header MUST display "Integrations (Mock)"

  Scenario: Integrations header displays production mode
    Given the active environment mode is "Production"
    When the user navigates to the Integration Status view
    Then the page header MUST display "Integrations (Production)"

  Scenario: Integrations header displays direct mode
    Given the active environment mode is "Direct"
    When the user navigates to the Integration Status view
    Then the page header MUST display "Integrations (Direct)"
```

> **Direct Mode Note:** In Direct Mode the "Webtool Backend" section MUST NOT be rendered and its probe MUST NOT be polled (FR-103); Core Services status is measured by the frontend directly against the Verifier/Registrar (FR-108).

### FR-058: Durable Attestation Backend Monitoring

**Description:** The System MUST monitor all durable attestation backends: Rekor (transparency log) with upload latency and inclusion proofs, Redis (time-series data) with latency, memory usage, and key count, SQL DB (persistent storage) with query time and storage growth, File-based (local audit trail) with disk usage and write speed, and RFC 3161 TSA (timestamping authority) with response time and token validity. Alerts MUST fire on: upload failures, log unavailable, connection lost, high latency, storage full, slow queries, disk full, permission errors, TSA unreachable, and certificate expired.

**Trace:** Integration Status - Durable Attestation

```gherkin
Feature: Durable Attestation Backend Monitoring

  Scenario: Monitor Rekor transparency log health
    Given Rekor is configured at transparency-log.example.com
    When the System polls Rekor status
    Then the dashboard MUST display upload latency and inclusion proof success rate
    And an alert MUST fire if Rekor uploads fail for more than 5 consecutive attempts

  Scenario: Alert on Redis connection loss
    Given Redis is configured at redis.internal:6379
    When the Redis connection is lost
    Then the System MUST display "disconnected" for the Redis backend
    And a CRITICAL alert MUST be raised indicating "attestation data backend unavailable"

  Scenario: Durable backend not configured
    Given no Rekor transparency log is configured for the deployment
    When the user views the Durable Attestation Backend panel
    Then the Rekor entry MUST display "Not Configured"
    And no alerts MUST be raised for Rekor status
```

### FR-059: Compliance Framework Mapping Reports

**Description:** The System MUST map attestation capabilities to specific compliance framework controls. Supported frameworks MUST include: NIST SP 800-155 (BIOS integrity measurement), NIST SP 800-193 (platform firmware resilience), PCI DSS 4.0 (Req 11.5 file integrity monitoring, Req 10.2 audit trail), SOC 2 Type II (CC7.1 monitoring activities, CC6.1 logical access controls), FedRAMP (CA-7 continuous monitoring, SI-7 software integrity), and CIS Controls v8 (2.5 allowlisted software). Each mapping MUST identify the relevant dashboard evidence.

**Trace:** Compliance - Framework Mapping

```gherkin
Feature: Compliance Framework Mapping

  Scenario: View PCI DSS compliance mapping
    Given the System has IMA attestation data for the fleet
    When the user selects the PCI DSS 4.0 compliance report
    Then the report MUST map Req 11.5 to IMA attestation history per agent
    And the report MUST map Req 10.2 to the tamper-evident audit log export
    And each control MUST indicate its coverage status (Covered / Partial / Gap)

  Scenario: View FedRAMP compliance mapping
    Given the System has real-time attestation metrics
    When the user selects the FedRAMP compliance report
    Then control CA-7 MUST map to real-time attestation success rate
    And control SI-7 MUST map to IMA policy enforcement reports

  Scenario: Compliance gap identified
    Given IMA attestation is not enabled for 10 agents in the fleet
    When the user views the PCI DSS 4.0 compliance report
    Then Req 11.5 coverage status MUST display "Partial" or "Gap"
    And the gap detail MUST list the 10 agents without IMA attestation
```

### FR-060: One-Click Compliance Report Export

**Description:** The System MUST support one-click export of compliance reports in PDF and CSV formats. Each report MUST include: attestation coverage summary, policy compliance matrix, exception list with justifications, and time-bounded audit evidence packages. Reports MUST be filterable by compliance framework.

**Trace:** Compliance - Framework Mapping

```gherkin
Feature: One-Click Compliance Report Export

  Scenario: Export PDF compliance report
    Given the user is viewing the SOC 2 Type II compliance mapping
    And the user has the Operator or Admin role
    When the user clicks "Export PDF"
    Then a PDF report MUST be generated containing the compliance mapping, attestation coverage summary, and exception list
    And the PDF MUST include a timestamp and the generating user's identity

  Scenario: Export time-bounded audit evidence package
    Given the user selects date range "2026-01-01" to "2026-03-31"
    When the user exports the compliance evidence package
    Then the export MUST include all audit log entries within the date range
    And the export MUST include attestation pass/fail summaries per agent for the period

  Scenario: Compliance report export denied for Viewer
    Given the user has the Viewer role
    When the user views a compliance report
    Then the Export action MUST NOT be rendered for the Viewer role

> **Reviewer Note:** Changed "MUST be disabled or hidden" to "MUST NOT be rendered" — RBAC-denied export capability should be absent for the Viewer role. Also changed When step from "attempts to export" (presupposes the control exists) to "views a compliance report" (observable state).
```

### FR-061: Tamper-Evident Hash-Chained Audit Logging

**Description:** The System MUST implement tamper-evident audit logging where each log entry includes a SHA-256 hash of the previous entry. The chain root MUST be anchored to an external RFC 3161 timestamp. Periodic chain checkpoints MUST be submitted to a Rekor transparency log. Tamper detection MUST run on startup and periodically. Each entry MUST include: timestamp (UTC, millisecond precision), actor (user identity from OIDC), action (CRUD + target), resource, source IP, user agent, result, and previous entry hash.

**Trace:** Compliance - Tamper-Evident Audit Logging

```gherkin
Feature: Tamper-Evident Audit Logging

  Scenario: Detect hash chain integrity violation
    Given the audit log contains 1,000 hash-chained entries
    And entry #500 has been modified such that its hash no longer matches entry #501's previous-hash field
    When the System runs periodic hash chain verification
    Then the verification MUST report a chain break at entry #501
    And the System MUST raise a CRITICAL alert indicating audit log integrity violation

  Scenario: Audit log entry structure
    Given user "admin@example.com" updates IMA policy "production-v2"
    When the audit log entry is created
    Then the entry MUST include timestamp in UTC with millisecond precision
    And the entry MUST include actor "admin@example.com"
    And the entry MUST include action "UPDATE_RUNTIME_POLICY"
    And the entry MUST include the SHA-256 hash of the previous entry
```

### FR-062: Incident Response Ticketing Integration

**Description:** The System SHOULD integrate with enterprise incident response and ticketing systems: ServiceNow (incident + change request), Jira (issue auto-creation), PagerDuty (alert routing), and OpsGenie (on-call escalation). Integration MUST support bidirectional status sync. Change management (ITSM) SHOULD gate policy changes on an approved change request. Automated remediation SHOULD support: network quarantine via NAC integration, agent isolation, re-provisioning workflow triggers, configurable playbooks per failure type, and manual approval gate for destructive actions.

**Trace:** Incident Response - Integration

```gherkin
Feature: Incident Response Ticketing Integration

  Scenario: Auto-create Jira issue on attestation failure
    Given the Jira integration is configured with project "SECOPS"
    And agent "agent-042" fails attestation with a CRITICAL severity
    When the incident response workflow triggers
    Then a Jira issue SHOULD be created in project "SECOPS"
    And the issue SHOULD include agent UUID, failure type, timestamp, and link to dashboard

  Scenario: Bidirectional status sync with ServiceNow
    Given a ServiceNow incident INC0012345 was created for agent "agent-042"
    When the ServiceNow incident is resolved externally
    Then the dashboard alert status SHOULD sync to "Resolved"
    And the resolution source MUST be recorded as "ServiceNow INC0012345"

  Scenario: Ticketing integration not configured
    Given no incident response integration is configured
    When an attestation failure triggers the incident response workflow
    Then the System MUST create a local incident record only
    And the integration panel MUST display "No ticketing integrations configured"
```

### FR-063: SIEM Integration

**Description:** The System MUST integrate with Security Information and Event Management (SIEM) systems. Supported formats and protocols MUST include: Syslog (CEF/LEEF format), Splunk HEC (HTTP Event Collector), Elastic Common Schema (ECS), Prometheus metrics endpoint, and OpenTelemetry traces. SIEM integration MUST be available from Day 1 of deployment.

**Trace:** Incident Response - Integration

```gherkin
Feature: SIEM Integration

  Scenario: Export events via Syslog CEF format
    Given Syslog integration is configured with endpoint "siem.example.com:514"
    When an attestation failure event occurs for agent "agent-042"
    Then the System MUST emit a Syslog message in CEF format
    And the message MUST include severity, agent UUID, failure type, and timestamp

  Scenario: Expose Prometheus metrics endpoint
    Given the Prometheus integration is enabled
    When Prometheus scrapes the /metrics endpoint
    Then the endpoint MUST expose attestation success rate, alert counts, agent fleet size, and API response times
    And each metric MUST include appropriate labels (agent_id, severity, mode)

  Scenario: SIEM endpoint unreachable
    Given Syslog integration is configured with endpoint "siem.example.com:514"
    When the endpoint becomes unreachable
    Then the System MUST log the delivery failure and retry according to the configured policy
    And a WARNING alert MUST be raised indicating "SIEM endpoint unreachable"
```

### FR-064: Verifier Reachability, Latency, and Capacity Monitoring

**Description:** The System MUST monitor verifier cluster health using metrics derivable from the Keylime REST API and the dashboard backend's own instrumentation. Monitored metrics MUST include: verifier reachability (boolean probe per node), API round-trip latency in milliseconds, circuit breaker state (closed/open/half-open) per NFR-017, registered agent count (from `GET /v2.x/agents/`), estimated attestation rate (derived by sampling `attestation_count` deltas across polling intervals), and capacity utilization percentage (current agent count relative to the configured maximum).

**Trace:** System Performance - Verifier Metrics

```gherkin
Feature: Verifier Reachability, Latency, and Capacity Monitoring

  Scenario: Display verifier reachability and latency
    Given the deployment has two verifier nodes and one registrar
    When the user navigates to System Performance
    Then each verifier node MUST display a reachability indicator (green "UP" or red "DOWN")
    And each reachable verifier MUST display its API round-trip latency in milliseconds
    And the circuit breaker state MUST be displayed for each verifier node

  Scenario: Alert on verifier unreachable
    Given the deployment has two verifier nodes
    And Verifier-02 is unreachable
    When the circuit breaker opens after consecutive failures (NFR-017)
    Then Verifier-02 MUST display a red "DOWN" indicator with circuit breaker state "OPEN"
    And a CRITICAL alert MUST be raised indicating "Verifier-02 unreachable"

  Scenario: Display estimated attestation rate and capacity
    Given the System has polled agent attestation_count values at two successive intervals
    When the user views the System Performance summary
    Then the estimated attestation rate (attestations per second) MUST be displayed
    And the agent capacity utilization MUST be displayed as a percentage
    And a WARNING indicator MUST appear when capacity utilization exceeds 80%
```

**Implementation Notes:** The upstream Keylime REST API is an agent-management API, not a monitoring API. It does not expose host-level resource metrics (CPU utilization, memory usage, open file descriptors, thread pool utilization, network connections, or queue depth). The attestation rate is a derived metric computed by the dashboard backend by sampling `attestation_count` deltas over successive polling intervals — it is not read directly from a Keylime endpoint. Host-level verifier resource monitoring would require an external observability stack (e.g., Prometheus node exporter deployed on the verifier host) and is outside the scope of this requirement.

### FR-065: Database Connection Pool Monitoring (Dashboard Backend)

**Description:** The System MUST monitor the dashboard backend's own database connection pool (TimescaleDB): active/idle connections, pool size and overflow count, connection wait time, and pool exhaustion events. Query performance metrics MUST include: slow query detection (>100ms), query count by type (SELECT/UPDATE), and table row counts. The Keylime Verifier's internal database pool (SQLAlchemy/Alembic) is not exposed through the Keylime REST API and is outside the scope of this requirement.

**Trace:** System Performance - Verifier Metrics

```gherkin
Feature: Database Connection Pool Monitoring

  Scenario: Display connection pool status
    Given the database connection pool has 10 active and 4 idle connections out of 14 total
    And overflow is at 0
    When the user views the Database Connection Pool panel
    Then the panel MUST display "Active: 10/14 | Idle: 4 | Overflow: 0"
    And average query time and max query time MUST be displayed

  Scenario: Alert on pool exhaustion
    Given all 14 connections are active and overflow reaches the configured maximum
    When a new connection request is queued
    Then the System MUST raise a CRITICAL alert indicating "database pool exhausted"
    And the connection wait time MUST be displayed

  Scenario: Slow query detected
    Given a database query takes 250ms (threshold: 100ms)
    When the System monitors query performance
    Then the slow query MUST be logged with query type and duration
    And the slow query count metric MUST increment
```

### FR-066: API Response Time Tracking

**Description:** The System MUST track round-trip response times as measured by the dashboard backend when calling Keylime API endpoints. Tracked endpoints MUST include at minimum: `GET /agents/`, `GET /agents/:id`, `POST /attestations`, `PATCH /attestations/:idx`, `GET /policies/ima`, and `POST /sessions`. Response times MUST be color-coded: green (<threshold), yellow (warning), red (critical). The System SHOULD aggregate response times into p50, p95, and p99 percentiles when TimescaleDB time-series storage is available; the initial implementation MAY track per-request latency only.

**Trace:** System Performance - Verifier Metrics

```gherkin
Feature: API Response Time Tracking

  Scenario: Display API response time percentiles
    Given the dashboard backend has collected response time data for GET /agents/
    When the user views the API Response Times panel
    Then response times MUST be displayed for GET /agents/
    And each value MUST be color-coded based on configured thresholds
    And p50, p95, and p99 percentiles SHOULD be displayed when historical data is available

  Scenario: Alert on degraded API response times
    Given the p99 response time for PATCH /attestations/:idx exceeds 1200ms
    And the critical threshold is configured at 1000ms
    When the dashboard backend evaluates API performance
    Then the PATCH /attestations/:idx p99 value MUST display in red
    And a WARNING alert MUST be raised indicating API latency degradation

  Scenario: API endpoint returns errors
    Given the POST /attestations endpoint returns HTTP 500 errors
    When the dashboard backend tracks API response codes
    Then the error rate MUST be displayed alongside response times
    And a CRITICAL alert MUST be raised if the error rate exceeds the configured threshold
```

### FR-067: Live Configuration View with Drift Detection

**Description:** The System MUST display the current runtime configuration of the Verifier and Registrar, including key settings such as `quote_interval`, `retry_interval`, `max_retries`, `num_workers`, `database_pool_sz_ovfl`, `challenge_lifetime`, `mode`, and `enable_agent_mtls`. Each setting MUST indicate whether it is at its default value or modified. The System MUST alert on unplanned configuration changes that differ from the expected baseline.

**Trace:** System Performance - Configuration Monitoring

```gherkin
Feature: Configuration Drift Detection

  Scenario: Detect non-default configuration
    Given the verifier has "num_workers" set to 8 (default: 0/auto)
    And the verifier has "mode" set to "push" (default: "pull")
    When the user views the configuration monitoring panel
    Then "num_workers" MUST display with a "Modified" indicator
    And "mode" MUST display with a "Modified" indicator
    And settings at their default values MUST display with a "Default" indicator

  Scenario: Configuration drift detected
    Given the verifier's "quote_interval" was set to 30s in the baseline
    When the running configuration shows "quote_interval" changed to 60s
    Then the System MUST raise a WARNING alert "Configuration drift detected"
    And the changed setting MUST display both the baseline and current values
```

### FR-068: Capacity Planning Projections

**Description:** The System SHOULD provide capacity planning projections based on current attestation rate and agent growth trends. Projections SHOULD indicate when the verifier will need horizontal scaling, when database storage will reach capacity, and when connection pool limits will be approached.

**Trace:** System Performance - Key Metrics

```gherkin
Feature: Capacity Planning Projections

  Scenario: Project verifier scaling needs
    Given the current attestation rate is 500 attestations/second
    And the agent fleet is growing at 50 agents/week
    When the user views the Capacity Planning panel
    Then the System SHOULD display a projected date for when the verifier will reach capacity
    And the projection SHOULD include current utilization trend and estimated headroom

  Scenario: Project database storage growth
    Given TimescaleDB is currently using 120GB of 500GB available storage
    And storage is growing at 2GB/day
    When the user views storage projections
    Then the System SHOULD project the date when storage will reach 80% capacity
    And a WARNING SHOULD be raised if the projected date is within 30 days

  Scenario: Insufficient data for projections
    Given the System has been running for less than 24 hours
    When the user views the Capacity Planning panel
    Then the System SHOULD display "Insufficient historical data for projections"
    And no projected dates SHOULD be shown
```

### FR-069: Agent State Machine Visualization

**Description:** The System MUST provide visual state machine diagrams for agent lifecycle states. Pull mode (v2 API) MUST display all 10 states: REGISTERED (0), START (1), SAVED (2), GET_QUOTE (3), RETRY (4), PROVIDE_V (5), FAILED (7), TERMINATED (8), INVALID_QUOTE (9), and TENANT_FAILED (10) with transition arrows. Push mode (v3 API) MUST display four computed states: PASS (100), FAIL (101), PENDING (102), and TIMEOUT (103), derived from the agent's attestation results. TIMEOUT indicates an agent that has stopped submitting attestations (e.g., agent crash), distinguishing it from an explicit attestation FAIL. The push-mode verification flow follows 3 stages: capabilities submission, challenge/nonce response, and evidence evaluation. Failed and timed-out states MUST be visually distinguished (e.g., red). The current state distribution across the fleet MUST be overlaid on the diagram.

**Trace:** Keylime - Agent State Machine; Attestation Modes - Push Mode

```gherkin
Feature: Agent State Machine Visualization

  Scenario: Display pull mode state distribution
    Given 247 agents are in GET_QUOTE state, 3 in FAILED, and 1 in RETRY
    When the user views the Agent State Machine visualization for pull mode
    Then all 10 states MUST be displayed as a directed graph with transition arrows
    And GET_QUOTE MUST show count "247"
    And FAILED MUST show count "3" with a red visual indicator
    And RETRY MUST show count "1"

  Scenario: Display push mode computed states
    Given the deployment includes push mode (v3 API) agents
    When the user views the push mode state visualization
    Then four computed states MUST be displayed: PASS (100), FAIL (101), PENDING (102), and TIMEOUT (103)
    And each state MUST show the current count of agents in that state
    And the 3-stage verification flow (capabilities → challenge → evidence) MUST be shown alongside

  Scenario: Agent enters TIMEOUT state when it stops responding
    Given a push mode agent was previously in PASS state
    And the agent has not submitted attestations beyond the expected interval
    When the System detects the absence of attestation submissions
    Then the agent state MUST transition to TIMEOUT (103)
    And the TIMEOUT state MUST be visually distinguished (e.g., red) from PASS and PENDING
    And the TIMEOUT state MUST be distinguishable from FAIL to indicate the agent stopped responding rather than failing attestation

  Scenario: No agents in a specific state
    Given no agents are in FAILED state
    When the user views the Agent State Machine visualization
    Then the FAILED state node MUST show count "0"
    And the FAILED state MUST still be visible in the diagram but with a neutral indicator
```

### FR-070: API Version Distribution Visualization

**Description:** The System MUST display the distribution of Keylime API versions in use across the agent fleet. The visualization MUST show agent counts per API version (e.g., v2.0, v2.1, …, v2.5, v3.0) and the server's supported API versions. This enables operators to track fleet API migration progress.

**Trace:** Integration Status - Backend Connectivity

```gherkin
Feature: API Version Distribution Visualization

  Scenario: Display agent API version distribution
    Given the fleet has agents using API versions v2.0 through v3.0
    When the user views the API Version Distribution panel
    Then a bar chart MUST display agent counts per API version
    And the server's supported API versions MUST be indicated

  Scenario: Identify outdated agents
    Given the server supports v2.5 and v3.0
    And 15 agents are still using v2.0
    When the user views the API Version Distribution
    Then agents on v2.0 MUST be highlighted as running an older API version
    And the System SHOULD display a recommendation to upgrade

  Scenario: Unknown API version reported
    Given an agent reports an API version not recognized by the System
    When the user views the API Version Distribution
    Then the unknown version MUST be displayed in a separate "Unknown" category
    And a WARNING MUST be raised indicating an unrecognized API version
```

### FR-071: AI Assistant with Keylime MCP Integration

**Description:** The System SHOULD provide an AI Assistant module accessible from the sidebar that offers a conversational interface for interacting with the Keylime infrastructure via the Model Context Protocol (MCP). The assistant MUST connect to a Keylime MCP server that exposes Keylime Verifier and Registrar operations as MCP tools. The assistant MUST allow users to query fleet status, investigate attestation failures, inspect agent details, review policies, and request recommended actions using natural language. All assistant interactions MUST respect the user's RBAC role — the MCP server MUST enforce the same permission boundaries as the REST API. The assistant MUST NOT execute write operations (policy changes, agent actions) without explicit user confirmation. All assistant queries and responses MUST be logged in the audit trail.

**Trace:** AI Assistant - Conversational Interface

```gherkin
Feature: AI Assistant with Keylime MCP

  Scenario: Query fleet status via natural language
    Given the user is authenticated with the Operator role
    And the AI Assistant view is displayed
    When the user types "How many agents are currently failing?"
    Then the assistant MUST query the Keylime MCP server for agent fleet status
    And the response MUST display the count of agents in FAILED, INVALID_QUOTE, and TENANT_FAILED states
    And the response MUST include agent identifiers for failed agents

  Scenario: Investigate attestation failure
    Given the user is viewing the AI Assistant
    When the user types "Why did agent d432fbb3 fail its last attestation?"
    Then the assistant MUST retrieve the agent's attestation history and failure details via MCP
    And the response MUST include the failure type, timestamp, and affected pipeline stage
    And the assistant SHOULD suggest a recommended action based on the failure type

  Scenario: Request policy information
    Given the user is viewing the AI Assistant
    When the user types "Which agents are assigned to policy production-v1?"
    Then the assistant MUST query the policy assignment matrix via MCP
    And the response MUST list the agents assigned to "production-v1"

  Scenario: Write operation requires explicit confirmation
    Given the user has the Admin role
    And the user is viewing the AI Assistant
    When the user types "Reactivate agent a1b2c3d4"
    Then the assistant MUST display a confirmation prompt: "This will reactivate agent a1b2c3d4. Confirm? [Yes/No]"
    And the assistant MUST NOT execute the action until the user confirms
    And the confirmation and outcome MUST be recorded in the audit log

  Scenario: RBAC enforcement on assistant queries
    Given the user has the Viewer role
    When the user types "Delete agent a1b2c3d4" in the AI Assistant
    Then the assistant MUST deny the request with "Insufficient permissions — Admin role required for agent deletion"
    And the denied attempt MUST be recorded in the audit log

  Scenario: MCP server unreachable
    Given the Keylime MCP server is not configured or unreachable
    When the user navigates to the AI Assistant view
    Then the view MUST display "AI Assistant unavailable — MCP server not connected"
    And a "Configure MCP" link SHOULD direct Admin users to the Settings view

  Scenario: Contextual follow-up queries
    Given the user previously asked "Show me all failing agents"
    And the assistant displayed 3 failing agents
    When the user types "Tell me more about the first one"
    Then the assistant MUST resolve the reference to the first agent from the previous response
    And the assistant MUST retrieve and display the agent's detail information via MCP

  Scenario: Assistant interaction logged in audit trail
    Given the user submits a query to the AI Assistant
    When the assistant processes the query and returns a response
    Then an audit log entry MUST be created with action "AI_ASSISTANT_QUERY"
    And the entry MUST include the actor, MCP tools invoked, resources accessed, and timestamp
    And raw query text MUST NOT be stored if it may contain sensitive data

  Scenario: AI Assistant not available for unauthenticated users
    Given the user is not authenticated
    When the user attempts to access the AI Assistant route
    Then the System MUST redirect the user to the login page
```

### FR-072: Runtime Keylime Connection URL Configuration

**Description:** The System MUST allow runtime configuration of the Keylime Verifier URL, Registrar URL, and Webtool Backend URL via the Settings page, within the hierarchical configuration model defined in FR-075 (environment variables > TOML files > defaults; Admin edits persist to the canonical TOML file). The effective URLs displayed in the Settings UI MUST be the resolved effective values per FR-075, and each field MUST indicate its source (`file`, `environment`, or `default`) and, when the value is overridden by an environment variable, MUST be rendered as read-only with an "overridden by environment variable `KEYLIME_WEBTOOL_...`" indicator that explains why the field cannot be edited (the persisted file value would be masked until the variable is cleared). Changes via the settings API (`GET/PUT /api/settings/keylime`) MUST be persisted to the canonical TOML file per FR-075 and applied without requiring a server restart: the backend MUST use a hot-swappable `KeylimeClient` wrapped in `Arc<RwLock<Arc<KeylimeClient>>>` so all handlers use the updated effective URLs immediately (if no environment override masks the change). After saving, the frontend MUST invalidate all integration queries so connectivity status reflects the new effective configuration, and MUST trigger a full page reload to refresh all cached data. Only users with the Admin role (SR-003) MAY mutate these URLs; non-Admin users MUST see the fields as read-only. Every successful mutation MUST record a `config_change` audit entry (FR-042) attributing the change to the acting Admin.

**Trace:** Settings - Keylime Connection

```gherkin
Feature: Runtime Keylime Connection Configuration

  Scenario: Configure Verifier and Registrar URLs
    Given the user is on the Settings page
    When the user updates the Verifier URL to "https://verifier.prod:8881"
    And the user updates the Registrar URL to "https://registrar.prod:8891"
    And the user clicks "Apply Changes"
    Then the backend MUST update its Keylime client with the new URLs
    And the Integration Status page MUST reflect the new endpoint addresses
    And the page MUST reload to refresh all cached data

  Scenario: Configure Backend URL
    Given the user is on the Settings page
    When the user updates the Backend URL to "http://backend.prod:8080"
    And the user clicks "Apply Changes"
    Then all subsequent API requests MUST be directed to the new backend URL

  Scenario: HTTP scheme warning for Keylime URLs
    Given the user enters a Verifier URL using "http://" instead of "https://"
    When the URL field loses focus
    Then the System MUST display a warning indicating unencrypted communication

  Scenario: Apply Changes button state
    Given no connection URL fields have been modified
    Then the "Apply Changes" button MUST be disabled
    When the user modifies any connection URL
    Then the "Apply Changes" button MUST be enabled
```

> **Cockpit Deployment Note:** In Cockpit deployments, the backend URL is configured via the cockpit-bridge configuration file (`/etc/cockpit/keylime.conf`), not through the Settings page. The Backend URL field MUST NOT be rendered in Cockpit deployments. Verifier and Registrar URLs remain configurable through the backend settings API. See FR-089, FR-091.
>
> **Direct Mode Note:** In Direct Mode the Backend URL field MUST NOT be rendered either (no backend exists); Verifier and Registrar URL changes are validated, applied, and persisted browser-side instead of via the backend settings API. See FR-102, FR-103.

### FR-073: mTLS Certificate Configuration UI

**Description:** The System MUST provide a certificate settings section on the Settings page for configuring mTLS client certificates used to communicate with Keylime APIs, within the hierarchical configuration model defined in FR-075 (environment variables > TOML files > defaults; Admin edits persist to the canonical TOML file). Two input modes MUST be supported: "By directory" (a single directory path, with standard Keylime filenames `client-cert.crt`, `client-private.pem`, `cacert.crt` assumed) and "Manually" (individual paths for certificate, private key, and CA certificate files). The mode MUST be auto-detected from the effective settings. The effective certificate paths displayed in the UI MUST reflect the resolved hierarchy (FR-075), and when overridden by environment variables (`KEYLIME_WEBTOOL_KEYLIME_MTLS_CERT`, `KEYLIME_WEBTOOL_KEYLIME_MTLS_KEY`, `KEYLIME_WEBTOOL_KEYLIME_MTLS_CA_CERT` or directory equivalents), the corresponding fields MUST be rendered as read-only with an environment-override indicator. The Apply button MUST be disabled when no changes exist and MUST display backend error messages on failure. Certificate configuration MUST be persisted via the backend settings API (`GET/PUT /api/settings/certificates`) to the canonical TOML file per FR-075, and applied at runtime by reconstructing the mTLS reqwest client (masked by environment overrides until those are cleared). Only Admin (SR-003) MAY mutate mTLS configuration; non-Admin users MUST see the section as read-only. Every successful mutation MUST record a `config_change` audit entry (FR-042).

**Trace:** Settings - Certificate Configuration

```gherkin
Feature: mTLS Certificate Configuration

  Scenario: Configure certificates by directory
    Given the user is on the Settings page certificate section
    When the user selects "By directory" mode
    And enters the directory path "/etc/keylime/certs"
    And clicks "Apply"
    Then the backend MUST construct mTLS client using:
      - Certificate: /etc/keylime/certs/client-cert.crt
      - Private key: /etc/keylime/certs/client-private.pem
      - CA certificate: /etc/keylime/certs/cacert.crt
    And the Keylime API client MUST be reconstructed with the new certificates

  Scenario: Configure certificates manually
    Given the user is on the Settings page certificate section
    When the user selects "Manually" mode
    And enters individual paths for certificate, key, and CA files
    And clicks "Apply"
    Then the backend MUST construct mTLS client using the specified file paths

  Scenario: Auto-detect input mode from saved settings
    Given the backend has saved certificate paths from a "By directory" configuration
    When the user navigates to the Settings page
    Then the certificate section MUST auto-detect and display "By directory" mode

  Scenario: Display backend error on invalid certificate
    Given the user enters a path to a certificate file that does not exist
    When the user clicks "Apply"
    Then the System MUST display the error message returned by the backend
    And the previous certificate configuration MUST remain active
```

### FR-074: Mock/Production Environment Toggle

**Description:** The System MUST provide a segmented control on the Settings page that switches all three connection URLs (Backend, Verifier, Registrar) between mock and production default values, within the hierarchical configuration model defined in FR-075. The toggle MUST auto-detect the active mode from the effective URLs (resolved per FR-075, respecting environment overrides) on page load; when any of the three URLs is overridden by an environment variable, the toggle MUST be rendered as read-only with an environment-override indicator explaining that preset switches are masked until the variable is cleared. Selecting a mode MUST populate all URL fields with the corresponding defaults (subject to masking: fields masked by environment variables MUST remain read-only and MUST NOT be populated). The user MUST still click "Apply Changes" to persist the switch to the canonical TOML file per FR-075.

**Trace:** Settings - Environment Switching

```gherkin
Feature: Mock/Production Environment Toggle

  Scenario: Switch to mock environment
    Given the user is on the Settings page
    And the current environment is detected as "Production"
    When the user selects "Mock" in the environment toggle
    Then the Backend URL field MUST be populated with the mock default
    And the Verifier URL field MUST be populated with the mock default
    And the Registrar URL field MUST be populated with the mock default
    And the user MUST click "Apply Changes" to persist the change

  Scenario: Switch to production environment
    Given the user is on the Settings page
    And the current environment is detected as "Mock"
    When the user selects "Production" in the environment toggle
    Then all URL fields MUST be populated with production defaults

  Scenario: Auto-detect environment on page load
    Given the saved Backend, Verifier, and Registrar URLs match mock defaults
    When the user navigates to the Settings page
    Then the environment toggle MUST show "Mock" as the active mode
```

> **Direct Mode Note:** The segmented control gains a third segment — "Direct" — offering **Mock | Production | Direct** (FR-102). Unlike Mock/Production, Direct is production-only and is not a URL-preset switch: it changes the operating topology (browser-only, no backend). While Direct is selected, the Backend URL field MUST NOT be rendered and configuration persists browser-side (FR-103). See FR-102 through FR-108, NFR-030, and SR-032.

### FR-075: Hierarchical TOML Configuration with Environment Override (Rust Agent Parity)

**Description:** The System MUST load backend configuration from a layered hierarchy that mirrors the Rust Keylime agent (`keylime/src/config/base.rs`, `file_config.rs`, `env.rs`): compiled defaults (lowest) < TOML file layer (middle) < environment variables (highest). The effective value of every setting is the highest-priority source that provides it. The file layer consists of the following files applied in order, where later files override earlier ones and directory snippets are applied lexicographically (`*` glob): `/usr/etc/keylime-webtool/config.toml` (system fallback), `/usr/etc/keylime-webtool/conf.d/*.toml`, `/etc/keylime-webtool/config.toml`, `/etc/keylime-webtool/conf.d/*.toml` (canonical production layer). All file sources are optional (`required=false`); missing files are silently skipped. If the environment variable `KEYLIME_WEBTOOL_CONFIG` is set to a non-empty value, the entire file layer MUST be replaced by that single file (`required=true`, TOML format); the four system paths MUST be ignored. If the pointed-to file does not exist, the backend MUST fail to start with a clear error identifying `KEYLIME_WEBTOOL_CONFIG`. Environment variables use the prefix `KEYLIME_WEBTOOL_` followed by the TOML key in uppercase with `.`/`_` mapped to `_` and prefix separator `_` (e.g., `keylime.verifier_url` → `KEYLIME_WEBTOOL_KEYLIME_VERIFIER_URL`, `server.port` → `KEYLIME_WEBTOOL_SERVER_PORT`, `keylime.mtls.ca_cert` → `KEYLIME_WEBTOOL_KEYLIME_MTLS_CA_CERT`; see SDD 3.8.1). The `config` crate builder MUST be constructed as `Config::builder().add_source(defaults).add_source(file_layer).add_source(env_layer)` so that environment variables win (SDD 3.8.1). The System MUST persist backend configuration changes made via the Admin Settings UI (FR-072, FR-073, FR-116) — Verifier/Registrar URLs, mTLS certificate paths, and FR-116 environment settings — to the canonical TOML file on disk so they survive restarts: `/etc/keylime-webtool/config.toml` when `KEYLIME_WEBTOOL_CONFIG` is unset, otherwise the file pointed to by `KEYLIME_WEBTOOL_CONFIG`. For development/testing where the canonical path is not writable by the service user, the backend MAY fall back to `~/.config/keylime-webtool/config.toml` as a writable development override, but MUST log the effective persistence path at startup and MUST document the fallback as development-only. File writes MUST be atomic (write to temporary file, then `rename`) and MUST run on a blocking thread (`spawn_blocking`) to avoid stalling the async runtime. Write failures MUST log a warning but MUST NOT fail the API request (the new value remains effective in-memory until restart, but may be lost on restart). On startup the backend MUST log each resolved setting's effective value (with secrets redacted to `set`/`unset` only) and its source (`default` \| `file:/path` \| `environment`) at `info` level for audit/debug. The TOML file format MUST be `[section]`-based with TOML keys matching `AppConfig` (SDD 3.8.1), e.g. `[keylime] verifier_url = "https://verifier.prod:8881"`.

**Trace:** Settings - Configuration Persistence

```gherkin
Feature: Hierarchical TOML Configuration with Environment Override

  Scenario: Settings survive backend restart via canonical file
    Given the user has configured Verifier URL to "https://verifier.prod:8881" via the Admin Settings UI
    And the setting is persisted to /etc/keylime-webtool/config.toml
    When the backend is restarted with no overriding environment variable
    Then the Verifier URL MUST be loaded from /etc/keylime-webtool/config.toml
    And the System MUST use "https://verifier.prod:8881" without manual reconfiguration

  Scenario: Environment variable overrides file (highest priority)
    Given /etc/keylime-webtool/config.toml sets verifier_url to "https://file.example:8881"
    And the environment variable KEYLIME_WEBTOOL_KEYLIME_VERIFIER_URL is set to "https://env.example:8881"
    When the backend starts
    Then the effective Verifier URL MUST be "https://env.example:8881" (environment takes precedence)
    And the settings inventory (FR-116) MUST report source "environment" for that key

  Scenario: File layer overrides defaults
    Given no environment variable is set for verifier_url
    And /etc/keylime-webtool/config.toml sets verifier_url to "https://file.example:8881"
    When the backend starts
    Then the effective Verifier URL MUST be "https://file.example:8881"
    And the inventory MUST report source "file:/etc/keylime-webtool/config.toml"

  Scenario: Defaults used when no file or environment provides a value
    Given no file sets verifier_url and no environment variable is set
    When the backend starts
    Then the Verifier URL MUST be the compiled default (e.g., "http://localhost:3000")
    And the inventory MUST report source "default"

  Scenario: Directory snippets applied lexicographically with later overriding earlier
    Given /etc/keylime-webtool/config.toml sets server.port = 8080
    And /etc/keylime-webtool/conf.d/10-custom.toml sets server.port = 9090
    And /etc/keylime-webtool/conf.d/20-override.toml sets server.port = 8082
    And no environment override exists
    When the backend starts
    Then the effective server.port MUST be 8082 (last snippet wins)

  Scenario: System fallback layer /usr/etc overridden by /etc
    Given /usr/etc/keylime-webtool/config.toml sets verifier_url to "https://usr.example:8881"
    And /etc/keylime-webtool/config.toml sets verifier_url to "https://etc.example:8881"
    And no environment override exists
    When the backend starts
    Then the effective Verifier URL MUST be "https://etc.example:8881" (/etc overrides /usr/etc)

  Scenario: KEYLIME_WEBTOOL_CONFIG replaces system file hierarchy
    Given the environment variable KEYLIME_WEBTOOL_CONFIG is set to "/opt/custom/webtool.toml"
    And /opt/custom/webtool.toml sets verifier_url to "https://custom.example:8881"
    And /etc/keylime-webtool/config.toml sets verifier_url to "https://etc.example:8881"
    When the backend starts
    Then the effective Verifier URL MUST be "https://custom.example:8881" (custom file replaces system layer)
    And /etc/keylime-webtool/config.toml MUST be ignored

  Scenario: KEYLIME_WEBTOOL_CONFIG missing file causes startup failure
    Given the environment variable KEYLIME_WEBTOOL_CONFIG is set to "/nonexistent/webtool.toml"
    When the backend attempts to start
    Then startup MUST fail
    And the error MUST identify KEYLIME_WEBTOOL_CONFIG and the missing path

  Scenario: Admin edit persists to canonical file
    Given the backend is running with no environment override for verifier_url
    And the user has the Admin role
    When the user updates Verifier URL to "https://new.example:8881" via PUT /api/settings/keylime and the backend persists the change
    Then /etc/keylime-webtool/config.toml (or the KEYLIME_WEBTOOL_CONFIG file when set) MUST contain the new verifier_url
    And the write MUST use a temporary file and atomic rename
    And a crash during write MUST NOT corrupt the existing configuration file

  Scenario: Admin edit with environment override remains in-memory but does not mask environment
    Given the environment variable KEYLIME_WEBTOOL_KEYLIME_VERIFIER_URL is set to "https://env.example:8881"
    And the Admin updates Verifier URL to "https://file.example:8881" via the settings UI
    When the request completes
    Then the API MUST return success and the in-memory effective value MUST remain "https://env.example:8881" (environment still wins)
    And the file MUST be updated to "https://file.example:8881" so the value takes effect if the environment variable is later cleared and the backend is restarted
    And the settings inventory MUST report the key as overridden by environment

  Scenario: Write failure does not fail API request
    Given the canonical TOML file path is not writable (e.g., read-only filesystem or permissions)
    When the Admin saves configuration via the settings API
    Then the API request MUST return success (settings applied in-memory)
    And a warning MUST be logged indicating persistence failure and the attempted path

  Scenario: Startup logs effective values with source and redacts secrets
    Given the backend starts with a mix of default, file, and environment sources
    When startup completes
    Then the log MUST contain one line per setting with its effective value and source
    And secret-class settings (JWT_SECRET, OIDC_CLIENT_SECRET, SIEM_SPLUNK_TOKEN) MUST appear only as "set" or "unset", never the value
```

<!-- CHANGED: Homogenized Settings configuration to Rust Keylime agent parity — env vars highest priority > TOML files in /etc+ /usr/etc hierarchy (with KEYLIME_WEBTOOL_CONFIG override) > defaults; Admin FE persists to canonical /etc/keylime-webtool/config.toml with atomic writes and masks env-overridden fields as read-only; frontend Visualization preferences remain localStorage-only and are explicitly separated -->

### FR-076: Sidebar Visibility Toggle (Hamburger Button)

**Description:** The System MUST provide a hamburger button (three horizontal lines) in the top bar, positioned to the left of the search bar, that toggles the sidebar's visibility. When toggled off, the sidebar MUST slide out of view with a smooth CSS transition. When toggled on, the sidebar MUST slide back into view. The main content area MUST adjust its width accordingly.

**Trace:** Dashboard - Navigation Structure

```gherkin
Feature: Sidebar Visibility Toggle

  Scenario: Hide sidebar via hamburger button
    Given the sidebar is visible
    When the user clicks the hamburger button in the top bar
    Then the sidebar MUST slide out of view with a smooth CSS transition
    And the main content area MUST expand to use the full width

  Scenario: Show sidebar via hamburger button
    Given the sidebar is hidden
    When the user clicks the hamburger button in the top bar
    Then the sidebar MUST slide into view with a smooth CSS transition
    And the main content area MUST shrink to its normal width
```

### FR-077: Webtool Backend Health Check with Polling

**Description:** The System MUST provide a "Webtool Backend" section on the Integrations page that pings the backend settings endpoint to detect backend availability. Both the backend health check and the Core Services (Verifier/Registrar) health queries MUST use a 1-second `refetchInterval` for near-instant outage detection. When the backend is unreachable, the Integrations sections (Core Services, Attestation Backends, Notification Channels) MUST be disabled and auto-recover when the backend becomes available again.

**Trace:** Integration Status - Backend Connectivity

```gherkin
Feature: Webtool Backend Health Check

  Scenario: Backend health check polling
    Given the webtool backend is reachable
    When the user is viewing the Integrations page
    Then the frontend MUST poll the backend settings endpoint every 1 second
    And the "Webtool Backend" section MUST show "UP" with a green indicator

  Scenario: Detect backend outage within 1 second
    Given the user is viewing the Integrations page
    And the backend becomes unreachable
    Then within 1 second the "Webtool Backend" section MUST show "DOWN" with a red indicator
    And the Core Services, Attestation Backends, and Notification Channels sections MUST be disabled

  Scenario: Auto-recover after backend outage
    Given the webtool backend was unreachable and sections were disabled
    When the backend becomes reachable again
    Then the "Webtool Backend" section MUST show "UP" within 1 second
    And the disabled sections MUST be re-enabled automatically
```

> **Direct Mode Note:** In Direct Mode the "Webtool Backend" section MUST NOT be rendered and the backend settings endpoint MUST NOT be polled (FR-103); the 1-second polling applies instead to frontend-issued Verifier/Registrar probes (FR-108).

### FR-078: Timezone Selection with Auto-Detect

**Description:** The System SHOULD provide a timezone setting in the Visualization Settings section. The user MUST be able to either auto-detect the browser timezone or manually select a timezone from a dropdown list of IANA timezone identifiers (e.g. `Europe/Madrid`, `America/New_York`, `UTC`). When auto-detect is active, the dropdown MUST be disabled. The selected timezone MUST be persisted in localStorage via the visualization store and applied to all timestamp rendering across the dashboard. This is a **frontend-local preference** with precedence `localStorage` > `default`; it is NOT part of the backend hierarchical configuration (FR-075) and has no TOML/env representation, requiring no Admin role (see SDD 3.8.2 taxonomy).

**Trace:** Settings - Visualization

```gherkin
Feature: Timezone Selection

  Scenario: Auto-detect browser timezone
    Given the user navigates to Settings > Visualization
    When the user clicks the "Auto-Detect" button
    Then the timezone MUST be set to the browser's local timezone
    And the timezone dropdown MUST be disabled
    And the preference MUST persist across sessions via localStorage

  Scenario: Manual timezone selection
    Given the user navigates to Settings > Visualization
    And auto-detect is not active
    When the user selects "UTC" from the timezone dropdown
    Then all timestamps across the dashboard MUST render in UTC
    And the preference MUST persist across sessions via localStorage

  Scenario: Switching from auto-detect to manual
    Given auto-detect is active and the timezone dropdown is disabled
    When the user clicks the "Auto-Detect" button again to deactivate it
    Then the timezone dropdown MUST become enabled
    And the user MUST be able to select a different timezone
```

### FR-079: Date Format Selection for Timestamp Rendering

**Description:** The System MUST provide a date format setting in the Visualization Settings section, alongside the timezone setting (FR-078). The user MUST be able to select a date display format from the following options: `YYYY/MM/DD`, `DD/MM/YYYY`, `MM/DD/YYYY`, `YYYY-MM-DD`, `DD-MM-YYYY`, `MM-DD-YYYY`. The default SHOULD be `YYYY-MM-DD` (ISO 8601). The selected format MUST be persisted in localStorage via the visualization store. The selected format MUST be applied consistently to all timestamp and date rendering across the dashboard, including the agent list, agent detail timeline, audit log, alerts, and dashboard charts. This is a **frontend-local preference** with precedence `localStorage` > `default`; it is NOT part of the backend hierarchical configuration (FR-075) (see SDD 3.8.2).

**Trace:** Settings - Visualization

```gherkin
Feature: Date Format Selection

  Scenario: Select a date format
    Given the user navigates to Settings > Visualization
    When the user selects "DD/MM/YYYY" from the date format dropdown
    Then all timestamps across the dashboard MUST render dates in DD/MM/YYYY format
    And the date format dropdown MUST show "DD/MM/YYYY" as the active selection

  Scenario: Date format persists across sessions
    Given the user has selected "MM/DD/YYYY" as the date format
    When the user closes and reopens the browser
    Then the date format MUST remain "MM/DD/YYYY"
    And all timestamps MUST render in MM/DD/YYYY format without requiring reconfiguration

  Scenario: Date format applied to agent list timestamps
    Given the user has selected "YYYY-MM-DD" as the date format
    When the user navigates to the Agent Fleet list view
    Then the "Last Attestation" column timestamps MUST render dates in YYYY-MM-DD format
    And the "Registration Date" column timestamps MUST render dates in YYYY-MM-DD format

  Scenario: Default date format on first visit
    Given the user has never configured a date format preference
    When the user navigates to any page displaying timestamps
    Then timestamps SHOULD render dates in YYYY-MM-DD (ISO 8601) format
    And the Settings > Visualization date format dropdown SHOULD show "YYYY-MM-DD" as the default
```

### FR-080: Time Format Selection for Timestamp Rendering

**Description:** The System MUST provide a time format setting in the Visualization Settings section, alongside the timezone (FR-078) and date format (FR-079) settings. The user MUST be able to select between a 24-hour format (`HH:mm:ss`, e.g., `14:30:00`) and a 12-hour format (`hh:mm:ss A`, e.g., `02:30:00 PM`). The default MUST be `24h`. The selected format MUST be persisted in localStorage via the visualization store. The selected format MUST be applied consistently to all time-of-day rendering across the dashboard, including the agent list, agent detail timeline, audit log, alerts, attestation timestamps, and dashboard charts. This is a **frontend-local preference** with precedence `localStorage` > `default`; it is NOT part of the backend hierarchical configuration (FR-075) (see SDD 3.8.2).

**Trace:** Settings - Visualization

```gherkin
Feature: Time Format Selection

  Scenario: Select 12-hour time format
    Given the user navigates to Settings > Visualization
    When the user selects "12h" from the time format selector
    Then all timestamps across the dashboard MUST render times in 12-hour format with AM/PM suffix
    And the time format selector MUST show "12h" as the active selection

  Scenario: Select 24-hour time format
    Given the user navigates to Settings > Visualization
    When the user selects "24h" from the time format selector
    Then all timestamps across the dashboard MUST render times in 24-hour format without AM/PM suffix
    And the time format selector MUST show "24h" as the active selection

  Scenario: Time format persists across sessions
    Given the user has selected "12h" as the time format
    When the user closes and reopens the browser
    Then the time format MUST remain "12h"
    And all timestamps MUST render in 12-hour format without requiring reconfiguration

  Scenario: Time format applied to agent list timestamps
    Given the user has selected "12h" as the time format
    When the user navigates to the Agent Fleet list view
    Then the "Last Attestation" column timestamps MUST render times in 12-hour format
    And the "Registration Date" column timestamps MUST render times in 12-hour format

  Scenario: Default time format on first visit
    Given the user has never configured a time format preference
    When the user navigates to any page displaying timestamps
    Then timestamps MUST render times in 24-hour format
    And the Settings > Visualization time format selector MUST show "24h" as the default
```

### FR-081: Sidebar Alert Indicator for Integration Service Outages

**Description:** The System MUST display a visual alert indicator (exclamation mark badge) on the Integrations navigation item in the sidebar whenever one or more monitored services (Backend, Verifier, Registrar) are in a DOWN state. The indicator MUST use the same health-check queries as the Integrations page (FR-077) and share cached data via TanStack Query to avoid additional network requests. The indicator MUST update in real time with the same 1-second polling interval. When all services are UP, the indicator MUST NOT be displayed.

**Trace:** Dashboard - Navigation Structure

```gherkin
Feature: Sidebar Alert Indicator for Integration Outages

  Scenario: Indicator appears when backend is down
    Given the webtool backend is unreachable
    When the sidebar renders
    Then the Integrations navigation item MUST display an exclamation mark badge
    And the badge MUST have a tooltip "One or more services are down"

  Scenario: Indicator appears when a core service is down
    Given the webtool backend is reachable
    And the Keylime Verifier is in DOWN state
    When the sidebar renders
    Then the Integrations navigation item MUST display an exclamation mark badge

  Scenario: Indicator disappears when all services recover
    Given the Integrations navigation item is displaying an exclamation mark badge
    When all monitored services return to UP state
    Then the exclamation mark badge MUST be removed from the Integrations navigation item

  Scenario: No indicator when all services are healthy
    Given the webtool backend is reachable
    And the Keylime Verifier is in UP state
    And the Keylime Registrar is in UP state
    When the sidebar renders
    Then the Integrations navigation item MUST NOT display an exclamation mark badge
```

### FR-082: Agent ID Hyperlinks in Failure Categorization List

<!-- CHANGED: Amended FR-082 — hyperlinks now apply to the single unified Failures list (FR-114), which replaced the failure categorization list (FR-025) as the view's only failure list; the link behaviour itself is unchanged -->

**Description:** The System MUST render each agent UUID in the Attestation Analytics unified Failures list (FR-114) as a navigable hyperlink to the corresponding agent detail page (`/agents/{agent_id}`). The link text MUST display the agent UUID. Clicking the link MUST navigate the user to the agent detail view (FR-012) for the affected agent, enabling one-click drill-down from a failure entry to its agent context.

**Trace:** Attestation Analytics - Failure Categorization; FR-114 (Unified Failures List)

```gherkin
Feature: Agent ID Hyperlinks in Failure Categorization

  Scenario: Agent UUID renders as a hyperlink
    Given the unified Failures list (FR-114) contains a failure for agent "abc-123"
    When the list renders
    Then the agent UUID "abc-123" MUST be displayed as a hyperlink
    And the hyperlink target MUST be "/agents/abc-123"

  Scenario: Clicking agent link navigates to agent detail
    Given the unified Failures list (FR-114) displays a hyperlink for agent "abc-123"
    When the user clicks the agent UUID hyperlink
    Then the System MUST navigate to the agent detail page for "abc-123"
    And the agent detail view (FR-012) MUST be displayed

  Scenario: Multiple failures for different agents each link independently
    Given the unified Failures list (FR-114) contains failures for agents "abc-123" and "def-456"
    When the list renders
    Then agent "abc-123" MUST link to "/agents/abc-123"
    And agent "def-456" MUST link to "/agents/def-456"
```

### FR-083: Raw Data Copy-to-Clipboard Button

**Description:** The System MUST display a compact "Copy" icon button positioned immediately to the right of the Raw Data source selector button group ("All" / "Backend" / "Registrar" / "Verifier"). When clicked, the button MUST copy the currently displayed JSON data to the user's clipboard using the Clipboard API. The button MUST work regardless of which source filter is active. After a successful copy, the button MUST provide brief visual feedback (e.g., a checkmark icon or tooltip confirmation) before reverting to its default state.

**Trace:** Agent Detail - Raw Data

```gherkin
Feature: Raw Data Copy-to-Clipboard Button

  Scenario: Copy button is displayed next to source selector
    Given the user is viewing the "Raw Data" tab for agent "a1b2c3d4"
    Then a "Copy" icon button MUST be displayed to the right of the source selector group
    And the button MUST be visually compact and aligned with the selector buttons

  Scenario: Copy combined raw data to clipboard
    Given the user is viewing the "Raw Data" tab with "All" sources selected
    When the user clicks the "Copy" button
    Then the combined JSON from all three sources MUST be copied to the clipboard
    And the button MUST show brief visual feedback confirming the copy

  Scenario: Copy filtered source data to clipboard
    Given the user is viewing the "Raw Data" tab with "Backend Data" selected
    When the user clicks the "Copy" button
    Then only the Backend Data JSON MUST be copied to the clipboard
    And the button MUST show brief visual feedback confirming the copy

  Scenario: Copy feedback resets after delay
    Given the user has clicked the "Copy" button and visual feedback is shown
    When 2 seconds have elapsed
    Then the button MUST return to its default icon state
```

### FR-084: Fleet Overview KPI Card Drill-Down Navigation

**Description:** Each KPI card on the Fleet Overview Dashboard SHOULD act as a clickable navigation element that takes the user to the relevant detailed view. The cards MUST display a visual affordance (e.g., cursor change, hover highlight) indicating they are interactive. The navigation targets are: Total Active Agents → Agent List; Failed Agents → Agent List filtered by failed states (7, 9, 10); Attestation Success Rate → Attestation Analytics; Average Attestation Latency → Attestation Analytics; Certificate Expiry Warnings → Certificates; Active IMA Policies → Policies; Revocation Events (24h) → Alerts; Consecutive Failures → Agent List sorted by failure count; Registration Count → Agent List.

**Trace:** Dashboard - Key Performance Indicators; FR-001

```gherkin
Feature: Fleet Overview KPI Card Drill-Down Navigation

  Scenario: Click Total Active Agents card
    Given the user is viewing the Fleet Overview Dashboard
    And the "Total Active Agents" KPI card displays "247"
    When the user clicks the "Total Active Agents" card
    Then the System MUST navigate to the Agent List page at /agents

  Scenario: Click Failed Agents card navigates with filter
    Given the user is viewing the Fleet Overview Dashboard
    And the "Failed Agents" KPI card displays "3"
    When the user clicks the "Failed Agents" card
    Then the System MUST navigate to the Agent List page
    And the agent state filter MUST be pre-applied for states FAILED, INVALID_QUOTE, and TENANT_FAILED

  Scenario: Click Attestation Success Rate card
    Given the user is viewing the Fleet Overview Dashboard
    When the user clicks the "Attestation Success Rate" card
    Then the System MUST navigate to the Attestation Analytics page at /attestations

  Scenario: Click Certificate Expiry Warnings card
    Given the user is viewing the Fleet Overview Dashboard
    When the user clicks the "Certificate Expiry Warnings" card
    Then the System MUST navigate to the Certificates page at /certificates

  Scenario: Click Active IMA Policies card
    Given the user is viewing the Fleet Overview Dashboard
    When the user clicks the "Active IMA Policies" card
    Then the System MUST navigate to the Policies page at /policies

  Scenario: Click Revocation Events card
    Given the user is viewing the Fleet Overview Dashboard
    When the user clicks the "Revocation Events (24h)" card
    Then the System MUST navigate to the Alerts page at /alerts

  Scenario: KPI cards show interactive affordance
    Given the user is viewing the Fleet Overview Dashboard
    When the user hovers over any KPI card
    Then the card MUST display a pointer cursor
    And the card SHOULD display a hover highlight effect
```

### FR-085: Alert Center Distribution Pie Charts

<!-- CHANGED: Amended FR-085 — the pre-applied filter from a pie chart segment deep link now resets the alert list to page 1 with the selected page size preserved, per FR-117 -->

**Description:** The Alert Center page MUST display three donut pie charts below the alert table, showing the distribution of alerts by severity, by type, and by state. Each chart MUST use color-coded segments matching the alert taxonomy. Clicking a chart segment MUST navigate the user to the Alert Center with the corresponding filter pre-applied (e.g., clicking the "critical" segment applies `?severity=critical`); the pre-applied filter MUST reset the alert list to page 1 while preserving the selected entries-per-page size (FR-117). The charts MUST update reactively when the alert data changes.

**Trace:** Revocation - Alert Workflow; FR-047 (Alert Lifecycle Workflow); FR-117 (Paginated Alert Center List)

```gherkin
Feature: Alert Center Distribution Pie Charts

  Scenario: Three pie charts render below the alert table
    Given the user is viewing the Alert Center page
    And there are alerts of mixed severity, type, and state
    Then the System MUST display three pie charts labeled "By Severity", "By Type", and "By State"
    And each chart MUST render one segment per distinct value in its dimension

  Scenario: Severity pie chart shows correct distribution
    Given there are 2 critical, 2 warning, and 2 info alerts
    When the user views the "By Severity" pie chart
    Then the chart MUST show three segments with counts 2, 2, and 2
    And the critical segment MUST be colored red (#ea4335)

  Scenario: Click pie chart segment applies filter
    Given the user is viewing the Alert Center page
    When the user clicks the "warning" segment in the "By Severity" chart
    Then the URL MUST update to include "severity=warning"
    And the alert table MUST filter to show only warning alerts
    And the alert list MUST reset to page 1 with the selected entries-per-page size preserved (FR-117)

  Scenario: Empty state when no alerts exist
    Given there are no alerts in the system
    When the user views the Alert Center page
    Then each pie chart MUST display a "No data" placeholder
```

### FR-086: Integrations Topology View with SSH Connect

<!-- CHANGED: SSH Connect action is now conditional on the active environment mode (FR-074); it MUST NOT be rendered in Mock mode because mock endpoints are not real hosts reachable via SSH -->

**Description:** The System SHOULD provide a Graphic Mode (Topology View) on the Integrations page as the default layout. The user MUST be able to toggle between "List View" and "Topology View" via a button on the Integrations page. In Topology View, each monitored service node (Registrar, Verifier, Webtool Backend) MUST be rendered as a visual icon representing its role. Node color MUST reflect health status: green for UP, red for DOWN, and yellow for HIGH LOAD — consistent with the health indicators defined in FR-057. The topology view MUST reuse the same health-check query cache (TanStack Query) as the list view and FR-081, without issuing additional network requests. Each node MUST display its configured endpoint address. In Topology View, each node MUST offer an "SSH Connect" action that initiates an SSH session to the node's configured endpoint address (e.g., via `ssh://` URI scheme). The SSH Connect action MUST be rendered only when the active environment mode detected per FR-074 is "Production"; when the active environment mode is "Mock", the SSH Connect action MUST NOT be rendered on any node, because mock endpoints do not represent real SSH-reachable hosts. The SSH Connect action MUST be available only to users with the Operator or Admin role (SR-003); for users with the Viewer role, the SSH action MUST NOT be rendered. The user's selected view mode (List or Topology) SHOULD persist across sessions via localStorage. All icons and visual assets MUST be self-contained (no external CDN or runtime internet access).

**Trace:** Integration Status - Backend Connectivity; FR-057, FR-074, FR-077, FR-081, SR-003

```gherkin
Feature: Integrations Topology View

  Scenario: Default view is Topology View
    Given the user navigates to the Integrations page for the first time
    Then the Integrations page MUST display the Topology View
    And each monitored service MUST be rendered as an icon with its endpoint address

  Scenario: Toggle from Topology View to List View
    Given the user is viewing the Integrations page in Topology View
    When the user clicks the "List View" toggle button
    Then the Integrations page MUST switch to the tabular list layout

  Scenario: Toggle from List View to Topology View
    Given the user is viewing the Integrations page in List View
    When the user clicks the "Topology View" toggle button
    Then the Integrations page MUST switch back to Topology View

  Scenario: UP node displays green indicator
    Given the Verifier service is in UP state
    When the user is viewing the Topology View
    Then the Verifier node icon MUST be colored green

  Scenario: DOWN node displays red indicator
    Given the Registrar service is in DOWN state
    When the user is viewing the Topology View
    Then the Registrar node icon MUST be colored red

  Scenario: HIGH LOAD node displays yellow indicator
    Given the Verifier service is in HIGH LOAD state
    When the user is viewing the Topology View
    Then the Verifier node icon MUST be colored yellow

  Scenario: SSH Connect available for Operator role
    Given the user has the Operator role
    And the active environment mode is "Production"
    And the user is viewing the Topology View
    When the user clicks the "SSH Connect" action on the Verifier node
    Then the System MUST initiate an SSH session to the Verifier's configured endpoint address

  Scenario: SSH Connect available for Admin role
    Given the user has the Admin role
    And the active environment mode is "Production"
    And the user is viewing the Topology View
    When the user clicks the "SSH Connect" action on the Registrar node
    Then the System MUST initiate an SSH session to the Registrar's configured endpoint address

  Scenario: SSH Connect not rendered in Mock mode
    Given the active environment mode is "Mock"
    And the user has the Admin role
    When the user is viewing the Topology View
    Then the "SSH Connect" action MUST NOT be rendered on any node

  Scenario: SSH Connect not rendered for Viewer role
    Given the user has the Viewer role
    And the active environment mode is "Production"
    When the user is viewing the Topology View
    Then the "SSH Connect" action MUST NOT be rendered on any node

  Scenario: View mode preference persists across sessions
    Given the user has selected List View
    When the user navigates away and returns to the Integrations page
    Then the Integrations page MUST load in List View

  Scenario: Topology View reuses cached health-check data
    Given the user is viewing the Integrations page in List View
    And health-check data has been fetched via TanStack Query
    When the user switches to Topology View
    Then no additional health-check network requests MUST be issued
    And the node statuses MUST match those displayed in List View
```

### FR-087: Background Attestation Observation Recording

**Description:** The System MUST continuously record attestation observations (pass/fail per agent) at the polling interval (default 30 seconds, aligned with NFR-007) via a background task, independent of frontend API requests. The background task MUST iterate over all known agents at each interval, query the Keylime Verifier for current attestation state, and store the result through the `AttestationRepository` (FR-024). Duplicate observations within the dedup interval (same agent, same result, within 30 seconds of last recorded observation) MUST be suppressed. Every 5 minutes (aligned with NFR-020), the background task MUST perform a full fleet reconciliation sweep to detect state drift. The observation interval MUST be configurable via `AppConfig`. If the Keylime Verifier API is unreachable, the background task MUST log a warning and retry on the next interval without crashing. The background task MUST shut down gracefully when the application receives a termination signal. On every cycle, after the store/dedup decision for each agent, the background task MUST evaluate the FR-115 alert generation rules for that agent's observation — including attestation state transitions and changes to the Verifier-reported `severity_level` and `last_event_id` fields (FR-099) — and MUST evaluate the FR-011 thresholds over the freshly observed fleet snapshot. Alert evaluation MUST occur whether or not any notification was ingested and MUST NOT depend on frontend requests; a missed or disabled notification channel MUST therefore never suppress an alert that the polling path would have generated.

**Trace:** Attestation Analytics - Overview Dashboard; FR-024, NFR-006, NFR-007, NFR-020

```gherkin
Feature: Background Attestation Observation Recording

  Scenario: Observations recorded when no user is viewing the dashboard
    Given the backend is running with the background observation task active
    And no frontend clients are connected
    And the Keylime Verifier reports 50 agents in GET_QUOTE state and 2 in FAILED state
    When 5 minutes elapse
    Then the AttestationRepository MUST contain at least 10 observation records
    And the hourly attestation timeline (FR-024) MUST show non-zero bars for the elapsed period

  Scenario: Dedup interval prevents duplicate observations
    Given agent "agent-042" was last recorded as "pass" 15 seconds ago
    And agent "agent-042" is still in GET_QUOTE state (pass)
    When the background observation task runs its next cycle
    Then a new observation for agent "agent-042" MUST NOT be stored
    And the dedup tracker MUST retain the existing timestamp
    But if agent "agent-042" transitions to FAILED state before the next cycle
    Then a new observation with result "fail" MUST be stored immediately

  Scenario: Polling-only failure creates an alert without notifications
    Given notification ingestion is disabled or no notification has been received
    And agent "agent-042" transitions to FAILED between observation cycles
    When the background observation task records the failed observation
    Then an attestation-failure alert for "agent-042" MUST be created per FR-115 with source "polling"
    And repeated failed observations while the alert is active MUST increment its occurrence count instead of creating duplicates

  Scenario: Graceful degradation when Keylime API is unreachable
    Given the background observation task is running
    And the Keylime Verifier API becomes unreachable
    When the next observation cycle executes
    Then the task MUST log a warning indicating the Verifier is unreachable
    And the task MUST NOT crash or panic
    And the task MUST retry on the subsequent interval
    And previously recorded observations MUST remain intact in the repository
```

### FR-088: Cockpit Plugin Manifest and Sidebar Registration

**Description:** The cockpit-keylime plugin MUST include a `manifest.json` file that registers the plugin in the Cockpit sidebar navigation menu. The manifest MUST declare the plugin's display name, menu path, and entry point. When Cockpit loads, the plugin MUST appear as a sidebar entry under the appropriate category (e.g., "Networking" or a custom "Security" category). The plugin MUST load its entry point (`index.html`) inside a Cockpit iframe when the user clicks the sidebar entry. The manifest MUST declare the plugin's required Cockpit API version.

**Trace:** Cockpit Plugin - Deployment Model; FR-003 (Sidebar Navigation)

```gherkin
Feature: Cockpit Plugin Manifest and Sidebar Registration

  Scenario: Plugin appears in Cockpit sidebar
    Given the cockpit-keylime RPM is installed to /usr/share/cockpit/keylime/
    And the manifest.json declares a menu entry "Keylime Attestation"
    When the user logs into Cockpit at :9090
    Then a "Keylime Attestation" entry MUST appear in the Cockpit sidebar
    And clicking the entry MUST load the plugin's index.html in the content iframe

  Scenario: Manifest declares required Cockpit API version
    Given the manifest.json includes a "requires" field specifying the minimum Cockpit version
    When Cockpit loads the plugin manifest
    Then Cockpit MUST validate the version requirement before registering the plugin
    And if the running Cockpit version is below the minimum, the plugin MUST NOT appear in the sidebar

  Scenario: Plugin loads in isolated iframe
    Given the user clicks "Keylime Attestation" in the Cockpit sidebar
    When the plugin content loads
    Then the plugin MUST render inside a Cockpit-managed iframe
    And the plugin's DOM MUST be isolated from other Cockpit pages and plugins
```

### FR-089: REST Communication via cockpit.http() Bridge Proxy

**Description:** In Cockpit deployments, the plugin MUST use `cockpit.http()` to send REST API requests to the `keylime-webtool-backend`. The `cockpit.http()` call MUST be configured with the backend's host and port, and MUST include TLS options (`tls.authority`, `tls.certificate`, `tls.key`) when mTLS is required (FR-091). The cockpit-bridge acts as a server-side proxy: HTTP requests are issued from the server running Cockpit, not from the browser. The plugin MUST NOT make direct browser-to-backend HTTP requests. All API requests MUST flow through `cockpit.http()` and MUST use the same REST API contract as the standalone SPA (SDD 3.4.1 through 3.4.3).

**Trace:** Cockpit Plugin - Communication; NFR-028 (Mandatory Bridge Proxy); SDD 3.4.3 (REST API)

```gherkin
Feature: REST Communication via cockpit.http() Bridge Proxy

  Scenario: Fetch agent list through cockpit-bridge
    Given the cockpit-keylime plugin is loaded in Cockpit
    And the backend is running at host "backend.local" port 8080
    When the plugin requests the agent list
    Then the request MUST be issued via cockpit.http("backend.local", { port: 8080 })
    And the HTTP request MUST originate from the Cockpit server, not the browser
    And the response MUST conform to the standard API envelope (SDD 3.4.1)

  Scenario: cockpit.http() handles backend error
    Given the backend returns HTTP 502 Bad Gateway
    When the plugin receives the error response via cockpit.http()
    Then the plugin MUST parse the standard error envelope
    And the plugin MUST display a descriptive error message to the user

  Scenario: No direct browser-to-backend requests
    Given the cockpit-keylime plugin is loaded in Cockpit
    When the plugin communicates with the backend
    Then no XMLHttpRequest or fetch() calls MUST be made directly to the backend from the browser
    And all REST communication MUST flow through cockpit.http() via cockpit-bridge
```

### FR-090: Real-Time WebSocket via websocket-stream1 Raw Channel

**Description:** In Cockpit deployments, the plugin MUST use `cockpit.channel()` with the `websocket-stream1` payload type to establish a WebSocket connection to the backend's `/ws/events` endpoint through cockpit-bridge. The channel MUST carry the same JSON message format as the standalone SPA's native WebSocket connection (SDD 3.4.4). The plugin MUST implement reconnection logic with exponential backoff (matching the standalone SPA's 2^n * 1000ms strategy, capped at 30 seconds) when the channel closes unexpectedly. The backend's WebSocket protocol remains unchanged — cockpit-bridge translates the raw channel into a standard WebSocket connection.

**Trace:** Cockpit Plugin - Communication; NFR-021 (WebSocket Real-Time Updates); SDD 3.4.4

```gherkin
Feature: Real-Time WebSocket via websocket-stream1 Raw Channel

  Scenario: Receive real-time agent state updates
    Given the cockpit-keylime plugin has opened a websocket-stream1 channel to /ws/events
    When an agent transitions from GET_QUOTE to FAILED on the backend
    Then the plugin MUST receive a JSON message through the channel
    And the message format MUST match the WebSocket protocol defined in SDD 3.4.4
    And the plugin MUST update the UI to reflect the state change

  Scenario: Reconnect on channel close
    Given the websocket-stream1 channel is established
    When cockpit-bridge closes the channel unexpectedly
    Then the plugin MUST attempt reconnection with exponential backoff
    And the backoff interval MUST start at 1 second and cap at 30 seconds
    And a connection status indicator MUST show "reconnecting"

  Scenario: Channel uses cockpit-bridge as proxy
    Given the plugin opens a websocket-stream1 channel
    When the channel connects to the backend WebSocket endpoint
    Then the connection MUST be proxied through cockpit-bridge
    And no direct browser WebSocket connection MUST be established to the backend
```

### FR-091: mTLS Certificate Configuration via cockpit-bridge TLS Options

**Description:** In Cockpit deployments, mTLS certificates for backend communication MUST be configured via cockpit-bridge TLS options passed to `cockpit.http()` and `cockpit.channel()`. The plugin MUST read certificate paths from a configuration file (e.g., `/etc/cockpit/keylime.conf`) and pass them as `tls.authority` (CA certificate), `tls.certificate` (client certificate), and `tls.key` (client private key) parameters. Certificate files MUST be readable by the cockpit-ws process. The plugin MUST NOT expose certificate file paths in the browser DOM or JavaScript console. This replaces the Settings page certificate configuration (FR-073) for Cockpit deployments — the mTLS certificate section MUST NOT be rendered in Cockpit mode.

**Trace:** Cockpit Plugin - Security; FR-073 (mTLS Certificate Configuration); SR-004 (mTLS)

```gherkin
Feature: mTLS Certificate Configuration via cockpit-bridge TLS Options

  Scenario: cockpit-bridge uses mTLS for backend communication
    Given /etc/cockpit/keylime.conf specifies certificate paths:
      | Key             | Value                                |
      | tls.authority   | /etc/keylime/certs/cacert.crt        |
      | tls.certificate | /etc/keylime/certs/client-cert.crt   |
      | tls.key         | /etc/keylime/certs/client-private.pem |
    When the plugin issues a cockpit.http() request to the backend
    Then cockpit-bridge MUST establish the connection using the configured client certificate
    And the backend MUST validate the client certificate via mTLS

  Scenario: Missing certificate configuration
    Given /etc/cockpit/keylime.conf does not contain TLS configuration
    When the plugin attempts to connect to the backend via cockpit.http()
    Then the plugin MUST display an error indicating missing mTLS configuration
    And the plugin MUST NOT fall back to unencrypted communication

  Scenario: Certificate paths not exposed to browser
    Given the plugin reads certificate paths from the configuration file
    When the plugin renders in the browser
    Then certificate file paths MUST NOT appear in the browser DOM
    And certificate file paths MUST NOT be logged to the JavaScript console
```

### FR-092: PAM-Based Authentication for Cockpit Deployments

**Description:** In Cockpit deployments, user authentication MUST be handled by Cockpit's PAM-based system login. The OIDC/SAML authentication flow (SR-001) MUST NOT be used. The cockpit-bridge MUST pass the authenticated system user identity to the backend. The backend MUST map the system user to its RBAC role (SR-003) using a configurable mapping (e.g., system group membership → dashboard role). The plugin MUST NOT display a login page — Cockpit's login screen handles authentication before the plugin loads. Session lifetime MUST be governed by the Cockpit session, not by JWT expiry (SR-010).

**Trace:** Cockpit Plugin - Authentication; SR-001 (OIDC/SAML Authentication); SR-030 (PAM Authentication); SR-003 (RBAC)

```gherkin
Feature: PAM-Based Authentication for Cockpit Deployments

  Scenario: User authenticates via Cockpit login
    Given the user navigates to Cockpit at :9090
    When the user enters valid system credentials (PAM authentication)
    Then Cockpit MUST establish an authenticated session
    And the cockpit-keylime plugin MUST load without requiring additional authentication
    And the plugin MUST NOT display a login page

  Scenario: System user mapped to RBAC role
    Given the system user "admin-user" belongs to the "keylime-admin" group
    And the backend role mapping is configured as: keylime-admin → Admin
    When the plugin requests user role information from the backend
    Then the backend MUST return the Admin role for this user
    And the plugin MUST render Admin-level controls

  Scenario: Unauthenticated access prevented
    Given the user has not logged into Cockpit
    When the user attempts to access the Cockpit URL directly
    Then Cockpit MUST redirect the user to its PAM login screen
    And no plugin content MUST be rendered until authentication succeeds

  Scenario: Session governed by Cockpit
    Given the user is authenticated via Cockpit's PAM login
    When the Cockpit session expires or the user logs out of Cockpit
    Then the plugin session MUST terminate immediately
    And the plugin MUST NOT maintain an independent session via JWT
```

### FR-093: RPM Packaging and /usr/share/cockpit/ Installation

**Description:** The cockpit-keylime plugin MUST be packaged as an RPM. The RPM MUST install all plugin assets (JavaScript bundle, HTML entry point, manifest.json, CSS, and static resources) to `/usr/share/cockpit/keylime/`. The RPM MUST declare dependencies on `cockpit-ws` and `cockpit-bridge`. The RPM MUST NOT require a post-install service restart — Cockpit dynamically discovers plugins from `/usr/share/cockpit/`. The RPM MUST include a configuration template at `/etc/cockpit/keylime.conf.example` with documented backend connection and TLS settings. The RPM MUST be installable on RHEL 9+, CentOS Stream 9+, and Fedora 39+ systems.

**Trace:** Cockpit Plugin - Packaging; NFR-012 (Air-Gapped Deployment); NFR-013 (Self-Contained Packaging); NFR-015 (RPM Deployment)

```gherkin
Feature: RPM Packaging and Installation

  Scenario: Install plugin via RPM
    Given the cockpit-keylime RPM package is available
    When the administrator runs "dnf install cockpit-keylime"
    Then the RPM MUST install files to /usr/share/cockpit/keylime/
    And the installed files MUST include manifest.json, index.html, and the JavaScript bundle
    And the plugin MUST appear in the Cockpit sidebar without restarting cockpit-ws

  Scenario: RPM declares correct dependencies
    Given the cockpit-keylime RPM spec
    Then the RPM MUST declare "Requires: cockpit-ws" and "Requires: cockpit-bridge"
    And the RPM MUST NOT declare dependencies on external CDNs or runtime internet access

  Scenario: Configuration template installed
    Given the cockpit-keylime RPM is installed
    Then a configuration template MUST exist at /etc/cockpit/keylime.conf.example
    And the template MUST document all configurable settings including backend URL and TLS paths

  Scenario: Uninstall removes plugin cleanly
    Given the cockpit-keylime RPM is installed
    When the administrator runs "dnf remove cockpit-keylime"
    Then all files in /usr/share/cockpit/keylime/ MUST be removed
    And the plugin MUST no longer appear in the Cockpit sidebar
    And user configuration in /etc/cockpit/keylime.conf MUST be preserved
```

### FR-094: Conditional Plugin Visibility via Manifest Conditions

**Description:** The cockpit-keylime manifest.json SHOULD support a `conditions` field that controls plugin visibility based on system state. The plugin SHOULD use `path-exists` conditions to verify that required files (e.g., the backend configuration file or mTLS certificates) are present before registering the plugin in the sidebar. When conditions are not met, the plugin MUST NOT appear in the Cockpit sidebar. This prevents users from seeing a non-functional plugin entry when the backend or certificates are not configured on the local system.

**Trace:** Cockpit Plugin - Deployment Model; FR-088 (Plugin Manifest)

```gherkin
Feature: Conditional Plugin Visibility via Manifest Conditions

  Scenario: Plugin hidden when configuration is missing
    Given the manifest.json declares a condition: path-exists "/etc/cockpit/keylime.conf"
    And the file /etc/cockpit/keylime.conf does not exist on the system
    When the user logs into Cockpit
    Then the "Keylime Attestation" entry MUST NOT appear in the Cockpit sidebar

  Scenario: Plugin visible when configuration exists
    Given the manifest.json declares a condition: path-exists "/etc/cockpit/keylime.conf"
    And the file /etc/cockpit/keylime.conf exists on the system
    When the user logs into Cockpit
    Then the "Keylime Attestation" entry MUST appear in the Cockpit sidebar

  Scenario: Multiple conditions evaluated
    Given the manifest.json declares conditions:
      | Condition    | Path                                  |
      | path-exists  | /etc/cockpit/keylime.conf             |
      | path-exists  | /etc/keylime/certs/client-cert.crt    |
    When all condition paths exist on the system
    Then the plugin MUST appear in the Cockpit sidebar
    But if any condition path is missing
    Then the plugin MUST NOT appear in the Cockpit sidebar
```

### FR-095: Registrar Reachability, Latency, and Registration Monitoring

**Description:** The System MUST monitor Keylime Registrar health using metrics derivable from the Keylime Registrar REST API and the dashboard backend's own instrumentation. Monitored metrics MUST include: registrar reachability (boolean probe result), API round-trip latency in milliseconds from a lightweight probe request, registered agent count (from `GET /v2/agents/` on the Registrar), and registration throughput (derived by computing registered-agent-count deltas across successive polling intervals). Unlike verifier monitoring (FR-064), the Registrar has no circuit breaker requirement — NFR-017 applies exclusively to Verifier API calls. Core service health probes MUST bypass any future connection-management layer to reflect real connectivity status, consistent with the FR-057 precedent for core service health checks. Registrar metrics MUST be included in the unified performance summary endpoint alongside verifier metrics (FR-064) so the frontend can fetch both Verifier and Registrar health in a single API call.

**Trace:** System Performance - Registrar Metrics; FR-057 (Backend Connectivity); FR-064 (Verifier Metrics)

```gherkin
Feature: Registrar Reachability, Latency, and Registration Monitoring

  Scenario: Display registrar reachability and latency
    Given the deployment has one registrar at 10.0.0.2:8891
    When the user navigates to System Performance
    Then the registrar MUST display a reachability indicator (green "UP" or red "DOWN")
    And the registrar MUST display its API round-trip latency in milliseconds
    And no circuit breaker state MUST be displayed for the registrar (NFR-017 is Verifier-only)

  Scenario: Alert on registrar unreachable
    Given the registrar at 10.0.0.2:8891 is unreachable
    When the System probe fails to connect to the registrar
    Then the registrar MUST display a red "DOWN" indicator
    And a CRITICAL alert MUST be raised indicating "Registrar unreachable"

  Scenario: Display registered agent count
    Given the registrar is reachable
    When the System queries GET /v2/agents/ on the registrar
    Then the registered agent count MUST be displayed in the System Performance view
    And the count MUST reflect the total number of agents currently registered with the registrar

  Scenario: Display registration throughput
    Given the System has queried the registrar agent count at two successive polling intervals
    When the user views the System Performance summary
    Then the registration throughput (registrations per interval) MUST be displayed as the delta between successive agent counts
    And a negative delta MUST be displayed when agents are deregistered between intervals

  Scenario: Registrar metrics included in unified performance endpoint
    Given the unified performance summary endpoint is called
    When the response is returned
    Then the response MUST include both verifier metrics (FR-064) and registrar metrics
    And registrar metrics MUST include reachability, latency, agent count, and registration throughput
    And the frontend MUST be able to render both metric sets from a single API call

  Scenario: Registrar probe bypasses connection management
    Given a hypothetical connection management layer is configured for the registrar
    And the registrar service is reachable
    When the System performs a registrar health probe
    Then the probe MUST connect directly to the registrar endpoint
    And the probe result MUST reflect actual registrar connectivity
```

**Implementation Notes:** The Keylime Registrar REST API exposes agent registration data via `GET /v2/agents/` and individual agent details via `GET /v2/agents/{agent_id}`. Registration throughput is a derived metric computed by the dashboard backend by comparing the registered agent count across successive polling intervals — it is not read directly from a Registrar endpoint. The Registrar API does not expose registration error rates or internal queue depths; monitoring those metrics would require an external observability stack and is outside the scope of this requirement. Unlike the Verifier (which has a circuit breaker per NFR-017), the Registrar has no circuit breaker requirement in this specification — probes are always direct.

<!-- CHANGED: Added FR-096 through FR-101 for Keylime notification ingestion, alert alignment, and delivery — upstream Keylime notification potential (ZeroMQ/webhook push channels, signed payloads, severity labels, comm_error events) was not previously leveraged by the Dashboard -->

### FR-096: Revocation Notification Ingestion, Persistence, and History

**Description:** The System MUST capture Keylime revocation notifications received on any enabled ingestion channel — the ZeroMQ revocation channel per NFR-006 and the webhook receiver per FR-097 — and persist each notification as a durable record. Each persisted record MUST include the Keylime notification payload fields: `type` (`revocation` or `comm_error`), `agent_id`, `ip`, `port`, `event_id`, `severity_label`, `context`, `meta_data`, and `event_time`, plus ingestion metadata: receiving channel, reception timestamp, and signature validation result (SR-031). The System MUST distinguish `revocation` events (attestation failure) from `comm_error` events (agent unreachable) in the persisted record and in the notification feed (FR-009). The System MUST deduplicate notifications for the same agent and event received on more than one channel. Persisted notifications MUST feed the Revocation Events (24h) KPI (FR-001) and MUST be queryable through the in-app notification API (FR-009) with filtering by agent, notification type, and severity.

**Trace:** Revocation - Notification Channels; FR-001 (Revocation Events KPI); FR-009 (In-App Notification System); NFR-006 (Event-Driven Ingestion); SR-031 (Signature Verification)

```gherkin
Feature: Revocation Notification Ingestion, Persistence, and History

  Scenario: Persist a ZeroMQ revocation notification
    Given the System is subscribed to the Verifier's ZeroMQ revocation channel
    And the Verifier publishes a revocation for agent "agent-042" with severity_label "critical" and event_id "qoute_validation.quote_validation"
    When the System ingests the notification
    Then the notification MUST be persisted with type "revocation", agent_id "agent-042", severity_label "critical", and event_id "qoute_validation.quote_validation"
    And the reception timestamp and source channel "zeromq" MUST be recorded
    And the signature validation result MUST be recorded per SR-031

  Scenario: Classify a comm_error notification separately from a revocation
    Given the Verifier publishes a notification with type "comm_error" for agent "agent-017"
    When the System ingests the notification
    Then the persisted record MUST classify the notification as "comm_error"
    And the notification feed MUST present it as an agent-unreachable event distinct from an attestation-failure revocation

  Scenario: Deduplicate the same event received on two channels
    Given the same revocation for agent "agent-042" is received on the ZeroMQ channel and the webhook receiver
    When the System ingests both envelopes
    Then only one notification record MUST be persisted
    And the duplicate MUST be counted but not displayed twice in the notification feed

  Scenario: Revocation Events (24h) KPI computed from persisted records
    Given 6 revocation notifications were persisted in the last 24 hours
    And 2 revocation notifications were persisted more than 24 hours ago
    When the user views the Fleet Overview Dashboard
    Then the Revocation Events (24h) KPI MUST display 6
```

**Implementation Notes:** Upstream Keylime does not persist notifications and provides no REST endpoint to retrieve past notifications — notification delivery is fire-and-forget on all channels (ZeroMQ PUB/SUB, webhook POST, agent-REST fan-out). The Dashboard's persistence layer is therefore the system of record for notification history. Keylime notification payloads carry no sequence number; ordering and completeness rely on `event_time` and the periodic reconciliation sweep (NFR-020).

### FR-097: Verifier Webhook Notification Receiver

**Description:** The System SHOULD expose a webhook receiver endpoint (`POST /api/integrations/notifications/revocation`) that operators can register as the `webhook_url` in the Verifier's `[revocations]` configuration, enabling push-based notification ingestion in environments where the ZeroMQ channel is not enabled. The receiver MUST accept the Keylime notification envelope (`{"msg": ..., "signature": ...}`), respond `200` or `202` on acceptance per the Keylime webhook success contract, and MUST process the payload asynchronously so the Verifier's delivery is not blocked. The receiver MUST enforce SR-031 signature verification and FR-096 deduplication. The Integrations view (FR-057) MUST display configuration guidance for registering the endpoint as the Verifier's `webhook_url`.

**Trace:** Revocation - Notification Channels; FR-046 (Channel Monitoring); FR-096 (Ingestion); SR-031 (Signature Verification); SR-016 (SSRF Protection)

```gherkin
Feature: Verifier Webhook Notification Receiver

  Scenario: Verifier delivers a revocation via webhook
    Given the Verifier's webhook_url is configured to the receiver endpoint
    And the Verifier sends a signed revocation notification for agent "agent-042"
    When the receiver processes the request
    Then the System MUST respond with HTTP 202
    And the notification MUST be persisted and deduplicated per FR-096
    And an alert MUST be generated per FR-098

  Scenario: Receiver does not block the Verifier
    Given the Verifier POSTs a notification to the receiver endpoint
    When the payload is accepted
    Then the HTTP response MUST be returned before persistence and alert generation complete
    And processing MUST continue asynchronously

  Scenario: Malformed envelope rejected
    Given the Verifier POSTs a request whose body is not valid JSON
    When the receiver processes the request
    Then the System MUST respond with HTTP 400
    And no notification MUST be persisted
```

**Implementation Notes:** Keylime treats HTTP 200 and 202 as webhook delivery success and retries on any other status with exponential backoff. The receiver therefore acknowledges syntactically valid envelopes with 202 regardless of the downstream signature-verification outcome; invalid-signature payloads are quarantined per SR-031 rather than rejected at the HTTP layer, avoiding Verifier retry storms for unverifiable messages. The receiver endpoint is exposed by the dashboard backend and is subject to the same transport security as the rest of the backend API.

### FR-098: Keylime Severity and Event Mapping into Dashboard Alerts

**Description:** The System MUST align Dashboard alerts (FR-047) with ingested Keylime notifications (FR-096) by mapping Keylime-native notification fields into the Dashboard alert model. The mapping MUST include: Keylime `severity_label` to Dashboard alert severity; notification `type` to alert type (`revocation` to attestation failure alert, `comm_error` to agent-unresponsive alert); `event_id` and `context` to the alert description and failure categorization (FR-025); and `agent_id` to `affected_agents`. The default severity mapping MUST be: `info` and `notice` to info; `warning` and `error` to warning; `critical`, `alert`, and `emergency` to critical. Because Keylime Verifier deployments can define custom `severity_labels` and `severity_policy`, the mapping MUST be administrator-configurable. Alerts generated from notifications MUST enter the FR-047 lifecycle in the New state and MUST be eligible for auto-resolve per FR-049 when the agent subsequently passes attestation. Notification-derived alerts MUST be generated through the unified FR-115 rules: when an active polling- or threshold-derived alert already exists for the same agent and condition, the notification MUST merge into that alert (no duplicate) with severity raised to the higher of the two mappings, and the merge MUST be recorded in the audit log.

**Trace:** Revocation - Alert Workflow; FR-025 (Failure Categorization); FR-047 (Alert Lifecycle); FR-049 (Alert Auto-Resolve); FR-096 (Ingestion)

```gherkin
Feature: Keylime Severity and Event Mapping into Dashboard Alerts

  Scenario: Critical revocation generates a critical alert
    Given an ingested notification has type "revocation", severity_label "critical", and event_id "qoute_validation.quote_validation" for agent "agent-042"
    When the System applies the severity and event mapping
    Then a CRITICAL alert MUST be created in the "New" state
    And the alert type MUST be attestation failure
    And the alert description MUST include the event_id and the context message
    And agent "agent-042" MUST be listed in affected_agents

  Scenario: comm_error generates an agent-unresponsive alert
    Given an ingested notification has type "comm_error" and severity_label "error" for agent "agent-017"
    When the System applies the severity and event mapping
    Then a WARNING alert of type agent-unresponsive MUST be created for agent "agent-017"

  Scenario: Administrator remaps custom severity labels
    Given the Keylime Verifier deployment defines a custom severity label "security-incident"
    And the administrator maps "security-incident" to CRITICAL
    When an ingested notification carries severity_label "security-incident"
    Then the generated alert MUST have CRITICAL severity

  Scenario: Alert auto-resolves on subsequent successful attestation
    Given agent "agent-042" has an active alert generated from a revocation notification
    When agent "agent-042" passes a subsequent attestation cycle
    Then the alert MUST be resolved per FR-049 with resolution reason "auto-resolved on successful re-attestation"
```

### FR-099: Agent Detail Last Failure Event Context

**Description:** The System MUST surface the Keylime Verifier agent status fields `severity_level` and `last_event_id` in the Agent Detail overview panel (FR-018). When either field is non-null, the System MUST display the severity label corresponding to `severity_level` and the `last_event_id` value, and MUST provide a link from the panel to the notification history (FR-096) filtered by that agent. When both fields are null (agent attesting successfully with no recorded failure), the panel MUST display a null indicator. These fields reflect the Verifier's persisted last-failure summary and MUST be available even when no push notification has been received, serving as a polling-derived fallback signal for environments without notification channels.

**Trace:** Agent Detail - Overview Panel; FR-018 (Agent Detail); FR-096 (Notification History); NFR-007 (Polling Fallback)

```gherkin
Feature: Agent Detail Last Failure Event Context

  Scenario: Display last failure event for a failing agent
    Given the Verifier reports agent "agent-042" with severity_level 5 and last_event_id "qoute_validation.quote_validation"
    When the user views the Agent Detail overview for "agent-042"
    Then the panel MUST display the severity label corresponding to severity_level 5
    And the panel MUST display the last_event_id "qoute_validation.quote_validation"
    And a link MUST navigate to the notification history filtered by agent "agent-042"

  Scenario: Null failure context for a healthy agent
    Given the Verifier reports agent "agent-007" with severity_level null and last_event_id null
    When the user views the Agent Detail overview for "agent-007"
    Then the panel MUST display a null indicator for the last failure event

  Scenario: Failure context available without notification channels
    Given the deployment has no notification ingestion channel enabled
    And the Verifier reports agent "agent-017" with a non-null last_event_id
    When the user views the Agent Detail overview for "agent-017"
    Then the last failure event context MUST still be displayed from Verifier status polling
```

**Implementation Notes:** The Verifier resets `severity_level` and `last_event_id` to null on successful re-attestation, so these fields represent the current (not historical) failure summary. `last_event_id` values follow Keylime's failure taxonomy (e.g., `qoute_validation.quote_validation` — the `qoute` spelling is an upstream Keylime typo preserved verbatim in event identifiers).

### FR-100: Real-Time Notification Delivery via WebSocket and Toast

**Description:** The System MUST deliver ingested notifications (FR-096) to connected frontends in real time by providing a `notifications` channel on the WebSocket endpoint (NFR-021). When a new notification passes the configurable severity threshold (FR-009), the backend MUST push it on the `notifications` channel so the notification bell badge updates without polling. The severity threshold MUST gate only this delivery (and the toast below); it MUST NOT gate FR-115 alert creation, which MUST occur for every ingested notification mapped to an alert regardless of the delivery threshold. Notifications mapped to critical alerts (FR-098) MUST additionally trigger an ephemeral toast notification in the frontend. Toasts MUST auto-dismiss after 8 seconds, be manually dismissible, and navigate to the corresponding alert detail (FR-047) when clicked. The System MUST provide a mark-as-read API used by the notification panel to update the unread badge count (FR-009).

**Trace:** Dashboard - Navigation Structure; FR-009 (In-App Notification System); FR-047 (Alert Lifecycle); FR-098 (Severity Mapping); NFR-021 (WebSocket Real-Time Updates); NFR-029 (Notification Latency)

```gherkin
Feature: Real-Time Notification Delivery via WebSocket and Toast

  Scenario: Bell badge updates over WebSocket without polling
    Given a user is connected to the notifications WebSocket channel
    And the notification bell shows 2 unread notifications
    When the backend ingests a new notification passing the severity threshold
    Then the notification MUST be pushed on the notifications channel
    And the bell badge MUST update to 3 without an HTTP polling request

  Scenario: Critical notification triggers a toast
    Given a user is viewing any dashboard page
    When a notification mapped to a critical alert is ingested
    Then an ephemeral toast MUST be displayed
    And the toast MUST auto-dismiss after 8 seconds if not interacted with
    And clicking the toast MUST navigate to the corresponding alert detail

  Scenario: Mark notification as read via API
    Given the user has 5 unread notifications
    When the user opens a notification in the notification panel
    Then the mark-as-read API MUST be invoked for that notification
    And the unread badge count MUST decrement to 4
```

> **Cockpit Deployment Note:** In Cockpit deployments, the `notifications` channel is multiplexed over the `websocket-stream1` raw channel (FR-090) and toasts are rendered with the PatternFly `Alert` component consistent with the Cockpit UI paradigm (see FR-009 Cockpit note).

### FR-101: Externally Deleted Agent Detection

**Description:** The System SHOULD detect agents removed from the Keylime Verifier outside of Dashboard-initiated actions (FR-019) and surface this as an informational notification. Because upstream Keylime emits no notification when an agent is deleted — the Verifier only removes the agent from its agent list — detection MUST rely on the periodic reconciliation sweep (NFR-020) comparing the previously known fleet against the current Verifier agent list. When an agent known to the Dashboard disappears and was not deleted through the Dashboard, the System SHOULD record an info-level notification ("Agent removed externally") in the notification history (FR-096) and the audit log (FR-042). The System MUST NOT raise a critical alert for external deletions because they may be routine operational activity such as tenant-driven decommissioning.

**Trace:** Revocation - Alert Workflow; FR-019 (Agent Actions); FR-042 (Audit Event Log); FR-096 (Notification History); NFR-020 (Periodic Reconciliation)

```gherkin
Feature: Externally Deleted Agent Detection

  Scenario: Agent disappears between reconciliation sweeps
    Given agent "agent-042" was present in the previous reconciliation sweep
    And agent "agent-042" does not appear in the current Verifier agent list
    And agent "agent-042" was not deleted through the Dashboard
    When the reconciliation sweep completes
    Then an info-level notification MUST be recorded indicating "Agent removed externally"
    And the audit log MUST record the removal with the agent identifier

  Scenario: Dashboard-initiated deletion does not raise an external-removal notification
    Given the user deletes agent "agent-100" via the Dashboard delete action
    When the next reconciliation sweep runs
    Then no external-removal notification MUST be recorded for agent "agent-100"
```

**Implementation Notes:** This requirement documents an upstream Keylime limitation: agent deletion (`DELETE /vX/agents/{agent_id}`) emits no notification on any channel, and the Verifier's notification types are limited to `revocation` and `comm_error`. Fleet-diff detection during the NFR-020 sweep is therefore the only available mechanism; consumers polling `GET /vX/agents/{agent_id}` would observe HTTP 404 after deletion.

<!-- CHANGED: Added FR-102 through FR-108 for Direct Mode — a backend-less operating mode where the frontend talks directly to the Keylime Verifier/Registrar APIs; production-only, activated as a third segment of the FR-074 environment toggle, mTLS via browser-held client certificate, polling-based reads, and Verifier/Registrar-native management operations -->

### FR-102: Direct Mode Activation via Environment Segmented Control

**Description:** The System MUST extend the environment segmented control on the Settings page (FR-074) with a third segment — "Direct" — so the control offers **Mock | Production | Direct**. Direct Mode MUST be production-only: selecting the Direct segment MUST NOT populate URL fields with mock defaults, and the mode MUST NOT be combined with mock data or mock fixtures. While Direct is selected, the Backend URL field MUST NOT be rendered (same suppression pattern as the Cockpit deployment note in FR-072); only the Verifier and Registrar URL fields MUST remain configurable. The active segment MUST be persisted as an explicit mode flag so that page-load auto-detection (FR-074) does not rely on URL comparison alone. Switching to or from Direct MUST require an explicit apply action, consistent with FR-074.

**Trace:** Settings - Environment Switching; FR-072 (Runtime Keylime Connection URL Configuration); FR-074 (Mock/Production Environment Toggle)

```gherkin
Feature: Direct Mode Activation

  Scenario: Select the Direct segment
    Given the user is on the Settings page
    When the user selects "Direct" in the environment segmented control
    Then the Verifier and Registrar URL fields MUST remain configurable
    And the Backend URL field MUST NOT be rendered
    And no mock default URLs MUST be populated
    And the user MUST confirm the change (Apply) for it to take effect

  Scenario: Page-load auto-detection uses the persisted mode flag
    Given Direct Mode was active when the browser was closed
    When the user reloads the Settings page
    Then the "Direct" segment MUST be shown as active
    And the mode MUST be restored from the persisted mode flag rather than URL comparison

  Scenario: Direct Mode takes effect after apply
    Given the user has selected and applied "Direct"
    When the user navigates to any view
    Then a persistent Direct Mode indicator MUST be visible (FR-106)
    And no request MUST be made to the dashboard backend (FR-103)
```

### FR-103: Direct Mode Browser-Side Connection Persistence and Backend Surface Suppression

**Description:** In Direct Mode, all connection configuration (Verifier URL, Registrar URL, and the mode flag of FR-102) MUST persist browser-side (e.g., localStorage), because the backend settings API (FR-072) and TOML persistence (FR-075) are unavailable by definition of the mode. While Direct Mode is active, the frontend MUST NOT issue any request to the dashboard backend. Backend-oriented connectivity surfaces — the Webtool Backend section of the connectivity status dashboard (FR-057) and the Webtool Backend health check (FR-077) — MUST NOT be rendered or polled.

**Trace:** Settings - Configuration Persistence; FR-057 (Backend Connectivity Status); FR-072 (Runtime Connection URL Configuration); FR-075 (TOML Config File Persistence); FR-077 (Webtool Backend Health Check)

```gherkin
Feature: Direct Mode Connection Persistence

  Scenario: Configuration survives page reload
    Given Direct Mode is active with Verifier URL "https://verifier:8881"
    When the user reloads the page
    Then the frontend MUST restore the Verifier URL from browser-side storage
    And the frontend MUST NOT call the backend settings API

  Scenario: No backend requests in Direct Mode
    Given Direct Mode is active
    When the user browses any available view
    Then no HTTP request MUST be made to the dashboard backend

  Scenario: Backend health surfaces suppressed
    Given Direct Mode is active
    When the user opens the connectivity status view
    Then the "Webtool Backend" section MUST NOT be rendered
    And its health check MUST NOT be polled
```

<!-- CHANGED: Corrected Verifier API paths after frontend implementation feedback: upstream Keylime serves the Verifier REST API under /v2.0/... with no /api prefix (the /api prefix exists only in the dashboard backend URL space), and reactivate is the sub-path PUT /v2.0/agents/{agent_id}/reactivate (keylime/web/verifier_server.py, cloud_verifier_tornado.py) -->

### FR-104: Direct Mode Fleet and Agent Reads from Keylime APIs

**Description:** In Direct Mode, the fleet list, agent detail, and fleet KPIs MUST be served directly from the Keylime APIs by the frontend: the agent list via `GET /v2.0/agents` (Verifier), agent detail — including quote status, TPM/PCR values, and IMA results — via `GET /v2.0/agents/{agent_id}` (Verifier), and registered-agent identity data via `GET /v2.0/agents` and `GET /v2.0/agents/{agent_id}` (Registrar). Updates MUST be obtained by polling at the configured refresh interval (FR-002, FR-006, NFR-001); WebSocket channels (NFR-021, FR-090) MUST NOT be used. KPI cards MUST be computed client-side from the retrieved agent list with the same aggregation semantics as the backend KPI fallback computation. Direct Mode SHOULD be operated within the polling-fallback fleet scale target (NFR-009).

**Trace:** Agent Fleet - List View; Agent Detail - Overview Panel; Dashboard - Key Performance Indicators; NFR-002 (Dual API Version Support)

```gherkin
Feature: Direct Mode Fleet and Agent Reads

  Scenario: Fleet list renders directly from the Verifier
    Given Direct Mode is active and the Verifier is reachable
    When the user opens the Fleet view
    Then agent states MUST be rendered from "GET /v2.0/agents"
    And the data MUST refresh on the configured polling interval
    And no request MUST be made to the dashboard backend

  Scenario: Agent detail reads quote and measurement data
    Given Direct Mode is active
    When the user opens the detail page of agent "a1b2c3d4"
    Then quote status, TPM/PCR values, and IMA results MUST be rendered from "GET /v2.0/agents/a1b2c3d4"

  Scenario: KPIs are computed client-side
    Given Direct Mode is active and the agent list is loaded
    When the user opens the Dashboard overview
    Then KPI cards MUST be computed in the browser from the retrieved agent list
    And the computation MUST match the backend KPI aggregation semantics

  Scenario: Historical data is not available
    Given Direct Mode is active
    When the user views an agent detail page
    Then no attestation timeline history MUST be offered beyond the current Verifier response
```

### FR-105: Direct Mode Agent Management Operations

**Description:** In Direct Mode, the agent management operations natively supported by the Keylime APIs MUST be available as the counterpart of the standard-mode Agent Actions (FR-019): adding an agent (`POST /v2.0/agents/{agent_id}`), Reactivate (`PUT /v2.0/agents/{agent_id}/reactivate`), and Delete (`DELETE /v2.0/agents/{agent_id}`) on the Verifier, and deleting a registered agent (`DELETE /v2.0/agents/{agent_id}`) on the Registrar. The delete confirmation dialog MUST include the FR-109 chained Registrar registration removal option; when checked, the frontend MUST issue the Verifier deletion first and the Registrar deletion second, directly and without an audit entry (SR-032). Backend-mediated actions (Force Attest via the dashboard pipeline, Export of historical data) MUST NOT be rendered in Direct Mode. Because the dashboard audit trail (FR-042), change-management integration (FR-041), and RBAC (SR-003) are backend capabilities, they MUST NOT be available (SR-032); destructive actions SHOULD require an explicit confirmation dialog, and completed operations MUST be reflected in the UI within one refresh interval.

**Trace:** Agent Detail - Overview Panel; FR-019 (Agent Actions); SR-032 (Direct Mode Browser-Held mTLS Client Key)

```gherkin
Feature: Direct Mode Agent Management

  Scenario: Delete an agent directly on the Verifier
    Given Direct Mode is active
    And the user has confirmed the delete dialog for agent "a1b2c3d4"
    When the user performs the Delete action
    Then "DELETE /v2.0/agents/a1b2c3d4" MUST be invoked on the Verifier
    And the fleet list MUST reflect the removal within one refresh interval

  Scenario: Reactivate an agent directly on the Verifier
    Given Direct Mode is active and agent "a1b2c3d4" is stopped
    When the user performs the Reactivate action
    Then "PUT /v2.0/agents/a1b2c3d4/reactivate" MUST be invoked on the Verifier

  Scenario: Add an agent directly on the Verifier
    Given Direct Mode is active
    When the user submits a new agent "a1b2c3d4" with its enrollment attributes
    Then "POST /v2.0/agents/a1b2c3d4" MUST be invoked on the Verifier
    And the UI MUST reflect the agent in the fleet within one refresh interval

  Scenario: Delete a registered agent on the Registrar
    Given Direct Mode is active and agent "a1b2c3d4" is registered
    When the user performs the Registrar delete action
    Then "DELETE /v2.0/agents/a1b2c3d4" MUST be invoked on the Registrar

  Scenario: Confirmation required for destructive actions
    Given Direct Mode is active
    When the user clicks a delete action
    Then an explicit confirmation dialog MUST be shown before the request is issued
    And no audit entry MUST be claimed, since no dashboard audit trail exists in this mode

  Scenario: Backend-only actions are not rendered
    Given Direct Mode is active
    When the user opens an agent detail page
    Then actions requiring the dashboard backend MUST NOT be rendered
```

### FR-106: Direct Mode Capability Gating and Persistent Mode Indicator

**Description:** While Direct Mode is active, the UI MUST display a persistent indicator that Direct Mode is active. Views requiring backend persistence, ingestion, or integrations — attestation history and analytics (FR-024, FR-030 through FR-032), background attestation recording (FR-087), revocation ingestion and alert lifecycle (FR-046 through FR-049, FR-096 through FR-100), policy management (FR-033 through FR-038), audit log (FR-042), compliance and integrations (FR-059 through FR-063), and the AI Assistant (FR-071) — MUST be either hidden from navigation or rendered as explicitly unavailable with an explanation referencing the active mode. Navigation to a gated view (including deep links) MUST NOT trigger any backend request.

**Trace:** Dashboard - Navigation Structure; NFR-016 (Graceful Degradation)

```gherkin
Feature: Direct Mode Capability Gating

  Scenario: Persistent mode indicator
    Given Direct Mode is active
    When the user navigates to any view
    Then a Direct Mode indicator MUST remain visible on all pages

  Scenario: Backend-dependent view is gated
    Given Direct Mode is active
    When the user navigates to a backend-dependent view (e.g., attestation analytics)
    Then the view MUST be hidden or clearly marked unavailable with an explanation
    And no backend request MUST be attempted

  Scenario: Deep link to a gated view
    Given Direct Mode is active
    When the user opens a deep link to a backend-dependent view
    Then an unavailable-state page MUST be shown referencing the active mode
    And no backend request MUST be attempted
```

<!-- CHANGED: Clarified that Direct Mode gating is capability-driven so backend-dependent capabilities not yet implemented (e.g., the AI Assistant) comply trivially until their views land -->

**Implementation Notes:** The gating list is capability-driven, not component-driven: each entry binds any present or future surface delivering that capability. A capability with no currently implemented view satisfies this requirement trivially until the view lands, at which point it MUST be gated per the rules above without further spec change. State display fidelity in Direct Mode relies on the full Keylime `operational_state` enumeration (SDD 3.3.3): `keylime/common/states.py` is authoritative, including the retry states.

### FR-107: Direct Mode mTLS Client Certificate Handling Without Proxy

**Description:** Direct Mode MUST operate without any intermediate proxy component: requests to the Verifier MUST travel directly from the browser over mTLS using the Verifier client certificate imported by the user into the browser/OS keystore. Web pages cannot select client certificates programmatically, so the frontend MUST NOT attempt per-request certificate selection; it SHOULD instead provide inline guidance for importing the certificate when a request fails due to a missing or rejected client certificate. The backend certificate management UI (FR-073) MUST NOT be used in Direct Mode. This browser-held key constitutes the scoped SR-005 deviation defined in SR-032.

**Trace:** Security - mTLS; SR-004 (mTLS for Keylime API Communication); SR-005 (mTLS Private Key Protection); SR-032 (Direct Mode Browser-Held mTLS Client Key); FR-073 (mTLS Certificate Configuration UI)

```gherkin
Feature: Direct Mode mTLS Client Certificate Handling

  Scenario: mTLS to the Verifier with the imported client certificate
    Given Direct Mode is active
    And the Verifier client certificate/private key is imported into the browser or OS keystore
    When the frontend performs any request against the Verifier
    Then the request MUST be performed over mTLS presenting the imported client certificate
    And no intermediate proxy component MUST be required or used

  Scenario: Guidance on missing client certificate
    Given Direct Mode is active and no usable client certificate is available
    When a Verifier request fails with a certificate error
    Then the frontend MUST show guidance for importing the Verifier client certificate

  Scenario: Backend certificate settings are not used
    Given Direct Mode is active
    When the user opens the Settings page
    Then the backend certificate management UI (FR-073) MUST NOT be offered
```

### FR-108: Direct Mode Reachability Monitoring, Error Handling, and Stale-Data Marking

**Description:** In Direct Mode, the frontend MUST probe Verifier and Registrar reachability and measure request latency itself, reusing the 1-second `refetchInterval` of the standard health check (FR-077), and render the results in the Core Services connectivity surfaces. When an endpoint is unreachable, the UI MUST display an error including the failing URL and a retry affordance. Data previously fetched MUST be marked stale with its last-success timestamp until fresh data arrives. Recovery MUST be detected automatically by the same polling.

**Trace:** Integration Status - Backend Connectivity; FR-064 (Verifier Reachability, Latency, and Capacity Monitoring); FR-077 (Webtool Backend Health Check); FR-095 (Registrar Reachability, Latency, and Registration Monitoring)

```gherkin
Feature: Direct Mode Reachability and Error Handling

  Scenario: Frontend measures reachability and latency
    Given Direct Mode is active
    When the Connectivity view is open
    Then the frontend MUST probe the Verifier and Registrar every 1 second
    And display reachability and latency for the configured URLs

  Scenario: Verifier unreachable
    Given Direct Mode is active and the Verifier is unreachable
    When the next probe completes
    Then an error MUST be shown including the Verifier URL and a retry affordance
    And previously fetched data MUST be marked stale with its last-success timestamp

  Scenario: Automatic recovery
    Given Direct Mode is active and the Verifier was unreachable
    When the Verifier becomes reachable again
    Then the status MUST return to UP within 1 second
    And the stale markings MUST clear with the next successful fetch
```

<!-- CHANGED: Added FR-109 for chained delete — the delete confirmation dialog offers an optional Registrar registration removal step; previously Delete removed the agent from the Verifier only, leaving the Registrar registration behind (matching upstream keylime_tenant -c delete), with no way to remove it from the dashboard -->

### FR-109: Chained Delete with Optional Registrar Registration Removal

**Description:** The System MUST offer an optional Registrar registration removal as a chained step of agent deletion. The delete confirmation dialog for the single-agent Delete action (FR-019) and for the bulk Delete operation (FR-016) MUST include a checkbox "Also delete Registrar registration", unchecked by default so that the default behavior preserves the upstream `keylime_tenant -c delete` semantics (registration retained), accompanied by explanatory text stating that a removed registration requires the agent to re-register with the Registrar before it can be re-attested. When the option is checked and the delete is confirmed, the System MUST delete the agent from the Verifier first (`DELETE /v2.0/agents/{agent_id}`) and the Registrar registration second (`DELETE /v2.0/agents/{agent_id}` on the Registrar). The Verifier deletion MUST NOT be rolled back if the Registrar deletion fails; instead the System MUST surface a warning identifying the agent and its remaining Registrar registration, with a retry affordance for the Registrar deletion. A Registrar response indicating that no registration exists (HTTP 404) MUST be treated as an idempotent success and MUST NOT produce a warning. In standard mode the backend MUST mediate both deletions and record each as a separate audit entry (FR-042); in Direct Mode the frontend MUST issue both calls directly (FR-105, SR-032) and MUST NOT claim an audit entry. For bulk delete, the checkbox MUST apply to the entire selection and partial Registrar-deletion failures MUST be summarized per the FR-016 partial-failure pattern. The chained option MUST be governed by the same RBAC gating as Delete (SR-003, Admin-only); no separate permission is introduced.

**Trace:** Agent Detail - Overview Panel; FR-016 (Bulk Operations); FR-019 (Agent Actions); FR-105 (Direct Mode Agent Management Operations)

```gherkin
Feature: Chained Delete with Optional Registrar Registration Removal

  Scenario: Delete confirmation offers Registrar registration removal
    Given an Admin user clicks the Delete action for agent "a1b2c3d4"
    When the confirmation dialog is displayed
    Then a checkbox "Also delete Registrar registration" MUST be displayed, unchecked by default
    And the dialog MUST explain that a removed registration requires the agent to re-register before it can be re-attested

  Scenario: Chained delete removes the agent from both Verifier and Registrar
    Given the delete confirmation dialog for agent "a1b2c3d4"
    And the user has checked "Also delete Registrar registration"
    When the user confirms the delete
    Then "DELETE /v2.0/agents/a1b2c3d4" MUST be invoked on the Verifier
    And "DELETE /v2.0/agents/a1b2c3d4" MUST be invoked on the Registrar once the Verifier deletion has succeeded

  Scenario: Registrar deletion failure does not roll back the Verifier deletion
    Given the user has confirmed a chained delete for agent "a1b2c3d4"
    And the Registrar deletion fails
    When the delete operation completes
    Then a warning MUST be displayed identifying agent "a1b2c3d4" and its remaining Registrar registration
    And a retry affordance for the Registrar deletion MUST be offered
    And the Verifier deletion MUST NOT be rolled back

  Scenario: Missing registration is treated as success
    Given the user has confirmed a chained delete for agent "a1b2c3d4"
    And agent "a1b2c3d4" has no registration in the Registrar
    When the Registrar deletion is invoked
    Then the chained step MUST be treated as successful
    And no warning MUST be displayed

  Scenario: Chained delete is recorded in the audit log
    Given a chained delete for agent "a1b2c3d4" completes successfully in standard mode
    When the user views the audit log
    Then the Verifier deletion MUST be recorded as one audit entry
    And the Registrar registration deletion MUST be recorded as a separate audit entry

  Scenario: Bulk chained delete with partial Registrar failure
    Given the user has selected 3 agents for bulk delete
    And the user has checked "Also delete Registrar registration"
    And the Registrar deletion fails for 1 of the 3 agents
    When the bulk delete completes
    Then a summary "2 succeeded, 1 failed" MUST be displayed with the failure reason
    And the 2 successful agents MUST be removed from both the Verifier and the Registrar

  Scenario: Chained delete in Direct Mode
    Given Direct Mode is active
    And the user has confirmed a chained delete for agent "a1b2c3d4"
    When the delete is executed
    Then the frontend MUST invoke "DELETE /v2.0/agents/a1b2c3d4" on the Verifier
    And the frontend MUST then invoke "DELETE /v2.0/agents/a1b2c3d4" on the Registrar
    And no audit entry MUST be claimed, since no dashboard audit trail exists in this mode
```

### FR-110: Attestation Analytics KPI Result Filtering via Clickable Cards

<!-- CHANGED: Added FR-110 so the Failed and Timed Out summary KPI cards on the Attestation Analytics view act as clickable in-page filters, mirroring the interactivity the Fleet Overview Dashboard already provides via FR-084 -->

<!-- CHANGED: Added cross-reference to FR-113 — the "Show All" button is the explicit reset control complementing this card toggle; clicking the active card still clears the filter -->

<!-- CHANGED: Amended FR-110 — the filter now scopes the single unified Failures list (FR-114); the former separate failure categorization list and "top failing agents" list no longer exist as separate filter targets -->

**Description:** The "Failed" and "Timed Out" summary KPI cards on the Attestation Analytics view (FR-024) MUST act as clickable filter controls that scope the analytics content of the page to the corresponding attestation result, without navigating away from the Attestation Analytics view. Clicking the "Failed" card MUST apply a failed-attestation filter; clicking the "Timed Out" card MUST apply a timed-out-attestation filter (TIMEOUT state 103, per the FR-024 distinction from FAIL state 101). While a filter is active, the hourly attestation volume bar chart, the failure reason breakdown, and the unified Failures list (FR-114) MUST display only data for attestations matching the active filter. The active filter MUST be visually indicated on the card (e.g., selected/highlighted card state), and clicking the active card again MUST clear the filter and restore the unfiltered view. Clearing the filter MUST also be possible via the "Show All" reset control per FR-113. The two filters MUST be mutually exclusive: activating one MUST deactivate the other. The two cards MUST display a visual affordance (e.g., cursor change, hover highlight) indicating they are interactive, consistent with the KPI card affordances on the Fleet Overview Dashboard (FR-084). The Successful, Average Latency, and Success Rate cards MUST NOT be interactive and MUST NOT display interactive affordances. The active filter SHOULD be reflected in the URL query string (e.g., `/attestations?result=failed`) so that deep links and page reloads preserve the filter.

**Trace:** Attestation Analytics - Overview Dashboard; FR-024 (Attestation Analytics Overview); FR-084 (Fleet Overview KPI Card Drill-Down Navigation); FR-114 (Unified Failures List)

```gherkin
Feature: Attestation Analytics KPI Result Filtering via Clickable Cards

  Scenario: Click Failed card applies failed result filter in place
    Given the user is viewing the Attestation Analytics view
    And the summary shows "33" failed and "5" timed-out attestations
    When the user clicks the "Failed" KPI card
    Then the System MUST remain on the Attestation Analytics view
    And the analytics content MUST display only failed attestation data
    And the hourly attestation volume bar chart MUST show only the failed (red) series
    And the unified Failures list (FR-114) MUST display only failed (FAIL state 101) entries

  Scenario: Click Timed Out card applies timed-out result filter in place
    Given the user is viewing the Attestation Analytics view
    When the user clicks the "Timed Out" KPI card
    Then the System MUST remain on the Attestation Analytics view
    And the analytics content MUST display only timed-out attestation data (TIMEOUT state 103)
    And the hourly attestation volume bar chart MUST show only the timed-out (orange) series
    And the unified Failures list (FR-114) MUST display only timed-out (TIMEOUT state 103) entries

  Scenario: Active filter is visually indicated on the card
    Given the user is viewing the Attestation Analytics view with no filter active
    When the user clicks the "Failed" KPI card
    Then the "Failed" card MUST display a selected/highlighted state
    And the "Timed Out" card MUST NOT display a selected/highlighted state

  Scenario: Clicking the active card again clears the filter
    Given the failed-attestation filter is active on the Attestation Analytics view
    When the user clicks the "Failed" KPI card again
    Then the filter MUST be cleared
    And all attestation result categories MUST be displayed again
    And no card MUST display a selected/highlighted state

  Scenario: Failed and Timed Out filters are mutually exclusive
    Given the failed-attestation filter is active on the Attestation Analytics view
    When the user clicks the "Timed Out" KPI card
    Then the timed-out-attestation filter MUST be active
    And the failed-attestation filter MUST be deactivated

  Scenario: Interactive cards show visual affordance
    Given the user is viewing the Attestation Analytics view
    When the user hovers over the "Failed" or "Timed Out" KPI card
    Then the card MUST display a pointer cursor
    And the card SHOULD display a hover highlight effect

  Scenario: Successful, latency, and success rate cards are not interactive
    Given the user is viewing the Attestation Analytics view
    When the user hovers over the "Successful", "Avg Latency", or "Success Rate" KPI card
    Then the card MUST NOT display a pointer cursor
    And clicking the card MUST NOT change the analytics content

  Scenario: Active filter is preserved in the URL
    Given the user is viewing the Attestation Analytics view with the timed-out filter active
    When the user reloads the page or opens the URL in a new tab
    Then the timed-out-attestation filter SHOULD be active on load
```

### FR-111: Paginated Failure Categorization List

<!-- CHANGED: Added FR-111 so the failure categorization list on the Attestations view is rendered paginated with an entries-per-page selector, mirroring the Agent List Pagination pattern (FR-013); loading the full unbounded failure list made Attestations page load time scale with the total failure count -->

<!-- CHANGED: Amended FR-111 — the paginated list is now the unified Failures list (FR-114), the view's only failure list; pagination behaviour is unchanged -->

<!-- CHANGED: Amended FR-111 — the "entries per page" selector now also offers a compact 5-entry option (page sizes 5, 10, 25, 50, and 100) and defaults to 5, so short failure lists can be scanned without scrolling through the 10-entry minimum; the backend pagination contract is unchanged apart from the aligned default page_size (FR-112) -->

**Description:** The unified Failures list (FR-114), formerly the failure categorization list, on the Attestation Analytics view (FR-025) MUST be displayed paginated. The System MUST fetch only the entries of the current page from the paginated failure list API (FR-112) and MUST NOT load the complete failure set to render a page. The list MUST provide an "entries per page" selector offering the page sizes 5, 10, 25, 50, and 100, defaulting to 5. The list MUST provide page navigation controls (First, Previous, Next, Last) and a footer displaying the current page range, total failure count, and total page count. Changing the page or the page size MUST fetch the corresponding page from the backend. Changing or clearing the active result filter (FR-110) MUST reset the list to page 1, and filtered requests MUST be scoped server-side so that pagination composes with the filter. Agent ID hyperlinks (FR-082) MUST remain navigable on every page. The selected page size SHOULD persist across visits to the view. The current page and page size SHOULD be reflected in the URL query string (e.g., `/attestations?result=failed&page=2&page_size=50`) so that deep links and page reloads preserve the pagination state.

**Trace:** Attestation Analytics - Failure Analysis; FR-025 (Failure Categorization); FR-013 (Agent List Pagination); FR-082 (Agent ID Hyperlinks in Failure Categorization List); FR-110 (Attestation Analytics KPI Result Filtering via Clickable Cards); FR-114 (Unified Failures List)

```gherkin
Feature: Paginated Failure Categorization List

  Scenario: First page is loaded on view entry
    Given 500 attestation failures are recorded
    When the user navigates to the Attestation Analytics view
    Then the failure categorization list MUST display failures 1-5
    And the footer MUST show "Showing 1-5 of 500 failures | Page 1 of 100"
    And only the entries of the requested page MUST be fetched from the backend

  Scenario: Navigate to the next page
    Given the failure categorization list displays page 1 with a page size of 25
    When the user clicks "Next Page"
    Then failures 26-50 MUST be displayed
    And the footer MUST show "Showing 26-50 of 500 failures | Page 2 of 20"

  Scenario: Navigate beyond the last page
    Given the failure categorization list displays the last page
    When the user views the "Next Page" control
    Then the "Next Page" control MUST be disabled

  Scenario: Change the entries per page
    Given the failure categorization list displays page 1 with a page size of 25
    When the user selects "50" in the "entries per page" selector
    Then the list MUST display failures 1-50
    And the footer MUST show "Showing 1-50 of 500 failures | Page 1 of 10"

  Scenario: Select the compact 5-entry page size
    Given the failure categorization list displays page 1 with a page size of 25
    And 500 attestation failures are recorded
    When the user selects "5" in the "entries per page" selector
    Then the list MUST display failures 1-5
    And the footer MUST show "Showing 1-5 of 500 failures | Page 1 of 100"

  Scenario: Entries per page selector defaults and options
    Given the user has never changed the entries per page selection
    When the user opens the Attestation Analytics view
    Then the "entries per page" selector MUST default to 5
    And the selector MUST offer the options 5, 10, 25, 50, and 100

  Scenario: Changing the result filter resets pagination
    Given the failed-attestation filter (FR-110) is inactive
    And the failure categorization list displays page 3
    When the user clicks the "Failed" KPI card
    Then the list MUST display the first page of failures matching the failed-attestation filter
    And the pagination metadata MUST reflect the filtered total

  Scenario: Empty failure list state
    Given no attestation failures are recorded
    When the user navigates to the Attestation Analytics view
    Then the failure categorization list MUST display an empty state
    And the pagination controls MUST be hidden or disabled

  Scenario: Pagination state is preserved in the URL
    Given the failure categorization list displays page 2 with a page size of 50 and the failed-attestation filter active
    When the user reloads the page or opens the URL in a new tab
    Then page 2 with a page size of 50 and the failed-attestation filter SHOULD be active on load
```

### FR-112: Paginated Failure List API

<!-- CHANGED: Added FR-112 so the backend failure list endpoint returns failures page by page with page number and page size parameters, bounding response payloads when the failure count is high -->

<!-- CHANGED: Amended FR-112 — this endpoint is now the sole data source for the unified Failures list (FR-114); the contract rules and the AttestationFailure item schema (agent_id, failure_type, detail, severity, timestamp) are unchanged and are not extended for FR-114 -->

<!-- CHANGED: Amended FR-112 — the default page_size is now 5, aligned with the FR-111 entries-per-page selector default; validation, the configurable cap (default maximum: 100), and the response contract are unchanged -->

**Description:** The backend failure list endpoint `GET /api/attestations/failures` MUST support server-side pagination via the query parameters `page` (1-based, default: 1) and `page_size` (default: 5), and MUST return the standard paginated response wrapper containing `items`, `page`, `page_size`, `total_items`, and `total_pages`. This endpoint MUST be the sole data source for the unified Failures list (FR-114) on the Attestation Analytics view. The endpoint MUST accept the attestation result filter (`result=failed|timed_out`, per FR-110) so that pagination composes with the KPI card filtering, and pagination MUST compose with every other failure filter the endpoint supports. The endpoint MUST always return a paginated response; no unbounded full-list response mode MUST be offered. The backend MUST validate the pagination parameters: `page` or `page_size` values below 1 MUST be rejected with a 400 Bad Request error. The `page_size` MUST be capped at a configurable maximum (default: 100); requested page sizes above the cap MUST be served with the cap. A `page` beyond the last page MUST return an empty `items` array with the correct `total_items` and `total_pages` values rather than an error.

**Trace:** Attestation Analytics - Failure Analysis; FR-025 (Failure Categorization); FR-111 (Paginated Failure Categorization List); FR-110 (Attestation Analytics KPI Result Filtering via Clickable Cards); FR-114 (Unified Failures List)

```gherkin
Feature: Paginated Failure List API

  Scenario: Return the requested page
    Given 500 attestation failures are recorded
    When the client requests GET /api/attestations/failures?page=2&page_size=25
    Then the response MUST contain failures 26-50 in the items array
    And the pagination metadata MUST show page 2, page_size 25, total_items 500, and total_pages 20

  Scenario: Default pagination parameters
    Given 500 attestation failures are recorded
    When the client requests GET /api/attestations/failures without pagination parameters
    Then the response MUST contain the first 5 failures
    And the pagination metadata MUST show page 1 and page_size 5

  Scenario: Reject invalid pagination parameters
    When the client requests GET /api/attestations/failures with page=0 or page_size=0
    Then the backend MUST respond with 400 Bad Request
    And the error MUST identify the invalid parameter

  Scenario: Cap an excessive page size
    Given the maximum page size is 100
    When the client requests GET /api/attestations/failures?page_size=5000
    Then the response MUST be served with a page size of 100
    And the pagination metadata MUST show page_size 100

  Scenario: Page beyond the last page
    Given 500 attestation failures are recorded with a page size of 25
    When the client requests GET /api/attestations/failures?page=21
    Then the response MUST contain an empty items array
    And the pagination metadata MUST still show total_items 500 and total_pages 20

  Scenario: Pagination composes with the result filter
    Given 500 attestation failures are recorded of which 33 are failed attestations
    When the client requests GET /api/attestations/failures?result=failed&page_size=25
    Then the items array MUST contain only failed attestations
    And the pagination metadata MUST show total_items 33 and total_pages 2

  Scenario: Response size is bounded regardless of failure volume
    Given 100,000 attestation failures are recorded
    When the client requests GET /api/attestations/failures
    Then the response MUST contain at most 5 items
```

### FR-113: "Show All" Attestations Reset Control

<!-- CHANGED: Added FR-113 so the Attestation Analytics view provides an explicit "Show All" button that clears the FR-110 result filter and restores all attestation categories in the graphs; previously the only way back to the unfiltered view was re-clicking the active Failed/Timed Out card, which is not discoverable -->

<!-- CHANGED: Amended FR-113 — "Show All" now resets the single unified Failures list (FR-114); the former failure categorization list and "top failing agents" list are no longer separate reset targets -->

**Description:** The Attestation Analytics view (FR-024) MUST provide a "Show All" button in the summary KPI / filter control area, adjacent to the "Failed" and "Timed Out" KPI cards (FR-110). The button MUST be displayed while a result filter is active and MUST be hidden or disabled while no result filter is active. Clicking "Show All" MUST clear the active result filter and restore the unfiltered view: the hourly attestation volume bar chart MUST again display all attestation categories (successful, failed, and timed-out), and the failure reason breakdown and the unified Failures list (FR-114) MUST display unfiltered data. Clearing the filter via "Show All" MUST deactivate the selected/highlighted state on both KPI cards, MUST reset the unified Failures list (FR-114) to page 1 while preserving the selected entries-per-page size (FR-111), and MUST remove the `result` query parameter from the URL (e.g., `/attestations`), resetting the list page in the URL accordingly. "Show All" complements — and MUST NOT replace — the FR-110 toggle behaviour: clicking the active "Failed" or "Timed Out" card MUST continue to clear the filter. This requirement introduces no new backend endpoint: clearing the filter returns the failure list to the unfiltered paginated request defined by FR-112.

**Trace:** Attestation Analytics - Overview Dashboard; FR-110 (Attestation Analytics KPI Result Filtering via Clickable Cards); FR-024 (Attestation Analytics Overview); FR-111 (Paginated Failure Categorization List); FR-112 (Paginated Failure List API); FR-114 (Unified Failures List)

```gherkin
Feature: "Show All" Attestations Reset Control

  Scenario: Show All clears the failed-attestation filter
    Given the failed-attestation filter (FR-110) is active on the Attestation Analytics view
    When the user clicks the "Show All" button
    Then all attestation result categories MUST be displayed again
    And the hourly attestation volume bar chart MUST show the successful, failed, and timed-out series
    And the unified Failures list (FR-114) MUST display unfiltered failure entries
    And no KPI card MUST display a selected/highlighted state

  Scenario: Show All clears the timed-out-attestation filter
    Given the timed-out-attestation filter (FR-110) is active on the Attestation Analytics view
    When the user clicks the "Show All" button
    Then the timed-out-attestation filter MUST be cleared
    And the analytics content MUST display data for all attestation results

  Scenario: Button is only presented while a filter is active
    Given no result filter is active on the Attestation Analytics view
    When the user views the summary KPI / filter control area
    Then the "Show All" button MUST be hidden or disabled

  Scenario: Show All is presented for a deep-linked filter
    Given the user opens /attestations?result=failed
    When the Attestation Analytics view loads
    Then the failed-attestation filter MUST be active
    And the "Show All" button MUST be displayed

  Scenario: Show All resets failure list pagination and the URL
    Given the failed-attestation filter is active
    And the unified Failures list (FR-114) displays page 3 with a page size of 50
    When the user clicks the "Show All" button
    Then the unified Failures list (FR-114) MUST display the first page of the unfiltered failure list
    And the page size of 50 MUST be preserved
    And the URL MUST NOT contain a result parameter

  Scenario: Show All complements the KPI card toggle
    Given the failed-attestation filter is active on the Attestation Analytics view
    When the user clicks the "Failed" KPI card again instead of "Show All"
    Then the filter MUST still be cleared per FR-110
    And the "Show All" button MUST become hidden or disabled
```

### FR-114: Unified Failures List on the Attestation Analytics View

<!-- CHANGED: Added FR-114 to consolidate the two parallel failure lists on the Attestation Analytics view — the FR-025 "Failure Categorization" list and the unbounded "Failed Attestation Records" list backed by the FR-087 observation loop — into a single paginated "Failures" list served solely by GET /api/attestations/failures (FR-112); the unbounded list made Attestations page load time scale linearly with the total failure count, and the two lists were near-duplicates (the only list-2-only field, latency_ms, was never rendered) -->

<!-- CHANGED: FR-114 supersedes the FR-024 "top failing agents" ranked list with a chronological per-event ordering (see Description) and deprecates GET /api/attestations as a data source for the Attestations view; no AttestationFailure schema fields are added and no new backend service is introduced -->

**Description:** The Attestation Analytics view (FR-024) MUST render exactly one failure list, titled "Failures" (the unified Failures list), which replaces both the former failure categorization list (FR-025) and the former "Failed Attestation Records" list of stored records from the background observation loop (FR-087). The unified list MUST be served solely by the paginated failure list API `GET /api/attestations/failures` per FR-112, returning the `PaginatedResponse<AttestationFailure>` wrapper, and the frontend MUST NOT fetch `GET /api/attestations` — nor any other unbounded failure or record list — anywhere on the Attestation Analytics view, so that the data loaded to render the view is bounded by the requested page size regardless of the total failure count. Each entry in the unified list MUST show the failure type (`failure_type`, categorized per FR-025), the reason/detail (`detail`), the severity (`severity`), and the timestamp (`timestamp`), and each entry MUST render its agent UUID as an FR-082 hyperlink to `/agents/{agent_id}`; the existing `AttestationFailure` item schema already carries every field the unified list renders (`agent_id`, `failure_type`, `detail`, `severity`, `timestamp`), so FR-114 adds no item fields — in particular `latency_ms`, present only on stored attestation records, is not rendered and MUST NOT be added to the item schema for this list. **Ordering:** the unified list MUST order individual failure events chronologically by `timestamp` descending (newest failure first), with a deterministic secondary ordering (`agent_id` ascending, then `failure_type` ascending) so page boundaries are deterministic (entries identical on all ordering keys are interchangeable across a page boundary); `total_items` and `total_pages` MUST count individual failure events matching the active filter, not distinct agents. This pair of semantics **supersedes** the former FR-024 "top failing agents" ranked list: there is no per-agent aggregation and no ordering by failure count descending, and no separate ranked list MUST be rendered, because a ranked agent aggregation is incompatible with the per-event fields, totals, and pagination of the unified list. The unified list MUST compose with the FR-110 result filter (the `result=failed|timed_out` parameter forwarded server-side per FR-112), with FR-111 pagination (`page` and `page_size` in the request and reflected in the URL query string, e.g. `/attestations?result=failed&page=2&page_size=50`), and with the FR-113 "Show All" reset (clearing the filter resets the list to page 1, preserves the selected page size, and removes `result` from the URL); changing or clearing the FR-110 filter MUST reset the unified list to page 1. The FR-084 Dashboard deep links `/attestations?result=failed` and `/attestations?result=timed_out` MUST be preserved: navigating to either deep link MUST restore the corresponding filter and display the first page of the unified list scoped to that result, unless explicit `page`/`page_size` parameters are also present in the URL. `GET /api/attestations` is deprecated as a data source for the Attestations view and MUST NOT be called by the Attestations view frontend; the endpoint remains available for other, non-Attestations-view consumers for backward compatibility, and no new UI consumer of it MUST be introduced on this view (its removal, if ever pursued, is out of scope for this requirement). The unified list is backed by the existing `AttestationRepository::list_failures` repository-trait method (SDD 3.3.11) via FR-112 — FR-114 introduces no new backend service or endpoint. In Direct Mode the Attestation Analytics view remains gated per FR-106 and the unified list MUST NOT be rendered or fetched, with no change to Direct Mode behaviour.

**Trace:** Attestation Analytics - Failure Analysis; FR-024 (Attestation Analytics Overview); FR-025 (Failure Categorization); FR-082 (Agent ID Hyperlinks in Failure Categorization List); FR-084 (Fleet Overview KPI Card Drill-Down Navigation); FR-087 (Background Attestation Observation Recording); FR-110 (Attestation Analytics KPI Result Filtering via Clickable Cards); FR-111 (Paginated Failure Categorization List); FR-112 (Paginated Failure List API); FR-113 ("Show All" Attestations Reset Control)

```gherkin
Feature: Unified Failures List

  Scenario: Default first-page load fetches only the first paginated page
    Given 500 attestation failures are recorded
    And the newest failure occurred at "2026-04-15T12:00:00Z"
    When the user navigates to the Attestation Analytics view
    Then exactly one unified Failures list MUST be displayed
    And the list MUST display failures 1-25 ordered newest first by timestamp descending
    And the footer MUST show "Showing 1-25 of 500 failures | Page 1 of 20"
    And only GET /api/attestations/failures?page=1&page_size=25 MUST be fetched for the list
    And GET /api/attestations MUST NOT be fetched anywhere on the view

  Scenario: Paginate to the next page
    Given the unified Failures list displays page 1 with a page size of 25
    When the user clicks "Next Page"
    Then failures 26-50 MUST be displayed in the same newest-first order
    And the footer MUST show "Showing 26-50 of 500 failures | Page 2 of 20"
    And the URL SHOULD reflect page=2 and page_size=25

  Scenario: FR-110 failed filter scopes the unified list and resets to page 1
    Given the unified Failures list displays page 3 with no result filter active
    When the user clicks the "Failed" KPI card
    Then the unified Failures list MUST display the first page of only failed (FAIL state 101) entries
    And the pagination metadata MUST reflect the failed-only total
    And the request MUST include result=failed and page=1

  Scenario: FR-110 timed-out filter scopes the unified list and resets to page 1
    Given the failed-attestation filter is active and the unified Failures list displays page 2
    When the user clicks the "Timed Out" KPI card
    Then the timed-out-attestation filter MUST be active and the failed-attestation filter MUST be deactivated
    And the unified Failures list MUST display the first page of only timed-out (TIMEOUT state 103) entries
    And the request MUST include result=timed_out and page=1

  Scenario: FR-113 Show All resets the unified list
    Given the failed-attestation filter is active
    And the unified Failures list displays page 3 with a page size of 50
    When the user clicks the "Show All" button
    Then the unified Failures list MUST display the first page of the unfiltered failure list
    And the page size of 50 MUST be preserved
    And the URL MUST NOT contain a result parameter

  Scenario: FR-084 deep link restores the filter and the unified list
    Given the user opens /attestations?result=timed_out
    When the Attestation Analytics view loads
    Then the timed-out-attestation filter MUST be active and the "Timed Out" card MUST display a selected state
    And the "Show All" button MUST be displayed
    And the unified Failures list MUST display the first page of only timed-out entries
    And GET /api/attestations MUST NOT be fetched

  Scenario: FR-082 agent hyperlinks are present on every page
    Given the unified Failures list displays page 2
    When the page renders
    Then every entry's agent UUID MUST be displayed as an FR-082 hyperlink to /agents/{agent_id}
    And clicking a hyperlink MUST navigate to that agent's detail page

  Scenario: Empty unified Failures list state
    Given no attestation failures are recorded
    When the user navigates to the Attestation Analytics view
    Then the unified Failures list MUST display an empty state with message "No failures for the selected period"
    And the pagination controls MUST be hidden or disabled
    And the pagination metadata MUST show zero total items
```

<!-- CHANGED: Added FR-115 for unified alert generation and deduplication — a single normative rule set covering polling observations (FR-087 including FR-099 fallback fields), ingested notifications (FR-098), FR-011 threshold breaches, and domain conditions (FR-046, FR-051, FR-054, FR-055, SR-025), with source-independent deduplication so the same failure signalled by both polling and a notification produces exactly one alert -->

### FR-115: Unified Alert Generation and Deduplication

**Description:** The System MUST generate every FR-047 alert exclusively through a single backend alert-generation evaluation that consumes four trigger sources: (a) FR-087 polling observations, including transitions of the Verifier-reported `severity_level` and `last_event_id` fields (FR-099); (b) ingested Keylime notifications mapped per FR-098; (c) FR-011 threshold evaluations; and (d) domain-specific conditions defined in FR-046 (service down), FR-051 (certificate expiry tiers), FR-054 and FR-055 (pull-/push-mode health), and SR-025 (TPM identity changes). The evaluation MUST apply the following normative rules, where “clears” is the condition that makes the alert eligible for auto-resolve per FR-049:

| Condition | Alert type | Severity | Dedup scope | Clears when |
|---|---|---|---|---|
| Agent attestation failure: entry into a failed state (pull-mode 7/9/10, push-mode FAIL 101), an FR-099 failure-field transition, or a `revocation` notification | `policy_violation` when the FR-025 category is Policy Violation, otherwise `attestation_failure` | Polling path per FR-025, mapped Critical/High (including the FR-025 "Unknown" default of High)→critical, Medium→warning, Low→info; notification path per FR-098; merged alerts take the higher severity | One active alert per agent and FR-025 failure category | The agent records a pass observation or successful attestation |
| Agent timeout/unresponsive: entry into push-mode TIMEOUT (103), a `comm_error` notification, or FR-055 silent-agent detection | `agent_unresponsive` | `warning` (critical when merged with a higher-severity trigger) | One active alert per agent | The agent records a pass observation or attestation submissions resume |
| Fleet success-rate floor, latency ceiling, or 24-hour revocation-count breach (FR-011) | `threshold_breach` | `warning` | One active alert per threshold rule (`fleet:threshold:{rule}`); `affected_agents` lists contributing agents and MAY be empty for latency/revocation rules | The evaluated value returns within bounds |
| Domain conditions (FR-046, FR-051, FR-054, FR-055, SR-025) | Per the defining FR | Per the defining FR | One active alert per monitored entity and condition (agent, service, or certificate) | Per the defining FR (recovery, renewal/pre-renewal, uninterrupted successful attestations, or manual resolution where the FR requires it) |

Deduplication MUST be source-independent: at most one non-terminal alert MAY exist per dedup key, and a trigger that matches an existing active alert MUST NOT create a duplicate — it MUST increment `occurrence_count`, update the last-seen timestamp, raise severity to the higher of the existing and incoming severities, and MUST NOT reset the alert's lifecycle state, assignee, or investigation notes. A trigger matching only a terminal (Resolved/Dismissed) alert MUST create a new alert. Notification and polling triggers for the same agent failure MUST merge into one alert even when the notification carries no categorizable `event_id` (the active same-agent attestation-failure alert absorbs the trigger). Alert generation MUST NOT be gated by the FR-009 notification severity threshold, by frontend connectivity, or by notification-channel availability; the polling triggers in (a) are the mandatory backstop for notifications missed while a channel was down. Every creation, merge, severity upgrade, and auto-resolve MUST be recorded in the audit log (FR-042) with the trigger source (`polling`, `keylime-notification`, `threshold`, or the defining FR identifier for domain conditions) and the dedup key.

**Trace:** Revocation - Alert Workflow; FR-011; FR-025; FR-047; FR-049; FR-087; FR-098; FR-099

```gherkin
Feature: Unified Alert Generation and Deduplication

  Scenario: Polling-only failure creates an alert
    Given no notification has been ingested for agent "agent-042"
    When an FR-087 observation records agent "agent-042" entering FAILED with an FR-025 category of Quote Invalid
    Then a CRITICAL attestation-failure alert MUST be created in the "New" state
    And the alert source MUST be "polling"
    And the occurrence count MUST be 1

  Scenario: Missed notification recovered via FR-099 fallback fields
    Given agent "agent-017" attested successfully at the previous observation
    And the Verifier now reports a non-null severity_level and a new last_event_id for "agent-017"
    And no revocation notification was received for this failure
    When the FR-087 observation cycle evaluates alert generation
    Then an alert for "agent-017" MUST be created per this requirement with source "polling"

  Scenario: Notification merges into the polling alert instead of duplicating it
    Given an active WARNING attestation-failure alert exists for agent "agent-042" from polling
    When a revocation notification for "agent-042" with severity_label "critical" is ingested
    Then the notification MUST merge into the existing alert
    And exactly one active alert MUST exist for that agent and condition
    And the merged alert severity MUST be CRITICAL
    And the occurrence count MUST increment and the merge MUST appear in the audit log

  Scenario: Repeated triggers increment occurrence without resetting operator state
    Given an operator has acknowledged an attestation-failure alert for agent "agent-042"
    When further failed observations for "agent-042" are recorded
    Then no new alert MUST be created
    And the occurrence count MUST increment, the last-seen timestamp MUST advance
    And the alert state MUST remain "Acknowledged" with its assignee and notes unchanged

  Scenario: Refailure after resolution creates a new alert
    Given an attestation-failure alert for agent "agent-042" was auto-resolved after a successful attestation
    When agent "agent-042" fails attestation again
    Then a new alert MUST be created distinct from the resolved alert
    And the resolved alert MUST remain unchanged

  Scenario: Timeout alert auto-resolves on recovery
    Given an agent-unresponsive WARNING alert is active for push-mode agent "agent-017" in TIMEOUT (103)
    When agent "agent-017" records a successful attestation submission and pass observation
    Then the alert MUST auto-resolve per FR-049 with the auto-resolved flag set
```

### FR-116: Admin-Configurable Backend Environment Settings Surface

**Description:** The System MUST expose the backend's hierarchical configuration (FR-075) in the Settings view under a "Backend Environment" section, accessible only to the Admin role (SR-003); non-Admin users MUST see an access-required notice instead of the section content. The backend MUST provide `GET /api/settings/environment` returning an inventory of every backend setting governed by FR-075 (i.e., every TOML key / environment variable pair), each entry including: the TOML key, the environment variable name (`KEYLIME_WEBTOOL_...`), a human-readable description, the effective value (for secret-class settings, only a `set`/`unset` indicator — the value MUST NOT be returned or logged), the resolved configuration source (`environment` when an environment variable masks any file/default value; otherwise `file:/path` identifying which file layer provided the winning file value; otherwise `default`), the raw file value (for transparency when masked), and the mutability class:

| Mutability class | Semantics |
|---|---|
| `hot_apply` | Applied immediately without a backend restart; reflected in subsequent API responses (if not masked by environment) |
| `restart_required` | Persisted to the canonical TOML file (FR-075) and applied at the next backend restart; the UI MUST display a restart-required indicator |
| `read_only` | Displayed for visibility only; not editable via the settings API — includes bootstrap (`KEYLIME_WEBTOOL_CONFIG`), secret-class (`JWT_SECRET`, `OIDC_CLIENT_SECRET`, `SIEM_SPLUNK_TOKEN`), and any setting whose effective value is currently masked by an environment variable (environment wins per FR-075) |

When a setting is masked by an environment variable, the UI MUST render it as read-only with an "overridden by environment variable `KEYLIME_WEBTOOL_...`" badge and MUST show both the masked file value (if any) and the effective environment value (or `set`/`unset` for secrets) so the operator understands why a saved file change has no immediate effect. The backend MUST provide `PUT /api/settings/environment` (Admin only) accepting updates for settings classified `hot_apply` or `restart_required` **when not masked**; a request that attempts to mutate a `read_only` key (including any currently environment-masked key) MUST be rejected with `403` or `400` and MUST identify the masked keys. The initial editable set MUST be: `ATTESTATION_FAILURES_MAX_PAGE_SIZE` / `KEYLIME_WEBTOOL_KEYLIME_ATTESTATION_FAILURES_MAX_PAGE_SIZE` (`hot_apply`), `OBSERVATION_INTERVAL_SECS` / `KEYLIME_WEBTOOL_KEYLIME_OBSERVATION_INTERVAL_SECS` (`restart_required`), and `METRICS_INTERVAL_SECS` / `KEYLIME_WEBTOOL_METRICS_INTERVAL_SECS` (`restart_required`). Additional settings MAY join the editable set in future revisions without a new requirement, provided each is classified per the table above and its semantics match its class. Secret-class settings and the bootstrap `KEYLIME_WEBTOOL_CONFIG` MUST always be `read_only` and MUST NOT be writable through this API. Updates MUST be validated as a whole: any invalid value MUST reject the request with `400` and MUST NOT partially apply. Bounds: interval settings MUST be positive integers no greater than `3600`; the failure-list page-size cap MUST be a positive integer no greater than `1000`. Every successful update MUST persist to the canonical TOML file via the FR-075 atomic-write mechanism, record a `config_change` audit entry (FR-042) attributing the change to the acting Admin (logging the changed keys but redacting secret values), and return the updated inventory reflecting the new file values and effective values (which may still be masked by environment). Every view that consumes Keylime connection URLs or any other FR-075-governed setting (including the Performance view and Integrations health probes) MUST read the effective value from the live resolved configuration (SDD 3.3.1 `KeylimeClient` / `AppConfig` / `EnvironmentSettings`), never from `std::env` at request time, so that the in-memory effective value (including hot_applied changes) is always served.

**Trace:** Settings - Configuration Persistence; FR-075; SR-003; FR-042; FR-112

```gherkin
Feature: Admin-Configurable Backend Environment Settings

  Scenario: Admin views the environment inventory
    Given the user has the Admin role
    When the user opens the Backend Environment section in Settings
    Then the System MUST list every environment-variable-backed setting
    And each entry MUST show its effective value, configuration source, and mutability class
    And entries classified restart_required MUST display a restart-required indicator

  Scenario: Admin updates a hot-apply setting
    Given the user has the Admin role
    And the failure-list page-size cap is 100
    When the user sets ATTESTATION_FAILURES_MAX_PAGE_SIZE to 50 and saves
    Then the backend MUST apply the new cap immediately without a restart
    And a subsequent GET /api/attestations/failures?page_size=50 request MUST be served with the new cap
    And a config_change audit entry MUST be recorded per FR-042

  Scenario: Admin updates a restart-required setting
    Given the user has the Admin role
    When the user sets OBSERVATION_INTERVAL_SECS to 60 and saves
    Then the backend MUST persist the value to the TOML settings file
    And the running backend MUST keep its current observation interval until restart
    And after a backend restart the observation task MUST run at the 60-second interval
    And a config_change audit entry MUST be recorded per FR-042

  Scenario: Non-Admin is denied
    Given the user has the Operator or Viewer role
    When the user opens the Backend Environment section or calls the environment settings API
    Then the backend MUST deny the request with an insufficient permissions error
    And the Settings view MUST show an access-required notice instead of the inventory

  Scenario: Secret values are never returned
    Given JWT_SECRET is set in the backend environment
    When the Admin requests the environment inventory
    Then the JWT_SECRET entry MUST report only whether it is set
    And its value MUST NOT appear in the response or in any audit entry

  Scenario: Invalid value rejected atomically
    Given the user has the Admin role
    When the user submits OBSERVATION_INTERVAL_SECS 0 together with METRICS_INTERVAL_SECS 45
    Then the System MUST reject the request with 400
    And neither value MUST be applied or persisted

  Scenario: Environment-masked setting is shown as read-only
    Given the environment variable KEYLIME_WEBTOOL_KEYLIME_OBSERVATION_INTERVAL_SECS is set to "30"
    And /etc/keylime-webtool/config.toml sets keylime.observation_interval_secs to 60
    When the Admin opens the Backend Environment section
    Then the observation_interval_secs entry MUST show source "environment"
    And the entry MUST be rendered as read-only with an "overridden by environment variable KEYLIME_WEBTOOL_KEYLIME_OBSERVATION_INTERVAL_SECS" indicator
    And the masked file value "60" MUST be visible alongside the effective value "30"

  Scenario: Mutation of environment-masked setting is rejected
    Given the environment variable KEYLIME_WEBTOOL_KEYLIME_OBSERVATION_INTERVAL_SECS is set to "30"
    When the Admin attempts to set observation_interval_secs to 60 via PUT /api/settings/environment
    Then the System MUST reject the request with 400 or 403
    And the error MUST identify that the key is masked by an environment variable
    And the canonical TOML file MUST NOT be modified

  Scenario: Persisted file value takes effect after environment variable is cleared and backend restarts
    Given the Admin previously set observation_interval_secs to 60 via the settings API while KEYLIME_WEBTOOL_KEYLIME_OBSERVATION_INTERVAL_SECS was masking it
    And the environment variable is now unset and the backend is restarted
    When the backend starts
    Then the effective observation_interval_secs MUST be 60 from /etc/keylime-webtool/config.toml
    And the inventory MUST report source "file:/etc/keylime-webtool/config.toml"
```

<!-- CHANGED: Homogenized FR-116 to new hierarchy — source now file:/path vs environment vs default per FR-075 precedence; env-masked entries forced read_only with badge and rejection on mutating masked keys; clarified PUT persistence to canonical file and audit redaction -->

### FR-117: Paginated Alert Center List

<!-- CHANGED: Added FR-117 so the alert list on the Alert Center view is rendered paginated with an entries-per-page selector, mirroring the Attestation Analytics pagination pattern (FR-111); loading the full unbounded alert list made Alert Center page load time scale with the total alert count -->

**Description:** The alert list on the Alert Center view (FR-047) MUST be displayed paginated. The System MUST fetch only the entries of the current page from the paginated alert list API (FR-118) and MUST NOT load the complete alert set to render a page. The list MUST provide an "entries per page" selector offering the page sizes 5, 10, 25, 50, and 100, defaulting to 5. The list MUST provide page navigation controls (First, Previous, Next, Last) and a footer displaying the current page range, total alert count, and total page count. Changing the page or the page size MUST fetch the corresponding page from the backend. Changing or clearing an alert filter (severity, type, or state, per FR-047 and FR-085) MUST reset the list to page 1 while preserving the selected entries-per-page size, and filtered requests MUST be scoped server-side so that pagination composes with the filter. Alert lifecycle actions (FR-047: acknowledge, investigate, resolve, dismiss; FR-048: escalate) MUST remain available on every page. The selected page size SHOULD persist across visits to the view. The current page and page size SHOULD be reflected in the URL query string alongside the filter parameters (e.g., `/alerts?severity=critical&page=2&page_size=50`) so that deep links and page reloads preserve the pagination state.

**Trace:** Revocation - Alert Workflow; FR-047 (Alert Lifecycle Workflow); FR-048 (Alert Auto-Escalation); FR-085 (Alert Center Distribution Pie Charts); FR-013 (Agent List Pagination); FR-111 (Paginated Failure Categorization List); FR-118 (Paginated Alert List API)

```gherkin
Feature: Paginated Alert Center List

  Scenario: First page is loaded on view entry
    Given 200 alerts are recorded
    When the user navigates to the Alert Center view
    Then the alert list MUST display alerts 1-5
    And the footer MUST show "Showing 1-5 of 200 alerts | Page 1 of 40"
    And only the entries of the requested page MUST be fetched from the backend

  Scenario: Navigate to the next page
    Given the alert list displays page 1 with a page size of 25
    When the user clicks "Next Page"
    Then alerts 26-50 MUST be displayed
    And the footer MUST show "Showing 26-50 of 200 alerts | Page 2 of 8"

  Scenario: Navigate beyond the last page
    Given the alert list displays the last page
    When the user views the "Next Page" control
    Then the "Next Page" control MUST be disabled

  Scenario: Change the entries per page
    Given the alert list displays page 1 with a page size of 25
    When the user selects "50" in the "entries per page" selector
    Then the list MUST display alerts 1-50
    And the footer MUST show "Showing 1-50 of 200 alerts | Page 1 of 4"

  Scenario: Select the compact 5-entry page size
    Given the alert list displays page 1 with a page size of 25
    And 200 alerts are recorded
    When the user selects "5" in the "entries per page" selector
    Then the list MUST display alerts 1-5
    And the footer MUST show "Showing 1-5 of 200 alerts | Page 1 of 40"

  Scenario: Entries per page selector defaults and options
    Given the user has never changed the entries per page selection
    When the user opens the Alert Center view
    Then the "entries per page" selector MUST default to 5
    And the selector MUST offer the options 5, 10, 25, 50, and 100

  Scenario: Changing a filter resets pagination
    Given the severity filter is inactive
    And the alert list displays page 3
    When the user applies the severity filter "critical" (e.g., by clicking the critical segment of the FR-085 By Severity chart)
    Then the list MUST display the first page of alerts matching the critical severity
    And the pagination metadata MUST reflect the filtered total

  Scenario: Lifecycle actions are available on every page
    Given the alert list displays page 2
    And a critical alert in "New" state is listed on that page
    When the operator clicks "Acknowledge" on the alert
    Then the alert state MUST change to "Acknowledged" per FR-047
    And the list MUST keep displaying the same page of alerts

  Scenario: Empty alert list state
    Given no alerts are recorded
    When the user navigates to the Alert Center view
    Then the alert list MUST display an empty state
    And the pagination controls MUST be hidden or disabled

  Scenario: Pagination state is preserved in the URL
    Given the alert list displays page 2 with a page size of 50 and the severity filter "critical" active
    When the user reloads the page or opens the URL in a new tab
    Then page 2 with a page size of 50 and the critical severity filter SHOULD be active on load
```

### FR-118: Paginated Alert List API

<!-- CHANGED: Added FR-118 so the backend alert list endpoint returns alerts page by page with page number and page size parameters, bounding response payloads when the alert count is high -->

**Description:** The backend alert list endpoint `GET /api/alerts` MUST support server-side pagination via the query parameters `page` (1-based, default: 1) and `page_size` (default: 5), and MUST return the standard paginated response wrapper containing `items`, `page`, `page_size`, `total_items`, and `total_pages`. This endpoint MUST be the sole data source for the alert list on the Alert Center view. The endpoint MUST accept the alert filters (severity, type, and state, per FR-047 and FR-085) so that pagination composes with them. The endpoint MUST always return a paginated response; no unbounded full-list response mode MUST be offered. The backend MUST validate the pagination parameters: `page` or `page_size` values below 1 MUST be rejected with a 400 Bad Request error. The `page_size` MUST be capped at a configurable maximum (default: 100); requested page sizes above the cap MUST be served with the cap. A `page` beyond the last page MUST return an empty `items` array with the correct `total_items` and `total_pages` values rather than an error.

**Trace:** Revocation - Alert Workflow; FR-047 (Alert Lifecycle Workflow); FR-085 (Alert Center Distribution Pie Charts); FR-112 (Paginated Failure List API); FR-117 (Paginated Alert Center List)

```gherkin
Feature: Paginated Alert List API

  Scenario: Return the requested page
    Given 200 alerts are recorded
    When the client requests GET /api/alerts?page=2&page_size=25
    Then the response MUST contain alerts 26-50 in the items array
    And the pagination metadata MUST show page 2, page_size 25, total_items 200, and total_pages 8

  Scenario: Default pagination parameters
    Given 200 alerts are recorded
    When the client requests GET /api/alerts without pagination parameters
    Then the response MUST contain the first 5 alerts
    And the pagination metadata MUST show page 1 and page_size 5

  Scenario: Reject invalid pagination parameters
    When the client requests GET /api/alerts with page=0 or page_size=0
    Then the backend MUST respond with 400 Bad Request
    And the error MUST identify the invalid parameter

  Scenario: Cap an excessive page size
    Given the maximum page size is 100
    When the client requests GET /api/alerts?page_size=5000
    Then the response MUST be served with a page size of 100
    And the pagination metadata MUST show page_size 100

  Scenario: Page beyond the last page
    Given 200 alerts are recorded with a page size of 25
    When the client requests GET /api/alerts?page=9
    Then the response MUST contain an empty items array
    And the pagination metadata MUST still show total_items 200 and total_pages 8

  Scenario: Pagination composes with the alert filters
    Given 200 alerts are recorded of which 33 are critical
    When the client requests GET /api/alerts?severity=critical&page_size=25
    Then the items array MUST contain only critical alerts
    And the pagination metadata MUST show total_items 33 and total_pages 2

  Scenario: Response size is bounded regardless of alert volume
    Given 100,000 alerts are recorded
    When the client requests GET /api/alerts
    Then the response MUST contain at most 5 items
```

### FR-119: Agent Fleet Source Reconciliation (Verifier ∪ Registrar) with Unmanaged-Registration Surfacing

<!-- CHANGED: Added FR-119 so the agent fleet list/search unions the Verifier and Registrar agent lists keyed by UUID, tags each row's source, and surfaces Registrar-only agents as unmanaged registrations behind an opt-in filter chip instead of silently dropping them -->

**Description:** The agent fleet list (FR-012) and the global agent search (FR-004) MUST present the union of the agent UUIDs reported by the Keylime Verifier and the Keylime Registrar, keyed by UUID: a UUID present in both upstream lists MUST appear exactly once, and every agent summary MUST carry a `source` tag with the value `verifier` (Verifier only), `registrar` (Registrar only), or `both`. The Registrar agent list MUST be consumed read-only through its existing list API as pass-through data; this requirement MUST NOT introduce any write to the Registrar or any modification to Keylime components (NFR-003). Agents known to the Verifier MUST keep the FR-012 presentation and the FR-014 filtering behaviour unchanged.

A UUID that is registered at the Registrar but unknown to the Verifier MUST be surfaced as an *unmanaged registration* rather than omitted: the row MUST render with a distinct unmanaged state (not one of the Keylime operational states of FR-069) and a warning indicator explaining that the agent is registered but not monitored by the Verifier. Because the Verifier has never attested such an agent, the row MUST NOT display imagined attestation data: last attestation, assigned IMA/MB policy, operational state, and failure count MUST be rendered as an explicit not-available placeholder (never a fabricated value, a zero, or a Keylime state). Only fields actually provided by the Registrar (e.g., the agent UUID and, when available, registration metadata) MAY be displayed.

Unmanaged registrations MUST be hidden from the default fleet view: they MUST be excluded from the list, from the global search results, and from the pagination totals (FR-013) unless the user enables a dedicated opt-in filter chip for unmanaged registrations. The chip MUST be off by default, unmanaged rows MUST NOT appear in the view while it is off, and the chip's scope MUST be applied before pagination so that the total agent count and total page count always reflect the active filter (FR-014 composes with it). The backend list and search endpoints MUST expose the corresponding `source` filter so that this scope is applied server-side.

If the Registrar list API is unavailable, unreachable, or returns an error, the System MUST still serve the Verifier agent list (NFR-016): the fleet view MUST remain usable, a staleness/error indicator MUST state that Registrar data could not be loaded and that unmanaged registrations may be missing, source tags MUST be limited to what the reachable sources can prove (no row may be tagged `both` on the strength of a failed Registrar call), and the unmanaged filter chip MUST be disabled with an explanation. A Registrar failure MUST NOT turn the fleet view into an error page.

**Trace:** Agent Fleet - List View; FR-012 (Agent Fleet List View); FR-013 (Agent List Pagination); FR-014 (Advanced Multi-Criteria Agent Filtering); FR-004 (Global Agent Search); FR-069 (Agent State Machine); FR-095 (Registrar Reachability); FR-101 (Externally Deleted Agent Detection); NFR-003 (Non-Invasive Architecture); NFR-016 (Graceful Degradation)

```gherkin
Feature: Agent Fleet Source Reconciliation

  Scenario: Agent present in both sources is listed once
    Given agent "d432fbb3-d2f1-4a97-9ef7-75bd81c00002" is registered at the Registrar
    And the Verifier also reports agent "d432fbb3-d2f1-4a97-9ef7-75bd81c00002"
    When the user opens the Agent Fleet view
    Then the agent MUST appear exactly once in the list
    And its source tag MUST be "both"
    And its attestation data MUST be rendered per FR-012

  Scenario: Registrar-only agent is hidden by default
    Given agent "agent-reg-only-01" is registered at the Registrar
    And the Verifier does not know agent "agent-reg-only-01"
    And the unmanaged filter chip is disabled (default)
    When the user opens the Agent Fleet view
    Then "agent-reg-only-01" MUST NOT be listed
    And the total agent count MUST NOT include "agent-reg-only-01"

  Scenario: Registrar-only agent is surfaced as unmanaged when the chip is enabled
    Given agent "agent-reg-only-01" is registered at the Registrar
    And the Verifier does not know agent "agent-reg-only-01"
    When the user enables the unmanaged filter chip
    Then "agent-reg-only-01" MUST be listed with the unmanaged state
    And a warning indicator MUST explain that it is registered but not monitored by the Verifier
    And its last attestation, assigned policy, operational state, and failure count MUST be shown as not available
    And no fabricated attestation value MUST be displayed

  Scenario: Verifier-only agent keeps its normal presentation
    Given agent "agent-ver-only-01" is known to the Verifier
    And the Registrar does not list agent "agent-ver-only-01"
    When the user opens the Agent Fleet view
    Then "agent-ver-only-01" MUST be listed with source tag "verifier"
    And it MUST NOT be presented as an unmanaged registration

  Scenario: Pagination totals reflect the unmanaged filter
    Given the Verifier reports 40 agents
    And the Registrar reports 5 additional agents unknown to the Verifier
    And the page size is 25
    When the unmanaged filter chip is disabled
    Then the footer MUST show a total of 40 agents over 2 pages
    When the user enables the unmanaged filter chip
    Then the footer MUST show a total of 45 agents over 2 pages

  Scenario: Registrar API unavailable degrades to the Verifier list
    Given the Registrar list API is unreachable
    And the Verifier reports 40 agents
    When the user opens the Agent Fleet view
    Then the 40 Verifier agents MUST be listed
    And a staleness/error indicator MUST state that Registrar data is unavailable
    And the unmanaged filter chip MUST be disabled with an explanation
    And the view MUST NOT be replaced by an error page
```

### FR-120: Registrar/Verifier Registration Drift Detection

<!-- CHANGED: Added FR-120 for the opposite drift to FR-101: a UUID registered at the Registrar but unknown to the Verifier (or vice versa) is reported as an info-level notification plus audit entry from the NFR-020 reconciliation sweep, never as a critical alert -->

**Description:** The System SHOULD detect registration drift between the Keylime Verifier and Keylime Registrar agent lists during the periodic reconciliation sweep (NFR-020), mirroring the informational handling of externally deleted agents (FR-101). Registration drift exists for a UUID when it appears in exactly one of the two upstream lists: `registrar_only` (registered but not monitored by the Verifier, e.g., an enrollment that never completed or a Verifier-side deletion) or `verifier_only` (monitored but no longer registered, e.g., a Registrar-side registration removal). For each drifting UUID the System SHOULD record an info-level notification identifying the UUID and the drift direction in the notification history (FR-096) and an audit entry in the audit log (FR-042), reusing the FR-119 union comparison. The System MUST NOT raise a critical alert for registration drift, because it may be routine operational activity such as in-progress enrollment or decommissioning. A drift notification MUST be recorded once per UUID per drift episode: repeated sweeps while the same UUID remains in the same one-source state MUST NOT create duplicate notifications, and a new notification MAY be recorded only after the UUID has returned to a consistent state (both sources) and drifted again. When a previously reported UUID returns to both sources, the System SHOULD record the resolution in the audit log.

**Trace:** Revocation - Alert Workflow; FR-101 (Externally Deleted Agent Detection); FR-119 (Agent Fleet Source Reconciliation); FR-042 (Audit Event Log); FR-096 (Notification History); FR-047 (Alert Lifecycle Workflow); NFR-020 (Periodic Reconciliation)

```gherkin
Feature: Registration Drift Detection

  Scenario: Registrar-only registration is reported
    Given agent "drift-reg-01" is listed by the Registrar
    And agent "drift-reg-01" is not listed by the Verifier
    When the reconciliation sweep runs
    Then an info-level notification MUST be recorded stating that the agent is registered but not monitored
    And the audit log MUST record the drift with the agent identifier and direction "registrar_only"
    And no critical alert MUST be raised

  Scenario: Verifier-only registration is reported
    Given agent "drift-ver-01" is listed by the Verifier
    And agent "drift-ver-01" is not listed by the Registrar
    When the reconciliation sweep runs
    Then an info-level notification MUST be recorded stating that the agent is monitored but not registered
    And the audit log MUST record the drift with the agent identifier and direction "verifier_only"

  Scenario: No duplicate notification across sweeps
    Given agent "drift-reg-01" was reported as registrar_only in a previous sweep
    And it is still absent from the Verifier agent list
    When the next reconciliation sweep runs
    Then no additional drift notification MUST be recorded for "drift-reg-01"

  Scenario: Drift resolves
    Given agent "drift-reg-01" was reported as registrar_only
    And the Verifier now lists agent "drift-reg-01"
    When the reconciliation sweep runs
    Then the drift episode MUST be considered resolved
    And the resolution SHOULD be recorded in the audit log
```

### FR-121: Paginated Correlated Incident List

<!-- CHANGED: Added FR-121 so the correlated incident list on the Attestations view is rendered paginated with an entries-per-page selector, mirroring the Attestation Analytics failure-list pagination pattern (FR-111) and the Alert Center alert-list pattern (FR-117); loading the full unbounded incident list made Attestations page load time scale with the total incident count -->

**Description:** The correlated incident list (FR-026) on the Attestation Analytics view (FR-024) MUST be displayed paginated, mirroring the paginated failure-list pattern (FR-111) and the paginated alert-list pattern (FR-117). The System MUST fetch only the entries of the current page from the paginated incident list API (FR-122) and MUST NOT load the complete incident set to render a page. The list MUST provide an "entries per page" selector offering the page sizes 5, 10, 25, 50, and 100, defaulting to 5. The list MUST provide page navigation controls (First, Previous, Next, Last) and a footer displaying the current page range, total incident count, and total page count. Changing the page or the page size MUST fetch the corresponding page from the backend. Changing or clearing any incident filter (e.g., correlation type per FR-026) MUST reset the list to page 1 while preserving the selected entries-per-page size, and filtered requests MUST be scoped server-side so that pagination composes with the filter. The incident detail link (FR-027, FR-028) MUST remain navigable on every page. The selected page size SHOULD persist across visits to the view. The current page and page size SHOULD be reflected in the URL query string alongside any filter parameters (e.g., `/attestations?incident_page=2&incident_page_size=50` or the incident-section equivalent) so that deep links and page reloads preserve the pagination state.

**Trace:** Attestation Analytics - Automatic Correlation; FR-026 (Automatic Failure Correlation); FR-027 (Root Cause Suggestion and Recommended Actions); FR-013 (Agent List Pagination); FR-111 (Paginated Failure Categorization List); FR-117 (Paginated Alert Center List); FR-122 (Paginated Incident List API)

```gherkin
Feature: Paginated Correlated Incident List

  Scenario: First page is loaded on view entry
    Given 200 correlated incidents are recorded
    When the user navigates to the Attestation Analytics view
    Then the correlated incident list MUST display incidents 1-5
    And the footer MUST show "Showing 1-5 of 200 incidents | Page 1 of 40"
    And only the entries of the requested page MUST be fetched from the backend

  Scenario: Navigate to the next page
    Given the correlated incident list displays page 1 with a page size of 25
    When the user clicks "Next Page"
    Then incidents 26-50 MUST be displayed
    And the footer MUST show "Showing 26-50 of 200 incidents | Page 2 of 8"

  Scenario: Navigate beyond the last page
    Given the correlated incident list displays the last page
    When the user views the "Next Page" control
    Then the "Next Page" control MUST be disabled

  Scenario: Change the entries per page
    Given the correlated incident list displays page 1 with a page size of 25
    When the user selects "50" in the "entries per page" selector
    Then the list MUST display incidents 1-50
    And the footer MUST show "Showing 1-50 of 200 incidents | Page 1 of 4"

  Scenario: Select the compact 5-entry page size
    Given the correlated incident list displays page 1 with a page size of 25
    And 200 correlated incidents are recorded
    When the user selects "5" in the "entries per page" selector
    Then the list MUST display incidents 1-5
    And the footer MUST show "Showing 1-5 of 200 incidents | Page 1 of 40"

  Scenario: Entries per page selector defaults and options
    Given the user has never changed the entries per page selection
    When the user opens the Attestation Analytics view
    Then the "entries per page" selector MUST default to 5
    And the selector MUST offer the options 5, 10, 25, 50, and 100

  Scenario: Changing a filter resets pagination
    Given a correlation filter is inactive
    And the correlated incident list displays page 3
    When the user applies a correlation filter (e.g., "Temporal")
    Then the list MUST display the first page of incidents matching that correlation type
    And the pagination metadata MUST reflect the filtered total

  Scenario: Incident detail links are available on every page
    Given the correlated incident list displays page 2
    And a correlated incident grouping 15 failures is listed on that page
    When the user clicks the incident detail link
    Then the System MUST navigate to the incident detail view (FR-027) for that incident

  Scenario: Empty incident list state
    Given no correlated incidents are recorded
    When the user navigates to the Attestation Analytics view
    Then the correlated incident list MUST display an empty state
    And the pagination controls MUST be hidden or disabled

  Scenario: Pagination state is preserved in the URL
    Given the correlated incident list displays page 2 with a page size of 50 and a correlation filter active
    When the user reloads the page or opens the URL in a new tab
    Then page 2 with a page size of 50 and the correlation filter SHOULD be active on load
```

### FR-122: Paginated Correlated Incident List API

<!-- CHANGED: Added FR-122 so the backend incident list endpoint returns incidents page by page with page number and page size parameters, bounding response payloads when the incident count is high -->

**Description:** The backend correlated incident list endpoint `GET /api/attestations/incidents` MUST support server-side pagination via the query parameters `page` (1-based, default: 1) and `page_size` (default: 5), and MUST return the standard paginated response wrapper containing `items`, `page`, `page_size`, `total_items`, and `total_pages`. This endpoint MUST be the sole data source for the correlated incident list on the Attestation Analytics view. The endpoint MUST accept the incident filters (correlation type per FR-026 and any future incident dimensions) so that pagination composes with them. The endpoint MUST always return a paginated response; no unbounded full-list response mode MUST be offered. The backend MUST validate the pagination parameters: `page` or `page_size` values below 1 MUST be rejected with a 400 Bad Request error. The `page_size` MUST be capped at a configurable maximum (default: 100); requested page sizes above the cap MUST be served with the cap. A `page` beyond the last page MUST return an empty `items` array with the correct `total_items` and `total_pages` values rather than an error.

**Trace:** Attestation Analytics - Automatic Correlation; FR-026 (Automatic Failure Correlation); FR-027 (Root Cause Suggestion and Recommended Actions); FR-112 (Paginated Failure List API); FR-118 (Paginated Alert List API); FR-121 (Paginated Correlated Incident List)

```gherkin
Feature: Paginated Correlated Incident List API

  Scenario: Return the requested page
    Given 200 correlated incidents are recorded
    When the client requests GET /api/attestations/incidents?page=2&page_size=25
    Then the response MUST contain incidents 26-50 in the items array
    And the pagination metadata MUST show page 2, page_size 25, total_items 200, and total_pages 8

  Scenario: Default pagination parameters
    Given 200 correlated incidents are recorded
    When the client requests GET /api/attestations/incidents without pagination parameters
    Then the response MUST contain the first 5 incidents
    And the pagination metadata MUST show page 1 and page_size 5

  Scenario: Reject invalid pagination parameters
    When the client requests GET /api/attestations/incidents with page=0 or page_size=0
    Then the backend MUST respond with 400 Bad Request
    And the error MUST identify the invalid parameter

  Scenario: Cap an excessive page size
    Given the maximum page size is 100
    When the client requests GET /api/attestations/incidents?page_size=5000
    Then the response MUST be served with a page size of 100
    And the pagination metadata MUST show page_size 100

  Scenario: Page beyond the last page
    Given 200 correlated incidents are recorded with a page size of 25
    When the client requests GET /api/attestations/incidents?page=9
    Then the response MUST contain an empty items array
    And the pagination metadata MUST still show total_items 200 and total_pages 8

  Scenario: Pagination composes with the incident filters
    Given 200 correlated incidents are recorded of which 33 are Temporal
    When the client requests GET /api/attestations/incidents?correlation_type=Temporal&page_size=25
    Then the items array MUST contain only Temporal incidents
    And the pagination metadata MUST show total_items 33 and total_pages 2

  Scenario: Response size is bounded regardless of incident volume
    Given 100,000 correlated incidents are recorded
    When the client requests GET /api/attestations/incidents
    Then the response MUST contain at most 5 items
```

### FR-123: Differentiated Alarm Color Palette per Alert Type

<!-- CHANGED: Added FR-123 for differentiated alarm color palette — alert types now use distinct hues across red, orange, brown, and black/grey tones instead of uniform red -->

**Description:** The System MUST assign a visually distinct hue to each alert type so that all alarm categories are instantly distinguishable without relying on red alone (NFR-014). The palette MUST span red, orange, brown, and black/grey tones and MUST be applied consistently across all alarm renderings: Alert Center table badges, KPI cards, pie-chart segments (FR-085), topology nodes (FR-057, FR-086), agent state indicators (FR-069), and toast notifications (FR-100). The System MUST reserve saturated red exclusively for `attestation_failure` (integrity breach) and MUST use orange tones for measurement/time anomalies, brown tones for policy/configuration drift, and black/grey tones for infrastructure/service absence. Each entry defines a light-theme fill (dark text on light fill where needed, otherwise white text on dark fill) and a dark-theme fill (inverted for contrast), both meeting WCAG 2.1 AA contrast (≥ 4.5:1 for text, ≥ 3:1 for graphics). Color MUST NOT be the sole cue: every badge, chart segment, and node MUST also carry a non-color cue — an icon and/or text label — per NFR-014.

The normative palette is:

| Alert Type | Identifier | Light Theme | Dark Theme | Rationale |
|------------|------------|-------------|------------|-----------|
| Attestation Failure | `attestation_failure` | Crimson #C9190B (white text) | Light Coral #F26B6B (dark text) | Integrity breach — highest urgency; retains saturated red |
| Certificate Expiry | `cert_expiry` | Dark Amber Brown #7A5A00 (white text) | Light Amber #E8C24A (dark text) | Expiry requires planned renewal — warm brown distinct from red |
| Policy Violation | `policy_violation` | Saddle Brown #8B4513 (white text) | Tan #D8A67D (dark text) | Policy drift — earthy brown signals configuration divergence |
| PCR Change | `pcr_change` | Burnt Orange #C46100 (white text) | Light Orange #F4A55A (dark text) | PCR measurement change — vivid orange for measurement anomaly |
| Service Down | `service_down` | Jet Black #1A1A1A (white text) | Cool Grey #C1C4C8 (dark text) | Infrastructure absence — black indicates offline/unreachable |
| Rate Limit | `rate_limit` | Coffee Brown #6B3A2A (white text) | Muted Cocoa #C69C85 (dark text) | Operational throttling — deep brown for backpressure |
| Clock Skew | `clock_skew` | Taupe Brown #8A6B4A (white text) | Pale Taupe #D6C4A8 (dark text) | Time drift — muted brown signals desynchronization |
| Agent Unresponsive | `agent_unresponsive` | Slate Grey #3C3F42 (white text) | Medium Grey #A8AAAC (dark text) | Silent agent — charcoal grey/black tone for absence without red |
| Threshold Breach | `threshold_breach` | Copper Orange #A85A00 (white text) | Light Copper #E8A75A (dark text) | Fleet quota breach — copper orange distinct from PCR orange |

Severity modulation within each type MUST follow: `critical` = solid fill at full saturation (table above); `warning` = 85% fill saturation with a 2px solid border of the base hue; `info` = outlined ghost (transparent fill, 2px border, colored text/icon). The frontend MUST implement tokens as CSS variables (e.g., `--alert-attestation-failure: #C9190B`) and the Cockpit plugin MUST reuse the same tokens via PatternFly 6 CSS variables (NFR-026). All pie-chart segments (FR-085), badges (StatusBadge), and topology icons MUST source their color from this table — no ad-hoc hex values.

**Trace:** Dashboard - Alert Visual Encoding; FR-047 (Alert Lifecycle); FR-085 (Alert Center Distribution Pie Charts); FR-057, FR-086 (Integration Health Indicators); NFR-014 (WCAG 2.1 AA); NFR-026 (PatternFly Visual Consistency)

```gherkin
Feature: Differentiated Alarm Color Palette

  Scenario: Each alert type renders with its distinct hue
    Given alerts exist for each type: attestation_failure, cert_expiry, policy_violation, pcr_change, service_down, rate_limit, clock_skew, agent_unresponsive, threshold_breach
    When the user views the Alert Center table
    Then each alert badge MUST display the fill color defined for its type in this requirement
    And no two types MUST share the same fill color
    And saturated red (#C9190B in light theme) MUST appear only for attestation_failure

  Scenario: Black and grey tones used for infrastructure absence
    Given a service_down alert and an agent_unresponsive alert are active
    When the user views the Alert Center
    Then the service_down badge MUST render Jet Black #1A1A1A with white text (light theme) or Cool Grey #C1C4C8 with dark text (dark theme)
    And the agent_unresponsive badge MUST render Slate Grey #3C3F42 (light) / Medium Grey #A8AAAC (dark)
    And neither MUST be red

  Scenario: Brown and orange tones used for drift and measurement anomalies
    Given alerts exist for policy_violation, pcr_change, and threshold_breach
    When the user views the Alert Center pie chart "By Type"
    Then policy_violation MUST render Saddle Brown #8B4513 / Tan #D8A67D
    And pcr_change MUST render Burnt Orange #C46100 / Light Orange #F4A55A
    And threshold_breach MUST render Copper Orange #A85A00 / Light Copper #E8A75A
    And no segment MUST be red except attestation_failure

  Scenario: Severity modulation preserves type hue
    Given an attestation_failure alert with severity critical and another with severity info
    When both are displayed
    Then both MUST use the attestation_failure base hue (#C9190B light / #F26B6B dark)
    And the critical alert MUST show solid fill
    And the info alert MUST show outlined ghost (transparent fill, colored border/text)

  Scenario: Pie chart By Type uses palette without ad-hoc colors
    Given the user is viewing the Alert Center "By Type" pie chart
    When the chart renders
    Then each type segment MUST use its palette color from this requirement
    And no segment MUST use an arbitrary hex outside the table

  Scenario: Color is not the sole cue per NFR-014
    Given the user is viewing any alarm badge or chart segment
    Then each alarm MUST display both its color and a text label plus an icon distinct per type
    And a colorblind simulation MUST still allow the user to distinguish service_down (black) from attestation_failure (red) by icon/label

  Scenario: Dark/light theme variants meet contrast
    Given the user switches from light to dark theme (FR-008)
    When the Alert Center re-renders
    Then each alert badge MUST switch to its dark-theme variant from the table
    And text contrast MUST remain >= 4.5:1 per NFR-014

  Scenario: Topology and KPI cards reuse the same tokens
    Given the Integrations Topology view shows a DOWN Verifier node and a HIGH LOAD node
    When the user views the topology
    Then the DOWN node MUST render with the service_down palette token (#1A1A1A / #C1C4C8) — not generic red
    And the HIGH LOAD node MUST render with the threshold_breach / warning palette token
    And the frontend MUST source colors from CSS variables defined from this table
```

### FR-124: Bulk Notification Selection and Mark-as-Read

<!-- CHANGED: Added FR-124 for bulk notification selection and mark-as-read — notification panel supports per-row checkboxes, header select-all (tri-state), and bulk mark-as-read via the bulk read API so operators can clear 48+ unread notifications without per-row clicks -->
<!-- CHANGED: Aligned FR-124 bulk request to discriminated union { ids: string[] } | { all: true, filter? } with all optional default false, agent_id string (matches GET ?agent_id=), example payloads, deny_unknown_fields, and WS unread_count side-effect -->

**Description:** The System MUST allow users to select multiple notifications in the notification panel and mark them as read in bulk, so an operator with 48 unread notifications can clear them without 48 individual clicks. The notification panel MUST render a checkbox next to every notification row and a header checkbox that controls selection across the current filter scope; the header checkbox MUST be tri-state: unchecked when no notification is selected, indeterminate when some (but not all) filtered notifications are selected, and checked when all filtered notifications are selected. Clicking the header checkbox while unchecked MUST select all unread notifications matching the active panel filter across all pages; clicking it while checked MUST deselect all. The panel MUST display a bulk action bar when at least one notification is selected, showing the selection count and a `Mark selected as read` control, and MUST also offer a `Mark all as read` control that acts on all unread notifications matching the filter without requiring explicit selection. Selection state is transient UI state (not persisted) and MUST reset to none when the panel closes or the filter changes. Deselecting a row while the header is checked MUST transition the header to indeterminate. The System MUST provide a bulk mark-as-read API `PUT /api/alerts/notifications/read` with request body discriminated union `BulkMarkReadRequest = { ids: string[] } | { all: true, filter?: NotificationFilter }` where `NotificationFilter { severity?: "info"|"warning"|"critical", keylime_type?: "revocation"|"comm_error", agent_id?: string }` — `agent_id` is a `string` (UUID string when present) matching `GET /api/alerts/notifications?agent_id=` query-param semantics (SDD 3.3.9, SDD 3.4.3) — no new enum values. `all` is optional and defaults to `false` when absent so `{ids:["uuid-1"]}` validates without `all`; example payloads: `{"ids":["uuid-1"]}` and `{"all":true,"filter":{"severity":"critical"}}`. Validation MUST enforce exactly one variant: non-empty `ids` array vs `all:true` with optional `filter`; empty `ids` array MUST be `400 BAD_REQUEST`; `filter` is only valid with `all:true` otherwise `400`; missing target (neither `ids` nor `all:true`) or both variants present MUST be `400 BAD_REQUEST`; unknown JSON fields on `BulkMarkReadRequest` or `NotificationFilter` MUST be `400` via `deny_unknown_fields`. The endpoint MUST be idempotent: already-read notifications MUST NOT be counted as `updated` but MUST be counted as `already_read` and MUST NOT produce an error, returning `{ updated, already_read }`. After success the backend MUST publish `{"type":"notifications.unread_count","data":{"unread_count":N}}` on the `notifications` WebSocket channel (FR-100, SDD 3.4.3/3.4.4) so the bell badge decrements by `updated` without polling. Mark-as-read mutates shared notification state and MUST require at least Operator role via `require_write` (SR-003, `Operator` or `Admin`) — homogeneous with the existing single-notification `PUT /notifications/:id/read` and alert lifecycle which are `Operator+`; Viewer (including the anonymous Viewer session when `anonymous_viewer=true` per SR-001) MUST be denied with `403 Forbidden` and the bulk checkboxes and bulk action bar MUST be disabled or hidden for Viewer. The operation MUST NOT create an audit-log entry (per-user UI state, unlike agent deletions in FR-109). Bulk mark-as-read MUST be available in standard and Cockpit deployments and MUST NOT be offered in Direct Mode where the notification store is unavailable (FR-106). All checkbox and bulk controls MUST meet NFR-014 (keyboard focus, ARIA labels, color not sole cue) and MUST use the FR-123 palette tokens where color is used.

**Trace:** Dashboard - Navigation Structure; FR-009 (In-App Notification System); FR-096 (Notification History); FR-100 (Real-Time Notification Delivery); SR-003 (RBAC); NFR-014 (WCAG 2.1 AA); NFR-021 (WebSocket)

```gherkin
Feature: Bulk Notification Selection and Mark-as-Read

  Scenario: Select all via header checkbox
    Given the notification panel shows 48 unread notifications with no active filter
    And no notification is selected
    When the user clicks the header checkbox
    Then all 48 notifications MUST become selected
    And the header checkbox MUST be checked
    And the bulk action bar MUST show "48 selected" and a "Mark selected as read" control

  Scenario: Mark selected as read via ids
    Given 48 unread notifications exist and the user has selected 5 of them
    When the user clicks "Mark selected as read"
    Then the client MUST invoke PUT /api/alerts/notifications/read with { ids: [<5 UUIDs>] }
    And the response MUST be { updated: 5, already_read: 0 }
    And the 5 selected notifications MUST have read_at set
    And the unread badge count MUST decrement by 5
    And the notification list MUST remove or dim the read entries according to the panel read/unread treatment
    And the header checkbox MUST return to unchecked

  Scenario: Mark all as read for 48 notifications
    Given the user has 48 unread notifications matching the current filter
    When the user clicks "Mark all as read"
    Then the client MUST invoke PUT /api/alerts/notifications/read with { all: true }
    And the response MUST be { updated: 48, already_read: 0 }
    And every filtered unread notification MUST have read_at set
    And the unread badge count MUST become 0 and the bell MUST NOT display a badge
    And the panel MUST display the empty state "No new notifications" (FR-009)

  Scenario: Filter-scoped bulk mark
    Given 50 notifications exist of which 12 are severity critical
    And the panel filter is set to severity=critical (12 unread)
    When the user clicks the header checkbox and then "Mark selected as read"
    Then the request MUST be { ids: [<12 UUIDs>] } or equivalently { all: true, filter: { severity: "critical" } }
    And only the 12 critical notifications MUST be marked read
    And the remaining 38 non-critical unread notifications MUST remain unread

  Scenario: Select-all is filter-scoped across pagination
    Given 48 unread notifications span 10 pages with a page size of 5
    And the panel currently displays page 1
    When the user clicks the header checkbox
    Then all 48 filtered unread notifications across all pages MUST become selected
    And the header checkbox MUST be checked (not indeterminate)
    And navigating to page 2 MUST show its rows as selected

  Scenario: Indeterminate and deselect
    Given the header checkbox is checked (all 48 selected)
    When the user deselects one row checkbox
    Then the header checkbox MUST become indeterminate
    And the bulk bar MUST show "47 selected"
    And clicking the header checkbox while indeterminate MUST select all 48 again (checked)

  Scenario: Idempotent re-mark does not error
    Given 3 of the 5 requested notification ids are already read
    When the client calls PUT /api/alerts/notifications/read with { ids: [<5 UUIDs>] }
    Then the response MUST be { updated: 2, already_read: 3 }
    And the badge MUST decrement by 2 only
    And no error MUST be returned

  Scenario: Validation rejects empty bulk request
    Given the user has not selected any notification and has not requested all
    When the client sends PUT /api/alerts/notifications/read with { ids: [] }
    Then the backend MUST respond 400 Bad Request with message identifying the missing target
    And when the client sends both { ids: [...] } and { all: true } the backend MUST respond 400

  Scenario: Operator role may bulk mark as read
    Given the user has the Operator role
    When the user selects notifications and clicks "Mark selected as read"
    Then the bulk request MUST succeed with 200
    And the user's unread count MUST decrement
    And no audit log entry MUST be created for the read state change

  Scenario: Viewer role cannot bulk mark as read
    Given the user has the Viewer role
    When the user attempts to invoke PUT /api/alerts/notifications/read
    Then the backend MUST respond 403 Forbidden
    And the frontend MUST disable or hide the bulk checkboxes and bulk action bar for Viewer

  Scenario: Real-time badge stays consistent
    Given a user is connected to the notifications WebSocket channel and has 48 unread
    When the user successfully completes a bulk mark-all-as-read for all 48
    Then a notifications channel message MUST push the new unread count 0
    And the bell badge MUST update without polling (FR-100)
```

> **Cockpit Deployment Note:** In Cockpit deployments the notification panel is rendered with PatternFly 6 checkboxes and toolbar components; `cockpit.http()` proxies `PUT /api/alerts/notifications/read` through `cockpit-bridge` with system-user identity, and the `notifications` channel is multiplexed over `websocket-stream1` (FR-090).

---

## 4. Non-Functional Requirements Detail

### NFR-001: KPI Data Refresh Latency

**Description:** The System MUST refresh KPI data within 30 seconds of a state change occurring in the Keylime backend. The default refresh interval MUST be configurable.

**Trace:** Dashboard - Key Performance Indicators

```gherkin
Feature: KPI Data Refresh Latency

  Scenario: KPI data refreshes within threshold
    Given auto-refresh is enabled with the default 30-second interval
    When an agent state change occurs in the Verifier
    Then the dashboard KPI data MUST reflect the change within 30 seconds

  Scenario: KPI refresh exceeds threshold
    Given auto-refresh is enabled
    When KPI data has not been updated for more than 30 seconds after a known state change
    Then the System MUST display a staleness warning on affected KPIs
```

### NFR-002: Dual API Version Support

**Description:** The System MUST support Keylime API v2 (pull mode) and v3 (push mode) simultaneously. The backend MUST detect the API version per agent and adapt its data collection strategy accordingly.

**Trace:** Keylime - Data Model Overview

```gherkin
Feature: Dual API Version Support

  Scenario: Simultaneous v2 and v3 agent handling
    Given the fleet contains agents using API v2 and agents using API v3
    When the System ingests data from the Verifier
    Then v2 agents MUST be polled using GET endpoints
    And v3 agents MUST receive push-mode events
    And both agent types MUST appear in the unified fleet view

  Scenario: Unsupported API version rejected
    Given an agent reports an API version not supported by the System
    When the System attempts to ingest data from that agent
    Then the System MUST log a WARNING indicating "unsupported API version"
    And the agent MUST be displayed with a "version incompatible" status
```

### NFR-003: Non-Invasive Architecture

**Description:** The System MUST operate as a standalone component that consumes Keylime's public REST APIs. The System MUST NOT require modifications to Keylime Verifier, Registrar, or Agent components. The System MUST NOT access Keylime databases directly.

**Trace:** Technical Architecture - System Design

```gherkin
Feature: Non-Invasive Architecture

  Scenario: System operates without Keylime modifications
    Given the Keylime Verifier and Registrar are running with default configuration
    When the dashboard backend starts and connects via mTLS
    Then the System MUST retrieve all data exclusively through public REST API endpoints
    And no direct database connections MUST be established to Keylime databases

  Scenario: System degrades when API is unavailable
    Given the Keylime Verifier API is unreachable
    When the System attempts to fetch data
    Then the System MUST display cached data with staleness indicators
    And the System MUST NOT fall back to direct database access
```

### NFR-004: Single Page Application Frontend

**Description:** The frontend MUST render as a Single Page Application with client-side routing. Initial page load MUST complete within 3 seconds on a 10 Mbps connection. The UI framework MUST support component-based architecture with type safety.

**Trace:** Technical Architecture - Data Flow

```gherkin
Feature: SPA Frontend Performance

  Scenario: Initial page load within performance budget
    Given the user accesses the dashboard for the first time
    When the browser loads the application on a 10 Mbps connection
    Then the initial page render MUST complete within 3 seconds
    And subsequent navigation between views MUST NOT trigger full page reloads

  Scenario: Client-side routing
    Given the user is viewing the Fleet Overview Dashboard
    When the user clicks "Agents" in the sidebar
    Then the browser URL MUST update without a full page reload
    And the Agent Fleet view MUST render via client-side routing
```

### NFR-005: Async Backend Performance

**Description:** The backend MUST support 10,000 concurrent WebSocket connections with less than 100ms p99 latency on a single node. The backend MUST use asynchronous I/O for all network operations.

**Trace:** Technical Architecture - Why Rust

```gherkin
Feature: Backend Performance

  Scenario: Handle 10,000 concurrent WebSocket connections
    Given the backend is running on a single node
    When 10,000 clients establish WebSocket connections simultaneously
    Then all connections MUST be maintained without connection drops
    And p99 message delivery latency MUST remain below 100ms

  Scenario: Backend handles API requests under load
    Given 500 concurrent HTTP requests are sent to the REST API
    When the backend processes the requests
    Then p99 response time MUST remain below 200ms
    And no requests MUST time out
```

### NFR-006: Event-Driven Ingestion

**Description:** The System MUST use event-driven ingestion as the primary data path. The System MUST consume ZeroMQ revocation events from the Verifier. The System SHOULD propose upstream state-change webhook/AMQP emit. A message broker (RabbitMQ/Kafka) SHOULD decouple load. The System MUST use event sequence numbers to detect gaps. A periodic reconciliation sweep MUST run every 5 minutes.

**Trace:** Technical Architecture - Event-Driven Ingestion; Scalability - Ingestion Model Comparison

```gherkin
Feature: Event-Driven Ingestion

  Scenario: Consume ZeroMQ revocation event
    Given the System is subscribed to the Verifier's ZeroMQ revocation channel
    When the Verifier publishes a revocation event for agent "agent-042"
    Then the System MUST process the event and update the agent's status
    And the event sequence number MUST be recorded

  Scenario: Detect event sequence gap
    Given the System has processed events up to sequence number 100
    When the next received event has sequence number 103
    Then the System MUST detect a gap of 2 missing events
    And the System MUST trigger an immediate reconciliation for the missing events
```

<!-- CHANGED: Added Implementation Notes to NFR-006 clarifying upstream payload limitations discovered during Keylime notification system analysis -->

**Implementation Notes:** Upstream Keylime notification payloads (ZeroMQ, webhook, agent-REST) carry no sequence number — the payload fields are `type`, `agent_id`, `ip`, `port`, `tpm_policy`, `meta_data`, `event_time`, and (when attached) `event_id`, `severity_label`, `context`. Sequence-based gap detection therefore applies when a message broker (RabbitMQ/Kafka) is interposed between the Verifier and the Dashboard; when consuming Verifier channels directly, event ordering and completeness rely on `event_time` and the 5-minute reconciliation sweep. See FR-096 for the ingestion contract.

### NFR-007: Polling Fallback with Backpressure

**Description:** For environments without event support, the System MUST implement adaptive polling with backpressure: list poll at 30s intervals using ETag/If-Modified-Since, detail polling on-demand only (user clicks), double the interval if p95 latency exceeds 500ms, and pause detail polling if p95 latency exceeds 2s. The System MUST alert the operator when degraded to polling mode.

**Trace:** Scalability - Ingestion Model Comparison; Technical Architecture - Event-Driven Ingestion

```gherkin
Feature: Polling Fallback with Backpressure

  Scenario: Adaptive polling interval increase under load
    Given the System is operating in polling mode
    And the p95 API latency exceeds 500ms
    When the next polling cycle is scheduled
    Then the polling interval MUST be doubled from its current value
    And the System MUST alert the operator that backpressure is active

  Scenario: Pause detail polling under extreme latency
    Given the p95 API latency exceeds 2 seconds
    When the System evaluates polling strategy
    Then detail polling MUST be paused entirely
    And only list-level polling MUST continue
    And a WARNING alert MUST indicate "detail polling paused due to high latency"
```

### NFR-008: Event-Driven Scalability

**Description:** The System SHOULD scale to 100,000+ agents under event-driven ingestion mode. Performance MUST NOT degrade linearly with agent count when using event-driven ingestion.

**Trace:** Scalability - Ingestion Model Comparison

```gherkin
Feature: Event-Driven Scalability

  Scenario: Dashboard responsive at 100K agents
    Given the fleet contains 100,000 agents in event-driven mode
    When the user navigates to the Fleet Overview Dashboard
    Then the KPI data SHOULD render within 5 seconds
    And the agent list SHOULD paginate without blocking the UI
```

### NFR-009: Polling Fallback Scalability

**Description:** The System MUST support approximately 1,000 agents under polling fallback mode without exceeding acceptable API load on the Keylime Verifier.

**Trace:** Scalability - Ingestion Model Comparison

```gherkin
Feature: Polling Fallback Scalability

  Scenario: Polling mode at 1,000 agents
    Given the fleet contains 1,000 agents in polling mode
    When the System executes a polling cycle
    Then all agent states MUST be refreshed within 60 seconds
    And the API load on the Verifier MUST NOT exceed 50 requests per second
```

### NFR-010: Active/Passive High Availability

**Description:** The System MUST support Active/Passive HA deployment with less than 30 seconds Recovery Time Objective (RTO) and zero Recovery Point Objective (RPO) for committed transactions.

**Trace:** High Availability - Architecture

```gherkin
Feature: Active/Passive HA

  Scenario: Failover to standby node
    Given the System is deployed in Active/Passive HA mode
    When the active node becomes unavailable
    Then the standby node MUST assume the active role within 30 seconds
    And no committed data MUST be lost (0 RPO)
    And WebSocket clients MUST reconnect to the new active node
```

### NFR-011: Active/Active High Availability

**Description:** The System SHOULD support Active/Active HA deployment for environments with 5,000+ agents, distributing load across multiple backend nodes.

**Trace:** High Availability - Architecture

```gherkin
Feature: Active/Active HA

  Scenario: Load distribution across nodes
    Given the System is deployed in Active/Active mode with 2 backend nodes
    When 5,000 agents are being monitored
    Then each node SHOULD handle approximately half of the agent data ingestion
    And failure of one node SHOULD result in the surviving node handling the full load
```

### NFR-012: Air-Gapped Deployment

**Description:** The System MUST be fully self-contained with no runtime internet access required. All frontend assets MUST be bundled (no CDN). The Rust backend MUST compile to a single binary with no runtime dependencies. Fonts and icons MUST be embedded. Pre-built container images MUST include all layers. Offline EK certificate validation MUST be supported via pre-loaded TPM vendor CA certificates. Update packages MUST be signed (GPG) with integrity verification and SBOM included.

**Trace:** Deployment - Offline & Air-Gapped

```gherkin
Feature: Air-Gapped Deployment

  Scenario: No external network requests at runtime
    Given the System is deployed in an air-gapped environment
    When the System starts and operates normally
    Then the System MUST NOT make any outbound network requests to the internet
    And all UI assets (fonts, icons, scripts) MUST load from bundled resources

  Scenario: Offline EK certificate validation
    Given the TPM vendor CA certificates are pre-loaded in the System
    When an agent registers with an EK certificate
    Then the System MUST validate the EK certificate against the pre-loaded CA bundle
    And no network request to external CRLs or OCSP responders MUST be made
```

### NFR-013: Self-Contained Packaging

**Description:** The System MUST be packaged as a self-contained application. The backend MUST compile to a single binary. The frontend MUST be bundled with all assets. No CDN or external dependency downloads MUST be required at runtime.

**Trace:** Deployment - Offline & Air-Gapped

```gherkin
Feature: Self-Contained Packaging

  Scenario: Single binary backend deployment
    Given the backend binary is deployed to a server
    When the binary is executed
    Then the backend MUST start without requiring additional runtime downloads
    And all embedded assets MUST be served from the binary

  Scenario: Frontend loads without CDN
    Given the user accesses the dashboard in an environment with no internet
    When the browser loads the application
    Then all JavaScript, CSS, fonts, and icons MUST load from the backend server
    And no requests to external CDNs MUST be attempted
```

### NFR-014: Accessibility

**Description:** The dashboard UI MUST conform to WCAG 2.1 Level AA: keyboard navigation, screen reader support, color-contrast compliance, and ARIA labels on all interactive elements. This is REQUIRED for government procurement.

**Trace:** Deployment - Offline & Air-Gapped

```gherkin
Feature: WCAG 2.1 Level AA Accessibility

  Scenario: Keyboard navigation through dashboard
    Given the user navigates the dashboard using only the keyboard
    When the user presses Tab to move between interactive elements
    Then every interactive element MUST receive visible focus
    And the user MUST be able to activate any control using Enter or Space

  Scenario: Screen reader announces dashboard elements
    Given a screen reader is active
    When the user navigates to the Fleet Overview Dashboard
    Then all KPI values MUST have ARIA labels describing the metric name and value
    And all interactive elements MUST have descriptive ARIA labels
```

### NFR-015: Multiple Deployment Options

**Description:** The System MUST support deployment via OCI container images, Kubernetes Helm charts, RPM packages, and systemd services. Each deployment method MUST be documented and tested. The System MUST support two deployment profiles: a **Production** profile (TimescaleDB + Redis, required for HA and large fleets) and a **Development/Testing** profile (SQLite or in-memory storage + in-memory cache, requiring zero external infrastructure). The Development/Testing profile MUST be selectable solely via environment variable presence — no code changes, feature flags, or recompilation SHALL be required (NFR-025).

**Trace:** Technical Architecture - Deployment; Technical Architecture - Repository Abstraction

```gherkin
Feature: Multiple Deployment Options

  Scenario: Deploy via Helm chart
    Given a Kubernetes cluster is available
    When the operator installs the Helm chart with default values
    Then the backend, frontend, and database components MUST deploy successfully
    And the dashboard MUST be accessible via the configured Ingress

  Scenario: Deploy via RPM package
    Given a Fedora/RHEL system is available
    When the operator installs the RPM package
    Then a systemd service MUST be created and enabled
    And the dashboard MUST start via systemctl

  Scenario: Deploy in Development/Testing profile
    Given a developer workstation with no TimescaleDB or Redis installed
    When the operator starts the backend binary with DATABASE_URL set to "sqlite:dev.db"
    Then the System MUST start with SQLite storage and in-memory cache
    And all functional requirements MUST be testable without external infrastructure
```

### NFR-016: Graceful Degradation

**Description:** The System MUST degrade gracefully when backend components are unavailable: if TimescaleDB is down, show live data only with no history; if Redis is down, make direct API calls with no cache; if apalis workers are down, support manual refresh only; if the Keylime API is down, show cached state with an alert.

**Trace:** High Availability - Architecture

```gherkin
Feature: Graceful Degradation

  Scenario: TimescaleDB unavailable
    Given TimescaleDB is down
    When the user views the dashboard
    Then the System MUST display live data from the Keylime API
    And historical charts MUST display "Historical data unavailable"
    And a banner MUST indicate the database is unreachable

  Scenario: Redis cache unavailable
    Given Redis is down
    When the System needs to fetch agent data
    Then the System MUST make direct API calls to the Keylime Verifier
    And a WARNING banner MUST indicate "Cache unavailable — increased API load"

  Scenario: Keylime API unavailable
    Given the Keylime Verifier API is unreachable
    When the user views the dashboard
    Then the System MUST display cached data with staleness timestamps
    And a CRITICAL banner MUST indicate "Keylime API unreachable — data may be stale"
```

### NFR-017: Circuit Breaker on Verifier API

**Description:** The System MUST implement a circuit breaker pattern on Verifier API calls. The circuit MUST open after a configurable number of consecutive failures (default: 5). While open, the System MUST use cached data. The circuit MUST transition to half-open after a configurable timeout to test recovery.

**Trace:** Technical Architecture - Event-Driven Ingestion

```gherkin
Feature: Circuit Breaker

  Scenario: Circuit opens after consecutive failures
    Given the Verifier API has returned errors for 5 consecutive requests
    When the System evaluates the circuit breaker
    Then the circuit MUST transition to the "open" state
    And subsequent requests MUST be served from cache without contacting the Verifier
    And a WARNING alert MUST indicate "Circuit breaker open — using cached data"

  Scenario: Circuit transitions to half-open
    Given the circuit breaker has been open for the configured timeout (default: 60s)
    When the timeout elapses
    Then the System MUST send a single probe request to the Verifier
    And if the probe succeeds, the circuit MUST close and resume normal operation
```

### NFR-018: Request Rate Limiting

**Description:** The System MUST enforce per-user and global request rate limiting to protect the Keylime Verifier and dashboard backend from overload. Rate limits MUST be configurable.

**Trace:** Technical Architecture - IMA Log & Data Decoupling

```gherkin
Feature: Request Rate Limiting

  Scenario: Per-user rate limit exceeded
    Given user "operator@example.com" is configured with a limit of 100 requests/minute
    When the user sends the 101st request within one minute
    Then the System MUST return HTTP 429 Too Many Requests
    And the response MUST include a Retry-After header

  Scenario: Global rate limit protects Verifier
    Given the global rate limit for Verifier API calls is 500 requests/second
    When aggregate dashboard requests exceed 500/second
    Then excess requests MUST be queued or rejected with HTTP 429
    And the System MUST NOT forward more than 500 requests/second to the Verifier
```

### NFR-019: Cache TTL Configuration

**Description:** The System MUST implement tiered cache TTLs: agent list 10 seconds, agent detail 30 seconds, policies 60 seconds, certificates 300 seconds. TTLs MUST be configurable.

**Trace:** Scalability - Cache Invalidation

```gherkin
Feature: Cache TTL Configuration

  Scenario: Agent list cache expires after TTL
    Given the agent list cache TTL is configured at 10 seconds
    When the user requests the agent list
    And the cache was last populated 11 seconds ago
    Then the System MUST fetch fresh data from the Verifier API
    And the cache MUST be updated with the new data

  Scenario: Certificate cache with longer TTL
    Given the certificate cache TTL is configured at 300 seconds
    When the user requests certificate data
    And the cache was populated 120 seconds ago
    Then the System MUST serve the cached certificate data
    And no request MUST be made to the Verifier API
```

### NFR-020: Periodic Reconciliation

**Description:** The System MUST run a periodic reconciliation sweep every 5 minutes to detect and correct any drift between the dashboard's cached state and the Verifier's actual state. The reconciliation interval MUST be configurable.

**Trace:** Technical Architecture - Event-Driven Ingestion

```gherkin
Feature: Periodic Reconciliation

  Scenario: Reconciliation detects state drift
    Given the dashboard shows agent "agent-042" in GET_QUOTE state
    And the Verifier reports agent "agent-042" in FAILED state
    When the 5-minute reconciliation sweep runs
    Then the dashboard MUST update agent "agent-042" to FAILED state
    And the drift MUST be logged as a reconciliation correction

  Scenario: Reconciliation finds no drift
    Given all cached agent states match the Verifier's reported states
    When the reconciliation sweep runs
    Then no state changes MUST occur
    And the reconciliation log MUST record "no drift detected"
```

### NFR-021: WebSocket Real-Time Updates

**Description:** The System MUST provide WebSocket connections for real-time UI updates. WebSocket connections MUST support automatic reconnection with exponential backoff. The System MUST indicate connection status to the user.

**Trace:** Technical Architecture - Data Flow

```gherkin
Feature: WebSocket Real-Time Updates

  Scenario: WebSocket delivers real-time updates
    Given a WebSocket connection is established between the browser and backend
    When an agent state change is ingested by the backend
    Then the change MUST be pushed to the browser via WebSocket
    And the UI MUST update without requiring a page refresh

  Scenario: WebSocket reconnection with backoff
    Given a WebSocket connection drops
    When the client attempts to reconnect
    Then the client MUST use exponential backoff (1s, 2s, 4s, 8s, ...)
    And a connection status indicator MUST show "Reconnecting..."
    And upon successful reconnection, the indicator MUST show "Connected"
```

### NFR-022: Signed Update Packages

**Description:** Offline update packages MUST be GPG-signed with integrity verification. Each update MUST include a Software Bill of Materials (SBOM). The System MUST verify the signature before applying any update.

**Trace:** Deployment - Offline & Air-Gapped

```gherkin
Feature: Signed Update Packages

  Scenario: Verify update package signature
    Given an update package is available with a GPG signature
    When the operator initiates the update
    Then the System MUST verify the GPG signature before applying changes
    And if the signature is invalid, the update MUST be rejected with error "invalid signature"

  Scenario: SBOM included in update
    Given an update package is available
    When the operator inspects the package contents
    Then an SBOM in SPDX or CycloneDX format MUST be included
```

### NFR-023: Concurrent Log Fetch Limit

**Description:** The System MUST limit concurrent IMA log fetch requests to the Verifier to a maximum of 5 parallel requests. This prevents overloading the Verifier when multiple users request agent detail views simultaneously.

**Trace:** Technical Architecture - IMA Log & Data Decoupling

```gherkin
Feature: Concurrent Log Fetch Limit

  Scenario: Enforce maximum concurrent log fetches
    Given 5 IMA log fetch requests are currently in progress
    When a 6th user requests an IMA log view for a different agent
    Then the 6th request MUST be queued until one of the active fetches completes
    And the user MUST see a "Loading — request queued" indicator

  Scenario: Concurrent fetches within limit
    Given 3 IMA log fetch requests are currently in progress
    When a 4th user requests an IMA log view
    Then the request MUST proceed immediately without queuing
```

### NFR-024: AI Assistant Query Performance and Rate Limiting

**Description:** The System SHOULD enforce rate limiting on AI Assistant queries to prevent abuse and ensure backend stability. Each user session SHOULD be limited to a configurable maximum number of queries per minute (default: 10). The assistant SHOULD respond to queries within 10 seconds; if the LLM or MCP server exceeds this threshold, the System SHOULD display a timeout message and allow the user to retry.

**Trace:** AI Assistant - Conversational Interface

```gherkin
Feature: AI Assistant Query Performance and Rate Limiting

  Scenario: Rate limit exceeded
    Given the user has submitted 10 AI Assistant queries in the last 60 seconds
    When the user submits an 11th query
    Then the System SHOULD reject the query with "Rate limit exceeded — please wait before submitting another query"
    And the rejection SHOULD be recorded in the audit log

  Scenario: Query timeout
    Given the user submits a query to the AI Assistant
    When the LLM or MCP server does not respond within 10 seconds
    Then the System SHOULD display "Query timed out — the AI service is not responding. Please try again."
    And the user SHOULD be able to retry the query
```

### NFR-025: Zero-Configuration Development Setup with Storage Backend Portability

**Description:** The System MUST run with no database or cache configuration by defaulting to volatile in-memory storage for both data and cache. When the `DATABASE_URL` environment variable is set to a `sqlite:` scheme, the System MUST use SQLite as the persistent storage backend, creating the schema automatically via `CREATE TABLE IF NOT EXISTS` with no external migration tooling required. When `DATABASE_URL` is set to a `postgres:` scheme, the System MUST use TimescaleDB as the persistent storage backend. When `REDIS_URL` is set, the System MUST use Redis as the cache backend; otherwise it MUST fall back to an in-memory cache. All storage behavior — including security invariants such as audit hash chaining (SR-015) — MUST be enforced identically across all backends via the hexagonal repository abstraction.

SQLite MUST enable WAL mode for concurrent read access. SQLite MUST store JSON payloads as TEXT columns. The System MUST NOT require any manual schema migration steps for the SQLite backend.

**Deployment Profiles:**

| Aspect | Development / Testing | Production |
|--------|----------------------|------------|
| Database | In-memory (default) or SQLite (`sqlite:file.db` / `sqlite::memory:`) | TimescaleDB |
| Cache | In-memory (default) | Redis |
| Configuration | Zero — runs with no env vars | `DATABASE_URL` + `REDIS_URL` required |
| Persistence | Volatile (in-memory) or file-based (SQLite) | Durable with replication |
| Scalability | Single-node, single-writer | Multi-node, concurrent writers |
| Time-series features | None (flat tables) | Hypertables, continuous aggregates |

**SQLite Limitations vs TimescaleDB:**

| Capability | TimescaleDB | SQLite |
|------------|-------------|--------|
| Hypertables / continuous aggregates | Supported | Not available |
| JSONB columns | Native JSONB with indexing | JSON stored as TEXT, no index support |
| Native UUID type | `uuid` type | Stored as TEXT |
| Concurrent writers | Multi-connection | Single-writer (WAL allows concurrent reads) |
| Time-bucket functions | `time_bucket()`, `date_trunc()` | `strftime()` only |
| Policy versioning operations | `list_versions()`, `diff()`, `rollback()` | Not implemented |
| Connection pooling | Full pool support | Single connection recommended |
| Replication / HA | Streaming replication | Not available |

Operators MUST understand these trade-offs when selecting a storage backend. SQLite is suitable for development, testing, demos, and small single-node deployments. TimescaleDB remains REQUIRED for production deployments exceeding 100 agents or requiring high availability.

**Trace:** Technical Architecture - Repository Abstraction; Deployment - Development Setup

```gherkin
Feature: Zero-Configuration Development Setup

  Scenario: Backend starts with no configuration
    Given no DATABASE_URL environment variable is set
    And no REDIS_URL environment variable is set
    When the backend binary is started
    Then the System MUST start successfully using in-memory storage
    And the System MUST start successfully using in-memory cache
    And all API endpoints MUST be functional

  Scenario: Backend starts with SQLite configuration
    Given DATABASE_URL is set to "sqlite:keylime.db"
    And no REDIS_URL environment variable is set
    When the backend binary is started
    Then the System MUST create the SQLite database file if it does not exist
    And the System MUST create all required tables via CREATE TABLE IF NOT EXISTS
    And SQLite MUST operate in WAL mode
    And all API endpoints MUST be functional

  Scenario: Backend starts with SQLite in-memory mode
    Given DATABASE_URL is set to "sqlite::memory:"
    When the backend binary is started
    Then the System MUST start successfully with an in-memory SQLite database
    And the schema MUST be created automatically

  Scenario: Audit hash chain enforced on SQLite backend
    Given the System is running with a SQLite storage backend
    When an audit event is recorded
    Then the audit entry MUST include the SHA-256 hash of the previous entry
    And the hash chain MUST be verifiable from the root anchor
```

### NFR-026: PatternFly 6 Visual Consistency with Cockpit Core Pages

**Description:** When deployed as a Cockpit plugin, the plugin MUST use PatternFly 6 as its component library to ensure visual consistency with Cockpit core pages and other Cockpit plugins. The plugin MUST inherit Cockpit's active theme via PatternFly CSS custom properties. The plugin MUST NOT use custom CSS that overrides PatternFly 6 visual tokens (colors, spacing, typography) in ways that create visual inconsistency with Cockpit's native pages. Navigation patterns MUST follow Cockpit conventions — the plugin MUST NOT render its own sidebar when running inside Cockpit, since Cockpit provides the global sidebar.

**Trace:** Cockpit Plugin - UI Consistency; FR-003 (Sidebar Navigation); FR-008 (Dark/Light Mode)

```gherkin
Feature: PatternFly 6 Visual Consistency

  Scenario: Plugin matches Cockpit visual theme
    Given the cockpit-keylime plugin is loaded in Cockpit
    And Cockpit is rendering in its default theme
    When the user views the plugin content
    Then all components MUST use PatternFly 6 components and CSS variables
    And the plugin's visual appearance MUST be consistent with Cockpit core pages (Overview, Networking, Storage)

  Scenario: Plugin does not render its own sidebar
    Given the cockpit-keylime plugin is loaded in Cockpit
    When the plugin content renders
    Then the plugin MUST NOT render a standalone sidebar navigation
    And navigation within the plugin MUST use page-level tabs or breadcrumbs
    And the Cockpit global sidebar MUST remain the primary navigation mechanism

  Scenario: PatternFly theme variables inherited
    Given Cockpit applies a dark theme via OS-level preference
    When the cockpit-keylime plugin renders
    Then the plugin MUST inherit the dark theme via PatternFly 6 CSS custom properties
    And no manual theme toggle MUST be rendered (FR-008 Cockpit note)
```

### NFR-027: iframe Isolation — No Cross-Plugin Shared State

**Description:** Each Cockpit plugin runs inside its own iframe. The cockpit-keylime plugin MUST NOT share DOM state, JavaScript variables, or browser storage (localStorage, sessionStorage, cookies) with other Cockpit plugins or the Cockpit shell. All plugin state MUST be self-contained within the plugin's iframe context. Communication with the Cockpit shell MUST occur exclusively through the `cockpit.js` API (e.g., `cockpit.transport`, `cockpit.location`, `cockpit.http()`). The plugin MUST NOT use `window.parent`, `postMessage`, or other cross-frame APIs to interact with other plugins.

**Trace:** Cockpit Plugin - Isolation; SR-019 (Multi-Tenancy Isolation)

```gherkin
Feature: iframe Isolation

  Scenario: Plugin state isolated from other plugins
    Given the cockpit-keylime plugin and another Cockpit plugin are both loaded
    When the cockpit-keylime plugin stores data in its iframe's localStorage
    Then the other plugin MUST NOT be able to access that data
    And the Cockpit shell MUST NOT expose the plugin's localStorage to other plugins

  Scenario: No cross-frame API usage
    Given the cockpit-keylime plugin is loaded in its iframe
    When the plugin JavaScript executes
    Then the plugin MUST NOT call window.parent or use postMessage to other frames
    And all Cockpit shell communication MUST use the cockpit.js API exclusively

  Scenario: Plugin crash does not affect other plugins
    Given the cockpit-keylime plugin encounters a JavaScript error
    When the error is thrown in the plugin's iframe
    Then other Cockpit plugins MUST continue to function normally
    And the Cockpit shell MUST remain responsive
```

### NFR-028: cockpit-bridge as Mandatory Proxy for All Backend Communication

**Description:** In Cockpit deployments, all communication between the plugin and the keylime-webtool-backend MUST flow through cockpit-bridge. The plugin MUST NOT make direct HTTP or WebSocket connections from the browser to the backend. cockpit-bridge acts as a server-side proxy, issuing network requests from the Cockpit server host on behalf of the plugin. This architecture eliminates CORS requirements, keeps mTLS certificates server-side (never exposed to the browser), and leverages Cockpit's existing authentication and access control. The backend API endpoints, request formats, and response formats MUST remain identical regardless of whether the request originates from the standalone SPA or the Cockpit plugin via cockpit-bridge.

**Trace:** Cockpit Plugin - Communication Architecture; FR-089 (cockpit.http()); FR-090 (websocket-stream1); SR-004 (mTLS)

```gherkin
Feature: cockpit-bridge as Mandatory Proxy

  Scenario: All REST requests flow through cockpit-bridge
    Given the cockpit-keylime plugin is loaded in Cockpit
    When the plugin fetches data from the backend REST API
    Then the HTTP request MUST be issued by cockpit-bridge from the server side
    And no CORS preflight request MUST be observed in browser network traffic
    And the backend MUST NOT need CORS headers for Cockpit plugin requests

  Scenario: All WebSocket connections flow through cockpit-bridge
    Given the cockpit-keylime plugin establishes a real-time event channel
    When the websocket-stream1 channel is opened
    Then cockpit-bridge MUST establish the WebSocket connection to the backend
    And the browser MUST NOT hold a direct WebSocket connection to the backend

  Scenario: Backend receives identical requests from SPA and Cockpit
    Given the standalone SPA sends GET /api/agents to the backend
    And the Cockpit plugin sends the same request via cockpit.http()
    When the backend processes both requests
    Then the request format MUST be identical
    And the response format MUST be identical
    And the backend MUST NOT require any Cockpit-specific API logic
```

<!-- CHANGED: Added NFR-029 for notification processing and delivery latency -->

### NFR-029: Notification Processing and Delivery Latency

**Description:** The System MUST process an ingested Keylime notification — signature verification (SR-031), persistence (FR-096), and alert generation (FR-098) — within 5 seconds of receipt on any ingestion channel. The processed notification MUST be delivered to connected WebSocket clients on the `notifications` channel within 1 second of processing completion. The notification bell badge (FR-009) MUST reflect a new notification within one WebSocket message round trip of delivery.

**Trace:** Technical Architecture - Event-Driven Ingestion; FR-096 (Ingestion); FR-100 (Real-Time Delivery); NFR-021 (WebSocket Real-Time Updates)

```gherkin
Feature: Notification Processing and Delivery Latency

  Scenario: End-to-end notification processing within latency budget
    Given a signed revocation notification arrives on an ingestion channel
    When the System processes the notification
    Then signature verification, persistence, and alert generation MUST complete within 5 seconds of receipt

  Scenario: WebSocket delivery after processing
    Given a notification has completed processing
    And a user is connected to the notifications WebSocket channel
    When the notification is ready for delivery
    Then the WebSocket message MUST be sent within 1 second of processing completion
    And the bell badge MUST reflect the new notification within one round trip of the delivered message
```

<!-- CHANGED: Added NFR-030 for Direct Mode deployment topology and browser origin (CORS) constraints -->

### NFR-030: Direct Mode Deployment Topology and Browser Origin Constraints

**Description:** The primary documented Direct Mode topology MUST be same-origin: the SPA is served from the same origin (scheme, host, and port) as the Keylime services so the browser's same-origin policy imposes no CORS requirements and client-certificate selection operates natively. Because the System MUST NOT modify Keylime (NFR-003) and upstream Keylime services ship no CORS middleware, cross-origin deployment MUST be supported only where the administrator has arranged CORS support through upstream configuration or fronting infrastructure; where cross-origin requests are blocked by the browser, the frontend MUST surface a clear connectivity error per FR-108. Direct Mode fleet scale SHOULD stay within the polling-fallback target (NFR-009).

**Trace:** Deployment - Offline & Air-Gapped; NFR-003 (Non-Invasive Architecture); NFR-015 (Multiple Deployment Options)

```gherkin
Feature: Direct Mode Deployment Topology

  Scenario: Same-origin deployment
    Given the SPA is served from the same origin as the Keylime services
    When Direct Mode requests the Verifier API
    Then the request MUST be same-origin and MUST NOT require CORS handling

  Scenario: Cross-origin without CORS support fails with a clear error
    Given the SPA origin differs from the Verifier origin
    And the Keylime services provide no CORS headers
    When a Direct Mode request is blocked by the browser
    Then the frontend MUST surface a connectivity error per FR-108
    And the deployment documentation MUST identify same-origin as the supported topology
```

---

## 5. Security Requirements Detail

### SR-001: OIDC/SAML Authentication

**Description:** The System MUST authenticate all users who perform privileged operations (Operator or Admin capabilities) via an external OIDC or SAML identity provider. No local username/password authentication MUST be supported. The System MUST support multiple IdP configurations for federated environments. The System MUST support an anonymous viewer mode controlled by the `anonymous_viewer` setting: when enabled, unauthenticated users are granted the read-only Viewer role; when disabled, the System MUST authenticate all users. Privileged operations MUST require authentication regardless of this setting.

**Trace:** Dashboard Authentication - User Identity

```gherkin
Feature: OIDC/SAML Authentication

  Scenario: Unauthenticated browsing with anonymous viewer mode enabled
    Given the dashboard has anonymous viewer mode enabled
    When a user navigates to the dashboard without a session
    Then the System MUST grant the user the read-only Viewer role
    And the System MUST NOT redirect the user to the identity provider

  Scenario: Privileged action requires authentication
    Given the dashboard has anonymous viewer mode enabled
    When an unauthenticated user attempts an Operator or Admin capability
    Then the System MUST return HTTP 401 Unauthorized
    And the frontend MUST offer the OIDC login flow

  Scenario: Anonymous viewer mode disabled
    Given the dashboard has anonymous viewer mode disabled
    When a user navigates to the dashboard without a session
    Then the System MUST redirect the user to the OIDC provider login page
    And no unauthenticated access to the dashboard MUST be permitted

  Scenario: Authenticate via OIDC provider
    Given the dashboard is configured with an OIDC identity provider
    When a user initiates login and completes authentication at the provider
    Then the user MUST be redirected back to the dashboard with a valid session

  Scenario: OIDC provider unreachable
    Given the OIDC identity provider is unreachable
    When a user attempts to log in
    Then the System MUST display an error "Authentication service unavailable"
    And no privileged access to the dashboard MUST be permitted

  Scenario: Session token expired
    Given the user's session token has expired
    When the user attempts a privileged dashboard action
    Then the System MUST redirect the user to re-authenticate via the IdP
    And the user MUST be returned to their original page after re-authentication
```

<!-- CHANGED: SR-001 amended to add config-gated anonymous viewer mode -- authentication is mandatory for privileged operations and whenever anonymous viewer mode is disabled; unauthenticated access is confined to the read-only Viewer role -->

> **Cockpit Deployment Note:** In Cockpit deployments, PAM-based system login replaces OIDC/SAML authentication. The OIDC flow described above MUST NOT be used when the plugin runs inside Cockpit. Authentication is handled by Cockpit's PAM login screen before the plugin loads. See SR-030, FR-092.

### SR-002: MFA for Admin Role

**Description:** The System MUST require Multi-Factor Authentication for users with the Admin role. MFA MUST be enforced at the identity provider level. The System MUST verify the MFA claim in the OIDC/SAML token before granting Admin privileges.

**Trace:** Dashboard Authentication - User Identity

```gherkin
Feature: MFA for Admin Role

  Scenario: Admin login requires MFA
    Given user "admin@example.com" has the Admin role
    When the user authenticates via the IdP without completing MFA
    Then the System MUST deny Admin-level access
    And the user MUST be granted the lowest applicable role (Viewer) until MFA is completed

  Scenario: Admin with valid MFA claim
    Given user "admin@example.com" has completed MFA at the IdP
    When the OIDC token includes an MFA claim
    Then the System MUST grant full Admin privileges
```

### SR-003: Three-Tier RBAC

**Description:** The System MUST enforce a three-tier RBAC model at the dashboard backend. Since Keylime's built-in authorization has no read-only admin role, the dashboard MUST proxy and restrict operations based on the user's dashboard role. The permissions matrix:

| Operation | Viewer | Operator | Admin |
|-----------|--------|----------|-------|
| View agent fleet, attestation analytics, policies, audit log | Yes | Yes | Yes |
| Export reports (CSV/PDF) | No | Yes | Yes |
| Acknowledge/manage alerts | No | Yes | Yes |
| Reactivate/stop agents | No | Yes | Yes |
| Create/edit/delete policies | No | No | Yes |
| Delete agents from verifier (including the chained Registrar registration removal option, FR-109) | No | No | Yes |
| Manage dashboard users/roles | No | No | Yes |
| Configure alert thresholds | No | No | Yes |
| View/export TPM key material | No | No | Yes |

All write operations to Keylime MUST be blocked at the dashboard proxy layer for non-Admin roles.

**Trace:** Dashboard RBAC - Role Definitions

```gherkin
Feature: Three-Tier RBAC Enforcement

  Scenario: Viewer cannot export reports
    Given the user has the Viewer role
    When the user attempts to export a CSV report
    Then the System MUST return HTTP 403 Forbidden
    And the audit log MUST record the denied access attempt

  Scenario: Operator can acknowledge alerts
    Given the user has the Operator role
    When the user acknowledges an alert
    Then the action MUST succeed

> **Reviewer Note:** Split from original "Operator can acknowledge alerts but not delete agents" which contained two When/Then blocks — a positive and negative test in one scenario. Each scenario MUST test a single outcome for deterministic pass/fail and clear traceability.

  Scenario: Operator cannot delete agents
    Given the user has the Operator role
    When the user attempts to delete an agent
    Then the System MUST return HTTP 403 Forbidden

  Scenario: Admin can manage dashboard users
    Given the user has the Admin role
    When the user creates a new dashboard user with Operator role
    Then the new user MUST be created successfully
```

### SR-004: mTLS for Keylime API Communication

**Description:** The System MUST use mutual TLS (mTLS) for all communication with Keylime Verifier and Registrar APIs. The System MUST present a valid client certificate signed by the Keylime CA. The System MUST verify the server certificate of Keylime components.

**Trace:** Threat Model - Trust Boundaries

```gherkin
Feature: mTLS API Communication

  Scenario: Backend presents client certificate to Verifier
    Given the backend is configured with a valid mTLS client certificate
    When the backend connects to the Verifier API
    Then the connection MUST use mutual TLS authentication
    And the Verifier MUST accept the dashboard's client certificate

  Scenario: Reject connection with invalid server certificate
    Given the Verifier presents a certificate not signed by the trusted CA
    When the backend attempts to connect
    Then the connection MUST be rejected
    And a CRITICAL alert MUST indicate "Verifier certificate validation failed"
```

### SR-005: mTLS Private Key Protection

**Description:** The mTLS private key grants full Keylime admin access. It MUST NEVER be stored on disk in cleartext. Supported storage backends: PKCS#11 HSM, HashiCorp Vault Transit, Kubernetes CSI Secret Store, or encrypted file with passphrase (development only). Rust's `rustls` MUST use a custom `SigningKey` trait for HSM/PKCS#11 offload.

**Trace:** Secret Management - Credential Lifecycle

```gherkin
Feature: mTLS Private Key Protection

  Scenario: Reject startup with cleartext key on disk
    Given the mTLS private key file is present on disk in cleartext (unencrypted PEM)
    When the System starts
    Then the System MUST refuse to start
    And an error MUST indicate "cleartext private key detected — use HSM or Vault"

  Scenario: Graceful handling of HSM unavailability
    Given the System is configured to use PKCS#11 HSM for key storage
    When the HSM device is unreachable at startup
    Then the System MUST refuse to start
    And the error MUST indicate "HSM unreachable — cannot load mTLS key"
```

> **Direct Mode Note:** SR-005 applies to the standard and Cockpit deployments, where the backend holds the private key. In Direct Mode the private key is held in the user's browser/OS keystore and never touches the dashboard — a deviation explicitly scoped and constrained by SR-032 (FR-107).

### SR-006: HSM or Vault-Backed Key Storage

**Description:** The System MUST support HSM (PKCS#11) or HashiCorp Vault Transit as the primary storage backend for the mTLS private key. Kubernetes CSI Secret Store MUST be supported as an alternative. Encrypted file with passphrase MAY be supported for development environments only.

**Trace:** Secret Management - Credential Lifecycle

```gherkin
Feature: Vault-Backed Key Storage

  Scenario: Load private key from HashiCorp Vault
    Given the System is configured to use HashiCorp Vault Transit for key storage
    When the System starts
    Then the mTLS private key MUST be loaded from Vault
    And no key material MUST be written to disk

  Scenario: Vault token expired
    Given the Vault token has expired
    When the System attempts to load the private key
    Then the System MUST refuse to start
    And an error MUST indicate "Vault token expired — renew before starting"
```

### SR-007: TLS Encryption on All Connections

**Description:** The System MUST encrypt all network connections with TLS. No cleartext HTTP, database, or cache connections MUST be permitted. This applies to browser-to-dashboard, dashboard-to-Keylime, dashboard-to-database, and dashboard-to-cache connections.

**Trace:** Transport Security - Encrypted Data Paths

```gherkin
Feature: TLS on All Connections

  Scenario: Reject cleartext HTTP connection
    Given the dashboard is running with TLS enabled
    When a client attempts to connect via HTTP (port 80)
    Then the System MUST redirect to HTTPS or reject the connection
    And no data MUST be served over cleartext HTTP

  Scenario: Database connection uses TLS
    Given the TimescaleDB connection is configured
    When the backend connects to the database
    Then the connection MUST use TLS encryption
```

### SR-008: Browser-to-API TLS 1.3 Minimum

**Description:** The System MUST enforce TLS 1.3 as the minimum protocol version for browser-to-dashboard API connections. TLS 1.2 and earlier MUST be rejected.

**Trace:** Transport Security - Encrypted Data Paths

```gherkin
Feature: TLS 1.3 Minimum for Browser

  Scenario: Accept TLS 1.3 connection
    Given a browser supports TLS 1.3
    When the browser connects to the dashboard
    Then the TLS handshake MUST complete using TLS 1.3

  Scenario: Reject TLS 1.2 connection
    Given a client attempts to connect using TLS 1.2
    When the TLS handshake is initiated
    Then the System MUST reject the connection
```

### SR-009: API-to-Keylime TLS 1.2+ Minimum

**Description:** The System MUST enforce TLS 1.2 or higher for all connections from the dashboard backend to Keylime components. This allows compatibility with Keylime deployments that have not yet upgraded to TLS 1.3.

**Trace:** Transport Security - Encrypted Data Paths

```gherkin
Feature: TLS 1.2+ for Keylime API

  Scenario: Connect to Keylime Verifier with TLS 1.2
    Given the Keylime Verifier supports TLS 1.2 but not TLS 1.3
    When the backend connects to the Verifier
    Then the connection MUST complete using TLS 1.2

  Scenario: Reject SSLv3 or TLS 1.1
    Given a Keylime component offers only TLS 1.1
    When the backend attempts to connect
    Then the connection MUST be rejected
```

### SR-010: Short-Lived JWT Session Tokens

**Description:** The System MUST issue short-lived JWT session tokens with a maximum lifetime of 15 minutes. Refresh tokens MUST be rotated on each use. Stolen refresh tokens MUST be detectable via replay detection.

**Trace:** Dashboard Authentication - User Identity

```gherkin
Feature: Short-Lived Session Tokens

  Scenario: Session token expires after 15 minutes
    Given the user has an active session
    When 15 minutes elapse without token refresh
    Then the session token MUST expire
    And the user MUST be prompted to re-authenticate

  Scenario: Refresh token rotation
    Given the user's access token is about to expire
    When the client uses the refresh token to obtain a new access token
    Then a new refresh token MUST also be issued
    And the previous refresh token MUST be invalidated
```

### SR-011: Server-Side Session Revocation

**Description:** The System MUST support server-side session revocation. Administrators MUST be able to revoke any active user session. Revoked sessions MUST be immediately invalidated regardless of token expiry.

**Trace:** Dashboard Authentication - User Identity

```gherkin
Feature: Server-Side Session Revocation

  Scenario: Admin revokes user session
    Given admin "admin@example.com" views active sessions
    When the admin revokes the session for "operator@example.com"
    Then the operator's session MUST be immediately invalidated
    And the operator's next API request MUST return HTTP 401 Unauthorized

  Scenario: Revoked token cannot be reused
    Given a session token has been revoked
    When the revoked token is presented in an API request
    Then the System MUST reject the request with HTTP 401
```

### SR-012: XSS and Injection Prevention

**Description:** The System MUST implement Content Security Policy (CSP) headers and input sanitization to prevent XSS and injection attacks. All user input MUST be sanitized before rendering. CSP MUST restrict script sources to self only.

**Trace:** Threat Model - Threat Catalog

```gherkin
Feature: XSS and Injection Prevention

  Scenario: CSP headers present on all responses
    Given the dashboard serves an HTTP response
    Then the Content-Security-Policy header MUST be present
    And script-src MUST be restricted to 'self'

  Scenario: Sanitize user input in search
    Given the user enters "<script>alert('xss')</script>" in the search bar
    When the search is submitted
    Then the input MUST be sanitized before processing
    And no script execution MUST occur in the browser
```

### SR-013: Data Minimization

**Description:** The System MUST NEVER cache or store raw TPM quotes, IMA measurement logs, or raw boot event logs. These MUST be passed through from the Keylime API to the UI on demand and discarded. Only attestation results (pass/fail + timestamp) MUST be retained for historical analysis. PoP token hashes MUST NOT be displayed or cached; only session metadata (creation time, expiry, agent UUID) MAY be shown.

**Trace:** Threat Model - Data Classification; Attestation Modes - Comparative View

```gherkin
Feature: Data Minimization

  Scenario: Raw TPM quotes not persisted
    Given the user views the Raw Data tab for agent "a1b2c3d4"
    When the System fetches the TPM quote from the Verifier API
    Then the raw quote data MUST be served directly to the browser
    And the System MUST NOT write the raw quote data to any persistent store

  Scenario: PoP tokens not displayed
    Given a push-mode agent has an active session with a PoP token
    When the user views the agent detail page
    Then only session metadata (creation time, expiry, agent UUID) MUST be displayed
    And the PoP token hash MUST NOT be shown or cached
```

### SR-014: PoP Token Privacy

**Description:** The System MUST NEVER display or cache raw Proof-of-Possession (PoP) tokens. Only session metadata (creation time, expiry, agent UUID) MAY be shown in the UI. This requirement is a specific instance of SR-013 (Data Minimization) applied to push-mode PoP tokens.

> **Reviewer Note:** SR-014 overlaps with SR-013's PoP token scenario. SR-014 is retained as a distinct requirement because PoP token handling is a push-mode-specific security concern that warrants independent traceability. Cross-reference added to clarify the relationship.

**Trace:** Attestation Modes - Comparative View

```gherkin
Feature: PoP Token Privacy

  Scenario: PoP token excluded from API responses
    Given the dashboard API serves push-mode session data
    When the API response is generated
    Then the response MUST NOT include raw PoP token values
    And only session metadata MUST be included
```

### SR-015: Tamper-Evident Audit Log with RFC 3161

**Description:** The System MUST implement tamper-evident hash-chained audit logging with RFC 3161 timestamp anchoring. This is defined in detail in FR-061 and duplicated here as a security requirement to ensure traceability. The hash chain computation and verification MUST be implemented in the repository abstraction layer and enforced identically across all storage backends (TimescaleDB, SQLite, in-memory). No storage backend MAY bypass or weaken the hash chain invariant (NFR-025).

**Trace:** Compliance - Tamper-Evident Audit Logging; Technical Architecture - Repository Abstraction

```gherkin
Feature: Tamper-Evident Audit Log

  Scenario: Audit log entries are hash-chained
    Given the audit log has existing entries
    When a new audit event occurs
    Then the new entry MUST include the SHA-256 hash of the previous entry
    And the chain MUST be verifiable from the root anchor

  Scenario: RFC 3161 timestamp anchoring
    Given the System is configured with an RFC 3161 TSA
    When the audit log chain root is created
    Then the root MUST be anchored with an RFC 3161 timestamp token
    And the timestamp token MUST be verifiable against the TSA certificate

  Scenario: Hash chain enforced on non-production storage backend
    Given the System is running with a SQLite or in-memory storage backend
    When an audit event is recorded
    Then the hash chain MUST be computed identically to the TimescaleDB backend
    And the chain MUST be verifiable using the same verification algorithm
```

### SR-016: SSRF Protection

**Description:** The System MUST protect against Server-Side Request Forgery (SSRF) on webhook URLs. Webhook destinations MUST be validated against an allowlist. RFC 1918 private addresses MUST be blocked unless explicitly allowed. DNS rebinding protection MUST be implemented.

**Trace:** Revocation - Alert Workflow

```gherkin
Feature: SSRF Protection

  Scenario: Block webhook to private IP address
    Given an admin configures a webhook URL pointing to 192.168.1.100
    When the webhook configuration is saved
    Then the System MUST reject the URL with error "RFC 1918 addresses blocked"

  Scenario: Allow webhook to whitelisted destination
    Given "hooks.slack.com" is in the webhook allowlist
    When an admin configures a webhook to "https://hooks.slack.com/services/T00/B00/xxxx"
    Then the webhook configuration MUST be accepted
```

<!-- CHANGED: SR-017 and SR-018 removed — a user with Admin permissions may perform any operation without a second approval -->
### ~~SR-017: Two-Person Approval for Policy Changes~~ (Removed)

**Status:** Removed. The two-person approval workflow for policy changes is no longer required. A user with Admin permissions (SR-003, SR-021) MAY draft, approve, and apply policy changes without a second approval. All applied changes MUST still be recorded in the tamper-evident audit log (FR-042, SR-015).

### ~~SR-018: Drafter Cannot Self-Approve~~ (Removed)

**Status:** Removed. The drafter-approver separation of duties is no longer required. An Admin MAY approve their own policy changes. Policy write operations remain restricted to the Admin role via RBAC (SR-003) and proxy-layer write blocking (SR-021), and every applied change MUST be recorded in the audit log (FR-042).

### SR-019: Multi-Tenancy Isolation

**Description:** The System MUST enforce strict multi-tenancy isolation. Cross-tenant data MUST NEVER be mixed or accessible. Each tenant MUST have isolated data stores, separate RBAC, and independent configuration.

**Trace:** Dashboard RBAC - Multi-Tenancy

```gherkin
Feature: Multi-Tenancy Isolation

  Scenario: Cross-tenant data access blocked
    Given Tenant A has agent "agent-001" and Tenant B has agent "agent-002"
    When a user authenticated to Tenant A requests agent "agent-002"
    Then the System MUST return HTTP 404 Not Found
    And no data from Tenant B MUST be included in the response

  Scenario: Tenant isolation in search results
    Given Tenant A has 100 agents and Tenant B has 50 agents
    When a Tenant A user performs a global search
    Then search results MUST only include Tenant A's 100 agents
```

### SR-020: Data Classification

**Description:** The System MUST enforce the following data classification and protection requirements:

| Data Type | Classification | Storage Policy | Protection |
|-----------|---------------|----------------|------------|
| mTLS private key | SECRET | Never on disk | HSM or Vault only |
| EK/AK public keys | CONFIDENTIAL | Cache only (TTL) | Encrypt at rest |
| TPM quotes | CONFIDENTIAL | Do not cache | Pass-through only |
| IMA policy content | CONFIDENTIAL | Cache with TTL | Encrypt at rest |
| Agent IPs/UUIDs | INTERNAL | TimeSeries DB | Encrypt at rest |
| Attestation results | INTERNAL | TimeSeries DB | Encrypt at rest |
| Dashboard audit log | CONFIDENTIAL | Append-only store | Hash-chained, signed |
| Dashboard credentials | SECRET | Never persisted | OIDC session tokens |

**Trace:** Threat Model - Data Classification

```gherkin
Feature: Data Classification Enforcement

  Scenario: SECRET data never written to disk
    Given the mTLS private key is classified as SECRET
    When the System operates normally
    Then the private key MUST NOT exist on disk in any form (cleartext or encrypted)
    And the key MUST be loaded exclusively from HSM or Vault

  Scenario: CONFIDENTIAL data encrypted at rest
    Given EK/AK public keys are classified as CONFIDENTIAL
    When the System caches public key data in Redis
    Then the cached data MUST be encrypted at rest
    And the cache entry MUST have a TTL configured
```

### SR-021: Write Operations Blocked for Non-Admin

**Description:** The System MUST block all write operations to Keylime APIs at the dashboard proxy layer for non-Admin roles. This provides defense-in-depth beyond RBAC role checks.

**Trace:** Dashboard RBAC - Role Definitions

```gherkin
Feature: Write Operation Blocking

  Scenario: Operator write request blocked at proxy
    Given the user has the Operator role
    When the user sends a POST request to create a policy (bypassing UI)
    Then the dashboard proxy MUST block the request before it reaches the Keylime API
    And the System MUST return HTTP 403 Forbidden
    And the blocked attempt MUST be logged in the audit log
```

### SR-022: mTLS Sidecar Option

**Description:** The System MAY support an mTLS sidecar (Envoy or Ghostunnel) as an alternative to application-level mTLS. This allows deployments where certificate management is handled by the service mesh.

**Trace:** Transport Security - mTLS Sidecar Option

```gherkin
Feature: mTLS Sidecar Support

  Scenario: Delegate mTLS to Envoy sidecar
    Given the System is deployed with an Envoy sidecar handling mTLS
    When the backend communicates with the Keylime Verifier
    Then the Envoy sidecar SHOULD terminate the mTLS connection
    And the backend SHOULD communicate with Envoy over localhost
```

### SR-023: No Unsafe Rust Code

**Description:** The dashboard Rust crate MUST use `#![forbid(unsafe_code)]` to prevent unsafe Rust code blocks. This eliminates entire classes of memory safety vulnerabilities.

**Trace:** Technical Architecture - Why Rust

```gherkin
Feature: No Unsafe Rust Code

  Scenario: Build fails on unsafe code
    Given the dashboard crate has #![forbid(unsafe_code)] at the crate root
    When a developer adds an unsafe block to the crate
    Then the Rust compiler MUST reject the build with error "unsafe code is forbidden"
```

### SR-024: Signed Cache Entries

**Description:** The System MUST sign cache entries and enforce TTLs to mitigate cache poisoning attacks. Cache entries MUST be validated before use.

**Trace:** Threat Model - Threat Catalog

```gherkin
Feature: Signed Cache Entries

  Scenario: Detect poisoned cache entry
    Given agent data is cached with an HMAC signature
    When a cache entry is modified externally (cache poisoning attempt)
    Then the System MUST detect the signature mismatch
    And the System MUST discard the poisoned entry and fetch fresh data from the API
    And a CRITICAL alert MUST be raised indicating "cache integrity violation"
```

### SR-025: TPM Identity Change Detection

**Description:** The System MUST alert on TPM identity changes during agent re-registration. CRITICAL alerts MUST fire when: TPM key changes on re-registration, or EK certificate mismatches on re-registration. WARNING alerts MUST fire when: regcount exceeds 3, or re-registration occurs from a different IP. TPM identity keys SHOULD be immutable; any change indicates potential compromise.

**Trace:** Security Audit - Identity Verification Events

```gherkin
Feature: TPM Identity Change Detection

  Scenario: Detect TPM key change on re-registration
    Given agent "agent-042" is registered with EK certificate "cert-A"
    When agent "agent-042" re-registers with a different EK certificate "cert-B"
    Then the System MUST raise a CRITICAL alert
    And the alert message MUST indicate "EK cert mismatch on re-registration"
    And the audit log MUST record both the previous and new certificate identifiers

  Scenario: Warn on high re-registration count
    Given agent "agent-042" has a registration count of 4
    When the System evaluates identity events
    Then the System MUST raise a WARNING alert indicating "high regcount (>3)"
```

### SR-026: Audit Log Retention

**Description:** The System MUST retain audit log entries for a minimum of 1 year to meet compliance requirements. Retention period MUST be configurable. Archived logs MUST remain tamper-evident and verifiable.

**Trace:** Compliance - Tamper-Evident Audit Logging

```gherkin
Feature: Audit Log Retention

  Scenario: Audit log retained for minimum period
    Given the retention policy is set to 1 year
    When audit log entries are older than 1 year
    Then the System MUST archive the entries but NOT delete them automatically
    And archived entries MUST remain verifiable via hash chain validation

  Scenario: Prevent premature log deletion
    Given an administrator attempts to delete audit log entries less than 1 year old
    When the deletion request is submitted
    Then the System MUST reject the request with "retention policy violation"
```

<!-- CHANGED: SR-027 removed — emergency bypass existed solely to skip the removed two-person approval workflow -->
### ~~SR-027: Emergency Bypass with Break-Glass Audit~~ (Removed)

**Status:** Removed. The emergency bypass mechanism existed solely to skip the two-person approval workflow, which has been removed (FR-039, SR-017, SR-018). A user with Admin permissions MAY apply policy changes directly; each applied change MUST still be recorded in the tamper-evident audit log (FR-042, SR-015).

### SR-028: Configurable Idle Session Timeout

**Description:** The System MUST enforce a configurable idle session timeout. Sessions inactive beyond the timeout period MUST be automatically terminated. The default idle timeout MUST be 30 minutes.

**Trace:** Dashboard Authentication - User Identity

```gherkin
Feature: Idle Session Timeout

  Scenario: Session terminated after idle timeout
    Given the idle session timeout is configured at 30 minutes
    When the user has been inactive for 31 minutes
    Then the session MUST be automatically terminated
    And the user MUST be redirected to the login page on their next action

  Scenario: Activity resets idle timer
    Given the idle session timeout is 30 minutes
    When the user performs an action at the 25-minute mark
    Then the idle timer MUST reset to 0
    And the session MUST remain active for another 30 minutes of inactivity
```

### SR-029: Rate Limiting on Session Creation

**Description:** The System MUST enforce rate limiting on the dashboard session creation endpoint to prevent brute-force attacks on authentication. Failed login attempts MUST be rate-limited per source IP.

**Trace:** Attestation Modes - Comparative View

```gherkin
Feature: Session Creation Rate Limiting

  Scenario: Rate limit exceeded on login attempts
    Given the rate limit for session creation is 10 attempts per minute per IP
    When a client sends the 11th login request within one minute from the same IP
    Then the System MUST return HTTP 429 Too Many Requests
    And the response MUST include a Retry-After header

  Scenario: Successful login after cooldown
    Given a client was rate-limited on login attempts
    When the Retry-After period elapses
    Then the client MUST be able to attempt login again
```

### SR-030: PAM Authentication Replaces OIDC/JWT in Cockpit Deployment Mode

**Description:** In Cockpit deployments, the System MUST authenticate users via PAM (Pluggable Authentication Modules) through Cockpit's login screen. The OIDC/SAML authentication flow (SR-001) and JWT session management (SR-010) MUST NOT be used in Cockpit mode. Cockpit's `cockpit-bridge` runs as the authenticated system user; the backend MUST derive the user identity from the system-level authentication context provided by the bridge. The backend MUST map system user identity (username and group membership) to RBAC roles (SR-003) using a configurable role mapping. MFA requirements (SR-002) MUST be enforced at the PAM level (e.g., via `pam_google_authenticator` or SSSD with IdP-backed MFA) rather than via OIDC claims. Session lifetime MUST be governed by the Cockpit session — the backend MUST NOT issue or validate JWTs for Cockpit-originated requests.

**Trace:** Cockpit Plugin - Authentication; SR-001 (OIDC/SAML); SR-002 (MFA); SR-003 (RBAC); SR-010 (JWT); FR-092 (PAM Authentication)

```gherkin
Feature: PAM Authentication in Cockpit Mode

  Scenario: Backend authenticates Cockpit requests via system user
    Given the cockpit-keylime plugin sends a request via cockpit.http()
    And cockpit-bridge is running as system user "secops-operator"
    When the backend receives the proxied request
    Then the backend MUST identify the user as "secops-operator" from the bridge context
    And the backend MUST NOT require a JWT Bearer token in the Authorization header

  Scenario: RBAC role derived from system groups
    Given system user "secops-operator" belongs to groups: keylime-operator, wheel
    And the role mapping is configured as:
      | System Group      | Dashboard Role |
      | keylime-admin     | Admin          |
      | keylime-operator  | Operator       |
      | keylime-viewer    | Viewer         |
    When the backend resolves the role for "secops-operator"
    Then the user MUST receive the Operator role
    And RBAC enforcement (SR-003) MUST apply based on the Operator permission set

  Scenario: MFA enforced at PAM level
    Given the system PAM configuration requires MFA for all logins
    When the user attempts to log into Cockpit without completing MFA
    Then PAM MUST reject the authentication attempt
    And the user MUST NOT be able to access any Cockpit plugin, including cockpit-keylime

  Scenario: No JWT issued for Cockpit requests
    Given the cockpit-keylime plugin is communicating with the backend
    When the backend processes a Cockpit-originated request
    Then the backend MUST NOT issue a JWT access token
    And the backend MUST NOT validate a JWT Bearer token
    And session state MUST be derived from the Cockpit session, not from a JWT claim
```

<!-- CHANGED: Added SR-031 for Keylime notification signature verification on ingestion — without this gate, any network-reachable party could inject forged revocation events into the Dashboard via the ZeroMQ channel or the webhook receiver -->

### SR-031: Keylime Notification Signature Verification on Ingestion

**Description:** The System MUST verify the RSA signature of every ingested Keylime notification before trusting its contents. For each notification envelope (`{"msg": ..., "signature": ...}`) received on any ingestion channel (ZeroMQ per NFR-006, webhook receiver per FR-097), the backend MUST validate the signature over `msg` using the configured revocation certificate public key before persisting the notification as trusted (FR-096), updating agent status (NFR-006), or generating alerts (FR-098). Notifications with an invalid signature or an empty signature field MUST be rejected: they MUST NOT trigger alert generation or agent state updates, they MUST be recorded in the audit log as a CRITICAL security event (FR-042), and they SHOULD be retained in a quarantine store for forensic analysis. A configuration option MAY allow accepting unsigned notifications for development environments; it MUST default to disabled. The revocation certificate MUST be configurable by administrators and MUST NOT be exposed through any API response.

**Trace:** Revocation - Notification Channels; FR-042 (Audit Event Log); FR-096 (Ingestion); FR-097 (Webhook Receiver); NFR-006 (Event-Driven Ingestion)

```gherkin
Feature: Keylime Notification Signature Verification

  Scenario: Validly signed notification is processed
    Given the revocation certificate is configured
    And a notification arrives with a valid RSA signature over its msg payload
    When the backend verifies the signature
    Then the notification MUST be processed, persisted, and eligible for alert generation

  Scenario: Tampered notification payload is rejected
    Given a notification arrives whose msg payload does not match its signature
    When the backend verifies the signature
    Then the notification MUST NOT generate an alert or update agent state
    And a CRITICAL audit event MUST be recorded
    And the notification MUST be retained in the quarantine store

  Scenario: Unsigned notification is rejected
    Given a notification arrives with an empty signature field
    And unsigned acceptance is disabled (default)
    When the backend verifies the signature
    Then the notification MUST be rejected and audited as a CRITICAL security event
    And no alert MUST be generated from the notification

  Scenario: Development mode allows unsigned notifications
    Given unsigned acceptance is explicitly enabled for a development deployment
    When an unsigned notification arrives
    Then the notification MUST be processed but marked as unverified in the persisted record
    And the System MUST indicate in deployment configuration validation that this mode MUST NOT be used in production
```

**Implementation Notes:** Keylime signs each revocation notification with the per-agent `revocation_key` supplied at enrollment; the signature is empty when no key was provided. The verification certificate is the corresponding public key material (the revocation certificate). Keylime itself exposes the same consumer-side pattern in `revocation_notifier.process_revocation()`, which validates the signature with the revocation certificate before invoking the consumer callback.

<!-- CHANGED: Added SR-032 scoping the Direct Mode deviation from SR-005 — browser-held mTLS client key, Keylime client-certificate authorization as the sole access-control boundary -->

### SR-032: Direct Mode Browser-Held mTLS Client Key — Scoped SR-005 Deviation

**Description:** In Direct Mode, SR-005 (server-side mTLS private key protection) is superseded by a scoped deviation: the Verifier client private key MUST exist only in the user's browser/OS keystore and be presented by the browser directly against the Keylime services, without any intermediate proxy (FR-107). Direct Mode MUST be production-only and restricted to real Keylime endpoints (FR-102). The Keylime services' own client-certificate authorization MUST be treated as the sole access-control boundary: dashboard authentication (SR-001), MFA (SR-002), RBAC (SR-003), and JWT sessions (SR-010, SR-011) MUST NOT be available. Deployments MUST document the accepted risk — workstation-held key material is weaker than HSM/Vault-backed storage (SR-006) — and the mode SHOULD be confined to single-administrator, controlled environments such as air-gapped deployments (NFR-012).

**Trace:** Secret Management - Credential Lifecycle; SR-004 (mTLS for Keylime API Communication); SR-005 (mTLS Private Key Protection); SR-006 (HSM or Vault-Backed Key Storage); FR-102, FR-107

```gherkin
Feature: Direct Mode Browser-Held Client Key

  Scenario: Key material never touches the dashboard
    Given Direct Mode is active
    When the user authenticates to the Verifier
    Then the client certificate and private key MUST be provided by the browser or OS keystore
    And they MUST never be uploaded to, stored by, or transmitted through any dashboard component

  Scenario: No dashboard authentication surfaces in Direct Mode
    Given Direct Mode is active
    When the user opens the Settings page or any view
    Then OIDC, RBAC, and JWT session surfaces MUST NOT be offered
    And access control MUST be enforced solely by the Keylime services' client-certificate authorization

  Scenario: Production-only constraint
    Given the environment segmented control (FR-074) is active
    When Direct Mode is selected
    Then only real Keylime endpoints MUST be configured and no mock data sources MUST be reachable
```

---

## 6. Implementation Phasing

As defined in the source presentation, the implementation follows three phases:

**Phase 1 — Secure Foundation:** Agent fleet list, agent state monitoring, OIDC/SAML authentication, three-tier RBAC, tamper-evident audit log, mTLS to Keylime APIs. *Exit criteria: all privileged API access authenticated, anonymous access (when enabled) confined to read-only Viewer capabilities (SR-001), RBAC enforced on every endpoint, audit log captures all actions, mTLS key never on disk in cleartext, threat model reviewed, penetration test passed.*

**Phase 2 — Operations:** Attestation analytics, policy management UI, certificate monitoring, alert notifications, push mode (v3 API) support, SIEM integration, WebSocket updates, SSRF-validated webhooks, Prometheus metrics endpoint.

**Phase 3 — Enterprise Scale:** Multi-tenancy, compliance reports (NIST, PCI DSS, SOC 2, FedRAMP), incident response integration (ServiceNow, Jira, PagerDuty), HA deployment, air-gapped packaging, multi-cluster support, WCAG 2.1 AA accessibility.

**Cockpit Plugin Deployment:** The Cockpit plugin (`cockpit-keylime`) is an alternative frontend deployment target introduced in Phase 2 alongside the standalone SPA. It provides the same monitoring capabilities within the Cockpit system administration environment (FR-088 through FR-094, NFR-026 through NFR-028, SR-030). The backend API remains unchanged across both deployment models.

<!-- CHANGED: Added phase mapping for notification ingestion requirements FR-096 through FR-101, NFR-029, and SR-031 -->

**Notification Ingestion Requirements:** FR-096 through FR-101, NFR-029, and SR-031 extend the Phase 2 "alert notifications" scope: signature-verified ingestion (SR-031, FR-096, FR-097), alert alignment with Keylime notifications (FR-098), surfacing and real-time delivery (FR-099, FR-100), and reconciliation-based external-deletion detection (FR-101, building on the NFR-020 sweep). FR-115 extends the same scope with the unified generation rules that make polling observations, thresholds, and domain conditions produce alerts under the same deduplication semantics as notifications.

<!-- CHANGED: Added phase mapping for Direct Mode requirements FR-102 through FR-108, NFR-030, and SR-032 -->

**Direct Mode:** FR-102 through FR-108, NFR-030, and SR-032 introduce a third operating mode (after the standard backend mode and the Cockpit plugin mode) in which the frontend connects directly to the Keylime Verifier/Registrar without the dashboard backend. It is targeted at Phase 3 alongside air-gapped packaging, where its controlled-environment security posture (SR-032, NFR-012) and zero-footprint deployment (NFR-013, NFR-015) align. The mode reuses the Phase 1 fleet and agent-detail views, the Phase 2 Settings surfaces (FR-072, FR-074), and the client-side KPI fallback computation; backend persistence, ingestion, and integration features are gated off (FR-106).

<!-- CHANGED: Added phase mapping for FR-109 (chained delete) -->

**Chained Delete:** FR-109 extends the Phase 1 agent delete action (FR-019, FR-016) with an optional Registrar registration removal step in the delete confirmation dialog; its Direct Mode variant lands with FR-105 in Phase 3. It introduces no new screens — only a confirmation-dialog option, a backend chaining step in the delete action handler, and a warning-with-retry surface for Registrar deletion failures.

<!-- CHANGED: Added phase mapping for FR-111 and FR-112 (paginated failure categorization list) -->

**Paginated Failure List:** FR-111 and FR-112 extend the Phase 2 "attestation analytics" scope: the failure categorization list on the Attestations view moves from an unbounded list to a paginated list with an entries-per-page selector, and the failure list endpoint gains server-side `page`/`page_size` parameters. They introduce no new screens — pagination controls on the existing Attestation Analytics view and pagination parameters on the existing `GET /api/attestations/failures` endpoint — and are motivated by Attestations page load time growing with the total failure count.

<!-- CHANGED: Added phase mapping for FR-113 ("Show All" attestations reset control) -->

**Show All Attestations Reset:** FR-113 extends the Phase 2 "attestation analytics" scope (FR-110) with an explicit "Show All" button on the existing Attestation Analytics view that clears the Failed/Timed Out result filter and restores all attestation categories in the graphs. It introduces no new screens and no new backend endpoints — clearing the filter returns the failure list to the unfiltered paginated request of FR-112 — and it complements, rather than replaces, the FR-110 card-toggle clear behaviour.

<!-- CHANGED: Added phase mapping for FR-114 (unified Failures list) -->

**Unified Failures List:** FR-114 extends the Phase 2 "attestation analytics" scope (FR-024, FR-025, FR-110 through FR-113): the two parallel failure lists on the Attestations view — the FR-025 failure categorization list and the unbounded FR-087 stored-records list — are consolidated into a single paginated "Failures" list served solely by `GET /api/attestations/failures` (FR-112), superseding FR-024's "top failing agents" ranked list with newest-first chronological ordering. It introduces no new screens, endpoints, item fields, or backend services — `GET /api/attestations` is deprecated as an Attestations-view data source but remains available for other consumers — and is motivated by Attestations page load time scaling linearly with the total failure count via the unbounded second list.

<!-- CHANGED: Added phase mapping for FR-117 and FR-118 (paginated Alert Center list) -->

**Paginated Alert Center List:** FR-117 and FR-118 extend the Phase 2 "alert notifications" scope: the alert list on the Alert Center view moves from an unbounded list to a paginated list with an entries-per-page selector, and the alert list endpoint gains server-side `page`/`page_size` parameters, mirroring the Attestation Analytics pagination scheme (FR-111, FR-112). They introduce no new screens — pagination controls on the existing Alert Center view and pagination parameters on the existing `GET /api/alerts` endpoint — and are motivated by Alert Center page load time growing with the total alert count.

<!-- CHANGED: Added phase mapping for FR-119 (fleet source reconciliation) and FR-120 (registration drift detection) -->

**Agent Fleet Source Reconciliation:** FR-119 extends the Phase 1 "agent fleet list" scope (FR-012 through FR-015): the fleet list and global search union the Verifier and Registrar agent UUID lists, tag each row's source, and surface Registrar-only agents as unmanaged registrations behind an off-by-default filter chip. It introduces no new screens — an unmanaged state/badge and one filter chip on the existing Agent Fleet view, plus a `source` filter on the existing `GET /api/agents` and `GET /api/agents/search` endpoints — and reuses the existing read-only Registrar agent list, so no Keylime change is required (NFR-003). FR-120 extends the Phase 2 "alert notifications" scope alongside FR-101: the same NFR-020 reconciliation sweep reports one-source UUIDs as info-level notifications plus audit entries, never as critical alerts.

<!-- CHANGED: Added phase mapping for FR-121 and FR-122 (paginated correlated incident list) -->

**Paginated Correlated Incident List:** FR-121 and FR-122 extend the Phase 2 "attestation analytics" scope (FR-026 through FR-028): the correlated incident list on the Attestations view moves from an unbounded list to a paginated list with an entries-per-page selector, and the incident list endpoint gains server-side `page`/`page_size` parameters, mirroring the Attestation Analytics pagination schemes for failures (FR-111, FR-112) and alerts (FR-117, FR-118). They introduce no new screens — pagination controls on the existing Attestation Analytics view/incident list and pagination parameters on the existing `GET /api/attestations/incidents` endpoint — and are motivated by Attestations page load time growing with the total incident count.

<!-- CHANGED: Added phase mapping for FR-123 (differentiated alarm color palette) -->

**Differentiated Alarm Color Palette:** FR-123 extends the Phase 2 "alert notifications" and "attestation analytics" scope: alert types move from uniform red to distinct hues spanning red (attestation_failure only), orange (pcr_change, threshold_breach), brown (policy_violation, cert_expiry, rate_limit, clock_skew), and black/grey (service_down, agent_unresponsive) with light/dark theme tokens, WCAG 2.1 AA contrast, and severity modulation (solid/warning-ghost). It introduces no new screens or endpoints — only CSS variable tokens in `index.css` and `StatusBadge.tsx`, plus pie-chart/topology/KPI color sourcing from the palette — and is motivated by operator inability to distinguish Service Down from Attestation Failure when all alarms are red.

<!-- CHANGED: Added phase mapping for FR-124 (bulk notification selection and mark-as-read) -->

**Bulk Notification Selection and Mark-as-Read:** FR-124 extends the Phase 2 "alert notifications" scope (FR-009, FR-100): the notification panel gains per-row checkboxes, a tri-state header select-all, and a bulk action bar, and the backend gains `PUT /api/alerts/notifications/read` handling both explicit `ids` and filter-scoped `all:true` bulk updates. It introduces no new screens — only selection controls and one bulk endpoint on the existing notification surface — and is motivated by operators needing to clear 48+ unread notifications without per-row clicks.

**Trace:** Implementation Roadmap

---

## 7. Software Design Description Cross-Reference

> **Migrated:** 2026-04-15 — Implementation Refinements (IR-001 through IR-013) have been migrated to the companion Software Design Description (SDD) document, following the IEEE 1016 standard separation between requirements (*what*) and design (*how*).

The design details that realize these requirements -- including component decomposition, data models, API contracts, state machines, algorithms, and deployment configuration -- are documented in the companion SDD:

**Document:** [`spec/SDD-Keylime-Monitoring-Tool.md`](SDD-Keylime-Monitoring-Tool.md)

**SDD Viewpoint Mapping:**

| Former IR | SDD Section | SDD Viewpoint |
|-----------|-------------|---------------|
| IR-001: API Response Envelope | 3.4.1 | Interface View |
| IR-002: Paginated Response Format | 3.4.2 | Interface View |
| IR-003: WebSocket Endpoint | 3.4.4 | Interface View |
| IR-004: Agent Data Model | 3.3.2 | Logical View |
| IR-005: Pipeline Stage Enumeration | 3.3.6 | Logical View |
| IR-006: Failure Correlation Types | 3.3.6 | Logical View |
| IR-007: Notification Channels | 3.3.9 | Logical View |
| IR-008: Alert Lifecycle State Machine | 3.6.2 | State Dynamics View |
| IR-009: Certificate Expiry Derivation | 3.3.5 | Logical View |
| IR-010: Timeline Distribution Algorithm | 3.7.1 | Algorithm View |
| IR-011: Frontend RBAC Enforcement | 5.1 | Security Overlay |
| IR-012: Visualization Settings | 3.8.2 | Resource View |
| IR-013: KPI Fallback Computation | 3.7.2 | Algorithm View |
| IR-014: Runtime Connection Configuration | 3.3.1, 3.4.3, 3.8.1 | Logical / Interface / Resource View |
| IR-015: mTLS Certificate Configuration | 3.4.3, 3.8.1 | Interface / Resource View |
| IR-016: TOML Config Persistence | 3.8.1 | Resource View |
| IR-017: Sidebar Visibility Toggle | 3.2.2 | Composition View |
| IR-018: Backend Health Probes | 3.7.3 | Algorithm View |
| IR-019: Repository Abstraction Layer | 3.3.11 | Logical View |
| IR-020: Background Attestation Recording | 3.5.4 | Interaction View |
| IR-021: Cockpit Context View | 3.1.3 | Context View |
| IR-022: Cockpit Plugin Composition | 3.2.4 | Composition View |
| IR-023: Cockpit Bridge Interface Contracts | 3.4.6 | Interface View |
| IR-024: Bootstrap OIDC Role Mapping | 3.5.3 | Interaction View |
| IR-025: Anonymous Viewer Access | 3.5.3 | Interaction View |

<!-- CHANGED: Added IR-020 for background attestation recording -->
<!-- CHANGED: Added IR-021 through IR-023 for Cockpit plugin deployment model -->
<!-- CHANGED: Added IR-024 for bootstrap OIDC role mapping (Admin by default with MFA, Viewer fallback, Operator deferred) -->
<!-- CHANGED: Added IR-025 for config-gated anonymous viewer access (unauthenticated requests receive read-only Viewer) -->

The SDD also includes a full SRS traceability matrix (Section 6) mapping every implemented requirement to its corresponding design element.
