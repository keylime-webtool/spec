# Software Design Description: Keylime Monitoring Dashboard

* **Companion SRS:** `spec/SRS-Keylime-Monitoring-Tool.md`
* **Standard:** IEEE 1016-2009 (ISO/IEC/IEEE 42010 compatible)
* **Initial Date:** 2026-04-15
* **Methodology:** Spec-Driven Development (SDD)

---

## 1. Introduction

### 1.1 Purpose

This Software Design Description (SDD) documents the *how* of the Keylime Monitoring Dashboard. It complements the SRS (which documents the *what*) by describing the architectural decisions, component decomposition, data models, API contracts, interaction patterns, state machines, algorithms, and deployment topology that realize the SRS requirements.

### 1.2 Scope

The SDD covers the full system: a React.js + TypeScript single-page application frontend, a Rust (Axum) asynchronous backend, and their integration with Keylime Verifier/Registrar APIs, TimescaleDB, and Redis. An alternative Cockpit plugin frontend (`cockpit-keylime`) — built with React + PatternFly 6 + esbuild — is also covered as a parallel deployment option running inside Cockpit (:9090) via cockpit-bridge. Both frontends share the same backend API; the SDD documents both deployment architectures.

### 1.3 Definitions

| Term | Definition |
|------|-----------|
| SPA | Single Page Application |
| mTLS | Mutual Transport Layer Security |
| OIDC | OpenID Connect |
| RBAC | Role-Based Access Control |
| KPI | Key Performance Indicator |
| TPM | Trusted Platform Module |
| PCR | Platform Configuration Register |
| IMA | Integrity Measurement Architecture |
| SRS | Software Requirements Specification |
| SDD | Software Design Description |
| Cockpit | Linux system administration web console (cockpit-project.org) |
| cockpit-bridge | Server-side process that proxies HTTP/WebSocket between Cockpit shell and backend services |
| PAM | Pluggable Authentication Modules — Linux modular authentication framework |
| PatternFly | Red Hat's open-source design system and component library for enterprise web applications |
| RPM | RPM Package Manager — Linux package format used by RHEL, CentOS, Fedora |

### 1.4 Design Stakeholders and Concerns

| Stakeholder | Concern |
|-------------|---------|
| Backend Developer | Component decomposition, API contracts, data flow, error handling |
| Frontend Developer | UI component hierarchy, state management, API integration |
| Security Architect | Trust boundaries, authentication flow, mTLS topology, RBAC enforcement |
| DevOps Engineer | Deployment topology, configuration, container images, health checks |
| QA Engineer | Testable interfaces, state machines, deterministic algorithms |

### 1.5 SRS Cross-Reference

This SDD traces design elements to the SRS via `(FR-nnn)`, `(NFR-nnn)`, and `(SR-nnn)` references. Every SRS requirement with an implementation MUST be traceable to at least one design element in this document.

---

## 2. Design Viewpoints

This SDD uses the following IEEE 1016 viewpoints:

| Viewpoint | Section | Purpose |
|-----------|---------|---------|
| Context | 3.1 | System boundaries and external interfaces |
| Composition | 3.2 | Major components and their responsibilities |
| Logical | 3.3 | Data models, type hierarchies, domain entities |
| Interface | 3.4 | API contracts, response formats, WebSocket protocol |
| Interaction | 3.5 | Component communication, data flow sequences |
| State Dynamics | 3.6 | State machines, lifecycle transitions |
| Algorithm | 3.7 | Key algorithms and computation strategies |
| Resource | 3.8 | Deployment topology, infrastructure, configuration |

---

## 3. Design Views

### 3.1 Context View

#### 3.1.1 System Boundary

```text
                           +---------------------------+
                           |   Identity Provider       |
                           |   (OIDC/SAML)             |
                           +------------+--------------+
                                        |
                                        | OIDC flow (SR-001)
                                        v
+----------------+    TLS 1.3     +-----+-------+    mTLS      +-----------------+
|   Browser      | <-----------> |   Backend    | <----------> | Keylime         |
|   (React SPA)  |   (SR-008)    |   (Rust/Axum)|  (SR-004)    | Verifier API v2 |
+----------------+               +------+-------+              +-----------------+
       |                                |
       | WebSocket (NFR-021)            | mTLS (SR-009)
       |                                v
       +-----------------------------+ +-----------------+
                                     | | Keylime         |
                                     | | Registrar API   |
              +----------+          | +-----------------+
              |TimescaleDB| <-------+
              +----------+          |
              +----------+          |
              |  Redis   | <--------+
              +----------+
```

#### 3.1.2 External Interfaces

| Interface | Protocol | Authentication | SRS Trace |
|-----------|----------|---------------|-----------|
| Keylime Verifier API | HTTPS (mTLS) | Client certificate | SR-004, NFR-002 |
| Keylime Registrar API | HTTPS (mTLS) | Client certificate | SR-004, NFR-002 |
| Identity Provider | HTTPS | OIDC Authorization Code | SR-001 |
| Browser | HTTPS (TLS 1.3) | JWT Bearer token | SR-008, SR-010 |
| WebSocket | WSS | JWT query parameter | NFR-021 |
| TimescaleDB | TCP | Connection string | NFR-005 |
| Redis | TCP | Connection string | NFR-019 |
| SIEM (Syslog/Splunk/ECS) | TCP/HTTPS | API token | FR-063 |

#### 3.1.3 Cockpit Deployment Context View

When deployed as a Cockpit plugin, the system boundary shifts: the browser communicates with Cockpit (:9090), and cockpit-bridge proxies all requests to the backend. The backend API remains unchanged.

```text
                                +---------------------------+
                                |   PAM (System Login)      |
                                +------------+--------------+
                                             |
                                             | PAM auth (SR-030)
                                             v
+----------------+    TLS 1.3     +---------+---------+
|   Browser      | <-----------> |   Cockpit (:9090)  |
|   (Plugin      |   (SR-008)    |   cockpit-ws       |
|    iframe)     |               +----+----------+----+
+----------------+                    |          |
                                      |          |
                      cockpit.http()  |          |  websocket-stream1
                      (FR-089)        |          |  (FR-090)
                                      v          v
                               +------+----------+------+    mTLS      +-----------------+
                               |   cockpit-bridge       | <----------> | Keylime         |
                               |   (server-side proxy)  |  (SR-004)    | Verifier API v2 |
                               +-----------+------------+              +-----------------+
                                           |
                                           | mTLS (SR-009)
                                           v
                                    +-----------------+
                                    | Keylime         |
                                    | Registrar API   |
                                    +-----------------+
```

**Key Differences from Standalone SPA (3.1.1):**

| Aspect | Standalone SPA | Cockpit Plugin |
|--------|---------------|----------------|
| Browser → Backend | Direct TLS 1.3 + JWT Bearer | Cockpit (:9090) → cockpit-bridge proxy |
| Authentication | OIDC/SAML → JWT (SR-001) | PAM system login (SR-030) |
| mTLS to Keylime | Backend reads certs from disk | cockpit-bridge reads certs via tls options (FR-091) |
| WebSocket | Direct WSS + JWT query param | websocket-stream1 raw channel (FR-090) |
| Frontend routing | React Router (hash/history) | cockpit.location (hash-based) |
| Theme control | Per-app toggle (FR-008) | OS-level via Cockpit (NFR-026) |

**Cockpit External Interfaces:**

| Interface | Protocol | Authentication | SRS Trace |
|-----------|----------|---------------|-----------|
| Browser → Cockpit | HTTPS (TLS 1.3) | PAM session cookie | SR-008, SR-030 |
| cockpit-bridge → Backend REST | HTTP/HTTPS (mTLS) | System user identity | FR-089, FR-091 |
| cockpit-bridge → Backend WebSocket | WS/WSS (mTLS) | System user identity | FR-090, FR-091 |

**Trace:** SRS FR-088, FR-089, FR-090, FR-091, FR-092, SR-030

<!-- CHANGED: Added Direct Mode context view for FR-102 through FR-108, NFR-030, and SR-032 -->

#### 3.1.4 Direct Mode Context View

In Direct Mode the system boundary collapses to the browser: the SPA talks **directly** to the Keylime Verifier and Registrar APIs, and neither the dashboard backend nor any other intermediate component is deployed. The topology is subject to the browser's same-origin policy: the SPA SHOULD be served from the same origin (scheme, host, and port) as the Keylime services so that no CORS handling is required and client-certificate selection operates natively (NFR-030).

```text
+----------------+    mTLS (SR-004, SR-032)     +-----------------+
|   Browser      | <-------------------------> | Keylime         |
|   (React SPA)  |   GET/POST/PUT/DELETE       | Verifier API v2 |
|   (Direct Mode)|   (FR-104, FR-105)          +-----------------+
|                |    TLS (SR-009)             | Keylime         |
|                | <-------------------------> | Registrar API   |
+----------------+      polling only           +-----------------+
   no backend - no WebSocket - no server-side persistence
   settings persisted in browser localStorage (FR-103)
```

**Key Differences from Standalone SPA (3.1.1):**

| Aspect | Standalone SPA | Direct Mode |
|--------|---------------|-------------|
| Browser → Keylime | None (backend calls Keylime) | Direct mTLS from browser (FR-104, FR-107) |
| Authentication | OIDC/SAML → JWT (SR-001) | Keylime client certificate only (SR-032) |
| mTLS to Keylime | Backend reads certs from disk (SR-005) | Browser/OS keystore, user-imported (SR-032) |
| Real-time updates | WebSocket (NFR-021) | Polling only (FR-104, NFR-007) |
| Persistence | TimescaleDB + Redis | None (localStorage for settings, FR-103) |
| Origins | Keylime origin unconstrained (server-to-server) | SPA served same-origin as Keylime (NFR-030) |

**Direct Mode External Interfaces:**

| Interface | Protocol | Authentication | SRS Trace |
|-----------|----------|---------------|-----------|
| Browser → Verifier | HTTPS (mTLS) | Browser client certificate | SR-004, SR-032, NFR-030 |
| Browser → Registrar | HTTPS (TLS) | Server-side TLS | SR-009, NFR-030 |

**Trace:** SRS FR-102 through FR-108, NFR-030, SR-032

### 3.2 Composition View

#### 3.2.1 Backend Components

```text
keylime-webtool-backend/src/
+-- main.rs                    Application entry point, server bootstrap, config loading
+-- lib.rs                     Crate-level exports
+-- state.rs                   Shared application state (AppState)
+-- config.rs                  Hierarchical configuration loading
+-- settings_store.rs          TOML config file persistence (FR-075)
+-- error.rs                   Centralized error handling (AppError)
+-- api/
|   +-- routes.rs              Route hierarchy and nesting
|   +-- response.rs            Standard API response envelope
|   +-- ws.rs                  WebSocket endpoint handler
|   +-- handlers/
|       +-- kpis.rs            Fleet KPI aggregation (FR-001)
|       +-- agents.rs          Agent CRUD and detail (FR-012..FR-023)
|       +-- attestations.rs    Attestation analytics (FR-024..FR-032)
|       +-- policies.rs        Policy management (FR-033..FR-038)
|       +-- certificates.rs    Certificate lifecycle (FR-050..FR-053)
|       +-- alerts.rs          Alert lifecycle (FR-047..FR-049)
|       +-- audit.rs           Audit log queries (FR-042..FR-044)
|       +-- compliance.rs      Compliance reporting (FR-059..FR-060)
|       +-- integrations.rs    Backend connectivity with probes (FR-057..FR-058, FR-077, FR-097)
|       +-- performance.rs     System metrics (FR-064..FR-068)
|       +-- metrics.rs         Prometheus /metrics endpoint and collector task (FR-063) <!-- CHANGED -->
|       +-- settings.rs        Runtime URL and mTLS config (FR-072..FR-074)
|       +-- auth.rs            Authentication endpoints (SR-001)
+-- keylime/
|   +-- client.rs              Keylime API client with circuit breaker and probes
|   +-- models.rs              Keylime API response types (#[serde(default)])
+-- auth/
|   +-- jwt.rs                 JWT encode/decode (SR-010)
|   +-- oidc.rs                OIDC client configuration (SR-001)
|   +-- rbac.rs                Role and permission model (SR-003)
|   +-- session.rs             Server-side session revocation (SR-011)
+-- services/
|   +-- notification_ingest.rs Keylime notification ingestion: ZeroMQ subscriber, webhook receiver processing, signature verification, dedup, handing mapped events to the alert generation service (FR-096..FR-098, SR-031)
|   +-- alert_generation.rs  Unified alert generation: trigger evaluation from notifications, polling observations, thresholds, and domain conditions, with source-independent deduplication (FR-115)
+-- audit/
|   +-- logger.rs              Hash-chained audit entries (FR-061, SR-015)
+-- repository/                                                          # <!-- CHANGED -->
|   +-- mod.rs                 Repository trait definitions (3.3.11)
|   +-- alert.rs               AlertRepository trait and InMemoryAlertRepository
|   +-- attestation.rs         AttestationRepository trait and FallbackAttestationRepository
|   +-- policy.rs              PolicyRepository trait
|   +-- audit.rs               AuditRepository trait
|   +-- cache.rs               CacheBackend trait, RedisCacheBackend, InMemoryCacheBackend
+-- storage/
|   +-- db.rs                  TimescaleDB connection pool
|   +-- cache.rs               RedisCacheBackend implementation (NFR-019); see 3.3.11 for trait
+-- models/
    +-- agent.rs               Agent domain model and state enum
    +-- attestation.rs         Attestation, pipeline, failure models
    +-- policy.rs              Policy and approval workflow models
    +-- certificate.rs         Certificate and expiry models
    +-- alert.rs               Alert, severity, notification models
    +-- alert_store.rs         InMemoryAlertRepository implementation (pre-DB); see 3.3.11 for trait
    +-- kpi.rs                 KPI and summary aggregation types
```

**Trace:** Implementation -- `keylime-webtool-backend/src/`

#### 3.2.2 Frontend Components

```text
keylime-webtool-frontend/src/
+-- main.tsx                   React DOM root, strict mode
+-- App.tsx                    QueryClient + RouterProvider, auto-refresh wiring
+-- router.tsx                 Route definitions with Layout wrapper
+-- index.css                  Global styles, CSS variables, dark/light theming
+-- api/
|   +-- client.ts              Axios instance, interceptors, Vite proxy, backend URL config
|   +-- agents.ts              Agent API methods
|   +-- attestations.ts        Attestation API methods
|   +-- policies.ts            Policy API methods
|   +-- certificates.ts        Certificate API methods
|   +-- alerts.ts              Alert API methods
|   +-- audit.ts               Audit log API methods
|   +-- performance.ts         Performance API methods
|   +-- compliance.ts          Compliance API methods
|   +-- settings.ts            Settings API methods (FR-072, FR-073)
+-- components/
|   +-- Layout/
|   |   +-- Layout.tsx         Two-column layout, collapsible sidebar (FR-076)
|   |   +-- Layout.css         Sidebar slide transition styles
|   |   +-- Sidebar.tsx        Navigation with 10 modules, integration health indicator (FR-081)
|   |   +-- TopBar.tsx         Hamburger toggle, search, theme toggle, user menu
|   +-- common/
|       +-- DataTable.tsx      Generic sortable, selectable table
|       +-- KpiCard.tsx        Metric card with variant styling, optional drill-down link (FR-084), optional in-page filter toggle mode (FR-110)
|       +-- StatusBadge.tsx    Color-coded status label sourcing FR-123 palette tokens (red/orange/brown/black per alert type) with icon+label per NFR-014; severity modulation via solid/warning-ghost variants
|       +-- AgentStateChart.tsx  Recharts pie chart for agent states (FR-085 By Type/Severity colors from FR-123)
+-- hooks/
|   +-- useAuth.ts             Authentication hook (wraps authStore)
|   +-- useWebSocket.ts        WebSocket hook with reconnection
+-- store/
|   +-- authStore.ts           Zustand auth state (SR-003)
|   +-- visualizationStore.ts  Zustand UI preferences (FR-008), auto-refresh settings
+-- types/
|   +-- index.ts               Barrel exports, shared types (IntegrationService.endpoint)
|   +-- agent.ts               Agent domain types (includes start, saved states)
|   +-- attestation.ts         Attestation domain types
|   +-- policy.ts              Policy domain types
|   +-- certificate.ts         Certificate domain types
|   +-- alert.ts               Alert domain types
|   +-- audit.ts               Audit domain types
+-- pages/
    +-- Dashboard/             Fleet overview with KPIs, charts, fallback KPIs (FR-001)
    +-- Agents/                Agent list with error state, detail with timeline (FR-012..FR-023)
    +-- Attestations/          Attestation analytics (FR-024..FR-032); hourly volume chart vertically centered in its panel below the panel title (FR-024); Failed/Timed Out KPI cards as in-page result filters (FR-110) with "Show All" reset button (FR-113); single unified paginated Failures list with entries-per-page selector (FR-111, FR-114) served solely by GET /api/attestations/failures — the view MUST NOT fetch GET /api/attestations; paginated correlated incident list with entries-per-page selector (FR-121) served page by page by GET /api/attestations/incidents (FR-122)
    +-- Policies/              Policy management with linked agent counts (FR-033..FR-038)
    +-- Certificates/          Certificate lifecycle (FR-050..FR-053)
    +-- Alerts/                Alert dashboard (FR-047..FR-049); paginated alert list with entries-per-page selector (FR-117) served page by page by GET /api/alerts (FR-118)
    +-- Performance/           System metrics (FR-064..FR-068)
    +-- AuditLog/              Audit trail with hash verification (FR-042)
    +-- Integrations/          Backend + core services status with 1s polling (FR-057, FR-077); Topology/List view toggle with SSH Connect gated by RBAC role and Production mode (FR-086)
    +-- Settings/              Connection URLs, mTLS certs, mock/prod toggle (FR-072..FR-074)
    +-- Login/                 Authentication entry point (SR-001)
```

<!-- CHANGED: FR-114 — Attestations/ renders a single unified Failures list (FR-114) served solely by GET /api/attestations/failures (FR-112), replacing the former failure categorization list and the unbounded stored-records list, which the view MUST NOT fetch -->

<!-- CHANGED: FR-117/FR-118 — Alerts/ renders the alert list paginated with an entries-per-page selector (5/10/25/50/100, default 5), served page by page by GET /api/alerts; the view MUST NOT fetch an unbounded alert list -->

<!-- CHANGED: FR-121/FR-122 — Attestations/ renders the correlated incident list paginated with an entries-per-page selector (5/10/25/50/100, default 5), served page by page by GET /api/attestations/incidents; the view MUST NOT fetch an unbounded incident list -->

**Trace:** Implementation -- `keylime-webtool-frontend/src/`

#### 3.2.3 Technology Stack

| Layer | Technology | Version | SRS Trace |
|-------|-----------|---------|-----------|
| Frontend Framework | React | 18.3.1 | NFR-004 |
| Frontend Language | TypeScript | 5.6 | NFR-004 |
| Frontend Build | Vite | 6.0 | NFR-004 |
| Frontend Routing | React Router | 6.26 | NFR-004 |
| Frontend State | Zustand | 5.0 | — |
| Frontend Data Fetching | TanStack React Query | 5.60 | — |
| Frontend HTTP Client | Axios | 1.7 | — |
| Frontend Charts | Recharts | 2.13 | — |
| Backend Framework | Axum | 0.8 | NFR-005 |
| Backend Language | Rust | 1.75+ | SR-023 |
| Backend Runtime | Tokio | 1.x | NFR-005 |
| Backend TLS | rustls | 0.23 | SR-004 |
| Backend Database | sqlx (PostgreSQL) — via repository traits (3.3.11) | 0.8 | — |
| Backend Cache | redis — via `CacheBackend` trait (3.3.11) | 0.27 | NFR-019 |
| Backend Auth | openidconnect + jsonwebtoken | 4 / 9 | SR-001, SR-010 |
| Backend HTTP Client | reqwest (rustls-tls) | 0.12 | SR-004 |
| Backend Observability | tracing + OpenTelemetry | 0.1 / 0.27 | — |
| Database | TimescaleDB (PostgreSQL) | — | — |
| Cache | Redis | — | NFR-019 |
| Cockpit Plugin Framework | React | 18.3.1 | FR-088 |
| Cockpit Plugin Language | TypeScript | 5.6 | FR-088 |
| Cockpit Plugin Build | esbuild | 0.21+ | FR-088 |
| Cockpit Plugin Design System | PatternFly | 6.x | NFR-026 |
| Cockpit Plugin API | cockpit.js | Cockpit 300+ | FR-089, FR-090 |
| Cockpit Plugin Packaging | RPM | — | FR-093 |

<!-- CHANGED: sqlx and redis rows updated to reference repository traits (3.3.11) -->
<!-- CHANGED: Added Cockpit plugin technology rows -->

#### 3.2.4 Cockpit Plugin Composition

```text
cockpit-keylime/
+-- manifest.json                  Cockpit sidebar registration, conditions (FR-088, FR-094)
+-- index.html                     Plugin entry point loaded in Cockpit iframe
+-- keylime.js                     esbuild-bundled JavaScript output
+-- keylime.css                    esbuild-bundled CSS output (PatternFly 6)
+-- src/
    +-- index.tsx                  React DOM root, cockpit.location router
    +-- App.tsx                    React Query provider, cockpit.http() client setup
    +-- api/
    |   +-- cockpitClient.ts       cockpit.http() wrapper (replaces Axios client)
    |   +-- agents.ts              Agent API methods (shared contract with SPA)
    |   +-- attestations.ts        Attestation API methods
    |   +-- ...                    (mirrors SPA api/ modules, using cockpitClient)
    +-- hooks/
    |   +-- useCockpitChannel.ts   websocket-stream1 hook with reconnection (FR-090)
    |   +-- useCockpitUser.ts      System user identity from cockpit.user() (FR-092)
    +-- components/
    |   +-- PageLayout.tsx         PatternFly Page + PageSection (no sidebar — Cockpit provides it)
    |   +-- ...                    (PatternFly 6 versions of SPA components)
    +-- config/
        +-- keylime.conf           Bridge configuration reader (FR-091)
```

**manifest.json Structure:**

```json
{
  "version": 0,
  "name": "keylime",
  "requires": { "cockpit": "300" },
  "menu": {
    "keylime": {
      "label": "Keylime Attestation",
      "order": 500,
      "docs": [{ "label": "Keylime Documentation", "url": "https://keylime.dev/docs" }]
    }
  },
  "content-security-policy": "default-src 'self' 'unsafe-inline'",
  "conditions": [{ "path-exists": "/etc/cockpit/keylime.conf" }]
}
```

**Key Architectural Differences from Standalone SPA (3.2.2):**

| Aspect | Standalone SPA | Cockpit Plugin |
|--------|---------------|----------------|
| HTTP Client | Axios (`src/api/client.ts`) | cockpit.http() (`src/api/cockpitClient.ts`) |
| WebSocket | Native WebSocket (`useWebSocket.ts`) | cockpit.channel() websocket-stream1 (`useCockpitChannel.ts`) |
| Routing | React Router 6 (`router.tsx`) | cockpit.location hash-based routing |
| Layout | Custom sidebar + top bar (`Layout/`) | PatternFly `Page` (Cockpit provides sidebar) |
| State Management | Zustand + localStorage | Zustand (no localStorage — iframe-scoped) |
| Auth | Zustand authStore + JWT | cockpit.user() system identity |
| Build | Vite | esbuild (Cockpit convention) |
| Deployment | Static assets served by backend or CDN | RPM → /usr/share/cockpit/keylime/ |

**Trace:** SRS FR-088, FR-089, FR-090, FR-091, FR-092, FR-093, FR-094; Implementation -- `cockpit-keylime/`

### 3.3 Logical View

#### 3.3.1 Backend Application State

<!-- CHANGED: AppState updated with repository trait objects -->

```rust
pub struct AppState {
    keylime_client: Arc<RwLock<Arc<KeylimeClient>>>,    // Hot-swappable Keylime API client (FR-072)
    pub alert_repo: Arc<dyn AlertRepository>,            // Alert persistence (3.3.11)
    pub attestation_repo: Arc<dyn AttestationRepository>,// Attestation history (3.3.11)
    pub policy_repo: Arc<dyn PolicyRepository>,          // Policy storage (3.3.11)
    pub audit_repo: Arc<dyn AuditRepository>,            // Audit log persistence (3.3.11)
    pub cache: Arc<dyn CacheBackend>,                    // Cache abstraction (3.3.11)
    pub settings_store: Arc<SettingsStore>,               // TOML config persistence (FR-075)
}
```

The `KeylimeClient` is wrapped in `Arc<RwLock<Arc<KeylimeClient>>>` to support hot-swapping at runtime: the outer `Arc` is shared across handlers, `RwLock` allows atomic replacement, and the inner `Arc` lets in-flight requests complete with the old client while new requests use the updated one. Handlers access the client via a `keylime()` accessor method. Repository trait objects and the `CacheBackend` are constructed in `main.rs` based on runtime configuration: when a database URL is provided, PostgreSQL-backed implementations are used; when absent, in-memory implementations provide the same interface (see 3.3.11 for trait definitions and the implementation matrix). `SettingsStore` remains a concrete type — its simple TOML file persistence does not require backend swappability. `AppState` is cloned into every Axum handler via `State<AppState>` extractor.

**Trace:** Implementation -- `keylime-webtool-backend/src/state.rs`

#### 3.3.2 Agent Data Model

**Full Agent Entity** (detail view, merges Verifier + Registrar data):

| Field | Type | Source | SRS Trace |
|-------|------|--------|-----------|
| `id` | UUID | Verifier `agent_id` | FR-012 |
| `ip` | string | Verifier | FR-012 |
| `hostname` | string? | Derived | FR-004 |
| `state` | AgentState | Verifier `operational_state` | FR-069 |
| `attestation_mode` | Pull \| Push | Verifier `accept_attestations` | FR-054, FR-055 |
| `verifier_id` | string | Derived | FR-064 |
| `registration_date` | datetime | Registrar | FR-012 |
| `last_attestation` | datetime? | Verifier | FR-012 |
| `consecutive_failures` | integer | Verifier | FR-012 |
| `total_attestations` | integer | Verifier `attestation_count` | FR-029 |
| `boot_time` | datetime? | Verifier | FR-018 |
| `hash_algorithm` | string | Verifier `hash_alg` | FR-021 |
| `encryption_algorithm` | string | Verifier `enc_alg` | FR-018 |
| `signing_algorithm` | string | Verifier `sign_alg` | FR-018 |
| `ima_pcrs` | integer[] | Verifier | FR-021 |
| `ima_policy_id` | string? | Verifier `ima_policy` | FR-033 |
| `mb_policy_id` | string? | Verifier `mb_policy` | FR-036 |
| `tpm_policy` | string? | Verifier | FR-018 |
| `regcount` | integer | Registrar | SR-025 |
| `severity_level` | integer? | Verifier | FR-099 |
| `last_event_id` | string? | Verifier | FR-099 |

<!-- CHANGED: Added severity_level and last_event_id agent model fields for last failure event context (FR-099) -->

**Agent Summary** (list view projection):

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Agent identifier |
| `ip` | string | IP address |
| `state` | AgentState | Current operational state |
| `attestation_mode` | Pull \| Push | API version mode |
| `last_attestation` | datetime? | Most recent attestation |
| `assigned_policy` | string? | IMA policy name |
| `mb_policy` | string? | Measured boot policy name |
| `failure_count` | integer | Consecutive failure count |
| `source` | `verifier` \| `registrar` \| `both` | Which upstream agent list(s) contain this UUID (FR-119) |

<!-- CHANGED: Added source tag and unmanaged-registration note for FR-119 -->

**Unmanaged Registrations (FR-119):** The agent list and search are the union of the Verifier and Registrar agent UUID lists, keyed by UUID, with each summary carrying a `source` tag (`verifier`, `registrar`, or `both`). A Registrar-only agent (registered but unknown to the Verifier) is surfaced with a distinct `Unmanaged` presentation state plus a warning indicator; its Verifier-derived fields (`state`, `last_attestation`, `assigned_policy`, `mb_policy`, `failure_count`) are rendered as not-available placeholders rather than fabricated values. Unmanaged rows are excluded from the default view and its pagination totals; an opt-in filter chip (3.4.3) admits them. The Registrar agent list is consumed read-only as pass-through data via `KeylimeClient::list_registrar_agents` (`GET /v2/agents/`); the backend never writes to the Registrar from this path (NFR-003), and a Registrar list failure degrades to the Verifier list with a staleness/error indicator (NFR-016).

<!-- CHANGED: Added Agent List Response Format subsection -->
**Agent List Response Format:** The Keylime Verifier and Registrar APIs return agent UUID lists in different structures. The backend normalizes both formats into a flat `Vec<String>` before merging:

| API | Endpoint | Response Format | Example |
|-----|----------|----------------|---------|
| Verifier | `GET /v2/agents/` | Nested arrays | `[["uuid1"], ["uuid2"]]` |
| Registrar | `GET /v2/agents/` | Flat array | `["uuid1", "uuid2"]` |

The backend deserializer accepts both shapes transparently, enabling a single merge pass regardless of which API provided the list. The merge is keyed by UUID and tags each row with its source (`verifier`, `registrar`, or `both`) per FR-119.

**Trace:** Implementation -- `keylime-webtool-backend/src/models/agent.rs`

#### 3.3.3 Agent State Enumeration

**Pull-Mode States** (Keylime v2 API, `operational_state` integer):

> **Note:** States `Start` (1) and `Saved` (2) are transient operational states recognized by both the backend and frontend. The backend uses `#[serde(default)]` on Keylime API model fields to tolerate missing or renamed fields across Keylime versions without breaking deserialization.

| State | Value | Description |
|-------|-------|-------------|
| `Registered` | 0 | Agent registered, not yet attesting |
| `Start` | 1 | Attestation process initiated |
| `Saved` | 2 | Quote saved for processing |
| `GetQuote` | 3 | Actively attesting (healthy) |
| `Retry` | 4 | Retrying after transient failure |
| `ProvideV` | 5 | Providing V key to agent |
| `ProvideVRetry` | 6 | Providing V key to agent, retrying after connection issue |
| `Failed` | 7 | Attestation failed |
| `Terminated` | 8 | Agent terminated by operator |
| `InvalidQuote` | 9 | TPM quote validation failed |
| `TenantFailed` | 10 | Tenant-initiated failure |

<!-- CHANGED: Added ProvideVRetry (6) to complete the faithful port of keylime/common/states.py VALID_STATES (11 states including the retry states 4 and 6); the Direct Mode frontend client maps all of them. The FR-014 state filter keeps 8 pull-mode options: retry states are grouped under their base states (Get Quote (retry) under GetQuote, Provide V (retry) under ProvideV), and the transient Start/Saved states are not filter options -->

**Push-Mode States** (Keylime v3 API, derived from `accept_attestations` flag):

| State | Value | Description |
|-------|-------|-------------|
| `Pass` | 100 | Attestation passing |
| `Fail` | 101 | Attestation failing |
| `Pending` | 102 | Awaiting first attestation |
| `Timeout` | 103 | Agent stopped responding (e.g., agent crash) |

**Trace:** Implementation -- `keylime-webtool-backend/src/models/agent.rs`, SRS FR-069

#### 3.3.4 Alert Data Model

| Field | Type | Description | SRS Trace |
|-------|------|-------------|-----------|
| `id` | UUID | Alert identifier | FR-047 |
| `type` | AlertType | Category (see table below) | FR-025 |
| `severity` | AlertSeverity | `critical` \| `warning` \| `info` | FR-025 |
| `description` | string | Human-readable description | FR-047 |
| `affected_agents` | string[] | List of affected agent IDs | FR-047 |
| `state` | AlertState | Lifecycle state (see 3.6.2) | FR-047 |
| `created_timestamp` | datetime | Alert creation time | FR-047 |
| `acknowledged_timestamp` | datetime? | When acknowledged | FR-047 |
| `assigned_to` | string? | Investigator email | FR-047 |
| `investigation_notes` | string? | Investigation details | FR-047 |
| `root_cause` | string? | Identified root cause | FR-027 |
| `resolution` | string? | Resolution description | FR-047 |
| `auto_resolved` | boolean | Auto-resolved flag | FR-049 |
| `escalation_count` | integer | Escalation counter | FR-048 |
| `sla_window` | string? | SLA timeout window | FR-048 |
| `source` | string | Originating trigger: `keylime-notification`, `polling`, `threshold`, or the defining FR identifier for domain conditions | FR-115 |
| `external_ticket_id` | string? | External ticket reference | FR-062 |
| `dedup_key` | string | Source-independent deduplication key (see Alert Generation below) | FR-115 |
| `occurrence_count` | integer | Number of triggers merged into this alert, including the creating trigger (starts at 1) | FR-115 |
| `last_seen_timestamp` | datetime? | Timestamp of the most recent trigger merged into this alert | FR-115 |

**Alert Types:**

| Type | Identifier | Description | Light Theme Token | Dark Theme Token |
|------|-----------|-------------|-------------------|------------------|
| Attestation Failure | `attestation_failure` | Quote verification or policy check failure | Crimson #C9190B (white text) | Light Coral #F26B6B (dark text) |
| Certificate Expiry | `cert_expiry` | Certificate approaching or past expiry | Dark Amber Brown #7A5A00 (white text) | Light Amber #E8C24A (dark text) |
| Policy Violation | `policy_violation` | IMA or measured boot policy violation | Saddle Brown #8B4513 (white text) | Tan #D8A67D (dark text) |
| PCR Change | `pcr_change` | Unexpected PCR value change detected | Burnt Orange #C46100 (white text) | Light Orange #F4A55A (dark text) |
| Service Down | `service_down` | Backend service unreachable | Jet Black #1A1A1A (white text) | Cool Grey #C1C4C8 (dark text) |
| Rate Limit | `rate_limit` | Rate limiting threshold exceeded | Coffee Brown #6B3A2A (white text) | Muted Cocoa #C69C85 (dark text) |
| Clock Skew | `clock_skew` | Time drift between agent and verifier | Taupe Brown #8A6B4A (white text) | Pale Taupe #D6C4A8 (dark text) |
| Agent Unresponsive | `agent_unresponsive` | Agent unreachable, timed out, or silent (comm_error / TIMEOUT 103) (FR-098, FR-115) | Slate Grey #3C3F42 (white text) | Medium Grey #A8AAAC (dark text) |
| Threshold Breach | `threshold_breach` | Fleet-scoped FR-011 threshold breach (success rate, latency, 24h revocation count) (FR-011, FR-115) | Copper Orange #A85A00 (white text) | Light Copper #E8A75A (dark text) |

<!-- CHANGED: Added differentiated alarm color tokens per FR-123 — each alert type now has distinct light/dark theme tokens spanning red, orange, brown, and black/grey tones; saturated red reserved for attestation_failure only -->

#### 3.3.4.1 Alert Type Color Tokens (FR-123)

The frontend implements the FR-123 palette as CSS variables and the Cockpit plugin reuses them via PatternFly 6 CSS variables (NFR-026):

```css
:root, [data-theme="light"] {
  --alert-attestation-failure: #C9190B;
  --alert-cert-expiry: #7A5A00;
  --alert-policy-violation: #8B4513;
  --alert-pcr-change: #C46100;
  --alert-service-down: #1A1A1A;
  --alert-rate-limit: #6B3A2A;
  --alert-clock-skew: #8A6B4A;
  --alert-agent-unresponsive: #3C3F42;
  --alert-threshold-breach: #A85A00;
  /* severity modulation */
  --alert-severity-critical: solid;   /* full saturation */
  --alert-severity-warning: 85%;      /* desaturated with 2px border */
  --alert-severity-info: ghost;       /* transparent fill, 2px border */
}
[data-theme="dark"] {
  --alert-attestation-failure: #F26B6B;
  --alert-cert-expiry: #E8C24A;
  --alert-policy-violation: #D8A67D;
  --alert-pcr-change: #F4A55A;
  --alert-service-down: #C1C4C8;
  --alert-rate-limit: #C69C85;
  --alert-clock-skew: #D6C4A8;
  --alert-agent-unresponsive: #A8AAAC;
  --alert-threshold-breach: #E8A75A;
}
```

**Severity Modulation Rules:**

| Severity | Visual Treatment | Example (Light) |
|----------|----------------|-----------------|
| `critical` | Solid fill at base hue, white text, no border | attestation_failure #C9190B solid |
| `warning` | 85% fill saturation + 2px solid border of base hue | pcr_change #C46100 85% + border |
| `info` | Ghost: transparent fill, 2px border, colored text/icon | agent_unresponsive #3C3F42 outlined |

**Non-Color Cue Requirement (NFR-014):** Every `StatusBadge` and pie-chart segment MUST render both the color token and a text label plus a distinct icon per type (e.g., attestation_failure = shield-exclamation, service_down = plug-disconnected/black, pcr_change = measurement-ruler/orange). The `StatusBadge.tsx` component (`src/components/common/StatusBadge.tsx`) maps `alert.type` → token → `backgroundColor` and selects the icon from PatternFly 6 icon set.

**Trace:** SRS FR-123; Implementation -- `keylime-webtool-frontend/src/components/common/StatusBadge.tsx`, `keylime-webtool-frontend/src/index.css`

**Alert Generation (FR-115):** All alert creation flows through one generation service (`services/alert_generation.rs`) invoked by the notification pipeline (3.5.5), the background observation task (3.5.4), threshold evaluation, and domain monitors. Each invocation carries a normalized trigger (alert type, severity, dedup key, affected agents, source). Dedup keys are scope-qualified: `agent:{agent_id}:{alert_type}` for agent conditions (additionally suffixed with the FR-025 failure category when known), `fleet:threshold:{rule}` for FR-011 fleet thresholds, and `{entity}:{condition}` for domain conditions (FR-046 services, FR-051 certificates). The service looks up an active alert by dedup key; on a hit it increments `occurrence_count`, advances `last_seen_timestamp`, and raises severity to the higher of the two (ordering `critical` > `warning` > `info`) without touching lifecycle state, assignee, or notes. When a notification trigger carries no categorizable FR-025 category, the lookup MUST fall back to the active same-agent `attestation_failure`/`policy_violation` alert so notification and polling signals for one failure merge. Threshold evaluation runs inside the observation cycle over the FR-001 fleet snapshot and per-agent consecutive counters (FR-011), making threshold alerts edge-triggered via the same dedup mechanism. Severity from the polling path is mapped from the FR-025 category severity (Critical/High/Unknown→`critical`, Medium→`warning`, Low→`info`); the notification path uses the FR-098 `severity_label` mapping (3.3.9).

**Trace:** Implementation -- `keylime-webtool-backend/src/models/alert.rs`

#### 3.3.5 Certificate Data Model

| Field | Type | Description | SRS Trace |
|-------|------|-------------|-----------|
| `id` | UUID | Deterministic (UUID v5 from agent_id + cert_type) | FR-050 |
| `cert_type` | CertificateType | `EK` \| `AK` \| `IAK` \| `I_DEV_ID` \| `M_TLS` \| `SERVER` | FR-050 |
| `subject_dn` | string | X.509 Subject DN | FR-052 |
| `issuer_dn` | string | X.509 Issuer DN | FR-052 |
| `serial_number` | string | Certificate serial | FR-052 |
| `not_before` | datetime | Validity start | FR-051 |
| `not_after` | datetime | Validity end | FR-051 |
| `public_key_algorithm` | string | Key algorithm (e.g., RSA) | FR-052 |
| `public_key_size` | integer | Key size in bits | FR-052 |
| `signature_algorithm` | string | Signature algorithm | FR-052 |
| `sans` | string[] | Subject Alternative Names | FR-052 |
| `key_usage` | string[] | Key usage extensions | FR-052 |
| `status` | CertificateStatus | `valid` \| `warning_90d` \| `warning_30d` \| `critical_7d` \| `critical_1d` \| `expired` | FR-051 |
| `associated_entity` | string | Agent ID or hostname | FR-050 |
| `chain_valid` | boolean? | Chain validation result | FR-052 |

<!-- CHANGED: status field updated to 6-tier classification (was: valid | expiring_soon | critical | expired) -->
<!-- CHANGED: Replaced synthetic derivation with X.509 parsing approach -->
**Certificate Extraction from Registrar Data:** The backend parses real X.509 certificates from Keylime Registrar agent fields when available, falling back to synthetic records only when the raw field is not a parseable certificate.

| Certificate | Registrar Field | Parsing Strategy |
|-------------|-----------------|-----------------|
| EK | `ekcert` (preferred), `ek_tpm` (fallback) | If `ekcert` is present and non-empty, parse as X.509 and extract metadata. If absent or empty, fall back to `ek_tpm` (raw TPM public key) and generate a synthetic record with 10-year validity from registration date. |
| mTLS | `mtls_cert` | If the field value is the literal string `"disabled"`, no certificate record is generated. Otherwise, parse as X.509. |

**Certificate Parser Input Formats:** The parser (`cert_parser::try_parse_x509`) accepts three input encodings, tried in order:

| Format | Pattern | Typical Source |
|--------|---------|---------------|
| Raw PEM | `-----BEGIN CERTIFICATE-----\n...` | Registrar `mtls_cert` |
| Base64-encoded DER | `MIIE...` (raw Base64, no PEM header) | Registrar `ekcert` |
| Base64-encoded PEM | `LS0tLS1CRUdJTi...` (Base64 of PEM text) | Mock / test data |

**Expiry Derivation:** When the source field contains a valid X.509 certificate, expiry is extracted directly from the `notAfter` field. The synthetic 10-year validity fallback applies only when the field is not a parseable X.509 certificate (i.e., `ek_tpm` raw public key).

<!-- CHANGED: 6-tier expiry status thresholds -->
**Expiry Status Thresholds:**

| Status | Condition |
|--------|-----------|
| `expired` | `not_after < now` |
| `critical_1d` | `not_after < now + 1 day` |
| `critical_7d` | `not_after < now + 7 days` |
| `warning_30d` | `not_after < now + 30 days` |
| `warning_90d` | `not_after < now + 90 days` |
| `valid` | `not_after >= now + 90 days` |

**Trace:** Implementation -- `keylime-webtool-backend/src/models/certificate.rs`, `keylime-webtool-backend/src/services/cert_parser.rs`, `keylime-webtool-backend/src/api/handlers/certificates.rs`

#### 3.3.6 Attestation and Pipeline Models

**Attestation Result:**

| Field | Type | Description |
|-------|------|-------------|
| `id` | UUID | Result identifier |
| `agent_id` | UUID | Agent that was attested |
| `result` | `pass` \| `fail` | Attestation outcome |
| `failure_type` | FailureType? | Category of failure |
| `failure_detail` | string? | Detailed failure description |
| `latency_ms` | integer | Attestation duration |
| `timestamp` | datetime | When attestation occurred |
| `verification_stages` | PipelineStage[] | Per-stage results |

**Verification Pipeline Stages** (FR-030):

| Order | Stage | Identifier | Description |
|-------|-------|-----------|-------------|
| 1 | Receive Quote | `ReceiveQuote` | Receive TPM quote and measurement logs |
| 2 | Validate TPM Quote | `ValidateTpmQuote` | Validate quote signature and nonce |
| 3 | Check PCR Values | `CheckPcrValues` | Replay and verify PCR bank values |
| 4 | Verify IMA Log | `VerifyImaLog` | Verify IMA entries against allowlist |
| 5 | Verify Measured Boot | `VerifyMeasuredBoot` | Verify UEFI event log against policy |

**Stage Status Values:**

| Status | Description |
|--------|-------------|
| `Pass` | Stage completed successfully |
| `Fail` | Stage failed (failure point) |
| `NotReached` | Not executed (prior stage failed) |

Each stage includes `duration_ms` (null if not reached).

**Failure Correlation Types** (FR-026):

| Type | Identifier | Description |
|------|-----------|-------------|
| Temporal | `Temporal` | Failures in the same time window |
| Causal | `Causal` | Failures sharing the same root cause |
| Topological | `Topological` | Failures grouped by subnet or verifier |
| Policy-linked | `PolicyLinked` | Failures matching a recent policy update |

**Correlated Incident (FR-026, FR-027):** A correlated incident groups one or more attestation failures sharing a correlation dimension. Each incident is derived from the attestation history; no separate Keylime incident API exists.

| Field | Type | Description | SRS Trace |
|-------|------|-------------|-----------|
| `id` | UUID | Incident identifier (deterministic UUID v5 from correlation key) | FR-026 |
| `correlation_type` | CorrelationType | One of the four correlation dimensions above | FR-026 |
| `severity` | string | Highest severity among grouped failures (FR-025 taxonomy) | FR-027 |
| `affected_agents` | string[] | Agent IDs grouped in this incident | FR-026 |
| `failure_type` | FailureType | Common failure category of the grouped failures (FR-025) | FR-026 |
| `created_at` | datetime | Time the incident was first detected | FR-026 |
| `updated_at` | datetime | Time the incident was last updated with a new failure | FR-026 |
| `failure_count` | integer | Number of failures grouped in the incident | FR-026 |
| `root_cause` | string? | Suggested root cause referencing the triggering change | FR-027 |
| `recommended_action` | string? | Actionable recommendation (e.g., rollback, renew) | FR-027 |
| `audit_link` | string? | Audit log entry ID of the triggering change | FR-027 |
| `status` | string | Incident lifecycle (e.g., `open` \| `resolved`) | FR-028 |
| `orphan` | boolean | True when none of `affected_agents` is in the current fleet (`Verifier ∪ Registrar` per FR-119, NFR-016); false otherwise | FR-026, FR-119 |

Incidents are ordered newest-first by `created_at` for pagination (FR-122), with a deterministic secondary ordering (`id` ascending) so page boundaries are deterministic.

<!-- CHANGED: Added Correlated Incident model fields and ordering for FR-121/FR-122 pagination -->

<!-- CHANGED: Incident model gains orphan flag — incidents whose affected agents are not in the current fleet are marked orphan for filtering, sourced from FR-119 union with NFR-016 fallback -->

**Trace:** Implementation -- `keylime-webtool-backend/src/models/attestation.rs`

#### 3.3.7 Policy Data Model

| Field | Type | Description | SRS Trace |
|-------|------|-------------|-----------|
| `id` | string | Policy identifier | FR-033 |
| `name` | string | Policy name | FR-033 |
| `kind` | `ima` \| `measured_boot` | Policy type discriminator | FR-033 |
| `version` | integer | Current version number | FR-035 |
| `checksum` | string | Content hash | FR-033 |
| `entry_count` | integer | Number of policy entries | FR-033 |
| `assigned_agents` | integer | Count of assigned agents | FR-037 |
| `created_at` | datetime | Creation timestamp | FR-033 |
| `updated_at` | datetime | Last update timestamp | FR-033 |
| `updated_by` | string | Last editor identity | FR-043 |
| `content` | string? | Policy content (detail only) | FR-034 |

<!-- CHANGED: Approval workflow states reworded — two-person rule removed; Admin authorization alone suffices; PendingApproval/Approved remain only for optional change-management gating (FR-041) -->
**Approval Workflow States:**

| State | Description |
|-------|-------------|
| `Draft` | Policy created or modified, not yet submitted |
| `PendingApproval` | Submitted for optional change-management gating (FR-041) |
| `Approved` | Approved for deployment; any Admin (including the drafter) MAY approve |
| `Rejected` | Approval denied |
| `Expired` | Gating window expired without action |

**Trace:** Implementation -- `keylime-webtool-backend/src/models/policy.rs`

#### 3.3.8 Audit Entry Model

| Field | Type | Description | SRS Trace |
|-------|------|-------------|-----------|
| `id` | integer | Sequential entry ID | FR-042 |
| `timestamp` | datetime | Event timestamp | FR-042 |
| `severity` | `critical` \| `warning` \| `info` | Event severity | FR-042 |
| `actor` | string | User or service identity | FR-043 |
| `action` | string | Operation type | FR-043 |
| `resource` | string | Affected resource | FR-042 |
| `source_ip` | string | Client IP address | FR-042 |
| `user_agent` | string? | Browser user agent | FR-042 |
| `result` | `success` \| `failure` | Operation outcome | FR-042 |
| `previous_hash` | string | SHA-256 of previous entry | FR-061 |
| `entry_hash` | string | SHA-256 of this entry | FR-061 |

**Trace:** Implementation -- `keylime-webtool-backend/src/audit/logger.rs`

#### 3.3.9 Notification Model

| Field | Type | Description | SRS Trace |
|-------|------|-------------|-----------|
| `id` | UUID | Notification identifier | FR-010 |
| `alert_id` | UUID | Associated alert | FR-010 |
| `channel` | NotificationChannel | Delivery channel | FR-046 |
| `status` | DeliveryStatus | Current delivery state | FR-010 |
| `retry_count` | integer | Retry attempts | FR-010 |
| `sent_at` | datetime? | Successful delivery time | FR-010 |

**Notification Channels:** `Email`, `Slack`, `Webhook`, `ZeroMq`

**Delivery Statuses:** `Pending`, `Sent`, `Failed`, `Retrying`

<!-- CHANGED: Added ingested Keylime notification record, read state, and severity mapping for notification ingestion (FR-096, FR-098, FR-100, SR-031) -->

**Ingested Keylime Notification Record** (FR-096) — the persistence-side counterpart consumed by the notification feed:

| Field | Type | Description | SRS Trace |
|-------|------|-------------|-----------|
| `id` | UUID | Notification record identifier | FR-096 |
| `keylime_type` | `revocation` \| `comm_error` | Keylime notification type | FR-096 |
| `agent_id` | UUID | Agent the notification refers to | FR-096 |
| `event_id` | string? | Keylime failure event ID (e.g., `qoute_validation.quote_validation`) | FR-098 |
| `severity_label` | string? | Keylime-native severity label | FR-098 |
| `context` | JSON? | Keylime failure context (contains `message`) | FR-098 |
| `meta_data` | string? | Agent metadata carried by the notification | FR-096 |
| `source_channel` | `zeromq` \| `webhook` | Ingestion channel that received the envelope | FR-096 |
| `event_time` | string | Keylime-reported event time | FR-096 |
| `received_at` | datetime | Backend reception timestamp | FR-096 |
| `signature_valid` | boolean | SR-031 verification result | SR-031 |
| `dedup_key` | string | Hash of `{agent_id, keylime_type, event_id, event_time}` | FR-096 |
| `read_at` | datetime? | Per-user read state (null = unread) | FR-009, FR-100 |

**Severity Mapping (default; administrator-configurable per FR-098):**

| Keylime `severity_label` | Dashboard Alert Severity |
|--------------------------|--------------------------|
| `info`, `notice` | info |
| `warning`, `error` | warning |
| `critical`, `alert`, `emergency` | critical |

**Trace:** Implementation -- `keylime-webtool-backend/src/models/alert.rs`

<!-- CHANGED: Added bulk mark-as-read operation for notification panel selection (FR-124) — per-row checkboxes, tri-state header select-all across filter scope, and bulk API with ids/all+filter idempotent semantics -->

**Bulk Mark-as-Read Operation (FR-124):**

The single-record `read_at` field is updated via a collection-level bulk operation in addition to the existing `PUT /notifications/:id/read` member operation. Both share the same per-user `read_at` semantics (null = unread) and the same notification store (3.3.9).

| Concern | Design |
|---------|--------|
| Frontend panel | `NotificationPanel.tsx` renders each `IngestedKeylimeNotification` row with a `Checkbox` (PatternFly 6, Cockpit plugin reuses `Checkbox`/`Toolbar`), a header checkbox with tri-state (unchecked / indeterminate / checked), and a bulk action bar (`Mark selected as read` + `Mark all as read`) that appears when selection is non-empty. Selection is local React state (`Set<UUID>`) scoped to the active filter; header `checked` means "all filtered unread selected across all pages". Deselecting one row while header is checked transitions header to indeterminate. Panel close or filter change clears selection. |
| Request shape | `PUT /api/alerts/notifications/read` with JSON body `BulkMarkReadRequest` as a discriminated union `{ ids: string[] } \| { all: true, filter?: NotificationFilter }` (SDD 3.4.3): `ids` is a non-empty array of notification UUID strings, `all` is `true` when present and defaults to `false` when absent so an `ids`-only payload validates (backend tolerant `#[serde(default)]`). Exactly one variant MUST be present; supplying both `ids` and `all:true` or neither is `400 Bad Request`. `filter` is only valid with `all:true` (otherwise `400`). Unknown JSON fields are `400` via `#[serde(deny_unknown_fields)]`. `NotificationFilter` fields are `severity` (`info\|warning\|critical`), `keylime_type` (`revocation\|comm_error`), and `agent_id` as `string` (UUID string when present) matching `GET /api/alerts/notifications?agent_id=` query-param semantics. Example payloads: `{"ids":["uuid-1"]}` and `{"all":true,"filter":{"severity":"critical"}}`. |
| Response shape | `{ updated: integer, already_read: integer }` where `updated` counts rows whose `read_at` transitioned from null to now, `already_read` counts rows already read. `updated + already_read` equals requested or filtered target size. |
| Idempotency | Handler calls `NotificationRepository::bulk_mark_read`; re-marking an already-read row is a no-op counted in `already_read` without error. Validation (exactly one variant, empty `ids` → `400`, unknown fields → `400`, `filter` only with `all:true`) and empty-target checks happen before any write. |
| RBAC | Handler requires `Operator` or `Admin` via `require_write` (SR-003) — homogeneous with single `PUT /notifications/:id/read` and alert lifecycle (`Operator+`); `Viewer` (including anonymous Viewer when `anonymous_viewer=true`) receives `403 Forbidden` and the frontend disables/hides checkboxes and bulk bar for `Viewer`. No audit entry is emitted. |
| Realtime | After commit, handler publishes `{"type":"notifications.unread_count","data":{"unread_count":N}}` on the `notifications` WebSocket channel (FR-100, SDD 3.4.3/3.4.4) so the bell badge decrements without polling; the severity threshold `hot_apply` does not gate the response. |
| Pagination semantics | `all:true` without filter targets every unread notification for the caller; with filter it targets the caller's unread set matching that filter, independent of pagination page/size. The frontend computes header `checked` from `total_items` of the filtered unread count (obtained via `GET /notifications?read=false&filter=...` or the existing unread count endpoint), not just the visible page. |
| Direct Mode | No design element: Direct Mode (3.5.6) gates the entire notification store (FR-106), so the panel and bulk endpoint are not reachable. |
| Accessibility | Checkboxes expose `aria-label="Select notification {id}"` and header `aria-label="Select all notifications"`; bulk bar buttons are `aria-live` and use text labels, not color alone (NFR-014). |

**Repository extension (FR-124):**

<!-- CHANGED: BulkMarkReadRequest aligned to discriminated union { ids: string[] } \| { all: true, filter? } with all default false, agent_id string, deny_unknown_fields -->

```rust
#[async_trait]
pub trait NotificationRepository: Send + Sync {
    async fn list(&self, filter: NotificationFilter) -> Result<PaginatedResponse<Notification>>;
    async fn mark_read(&self, id: Uuid, user_id: &str) -> Result<Notification>; // existing per-id
    async fn bulk_mark_read(&self, req: BulkMarkReadRequest, user_id: &str) -> Result<BulkMarkReadResponse>;
}
#[derive(Debug, Clone, Default, Deserialize, Serialize, PartialEq, Eq)]
#[serde(deny_unknown_fields)]
pub struct NotificationFilter {
    pub severity: Option<AlertSeverity>, // info\|warning\|critical
    pub keylime_type: Option<KeylimeNotificationType>, // revocation\|comm_error
    pub agent_id: Option<String>, // UUID string when present; matches GET /api/alerts/notifications?agent_id= (SDD 3.4.3)
}
#[derive(Debug, Clone, Deserialize, Serialize)]
#[serde(deny_unknown_fields)]
pub struct BulkMarkReadRequest {
    #[serde(default)]
    pub ids: Option<Vec<Uuid>>,
    #[serde(default)]
    pub all: bool, // optional, defaults to false so {ids:[...]} validates
    #[serde(default)]
    pub filter: Option<NotificationFilter>, // only valid with all:true
}
pub struct BulkMarkReadResponse { pub updated: usize, pub already_read: usize }
```

`NotificationFilter` (`severity`, `keylime_type`, `agent_id: string`) mirrors the `GET /api/alerts/notifications` query parameters — `agent_id` is a plain `string` (UUID string when present) matching `GET /api/alerts/notifications?agent_id=` (SDD 3.4.3), not a typed `Uuid`. Enumerations are `severity: info\|warning\|critical` and `keylime_type: revocation\|comm_error` with no new values. Implementations MUST apply the same filtering predicate as `list` and MUST update `read_at = now()` only where `read_at IS NULL` for the calling `user_id` (or the caller session when per-user scoping is session-based). The trait is in-memory pre-DB (`InMemoryNotificationRepository`) and `SqlNotificationRepository` (Phase 2) behind `AppState`. Validation (exactly one variant, empty `ids` → `400 BAD_REQUEST`, unknown fields → `400` via `deny_unknown_fields`, `filter` only with `all:true`) precedes any write; `updated`/`already_read` is idempotent.

**Frontend types (FR-124):**

```typescript
type BulkMarkReadRequest = { ids: string[] } \| { all: true; filter?: NotificationFilter };
interface NotificationFilter {
  severity?: Severity; // info | warning | critical
  keylime_type?: KeylimeNotificationType; // revocation | comm_error
  agent_id?: string; // UUID string when present; matches GET /api/alerts/notifications?agent_id=
}
interface BulkMarkReadResponse { updated: number; already_read: number }
```

Example payloads: `{"ids":["uuid-1"]}` and `{"all":true,"filter":{"severity":"critical"}}`. `all` is absent on the `ids` variant on the frontend and defaults to `false` on the backend (`#[serde(default)]`).

**Trace:** SRS FR-124; Implementation -- `keylime-webtool-backend/src/api/handlers/notifications.rs`, `keylime-webtool-backend/src/repository/notification.rs`, `keylime-webtool-frontend/src/components/NotificationPanel.tsx`, `keylime-webtool-frontend/src/api/notifications.ts`

#### 3.3.10 Frontend Type System

The frontend mirrors backend models as TypeScript interfaces in `src/types/`. Key design decisions:

* **Discriminated unions** for polymorphic types (`AlertType`, `FailureType`, `PolicyKind`)
* **Literal string types** for enumerations (e.g., `'critical' | 'warning' | 'info'`)
* **Generic `PaginatedResponse<T>`** for all list endpoints
* **Optional fields** (`?`) for nullable backend values

**Trace:** Implementation -- `keylime-webtool-frontend/src/types/`

<!-- CHANGED: New section — Repository Abstraction Layer -->

#### 3.3.11 Repository Abstraction Layer

The backend employs a hexagonal (ports-and-adapters) architecture for data persistence and caching. Handlers depend on **trait objects** (ports) injected via `AppState`; concrete implementations (adapters) for SQL, in-memory, Redis, or file-based storage are constructed in `main.rs` based on runtime configuration. This enables: (a) testing handlers with in-memory fakes without external dependencies, (b) swapping storage backends without handler changes, and (c) graceful degradation per NFR-016 when a backend is unavailable.

**Persistent Store Traits:**

```rust
#[async_trait]
pub trait AlertRepository: Send + Sync {
    async fn create(&self, alert: NewAlert) -> Result<Alert>;
    async fn find_active_by_dedup_key(&self, dedup_key: &str) -> Result<Option<Alert>>;
    async fn record_occurrence(&self, id: Uuid, seen_at: DateTime<Utc>, severity: AlertSeverity) -> Result<()>;
    async fn get(&self, id: Uuid) -> Result<Option<Alert>>;
    async fn list(&self, filter: AlertFilter) -> Result<PaginatedResponse<Alert>>;
    async fn update_status(&self, id: Uuid, transition: AlertTransition) -> Result<Alert>;
    async fn summary(&self) -> Result<AlertSummary>;
}
```

```rust
#[async_trait]
pub trait AttestationRepository: Send + Sync {
    async fn store_result(&self, result: AttestationResult) -> Result<()>;
    async fn query_timeline(&self, range: TimeRange) -> Result<Vec<TimelineBucket>>;
    async fn get_pipeline(&self, agent_id: Uuid) -> Result<Vec<PipelineStage>>;
    async fn list_failures(&self, filter: FailureFilter) -> Result<PaginatedResponse<AttestationFailure>>;
    async fn correlate_incidents(&self, filter: IncidentFilter) -> Result<PaginatedResponse<Incident>>;
    async fn get_incident(&self, id: Uuid) -> Result<Option<Incident>>;
}
```

<!-- CHANGED: FR-115 — AlertRepository gains find_active_by_dedup_key and record_occurrence so the unified alert generation service (3.3.4) can merge repeated triggers into one active alert instead of creating duplicates; record_occurrence increments occurrence_count, advances last_seen_timestamp, and raises severity to the higher value without changing lifecycle state -->

<!-- CHANGED: FR-114 — AttestationRepository::list_failures is the sole backing query for the unified Failures list on the Attestations view, ordered newest-first by timestamp; no new trait method or service is introduced, and the unbounded stored-records fetch formerly used by the second list is removed from the view -->

`FailureFilter` carries the requested `page`/`page_size` and the attestation result filter (FR-110), so `list_failures` performs server-side pagination (FR-112): implementations MUST cap `page_size` (default maximum: 100) and MUST return an empty page — not an error — for pages beyond `total_pages`. The handler exposes no unbounded full-list mode; the response always uses the `PaginatedResponse` wrapper (3.4.2). `list_failures` is the sole backing query for the unified Failures list (FR-114): implementations MUST order entries by `timestamp` descending (newest first) with a deterministic secondary ordering (`agent_id` ascending, then `failure_type` ascending) so page boundaries are deterministic across pages, and MUST count individual matching failure events in `total_items`/`total_pages`, not distinct agents. There is no per-agent ranked aggregation in this trait — the FR-024 "top failing agents" ranking is superseded by FR-114.

<!-- CHANGED: FR-118 — AlertFilter carries the requested page/page_size so AlertRepository::list performs server-side pagination for the Alert Center alert list; the trait signature is unchanged (list already returns PaginatedResponse<Alert>) -->

`AlertFilter` carries the requested `page`/`page_size` and the alert filters (severity, type, state — FR-047, FR-085), so `AlertRepository::list` performs server-side pagination (FR-118): implementations MUST cap `page_size` (default maximum: 100) and MUST return an empty page — not an error — for pages beyond `total_pages`. The handler exposes no unbounded full-list mode; the response always uses the `PaginatedResponse` wrapper (3.4.2). `list` is the sole backing query for the Alert Center alert list (FR-117): implementations MUST order entries by `created_timestamp` descending (newest first) with a deterministic secondary ordering (`id` ascending) so page boundaries are deterministic across pages, and MUST count individual matching alerts in `total_items`/`total_pages`.

<!-- CHANGED: FR-122 — IncidentFilter carries the requested page/page_size so AttestationRepository::correlate_incidents performs server-side pagination for the correlated incident list; the former unbounded Vec<Incident> return is removed -->

`IncidentFilter` carries the requested `page`/`page_size`, the incident filters (correlation type per FR-026), and `include_orphans` (default `false`), so `AttestationRepository::correlate_incidents` performs server-side pagination (FR-122) and orphan filtering: when `include_orphans` is false (default) the implementation MUST return only incidents where at least one `affected_agent` is in the current fleet (`Verifier ∪ Registrar` union per FR-119, with NFR-016 fallback to Verifier-only on Registrar failure); when true it MUST return all incidents with the `orphan` flag set accordingly. Implementations MUST cap `page_size` (default maximum: 100) and MUST return an empty page — not an error — for pages beyond `total_pages`. The handler exposes no unbounded full-list mode; the response always uses the `PaginatedResponse` wrapper (3.4.2). `correlate_incidents` is the sole backing query for the Attestation Analytics correlated incident list (FR-121): implementations MUST order entries by `created_at` descending (newest first) with a deterministic secondary ordering (`id` ascending) so page boundaries are deterministic across pages, and MUST count individual matching incidents in `total_items`/`total_pages` after the mode/orphan filter.

<!-- CHANGED: IncidentFilter gains include_orphans — correlated incident list filters orphans (agents not in current fleet) by default, backed by FR-119 union with NFR-016 fallback -->

```rust
#[async_trait]
pub trait PolicyRepository: Send + Sync {
    async fn create(&self, policy: NewPolicy) -> Result<Policy>;
    async fn get(&self, id: &str) -> Result<Option<Policy>>;
    async fn list(&self, filter: PolicyFilter) -> Result<PaginatedResponse<Policy>>;
    async fn update(&self, id: &str, update: PolicyUpdate) -> Result<Policy>;
    async fn delete(&self, id: &str) -> Result<()>;
    async fn list_versions(&self, id: &str) -> Result<Vec<PolicyVersion>>;
    async fn diff(&self, id: &str, v1: u32, v2: u32) -> Result<PolicyDiff>;
    async fn rollback(&self, id: &str, version: u32) -> Result<Policy>;
    async fn submit_for_approval(&self, id: &str, drafter: &str) -> Result<ApprovalRequest>;
    async fn approve(&self, request_id: Uuid, approver: &str) -> Result<Policy>;
}
```

The `approve` method requires the caller to hold the Admin role (SR-003, SR-021). The drafter MAY approve their own change; no second approval is required. Approvals and applied changes MUST be recorded in the audit log (FR-042).

```rust
#[async_trait]
pub trait AuditRepository: Send + Sync {
    async fn append(&self, entry: NewAuditEntry) -> Result<AuditEntry>;
    async fn query(&self, filter: AuditFilter) -> Result<PaginatedResponse<AuditEntry>>;
    async fn verify_chain(&self, range: Option<(u64, u64)>) -> Result<ChainVerification>;
    async fn export(&self, filter: AuditFilter, format: ExportFormat) -> Result<Vec<u8>>;
}
```

`AuditRepository` is intentionally insert-only — there are no `update` or `delete` methods, enforcing audit immutability at the trait level. The `append` method computes `entry_hash` and `previous_hash` per the hash chain algorithm (3.7.4). SR-026 retention policy is enforced by the implementation, not the trait.

**Cache Abstraction:**

```rust
#[async_trait]
pub trait CacheBackend: Send + Sync {
    async fn get(&self, key: &str) -> Result<Option<Vec<u8>>>;
    async fn set(&self, key: &str, value: &[u8], ttl: Duration) -> Result<()>;
    async fn invalidate(&self, key: &str) -> Result<()>;
    async fn invalidate_prefix(&self, prefix: &str) -> Result<()>;
}
```

The trait operates on raw bytes (`Vec<u8>` / `&[u8]`) to remain object-safe. Callers serialize/deserialize via `serde_json` at the call site. Tiered TTLs from 3.8.3 are passed by callers, not enforced by the trait.

**Implementation Matrix:**

| Trait | In-Memory | PostgreSQL (TimescaleDB) | Redis |
|-------|-----------|--------------------------|-------|
| `AlertRepository` | `InMemoryAlertRepository` (current pre-DB) | `SqlAlertRepository` (Phase 2) | — |
| `AttestationRepository` | `FallbackAttestationRepository` (3.7.1 algorithm) | `SqlAttestationRepository` (Phase 2) | — |
| `PolicyRepository` | — | `SqlPolicyRepository` (Phase 2) | — |
| `AuditRepository` | — | `SqlAuditRepository` (Phase 2) | — |
| `CacheBackend` | `InMemoryCacheBackend` (testing / fallback) | — | `RedisCacheBackend` (production) |

**Data Minimization Enforcement (SR-013, SR-014):** No repository method accepts `RawTpmQuote`, `ImaLog`, `BootLog`, or `PopToken` types. `AttestationRepository::store_result` accepts `AttestationResult` (3.3.6) which contains only `agent_id`, `result` (pass/fail), `failure_type`, `failure_detail`, `latency_ms`, `timestamp`, and `verification_stages` — all derived/computed data, never raw quotes. Raw data flows through handlers directly from the `KeylimeClient` to the HTTP response without touching any repository.

**Graceful Degradation Pattern (NFR-016):**

| Condition | Behavior |
|-----------|----------|
| SQL backend unreachable at startup | Fall back to in-memory implementations; log warning |
| `CacheBackend::get/set` returns connection error at runtime | Handler proceeds without cache (treats error as cache miss); direct Keylime API call |
| `AttestationRepository` query fails at runtime | Handler falls back to live Keylime API data with staleness indicator |

**Trace:** Implementation -- `keylime-webtool-backend/src/repository/`

### 3.4 Interface View

#### 3.4.1 Standard API Response Envelope

All backend REST API responses use a standard JSON envelope:

```json
{
  "success": true,
  "data": { "..." },
  "error": null,
  "timestamp": "2026-04-15T12:00:00Z",
  "request_id": "uuid-v4"
}
```

| Field | Type | Description |
|-------|------|-------------|
| `success` | boolean | Whether the request succeeded |
| `data` | T \| null | Response payload (null on error) |
| `error` | object \| null | Error object (null on success) |
| `timestamp` | string (ISO 8601) | Server-side response timestamp |
| `request_id` | string (UUID v4) | Unique request identifier for tracing |

**Error Envelope:** On error, `success: false`, `data: null`, and `error` contains:

* `code`: Machine-readable error code (e.g., `NOT_FOUND`, `UNAUTHORIZED`)
* `message`: Human-readable description

**HTTP Status Mapping:** 400 Bad Request, 401 Unauthorized, 403 Forbidden, 404 Not Found, 409 Conflict, 429 Too Many Requests, 502 Bad Gateway (Keylime API error), 503 Service Unavailable.

**Frontend Unwrapping:** The Axios response interceptor (`src/api/client.ts`) automatically unwraps the envelope, returning `data` directly to callers and redirecting to `/login` on 401.

**Trace:** Implementation -- `keylime-webtool-backend/src/api/response.rs`, `keylime-webtool-frontend/src/api/client.ts`

#### 3.4.2 Paginated Response Format

All list endpoints use a standard pagination wrapper inside `data`:

```json
{
  "items": [ "..." ],
  "page": 1,
  "page_size": 25,
  "total_items": 250,
  "total_pages": 10
}
```

| Field | Type | Description |
|-------|------|-------------|
| `items` | T[] | Result items for the current page |
| `page` | integer | Current page number (1-based) |
| `page_size` | integer | Items per page |
| `total_items` | integer | Total matching items |
| `total_pages` | integer | Total pages |

<!-- CHANGED: FR-114 — the unified Failures list consumes PaginatedResponse<AttestationFailure> from GET /api/attestations/failures; the item schema is unchanged (no latency_ms) and GET /api/attestations is deprecated as an Attestations-view data source -->

**Unified Failures List Contract (FR-114):** `GET /api/attestations/failures` returns `PaginatedResponse<AttestationFailure>` (`items`, `page`, `page_size`, `total_items`, `total_pages`) and is the sole data source for the Attestations view's unified Failures list. Each `AttestationFailure` item carries exactly the fields the list renders — no fields were added for FR-114:

| Field | Type | Description |
|-------|------|-------------|
| `agent_id` | UUID | Agent that failed; rendered as an FR-082 hyperlink to `/agents/{agent_id}` |
| `failure_type` | FailureType | Category of failure (FR-025 taxonomy) |
| `detail` | string | Failure reason/detail |
| `severity` | string | Failure severity (FR-025) |
| `timestamp` | datetime | When the failure occurred; items are ordered by this field descending (newest first) |

`latency_ms` exists only on stored attestation records (`GET /api/attestations`, 3.3.6) and MUST NOT be added to this item schema: the unified list does not render it. `GET /api/attestations` does not use this paginated wrapper and MUST NOT be fetched by the Attestations view (FR-114); it remains available for other, non-Attestations-view consumers.

<!-- CHANGED: FR-117/FR-118 — the Alert Center alert list consumes PaginatedResponse<Alert> from GET /api/alerts; the Alert item schema is unchanged -->

**Alert Center List Contract (FR-117):** `GET /api/alerts` returns `PaginatedResponse<Alert>` (`items`, `page`, `page_size`, `total_items`, `total_pages`) and is the sole data source for the Alert Center view's alert list. The `Alert` item schema (3.3.4) is unchanged — no fields were added for FR-117/FR-118. Entries are ordered newest-first by `created_timestamp` with a deterministic tie-break; `page` defaults to 1 and `page_size` to 5 (aligned with the FR-117 selector default), with a configurable cap (default maximum: 100) per FR-118.

<!-- CHANGED: FR-121/FR-122 — the Attestations view correlated incident list consumes PaginatedResponse<Incident> from GET /api/attestations/incidents; the Incident item schema (3.3.6) is unchanged -->

**Correlated Incident List Contract (FR-121):** `GET /api/attestations/incidents` returns `PaginatedResponse<Incident>` (`items`, `page`, `page_size`, `total_items`, `total_pages`) and is the sole data source for the Attestation Analytics view's correlated incident list. The `Incident` item schema (3.3.6) now includes the `orphan` flag (3.3.6); otherwise no fields were added for FR-121/FR-122. Entries are ordered newest-first by `created_at` with a deterministic secondary ordering (`id` ascending); `page` defaults to 1 and `page_size` to 5 (aligned with the FR-121 selector default), with a configurable cap (default maximum: 100) per FR-122. Query param `include_orphans` (default `false`) controls whether orphan incidents (no affected agent in current fleet, FR-119) are included; the Attestations view MUST NOT request orphans by default, and orphan rows, when included, MUST render an `Orphan — agent not in fleet` badge with a disabled `View details` link (FR-019 would 404).

<!-- CHANGED: Incident list contract gains include_orphans and orphan flag — default view excludes orphans, orphans badge as “agent not in fleet” -->

**Trace:** Implementation -- `keylime-webtool-backend/src/api/response.rs`, `keylime-webtool-frontend/src/types/index.ts`

#### 3.4.3 REST API Route Hierarchy

```text
/api
+-- /auth
|   +-- POST /login              Initiate OIDC login (SR-001)
|   +-- POST /callback           Auth code exchange (SR-001, SR-010)
|   +-- POST /refresh            JWT refresh rotation (SR-010)
|   +-- POST /logout             Session revocation (SR-011)
+-- /kpis
|   +-- GET /                    Fleet KPI aggregation (FR-001)
+-- /agents
|   +-- GET /                    List agents, paginated + filtered, unioned Verifier + Registrar with `source` filter (FR-012, FR-013, FR-014, FR-119)
|   +-- GET /search              Global search by UUID/IP, unioned Verifier + Registrar with `source` filter (FR-004, FR-119)
|   +-- POST /bulk               Bulk operations (FR-016; bulk delete supports chained Registrar registration removal, FR-109)
|   +-- GET /:id                 Agent detail (FR-018)
|   +-- POST /:id/actions/:act   Agent actions (FR-019; delete action accepts `remove_registration` flag chaining the Registrar deletion, FR-109)
|   +-- GET /:id/timeline        Attestation timeline (FR-020)
|   +-- GET /:id/ima-log         IMA log entries (FR-020)
|   +-- GET /:id/boot-log        Boot log entries (FR-020)
|   +-- GET /:id/certificates    Agent certificates (FR-020)
|   +-- GET /:id/raw             Raw data — combined by default (FR-020)
|   +-- GET /:id/raw/backend     Backend-computed agent summary (FR-020)
|   +-- GET /:id/raw/registrar   Raw Registrar API JSON (FR-020)
|   +-- GET /:id/raw/verifier    Raw Verifier API JSON (FR-020)
+-- /attestations
|   +-- GET /                    List attestation results (FR-024) — DEPRECATED as an Attestations-view data source per FR-114; remains available for other, non-Attestations-view consumers
|   +-- GET /summary             Attestation KPIs (FR-024)
|   +-- GET /timeline            Hourly timeline (FR-024)
|   +-- GET /failures            Unified Failures list (FR-114): former failure categorization entries, server-side paginated via page/page_size and composable result filter, ordered newest-first by timestamp (FR-025, FR-110, FR-112, FR-114)
|   +-- GET /incidents           Correlated incidents, paginated + filtered by `include_orphans` (FR-026, FR-119, FR-121, FR-122) — default excludes orphans
|   +-- GET /incidents/:id       Incident detail (FR-027)
|   +-- POST /incidents/:id/rollback  Policy rollback (FR-028)
|   +-- GET /pipeline/:agent_id  Verification pipeline (FR-030)
|   +-- GET /push-mode           Push-mode analytics (FR-029)
|   +-- GET /pull-mode           Pull-mode monitoring (FR-054)
|   +-- GET /state-machine       State distribution (FR-069)
+-- /policies
|   +-- GET /                    List policies (FR-033)
|   +-- POST /                   Create policy (FR-034)
|   +-- GET /assignment-matrix   Policy assignments (FR-037)
|   +-- POST /changes/:id/approve  Policy approval (optional change-management gating, FR-041)
|   +-- GET /:id                 Policy detail (FR-034)
|   +-- PUT /:id                 Update policy (FR-034)
|   +-- DELETE /:id              Delete policy (FR-034)
|   +-- GET /:id/versions        Version history (FR-035)
|   +-- GET /:id/diff            Version diff (FR-035)
|   +-- POST /:id/rollback/:ver  Rollback to version (FR-035)
|   +-- POST /:id/impact         Impact analysis (FR-038)
+-- /certificates
|   +-- GET /                    List certificates (FR-050)
|   +-- GET /expiry              Expiry summary (FR-051)
|   +-- GET /:id                 Certificate detail (FR-052)
|   +-- POST /:id/renew          Renew certificate (FR-053)
+-- /alerts
|   +-- GET /                    List alerts, paginated + filtered (FR-047, FR-117, FR-118)
|   +-- GET /summary             Alert KPI counts (FR-047)
|   +-- PUT /thresholds          Configure thresholds (FR-011)
|   +-- GET /notifications       In-app notifications (FR-009)
|   +-- PUT /notifications/read      Bulk mark notifications as read — ids or all+filter, idempotent (FR-124)
|   +-- PUT /notifications/:id/read  Mark notification as read (FR-009, FR-100)
|   +-- GET /:id                 Alert detail (FR-047)
|   +-- POST /:id/acknowledge    Acknowledge (FR-047)
|   +-- POST /:id/investigate    Start investigation (FR-047)
|   +-- POST /:id/resolve        Resolve (FR-047)
|   +-- POST /:id/dismiss        Dismiss (FR-047)
|   +-- POST /:id/escalate       Escalate (FR-048)
+-- /audit-log
|   +-- GET /                    Query audit events (FR-042)
|   +-- GET /verify              Hash chain verification (FR-061)
|   +-- GET /export              Export audit log (FR-042)
+-- /compliance
|   +-- GET /frameworks          List frameworks (FR-059)
|   +-- GET /reports/:framework  Framework report (FR-059)
|   +-- POST /reports/:fw/export Export report (FR-060)
+-- /integrations
|   +-- GET /status              Backend connectivity with probes (FR-057, FR-077)
|   +-- GET /durable             Durable backends (FR-058)
|   +-- GET /revocation-channels Revocation channels (FR-046)
|   +-- POST /notifications/revocation  Verifier webhook receiver (FR-097, SR-031)
|   +-- GET /siem                SIEM status (FR-063)
+-- /performance
|   +-- GET /verifiers           Verifier metrics (FR-064)
|   +-- GET /registrar           Registrar metrics (FR-095)
|   +-- GET /database            DB pool metrics (FR-065)
|   +-- GET /api-response-times  API latency (FR-066)
|   +-- GET /config              Live config + drift (FR-067)
|   +-- GET /capacity            Capacity projections (FR-068)
+-- /settings
    +-- GET /keylime             Get Verifier/Registrar URLs (FR-072)
    +-- PUT /keylime             Update Verifier/Registrar URLs (FR-072)
    +-- GET /certificates        Get mTLS certificate config (FR-073)
    +-- PUT /certificates        Update mTLS certificate config (FR-073)
    +-- GET /environment         Environment settings inventory (FR-116, Admin only)
    +-- PUT /environment         Update editable environment settings (FR-116, Admin only)

```

<!-- CHANGED: Added FR-124 bulk notification read endpoint — collection-level PUT /notifications/read with ids or all+filter, idempotent bulk mark-as-read for the notification panel selection -->

**Bulk Notification Read Endpoint Note (FR-124):** `PUT /api/alerts/notifications/read` is the collection-level bulk counterpart to `PUT /api/alerts/notifications/:id/read`. The request body is the discriminated union `BulkMarkReadRequest = { ids: string[] } \| { all: true, filter?: NotificationFilter }` (SDD 3.3.9): either a non-empty `ids` array of notification UUID strings or `all:true` with an optional `filter` (`severity: info\|warning\|critical`, `keylime_type: revocation\|comm_error`, `agent_id: string` — UUID string when present, matching `GET /api/alerts/notifications?agent_id=`). `all` is optional and defaults to `false` (`#[serde(default)]`) so `{ids:[...]}` validates without `all`. Examples: `{"ids":["uuid-1"]}` and `{"all":true,"filter":{"severity":"critical"}}`. Validation MUST enforce: exactly one variant (`ids` non-empty vs `all:true`); empty `ids` → `400 BAD_REQUEST`; `filter` only with `all:true` → `400` otherwise; both variants present or neither present → `400`; unknown fields → `400` via `#[serde(deny_unknown_fields)]` on both `BulkMarkReadRequest` and `NotificationFilter`. The response is `{ updated, already_read }` and is idempotent (re-marking returns `updated:0, already_read:N` without error; `filter` scoping is idempotent). RBAC MUST be `Operator+` via `require_write` (SR-003) — `Viewer` receives `403 Forbidden` and the frontend hides/disables bulk checkboxes and bulk bar, homogeneous with single `PUT /:id/read` and alert lifecycle (`Operator+`). Routing MUST register the literal `read` segment before the `:id` parameter so `/notifications/read` is not captured as an `:id`. On success the handler publishes `{"type":"notifications.unread_count","data":{"unread_count":N}}` on the `notifications` WebSocket channel (FR-100, SDD 3.4.4) so the bell updates without polling; the severity threshold `hot_apply` does not gate this side-effect. Direct Mode exposes no notification store, so the endpoint MUST NOT be routed there (FR-106).

<!-- CHANGED: FR-119 agent list/search union and source filter -->

**Agent List Union and `source` Filter (FR-119):** `GET /api/agents` and `GET /api/agents/search` union the Verifier and Registrar agent UUID lists (Registrar read-only pass-through, never written) and tag every summary's `source` as `verifier`, `registrar`, or `both`. Both endpoints accept the `source` query parameter (`verifier`, `registrar`, `both`; comma-separated for multiple values): `verifier` matches rows tagged `verifier` or `both`, `registrar` matches rows tagged `registrar` or `both`, and `both` matches only rows present in both lists. When omitted, `source` defaults to `verifier`, so Registrar-only rows are excluded from the default view and from `total_items`/`total_pages`; the filter is applied before pagination. The frontend unmanaged filter chip (off by default) adds `registrar` to the requested sources. If the Registrar list cannot be fetched, the endpoints serve the Verifier list, rows are tagged only `verifier`, and the frontend shows a staleness/error indicator while disabling the chip (NFR-016).

<!-- CHANGED: FR-121/FR-122 — GET /api/attestations/incidents is paginated with page/page_size and is the sole data source for the Attestations view correlated incident list -->

**Correlated Incident Endpoint Note (FR-121/FR-122):** `GET /api/attestations/incidents` is paginated (`page`/`page_size`/`correlation_type` parameters; `PaginatedResponse<Incident>` wrapper per 3.4.2, ordered newest-first by `created_at` per 3.3.6). The view MUST NOT fetch an unbounded incident list; the handler exposes no unbounded mode and always returns the paginated wrapper per 3.3.11 and 3.4.2.

<!-- CHANGED: Added /metrics endpoint for FR-063 Prometheus scrape -->

```text
/metrics
+-- GET /                       Prometheus scrape endpoint (FR-063)
```

**/metrics Mounting Note:** The Prometheus endpoint is mounted **outside** the `/api` authentication nest because Prometheus scrapers cannot perform OIDC login flows. The endpoint is gated by the `SIEM_PROMETHEUS_ENABLED` configuration flag. A background collector task (rather than per-scrape queries) populates the metric families: attestation success rate (mode label), alert counts (severity and state labels), agent fleet size (mode label), and verifier API latency histogram, plus verifier reachability and circuit-breaker gauges. Collector errors against Keylime APIs are swallowed so a scrape never fails.

```text
/ws
+-- GET /events                  WebSocket real-time updates (NFR-021)
```

**Trace:** Implementation -- `keylime-webtool-backend/src/api/routes.rs`

<!-- CHANGED: FR-114 — GET /api/attestations deprecated as an Attestations-view data source (remains available for other consumers); GET /api/attestations/failures is the sole source for the unified Failures list, with the unchanged PaginatedResponse<AttestationFailure> contract defined in 3.4.2 -->

**Attestations Endpoint Note (FR-114):** The Attestations view's unified Failures list (FR-114) is served solely by `GET /api/attestations/failures` (`page`/`page_size`/`result` parameters; `PaginatedResponse<AttestationFailure>` wrapper per 3.4.2, ordered newest-first by `timestamp`). The view MUST NOT fetch `GET /api/attestations` (the unbounded stored-records list): that endpoint is deprecated as an Attestations-view data source per FR-114, but remains available for other, non-Attestations-view consumers for backward compatibility — no new UI consumer of it MUST be introduced on the Attestations view, and its removal is out of scope. `GET /api/attestations/summary` and `/timeline` are unaffected and remain the data sources for the KPIs and hourly chart.

#### 3.4.4 WebSocket Endpoint and Subscription Model

| Property | Value |
|----------|-------|
| Endpoint | `/ws/events` |
| Authentication | JWT access token as query parameter `?token=<access_token>` |
| Channels | `kpis`, `agents`, `alerts`, `policies`, `notifications` |
| Reconnection | Exponential backoff: `2^n * 1000ms`, capped at 30 seconds |

<!-- CHANGED: Added notifications WebSocket channel for real-time notification delivery (FR-100) — pushes ingested Keylime notifications (FR-096) passing the severity threshold so the notification bell badge updates without polling; critical notifications additionally trigger frontend toasts -->
<!-- CHANGED: Clarified notifications unread_count side-effect for FR-124 bulk mark-read — {"type":"notifications.unread_count","data":{"unread_count":N}} after bulk, Operator+ via require_write, idempotent -->

**Notifications Channel Messages:**

| Message | Channel | Trigger | Payload | SRS Trace |
|---------|---------|---------|---------|-----------|
| Ingested notification (new) | `notifications` | ZeroMQ/webhook ingestion passing severity threshold | `{ "type": "notifications.new", "data": { NotificationRecord } }` | FR-100 |
| Unread count (badge) | `notifications` | After `PUT /api/alerts/notifications/:id/read` or bulk `PUT /api/alerts/notifications/read` (FR-124) | `{ "type": "notifications.unread_count", "data": { "unread_count": N } }` | FR-100, FR-124 |

The `notifications.unread_count` message is emitted after every successful single or bulk mark-as-read (including idempotent re-marks) with the caller's current unread count (`count_unread` after commit) so the bell badge reconciles without polling. It is not gated by the severity-threshold `hot_apply`.

**Frontend Hook:** `useWebSocket({ channel, onMessage, enabled })` manages connection lifecycle, automatic reconnection, and JSON message parsing.

**Trace:** Implementation -- `keylime-webtool-backend/src/api/ws.rs`, `keylime-webtool-frontend/src/hooks/useWebSocket.ts`

#### 3.4.5 Frontend Routing

| Path | Component | SRS Trace |
|------|-----------|-----------|
| `/login` | Login | SR-001 |
| `/` | Dashboard | FR-001 |
| `/agents` | AgentList | FR-012 |
| `/agents/:id` | AgentDetail | FR-018 |
| `/attestations` | Attestations | FR-024, FR-114 |
| `/policies` | Policies | FR-033 |
| `/certificates` | Certificates | FR-050 |
| `/alerts` | Alerts | FR-047 |
| `/performance` | Performance | FR-064, FR-095 |
| `/audit` | AuditLog | FR-042 |
| `/integrations` | Integrations | FR-057 |
| `/settings` | Settings | FR-002, FR-006, FR-008 |

All routes except `/login` are wrapped in the `Layout` component (Sidebar + TopBar).

> **Cockpit Deployment Note:** The Cockpit plugin uses `cockpit.location` for hash-based routing instead of React Router. Routes are mapped to the same logical pages but use hash fragments (e.g., `#/agents`, `#/agents/uuid`). The `/login` route is not used — Cockpit handles authentication before the plugin loads. The plugin does not render its own sidebar; Cockpit's global sidebar provides navigation to the plugin entry point.

**Trace:** Implementation -- `keylime-webtool-frontend/src/router.tsx`

#### 3.4.6 Cockpit Bridge Interface Contracts

##### cockpit.http() — REST Proxy Contract

The Cockpit plugin uses `cockpit.http()` to proxy REST API requests through cockpit-bridge. The bridge establishes HTTP connections from the server side, eliminating CORS requirements and keeping mTLS certificates server-side.

**Connection Setup:**

```javascript
const http = cockpit.http({
  address: backendHost,     // e.g., "localhost" or "backend.local"
  port: backendPort,        // e.g., 8080
  tls: {
    authority: { file: "/etc/keylime/certs/cacert.crt" },
    certificate: { file: "/etc/keylime/certs/client-cert.crt" },
    key: { file: "/etc/keylime/certs/client-private.pem" }
  }
});
```

**Request/Response Contract:**

| Property | Value |
|----------|-------|
| Method | `http.get(path, headers)`, `http.post(path, headers, body)`, `http.request({ method, path, headers, body })` |
| Content-Type | `application/json` |
| Response Format | Standard API envelope (3.4.1) — identical to standalone SPA |
| Error Handling | cockpit.http() rejects on HTTP errors; plugin parses error envelope |
| Authentication | No `Authorization: Bearer` header — bridge authenticates via system user identity |

##### websocket-stream1 — WebSocket Proxy Contract

The plugin uses `cockpit.channel()` with `payload: "websocket-stream1"` to establish WebSocket connections through the bridge.

**Channel Setup:**

```javascript
const channel = cockpit.channel({
  payload: "websocket-stream1",
  address: backendHost,
  port: backendPort,
  path: "/ws/events",
  tls: {
    authority: { file: "/etc/keylime/certs/cacert.crt" },
    certificate: { file: "/etc/keylime/certs/client-cert.crt" },
    key: { file: "/etc/keylime/certs/client-private.pem" }
  }
});
```

**Channel Behavior:**

| Property | Value |
|----------|-------|
| Message format | JSON strings — identical to standalone WebSocket (3.4.4) |
| Channels | `kpis`, `agents`, `alerts`, `policies` (same as 3.4.4) |
| Reconnection | Plugin-managed: exponential backoff 2^n * 1000ms, capped at 30s |
| Authentication | No JWT query parameter — bridge authenticates via system identity |
| Channel lifecycle | `channel.addEventListener("message", ...)`, `channel.addEventListener("close", ...)` |

##### TLS Configuration

Certificate paths are read from `/etc/cockpit/keylime.conf` by the plugin at initialization. The configuration file follows INI format:

```ini
[backend]
host = localhost
port = 8080

[tls]
authority = /etc/keylime/certs/cacert.crt
certificate = /etc/keylime/certs/client-cert.crt
key = /etc/keylime/certs/client-private.pem
```

cockpit-bridge reads the certificate files from disk (as the system user) and uses them to establish mTLS connections. The certificate content never reaches the browser — only file paths are passed through the cockpit.js API.

**Trace:** SRS FR-089, FR-090, FR-091, NFR-028; Implementation -- `cockpit-keylime/src/api/cockpitClient.ts`, `cockpit-keylime/src/hooks/useCockpitChannel.ts`

### 3.5 Interaction View

#### 3.5.1 Data Flow: Browser to Keylime

<!-- CHANGED: Data flow updated with repository and cache trait references -->

```text
Browser (SPA)
    |
    | HTTPS (TLS 1.3) + JWT Bearer
    v
Backend (Axum)
    |
    +-- JWT validation (SR-010)
    +-- RBAC permission check (SR-003)
    +-- Cache lookup (CacheBackend, NFR-019)
    |       |
    |       +-- Cache HIT: return cached data
    |       +-- Cache MISS: continue
    |
    +-- Repository query (if persisted data exists, 3.3.11)
    |       |
    |       +-- DB available: return persisted data
    |       +-- DB unavailable: continue to Keylime (NFR-016)
    |
    +-- Circuit breaker check (NFR-017)
    |       |
    |       +-- OPEN: return 503 + cached/stale data
    |       +-- CLOSED/HALF-OPEN: proceed
    |
    +-- mTLS request to Keylime API (SR-004)
    |
    +-- Transform response to domain model
    +-- Write to repository (attestation results only, SR-013)
    +-- Write to cache (CacheBackend, with TTL)
    +-- Audit log entry (AuditRepository, FR-061)
    +-- Return API envelope to browser
```

#### 3.5.2 Data Flow: Frontend State Management

```text
User Action (click, navigate, search)
    |
    v
Page Component
    |
    +-- TanStack React Query (useQuery / useMutation)
    |       |
    |       +-- staleTime: 30s, retry: 1
    |       +-- Automatic cache invalidation
    |       v
    +-- API Module (src/api/*.ts)
    |       |
    |       v
    +-- Axios Client (src/api/client.ts)
    |       |
    |       +-- Request interceptor: inject Bearer token
    |       +-- Response interceptor: unwrap envelope, handle 401
    |       v
    +-- Backend API
    |
    v
Re-render with new data
```

#### 3.5.3 Authentication Flow

Users MAY browse the dashboard with the read-only Viewer role without authenticating when anonymous viewer mode is enabled (`anonymous_viewer = true`, SR-001); the flow below starts when the user signs in or triggers a privileged action.

```text
1. User navigates to /login
2. Login page presents OIDC login (or demo login)
3. Backend redirects to IdP authorization endpoint
4. User authenticates with IdP (+ MFA for Admin, SR-002)
5. IdP redirects to /api/auth/callback with authorization code
6. Backend exchanges code for ID token + access token
7. Backend maps OIDC claims to internal Role (Viewer/Operator/Admin)
8. Backend creates short-lived JWT (15 min, SR-010) with Claims:
   { sub, role, iat, exp, session_id, tenant_id }
9. Frontend stores JWT in sessionStorage
10. All subsequent requests include Authorization: Bearer <JWT>
11. JWT refresh rotation extends session without re-authentication
12. Logout revokes session server-side (SR-011)
```

**Trace:** SRS SR-001, SR-002, SR-010, SR-011

**OIDC Role Mapping (Bootstrap):**

Until IdP group-to-role provisioning is configured, step 7 above uses a bootstrap claim-to-role mapping:

```text
authenticated + MFA claim                ->  Admin
authenticated, no MFA                    ->  Viewer (read-only fallback, SR-002)
unauthenticated (anonymous_viewer=true)  ->  Viewer (read-only, SR-001)
Operator                                 ->  reserved; no bootstrap mapping assigns it
```

* **MFA is verified at login, not deferred.** The backend MUST check the MFA claim (e.g., `amr`, `acr`, or a configurable custom claim) in the ID token before granting Admin (SR-002). A user whose token lacks the claim is not rejected: the session is granted the lowest applicable role (Viewer), preserving read-only access until the user re-authenticates with MFA. Role upgrade always requires a fresh IdP authentication; tokens are never upgraded in-session.
* **Anonymous viewer access is configuration-gated.** `anonymous_viewer = true | false` (default: `true` for internal deployments). When enabled, any request that reaches the backend is granted the read-only Viewer role without a session -- network reachability is the trust boundary. Deployments exposed beyond a trusted network MUST set `anonymous_viewer = false`, which restores authentication on every request. Privileged (Operator/Admin) capabilities always require an authenticated session regardless of this setting (SR-001).
* **Company users are Admin by default.** Any user who completes the OIDC flow against the configured corporate IdP realm with MFA receives Admin. No per-user role administration is required during bootstrap.
* **The mapping is configuration-gated.** `role_mapping = "bootstrap" | "groups"` (default: `bootstrap`), so the later switch to IdP group-based assignment is a configuration change, not a code change.
* **Bootstrap mode is time-boxed.** It MUST be replaced by group-based mapping before exposure beyond the corporate realm, and the threat model MUST record the admin-by-default posture as an accepted, time-boxed risk.
* **Operator remains in the RBAC model** (SR-003, section 3.6.2) and in code; only its assignment is deferred.
* **Audit actor.** With sessions in place, the audit log records the authenticated identity (`sub` / email claim) as the actor of every mutating action.

**Trace:** SRS SR-001, SR-002, SR-003

<!-- CHANGED: Added bootstrap OIDC role mapping to 3.5.3 -- Admin by default for MFA-authenticated company users, Viewer fallback when the MFA claim is missing, Operator deferred, mapping gated by configuration -->
<!-- CHANGED: Added anonymous viewer mode to 3.5.3 -- unauthenticated requests receive the read-only Viewer role when anonymous_viewer is enabled; the strict SR-001 posture applies when it is disabled -->

**Cockpit Authentication Flow (Alternative):**

```text
1. User navigates to Cockpit at :9090
2. Cockpit login page presents PAM authentication (username + password)
3. PAM validates credentials (+ MFA if configured, e.g., pam_google_authenticator)
4. Cockpit establishes authenticated session, starts cockpit-bridge as the system user
5. User clicks "Keylime Attestation" in Cockpit sidebar → plugin iframe loads
6. Plugin calls cockpit.user() to retrieve system user identity and groups
7. Plugin sends API requests via cockpit.http() — no Authorization header needed
8. cockpit-bridge proxies requests with system user context
9. Backend maps system user/groups to RBAC role (Viewer/Operator/Admin)
10. Session lifetime governed by Cockpit session (not JWT)
11. Cockpit logout terminates bridge → plugin session ends immediately
```

**Trace:** SRS SR-030, FR-092

#### 3.5.4 Data Flow: Background Attestation Recording

The backend spawns a long-lived Tokio task at startup that records attestation observations independently of frontend API requests, ensuring the time-series attestation history (FR-024) is complete regardless of dashboard usage.

```text
tokio::spawn(background_observation_loop)
    |
    +-- tokio::time::interval(observation_interval)  // Default: 30s (FR-087)
    |
    +-- Every tick:
    |   +-- Acquire KeylimeClient via AppState::keylime()
    |   +-- Fetch agent list from Verifier API
    |   +-- For each agent:
    |   |   +-- Check dedup tracker (HashMap<Uuid, (Instant, AttestationResult)>)
    |   |   |       |
    |   |   |       +-- Same result within 30s: SKIP (dedup)
    |   |   |       +-- State changed OR interval elapsed: RECORD
    |   |   |
    |   |   +-- Store observation via AttestationRepository::store_result()
    |   |   +-- Update dedup tracker entry
    |   |   +-- Evaluate alert generation (FR-115): state transitions, FR-099 severity_level/last_event_id changes, FR-011 thresholds over the fresh fleet snapshot
    |   |
    |   +-- Every 10th tick (5 min / 30s = 10):
    |       +-- Full fleet reconciliation sweep (NFR-020)
    |       +-- Compare cached state against Verifier, log corrections
    |       +-- Fetch Registrar agent UUID list (read-only)
    |       +-- Compare Verifier and Registrar UUID sets: one-source UUIDs -> info notification + audit entry (FR-120)
    |
    +-- tokio::select! { _ = interval.tick() => ..., _ = shutdown_rx => break }
```

**Relationship to existing requirements:**

| Requirement | Relationship |
|-------------|-------------|
| NFR-007 (Polling Fallback) | Background task reuses the same 30s polling cadence; both operate in polling mode against the Verifier API |
| NFR-020 (Reconciliation) | The 5-minute reconciliation sweep is performed by the background task as a superset of the per-tick observation — every 10th tick performs a full fleet comparison |
| FR-024 (Attestation Analytics) | The background task is the primary data producer for `AttestationRepository`, ensuring timeline charts have continuous data |
| NFR-006 (Event-Driven Ingestion) | When ZeroMQ event-driven ingestion is available, the background task serves as the fallback/reconciliation mechanism rather than the primary data path |
| FR-115 (Alert Generation) | The observation task is a mandatory alert trigger source: it feeds state transitions and FR-099 field changes into the same generation service as the notification pipeline, so polling-detected failures alert even when no notification channel is enabled |
| FR-120 (Registration Drift) | The same sweep compares the Verifier and Registrar UUID sets (FR-119 union); a UUID present in only one source is recorded once per drift episode as an info-level notification plus an audit entry, mirroring FR-101 and never raising a critical alert |

**Reuse of `record_agent_observations()`:** The background task calls the same `pub(crate) async fn record_agent_observations(state: &AppState)` used by the attestation API handlers. This function iterates agents, consults the dedup tracker on `AppState`, and stores results via `AttestationRepository::store_result()`. Sharing this function guarantees identical observation logic whether triggered by an API request or the background task.

**Dedup Tracker:** `AppState` holds an `attestation_tracker: Arc<Mutex<HashMap<Uuid, (Instant, String)>>>` that maps each agent UUID to its last recorded observation timestamp and result. The tracker prevents redundant writes when an agent's state has not changed and fewer than 30 seconds have elapsed since the last recording. State changes (e.g., `pass` → `fail`) bypass the interval check and record immediately.

**Alert Evaluation Hook (FR-115):** Alert evaluation runs inside the shared `record_agent_observations()` path after the store/dedup decision, so background cycles and on-demand handler invocations generate alerts identically. A recorded state transition or FR-099 field change becomes a generation trigger; an FR-087 dedup-suppressed tick produces no trigger and therefore no occurrence increment. Threshold evaluation (FR-011) runs once per cycle over the fleet snapshot assembled from that cycle's observations, and per-agent consecutive failure/timeout counters are updated from the same recorded observations.

**Graceful Shutdown:** The task uses `tokio::select!` to race the interval tick against a shutdown signal (`tokio::sync::watch` or `broadcast` channel). On receiving the shutdown signal, the task breaks out of the loop, logs the number of observations recorded during its lifetime, and drops cleanly. No in-flight Verifier API calls are aborted — the current tick completes before shutdown.

**Configurable Interval:** The observation interval is read from `AppConfig::keylime::observation_interval_secs` (default: 30). Changing this value requires a restart; runtime hot-reload is not supported for the background task interval.

**Trace:** SRS FR-087, FR-024, NFR-006, NFR-007, NFR-020; Implementation -- `keylime-webtool-backend/src/api/handlers/attestations.rs`

<!-- CHANGED: New section — Data Flow: Keylime Notification Ingestion -->

#### 3.5.5 Data Flow: Keylime Notification Ingestion

Keylime delivers revocation notifications push-only over three channels: ZeroMQ PUB/SUB (`tcp://{zmq_ip}:{zmq_port}`, default 8992), webhook HTTP POST (Verifier `[revocations] webhook_url`), and agent-REST fan-out (`POST /v{version}/notifications/revocation` sent to every enrolled agent). The backend consumes the first two; the agent-REST channel targets Keylime agents directly and is only monitored for health (FR-046). Upstream Keylime provides no REST endpoint to retrieve past notifications and does not persist them, making the backend the system of record for notification history.

```text
ZeroMQ subscriber (NFR-006)      Verifier [revocations] webhook_url
        |                                   |
        |        {"msg": ..., "signature": ...} envelope
        +-----------------+-----------------+
                          |
          POST /api/integrations/notifications/revocation (FR-097)
                          |
                          v
              Signature verification (SR-031)
                  |                       |
           valid  v                       v  invalid / empty
          Dedup check (dedup_key)    Quarantine store + CRITICAL
                  |                  audit event (FR-042)
      new event   v      duplicate: DROP (counted)
          Persist notification record (FR-096)
                  |
          Severity / type mapping (FR-098)
                  |
          Create or merge alert via FR-115 generation service (dedup key; severity = higher of existing/incoming)
                  |
          WebSocket fan-out on `notifications` channel (FR-100)
                  |
          Bell badge update + critical toast (FR-009)
```

**Channel notes:**

* The wire format on both consumed channels is the JSON envelope `{"msg": <JSON string>, "signature": <RSA signature>}`; the inner `msg` object carries `type` (`revocation` | `comm_error`), `agent_id`, `ip`, `port`, `tpm_policy`, `meta_data`, `event_time`, and — when a failure event is attached — `event_id`, `severity_label`, and `context`.
* Keylime severity labels (`info` through `emergency`) are configurable per Verifier deployment (`severity_labels` / `severity_policy` in verifier.conf); the dashboard severity mapping (3.3.9) is therefore administrator-configurable (FR-098).
* The webhook receiver responds `202 Accepted` for syntactically valid envelopes so the Verifier does not retry (Keylime treats only 200/202 as success); signature-verification failures are quarantined rather than reflected as HTTP errors (SR-031).
* Notification payloads carry no sequence number; ordering relies on `event_time` and the 5-minute reconciliation sweep (NFR-020). Externally deleted agents are detected by that same sweep (FR-101) because upstream Keylime emits no deletion notification.
* When neither push channel is enabled, the Verifier's persisted failure summary (`severity_level`, `last_event_id` surfaced per FR-099) and the background observation task (3.5.4) remain the fallback signal paths; both MUST feed the FR-115 generation service as `polling`-source triggers (not display-only), and their dedup keys merge with notification triggers for the same failure so a late-arriving notification never duplicates a polling-created alert.

**Trace:** SRS FR-046, FR-096–FR-101, NFR-006, NFR-029, SR-031; Implementation -- `keylime-webtool-backend/src/services/notification_ingest.rs`, `keylime-webtool-backend/src/api/handlers/integrations.rs`

<!-- CHANGED: Added Direct Mode data flow for FR-102 through FR-108 and NFR-030 -->
<!-- CHANGED: Corrected Verifier path prefix (no /api — that prefix exists only in the dashboard backend URL space) and reactivate sub-path after frontend implementation feedback -->

#### 3.5.6 Data Flow: Direct Mode (Browser to Keylime)

Direct Mode removes every server-side element of the 3.5.1 flow. The browser is the HTTP client of the Keylime services; there is no JWT validation, RBAC, cache, repository, circuit breaker, or audit step because none of those components is deployed.

```text
Browser (SPA, Direct Mode active)
    |
    +-- Settings loaded from localStorage (FR-103): mode flag, verifierUrl, registrarUrl
    |
    +-- Polling loops (TanStack Query refetchInterval, NFR-007 pattern)
    |       |
    |       +-- Fleet read: GET {verifierUrl}/v2.0/agents (FR-104)
    |       +-- Agent detail: GET {verifierUrl}/v2.0/agents/{id} (FR-104)
    |       +-- Registrar read: GET {registrarUrl}/v2.0/agents[/{id}] (FR-104)
    |       +-- Health probes: light requests every 1s (FR-108)
    |
    +-- TLS: mTLS with browser-held client certificate to Verifier (SR-032)
    |       +-- Certificate missing/rejected -> inline import guidance (FR-107)
    |
    +-- KPI aggregation computed client-side (3.7.2 semantics) (FR-104)
    |
    +-- Agent management, direct calls (FR-105)
            +-- POST {verifierUrl}/v2.0/agents/{id}   (add)
            +-- PUT  {verifierUrl}/v2.0/agents/{id}/reactivate   (reactivate)
            +-- DELETE {verifierUrl}/v2.0/agents/{id} (delete; when the FR-109 chained
            |       option is checked, followed by the Registrar delete below)
            +-- DELETE {registrarUrl}/v2.0/agents/{id}    (registered-agent delete; standalone
                    action or chained step after the Verifier delete, FR-109)
            +-- confirmation dialog before destructive operations; no audit trail
```

**Trace:** SRS FR-102, FR-103, FR-104, FR-105, FR-107, FR-108, FR-109, NFR-030, SR-032; Implementation -- `keylime-webtool-frontend/src/` (direct-mode API client, settings store, mode indicator)

### 3.6 State Dynamics View

#### 3.6.1 Agent State Machine

See Section 3.3.3 for state enumeration. The agent state machine is owned by Keylime (not the dashboard). The dashboard observes and visualizes state transitions but does not drive them, except for operator actions (FR-019):

| Action | Effect on Keylime |
|--------|------------------|
| Reactivate | `PUT /v2/agents/{id}/reactivate` -- resets agent to Start for re-attestation; upstream permits reactivate from the Start, Get Quote, Get Quote (retry), Provide V, and Provide V (retry) states |
| Stop | Pauses attestation monitoring |
| Delete | `DELETE /v2/agents/{id}` -- removes from verifier; when the FR-109 chained option is checked, followed by `DELETE /v2/agents/{id}` on the Registrar (registration removal) |

<!-- CHANGED: Corrected Reactivate to the upstream /reactivate sub-path per keylime/web/verifier_server.py _v2_agent_routes and APPROVED_REACTIVATE_STATES in keylime/common/states.py -->

<!-- CHANGED: Added FR-109 chained delete to the Delete row — the delete confirmation dialog offers an optional Registrar registration removal; the backend delete action handler chains `DELETE {registrarUrl}/v2/agents/{id}` after the Verifier deletion when the `remove_registration` flag is set. Registrar 404 is an idempotent no-op; Registrar failure does not roll back the Verifier deletion and surfaces a warning with retry. Both deletions produce separate audit entries (FR-042) in standard mode; in Direct Mode the frontend issues both calls directly (FR-105) with no audit trail (SR-032). Default remains verifier-only, matching upstream keylime_tenant -c delete semantics. -->

**Chained Delete Ordering (FR-109):** The Verifier deletion is always executed first and the Registrar deletion second, because the Registrar registration is only redundant once the agent no longer exists in the Verifier. The two deletions are not transactional: a Registrar deletion failure leaves the Verifier deletion in place (Keylime offers no rollback API), so the failure is surfaced as a warning with a retry affordance targeting the remaining registration.

#### 3.6.2 Alert Lifecycle State Machine

```text
New --> Acknowledged --> UnderInvestigation --> Resolved
 |          |                  |
 |          |                  +---------------> Dismissed
 |          +---------------------------------> Dismissed
 +-------------------------------------------> Dismissed
```

**Transition Rules:**

| Action | Valid Source States | Target State | Side Effects |
|--------|-------------------|--------------|--------------|
| Acknowledge | `New` | `Acknowledged` | Sets `acknowledged_timestamp` |
| Investigate | `New`, `Acknowledged` | `UnderInvestigation` | Sets `acknowledged_timestamp` if null; optionally sets `assigned_to` |
| Resolve | Any non-terminal | `Resolved` | Optionally sets `resolution` reason |
| Dismiss | Any non-terminal | `Dismissed` | -- |
| Escalate | Any non-terminal | *(unchanged)* | Increments `escalation_count` |
| Record occurrence (FR-115) | Any non-terminal | *(unchanged)* | Increments `occurrence_count`, advances `last_seen_timestamp`, raises severity to the higher value; lifecycle state, assignee, and notes untouched |
| Auto-resolve (FR-049) | Any non-terminal except manually escalated | `Resolved` | Fires only when the FR-115 clearing condition for the alert's dedup key is met; sets `auto_resolved` and the resolution reason |

**Terminal States:** `Resolved` and `Dismissed` reject all further transitions. Auto-resolve MUST NOT reopen or mutate a terminal alert; a later trigger for the same dedup key creates a new alert (FR-115).

**Escalation SLA Defaults (FR-048):** CRITICAL 15 minutes, WARNING 60 minutes, INFO no automatic escalation unless configured. The escalation chain is an administrator-configured ordered recipient list per severity; an alert with no configured chain still records each escalation attempt in the audit log and raises the CRITICAL meta-alert when the chain is exhausted.

**Summary Computation:** The `critical`, `warnings`, and `info` counters returned by `GET /api/alerts/summary` count **all** alerts of their respective severity regardless of lifecycle state (including `Resolved` and `Dismissed`), matching the totals shown in the Alert Center list. The Dashboard "Urgent Alerts" KPI sums only **active** (non-terminal) `critical + warnings` to represent alerts currently needing attention; its subtitle displays the per-severity breakdown (e.g., "2 critical, 2 warnings"). All three severity counters are returned by `GET /api/alerts/summary`.

**Trace:** Implementation -- `keylime-webtool-backend/src/models/alert_store.rs`

<!-- CHANGED: Policy approval lifecycle reworded — two-person rule removed; Admin authorization alone suffices; approval states remain only for optional change-management gating (FR-041) -->
#### 3.6.3 Policy Approval Lifecycle

With the two-person rule removed, an Admin applies policy changes directly. The approval states below exist only when optional external change-management gating (FR-041) is enabled; otherwise the lifecycle collapses to `Draft --> Applied`.

```text
Draft --> PendingApproval --> Approved --> Applied
                |
                +----------> Rejected
                |
                +----------> Expired (change-management gating window)
```

**Constraint (SR-003, SR-021):** Only the Admin role MAY submit, approve, or apply a policy change. Any Admin — including the drafter — MAY approve; no second approval is required.

**Trace:** SRS FR-041, SR-003, SR-021

#### 3.6.4 Connection Mode State Machine

<!-- CHANGED: Added connection mode state machine for the Direct Mode environment toggle extension (FR-102) -->

The Settings page environment segmented control (FR-074) selects the operating mode. Transitions require an explicit apply action and persist the mode flag so page-load auto-detection does not rely on URL comparison.

```text
            apply                    apply
  Mock ------------------> Production ------------------> Direct
   ^                          |  ^                          |
   |        apply             |  |        apply             |
   +--------------------------+  +--------------------------+
```

| Source State | Event | Target State | Persistent Side Effects |
|--------------|-------|--------------|------------------------|
| Mock / Direct | User selects Production + Apply (FR-074) | Production | URL presets applied; backend settings API used (FR-072) |
| Production / Direct | User selects Mock + Apply (FR-074) | Mock | Mock URL presets applied via backend |
| Mock / Production | User selects Direct + Apply (FR-102) | Direct | Mode flag + Verifier/Registrar URLs persisted in localStorage (FR-103); Backend URL field not rendered |

**State applicability:** Direct is production-only — no transition may carry mock defaults into Direct (SR-032, FR-102). From Direct, switching back to Mock/Production restores backend-driven operation and the persisted mode flag is cleared or overwritten accordingly.

**Trace:** SRS FR-072, FR-074, FR-102, FR-103

### 3.7 Algorithm View

#### 3.7.1 Attestation Timeline Distribution

The attestation timeline (FR-024) distributes event counts across hourly buckets using a deterministic variation algorithm. Since the backend does not yet persist attestation history, current agent states provide baseline totals.

**Algorithm:**

1. Count total successful and failed agents from Verifier state.
   * Pull-mode: `GET_QUOTE` = success; `FAILED`, `INVALID_QUOTE`, `TENANT_FAILED` = failure.
   * Push-mode: `accept_attestations` flag determines pass/fail; absence of attestation submissions beyond the expected interval determines timeout.
2. Compute the number of hourly buckets from the requested time range.
3. Generate per-bucket weights:
   `weight(i) = (1 + 0.5 * sin(i * 0.9)) * jitter(i)`
   where `jitter(i) = 0.7 + ((i * 2654435761) >> 16 mod 100) / 100 * 0.6` (range [0.7, 1.3]).
4. Normalize weights so buckets sum exactly to the total count.
5. Correct rounding error by distributing remainder to buckets with the largest fractional parts.

**Supported Time Ranges:** `1h`, `6h`, `24h`, `7d`, `30d`.

**Trace:** Implementation -- `keylime-webtool-backend/src/api/handlers/attestations.rs`

#### 3.7.2 Dashboard KPI Fallback Computation

The frontend derives attestation KPIs from agent state data when no attestation history endpoint is available (FR-001):

| KPI | Computation | Color |
|-----|------------|-------|
| Total Agents | `paginated_response.total_items` or `agents.length` | — |
| Failed Attestations | Count of agents in `failed`, `invalid_quote`, `tenant_failed` (pull) or `fail` (push) state | Red |
| Timed-Out Attestations | Count of agents in `timeout` (push) state | Orange |
| Success Rate | `((total - failed - timed_out) / total) * 100` | — |
| Urgent Alerts | From `GET /api/alerts/summary` -> `critical + warnings` count; subtitle shows per-severity breakdown (e.g., "2 critical, 2 warnings") | — |
| Alert Center: Critical | From `GET /api/alerts/summary` -> `critical` (all states) | — |
| Alert Center: Warnings | From `GET /api/alerts/summary` -> `warnings` (all states) | — |
| Alert Center: Info | From `GET /api/alerts/summary` -> `info` (all states) | — |

**Rationale:** Ensures the dashboard displays meaningful data before TimescaleDB attestation history persistence is implemented.

**Trace:** Implementation -- `keylime-webtool-frontend/src/pages/Dashboard/Dashboard.tsx`

#### 3.7.3 Circuit Breaker Pattern

The Keylime API client implements a circuit breaker (NFR-017) to prevent cascading failures:

```text
CLOSED --[failure_count >= threshold]--> OPEN
OPEN   --[reset_timeout elapsed]------> HALF_OPEN
HALF_OPEN --[request succeeds]--------> CLOSED
HALF_OPEN --[request fails]-----------> OPEN
```

| Parameter | Default | Description |
|-----------|---------|-------------|
| `failure_threshold` | 5 | Consecutive failures to open circuit |
| `reset_timeout` | 60s | Time before attempting recovery |

**Health Probes (FR-077):** The `KeylimeClient` exposes `probe_verifier()` and `probe_registrar()` methods that perform lightweight HTTP status-code-only checks, bypassing the circuit breaker. These are used by the integrations health endpoint so connectivity status always reflects real reachability, even when the circuit breaker is open due to prior failures or response deserialization mismatches across Keylime versions.

**Trace:** Implementation -- `keylime-webtool-backend/src/keylime/client.rs`

#### 3.7.4 Audit Log Hash Chain

Each audit entry (FR-061, SR-015) is linked to its predecessor via SHA-256:

```text
entry_hash = SHA-256(id + timestamp + severity + actor + action +
                     resource + source_ip + result + previous_hash)
```

* The first entry uses a well-known genesis hash.
* `verify_chain()` replays the chain and detects tampering or gaps.
* Optional RFC 3161 timestamp anchoring and Rekor integration for immutable storage.

**Trace:** Implementation -- `keylime-webtool-backend/src/audit/logger.rs`

### 3.8 Resource View

#### 3.8.1 Backend Configuration Hierarchy

<!-- CHANGED: Homogenized backend configuration hierarchy to Rust Keylime agent parity — env vars (KEYLIME_WEBTOOL_*) highest > TOML file layer (/usr/etc + /etc hierarchy with conf.d glob) > defaults; KEYLIME_WEBTOOL_CONFIG override replaces file layer; Admin FE persists to canonical /etc/keylime-webtool/config.toml with atomic writes and masking; added TOML example and Startup logging -->

```rust
AppConfig
+-- server
|   +-- host: String              // Default: "0.0.0.0"
|   +-- port: u16                 // Default: 8080
|   +-- tls_cert: Option<PathBuf>
|   +-- tls_key: Option<PathBuf>
+-- keylime
|   +-- verifier_url: String      // Default: "http://localhost:3000" (runtime-configurable, FR-072)
|   +-- registrar_url: String     // Default: "http://localhost:3001" (runtime-configurable, FR-072)
|   +-- mtls: Option<MtlsConfig>  // Runtime-configurable (FR-073)
|   |   +-- cert: PathBuf
|   |   +-- key: String           // HSM/Vault URI (SR-005, SR-006) or file path
|   |   +-- ca_cert: PathBuf
|   +-- timeout_secs: u64         // Default: 30
|   +-- observation_interval_secs: u64  // Default: 30 (FR-087, aligned with NFR-007)
|   +-- circuit_breaker
|       +-- failure_threshold: u32  // Default: 5
|       +-- reset_timeout_secs: u64 // Default: 60
+-- database                                              # <!-- CHANGED -->
|   +-- enabled: bool             // Default: true; false = in-memory repositories (3.3.11)
|   +-- url: String               // PostgreSQL connection string (required when enabled)
|   +-- pool_size: u32            // Default: 20
|   +-- connect_timeout_secs: u64 // Default: 5
+-- cache                                                  # <!-- CHANGED -->
|   +-- backend: String           // "redis" | "memory"; Default: "redis" (3.3.11)
|   +-- redis_url: String         // Required when backend = "redis"
|   +-- ttl_agent_list_secs: u64  // Default: 10 (NFR-019)
|   +-- ttl_agent_detail_secs: u64 // Default: 30 (NFR-019)
|   +-- ttl_policies_secs: u64    // Default: 60 (NFR-019)
|   +-- ttl_certs_secs: u64       // Default: 300 (NFR-019)
+-- auth
|   +-- oidc
|   |   +-- issuer: String
|   |   +-- client_id: String
|   |   +-- client_secret: String
|   |   +-- redirect_uri: String
|   +-- jwt_secret: String
|   +-- session_timeout_secs: u64 // Default: 900 (SR-010)
|   +-- mfa_required_for_admin: bool // Default: true (SR-002)
+-- audit
|   +-- log_retention_days: u32   // Default: 365 (SR-026)
|   +-- hash_algorithm: String    // Default: "sha256"
|   +-- rfc3161_timestamp_url: Option<String>
|   +-- rekor_url: Option<String>
+-- integrations
    +-- siem
    |   +-- syslog_endpoint: Option<String>
    |   +-- splunk_hec_endpoint: Option<String>
    |   +-- splunk_token: Option<String>
    |   +-- prometheus_enabled: bool // Default: true
    +-- slack_webhook_url: Option<String>
    +-- email: Option<EmailConfig>
```

**Configuration Hierarchy (FR-075) — Rust Agent Parity:** The backend MUST mirror the Rust Keylime agent's layered config (`keylime/src/config/base.rs::config_get_setting`, `file_config.rs::FileConfigBuilder`, `env.rs::EnvConfig`): compiled `AppConfig::default()` (lowest) ← file layer ← environment layer (highest). The file layer is built by `FileConfigBuilder` loading, in order, `/usr/etc/keylime-webtool/config.toml`, `/usr/etc/keylime-webtool/conf.d/*.toml` (lexicographic glob), `/etc/keylime-webtool/config.toml`, `/etc/keylime-webtool/conf.d/*.toml` (canonical), each `File::new(path, FileFormat::Toml).required(false)` — missing files silently skipped, later files override earlier (`Config::builder().add_source` order guarantees last wins). If `KEYLIME_WEBTOOL_CONFIG` (`GLOBAL_CONFIG_OVERRIDE_ENV_VAR` analogue) is set to a non-empty value, the file layer MUST be replaced entirely by `File::new(&env_cfg, FileFormat::Toml).required(true)` (mirroring `file_config.rs:77-96`); the four system paths MUST be ignored, a `warn!` MUST log "Configuration replaced by KEYLIME_WEBTOOL_CONFIG: <path>", and a missing file MUST cause startup failure with `MissingEnvConfigFile`. Otherwise the builder is `Config::builder().add_source(AppConfig::default()).add_source(file_layer).add_source(EnvConfig::new())` where `EnvConfig` is `Environment::with_prefix("KEYLIME_WEBTOOL").separator(".").prefix_separator("_")` (mirroring `env.rs:15-16`), so `KEYLIME_WEBTOOL_KEYLIME_VERIFIER_URL` maps to `keylime.verifier_url` and `KEYLIME_WEBTOOL_SERVER_PORT` to `server.port`. On startup the backend MUST log every resolved key with its effective value (secrets redacted) and source (`default` | `file:/path` | `environment`) at `info` level. Persistence: Admin writes via `PUT /api/settings/keylime`, `/certificates`, and `/environment` (FR-072, FR-073, FR-116) MUST serialize the updated `AppConfig` to the canonical file — `/etc/keylime-webtool/config.toml` when `KEYLIME_WEBTOOL_CONFIG` is unset, otherwise the file pointed to by `KEYLIME_WEBTOOL_CONFIG` — via atomic `write(temp) + rename` on `spawn_blocking`; the development fallback `~/.config/keylime-webtool/config.toml` MAY be used only when the canonical path is not writable, and the backend MUST log the chosen persistence path. Write failures MUST `warn!` but MUST NOT fail the API request (value stays effective in-memory until restart). The canonical file is the single source of truth for the file layer; snippet files in `conf.d/` are read-only operator-managed drop-ins and MUST NOT be written by the settings API.

**Environment Settings Surface (FR-116):** The backend exposes an Admin-only inventory of every FR-075-governed setting via `GET /api/settings/environment`. Each entry (`EnvironmentSettingView`) carries the TOML key, environment variable name, description, effective value (secret-class `set`/`unset` only), resolved source (`environment` when an env var masks any file/default value, otherwise `file:/path` of the winning file layer entry, otherwise `default`), the masked file value if masked, and mutability class (`hot_apply` | `restart_required` | `read_only`). A setting whose effective source is `environment` MUST be classified `read_only` regardless of its base class and the UI MUST render it read-only with an "overridden by environment" badge. Editable settings are held in `AppState` as `Arc<RwLock<EnvironmentSettings>>` so `hot_apply` (e.g., `attestation_failures_max_page_size`) takes effect on subsequent requests while `restart_required` (e.g., `observation_interval_secs`) persists to the canonical TOML file and applies at next startup. `PUT /api/settings/environment` validates atomically (intervals `1..=3600`, page-size cap `1..=1000`; no partial apply; rejects masked keys with `400`/`403` identifying them), swaps `EnvironmentSettings`, persists via the FR-075 atomic-write path, and appends a `config_change` audit entry (FR-042) with changed keys (secrets redacted). Secrets (`JWT_SECRET`, `OIDC_CLIENT_SECRET`, `SIEM_SPLUNK_TOKEN`) and `KEYLIME_WEBTOOL_CONFIG` are always `read_only` and never returned/logged. Views consuming Verifier/Registrar URLs MUST read from the live `KeylimeClient` / `AppState` effective config (3.3.1), never from `std::env` at request time.

**TOML File Example (FR-075):** The canonical file mirrors `keylime-agent.conf` structure — `[section]` tables with lowercase keys; every env var maps by uppercasing and prefixing `KEYLIME_WEBTOOL_` (e.g., `KEYLIME_WEBTOOL_KEYLIME_VERIFIER_URL` overrides `keylime.verifier_url`). The backend's `settings_store` serializes `AppConfig` to this file; `conf.d/` drop-ins are operator-managed and never written by the settings API.

```toml
# /etc/keylime-webtool/config.toml — canonical production file (FR-075)
# All keys can be overridden by KEYLIME_WEBTOOL_<SECTION>_<KEY> env vars (highest priority)

[server]
host = "0.0.0.0"
port = 8080

[keylime]
verifier_url = "https://verifier.prod:8881"   # env: KEYLIME_WEBTOOL_KEYLIME_VERIFIER_URL
registrar_url = "https://registrar.prod:8891"  # env: KEYLIME_WEBTOOL_KEYLIME_REGISTRAR_URL
timeout_secs = 30
observation_interval_secs = 30                # Admin-mutable via FE (restart_required)
attestation_failures_max_page_size = 100      # Admin-mutable via FE (hot_apply)

[keylime.mtls]
cert = "/etc/keylime/certs/client-cert.crt"   # env: KEYLIME_WEBTOOL_KEYLIME_MTLS_CERT
key = "/etc/keylime/certs/client-private.pem" # env: KEYLIME_WEBTOOL_KEYLIME_MTLS_KEY
ca_cert = "/etc/keylime/certs/cacert.crt"     # env: KEYLIME_WEBTOOL_KEYLIME_MTLS_CA_CERT

[database]
url = "postgres://keylime:secret@db:5432/keylime"  # env: KEYLIME_WEBTOOL_DATABASE_URL

[cache]
backend = "redis"
redis_url = "redis://cache:6379"              # env: KEYLIME_WEBTOOL_CACHE_REDIS_URL

[auth]
jwt_secret = "change-me"                      # env: KEYLIME_WEBTOOL_AUTH_JWT_SECRET (read_only, never logged)
```

Environment override examples (highest priority, per `env.rs`):

```bash
# Override file values without editing the file (e.g., container/K8s deployment)
export KEYLIME_WEBTOOL_KEYLIME_VERIFIER_URL="https://verifier.override:8881"
export KEYLIME_WEBTOOL_KEYLIME_REGISTRAR_URL="https://registrar.override:8891"
export KEYLIME_WEBTOOL_SERVER_PORT=9090
# Point to a custom config file (replaces /etc + /usr/etc hierarchy)
export KEYLIME_WEBTOOL_CONFIG="/opt/custom/webtool.toml"
```

**Trace:** Implementation -- `keylime-webtool-backend/src/config.rs`, `keylime-webtool-backend/src/settings_store.rs`

#### 3.8.2 Frontend vs Backend Settings Taxonomy

**Backend Configuration (FR-075, SDD 3.8.1):** All dashboard-backend settings (server host/port/TLS, Keylime URLs/mTLS/timeouts/observation interval/circuit breaker, DB/cache, auth/JWT/OIDC, audit, SIEM) are governed by the hierarchical TOML+env model (FR-075). They are deployed via `/etc/keylime-webtool/config.toml` + `conf.d/*.toml` + `KEYLIME_WEBTOOL_*` env vars, and are Admin-mutable through the FE Settings section (FR-072, FR-073, FR-116), which persists to the canonical file with environment override masking (FR-075).

**Frontend Preferences (FR-078–FR-080, FR-008, FR-006):** Visualization preferences (theme FR-008, timezone FR-078, date format FR-079, time format FR-080, auto-refresh FR-006) are **frontend-local** and live in `visualizationStore` → `localStorage` only. They are not backend configuration, have no TOML/env representation, and require no Admin role. The Settings → Visualization section edits them directly; effective precedence is `localStorage` > `default` (no env/file layer). This separation prevents conflating user-specific display choices with fleet-wide backend topology.

| Variable | Description | Default |
|----------|-------------|---------|
| `VITE_API_BASE_URL` | Backend API base URL (build-time default; runtime Backend URL from FR-072 effective config via localStorage when not in Direct Mode) | `""` (same origin) |
| `VITE_WS_URL` | WebSocket server URL | `ws://${window.location.host}/ws` |

The Backend URL is also runtime-configurable via the Settings page (FR-072) within the backend hierarchy; the `Axios` client reads the effective backend URL from localStorage (populated from the backend's effective config at login) and uses the Vite dev server proxy to avoid CORS failures during development.

**Dev Server Proxy** (Vite):

* `/api/*` -> `http://localhost:8080` (API backend, avoids CORS in dev mode)
* `/ws/*` -> `ws://localhost:8080` (WebSocket)

**Direct Mode Configuration (FR-102, FR-103):** When Direct Mode is active, the frontend persists `directMode` (mode flag), `directVerifierUrl`, and `directRegistrarUrl` in localStorage; the Axios backend client and backend settings API are bypassed entirely, and a dedicated fetch client issues direct Keylime requests with polling via the same TanStack Query wiring as the auto-refresh path. The auto-refresh wiring below applies unchanged to Direct Mode: the configured `refetchInterval` drives all direct reads (FR-104) and the 1-second health probes (FR-108).

**Auto-Refresh Wiring:** The `visualizationStore` `autoRefresh` and `refreshInterval` settings are connected to `QueryClient.setDefaultOptions({ queries: { refetchInterval } })` in `App.tsx`, so all TanStack React Query hooks automatically poll at the configured interval when auto-refresh is enabled. When auto-refresh is disabled, `refetchInterval` is set to `false`, which stops all automatic polling. The refresh interval configuration control in the Settings page is also disabled (non-interactive) while auto-refresh is off, since the interval value has no effect.

**Trace:** Implementation -- `keylime-webtool-frontend/vite.config.ts`, `keylime-webtool-frontend/src/App.tsx`

#### 3.8.3 Cache TTL Strategy (NFR-019)

| Namespace | TTL | Rationale |
|-----------|-----|-----------|
| Agent List | 10s | Fleet view requires near-real-time state |
| Agent Detail | 30s | Detail view tolerates moderate staleness |
| Policies | 60s | Policies change infrequently |
| Certificates | 300s | Certificate data is quasi-static |

<!-- CHANGED: Cache TTL strategy updated with CacheBackend trait reference -->
Cache TTLs are applied through the `CacheBackend` trait (3.3.11). The `RedisCacheBackend` implementation stores entries in Redis namespaced key spaces using native `SETEX`/`EXPIRE`; the `InMemoryCacheBackend` uses `DashMap` entries with a background `tokio::time::interval` sweep task. Callers pass the appropriate TTL from the configuration (3.8.1) when calling `CacheBackend::set`. The tiered TTL table above is backend-agnostic.

**Trace:** Implementation -- `keylime-webtool-backend/src/storage/cache.rs`, `keylime-webtool-backend/src/repository/cache.rs`

#### 3.8.4 Concurrent Log Fetch Limit (NFR-023)

Maximum 5 parallel concurrent log fetches to the Verifier API, enforced via Tokio semaphore. Prevents overwhelming the Verifier when multiple agents request IMA/boot logs simultaneously.

---

## 4. Design Rationale

| Decision | Rationale | SRS Trace |
|----------|-----------|-----------|
| Rust (Axum) for backend | Memory safety without GC, `#![forbid(unsafe_code)]`, async performance for 10K WebSocket connections | SR-023, NFR-005 |
| React + TypeScript for frontend | Type safety, component reuse, ecosystem maturity for SPA | NFR-004 |
| Zustand for client state | Lightweight, no boilerplate, supports localStorage persistence for settings | FR-008 |
| TanStack React Query for server state | Automatic cache invalidation, stale-while-revalidate, retry logic; `refetchInterval` wired to auto-refresh settings (`false` when disabled) | NFR-001, FR-006 |
| In-memory AlertStore (pre-DB) | Enables full alert lifecycle development before TimescaleDB integration | FR-047 |
| Circuit breaker on Keylime API | Prevents cascading failures when Verifier is overloaded or unreachable | NFR-017 |
| Health probes bypass circuit breaker | Connectivity status must reflect real reachability, not circuit breaker state | FR-057, FR-077 |
| Response envelope pattern | Consistent error handling, request tracing, frontend interceptor simplicity | -- |
| SHA-256 hash chain for audit | Tamper detection without external dependencies; optional RFC 3161 anchoring | FR-061, SR-015 |
| Certificate derivation from regcount | Keylime does not expose cert metadata; regcount correlates with troubled agents | FR-051 |
| Timeline distribution algorithm | Deterministic variation produces natural-looking charts before history DB exists | FR-024 |
| RBAC UI enforcement via non-rendering | Controls absent (not disabled) for unauthorized roles; correct RBAC semantic | SR-003 |
| localStorage for visualization settings | Settings survive page reload without server round-trip; theme applied before first render | FR-008 |
| sessionStorage for JWT | Token isolated per browser tab; cleared on tab close | SR-010 |
| `Arc<RwLock<Arc<KeylimeClient>>>` for hot-swap | Runtime URL/mTLS changes without restart; inner `Arc` lets in-flight requests complete | FR-072, FR-073 |
| TOML config persistence with atomic writes | Settings survive restart; temp+rename prevents corruption; async-safe via `spawn_blocking` | FR-075 |
| Vite proxy for backend health checks | Avoids CORS failures in dev mode when probing backend settings endpoint | FR-077 |
| Mock/Production URL presets | Reduces configuration friction; auto-detects active mode from saved URLs | FR-074 |
| `#[serde(default)]` on Keylime models | Tolerates missing/renamed fields across Keylime API versions without breaking deserialization | NFR-002 |
| Timezone auto-detect with manual override | Default to browser timezone for zero-config; IANA dropdown for operators in different timezones than their fleet | FR-078 |
| Explicit date format selection | Eliminates locale-dependent ambiguity (e.g., 04/05 = April 5 vs May 4); ISO 8601 default for cross-region consistency | FR-079 |
| Explicit time format selection (12h/24h) | Accommodates regional conventions (e.g., US 12-hour vs European 24-hour); 24h default avoids AM/PM ambiguity in operational contexts | FR-080 |
| Sidebar alert indicator for service outages | Surfaces integration health at a glance without navigating away; shares cached TanStack Query data with Integrations page to avoid extra requests | FR-081 |
| Agent UUID hyperlinks in failure list | One-click drill-down from failure to agent detail eliminates manual navigation; uses React Router `<Link>` for SPA navigation without full reload | FR-082 |
| Inline copy-to-clipboard button in Raw Data source selector | Single compact button adjacent to filter group copies whichever JSON view is active; uses Clipboard API with 2s checkmark feedback for confirmation; avoids per-view copy buttons to reduce clutter | FR-083 |
| Clickable KPI cards with drill-down navigation | Each `KpiCard` accepts an optional `linkTo` prop (route string); when set, the card renders as a React Router `<Link>`, shows pointer cursor and hover highlight, and navigates to the target view (with optional query params for pre-applied filters) | FR-084 |
| Attestation Analytics KPI cards as in-page result filter toggles | The Failed and Timed Out cards on the Attestations view reuse the `KpiCard` interactive affordances (pointer cursor, hover highlight, selected state) but toggle a client-side result filter instead of navigating; the filter scopes the page's charts and lists to failed or timed-out attestations (TIMEOUT 103) and is mirrored in the `?result=` query parameter for deep-linking; Successful, Average Latency, and Success Rate cards remain static, so the toggle mode is opt-in per card | FR-110 |
| Server-side pagination of the failure categorization list | The Attestations view previously loaded every recorded failure before rendering; bounding each response to a single page keeps initial load time constant as failure volume grows, reuses the standard `PaginatedResponse` wrapper and the FR-013 list pagination interaction pattern, and composes with the FR-110 result filter | FR-111, FR-112 |
| Server-side pagination of the Alert Center alert list | The Alert Center previously loaded every recorded alert before rendering; bounding each response to a single page keeps initial load time constant as alert volume grows, and reuses the FR-111/FR-112 list pagination interaction pattern (entries-per-page selector 5/10/25/50/100 defaulting to 5, First/Previous/Next/Last navigation, "Showing X-Y of Z" footer, URL deep links) so the two views behave identically; the standard `PaginatedResponse` wrapper and the existing `AlertRepository::list` trait method are reused with no new service or endpoint, and pagination composes with the FR-085 severity/type/state filters and the FR-085 pie chart deep links (which reset to page 1) | FR-117, FR-118 |
| Explicit "Show All" reset for the Attestations result filter | Re-clicking the active Failed/Timed Out card (FR-110) already clears the filter, but that toggle-off gesture is not discoverable; a "Show All" button shown only while a filter is active gives users an explicit, labelled way to restore all attestation categories in the graphs, with no backend change (clearing re-issues the unfiltered FR-112 request) | FR-113 |
| Single unified Failures list replacing the duplicate failure lists | The view rendered two near-duplicate per-agent failure lists, one of them unbounded (`GET /api/attestations`), so page load time scaled linearly with the total recorded failure count; consolidating both into the one paginated list already served by `GET /api/attestations/failures` (FR-112) bounds every load by `page_size`, reuses the existing `AttestationRepository::list_failures` trait method (3.3.11) with no new service, endpoint, or item fields (`latency_ms` was never rendered), and deprecates `GET /api/attestations` for this view only. Entries are ordered newest-first by timestamp (deterministic tie-break) rather than ranked by per-agent failure count, superseding FR-024's "top failing agents" list, because a ranked aggregation is incompatible with the per-event fields, totals, and pagination of the list | FR-114 |
| Domain-specific repository traits (not generic CRUD) | Each domain has unique query patterns (alert lifecycle transitions, audit hash-chain append, policy version diffing); generic `Repository<T>` would force awkward extensions or lose type safety; domain traits document the exact persistence contract | FR-047, FR-024, FR-034, FR-061 |
| Repository traits enforce SR-013 at the type level | No repository method accepts raw TPM quotes, IMA logs, or PoP tokens; the API surface makes it structurally impossible to persist forbidden data, eliminating a class of compliance bugs | SR-013, SR-014 |
| `CacheBackend` trait with `InMemoryCacheBackend` fallback | Decouples handlers from Redis; enables testing without Redis, graceful degradation when Redis is unavailable (NFR-016), and single-node deployments without external cache dependencies | NFR-016, NFR-019 |
| `AuditRepository` is insert-only (no update/delete) | Enforces audit immutability at the trait API level; implementations cannot accidentally expose mutation; hash-chain integrity (SR-015) depends on append-only semantics | FR-061, SR-015, SR-026 |
| Repository injection via `AppState` (compile-time DI) | No runtime DI framework needed; `main.rs` constructs concrete implementations based on config and injects `Arc<dyn Trait>` into `AppState`; consistent with existing `KeylimeClient` and `SettingsStore` injection pattern | -- |
| `FallbackAttestationRepository` preserves current behavior | Timeline distribution algorithm (3.7.1) runs inside the fallback repository implementation, not in the handler; isolates the pre-DB algorithm behind the trait so the same handler code works with real history data once `SqlAttestationRepository` is implemented | FR-024 |
| Background `tokio::spawn` task for observations | Decouples attestation recording from frontend requests; ensures timeline data is continuous even when no user is viewing the dashboard; reuses `record_agent_observations()` to guarantee identical logic in both paths; 30s interval aligns with NFR-007 polling cadence and dedup tracker window | FR-087, NFR-007, NFR-020 |
| No `AgentRepository` — agents excluded from repository pattern | Agents are Keylime-owned data observed via pass-through proxy; all operations (list, detail, actions, bulk) forward to Verifier/Registrar APIs and cache responses (10s TTL). Keeping agents out of the repository layer preserves graceful degradation (NFR-016): agent listings work even when the webtool DB is down. `agent_id` in attestation/alert records is a bare UUID reference, not a foreign key requiring local agent persistence | FR-012, NFR-016 |
| No "Source" column; unmanaged badge + opt-in filter chip | A Source column on every row would add noise for the common case where an agent exists in both sources; Registrar-only agents are exceptional and self-explanatory once badged. A distinct unmanaged state plus warning indicator makes them recognizable, and an off-by-default chip keeps the default fleet view identical to FR-012 while making the union discoverable on demand. The backend still tags every row's `source` so the chip composes with server-side filtering and pagination | FR-119 |
| Server-side pagination of the correlated incident list | The Attestations view previously loaded every correlated incident before rendering; bounding each response to a single page keeps initial load time constant as incident volume grows, and reuses the FR-111/FR-112 and FR-117/FR-118 list pagination interaction pattern (entries-per-page selector 5/10/25/50/100 defaulting to 5, First/Previous/Next/Last navigation, "Showing X-Y of Z" footer, URL deep links) so the three lists behave identically; the standard `PaginatedResponse` wrapper and the existing `AttestationRepository::correlate_incidents` trait method are reused with a paginated signature (IncidentFilter) and no new service or endpoint, and pagination composes with correlation-type filters | FR-121, FR-122 |
| Differentiated alarm palette (red/orange/brown/black) | Uniform red for every alarm forced operators to read text to distinguish Service Down from Attestation Failure; assigning a distinct hue per alert type — crimson for integrity breach, burnt/copper orange for measurement/time anomalies, saddle/coffee/taupe brown for policy/configuration drift, and jet-black/slate-grey for infrastructure absence — gives instant pre-attentive recognition, reduces cognitive load, and preserves saturated red only for the most critical integrity failure; light/dark theme tokens maintain WCAG 2.1 AA contrast (≥4.5:1) with severity modulation (solid/warning-ghost) keeping type hue constant, while non-color cues (icon+label per NFR-014) guarantee colorblind accessibility; tokens are CSS variables reused by both SPA and Cockpit PatternFly 6, so no backend change and no ad-hoc hex values are introduced | FR-123, NFR-014, NFR-026 |
| Bulk notification selection with tri-state select-all | Operators with 48+ unread notifications faced 48 per-row clicks because the panel exposed only `PUT /:id/read` (`Operator+`); adding per-row checkboxes plus a header checkbox (tri-state) and a bulk `PUT /read` (ids or all+filter, idempotent, `Operator+` via `require_write`, homogeneous with single `PUT /:id/read` and alert lifecycle) clears the flood in one action, mirroring the agent bulk pattern (FR-016) but scoped to per-user read state without audit overhead; `Viewer` is denied `403` and bulk controls hidden/disabled; `all:true` is filter-scoped across all pages (not just visible page) so "select all" truly means all filtered unread, and indeterminate signals partial selection; WebSocket badge push keeps the bell consistent without polling | FR-124, FR-009, FR-100, NFR-014, NFR-021, SR-003 |

<!-- CHANGED: Added bulk notification selection design rationale — per-row checkboxes, tri-state header select-all across filter scope, and bulk PUT /read idempotent endpoint to clear 48+ unread in one action -->

<!-- CHANGED: Added differentiated alarm palette design rationale — distinct hues per alert type with orange/brown/black tones, WCAG AA, severity modulation, and PatternFly 6 reuse -->

<!-- CHANGED: Added 7 repository abstraction design rationale entries -->
<!-- CHANGED: Added 4 Cockpit plugin design rationale entries -->

| Cockpit plugin as alternative deployment | Integrates Keylime monitoring directly into the system administrator's existing Cockpit workflow; eliminates context-switching between tools; leverages Cockpit's established authentication, session management, and plugin discovery | FR-088 |
| PatternFly 6 for Cockpit plugin | Ensures visual consistency with Cockpit core pages; PatternFly is Cockpit's native design system, so users experience a seamless UI across all Cockpit plugins | NFR-026 |
| cockpit-bridge as mandatory proxy | Eliminates CORS configuration; keeps mTLS certificates server-side (never exposed to browser); leverages Cockpit's existing transport security; backend requires zero changes to support Cockpit deployment | NFR-028, FR-089, FR-090 |
| PAM replacing OIDC in Cockpit mode | System administrators already authenticate to the host via PAM; requiring a second OIDC login would add friction without security benefit; PAM supports MFA via standard modules (pam_google_authenticator, SSSD) | SR-030, FR-092 |

---

## 5. Design Overlays

<!-- CHANGED: Security overlay — data minimization row updated; Performance overlay — cache strategy and storage fallback rows updated -->
<!-- CHANGED: Security overlay — Direct Mode rows added for FR-102 through FR-108, NFR-030, and SR-032 -->
### 5.1 Security Overlay

| Concern | Design Element | SRS Trace |
|---------|---------------|-----------|
| Authentication | OIDC flow with IdP, short-lived JWT (15 min) | SR-001, SR-010 |
| Anonymous viewer | `anonymous_viewer` config gate; unauthenticated requests confined to read-only Viewer; MUST be disabled for deployments exposed beyond a trusted network | SR-001 |
| MFA | Required for Admin role via IdP policy; missing MFA claim at login demotes to Viewer (bootstrap role mapping, 3.5.3) | SR-002 |
| Authorization (backend) | RBAC middleware checks `Role` in JWT claims | SR-003 |
| Authorization (frontend) | `canWrite()` / `isAdmin()` conditionally render controls | SR-003, SR-021 |
| Transport: Browser-API | TLS 1.3 minimum | SR-008 |
| Transport: API-Keylime | mTLS with rustls, TLS 1.2+ | SR-004, SR-009 |
| Key storage | mTLS private keys from HSM/Vault, never cleartext on disk | SR-005, SR-006 |
| Session revocation | Server-side `SessionStore` with `HashSet<session_id>` | SR-011 |
| Input validation | CSP headers, input sanitization | SR-012 |
| Data minimization | Never cache/store raw TPM quotes, IMA logs, PoP tokens; repository traits (3.3.11) exclude these types from method signatures | SR-013, SR-014 |
| Audit integrity | SHA-256 hash chain with optional RFC 3161 anchoring | SR-015 |
| SSRF protection | Webhook URL allowlist, block RFC 1918 addresses | SR-016 |
| Policy authorization | Admin-only policy write/approve via RBAC and proxy write blocking; no second approval required | SR-003, SR-021 |
| Multi-tenancy | `tenant_id` in JWT claims, cross-tenant isolation | SR-019 |
| Cache integrity | Signed cache entries with TTLs | SR-024 |
| Re-registration alert | TPM key change detection via `regcount` | SR-025 |
| Notification integrity | RSA signature verification gate on all ingestion channels; invalid/unsigned payloads quarantined with CRITICAL audit event | SR-031 |
| Idle timeout | Configurable session timeout (default: 900s) | SR-028 |
| Rate limiting | Per-user and global request rate limiting | SR-029, NFR-018 |
| Cockpit authentication | PAM-based system login replaces OIDC/JWT in Cockpit mode; role mapped from system groups | SR-030, FR-092 |
| Cockpit transport | cockpit-bridge proxies all traffic; mTLS certs stay server-side; no CORS | NFR-028, FR-089 |
| Cockpit isolation | Plugin runs in Cockpit iframe; no cross-plugin shared state | NFR-027 |
| Direct Mode transport | Browser → Keylime mTLS with browser-held client certificate; no proxy component; no dashboard-originated traffic | SR-004, SR-032, FR-107 |
| Direct Mode access control | Keylime client-certificate authorization is the sole boundary; no OIDC/JWT/RBAC/session surfaces rendered; production-only (no mock) | SR-032, FR-102, FR-106 |
| Direct Mode risk acceptance | Workstation-held client key documented as scoped SR-005 deviation; confined to controlled environments (NFR-012); destructive actions (including the FR-109 chained Registrar registration removal) confirmed client-side, no audit trail | SR-032, SR-005, FR-105, FR-109 |

### 5.2 Performance Overlay

| Concern | Design Element | SRS Trace |
|---------|---------------|-----------|
| KPI refresh latency | < 30 seconds via polling or WebSocket push | NFR-001 |
| Backend concurrency | Tokio async runtime, 10K WebSocket connections target | NFR-005 |
| Cache strategy | `CacheBackend` trait (3.3.11) with tiered TTLs (10s-300s); `RedisCacheBackend` for production, `InMemoryCacheBackend` for testing/fallback | NFR-019 |
| Storage fallback | In-memory repository implementations when DB unavailable (3.3.11) | NFR-016 |
| Fault tolerance | Circuit breaker on Verifier API (threshold: 5, reset: 60s) | NFR-017 |
| Log fetch limit | Max 5 parallel concurrent Verifier log fetches | NFR-023 |
| Reconciliation | Periodic sweep every 5 minutes via background observation task (3.5.4) | NFR-020, FR-087 |
| Frontend query cache | TanStack Query: 30s stale time, 1 retry | NFR-001 |

---

## 6. SRS Traceability Matrix

<!-- CHANGED: Traceability matrix updated — 3.3.11 added to FR-024, FR-034, FR-035, FR-039, FR-042, FR-047, FR-061, NFR-016, NFR-019, SR-013, SR-014, SR-015 -->
<!-- CHANGED: Traceability matrix updated — FR-096 through FR-101, NFR-029, and SR-031 added for notification ingestion, alert alignment, and delivery -->
<!-- CHANGED: Traceability matrix updated — FR-063 added, mapping the Prometheus /metrics scrape endpoint and its background collector to design view 3.4.3 -->
<!-- CHANGED: Traceability matrix updated — FR-102 through FR-108, NFR-030, and SR-032 added for Direct Mode -->
<!-- CHANGED: Added Status column to the Section 6 tables with a controlled vocabulary (Implemented / Partial / Not implemented / Removed) and initial evidence-based values; update Status when implementation state changes -->
<!-- CHANGED: Completed Section 6 coverage — added rows with evidence-based Status for every SRS inventory requirement (including Removed FR-053, SR-017, SR-018, SR-027 and Unused FR-040); Status mirrored in SRS Section 2 -->
<!-- CHANGED: Marked FR-117 and FR-118 Implemented in Section 6 (mirrored in SRS Section 2) — paginated alert list verified shipped in keylime-webtool-backend and keylime-webtool-frontend against the FR-117/FR-118 Gherkin scenarios -->

**Status semantics:** The `Status` column records implementation state and MUST be updated whenever a requirement's implementation state changes:

* `Implemented` — functional path shipped in the deployment mode(s) the requirement targets
* `Partial` — surface exists but a core path is stub, placeholder, synthetic, or config-only
* `Not implemented` — no functional path yet (design only)
* `Removed` — requirement withdrawn from the SRS
* `Unused` — identifier reserved but never assigned (excluded from denominators, like `Removed`)

Status records implementation, not verification: a requirement is *verified* only via its Gherkin scenarios in the SRS and the corresponding BDD tags in `keylime-webtool-test`. Every inventory requirement has a §6 row whose `Status` is mirrored exactly in SRS §2; `scripts/implementation_status.py` rejects any mismatch or missing row.

### 6.1 Functional Requirements

| SRS Req | SDD Section | Design Element | Status |
|---------|-------------|--------------|--------|
| FR-001 | 3.4.3, 3.7.2 | `GET /api/kpis`, KPI fallback computation | Implemented |
| FR-002 | 3.8.2 | Visualization settings: `refreshInterval` (default 30s) | Partial |
| FR-003 | 3.2.2, 3.4.5 | Sidebar component with 10 navigation modules | Implemented |
| FR-004 | 3.4.3 | `GET /api/agents/search` | Implemented |
| FR-005 | 3.4.3, 3.7.1 | Time range query parameter `?range=` | Implemented |
| FR-006 | 3.8.2 | Visualization settings: `autoRefresh` toggle | Implemented |
| FR-007 | 3.4.3 | Export endpoints (audit, compliance) | Partial |
| FR-008 | 3.8.2 | `visualizationStore`: theme in localStorage, `data-theme` attribute | Implemented |
| FR-009 | 3.4.3 | `GET /api/alerts/notifications` | Implemented |
| FR-010 | 3.3.9 | Notification model with channel and delivery status | Partial |
| FR-011 | 3.3.4, 3.4.3, 3.5.4 | `PUT /api/alerts/thresholds`; backend threshold evaluation inside the FR-087 observation cycle over the FR-001 fleet snapshot and per-agent consecutive counters, edge-triggered via FR-115 dedup | Partial |
| FR-012 | 3.3.2, 3.4.3 | Agent summary model, `GET /api/agents` | Implemented |
| FR-013 | 3.4.2 | Paginated response format | Implemented |
| FR-014 | 3.4.3 | Agent list query params (state, ip, uuid, policy, min_failures); state filter grouped by Pull Mode (8 states) and Push Mode (4 states incl. Timeout) | Implemented |
| FR-015 | 3.4.3 | `GET /api/agents` `ip` query param substring filter in `filter_agent_summaries`; no CIDR parsing or validation | Partial |
| FR-016 | 3.4.3 | `POST /api/agents/bulk` | Implemented |
| FR-017 | 3.2.2 | Integrations `TopologyView` service topology only; no agent-distribution view grouped by datacenter, rack, or subnet | Not implemented |
| FR-018 | 3.3.2, 3.4.3 | Full agent model, `GET /api/agents/:id` | Implemented |
| FR-019 | 3.4.3, 3.6.1 | `POST /api/agents/:id/actions/:action` | Implemented |
| FR-020 | 3.4.3 | Agent detail tabs: timeline, TPM Policy, IMA, boot, certs, raw (with backend/registrar/verifier source selector, copy button per FR-083) | Implemented |
| FR-021 | 3.4.3 | TPM Policy tab — reads `tpm_policy` from agent detail (`GET /api/agents/:id`) | Implemented |
| FR-022 | 3.4.3 | `GET /api/agents/:id/pcr` raw passthrough; no baseline comparison, changed highlight, or acknowledge/investigate actions | Not implemented |
| FR-023 | 3.2.2, 3.4.3 | Agent detail `CertsTab` links to certificate detail; PCR rows are static with no PCR-to-IMA navigation | Partial |
| FR-024 | 3.2.2, 3.3.11, 3.4.3, 3.7.1 | `AttestationRepository` trait, `FallbackAttestationRepository`, timeline algorithm; overview now includes the unified Failures list (FR-114) instead of a separate "top failing agents" ranked list; `Attestations.tsx`: hourly volume chart (including legend) and its empty-state placeholder vertically centered in the panel below the "Hourly Volume" title (title stays at top) when the panel is taller than the chart content — layout-only flex centering, no data, series-filtering (FR-110), or backend change | Implemented |
| FR-025 | 3.3.4, 3.4.3 | Alert types and severity; categorized failure entries are rendered in the unified Failures list (FR-114) via `GET /api/attestations/failures` | Implemented |
| FR-026 | 3.3.6, 3.4.3 | Failure correlation types (3.3.6) and `Incident` model (3.3.6); correlated incident list rendered paginated (FR-121) and served page by page by the paginated incident list API (FR-122) via `GET /api/attestations/incidents` | Partial |
| FR-027 | 3.3.4, 3.4.3 | `root_cause` / `suggested_root_cause` schema and incident handlers returning not implemented; no root-cause generation | Partial |
| FR-028 | 3.4.3 | `POST /api/attestations/incidents/:id/rollback` stub; standalone policy rollback exists but is not wired from the incident view | Partial |
| FR-029 | 3.4.3 | `GET /api/attestations/push-mode` | Implemented |
| FR-030 | 3.3.6, 3.4.3 | Pipeline stages, `GET /api/attestations/pipeline/:id` | Partial |
| FR-031 | 3.3.6, 3.4.3 | Pipeline stages with fabricated per-stage durations derived from agent state; no real per-stage timing or success-rate metrics | Partial |
| FR-032 | — | — (design only; no IMA quote-progress or gap-detection design element in §3) | Not implemented |
| FR-033 | 3.3.7, 3.4.3 | Policy model with kind discriminator | Implemented |
| FR-034 | 3.3.11, 3.4.3 | `PolicyRepository` trait, policy CRUD endpoints | Implemented |
| FR-035 | 3.3.11, 3.4.3 | `PolicyRepository::list_versions/diff/rollback` | Implemented |
| FR-036 | 3.3.7, 3.4.3 | Unified policy model with kind discriminator and measured boot CRUD via policy endpoints; no create-from-reference-boot-log or group association | Partial |
| FR-037 | 3.4.3 | `GET /api/policies/assignment-matrix` | Implemented |
| FR-038 | 3.4.3 | `POST /api/policies/:id/impact` | Implemented |
<!-- CHANGED: FR-039 removed from traceability — two-person rule dropped; Admin authorization suffices -->
| ~~FR-039~~ | — | ~~Removed — Admin authorization suffices; approval states remain only for optional change-management gating (FR-041)~~ | Removed |
| FR-040 | — | *(Unused — identifier never assigned)* | Unused |
| FR-041 | 3.3.7, 3.6.3 | Policy approval states reserved for optional external change-management gating; no ServiceNow or Jira integration | Not implemented |
| FR-042 | 3.3.8, 3.3.11, 3.4.3 | `AuditRepository` trait, audit entry model, `GET /api/audit-log` | Implemented |
| FR-043 | 3.3.8, 3.4.3 | Audit `actor` / `action` fields and `GET /api/audit-log`; Keylime authorization-provider identity categories are not tracked | Partial |
| FR-044 | 3.3.8 | Audit entry model; `regcount` is passed through on the agent model with no identity-verification event monitoring | Not implemented |
| FR-045 | — | — (design only; no authorization anomaly-detection design element in §3) | Not implemented |
| FR-046 | 3.3.9, 3.4.3, 3.5.5 | `GET /api/integrations/revocation-channels` reports ZeroMQ and webhook health; agent-REST channel, queue depth, and retry monitoring absent | Partial |
| FR-047 | 3.3.4, 3.3.11, 3.6.2 | `AlertRepository` trait, alert lifecycle state machine; alerts created exclusively via FR-115 generation; alert list rendered paginated (FR-117) and served page by page by the paginated alert list API (FR-118) | Implemented |
| FR-048 | 3.3.4, 3.6.2 | `escalation_count`/`sla_window` alert fields, Escalate transition; SLA defaults (critical 15m, warning 60m) and per-severity escalation chain semantics | Implemented |
| FR-049 | 3.3.4, 3.6.2 | `auto_resolved` flag; Auto-resolve transition gated on the FR-115 clearing condition, suppressed for manually escalated alerts | Partial |
| FR-050 | 3.3.5, 3.4.3 | Certificate model, `GET /api/certificates` | Implemented |
| FR-051 | 3.3.5 | Certificate expiry derivation from regcount | Implemented |
| FR-052 | 3.3.5, 3.4.3 | Certificate model detail fields, `GET /api/certificates/:id` and PEM/DER download; certificate chain is always empty and EK chain validation is a stub | Partial |
| ~~FR-053~~ | — | ~~Removed — no Keylime API for renewal~~ | Removed |
| FR-054 | 3.4.3 | `GET /api/attestations/pull-mode` | Implemented |
| FR-055 | 3.4.3 | `GET /api/attestations/push-mode` | Implemented |
| FR-056 | 3.3.3, 3.4.3 | Pull/push state enums and `attestation_mode` on the unified fleet list; no unified/pull/push toggle or mode drill-down view | Partial |
| FR-057 | 3.2.2, 3.4.3, 3.7.3 | `GET /api/integrations/status` with health probes; Integrations header `Integrations (Mock/Production/Direct)` from FR-074/FR-102 mode flag | Implemented |
| FR-058 | 3.4.3, 3.7.3 | `GET /api/integrations/durable` placeholder reporting TimescaleDB and Redis as not_configured; no Rekor, TSA, or SQL backend probing | Partial |
| FR-059 | 3.4.3 | `GET /api/compliance/frameworks`, `/reports/:framework` | Implemented |
| FR-060 | 3.4.3 | `POST /api/compliance/reports/:framework/export` routed stub returning not implemented; no PDF or CSV generation | Partial |
| FR-061 | 3.3.8, 3.3.11, 3.7.4 | `AuditRepository::append` with hash chain | Partial |
| FR-062 | 3.3.4 | `external_ticket_id` alert field only; no ServiceNow, Jira, PagerDuty, or OpsGenie integration | Not implemented |
| FR-063 | 3.4.3 | `GET /metrics` — auth-free Prometheus scrape endpoint, `SIEM_PROMETHEUS_ENABLED`-gated background collector | Partial |
| FR-064 | 3.4.3 | `GET /api/performance/verifiers` | Implemented |
| FR-065 | 3.4.3 | `GET /api/performance/database` placeholder zero-value pool metrics; no real connection-pool monitoring | Partial |
| FR-066 | 3.4.3 | `GET /api/performance/api-response-times` measures a single Verifier round-trip; no tracked-endpoint percentiles or error rates | Partial |
| FR-067 | 3.4.3 | `GET /api/performance/config` returns live client URLs and mTLS state with drift hardcoded false; no Keylime settings baseline comparison | Partial |
| FR-068 | 3.4.3 | `GET /api/performance/capacity` utilization against hardcoded caps; no growth-trend projections or scaling dates | Partial |
| FR-069 | 3.3.3, 3.4.3 | Agent state enumeration, `GET /api/attestations/state-machine` | Implemented |
| FR-070 | — | — (design only; frontend `api_version` type field only, no version-distribution endpoint or view) | Not implemented |
| FR-071 | — | — (design only; no AI Assistant or MCP design element in §3) | Not implemented |
| FR-072 | 3.3.1, 3.4.3, 3.8.1 | `Arc<RwLock<Arc<KeylimeClient>>>`, `GET/PUT /api/settings/keylime` | Implemented |
| FR-073 | 3.4.3, 3.8.1 | `GET/PUT /api/settings/certificates`, mTLS client reconstruction | Implemented |
| FR-074 | 3.2.2 | Settings page mock/production segmented control | Implemented |
| FR-075 | 3.8.1 | `SettingsStore`, TOML persistence with atomic writes; `[environment]` section for FR-116 restart-required settings | Implemented |
| FR-076 | 3.2.2 | Layout hamburger button, sidebar CSS transition | Implemented |
| FR-077 | 3.2.2, 3.7.3 | 1s polling via `refetchInterval`, `probe_verifier()`/`probe_registrar()` | Implemented |
| FR-078 | 3.8.2 | `visualizationStore`: timezone with auto-detect, IANA timezone dropdown in Settings | Implemented |
| FR-079 | 3.8.2 | `visualizationStore`: date format selection (6 formats), ISO 8601 default, applied to all timestamp rendering | Implemented |
| FR-080 | 3.8.2 | `visualizationStore`: time format selection (12h/24h), 24h default, applied to all time-of-day rendering | Implemented |
| FR-081 | 3.2.2 | `Sidebar.tsx`: `useHasServiceDown()` hook queries integration health, renders exclamation badge on Integrations nav item | Implemented |
| FR-082 | 3.2.2 | Unified Failures list (FR-114) renders agent UUIDs as React Router `<Link>` to `/agents/{agent_id}` detail page | Implemented |
| FR-083 | 3.4.3 | Raw Data tab: compact copy icon button to the right of source selector group; Clipboard API with 2s checkmark feedback | Implemented |
| FR-084 | 3.2.2 | `KpiCard.tsx`: optional `linkTo` prop wraps card in React Router `<Link>`; Dashboard page maps each KPI to its target route (e.g., Failed Agents → `/agents?state=failed,invalid_quote,tenant_failed`) | Implemented |
| FR-085 | 3.2.2 | `Alerts.tsx`: three Recharts donut `PieChart` components below alert table — By Severity, By Type, By State; clickable segments navigate to `/alerts?{dimension}={value}` with filter pre-applied, resetting the alert list to page 1 with the selected page size preserved (FR-117); color maps match Dashboard alert chart (FR-047) | Implemented |
| FR-086 | 3.2.2 | `Integrations.tsx`: Topology/List view toggle with localStorage persistence, node health icons reusing FR-081 query cache; SSH Connect action (`ssh://` URI) rendered only for Operator/Admin (SR-003) AND when active environment mode is Production (FR-074) | Implemented |
| FR-087 | 3.5.4, 3.8.1 | Background `tokio::spawn` observation task, `record_agent_observations()` reuse, dedup tracker, configurable interval; FR-115 alert evaluation hook and FR-011 threshold evaluation per cycle | Implemented |
| FR-088 | 3.1.3, 3.2.4 | Cockpit plugin manifest.json, sidebar registration, Cockpit context view | Implemented |
| FR-089 | 3.1.3, 3.4.6 | cockpit.http() REST proxy through cockpit-bridge | Implemented |
| FR-090 | 3.1.3, 3.4.6 | websocket-stream1 raw channel through cockpit-bridge | Implemented |
| FR-091 | 3.4.6 | cockpit-bridge TLS options (tls.authority, tls.certificate, tls.key), /etc/cockpit/keylime.conf | Partial |
| FR-092 | 3.5.3, 5.1 | PAM authentication flow, system user/group → RBAC role mapping | Implemented |
| FR-093 | 3.2.4 | RPM packaging, /usr/share/cockpit/keylime/ installation path | Implemented |
| FR-094 | 3.2.4 | manifest.json conditions (path-exists) for conditional plugin visibility | Implemented |
| FR-095 | 3.4.3 | `GET /api/performance/registrar` — reachability, latency, agent count, registration throughput | Partial |
| FR-096 | 3.3.9, 3.4.3, 3.5.5 | Ingested notification record, `GET /api/alerts/notifications`, ingestion pipeline with dedup | Implemented |
| FR-097 | 3.4.3, 3.5.5 | `POST /api/integrations/notifications/revocation` webhook receiver with async processing | Implemented |
| FR-098 | 3.3.4, 3.3.9, 3.5.5 | Severity mapping table, alert creation from ingested notifications through the FR-115 generation service (merge with polling alerts, highest severity wins) | Implemented |
| FR-099 | 3.3.2, 3.4.3 | `severity_level`/`last_event_id` agent model fields, agent detail overview panel | Implemented |
| FR-100 | 3.4.3, 3.4.4 | `notifications` WebSocket channel (`notifications.new` + `notifications.unread_count` after single or bulk `PUT /read`), `PUT /api/alerts/notifications/:id/read` and bulk `PUT /api/alerts/notifications/read` (FR-124) `Operator+` via `require_write`, toast component | Implemented |
| FR-101 | 3.5.4, 3.5.5 | Reconciliation sweep fleet-diff extension for external deletion detection | Implemented |
| FR-102 | 3.1.4, 3.6.4, 3.8.2 | Direct segment in Settings environment toggle; persisted mode flag in localStorage; Backend URL field suppression | Implemented |
| FR-103 | 3.8.2 | `directMode`/`directVerifierUrl`/`directRegistrarUrl` localStorage keys; backend settings API and health surfaces bypassed | Implemented |
| FR-104 | 3.1.4, 3.5.6 | Direct `GET /v2.0/agents[/:id]` (Verifier), `GET /v2.0/agents[/:id]` (Registrar); client-side KPI computation (3.7.2); polling refresh | Implemented |
| FR-105 | 3.5.6, 3.6.1 | Direct `POST`/`DELETE /v2.0/agents/:id` and `PUT /v2.0/agents/:id/reactivate` (Verifier), `DELETE /v2.0/agents/:id` (Registrar); confirmation dialogs; no audit trail | Implemented |
| FR-106 | 3.1.4, 3.5.6 | Direct Mode badge component; route-level gating of backend-dependent views with unavailable-state pages | Implemented |
| FR-107 | 3.1.4, 5.1 | Browser/OS keystore client certificate handling; no proxy; inline import guidance on certificate errors | Implemented |
| FR-108 | 3.5.6, 3.8.2 | Frontend-issued 1s health probes, error surfaces with failing URL, retry affordance, stale-data marking | Implemented |
| FR-109 | 3.4.3, 3.5.6, 3.6.1 | Delete confirmation dialog checkbox (default unchecked); `remove_registration` flag on `POST /api/agents/:id/actions/delete` and `POST /api/agents/bulk`; backend chains `DELETE {registrarUrl}/v2/agents/:id` after the Verifier delete (frontend-issued in Direct Mode); Registrar 404 idempotent no-op; failure warning with retry, no Verifier rollback; separate audit entries per deletion | Implemented |
| FR-110 | 3.2.2 | `KpiCard.tsx`: filter toggle mode — Failed/Timed Out cards on Attestations view apply a client-side result filter (pointer cursor, hover highlight, selected state) without navigation; hourly bar chart, failure reason breakdown, and the unified Failures list (FR-114) scoped to the active result; `?result=failed|timed_out` query parameter for deep links; the unified Failures list composes the filter with server-side pagination (FR-111, FR-112); filter can be cleared by re-clicking the active card or via the "Show All" button (FR-113) | Implemented |
| FR-111 | 3.2.2, 3.4.2 | `Attestations.tsx` unified Failures list (FR-114, formerly the failure categorization list) rendered server-side paginated (FR-112): entries-per-page selector (5/10/25/50/100, default 5), First/Previous/Next/Last navigation, "Showing X-Y of Z failures \| Page N of M" footer, reset to page 1 on result filter change (FR-110), agent hyperlinks (FR-082) on every page, `?page=`/`?page_size=` query parameters for deep links | Implemented |
| FR-112 | 3.3.11, 3.4.2, 3.4.3 | `GET /api/attestations/failures` accepts `page`/`page_size`/`result` query parameters (`page` defaults to 1, `page_size` to 5, aligned with the FR-111 selector default); `FailureFilter` carries pagination state through `AttestationRepository::list_failures`; responses use the `PaginatedResponse<AttestationFailure>` wrapper; `page_size` capped at 100, values below 1 rejected with 400, pages beyond `total_pages` return empty items with correct totals; sole data source for the unified Failures list (FR-114) with the item schema unchanged (`agent_id`, `failure_type`, `detail`, `severity`, `timestamp` — no `latency_ms`) | Implemented |
| FR-113 | 3.2.2 | `Attestations.tsx`: "Show All" button rendered next to the Failed/Timed Out KPI cards only while a result filter is active (hidden/disabled otherwise); click clears the FR-110 filter — chart series, failure breakdown, and the unified Failures list (FR-114) return to unfiltered data, both cards lose the selected state, `?result=` is removed and unified-list pagination resets to page 1 with the page size preserved; no backend change (unfiltered FR-112 request) | Implemented |
| FR-114 | 3.2.2, 3.4.2, 3.4.3 | `Attestations.tsx`: single unified "Failures" list replacing the FR-025 failure categorization list and the unbounded FR-087 stored-records list, served solely by `GET /api/attestations/failures` (`PaginatedResponse<AttestationFailure>`, newest-first by timestamp with deterministic tie-break, superseding FR-024's ranked "top failing agents" list); the view MUST NOT fetch `GET /api/attestations` (deprecated for this view, retained for other consumers); composes FR-110 `result=failed\|timed_out` filtering, FR-111 pagination, FR-113 "Show All" reset, FR-084 deep links, and FR-082 hyperlinks on every page | Implemented |

| FR-115 | 3.3.4, 3.3.11, 3.5.4, 3.5.5, 3.6.2 | Unified `services/alert_generation.rs` evaluation service; alert model `dedup_key`/`occurrence_count`/`last_seen_timestamp` fields and `agent_unresponsive`/`threshold_breach` types; `AlertRepository::find_active_by_dedup_key`/`record_occurrence`; polling (FR-087/FR-099), notification (FR-098), threshold (FR-011), and domain triggers merged source-independently with highest-severity-wins | Partial |
| FR-116 | 3.3.1, 3.4.3, 3.8.1 | `GET/PUT /api/settings/environment` (Admin only); `EnvironmentSettingView` inventory with source and mutability classification; `Arc<RwLock<EnvironmentSettings>>` in `AppState`; TOML `[environment]` persistence per FR-075; secret values masked | Not implemented |
| FR-117 | 3.2.2, 3.4.2 | `Alerts.tsx` alert list rendered server-side paginated (FR-118): entries-per-page selector (5/10/25/50/100, default 5), First/Previous/Next/Last navigation, "Showing X-Y of Z alerts \| Page N of M" footer, reset to page 1 on filter change (FR-085) with the page size preserved, alert lifecycle actions (FR-047) available on every page, `?page=`/`?page_size=` query parameters for deep links alongside `?severity=`/`?type=`/`?state=` | Implemented |
| FR-118 | 3.3.11, 3.4.2, 3.4.3 | `GET /api/alerts` accepts `page`/`page_size` query parameters (`page` defaults to 1, `page_size` to 5, aligned with the FR-117 selector default) composing with the severity/type/state filters; `AlertFilter` carries pagination state through `AlertRepository::list`; responses use the `PaginatedResponse<Alert>` wrapper; `page_size` capped at a configurable maximum (default 100), values below 1 rejected with 400, pages beyond `total_pages` return empty items with correct totals; ordered newest-first by `created_timestamp` with deterministic tie-break; sole data source for the Alert Center list (FR-117) with the `Alert` item schema unchanged | Implemented |
| FR-119 | 3.3.2, 3.4.3 | Agent summary `source` tag (`verifier`/`registrar`/`both`) and unmanaged presentation state; `GET /api/agents` and `GET /api/agents/search` union the Verifier + Registrar UUID lists with the `source` filter applied before pagination (default `verifier`, chip adds `registrar`); Registrar list read-only pass-through (NFR-003); Registrar failure degrades to the Verifier list with a staleness indicator and disabled chip (NFR-016) | Not implemented |
| FR-120 | 3.5.4 | Reconciliation-sweep registration-drift extension: UUIDs present in only one of the Verifier/Registrar lists produce one info-level notification (FR-096) plus an audit entry (FR-042) per drift episode; never a critical alert; resolution audited | Not implemented |
| FR-121 | 3.2.2, 3.4.2 | `Attestations.tsx` correlated incident list rendered server-side paginated (FR-122): entries-per-page selector (5/10/25/50/100, default 5), First/Previous/Next/Last navigation, "Showing X-Y of Z incidents \| Page N of M" footer, reset to page 1 on filter change, incident detail links (FR-027/FR-028) available on every page, `?page=`/`?page_size=` query parameters for deep links | Not implemented |
| FR-122 | 3.3.6, 3.3.11, 3.4.2, 3.4.3 | `GET /api/attestations/incidents` accepts `page`/`page_size`/`correlation_type` query parameters (`page` defaults to 1, `page_size` to 5, aligned with the FR-121 selector default) composing with correlation filters; `IncidentFilter` carries pagination state through `AttestationRepository::correlate_incidents`; responses use the `PaginatedResponse<Incident>` wrapper; `page_size` capped at a configurable maximum (default 100), values below 1 rejected with 400, pages beyond `total_pages` return empty items with correct totals; ordered newest-first by `created_at` with deterministic tie-break; sole data source for the correlated incident list (FR-121) with the `Incident` item schema unchanged (3.3.6) | Not implemented |
| FR-123 | 3.2.2, 3.3.4, 3.3.4.1, 3.7.2, 4 | Alert type color tokens as CSS variables (light/dark) with WCAG AA contrast; `StatusBadge.tsx` and `AgentStateChart.tsx` sourcing FR-123 palette (red reserved for attestation_failure, orange/brown/black-grey for others) with severity modulation (solid/warning-ghost) and icon+label per NFR-014; "By Type" pie chart per-type hues, "By Severity" severity-modulated variants, topology DOWN/HIGH LOAD/TIMEOUT tokens, KPI fallback colors | Not implemented |
| FR-124 | 3.2.2, 3.3.9, 3.4.3, 3.4.4, 4, 5.1 | `NotificationPanel.tsx` tri-state header select-all with per-row checkboxes and bulk action bar (hidden/disabled for `Viewer`); `NotificationRepository::bulk_mark_read` / `BulkMarkReadRequest` discriminated union `{ ids: string[] } \| { all: true, filter?: NotificationFilter }` (`all` optional default `false`, `agent_id: string`, `deny_unknown_fields`, empty `ids`→`400`, `filter` only with `all:true`) / `BulkMarkReadResponse`; `PUT /api/alerts/notifications/read` (ids or all+filter, idempotent `updated`/`already_read`, literal-before-param routing, `Operator+` via `require_write` homogeneous with single `PUT /:id/read`, `403` for `Viewer`, WS `{"type":"notifications.unread_count","data":{"unread_count":N}}` push, no audit); filter-scoped select-all across pagination | Not implemented |

<!-- CHANGED: Added FR-124 row for bulk notification selection and mark-as-read — tri-state header select-all across filter scope, per-row checkboxes, and bulk PUT /read with ids/all+filter idempotent semantics plus WebSocket badge update -->

<!-- CHANGED: Added FR-123 row for differentiated alarm color palette — alert types use distinct hues spanning red, orange, brown, and black/grey tones (light/dark tokens as CSS variables with WCAG AA contrast and non-color cues), sourced consistently by badges, pie charts, topology nodes, and KPI cards; FR-085, FR-057, FR-086, and 3.2.2/3.3.4/3.7.2 rows amended to reference the palette -->

<!-- CHANGED: Added FR-121 and FR-122 rows for paginated correlated incident list — the incident list on the Attestations view is paginated with an entries-per-page selector and served page by page by the incident list API, mirroring the FR-111/FR-112 failure-list and FR-117/FR-118 alert-list pagination schemes; FR-026 row amended to reference the paginated list -->

<!-- CHANGED: Added FR-119 and FR-120 rows for fleet source reconciliation and registration drift detection -->
<!-- CHANGED: Added FR-115 row for unified alert generation and deduplication; also added previously missing FR-048/FR-049 traceability rows -->

<!-- CHANGED: Added FR-117 and FR-118 rows — the alert list on the Alert Center view is paginated with an entries-per-page selector and served page by page by the alert list API, mirroring the FR-111/FR-112 pagination scheme; FR-047 and FR-085 rows amended to reference the paginated list -->

<!-- CHANGED: Added FR-109 row for chained delete with optional Registrar registration removal -->

<!-- CHANGED: Added FR-110 row — Attestation Analytics Failed/Timed Out KPI cards act as in-page result filters -->

<!-- CHANGED: Added FR-111 and FR-112 rows — the failure categorization list on the Attestations view is paginated client-side with an entries-per-page selector and served page by page by the failure list API; FR-110 row amended to note the filter composes with server-side pagination on the failure list -->

<!-- CHANGED: Added FR-113 row — "Show All" button resets the Attestation Analytics result filter; FR-110 row amended to note both clear paths (card re-click and "Show All") -->

<!-- CHANGED: Added FR-114 row (3.2.2, 3.4.2, 3.4.3) — unified Failures list consolidates the failure categorization and stored-records lists into the single FR-112 paginated list, superseding FR-024's ranked top-failing-agents list with newest-first ordering and deprecating GET /api/attestations for the Attestations view; FR-024, FR-025, FR-082, FR-110, FR-111, FR-112, and FR-113 rows amended to point at FR-114 -->

<!-- CHANGED: Amended FR-111 and FR-112 rows — the entries-per-page selector now also offers a compact 5-entry option (5/10/25/50/100) and defaults to 5, and the aligned API default page_size is 5; validation and the 100 cap are unchanged -->

<!-- CHANGED: Amended FR-024 row — the hourly volume chart (and its empty-state placeholder) must be vertically centered in its panel below the panel title per amended FR-024; layout-only frontend change, no backend impact, so the row gains the 3.2.2 frontend view reference -->

### 6.2 Non-Functional Requirements

| SRS Req | SDD Section | Design Element | Status |
|---------|-------------|--------------|--------|
| NFR-001 | 3.8.2, 5.2 | 30s refresh interval, TanStack Query stale time | Implemented |
| NFR-002 | 3.3.3 | Pull-mode (v2) and push-mode (v3) state enums | Implemented |
| NFR-003 | 3.1.1, 3.1.2 | System boundary consumes Verifier and Registrar REST APIs via mTLS only; no Keylime components are modified | Implemented |
| NFR-004 | 3.2.3 | React 18, TypeScript 5.6, Vite 6.0 | Implemented |
| NFR-005 | 3.2.3 | Axum 0.8, Tokio, 10K WebSocket target | Partial |
| NFR-006 | 3.5.5 | ZeroMQ revocation subscriber with signature-verified ingestion; attestation state still comes from the polling loop, so event-driven ingestion is not the primary data path | Partial |
| NFR-007 | 3.5.4 | Background polling at 30s and frontend refetch interval; no ETag handling or adaptive backpressure | Partial |
| NFR-008 | 5.2 | Performance overlay event-driven scale target with a functional ZeroMQ mechanism; 100K-agent scale is unvalidated | Partial |
| NFR-009 | 3.5.4, 5.2 | Polling observation loop over the fleet; ~1,000-agent operation within Verifier load limits is unvalidated | Partial |
| NFR-010 | — | — (design only; single-instance deployment, no Active/Passive failover design in §3) | Not implemented |
| NFR-011 | — | — (design only; process-local event bus, no Active/Active multi-node design in §3) | Not implemented |
| NFR-012 | 3.2.3, 3.8 | Bundled frontend assets with no CDN and offline image transfer; offline EK-certificate validation is a stub | Partial |
| NFR-013 | 3.2.3 | Backend compiles to a single release binary with no CDN assets; the binary does not serve the frontend, which ships as a separate nginx image | Partial |
| NFR-014 | 3.2.2 | Frontend ARIA labels, roles, and focus-visible styles; WCAG 2.1 AA conformance is unverified by any automated audit | Partial |
| NFR-015 | 3.8 | OCI container deployment shipped; Helm, main-stack RPM, and systemd options are absent (RPM exists only for the Cockpit plugin) | Partial |
| NFR-016 | 3.3.11, 5.2 | In-memory repository fallback, `InMemoryCacheBackend` fallback | Implemented |
| NFR-017 | 3.7.3 | Circuit breaker: threshold 5, reset 60s | Implemented |
| NFR-018 | 5.1 | Rate limiting design row only; no per-user or global limiter is implemented in the backend or the deployed proxy | Not implemented |
| NFR-019 | 3.3.11, 3.8.3 | `CacheBackend` trait, tiered TTLs | Implemented |
| NFR-020 | 3.5.4, 5.2 | Background observation task performs a full-fleet reconciliation sweep every 10th tick (5 minutes at the default 30s interval) | Implemented |
| NFR-021 | 3.4.4 | WebSocket `/ws/events` | Partial |
| NFR-022 | — | — (design only; no signed update-package or SBOM mechanism in any deployment design) | Not implemented |
| NFR-023 | 3.8.4 | Tokio semaphore, max 5 parallel fetches | Implemented |
| NFR-024 | — | — (design only; no AI Assistant surface exists for the query performance or rate-limiting targets) | Not implemented |
| NFR-025 | 3.3.11, 3.8.1 | `Repository` abstraction with zero-config in-memory default and SQLite WAL auto-schema; the postgres/TimescaleDB backend is unwired | Partial |
| NFR-026 | 3.2.4, 5.1 | PatternFly 6 component library, CSS variable inheritance from Cockpit theme | Implemented |
| NFR-027 | 3.2.4, 5.1 | Cockpit iframe isolation, no cross-plugin shared state | Implemented |
| NFR-028 | 3.1.3, 3.4.6, 5.1 | cockpit-bridge mandatory proxy, no direct browser-to-backend connections | Implemented |
| NFR-029 | 3.5.5 | Ingestion pipeline latency budget: 5s processing, 1s WebSocket delivery | Implemented |
| NFR-030 | 3.1.4, 3.5.6 | Same-origin deployment topology; CORS-free operation; polling reads bounded by NFR-009 scale | Implemented |

### 6.3 Security Requirements

| SRS Req | SDD Section | Design Element | Status |
|---------|-------------|--------------|--------|
| SR-001 | 3.5.3 | OIDC authentication flow; config-gated anonymous Viewer access | Implemented |
| SR-002 | 3.5.3, 5.1 | MFA claim verified before Admin is granted; Viewer fallback via bootstrap role mapping | Partial |
| SR-003 | 3.6.2, 5.1 | Three-tier RBAC: Viewer, Operator, Admin | Implemented |
| SR-004 | 3.1.2 | mTLS with rustls for Keylime APIs | Implemented |
| SR-005 | 3.8.1 | `MtlsConfig.key`: HSM/Vault URI | Partial |
| SR-006 | 3.8.1, 5.1 | `MtlsConfig.key` HSM/Vault URI configuration; the client explicitly rejects pkcs11 and vault URIs and loads a plain file PEM only | Not implemented |
| SR-007 | 3.1.2, 5.1 | TLS design overlay; the optional Keylime mTLS path uses rustls, but plain-HTTP defaults and cleartext internal hops remain | Partial |
| SR-008 | 3.1.2, 5.1 | TLS 1.3 minimum enforced at the shipped browser-facing nginx edge; the backend binary itself serves plain HTTP behind it | Implemented |
| SR-009 | 3.1.2, 5.1 | rustls mTLS client to Keylime APIs (TLS 1.2 floor by library default, no explicit pin); plain http URLs are still accepted and hostname verification is disabled on that path | Partial |
| SR-010 | 3.5.3 | JWT claims with 15-min TTL | Implemented |
| SR-011 | 3.5.3, 5.1 | Server-side SessionStore with revocation | Implemented |
| SR-012 | 5.1 | CSP and security headers shipped at the deployed nginx proxy only; the backend sends no security-headers middleware and there is no input-sanitization layer beyond framework escaping | Partial |
| SR-013 | 3.3.11, 5.1 | Repository trait API excludes raw TPM/IMA/boot/PoP types | Implemented |
| SR-014 | 3.3.11, 5.1 | Repository trait API excludes PoP token types | Implemented |
| SR-015 | 3.3.11, 3.7.4 | `AuditRepository` append-only trait, SHA-256 hash chain | Partial |
| SR-016 | 5.1 | SSRF protection design row only; the webhook URL configuration is never wired to any outbound sender and no allowlist validation exists | Not implemented |
| ~~SR-017~~ | — | ~~Removed — Admin authorization suffices without a second approval~~ | Removed |
| ~~SR-018~~ | — | ~~Removed — Admin authorization suffices without a second approval~~ | Removed |
| SR-019 | 3.5.3, 5.1 | `tenant_id` JWT claim defaulting to a single tenant; no tenant filtering or cross-tenant isolation is enforced in repositories or handlers | Partial |
| SR-020 | — | — (design only; no SECRET/CONFIDENTIAL/INTERNAL classification labels or enforcement in §3 or §5) | Not implemented |
| SR-021 | 3.6.3, 5.1 | Admin-only policy write operations blocked at the proxy layer; general write operations remain available to the Operator role | Partial |
| SR-022 | — | — (design only; mTLS is in-process via the client, no Envoy/Ghostunnel sidecar option in §3) | Not implemented |
| SR-023 | 3.2.3 | `#![forbid(unsafe_code)]` on Rust crate | Implemented |
| SR-024 | 3.8.3, 5.1 | Tiered cache TTLs shipped; cache entries are stored unsigned with no signature verification or poisoning alert | Partial |
| SR-025 | 3.3.2, 5.1 | `regcount` and TPM identity fields are parsed and displayed; no TPM-key-change comparison or identity-change alert exists | Partial |
| SR-026 | 3.3.8, 3.8.1 | `log_retention_days` default 365 configuration is never read; append-only audit storage retains entries indefinitely de facto, with no archival mechanism | Partial |
| ~~SR-027~~ | — | ~~Removed — two-person rule removed; Admin authorization suffices~~ | Removed |
| SR-028 | 3.5.3, 5.1 | Fixed 900s JWT expiry shipped; the configurable session timeout is never read and there is no idle/activity-based timeout | Partial |
| SR-029 | 5.1 | Rate limiting design row only; no limiter on the session-creation endpoint in the backend or the deployed proxy | Not implemented |
| SR-030 | 3.5.3, 5.1 | PAM authentication replaces OIDC/JWT in Cockpit mode; system group → RBAC role mapping | Implemented |
| SR-031 | 3.5.5, 5.1 | Signature verification gate on ingestion, quarantine store, audit integration | Implemented |
| SR-032 | 3.1.4, 5.1 | Browser-held mTLS client key (scoped SR-005 deviation); Keylime client-cert authorization as sole access-control boundary; production-only restriction | Implemented |
