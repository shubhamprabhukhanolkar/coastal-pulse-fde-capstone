import { useEffect, useState } from "react";
import { Activity, FileSearch, LoaderCircle } from "lucide-react";
import { api, stream } from "./api";
import { Badge, Card, ErrorBox, ModelBadge, Notice, Trace } from "./components";

export function EvidenceReview({
  report,
  onCitation,
}: {
  report: any;
  onCitation: (citation: any, expected: string) => void;
}) {
  if (!report) return null;
  return (
    <Card className="evidence-review">
      <div className="card-head">
        <h2>
          <FileSearch size={19} />
          Extracted evidence comparison
        </h2>
        {report.provenance?.mode === "LIVE" ? (
          <ModelBadge gateway={report.provenance} />
        ) : (
          <Badge tone="blue">Local field parser · no LLM</Badge>
        )}
      </div>
      <p>
        Compare source fields with LC terms and counterpart documents. These
        checks support human examination.
      </p>
      <div className="evidence-table-scroll">
        <table className="evidence-table">
          <thead>
            <tr>
              <th>Field / check</th>
              <th>LC term or counterpart</th>
              <th>Document value</th>
              <th>Check result</th>
              <th>Source evidence</th>
            </tr>
          </thead>
          <tbody>
            {report.rows.map((row: any) => (
              <tr key={row.label}>
                <th scope="row">
                  {row.label}
                  <small>
                    {row.source === "TEXT_LLM"
                      ? "AI extracted · quote verified"
                      : "Local source parser"}
                  </small>
                </th>
                <td>{row.expected}</td>
                <td>{row.observed ?? "Not extracted"}</td>
                <td>
                  <Badge
                    tone={
                      row.status === "POTENTIAL_DIFFERENCE"
                        ? "amber"
                        : ["UNCERTAIN", "MISSING"].includes(row.status)
                          ? "rose"
                          : "teal"
                    }
                  >
                    {row.status.replaceAll("_", " ").toLowerCase()}
                  </Badge>
                </td>
                <td>
                  {row.citation ? (
                    <button
                      className="evidence-source"
                      onClick={() => onCitation(row.citation, row.expected)}
                    >
                      {row.citation.doc_name}
                      <span>
                        Page {row.citation.page_number} · line{" "}
                        {row.citation.line_number}
                      </span>
                      <q>{row.citation.verbatim_quote}</q>
                    </button>
                  ) : (
                    "Source evidence unavailable"
                  )}
                  {row.counterpart && (
                    <button
                      className="evidence-source counterpart"
                      onClick={() => onCitation(row.counterpart, row.expected)}
                    >
                      Compare counterpart · p{row.counterpart.page_number}, line{" "}
                      {row.counterpart.line_number}
                    </button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <details className="extracted-field-details">
        <summary>All {report.fields.length} cited extracted fields</summary>
        <div className="extracted-field-grid">
          {report.fields.map((f: any, i: number) => (
            <button key={i} onClick={() => onCitation(f, f.normalized_value)}>
              <strong>{f.key}</strong>
              <span>{f.value}</span>
              <small>
                {f.doc_name} · p{f.page_number}, line {f.line_number}
              </small>
            </button>
          ))}
        </div>
      </details>
    </Card>
  );
}

export function SyntheticAnalysis({
  bundleId,
  user,
  onComplete,
}: {
  bundleId: string;
  user: { role: string };
  onComplete: (id: string) => void;
}) {
  const [enabled, setEnabled] = useState(false),
    [busy, setBusy] = useState(false),
    [error, setError] = useState(""),
    [steps, setSteps] = useState<any[]>([]),
    [result, setResult] = useState<any>(null);
  useEffect(() => {
    api("/health")
      .then((data) => setEnabled(data.synthetic_precheck_live))
      .catch((e) => setError(e.message));
  }, []);
  async function run() {
    setBusy(true);
    setError("");
    setSteps([]);
    setResult(null);
    try {
      await stream(
        "/demo-bundles/analyze",
        { bundle_id: bundleId },
        (event) => {
          if (event.event === "complete") setResult(event);
          else if (event.event === "error") setError(event.message);
          else setSteps((old) => [...old, event]);
        },
      );
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  if (user.role !== "CHECKER") return null;
  return (
    <Card className="synthetic-analysis">
      <div className="card-head">
        <h2>
          <Activity size={19} />
          Synthetic agent workflow
        </h2>
        <Badge tone="blue">New presentation per run</Badge>
      </div>
      <p>
        Run cited field extraction, semantic comparison and independent evidence
        review with the configured Gemini/Groq models. Only the original
        server-owned synthetic bundle is submitted; this case and its human
        review are preserved.
      </p>
      <button className="secondary" disabled={!enabled || busy} onClick={run}>
        {busy ? (
          <LoaderCircle className="spin" size={16} />
        ) : (
          <Activity size={16} />
        )}
        {busy
          ? "Agents are examining the synthetic bundle…"
          : "Run AI pre-check (synthetic)"}
      </button>
      {!enabled && (
        <small className="muted">
          Synthetic AI pre-check is disabled in this environment.
        </small>
      )}
      <ErrorBox error={error} />
      {steps.length > 0 && <Trace steps={steps} />}
      {result && (
        <Notice>
          <span>
            Run finished in {result.lane.replaceAll("_", " ").toLowerCase()}.
            {result.reason && ` ${result.reason}`}{" "}
            <button
              className="text-button"
              onClick={() => onComplete(result.lc_id)}
            >
              Open analyzed presentation →
            </button>
          </span>
        </Notice>
      )}
    </Card>
  );
}
