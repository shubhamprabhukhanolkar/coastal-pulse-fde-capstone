import { useState, useEffect, useRef } from "react";
import { Link, useLocation } from "react-router-dom";
import {
  Send,
  Plus,
  ChevronDown,
  BookOpen,
  ShieldCheck,
  Sparkles,
  CornerDownLeft,
  Check,
  CircleHelp,
} from "lucide-react";
import { motion, useReducedMotion } from "framer-motion";
import { api, stream, User } from "./api";
import { ErrorBox, Badge } from "./components";
import "./portal-assistant.css";

export function RobotIcon({
  size = 22,
  thinking = false,
}: {
  size?: number;
  thinking?: boolean;
}) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 32 32"
      fill="none"
      aria-hidden="true"
      className={"portal-robot " + (thinking ? "is-thinking" : "")}
    >
      <path
        d="M16 5V2.5"
        stroke="currentColor"
        strokeWidth="1.7"
        strokeLinecap="round"
      />
      <circle
        cx="16"
        cy="2.5"
        r="1.5"
        fill="currentColor"
        className="robot-beacon"
      />
      <rect
        x="5"
        y="7"
        width="22"
        height="19"
        rx="7"
        stroke="currentColor"
        strokeWidth="1.6"
        fill="currentColor"
        fillOpacity=".07"
      />
      <rect
        x="8"
        y="11"
        width="16"
        height="9"
        rx="4"
        fill="currentColor"
        fillOpacity=".13"
      />
      <g className="robot-eyes">
        <rect
          x="11"
          y="13.5"
          width="3"
          height="4"
          rx="1.5"
          fill="currentColor"
        />
        <rect
          x="18"
          y="13.5"
          width="3"
          height="4"
          rx="1.5"
          fill="currentColor"
        />
      </g>
      <path
        d="M13 23h6M2.5 13v7M29.5 13v7M11 29h10"
        stroke="currentColor"
        strokeWidth="1.7"
        strokeLinecap="round"
      />
    </svg>
  );
}

type Message = {
  role: "user" | "assistant";
  text: string;
  sources?: any[];
  actions?: any[];
  gateway?: any;
  critic?: string;
};
export default function PortalAssistant({ user }: { user: User }) {
  const location = useLocation();
  const from =
    (location.state as { from?: string } | null)?.from || "/assistant";
  const initialLC = from.match(/^\/workbench\/([^/]+)$/)?.[1] || "";
  const [lcId, setLcId] = useState(initialLC),
    [context, setContext] = useState<any>(null),
    [category, setCategory] = useState("Recommended");
  const [message, setMessage] = useState(""),
    [messages, setMessages] = useState<Message[]>([]),
    [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  const [trace, setTrace] = useState(""),
    [showKnowledge, setShowKnowledge] = useState(false),
    [refreshId, setRefreshId] = useState(0);
  const thread = useRef<HTMLDivElement>(null),
    input = useRef<HTMLTextAreaElement>(null),
    requestId = useRef(0);
  const reducedMotion = useReducedMotion();
  useEffect(() => {
    let active = true;
    setError("");
    api(
      "/assistant/context?current_page=" +
        encodeURIComponent(from) +
        (lcId ? "&lc_id=" + encodeURIComponent(lcId) : ""),
    )
      .then((c) => {
        if (active) setContext(c);
      })
      .catch((e) => {
        if (active) {
          setContext(null);
          setError(e.message);
        }
      });
    return () => {
      active = false;
    };
  }, [lcId, from, refreshId]);
  useEffect(() => {
    const el = thread.current;
    if (el)
      el.scrollTo({
        top: el.scrollHeight,
        behavior: reducedMotion ? "instant" : "smooth",
      });
  }, [messages, busy, reducedMotion]);
  useEffect(() => {
    const onFocus = () => setRefreshId((v) => v + 1);
    window.addEventListener("focus", onFocus);
    return () => {
      window.removeEventListener("focus", onFocus);
      requestId.current++;
    };
  }, []);
  async function send(text = message) {
    if (!text.trim() || busy || !context) return;
    const current = ++requestId.current;
    setMessage("");
    setBusy(true);
    setError("");
    setTrace("Retrieving reviewed knowledge…");
    setMessages((m) => [
      ...m,
      { role: "user", text: text.trim() },
      { role: "assistant", text: "" },
    ]);
    try {
      await stream(
        "/chat",
        {
          message: text.trim(),
          context: "portal_assistant",
          lc_id: lcId || null,
          current_page: from,
        },
        (e) => {
          if (requestId.current !== current) return;
          if (e.event === "trace")
            setTrace(
              e.message === "KNOWLEDGE_GAP"
                ? "Knowledge coverage checked"
                : "Knowledge sources verified",
            );
          if (e.event === "token")
            setMessages((m) =>
              m.map((v, i) =>
                i === m.length - 1 ? { ...v, text: v.text + e.text } : v,
              ),
            );
          if (e.event === "complete") {
            setMessages((m) =>
              m.map((v, i) => (i === m.length - 1 ? { ...v, ...e } : v)),
            );
            setRefreshId((v) => v + 1);
          }
        },
      );
    } catch (e) {
      if (requestId.current === current) {
        setError((e as Error).message);
        setMessages((m) => m.filter((v, i) => i !== m.length - 1 || v.text));
        setMessage(text);
      }
    } finally {
      if (requestId.current === current) {
        setBusy(false);
        input.current?.focus();
      }
    }
  }
  const categories = [
    "Recommended",
    ...Array.from(
      new Set<string>((context?.prompts || []).map((p: any) => p.category)),
    ),
  ];
  const recommended = new Set([
    context?.next_record_id,
    "purpose",
    "pipeline",
    "providers",
    "assistant",
  ]);
  const prompts = (context?.prompts || [])
    .filter((p: any) =>
      category === "Recommended"
        ? recommended.has(p.id)
        : p.category === category,
    )
    .slice(0, 6);
  const roleName =
    user.role === "CHECKER"
      ? "Trade Operations · Senior CDCS"
      : user.role + " workspace";
  return (
    <div className="portal-assistant-page">
      <div className="page-heading">
        <div>
          <div className="eyebrow">YOUR WORKSPACE / YOUR NEXT STEP</div>
          <h1>AI Portal Assistant</h1>
          <p>Clear answers. Guided next steps. Knowledge you can trace.</p>
        </div>
        <Badge tone="teal">
          <ShieldCheck size={14} />
          Grounded in portal knowledge
        </Badge>
      </div>
      <div className="portal-assistant-grid">
        <section
          className="portal-conversation"
          aria-label="AI Portal Assistant conversation"
        >
          <header className="portal-chat-header">
            <span className="portal-avatar small">
              <RobotIcon size={30} thinking={busy} />
            </span>
            <div>
              <h2>Coastal Assistant</h2>
              <p>
                {busy
                  ? "Finding your next step…"
                  : "Here to help you find your flow"}
              </p>
            </div>
            <button
              className="icon-button"
              title="Start a new conversation"
              aria-label="New conversation"
              disabled={busy}
              onClick={() => {
                setMessages([]);
                setError("");
                setMessage("");
                input.current?.focus();
              }}
            >
              <Plus size={20} />
            </button>
          </header>
          <div
            className="portal-thread"
            ref={thread}
            role="log"
            aria-live="polite"
            aria-relevant="additions"
            aria-busy={busy}
          >
            {!messages.length && (
              <div className="portal-welcome">
                <div className="portal-avatar hero">
                  <div className="robot-halo" />
                  <RobotIcon size={76} />
                </div>
                <Badge tone="accent">A LITTLE GUIDANCE GOES A LONG WAY</Badge>
                <h2>
                  Hello, {user.name.split(" ")[0]}.<br />
                  What can I help you navigate?
                </h2>
                <p>
                  From your first presentation to the finer points of the
                  process,
                  <br className="portal-desktop-break" /> let’s make the next
                  step clear.
                </p>
                <div className="portal-start-cards">
                  <button
                    onClick={() => send("What should I do next?")}
                    disabled={!context || busy}
                  >
                    <Sparkles size={18} />
                    <strong>Guide my next step</strong>
                    <span>Based on your role & workflow</span>
                  </button>
                  <button
                    onClick={() =>
                      send("How does a presentation move through the system?")
                    }
                    disabled={!context || busy}
                  >
                    <BookOpen size={18} />
                    <strong>Understand the process</strong>
                    <span>From intake to human review</span>
                  </button>
                </div>
              </div>
            )}
            {messages.map((m, i) => (
              <motion.article
                key={i}
                initial={reducedMotion ? false : { opacity: 0, y: 12 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.22 }}
                className={"portal-message " + m.role}
              >
                <span
                  className={
                    m.role === "assistant"
                      ? "portal-message-avatar"
                      : "portal-user-avatar"
                  }
                >
                  {m.role === "assistant" ? (
                    <RobotIcon
                      size={22}
                      thinking={busy && i === messages.length - 1}
                    />
                  ) : (
                    user.name[0]
                  )}
                </span>
                <div className="portal-message-content">
                  <small>
                    {m.role === "assistant" ? "COASTAL ASSISTANT" : "YOU"}
                  </small>
                  {m.text ? (
                    <div className="portal-answer">
                      {m.text.split("\n\n").map((paragraph, j) => (
                        <p key={j}>{paragraph}</p>
                      ))}
                    </div>
                  ) : (
                    <div
                      className="robot-processing"
                      role="status"
                      aria-label="Assistant is thinking"
                    >
                      <span />
                      <span />
                      <span />
                      <span />
                      <span />
                      <small>Consulting the knowledge base</small>
                    </div>
                  )}
                  {m.sources?.length ? (
                    <div className="portal-sources">
                      {m.sources.map((s) => (
                        <details key={s.id}>
                          <summary>
                            <BookOpen size={12} />
                            {s.title}
                            <ChevronDown size={12} />
                          </summary>
                          <p>{s.quote}</p>
                          <small>
                            {s.file} · {s.id}
                          </small>
                        </details>
                      ))}
                    </div>
                  ) : null}
                  {m.actions?.length ? (
                    <div className="portal-answer-actions">
                      {m.actions.map((a) => (
                        <Link
                          className="button secondary"
                          key={a.path}
                          to={a.path}
                        >
                          {a.label}
                        </Link>
                      ))}
                    </div>
                  ) : null}
                  {m.gateway && (
                    <span className="portal-answer-status">
                      <Check size={12} />
                      {m.critic === "KNOWLEDGE_GAP"
                        ? "Outside available knowledge"
                        : "Source-verified guidance"}
                      <span>·</span>
                      {m.gateway.mode === "LIVE"
                        ? "AI-assisted retrieval"
                        : "Local knowledge"}
                    </span>
                  )}
                </div>
              </motion.article>
            ))}
          </div>
          <div className="portal-composer">
            <div
              className="portal-chip-categories"
              role="tablist"
              aria-label="Question categories"
            >
              {categories.map((c) => (
                <button
                  key={c}
                  role="tab"
                  aria-selected={category === c}
                  onClick={() => setCategory(c)}
                >
                  {c}
                </button>
              ))}
            </div>
            <div className="portal-prompt-chips">
              {prompts.map((p: any) => (
                <button
                  disabled={busy}
                  key={p.id}
                  onClick={() => send(p.question)}
                >
                  {p.question}
                </button>
              ))}
            </div>
            <ErrorBox error={error} />
            <form
              onSubmit={(e) => {
                e.preventDefault();
                send();
              }}
              className="portal-input"
            >
              <textarea
                ref={input}
                aria-label="Ask AI Portal Assistant"
                rows={2}
                maxLength={3000}
                value={message}
                placeholder="Ask how to use the portal, or how the process works…"
                onChange={(e) => setMessage(e.target.value)}
                onKeyDown={(e) => {
                  if (
                    e.key === "Enter" &&
                    !e.shiftKey &&
                    !e.nativeEvent.isComposing
                  ) {
                    e.preventDefault();
                    send();
                  }
                }}
              />
              <button
                className="primary"
                disabled={busy || !message.trim() || !context}
                aria-label="Send question"
              >
                <Send size={18} />
              </button>
            </form>
            <div className="portal-composer-footer">
              <span>
                <ShieldCheck size={12} />
                Guidance only · human decisions
              </span>
              <span>
                {busy ? (
                  trace
                ) : (
                  <>
                    <CornerDownLeft size={12} />
                    Enter to send · Shift + Enter for a new line
                  </>
                )}
              </span>
            </div>
          </div>
        </section>
        <aside className="portal-context-panel">
          <section className="card portal-role-card">
            <div className="eyebrow">YOUR CONNECTED WORKSPACE</div>
            <div className="portal-profile">
              <span className="avatar">
                {user.name
                  .split(" ")
                  .map((s) => s[0])
                  .join("")}
              </span>
              <div>
                <strong>{user.name}</strong>
                <p>{roleName}</p>
              </div>
            </div>
            <Badge tone="blue">Centre {user.centre_id} · verified access</Badge>
            <label>
              Presentation context
              <select
                aria-label="Assistant presentation context"
                value={lcId}
                disabled={busy}
                onChange={(e) => {
                  setContext(null);
                  setLcId(e.target.value);
                }}
              >
                <option value="">General portal guidance</option>
                {context?.presentations.map((p: any) => (
                  <option key={p.id} value={p.id}>
                    {p.id} · {p.exporter}
                  </option>
                ))}
              </select>
            </label>
            {context?.presentation && (
              <div className="portal-state">
                <strong>
                  {context.presentation.triage_lane.replaceAll("_", " ")}
                </strong>
                <span>
                  {context.presentation.pending_findings} pending findings ·{" "}
                  {context.presentation.active_review_seconds}s active review
                </span>
              </div>
            )}
          </section>
          <section className="card portal-next-step">
            <span className="portal-step-icon">
              <Sparkles size={19} />
            </span>
            <div className="eyebrow">YOUR RECOMMENDED NEXT STEP</div>
            <h3>{context?.next_step.title || "Checking your workflow…"}</h3>
            <p>
              {context?.next_step.answer ||
                "Role and presentation context are verified by the server."}
            </p>
            <button
              className="secondary full"
              disabled={!context || busy}
              onClick={() => send("What should I do next?")}
            >
              Walk me through it
            </button>
            <small>{context?.next_step.source}</small>
          </section>
          <section className="portal-knowledge">
            <button
              aria-expanded={showKnowledge}
              onClick={() => setShowKnowledge(!showKnowledge)}
            >
              <BookOpen size={17} />
              <strong>Two sources. One clear answer.</strong>
              <ChevronDown size={16} />
            </button>
            <p>
              Reviewed portal guidance and business process knowledge. Every
              answer shows its sources.
            </p>
            {showKnowledge && (
              <div>
                <span>portal_guide_kb.md</span>
                <small>Navigation, roles & exact next actions</small>
                <span>business_process_kb.md</span>
                <small>Rules, architecture & troubleshooting</small>
              </div>
            )}
            <div className="portal-boundary">
              <CircleHelp size={16} />
              <p>
                For questions beyond these sources, I’ll tell you what’s
                missing. Final legal decisions stay with qualified people.
              </p>
            </div>
          </section>
        </aside>
      </div>
    </div>
  );
}
