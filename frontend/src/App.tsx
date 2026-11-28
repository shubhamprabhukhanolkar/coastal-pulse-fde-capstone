import { useEffect, useState } from "react";
import {
  BrowserRouter,
  Routes,
  Route,
  NavLink,
  Navigate,
  useLocation,
  useNavigate,
  Link,
} from "react-router-dom";
import {
  Activity,
  Inbox,
  Bot,
  Network,
  SlidersHorizontal,
  Landmark,
  ShieldCheck,
  Scale,
  Moon,
  Sun,
  LogOut,
  ChevronDown,
  Waves,
  LockKeyhole,
  BriefcaseBusiness,
} from "lucide-react";
import { api, User, getToken } from "./api";
import { Badge, ErrorBox, Loading } from "./components";
import { InterfaceSounds } from "./InterfaceSounds";
import { Queue, Workbench } from "./trade";
import { Agents, Prompts, Executive } from "./pages";
import PortalAssistant, { RobotIcon } from "./PortalAssistant";
import "./style.css";

const nav = [
  ["/queue", "Triage Queue", Inbox],
  ["/workbench/LC-2026-8842", "LC Copilot", Bot],
  ["/agents", "Agent Orchestrator", Network],
  ["/prompts", "Prompt Studio", SlidersHorizontal],
  ["/assistant", "AI Portal Assistant", RobotIcon],
] as const;
export function Brand() {
  return (
    <div className="brand">
      <span className="brand-icon">
        <Waves size={25} />
      </span>
      <div>
        Coastal<span>Pulse</span>
      </div>
    </div>
  );
}
function ThemeToggle({
  theme,
  onToggle,
}: {
  theme: string;
  onToggle: () => void;
}) {
  return (
    <button
      type="button"
      className="theme-toggle"
      aria-label="Toggle light and dark theme"
      aria-pressed={theme === "light"}
      title={theme === "dark" ? "Switch to light mode" : "Switch to dark mode"}
      onClick={onToggle}
    >
      <Moon
        size={16}
        className={`theme-moon ${theme === "dark" ? "selected" : ""}`}
      />
      <Sun
        size={16}
        className={`theme-sun ${theme === "light" ? "selected" : ""}`}
      />
    </button>
  );
}
function Login({
  onLogin,
  theme,
  onToggleTheme,
}: {
  onLogin: (u: User) => void;
  theme: string;
  onToggleTheme: () => void;
}) {
  const [persona, setPersona] = useState("checker"),
    [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  const navigate = useNavigate();
  const personas = [
    ["checker", "Trade Operations", "Senior CDCS Checker", BriefcaseBusiness],
    ["cfo", "Finance", "Chief Financial Officer", Landmark],
    ["ciso", "Security", "Chief Information Security Officer", ShieldCheck],
    ["cro", "Risk & Assurance", "Chief Risk Officer", Scale],
  ] as const;
  async function login() {
    setBusy(true);
    setError("");
    try {
      const r = await api("/auth/login", { persona });
      sessionStorage.setItem("coastal_token", r.access_token);
      onLogin(r.user);
      navigate(persona === "checker" ? "/queue" : "/exec/" + persona);
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className="login">
      <div className="login-story">
        <Brand />
        <Badge tone="teal">COASTAL COMMERCE BANK · CHENNAI PILOT</Badge>
        <h1>
          Trade moves fast.
          <br />
          <span>
            Let confidence
            <br />
            keep pace.
          </span>
        </h1>
        <p>
          A clearer path from presentation to review. Cited intelligence,
          intraday triage, and human judgment at every step.
        </p>
        <div className="login-orbit">
          <div className="orbit o1" />
          <div className="orbit o2" />
          <div className="orbit-center">
            <Waves size={55} />
          </div>
          <span className="orbit-tag t1">
            <ShieldCheck size={17} />
            Human authority
          </span>
          <span className="orbit-tag t2">
            <Activity size={17} />
            Evidence first
          </span>
          <span className="orbit-tag t3">
            <LockKeyhole size={17} />
            Read-only by design
          </span>
        </div>
        <small>ASSISTIVE INTELLIGENCE. ACCOUNTABLE DECISIONS.</small>
      </div>
      <div className="login-form">
        <div className="login-theme-control">
          <ThemeToggle theme={theme} onToggle={onToggleTheme} />
        </div>
        <Badge tone="blue">
          <LockKeyhole size={13} />
          LOCAL DEVELOPMENT ENVIRONMENT
        </Badge>
        <h2>
          Your perspective.
          <br />
          One connected workbench.
        </h2>
        <p>Choose a role to explore the Centre 1 pilot.</p>
        <div className="persona-grid">
          {personas.map(([id, title, subtitle, Icon]) => (
            <button
              key={id}
              className={"persona " + (persona === id ? "selected" : "")}
              onClick={() => setPersona(id)}
            >
              <Icon size={26} />
              <strong>{title}</strong>
              <span>{subtitle}</span>
              {persona === id && <span className="selection-dot" />}
            </button>
          ))}
        </div>
        <ErrorBox error={error} />
        <button
          className="primary login-submit"
          disabled={busy}
          onClick={login}
        >
          {busy ? "Connecting…" : "Enter local workbench"}
        </button>
        <p className="login-disclaimer">
          <LockKeyhole size={15} />
          Local persona simulator. Enterprise SSO is represented for the
          capstone; no external identity provider is connected.
        </p>
        <footer>
          INDIA RESIDENCY SIMULATION <span>•</span> QUALIFIED HUMAN REVIEW
        </footer>
      </div>
    </div>
  );
}
function Shell() {
  const [user, setUser] = useState<User | null>(null),
    [loading, setLoading] = useState(!!getToken()),
    [theme, setTheme] = useState(
      localStorage.getItem("coastal_theme") || "dark",
    );
  const location = useLocation();
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [location.pathname]);
  useEffect(() => {
    document.documentElement.dataset.theme = theme;
    localStorage.setItem("coastal_theme", theme);
  }, [theme]);
  useEffect(() => {
    if (getToken())
      api<User>("/auth/me")
        .then(setUser)
        .catch(() => sessionStorage.removeItem("coastal_token"))
        .finally(() => setLoading(false));
  }, []);
  if (loading) return <Loading />;
  if (!user)
    return (
      <Routes>
        <Route
          path="/login"
          element={
            <Login
              onLogin={setUser}
              theme={theme}
              onToggleTheme={() =>
                setTheme(theme === "dark" ? "light" : "dark")
              }
            />
          }
        />
        <Route path="*" element={<Navigate to="/login" replace />} />
      </Routes>
    );
  function logout() {
    sessionStorage.removeItem("coastal_token");
    setUser(null);
  }
  const role = user.role.toLowerCase();
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <Link to="/queue" aria-label="Coastal Pulse home">
          <Brand />
        </Link>
        <div className="nav-section">WORKSPACE</div>
        <nav>
          {nav.map(([href, label, Icon]) => (
            <NavLink
              aria-label={label}
              key={href}
              to={href}
              state={
                href === "/assistant" ? { from: location.pathname } : undefined
              }
              className={({ isActive }) => (isActive ? "active" : "")}
            >
              <Icon size={19} />
              <span>{label}</span>
              {href === "/queue" && <span className="nav-key">Q</span>}
            </NavLink>
          ))}
        </nav>
        <div className="nav-section">EXECUTIVE OVERSIGHT</div>
        <nav>
          {[
            ["cfo", "Commercial & FinOps", Landmark],
            ["ciso", "Security & Residency", ShieldCheck],
            ["cro", "Model Risk & Audit", Scale],
          ].map(([r, l, I]) => {
            const Icon = I as typeof Landmark;
            return (
              <NavLink
                aria-label={l as string}
                key={r as string}
                to={"/exec/" + r}
              >
                <Icon size={18} />
                <span>{l as string}</span>
                {role !== r && <LockKeyhole size={12} />}
              </NavLink>
            );
          })}
        </nav>
        <div className="sidebar-bottom">
          <div className="gateway">
            <span className="status-dot" />
            <strong>Local India gateway</strong>
            <small>Residency simulation · text only</small>
            <Badge>2023 legacy rules: muted</Badge>
          </div>
          <button className="logout" onClick={logout}>
            <LogOut size={16} />
            Switch persona
          </button>
        </div>
      </aside>
      <div className="app-main">
        <header className="topbar">
          <div className="centre-chip">
            <span className="status-dot blue" />
            <strong>Pilot Centre 1</strong>
            <span className="centre-detail">Chennai · Digital portal</span>
            <ChevronDown size={14} />
          </div>
          <div className="topbar-actions">
            <InterfaceSounds />
            <ThemeToggle
              theme={theme}
              onToggle={() => setTheme(theme === "dark" ? "light" : "dark")}
            />
            <button
              className="user-chip"
              aria-label="Open persona selector"
              onClick={logout}
            >
              <span className="avatar">
                {user.name
                  .split(" ")
                  .map((s) => s[0])
                  .join("")}
              </span>
              <div>
                <strong>{user.name.split(" ")[0]}</strong>
                <small>
                  {user.role === "CHECKER" ? "Senior CDCS" : user.role}
                </small>
              </div>
            </button>
          </div>
        </header>
        <main>
          <Routes>
            <Route path="/queue" element={<Queue />} />
            <Route
              path="/workbench/:lcId"
              element={<Workbench user={user} />}
            />
            <Route path="/agents" element={<Agents />} />
            <Route path="/prompts" element={<Prompts user={user} />} />
            <Route
              path="/assistant"
              element={<PortalAssistant user={user} />}
            />
            <Route
              path="/help"
              element={<Navigate to="/assistant" replace />}
            />
            <Route path="/exec/:persona" element={<Executive user={user} />} />
            <Route
              path="/login"
              element={
                <Navigate
                  to={role === "checker" ? "/queue" : "/exec/" + role}
                  replace
                />
              }
            />
            <Route
              path="*"
              element={
                <Navigate
                  to={role === "checker" ? "/queue" : "/exec/" + role}
                  replace
                />
              }
            />
          </Routes>
        </main>
        <div className="app-footer">
          <span>Coastal Commerce Bank · Slice 1</span>
          <span>
            Assistive intelligence · Legal authority stays with your CDCS
            checker
          </span>
        </div>
      </div>
    </div>
  );
}
export default function App() {
  return (
    <BrowserRouter>
      <Shell />
    </BrowserRouter>
  );
}
