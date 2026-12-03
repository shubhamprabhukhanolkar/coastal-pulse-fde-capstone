# Coastal Pulse

**Assistive LC pre-check and intraday triage for Coastal Commerce Bank.**

Coastal Pulse helps a qualified document checker spot potential discrepancies earlier, inspect the supporting evidence and prioritize incoming export Letter of Credit (LC) presentations. It is a capstone prototype built around synthetic documents. The checker retains the final legal decision; the application has no Trade Platform or SWIFT write integration.

| Local entry point | Address |
| --- | --- |
| Portal | [localhost:5173](http://localhost:5173) |
| Backend API | [localhost:8000/api/v1](http://localhost:8000/api/v1/health) |
| Interactive API documentation | [localhost:8000/docs](http://localhost:8000/docs) |

## Contents

- [Problem and first-slice scope](#problem-and-first-slice-scope)
- [Run locally](#run-locally)
- [Personas and screens](#personas-and-screens)
- [A five-minute walkthrough](#a-five-minute-walkthrough)
- [Processing architecture](#processing-architecture)
- [AI configuration and prompts](#ai-configuration-and-prompts)
- [Assistants and RAG](#assistants-and-rag)
- [Costs, security and audit](#costs-security-and-audit)
- [Verification](#verification)
- [Troubleshooting](#troubleshooting)
- [Repository and documentation](#repository-and-documentation)
- [Deployment configuration and limits](#deployment-configuration-and-limits)

**Diagram shortcuts:** [Role access](#role-access-flow) · [System architecture](#system-architecture) · [Case processing](#case-processing-workflow) · [Triage decisions](#triage-decision-workflow) · [Assistant grounding](#assistant-grounding-workflow) · [Human review](#human-review-and-attestation-workflow)

## Problem and first-slice scope

The capstone interviews identify a queue problem: roughly four working days of turnaround despite about 55 minutes of hands-on checking. Morning-only allocation, a carried-over 2 pm digital cut-off and repeated common discrepancies delay both clean cases and early correction notices.

The implemented slice is **Top-5 assistive pre-check plus clean-presentation fast-track triage**, scoped to Centre 1 and digital text-layer PDFs. It combines:

- Intraday queue visibility and separate review lanes.
- Exact date, amount and currency rules.
- AI-assisted extraction and comparison with source citations.
- Independent sanctions pre-screening through a local simulator.
- Human confirmation, dismissal and qualified attestation.
- Role-separated financial, security and risk oversight.

The supported discrepancy mechanisms cover late shipment, presentation outside period/expiry, goods-description mismatch, missing endorsements and cross-document inconsistency. Amount/currency checks provide additional exact safeguards. This is not exhaustive UCP/ISBP validation.

**Outside the slice:** autonomous Comply/Discrepant decisions, payment execution, automatic sanctions clearance, OCR/vision for the paper/TIFF channel and live banking-system integration.

## Run locally

### Requirements

- Python **3.12** and `uv` for backend dependencies.
- Node.js **20+** and npm for the frontend; container builds use Node 22.
- PostgreSQL **16**, through Docker Compose or a local installation.
- Internet access for initial dependency/tool downloads. Model credentials are optional for diagnostic operation.

### Windows / PowerShell

Run commands from the repository root.

For a fresh checkout:

```powershell
.\scripts\bootstrap.ps1
.\start-local.ps1
```

For a workstation that is already set up:

```powershell
.\start-local.ps1
```

The bootstrap installs missing local toolchains/dependencies. Startup starts or reuses PostgreSQL, applies Alembic migrations, seeds missing demo data, launches hidden backend/frontend processes and checks readiness. Existing private configuration is preserved.

Stop the owned application processes:

```powershell
.\scripts\stop-local.ps1
```

Stop the database too:

```powershell
.\scripts\stop-local.ps1 -StopDatabase
```

The stop script uses its recorded process IDs and checks process ownership. Existing unrelated services are not intended targets.

### Linux

With Docker available, or PostgreSQL 16 binaries installed, run:

```bash
bash ./start-local.sh
```

This launcher installs/synchronizes dependencies, starts PostgreSQL, migrates/seeds the database and runs the API/frontend. Keep the terminal open; Ctrl+C stops the application processes. The script includes a Linux x64 Node installer when Node is missing.

### Configuration and runtime files

`scripts/init_env.py` creates an ignored `.env` if one does not exist, including a random signing secret. It preserves an existing file. Use [.env.example](.env.example) as a configuration reference; its placeholder credentials are not working keys.

| Location | Purpose |
| --- | --- |
| `.runtime/` | Startup logs, process IDs, browser screenshots and local verification output |
| `.tools/` | Optional downloaded toolchains and caches |
| `backend/.venv/` | Python environment |
| `backend/local_storage/` | Runtime PDFs, extracted evidence and signed archive mirrors |
| `.runtime/pgdata/` | User-owned PostgreSQL cluster when using the local fallback |

Keep private configuration, credentials, databases and generated runtime storage out of Git. The synthetic corpus itself is demonstration input and belongs in the repository.

## Personas and screens

The entry screen is a **demo persona simulator**, not enterprise SSO. Select a persona directly, or use **Switch Demo Persona** in the top-right profile menu. Theme and sound preferences persist across switches. Backend role and centre checks enforce access independently of sidebar visibility.

| Persona | Landing page | Available workspace |
| --- | --- | --- |
| CHECKER / Trade Operations | `/queue` | Triage Queue, dynamic Case Workbench, Portal Assistant; intake, assignment, evidence review and attestation |
| CFO / Finance | `/exec/cfo` | Commercial & FinOps, read-only SLA & Volume Pulse, Case Pipeline, Portal Assistant |
| CISO / Security | `/exec/ciso` | Security & Residency, read-only Security Envelope, Case Pipeline, Portal Assistant |
| CRO / Risk & Assurance | `/exec/cro` | Model Risk & Audit, Prompt Governance, read-only QA Case Audit, Case Pipeline, Portal Assistant |

### Role access flow

```mermaid
flowchart LR
    Login["Demo persona login"] --> Checker["CHECKER / Trade Operations"]
    Login --> CFO["CFO / Finance"]
    Login --> CISO["CISO / Security"]
    Login --> CRO["CRO / Risk"]
    Checker --> Work["Queue and operational workbench"]
    CFO --> Finance["FinOps and read-only queue telemetry"]
    CISO --> Security["Security dashboard and read-only prompts"]
    CRO --> Risk["Risk dashboard and prompt governance"]
    CRO --> Audit["Read-only case audit"]
    CFO --> Pipeline["Isolated Case Pipeline"]
    CISO --> Pipeline
    CRO --> Pipeline
    Login -. "all four roles" .-> Assistant["Role-filtered Portal Assistant"]
    classDef role fill:#102a43,color:#ffffff,stroke:#102a43
    class Checker,CFO,CISO,CRO role
```

The checker’s workbench link remembers the active/last-viewed case. CRO workbenches are second-line read-only views: no assignment changes, finding decisions, active-review credits or attestation. CFO cannot open case workbenches; CISO cannot open the operational queue.

The former `/agents` screen is consolidated into **Case Pipeline**. Old CISO/CRO bookmarks redirect there. `/help` redirects to `/assistant`.

## A five-minute walkthrough

1. **Select Trade Operations.** Open a preloaded case from the queue and inspect its original PDFs, LC terms and cited findings.
2. **Compare scenarios.** `LC-2026-8841` is a clean walkthrough; `LC-2026-8842` demonstrates goods/endorsement observations; `LC-2026-8845` demonstrates a potential sanctions hold.
3. **Review evidence.** Confirm or dismiss observations. Dismissal requires a reason. Eligible operational attestation requires qualified review, resolved findings and at least 180 credited active-review seconds.
4. **Switch to CFO.** Inspect unit economics, Tokenomics and the cost ledger. Open Case Pipeline, select a synthetic bundle and Run when live synthetic analysis is configured.
5. **Switch to CRO or CISO.** Inspect the same processing controls from the appropriate role. In Case Pipeline, expand **Quality, security & saved evidence** for evaluation, critique saves, historical traces and fallback controls.
6. **Scan synthetic threats.** Use **Scan existing bundles** on either oversight dashboard. Inspect categories and download the JSON incident report.

The executive pipeline creates an isolated execution. It does not modify or attest the selected source customer case, and it stays out of the analyst’s operational queue.

### Synthetic data

[synthetic_lc_bundles/](synthetic_lc_bundles/) contains **25 demonstration bundles** and the generator source under `_generator/`. Startup preloads cases with IDs `LC-DEMO-20261128-01` through `LC-DEMO-20261128-25`, alongside baseline and historical fixtures. Consequently, the queue total can exceed 25. Executive executions are excluded from that queue total.

A separate `_golden/` corpus contains **50 rendered evaluation bundles**. Its expected outcomes score diagnostics; they do not choose the application’s processing result.

The checker-only **Demo Portal Intake Simulator** represents a customer submission. It supports library import or PDF upload against trusted LC terms. Observed invoice values are displayed separately from authorized LC limits; document text cannot redefine the LC snapshot.

Treat stored PDF bytes and hashes as a pair. Overwriting a PDF without updating the appropriate mutable metadata causes an integrity conflict. Never rewrite signed audit history to accommodate changed documents.

## Processing architecture

| Layer | Implementation |
| --- | --- |
| Frontend | React 18, TypeScript, Vite, React Router |
| Interface | Framer Motion, Lucide, Recharts, PDF.js |
| Backend | Python 3.12, FastAPI, Pydantic, Uvicorn |
| Persistence | PostgreSQL 16, SQLAlchemy, asyncpg/psycopg, Alembic |
| Document processing | pypdf, pdfplumber; ReportLab for generated PDFs |
| Model access | Google GenAI and Groq SDKs behind the application gateway |

This is a **modular monolith with a custom Python supervisor**. It does not use LangGraph, LangChain or CrewAI.

The diagrams below render on GitHub and in a Mermaid-enabled Markdown preview.

### System architecture

```mermaid
flowchart LR
    Browser["React / TypeScript portal"] --> API["FastAPI: identity, role and centre guards"]
    API --> Workflow["Python supervisor and domain services"]
    API <--> DB[("PostgreSQL: cases, findings, costs, prompts, audit")]
    Workflow <--> DB
    Workflow --> Files["Original PDFs and indexed source evidence"]
    Workflow --> Gateway["Model gateway: schemas, budget, retries, fallback"]
    Gateway --> Primary["Gemini primary"]
    Gateway --> Fallback["Groq fallback"]
    API --> Knowledge["Reviewed role-filtered Markdown knowledge"]
    Workflow --> Archive["Signed archive mirrors"]
    Workflow -. "progress and recorded costs via SSE" .-> Browser
    classDef ai fill:#eee8ff,color:#392867,stroke:#8b5cf6
    class Gateway,Primary,Fallback ai
```

### Case processing workflow

```mermaid
flowchart TD
    Input["Synthetic library or customer-intake simulator"] --> Gate{"PDF safety gate passes?"}
    Gate -- "No" --> Rejected["Security block or manual-intake reason"]
    Gate -- "Yes" --> Extract["Cited field extraction and validation"]
    Extract --> Rules["Exact date, amount and currency rules"]
    Extract --> Sanctions["Independent local sanctions screening"]
    Rules --> Compare["Semantic comparison, if extraction is complete"]
    Sanctions --> Compare
    Compare --> Candidates{"Eligible semantic candidates?"}
    Candidates -- "Yes" --> AICritic["Independent AI evidence critic"]
    Candidates -- "No / skipped" --> SourceCritic["Mandatory code-based source validation"]
    AICritic --> SourceCritic
    SourceCritic --> Route["Evidence-led triage"]
    Route --> Save["Commit results and signed archive"]
    Rejected --> Save
    Save --> Result["Saved result and final cost summary for CFO"]
    Result -. "operational cases only" .-> Human["Separate qualified human review"]
    classDef ai fill:#eee8ff,color:#392867,stroke:#8b5cf6
    classDef control fill:#e5f5f2,color:#075e58,stroke:#087f8c
    class Extract,Compare,AICritic ai
    class Rules,Sanctions,SourceCritic,Route,Save control
```

Purple nodes contain bounded model work; teal nodes are programmed checks and controls. The source validator also checks semantic candidates before the independent AI critic. Missing extraction does not bypass independent screening or exact rules; it withholds semantic comparison and creates evidence gaps.

AI-enabled responsibilities are extraction, semantic comparison and independent semantic critique. The supervisor, exact rules, screening simulator, source validator, routing and archive are programmed stages.

**DONE means a step finished, not that the case is approved.** A critic can complete by rejecting a finding. Missing/unsupported evidence can require manual review. The AI critic can be skipped when no eligible candidates reach it.

Routing prioritizes sanctions hits, then scope/evidence/budget gaps, then supported findings, then fast-track readiness. Unsafe intake can stop processing earlier with `SECURITY_BLOCKED`.

### Triage decision workflow

```mermaid
flowchart TD
    Start["Processing results and evidence gaps"] --> Hit{"Potential sanctions hit?"}
    Hit -- "Yes" --> Hold["SANCTIONS_LOCKED: Financial Crime review"]
    Hit -- "No" --> Gaps{"Scope, evidence or budget problem?"}
    Gaps -- "Yes" --> Manual["STANDARD_MANUAL_QUEUE"]
    Gaps -- "No" --> Flags{"Retained supported findings?"}
    Flags -- "Yes" --> Cited["CITED_PRECHECK"]
    Flags -- "No" --> Fast["FAST_TRACK_READY"]
    classDef hold fill:#fff0f2,color:#9f1239,stroke:#d63360
    classDef manual fill:#fff6df,color:#855600,stroke:#a96a06
    classDef ready fill:#e5f5f2,color:#075e58,stroke:#087f8c
    class Hold hold
    class Manual manual
    class Cited,Fast ready
```

These are queue outcomes. None constitutes an autonomous legal verdict. A PDF rejected at intake bypasses ordinary downstream triage and is archived with its rejection reason.

## AI configuration and prompts

The configured primary model is `gemini-3.5-flash-lite`; fallback uses Groq’s `openai/gpt-oss-120b`. These are application configuration defaults, not a claim of model superiority or current public pricing.

| Setting | Effect |
| --- | --- |
| `ALLOW_EXTERNAL_AI` | Broad model-call eligibility; default false |
| `PORTAL_ASSISTANT_LIVE` | Enables scoped assistant planning, generation and grounding review |
| `SYNTHETIC_PRECHECK_LIVE` | Enables supported analysis actions for server-owned synthetic cases |
| `GEMINI_API_KEY`, `GROQ_API_KEY` | Backend-only provider credentials |
| `GOOGLE_GENAI_USE_VERTEXAI` | Must remain false in this implementation |
| `CFO_TARGET_CAP_INR_PER_LC` | Configured per-case cap, normally INR 85 |
| `INFRA_SIDE_COST_INR` | Fixed gateway/archive allocation, normally INR 12 |
| `USD_TO_INR_RATE` | Configured conversion rate for usage accounting |

All live flags default to false in configuration. **A false global flag does not disable separately enabled scoped flags.** Actual calls also require credentials and priced model configuration. Restart the backend after configuration changes. Do not place keys in frontend source or browser storage.

Diagnostic pre-checks use local structured rules. Case Pipeline requires the live synthetic gateway and credentials; it does not substitute a fake successful AI run when disabled. Forced fallback applies to the next execution and requires a usable fallback credential.

**Prompt inspection:** CRO → Prompt Governance; CISO → Security Envelope. Tier 1 is code-locked, while active Tier-2 guidance is versioned in PostgreSQL. Only CRO can activate/restore versions. Task-specific extraction/critic/assistant instructions also live in backend code and are not all shown in the governance UI. Start with `services/prompt_registry.py`, `agents/field_extractor.py`, `agents/semantic_checker.py` and `services/portal_assistant.py`.

## Assistants and RAG

| Assistant | Grounding |
| --- | --- |
| Portal Assistant / floating role helper | Reviewed portal/process knowledge plus role-specific metric knowledge and permitted workflow context |
| Evidence Copilot / Case Workbench | Selected presentation’s indexed document text and LC terms |

Portal Assistant shares one role-filtered mini-RAG service. The Markdown corpus under `backend/app/knowledge/` includes two shared guides and separate CFO, CISO, CRO and checker metric files. Retrieval is lexical; no vector database or embedding service is used.

Live answers use retrieved sources, exact supporting quotations, route validation and an independent grounding review. Unsupported generation is withheld or replaced with reviewed local guidance. These controls reduce risk but do not guarantee correctness. Metric definitions must not be presented as live readings unless verified.

The workbench’s evidence-grounding path is separate from the Portal Assistant’s full planning/generation/review flow. Both share model access and accounting. Optional browser voice features depend on browser support; speech recognition may use the browser vendor’s online service.

### Assistant grounding workflow

```mermaid
flowchart TD
    Question["Authenticated question"] --> Context{"Portal or selected-case question?"}
    Context -- "Portal Assistant" --> KB["Retrieve role-eligible Markdown records and verified context"]
    KB --> Access{"Live generation available?"}
    Access -- "No" --> Local["Cited reviewed guidance or knowledge gap"]
    Access -- "Yes" --> Generate["Generate claims using retrieved sources"]
    Generate -- "Response available" --> Validate{"Exact quotes and routes valid?"}
    Generate -- "Provider unavailable" --> Local
    Validate -- "Yes" --> Review["Independent AI grounding review"]
    Validate -- "No" --> Retry{"One repair attempt still available?"}
    Review -- "Unavailable" --> Local
    Review --> Supported{"Supported?"}
    Supported -- "Yes" --> Answer["Answer with sources and authorized next actions"]
    Supported -- "No" --> Retry
    Retry -- "Yes: use the single repair" --> Generate
    Retry -- "No" --> Local
    Local --> Answer
    Context -- "Evidence Copilot" --> PDFs["Use selected case PDFs and LC terms"]
    PDFs --> CaseAnswer["Case-grounded answer and exact-citation validation"]
    CaseAnswer --> Answer
```

This shows the two grounding paths, not a shared unrestricted document search. Role permissions apply before retrieval and answer navigation. Unavailable or unsupported generation follows the reviewed fallback/gap path; one repair is the maximum, not an open-ended agent loop.

## Costs, security and audit

### CFO Tokenomics

The dashboard shows input/cached/visible-output/reasoning tokens, averages per case/run, model-call averages, configured pricing and actual recorded processing spend. Cached input is already part of input totals and is not added twice.

Processing averages use the same cohort for tokens and costs: customer cases with processing usage plus completed executive runs, with repeats counted separately. General assistant chat and unmetered customer fixtures are excluded. Unknown-usage calls are explicit and excluded from known totals rather than treated as free.

During CFO pipeline runs, the right panel updates after each provider call returns usage. The final summary separates provider spend from the fixed INR 12 allocation. That allocation is an estimate, not a measured infrastructure bill. A conservative pre-call guard includes spend/reservations and retry allowance against the configured cap.

ROI is a separate **three-centre scenario** at 1,444 portal LCs/month. Base uses 18 minutes saved; Half-Right uses 9. Exact Half-Right payback is about 17.15 months, rounding to 17.2; the requested headline remains 17.1. Risk and retention proxies are excluded from operational net ROI.

### Synthetic threat reporting

CRO/CISO dashboards scan the existing centre-eligible synthetic corpus without model calls. Categories cover suspicious SWIFT/payment instructions in documents, prompt injection, client-document script payloads, delimiter escapes, hidden text and active PDF content.

Counts describe the latest scan, with multiple vectors in one PDF counted separately. They are suspected threats, not confirmed fraud or SWIFT-network monitoring. Reports include case/document references, dispositions and fingerprints, with JSON export. Checker-reported AI issues remain separate; detailed reports are available to CRO. Scans append evidence without changing customer review decisions.

### Human and audit boundaries

- Backend permissions and signed centre manifests protect case access and review actions.
- Qualified operational attestation requires at least 180 credited seconds, an eligible lane and resolved findings. A timer is a guardrail, not proof of careful review.
- Stable approximately 5% QA selection and rapid-review flags support oversight; selection is not completed QA.
- Potential screening hits cannot be automatically cleared. Screening is a local Financial Crime simulator.
- Signed records capture source hashes, LC snapshots, versions, findings, costs and human review state. Database triggers prevent ordinary audit UPDATE/DELETE/TRUNCATE operations; mirrors are reconciled after commit.

**PII and production limits:** only synthetic documents are intended here. There is no complete automated PII-redaction pipeline. Direct provider calls do not prove India-only processing or vendor retention guarantees. Signed local archives and eight-year retention dates do not establish certified cloud WORM retention or a linked hash chain. Demo persona sessions are not enterprise SSO.

### Human review and attestation workflow

```mermaid
flowchart TD
    Case["Operational case in the workbench"] --> Source["CHECKER inspects original PDFs, LC terms and citations"]
    Source --> Decision["Confirm findings or dismiss with a substantive reason"]
    Decision --> Time["Accrue server-credited active-review time"]
    Time --> Eligible{"Qualified owner, eligible lane, no pending findings, at least 180 seconds?"}
    Eligible -- "No" --> Continue["Continue review or follow the required specialist/manual path"]
    Eligible -- "Yes" --> Attest["Explicit CDCS attestation"]
    Attest --> Seal["Seal review and append signed audit evidence"]
    Seal --> QA["Apply QA selection and rapid-review flags"]
    QA --> Notes["Copy notes for the separate official bank workflow"]
```

The local attestation does not write a decision to the Trade Platform or SWIFT. Executive demo runs and CRO read-only audits cannot perform this operational sign-off.

## Verification

Backend tests use a separate `coastal_pulse_test` database and test storage. Provider calls are disabled/mocked; PostgreSQL credentials must allow creation/use of the test database. Tests retain append-only evidence across runs.

From PowerShell:

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -q
cd ..\frontend
npm run build
node scripts/browser-check.mjs
node scripts/pipeline-check.mjs
node scripts/pipeline-cost-check.mjs
node scripts/dashboard-metrics-check.mjs
node scripts/voice-check.mjs
```

Browser checks require the running local stack, frontend dependencies and locally installed Google Chrome. The main and pipeline/voice checks mock relevant model responses. `dashboard-metrics-check.mjs` runs the real synthetic scan and writes diagnostic/audit records. Screenshots and exported reports go under `.runtime/`. Review individual scripts before using additional live-provider smoke checks, which can incur costs.

For Linux backend tests, use `./.venv/bin/python -m pytest -q` from `backend/`. The 50-PDF evaluation is a local diagnostic test; it does not establish live-model accuracy, shadow agreement or production outcomes. Test results and counts should come from a fresh run, not historical README totals.

## Troubleshooting

| Symptom | Check / next step |
| --- | --- |
| Local page or API unreachable | Rerun the startup script. Inspect `.runtime/backend-error.log`, `backend.log`, `frontend-error.log` and `postgres.log`. |
| Port 5173 / 8000 / 5432 occupied | Identify the owning service before stopping it; the launchers use fixed local ports. |
| Case Pipeline returns 503 | Check `SYNTHETIC_PRECHECK_LIVE`, credentials and backend restart. A live synthetic run is intentionally not faked. |
| Assistant gives local guidance | Inspect model provenance, scoped flags and gateway availability. Local fallback is a valid diagnostic mode. |
| A stage says “No model call” | It is a programmed stage; inspect the running/final case-cost panel for aggregate spend. |
| Missing or invalid centre manifest | Check database seeding, India-date clock and background-job logs. Access fails closed. |
| PDF integrity conflict | Check original bytes against stored hashes. Use controlled demo refresh logic; do not overwrite signed history. |
| Queue total exceeds 25 | Baseline, historical and additional submissions coexist with the 25 library cases. Executive runs remain separate. |
| Windows test temporary-folder access denied | Use an accessible workspace temporary directory or run the test terminal with appropriate permissions. This can be an environment error rather than a failed application assertion. |

## Repository and documentation

```text
frontend/src/                 Role workspaces, review UI, assistants and diagrams
frontend/scripts/             Browser and interaction checks
backend/app/agents/           Extraction, comparison, rules, screening and critics
backend/app/services/         Workflow, gateway, RAG, pricing, threat scan and audit
backend/app/knowledge/        Reviewed shared and role-specific assistant knowledge
backend/app/models.py         SQLAlchemy models
backend/migrations/           Alembic schema changes and audit guards
backend/tests/                Domain, API, permissions and provider regression tests
synthetic_lc_bundles/          Demonstration corpus, generators and golden evaluation set
scripts/                      Local launch support and PDF report builders
docs/                         Architecture, presentation and teammate reports
```

- [Technical architecture report](docs/Coastal_Pulse_Technical_Architecture.pdf) and [Markdown source](docs/Coastal_Pulse_Technical_Architecture.md).
- [Technology stack explanation](docs/Coastal_Pulse_Technology_Stack.pdf).
- [Case Pipeline presentation and interview-to-feature mapping](docs/Coastal_Pulse_Case_Pipeline_Presentation.pdf).
- [Deterministic business rules](docs/Coastal_Pulse_Deterministic_Business_Rules.pdf).
- [Project interview Q&A](docs/Coastal_Pulse_Project_Interview_QA.pdf).
- [Teammate guide](docs/Coastal_Pulse_Portal_Teammate_Guide.pdf) and [screen access / ownership guide](docs/Coastal_Pulse_Screen_Access_and_Agent_Ownership.pdf).
- [Synthetic scenario playbook](synthetic_lc_bundles/README_TEST_PLAYBOOK.md).
- [Implementation history and engineering handoff](Project%20Implementation.md). Historical reports may describe an earlier UI; use current code and this role matrix for present behavior.

PDF builders live under `scripts/build_*`. They use the backend environment’s ReportLab dependencies and can regenerate documents from the repository root.

## Deployment configuration and limits

The repository includes a multi-stage Dockerfile, Docker Compose PostgreSQL service, `cloudbuild.yaml` and the [Verify and Deploy workflow](.github/workflows/ci-verify.yml). CI runs backend checks and the frontend build. The configured workflow includes a subsequent Cloud Run deployment job for eligible events when deployment credentials are configured. A GitHub push can therefore deploy the application; local startup and builds do not themselves push or deploy.

The container serves the built frontend and API together and can run embedded PostgreSQL. Instance-local database/evidence files are not a durable production storage design: instance replacement can recreate seeded state. An external durable database and evidence store would require additional configuration and verification.

The first slice remains a synthetic capstone demonstration. Live bank APIs, regulated residency/retention assurances, formal MRM approval and measured business outcomes are not established by a successful local demo.
