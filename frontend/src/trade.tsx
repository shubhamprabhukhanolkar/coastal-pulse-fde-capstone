import { useState, useEffect, useRef, useCallback } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import {
  Upload,
  Search,
  Clock3,
  ShieldAlert,
  Quote,
  Zap,
  FileText,
  Filter,
  Plus,
  X,
  Check,
  LockKeyhole,
  ChevronLeft,
  ChevronRight,
  CheckCheck,
  Copy,
  Download,
  ScanLine,
  Building2,
  Anchor,
  Activity,
  LoaderCircle,
} from "lucide-react";
import { motion } from "framer-motion";
import * as pdfjs from "pdfjs-dist";
import pdfWorker from "pdfjs-dist/build/pdf.worker.min.mjs?url";
import { api, stream, User, getToken } from "./api";
import { EvidenceReview, SyntheticAnalysis } from "./EvidenceReview";
import {
  Card,
  Badge,
  Kpi,
  Copilot,
  ErrorBox,
  Loading,
  Trace,
  Notice,
} from "./components";
pdfjs.GlobalWorkerOptions.workerSrc = pdfWorker;

const laneInfo: Record<string, [string, string]> = {
  FAST_TRACK_READY: ["0 Top-5 Flags • Fast-Track Ready", "teal"],
  CITED_PRECHECK: ["Cited pre-check · review required", "amber"],
  SANCTIONS_LOCKED: ["Potential sanctions hit · locked", "rose"],
  STANDARD_MANUAL_QUEUE: ["Standard manual review", "blue"],
  SECURITY_BLOCKED: ["Security block · quarantined", "rose"],
  PRECHECK_PENDING: ["Pre-check in progress", "accent"],
};
export function Lane({ lane }: { lane: string }) {
  const [label, tone] = laneInfo[lane] || [lane, ""];
  return <Badge tone={tone}>{label}</Badge>;
}
function moneyLabel(amount: string | null | undefined, currency?: string) {
  if (amount == null) return "Not extracted";
  const number = Number(amount);
  if (!Number.isFinite(number)) return "Not extracted";
  const validCurrency = currency && /^[A-Z]{3}$/.test(currency);
  return validCurrency
    ? `${currency} ${new Intl.NumberFormat("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(number)}`
    : `${new Intl.NumberFormat("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 }).format(number)} (currency unavailable)`;
}

function invoiceLabel(lc: any) {
  return moneyLabel(
    lc.document_summary?.invoice_amount,
    lc.document_summary?.invoice_currency,
  );
}

function limitLabel(lc: any) {
  return moneyLabel(
    lc.document_summary?.lc_available_amount ?? lc.snapshot.available_amount,
    lc.document_summary?.lc_currency ?? lc.snapshot.currency,
  );
}

export function Queue({ user }: { user: User }) {
  const [checkers, setCheckers] = useState<any[]>([]);
  const [assigning, setAssigning] = useState("");
  const [lcs, setLcs] = useState<any[]>([]),
    [loading, setLoading] = useState(true),
    [error, setError] = useState(""),
    [lane, setLane] = useState("ALL"),
    [query, setQuery] = useState(""),
    [upload, setUpload] = useState(false),
    [sort, setSort] = useState("expiry"),
    [page, setPage] = useState(1);
  const worklist = useRef<HTMLDivElement>(null);
  const refresh = useCallback(
    () =>
      api("/presentations")
        .then(setLcs)
        .catch((e) => setError(e.message))
        .finally(() => setLoading(false)),
    [],
  );
  useEffect(() => {
    refresh();
    if (user.role === "CHECKER")
      api("/prototype-checkers")
        .then((data) => setCheckers(data.checkers))
        .catch(() => setCheckers([]));
    const t = setInterval(refresh, 30000);
    return () => clearInterval(t);
  }, [refresh]);
  const count = (l: string) => lcs.filter((p) => p.triage_lane === l).length;
  const filtered = lcs
    .filter(
      (p) =>
        (lane === "ALL" || p.triage_lane === lane) &&
        (p.id + " " + p.exporter).toLowerCase().includes(query.toLowerCase()),
    )
    .sort((a, b) =>
      sort === "expiry"
        ? a.snapshot.expiry_date.localeCompare(b.snapshot.expiry_date)
        : b.created_at.localeCompare(a.created_at),
    );
  const pageSize = 8;
  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize));
  const currentPage = Math.min(page, totalPages);
  const pageStart = (currentPage - 1) * pageSize;
  const visibleCases = filtered.slice(pageStart, pageStart + pageSize);
  const pageNumbers = Array.from(
    { length: totalPages },
    (_, i) => i + 1,
  ).filter(
    (p) =>
      totalPages <= 7 ||
      p <= 2 ||
      p >= totalPages - 1 ||
      Math.abs(p - currentPage) <= 1,
  );
  useEffect(() => {
    setPage((p) => Math.min(p, totalPages));
  }, [totalPages]);
  function selectLane(value: string) {
    setLane(value);
    setPage(1);
  }
  function openSummary(value: string) {
    selectLane(value);
    setQuery("");
    worklist.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  }
  function changePage(value: number) {
    setPage(value);
    worklist.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  }
  async function assign(lcId: string, checkerId: string) {
    setAssigning(lcId);
    setError("");
    try {
      await api(`/presentations/${lcId}/assign`, {
        checker_id: checkerId || null,
      });
      await refresh();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setAssigning("");
    }
  }
  return (
    <>
      <div className="page-heading queue-heading">
        <div className="queue-heading-copy">
          <div className="eyebrow">
            TRADE OPERATIONS <span>/</span> INTRADAY TRIAGE
          </div>
          <h1>
            Every presentation.
            <br className="mobile-break" /> A clearer priority.
            <span className="live-label">
              <span className="status-dot" />
              LIVE QUEUE
            </span>
          </h1>
          <p>
            Review customer submissions with extracted documents, cited findings
            and triage results ready for examination.
          </p>
        </div>
        <div className="kpi-grid queue-kpis">
          <Kpi
            title="Fast-Track Ready"
            value={count("FAST_TRACK_READY")}
            sub="Human review required"
            tone="teal"
            icon={<Zap size={22} />}
            onClick={() => openSummary("FAST_TRACK_READY")}
            active={lane === "FAST_TRACK_READY"}
          />
          <Kpi
            title="Cited Pre-Check"
            value={count("CITED_PRECHECK")}
            sub="Review cited findings"
            tone="amber"
            icon={<Quote size={22} />}
            onClick={() => openSummary("CITED_PRECHECK")}
            active={lane === "CITED_PRECHECK"}
          />
          <Kpi
            title="Sanctions Hold"
            value={count("SANCTIONS_LOCKED")}
            sub="Financial Crime review"
            tone="rose"
            icon={<ShieldAlert size={22} />}
            onClick={() => openSummary("SANCTIONS_LOCKED")}
            active={lane === "SANCTIONS_LOCKED"}
          />
        </div>
      </div>
      <ErrorBox error={error} />
      <div className="root-cause-strip">
        <Badge tone="teal">
          2:00 PM Digital Hold: Waived (Intraday Active)
        </Badge>
        <Badge tone="blue">2023 Legacy Auto-Check: Suppressed</Badge>
      </div>
      <div className="section-heading worklist-heading" ref={worklist}>
        <div>
          <h2>
            Your intraday worklist{" "}
            <span className="count-label">{lcs.length}</span>
          </h2>
          <p>Centre-scoped presentations · legacy auto-check muted</p>
        </div>
        <div className="worklist-actions">
          {user.role === "CHECKER" && (
            <button
              className="customer-simulator-button"
              onClick={() => setUpload(true)}
            >
              <Plus size={13} />
              Demo Portal Intake Simulator
            </button>
          )}
          <div className="search">
            <Search size={16} />
            <input
              placeholder="Search exporter or LC…"
              aria-label="Search presentations"
              value={query}
              onChange={(e) => {
                setQuery(e.target.value);
                setPage(1);
              }}
            />
          </div>
        </div>
      </div>
      <div className="queue-toolbar">
        <div className="tabs">
          {[
            ["ALL", "All bundles"],
            ["FAST_TRACK_READY", "Fast-Track"],
            ["CITED_PRECHECK", "Cited review"],
            ["SANCTIONS_LOCKED", "Sanctions hold"],
            ["STANDARD_MANUAL_QUEUE", "Manual"],
            ["SECURITY_BLOCKED", "Blocked"],
          ].map(([v, l]) => (
            <button
              key={v}
              className={lane === v ? "active" : ""}
              onClick={() => selectLane(v)}
            >
              {l}
              <span>{v === "ALL" ? lcs.length : count(v)}</span>
            </button>
          ))}
        </div>
        <select
          aria-label="Sort presentations"
          value={sort}
          onChange={(e) => {
            setSort(e.target.value);
            setPage(1);
          }}
        >
          <option value="expiry">Expiring first</option>
          <option value="newest">Newest first</option>
        </select>
      </div>
      {loading ? (
        <Loading />
      ) : (
        <div className="lc-list">
          {visibleCases.map((lc, i) => (
            <motion.article
              key={lc.id}
              className="lc-row"
              initial={{ opacity: 0, y: 8 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: Math.min(i * 0.04, 0.3) }}
            >
              <div
                className={
                  "exporter-avatar " +
                  (lc.triage_lane === "SANCTIONS_LOCKED"
                    ? "rose"
                    : lc.flag_count
                      ? "amber"
                      : "teal")
                }
              >
                {lc.exporter
                  .split(" ")
                  .slice(0, 2)
                  .map((s: string) => s[0])
                  .join("")}
              </div>
              <div className="lc-identity">
                <Link
                  to={user.role === "CFO" ? "/queue" : "/workbench/" + lc.id}
                >
                  {lc.id}
                  <span className="small-dot" />
                </Link>
                <h3>{lc.exporter}</h3>

                {lc.snapshot.synthetic_demo && (
                  <Badge tone="blue">
                    {lc.snapshot.synthetic_demo.preloaded_submission
                      ? "Previously submitted · synthetic demo"
                      : "Synthetic demo"}
                  </Badge>
                )}
                <div className="lc-meta">
                  <span>
                    <Building2 size={13} />
                    Trade Platform · Read API
                  </span>
                  <span>
                    <Anchor size={13} />
                    Chennai → Singapore
                  </span>
                </div>
                <small className="muted">
                  Received{" "}
                  {new Intl.DateTimeFormat("en-IN", {
                    dateStyle: "medium",
                    timeStyle: "short",
                    timeZone: "Asia/Kolkata",
                  }).format(
                    new Date(
                      lc.snapshot.synthetic_demo?.submitted_at ||
                        lc.created_at.replace(" ", "T"),
                    ),
                  )}{" "}
                  IST
                </small>
              </div>
              <div className="lc-details">
                <div className="lc-amount">
                  <span>Invoice {invoiceLabel(lc)}</span>
                  <small>LC limit {limitLabel(lc)}</small>
                  <Badge>
                    <FileText size={12} />
                    Digital PDF bundle
                  </Badge>
                </div>
                <Lane lane={lc.triage_lane} />
                <small className="muted">
                  {lc.triage_lane === "SECURITY_BLOCKED"
                    ? "Extraction blocked at intake"
                    : `${lc.document_count ?? 0} PDFs extracted · ${lc.trace?.some((s: any) => s.agent === "TriageRouter" && s.status === "DONE") ? "Pre-check complete" : "Pre-check pending or interrupted"}`}
                </small>
                <small className="muted">
                  {lc.flag_count ? `${lc.flag_count} cited findings · ` : ""}
                  LC expiry {lc.snapshot.expiry_date} · {lc.snapshot.ai_mode}
                </small>
                <small className="muted">
                  Invoice date{" "}
                  {lc.document_summary?.invoice_date || "Not extracted"} ·
                  Shipped{" "}
                  {lc.document_summary?.shipment_date || "Not extracted"}
                </small>
                <small className="muted">
                  {lc.attested
                    ? "Human review complete"
                    : lc.triage_lane === "SANCTIONS_LOCKED"
                      ? "Financial Crime review required"
                      : lc.triage_lane === "SECURITY_BLOCKED"
                        ? "Security review required"
                        : "Awaiting analyst review"}
                </small>
                {lc.queue_simulation && (
                  <div className="queue-simulation">
                    <small title={lc.queue_simulation.calendar}>
                      Simulated SLA ·{" "}
                      {lc.queue_simulation.sla_status
                        .replaceAll("_", " ")
                        .toLowerCase()}{" "}
                      ·{" "}
                      {Math.floor(
                        lc.queue_simulation.age_business_minutes / 60,
                      )}
                      h {lc.queue_simulation.age_business_minutes % 60}m in
                      business hours
                    </small>
                    <small>
                      Target{" "}
                      {new Date(lc.queue_simulation.due_at).toLocaleString(
                        "en-IN",
                        {
                          timeZone: "Asia/Kolkata",
                          dateStyle: "medium",
                          timeStyle: "short",
                        },
                      )}{" "}
                      IST
                    </small>
                    {user.role !== "CHECKER" && (
                      <Badge>
                        Assigned:{" "}
                        {lc.queue_simulation.assignment?.name || "Unassigned"}
                      </Badge>
                    )}
                    {user.role === "CHECKER" && checkers.length > 0 && (
                      <label>
                        Simulated assignment
                        <select
                          aria-label={`Assign ${lc.id}`}
                          disabled={lc.attested || assigning === lc.id}
                          value={lc.queue_simulation.assignment?.id || ""}
                          onChange={(e) => assign(lc.id, e.target.value)}
                        >
                          <option value="">Unassigned</option>
                          {checkers.map((c) => (
                            <option key={c.id} value={c.id}>
                              {c.name}
                            </option>
                          ))}
                        </select>
                      </label>
                    )}
                  </div>
                )}
              </div>
              {user.role !== "CFO" && (
                <Link
                  className={
                    "button " +
                    (lc.triage_lane === "FAST_TRACK_READY"
                      ? "primary"
                      : "secondary")
                  }
                  to={user.role === "CFO" ? "/queue" : "/workbench/" + lc.id}
                >
                  {lc.triage_lane === "SANCTIONS_LOCKED" ? (
                    <LockKeyhole size={15} />
                  ) : (
                    <ScanLine size={15} />
                  )}
                  Open workbench
                </Link>
              )}
            </motion.article>
          ))}
          {!filtered.length && (
            <Card className="empty">
              <Filter />
              <h3>No presentations in this view</h3>
              <p>Try a different lane or search.</p>
            </Card>
          )}
        </div>
      )}
      {!loading && filtered.length > 0 && (
        <nav className="queue-pagination" aria-label="Case pagination">
          <p role="status" aria-live="polite">
            Showing{" "}
            <strong>
              {pageStart + 1}–{Math.min(pageStart + pageSize, filtered.length)}
            </strong>{" "}
            of {filtered.length} cases
          </p>
          <div className="pagination-controls">
            <button
              type="button"
              aria-label="Previous page"
              disabled={currentPage === 1}
              onClick={() => changePage(currentPage - 1)}
            >
              <ChevronLeft size={16} />
              <span className="pagination-label">Previous</span>
            </button>
            <div className="pagination-pages">
              {pageNumbers.map((number, index) => (
                <span className="pagination-item" key={number}>
                  {index > 0 && number - pageNumbers[index - 1] > 1 && (
                    <span className="pagination-ellipsis" aria-hidden="true">
                      …
                    </span>
                  )}
                  <button
                    type="button"
                    aria-label={`Page ${number}`}
                    aria-current={number === currentPage ? "page" : undefined}
                    onClick={() => changePage(number)}
                  >
                    {number}
                  </button>
                </span>
              ))}
            </div>
            <button
              type="button"
              aria-label="Next page"
              disabled={currentPage === totalPages}
              onClick={() => changePage(currentPage + 1)}
            >
              <span className="pagination-label">Next</span>
              <ChevronRight size={16} />
            </button>
          </div>
        </nav>
      )}
      <div className="queue-footnote">
        <ShieldAlert size={15} />
        Fast-Track is a queue priority. All presentations require qualified
        human examination.
      </div>
      <Copilot context="queue" />
      {user.role === "CHECKER" && upload && (
        <UploadModal
          lcs={lcs}
          onClose={() => {
            setUpload(false);
            refresh();
          }}
        />
      )}
    </>
  );
}

type DemoBundle = {
  id: string;
  number: string;
  organization: string;
  scenario: string;
  source_lc_id: string;
  files: string[];
  file_count: number;
};

function UploadModal({ lcs, onClose }: { lcs: any[]; onClose: () => void }) {
  const [mode, setMode] = useState<"upload" | "demo">("upload"),
    [catalog, setCatalog] = useState<{
      as_of_date: string;
      bundles: DemoBundle[];
    } | null>(null),
    [bundleId, setBundleId] = useState(""),
    [demoError, setDemoError] = useState("");
  const selectedBundle = catalog?.bundles.find((b) => b.id === bundleId);
  useEffect(() => {
    if (mode !== "demo") return;
    let cancelled = false;
    setDemoError("");
    api("/demo-bundles")
      .then((data) => {
        if (cancelled) return;
        setCatalog(data);
        setBundleId((id) => id || data.bundles[0]?.id || "");
      })
      .catch((e) => {
        if (!cancelled) setDemoError(e.message);
      });
    return () => {
      cancelled = true;
    };
  }, [mode]);
  const [files, setFiles] = useState<File[]>([]),
    [source, setSource] = useState(
      lcs.find((l) => l.id === "LC-2026-8841")?.id || lcs[0]?.id || "",
    ),
    [steps, setSteps] = useState<any[]>([]),
    [busy, setBusy] = useState(false),
    [error, setError] = useState(""),
    [result, setResult] = useState<any>(null),
    [force, setForce] = useState(false);
  const navigate = useNavigate(),
    input = useRef<HTMLInputElement>(null);
  function select(list: FileList | null) {
    if (list) setFiles((old) => [...old, ...Array.from(list)]);
  }
  async function submit() {
    setBusy(true);
    setError("");
    setSteps([]);
    const form = new FormData();
    files.forEach((f) => form.append("files", f));
    form.append("source_lc_id", source);
    form.append("force_fallback", String(force));
    try {
      await stream(
        mode === "demo" ? "/demo-bundles/import" : "/presentations/upload",
        mode === "demo" ? { bundle_id: bundleId } : form,
        (e) => {
          if (e.event === "complete") {
            setResult(e);
            window.dispatchEvent(new Event("coastal-event"));
          } else if (e.event === "error") setError(e.message);
          else setSteps((s) => [...s, e]);
        },
      );
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className="modal-backdrop">
      <section
        className="modal"
        role="dialog"
        aria-modal="true"
        aria-label="Customer submission simulator"
      >
        <div className="card-head">
          <div>
            <span className="eyebrow">CUSTOMER PORTAL SIMULATOR</span>
            <h2>Simulate a customer submission.</h2>
          </div>
          <button
            className="icon-button"
            aria-label="Close upload"
            onClick={onClose}
            disabled={busy}
          >
            <X />
          </button>
        </div>
        <p>
          Customers submit documents through the trade portal. This demo control
          simulates a new submission to the analyst queue.
        </p>
        <p>
          Text-layer PDFs only · 20 MB combined cap · up to 7 standard documents
          for the pilot lane.
        </p>
        <div className="tabs" aria-label="Bundle source">
          <button
            className={mode === "upload" ? "active" : ""}
            disabled={busy || !!result}
            onClick={() => {
              setMode("upload");
              setError("");
            }}
          >
            Upload PDFs
          </button>
          <button
            className={mode === "demo" ? "active" : ""}
            disabled={busy || !!result}
            onClick={() => {
              setMode("demo");
              setError("");
            }}
          >
            Synthetic demo library
          </button>
        </div>
        {mode === "demo" ? (
          <>
            <ErrorBox error={demoError} />
            {!catalog && !demoError && <Loading />}
            {catalog && (
              <>
                <label>
                  Synthetic organization and scenario
                  <select
                    aria-label="Synthetic demo bundle"
                    value={bundleId}
                    disabled={busy || !!result}
                    onChange={(e) => setBundleId(e.target.value)}
                  >
                    {catalog.bundles.map((b) => (
                      <option key={b.id} value={b.id}>
                        {b.number}. {b.organization} — {b.scenario}
                      </option>
                    ))}
                  </select>
                </label>
                {!catalog.bundles.length && (
                  <Notice>
                    No synthetic bundles are available in your centre.
                  </Notice>
                )}
                {selectedBundle && (
                  <>
                    <Notice>
                      Synthetic demo · {selectedBundle.file_count} PDFs ·
                      presentation date {catalog.as_of_date}. Local diagnostic
                      pre-check; no external AI calls. LC terms use{" "}
                      {selectedBundle.source_lc_id}.
                    </Notice>
                    <div className="file-list">
                      {selectedBundle.files.map((name) => (
                        <div key={name}>
                          <FileText size={16} />
                          {name}
                        </div>
                      ))}
                    </div>
                  </>
                )}
              </>
            )}
          </>
        ) : (
          <>
            <label>
              LC terms from the read-only Trade Platform
              <select
                value={source}
                onChange={(e) => setSource(e.target.value)}
                disabled={busy || !!result}
              >
                {lcs.map((l) => (
                  <option key={l.id} value={l.id}>
                    {l.id} · {l.exporter}
                  </option>
                ))}
              </select>
            </label>
            <div
              className="drop-zone"
              role="button"
              tabIndex={0}
              onKeyDown={(e) => {
                if (e.key === "Enter" || e.key === " ") input.current?.click();
              }}
              onClick={() => !busy && input.current?.click()}
              onDragOver={(e) => e.preventDefault()}
              onDrop={(e) => {
                e.preventDefault();
                if (!busy) select(e.dataTransfer.files);
              }}
            >
              <Upload size={30} />
              <strong>Drop your PDF bundle here</strong>
              <span>or click to browse multiple documents</span>
              <input
                ref={input}
                type="file"
                accept=".pdf,.tif,.tiff"
                multiple
                hidden
                onChange={(e) => select(e.target.files)}
              />
            </div>
            <div className="file-list">
              {files.map((f, i) => (
                <div key={i}>
                  <FileText size={16} />
                  {f.name}
                  <small>{(f.size / 1024).toFixed(0)} KB</small>
                  <button
                    className="icon-button"
                    aria-label={"Remove " + f.name}
                    disabled={busy}
                    onClick={() =>
                      setFiles((fs) => fs.filter((_, j) => j !== i))
                    }
                  >
                    <X size={14} />
                  </button>
                </div>
              ))}
            </div>
            <label className="checkbox-row">
              <input
                type="checkbox"
                checked={force}
                onChange={(e) => setForce(e.target.checked)}
                disabled={busy}
              />
              Simulate Gemini outage (force Groq fallback)
            </label>
          </>
        )}
        <ErrorBox error={error} />
        {steps.length > 0 && <Trace steps={steps} />}{" "}
        {result ? (
          <>
            <Lane lane={result.lane} />
            {result.reason && <Notice>{result.reason}</Notice>}
            <button
              className="primary"
              onClick={() => {
                onClose();
                navigate("/workbench/" + result.lc_id);
              }}
            >
              Open presentation
            </button>
          </>
        ) : (
          <button
            className="primary"
            disabled={
              busy ||
              (mode === "demo"
                ? !selectedBundle || !!demoError
                : !files.length || !source)
            }
            onClick={submit}
          >
            {busy ? (
              <LoaderCircle className="spin" size={18} />
            ) : (
              <Activity size={18} />
            )}{" "}
            {busy ? "Running supervised pre-check…" : "Run assistive pre-check"}
          </button>
        )}
        <small className="muted">
          Extracted document text never changes the trusted LC terms.
        </small>
      </section>
    </div>
  );
}

function PDFViewer({
  doc,
  page,
  quote,
}: {
  doc: any;
  page: number;
  quote?: string;
}) {
  const canvas = useRef<HTMLCanvasElement>(null),
    [error, setError] = useState(""),
    [loading, setLoading] = useState(true),
    [size, setSize] = useState({ width: 595, height: 842 }),
    [boxes, setBoxes] = useState<any[]>([]);
  useEffect(() => {
    let cancelled = false;
    let task: any;
    let renderTask: any;
    const controller = new AbortController();
    setLoading(true);
    setError("");
    setBoxes([]);
    (async () => {
      try {
        // Fetch first so route/quote changes can abort cleanly before PDF.js starts.
        // Destroying PDF.js's streaming fetch mid-flight can orphan a worker rejection.
        const response = await fetch("/api/v1/documents/" + doc.id + "/pdf", {
          headers: { Authorization: "Bearer " + getToken() },
          signal: controller.signal,
        });
        if (!response.ok) throw new Error("Source PDF unavailable");
        const data = await response.arrayBuffer();
        if (cancelled) return;
        task = pdfjs.getDocument({ data: new Uint8Array(data) });
        const pdf = await task.promise;
        const p = await pdf.getPage(page);
        const viewport = p.getViewport({ scale: 1.25 });
        if (cancelled) return;
        setSize({ width: viewport.width, height: viewport.height });
        const c = canvas.current!;
        c.width = viewport.width;
        c.height = viewport.height;
        renderTask = p.render({ canvasContext: c.getContext("2d")!, viewport });
        await renderTask.promise;
        if (cancelled) return;
        const content = await p.getTextContent();
        if (quote) {
          const matches = content.items
            .filter(
              (i: any) => i.str && quote.includes(i.str) && i.str.length > 4,
            )
            .map((i: any) => {
              const tx = pdfjs.Util.transform(viewport.transform, i.transform);
              return {
                left: tx[4],
                top: tx[5] - Math.abs(tx[3]),
                width: i.width * viewport.scale,
                height: Math.abs(tx[3]) * 1.25,
              };
            });
          if (!cancelled) setBoxes(matches);
        }
        if (!cancelled) setLoading(false);
      } catch (e) {
        if (!cancelled) {
          setError(
            "PDF render failed. Indexed source lines remain available below.",
          );
          setLoading(false);
        }
      }
    })();
    return () => {
      cancelled = true;
      controller.abort();
      renderTask?.cancel();
      task?.destroy().catch(() => {});
    };
  }, [doc.id, page, quote]);
  return (
    <div className="pdf-viewer">
      <ErrorBox error={error} />
      {loading && <div className="pdf-loading">Rendering source page…</div>}
      <div
        className="pdf-sheet"
        style={{ aspectRatio: `${size.width}/${size.height}` }}
      >
        <canvas ref={canvas} />
        {boxes.map((b, i) => (
          <span
            key={i}
            className="quote-highlight"
            style={{
              left: `${(b.left / size.width) * 100}%`,
              top: `${(b.top / size.height) * 100}%`,
              width: `${(b.width / size.width) * 100}%`,
              height: `${(b.height / size.height) * 100}%`,
            }}
          />
        ))}
      </div>
    </div>
  );
}

export function Workbench({ user }: { user: User }) {
  const [feedbackFinding, setFeedbackFinding] = useState<any>(null);
  const [feedbackText, setFeedbackText] = useState("");
  const [feedbackSaved, setFeedbackSaved] = useState("");
  const [feedbackBusy, setFeedbackBusy] = useState(false);
  const navigate = useNavigate();
  const { lcId } = useParams(),
    [lc, setLc] = useState<any>(null),
    [error, setError] = useState(""),
    [docId, setDocId] = useState(""),
    [page, setPage] = useState(1),
    [selected, setSelected] = useState<any>(null),
    [active, setActive] = useState(0),
    [displayActive, setDisplayActive] = useState(0),
    [rmOpen, setRmOpen] = useState(false),
    [attest, setAttest] = useState(false),
    [notes, setNotes] = useState(""),
    [busy, setBusy] = useState(false),
    [dismiss, setDismiss] = useState(""),
    [dismissId, setDismissId] = useState("");
  const lastActivity = useRef(Date.now());
  const confirmedActive = useRef(0);
  const refresh = useCallback(async () => {
    try {
      const l = await api("/presentations/" + lcId);
      setLc(l);
      if (l.review_notes) setNotes(l.review_notes);
      setActive(l.active_review_seconds);
      confirmedActive.current = l.active_review_seconds;
      setDisplayActive((old) =>
        l.attested
          ? l.active_review_seconds
          : Math.max(
              l.active_review_seconds,
              Math.min(old, l.active_review_seconds + 5),
            ),
      );
      setDocId((old) =>
        old && l.documents.some((d: any) => d.id === old)
          ? old
          : l.documents[0]?.id || "",
      );
    } catch (e) {
      setError((e as Error).message);
    }
  }, [lcId]);
  useEffect(() => {
    setLc(null);
    setSelected(null);
    setPage(1);
    setNotes("");
    setActive(0);
    setDisplayActive(0);
    confirmedActive.current = 0;
    refresh();
  }, [refresh]);
  useEffect(() => {
    if (!lc || lc.id !== lcId || user.role !== "CHECKER" || lc.attested) return;
    let disposed = false;
    let pending = false;
    let synchronized = false;
    let lastTick = performance.now();
    lastActivity.current = Date.now();
    const touch = () => {
      lastActivity.current = Date.now();
    };
    const reviewing = () =>
      document.visibilityState === "visible" &&
      document.hasFocus() &&
      Date.now() - lastActivity.current < 15000;
    window.addEventListener("pointermove", touch);
    window.addEventListener("keydown", touch);
    window.addEventListener("scroll", touch, true);
    const heartbeat = async () => {
      if (!reviewing() || pending) return;
      pending = true;
      try {
        const r = await api("/presentations/" + lcId + "/heartbeat", {});
        if (disposed) return;
        confirmedActive.current = r.active_seconds;
        setActive(r.active_seconds);
        // The display may preview only the current five-second verification window.
        setDisplayActive((old) =>
          Math.max(r.active_seconds, Math.min(old, r.active_seconds + 5)),
        );
        synchronized = true;
      } catch (e) {
        if (!disposed) {
          synchronized = false;
          setDisplayActive(confirmedActive.current);
          setError((e as Error).message);
        }
      } finally {
        pending = false;
      }
    };
    // Establish the server baseline immediately, then retain the existing request cadence.
    void heartbeat();
    const t = setInterval(heartbeat, 5000);
    const clock = setInterval(() => {
      const now = performance.now();
      // Do not credit a delayed/background timer callback as uninterrupted review.
      if (synchronized && reviewing() && now - lastTick < 1500) {
        setDisplayActive((old) =>
          Math.min(old + 1, confirmedActive.current + 5),
        );
      }
      lastTick = now;
    }, 1000);
    return () => {
      disposed = true;
      clearInterval(t);
      clearInterval(clock);
      window.removeEventListener("pointermove", touch);
      window.removeEventListener("keydown", touch);
      window.removeEventListener("scroll", touch, true);
    };
  }, [lcId, user.role, lc?.id, lc?.attested]);
  async function review(f: any, status: string, reason = "") {
    setBusy(true);
    try {
      await api("/findings/" + f.id + "/review", { status, reason });
      setDismissId("");
      setDismiss("");
      await refresh();
      window.dispatchEvent(new Event("coastal-event"));
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  function focusFlag(f: any) {
    setSelected(f);
    const d = lc.documents.find((d: any) => d.name === f.doc_name);
    if (d) setDocId(d.id);
    setPage(f.page_number);
  }
  async function copy() {
    setBusy(true);
    setError("");
    try {
      let text = notes;
      if (!text) {
        const r = await api("/presentations/" + lcId + "/attest", {
          accepted: attest,
        });
        text = r.notes;
        setNotes(text);
        await refresh();
      }
      await navigator.clipboard.writeText(text);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  if (!lc)
    return (
      <>
        <ErrorBox error={error} />
        <Loading />
      </>
    );
  const doc = lc.documents.find((d: any) => d.id === docId),
    canReview = user.role === "CHECKER" && !lc.attested,
    pending = lc.findings.some((f: any) => f.status === "PENDING"),
    locked = !["FAST_TRACK_READY", "CITED_PRECHECK"].includes(lc.triage_lane);
  return (
    <>
      {user.role === "CHECKER" &&
        lc.findings.some((f: any) => f.status === "CONFIRMED") && (
          <button className="secondary" onClick={() => setRmOpen(true)}>
            Draft Early RM Discrepancy Alert
          </button>
        )}
      {rmOpen && (
        <div
          className="modal-backdrop"
          role="dialog"
          aria-modal="true"
          aria-label="Early RM Discrepancy Alert"
        >
          <Card className="rm-alert">
            <button className="secondary" onClick={() => setRmOpen(false)}>
              Close
            </button>
            <h2>Day-1 cure notice · RM draft</h2>
            <Badge tone="amber">
              Checker-Approved Copy Only • Zero Automated Exporter Email
            </Badge>
            <pre className="readonly-prompt" id="rm-draft">
              {`To: Relationship Manager\nSubject: Early document clarification — ${lc.id}\nLC expiry: ${lc.snapshot.expiry_date}\n\nPreliminary checker-confirmed observations; please coordinate timely clarification. This is not a final refusal or payment decision.\n\n` +
                lc.findings
                  .filter((f: any) => f.status === "CONFIRMED")
                  .map(
                    (f: any) =>
                      `${f.title}\nLC clause: ${f.lc_clause}\nDocument: ${f.doc_name}, page ${f.page_number}, line ${f.line_number}\nVerbatim: "${f.verbatim_quote}"`,
                  )
                  .join("\n\n")}
            </pre>
            <button
              className="primary"
              onClick={() =>
                navigator.clipboard.writeText(
                  document.getElementById("rm-draft")?.textContent || "",
                )
              }
            >
              Copy RM Alert Draft
            </button>
          </Card>
        </div>
      )}
      {user.role === "CRO" && (
        <div className="audit-banner">
          <ShieldAlert size={24} />
          <div>
            <strong>2nd-Line Risk &amp; QA Audit View</strong>
            <p>Read-Only Source, Citation &amp; Trace Inspection</p>
          </div>
        </div>
      )}
      <div className="page-heading compact">
        <div>
          <Link className="back-link" to="/queue">
            <ChevronLeft size={15} />
            Triage queue
          </Link>
          <h1>
            {lc.id}
            <Lane lane={lc.triage_lane} />
          </h1>
          <p>
            {lc.exporter} <span className="separator">|</span> Invoice{" "}
            {invoiceLabel(lc)} <span className="separator">|</span> LC limit{" "}
            {limitLabel(lc)} <span className="separator">|</span>
            {lc.documents.length}-document examination
          </p>
          <p className="muted">
            Invoice date {lc.document_summary?.invoice_date || "Not extracted"}{" "}
            · Shipped {lc.document_summary?.shipment_date || "Not extracted"} ·
            LC latest shipment {lc.snapshot.latest_shipment_date} · LC expiry{" "}
            {lc.snapshot.expiry_date}
          </p>
        </div>
        <Badge tone="blue">
          <LockKeyhole size={13} />
          Read-only Trade Platform
        </Badge>
      </div>
      <ErrorBox error={error} />
      {feedbackSaved && <Notice>{feedbackSaved}</Notice>}
      {feedbackFinding && (
        <div className="modal-backdrop">
          <section
            className="modal"
            role="dialog"
            aria-modal="true"
            aria-label="Report AI Issue"
          >
            <div className="card-head">
              <h2>Report AI Issue</h2>
              <button
                className="ghost"
                aria-label="Close AI issue"
                disabled={feedbackBusy}
                onClick={() => setFeedbackFinding(null)}
              >
                <X size={18} />
              </button>
            </div>
            <p>
              <strong>{feedbackFinding.title}</strong>
            </p>
            <p>
              {feedbackFinding.doc_name} · Page {feedbackFinding.page_number}
            </p>
            <blockquote>{feedbackFinding.verbatim_quote}</blockquote>
            <p>LC clause: {feedbackFinding.lc_clause}</p>
            <label>
              Explain the issue
              <textarea
                aria-label="AI issue explanation"
                value={feedbackText}
                maxLength={2000}
                onChange={(e) => setFeedbackText(e.target.value)}
                placeholder="Describe what the AI got wrong and how the cited evidence supports your correction."
              />
            </label>
            <p className="muted">
              Saved for CRO review. Reporting does not change the finding
              decision or active prompt.
            </p>
            <button
              className="secondary"
              disabled={feedbackBusy || feedbackText.trim().length < 10}
              onClick={async () => {
                setFeedbackBusy(true);
                try {
                  await api("/findings/" + feedbackFinding.id + "/feedback", {
                    explanation: feedbackText,
                  });
                  setFeedbackFinding(null);
                  setFeedbackText("");
                  setFeedbackSaved("AI issue recorded for CRO review.");
                } catch (e) {
                  setError((e as Error).message);
                } finally {
                  setFeedbackBusy(false);
                }
              }}
            >
              {feedbackBusy ? "Saving…" : "Submit AI Issue"}
            </button>
          </section>
        </div>
      )}
      {lc.snapshot.source_refresh && (
        <Notice>
          Submitted documents updated. Amounts and dates reflect the current
          PDFs. Earlier analysis and review decisions remain in audit history;
          the revised documents require a fresh review.
        </Notice>
      )}
      {lc.snapshot.synthetic_demo && (
        <Notice>
          {lc.snapshot.synthetic_demo.preloaded_submission &&
            "Previously submitted customer case · "}
          Synthetic demo replay · presentation date{" "}
          {lc.snapshot.synthetic_demo.as_of_date}.{" "}
          {lc.snapshot.ai_mode === "LIVE"
            ? "AI-assisted pre-check"
            : lc.snapshot.requested_analysis === "SYNTHETIC_AI"
              ? "AI run incomplete · manual verification required"
              : "Local diagnostic pre-check"}
          ; human examination remains required.
        </Notice>
      )}
      <div className="workbench-layout">
        <div className="evidence-column">
          {lc.snapshot.synthetic_demo && (
            <SyntheticAnalysis
              user={user}
              bundleId={lc.snapshot.synthetic_demo.bundle_id}
              onComplete={(id) => navigate(`/workbench/${id}`)}
            />
          )}
          {lc.snapshot.routing_reason && (
            <Notice>{lc.snapshot.routing_reason}</Notice>
          )}
          <EvidenceReview
            report={lc.evidence}
            onCitation={(citation, expected) => {
              focusFlag({
                ...citation,
                lc_clause: expected,
                article: "Source field comparison",
              });
              requestAnimationFrame(() =>
                document
                  .querySelector(".comparator")
                  ?.scrollIntoView({ behavior: "smooth", block: "start" }),
              );
            }}
          />
          <Card className="comparator">
            <div className="card-head">
              <h2>
                <FileText size={19} />
                Source document comparator
              </h2>
              <Badge>{lc.snapshot.ai_mode}</Badge>
            </div>
            <div className="doc-tabs">
              {lc.documents.map((d: any) => (
                <button
                  key={d.id}
                  className={docId === d.id ? "active" : ""}
                  onClick={() => {
                    setDocId(d.id);
                    setPage(1);
                    setSelected(null);
                  }}
                >
                  {d.doc_type}
                </button>
              ))}
            </div>
            {selected && (
              <div className="clause-diff">
                <div>
                  <small>LC CLAUSE · {selected.article}</small>
                  <p>{selected.lc_clause}</p>
                </div>
                <div>
                  <small>
                    VERBATIM EVIDENCE · PAGE {selected.page_number} / LINE{" "}
                    {selected.line_number}
                  </small>
                  <p>“{selected.verbatim_quote}”</p>
                </div>
              </div>
            )}
            {doc ? (
              <>
                <div className="pdf-toolbar">
                  <span>
                    <FileText size={14} />
                    {doc.name}
                  </span>
                  <div>
                    <button
                      aria-label="Previous PDF page"
                      disabled={page <= 1}
                      onClick={() => setPage((p) => p - 1)}
                    >
                      <ChevronLeft size={16} />
                    </button>
                    <span>
                      Page {page} of {doc.pages.length}
                    </span>
                    <button
                      aria-label="Next PDF page"
                      disabled={page >= doc.pages.length}
                      onClick={() => setPage((p) => p + 1)}
                    >
                      <ChevronRight size={16} />
                    </button>
                  </div>
                </div>
                <PDFViewer
                  doc={doc}
                  page={page}
                  quote={
                    selected?.doc_name === doc.name
                      ? selected.verbatim_quote
                      : undefined
                  }
                />
                <details className="indexed-lines">
                  <summary>
                    Indexed source text · exact page and line numbers
                  </summary>
                  {doc.pages[page - 1]?.lines.map((line: string, i: number) => (
                    <div
                      key={i}
                      className={
                        selected?.verbatim_quote === line ? "highlighted" : ""
                      }
                    >
                      <span>{i + 1}</span>
                      <code>{line}</code>
                    </div>
                  ))}
                </details>
              </>
            ) : (
              <Notice>
                No source PDFs were accepted. This presentation requires manual
                intake.
              </Notice>
            )}
          </Card>
          <Card>
            <div className="card-head">
              <h2>
                <Quote size={18} />
                Cited observations
              </h2>
              <Badge tone="amber">{lc.findings.length} flags</Badge>
            </div>
            {!lc.findings.length ? (
              <div className="zero-flags">
                <CheckCheck size={24} />
                <div>
                  <h3>
                    {lc.triage_lane === "FAST_TRACK_READY"
                      ? "0 Top-5 Flags • Fast-Track Ready"
                      : "No retained Top-5 flags"}
                  </h3>
                  <p>
                    {locked
                      ? "Review the routing hold and evidence gaps before proceeding."
                      : "Local structured checks found no Top-5 conflicts. Inspect the full document set."}
                  </p>
                </div>
              </div>
            ) : (
              lc.findings.map((f: any) => (
                <div
                  className={
                    "finding " + (selected?.id === f.id ? "selected" : "")
                  }
                  key={f.id}
                >
                  <button
                    className="finding-title"
                    onClick={() => focusFlag(f)}
                  >
                    <span className="finding-marker">
                      <Quote size={16} />
                    </span>
                    <div>
                      <h3>{f.title}</h3>
                      <small>
                        {f.article} · {f.doc_name} · p{f.page_number}:
                        {f.line_number}
                      </small>
                    </div>
                    <Badge tone={f.status === "PENDING" ? "amber" : "blue"}>
                      {f.status}
                    </Badge>
                  </button>
                  <blockquote onClick={() => focusFlag(f)}>
                    “{f.verbatim_quote}”
                  </blockquote>
                  <div className="finding-actions">
                    {user.role === "CHECKER" && (
                      <>
                        <button
                          className="secondary"
                          disabled={!canReview || busy}
                          onClick={() => review(f, "CONFIRMED")}
                        >
                          <Check size={14} />
                          Confirm observation
                        </button>
                        <button
                          className="ghost"
                          disabled={!canReview || busy}
                          onClick={() =>
                            setDismissId(dismissId === f.id ? "" : f.id)
                          }
                        >
                          Dismiss with reason
                        </button>
                        <button
                          className="text-button"
                          onClick={() => {
                            setFeedbackFinding(f);
                            setFeedbackText("");
                            setFeedbackSaved("");
                          }}
                        >
                          Report AI Issue
                        </button>
                      </>
                    )}
                    <button
                      className="text-button"
                      onClick={() => focusFlag(f)}
                    >
                      View source
                    </button>
                  </div>
                  {dismissId === f.id && (
                    <div className="dismiss-form">
                      <textarea
                        placeholder="Explain why the evidence does not support this flag…"
                        aria-label="Dismissal reason"
                        value={dismiss}
                        onChange={(e) => setDismiss(e.target.value)}
                      />
                      <button
                        className="secondary"
                        disabled={dismiss.trim().length < 10 || busy}
                        onClick={() => review(f, "DISMISSED", dismiss)}
                      >
                        Record dismissal
                      </button>
                    </div>
                  )}
                </div>
              ))
            )}
          </Card>
        </div>
        <aside className="review-column">
          <Copilot context="workbench" lcId={lcId} embedded />
          {user.role === "CHECKER" ? (
            <Card className="review-gate">
              <div className="card-head">
                <h3>
                  <Clock3 size={18} />
                  Human review gate
                </h3>
                <Badge tone="blue">CDCS</Badge>
              </div>
              <div className="review-timer">
                {Math.floor(displayActive / 60)
                  .toString()
                  .padStart(2, "0")}
                :{(displayActive % 60).toString().padStart(2, "0")}
                <span>/ 03:00 minimum</span>
              </div>
              <div className="progress">
                <span
                  style={{
                    width: Math.min((displayActive / 180) * 100, 100) + "%",
                  }}
                />
              </div>
              <p>
                Active, focused source review only. The server verifies review
                time.
              </p>
              {displayActive >= 180 && active < 180 && (
                <small className="muted" role="status">
                  Confirming review time with the server…
                </small>
              )}
              <label className="checkbox-row">
                <input
                  type="checkbox"
                  checked={attest}
                  onChange={(e) => setAttest(e.target.checked)}
                  disabled={!canReview}
                />
                <span>
                  I am a qualified CDCS checker. I have examined the evidence
                  and retain responsibility for the final legal decision.
                </span>
              </label>
              <button
                className="primary"
                disabled={
                  busy ||
                  user.role !== "CHECKER" ||
                  (!notes &&
                    (!canReview ||
                      active < 180 ||
                      !attest ||
                      pending ||
                      locked))
                }
                onClick={copy}
              >
                <Copy size={16} />
                {notes
                  ? "Copy cited notes again"
                  : "Attest & copy notes for Trade UI"}
              </button>
              {locked && (
                <Notice>
                  Routing hold: a separate authorized manual review is required.
                </Notice>
              )}
              {lc.attested && (
                <Badge tone="blue">Attestation archived · review sealed</Badge>
              )}
              {notes && (
                <textarea
                  readOnly
                  value={notes}
                  aria-label="Cited notes for Trade Platform UI"
                />
              )}
              <small className="muted">
                Copy only · no Trade Platform writes · no SWIFT access
              </small>
            </Card>
          ) : (
            lc.attested && (
              <Card>
                <h3>Sealed review notes</h3>
                <pre className="readonly-prompt">{notes}</pre>
              </Card>
            )
          )}
          <details className="card trace-card">
            <summary>
              <Activity size={17} />
              Supervised pipeline trace
            </summary>
            <Trace steps={lc.trace} />
          </details>
          {lc.sanctions.some((s: any) => s.potential_hit) && (
            <Card className="sanctions-lock">
              <ShieldAlert size={24} />
              <h3>Financial Crime hold</h3>
              <p>
                Potential vessel match. Fast-Track is locked. Every clearance
                remains with a Financial Crime analyst.
              </p>
              {lc.sanctions.map((s: any) => (
                <small key={s.id}>{s.reference_id}</small>
              ))}
            </Card>
          )}
          {lc.snapshot.evidence_gaps?.length > 0 && (
            <Card>
              <h3>Evidence gaps</h3>
              {lc.snapshot.evidence_gaps.map((g: string, i: number) => (
                <p key={i}>{g}</p>
              ))}
            </Card>
          )}
        </aside>
      </div>
    </>
  );
}
