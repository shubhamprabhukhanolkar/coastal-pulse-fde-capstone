# Coastal Pulse — Technical Architecture & Engineering Report

**Coastal Commerce Bank · First-slice capstone prototype**  
**Architecture baseline:** 30 November 2026 · Asia/Calcutta  
**Audience:** engineering, FDE delivery, Trade Operations, Finance, Security, and Model Risk  
**Document version:** 1.0 · current local working-tree implementation

This report describes the implementation inspected in this repository, including uncommitted changes. It is an engineering explanation of a synthetic prototype, not a certification of regulatory compliance, production readiness, or measured business benefits. Repository code takes precedence over older handoff documents when they disagree. No deployment or application change is performed by producing this report.

## 01. Executive architecture summary

Coastal Pulse is a browser-based, assistive export letter-of-credit document pre-check and intraday triage sidecar. It combines source PDF inspection, deterministic date/amount rules, citation-linked text-model analysis, independent critique, a local sanctions simulator, qualified checker review, and reconstructable signed evidence.

The implementation is a **modular monolith**: one React frontend, one FastAPI application, PostgreSQL, and filesystem evidence storage. Agent classes are bounded Python modules coordinated by a deterministic supervisor. They are not independently deployed microservices, autonomous tool-using agents, or a general-purpose multi-agent framework.

Two processing paths share the same core orchestration:

- **Customer-case path:** CHECKER imports a synthetic bundle or uploads PDFs against trusted seeded LC terms. The resulting presentation enters the operational queue and requires human examination.
- **Executive execution path:** CFO, CISO, and CRO select a server-owned synthetic bundle in Case Pipeline and press Run. A separate `EXECUTIVE_DEMO` presentation records real model execution, costs, and audit evidence without changing the original case or entering the analyst queue.

A third, separate AI workflow is the **Portal Assistant mini-RAG**. It retrieves approved role-scoped Markdown knowledge, optionally generates a model answer, validates citations and permissions, and uses an independent grounding review. The document-grounded Evidence Copilot follows a different source-PDF chat path.

| Architecture property | Current implementation |
| --- | --- |
| Frontend | React 18 + TypeScript + Vite; React Router; Framer Motion; PDF.js; Recharts |
| Backend | Python 3.12, FastAPI, Pydantic schemas, SQLAlchemy async sessions |
| Persistence | PostgreSQL 16, JSONB snapshots/traces, filesystem PDFs and signed archive mirrors |
| Model gateway | Direct Gemini API primary; Groq fallback; feature flags, schema validation, token ledger, budget reservations |
| Knowledge retrieval | Small role-filtered lexical corpus; no vector database or embedding service |
| Authentication | Local persona simulator, eight-hour JWT, signed daily centre entitlements |
| Human authority | CHECKER-only finding review and attestation; CRO has second-line read-only case inspection |
| Production connectors | Trade Platform, enterprise SSO, Financial Crime API, private India gateway, and certified WORM are simulated or absent |

**Key interpretation:** a functional local workflow does not establish live banking integration, India-only inference, enterprise identity, independently validated model performance, or durable cloud records retention.

## 02. Business slice and requirements traceability

The project brief identifies a queue and allocation problem: four working days of turnaround despite roughly 55 minutes of hands-on checking, with around 70% of delay attributed to waiting. It selects the 38% digital portal channel rather than the 62% paper/TIFF channel. At 3,800 monthly presentations bank-wide, the planning volume is 1,444 digital presentations across three centres; the first pilot is Centre 1.

The first slice is **assistive Top-5 discrepancy pre-check and clean-presentation fast-track triage**. The scoped mechanisms are late shipment, presentation outside period/expiry, goods-description mismatch, missing endorsement, and cross-document inconsistency. The code taxonomy groups some mechanisms and adds exact amount/currency safety checks; the taxonomy is not a one-to-one list of every commercial discrepancy.

| Brief requirement | Repository realization | Boundary |
| --- | --- | --- |
| Trusted LC Read API | Seeded structured `Presentation.snapshot` | No live vendor connection |
| Digital intraday intake | PDF upload/import, queue lanes, waived-hold badge | Customer portal is a simulator |
| Exact dates and arithmetic | `DeterministicUCP600Engine` | Limited rules, not exhaustive UCP/ISBP coverage |
| Cited text-model assistance | Field extractor, semantic comparison, independent critic | Public-provider APIs; synthetic inputs |
| Financial Crime pre-screen | Local party/vessel/port extraction and synthetic watch list | Not a live sanctions feed or clearance service |
| Human legal authority | Source review, findings, 180-second gate, attestation | Official bank disposition remains outside the app |
| Audit reconstruction | HMAC-signed DB events, immutable triggers, JSON mirrors | Local WORM simulation, not certified WORM hardware |
| India processing boundary | Explicit simulation labeling and gateway flags | Provider region and egress are not attested |
| Executive oversight | Separate dashboards, metric panels, isolated Case Pipeline | Scenario economics and targets remain distinct from readings |

The brief's enterprise target architecture should not be confused with the prototype's actual container topology. The brief also contains monitoring-cost figures that differ from the later requested interface; the implementation's configurable cap is **INR 85/LC**, with **INR 12** side allocation.

Out of scope: autonomous legal verdicts, payment execution, SWIFT writes, vendor-UI automation, production customer onboarding, OCR/vision processing, automatic sanctions release, and unapproved expansion to live banking systems.

## 03. System context and trust boundaries

```mermaid
%% context
%% rows: U;B;A;P,F,G;M
flowchart TD
  U["Four authenticated demo personas"]
  B["React browser portal<br/>Role-separated workspaces"]
  A["FastAPI application<br/>Authorization and orchestration"]
  P["PostgreSQL 16<br/>Cases, findings, ledger, audit"]
  F["Filesystem evidence<br/>PDFs and signed JSON mirrors"]
  G["Application model gateway<br/>Schemas, budgets, fallback"]
  M["Gemini API / Groq<br/>External text-model providers"]
  U --> B
  B --> A
  A --> P
  A --> F
  A --> G
  G --> M
```

There are four important boundaries:

1. **Browser to application:** the browser holds the JWT and sends it in the Authorization header. Server-side role and centre checks remain authoritative even when frontend route guards hide links.
2. **External PDF to trusted execution:** document bytes are parsed and scanned, then represented as passive, indexed evidence. Exporter-authored text never becomes trusted system instructions or authorized LC terms.
3. **Application to model provider:** only configured gateway calls may reach the providers. Pydantic output schemas, budget checks, usage accounting, and post-generation criticism constrain the result. The gateway is an application abstraction, not the bank's private India AI Gateway.
4. **Mutable workflow to retained history:** current findings and snapshots can change during an unsealed review, while signed historical events retain previous observations and decisions. SQL immutability triggers protect audit rows against ordinary updates/deletes/truncation.

The system does not expose provider keys in frontend code. It also does not establish a browser-to-bank network trust boundary, independent PDF operating-system sandbox, tenant-level database row security, or cloud key-management inventory.

## 04. Technology stack and repository ownership

Declared dependency families are recorded in `frontend/package.json` and `backend/pyproject.toml`; lockfiles determine reproducible installations. The inspected backend environment includes FastAPI 0.165.0, SQLAlchemy 2.1.9, Pydantic 2.14.4, google-genai 1.75.0, Groq 0.37.1, ReportLab 4.5.1, pypdf 6.21.4, and pdfplumber 0.11.11. These are local environment observations, not compatibility guarantees for arbitrary newer releases.

| Component | Responsibility | Main source |
| --- | --- | --- |
| App shell | Login, persona switch, sidebar, theme, route guards | `frontend/src/App.tsx` |
| Trade workflow | Queue, pagination, intake simulator, workbench, review clock, RM draft | `frontend/src/trade.tsx` |
| Evidence UI | Extracted fields, comparisons, optional synthetic AI action | `frontend/src/EvidenceReview.tsx` |
| Shared assistant | Floating/embedded chat and citations | `frontend/src/components.tsx` |
| Full assistant | Role-aware topics, conversations, sources, voice controls | `frontend/src/PortalAssistant.tsx` |
| Executive interfaces | Finance/security/risk pages and agent topology | `frontend/src/pages.tsx` |
| Metric definitions | Current readings, controls, scenarios, targets | `frontend/src/ExecutiveMetrics.tsx` |
| Live pipeline UI | Radio selection, Run, real event animation, result restoration | `frontend/src/CasePipeline.tsx` |
| HTTP boundary | Endpoint schemas, roles, transactions, streaming tasks | `backend/app/main.py` |
| Business/AI modules | Intake, rules, extraction, semantic review, critique, sanctions | `backend/app/agents/` |
| Support services | Audit, pricing, RAG, prompt registry, synthetic refresh, evaluation | `backend/app/services/` |
| Persistence | ORM definitions, async sessions, schema upgrades | `models.py`, `db.py`, `backend/migrations/` |
| Synthetic authoring | Templates, corporate metadata, varied amounts/dates, manifests | `synthetic_lc_bundles/_generator/` |

Business ownership is separate from code ownership: Trade Operations owns the business pre-check process; qualified checkers own examination; CRO owns model/prompt governance; CISO owns security requirements; Financial Crime owns sanctions-hit disposition; CFO owns economic oversight. Engineering maintains implementation and provider configuration. There is no universal agent-owner account.

## 05. Frontend architecture and role workspaces

The frontend is a single-page application. Vite proxies `/api` to `127.0.0.1:8000` during development; the container serves built assets from FastAPI. Route navigation does not require a full page reload. The build separates React, charting, motion, and PDF viewer chunks, and PDF.js uses a separate worker bundle.

The UI primarily uses React component state and effects rather than a centralized data cache. `pages.tsx` defines a small `useData` fetch/refresh hook. `api.ts` handles bearer headers, JSON requests, downloads, and fetch-based SSE parsing. A completed stream dispatches a browser event, but this is not a persistent event bus or a universal subscription cache.

| Persona | Default | Sidebar routes | Operational authority |
| --- | --- | --- | --- |
| CHECKER | `/queue` | Queue, dynamic Workbench, Assistant | Customer intake, assignment, source review, feedback, qualified attestation |
| CFO | `/exec/cfo` | Finance, read-only Queue, Case Pipeline, Assistant | Economics/telemetry and own isolated synthetic execution |
| CISO | `/exec/ciso` | Security, Agents, read-only Prompts, Case Pipeline, Assistant | Security inspection, red-team exercise, own isolated execution |
| CRO | `/exec/cro` | Risk, Agents, Prompt Governance, QA Queue, Case Pipeline, Assistant | Second-line case inspection, prompt lifecycle, reconstruction, own isolated execution |

Unauthorized URLs redirect to the persona's default route with a non-blocking notice. `/help` redirects to `/assistant`. A profile dropdown calls the demo login endpoint, replaces `sessionStorage.coastal_token`, and navigates to the selected persona's landing page. Theme and interface-sound preferences are preserved.

Workbench navigation remembers `coastal_last_lc_<userId>` and uses the active/last-viewed LC instead of forcing a hardcoded case. A fresh session prefers the preloaded Pune example if present. The queue displays eight rows per page with previous/next navigation and an All bundles count based on operational centre-scoped presentations.

CSS variables support light and dark themes. Framer Motion provides transitions, while the live pipeline uses backend event states rather than time-based simulated success. Assistant movement/resizing and browser voice controls are client features; voice availability depends on browser capabilities and installed services.

## 06. Identity, authorization, and transaction boundaries

`POST /auth/login` accepts only the four demo personas. It does not verify a password or enterprise identity assertion. The server issues an HS256 JWT with subject, audience, issuer, and an eight-hour expiration. The same configured secret is also used to sign entitlement and audit evidence, so rotating it affects more than active login tokens.

For protected calls, `current_user` verifies the JWT, loads the database user, computes the current India-local date, and verifies a matching signed centre-entitlement manifest. `get_lc` scopes the presentation lookup by centre and can lock the row for mutation. Executive demo rows reject locked first-line mutations such as assignment, review, and heartbeat operations.

Role checks are explicit application checks, not PostgreSQL row-level security. The browser cannot grant itself a permission by sending a different role string. Daily manifests are refreshed by a background loop every 60 seconds, despite the helper's `nightly_manifests` name; missing/invalid current entitlements fail closed.

Important boundaries in shared screens:

- CFO's queue omits workbench links and editable assignment/intake controls.
- CRO's workbench suppresses heartbeats, finding review controls, AI-run triggers, and the attestation form; existing sealed notes can be inspected.
- CISO's Prompt screen is read-only. CRO alone proposes/activates/restores prompt versions.
- CHECKER reports AI issues beside findings; it no longer has Prompt Feedback or prompt-editing access.
- Executive pipeline results are limited to the authenticated actor and centre. CFO receives cost summaries; only CRO receives finding quotes in these result payloads.

Database row locks serialize sensitive per-case operations. Prompt changes also use a PostgreSQL advisory transaction lock. These are concurrency protections within the current design, not enterprise workflow approval or distributed-job durability guarantees.

## 07. Domain model and persistence

The ORM defines **12 tables**. Numeric accounting uses database decimals rather than floating-point storage. Structured runtime state and evidence are stored as JSONB, giving the prototype flexibility while placing schema-version discipline in application code.

```mermaid
%% data
%% rows: U;E,P;D,N,S;C,I,W;R,V,L
flowchart TD
  U["users<br/>Role, centre, CDCS flag"]
  E["centre_entitlements<br/>Daily signed mapping"]
  P["lc_presentations<br/>Terms, lane, trace, review"]
  D["lc_documents<br/>Path, pages, SHA-256"]
  N["discrepancy_findings<br/>Evidence and human status"]
  S["sanctions_screenings<br/>Reference and hit lock"]
  C["ai_cost_ledger<br/>Calls, tokens and costs"]
  I["critique_interceptions<br/>Withheld candidates"]
  W["worm_audit_records<br/>Signed retained events"]
  R["model_pricing_rates<br/>Application pricing lookup"]
  V["prompt_versions<br/>Active / parent / benchmark"]
  L["response_lenses<br/>Output-style instructions"]
  U --> E
  U --> P
  P --> D
  P --> N
  P --> S
  P --> C
  P --> I
  P --> W
  R -.-> C
```

Solid arrows summarize declared relationships; the pricing arrow is an application lookup, not a foreign key. Prompt versions and lenses are global tables referenced by application behavior or archived metadata rather than presentation foreign keys.

| Table | Key contents and relationship |
| --- | --- |
| `users` | Persona ID, name, role, centre, CDCS flag |
| `centre_entitlements` | FK user, centre, date, HMAC signature |
| `lc_presentations` | LC ID, exporter, channel, currency/amount, JSONB snapshot/trace, lane, review owner/time, attested/QA flags |
| `lc_documents` | FK LC, filename/type, storage path, SHA-256, indexed pages, byte size |
| `discrepancy_findings` | FK LC/reviewer, kind, title/article, source document/page/line/quote, LC clause, status/reason |
| `sanctions_screenings` | FK LC, reference, entities, potential hit, `auto_cleared = FALSE` CHECK constraint |
| `critique_interceptions` | Optional FK LC, rejection reason, raw candidate, timestamp |
| `ai_cost_ledger` | Optional FK LC, centre, action/provider/model, token categories, costs, latency, fallback/status |
| `model_pricing_rates` | Model ID and fixed input/output/cache prices |
| `prompt_versions` | Unique version, content, active flag, parent version, benchmark/generation JSON |
| `response_lenses` | Named output-style instructions |
| `worm_audit_records` | FK LC, centre, event, full JSONB payload, signature, retain-until and creation timestamps |

`DIGITAL_PORTAL` identifies operational presentations; `EXECUTIVE_DEMO` identifies isolated executions. Operational queue and selected dashboard queries exclude the latter. Actual executive model charges still appear in the financial ledger; hiding execution cases does not erase real spend.

Two Alembic revisions exist: initial schema/audit guards and additional Groq pricing. The initial revision creates current ORM metadata and installs audit mutation/truncation triggers. There is no general destructive downgrade path. Schema evolution beyond this prototype requires explicit migrations rather than relying on repeated `create_all` calls.

## 08. PDF intake and evidence normalization

The same `process_documents` service handles checker submissions and executive runs. Uploads are staged, linked to a trusted source snapshot, extracted, written under application storage, and passed to the supervisor. Catalogue imports load only server-owned bundle paths validated against the manifest/catalogue layout.

The intake gate enforces a 20 MB combined request ceiling at the submission boundary, PDF magic bytes, readable text layers, and a maximum of 100 pages per PDF. It rejects encrypted PDFs, malformed/empty/image-only pages, excessive page text, recognized injection strings, hidden white text, and active/open-action/JavaScript/embedded-file content. Documents outside the normal seven-type scope route to manual handling rather than being silently treated as standard.

`pypdf` inspects document structure; `pdfplumber` extracts text and character properties. Each page retains text, ordered lines, page number, and an escaped `UNTRUSTED_TRADE_DOC` wrapper. These scanners form a passive-document gate, not an independently isolated operating-system sandbox or a full malware scanner.

`evidence.py` maps label variants to canonical fields and normalizes dates, amounts, quantities, and currency. Model extraction supplies raw source values; the server validates their quoted location, allowed key, source value, and required-field coverage. Accepted fields carry document/page/line/quote and provenance. Local parsing supplements fields where appropriate.

**Display semantics:** `document_summary` reads the unique invoice and bill-of-lading evidence. Queue/workbench invoice amount and dates therefore reflect stored submitted PDFs, while the LC available amount remains a distinct trusted limit. Missing or ambiguous invoice data is not replaced with the LC limit. Review status does not turn an invoice reading into a credit limit.

`GET /documents/{id}/pdf` checks centre/role, restricts the path to configured storage, recomputes the file hash, and returns HTTP 409 on mismatch. The viewer renders the original stored bytes; presentation styling comes from the source PDF, not from an HTML reconstruction.

## 09. Supervised agent workflow

```mermaid
%% processing
%% rows: A;B;C,D;E;F;G;H;I
flowchart TD
  A["PDF safety gate<br/>Indexed passive evidence"]
  B["Cited field extraction<br/>Validate / one correction"]
  C["Exact UCP rules<br/>Dates, period, amounts"]
  D["Local sanctions screen<br/>Independent hit lock"]
  E["Semantic comparison<br/>Goods and cross-document cues"]
  F["Independent AI evidence critic<br/>Eligible candidates only"]
  G["Mandatory exact-source critic<br/>Scope, quotes, materiality"]
  H["Triage router<br/>Scope + gaps + sanctions"]
  I["Signed pre-check archive<br/>Human examination remains"]
  A --> B
  B --> C
  B --> D
  C --> E
  D --> E
  E --> F
  F --> G
  G --> H
  H --> I
```

`OrchestratorSupervisor.run` is the deterministic state controller. It selects an eligible path, invokes known functions, records events, and routes the result. Models do not choose arbitrary tools or mutate banking systems.

| Stage | Input, output, and control |
| --- | --- |
| Cited fields | PDF evidence to source-verified fields; local diagnostic mode or AI extraction with one correction |
| Exact rules | Trusted LC terms plus source fields to deterministic observations and evidence gaps |
| Sanctions | Locally extracted entities plus snapshot exporter to synthetic screening result; runs alongside exact rules using `asyncio.gather` |
| Semantic comparison | Verified fields and trusted clauses to goods/endorsement/cross-document candidates; checks expected mechanism coverage |
| Independent AI critic | Reviews eligible semantic candidates for entailment/materiality; missing/unsupported decisions withhold candidates |
| Mandatory critic | Resolves exact document/page/line, enforces category/document relevance, counterpart evidence, noise suppression, and verdict restrictions |
| Router | Selects a lane based on sanctions, complete scope, gaps, budget state, and accepted findings |
| Archive | Retains source hashes, snapshot, candidates, decisions, model usage, screening references, and trace metadata |

**Routing precedence:** a potential sanctions hit yields `SANCTIONS_LOCKED`; incomplete/out-of-scope/gapped/budget-held analysis yields `STANDARD_MANUAL_QUEUE`; supported findings yield `CITED_PRECHECK`; a complete standard bundle with no retained Top-5 findings yields `FAST_TRACK_READY`. Intake threats can yield `SECURITY_BLOCKED`, and new presentations begin `PRECHECK_PENDING`.

Fast-track is an eligibility label for human examination, not a legal conclusion. Independent semantic review can be skipped when no eligible AI candidate exists. A diagnostic path is not represented as a successful external model invocation. `RUNNING`, `DONE`, `BLOCKED`, `RETRY`, and `SKIPPED` events describe actual stages or attempts.

## 10. Customer processing and live executive execution

`start_intake` commits a new presentation, starts an in-process `asyncio` task, and returns a fetch-readable SSE stream. The worker uses its own async database session. Successful processing commits evidence, mirrors the signed archive, and emits a final result. Failure rolls back incomplete DB work, records a safe manual-queue failure, and emits an error. Filesystem and database writes are not one atomic transaction; retained/unreferenced files can require operational reconciliation after a failure.

```mermaid
%% executive
%% rows: A;B;C;D,E;F;G
flowchart TD
  A["Executive selects one of 25 bundles<br/>Radio button + Run"]
  B["Authorize role / centre / gateway<br/>One active run per persona-process"]
  C["Create EXECUTIVE_DEMO row<br/>Original customer case unchanged"]
  D["Real orchestration task<br/>PDFs, models, critics, audit"]
  E["SSE event stream<br/>Status-driven animation"]
  F["Commit execution and costs<br/>Actor-scoped saved result"]
  G["Resume latest run in Case Pipeline<br/>Polling fallback / role-specific view"]
  A --> B
  B --> C
  C --> D
  C --> E
  D --> F
  E --> G
  F --> G
```

The executive path accepts only server-owned synthetic bundles. It checks the synthetic-live flag and configured provider availability, verifies the source LC is in the user's centre, and reserves a process-local active-run slot. A background task persists the result while the original preloaded case remains untouched.

`CasePipeline.tsx` has a dedicated sidebar route for CFO/CISO/CRO. It loads 25 radio choices, sends Run as a POST, animates the supervisor and running nodes from received events, allows node inspection, and restores the actor's latest execution. It has no time-based replay controls. The old embedded single-case replay was removed.

| Lens | Data exposed |
| --- | --- |
| CFO | Agent participation, completed-stage observations, actual recorded model/token costs; no finding quotations |
| CISO | Security/control explanations, stage observations, gaps, lane and execution metadata; no raw finding quotations |
| CRO | Assurance explanations plus retained finding titles, clauses and source quotes |

Operational presentation queries and assistant case pickers omit executive rows. Refresh helpers skip them so a later seed does not rewrite paid execution evidence. Locked first-line mutation endpoints reject executive runs. Costs remain recorded even though the execution is not a customer queue item.

The process-local task set and active-run guard are not a durable queue or distributed lock. A restart can interrupt a task; saved status may need reconciliation. Polling can restore committed results but cannot resurrect a terminated model call. There is no automatic task retry with exactly-once semantics.

## 11. Model gateway, schemas, fallback, and FinOps

All provider calls use `LLMGatewayRouter`. The configured primary model is `gemini-3.5-flash-lite`; fallback is Groq-hosted `openai/gpt-oss-120b`. The code rejects Vertex usage in this prototype. SDK access is server-side only.

Live authorization is action-dependent: broad external AI, the narrower Portal Assistant flag, or server-owned synthetic-document analysis can permit specific calls. Enabled flags still require credentials and valid model pricing. The normal gateway can make up to two primary attempts followed by up to two fallback attempts, with 35-second provider timeouts. Permanent provider errors can skip further attempts on that provider. Pydantic schemas reject malformed output, and schema-rejected calls retain their usage.

The gateway caps source context length and output size, estimates a conservative token upper bound, locks the LC row, and compares reserved usage plus allocation against the per-LC cap. A timeout without usage retains an allowance against the case budget. A failed attempt is not treated as free merely because it returned no token numbers.

```text
USD = ((input - cached) * input_rate
       + cached * cache_rate
       + (visible_output + reasoning) * output_rate) / 1,000,000
INR = USD * configured_USD_to_INR
```

| Configured rate per million tokens | Input USD | Output USD | Cached USD |
| --- | --- | --- | --- |
| Gemini 3.5 Flash Lite | 0.30 | 2.50 | 0.03 |
| Groq openai/gpt-oss-120b | 0.15 | 0.60 | 0.075 |

These are fixed application scenario rates, not a claim that current vendor billing has been independently reconciled. FX defaults to 92.99. Gemini and Groq usage normalization differ; Groq reasoning is subtracted from completion totals before being recorded separately. Cached tokens remain a subset of input tokens.

Ledger statuses include `SUCCESS`, `SCHEMA_REJECTED`, and `FAILED_USAGE_UNKNOWN`. The ledger records action, provider/model, fallback, token categories, USD/INR, latency, and optional LC ID. Assistant calls without an LC remain centre-scoped costs but do not receive the same per-presentation row-lock cap as LC-bound calls. There is no centre-wide daily spend ceiling.

## 12. Portal Assistant mini-RAG and Evidence Copilot

```mermaid
%% rag
%% rows: A;B;C;D;E;F;G,H
flowchart TD
  A["Authenticated question + bounded history"]
  B["Role and permitted workspace<br/>Verified case state when selected"]
  C["Role-filtered reviewed knowledge<br/>Lexical retrieval / optional query plan"]
  D["Model answer with cited claims<br/>Retrieved sources only"]
  E["Exact quote + allowed-route checks"]
  F["Independent semantic grounding critic<br/>One repair attempt"]
  G["Verified answer<br/>Source records and permitted actions"]
  H["Cited knowledge fallback / gap<br/>No invented result"]
  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  F --> G
  F -.-> H
```

Portal Assistant uses two shared KB files plus exactly one role-owned metric file per authenticated user. The loader validates required record fields, unique IDs, role ownership, and next-action routes. A content hash and per-file versions identify the knowledge used in a response.

| Knowledge file | Contents / count |
| --- | --- |
| `portal_guide_kb.md` | Navigation, permissions, screen workflows, Case Pipeline instructions |
| `business_process_kb.md` | First-slice process, rules, human ownership, controls and system logic |
| `cfo_metrics_kb.md` | 22 finance metric records: formulas, tokens, cost, payback and proxies |
| `ciso_metrics_kb.md` | 19 security metric records: residency, integrity, threats, identity controls |
| `cro_metrics_kb.md` | 18 assurance metric records: quality, review, QA and archive governance |
| `checker_metrics_kb.md` | 7 operational records: queue counts, invoice/limit, findings, timer, SLA, reporting, ownership |

The current corpus contains 127 reviewed records. Retrieval tokenizes the question and compares terms against role-eligible titles, keywords, questions, and answers. Numeric/metric aliases improve matching. No embedding API, vector database, semantic index, or external document crawl is involved. This is an intentionally small, inspectable mini-RAG.

An exact reviewed question can bypass query planning. Other live requests may use a model to select permitted source IDs and rewrite a search query. At most four recent conversation entries are passed, each bounded to 1,500 characters. Generation returns one to four claims, each naming a retrieved source ID and exact supporting quotation.

Assembly validates quote membership, cited source, forbidden URLs, and allowed route references. An independent `portal_critic` call checks entailment and consistency with role/state; one correction is allowed. Unsupported or unavailable generation falls back to a cited reviewed excerpt, or a knowledge-gap response. Source existence is not semantic proof by itself, and neither this workflow nor a critic model guarantees the absence of hallucination.

Static metric definitions must not be turned into live readings. A dash is not zero, a target is not achieved performance, and the 3-centre ROI scenario is not Centre 1 telemetry. The mini-RAG currently explains these definitions and verified case state; it does not automatically execute arbitrary analytics over every dashboard metric.

**Evidence Copilot is separate:** workbench questions use indexed case PDFs and the selected response lens, then exact citation critique. They do not use the same full claim-planning/independent-RAG-review path. Both paths share the provider gateway, role enforcement, and accounting. For Portal Assistant, answer text is chunked into SSE after grounding completes; this is not raw provider-token streaming.

## 13. Human review, feedback, prompt governance, and audit

CHECKER reviews exact source evidence, confirms an observation or dismisses it with a substantive reason, and accrues bounded server-confirmed active-review time. The browser displays second-by-second increments, while the backend credits heartbeat deltas up to five seconds and only within an eight-second window. The browser clock alone cannot satisfy the gate.

Attestation requires the same review owner, CDCS qualification, explicit acceptance, at least 180 credited seconds, no pending findings, and an eligible lane. Sanctions/security/manual/pending lanes remain blocked. Attestation seals the review and appends copied notes to an audit event. The prototype does not write the bank's official legal disposition to a Trade Platform.

Blind QA uses a stable centre-plus-LC hash modulo 20 for approximately 5% selection. Four prior near-minimum attested reviews plus the current near-minimum review trigger escalation. This implementation checks review timing; it does not prove the complete business signal of a 100%-accept month-end streak. Selection is not completed QA or an independently measured catch rate.

**AI issue reporting:** Report AI Issue beside a finding captures the title, exact source quote, LC clause, reporter, and explanation in an `AI_ISSUE_REPORTED` event. CRO sees centre-scoped reports in Prompt Governance. Submission does not change a finding decision or activate a prompt; no email, notification badge, or external incident-management integration is implied.

**Prompt governance:** Tier 1 is code-locked. Tier 2 revisions are versioned with parent, diff, benchmark and generation provenance. CRO alone proposes, activates or restores. CISO inspects read-only. The tuner uses centre-scoped dismissed findings and the CRO's instruction; AI issue reports are available for human review, not an automatic prompt-promotion mechanism. Diagnostic benchmark success does not establish candidate live-model quality.

**Audit evidence:** `archive` canonicalizes payloads and signs them with HMAC-SHA256. It includes document hashes, trusted LC snapshot, rule/prompt versions, findings, critique interceptions, model costs, sanctions references, review duration, attestation, QA flag and timestamp. Mirrors are written after DB commit and reconciled by the background loop.

The migration rejects UPDATE, DELETE and TRUNCATE on audit records. Case reconstruction verifies individual signatures and exports signed JSON/PDF. This is not a linked hash chain; a database owner can alter schema; changing the signing secret affects verification. Eight-year policy dates do not establish immutable cloud retention, legal holds or ten-year decommissioned-model documentation retention.

## 14. Synthetic corpora, refresh, and reproducibility

There are two distinct synthetic assets: **25 realistic demonstration bundles** for case walkthroughs and **50 golden evaluation cases** for offline regression. Neither number is the expected total of a running queue. Primary fixtures, historical reviews and earlier checker imports can create additional operational rows. Executive demo rows are deliberately excluded from that queue.

The 25-bundle generator varies invoice totals, quantities/rates, dates, weights, logistics, parties, signatories and state-appropriate corporate metadata. The trusted LC limit commonly remains USD 125,000, while invoice totals vary; selected overdraw cases deliberately exceed it. Seven normal document types are invoice, B/L, packing list, COO, insurance, inspection and draft; exceptional cases can intentionally violate that scope.

Generation writes source files under the synthetic corpus. It does not itself update application storage or the database. Catalogue/manifest generation, parser verification, intake and seed refresh are separate steps. Golden evaluation verifies manifest hashes before scoring; expected labels drive scoring rather than intake decisions.

For changed server-owned PDFs, the refresh service compares hashes and retained bytes, scans new evidence, archives the previous state, writes content-addressed source-revision paths, re-extracts fields, and reruns diagnostic checks. For unsealed changed evidence, old review decisions remain in signed history and the new revision requires fresh examination; review credit is reset. Sealed attestations are not rewritten. Executive executions are skipped to preserve their original run evidence.

Reproducibility therefore depends on matching source bytes, manifest, trusted snapshot, parser/rule versions, prompt/model settings, and stored evidence revision. Replacing a PDF file without updating its corresponding stored hash/pages is an integrity conflict, not a viewer-style defect.

## 15. Executive dashboards and metric semantics

The CFO view separates current provider-spend ledger summaries from a three-centre capacity scenario. Base assumes 18 minutes saved, Half-Right nine; the baseline is 55 minutes, so resulting hands-on assumptions are 37 and 46 minutes. At 1,444 LCs/month and INR 1,200/hour, annual redirected capacity is 5,198.4 or 2,599.2 hours.

| Scenario result | Base | Half-Right |
| --- | --- | --- |
| Monthly gross capacity value | INR 519,840 | INR 259,920 |
| Monthly run cost | INR 120,000 | INR 120,000 |
| Monthly net value | INR 399,840 | INR 139,920 |
| Build investment | INR 2,400,000 | INR 2,400,000 |
| Exact payback | 6.0024 months | 17.1527 months |
| Brief headline | 6.0 months | 17.1 months; exact rounds to 17.2 |
| Year-1 net ROI | Approximately +100% | Approximately -30% |

The code's FTE proxy divides redirected annual hours by 1,800 hours/year. It is a planning conversion, not proof of replacing nine retirees. Exporter-days and INR 6.4 crore refusal exposure are explicitly ring-fenced proxies excluded from net ROI. The scenario toggle changes the exporter-days proxy as implemented; do not represent every scenario as the same annual days value.

CISO shows local residency simulation, payload/modality controls, individual-PDF size distribution, runtime flags, intake/red-team records, ABAC, and zero operational write paths. These do not prove production encryption, NHI key health, region-pinned inference, or a measured zero-egress claim.

CRO shows reviewed-finding dismissal rate, review controls, attestation/QA counts and archive events, plus on-demand reconstruction. The false-positive denominator is reviewed findings, not all cases. Historical seeded reviews contribute to the demonstration value. Diagnostic golden scores and stored critique saves remain distinct from live-model recall, independent shadow agreement and completed QA outcomes.

Metric panels contain 22 CFO, 19 CISO and 18 CRO entries. Their presentation omits implementation-gap messaging and uses a neutral dash for unavailable readings. Engineering definitions retain collection gaps. A reader must not infer zero incidents, zero missed discrepancies, 100% grounding, or certified compliance from an empty reading.

## 16. HTTP contracts and event protocol

All application endpoints are under `/api/v1`. API roles below describe the normal handler path; selected case reads additionally require centre access. Uploads use multipart form data; most other mutations use JSON. `/health` and demo login are unauthenticated. Documentation/OpenAPI is generated by FastAPI.

| Method and route | Access / purpose |
| --- | --- |
| `GET /health` | Public readiness and selected runtime flags; includes DB version check |
| `POST /auth/login`; `GET /auth/me` | Public persona selection; authenticated user identity |
| `GET /presentations` | CHECKER/CFO/CRO operational centre queue with document summary |
| `GET /presentations/{id}` | CHECKER/CRO source/evidence detail |
| `GET /documents/{id}/pdf` | CHECKER/CRO authenticated bytes with SHA-256 verification |
| `POST /presentations/upload` | CHECKER multipart intake linked to trusted source LC |
| `GET /demo-bundles`; `POST /demo-bundles/import` | CHECKER catalogue and diagnostic import |
| `POST /demo-bundles/analyze` | CHECKER real synthetic AI analysis when enabled |
| `GET /prototype-checkers`; `POST /presentations/{id}/assign` | CHECKER simulated operational roster/allocation |
| `POST /findings/{id}/review` | CHECKER confirmation/dismissal with audit event |
| `POST /findings/{id}/feedback` | CHECKER source-linked AI issue report |
| `POST /presentations/{id}/heartbeat`; `/attest` | CHECKER bounded active credit and qualified sealing |
| `GET /agents` | CISO/CRO topology, saved traces, critique interceptions |
| `GET /assistant/context` | Authenticated role-filtered knowledge/workflow context |
| `POST /chat` | All roles for permitted Portal Assistant; case-specific Evidence Copilot restricted to CHECKER/CRO |
| `GET /prompts` | CISO/CRO prompt/lens inspection; reports returned for CRO |
| `POST /prompts/tune`; `/prompts/{version}/activate` | CRO candidate creation and activation/restore |
| `GET /benchmark`; `POST /benchmark/pdfs` | CHECKER/CISO/CRO structured regression; CISO/CRO PDF evaluation |
| `GET /exec/cfo`; `/exec/ciso`; `/exec/cro` | Respective executive dashboard only |
| `GET /executive-pipeline/cases` | CFO/CISO/CRO permitted radio choices and own latest run |
| `POST /executive-pipeline/run` | CFO/CISO/CRO real isolated synthetic execution |
| `GET /executive-pipeline/runs/{id}` | Same actor and centre as stored execution |
| `POST /security/red-team` | CISO local adversarial PDF exercise, not a provider call |
| `GET /audit/{id}?format=json` or `format=pdf` | CRO case reconstruction and signature verification |

Representative execution events:

```json
{"agent":"CitedFieldExtractionAgent","status":"RUNNING","message":"Extracting and validating cited source fields"}
{"agent":"SemanticEvidenceCritic","status":"DONE","message":"LIVE - supported candidates"}
{"event":"complete","lc_id":"<execution-id>","lane":"CITED_PRECHECK","result":{"status":"COMPLETE","mode":"LIVE"}}
```

The examples are abbreviated schemas, not stored evidence. Streams use `data: <JSON>` records separated by blank lines and a ten-second keepalive comment during execution inactivity. There are no resumable SSE event IDs. `api.ts` uses `fetch` because POST bodies and bearer headers are needed. Final saved-result polling is a separate HTTP recovery path, not SSE replay.

Typical failure semantics: 401 missing/expired identity; 403 role/entitlement denial; 404 scoped case/run not found; 409 review conflict or file-hash conflict; 413 oversized payload; 422 schema validation; 503 disabled/unavailable live-execution configuration. Background failures can emit a stream error after the initial HTTP response has already begun.

## 17. Local and container deployment architecture

```mermaid
%% deployment
%% rows: A;B,C;D;E,F;G
flowchart TD
  A["Local browser<br/>localhost:5173"]
  B["Vite dev server<br/>API proxy on /api"]
  C["Container browser entry<br/>Cloud Run configured on 8080"]
  D["FastAPI / Uvicorn<br/>API + optional built SPA"]
  E["PostgreSQL 16<br/>Local process or embedded container"]
  F["Local evidence paths<br/>PDFs + JSON archive mirrors"]
  G["External Gemini / Groq<br/>Configured model gateway"]
  A --> B
  B --> D
  C --> D
  D --> E
  D --> F
  D --> G
```

Windows startup preserves an existing private environment file, starts/reuses PostgreSQL, upgrades schema, seeds fixtures, launches hidden Uvicorn/Vite processes and probes readiness. API/frontend ownership is tracked in `.runtime/server-pids.json`; stop-local normally leaves PostgreSQL running. The repository also includes a Linux launcher and an optional PostgreSQL Docker Compose service.

The Dockerfile has a Node 22 frontend-build stage and a Python 3.12 runtime stage. The latter installs PostgreSQL 16, copies the synthetic corpus and built SPA, and synchronizes frozen backend dependencies. The entrypoint starts embedded PostgreSQL when a database URL is absent or local, runs migrations and seed, and starts Uvicorn. An external URL can bypass embedded DB startup, but this is not a fully demonstrated managed-database architecture.

`cloudbuild.yaml` and the GitHub workflow configure Artifact Registry build/push and Cloud Run deployment in `asia-south1`. The workflow verifies backend tests/frontend build before non-PR deployment. The configured service uses one minimum/maximum instance, concurrency 8, 2 GiB memory, 2 CPU, no CPU throttling, and a 600-second request timeout. Secrets are referenced by deployment configuration; private values must never appear in this report.

**Durability implication:** the inspected container configuration does not mount durable PostgreSQL/evidence storage or configure Cloud SQL/object-store persistence. An instance replacement can recreate seeded state rather than retain interactive changes. Single-instance settings reduce concurrency complexity but do not make an instance filesystem durable. The automatic deployment workflow is described here and has not been changed or triggered.

The report documents local working-tree behavior, not the revision currently running at any hosted URL. No cloud connection, live hosted revision or external account configuration was independently audited for this document.

## 18. Security posture, failure modes, and operational limits

| Failure or threat | Existing response | Remaining engineering boundary |
| --- | --- | --- |
| Browser route manipulation | Server role/centre checks | Persona login is intentionally not production identity |
| Stale/invalid entitlement | Fail closed | No enterprise directory synchronization |
| PDF injection/active content | Intake rejection and retained event | Pattern scanning is not complete malware or jailbreak protection |
| Missing/ambiguous source field | Evidence gap/manual routing | Label coverage and document variability need independent evaluation |
| Model outage/schema failure | Retry, fallback, usage ledger, safe gaps | Several serial calls can produce high latency |
| Unsupported generated claim | Exact checks, independent review, one repair, fallback | Critic models can also make mistakes |
| Concurrent review/budget updates | Row locks and review owner | Not a distributed workflow/worker system |
| Streaming disconnect | Worker can finish; executive result can be polled | No resumable event history or exactly-once request key |
| Process restart during a run | Committed data survives locally | In-memory task/guard is lost; a RUNNING record can require reconciliation |
| PDF bytes changed on disk | Download hash conflict | No immutable object-store version lock |
| Audit-row mutation | SQL triggers and HMAC evidence | DB owner/signing-secret holder is a privileged trust boundary |
| Cloud container replacement | Startup migration/seed | No demonstrated durable production DB/evidence persistence |

Other limitations worth preserving in an engineering handoff: broad JSONB snapshots have no comprehensive migration framework; shared services are in one process; no global rate-limit or per-day token quota is present; login tokens have no central revocation list; archive, auth and entitlement signing share one secret; health is a readiness probe rather than full telemetry; model inventory, NHI posture, QA completion, output drift, and retention compliance need additional records/instrumentation.

## 19. Verification evidence and quality strategy

Verification is layered so model availability is not confused with deterministic correctness:

1. **Pure logic/schema tests:** normalization, arithmetic, dates, quote/category validation, prompt safety and knowledge loading.
2. **Database/API integration:** role and centre isolation, review gates, append-only triggers, source refresh, report persistence, costs, queue counts and executive run isolation.
3. **Mocked-provider orchestration:** actual intake/supervisor path with deterministic model responses; confirms field extraction, semantic comparison and independent critic participation without paid calls.
4. **Rendered-PDF golden evaluation:** 50 distinct bundles, manifest validation, exact parser/rule/critic behavior, 16 clean + 29 discrepant + 5 adversarial cases. Diagnostic scores are not live LLM accuracy.
5. **Browser checks:** role sidebars/redirects, queue pagination, metric interfaces, dashboard source citations, pipeline radio selection, Run POST and event-driven status, themes/mobile/reduced motion.
6. **Optional real-provider smoke:** confirms provider connectivity, schema compatibility, calls and spend for a particular run; it does not establish broad precision/recall or business ROI.

The test fixture uses a separate PostgreSQL database, separate test storage, disabled real provider flags/keys and fixed November 2026 dates. It avoids resetting the interactive pilot DB and preserves immutable test evidence across runs, so row counts can grow. Tests should compare the intended scoped population rather than assume a permanently empty database.

**Most recent observed session evidence:** 155 backend tests passed; production frontend build passed; the 19 existing role/navigation browser checks passed; the dedicated pipeline browser check passed for the three executive lenses. A real local Pune 04 Gemini run completed all three model stages, retained two findings, and recorded INR 1.133761 known AI cost. Its executive record remained outside the 39-item operational queue. These are bounded session observations, not independent performance certification or fresh measurements made by the PDF renderer.

## 20. Reproduction, handoff, and next work within the slice

Local entry points:

```text
Portal:       http://localhost:5173
API docs:     http://localhost:8000/docs
Health:       http://127.0.0.1:8000/api/v1/health
```

Normal startup and verification commands:

```powershell
./start-local.ps1
# From backend:
./.venv/Scripts/python.exe -m pytest -q
# From frontend:
npm run build
node scripts/browser-check.mjs
node scripts/pipeline-check.mjs
```

To inspect a customer case, choose Trade Operations and open Queue → Case Workbench. To run a new isolated model execution, choose CFO, CISO or CRO → Case Pipeline → radio-select a synthetic bundle → Run. Live executions require the existing synthetic gateway flag and valid credentials and may incur provider charges. They never substitute for checker attestation.

| Priority | Improvement within the existing slice | Reason |
| --- | --- | --- |
| 1 | Durable execution jobs, request idempotency, restart reconciliation | Prevent orphaned RUNNING states and duplicate paid work |
| 2 | Durable PostgreSQL and versioned evidence storage for hosted demos | Preserve interactive records across instance replacement |
| 3 | Explicit evaluation-run, QA-outcome and model-inventory records | Make missing dashboard evidence queryable and auditable |
| 4 | Request-linked attempts and billing reconciliation | Separate retries, corrections, unknown usage and matched fallback cost |
| 5 | One authorization/screen-policy source and API schema types | Reduce duplicated frontend/backend/KB permission definitions |
| 6 | Separate signing keys and improve identity/session management | Reduce the coupled impact of key rotation and strengthen account boundaries |
| 7 | Paired senior-checker labels and measured business timestamps | Establish shadow agreement and turnaround rather than infer them from demos |

These are engineering recommendations, not implemented features. The deliverable remains the same bounded assistive first slice.

## Appendix A. Source evidence map

| Topic | Primary repository evidence |
| --- | --- |
| Intent and first slice | `brief description.txt`; capstone PDF pp. 11–14, 17–18, 38 |
| Routes, roles and persona UI | `frontend/src/App.tsx`; `backend/app/auth.py`; `backend/app/main.py` |
| Queue/workbench/source PDF | `trade.tsx`; `EvidenceReview.tsx`; `prototype_workflow.py`; document endpoint |
| Runtime models and schemas | `models.py`; `db.py`; `migrations/versions/0001_initial.py`; `0002_groq_pricing.py` |
| Intake and indexed evidence | `agents/intake.py`; `agents/evidence.py`; `services/presentation_intake.py` |
| Supervision and critics | `orchestrator.py`; `rules.py`; `semantic_checker.py`; `field_extractor.py`; `critic.py`; `sanctions.py` |
| Live executive execution | `CasePipeline.tsx`; executive-pipeline handlers; `services/executive_pipeline.py` |
| Provider accounting | `services/llm_router.py`; `services/cost_ledger.py`; `config.py` |
| Mini-RAG and role knowledge | `services/portal_assistant.py`; six `knowledge/*.md` files |
| Human feedback/governance | Finding-feedback/review/heartbeat/attest handlers; `prompt_registry.py`; `agents/prompt_tuner.py` |
| Signed retention | `services/audit.py`; audit SQL triggers; reconstruction handler |
| Synthetic revisions | `seed.py`; `demo_bundles.py`; `demo_refresh.py`; `demo_history.py`; `_generator/` |
| Dashboard metric definitions | `ExecutiveMetrics.tsx`; executive handlers; role metric KB files |
| Packaging and CI | `Dockerfile`; `docker-entrypoint.sh`; `cloudbuild.yaml`; `.github/workflows/`; ignore files |
| Local operation and tests | `start-local.ps1`; `scripts/stop-local.ps1`; `backend/tests/`; `frontend/scripts/` |

## Appendix B. Glossary

| Term | Meaning in this repository |
| --- | --- |
| LC / presentation | Trusted credit terms versus a submitted document bundle linked to those terms |
| CDCS | Qualification flag required for checker attestation in the prototype |
| ABAC | Centre/role attributes enforced by the application and signed daily entitlements |
| Top-5 | Bounded discrepancy mechanisms; not every UCP/ISBP examination requirement |
| Diagnostic | Local parsing/rules behavior without a successful external AI analysis claim |
| Mini-RAG | Role-filtered retrieval of reviewed Markdown records plus grounded generation/critique |
| Evidence Copilot | Case-PDF-grounded chat, distinct from the Portal Assistant knowledge workflow |
| SSE | Server-sent event framing over a fetch response, including actual execution states |
| HMAC | Keyed signature over canonical evidence; not a linked hash chain |
| WORM simulation | DB mutation guards plus signed mirrors, not certified storage-level immutability |
| Known usage | Provider attempts with returned usage; excludes unknown billed usage |
| Scenario / target | Planning assumption or desired threshold, not automatically an observed result |
| Executive demo | Isolated synthetic execution stored outside the operational queue population |

---

Prepared from repository inspection for teammate explanation, architecture review, and engineering handoff. Private credentials and customer data are intentionally excluded. The companion PDF is generated from this Markdown and renders its diagrams as vector figures.
