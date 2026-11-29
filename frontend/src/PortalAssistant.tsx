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
  MessageCircleQuestion,
  House,
  Mic,
  Square,
  Volume2,
} from "lucide-react";
import { motion, useReducedMotion } from "framer-motion";
import { api, stream, User } from "./api";
import {
  AudioBrief,
  ErrorBox,
  ModelBadge,
  AssistantFallbackNotice,
} from "./components";
import "./portal-assistant.css";
import { stopVoice, useAssistantVoice } from "./useAssistantVoice";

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
  const preferenceKey = `coastal_faq_${user.id}`;
  const [suggestionsEnabled, setSuggestionsEnabled] = useState(() => {
    try {
      return localStorage.getItem(preferenceKey) !== "false";
    } catch {
      return true;
    }
  });
  const [message, setMessage] = useState(""),
    [messages, setMessages] = useState<Message[]>([]),
    [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  const [trace, setTrace] = useState(""),
    [refreshId, setRefreshId] = useState(0);
  const thread = useRef<HTMLDivElement>(null),
    input = useRef<HTMLTextAreaElement>(null),
    requestId = useRef(0);
  const reducedMotion = useReducedMotion();
  const voice = useAssistantVoice(setMessage);
  function returnHome() {
    stopVoice();
    setMessages([]);
    setMessage("");
    setError("");
    setTrace("");
    input.current?.focus();
  }
  useEffect(() => {
    try {
      localStorage.setItem(preferenceKey, String(suggestionsEnabled));
    } catch {
      /* Storage can be unavailable in private browsing. */
    }
  }, [preferenceKey, suggestionsEnabled]);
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
    stopVoice();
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
          history: messages
            .filter((m) => m.text)
            .slice(-4)
            .map((m) => `${m.role}: ${m.text.slice(0, 1400)}`),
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
    "evidence",
  ]);
  const prompts = (context?.prompts || [])
    .filter((p: any) =>
      category === "Recommended"
        ? recommended.has(p.id)
        : p.category === category,
    )
    .slice(0, 6);
  return (
    <div className="portal-assistant-page">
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
              <h1>AI Portal Assistant</h1>
              <p>
                {busy
                  ? "Finding your next step…"
                  : "Here to help you find your flow"}
              </p>
            </div>
            <div className="portal-brief-control">
              <AudioBrief route="/assistant" />
            </div>
            <label className="portal-header-context">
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
            <button
              className="icon-button"
              title="Start a new conversation"
              aria-label="New conversation"
              disabled={busy}
              onClick={returnHome}
            >
              <Plus size={20} />
            </button>
          </header>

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
                <h2>Hello, {user.name.split(" ")[0]}.</h2>
                <p>What can I help you navigate?</p>
                <div className="portal-start-cards">
                  <button
                    onClick={() => send("What should I do next?")}
                    disabled={!context || busy}
                  >
                    <Sparkles size={18} />
                    <strong>Guide my next step</strong>
                  </button>
                  <button
                    onClick={() =>
                      send("How does a presentation move through the system?")
                    }
                    disabled={!context || busy}
                  >
                    <BookOpen size={18} />
                    <strong>Understand the process</strong>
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
                      <ModelBadge gateway={m.gateway} />
                      {voice.canRead && (
                        <button
                          type="button"
                          className="portal-voice-button"
                          data-sound-control
                          aria-label={
                            voice.reading === i
                              ? "Stop reading answer"
                              : "Read answer aloud"
                          }
                          aria-pressed={voice.reading === i}
                          onClick={() => voice.read(i, m.text)}
                        >
                          {voice.reading === i ? (
                            <Square size={14} />
                          ) : (
                            <Volume2 size={14} />
                          )}
                          {voice.reading === i ? "Stop" : "Read aloud"}
                        </button>
                      )}
                    </span>
                  )}
                  <AssistantFallbackNotice
                    gateway={m.gateway}
                    critic={m.critic}
                  />
                </div>
              </motion.article>
            ))}
          </div>
          <div className="portal-composer">
            {!messages.length && (
              <div className="portal-suggestion-tools">
                <label className="portal-topic-select">
                  <span>Topic</span>
                  <select
                    aria-label="Question topic"
                    value={category}
                    onChange={(e) => setCategory(e.target.value)}
                  >
                    {categories.map((c) => (
                      <option key={c} value={c}>
                        {c}
                      </option>
                    ))}
                  </select>
                </label>
                <button
                  type="button"
                  role="switch"
                  aria-label="Show suggested questions"
                  aria-checked={suggestionsEnabled}
                  aria-controls="portal-faq-grid"
                  className="portal-suggestion-switch"
                  onClick={() => setSuggestionsEnabled((v) => !v)}
                >
                  <span className="faq-switch-track">
                    <span />
                  </span>
                  <span>Suggestions</span>
                </button>
              </div>
            )}
            {!messages.length && suggestionsEnabled && (
              <motion.div
                id="portal-faq-grid"
                className="portal-faq-grid"
                role="region"
                aria-label="Suggested questions"
                initial={reducedMotion ? false : { opacity: 0, y: 6 }}
                animate={{ opacity: 1, y: 0 }}
              >
                {prompts.map((p: any) => (
                  <button
                    disabled={busy || !context}
                    key={p.id}
                    onClick={() => send(p.question)}
                  >
                    <MessageCircleQuestion size={16} />
                    <span>{p.question}</span>
                  </button>
                ))}
              </motion.div>
            )}
            <ErrorBox error={error} />
            {voice.notice && (
              <p className="portal-voice-notice" role="status">
                {voice.notice}
              </p>
            )}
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
                readOnly={voice.listening}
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
                type="button"
                className="portal-home-button portal-mic-button"
                data-sound-control
                aria-label={
                  voice.listening ? "Stop dictation" : "Start voice dictation"
                }
                aria-pressed={voice.listening}
                disabled={busy || !voice.canDictate}
                title={
                  voice.canDictate
                    ? "Dictate a draft. Your browser may process audio online."
                    : "Voice dictation is not supported by this browser. Type your question instead."
                }
                onClick={() => voice.dictate(message)}
              >
                {voice.listening ? <Square size={18} /> : <Mic size={18} />}
              </button>
              {messages.length > 0 && (
                <button
                  type="button"
                  className="portal-home-button"
                  aria-label="Back to assistant home"
                  title="Back to assistant home"
                  disabled={busy}
                  onClick={returnHome}
                >
                  <House size={18} />
                </button>
              )}
              <button
                className="primary"
                disabled={busy || !message.trim() || !context}
                aria-label="Send question"
              >
                <Send size={18} />
              </button>
            </form>
            <p className="portal-voice-hint" role="status">
              {voice.listening
                ? "Listening… Stop to edit your draft before sending."
                : voice.canDictate
                  ? "Mic: dictate a draft · Your browser may process audio online."
                  : "Voice dictation unavailable in this browser · Type your question."}
            </p>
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
      </div>
    </div>
  );
}
