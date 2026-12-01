# Coastal Pulse — Technology Stack Explained

**A detailed companion to the Technical Architecture & Engineering Report**  
**Baseline:** 30 November 2026 · current local repository · version 1.0

This document explains the technologies used in Coastal Pulse: what each one does, where it appears in the project, how it connects to the other layers, and what it does not guarantee. It complements the architecture report rather than replacing it. Explanations of technical suitability are engineering assessments; they are not claims that every technology choice was documented in a formal historical decision record.

## 01. The stack as a whole

A technology stack is the set of languages, libraries, runtimes, databases, protocols and delivery tools that collectively make the application work. These are different categories: React is a UI library, TypeScript is a language and type-checking toolchain, PostgreSQL is a database, and HTTP is a communication protocol. Calling all of them frameworks hides useful distinctions.

Coastal Pulse has a React browser application and a Python FastAPI service. The browser presents cases, documents and dashboards. The service authorizes requests, processes PDFs, coordinates deterministic and AI checks, records costs, and stores evidence. PostgreSQL holds structured application state; the filesystem holds PDF bytes and signed JSON mirrors. External model providers are reached only through the Python gateway.

```mermaid
%% stack
%% rows: A;B;C;D,E;F
flowchart TD
  A["Browser experience<br/>React, TypeScript, CSS"]
  B["HTTP and event streams<br/>Fetch, JSON, multipart, SSE"]
  C["Python application<br/>FastAPI, Pydantic, asyncio"]
  D["Persistence and evidence<br/>SQLAlchemy, PostgreSQL, files"]
  E["AI and document services<br/>PDF parsers, rules, model SDKs"]
  F["Build and delivery<br/>Vite, uv, Docker, CI / Cloud Run"]
  A --> B
  B --> C
  C --> D
  C --> E
  D -.-> F
  E -.-> F
```

The bottom delivery layer packages the application; it is not a database request destination. The diagram shows responsibility layers, not a claim that Cloud Run is involved in local requests.

| Layer | Main technologies | Practical responsibility |
| --- | --- | --- |
| Interface | React 18, TypeScript, React Router | Screens, interaction, navigation, role-aware presentation |
| Presentation | CSS variables, Tailwind/PostCSS, Framer Motion, Lucide, Recharts | Themes, animation, icons, finance/security charts |
| Documents | PDF.js, pypdf, pdfplumber, ReportLab | View, inspect, extract and generate PDFs |
| API/runtime | Python 3.12, FastAPI, Uvicorn, Pydantic, asyncio | Request handling, validation, execution and streaming |
| Data | PostgreSQL 16, SQLAlchemy, asyncpg, psycopg, Alembic | Durable local state, relationships, transactions and schema changes |
| AI | google-genai, Groq SDK, application gateway | Governed text-model requests and normalized usage |
| Knowledge | Markdown, lexical retrieval, structured claims, grounding critic | Role-scoped explanations with supporting sources |
| Assurance/delivery | pytest, HTTPX, Playwright, npm, uv, Docker, GitHub Actions, Cloud Run configuration | Verification, reproducible packaging and deployment automation |

This is a modular monolith. The agents are cooperating Python classes, not independently hosted microservices. There is no LangChain, LangGraph, vector database, Redis, Celery, Kafka or Kubernetes dependency in the inspected runtime.

## 02. React 18 and browser component state

**React** expresses the interface as reusable components whose rendered output depends on state and props. A case row, evidence comparison, assistant message or execution node can update without the developer manually rewriting the entire page. ReactDOM mounts the component tree into the page's root element.

In Coastal Pulse, `App.tsx` provides the application shell, while `trade.tsx`, `pages.tsx`, `PortalAssistant.tsx`, `ExecutiveMetrics.tsx` and `CasePipeline.tsx` implement major screen experiences. Components receive values such as the authenticated user, selected case or execution events. A state update causes React to reconcile the affected UI; it does not automatically rerun the backend pipeline.

| React mechanism | Meaning | Project example |
| --- | --- | --- |
| Props | Inputs supplied by a parent | User role determines the pipeline inspection lens |
| `useState` | State retained across renders | Selected radio case, chat messages, loading/error state |
| `useEffect` | Synchronize with external systems | Fetch cases, subscribe to browser events, manage polling |
| `useRef` | Retain a mutable reference without forcing a render | DOM scroll target, audio/recognition handles |
| `useCallback` | Preserve a function identity when dependencies are unchanged | Reusable data refresh callbacks |
| Component cleanup | Release effects when a screen changes | Stop timers/listeners and disregard stale responses |

The project mainly uses component-level state. It does not have Redux or a server-state library such as React Query. The small `useData` helper performs fetch and refresh operations but does not provide universal caching, invalidation or background synchronization.

`React.StrictMode` is enabled in `main.tsx`. Development checks can exercise effect setup and cleanup more than once; this makes correct cleanup important. Running an expensive POST directly from an uncontrolled mounting effect would be risky. Case Pipeline starts paid work through an explicit Run action instead.

React manages presentation, not authorization. A hidden button is a usability boundary; the server must separately check whether the action is permitted.

## 03. TypeScript, JavaScript and React Router

**TypeScript** adds static type checking to JavaScript. The project uses strict checking, ES2022 language targeting, ES modules and the React JSX transform. It catches many problems before execution, such as a component receiving the wrong prop type or a function being called with incompatible arguments.

The browser ultimately executes JavaScript. Type annotations do not survive as runtime validators. A response asserted to have a TypeScript type can still contain unexpected JSON. This implementation also uses `any` in several API-facing components, reducing compile-time guarantees at those boundaries. Python/Pydantic validation remains essential, and generated/shared API types would strengthen the frontend further.

**TSX/JSX** is syntax for describing component output inside code. Vite transforms it into browser-compatible JavaScript; the browser does not understand a `.tsx` source file directly.

**React Router** maps URLs to components. This repository declares React Router 7.x with a React 18 application. It uses BrowserRouter, Routes, Route, Navigate, NavLink and location/navigation hooks. Choosing Case Pipeline changes the route to `/pipeline`; it does not call a separate frontend web server.

| Concern | Implementation | Important distinction |
| --- | --- | --- |
| Screen navigation | React Router | Route selection is different from an API operation |
| Default workspace | Persona-to-home map | CFO and checker have different landing routes |
| Unauthorized route | Navigate replacement and notice | API permission checks still apply |
| Session token | Browser `sessionStorage` | Per browser tab/session; not a production identity provider |
| Theme/sound preference | Browser preference storage | Preferences do not establish permissions |
| Dynamic case link | Last-viewed LC remembered per user | A sidebar label does not determine trusted LC terms |

Browser storage is accessible to application JavaScript. It should not contain provider credentials. The portal stores a bearer token there for the local persona simulator; this choice needs reconsideration with production identity and session requirements.

## 04. Vite, Node.js and the frontend build toolchain

**Node.js** runs the frontend development/build tools. It is not the application's banking API runtime. **npm** installs JavaScript dependencies and runs scripts. **Vite** supplies the development server, fast module updates and production asset build.

During development, the browser connects to `localhost:5173`. Vite serves the UI and proxies `/api` to FastAPI at `127.0.0.1:8000`. This lets frontend code use relative API paths. The proxy does not mean Vite owns the business logic or database connection.

```mermaid
%% frontend_build
%% rows: A;B,C;D,E;F
flowchart TD
  A["React / TypeScript / CSS sources"]
  B["Development: Vite + Node<br/>Fast module updates"]
  C["Production: tsc + Vite build<br/>Checked and bundled assets"]
  D["Browser at localhost:5173<br/>API proxy to FastAPI"]
  E["Built JS, CSS and PDF worker<br/>Served by FastAPI in container"]
  F["Python API handles business work<br/>Node is not the API runtime"]
  A --> B
  A --> C
  B --> D
  C --> E
  D --> F
  E --> F
```

`npm run build` executes `tsc -b && vite build`: type checking must succeed before Vite bundles the application. The output is `frontend/dist`. The Vite configuration separates React, motion, charts and PDF-viewer chunks; PDF.js also has its own worker asset. Separating heavy libraries avoids placing every dependency in one initial JavaScript file, though it does not eliminate download or runtime cost.

**Hot module replacement** updates modules while developing. It is a developer productivity mechanism, not deployment or a persistence layer. **Prettier** formats source; it does not prove correct behavior or replace tests. React's Vite plugin handles React-specific transformations. Type packages provide editor/compiler information and are not runtime services.

The Docker build uses Node 22 for frontend compilation. Once compiled assets are copied into the Python runtime image, the deployed application does not need a Node web server to serve this SPA.

## 05. Styling, charts, icons and animation

The main presentation system is custom CSS in `style.css` and assistant-specific CSS. Theme variables such as background, text, border, accent, teal and amber let components change consistently between light and dark themes.

**Tailwind CSS** is configured and its base/component/utility layers are included. **PostCSS** runs stylesheet transformations; **Autoprefixer** adds compatibility prefixes where its processing requires them. Their presence does not mean every visible component uses utility-only styling: much of this portal is authored through named CSS classes and variables.

**Framer Motion** animates React elements and lifecycle transitions. In Case Pipeline it provides supervisor glow/ring movement, active-stage sweeps, hover response and inspector transitions. The animation is a visual representation of server events; it does not decide whether an agent succeeded. `useReducedMotion` and CSS media rules reduce motion for users who request it.

**Lucide React** supplies SVG icons. SVG scales cleanly without requiring a new image download for every size. Icons communicate actions and states, while text labels remain necessary for clarity and accessibility.

**Recharts** renders declarative charts inside React. CFO's cumulative net-value chart uses scenario data; CISO's payload chart uses accepted PDF metadata. A charting library plots supplied values—it does not verify their business meaning. For example, the CISO chart's individual-PDF distribution is not the same measure as a combined-bundle distribution.

| Visual technology | Used for | Does not establish |
| --- | --- | --- |
| CSS variables | Consistent themes and semantic colors | Security or workflow status correctness |
| Tailwind/PostCSS | Base styles and generated utilities | A separate UI application framework |
| Framer Motion | Smooth state transitions and active indicators | Actual model execution without backend events |
| Lucide | Consistent vector icons | Meaning without labels or accessible controls |
| Recharts | Finance/security visualizations | Measured ROI, validated telemetry or correct denominators |

Native browser technologies also support movable/resizable assistants, pointer interactions and responsive layouts. These are lightweight browser features, not remote desktop or heavy graphics services.

## 06. Four different PDF technologies

Coastal Pulse uses several PDF technologies because viewing, structural inspection, text extraction and document creation are different jobs.

```mermaid
%% pdf_tools
%% rows: A;B,C;D;E,F
flowchart TD
  A["PDF bytes<br/>Customer upload or synthetic bundle"]
  B["pypdf<br/>Structure and active-content checks"]
  C["pdfplumber<br/>Text, lines and character properties"]
  D["Stored evidence<br/>Original bytes + pages + SHA-256"]
  E["PDF.js in browser<br/>Render authenticated source bytes"]
  F["ReportLab generation<br/>Fixtures, exports and reports"]
  A --> B
  A --> C
  B --> D
  C --> D
  D --> E
  F -.-> A
```

**pypdf** reads PDF structure. Intake uses it to identify encryption, page count, open actions, JavaScript and embedded files. It is not an OCR engine or a complete malware scanner.

**pdfplumber** extracts text and character information from text-layer PDFs. Character properties allow checks such as hidden white text. Extracted page text is split into indexed lines, supplying the coordinate system for source citations. Text extraction can still be affected by layout and unusual encodings; it is not equivalent to understanding a rendered page visually.

**PDF.js**, through `pdfjs-dist`, renders source PDFs in the browser. A worker handles substantial PDF processing separately from the main UI thread. The workbench requests authenticated PDF bytes, and the backend checks their hash before serving them. The viewer preserves the stored source document's visual design; it does not invent invoice values or recreate the PDF from a case summary.

**ReportLab** creates PDFs programmatically from text, tables, drawings and layout elements. It is used for synthetic documents, audit exports and generated reports. The report you are reading uses ReportLab with embedded fonts and vector diagrams. It is not the workbench's PDF viewer.

**Pillow** supports image handling where report tooling needs raster images. **pypdfium2**, available in the inspected local environment, is used to rasterize report pages for visual validation; it is not declared as a core application dependency. A fresh environment must provide it separately if those preview checks are reproduced.

The current slice excludes OCR/vision on scanned documents. A scanned PDF may be viewable in a generic viewer while still being ineligible for this application's text-processing pipeline.

## 07. Python 3.12 and asyncio

**Python** implements the domain rules, PDF processing, model gateway, persistence services and API. The repository constrains its Python runtime to the 3.12 family. This keeps language/runtime behavior consistent with the lockfile and deployment image.

**asyncio** supports concurrent I/O: waiting for a model provider or database response need not block every other request on the same event loop. `async def` defines a coroutine; `await` yields control while an asynchronous operation waits. Neither keyword makes arbitrary CPU-heavy work run in parallel automatically.

The pipeline uses `asyncio.gather` to coordinate the independent sanctions simulator and deterministic rules. It sends blocking parsing or rule work to `asyncio.to_thread` where implemented. Parsing PDFs directly on the event loop would increase the risk of delaying unrelated requests.

| Mechanism | Purpose in the code | Limit |
| --- | --- | --- |
| `await` | Database/provider/network waits | Requires an async-capable operation |
| `asyncio.gather` | Coordinate independent checks | Does not create distributed workers |
| `asyncio.to_thread` | Move blocking work off the event loop | Still shares one process and its resources |
| `asyncio.create_task` | Continue intake while streaming events | Task is not durable across process loss |
| `asyncio.Queue` | Pass stage events to the SSE response | In-memory communication, not a message broker |
| `wait_for` | Bound provider/queue waits | A timeout does not prove the provider incurred no charge |

Coastal Pulse retains background task references in a process-local set. This prevents the tasks from being treated as unreferenced work while the process runs, but does not make them restartable. The per-persona active executive-run guard is also process-local. A durable job system would need explicit persisted job state, ownership, retry and idempotency semantics.

The supervisor's explicit function calls make the workflow inspectable. Python's ability to orchestrate these modules does not mean the LLM can select arbitrary tools, write to banking platforms or grant itself new permissions.

## 08. FastAPI, Uvicorn and HTTP request handling

**FastAPI** defines the application's HTTP boundary. A route associates a URL and HTTP method with a Python function. Handlers validate request bodies, load authenticated users, check roles/centres, invoke services, and return JSON, PDF bytes or streamed events.

**Uvicorn** is the ASGI server that accepts connections and runs the FastAPI application. FastAPI is the application framework; Uvicorn is the serving runtime. **ASGI** is the interface that lets the server coordinate asynchronous request/response handling with the application.

**Starlette**, a FastAPI dependency, supplies much of the underlying ASGI/web machinery, including response abstractions. It is not separately operated as another application server here. FastAPI's dependency mechanism injects the authenticated user and database session into handlers; business modules remain ordinary Python classes/functions.

| HTTP interaction | Example | Technology used |
| --- | --- | --- |
| JSON read | Load role dashboard | FastAPI + async database session |
| JSON mutation | Submit an AI issue report | Pydantic request model + authorization + transaction |
| Multipart upload | Submit several PDFs | FastAPI file fields + python-multipart |
| Binary download | Inspect invoice or export audit PDF | FileResponse / Response |
| Long-running execution | Case Pipeline Run | StreamingResponse with SSE framing |

FastAPI generates OpenAPI documentation, available locally at `/docs`. This helps engineers inspect routes and request schemas, but does not eliminate the need for access checks. Validation errors can produce HTTP 422; explicit role denial uses 403; hash/review conflicts use 409; unavailable live execution configuration uses 503.

The service is not automatically a production API gateway. Rate limiting, enterprise authentication, durable execution jobs and managed request tracing require additional architecture. The current application gateway for AI calls is a separate Python service object inside the same process.

## 09. Pydantic, configuration and typed boundaries

**Pydantic** validates runtime data against declared schemas. FastAPI request models use it to constrain values and lengths. The AI gateway uses Pydantic response models to parse structured model output. **pydantic-settings** loads configuration from environment variables and the private repository environment file.

The project uses schemas for source fields, semantic findings, evidence decisions, assistant query plans and grounded claims. A field such as `verbatim_quote` is required as structured data, but its presence does not establish that the quotation really exists. The application must compare it against indexed source evidence after schema validation.

| Layer | Validation purpose | Example |
| --- | --- | --- |
| TypeScript | Compile-time frontend consistency | Component props and User shape |
| Pydantic | Runtime shape and constraint validation | Question length, required claim fields, JSON output |
| Domain code | Business/evidence validation | Quote resolves to a document line; date within period |
| Database | Persistent relational constraints | Foreign key; sanctions auto-clear CHECK; numeric storage |

These layers complement each other. None substitutes for all the others. A schema-valid AI finding can still be false; a well-typed frontend can still request a forbidden action; a database row can still describe a poor model interpretation.

The cached `settings()` object centralizes provider names, flags, database/storage locations, exchange rate and cost cap. Configuration changes require reloading the backend process to replace cached settings. The browser should not receive provider keys or database credentials.

The three AI flags permit different paths: broad external AI, Portal Assistant live generation, and server-owned synthetic pre-check. The gateway combines the flag, action, case scope and credential availability. A single displayed ON flag does not mean every arbitrary model operation is permitted.

## 10. PostgreSQL 16 and data representation

**PostgreSQL** is the relational system of record for this prototype's application state. It stores users, entitlements, presentations, document metadata, findings, screenings, costs, prompts, lenses and audit records. It is not the authoritative bank Trade Platform.

Relational tables and foreign keys connect a finding or document to a presentation. **JSONB** stores flexible structures such as trusted snapshots, execution traces, indexed page content and full audit payloads. JSONB makes evolving prototype structures convenient, while schema-version consistency remains an application responsibility.

**Numeric/Decimal** values are used for money in persisted accounting. Binary floating-point is useful for charts and presentation but can accumulate rounding differences; exact ledger arithmetic uses decimals and explicit conversion to display values.

**Transactions** group database changes into commit/rollback boundaries. **Row locks** serialize conflicting operations such as updating review ownership or checking the LC's remaining budget. **Advisory transaction locks** protect prompt-version operations through an application-chosen lock key.

```mermaid
%% data_layers
%% rows: A;B;C;D,E
flowchart TD
  A["API / domain service<br/>Authorize and apply business rules"]
  B["SQLAlchemy AsyncSession<br/>ORM objects and transactions"]
  C["asyncpg driver<br/>PostgreSQL protocol"]
  D["PostgreSQL tables<br/>Relations, JSONB, Numeric, locks"]
  E["Filesystem bytes<br/>Referenced by document metadata"]
  A --> B
  B --> C
  C --> D
  A -.-> E
```

PDF bytes themselves live on the filesystem. PostgreSQL stores their paths, hashes and extracted page representations. A database transaction does not atomically commit a filesystem write, so failure/reconciliation design matters.

The audit migration installs triggers rejecting updates, deletes and truncation on audit records. This is stronger than a read-only UI, but a sufficiently privileged database owner can alter the schema. Application role checks are not PostgreSQL row-level security. Eight-year retention dates are policy metadata rather than proof of eight-year infrastructure durability.

## 11. SQLAlchemy, asyncpg, psycopg and Alembic

These technologies sit at different levels of the data stack and should not be treated as interchangeable database products.

**SQLAlchemy** provides the ORM and SQL expression system. Classes in `models.py` map to tables; queries such as `select(Presentation)` describe SQL operations. An **AsyncSession** tracks objects and manages a unit of database work. It is neither the database itself nor a safe object to share indiscriminately between concurrent tasks.

**asyncpg** is the asynchronous PostgreSQL driver used by the application's async engine. SQLAlchemy translates ORM/query operations and delegates communication to the driver. **psycopg** supplies synchronous PostgreSQL access for migration/setup/testing paths. Having both drivers is intentional because the code has both asynchronous runtime and synchronous operational tasks.

**Alembic** manages versioned schema migrations. It records which migration revisions have been applied and runs upgrade steps. The inspected repository has an initial schema/audit-guard revision and a Groq-pricing revision. Migration history should evolve with deliberate new revisions as the data model changes.

| Technology | Responsibility | Main evidence |
| --- | --- | --- |
| SQLAlchemy ORM | Object/table mappings, queries, relationships, transaction scope | `models.py`, services and handlers |
| Async engine/sessionmaker | Connection management and async sessions | `db.py` |
| asyncpg | Async PostgreSQL protocol implementation | Runtime DATABASE_URL driver |
| psycopg | Synchronous PostgreSQL operations | Migrations and isolated test DB setup |
| Alembic | Applied schema revision tracking and upgrades | `backend/migrations/` |

The engine uses `pool_pre_ping=True` to check reused connections, and sessions use `expire_on_commit=False` so committed ORM attributes can still be read conveniently. These settings do not solve service restarts, worker durability or every concurrency conflict.

The initial migration creates current ORM metadata, which is acceptable for this bounded bootstrap but is not a substitute for a mature schema-evolution strategy. Destructive downgrade is intentionally blocked for retained audit data.

## 12. Fetch, JSON, multipart and server-sent events

**HTTP** carries browser/API communication. **JSON** encodes structured request and response data. **Multipart form data** carries multiple uploaded files alongside fields such as the trusted source LC. These are communication formats and protocols, not AI technologies.

The browser uses **Fetch** to attach Authorization headers, send requests and read responses. A PDF download is read as binary data; a temporary browser object URL enables viewing/downloading and is later revoked.

**Server-sent events (SSE)** frame a sequence of server-to-browser messages within a long-lived HTTP response. Coastal Pulse uses `data: <JSON>` records separated by blank lines, plus keepalive comments. It reads POST response streams with Fetch rather than relying on the browser's EventSource API, because the application needs a POST body and bearer header.

```text
data: {"agent":"CitedFieldExtractionAgent","status":"RUNNING"}

data: {"agent":"SemanticEvidenceCritic","status":"DONE"}

data: {"event":"complete","lc_id":"<run-id>","lane":"CITED_PRECHECK"}
```

The client decodes text incrementally, buffers partial frames, and updates node state when complete JSON events arrive. A pretty animation follows those states. A frame can be split across network reads, so a single read must not be assumed to contain a complete event.

**SSE is not WebSocket.** This application does not need a bidirectional socket for the pipeline: the browser sends Run once, then receives stage updates. Status/result polling provides an additional recovery path when returning to the tab. There are no resumable SSE IDs or exactly-once event guarantees.

Pipeline events describe actual stage execution. Portal Assistant text is grounded before the application divides the answer into outgoing text chunks; it is not raw model-token streaming. This distinction affects perceived latency and when a user can safely regard the content as verified.

## 13. Model providers, SDKs and the application AI gateway

**Gemini** is the configured primary model family, accessed through the **google-genai Python SDK**. The current configured model ID is `gemini-3.5-flash-lite`. **Groq** is the fallback provider, accessed through its Python SDK and configured with `openai/gpt-oss-120b`.

A model ID identifies a specific configured model; a provider SDK handles API communication; the application's gateway supplies local policy. These are three separate responsibilities. The repository's gateway is not a bank-hosted private India gateway or a residency certificate.

`LLMGatewayRouter` applies feature eligibility, model pricing allowlists, context/output limits, structured-response schemas, retries, fallback, latency measurement and token-cost recording. It rejects Vertex use for this implementation. Provider keys remain in backend configuration, and there is no direct browser-to-provider integration.

Normal gateway routing allows up to two primary attempts and two fallback attempts, with 35-second provider timeouts. Permanent errors may skip later attempts on that provider. Invalid structured responses are recorded as schema-rejected attempts. Unknown usage can reserve a conservative cost allowance rather than being assumed free.

| Execution layer | Typical responsibility | Important distinction |
| --- | --- | --- |
| SDK | Send requests and expose responses/usage | Does not implement banking business rules |
| Model | Extract, compare or compose text | Can return incomplete or incorrect conclusions |
| Gateway | Eligibility, budgets, schemas, accounting, fallback | Does not independently certify output truth |
| Critic/domain checks | Validate evidence and interpretation | Also require evaluation; not an absolute guarantee |

The synthetic document workflow has three possible AI actions: cited field extraction, semantic comparison and independent semantic critique. The critic runs when eligible candidates exist; absence of candidates is explicitly skipped rather than faked as a model call.

Per-LC budget checks use row locks, a conservative token bound, configured prices, previous spend and the INR 12 allocation against the INR 85 cap. Calls without a case ID, such as some general assistant questions, are not protected by the same case-bound budget. There is no global daily spending quota in this code.

## 14. Tokens, structured outputs and cost accounting

A **token** is a unit of model input/output accounting. It is not a byte, word, PDF page or currency amount. Document length influences usage, but a seven-PDF bundle does not imply a fixed token count or fixed fee.

**Input tokens** represent material supplied to the model. **Cached input** is a subset that a provider reports as cache-served. **Visible output** is the returned text or JSON. **Reasoning tokens** are provider-reported internal usage where available. These categories must be normalized before comparing providers.

The gateway records Groq completion usage with reasoning separated so it is not billed twice. Cached input is subtracted from ordinary-input billing and priced using its configured cache rate. Rate data is seeded application configuration, not an independently reconciled statement of current vendor invoices.

```text
USD = ((input - cached) * input_rate
       + cached * cache_rate
       + (visible_output + reasoning) * output_rate) / 1,000,000
INR = USD * configured_exchange_rate
```

| Ledger concept | Why it exists |
| --- | --- |
| `SUCCESS` | A usable structured provider response returned with usage |
| `SCHEMA_REJECTED` | The provider consumed usage but returned invalid structured output |
| `FAILED_USAGE_UNKNOWN` | Attempt failed without reliable returned usage; not equivalent to free |
| Fallback marker | Distinguishes routing to the fallback provider |
| Action/model ID | Attributes spending to extraction, critique, assistant or other work |
| Latency | Records elapsed attempt time, separate from checker examination time |

Pydantic validates the response structure, while quote checks and critics establish additional evidence constraints. Valid JSON is not automatically a valid finding. Likewise, cost control limits expenditure, not hallucination probability.

The CFO interface separates known provider spend from the side allocation and from the capacity-based ROI scenario. A local deterministic check can have zero recorded provider tokens while still consuming CPU, storage and operating effort. INR 12 is counted as an allocation once per presentation rather than being invented as a charge for each visual node.

## 15. Markdown mini-RAG and the two assistant paths

**Retrieval-augmented generation (RAG)** supplies a model with selected source material before it composes an answer. The goal is to ground the answer in reviewed information instead of relying only on the model's general knowledge.

Coastal Pulse uses a small **lexical mini-RAG**, not an embedding/vector search platform. The corpus consists of two shared Markdown files plus role-owned metric files for CHECKER, CFO, CISO and CRO. Runtime retrieval uses only shared records and the authenticated role's records. The file loader verifies required fields, IDs, ownership and allowed navigation actions.

```mermaid
%% knowledge_stack
%% rows: A;B;C;D;E;F
flowchart TD
  A["Versioned Markdown records<br/>Shared + one role metric file"]
  B["Python lexical retrieval<br/>Role filters and keyword aliases"]
  C["Optional LLM query plan<br/>Permitted source IDs only"]
  D["Structured generated claims<br/>Exact supporting source quotes"]
  E["Local citation / route checks<br/>Independent grounding critic"]
  F["Verified response or cited fallback<br/>Source file and record metadata"]
  A --> B
  B --> C
  C --> D
  D --> E
  E --> F
  B -.-> F
```

The lexical score weights matching title/question/keyword terms more heavily than answer terms. Numeric aliases help questions such as the difference between 17.1 and 17.2 months. Exact reviewed questions can bypass query planning. Otherwise, an optional query-plan model helps select eligible records and rewrite a search query.

The answer model returns claims with source IDs and supporting verbatim quotations. Local validation checks quote membership and allowed route references. An independent grounding model checks entailment and permissions; one repair attempt is allowed. If generation cannot be verified, a reviewed excerpt or a knowledge-gap response is used.

A general live RAG answer can therefore involve question planning, generation and critique—three logical model calls before any repair. Exact-question matching can avoid the first. Provider retries are additional attempts beneath these logical stages.

**Evidence Copilot** is different: it uses the selected presentation's indexed PDFs and a response lens. It shares the gateway and exact-citation critique but does not run the identical full Portal Assistant claim-planning pipeline. Describing both as the same RAG path would hide meaningful differences.

Neither lexical retrieval nor an LLM critic guarantees a perfect answer. The current metric knowledge explains formulas, scope and targets; it must not fabricate a current reading when the dashboard shows a dash. An embedding/vector system could support a larger corpus later, but none is needed to explain the inspected small reviewed corpus.

## 16. Security technologies and governance controls

The security stack combines application checks, cryptographic primitives and database guards. It does not consist of a single security library that automatically makes the portal compliant.

**PyJWT** encodes and verifies HS256 bearer tokens. HS256 uses a shared secret to authenticate the token. The local demo login selects a seeded persona and produces an eight-hour token; it is not enterprise SSO, MFA or password-based customer identity.

**SHA-256** fingerprints PDF bytes. If bytes change, the recomputed digest should differ from the stored intake digest. A hash is not encryption and does not identify who changed a file.

**HMAC-SHA256** signs canonical JSON using a secret key. It provides evidence that a payload has not changed relative to a trusted key holder. Individual signed events are not a linked hash chain. The application currently shares a signing secret across tokens, manifests and audit evidence, making key rotation a cross-cutting operation.

**SQL triggers** reject ordinary audit UPDATE, DELETE and TRUNCATE operations. A **CHECK constraint** prevents `auto_cleared` from becoming true on sanctions records. **Role/centre checks** authorize API behavior before data is returned or changed. Each mechanism guards a different boundary.

| Mechanism | Protects | Does not prove |
| --- | --- | --- |
| JWT verification | Valid signed session claims | Enterprise identity or current employment |
| Signed daily entitlement | Role/centre access mapping | A live enterprise-directory synchronization history |
| SHA-256 comparison | Stored/source-byte consistency | Encryption, malware safety or legal correctness |
| HMAC evidence signature | Payload authenticity relative to key | Storage-level WORM or an independent trust anchor |
| Database trigger/constraint | Persistent mutation restrictions | Protection against a privileged schema owner |
| Prompt envelope/critique | Model instruction and evidence boundaries | Complete immunity to prompt injection or hallucination |

The intake scanner's passive-document controls, code-locked Tier 1, CRO-only Tier-2 governance, source review and human attestation combine into a defense-in-depth design. Formal residency, production encryption, NHI posture and retention certification remain separate evidence obligations.

## 17. Browser capabilities, accessibility and voice

Several visible features use browser APIs rather than additional backend services. The assistant can be moved with pointer interactions, resized with browser/layout mechanisms, and restored to a useful position. ResizeObserver and DOM dimensions help constrain layout; these are lightweight UI capabilities, not remote window-management services.

The project uses the **Web Speech APIs** for optional dictation and read-aloud. SpeechRecognition or its browser-specific equivalent captures dictated text; SpeechSynthesis reads answers. Availability and processing behavior depend on the browser and voice service. The application does not establish that all speech recognition is performed locally or under India-only processing terms.

**Web Audio** produces optional short interface cues using oscillators and gain nodes. A single AudioContext is unlocked through user interaction. These are locally synthesized sounds rather than downloaded audio tracks or LLM-generated speech.

Accessible interaction depends on semantic buttons, fieldsets/radio groups, labels, focus behavior, disabled states, contrast and reduced motion. An icon or animation alone cannot communicate all execution states. Running, blocked and skipped nodes therefore also have text labels.

These features improve presentation and usability; they do not affect source evidence truth, legal review authority or model charges. A successful sound cue or visual checkmark should be driven by an actual application state rather than assumed to be a business approval.

## 18. Testing tools and what each verifies

**pytest** runs backend tests. **pytest-asyncio** supports coroutine tests. **HTTPX** sends HTTP requests and can exercise FastAPI directly using an ASGI transport without opening a network listener. **unittest.mock** and monkeypatch replace provider responses where repeatable, cost-free tests are needed.

The backend test fixture creates or reuses a separate PostgreSQL test database and separate storage root. It disables real provider calls and fixes intake dates for the synthetic data. This is different from testing a live external provider or resetting the analyst's interactive database.

**Playwright** drives Chromium/Chrome for browser checks. It can inspect sidebars, follow redirects, choose radio cases, issue Run requests, observe stage output, check citations and test different viewport sizes. Network interception can make UI checks deterministic; such a check must not be described as proof that a live model executed.

| Verification level | Main tools | Confidence supplied |
| --- | --- | --- |
| Type/build | TypeScript compiler and Vite | Static consistency and successful bundling |
| Logic/schema | pytest and local fixtures | Rule, parser, quote and schema behavior |
| Database/API | pytest, HTTPX, PostgreSQL | Roles, locks, review gates, audit guards and persistence |
| Orchestration with mock providers | pytest + real pipeline modules | Execution order and independent critic participation |
| Browser UI | Playwright | Interaction, layout, role navigation and event rendering |
| Real model smoke | Configured SDKs and actual pipeline | One run's connectivity, schema, findings and usage |

The golden-PDF evaluator is a separate application harness: it checks manifest hashes and scores local processing on 50 distinct bundles. Those diagnostic scores do not establish live LLM recall, independent checker agreement or a measured reduction in turnaround days.

The latest observed implementation session passed 155 backend tests, frontend build and browser checks. A real Pune execution exercised all three AI stages and recorded known model usage. This document-generation task validates the new PDF itself; it does not claim to have rerun the entire application suite.

## 19. Dependency management and reproducible execution

The frontend dependency declaration is `package.json`; `package-lock.json` captures resolved versions. `npm ci` installs from the lockfile and is used in reproducible build paths. Package version ranges describe allowed declarations; they should not be confused with a complete inventory of the versions currently installed on every machine.

The backend uses `pyproject.toml`, `uv.lock` and a Python 3.12 environment. **uv** manages dependency resolution/installation and environments. `uv sync --frozen` installs the recorded resolution without silently generating a different lockfile. The Python interpreter remains the program runtime; uv is a development/build tool.

**PowerShell and Bash scripts** assemble local startup: environment initialization, PostgreSQL availability, schema upgrades, seeding and API/frontend process launch. The Windows startup script uses hidden background windows and readiness checks. These scripts are operational automation, not a separate production service manager.

Private environment values should remain outside Git and published reports. Ignore rules exclude local databases, virtual environments, runtime artifacts and provider secrets from normal packaging contexts. A fresh checkout must reconstruct local storage and dependencies; copying a source folder alone does not transfer a running database.

Report creation is also reproducible. The technology-stack Markdown is rendered with ReportLab through `scripts/build_technology_stack_report.py`, using the shared architecture report's typography, vector-diagram renderer and layout helpers. PDF previews are rasterized only for validation; the delivered diagrams remain vector artwork.

## 20. Docker, CI and cloud delivery technologies

**Docker** packages runtime dependencies and application assets into an image. A multi-stage build uses Node to compile the frontend, then places its output in the Python runtime image. The runtime also installs PostgreSQL 16 and can start an embedded local database.

**GitHub Actions** runs verification and configured deployment automation. It is a CI/CD service, not an application runtime. The workflow builds/tests the project and, when its conditions and credentials are satisfied, builds/pushes an image and deploys Cloud Run. This report does not modify or trigger that workflow.

**Artifact Registry** stores container images. **Cloud Run** runs the configured container. **Secret Manager references** supply private configuration at deployment. **Cloud Build** offers a separate configured build/deploy path. These are distinct services, even though all may participate in delivering the same application.

```mermaid
%% delivery
%% rows: A;B;C;D;E,F
flowchart TD
  A["Source and lockfiles<br/>React + Python application"]
  B["CI verification<br/>Backend tests + frontend build"]
  C["Docker multi-stage image<br/>Built SPA + Python + PostgreSQL"]
  D["Artifact Registry<br/>Versioned container image"]
  E["Cloud Run runtime<br/>FastAPI serves SPA and API"]
  F["Deployment secret references<br/>Provider keys and signing key"]
  A --> B
  B --> C
  C --> D
  D --> E
  F --> E
```

The inspected configuration uses one Cloud Run instance, concurrency 8, 2 CPU, 2 GiB memory and a 600-second request timeout. These settings affect execution capacity and long-running request handling; they do not make in-memory tasks durable.

The current container path is not a demonstrated managed-PostgreSQL/object-storage deployment. PostgreSQL data and evidence files are local to the instance unless durable external storage is deliberately configured. Instance replacement can recreate seeded state. Being deployed in `asia-south1` also does not establish where a separately called external AI provider performs inference.

There is no Kubernetes cluster, Redis cache, message broker, distributed worker fleet or demonstrated Cloud SQL connection in this inspected stack. Those technologies should not appear in a presentation as though they are already implemented.

## 21. End-to-end examples across the stack

**Example A — opening an invoice.** React renders the case's document selector. Fetch requests an authenticated document URL. FastAPI verifies identity, role and centre, loads document metadata through SQLAlchemy/asyncpg, validates the file path and SHA-256 against the stored bytes, and returns the PDF. PDF.js renders it in the browser. No model is needed simply to view the invoice.

**Example B — running a synthetic case.** A radio input updates React state. Run sends a JSON POST. FastAPI authorizes the executive persona and source bundle, creates an isolated `EXECUTIVE_DEMO` record, and starts an asyncio task. PDF parsers index the files; the supervisor coordinates rules, local screening and gateway-backed AI stages. Provider SDKs return structured outputs/usage; Pydantic, local validators and critics inspect them. SQLAlchemy commits findings, costs and signed evidence. SSE drives React/Framer Motion status changes. The selected source case is not overwritten or attested.

**Example C — asking about payback.** The dashboard assistant sends the question and bounded history. The server filters Markdown records for the CFO role and retrieves the payback definition. A live answer may use planning, generation and independent critique; an exact reviewed question can avoid planning. Citations identify the supporting file/record. The explanation must preserve the difference between 17.1-month headline and 17.1527-month exact calculation, rather than inventing a live business result.

**Example D — confirming a finding.** The checker clicks a review control. TypeScript/React guide the UI, but the POST is authorized again on the server. A row lock protects review state, the database stores the decision, and an HMAC-signed event retains the evidence. The timer and attestation gate are separate server-side conditions; a client-side green state cannot override them.

These examples show why the stack is layered. Viewing uses rendering and authentication; AI execution uses orchestration and provider calls; explanation uses retrieval and grounding; human review uses transactional state and retained evidence. They share infrastructure without becoming the same operation.

## 22. Technology choices, tradeoffs and learning priorities

| Choice | Benefit for this prototype | Tradeoff to understand |
| --- | --- | --- |
| React + TypeScript | Interactive role-specific UI and useful static checks | Runtime JSON still needs validation; many `any` boundaries remain |
| FastAPI + Pydantic | Async-capable endpoints and explicit schemas | Schemas alone do not prove domain/evidence correctness |
| PostgreSQL + JSONB | Relational integrity plus flexible evidence structures | JSON structure/version discipline must remain explicit |
| SQLAlchemy + two drivers | Consistent domain persistence across async runtime and sync operations | Sessions, transactions and locking require careful ownership |
| Direct provider SDKs behind a gateway | Inspectable calls, usage and fallback without a large agent framework | Provider changes, retries and latency must be managed locally |
| Lexical mini-RAG | Small, auditable role corpus with low infrastructure overhead | Paraphrase matching and corpus growth need continued evaluation |
| In-process asyncio work | Simple local execution and live status streaming | No durable restart/retry guarantees |
| Filesystem evidence + signed events | Inspectable source documents and reconstruction | Not managed object retention or certified WORM storage |
| Unified container | Straightforward capstone packaging | Embedded database/files need a durability plan for hosted use |

For a new teammate, the most useful learning order is React state and Fetch, FastAPI/Pydantic boundaries, SQLAlchemy/PostgreSQL transactions, PDF evidence representation, the supervised AI gateway, then mini-RAG and audit/operations. Start from one real request and follow it through those layers before changing framework choices.

The project's agentic behavior comes from controlled sequencing, independent review, explicit evidence and human gates. Adding another framework does not automatically improve those properties. Any stack change should address a concrete limitation within the same first slice rather than expand into autonomous legal decisions, OCR or banking-system writes.

## Appendix A. Version and dependency reference

Frontend entries below describe declared dependency families; backend ranges come from the project manifest. Lockfiles and the actual environment determine the installed resolution. This is not a live vendor-release catalogue.

| Technology | Declared family / constraint | Source of truth |
| --- | --- | --- |
| React / ReactDOM | 18.3.x-compatible ranges | `frontend/package.json`, lockfile |
| TypeScript | 5.6.x | Frontend development dependencies |
| Vite | 6.x | Frontend tooling and config |
| React Router | 7.18.x-compatible range | Frontend dependencies |
| Framer Motion | 11.x | Frontend dependencies |
| Recharts | 2.x | Frontend dependencies |
| PDF.js | 4.10.x-compatible range | `pdfjs-dist` dependency |
| Tailwind / PostCSS | 3.x / 8.x | CSS build configuration |
| Playwright | 1.65.x-compatible range | Frontend development dependencies |
| Python | At least 3.12, below 3.13 | `backend/pyproject.toml`, `.python-version` |
| FastAPI / Uvicorn | At least 0.115 below 1 / at least 0.30 below 1 | Backend manifest and lockfile |
| SQLAlchemy / Alembic | 2.x / 1.x | Backend manifest and migrations |
| asyncpg / psycopg | At least 0.29 below 1 / 3.x | Backend database dependencies |
| Pydantic settings | 2.x | Backend configuration dependency |
| google-genai / Groq SDK | 1.x / at least 0.30 below 1 | Backend provider dependencies |
| pypdf / pdfplumber | At least 5 below 7 / 0.11.x-compatible range | Backend PDF dependencies |
| ReportLab | 4.x | Backend generation dependency |
| PostgreSQL | 16 | Docker/local tooling and database configuration |
| Node build image | 22 | Dockerfile and CI configuration |

## Appendix B. Source map and presentation talking points

| Question | Inspect this source |
| --- | --- |
| Where does the browser start? | `frontend/src/main.tsx`, `App.tsx` |
| How are APIs and streams called? | `frontend/src/api.ts` |
| What drives live pipeline animation? | `CasePipeline.tsx`; execution events from `main.py` and `orchestrator.py` |
| How are PDFs displayed versus parsed? | `trade.tsx` / PDF.js; `agents/intake.py` / pypdf and pdfplumber |
| Where are schemas and settings? | `llm_router.py`, `portal_assistant.py`, `main.py`, `config.py` |
| Where are transactions and tables? | `db.py`, `models.py`, `backend/migrations/` |
| How do provider retries and costs work? | `services/llm_router.py`, `services/cost_ledger.py` |
| Where is knowledge retrieval implemented? | `services/portal_assistant.py`, six `knowledge/*.md` files |
| What provides identity and signed evidence? | `auth.py`, `services/audit.py`, initial migration |
| Which tests exercise the behavior? | `backend/tests/`, `frontend/scripts/` |
| What is packaged and deployed? | `Dockerfile`, `docker-entrypoint.sh`, CI workflow, `cloudbuild.yaml` |

Useful presentation statements:

- React displays workflow state; Python executes the workflow.
- TypeScript checks source code; Pydantic checks runtime data; domain validators check evidence.
- PostgreSQL stores application state; files retain original PDFs; hashes connect the two.
- Model SDKs call providers; the gateway applies local policy; critics assess proposed output.
- Mini-RAG retrieves reviewed knowledge before answering; it is not model retraining.
- Animations reflect backend events; visual completion is not human legal approval.
- A passing local prototype is not the same as independently validated production compliance.

---

Prepared from the current Coastal Pulse repository. The report explains implementation and suitability without adding new technologies, changing application behavior, committing code or deploying the system.
