import { CasePipeline } from "./CasePipeline";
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
import { Prompts, Executive } from "./pages";
import PortalAssistant, { RobotIcon } from "./PortalAssistant";
import "./style.css";

const homes: Record<string, string> = {
  CHECKER: "/queue",
  CFO: "/exec/cfo",
  CISO: "/exec/ciso",
  CRO: "/exec/cro",
};
const labels: Record<string, string> = {
  CHECKER: "Trade Operations",
  CFO: "Finance",
  CISO: "Security",
  CRO: "Risk & Assurance",
};
const permitted = (role: string, path: string) =>
  path === "/assistant" ||
  path === "/help" ||
  (
    {
      CHECKER: ["/queue"],
      CFO: ["/exec/cfo", "/queue", "/pipeline"],
      CISO: ["/exec/ciso", "/prompts", "/pipeline"],
      CRO: ["/exec/cro", "/prompts", "/queue", "/pipeline"],
    }[role] || []
  ).includes(path) ||
  (["CHECKER", "CRO"].includes(role) && /^\/workbench\/[^/]+$/.test(path));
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
  const navigate = useNavigate();
  const [menu, setMenu] = useState(false),
    [switching, setSwitching] = useState(false),
    [notice, setNotice] = useState("");
  const [lastLc, setLastLc] = useState("LC-2026-8842");
  useEffect(() => {
    if (!user) return;
    const match = location.pathname.match(/^\/workbench\/([^/]+)$/);
    if (match && permitted(user.role, location.pathname)) {
      sessionStorage.setItem("coastal_last_lc_" + user.id, match[1]);
      setLastLc(match[1]);
    } else {
      const saved = sessionStorage.getItem("coastal_last_lc_" + user.id);
      if (saved) setLastLc(saved);
      else if (user.role === "CHECKER")
        api<any[]>("/presentations")
          .then((rows) =>
            setLastLc(
              rows.some((r) => r.id === "LC-DEMO-20261128-04")
                ? "LC-DEMO-20261128-04"
                : "LC-2026-8842",
            ),
          )
          .catch(() => {});
    }
  }, [user, location.pathname]);
  useEffect(() => {
    if (location.state?.workspaceNotice) {
      setNotice(location.state.workspaceNotice);
      const t = setTimeout(() => setNotice(""), 4500);
      return () => clearTimeout(t);
    }
  }, [location.state]);
  useEffect(() => {
    setMenu(false);
  }, [location.pathname]);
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
  async function switchPersona(persona: string) {
    setSwitching(true);
    try {
      const r = await api("/auth/login", { persona });
      sessionStorage.setItem("coastal_token", r.access_token);
      setUser(r.user);
      setMenu(false);
      navigate(homes[r.user.role], { replace: true });
    } catch (e) {
      setNotice((e as Error).message);
    } finally {
      setSwitching(false);
    }
  }
  const nav = ({
    CHECKER: [
      ["/queue", "Triage Queue", Inbox],
      ["/workbench/" + lastLc, "Case Workbench", Bot],
    ],
    CFO: [
      ["/exec/cfo", "Commercial & FinOps", Landmark],
      ["/queue", "SLA & Volume Pulse", Activity],
    ],
    CISO: [
      ["/exec/ciso", "Security & Residency", ShieldCheck],
      ["/prompts", "Security Envelope", SlidersHorizontal],
    ],
    CRO: [
      ["/exec/cro", "Model Risk & Audit", Scale],
      ["/prompts", "Prompt Governance", SlidersHorizontal],
      ["/queue", "QA Case Audit", Inbox],
    ],
  }[user.role] || []) as [string, string, React.ElementType][];
  if (["CFO", "CISO", "CRO"].includes(user.role))
    nav.push(["/pipeline", "Case Pipeline", Network]);
  nav.push(["/assistant", "Portal Assistant", RobotIcon]);
  if (location.pathname === "/agents" && ["CISO", "CRO"].includes(user.role))
    return <Navigate to="/pipeline" replace />;
  if (
    !permitted(user.role, location.pathname) &&
    location.pathname !== "/login"
  )
    return (
      <Navigate
        replace
        to={homes[user.role]}
        state={{
          workspaceNotice:
            "Switched to your authorized " + labels[user.role] + " workspace",
        }}
      />
    );
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <Link to={homes[user.role]} aria-label="Coastal Pulse home">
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
              {href.startsWith("/workbench/") && (
                <span className="nav-key">#{lastLc.split("-").pop()}</span>
              )}
            </NavLink>
          ))}
        </nav>
        <div className="sidebar-bottom">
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
              aria-label="Switch Demo Persona"
              aria-expanded={menu}
              onClick={() => {
                setNotice("");
                setMenu(!menu);
              }}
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
            {menu && (
              <div
                className="persona-menu"
                role="dialog"
                aria-label="Switch Demo Persona"
              >
                <strong>Switch Demo Persona</strong>
                {["checker", "cfo", "ciso", "cro"].map((id) => (
                  <button
                    disabled={switching}
                    key={id}
                    onClick={() => switchPersona(id)}
                  >
                    {labels[id.toUpperCase()]} {"\u2022"}{" "}
                    {id === "checker" ? "Senior CDCS" : id.toUpperCase()}
                  </button>
                ))}
                <button onClick={logout}>
                  Return to Entry Screen (Sign Out)
                </button>
              </div>
            )}
          </div>
        </header>
        {notice && (
          <div className="workspace-notice" role="status">
            {notice}
          </div>
        )}
        <main key={user.id}>
          <Routes>
            <Route path="/queue" element={<Queue user={user} />} />
            <Route
              path="/workbench/:lcId"
              element={<Workbench user={user} />}
            />
            <Route path="/pipeline" element={<CasePipeline user={user} />} />
            <Route
              path="/agents"
              element={<Navigate to="/pipeline" replace />}
            />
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
