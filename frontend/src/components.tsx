import { useState, useEffect, useRef, ReactNode } from "react";
import {
  Sparkles,
  Send,
  X,
  Play,
  Pause,
  Volume2,
  VolumeX,
  Check,
  LoaderCircle,
  AlertCircle,
  Activity,
} from "lucide-react";
import { motion } from "framer-motion";
import { stream } from "./api";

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
export function Notice({ children }: { children: ReactNode }) {
  return (
    <div className="notice">
      <AlertCircle size={16} />
      {children}
    </div>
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
}: {
  title: string;
  value: ReactNode;
  sub: string;
  tone?: string;
  icon: ReactNode;
}) {
  return (
    <Card className={"kpi " + tone}>
      <div className="kpi-top">
        <span className="icon-box">{icon}</span>
        <span className="kpi-context">PILOT CENTRE 1</span>
      </div>
      <div className="kpi-value">
        {value}
        <svg viewBox="0 0 100 38" aria-hidden="true">
          <path d="M1 33 L17 28 L31 30 L47 20 L62 23 L77 11 L99 3" />
        </svg>
      </div>
      <h3>{title}</h3>
      <p>{sub}</p>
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
  const bottom = useRef<HTMLDivElement>(null);
  useEffect(() => {
    bottom.current?.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }, [messages]);
  async function send(value = message) {
    if (!value.trim() || busy) return;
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
          lc_id: lcId,
          lens,
          context,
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
      <button className="copilot-dock" onClick={() => setOpen(true)}>
        <span className="icon-box">
          <Sparkles size={21} />
        </span>
        <span>
          Ask your {context === "queue" ? "Queue" : context.toUpperCase()}{" "}
          Copilot
          <span className="muted dock-hint">
            {" "}
            · grounded guidance, human decisions
          </span>
        </span>
        <span className="key">⌘ K</span>
      </button>
    );
  return (
    <section className={embedded ? "copilot embedded" : "copilot floating"}>
      <div className="card-head">
        <h3>
          <Sparkles size={18} />
          {context === "workbench"
            ? "LC Copilot"
            : context.toUpperCase() + " Copilot"}
        </h3>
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
      <div className="chat-messages">
        {!messages.length && (
          <div className="chat-welcome">
            <div className="orb">
              <Sparkles size={28} />
            </div>
            <h3>Evidence at your fingertips.</h3>
            <p>Ask about citations, UCP rules or the next review step.</p>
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
                  {c.doc_name} · p{c.page_number}
                </cite>
              </blockquote>
            ))}
            {m.gateway && (
              <Badge tone="blue">
                {m.gateway.mode} · {m.gateway.provider}
              </Badge>
            )}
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
          aria-label="Copilot message"
          placeholder="Ask a source-grounded question…"
          value={message}
          onChange={(e) => setMessage(e.target.value)}
        />
        <button aria-label="Send message" disabled={busy || !message.trim()}>
          {busy ? (
            <LoaderCircle className="spin" size={18} />
          ) : (
            <Send size={18} />
          )}
        </button>
      </form>
      <small className="muted">
        Assistive guidance · every response passes the critic
      </small>
    </section>
  );
}

export function AudioBrief({ route }: { route: string }) {
  const [playing, setPlaying] = useState(false),
    [speed, setSpeed] = useState(1),
    [chimes, setChimes] = useState(
      localStorage.getItem("coastal_chimes") === "true",
    );
  const utterance = useRef<SpeechSynthesisUtterance | null>(null);
  useEffect(() => {
    speechSynthesis?.cancel();
    setPlaying(false);
    return () => {
      speechSynthesis?.cancel();
    };
  }, [route]);
  useEffect(() => {
    function chime() {
      if (!chimes) return;
      const ac = new AudioContext(),
        gain = ac.createGain();
      gain.connect(ac.destination);
      gain.gain.setValueAtTime(0.04, ac.currentTime);
      gain.gain.exponentialRampToValueAtTime(0.001, ac.currentTime + 0.7);
      [880, 1320].forEach((f, i) => {
        const o = ac.createOscillator();
        o.frequency.value = f;
        o.connect(gain);
        o.start(ac.currentTime + i * 0.1);
        o.stop(ac.currentTime + 0.7);
      });
      setTimeout(() => ac.close(), 850);
    }
    window.addEventListener("coastal-event", chime);
    return () => window.removeEventListener("coastal-event", chime);
  }, [chimes]);
  function play() {
    if (!("speechSynthesis" in window)) return;
    if (playing) {
      speechSynthesis.pause();
      setPlaying(false);
      return;
    }
    if (speechSynthesis.paused) {
      speechSynthesis.resume();
      setPlaying(true);
      return;
    }
    const section = route.includes("exec")
      ? "the executive oversight dashboard"
      : route.includes("workbench")
        ? "your cited document workbench"
        : "the intraday triage queue";
    const u = new SpeechSynthesisUtterance(
      `Welcome to Coastal Pulse. You are viewing ${section}. Digital portal presentations bypass the two P M hold. Inspect every source citation, review potential discrepancies and complete three minutes of active document examination. Sanctions hits stay locked for Financial Crime. A qualified checker retains every final legal decision.`,
    );
    u.rate = speed;
    u.onend = () => setPlaying(false);
    utterance.current = u;
    speechSynthesis.speak(u);
    setPlaying(true);
  }
  return (
    <div className="audio-pill">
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
      <span>Shift audio brief</span>
      <button
        className="speed"
        onClick={() => {
          const v = speed === 1 ? 1.25 : 1;
          setSpeed(v);
          speechSynthesis.cancel();
          setPlaying(false);
        }}
      >
        {speed.toFixed(speed === 1 ? 1 : 2)}×
      </button>
      <button
        aria-label={chimes ? "Mute event chimes" : "Enable event chimes"}
        onClick={() => {
          localStorage.setItem("coastal_chimes", String(!chimes));
          setChimes(!chimes);
        }}
      >
        {chimes ? <Volume2 size={15} /> : <VolumeX size={15} />}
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
