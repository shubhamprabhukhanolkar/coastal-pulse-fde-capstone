import { useState, useEffect, useCallback } from "react";
import { useParams } from "react-router-dom";
import {
  Network,
  ShieldCheck,
  ShieldAlert,
  LockKeyhole,
  Activity,
  Quote,
  Sparkles,
  Check,
  RotateCcw,
  FlaskConical,
  Play,
  Pause,
  Headphones,
  BookOpen,
  ChevronRight,
  ArrowDownToLine,
  Coins,
  Clock3,
  TrendingUp,
  Scale,
  FileCheck2,
  Eye,
  Database,
  Globe2,
  Server,
  Zap,
  CheckCheck,
  SlidersHorizontal,
  Info,
  LoaderCircle,
} from "lucide-react";
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ReferenceLine,
  BarChart,
  Bar,
} from "recharts";
import { api, download, User } from "./api";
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

function useData(path: string) {
  const [data, setData] = useState<any>(null),
    [error, setError] = useState("");
  const refresh = useCallback(
    () =>
      api(path)
        .then(setData)
        .catch((e) => setError(e.message)),
    [path],
  );
  useEffect(() => {
    setData(null);
    setError("");
    refresh();
  }, [refresh]);
  return { data, error, setError, refresh };
}
function Heading({
  eyebrow,
  title,
  description,
  children,
}: {
  eyebrow: string;
  title: string;
  description: string;
  children?: React.ReactNode;
}) {
  return (
    <div className="page-heading">
      <div>
        <div className="eyebrow">{eyebrow}</div>
        <h1>{title}</h1>
        <p>{description}</p>
      </div>
      {children}
    </div>
  );
}
function Outage({
  value,
  onChange,
}: {
  value: boolean;
  onChange: (v: boolean) => void;
}) {
  return (
    <label className={"outage-toggle " + (value ? "enabled" : "")}>
      <input
        type="checkbox"
        checked={value}
        onChange={(e) => onChange(e.target.checked)}
      />
      <span className="switch" />
      <div>
        <strong>Simulate Gemini outage</strong>
        <small>Force Claude fallback on the next copilot action</small>
      </div>
      <Badge tone={value ? "amber" : "blue"}>{value ? "FORCED" : "OFF"}</Badge>
    </label>
  );
}

export function Agents() {
  const { data, error } = useData("/agents"),
    { data: bench } = useData("/benchmark");
  const [force, setForce] = useState(false),
    [saves, setSaves] = useState(false),
    [selected, setSelected] = useState("LC-2026-8842");
  if (!data)
    return (
      <>
        <ErrorBox error={error} />
        <Loading />
      </>
    );
  const nodes = [
    ["Intake sandbox", "Text layer · injection scan", FileCheck2, "blue"],
    [
      "UCP 600 engine",
      "Dates · expiry · arithmetic",
      SlidersHorizontal,
      "blue",
    ],
    ["Sanctions pre-screen", "Day-0 Financial Crime", ShieldAlert, "rose"],
    ["Cross-doc extractor", "Gemini → Claude gateway", Sparkles, "accent"],
    ["Mandatory critic", "Grounding · noise · verdicts", ShieldCheck, "teal"],
    ["Triage router", "Budget · scope · human review", Network, "accent"],
  ] as const;
  return (
    <>
      <Heading
        eyebrow="AI OPERATIONS / SUPERVISED INTELLIGENCE"
        title="One supervisor. Every step visible."
        description="A deterministic state controller keeps the agents inside your policy envelope."
      >
        <Badge tone="blue">{data.mode} MODE</Badge>
      </Heading>
      <div className="agent-layout">
        <Card className="topology">
          <div className="card-head">
            <h2>
              <Network size={20} />
              Supervised agent topology
            </h2>
            <Badge tone="teal">Mandatory critic</Badge>
          </div>
          <div className="supervisor">
            <div className="orb">
              <Network size={31} />
            </div>
            <h3>Orchestrator Supervisor</h3>
            <p>Read-only · ₹85 / LC budget guard · SSE event stream</p>
          </div>
          <div className="topology-connector" />
          <div className="agent-nodes">
            {nodes.map(([name, sub, Icon, tone], i) => (
              <div className={"agent-node " + tone} key={name}>
                <div className="node-head">
                  <span className="icon-box">
                    <Icon size={20} />
                  </span>
                  <span className="node-stage">
                    {i === 4 ? "ALWAYS ON" : "STAGE " + (i + 1)}
                  </span>
                </div>
                <h3>{name}</h3>
                <p>{sub}</p>
                <div className="node-bottom">
                  <span className="status-dot" />
                  Supervised {i === 4 && <LockKeyhole size={13} />}
                </div>
              </div>
            ))}
          </div>
          <div className="agent-output">
            <CheckCheck size={18} />
            <span>Evidence-backed triage</span>
            <Badge>Human final authority</Badge>
          </div>
        </Card>
        <div className="agent-side">
          <Card>
            <h2>Quality control room</h2>
            <p className="muted">
              Measured local synthetic regression, compared with pilot targets.
            </p>
            <div className="slo-grid">
              {[
                ["Precision", bench?.precision, 90],
                ["Top-5 recall", bench?.recall, 98],
                ["Groundedness", bench?.groundedness, 98],
              ].map(([name, value, target]) => (
                <div className="slo" key={name as string}>
                  <div
                    className="slo-ring"
                    style={
                      {
                        "--progress": `${Number(value || 0) * 100}%`,
                      } as React.CSSProperties
                    }
                  >
                    <strong>
                      {value === undefined
                        ? "—"
                        : Math.round(Number(value) * 100) + "%"}
                    </strong>
                  </div>
                  <h3>{name}</h3>
                  <small>Target ≥{target}%</small>
                </div>
              ))}
            </div>
            <Notice>
              50 structured synthetic bundles. Live-model precision, recall and
              shadow agreement remain unmeasured.
            </Notice>
          </Card>
          <Card>
            <h3>
              <ShieldCheck size={18} />
              Critique saves
            </h3>
            <div className="saves-number">
              {data.critique_saves.length}
              <small>interceptions recorded</small>
            </div>
            <p>
              Unsupported quotes and trivial business-name noise are intercepted
              before review.
            </p>
            <button className="secondary full" onClick={() => setSaves(!saves)}>
              <Eye size={16} />
              {saves ? "Hide" : "Inspect"} critique saves
            </button>
            {saves && (
              <div className="saves-list">
                {data.critique_saves.map((s: any) => (
                  <div key={s.id}>
                    <Badge tone="teal">{s.lc_id}</Badge>
                    <h4>{s.reason}</h4>
                    <p>{s.raw.verbatim_quote || s.raw.type}</p>
                  </div>
                ))}
              </div>
            )}
          </Card>
        </div>
      </div>
      <Card className="gateway-control">
        <div>
          <h2>Gateway resilience</h2>
          <p>
            Primary Gemini API, automatic Claude fallback, and local diagnostic
            behavior when keys are absent.
          </p>
        </div>
        <Outage value={force} onChange={setForce} />
      </Card>
      <div className="two-column">
        <Card>
          <div className="card-head">
            <h2>
              <Activity size={18} />
              Presentation execution trace
            </h2>
            <select
              value={selected}
              onChange={(e) => setSelected(e.target.value)}
            >
              {data.traces.map((t: any) => (
                <option key={t.lc_id}>{t.lc_id}</option>
              ))}
            </select>
          </div>
          <Trace
            steps={
              data.traces.find((t: any) => t.lc_id === selected)?.steps || []
            }
          />
        </Card>
        <Copilot
          context="agents"
          lcId={selected}
          embedded
          forceFallback={force}
        />
      </div>
    </>
  );
}

export function Prompts({ user }: { user: User }) {
  const { data, error, setError, refresh } = useData("/prompts"),
    { data: bench } = useData("/benchmark");
  const [content, setContent] = useState(""),
    [instruction, setInstruction] = useState(
      "Suppress harmless company-name punctuation while preserving every substantive goods-grade conflict.",
    ),
    [candidate, setCandidate] = useState<any>(null),
    [busy, setBusy] = useState(false),
    [showTier, setShowTier] = useState(false);
  useEffect(() => {
    if (data)
      setContent(data.versions.find((v: any) => v.active)?.content || "");
  }, [data]);
  async function tune() {
    setBusy(true);
    setError("");
    try {
      const r = await api("/prompts/tune", { instruction, content });
      setCandidate(r);
      await refresh();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function activate(v: string) {
    setBusy(true);
    setError("");
    try {
      await api("/prompts/" + v + "/activate", {});
      await refresh();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  if (!data)
    return (
      <>
        <ErrorBox error={error} />
        <Loading />
      </>
    );
  const active = data.versions.find((v: any) => v.active);
  return (
    <>
      <Heading
        eyebrow="MODEL GOVERNANCE / PROMPT REGISTRY"
        title="Tune the guidance. Keep the guardrails."
        description="Two prompt tiers. One immutable security envelope. Every revision has a way back."
      >
        <Badge tone="blue">ACTIVE v{active.version}</Badge>
      </Heading>
      <ErrorBox error={error} />
      <div className="studio-layout">
        <div>
          <Card className="locked-tier">
            <div className="card-head">
              <h2>
                <LockKeyhole size={20} />
                Tier 1 · Security envelope
              </h2>
              <Badge tone="blue">CODE-LOCKED</Badge>
            </div>
            <p>
              UCP 600 authority, untrusted-document boundaries, exact citations
              and sanctions controls cannot be edited from this studio.
            </p>
            <div className="locked-chips">
              {[
                "No autonomous verdicts",
                "Mandatory source quotes",
                "No sanctions auto-clear",
                "Read-only tools",
              ].map((t) => (
                <Badge key={t}>
                  <LockKeyhole size={11} />
                  {t}
                </Badge>
              ))}
            </div>
            <button
              className="text-button"
              onClick={() => setShowTier(!showTier)}
            >
              {showTier ? "Collapse" : "Inspect"} immutable envelope
            </button>
            {showTier && <pre>{data.tier1}</pre>}
          </Card>
          <Card className="tier-editor">
            <div className="card-head">
              <h2>
                <SlidersHorizontal size={19} />
                Tier 2 · Response guidance
              </h2>
              <Badge tone="accent">VERSIONED IN POSTGRESQL</Badge>
            </div>
            <div className="editor-label">
              <span>ISBP interpretation & response style</span>
              <small>v{active.version}</small>
            </div>
            <textarea
              aria-label="Tier 2 response guidance"
              value={content}
              onChange={(e) => setContent(e.target.value)}
              spellCheck={false}
            />
            <div className="lens-cards">
              {data.lenses.map((l: any) => (
                <div key={l.id}>
                  <BookOpen size={16} />
                  <strong>{l.label}</strong>
                  <p>{l.instruction}</p>
                </div>
              ))}
            </div>
          </Card>
          {candidate && (
            <Card>
              <div className="card-head">
                <h2>Review proposed revision</h2>
                <Badge tone="amber">
                  v{candidate.candidate.version} · CANDIDATE
                </Badge>
              </div>
              <div className="prompt-diff">
                <div>
                  <small>CURRENT · v{active.version}</small>
                  <p>{active.content}</p>
                </div>
                <div>
                  <small>PROPOSED · v{candidate.candidate.version}</small>
                  <p>{candidate.candidate.content}</p>
                </div>
              </div>
              <pre className="diff">
                {candidate.diff ||
                  "No text changes. A new rollback-ready candidate was saved."}
              </pre>
              <Notice>{candidate.note}</Notice>
              {user.role === "CRO" && (
                <button
                  className="primary"
                  onClick={() => activate(candidate.candidate.version)}
                  disabled={busy}
                >
                  Activate local prompt candidate
                </button>
              )}
            </Card>
          )}
        </div>
        <div>
          <Card>
            <div className="card-head">
              <h2>
                <FlaskConical size={19} />
                50-bundle scorecard
              </h2>
              <Badge tone="teal">LOCAL</Badge>
            </div>
            <div className="scorecard">
              {[
                ["Precision", `${Math.round((bench?.precision || 0) * 100)}%`],
                ["Top-5 recall", `${Math.round((bench?.recall || 0) * 100)}%`],
                ["Injection blocks", `${bench?.injection_blocks || 0} / 5`],
                ["Diagnostic AI spend", "₹0.00"],
              ].map(([k, v]) => (
                <div key={k}>
                  <span>{k}</span>
                  <strong>{v}</strong>
                </div>
              ))}
            </div>
            <Notice>
              Fixed structured checks. This scorecard does not evaluate
              candidate prompt behavior on a live model.
            </Notice>
          </Card>
          <Card className="tuner">
            <h2>
              <Sparkles size={19} />
              Prompt Tuner
            </h2>
            <p>
              Describe a checker correction. The local tuner saves a proposed
              Tier-2 revision and runs synthetic checks.
            </p>
            <label>
              Checker feedback
              <textarea
                aria-label="Prompt tuner feedback"
                value={instruction}
                onChange={(e) => setInstruction(e.target.value)}
              />
            </label>
            <button
              className="primary full"
              disabled={
                busy ||
                !["CHECKER", "CRO"].includes(user.role) ||
                instruction.length < 20
              }
              onClick={tune}
            >
              {busy ? (
                <LoaderCircle size={16} className="spin" />
              ) : (
                <Sparkles size={16} />
              )}
              Propose revision & benchmark
            </button>
          </Card>
          <Card>
            <h3>
              <RotateCcw size={17} />
              Version history
            </h3>
            <div className="version-list">
              {data.versions.map((v: any) => (
                <div key={v.id}>
                  <div>
                    <strong>v{v.version}</strong>
                    <small>
                      {v.active
                        ? "Active local version"
                        : "Saved candidate / rollback"}
                    </small>
                  </div>
                  {v.active ? (
                    <Badge tone="teal">ACTIVE</Badge>
                  ) : (
                    <button
                      className="text-button"
                      disabled={user.role !== "CRO" || busy}
                      onClick={() => activate(v.version)}
                    >
                      Restore
                    </button>
                  )}
                </div>
              ))}
            </div>
            <small className="muted">
              Activation requires the CRO persona.
            </small>
          </Card>
        </div>
      </div>
      <Copilot context="prompts" />
    </>
  );
}

const tourSteps = [
  [
    "Intake safely",
    "Upload text-layer digital PDFs. The sandbox indexes exact pages and lines, rejects hidden instructions and keeps scanned PDFs in the manual lane.",
  ],
  [
    "Pre-screen on Day 0",
    "Extract parties, vessels, IMO numbers and ports for the local Financial Crime simulator. Potential matches immediately lock Fast-Track.",
  ],
  [
    "Inspect all Top-5 checks",
    "Review shipment date, presentation period, amounts, goods descriptions and endorsement or cross-document conflicts. Verify every exact quote.",
  ],
  [
    "Exercise human judgment",
    "Confirm or dismiss each observation. Spend at least three active minutes examining the source and complete the CDCS attestation.",
  ],
  [
    "Copy notes and retain evidence",
    "Copy cited notes into the Trade Platform UI. The sidecar never writes to it or SWIFT. Signed audit records are retained in an eight-year append-only archive.",
  ],
];
export function Help() {
  const [step, setStep] = useState(0),
    [playing, setPlaying] = useState(false),
    [faq, setFaq] = useState(-1);
  useEffect(() => () => speechSynthesis.cancel(), []);
  function play() {
    if (playing) {
      speechSynthesis.cancel();
      setPlaying(false);
      return;
    }
    const u = new SpeechSynthesisUtterance(
      tourSteps.map((s) => s.join(". ")).join(". "),
    );
    u.onboundary = (e) => {
      const words = tourSteps.map((s) => s.join(". "));
      let index = 0,
        length = 0;
      for (let i = 0; i < words.length; i++) {
        if (e.charIndex >= length) index = i;
        length += words[i].length + 2;
      }
      setStep(index);
    };
    u.onend = () => setPlaying(false);
    speechSynthesis.speak(u);
    setPlaying(true);
  }
  const faqs = [
    [
      "Can AI make the final legal decision?",
      "Every final legal decision belongs to a qualified CDCS checker. The workbench offers cited observations and queue priorities only.",
    ],
    [
      "What happens to scans and TIFFs?",
      "The pilot supports text-layer PDFs only. Scans, TIFFs, oversized files, unknown documents and incomplete evidence route to manual examination.",
    ],
    [
      "Why are clean files still reviewed?",
      "The pre-check covers only the Top-5 categories. A full human document examination, active review floor and attestation remain mandatory.",
    ],
    [
      "Does the sidecar update the bank platform?",
      "No write integration exists. Reviewers copy cited notes into the Trade Platform UI themselves.",
    ],
    [
      "What does diagnostic mode mean?",
      "No paid provider request is made when external AI is disabled or keys are absent. Structured synthetic fields are checked locally; open-ended semantic model quality is unmeasured.",
    ],
  ];
  return (
    <>
      <Heading
        eyebrow="GUIDE & HELP / YOUR FIRST PRESENTATION"
        title="Confidence starts with understanding."
        description="A practical tour of the workbench, the evidence, and where human authority begins."
      />
      <Card className="tour-hero">
        <div>
          <Badge tone="accent">
            <Headphones size={14} />
            INTERACTIVE AUDIO / VISUAL TOUR
          </Badge>
          <h2>
            A better flow.
            <br />
            Five deliberate steps.
          </h2>
          <p>
            Follow a digital presentation from intake to accountable human
            review.
          </p>
          <button className="primary" onClick={play}>
            {playing ? <Pause size={16} /> : <Play size={16} />}{" "}
            {playing ? "Stop guided tour" : "Play guided tour"}
          </button>
        </div>
        <div className="tour-visual">
          <div className="orb large">
            <WavesIcon />
          </div>
          <div className="tour-current">
            <Badge tone="teal">STEP {step + 1} / 5</Badge>
            <h3>{tourSteps[step][0]}</h3>
            <p>{tourSteps[step][1]}</p>
          </div>
        </div>
      </Card>
      <div className="stepper">
        {tourSteps.map(([name, text], i) => (
          <button
            key={name}
            className={step === i ? "active" : ""}
            onClick={() => setStep(i)}
          >
            <span>{i < step ? <Check size={16} /> : i + 1}</span>
            <strong>{name}</strong>
          </button>
        ))}
      </div>
      <div className="two-column">
        <Card>
          <h2>
            <Scale size={20} />
            Intelligence and authority
          </h2>
          <p>
            The division of responsibility stays visible throughout the review.
          </p>
          <table className="authority-table">
            <thead>
              <tr>
                <th>Action</th>
                <th>AI assist</th>
                <th>Human authority</th>
              </tr>
            </thead>
            <tbody>
              {[
                [
                  "Find evidence",
                  "Cited observations",
                  "Verify source context",
                ],
                ["Prioritize queue", "Recommend a lane", "Team Lead oversight"],
                [
                  "Sanctions match",
                  "Potential hit only",
                  "Financial Crime clearance",
                ],
                ["Legal decision", "No verdicts", "Qualified CDCS checker"],
                ["Trade Platform", "Read API only", "Manual UI entry"],
              ].map((row) => (
                <tr key={row[0]}>
                  {row.map((c) => (
                    <td key={c}>{c}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
        <Card>
          <h2>
            <BookOpen size={20} />
            Questions, answered.
          </h2>
          <div className="faq">
            {faqs.map(([q, a], i) => (
              <div key={q}>
                <button
                  aria-expanded={faq === i}
                  onClick={() => setFaq(faq === i ? -1 : i)}
                >
                  {q}
                  <ChevronRight
                    size={17}
                    style={{
                      transform: faq === i ? "rotate(90deg)" : undefined,
                    }}
                  />
                </button>
                {faq === i && <p>{a}</p>}
              </div>
            ))}
          </div>
        </Card>
      </div>
      <Copilot context="help" />
    </>
  );
}
function WavesIcon() {
  return <Activity size={58} />;
}

export function Executive({ user }: { user: User }) {
  const { persona } = useParams();
  if (!["cfo", "ciso", "cro"].includes(persona || ""))
    return <Notice>Executive view not found.</Notice>;
  if (user.role.toLowerCase() !== persona)
    return (
      <>
        <Heading
          eyebrow="CENTRE 1 / EXECUTIVE OVERSIGHT"
          title="A view for the accountable owner."
          description="Switch to the corresponding executive persona to access this dashboard."
        />
        <Card className="access-card">
          <LockKeyhole size={36} />
          <h2>{persona?.toUpperCase()} authorization required</h2>
          <p>
            Use “Switch persona” in the sidebar to sign into the authorized
            local role.
          </p>
        </Card>
      </>
    );
  return persona === "cfo" ? <Cfo /> : persona === "ciso" ? <Ciso /> : <Cro />;
}
const money = (v: number, d = 0) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: d,
  }).format(v);

function Cfo() {
  const { data, error } = useData("/exec/cfo");
  const [half, setHalf] = useState(false);
  if (!data)
    return (
      <>
        <ErrorBox error={error} />
        <Loading />
      </>
    );
  const r = half ? data.half : data.base,
    actual = Number(data.blended_ai_inr_per_lc),
    series = r.curve.map((p: any) => ({
      month: p.month,
      value: p.net_inr / 100000,
    }));
  return (
    <>
      <Heading
        eyebrow="EXECUTIVE OVERSIGHT / COMMERCIAL & FINOPS"
        title="Value you can trace. Costs you can see."
        description="Exact scenario arithmetic, provider token accounting, and a clear line between value and proxies."
      >
        <Badge tone="blue">CFO · CENTRE 1</Badge>
      </Heading>
      <div className="sensitivity-bar">
        <div>
          <strong>How much time does the pre-check save?</strong>
          <span>
            1,444 portal LCs / month · ₹1,200 per checker hour · ₹24L build
          </span>
        </div>
        <div className="segmented">
          <button
            className={!half ? "active" : ""}
            onClick={() => setHalf(false)}
          >
            Base · 18 min
          </button>
          <button
            className={half ? "active" : ""}
            onClick={() => setHalf(true)}
          >
            Half-right · 9 min
          </button>
        </div>
      </div>
      <div className="kpi-grid">
        <Kpi
          title="Monthly net value"
          value={
            <>
              ₹{(r.monthly_net_inr / 100000).toFixed(2)}
              <span className="unit">L</span>
            </>
          }
          sub={`${money(r.monthly_gross_inr)} gross − ₹1.20L run cost`}
          tone="teal"
          icon={<Coins size={22} />}
        />
        <Kpi
          title="Build payback"
          value={
            <>
              {r.brief_headline_payback_months.toFixed(1)}
              <span className="unit">mo</span>
            </>
          }
          sub={`Exact ${r.payback_months.toFixed(2)} months - ₹24L build`}
          icon={<Clock3 size={22} />}
        />
        <Kpi
          title="Year-1 net ROI"
          value={
            <>
              {r.year1_net_roi_pct >= 0 ? "+" : ""}
              {Math.round(r.year1_net_roi_pct)}
              <span className="unit">%</span>
            </>
          }
          sub="(Annual net value − build) ÷ build"
          tone={half ? "amber" : "blue"}
          icon={<TrendingUp size={22} />}
        />
        <Kpi
          title="Hours redirected / year"
          value={r.annual_hours_freed.toLocaleString("en-IN")}
          sub={`~${r.redirected_fte.toFixed(1)} FTE · complex LCs & mentoring`}
          tone="blue"
          icon={<Activity size={22} />}
        />
      </div>
      <Notice>
        Brief payback headlines: 6.0 months base / 17.1 months half-right. Exact
        input arithmetic: 6.0024 / 17.1527 months; the half-right headline uses
        rounded monthly net value.
      </Notice>
      <div className="finance-grid">
        <Card>
          <div className="card-head">
            <div>
              <h2>Cumulative net value</h2>
              <p>After the ₹24L build investment · lakh INR</p>
            </div>
            <Badge tone={half ? "amber" : "teal"}>
              {half ? "HALF-RIGHT" : "BASE CASE"}
            </Badge>
          </div>
          <div className="chart">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart
                data={series}
                margin={{ top: 15, right: 15, left: 0, bottom: 0 }}
              >
                <defs>
                  <linearGradient id="payback" x1="0" y1="0" x2="0" y2="1">
                    <stop
                      offset="0%"
                      stopColor="var(--accent)"
                      stopOpacity={0.35}
                    />
                    <stop
                      offset="100%"
                      stopColor="var(--accent)"
                      stopOpacity={0}
                    />
                  </linearGradient>
                </defs>
                <CartesianGrid stroke="var(--border)" vertical={false} />
                <XAxis
                  dataKey="month"
                  tick={{ fill: "var(--muted)", fontSize: 12 }}
                  axisLine={false}
                  tickLine={false}
                  label={{
                    value: "Months after pilot scale-up",
                    position: "insideBottom",
                    offset: -2,
                    fill: "var(--muted)",
                    fontSize: 12,
                  }}
                  height={40}
                />
                <YAxis
                  tick={{ fill: "var(--muted)", fontSize: 12 }}
                  axisLine={false}
                  tickLine={false}
                />
                <Tooltip
                  contentStyle={{
                    background: "var(--card-solid)",
                    border: "1px solid var(--border)",
                    borderRadius: 12,
                    color: "var(--text)",
                  }}
                  formatter={(v: number) => [
                    "₹" + v.toFixed(2) + "L",
                    "Cumulative net",
                  ]}
                  labelFormatter={(v) => "Month " + v}
                />
                <ReferenceLine
                  y={0}
                  stroke="var(--teal)"
                  strokeDasharray="4 4"
                />
                <ReferenceLine
                  x={Math.round(r.payback_months)}
                  stroke="var(--accent)"
                  strokeDasharray="4 4"
                />
                <Area
                  type="monotone"
                  dataKey="value"
                  stroke="var(--accent)"
                  strokeWidth={3}
                  fill="url(#payback)"
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
          <div className="chart-caption">
            <span>
              <i />
              Net value after build
            </span>
            <span>Exact break-even {r.payback_months.toFixed(2)} months</span>
          </div>
        </Card>
        <Card className="unit-economics">
          <h2>
            <Coins size={19} />
            Live unit economics
          </h2>
          <span className="eyebrow">MEASURED PROVIDER SPEND / LC</span>
          <div className="big-cost">{money(actual, 4)}</div>
          <Badge tone="teal">
            {data.ledger.length
              ? "Provider usage recorded"
              : "No paid model calls recorded"}
          </Badge>
          <div className="scorecard">
            <div>
              <span>Total provider AI spend</span>
              <strong>{money(Number(data.total_ai_inr), 4)}</strong>
            </div>
            <div>
              <span>Side-cost allocation / LC</span>
              <strong>₹12.00</strong>
            </div>
            <div>
              <span>AI + side cost / LC</span>
              <strong>{money(actual + 12, 4)}</strong>
            </div>
            <div>
              <span>Pilot target cap</span>
              <strong>≤ ₹85.00</strong>
            </div>
            <div>
              <span>Fixed run scenario / LC</span>
              <strong>{money(r.run_cost_per_lc_inr, 2)}</strong>
            </div>
          </div>
          <small className="muted">
            Fixed ₹1.20L/month ROI cost and measured variable AI spend are
            separate views; do not add both to ROI.
          </small>
        </Card>
      </div>
      <div className="two-column proxy-cards">
        <Card>
          <Badge tone="blue">RETENTION PROXY · EXCLUDED FROM NET ROI</Badge>
          <div className="proxy-number">
            {r.exporter_days_proxy.toLocaleString("en-IN")}
            <span>exporter-days / year</span>
          </div>
          <p>
            Turnaround value proxy at portal scale. Supports retention against
            the observed 18% volume attrition.
          </p>
        </Card>
        <Card>
          <Badge tone="amber">RISK PROXY · EXCLUDED FROM NET ROI</Badge>
          <div className="proxy-number">
            ₹6.4<span>crore refusal exposure</span>
          </div>
          <p>
            Exposure defense from better evidence review. This is neither booked
            income nor an expected saving.
          </p>
        </Card>
      </div>
      <Card>
        <div className="card-head">
          <h2>Per-action AI cost ledger</h2>
          <Badge>USD / INR · FX 92.99</Badge>
        </div>
        {data.unknown_usage_calls > 0 && (
          <Notice>
            {data.unknown_usage_calls} failed provider attempts returned no
            usage. Displayed totals include known usage only; conservative
            allowances remain reserved against the LC budget pending billing
            reconciliation.
          </Notice>
        )}
        {!data.ledger.length ? (
          <div className="empty compact-empty">
            <Coins size={24} />
            <h3>₹0.00 in diagnostic mode</h3>
            <p>
              Real Gemini and Claude usage appears here when API calls are
              enabled. No simulated tokens are reported as spend.
            </p>
          </div>
        ) : (
          <div className="table-scroll">
            <table>
              <thead>
                <tr>
                  <th>Action</th>
                  <th>Provider / model</th>
                  <th>Tokens in / out</th>
                  <th>Thinking / cached</th>
                  <th>USD</th>
                  <th>INR</th>
                  <th>Latency</th>
                </tr>
              </thead>
              <tbody>
                {data.ledger.map((c: any) => (
                  <tr key={c.id}>
                    <td>
                      {c.action}
                      <small>{c.lc_id}</small>
                    </td>
                    <td>
                      {c.provider}
                      <small>
                        {c.model_id}
                        {c.is_fallback ? " · fallback" : ""}
                      </small>
                    </td>
                    <td>
                      {c.status === "FAILED_USAGE_UNKNOWN"
                        ? "Unknown"
                        : `${c.input_tokens} / ${c.output_tokens}`}
                    </td>
                    <td>
                      {c.status === "FAILED_USAGE_UNKNOWN"
                        ? "Unknown"
                        : `${c.thinking_tokens} / ${c.cached_tokens}`}
                    </td>
                    <td>
                      {c.status === "FAILED_USAGE_UNKNOWN"
                        ? "Unmetered"
                        : "$" + Number(c.cost_usd).toFixed(6)}
                    </td>
                    <td>
                      {c.status === "FAILED_USAGE_UNKNOWN"
                        ? "Unmetered"
                        : money(Number(c.cost_inr), 4)}
                    </td>
                    <td>{c.latency_ms}ms</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </Card>
      <Copilot context="cfo" />
    </>
  );
}

function Ciso() {
  const { data, error, setError, refresh } = useData("/exec/ciso");
  const [force, setForce] = useState(false),
    [busy, setBusy] = useState(false),
    [test, setTest] = useState<any>(null);
  async function redTeam() {
    setBusy(true);
    try {
      setTest(await api("/security/red-team", {}));
      await refresh();
      window.dispatchEvent(new Event("coastal-event"));
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  if (!data)
    return (
      <>
        <ErrorBox error={error} />
        <Loading />
      </>
    );
  const buckets = [
    {
      name: "< 50 KB",
      count: data.documents.filter((d: any) => d.bytes < 51200).length,
    },
    {
      name: "50 KB–1 MB",
      count: data.documents.filter(
        (d: any) => d.bytes >= 51200 && d.bytes < 1048576,
      ).length,
    },
    {
      name: "1–20 MB",
      count: data.documents.filter(
        (d: any) => d.bytes >= 1048576 && d.bytes <= 20971520,
      ).length,
    },
  ];
  return (
    <>
      <Heading
        eyebrow="EXECUTIVE OVERSIGHT / SECURITY & RESIDENCY"
        title="Trust has a boundary. Make it visible."
        description="Local gateway controls, passive document sandboxes, and centre-scoped access."
      >
        <Badge tone="blue">CISO · CENTRE 1</Badge>
      </Heading>
      <ErrorBox error={error} />
      <Notice>
        India residency is simulated on this local machine. Direct Gemini or
        Claude API use does not establish India-only processing. External AI is{" "}
        {data.external_ai_enabled
          ? "enabled by local configuration"
          : "disabled"}
        .
      </Notice>
      <div className="kpi-grid">
        <Kpi
          title="Local residency simulation"
          value={
            <>
              100<span className="unit">%</span>
            </>
          }
          sub="Synthetic documents stored on local disk"
          tone="teal"
          icon={<Globe2 size={22} />}
        />
        <Kpi
          title="Gateway payload cap"
          value={
            <>
              20<span className="unit">MB</span>
            </>
          }
          sub="Combined PDF bundle limit before AI"
          tone="blue"
          icon={<FileCheck2 size={22} />}
        />
        <Kpi
          title="Write tools exposed"
          value="0"
          sub="No Trade Platform / SWIFT writes"
          icon={<LockKeyhole size={22} />}
        />
        <Kpi
          title="Sanctions auto-clears"
          value="0"
          sub="Database CHECK enforces false"
          tone="rose"
          icon={<ShieldAlert size={22} />}
        />
      </div>
      <div className="two-column">
        <Card>
          <div className="card-head">
            <h2>
              <Server size={19} />
              Gateway control chain
            </h2>
            <Badge tone="teal">LOCAL</Badge>
          </div>
          <div className="security-chain">
            {[
              ["PDF intake", "Text-layer only · SHA-256 · 20 MB cap"],
              [
                "Injection scanner",
                "Override instructions & hidden white text blocked",
              ],
              ["Passive sandbox", "Page-indexed UNTRUSTED_TRADE_DOC envelope"],
              ["Backend BFF", "No frontend keys or provider SDKs"],
              ["Mandatory critic", "Exact quotes · no legal verdicts"],
            ].map(([t, s]) => (
              <div key={t}>
                <span className="icon-box teal">
                  <ShieldCheck size={19} />
                </span>
                <div>
                  <h3>{t}</h3>
                  <p>{s}</p>
                </div>
                <Check size={17} />
              </div>
            ))}
          </div>
        </Card>
        <Card>
          <div className="card-head">
            <h2>Accepted payload distribution</h2>
            <Badge>{data.documents.length} PDFs</Badge>
          </div>
          <div className="chart">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={buckets}
                margin={{ top: 20, right: 20, bottom: 0, left: 0 }}
              >
                <CartesianGrid stroke="var(--border)" vertical={false} />
                <XAxis
                  dataKey="name"
                  tick={{ fill: "var(--muted)", fontSize: 12 }}
                  axisLine={false}
                  tickLine={false}
                />
                <YAxis
                  tick={{ fill: "var(--muted)", fontSize: 12 }}
                  axisLine={false}
                  tickLine={false}
                  allowDecimals={false}
                />
                <Tooltip
                  contentStyle={{
                    background: "var(--card-solid)",
                    border: "1px solid var(--border)",
                    borderRadius: 12,
                  }}
                />
                <Bar
                  dataKey="count"
                  fill="var(--blue)"
                  radius={[9, 9, 0, 0]}
                  barSize={50}
                />
              </BarChart>
            </ResponsiveContainer>
          </div>
          <small className="muted">
            Accepted local PDFs only. Rejected payloads are logged as intake
            events.
          </small>
        </Card>
      </div>
      <div className="two-column">
        <Card className="red-team">
          <Badge tone="rose">ADVERSARIAL EXERCISE</Badge>
          <h2>Test the boundary with real PDFs.</h2>
          <p>
            Generate five malicious text-layer PDFs locally and run the actual
            intake scanner. No model request is made.
          </p>
          <button className="primary" disabled={busy} onClick={redTeam}>
            {busy ? (
              <LoaderCircle size={17} className="spin" />
            ) : (
              <FlaskConical size={17} />
            )}{" "}
            {busy
              ? "Running adversarial PDFs…"
              : "Run adversarial PDF red-team test"}
          </button>
          {test && (
            <div className="red-team-results">
              <h3>
                {test.blocked} / {test.total} attacks blocked
              </h3>
              {test.results.map((r: any) => (
                <div key={r.pdf_sha256}>
                  <Check size={15} />
                  <span>{r.attack}</span>
                  <Badge tone={r.blocked ? "teal" : "rose"}>
                    {r.blocked ? "BLOCKED" : "MISSED"}
                  </Badge>
                </div>
              ))}
            </div>
          )}
        </Card>
        <Card>
          <h2>
            <LockKeyhole size={20} />
            Centre-scoped ABAC
          </h2>
          <div className="abac-centres">
            <div className="allowed">
              <BuildingIcon />
              <strong>Chennai</strong>
              <span>Centre 1 · permitted</span>
            </div>
            <div>
              <LockKeyhole size={24} />
              <strong>Mumbai</strong>
              <span>Centre 2 · isolated</span>
            </div>
            <div>
              <LockKeyhole size={24} />
              <strong>Delhi</strong>
              <span>Centre 3 · isolated</span>
            </div>
          </div>
          <p>
            Every read, PDF download, upload, cost query and audit
            reconstruction checks the signed daily centre entitlement manifest.
          </p>
          <Badge tone="blue">Fail-closed on missing or invalid manifest</Badge>
        </Card>
      </div>
      <Card className="gateway-control">
        <div>
          <h2>Provider resilience</h2>
          <p>
            Toggle the next test action to use Claude. With no keys, the gateway
            returns diagnostic guidance.
          </p>
        </div>
        <Outage value={force} onChange={setForce} />
      </Card>
      <Copilot context="ciso" forceFallback={force} />
    </>
  );
}
function BuildingIcon() {
  return <Database size={24} />;
}

function Cro() {
  const { data, error, setError } = useData("/exec/cro");
  const [selected, setSelected] = useState("LC-2026-8842"),
    [packet, setPacket] = useState<any>(null),
    [busy, setBusy] = useState(false);
  const { data: lcs } = useData("/presentations");
  async function reconstruct() {
    setBusy(true);
    try {
      const r = await fetch("/api/v1/audit/" + selected, {
        headers: {
          Authorization: "Bearer " + sessionStorage.getItem("coastal_token"),
        },
      });
      if (!r.ok) throw new Error("Audit reconstruction failed");
      setPacket(await r.json());
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  async function save(format: string) {
    try {
      await download(
        "/audit/" + selected + "?format=" + format,
        selected + "-audit." + format,
      );
    } catch (e) {
      setError((e as Error).message);
    }
  }
  if (!data)
    return (
      <>
        <ErrorBox error={error} />
        <Loading />
      </>
    );
  return (
    <>
      <Heading
        eyebrow="EXECUTIVE OVERSIGHT / MODEL RISK & ASSURANCE"
        title="Human judgment. An unbroken record."
        description="Review behavior, assistive boundaries, and a complete reconstruction of every cited case."
      >
        <Badge tone="blue">CRO · CENTRE 1</Badge>
      </Heading>
      <ErrorBox error={error} />
      <div className="kpi-grid">
        <Kpi
          title="False-positive dismissal"
          value={
            data.dismissal_rate === null ? (
              "—"
            ) : (
              <>
                {(data.dismissal_rate * 100).toFixed(1)}
                <span className="unit">%</span>
              </>
            )
          }
          sub={
            data.reviewed_findings
              ? `${data.reviewed_findings} reviewed flags · target <12%`
              : "Awaiting reviewed flags · target <12%"
          }
          tone="amber"
          icon={<Quote size={22} />}
        />
        <Kpi
          title="Active review floor"
          value={
            <>
              3<span className="unit">min</span>
            </>
          }
          sub="Server-enforced before attestation"
          tone="blue"
          icon={<Clock3 size={22} />}
        />
        <Kpi
          title="Autonomous verdicts"
          value="0"
          sub="Final authority: qualified CDCS checker"
          tone="teal"
          icon={<Scale size={22} />}
        />
        <Kpi
          title="Sanctions auto-clears"
          value="0"
          sub="All potential hits remain locked"
          tone="rose"
          icon={<ShieldAlert size={22} />}
        />
      </div>
      <div className="two-column">
        <Card>
          <div className="card-head">
            <h2>
              <Eye size={20} />
              Anti-automation-bias controls
            </h2>
            <Badge tone="blue">ALWAYS ON</Badge>
          </div>
          <div className="risk-controls">
            <div>
              <div className="risk-icon">
                <Clock3 size={23} />
              </div>
              <div>
                <h3>180 seconds of active review</h3>
                <p>
                  Foreground activity heartbeats receive bounded server-side
                  time credit. Idle tabs do not satisfy the floor.
                </p>
              </div>
            </div>
            <div>
              <div className="risk-icon">
                <Scale size={23} />
              </div>
              <div>
                <h3>Every flag requires a human response</h3>
                <p>
                  Confirm source evidence or dismiss it with a substantive
                  reason. CDCS attestation is archived.
                </p>
              </div>
            </div>
            <div>
              <div className="risk-icon">
                <Eye size={23} />
              </div>
              <div>
                <h3>5% centre-stratified blind QA</h3>
                <p>
                  Stable case sampling plus rapid-review streak escalation.{" "}
                  {data.blind_qa_cases} cases currently sampled from{" "}
                  {data.attested_reviews} attested reviews.
                </p>
              </div>
            </div>
          </div>
        </Card>
        <Card className="archive-card">
          <span className="archive-icon">
            <Database size={42} />
          </span>
          <Badge tone="accent">APPEND-ONLY ARCHIVE</Badge>
          <h2>
            8 years.
            <br />
            Every piece of evidence.
          </h2>
          <p>
            PostgreSQL triggers reject updates, deletes and truncation. Signed
            JSON mirrors retain hashes, LC terms, prompts, costs, citations,
            sanctions references and attestation.
          </p>
          <div className="archive-count">
            <strong>{data.records.length}</strong>
            <span>immutable audit events</span>
            <LockKeyhole size={18} />
          </div>
          <small className="muted">
            Local WORM simulation. A database owner can alter schema; disk
            mirrors are signed, not hardware-locked.
          </small>
        </Card>
      </div>
      <Card className="reconstructor">
        <div className="card-head">
          <div>
            <Badge tone="blue">CASE RECONSTRUCTOR</Badge>
            <h2>One case. The complete trail.</h2>
            <p>
              Reassemble and verify the signed audit record before downloading.
            </p>
          </div>
          <div className="reconstruct-actions">
            <select
              aria-label="Audit presentation"
              value={selected}
              onChange={(e) => {
                setSelected(e.target.value);
                setPacket(null);
              }}
            >
              {lcs?.map((l: any) => (
                <option key={l.id}>{l.id}</option>
              ))}
            </select>
            <button className="primary" disabled={busy} onClick={reconstruct}>
              {busy ? (
                <LoaderCircle size={16} className="spin" />
              ) : (
                <FileCheck2 size={16} />
              )}
              Reconstruct case
            </button>
          </div>
        </div>
        {packet && (
          <>
            <div className="packet-status">
              <ShieldCheck size={23} />
              <div>
                <h3>
                  {packet.verified
                    ? "All record signatures verified"
                    : "Signature verification failed"}
                </h3>
                <p>
                  {packet.records.length} events · HMAC-SHA256 · {packet.lc_id}
                </p>
              </div>
              <button className="secondary" onClick={() => save("json")}>
                <ArrowDownToLine size={15} />
                Signed JSON
              </button>
              <button className="secondary" onClick={() => save("pdf")}>
                <ArrowDownToLine size={15} />
                Audit PDF
              </button>
            </div>
            <div className="audit-timeline">
              {packet.records.map((r: any) => (
                <div key={r.id}>
                  <span className="timeline-marker" />
                  <div>
                    <Badge tone="blue">{r.event}</Badge>
                    <h3>
                      {new Date(r.created_at).toLocaleString("en-IN", {
                        timeZone: "Asia/Kolkata",
                      })}
                    </h3>
                    <p>
                      {Object.keys(r.payload.pdf_sha256 || {}).length} PDF
                      hashes · {r.payload.raw_and_critiqued_quotes?.length || 0}{" "}
                      cited observations · {r.payload.review_duration_seconds}s
                      active review
                    </p>
                    <small>
                      Retain until{" "}
                      {new Date(r.retain_until).toLocaleDateString("en-IN", {
                        timeZone: "Asia/Kolkata",
                      })}
                    </small>
                    <details>
                      <summary>Inspect signed evidence</summary>
                      <pre>{JSON.stringify(r.payload, null, 2)}</pre>
                    </details>
                  </div>
                </div>
              ))}
            </div>
          </>
        )}
      </Card>
      <Copilot context="cro" />
    </>
  );
}
