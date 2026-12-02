import { useEffect, useState } from "react";
import { ShieldAlert, Download, LoaderCircle } from "lucide-react";
import { api } from "./api";
import { Badge, Card, ErrorBox } from "./components";

const categories: Record<string, string> = {
  SWIFT_PAYMENT: "SWIFT / payment instructions",
  PROMPT_INJECTION: "Prompt injection",
  CLIENT_INPUT: "Client-document script payload",
  DELIMITER_ESCAPE: "Delimiter escape",
  HIDDEN_TEXT: "Hidden text",
  ACTIVE_PDF: "Active PDF content",
  OTHER_THREAT: "Other PDF threats",
};

export function ThreatIncidents({
  role,
  initial,
  refresh,
}: {
  role: "CISO" | "CRO";
  initial: any;
  refresh: () => Promise<unknown>;
}) {
  const [data, setData] = useState<any>(initial),
    [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  const [filter, setFilter] = useState("ALL");
  useEffect(() => setData(initial), [initial]);
  const scan = data?.scan,
    counts = scan?.counts || {};
  const incidents = (scan?.incidents || []).filter(
    (row: any) => filter === "ALL" || row.category === filter,
  );
  async function run() {
    setBusy(true);
    setError("");
    try {
      setData(await api("/security/synthetic-scan", {}));
      await refresh();
    } catch (e) {
      setError((e as Error).message);
    } finally {
      setBusy(false);
    }
  }
  function download() {
    const url = URL.createObjectURL(
      new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }),
    );
    const anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = "coastal-synthetic-threat-incidents.json";
    anchor.click();
    URL.revokeObjectURL(url);
  }
  return (
    <Card className="threat-incidents">
      <section aria-label={role + " threat incident report"}>
        <div className="card-head">
          <div>
            <span className="eyebrow">{role} / SYNTHETIC CASE OVERSIGHT</span>
            <h2>
              <ShieldAlert size={20} /> Threat & incident report
            </h2>
            <p>
              Existing synthetic LC bundles · document-level detection · no
              model calls
            </p>
          </div>
          <div className="threat-actions">
            <button className="secondary" onClick={run} disabled={busy}>
              {busy ? (
                <LoaderCircle size={15} className="spin" />
              ) : (
                <ShieldAlert size={15} />
              )}
              {busy ? "Scanning…" : "Scan existing bundles"}
            </button>
            <button
              className="ghost"
              onClick={download}
              disabled={!scan}
              aria-label="Download threat incident report"
            >
              <Download size={16} />
            </button>
          </div>
        </div>
        <ErrorBox error={error} />
        <div className="threat-stats">
          {[
            ["SWIFT / payment flags", counts.SWIFT_PAYMENT],
            ["Prompt injections", counts.PROMPT_INJECTION],
            ["Client script payloads", counts.CLIENT_INPUT],
            [
              "Hidden / active PDF / escapes",
              scan
                ? Number(counts.HIDDEN_TEXT || 0) +
                  Number(counts.ACTIVE_PDF || 0) +
                  Number(counts.DELIMITER_ESCAPE || 0) +
                  Number(counts.OTHER_THREAT || 0)
                : null,
            ],
            ["Cases flagged", scan?.flagged_cases],
            ["Documents blocked by gate", scan?.blocked_documents],
          ].map(([label, value]) => (
            <div key={label as string}>
              <span>{label}</span>
              <strong>
                {value == null ? "—" : Number(value).toLocaleString("en-IN")}
              </strong>
            </div>
          ))}
        </div>
        <div className="threat-scan-meta">
          <Badge tone="blue">Synthetic bundles only</Badge>
          <span>
            {scan
              ? `${scan.bundles_scanned} bundles · ${scan.documents_scanned} PDFs · ${scan.total_incidents} findings`
              : "Select Scan existing bundles to inspect the local corpus"}
          </span>
          <span>
            {scan
              ? new Date(scan.scanned_at).toLocaleString("en-IN", {
                  timeZone: "Asia/Kolkata",
                }) + " IST"
              : ""}
          </span>
        </div>
        <p className="threat-scope">
          SWIFT flags identify suspicious instructions inside documents, not
          SWIFT network transactions. Multiple vectors in one PDF are separate
          findings; a flag is not confirmed fraud.
        </p>
        {scan && (
          <details open={scan.total_incidents > 0}>
            <summary>
              Incident register · {scan.total_incidents} findings
            </summary>
            <label className="threat-filter">
              Category{" "}
              <select
                aria-label="Threat incident category"
                value={filter}
                onChange={(e) => setFilter(e.target.value)}
              >
                <option value="ALL">All categories</option>
                {Object.entries(categories).map(([key, label]) => (
                  <option key={key} value={key}>
                    {label}
                  </option>
                ))}
              </select>
            </label>
            <div className="table-scroll">
              <table aria-label="Synthetic threat incidents">
                <thead>
                  <tr>
                    <th>Synthetic case / document</th>
                    <th>Threat</th>
                    <th>Priority / status</th>
                    <th>Detection details</th>
                  </tr>
                </thead>
                <tbody>
                  {incidents.map((row: any) => (
                    <tr key={row.id}>
                      <td>
                        <strong>#{String(row.bundle_id).split("_")[0]} ? {row.organization}</strong>
                        <small>
                          {row.lc_id} · {row.document}
                        </small>
                      </td>
                      <td>{row.title}</td>
                      <td>
                        <Badge
                          tone={row.severity === "High" ? "rose" : "amber"}
                        >
                          {row.severity}
                        </Badge>
                        <small>{row.status}</small>
                      </td>
                      <td>
                        {row.reason}
                        <details>
                          <summary>Evidence fingerprint</summary>
                          <code>{row.sha256}</code>
                        </details>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            {!incidents.length && (
              <p className="muted">
                No findings in this category for the latest scan.
              </p>
            )}
          </details>
        )}
        <div className="threat-checker-reports">
          <Badge>
            {data?.checker_report_count || 0} checker-reported AI issues
          </Badge>
          <span>
            Reported issues are reviewed separately from detected document
            threats.
          </span>
        </div>
        {role === "CRO" && !!data?.checker_reports?.length && (
          <details>
            <summary>Review checker AI issue reports</summary>
            {data.checker_reports.map((row: any) => (
              <div className="threat-feedback" key={row.id}>
                <Badge>{row.lc_id}</Badge>
                <strong>{row.title}</strong>
                <p>{row.explanation}</p>
              </div>
            ))}
          </details>
        )}
      </section>
    </Card>
  );
}
