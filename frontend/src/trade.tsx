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
export function Queue() {
  const [lcs, setLcs] = useState<any[]>([]),
    [loading, setLoading] = useState(true),
    [error, setError] = useState(""),
    [lane, setLane] = useState("ALL"),
    [query, setQuery] = useState(""),
    [upload, setUpload] = useState(false),
    [sort, setSort] = useState("expiry");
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
  return (
    <>
      <div className="page-heading">
        <div>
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
            Surface the evidence. Move clean digital bundles forward. Keep
            people in control.
          </p>
        </div>
        <button className="primary" onClick={() => setUpload(true)}>
          <Plus size={17} />
          Upload digital bundle
        </button>
      </div>
      <div className="pilot-banner">
        <span>
          <Zap size={16} />
          <strong>The 2 PM hold is waived.</strong> Digital portal bundles move
          into triage throughout the day.
        </span>
        <Badge tone="blue">COO-authorized pilot</Badge>
      </div>
      <ErrorBox error={error} />
      <div className="kpi-grid">
        <Kpi
          title="Fast-Track Ready"
          value={count("FAST_TRACK_READY")}
          sub="0 Top-5 flags · human review required"
          tone="teal"
          icon={<Zap size={22} />}
        />
        <Kpi
          title="Cited Pre-Check"
          value={count("CITED_PRECHECK")}
          sub="Source quotes ready for your review"
          tone="amber"
          icon={<Quote size={22} />}
        />
        <Kpi
          title="Sanctions Hold"
          value={count("SANCTIONS_LOCKED")}
          sub="Locked for Financial Crime review"
          tone="rose"
          icon={<ShieldAlert size={22} />}
        />
        <Kpi
          title="Target Turnaround"
          value={
            <>
              1<span className="unit"> day</span>
            </>
          }
          sub="Pilot goal · 4 working days baseline"
          icon={<Clock3 size={22} />}
        />
      </div>
      <div className="section-heading">
        <div>
          <h2>
            Your intraday worklist{" "}
            <span className="count-label">{lcs.length}</span>
          </h2>
          <p>Centre-scoped presentations · legacy auto-check muted</p>
        </div>
        <div className="search">
          <Search size={16} />
          <input
            placeholder="Search exporter or LC…"
            aria-label="Search presentations"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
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
          ].map(([v, l]) => (
            <button
              key={v}
              className={lane === v ? "active" : ""}
              onClick={() => setLane(v)}
            >
              {l}
              <span>{v === "ALL" ? lcs.length : count(v)}</span>
            </button>
          ))}
        </div>
        <select
          aria-label="Sort presentations"
          value={sort}
          onChange={(e) => setSort(e.target.value)}
        >
          <option value="expiry">Expiring first</option>
          <option value="newest">Newest first</option>
        </select>
      </div>
      {loading ? (
        <Loading />
      ) : (
        <div className="lc-list">
          {filtered.map((lc, i) => (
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
                <Link to={"/workbench/" + lc.id}>
                  {lc.id}
                  <span className="small-dot" />
                </Link>
                <h3>{lc.exporter}</h3>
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
              </div>
              <div className="lc-details">
                <div className="lc-amount">
                  {new Intl.NumberFormat("en-US", {
                    style: "currency",
                    currency: lc.currency,
                    maximumFractionDigits: 0,
                  }).format(Number(lc.amount))}
                  <small>{lc.currency}</small>
                  <Badge>
                    <FileText size={12} />
                    Digital PDF bundle
                  </Badge>
                </div>
                <Lane lane={lc.triage_lane} />
                <small className="muted">
                  {lc.flag_count ? `${lc.flag_count} cited findings · ` : ""}
                  Expiry {lc.snapshot.expiry_date} · {lc.snapshot.ai_mode}
                </small>
              </div>
              <Link
                className={
                  "button " +
                  (lc.triage_lane === "FAST_TRACK_READY"
                    ? "primary"
                    : "secondary")
                }
                to={"/workbench/" + lc.id}
              >
                {lc.triage_lane === "SANCTIONS_LOCKED" ? (
                  <LockKeyhole size={15} />
                ) : (
                  <ScanLine size={15} />
                )}
                Open workbench
              </Link>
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
      <div className="queue-footnote">
        <ShieldAlert size={15} />
        Fast-Track is a queue priority. All presentations require qualified
        human examination.
      </div>
      <Copilot context="queue" />
      {upload && (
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

function UploadModal({ lcs, onClose }: { lcs: any[]; onClose: () => void }) {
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
      await stream("/presentations/upload", form, (e) => {
        if (e.event === "complete") {
          setResult(e);
          window.dispatchEvent(new Event("coastal-event"));
        } else if (e.event === "error") setError(e.message);
        else setSteps((s) => [...s, e]);
      });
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
        aria-label="Upload digital LC bundle"
      >
        <div className="card-head">
          <div>
            <span className="eyebrow">DIGITAL PORTAL INTAKE</span>
            <h2>Bring the evidence together.</h2>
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
          Text-layer PDFs only · 20 MB combined cap · up to 7 standard documents
          for the pilot lane.
        </p>
        <label>
          LC terms from the read-only Trade Platform
          <select
            value={source}
            onChange={(e) => setSource(e.target.value)}
            disabled={busy}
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
                onClick={() => setFiles((fs) => fs.filter((_, j) => j !== i))}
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
            disabled={busy || !files.length || !source}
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
  const { lcId } = useParams(),
    [lc, setLc] = useState<any>(null),
    [error, setError] = useState(""),
    [docId, setDocId] = useState(""),
    [page, setPage] = useState(1),
    [selected, setSelected] = useState<any>(null),
    [active, setActive] = useState(0),
    [attest, setAttest] = useState(false),
    [notes, setNotes] = useState(""),
    [busy, setBusy] = useState(false),
    [dismiss, setDismiss] = useState(""),
    [dismissId, setDismissId] = useState("");
  const lastActivity = useRef(Date.now());
  const refresh = useCallback(async () => {
    try {
      const l = await api("/presentations/" + lcId);
      setLc(l);
      if (l.review_notes) setNotes(l.review_notes);
      setActive(l.active_review_seconds);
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
    refresh();
  }, [refresh]);
  useEffect(() => {
    const touch = () => {
      lastActivity.current = Date.now();
    };
    window.addEventListener("pointermove", touch);
    window.addEventListener("keydown", touch);
    window.addEventListener("scroll", touch, true);
    const t = setInterval(() => {
      if (
        user.role === "CHECKER" &&
        document.visibilityState === "visible" &&
        document.hasFocus() &&
        Date.now() - lastActivity.current < 15000
      )
        api("/presentations/" + lcId + "/heartbeat", {})
          .then((r) => setActive(r.active_seconds))
          .catch((e) => setError(e.message));
    }, 5000);
    return () => {
      clearInterval(t);
      window.removeEventListener("pointermove", touch);
      window.removeEventListener("keydown", touch);
      window.removeEventListener("scroll", touch, true);
    };
  }, [lcId, user.role]);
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
            {lc.exporter} <span className="separator">|</span> {lc.currency}{" "}
            {Number(lc.amount).toLocaleString()}{" "}
            <span className="separator">|</span>7-document examination
          </p>
        </div>
        <Badge tone="blue">
          <LockKeyhole size={13} />
          Read-only Trade Platform
        </Badge>
      </div>
      <ErrorBox error={error} />
      <div className="workbench-layout">
        <div className="evidence-column">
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
          <Card className="review-gate">
            <div className="card-head">
              <h3>
                <Clock3 size={18} />
                Human review gate
              </h3>
              <Badge tone="blue">CDCS</Badge>
            </div>
            <div className="review-timer">
              {Math.floor(active / 60)
                .toString()
                .padStart(2, "0")}
              :{(active % 60).toString().padStart(2, "0")}
              <span>/ 03:00 minimum</span>
            </div>
            <div className="progress">
              <span
                style={{ width: Math.min((active / 180) * 100, 100) + "%" }}
              />
            </div>
            <p>
              Active, focused source review only. The server verifies review
              time.
            </p>
            <label className="checkbox-row">
              <input
                type="checkbox"
                checked={attest}
                onChange={(e) => setAttest(e.target.checked)}
                disabled={!canReview}
              />
              <span>
                I am a qualified CDCS checker. I have examined the evidence and
                retain responsibility for the final legal decision.
              </span>
            </label>
            <button
              className="primary"
              disabled={
                busy ||
                user.role !== "CHECKER" ||
                (!notes &&
                  (!canReview || active < 180 || !attest || pending || locked))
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
