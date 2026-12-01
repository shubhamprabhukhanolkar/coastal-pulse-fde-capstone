# Coastal Pulse — Project Implementation and Engineering Handoff

Last reviewed: 28 November 2026 (Asia/Calcutta).

This document describes the implemented repository and work completed through the shared entry-screen theme toggle. It is intended for a new engineer, another coding agent, or a reviewer who has no conversation history. It records the local prototype, its operating boundaries, and how to continue development. It is not a claim of production deployment, regulatory certification, or independently measured live-model accuracy.

Documentation is saved incrementally while being authored. When making future changes, update the affected sections in this file in the same milestone as the code. Do not depend on a previous agent's chat history for implementation details.

## Contents

1. Project intention and scope
2. Implemented status and delivery history
3. Architecture and trust boundaries
4. Repository map
5. Local setup and configuration
6. Data model and persistence
7. Document intake and supervised pre-check
8. Human review, sanctions and audit
9. AI gateway, cost controls and model provenance
10. AI Portal Assistant and knowledge architecture
11. Frontend interactions, themes, sound and voice
12. HTTP interface and streaming contracts
13. Prompt governance, executive dashboards and business arithmetic
14. Verification and evidence
15. Troubleshooting and operational recovery
16. Safe continuation and future work
17. Seeded personas and practical walkthrough

## 1. Project intention and scope

Coastal Pulse is an assistive letter-of-credit (LC) document pre-check and intraday triage workbench for the fictional Coastal Commerce Bank, initially scoped to a Chennai/Centre 1 pilot. It helps a qualified human checker identify a limited set of document inconsistencies, inspect the exact supporting source, decide what to review next, and retain a reconstructable review history.

The business intention is to redirect checker time from repetitive screening toward complex LC review and mentoring. It is not a headcount-reduction model. Faster turnaround and fewer avoidable refusals are scenario objectives; the prototype does not establish measured production savings.

The primary user is a Trade Operations CDCS checker. Finance, Security and Risk & Assurance personas provide role-specific oversight. The entry page is a local persona simulator, not a real customer-registration system or enterprise identity provider. References to the sign-up screen in design requests refer to this entry/role-selection page.

Core capabilities already implemented:

- Searchable presentation queue with lane and expiry ordering.
- Multi-PDF upload linked to trusted LC terms and a visible supervised processing trace.
- Five constrained categories of assistive checks and mandatory citation critique.
- Seven-document workbench with rendered source PDFs and quote/line references.
- Finding confirmation/dismissal and a minimum active-review gate before human attestation.
- Financial Crime simulation that locks potential sanctions hits against fast tracking.
- Role/centre access enforcement and signed daily entitlement manifests.
- Database audit immutability triggers, signed archive mirrors and signed case downloads.
- Prompt version comparison, synthetic benchmark reporting, CRO-only activation and rollback.
- CFO, CISO and CRO dashboards with working backend endpoints.
- A knowledge-grounded AI Portal Assistant with approved live Gemini calls and Groq fallback.
- Responsive light/dark UI, optional interface sounds, answer read-aloud and question dictation.

Scope limits are essential to understanding the project. There is no SWIFT integration, no automated Trade Platform write, no production SSO, no real sanctions-clearing integration, no verified India-only public-model processing, and no deployed regulated WORM infrastructure. Human legal authority is retained throughout. The app can prepare notes for manual copying; it does not execute a bank's final legal disposition.

## 2. Implemented status and delivery history

The repository is a working local full-stack implementation rather than a UI-only mock. Synthetic business data, source PDFs and local service simulators make the workflows inspectable without access to banking infrastructure.

Major completed milestones, in functional order:

1. Local React/FastAPI/PostgreSQL stack, schema, migrations, seed data, launch scripts and CI.
2. Queue, upload, supervised agent pipeline, source workbench, reviewer actions and attestation.
3. Audit reconstruction, financial/security/risk views, prompt governance and synthetic regression.
4. Provider configuration changed to Gemini primary and **Groq** fallback. Groq is the service name; it is distinct from Grok. Claude is not the intended fallback.
5. Guide & Help replaced by AI Portal Assistant; `/help` redirects to `/assistant`.
6. Assistant iteratively simplified into a full-width conversation: compact welcome, header presentation selector, six FAQ cards, category dropdown and per-user Suggestions preference.
7. Active conversations hide welcome topics and FAQ controls. A Home button beside Send returns to the welcome state.
8. Live question interpretation, reviewed-KB retrieval, contextual answer composition, citation checks and independent entailment critique added. Answer/proposal provenance identifies the actual model or local mode.
9. Optional interface sound effects added; the Audio brief moved into the assistant header. The old Slice 1 label was removed from the top-left brand.
10. Browser answer read-aloud and editable voice dictation added without a paid speech API integration.
11. Sun and moon use distinct theme-aware colors. The same theme control is available on the entry screen and inside the authenticated app, with persistent preference.

Useful completed commit landmarks:

| Commit | Milestone |
| --- | --- |
| `4ec0e9e` | Live grounded assistant RAG and actual model provenance |
| `c9213e8` | Browser read-aloud and editable voice dictation |
| `45bb22e` | Shared colored theme toggle on entry screen and app header |

The repository remote is `https://github.com/shubhamprabhukhanolkar/coastal-pulse-fde-capstone`, working branch `main`. The original project brief authorizes committing and pushing after completed milestones. Deployment remains postponed pending separate user instructions. Do not interpret a local build or a push as deployment approval.

## 3. Architecture and trust boundaries

### 3.1 Runtime topology

```mermaid
flowchart TD
  Browser[React browser UI :5173] -->|Authenticated /api/v1 requests via Vite proxy| API[FastAPI :8000]
  API --> DB[(PostgreSQL 16)]
  API --> PDFs[Local source PDFs and extracted page lines]
  API --> Archive[Signed local audit mirrors]
  API --> KB[Two reviewed Markdown knowledge files]
  API --> Gateway[Backend LLM gateway and cost ledger]
  Gateway --> Gemini[Google Gemini primary]
  Gateway --> Groq[Groq fallback]
  Browser --> Speech[Browser speech synthesis / recognition]
```

Frontend: React 18, TypeScript and Vite; React Router handles navigation, Lucide supplies ordinary icons, Framer Motion supplies transitions, and PDF.js renders source documents. The robot avatar is custom SVG/code, not an external raster asset. Styling uses CSS variables for the two palettes and responsive layout rules.

Backend: Python 3.12, FastAPI and Uvicorn; Pydantic validates input and structured model output. SQLAlchemy's asynchronous engine uses asyncpg for runtime PostgreSQL access. Psycopg supports synchronous migration/test plumbing. Alembic owns schema evolution. PDF extraction uses pypdf/pdfplumber; report generation uses ReportLab. Google Gen AI and Groq SDKs are backend-only dependencies.

Persistence: PostgreSQL stores users, scope manifests, presentations, source metadata, findings, sanctions results, prompt versions, costs and immutable audit rows. Filesystem storage holds actual PDFs and signed JSON mirrors. Filesystem mirrors are not a substitute for database transactions or production immutable storage.

### 3.2 Explicit trust boundaries

- The browser supplies questions, UI choices and selected presentation identifiers. It cannot authoritatively assert its own role, centre permissions or case status.
- JWT authentication and signed entitlements determine access on the server. Selecting a different presentation in the UI does not bypass centre enforcement.
- Trusted LC terms originate in a local Trade Platform Read API simulator/snapshot. Uploaded exporter documents cannot overwrite those terms.
- PDF text, chat history and model output are untrusted inputs. Extraction and structured generation are followed by deterministic checks and mandatory critique.
- Model instructions are layered: fixed Tier 1 policy, governed Tier 2 prompt, then constrained task/context content. A conversational answer does not activate a new stored prompt version.
- Providers receive permitted backend payloads only when the applicable live flag allows it. No provider key is exposed through the frontend.
- Browser microphone recognition is a separate browser-vendor capability. It is not sent through the FastAPI LLM gateway, and can involve online speech processing.

### 3.3 Two distinct assistant experiences

The LC workbench copilot answers against presentation evidence and response lenses. AI Portal Assistant answers against reviewed portal/business-process records and verified workflow context. They share the backend chat endpoint and provider infrastructure but have distinct grounding paths. Do not merge their evidence scopes accidentally.

## 4. Repository map

Paths below are relative to the repository root so this file remains portable.

| Path | Responsibility |
| --- | --- |
| `README.md` | Quick start, scope, workflow overview and verification |
| `Project Implementation.md` | Detailed implementation handoff and continuation context |
| `frontend/src/App.tsx` | Router, shell, local entry page, branding and shared theme toggle |
| `frontend/src/api.ts` | Bearer-token fetch, POST/SSE decoding and authenticated downloads |
| `frontend/src/trade.tsx` | Queue, intake and document workbench interactions |
| `frontend/src/pages.tsx` | Agent topology, Prompt Studio and executive views |
| `frontend/src/components.tsx` | Shared visual components, model badges, chat helpers and Audio brief |
| `frontend/src/PortalAssistant.tsx` | Assistant welcome/thread/composer, context and FAQ state |
| `frontend/src/portal-assistant.css` | Assistant responsive layout and robot/chat animation styles |
| `frontend/src/InterfaceSounds.tsx` | Opt-in Web Audio interface effects and preference |
| `frontend/src/useAssistantVoice.ts` | Dictation, answer synthesis and shared voice-stop coordination |
| `frontend/src/style.css` | Global palette, layout, component and responsive styles |
| `frontend/scripts/browser-check.mjs` | Running-app Chrome regression and screenshots |
| `frontend/scripts/voice-check.mjs` | Deterministic mocked browser voice verification |
| `backend/app/main.py` | FastAPI lifecycle, HTTP endpoints, permissions and SSE integration |
| `backend/app/config.py` | Cached Pydantic settings and root `.env` loading |
| `backend/app/db.py` | Async database/session and ORM base plumbing |
| `backend/app/models.py` | SQLAlchemy domain and ledger/archive tables |
| `backend/app/auth.py` | JWTs, entitlement validation, roles and case scope |
| `backend/app/seed.py` | Synthetic users, presentations, PDF fixtures, prices and initial prompts |
| `backend/app/benchmark.py` | Synthetic pre-check regression corpus and result calculation |
| `backend/app/agents/` | Intake, extraction, rules, critic, sanctions, orchestration and prompt tuning |
| `backend/app/services/llm_router.py` | Gemini/Groq routing, structured output, failover and spend handling |
| `backend/app/services/cost_ledger.py` | Token pricing, INR calculation, budget and CFO scenario math |
| `backend/app/services/audit.py` | Audit signing, manifests, immutable mirror/reconstruction logic |
| `backend/app/services/prompt_registry.py` | Fixed Tier 1 and governed active prompt retrieval |
| `backend/app/services/portal_assistant.py` | Role-aware KB parsing, retrieval, query planning and grounded generation |
| `backend/app/knowledge/portal_guide_kb.md` | Authoritative navigation/role/workflow FAQs |
| `backend/app/knowledge/business_process_kb.md` | Authoritative business/process/troubleshooting FAQs |
| `backend/tests/` | Domain, integration, provider, assistant and frontend-key isolation tests |
| `.github/workflows/ci-verify.yml` | Linux backend migration/tests and frontend build; no deployment |
| `start-local.ps1`, `start-local.sh` | Windows and Linux local orchestration |
| `scripts/bootstrap.ps1` | Windows local toolchain/dependency bootstrap |
| `scripts/start-postgres.ps1` | Local PostgreSQL startup |
| `scripts/stop-local.ps1` | Stop owned application processes; optional database stop |
| `scripts/init_env.py` | Preserve/create private environment configuration |
| `scripts/milestone.ps1` | Milestone staging safeguards |

Ignored machine-local directories include `.tools/`, `.runtime/`, backend `.venv/`, `backend/local_storage/`, dependency directories and generated build artifacts. An untracked `.vscode/` directory existed at the last milestone; treat it as user-owned and do not stage or remove it incidentally.

## 5. Local setup and configuration

### 5.1 Expected environment

The original working machine is Windows with PowerShell. Repository location there is `C:\Users\shubh\Desktop\FDE CAPSTONE\FDE project`; another engineer should use their own checkout location rather than hard-code this path. The running local application uses:

| Service | Address |
| --- | --- |
| Frontend | `http://localhost:5173` |
| FastAPI | `http://localhost:8000` |
| OpenAPI/Swagger UI | `http://localhost:8000/docs` |
| Health | `http://localhost:8000/api/v1/health` |
| PostgreSQL | Loopback port `5432` |

Python must satisfy `>=3.12,<3.13`. Node 20+ is required; the original workstation uses Node 24, while CI selects Node 22. PostgreSQL 16 is expected; the Windows local binary fallback is 16.6. Docker is optional and `docker-compose.yml` supplies a PostgreSQL service.

### 5.2 Windows startup and shutdown

From the checkout root:

```powershell
# Fresh checkout: installs missing tools/dependencies.
./scripts/bootstrap.ps1

# Normal startup: environment, DB, migration, seed, API, frontend.
./start-local.ps1

# Stop owned API/frontend processes; leave DB running.
./scripts/stop-local.ps1

# Stop DB as well when explicitly desired.
./scripts/stop-local.ps1 -StopDatabase
```

The launcher creates `.runtime`, initializes missing private configuration, starts PostgreSQL, runs `alembic upgrade head`, seeds missing fixtures and starts hidden backend/frontend processes. It probes readiness and writes logs/process identifiers under `.runtime/`. Existing listeners are detected; restarting after a backend configuration edit requires stopping the old backend first. Re-running the launcher alone can reuse the existing process and therefore its old cached settings.

Startup also synchronizes changed synthetic PDFs for unsealed preloaded cases, primary examples, and earlier imported/AI replay cases carrying a synthetic bundle ID. Previous document bytes and signed review decisions remain in audit history; revised documents receive fresh diagnostic checks and a new review clock. Attested cases retain their sealed documents. Queue invoice amounts, invoice dates, and shipment dates come from each case's current stored PDFs regardless of review status; the LC limit remains a separately labeled trusted term. `frontend/scripts/document-values-check.mjs` checks every queue row across pagination against the document summary returned by the API.

Backend logs: `.runtime/backend.log` and `.runtime/backend-error.log`. Frontend logs: `.runtime/frontend.log` and `.runtime/frontend-error.log`. Owned process IDs: `.runtime/server-pids.json`. On Linux, use `./start-local.sh` with the required toolchain/PostgreSQL or Docker available; its process lifetime follows the launcher.

### 5.3 Configuration contract

The root `.env` is private and ignored. `.env.example` is a safe schema/template. `scripts/init_env.py` generates a random 64-character JWT secret for a new environment and preserves existing settings. Never paste keys into this document, screenshots, prompts, commits or terminal output. A handoff recipient needs their own secrets, not a copy in Git.

| Variable | Purpose / safe documented value |
| --- | --- |
| `JWT_SECRET_KEY` | Required private session/archive signing secret; preserve securely |
| `DATABASE_URL` | Async PostgreSQL URL using `postgresql+asyncpg` |
| `SYNC_DATABASE_URL` | Synchronous PostgreSQL URL using `postgresql+psycopg` |
| `LOCAL_STORAGE_DIR` | Default `./local_storage`; relative paths resolve beneath `backend/` |
| `PRIMARY_PROVIDER` | Validated value `gemini_api` |
| `GEMINI_API_KEY` | Backend-only private Gemini credential |
| `GEMINI_MODEL_NAME` | Preferred model selector; current configured model `gemini-3.5-flash-lite` |
| `GEMINI_PRIMARY_MODEL` | Legacy alias; `GEMINI_MODEL_NAME` takes precedence |
| `GROQ_API_KEY` | Backend-only private Groq credential |
| `GROQ_MODEL` | Current fallback `openai/gpt-oss-120b` |
| `GOOGLE_GENAI_USE_VERTEXAI` | `false`; direct Gemini API integration, not Vertex deployment |
| `ALLOW_EXTERNAL_AI` | Default `false`; broad paid/live workflow gate |
| `PORTAL_ASSISTANT_LIVE` | Default `false`; narrower portal query/generation/critic live gate |
| `USD_TO_INR_RATE` | Scenario conversion `92.99` |
| `CFO_TARGET_CAP_INR_PER_LC` | Default budget target `85` |
| `INFRA_SIDE_COST_INR` | Default fixed allocation `12` |

The approved workstation configuration at handoff has portal-only live calls enabled and the broad external-AI flag disabled. Committed defaults and tests remain diagnostic. This records the approved scope, not secret values. Confirm a new environment through its health endpoint rather than assuming private configuration travels with the repository.

Settings are cached in-process. Restart the API after `.env` changes. Both database URLs should identify the intended database consistently. Changing the JWT/signing secret invalidates sessions and affects verification of existing signed evidence; do not casually rotate it as a troubleshooting step.

### 5.4 Dependency installation and migrations

Backend dependencies and Python constraints are in `backend/pyproject.toml`; use the committed uv lock via `uv sync --frozen`. Frontend dependencies use `frontend/package-lock.json`; use `npm ci`. Run Alembic before the API against a new database, then `python -m app.seed` from `backend/`. Find migration files under the configured migration directory rather than inventing a schema with `create_all`.

Manual service startup, when dependencies, configuration, database and migrations are already ready:

```powershell
# Terminal 1, from backend/
./.venv/Scripts/python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000

# Terminal 2, from frontend/
npm run dev
```

Vite proxies `/api` requests to the backend. The frontend expects that proxy or an equivalent hosting arrangement; a static deployment requires separate routing/API setup and is not provided by a successful `npm run build` alone.

## 6. Data model and persistence

The model definitions are in `backend/app/models.py`. Initial schema and database protections are in `backend/migrations/versions/0001_initial.py`; `0002_groq_pricing.py` adds model prices without rewriting historical accounting or audit evidence.

| ORM class / table | Important stored information |
| --- | --- |
| `User` / `users` | Local identity, display name, role, centre and CDCS eligibility |
| `Entitlement` / `centre_entitlements` | User, centre, India-date manifest and signature |
| `Presentation` / `lc_presentations` | LC ID, exporter, channel, currency, amount, trusted JSON snapshot, lane, processing trace, AI spend, review owner/timestamps/seconds, attestation and QA flag |
| `Document` / `lc_documents` | Parent presentation, document type/name, local path, SHA-256, extracted pages/lines and byte size |
| `Finding` / `discrepancy_findings` | Category, title, rule/article, exact document/page/line/quote, LC clause, source, status and reviewer/reason |
| `Interception` / `critique_interceptions` | Rejected candidate or blocked processing evidence, reason and raw structured data |
| `Sanctions` / `sanctions_screenings` | Screen reference, potential hit, entities, provider and permanently false auto-clear field |
| `PromptVersion` / `prompt_versions` | Unique version, content, parent, active flag, benchmark/provenance and creation time |
| `ResponseLens` / `response_lenses` | Named workbench response style and instruction |
| `CostEntry` / `ai_cost_ledger` | Scope/action/provider/model, fallback, token categories, USD/INR cost, latency and status |
| `ModelPricing` / `model_pricing_rates` | Input/output/cache per-million rates and rate provenance |
| `WormRecord` / `worm_audit_records` | Case/centre/event, signed JSON payload, eight-year retention target and timestamp |

Foreign keys link evidence and decisions to a presentation. JSONB stores versioned snapshots, extracted page structure, traces and structured audit details. Numeric/Decimal columns preserve monetary precision; presentation and ledger records should not be treated as ordinary floating-point accounting objects.

Filesystem storage is normally `backend/local_storage/`:

- `pdfs/<lcId>/`: actual source PDF bytes, generated fixtures or uploaded bundles.
- `worm_archive/<recordId>.json`: signed audit mirrors written after database commit.
- Tests use a separate ignored storage area and database; they must not be pointed at the ordinary demo database.

The database and filesystem form a coupled local dataset. A database-only backup cannot restore missing source PDFs. A mirror-only backup cannot restore active workflow state. Preserve the signing secret separately and securely if retained signatures must remain verifiable.

## 7. Document intake and supervised pre-check

### 7.1 Supported document set

The constrained seven-document set is Commercial Invoice, Bill of Lading, Packing List, Certificate of Origin, Insurance Certificate, Inspection Certificate and Draft (Bill of Exchange is recognized as Draft). Document identification examines extracted title text. There is no OCR path for scans or general-purpose document classification claim.

The normal fast-track scope requires the digital portal channel, exactly the recognized set within seven documents, matching currency evidence, no evidence gaps and no sanctions hit. Upload accepts 1–20 PDF files at the HTTP layer, but a bundle beyond the seven-document pilot scope goes to manual routing. The combined payload cap is 20 MiB, enforced before any model call.

### 7.2 Upload flow and process lifetime

1. The checker selects a source LC and drops/selects PDFs in the queue intake UI.
2. The server verifies the CHECKER role and centre access to the source LC.
3. It reads bounded file content, enforces the combined size cap and sanitizes filenames.
4. It creates a **new** presentation ID. The existing source presentation is not overwritten.
5. Trusted terms are copied from the source snapshot; the read-source identifier is retained. The new presentation date uses the current India date, which can change date-rule results compared with the original fixture.
6. A retained asyncio task executes intake/orchestration with its own database session, emitting progress into a queue for the SSE response.
7. The pipeline persists the final lane, trace, findings, screenings and archive event before returning completion.
8. Intake rejection persists a blocked/manual case and interception. Unexpected pipeline failure rolls back the work transaction and records a manual-routing failure event.

The task set and progress queue are in-memory process mechanisms, not a durable job service. A browser disconnect does not itself provide job persistence; process termination can interrupt work. A production worker queue, restart recovery and operational retries remain future work.

### 7.3 Intake security and parsing

`IntakeSandboxGate` validates PDF magic bytes, rejects encryption, active actions/JavaScript/embedded-file structures, PDFs over 100 pages, image-only/empty pages and pages over 100,000 extracted characters. It screens suspicious document names/text for instruction overrides, secret-exfiltration requests and attempts to break untrusted-document delimiters. Hidden white text is also screened.

Accepted pages retain a one-based page number, full extracted text, indexed lines, and an escaped `<UNTRUSTED_TRADE_DOC ...>` wrapper. A SHA-256 and byte size bind metadata to stored bytes. These are local parser/security heuristics, not a guarantee against every malicious PDF or a substitute for a hardened production malware sandbox.

### 7.4 Supervised stages

```mermaid
flowchart TD
  Intake[IntakeSandboxGate] --> Rules[DeterministicUCP600Engine]
  Intake --> Sanctions[SanctionsPreScreenService]
  Rules --> Extractor[ExtractorCrossDocAgent]
  Sanctions --> Extractor
  Extractor --> Critic[CritiqueAgent]
  Critic --> Router[TriageRouter]
  Router --> Audit[Persist trace, results and PRECHECK_COMPLETED archive]
```

The supervisor runs sanctions screening and deterministic rules independently using `asyncio.gather`; the synchronous rules run in a thread. Extraction then runs with the configured prompt/gateway, and all candidate findings pass the critic. This is supervised application orchestration, not autonomous agents with authority to execute bank actions.

Live extraction is supplemented by independent local structured checks so a model cannot omit known exact-field contradictions silently. The extractor also expects confirmation that both semantic categories were checked; missing confirmation becomes an evidence gap. This preserves the distinction between an accepted cited observation and a claim that an entire document set is legally sound.

The five supported finding kinds are:

| Kind | Implemented responsibility |
| --- | --- |
| `LATE_SHIPMENT` | B/L on-board date after the trusted latest shipment date |
| `PRESENTATION_PERIOD` | Presentation after the earlier of expiry and shipment plus the allowed period (default 21 days) |
| `AMOUNT_CURRENCY` | Available-credit/currency checks and invoice/draft total consistency |
| `GOODS_MISMATCH` | Invoice description versus trusted field 45A/goods terms |
| `ENDORSEMENT_CROSSDOC` | Endorsement/signature/packing consistency within the constrained evidence |

Dates and amount arithmetic are deterministic. Semantic/cross-document extraction uses structured model output in live mode or explicit labeled-field diagnostic rules when remote use is disabled. Diagnostic success on these synthetic labels must not be reported as live semantic-model performance.

### 7.5 Mandatory finding critic

Every candidate must resolve to an existing document and page and an exact verbatim quote within an indexed source line. The critic calculates the actual line index, restricts findings to the five kinds, suppresses trivial normalized business-name noise and removes prohibited autonomous-verdict wording. Rejections create interceptions rather than silently becoming legal findings. Accepted duplicates are removed by kind/document/quote.

### 7.6 Lane precedence

| Condition, in priority order | Lane |
| --- | --- |
| Potential sanctions match | `SANCTIONS_LOCKED` |
| Unsupported bundle scope, evidence gaps or budget hold | `STANDARD_MANUAL_QUEUE` |
| Accepted cited flags with sufficient scope/evidence | `CITED_PRECHECK` |
| Sufficient scope/evidence with no accepted Top-5 flags | `FAST_TRACK_READY` |
| Suspicious active/injected intake | `SECURITY_BLOCKED` via intake rejection |
| Newly created case before processing concludes | `PRECHECK_PENDING` |

“0 Top-5 Flags” describes the bounded assistive check. It is not a full legal compliance verdict. FAST_TRACK_READY still requires qualified source examination and attestation.

## 8. Human review, sanctions and audit

### 8.1 Identity and centre enforcement

Local login issues an HS256 JWT with an eight-hour expiry and explicit local issuer/audience. The browser stores it in sessionStorage under `coastal_token`. The backend validates the token, loads the current database user and checks a signed entitlement manifest for that user's centre on today's India date.

Missing/invalid manifests deny access. A background lifecycle task refreshes manifests and reconciles archive mirrors approximately every minute; “nightly manifest” refers to daily entitlement validity, not a guarantee of a once-nightly external batch integration. Presentation lookups include the caller's centre and return 404 for out-of-scope cases. Executive mutation/read actions additionally check the authorized role.

### 8.2 Finding review and attestation

Confirm/dismiss requires a CDCS CHECKER and an unsealed presentation. Valid status values are `CONFIRMED` and `DISMISSED`; dismissal requires at least ten characters of substantive explanation. The review action is archived with its actor and reason.

Heartbeats associate review ownership with one checker. The server credits bounded elapsed intervals: only positive gaps of at most eight seconds qualify, with at most five seconds added per heartbeat. Frontend focus/visibility/idle behavior controls normal heartbeat emission. This prevents a large idle interval being credited as active review, but is not independent proof that a human understood the documents.

Attestation requires all of the following, enforced on the server:

- CHECKER role, CDCS eligibility and explicit accepted legal attestation.
- Current reviewer ownership and at least 180 credited active-review seconds.
- Every cited finding reviewed; none remain pending.
- A lane eligible for assisted completion. Sanctions, security, manual and pending lanes cannot use this completion path.
- The case has not already been attested.

Successful attestation seals further finding edits, records copied notes and a signed archive event, and returns notes for manual transfer. It does not submit those notes to an external system.

Blind QA is marked by a stable centre/case hash modulo 20 (a deterministic approximately 5% sampling rule, not exactly 5% of every small batch). An additional rule escalates a current rapid review when four prior attestations by the checker also sit near the minimum review floor. Independent human blind-QA operations are outside the local prototype.

### 8.3 Sanctions behavior

The local Financial Crime simulator screens extracted exporter/party/vessel/IMO/port evidence against explicit synthetic watch-list data. Potential hits lock fast tracking and require separate Financial Crime review. There is no automatic clearance endpoint, and a database check constraint requires `auto_cleared = FALSE`. A no-hit response is a local simulation result, not a real sanctions clearance.

### 8.4 Evidence integrity and WORM simulation

Each source-PDF request checks authorization, verifies that the path remains under configured storage, and recalculates SHA-256 against intake metadata. Modified/missing bytes produce an integrity error instead of being served as the original source.

`archive()` builds a reconstructable payload including LC snapshot, PDF hashes, rule/prompt versions, findings, interceptions, costs/model calls, sanctions references, lane, reviewer, active duration, attestation, QA and event-specific fields. Canonical JSON is signed with HMAC-SHA256 using the private secret. Archive rows have eight-year retention timestamps.

PostgreSQL triggers reject update, delete and truncate operations on the protected audit store with `8-Year WORM Audit Archive is immutable`. Filesystem mirrors are written after commit with exclusive creation and reconciled from committed rows by the background task. They are signed copies, not hardware-enforced write-once objects. A database owner can alter schema; production regulated retention cannot be inferred from these triggers.

CRO reconstruction verifies stored signatures and produces JSON or PDF with a signed packet envelope. HMAC is a shared-secret integrity mechanism, not an independently verifiable public-key signature. A recipient without the secret cannot independently verify it; sharing the secret casually would undermine the control.

## 9. AI gateway, cost controls and model provenance

### 9.1 Scope and provider selection

All model calls go through `LLMGatewayRouter.call`. The broad `ALLOW_EXTERNAL_AI` flag enables supported workflows generally; `PORTAL_ASSISTANT_LIVE` permits only action names `portal_query`, `portal_assistant` and `portal_critic`. Keys alone do not authorize live calls. Missing keys or a disabled scope yield diagnostic metadata and local behavior.

Configured primary: Google Gemini `gemini-3.5-flash-lite`. Configured fallback: Groq `openai/gpt-oss-120b` via the official async Groq SDK. These are the implemented model identifiers and historical smoke-test configuration, not a promise that provider availability/pricing never changes. Vertex use is explicitly rejected in this local gateway.

The primary can receive up to two attempts, followed by up to two Groq attempts. Forced fallback skips Gemini. Permanent client/credential errors skip redundant same-provider retries; transient failures, timeouts or invalid schema can lead to retry/fallback. Calls have approximately 35-second limits. If providers cannot return usable structured data, the caller receives local/diagnostic or budget-hold metadata rather than fabricated model success.

### 9.2 Structured output and provenance

Gemini requests JSON with a response schema. Groq requests JSON-object output and includes the Pydantic JSON schema in the prompt. Both paths validate returned JSON through the same Pydantic model. No provider-side tools are enabled for Groq. Schema-rejected responses are recorded as such and do not become accepted findings or answers.

Gateway metadata identifies mode, provider, actual generating model and fallback state. ModelBadge displays that provenance beside completed assistant answers and Prompt Studio proposals/revisions. Local fallback says no LLM/local mode; it must not display a model name as if that model generated the final text. A pipeline can incur planning/generation/critic calls even when the final answer is withheld and replaced locally; the cost ledger and pipeline metadata capture those attempted stages.

### 9.3 Spend calculation and budget

For supported calls, the ledger records input, visible output, thinking and cached token counts. Cached input is excluded from ordinary input billing. Thinking and visible output are priced at the output rate. Groq completion counts include reasoning, so reasoning is subtracted to derive visible output and avoid double counting.

```text
USD = ((input - cached) × input_rate
       + cached × cache_rate
       + (visible_output + thinking) × output_rate) / 1,000,000
INR = USD × configured_USD_to_INR_rate
```

Implemented rate snapshots per million tokens:

| Model | Input USD | Output USD | Cached input USD |
| --- | ---: | ---: | ---: |
| `gemini-3.5-flash-lite` | 0.30 | 2.50 | 0.03 |
| `openai/gpt-oss-120b` | 0.15 | 0.60 | 0.075 |

Older configured model rates remain for historical scenario compatibility. A new model requires both a supported static allowance and a seeded database price; arbitrary unpriced model names are rejected. Review official provider documentation before changing a rate; do not rewrite old ledger/audit entries to make history match a new price.

For a selected LC, a row lock serializes spend checks. The pre-call guard estimates conservative UTF-8 prompt/output cost, takes the highest relevant model allowance, includes up to four attempts and the fixed ₹12 side allocation, and compares against the ₹85 target. Timeout/failure usage can be unknown; the case's spend guard reserves an allowance rather than assuming it was free. Unknown-usage ledger entries are not proof of exact provider billing. Portal questions without a selected LC are centre-accounted with no per-LC row budget; there is no implemented tenant-wide quota/rate limiter claim.

## 10. AI Portal Assistant and knowledge architecture

### 10.1 Authoritative knowledge files

The two required files are `backend/app/knowledge/portal_guide_kb.md` and `backend/app/knowledge/business_process_kb.md`. The former covers roles, navigation and exact next actions; the latter covers system processes, rules, architecture and troubleshooting. Voice instructions are also included in the portal guide.

Each FAQ record uses this parser-compatible structure:

```markdown
## stable_id | Human-readable title
Roles: ALL
Category: Getting started
Keywords: relevant search words
Q: A realistic user question?
A: Reviewed answer on one physical line.
Next: /queue | Open Triage Queue
```

`Next` is optional. Roles may name eligible role values; `ALL` makes a record generally visible. Preserve unique IDs. The parser reads `Key: value` fields line by line, so multiline answer prose cannot simply be inserted as arbitrary wrapped Markdown. Keep the record format intact or change and test the parser deliberately. Catalogue routes are allowlisted; selected-case workbench routes are derived by trusted application code.

### 10.2 Verified context

`GET /api/v1/assistant/context` returns the authenticated name, role/centre, selected presentation choices, eligible prompt catalogue, source filenames and a next-step recommendation. It accepts current-page and optional LC hints, validates the route and checks case scope on the server.

Workflow state includes LC ID, lane, pending finding count, active-review seconds and attestation status. Next-step selection accounts for sanctions/pending/manual lanes before ordinary checker progression: pending findings, review floor, attestation or sealed review. CFO/CISO/CRO default to their appropriate oversight guidance. This is computed application state, not a guess based on a user writing “I am the CRO.”

### 10.3 Retrieval and generation sequence

This is a lightweight RAG implementation over a small reviewed catalogue. It does not use a vector database or persisted embeddings.

1. Resolve trusted workflow and role-eligible records.
2. Run local keyword retrieval: normalize terms, ignore common stop words, weight question/title/keyword overlap more heavily than answer-body overlap, and return the best matches. Recognized next-step questions can select the workflow's recommended record directly.
3. In approved live mode, call `portal_query` with the untrusted question, bounded history, verified state and role-eligible catalogue. The model returns at most four source IDs and a rewritten search query.
4. Reject invented or noneligible IDs. An empty relevant-source plan produces a knowledge-gap response. Merge valid selected IDs with local query matches, bounded to six records for normal generation.
5. Adapt the generation prompt for the verified role and current workflow using `portal-rag-v2`. This is a per-request prompt, not a prompt-registry mutation.
6. Call `portal_assistant` using only retrieved answers, verified state and the bounded conversation. Output consists of at most four claims, each with text, source ID and an exact supporting quote.
7. Verify every source ID and quote substring locally and pass the assembled answer through the mandatory chat critic.
8. Call a separate `portal_critic` stage to check semantic entailment, permissions, numerical claims and workflow consistency. This is an independent invocation through the shared gateway, not a claim of a separate vendor/model.
9. Return the grounded answer, sources, safe action links, workflow, prompt version, pipeline trace and generating-model metadata. Unsupported generation is withheld or replaced by an explicitly local cited answer. Failed planning/provider availability can fall back to reviewed local retrieval.

The browser sends at most four recent nonempty message entries, each bounded to approximately 1,400 text characters plus its role prefix; the server allows at most four history strings of 1,500 characters. This is bounded conversational context, not a persisted long-term chat memory. Questions are capped at 3,000 characters.

The approved live payload scope includes questions, bounded recent conversation, reviewed KB excerpts and verified role/centre plus selected-case workflow metadata. The portal path does not automatically attach the full PDF bundle. Nevertheless, whatever sensitive material a user types into the question/history can enter that payload; scope controls do not redact arbitrary user prose automatically.

### 10.4 Evidence and refusal behavior

Sources display the reviewed record title, filename and answer excerpt. They are portal/business-process evidence, not fabricated PDF citations. Case-specific action links are built from approved records and the verified LC. Unknown questions receive an explicit knowledge-gap response rather than general-world improvisation.

Exact quote checks and the separate semantic critique reduce unsupported-answer risk. They do not prove that the reviewed KB is correct or that a model cannot make an error. Update the KB whenever behavior changes, preserve permission boundaries, and extend adversarial/grounding tests for changes to retrieval or claim validation.

## 11. Frontend interactions, themes, sound and voice

### 11.1 Routes and navigation

| Route | Screen and principal interaction |
| --- | --- |
| `/login` | Local persona selection and entry; shared light/dark toggle |
| `/queue` | Database-backed counts, filters/search/sort, multi-PDF intake |
| `/workbench/:lcId` | PDF/source review, cited findings, copilot, review floor and attestation |
| `/agents` | Supervised topology, persisted case traces, interception evidence and synthetic targets/results |
| `/prompts` | Tier 1 envelope, Tier 2 editor, candidates/diff/provenance and CRO activation |
| `/assistant` | AI Portal Assistant welcome, FAQs, context and conversation |
| `/help` | Compatibility redirect to `/assistant` |
| `/exec/cfo` | Financial scenario/sensitivity and actual provider-cost ledger |
| `/exec/ciso` | Scope/payload/security evidence and adversarial PDF exercise |
| `/exec/cro` | Human-review/QA metrics and signed reconstruction download |

The sidebar uses a custom robot for the assistant. On smaller screens navigation becomes compact and the identity/persona control remains accessible. Frontend routing is presentation; server-side role checks remain authoritative.

### 11.2 Assistant layout and state transitions

The assistant intentionally occupies the available workspace. Earlier connected-workspace identity cards, source-explainer side panels and search/prioritize presentation panels were removed to reduce clutter. The presentation context selector now lives near the top inside the chatbot header, with the Audio brief before it.

The welcome includes an animated robot, compact personalized greeting, and two starter actions: Guide my next step and Understand the process. Topic selection is a small dropdown. The per-user Suggestions switch controls FAQ visibility and persists under `coastal_faq_<userId>`. Recommended contains six source-backed questions, centered as a three-column/two-row grid on desktop and two columns on mobile. Category contents are role-eligible KB records.

Clicking a FAQ or starter, or sending typed text, switches to the conversation. The welcome topics, Suggestions control and FAQ grid disappear entirely during active chat. A small Home icon beside Send appears only after chat has started; it clears visible messages/draft/errors and restores the welcome with the user's saved preference. New conversation in the header also returns Home. These controls are disabled while the request is busy.

Assistant messages render concise paragraph text, expandable sources, safe action links, a source-verification state and generating-model badge. A processing indicator occupies the pending answer. Robot breathing/blinking, thinking pulses, smooth message transitions and FAQ hover states provide feedback, with reduced-motion handling. The welcome uses content-sized spacing to avoid an artificially stretched empty message area. Smaller screens may scroll; the goal is readable, compact composition rather than squeezing all content into a fixed-height panel.

Requests use an incrementing request ID to ignore stale asynchronous responses on navigation/unmount. Chat history is local component state; Home/reload does not restore a prior conversation from a chat database. Sending failures expose an error and preserve/recover the user's question where appropriate.

### 11.3 Themes

Global CSS variables define dark Phantom Aurora and light Coastal Sapphire Daylight palettes. The root `data-theme` attribute selects them. The selected preference persists in localStorage under `coastal_theme` and remains in the same Shell state before/after login.

The shared `ThemeToggle` in `App.tsx` is used both above the entry form and in the authenticated topbar. Its moon uses theme-aware blue (`--blue`); its sun uses theme-aware gold/amber (`--amber`). The selected icon gets a matching translucent circular background. Labels/title communicate the action, and `aria-pressed` represents light-mode selection. This is the same implementation in both locations, avoiding independent theme preferences or color drift.

### 11.4 Interface sound effects

`InterfaceSounds.tsx` provides opt-in, low-volume synthesized sine cues for clicks, selection switches, navigation, success and errors. It uses one shared Web Audio AudioContext and short envelopes; there are no downloaded audio files. Repeated cue throttling and cleanup reduce overlap. The persistent preference is `coastal_ui_sounds` with legacy preference migration.

The topbar switch controls **interface effects only**. A muted click creates no cue. Explicit spoken brief/answer playback is separate. Speech controls use `data-sound-control` to avoid adding ordinary click tones during speech interactions. The frontend stream helper emits `coastal-event` and `coastal-error`; shared error handling also exposes error feedback. Browser autoplay/audio failures must not interrupt application workflows.

### 11.5 Spoken brief versus answer read-aloud

The header Audio brief is a short contextual overview, with play/pause/resume and speed selection. It is not the voice-dictation feature and does not replace interface effects.

Completed assistant answers have Read aloud/Stop beside their evidence/model footer. Playback constructs a `SpeechSynthesisUtterance` from the answer text, not source filenames or metadata, and prefers a matching installed local voice (or an English local voice). If none is available, browser defaults apply. There is no automatic reading of streaming fragments and no server-side TTS request.

`stopVoice()` dispatches `coastal-voice-stop` and cancels browser synthesis. The voice hook and brief listen for ownership changes, preventing simultaneous brief/answer playback or dictation capturing the app's own spoken answer. Starting a new question, returning Home, hiding the assistant tab or unmounting stops voice activity. This shared event is an intentional contract: future speech controls should participate instead of invoking unrelated playback independently.

### 11.6 Voice dictation

The microphone beside Send feature-detects `SpeechRecognition` or `webkitSpeechRecognition`. It starts only after an explicit click and browser permission. There is no always-on listening or automatic restart. Recognition uses the browser language, one recognition session and interim results.

The initial draft is preserved as a prefix. Every recognition event rebuilds the transcript from the browser's accumulated results, avoiding duplication when an interim hypothesis changes. The combined text is capped at 3,000 characters. The textarea is read-only during listening to prevent competing manual edits; stopping releases it for correction. Dictation does not send the draft. The user explicitly selects Send.

Permission denial, no detected speech and service/network errors show actionable text and preserve ordinary typing. Unsupported browsers show an unavailable message and disabled mic; the rest of chat remains usable. Starting playback or leaving the relevant view aborts capture and ignores stale events.

No paid speech API, speech-model server, backend audio upload or audio archive was added. Browser recognition can use a browser-vendor online service and is not guaranteed offline or available across browsers. Local synthesis is preferred when possible, but installed voices and behavior depend on the browser/OS. Test real recognition on the target browser with microphone access; headless mock tests cannot establish transcription quality. A future hosted prototype will need a suitable secure context for browser microphone permissions.

## 12. HTTP interface and streaming contracts

All application endpoints use the `/api/v1` prefix. Except health and local persona login, application endpoints depend on the authenticated current user. View `/docs` for request/response schemas. The current implementation centralizes endpoint wiring in `main.py`; service/agent modules contain the specialized behavior.

| Method and relative endpoint | Behavior and additional role restriction |
| --- | --- |
| `GET /health` | Database version, local/residency mode, broad and portal live flags |
| `POST /auth/login` | Persona `checker`, `cfo`, `ciso` or `cro`; local JWT and user |
| `GET /auth/me` | Verified current user |
| `GET /presentations` | Centre-scoped presentations with finding counts |
| `GET /presentations/{lc_id}` | Scope-checked snapshot, documents, findings, sanctions and sealed notes |
| `GET /documents/{doc_id}/pdf` | Authenticated, storage-constrained, hash-verified PDF bytes |
| `POST /presentations/upload` | CHECKER; multipart files/source LC/optional forced fallback; SSE |
| `POST /findings/{finding_id}/review` | CDCS CHECKER; confirm/dismiss and archive |
| `POST /presentations/{lc_id}/heartbeat` | CHECKER; bounded active-review credit/ownership |
| `POST /presentations/{lc_id}/attest` | CDCS CHECKER; all review gates and legal acceptance |
| `GET /agents` | Scoped traces, critic saves and declared targets |
| `GET /assistant/context` | Role-eligible knowledge prompts and verified workflow |
| `POST /chat` | Chat/copy assistance, portal branch or evidence copilot; SSE |
| `GET /prompts` | Prompt versions, locked envelope and response lenses |
| `POST /prompts/tune` | CHECKER or CRO; create an inactive candidate |
| `POST /prompts/{version}/activate` | CRO; activate/restore a stored version |
| `GET /benchmark` | Run local structured synthetic regression |
| `GET /exec/cfo` | CFO; ledger, rates and scenario arithmetic |
| `GET /exec/ciso` | CISO; payload/security/scope and mode data |
| `POST /security/red-team` | CISO; five adversarial-PDF checks and persisted evidence |
| `GET /exec/cro` | CRO; reviewed/dismissal/QA/archive metrics |
| `GET /audit/{lc_id}?format=json` | CRO; signed reconstruction; `format=pdf` for PDF |

### 12.1 Chat request shape

```json
{
  "message": "What should I do next?",
  "context": "portal_assistant",
  "lc_id": "LC-2026-8842",
  "current_page": "/assistant",
  "history": ["user: How do I find a presentation?"],
  "force_fallback": false
}
```

`lc_id` may be null; omit history for a fresh conversation. Workbench chat uses its applicable context and a response lens such as `SENIOR_CDCS_CONCISE`, `JUNIOR_ISBP_TEACHER`, `RM_EARLY_WARNING_DRAFT` or `EXECUTIVE_BRIEF`. The default nonportal context is queue. User question instruction-override screening occurs before the selected chat branch.

### 12.2 SSE behavior

The frontend uses a POST fetch reader rather than EventSource, allowing bearer authentication and a JSON or multipart body. Each frame is `data: <JSON>` followed by a blank line. The shared decoder carries partial network chunks forward until full frame boundaries arrive.

Chat events include `trace`, `token` and `complete`. Complete includes the final checked text/citations, gateway metadata and portal sources/actions/workflow as appropriate. Upload emits stage information and a final case/lane completion, or an error with manual-routing information. Keepalive comment frames maintain long uploads.

Chat is not raw provider-token streaming. The backend obtains and checks the answer before emitting short display chunks (the evidence copilot uses chunks up to about 48 characters). The UI therefore can show a thinking interval before text appears. Do not move unreviewed provider tokens straight into the thread to reduce latency without preserving the grounding gate.

Ordinary API errors use FastAPI `detail`; the frontend surfaces string details with a fallback message. Authentication/download helpers attach the token. Local CORS permits localhost/127.0.0.1 port 5173. Remote hosting requires deliberate origin, proxy, HTTPS and identity changes.

## 13. Prompt governance, executive dashboards and business arithmetic

### 13.1 Prompt Studio

Tier 1 is a code-locked security envelope: exporter evidence is passive, legal authority remains human, sanctions cannot be auto-cleared, tools are read-only, scope is Top-5 and exact source evidence is required. Tier 2 is governed extraction/editorial guidance. Response lenses change explanatory style and do not replace security policy.

CHECKER/CRO can propose a Tier 2 change with a 20–3,000-character instruction; content has an 8,000-character limit and is screened for envelope override attempts. The tuner can consider up to ten scoped dismissed findings after screening their feedback. With broad live AI disabled it creates a local candidate; the portal-only live flag does not authorize `prompt_tuner`.

Candidates record parent version, content, synthetic benchmark, generating-model metadata and a unified diff. A PostgreSQL advisory transaction lock serializes version allocation and activation. New patch versions are inactive until the CRO activates one. Rollback is activation of an existing previous version.

Important implementation distinction: the benchmark is run and displayed when a candidate is created, but the activation endpoint currently checks role/version and performs activation; it does **not** independently enforce benchmark thresholds or external validation approval. Do not describe this as an enforced production release gate. The API itself notes that independent model validation is required for live rollout.

### 13.2 CFO dashboard

The dashboard separates actual provider accounting from scenario economics. Ledger entries are recorded by real gateway calls, including fallback/unknown-usage state. Synthetic seed processing does not fabricate billed tokens. Actual spend began at zero before live tests and changes as approved calls occur.

Scenario assumptions: 1,444 monthly presentations (17,328 annually), ₹1,200 per hour of redirected effort, ₹24,00,000 build cost, ₹1,20,000 monthly run cost, and either 18 or 9 minutes saved per presentation.

| Scenario metric | Base: 18 minutes | Half-right: 9 minutes |
| --- | ---: | ---: |
| Annual hours redirected | 5,198.4 | 2,599.2 |
| Monthly gross value | ₹5,19,840 | ₹2,59,920 |
| Monthly net after run cost | ₹3,99,840 | ₹1,39,920 |
| Exact payback months | 6.0024 | 17.1527 |
| Requested headline payback | 6.0 | 17.1 |
| Year-1 net ROI | 99.92% | -30.04% |

The half-right requested headline uses rounded intermediate net value of ₹1.40 lakh. Exact arithmetic rounds to **17.2** months at one decimal, and the UI explicitly explains this while preserving the requested 17.1 headline. Do not silently “fix” one number without keeping that distinction visible. Year-1 ROI includes build cost; the cumulative payback curve subtracts the build before accumulating monthly net.

Exporter-day proxies (51,984 / 25,992) and ₹6.4 crore refusal exposure are separate scenario proxies, not additions to booked financial ROI. Freed capacity is presented as redirection, not staffing cuts.

### 13.3 CISO dashboard

Shows document sizes/hashes, 20 MiB cap, centre scope, security interceptions, zero write tools, legacy auto-check mute and distinct global/portal live flags. The red-team action builds five actual local PDFs carrying injection strings, runs the intake scanner, records hash/result evidence and adds an archive event. It makes zero provider calls. It does not constitute a full penetration test or production malware evaluation.

India residency is visibly a local simulation. Direct public Gemini/Groq calls do not establish India-only processing, private connectivity or a production gateway agreement.

### 13.4 CRO dashboard

Shows reviewed finding counts, dismissal rate (null when no reviewed denominator), attested reviews, QA flags and archive events. Case reconstruction supports signed JSON/PDF downloads. Targets and synthetic test results must remain distinct from measured live deployment metrics. There is no independent blind-QA team/system connected.

## 14. Verification and evidence

### 14.1 What has been verified

The most recent implementation milestones produced the following results. These are historical successful runs, not a statement that documentation writing itself reran the entire suite.

| Verification | Latest recorded evidence / qualification |
| --- | --- |
| Backend pytest | 57 passing tests after voice/KB changes; a Windows pytest-cache permission warning did not fail tests |
| Frontend production build | TypeScript and Vite passed after the shared theme-toggle change |
| Running-app Chrome regression | All 45 checks passed after adding voice; no uncaught browser errors |
| Voice verification | Passed mocked recognition/synthesis and mocked chat-response checks; no microphone capture/provider calls in this script |
| Theme entry-screen verification | Checked distinct sun/moon colors, entry toggle, reload persistence, preservation after login and mobile visibility/width |
| Live Gemini smoke test | Approved live assistant response generated with `gemini-3.5-flash-lite` and grounding critique |
| Live Groq smoke test | Forced fallback response generated with `openai/gpt-oss-120b` and grounding critique |
| Synthetic benchmark | 50 labeled bundles; precision/recall/groundedness 100% on that constructed corpus, zero missed categories and 5/5 injection-string blocks |

Historical live smoke-test evidence was saved in ignored `.runtime/rag-live-proof.json` and `.runtime/rag-groq-proof.json` on the original machine. Browser screenshots/results are in ignored `.runtime/browser/`. These artifacts do not travel automatically with Git and should not be assumed present on a new checkout. Review them for sensitive content before sharing.

The 50-bundle benchmark runs deterministic rules, diagnostic extraction and local critic cases. It does not call live models, measure shadow agreement or validate an edited prompt's real model behavior. No clinical-style/general accuracy, production throughput, legal correctness or broad adversarial-resilience claim follows from those scores.

### 14.2 Commands

Start the local database/app first where applicable, then run:

```powershell
# From repository root: backend suite.
Set-Location backend
./.venv/Scripts/python.exe -m pytest -q

# From frontend/: production build.
Set-Location ../frontend
npm.cmd run build

# Running-app browser regression, Chrome installed locally.
node scripts/browser-check.mjs

# Deterministic voice UI checks, no real microphone/audio transcription.
node scripts/voice-check.mjs
```

On Linux use the appropriate virtual-environment executable or `uv run pytest -q`; npm does not require the `.cmd` suffix. Use the directory-specific commands rather than assuming all tools run from the checkout root.

### 14.3 Test isolation and coverage responsibilities

`backend/tests/conftest.py` sets a separate PostgreSQL database named `coastal_pulse_test`, redirects local storage under a test directory, disables both live flags and empties provider credentials. It migrates/seeds the test database and freezes intake dates to the November 2026 fixture date to keep fixed synthetic document dates meaningful. Test setup needs database creation rights. Audit rows remain append-only between runs; the test suite is designed around that constraint.

| Test file | Principal coverage |
| --- | --- |
| `test_domain.py` | Date/amount rules, uncertain evidence, real PDF extraction, injection/white text, exact quotes, cost arithmetic and policy bounds |
| `test_integration.py` | HTTP flows, centre/role controls, manifest tampering, WORM mutations, sanctions constraint, upload lanes, review/attestation, prompt rollback, signed audit and budget guard |
| `test_gateway.py` | Retry/fallback, forced outage, missing keys, schema rejection accounting, mocked SDK payload/usage and narrow live scope |
| `test_provider_config.py` | Model alias precedence, Groq configuration and reasoning/cache accounting |
| `test_portal_assistant.py` | KB structure, role filtering, trusted workflow, grounded local/live mock responses, history, invalid sources, invented quotes and semantic-critic refusal |
| `test_no_frontend_ai_leak.py` | Frontend/provider separation checks |

The browser regression operates on the running demo app, not the isolated pytest database. It can create prompt candidates, uploads/security evidence and other test artifacts. It uses the running server's AI mode: with portal live enabled it may incur approved provider usage for assistant checks. Do not assume “browser test” means “network-free.”

Voice checks mock both browser speech APIs and the chat reply; they verify draft preservation, interim replacement, explicit Send, read/stop state, playback/dictation coordination, denial handling, Home cleanup, mobile width and unsupported recognition. They do not validate a real microphone, accent/language accuracy, installed voice acoustics or browser-vendor service availability.

### 14.4 CI behavior

`.github/workflows/ci-verify.yml` runs on pushes and pull requests with read-only repository permissions. It starts PostgreSQL 16 on Ubuntu, installs Python 3.12 with uv, performs frozen backend installation, migrations, seed and pytest, then installs frontend dependencies and builds with Node 22. The committed CI path does not run the full browser suite, capture a real microphone or deploy the application. A successful local build is not evidence of a successful remote CI job unless that job is separately inspected.

## 15. Troubleshooting and operational recovery

| Symptom | Check / next action |
| --- | --- |
| Frontend cannot load API data | Confirm API health on port 8000, Vite proxy on 5173 and backend error log; verify both services were launched from the intended checkout |
| Startup reports a port conflict | Inspect the owning process before stopping anything; the launcher should reuse a healthy app, but another checkout may own the port |
| Backend settings appear unchanged | Stop/restart the backend; Pydantic settings are cached and launcher readiness can reuse an existing process |
| Database connection/migration failure | Start PostgreSQL, verify both connection URLs identify the intended DB, inspect `.runtime/postgres.log`, then migrate from `backend/` |
| Login says seed required | Run `python -m app.seed` with the intended environment/database |
| Session expired after restart | Select a persona again; verify the signing secret was preserved and the token's eight-hour validity |
| Entitlement denied | Check India-date manifests, secret/signature consistency and lifecycle refresh logs; do not bypass the authentication dependency |
| Centre 2 case gives 404 | Expected scope protection for Centre 1 personas; do not remove the centre predicate to expose a fixture |
| Assistant shows Local / no LLM | Inspect approved live scope, presence of backend keys, price-seeded model names, gateway failures and selected-case budget; a key alone does not enable calls |
| Workbench/tuner remains diagnostic while assistant is live | Expected with only `PORTAL_ASSISTANT_LIVE=true`; broad workflows remain gated by `ALLOW_EXTERNAL_AI` |
| Forced fallback cannot call a provider | Confirm a Groq key/model is configured privately. Forced fallback intentionally skips Gemini; no fallback key gives local behavior |
| Live answer replaced by reviewed local text | Planning, schema, exact quote, semantic critique, provider or budget checks may have failed. Inspect trace/interceptions/ledger rather than removing the critic |
| Generic/out-of-scope answer withheld | Add a reviewed FAQ if appropriate; do not widen into unsupported general-world claims just to make it answer |
| Uploaded bundle routes manual | Inspect missing documents, unknown types, text extraction, currency evidence, evidence gaps, budget or updated India presentation date |
| PDF request returns integrity conflict | Compare stored source/hash and intake evidence. Restore verified original bytes or investigate tampering; do not silently rewrite the archived hash |
| Attestation unavailable | Check CHECKER/CDCS status, review owner, 180 active seconds, pending findings, lane and already-attested state |
| Review clock barely advances | Keep source view focused/active; stale or large heartbeat gaps are not credited. Do not manipulate timestamps to demonstrate completion |
| Sanctions case cannot fast-track | Expected. Separate Financial Crime review is required; auto-clear is deliberately unavailable |
| Archive update/delete/truncate fails | Expected WORM trigger. Add a corrective event if needed; do not disable the trigger for ordinary testing |
| Audit signature fails after secret change | Recover the appropriate secure historical secret/backup or treat verification as failed. Regenerating signatures is not valid historical evidence |
| Dictation button disabled | Browser lacks the supported recognition API; typed input remains available. Verify target-browser capability |
| Microphone denied/no speech/network error | Check site permission, physical mic, browser/OS settings and browser-vendor connectivity; Stop and edit/type instead |
| Read-aloud unavailable | Check browser synthesis support and installed voices. Explicit user interaction is required; voice quality varies |
| No interface click sounds | Enable the sound switch; it defaults off and is independent of spoken playback. Check browser audio unlock/mute |
| Suggestions missing | During active chat this is intentional; return Home. On welcome, inspect the user-tweakable Suggestions preference |
| Old source/date fixture behaves differently later | New uploads use today's India date. Pytest freezes intake dates, but ordinary interactive intake does not |
| Windows build fails with `spawn EPERM` | Restricted execution environments can block esbuild/Chrome subprocesses. Use the approved execution permissions; do not weaken app security policy |

Recovery should preserve evidence. Avoid deleting `.runtime/pgdata`, `local_storage`, signing secrets or immutable rows merely to get a fresh-looking demo. If a disposable clean environment is needed, create a separate database/storage root and document it. The initial migration explicitly prohibits a destructive downgrade of retained audit schema.

## 16. Safe continuation and future work

### 16.1 First session for a new engineer or coding agent

1. Read this file and `README.md`; inspect `git status --short` and the latest commits. Preserve existing user changes.
2. Verify the checkout/branch and look for applicable repository instructions before editing.
3. Confirm toolchain versions and create private configuration from the template without exposing secrets.
4. Start locally, check health, enter a persona and inspect the seeded queue/workbench before changing behavior.
5. Read the focused service and tests for the feature being changed. Use actual schemas and routes rather than assumptions from screenshots.
6. Select the minimum relevant checks. Use isolated backend tests for domain changes, a frontend build for code changes, and browser checks when interactions/layout require them. Know which checks can hit live providers.
7. Update affected KB records and this handoff as behavior changes. Save meaningful documentation sections as you work, not only at the end of a long context window.
8. Stage explicit milestone files, excluding secrets/runtime/user editor files. Commit and push under the standing project instruction after verification. Do not deploy until the user supplies deployment instructions.

### 16.2 Where to make common changes

| Desired change | Start here; related checks |
| --- | --- |
| New navigation help/FAQ | Two KB files and parser/retrieval in `portal_assistant.py`; role/retrieval tests |
| Different next-step advice | `workflow()` and reviewed workflow records; trusted-state/role tests |
| New assistant layout or chips | `PortalAssistant.tsx`, `portal-assistant.css`; browser fit and chat/Home states |
| Speech behavior | `useAssistantVoice.ts` plus AudioBrief coordination in `components.tsx`; mocked voice checks and target-device manual test |
| Theme/icon or entry-page change | Shared `ThemeToggle`/Shell in `App.tsx` and CSS variables; desktop/mobile visual verification |
| Additional Top-5 rule logic | Rules/extractor/critic and benchmark/domain fixtures; review supported scope before broadening |
| Different provider/model | `config.py`, `llm_router.py`, pricing service, migration/seed/template and provider tests; verify official model/rate support |
| Review/permission behavior | `auth.py`, `main.py`, database constraints and UI controls; integration tests must preserve centre/role enforcement |
| Prompt release governance | Registry/tuner/activation endpoint and Prompt Studio; test role, concurrency, benchmark and rollback behavior |
| Accounting/ROI | `cost_ledger.py`, CFO endpoint/UI; retain exact and requested-rounded headline distinction |
| Persistence schema | Models plus a new Alembic migration; preserve protected audit data and historical prices |

### 16.3 Deliberate prototype gaps / future hardening

The following are future work, not silently assumed complete:

- Production identity, secure session design, enterprise SSO and real account lifecycle.
- Durable upload/job orchestration, retry/recovery after worker termination and deployment observability.
- Real Trade Platform read integrations and any separately approved manual/export integration; no autonomous legal/write capability is currently present.
- Real Financial Crime service and qualified clearance workflow without weakening the no-auto-clear control.
- Production data-residency agreements/routing, secrets manager, rate limits/quotas and comprehensive logging/redaction policy.
- Independent live-model evaluation, semantic benchmark datasets, shadow comparison and operational blind QA.
- A server-enforced prompt release/approval gate if the prototype's benchmark reporting is to become a release control.
- Regulated immutable storage, independent key custody/rotation and tested database/PDF/archive backups and restore.
- Broader PDF sandboxing/malware analysis. OCR and expanded/multicurrency document scope require explicit new design and validation.
- Persistent chat history or voice preferences only if requested, with appropriate privacy/retention design; current thread memory is ephemeral.
- Real-device/browser speech testing and, if required later, an explicit offline/on-device speech solution. No guarantee of cost-free hosted speech at scale follows from browser API usage.
- Production hosting, HTTPS, origin/proxy routing, CI deployment, migrations/rollback operations and monitoring. Existing unrelated deployment files are not evidence of a deployed Coastal Pulse environment.

### 16.4 Handoff boundaries and maintenance rule

The current local application is reviewable and tested within its synthetic pilot scope. Broad external document processing remains off on the approved workstation while the portal assistant alone has approved live use. Do not widen that scope or change legal/sanctions authority as a side effect of a UI task.

Private `.env`, local database, source PDFs, runtime proofs and browser-installed voices are not transferred by cloning the public repository. A recipient must reconstruct their environment using the documented scripts and obtain their own credentials/permissions. Never put those private artifacts into this file to make the handoff appear self-contained.

For every future milestone, update the implementation status, changed contracts, relevant file map, verification evidence and limitations here. Distinguish what was built, what was tested, what is simulated and what remains planned. Save those updates incrementally so a later agent can continue from the filesystem even if the conversation or token context ends.

## 17. Seeded personas and practical walkthrough

### 17.1 Local users

`backend/app/seed.py` defines the following synthetic identities. Public entry exposes the four Centre 1 personas. The Centre 2 checker exists for isolation testing, not as a fifth public login option.

| Persona ID | Name | Backend role | Centre | CDCS |
| --- | --- | --- | ---: | --- |
| `checker` | Meera Krishnan | `CHECKER` | 1 | Yes |
| `cfo` | Arjun Shah | `CFO` | 1 | No |
| `ciso` | Ananya Rao | `CISO` | 1 | No |
| `cro` | Vikram Desai | `CRO` | 1 | No |
| `checker2` | Mumbai Checker | `CHECKER` | 2 | Yes |

These are fictional/local role fixtures. No registration emails, real staff credentials or identity-provider enrolment are needed to use the simulator.

### 17.2 Presentation fixtures

| LC | Exporter | Intended teaching case |
| --- | --- | --- |
| `LC-2026-8841` | Tiruppur Knitwear Exports | Clean constrained Top-5 example; Fast-Track Ready after diagnostic processing |
| `LC-2026-8842` | Pune Precision Auto | Goods-grade conflict (trusted 41Cr4 versus invoice 42CrMo4) and missing B/L endorsement |
| `LC-2026-8845` | OceanStar Marine | Synthetic vessel-watch-list hit; sanctions locked |
| `LC-2026-8846` | Coromandel Textiles | Late shipment example |
| `LC-2026-8847` | Lotus Engineering | Additional clean presentation |
| `LC-2026-8848` | Southern Spices Ltd. | Additional clean presentation |
| `LC-2026-9901` | Mumbai Export House | Centre 2 scope-isolation fixture |

Each of seven seeded presentations has seven generated PDFs with two pages, giving 98 pages in the base seed. Later uploads add more files/pages. Fixtures use a fixed November/December 2026 date scenario, USD 125,000 terms and explicit labeled fields to make source inspection and deterministic tests repeatable. Repeated seed runs preserve existing presentation state; they are not a reset button for findings or attestations.

### 17.3 Suggested first-run walkthrough

1. On `/login`, switch themes and observe the distinct sun/moon colors. Enter Trade Operations; confirm the theme remains selected.
2. Open the queue and inspect clean, cited, manual/pending (if present) and sanctions lanes. Search for Pune or `8842` and try expiry/newest ordering.
3. Open Pune's workbench. Select the goods finding and follow its quote to the rendered PDF/page/line. Compare the trusted goods clause with the invoice. Inspect the separate missing endorsement evidence.
4. Try workbench copilot with a source-specific question and inspect its citation/lens. With the approved current scope, this workbench path remains diagnostic even while portal help is live.
5. Do not confirm/dismiss seeded findings just for exploration unless a review mutation is intended. For a complete reversible demonstration, create a separate uploaded presentation using a known seven-PDF fixture bundle and review that new case. Intake creates persistent records and uses today's India date.
6. Open AI Portal Assistant. Toggle Suggestions, change topic, and return to Recommended. Select a question and confirm the welcome controls disappear during chat.
7. Select an LC context, ask what to do next, and inspect the source/action/model footer. A sanctions case should lead to Financial Crime/manual guidance rather than clearance instructions. Ask an unrelated question and confirm knowledge-gap behavior.
8. Select Read aloud on a completed answer, then Stop. Start the mic only if browser-vendor speech processing is acceptable, grant browser permission, stop, edit the draft and send manually. If unsupported, type normally.
9. Return Home using the composer icon. Confirm the saved Suggestions preference returns and the prior thread is cleared.
10. Switch to Finance for base/half-right economics and ledger provenance; to Security for the local adversarial-PDF exercise and live-scope distinction; and to Risk & Assurance for prompt activation controls and signed case reconstruction.

Review mutations, uploads, prompt proposals, red-team exercises and live questions can create persistent database/audit/cost evidence. Use synthetic data, choose actions deliberately and avoid trying to erase audit history after a demo.

### 17.4 Documentation completion note

This handoff was assembled and saved in multiple sections directly in the repository. It is based on inspection of the current settings, routes, schema/migrations, orchestration, critics, gateway, retrieval service, frontend voice/theme controls, test fixtures and CI scripts. It incorporates the completed work through commit `45bb22e`; the documentation milestone itself will follow that code snapshot in Git history. It intentionally contains no private environment values or provider credentials.


### Checker AI feedback placement (30 November 2026)

CHECKER navigation now contains Triage Queue, Case Workbench and Portal Assistant. Direct prompt-studio routes and APIs are blocked for CHECKER. Each workbench finding offers Report AI Issue with its title, exact citation, LC clause and a required explanation. Submission appends a signed AI_ISSUE_REPORTED audit event without changing findings or prompts. CRO sees centre-scoped reports inside Prompt Governance and alone proposes, compares, activates and restores prompt versions; CISO retains read-only Security Envelope inspection. Both assistant knowledge files and role-aware navigation reflect this workflow.


### Executive metric coverage interface (30 November 2026)

The CFO, CISO and CRO dashboards include expandable metric coverage panels in ExecutiveMetrics.tsx. These compare the requested capstone metrics with current data and explicitly distinguish Measured (recorded local snapshots or labeled derivations), Control (implemented policy), Scenario (brief arithmetic) and Not measured (interface placeholder). No new production integrations or telemetry collectors were introduced.

CFO: 22 entries, six awaiting telemetry. Existing ROI, proxies and ledger remain intact; new summaries expose token and INR components by action family, cached-input savings estimates, primary/fallback recorded spend and unknown-usage counts. Remaining gaps: fee-margin denominator, request-linked retry burn, matched fallback delta, timeout classification, measured checker time and turnaround percentiles. INR splits use configured model rates and scenario FX 92.99; cached input is not double counted. Assistant includes its query and grounding-critic calls, separately from the document semantic critic.

CISO: 19 entries, 12 awaiting telemetry. Flags, text-PDF and payload policies, scoped intake events and ABAC controls are surfaced; residency/egress, encryption, vendor retention, combined-bundle distribution, aggregate hash verification, attack-vector counters, manifest sync and NHI posture remain explicitly unmeasured. The existing size chart counts individual PDFs, not combined bundles. Exercise events are not labeled as live attacks.

CRO: 18 entries, nine awaiting telemetry. Dismissal SLO thresholds, credited-time bins, selected QA counts and archive-event totals use existing endpoints. Missing outcome truth, aggregate grounding, persisted latest golden evaluation, shadow agreement, critique-save summary, rapid-accept counters, QA completion/catch rates, global signature verification and decommissioned-model documentation retention have placeholders. Controls and eight-year policy are not represented as independently certified operational compliance. Formal risk tier / independent validator remain pending, while accountability is described by role. The current archive verifies individual HMAC signatures, not a linked hash chain.

Verification: npm run build, existing role browser checks and scripts/metrics-check.mjs. The latter inspects all 59 metric entries across three personas, both themes and a 390px viewport. New functionality is frontend-only; backend persistence and model calls are unchanged. Local-only delivery; no online deployment.


Dashboard presentation update: executive panels now use Performance & oversight headings. Implementation-status legends, pending counts and missing-functionality prose are omitted from the UI. Unavailable readings render as an em dash; targets remain separate from readings. Measured and scenario labels retain their meaning. Internal metric definitions retain the collection-gap notes for engineering handoff.


### Role metric RAG knowledge (30 November 2026)

Portal Assistant now retrieves from the two shared KB files plus exactly one role-owned metrics KB: cfo_metrics_kb.md (22 records), ciso_metrics_kb.md (19), cro_metrics_kb.md (18), or checker_metrics_kb.md (7). Each record contains a question, metric definition/formula, interpretation, thresholds, scope and an authorized next action. Answers distinguish scenario assumptions and targets from current readings; a dashboard dash is not zero. These static definitions do not supply live financial or compliance readings.

The existing mini-RAG pipeline is reused: authenticated-role filtering, lexical retrieval with metric aliases, optional LLM question interpretation, exact reviewed-question matches, grounded generation, exact source validation and independent grounding critique. One correction attempt is allowed; unavailable or rejected generation falls back to a cited reviewed excerpt. No embedding service or vector database is required for this small local corpus. Dashboard-screen briefing keywords no longer override a specific metric question.

Knowledge manifests hash the shared files plus the authenticated role's metrics file. The loader rejects a metric file that grants records to another role. Source metadata and citations identify file and record IDs. Assistant archive events record the files from the actual response manifest. Dashboard Copilot and full Portal Assistant share this backend; dashboard launchers now offer three metric questions appropriate to CFO, CISO or CRO.

Validation covers all role-record counts, role exclusion, paraphrased metric retrieval, cited HTTP responses and critic rejection/repair of an invented number. scripts/metric-rag-check.mjs checks live context discovery and deterministic citation rendering in the three dashboard chat panels without paid provider calls. Backend tests separately exercise the actual retrieval pipeline and mocked live generation/critique. No environment settings or online deployment were changed.



### Executive Case Pipeline (replaces embedded case replay)

CFO, CISO and CRO now have a dedicated /pipeline sidebar tab. Embedded dashboard replay panels were removed. The page contains a compact dropdown for all 25 server-owned synthetic bundles and a Run button. Run starts actual process_documents / OrchestratorSupervisor execution with ai_demo=True, including cited fields, exact rules and independent local sanctions, semantic comparison, independent semantic critique for eligible candidates, mandatory exact-source critique, routing and signed archive commit. RUNNING/DONE/BLOCKED/SKIPPED events drive the UI; animations do not manufacture completions. Gateway-disabled requests fail explicitly. Only server-owned synthetic bundles are accepted; executive roles receive no general upload or first-line review permission.

GET /api/v1/executive-pipeline/cases lists permitted bundles; POST /run starts an SSE execution; GET /runs/{id} returns only the authenticated persona's centre-scoped run. One active run per persona/process is allowed. A separate Presentation with channel EXECUTIVE_DEMO retains each execution's PDFs, trace, evidence and real model-cost records. Operational presentation queries and assistant case pickers omit these runs; seed refresh helpers skip them. Customer cases and signed review decisions stay unchanged. Mutating review/assignment/heartbeat operations reject executive executions. Actual provider costs remain in the financial ledger; they are not fabricated or silently discarded.

The frontend uses animated orchestrator rings, running-stage sweeps and status-driven agent cards, with inspection panels for cost/token usage (CFO) or controls (CISO/CRO). Only CRO receives finding quotes in results. Reopening the tab restores the persona's latest execution; polling recovers the final saved result if the streaming UI was left. No animation playback controls remain. Source cases are never automatically attested.

A real local Pune 04 execution was verified through Gemini: cited extraction, semantic comparison and independent semantic critic all returned SUCCESS, two findings were retained, and recorded AI cost was INR 1.133761. Source cases stayed unchanged and the run remained outside the operational queue. Backend tests mock providers while executing the actual pipeline for all three executive roles. No .env edits, commits, pushes or online deployment are part of this work.


### Pipeline visual redesign (1 December 2026)

CFO/CISO/CRO share a new connected PipelineDiagram component in Case Pipeline. The compact native dropdown replaces the 25 radio cards; the right inspector is 238px wide on desktop with a 420px height cap and internal overflow, and moves below the diagram on smaller screens. The SVG/HTML diagram renders actual fork/merge paths for rules and sanctions, independent semantic critique, mandatory exact-source critique, routing, archive and a separate human gate. Violet panels identify critique gates. Blue arrows mean processing, teal completed handoffs, amber retry, rose blocked and dashed waiting/skipped. Moving packets only appear for actively executing handoffs, never on blocked or skipped paths. Diagram nodes remain keyboard-selectable, and mobile users can pan the graph inside its own scroll area.

Pipeline stage chimes use the existing single Web Audio context and Interface sounds preference. Start, critic completion, retry/block and completion cues differ; stage bursts are throttled, saved-run restoration is silent, and hidden pages or unmounted pipeline screens do not emit stage cues. API completion events keep their refresh behavior while pipeline-specific completion audio replaces the generic chime. A reactive reduced-motion hook handles preference changes without a reload and disables packets, sweeps and motion transitions. No external audio assets or provider calls are introduced by presentation changes.

Verification: production build; pipeline-check.mjs for all three role lenses, the 25-case dropdown, connected status paths, compact inspectors and both themes/mobile; pipeline-motion-check.mjs with timed mock ReadableStreams to verify intermediate retry/critic colors, blocked/skipped paths, muted/enabled audio and live reduced-motion changes; the 19 existing role/navigation checks; and voice-check.mjs. Browser simulations do not incur model charges or mutate case data. All changes remain local and unstaged, without a commit, push or deployment.
