import { useState, useEffect, useRef, ReactNode } from "react";
import {
  Sparkles,
  Send,
  X,
  Play,
  Pause,
  Check,
  LoaderCircle,
  AlertCircle,
  Activity,
  Bot,
  GripVertical,
  PanelRight,
} from "lucide-react";
import { motion } from "framer-motion";
import { Link } from "react-router-dom";
import { api, stream } from "./api";
import { stopVoice } from "./useAssistantVoice";
import { useMovablePanel } from "./useMovablePanel";
import { CopilotCompanion } from "./CopilotCompanion";

export function Card({
  children,
  className = "",
}: {
  children: ReactNode;
  className?: string;
}) {
  return (
    <motion.section
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      className={"card " + className}
    >
      {children}
    </motion.section>
  );
}
export function Badge({
  children,
  tone = "",
}: {
  children: ReactNode;
  tone?: string;
}) {
  return <span className={"badge " + tone}>{children}</span>;
}
export function ModelBadge({
  gateway,
}: {
  gateway?: {
    mode?: string;
    provider?: string;
    model?: string;
    fallback?: boolean;
    reason?: string;
  };
}) {
  const live = gateway?.mode === "LIVE" && gateway.model;
  return (
    <span
      className="model-provenance"
      title={
        live
          ? `Provider: ${gateway.provider}${gateway.fallback ? " (fallback)" : ""}`
          : gateway?.reason || "No LLM generated this text"
      }
    >
      <Bot size={13} />
      {live
        ? `${gateway.provider === "groq" ? "Groq" : "Gemini"} · ${gateway.model}${gateway.fallback ? " · fallback" : ""}`
        : "Local knowledge · no LLM"}
    </span>
  );
}
export function Notice({ children }: { children: ReactNode }) {
  return (
    <div className="notice">
      <AlertCircle size={16} />
      {children}
    </div>
  );
}
export function AssistantFallbackNotice({
  gateway,
  critic,
}: {
  gateway?: { mode?: string; reason?: string };
  critic?: string;
}) {
  if (!gateway?.reason || gateway.mode === "LIVE" || critic === "KNOWLEDGE_GAP")
    return null;
  const reason = gateway.reason;
  const explanation = /budget/i.test(reason)
    ? "The AI budget limit was reached."
    : /disabled|no (?:api )?keys|key unavailable|not configured/i.test(reason)
      ? "Live AI is disabled or unavailable in this environment."
      : /withheld|unsupported|verification|grounding/i.test(reason)
        ? "The model answer could not be verified against the sources."
        : "The model service did not return a usable answer.";
  return (
    <p className="muted assistant-fallback" role="status">
      {explanation} Showing verified local guidance instead.
    </p>
  );
}
export function Loading() {
  return (
    <div className="loading">
      <LoaderCircle className="spin" />
      Connecting to local workbench…
    </div>
  );
}
export function ErrorBox({ error }: { error: string }) {
  useEffect(() => {
    if (error) window.dispatchEvent(new Event("coastal-error"));
  }, [error]);
  return error ? (
    <div className="error" role="alert">
      <AlertCircle size={17} />
      {error}
    </div>
  ) : null;
}
export function Kpi({
  title,
  value,
  sub,
  tone = "accent",
  icon,
  onClick,
  active,
  actionLabel,
  scope = "PILOT CENTRE 1",
}: {
  title: string;
  value: ReactNode;
  sub: string;
  tone?: string;
  icon: ReactNode;
  onClick?: () => void;
  active?: boolean;
  actionLabel?: string;
  scope?: string;
}) {
  return (
    <Card
      className={
        "kpi " +
        tone +
        (onClick ? " interactive" : "") +
        (active ? " selected" : "")
      }
    >
      <div className="kpi-top">
        <span className="icon-box">{icon}</span>
        <span className="kpi-context">{scope}</span>
      </div>
      <div className="kpi-value">
        <span>{value}</span>
        <svg viewBox="0 0 100 38" aria-hidden="true">
          <path d="M1 33 L17 28 L31 30 L47 20 L62 23 L77 11 L99 3" />
        </svg>
      </div>
      <h3>{title}</h3>
      <p>{sub}</p>
      {onClick && (
        <button
          type="button"
          className="kpi-hit-area"
          onClick={onClick}
          aria-label={actionLabel || `View ${title} cases`}
          aria-pressed={active}
        />
      )}
    </Card>
  );
}
export const lensOptions = [
  ["SENIOR_CDCS_CONCISE", "Senior CDCS · concise"],
  ["JUNIOR_ISBP_TEACHER", "Junior · ISBP teacher"],
  ["RM_EARLY_WARNING_DRAFT", "RM · early warning"],
  ["EXECUTIVE_BRIEF", "Executive · brief"],
];
export function Copilot({
  context,
  lcId,
  embedded = false,
  forceFallback = false,
}: {
  context: string;
  lcId?: string;
  embedded?: boolean;
  forceFallback?: boolean;
}) {
  const [open, setOpen] = useState(embedded),
    [message, setMessage] = useState(""),
    [lens, setLens] = useState("SENIOR_CDCS_CONCISE");
  const [messages, setMessages] = useState<any[]>([]),
    [busy, setBusy] = useState(false),
    [error, setError] = useState(""),
    [trace, setTrace] = useState("");
  const isQueue = context === "queue";
  const metricQuestions: Record<string, string[]> = {
    cfo: [
      "How is blended AI cost per LC calculated?",
      "Why is payback 17.1 versus 17.2 months?",
      "What are P50 and P95 turnaround percentiles?",
    ],
    ciso: [
      "What does India residency measure?",
      "What do SHA-256 integrity conflicts mean?",
      "Explain the runtime AI flags.",
    ],
    cro: [
      "Explain false-positive dismissal rate and its thresholds.",
      "How do golden recall and precision differ?",
      "What is the difference between Blind-QA selection and completion?",
    ],
  };
  const movable = useMovablePanel(isQueue && open);
  const [caseContext, setCaseContext] = useState<any>(null);
  const [selectedCase, setSelectedCase] = useState("");
  const composer = useRef<HTMLInputElement>(null);
  const launcher = useRef<HTMLButtonElement>(null);
  useEffect(() => {
    if (!isQueue || !open) return;
    let active = true;
    api("/assistant/context?current_page=%2Fqueue")
      .then((data) => {
        if (active) setCaseContext(data);
      })
      .catch((e) => {
        if (active) setError(e.message);
      });
    composer.current?.focus();
    return () => {
      active = false;
    };
  }, [isQueue, open]);
  useEffect(() => {
    if (!isQueue) return;
    const key = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setOpen((value) => !value);
      }
      if (e.key === "Escape" && open) {
        setOpen(false);
        requestAnimationFrame(() => launcher.current?.focus());
      }
    };
    window.addEventListener("keydown", key);
    return () => window.removeEventListener("keydown", key);
  }, [isQueue, open]);
  const bottom = useRef<HTMLDivElement>(null);
  useEffect(() => {
    bottom.current?.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }, [messages]);
  async function send(value = message) {
    if (!value.trim() || busy || (isQueue && !caseContext)) return;
    setMessage("");
    setBusy(true);
    setError("");
    setMessages((m) => [
      ...m,
      { role: "user", text: value },
      { role: "assistant", text: "" },
    ]);
    try {
      await stream(
        "/chat",
        {
          message: value,
          lc_id: isQueue ? selectedCase || null : lcId,
          lens,
          context: isQueue ? "portal_assistant" : context,
          ...(context !== "workbench"
            ? {
                current_page: isQueue
                  ? "/queue"
                  : ["cfo", "ciso", "cro"].includes(context)
                    ? "/exec/" + context
                    : "/" + context,
                history: messages
                  .filter((m) => m.text)
                  .slice(-4)
                  .map((m) => `${m.role}: ${m.text.slice(0, 1400)}`),
              }
            : {}),
          force_fallback: forceFallback,
        },
        (e) => {
          if (e.event === "trace") setTrace(e.agent + " · " + e.message);
          if (e.event === "token")
            setMessages((m) =>
              m.map((v, i) =>
                i === m.length - 1 ? { ...v, text: v.text + e.text } : v,
              ),
            );
          if (e.event === "complete")
            setMessages((m) =>
              m.map((v, i) => (i === m.length - 1 ? { ...v, ...e } : v)),
            );
        },
      );
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  if (!open)
    return (
      <button
        ref={launcher}
        className={"copilot-dock" + (isQueue ? " queue-copilot-launcher" : "")}
        onClick={() => setOpen(true)}
        aria-label={isQueue ? "Open Portal Assistant" : undefined}
        title={
          isQueue
            ? "Open Portal Assistant · Shortcut: Ctrl + K (⌘ + K on Mac)"
            : undefined
        }
        aria-keyshortcuts={isQueue ? "Control+k Meta+k" : undefined}
        aria-expanded={false}
      >
        <span className="icon-box">
          {isQueue ? <CopilotCompanion size={38} /> : <Sparkles size={21} />}
        </span>
        <span>
          Ask your {context === "queue" ? "Queue" : context.toUpperCase()}{" "}
          Portal Assistant
          <span className="muted dock-hint">
            {" "}
            · grounded guidance, human decisions
          </span>
        </span>
      </button>
    );
  return (
    <section
      ref={isQueue ? movable.panel : undefined}
      style={
        isQueue && movable.position
          ? {
              left: movable.position.x,
              top: movable.position.y,
              right: "auto",
              bottom: "auto",
              width: movable.position.width,
              height: movable.position.height,
              borderRadius: 18,
            }
          : undefined
      }
      className={
        (embedded ? "copilot embedded" : "copilot floating") +
        (isQueue ? " queue-copilot-panel" : "")
      }
      role={isQueue ? "dialog" : undefined}
      aria-label={isQueue ? "Portal Assistant" : undefined}
    >
      <div className="card-head">
        <h3>
          {isQueue ? (
            <button
              type="button"
              className="copilot-drag-handle"
              aria-label="Move Portal Assistant"
              title="Drag to move; arrow keys move the panel"
              {...movable.handle}
            >
              <GripVertical size={18} />
              <CopilotCompanion size={27} thinking={busy} />
              Portal Assistant
            </button>
          ) : (
            <>
              <Sparkles size={18} />
              {isQueue
                ? "Portal Assistant"
                : context === "workbench"
                  ? "Evidence Copilot"
                  : "Portal Assistant"}
            </>
          )}
        </h3>
        {isQueue && (
          <button
            type="button"
            className="icon-button"
            aria-label="Dock copilot to right"
            title="Dock to right"
            onClick={movable.reset}
            disabled={!movable.position}
          >
            <PanelRight size={17} />
          </button>
        )}
        {!embedded && (
          <button
            className="icon-button"
            aria-label="Close copilot"
            onClick={() => setOpen(false)}
          >
            <X size={18} />
          </button>
        )}
      </div>
      {isQueue && (
        <>
          <p className="queue-copilot-subtitle">
            Your queue, with a clearer next step.
          </p>
          <label className="copilot-case-label">
            Presentation context
            <select
              aria-label="Copilot presentation context"
              value={selectedCase}
              disabled={busy}
              onChange={(e) => {
                setSelectedCase(e.target.value);
                setMessages([]);
                setTrace("");
                setError("");
              }}
            >
              <option value="">General queue guidance</option>
              {caseContext?.presentations.map((p: any) => (
                <option key={p.id} value={p.id}>
                  {p.id} · {p.exporter}
                </option>
              ))}
            </select>
          </label>
        </>
      )}
      {!isQueue && (
        <select
          aria-label="Response lens"
          value={lens}
          onChange={(e) => setLens(e.target.value)}
        >
          {lensOptions.map(([v, l]) => (
            <option key={v} value={v}>
              {l}
            </option>
          ))}
        </select>
      )}
      {context === "workbench" && (
        <p className="muted">
          Grounded in this presentation’s PDFs &amp; LC terms
        </p>
      )}
      <div className="chat-messages">
        {!messages.length && (
          <div className="chat-welcome">
            <div className="orb">
              {isQueue ? (
                <CopilotCompanion size={64} />
              ) : (
                <Sparkles size={28} />
              )}
            </div>
            <h3>
              {isQueue
                ? "What needs your attention?"
                : metricQuestions[context]
                  ? "Understand your dashboard metrics."
                  : "Evidence at your fingertips."}
            </h3>
            <p>
              {isQueue
                ? "Find your next step, understand a hold, or choose a case for workflow guidance."
                : metricQuestions[context]
                  ? "Ask about definitions, formulas, targets and interpretation, grounded in your role's knowledge base."
                  : "Ask about citations, UCP rules or the next review step."}
            </p>
            {isQueue ? (
              <div className="queue-copilot-prompts">
                {[
                  "How should I prioritize the queue?",
                  "What requires Financial Crime review?",
                  "What is my next review step?",
                ].map((question) => (
                  <button
                    key={question}
                    className="suggestion"
                    disabled={!caseContext || busy}
                    onClick={() => send(question)}
                  >
                    {question}
                    <span aria-hidden="true">↗</span>
                  </button>
                ))}
              </div>
            ) : metricQuestions[context] ? (
              <div className="queue-copilot-suggestions">
                {metricQuestions[context].map((question) => (
                  <button
                    key={question}
                    className="suggestion"
                    onClick={() => send(question)}
                  >
                    {question}
                  </button>
                ))}
              </div>
            ) : (
              <button
                className="suggestion"
                onClick={() =>
                  send(
                    lcId
                      ? "Explain the evidence requiring my review."
                      : "Explain the key controls and next steps for this screen.",
                  )
                }
              >
                {lcId
                  ? "Walk me through this presentation"
                  : "Give me a quick briefing"}
              </button>
            )}
          </div>
        )}
        {messages.map((m, i) => (
          <div key={i} className={"chat-message " + m.role}>
            <small>{m.role === "user" ? "YOU" : "COASTAL COPILOT"}</small>
            <p>{m.text || "Checking source evidence…"}</p>
            {m.citations?.map((c: any, j: number) => (
              <blockquote key={j}>
                “{c.verbatim_quote}”
                <cite>
                  {c.doc_name}
                  {context === "workbench" && ` · p${c.page_number}`}
                </cite>
              </blockquote>
            ))}
            {m.gateway && <ModelBadge gateway={m.gateway} />}
            {context !== "workbench" && (
              <AssistantFallbackNotice gateway={m.gateway} critic={m.critic} />
            )}
            {context !== "workbench" &&
              m.actions?.map((action: any) => (
                <Link
                  className="copilot-action"
                  key={action.path}
                  to={action.path}
                >
                  {action.label} ↗
                </Link>
              ))}
          </div>
        ))}
        <div ref={bottom} />
      </div>
      {trace && (
        <details className="trace-pill">
          <summary>
            <Activity size={13} /> Agent & critique trace
          </summary>
          <p>{trace}</p>
        </details>
      )}
      <ErrorBox error={error} />
      <form
        className="chat-input"
        onSubmit={(e) => {
          e.preventDefault();
          send();
        }}
      >
        <input
          ref={composer}
          aria-label="Copilot message"
          placeholder="Ask a source-grounded question…"
          value={message}
          onChange={(e) => setMessage(e.target.value)}
        />
        <button
          aria-label="Send message"
          disabled={busy || !message.trim() || (isQueue && !caseContext)}
        >
          {busy ? (
            <LoaderCircle className="spin" size={18} />
          ) : (
            <Send size={18} />
          )}
        </button>
      </form>
      <small className="muted">
        {isQueue
          ? "Answers cite reviewed guidance. Final decisions stay with you."
          : "Assistive guidance · every response passes the critic"}
      </small>
      {isQueue && (
        <button
          type="button"
          className="copilot-resize-handle"
          aria-label="Resize Portal Assistant"
          title="Drag to resize; arrow keys adjust width and height"
          {...movable.resizeHandle}
        >
          <span aria-hidden="true">⤢</span>
        </button>
      )}
    </section>
  );
}

export function AudioBrief({ route }: { route: string }) {
  const [playing, setPlaying] = useState(false),
    [speed, setSpeed] = useState(1);
  const utterance = useRef<SpeechSynthesisUtterance | null>(null);
  useEffect(() => {
    const stop = () => {
      utterance.current = null;
      setPlaying(false);
    };
    window.addEventListener("coastal-voice-stop", stop);
    return () => window.removeEventListener("coastal-voice-stop", stop);
  }, []);
  useEffect(() => {
    window.speechSynthesis?.cancel();
    setPlaying(false);
    return () => {
      window.speechSynthesis?.cancel();
    };
  }, [route]);
  function play() {
    if (!("speechSynthesis" in window)) return;
    if (playing) {
      speechSynthesis.pause();
      setPlaying(false);
      return;
    }
    if (speechSynthesis.paused && utterance.current) {
      speechSynthesis.resume();
      setPlaying(true);
      return;
    }
    stopVoice();
    const section = route.includes("assistant")
      ? "AI Portal Assistant"
      : route.includes("exec")
        ? "the executive oversight dashboard"
        : route.includes("workbench")
          ? "your cited document workbench"
          : "the intraday triage queue";
    const u = new SpeechSynthesisUtterance(
      `Welcome to Coastal Pulse. You are viewing ${section}. Digital portal presentations bypass the two P M hold. Inspect every source citation, review potential discrepancies and complete three minutes of active document examination. Sanctions hits stay locked for Financial Crime. A qualified checker retains every final legal decision.`,
    );
    u.rate = speed;
    u.onend = () => {
      if (utterance.current === u) {
        utterance.current = null;
        setPlaying(false);
      }
    };
    u.onerror = u.onend;
    utterance.current = u;
    speechSynthesis.speak(u);
    setPlaying(true);
  }
  return (
    <div className="audio-pill" data-sound-control>
      <button
        aria-label={playing ? "Pause audio briefing" : "Play audio briefing"}
        onClick={play}
      >
        {playing ? <Pause size={13} /> : <Play size={13} fill="currentColor" />}
      </button>
      <div className={"waveform " + (playing ? "playing" : "")}>
        {[12, 20, 14, 23, 11, 17].map((h, i) => (
          <span key={i} style={{ height: h, animationDelay: `${i * 0.12}s` }} />
        ))}
      </div>
      <span>Audio brief</span>
      <button
        className="speed"
        onClick={() => {
          const v = speed === 1 ? 1.25 : 1;
          setSpeed(v);
          stopVoice();
          setPlaying(false);
        }}
      >
        {speed.toFixed(speed === 1 ? 1 : 2)}×
      </button>
    </div>
  );
}
export function Trace({ steps }: { steps: any[] }) {
  return (
    <div className="trace-list">
      {steps.map((s, i) => (
        <div key={i}>
          <span
            className={"trace-check " + (s.status === "BLOCKED" ? "rose" : "")}
          >
            {s.status === "BLOCKED" ? <X size={13} /> : <Check size={13} />}
          </span>
          <div>
            <strong>{s.agent}</strong>
            <p>{s.message}</p>
          </div>
        </div>
      ))}
    </div>
  );
}
