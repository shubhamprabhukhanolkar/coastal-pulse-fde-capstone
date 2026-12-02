import { useEffect, useState } from "react";
import { api } from "./api";
import { Badge, Card, ErrorBox, Trace } from "./components";

export function PipelineAssurance({
  revision,
  forceFallback,
  onFallback,
}: {
  revision?: string;
  forceFallback: boolean;
  onFallback: (value: boolean) => void;
}) {
  const [open, setOpen] = useState(false),
    [data, setData] = useState<any>(null);
  const [bench, setBench] = useState<any>(null),
    [pdf, setPdf] = useState<any>(null);
  const [error, setError] = useState(""),
    [busy, setBusy] = useState(false);
  const [selected, setSelected] = useState("");
  useEffect(() => {
    if (!open) return;
    let active = true;
    setError("");
    Promise.all([api("/agents"), api("/benchmark")])
      .then(([a, b]) => {
        if (!active) return;
        setData(a);
        setBench(b);
        setSelected((previous) => previous || a.traces[0]?.lc_id || "");
      })
      .catch((e) => {
        if (active) setError(e.message);
      });
    return () => {
      active = false;
    };
  }, [open, revision]);
  async function evaluate() {
    setBusy(true);
    setError("");
    try {
      setPdf(await api("/benchmark/pdfs", {}));
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  return (
    <section className="pipeline-assurance" aria-label="Pipeline assurance">
      <Card>
        <details onToggle={(e) => setOpen(e.currentTarget.open)}>
          <summary>
            <strong>Quality, security & saved evidence</strong>
            <span>Evaluation · critique saves · historical traces</span>
          </summary>
          {open && (
            <div className="assurance-content">
              <ErrorBox error={error} />
              <div className="assurance-grid">
                <div>
                  <h3>Golden-set evaluation</h3>
                  <p className="muted">
                    Local regression checks, separate from live-model accuracy.
                  </p>
                  {bench && (
                    <p>
                      Precision {Math.round(bench.precision * 100)}% · Top-5
                      recall {Math.round(bench.recall * 100)}% · Grounding{" "}
                      {Math.round(bench.groundedness * 100)}%
                    </p>
                  )}
                  <p>
                    50 rendered PDF bundles: 16 clean, 29 discrepant and 5
                    adversarial. Validates document hashes, intake and local
                    checks.
                  </p>
                  <button
                    className="secondary"
                    onClick={evaluate}
                    disabled={busy}
                  >
                    {busy ? "Evaluating…" : "Evaluate 50 PDF bundles"}
                  </button>
                  {pdf && (
                    <div role="status">
                      <p>
                        <strong>
                          {pdf.passed}/{pdf.bundles} passed
                        </strong>{" "}
                        · {pdf.injection_blocks}/5 injection blocks
                      </p>
                      <p>
                        Precision {Math.round(pdf.precision * 100)}% · Recall{" "}
                        {Math.round(pdf.recall * 100)}% · Grounding{" "}
                        {Math.round(pdf.groundedness * 100)}%
                      </p>
                      <details>
                        <summary>Inspect all case results</summary>
                        <div className="pdf-result-list">
                          {pdf.results.map((r: any) => (
                            <div key={r.id}>
                              <Badge tone={r.passed ? "teal" : "rose"}>
                                {r.passed ? "Pass" : "Needs review"}
                              </Badge>{" "}
                              {r.id} · {r.mechanism} · {r.layout}
                            </div>
                          ))}
                        </div>
                      </details>
                    </div>
                  )}
                </div>
                <div>
                  <h3>Gateway resilience</h3>
                  <p>
                    Gemini primary · Groq fallback · budget and evidence gates
                    remain enforced.
                  </p>
                  <label className="pipeline-fallback">
                    <input
                      type="checkbox"
                      checked={forceFallback}
                      onChange={(e) => onFallback(e.target.checked)}
                    />{" "}
                    Use fallback model on next run
                  </label>
                  <p className="muted">
                    Applies to the next Run on this page. Does not change global
                    settings or saved results.
                  </p>
                  {data && <Badge tone="blue">{data.mode}</Badge>}
                </div>
              </div>
              {data && (
                <>
                  <details>
                    <summary>
                      Critique saves · {data.critique_saves.length} recorded
                      interceptions
                    </summary>
                    <p className="muted">
                      Saved centre-scoped interceptions, including unsupported
                      quotations and harmless name differences.
                    </p>
                    <div className="saves-list">
                      {data.critique_saves.map((s: any) => (
                        <div key={s.id}>
                          <Badge>{s.lc_id || "Portal guidance"}</Badge>
                          <strong>{s.reason}</strong>
                          <p>
                            {s.raw?.verbatim_quote ||
                              s.raw?.type ||
                              "Withheld by an evidence or policy check"}
                          </p>
                        </div>
                      ))}
                    </div>
                  </details>
                  <details>
                    <summary>Historical case execution traces</summary>
                    <p className="muted">
                      Saved customer cases; the animated diagram above shows the
                      selected isolated execution.
                    </p>
                    <label>
                      Saved case{" "}
                      <select
                        aria-label="Saved case trace"
                        value={selected}
                        onChange={(e) => setSelected(e.target.value)}
                      >
                        {data.traces.map((t: any) => (
                          <option key={t.lc_id} value={t.lc_id}>
                            {t.lc_id}
                          </option>
                        ))}
                      </select>
                    </label>
                    <Trace
                      steps={
                        data.traces.find((t: any) => t.lc_id === selected)
                          ?.steps || []
                      }
                    />
                  </details>
                </>
              )}
            </div>
          )}
        </details>
      </Card>
    </section>
  );
}
