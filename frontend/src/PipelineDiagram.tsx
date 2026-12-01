import { useId } from "react";
import { motion } from "framer-motion";
import { usePrefersReducedMotion } from "./usePrefersReducedMotion";
import {
  ArrowRight,
  Check,
  FileCheck2,
  Fingerprint,
  GitBranch,
  LoaderCircle,
  Network,
  Route,
  ScanLine,
  ShieldCheck,
  ShieldAlert,
  Sparkles,
  Archive,
  UserCheck,
  Minus,
  RotateCcw,
} from "lucide-react";

type Node = { id: string; title: string; step: number; detail: string };
type Props = {
  nodes: Node[];
  status: (id: string) => string;
  focus: string;
  onFocus: (id: string) => void;
  busy: boolean;
  lane?: string;
};
const positions: Record<string, [number, number]> = {
  IntakeSandboxGate: [65, 160],
  CitedFieldExtractionAgent: [330, 160],
  DeterministicUCP600Engine: [650, 100],
  SanctionsPreScreenService: [650, 255],
  ExtractorCrossDocAgent: [650, 410],
  SemanticEvidenceCritic: [365, 410],
  CritiqueAgent: [80, 410],
  TriageRouter: [80, 555],
  AuditArchive: [365, 555],
};
const icons: Record<string, typeof Network> = {
  IntakeSandboxGate: Fingerprint,
  CitedFieldExtractionAgent: ScanLine,
  DeterministicUCP600Engine: FileCheck2,
  SanctionsPreScreenService: ShieldAlert,
  ExtractorCrossDocAgent: Sparkles,
  SemanticEvidenceCritic: ShieldCheck,
  CritiqueAgent: ShieldCheck,
  TriageRouter: Route,
  AuditArchive: Archive,
};
const subtitles: Record<string, string> = {
  IntakeSandboxGate: "Safe text & source hashes",
  CitedFieldExtractionAgent: "Fields linked to their sources",
  DeterministicUCP600Engine: "Exact dates & arithmetic",
  SanctionsPreScreenService: "Independent screening",
  ExtractorCrossDocAgent: "Goods & cross-document meaning",
  SemanticEvidenceCritic: "Independent evidence review",
  CritiqueAgent: "Exact quotes & materiality",
  TriageRouter: "Scope, holds & evidence gaps",
  AuditArchive: "HMAC-signed execution evidence",
};
const edges = [
  {
    from: "OrchestratorSupervisor",
    to: "IntakeSandboxGate",
    path: "M420 98 V114 Q420 128 406 128 H182 Q167 128 167 143 V154",
  },
  {
    from: "IntakeSandboxGate",
    to: "CitedFieldExtractionAgent",
    path: "M280 204 H324",
  },
  {
    from: "CitedFieldExtractionAgent",
    to: "DeterministicUCP600Engine",
    path: "M545 204 H579 Q600 204 600 183 V166 Q600 145 621 145 H644",
  },
  {
    from: "CitedFieldExtractionAgent",
    to: "SanctionsPreScreenService",
    path: "M545 204 H579 Q600 204 600 225 V279 Q600 300 621 300 H644",
  },
  {
    from: "DeterministicUCP600Engine",
    to: "ExtractorCrossDocAgent",
    path: "M865 145 H884 Q904 145 904 165 V370 Q904 390 884 390 H778 Q757 390 757 404",
  },
  {
    from: "SanctionsPreScreenService",
    to: "ExtractorCrossDocAgent",
    path: "M757 343 V404",
  },
  {
    from: "ExtractorCrossDocAgent",
    to: "SemanticEvidenceCritic",
    path: "M650 454 H586",
  },
  {
    from: "SemanticEvidenceCritic",
    to: "CritiqueAgent",
    path: "M365 454 H301",
  },
  { from: "CritiqueAgent", to: "TriageRouter", path: "M187 498 V549" },
  { from: "TriageRouter", to: "AuditArchive", path: "M295 599 H359" },
];
const text: Record<string, string> = {
  WAITING: "Waiting",
  RUNNING: "Processing",
  DONE: "Completed",
  SKIPPED: "Skipped",
  BLOCKED: "Blocked",
  RETRY: "Retrying",
};

export function PipelineDiagram({
  nodes,
  status,
  focus,
  onFocus,
  busy,
  lane,
}: Props) {
  const reduced = usePrefersReducedMotion(),
    id = useId().replaceAll(":", "");
  const edgeState = (from: string, to: string) => {
    const a = status(from),
      b = status(to);
    if (a === "BLOCKED" || b === "BLOCKED") return "blocked";
    if (a === "SKIPPED" || b === "SKIPPED") return "skipped";
    if (a === "RETRY" || b === "RETRY") return "retry";
    if (b === "RUNNING" && ["DONE", "RUNNING"].includes(a)) return "running";
    if (a === "DONE" && b === "DONE") return "done";
    return "waiting";
  };
  const reported = nodes.filter((n) =>
    ["DONE", "BLOCKED", "SKIPPED"].includes(status(n.id)),
  ).length;
  return (
    <div className="pipeline-diagram">
      <div className="pipeline-diagram-heading">
        <div>
          <span className="eyebrow">LIVE EXECUTION MAP</span>
          <h2>{busy ? "Intelligence in motion" : "The supervised workflow"}</h2>
        </div>
        <span className="pipeline-count">
          <span className={busy ? "live-pip" : ""} />
          {reported} / {nodes.length} stages reported
        </span>
      </div>
      <div className="pipeline-legend" aria-label="Workflow color meanings">
        {(["running", "done", "retry", "blocked", "skipped"] as const).map(
          (state) => (
            <span key={state} className={state}>
              <i />
              {
                {
                  running: "Blue · processing",
                  done: "Teal · completed handoff",
                  retry: "Amber · retry",
                  blocked: "Rose · blocked",
                  skipped: "Dashed · waiting / skipped",
                }[state]
              }
            </span>
          ),
        )}
      </div>
      <div
        className="pipeline-map-scroll"
        tabIndex={0}
        aria-label="Scrollable agent workflow"
      >
        <svg
          className="pipeline-map"
          viewBox="0 0 960 668"
          role="group"
          aria-label="Connected agent execution diagram"
        >
          <title>
            Supervised document processing with parallel rules and sanctions,
            followed by independent critique and human handoff
          </title>
          <defs>
            {["waiting", "running", "done", "retry", "blocked", "skipped"].map(
              (state) => (
                <marker
                  key={state}
                  id={`${id}-${state}`}
                  viewBox="0 0 10 10"
                  refX="8"
                  refY="5"
                  markerWidth="7"
                  markerHeight="7"
                  orient="auto-start-reverse"
                >
                  <path
                    d="M1 1 L8 5 L1 9"
                    fill="none"
                    stroke={`var(--pipe-${state})`}
                    strokeWidth="1.6"
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                </marker>
              ),
            )}
            <pattern
              id={`${id}-dots`}
              width="22"
              height="22"
              patternUnits="userSpaceOnUse"
            >
              <circle cx="1" cy="1" r=".8" fill="var(--border)" />
            </pattern>
          </defs>
          <rect width="960" height="668" fill={`url(#${id}-dots)`} />
          <rect
            className="pipeline-review-region"
            x="61"
            y="382"
            width="540"
            height="136"
            rx="24"
          />
          <text className="pipeline-region-title" x="85" y="375">
            DUAL CRITIQUE · INDEPENDENT MEANING + EXACT SOURCE
          </text>
          <text className="pipeline-region-title branch" x="652" y="82">
            PARALLEL CHECKS
          </text>
          {edges.map((edge, i) => {
            const state = edgeState(edge.from, edge.to),
              active =
                busy &&
                (state === "running" || state === "retry") &&
                ["RUNNING", "RETRY"].includes(status(edge.to));
            return (
              <g
                key={edge.from + edge.to}
                className={`pipeline-edge ${state}`}
                data-from={edge.from}
                data-to={edge.to}
                data-state={state}
              >
                <path className="pipeline-edge-track" d={edge.path} />
                <path
                  className={"pipeline-edge-line " + (active ? "flowing" : "")}
                  d={edge.path}
                  markerEnd={`url(#${id}-${state})`}
                />
                {active && !reduced && (
                  <circle className="pipeline-packet" r="3.4">
                    <animateMotion
                      dur={state === "retry" ? "1.8s" : "1.1s"}
                      repeatCount="indefinite"
                      path={edge.path}
                      begin={`${i * 0.07}s`}
                    />
                  </circle>
                )}
              </g>
            );
          })}
          <path
            className="pipeline-human-edge"
            d="M580 599 H644"
            markerEnd={`url(#${id}-skipped)`}
          />
          <foreignObject x="270" y="16" width="300" height="82">
            <div
              className={"pipeline-controller " + (busy ? "is-running" : "")}
            >
              <div className="pipeline-controller-icon">
                <Network size={25} />
                {busy && !reduced && (
                  <motion.span
                    animate={{ rotate: 360 }}
                    transition={{
                      repeat: Infinity,
                      duration: 6,
                      ease: "linear",
                    }}
                  />
                )}
              </div>
              <div>
                <small>ORCHESTRATOR SUPERVISOR</small>
                <strong>
                  {busy ? "Coordinating agents" : "Every handoff, governed"}
                </strong>
                <span>
                  {busy
                    ? "Execution events connected"
                    : "Source-linked · read-only terms"}
                </span>
              </div>
            </div>
          </foreignObject>
          {nodes.map((node) => {
            const [x, y] = positions[node.id],
              state = status(node.id),
              Icon = icons[node.id],
              critic = ["SemanticEvidenceCritic", "CritiqueAgent"].includes(
                node.id,
              );
            return (
              <foreignObject key={node.id} x={x} y={y} width="215" height="88">
                <motion.button
                  type="button"
                  className={`pipeline-block execution-node ${state.toLowerCase()}${critic ? " critic" : ""}${focus === node.id ? " focused" : ""}`}
                  aria-label={"Inspect " + node.title}
                  aria-pressed={focus === node.id}
                  onClick={() => onFocus(node.id)}
                  whileTap={reduced ? {} : { scale: 0.98 }}
                >
                  <span className="pipeline-block-icon">
                    <Icon size={22} />
                  </span>
                  <span className="pipeline-block-copy">
                    <strong>{node.title}</strong>
                    <small>{subtitles[node.id]}</small>
                    <span className="execution-state">
                      {state === "RUNNING" ? (
                        <LoaderCircle size={10} className="spin" />
                      ) : state === "DONE" ? (
                        <Check size={11} />
                      ) : state === "SKIPPED" ? (
                        <Minus size={11} />
                      ) : state === "RETRY" ? (
                        <RotateCcw size={10} />
                      ) : null}
                      {text[state] || state}
                    </span>
                  </span>
                  {critic && (
                    <span className="pipeline-gate-mark">
                      {node.id === "SemanticEvidenceCritic" ? "AI" : "01"}
                    </span>
                  )}
                  {state === "RUNNING" && !reduced && (
                    <span className="pipeline-block-shine" />
                  )}
                </motion.button>
              </foreignObject>
            );
          })}
          <foreignObject x="650" y="555" width="215" height="88">
            <div className="pipeline-human">
              <UserCheck size={22} />
              <div>
                <strong>
                  {lane === "SANCTIONS_LOCKED"
                    ? "Financial Crime review"
                    : lane === "SECURITY_BLOCKED"
                      ? "Security review"
                      : lane === "STANDARD_MANUAL_QUEUE"
                        ? "Manual source review"
                        : "Qualified human review"}
                </strong>
                <span>Separate human authority</span>
                <small>No automated sign-off</small>
              </div>
            </div>
          </foreignObject>
          <text className="pipeline-handoff-label" x="397" y="551">
            RETAINED EVIDENCE
          </text>
        </svg>
      </div>
      <div className="pipeline-map-footer">
        <ShieldCheck size={13} />
        <span>
          Violet panels are evidence gates. Color shows execution state, not a
          legal decision.
        </span>
        <span className="pipeline-pan-hint">
          Scroll to explore <ArrowRight size={12} />
        </span>
      </div>
    </div>
  );
}
