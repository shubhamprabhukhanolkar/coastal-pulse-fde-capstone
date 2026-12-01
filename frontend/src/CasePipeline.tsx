import { PipelineDiagram } from "./PipelineDiagram";
import { playPipelineCue } from "./InterfaceSounds";
import { useEffect, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { usePrefersReducedMotion } from "./usePrefersReducedMotion";
import {
  Check,
  Coins,
  FileText,
  ChevronDown,
  LoaderCircle,
  Play,
} from "lucide-react";
import { api, stream, User } from "./api";
import { Badge, Card, ErrorBox } from "./components";

const nodes = [
  {
    id: "IntakeSandboxGate",
    title: "PDF safety gate",
    step: 1,
    detail:
      "Text-layer PDFs, combined payload ceiling, injection and active-content scan; SHA-256 evidence references.",
  },
  {
    id: "CitedFieldExtractionAgent",
    title: "Cited field extraction",
    step: 2,
    detail:
      "Source-linked fields are checked against their exact document references; invalid AI extraction gets one correction.",
  },
  {
    id: "DeterministicUCP600Engine",
    title: "Dates & amount rules",
    step: 3,
    detail:
      "Exact trusted dates, presentation period, expiry, currency and available-credit arithmetic.",
  },
  {
    id: "SanctionsPreScreenService",
    title: "Independent sanctions",
    step: 3,
    detail:
      "Local sanctions screening runs independently from semantic conclusions. Potential hits cannot be automatically cleared.",
  },
  {
    id: "ExtractorCrossDocAgent",
    title: "Semantic comparison",
    step: 4,
    detail:
      "Meaning, goods and endorsement checks use the governed Gemini/Groq gateway and trusted LC comparison basis.",
  },
  {
    id: "SemanticEvidenceCritic",
    title: "Independent AI critic",
    step: 5,
    detail:
      "A separate semantic review checks candidate materiality and evidence entailment. Unsupported candidates are withheld.",
  },
  {
    id: "CritiqueAgent",
    title: "Mandatory source critic",
    step: 6,
    detail:
      "Exact-source validation, harmless name-noise suppression and rejection of autonomous legal-verdict language.",
  },
  {
    id: "TriageRouter",
    title: "Evidence-led triage",
    step: 7,
    detail:
      "Sanctions, scope, missing evidence and budget gates determine the lane. Human final authority remains mandatory.",
  },
  {
    id: "AuditArchive",
    title: "Signed execution archive",
    step: 8,
    detail:
      "Committed execution evidence is signed and retained under the eight-year policy. This run does not attest a customer case.",
  },
];
const amount = (n: number | string) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 4,
  }).format(Number(n));
const actionFor: Record<string, string[]> = {
  CitedFieldExtractionAgent: ["synthetic_fields"],
  ExtractorCrossDocAgent: ["synthetic_semantics", "cross_document_precheck"],
  SemanticEvidenceCritic: ["synthetic_critic"],
};

export function CasePipeline({ user }: { user: User }) {
  const [cases, setCases] = useState<any[]>([]),
    [selected, setSelected] = useState(""),
    [events, setEvents] = useState<any[]>([]);
  const [busy, setBusy] = useState(false),
    [error, setError] = useState(""),
    [result, setResult] = useState<any>(null),
    [runId, setRunId] = useState("");
  const mounted = useRef(true);
  useEffect(() => {
    mounted.current = true;
    return () => {
      mounted.current = false;
    };
  }, []);
  const heard = useRef(new Set<string>());
  const [focus, setFocus] = useState("IntakeSandboxGate");
  const graph = useRef<HTMLDivElement>(null),
    reduced = usePrefersReducedMotion();
  useEffect(() => {
    let active = true;
    api("/executive-pipeline/cases")
      .then((d) => {
        if (active) {
          setCases(d.cases);
          if (d.latest_run_id) setRunId(d.latest_run_id);
        }
      })
      .catch((e) => {
        if (active) setError(e.message);
      });
    return () => {
      active = false;
    };
  }, []);
  useEffect(() => {
    if (!runId) return;
    let active = true;
    let timer: number;
    const poll = async () => {
      try {
        const d = await api("/executive-pipeline/runs/" + runId);
        if (!active) return;
        setSelected((previous) => previous || d.bundle_id);
        if (d.status === "RUNNING") {
          setBusy(true);
          timer = window.setTimeout(poll, 2500);
        } else {
          setResult(d);
          setBusy(false);
          setEvents((old) => (old.length ? old : d.trace));
          if (d.status === "FAILED")
            setError(
              "Execution interrupted. Review the saved run before trying again.",
            );
        }
      } catch (e) {
        if (active) setError((e as Error).message);
      }
    };
    void poll();
    return () => {
      active = false;
      window.clearTimeout(timer);
    };
  }, [runId]);
  const last: Record<string, any> = {};
  events.forEach((e) => {
    if (e.agent) last[e.agent] = e;
  });
  if (result) {
    last.AuditArchive = {
      status: result.status === "FAILED" ? "BLOCKED" : "DONE",
      message: "Execution evidence committed",
    };
    if (!last.OrchestratorSupervisor)
      last.OrchestratorSupervisor = { status: "DONE" };
  }
  const status = (id: string) =>
    last[id]?.status || (result ? "SKIPPED" : "WAITING");
  const details = nodes.find((n) => n.id === focus)!;
  const selectedCase = cases.find((c) => c.id === selected);
  const costs = (result?.costs || []).filter((c: any) =>
    actionFor[focus]?.includes(c.action),
  );
  const known = costs.filter((c: any) => c.status !== "FAILED_USAGE_UNKNOWN");
  async function run() {
    setError("");
    setResult(null);
    setEvents([]);
    setRunId("");
    setBusy(true);
    setFocus("IntakeSandboxGate");
    heard.current.clear();
    playPipelineCue("start");
    try {
      await stream(
        "/executive-pipeline/run",
        { bundle_id: selected },
        (e) => {
          if (!mounted.current) return;
          if (e.run_id || e.lc_id) setRunId(e.run_id || e.lc_id);
          if (e.agent) {
            setEvents((old) => [...old, e]);
            const key = e.agent + ":" + e.status;
            if (
              nodes.some((n) => n.id === e.agent) &&
              !heard.current.has(key)
            ) {
              heard.current.add(key);
              if (e.status === "RUNNING") playPipelineCue("stage");
              if (
                e.status === "DONE" &&
                ["SemanticEvidenceCritic", "CritiqueAgent"].includes(e.agent)
              )
                playPipelineCue("critic");
              if (e.status === "BLOCKED") playPipelineCue("blocked");
              if (e.status === "RETRY") playPipelineCue("retry");
            }
            if (e.status === "RUNNING" && nodes.some((n) => n.id === e.agent))
              setFocus(e.agent);
          }
          if (e.event === "complete") {
            playPipelineCue(e.result?.mode === "LIVE" ? "complete" : "blocked");
            setResult(e.result);
            setBusy(false);
          }
          if (e.event === "error") {
            playPipelineCue("blocked");
            setError(e.message);
            setBusy(false);
          }
        },
        { sound: false },
      );
    } catch (e) {
      if (!mounted.current) return;
      playPipelineCue("blocked");
      setError((e as Error).message);
      setBusy(false);
    }
  }
  return (
    <div className="execution-page">
      <div className="page-heading">
        <div>
          <span className="eyebrow">{user.role} / CASE PIPELINE</span>
          <h1>From documents to cited evidence.</h1>
          <p>
            Select a synthetic presentation and run the supervised AI workflow.
          </p>
        </div>
        <Badge tone="blue">
          {user.role === "CFO"
            ? "COST & HANDOFFS"
            : user.role === "CISO"
              ? "SECURITY & BOUNDARIES"
              : "CONTROL & EVIDENCE"}
        </Badge>
      </div>
      <ErrorBox error={error} />
      <Card className="execution-selector execution-toolbar">
        <div className="execution-select-field">
          <span className="execution-select-icon">
            <FileText size={18} />
          </span>
          <label htmlFor="pipeline-case-select">
            SYNTHETIC PRESENTATION
            <span className="execution-select-wrap">
              <select
                id="pipeline-case-select"
                aria-label="Select synthetic case"
                value={selected}
                disabled={busy || !cases.length}
                onChange={(e) => {
                  setSelected(e.target.value);
                  setRunId("");
                  setResult(null);
                  setEvents([]);
                  setError("");
                  setFocus("IntakeSandboxGate");
                }}
              >
                <option value="">Choose a case</option>
                {cases.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.number}. {c.organization} - {c.scenario}
                  </option>
                ))}
              </select>
              <ChevronDown size={14} />
            </span>
          </label>
        </div>
        <div className="execution-toolbar-meta">
          <strong>
            {selectedCase
              ? selectedCase.file_count + " PDFs"
              : cases.length + " cases"}
          </strong>
          <small>
            {busy
              ? "Live execution"
              : result
                ? "Latest result loaded"
                : "Ready when you are"}
          </small>
        </div>
        <button
          className="primary execution-run-button"
          disabled={!selected || busy}
          onClick={run}
        >
          {busy ? (
            <LoaderCircle className="spin" size={17} />
          ) : (
            <Play size={16} />
          )}{" "}
          {busy ? "Running" : "Run"}
        </button>
        {result && (
          <Badge tone={result.mode === "LIVE" ? "teal" : "amber"}>
            {result.mode} &middot; {result.lane.replaceAll("_", " ")}
          </Badge>
        )}
      </Card>
      <div ref={graph} className="execution-workspace">
        <Card className="execution-topology">
          <PipelineDiagram
            nodes={nodes}
            status={status}
            focus={focus}
            onFocus={setFocus}
            busy={busy}
            lane={result?.lane}
          />
        </Card>
        <Card className="execution-inspector">
          <AnimatePresence mode="wait" initial={false}>
            <motion.div
              key={focus}
              initial={{ opacity: 0, y: reduced ? 0 : 8 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0 }}
              transition={{ duration: reduced ? 0 : 0.16 }}
            >
              <Badge tone="blue">
                {user.role === "CFO"
                  ? "AGENT PARTICIPATION"
                  : "CONTROL AT THIS STEP"}
              </Badge>
              <h2>{details.title}</h2>
              <p>{details.detail}</p>
              <div className="execution-observation">
                <Badge>{status(focus)}</Badge>
                <p>
                  {last[focus]?.message ||
                    "The stage will report here when it executes."}
                </p>
              </div>
              {user.role === "CFO" && (
                <>
                  <h3>
                    <Coins size={16} /> Recorded model usage
                  </h3>
                  {result ? (
                    <>
                      <strong className="execution-cost">
                        {costs.some(
                          (c: any) => c.status === "FAILED_USAGE_UNKNOWN",
                        )
                          ? "Usage unknown"
                          : amount(
                              known.reduce(
                                (n: number, c: any) => n + Number(c.inr),
                                0,
                              ),
                            )}
                      </strong>
                      <div className="execution-tokens">
                        {[
                          ["Input", "input"],
                          ["Cached input", "cached"],
                          ["Visible output", "output"],
                          ["Reasoning", "reasoning"],
                        ].map(([label, key]) => (
                          <div key={key}>
                            <span>{label}</span>
                            <strong>
                              {known
                                .reduce((n: number, c: any) => n + c[key], 0)
                                .toLocaleString()}
                            </strong>
                          </div>
                        ))}
                      </div>
                      <small>
                        {costs.length} recorded calls &middot;{" "}
                        {costs.filter((c: any) => c.fallback).length} fallback
                      </small>
                      <p className="muted">
                        {[...new Set(costs.map((c: any) => c.model))].join(
                          ", ",
                        ) || "Local stage; no provider call recorded"}
                      </p>
                    </>
                  ) : (
                    <p className="muted">
                      Usage appears after the run commits its provider ledger.
                    </p>
                  )}
                </>
              )}
            </motion.div>
          </AnimatePresence>
        </Card>
      </div>
      {result && (
        <Card className="execution-result">
          <div>
            <Check size={22} />
            <h2>Execution result</h2>
            <Badge tone="amber">{result.finding_count} findings</Badge>
            <Badge>{result.document_count} PDFs processed</Badge>
            {user.role === "CFO" && (
              <Badge>Known AI spend {amount(result.known_cost_inr)}</Badge>
            )}
          </div>
          <p>
            The source presentation is unchanged. This isolated execution has no
            human attestation.
          </p>
          {result.evidence_gaps?.map((gap: string) => (
            <p key={gap} className="muted">
              {gap}
            </p>
          ))}
          {result.findings?.map((f: any, i: number) => (
            <details key={i}>
              <summary>{f.title}</summary>
              <p>LC clause: {f.clause}</p>
              <blockquote>
                {f.quote}
                <cite>{f.document}</cite>
              </blockquote>
            </details>
          ))}
        </Card>
      )}
      {events.length > 0 && (
        <details className="execution-log">
          <summary>Execution events &middot; {events.length}</summary>
          <ol>
            {events.map((e, i) => (
              <li key={i}>
                <strong>{e.agent}</strong>
                <Badge>{e.status}</Badge>
                <span>{e.message}</span>
              </li>
            ))}
          </ol>
        </details>
      )}
    </div>
  );
}
