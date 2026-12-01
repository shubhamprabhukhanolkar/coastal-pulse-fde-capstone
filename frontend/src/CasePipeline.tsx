import { useEffect, useRef, useState } from "react";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";
import {
  Activity,
  ArrowDown,
  Check,
  Coins,
  FileText,
  GitBranch,
  LoaderCircle,
  Network,
  Play,
  ShieldCheck,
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
  const [focus, setFocus] = useState("IntakeSandboxGate");
  const graph = useRef<HTMLDivElement>(null),
    reduced = useReducedMotion();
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
    window.setTimeout(
      () =>
        graph.current?.scrollIntoView({
          behavior: reduced ? "auto" : "smooth",
          block: "start",
        }),
      60,
    );
    try {
      await stream("/executive-pipeline/run", { bundle_id: selected }, (e) => {
        if (e.run_id || e.lc_id) setRunId(e.run_id || e.lc_id);
        if (e.agent) {
          setEvents((old) => [...old, e]);
          if (e.status === "RUNNING" && nodes.some((n) => n.id === e.agent))
            setFocus(e.agent);
        }
        if (e.event === "complete") {
          setResult(e.result);
          setBusy(false);
        }
        if (e.event === "error") {
          setError(e.message);
          setBusy(false);
        }
      });
    } catch (e) {
      setError((e as Error).message);
      setBusy(false);
    }
  }
  return (
    <div className="execution-page">
      <div className="page-heading">
        <div>
          <span className="eyebrow">{user.role} / CASE PIPELINE</span>
          <h1>One case. Every agent in motion.</h1>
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
      <Card className="execution-selector">
        <details open={!busy && !result}>
          <summary>
            <FileText size={18} /> Select a case{" "}
            <span>
              {selectedCase?.organization ||
                `${cases.length} synthetic bundles`}
            </span>
          </summary>
          <fieldset disabled={busy}>
            <legend className="sr-only">Synthetic case selection</legend>
            <div className="execution-cases">
              {cases.map((c) => (
                <label key={c.id} className={selected === c.id ? "chosen" : ""}>
                  <input
                    type="radio"
                    name="pipeline-case"
                    value={c.id}
                    checked={selected === c.id}
                    onChange={() => {
                      setSelected(c.id);
                      setRunId("");
                      setResult(null);
                      setEvents([]);
                      setError("");
                    }}
                  />
                  <span>
                    <strong>
                      {c.number}. {c.organization}
                    </strong>
                    <small>{c.scenario}</small>
                  </span>
                </label>
              ))}
            </div>
          </fieldset>
        </details>
        <div className="execution-start">
          <span>
            {busy
              ? "Execution in progress"
              : selectedCase
                ? `${selectedCase.file_count} PDFs selected`
                : "Choose one case to begin"}
          </span>
          <button
            className="primary"
            disabled={!selected || busy}
            onClick={run}
          >
            {busy ? (
              <LoaderCircle className="spin" size={18} />
            ) : (
              <Play size={18} />
            )}{" "}
            {busy ? "Running" : "Run"}
          </button>
        </div>
      </Card>
      <div ref={graph} className="execution-workspace">
        <Card className="execution-topology">
          <div className="execution-supervisor">
            <motion.div
              className={"execution-orb " + (busy ? "running" : "")}
              animate={
                busy && !reduced
                  ? {
                      boxShadow: [
                        "0 0 20px var(--glow)",
                        "0 0 65px var(--glow)",
                        "0 0 20px var(--glow)",
                      ],
                    }
                  : {}
              }
              transition={{ duration: 2, repeat: Infinity }}
            >
              <Network size={32} />
              {busy && !reduced && (
                <motion.span
                  animate={{ rotate: 360 }}
                  transition={{ duration: 9, repeat: Infinity, ease: "linear" }}
                />
              )}
            </motion.div>
            <span className="eyebrow">ORCHESTRATOR SUPERVISOR</span>
            <h2>
              {busy
                ? "Coordinating the execution"
                : result
                  ? "Execution finished"
                  : "Ready for your case"}
            </h2>
            <p>
              {runId ||
                "PDF intake, governed model calls, independent review and signed evidence"}
            </p>
            {result && (
              <Badge tone={result.mode === "LIVE" ? "teal" : "amber"}>
                {result.mode} &middot; {result.lane.replaceAll("_", " ")}
              </Badge>
            )}
          </div>
          <div className="execution-spine" aria-hidden="true">
            {busy && !reduced && (
              <motion.i
                animate={{ top: ["0%", "100%"], opacity: [0, 1, 0] }}
                transition={{ duration: 1.5, repeat: Infinity }}
              />
            )}
          </div>
          <div className="execution-nodes">
            {nodes.map((node) => {
              const state = status(node.id);
              return (
                <motion.button
                  key={node.id}
                  type="button"
                  className={
                    "execution-node " +
                    state.toLowerCase() +
                    (focus === node.id ? " focused" : "")
                  }
                  aria-label={"Inspect " + node.title}
                  aria-pressed={focus === node.id}
                  onClick={() => setFocus(node.id)}
                  whileHover={reduced ? {} : { y: -4 }}
                  whileTap={reduced ? {} : { scale: 0.98 }}
                >
                  <span className="execution-node-head">
                    <span>
                      {node.step === 3 ? (
                        <GitBranch size={15} />
                      ) : (
                        <span>{String(node.step).padStart(2, "0")}</span>
                      )}
                    </span>
                    {state === "RUNNING" ? (
                      <LoaderCircle className="spin" size={17} />
                    ) : state === "DONE" ? (
                      <Check size={17} />
                    ) : (
                      <Activity size={15} />
                    )}
                  </span>
                  <h3>{node.title}</h3>
                  <small>{node.id}</small>
                  <div className="execution-state">
                    <span />
                    {state === "WAITING"
                      ? "Waiting"
                      : state === "DONE"
                        ? "Completed"
                        : state === "SKIPPED"
                          ? "Skipped"
                          : state === "RUNNING"
                            ? "Running"
                            : state === "BLOCKED"
                              ? "Needs review"
                              : state}
                  </div>
                  {state === "RUNNING" && !reduced && (
                    <motion.div
                      className="execution-shimmer"
                      animate={{ x: ["-150%", "250%"] }}
                      transition={{
                        repeat: Infinity,
                        duration: 1.8,
                        ease: "linear",
                      }}
                    />
                  )}
                </motion.button>
              );
            })}
          </div>
          <div className="execution-footnote">
            <GitBranch size={15} /> Rules and sanctions execute independently in
            parallel. <ShieldCheck size={15} /> Human review remains outside
            this run.
          </div>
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
