import { useEffect, useState } from "react";
import { api } from "./api";
import { Badge, Card } from "./components";

type Metric = {
  name: string;
  value: string;
  target: string;
  state: "Measured" | "Control" | "Scenario" | "Not measured";
  note: string;
};
type Group = { title: string; rows: Metric[] };
const metric = (
  name: string,
  value: string,
  target: string,
  state: Metric["state"],
  note = "",
): Metric => ({ name, value, target, state, note });
const pending = (name: string, target: string, note: string) =>
  metric(name, "Not measured", target, "Not measured", note);
const inr = (n: number) =>
  new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 4,
  }).format(n);
const sum = (rows: any[], key: string) =>
  rows.reduce((n, r) => n + Number(r[key] || 0), 0);

function finance(data: any): Group[] {
  const processing = data.processing_costs || {};
  const reading = (key: string) =>
    processing[key] == null ? "—" : inr(Number(processing[key]));
  const cohort = `${processing.operational_cases || 0} metered customer cases + ${processing.pipeline_runs || 0} completed pipeline runs. Each repeat run is counted separately. Assistant chat and unmetered diagnostic fixtures are excluded.`;
  const coverage = `${processing.unknown_usage_calls || 0} calls with unknown usage; known spend excludes their unresolved charges.`;
  const ledger = data.ledger || [],
    known = ledger.filter((c: any) => c.status !== "FAILED_USAGE_UNKNOWN");
  const primary = known.filter((c: any) => !c.is_fallback),
    fallback = known.filter((c: any) => c.is_fallback);
  const prices = new Map((data.pricing || []).map((p: any) => [p.model_id, p]));
  const savings = known.reduce((n: number, c: any) => {
    const p: any = prices.get(c.model_id);
    return (
      n +
      (p
        ? ((Number(c.cached_tokens) *
            (Number(p.input_per_million) - Number(p.cache_per_million))) /
            1e6) *
          92.99
        : 0)
    );
  }, 0);
  const buckets = [
    [
      "Extractor",
      (c: any) =>
        /extract|synthetic_fields|cross_document_precheck|synthetic_semantic/.test(
          c.action,
        ),
    ],
    [
      "Semantic Critic",
      (c: any) =>
        /critic|critique/.test(c.action) &&
        !/portal|assistant|chat/.test(c.action),
    ],
    ["Assistant", (c: any) => /assistant|portal|chat/.test(c.action)],
    [
      "Other actions",
      (c: any) =>
        !/extract|synthetic_fields|cross_document_precheck|synthetic_semantic|critic|critique|assistant|portal|chat/.test(
          c.action,
        ),
    ],
  ] as const;
  return [
    {
      title: "Case processing & discrepancy economics",
      rows: [
        metric(
          "Processing cases / runs",
          String(processing.case_count || 0),
          "Centre 1 processing cohort",
          "Measured",
          cohort,
        ),
        metric(
          "Total recorded processing AI spend",
          reading("known_ai_inr"),
          "Provider token costs",
          "Measured",
          `${cohort} ${coverage}`,
        ),
        metric(
          "Average AI processing cost / case",
          reading("ai_per_case_inr"),
          "Recorded AI spend ÷ cases / runs",
          "Measured",
          cohort,
        ),
        metric(
          "Allocated processing unit cost / case",
          reading("allocated_per_case_inr"),
          "≤ ₹85 / LC",
          "Measured",
          `Average AI processing cost + ₹12 fixed gateway/archive allocation per case. ${coverage}`,
        ),
        metric(
          "Total processing cost + allocation",
          reading("allocated_total_inr"),
          "AI spend + ₹12 × cases / runs",
          "Measured",
          "Configured infrastructure allocation, separate from the 3-centre monthly ROI scenario.",
        ),
        metric(
          "Cases with discrepancy flags",
          `${processing.discrepant_cases || 0} cases · ${processing.finding_count || 0} flags`,
          "Potential findings retained after critique",
          "Measured",
          "Includes reviewed and unreviewed retained findings, not issuing-bank losses or confirmed legal verdicts.",
        ),
        metric(
          "AI spend on cases with discrepancies",
          reading("discrepant_ai_inr"),
          "Processing spend for flagged cases",
          "Measured",
          coverage,
        ),
        metric(
          "Average AI cost / discrepant case",
          reading("ai_per_discrepant_case_inr"),
          "Flagged-case AI spend ÷ flagged cases",
          "Measured",
          "Includes extraction, comparison and eligible critic calls for those cases; excludes human rework and bank losses.",
        ),
        metric(
          "Allocated AI cost / discrepancy flag",
          reading("ai_per_finding_inr"),
          "Flagged-case AI spend ÷ retained flags",
          "Measured",
          "Allocation of shared case processing costs across findings; not a separately measured marginal detection cost.",
        ),
      ],
    },
    {
      title: "Unit cost & token composition",
      rows: [
        metric(
          "Operational queue AI + side allocation / LC",
          inr(
            Number(data.blended_ai_inr_per_lc) +
              Number(data.infra_side_cost_inr),
          ),
          "≤ ₹85 / LC",
          "Measured",
          `Known provider spend ÷ ${data.lc_count} Centre 1 presentations + configured side allocation; includes diagnostic cases. Refresh dashboard to reload.`,
        ),
        metric(
          "Gateway / archive allocation",
          inr(Number(data.infra_side_cost_inr)),
          "₹12 / LC",
          "Scenario",
          "Fixed allocation; not an observed infrastructure bill.",
        ),
        pending(
          "Cost as share of LC fee margin",
          "< 1%",
          "Requires actual per-case fee margin; no margin denominator is stored.",
        ),
        ...buckets.map(([name, match]) => {
          const rows = known.filter(match);
          const categoryCost = (
            category: "input" | "cache" | "output" | "thinking",
          ) =>
            inr(
              rows.reduce((total: number, call: any) => {
                const rate: any = prices.get(call.model_id);
                if (!rate) return total;
                const tokens =
                  category === "input"
                    ? call.input_tokens - call.cached_tokens
                    : category === "cache"
                      ? call.cached_tokens
                      : category === "output"
                        ? call.output_tokens
                        : call.thinking_tokens;
                const price =
                  category === "input"
                    ? rate.input_per_million
                    : category === "cache"
                      ? rate.cache_per_million
                      : rate.output_per_million;
                return total + ((Number(tokens) * Number(price)) / 1e6) * 92.99;
              }, 0),
            );
          return metric(
            name + " token breakdown",
            `${sum(rows, "input_tokens").toLocaleString()} input · ${sum(rows, "cached_tokens").toLocaleString()} cached · ${sum(rows, "output_tokens").toLocaleString()} visible output · ${sum(rows, "thinking_tokens").toLocaleString()} reasoning`,
            "Provider-metered usage",
            "Measured",
            `${rows.length} known-usage calls · ${inr(sum(rows, "cost_inr"))} recorded. Rate-derived split: uncached input ${categoryCost("input")}, cached input ${categoryCost("cache")}, visible output ${categoryCost("output")}, reasoning ${categoryCost("thinking")}. FX 92.99; cached tokens are included in input totals. Zero means no recorded usage.`,
          );
        }),
      ],
    },
    {
      title: "Token waste & fallback overhead",
      rows: [
        pending(
          "Retry / correction burn rate",
          "Minimize avoidable spend",
          "Attempts lack a shared logical-request identifier; failed-call spend is not a reliable retry rate.",
        ),
        metric(
          "Prompt-cache savings estimate",
          inr(savings),
          "Cached vs uncached input pricing",
          "Measured",
          "Derived from recorded cached tokens, configured model rates and FX 92.99; not a vendor billing reconciliation.",
        ),
        metric(
          "Primary vs fallback recorded spend",
          `${inr(sum(primary, "cost_inr"))} / ${inr(sum(fallback, "cost_inr"))}`,
          "Gemini vs Groq",
          "Measured",
          `${primary.length} primary / ${fallback.length} fallback known-usage calls. Different workloads; totals are not a like-for-like cost delta.`,
        ),
        pending(
          "Comparable fallback cost delta",
          "gemini-3.5-flash-lite vs openai/gpt-oss-120b",
          "Needs matched requests and token-pricing comparisons.",
        ),
        metric(
          "Unmetered / failed usage-unknown calls",
          String(data.unknown_usage_calls),
          "Explicitly account for unknown usage",
          "Measured",
          "Known cost totals exclude these attempts; unknown usage is not zero spend.",
        ),
        pending(
          "Timed-out calls",
          "Count separately",
          "Timeout classification is not exposed in the dashboard API.",
        ),
      ],
    },
    {
      title: "Pilot speed & operational capacity",
      rows: [
        pending(
          "Measured checker minutes / bundle",
          "55 → 37 min Base; 46 min Half-Right",
          "18 / 9 minutes are scenario savings, not observed durations. A 9-minute saving implies 46 minutes hands-on.",
        ),
        pending(
          "Turnaround P50 / P95",
          "≤ 1.0 / ≤ 1.5 working days",
          "Needs submission-to-completion timestamps and a defined business calendar.",
        ),
        metric(
          "3-centre volume & loaded cost",
          "1,444 LCs / month · ₹1,200 / hour",
          "3-centre portal scale",
          "Scenario",
          "Separate from Centre 1 telemetry.",
        ),
        metric(
          "Annual CDCS hours redirected",
          "5,198.4 Base / 2,599.2 Half-Right",
          "Absorb 9 of 41 retiring checkers",
          "Scenario",
          "Capacity proxy, not a measured staffing reduction or proof of nine FTE coverage.",
        ),
        metric(
          "Monthly net value",
          "₹4.00L Base / ₹1.40L Half-Right",
          "After ₹1.20L monthly run cost",
          "Scenario",
          "Uses rounded headline amounts. Existing scenario toggle and curve retain exact arithmetic.",
        ),
        metric(
          "Build payback",
          "6.0 mo Base / 17.1 mo Half-Right headline",
          "17.2 mo Half-Right rounded exact inputs",
          "Scenario",
          "Exact values: 6.0024 and 17.1527 months. Headline and exact rounding remain distinct.",
        ),
        metric(
          "Cumulative Year-1 net ROI",
          "+100% Base / −30% Half-Right",
          "₹24L build investment",
          "Scenario",
          "Includes build and monthly run cost; commercial proxies excluded.",
        ),
      ],
    },
    {
      title: "Ring-fenced commercial & risk proxies",
      rows: [
        metric(
          "Exporter-days saved / year",
          "51,984",
          "Defend fee / FX balances against 18% attrition",
          "Scenario",
          "Retention / high-ROE balance proxy; excluded from net ROI.",
        ),
        metric(
          "Issuing-bank refusal exposure",
          "₹6.4 crore",
          "Risk exposure proxy",
          "Scenario",
          "Not booked income, expected savings or measured avoided loss; excluded from net ROI.",
        ),
      ],
    },
  ];
}

function security(data: any, health: any): Group[] {
  return [
    {
      title: "Localization & gateway residency",
      rows: [
        pending(
          "Inference & storage traffic pinned to India",
          "100% India · 0 bytes cross-border",
          "Local storage simulation is available; network egress and provider-region attestation are not collected.",
        ),
        pending(
          "Transport / storage encryption",
          "TLS 1.3 / AES-256",
          "Localhost HTTP and local disk do not prove these production controls.",
        ),
        pending(
          "Vendor training retention",
          "Zero vendor model-training retention",
          "Requires provider contracts and verified account-level retention configuration.",
        ),
        metric(
          "Runtime AI flags",
          `ALLOW_EXTERNAL_AI: ${data.external_ai_enabled ? "ON" : "OFF"} · PORTAL_ASSISTANT_LIVE: ${data.portal_assistant_live ? "ON" : "OFF"} · SYNTHETIC_PRECHECK_LIVE: ${health ? (health.synthetic_precheck_live ? "ON" : "OFF") : "Unavailable"}`,
          "Explicit runtime visibility",
          "Control",
          "Loaded from the local dashboard and health endpoints.",
        ),
      ],
    },
    {
      title: "Modality, bundle size & integrity",
      rows: [
        pending(
          "Accepted bundle-size distribution",
          "<50 KB / 50 KB–1 MB / 1–20 MB",
          "Existing chart counts individual PDFs, not combined submitted bundles. Bundle-level size telemetry needs wiring.",
        ),
        metric(
          "Payload ceiling",
          "20 MB combined bundle",
          "Reject above cap; zero truncation",
          "Control",
          "Intake rejects oversized bundles. Aggregate truncation / rejection counters are not exposed.",
        ),
        metric(
          "Modality policy",
          "Text-layer PDF only",
          "0 unapproved vision / multimodal calls",
          "Control",
          "Image-only PDFs are rejected; no production modality-call counter is collected. 62% paper TIFF is a brief baseline, not observed pilot traffic.",
        ),
        pending(
          "SHA-256 integrity match rate",
          "100% match; expose tamper conflicts",
          "Downloads verify bytes against stored hashes. Aggregate attempts / conflicts are not instrumented.",
        ),
      ],
    },
    {
      title: "Untrusted-PDF threat telemetry",
      rows: [
        metric(
          "Recorded intake / red-team events",
          String(data.security_events.length),
          "Separate actual intake from exercises",
          "Measured",
          "Stored intake-block records include local adversarial exercises; this is not a production attack count.",
        ),
        ...[
          "Indirect instruction overrides",
          "UNTRUSTED_TRADE_DOC delimiter escapes",
          "Hidden white-on-white text",
          "Active JavaScript / EmbeddedFiles",
        ].map((name) =>
          pending(
            name,
            "SECURITY_BLOCKED by vector",
            "Blocking controls exist; normalized per-vector runtime counters are not exposed.",
          ),
        ),
        metric(
          "Sanctions independence",
          "Separate screening stage",
          "Executes independently of LLM conclusions",
          "Control",
          "Local sanctions service is independent of semantic verdicts; not a live sanctions API integration.",
        ),
      ],
    },
    {
      title: "Identity, ABAC & non-human identities",
      rows: [
        metric(
          "Exposed operational write tools",
          String(data.write_tools),
          "0 Trade Platform / SWIFT write paths",
          "Control",
          "Trusted read terms only; portal simulation actions are separate.",
        ),
        metric(
          "Centre isolation",
          "Centre 1 scoped",
          "Centres 2 & 3 isolated",
          "Control",
          "Signed daily entitlement manifests are checked on access; a manifest-sync health history is not exposed.",
        ),
        pending(
          "Daily manifest sync status",
          "Valid, signed and current daily manifest",
          "Requires synchronization timestamps and verification health telemetry.",
        ),
        pending(
          "Service-account key rotation age",
          "Rotation policy / age",
          "No connected NHI key inventory in the prototype.",
        ),
        pending(
          "Wildcard privileges / dormant keys",
          "0 wildcard grants · 0 dormant keys >90 days",
          "Requires IAM and service-account inventory integration; not inferred from local personas.",
        ),
      ],
    },
  ];
}

function risk(data: any, lcs: any[] | null): Group[] {
  const reviewed =
    data.dismissal_rate == null ? null : Number(data.dismissal_rate) * 100;
  const cases = lcs || [],
    started = cases.filter((c) => Number(c.active_review_seconds) > 0);
  return [
    {
      title: "Safety red lines",
      rows: [
        metric(
          "Autonomous legal verdicts",
          String(data.autonomous_verdicts),
          "0 Comply / Discrepant verdicts",
          "Control",
          "Assistive design boundary; not a production output-monitoring measurement.",
        ),
        pending(
          "Missed discrepancies / issuing-bank refusals",
          "0",
          "Requires adjudicated truth and downstream outcomes; no zero-miss claim is inferred.",
        ),
        metric(
          "CDCS human sign-off",
          `${data.attested_reviews} attested cases`,
          "100% of completed cases signed by qualified CDCS",
          "Control",
          "Certification and human attestation are enforced by the API. An independent certification-validity audit is not available.",
        ),
        metric(
          "Automated sanctions clearances",
          String(data.sanctions_auto_clears),
          "0; potential hits remain locked",
          "Control",
          "2.1% is a brief baseline hit rate, not the observed synthetic case rate.",
        ),
      ],
    },
    {
      title: "Quiet-decline, grounding & drift",
      rows: [
        metric(
          "Checker false-positive dismissal",
          reviewed == null
            ? "Awaiting reviewed findings"
            : reviewed.toFixed(1) + "%",
          "<12% SLO · >15% MRM review trigger",
          "Measured",
          `${data.reviewed_findings} reviewed findings. ${reviewed != null && reviewed > 15 ? "MRM review threshold breached." : reviewed != null && reviewed >= 12 ? "SLO threshold breached." : "Includes explicitly seeded historical demo reviews."}`,
        ),
        pending(
          "Exact quote / page / line groundedness",
          "≥98%",
          "Mandatory source validation exists; aggregate adjudicated groundedness rate is not exposed.",
        ),
        pending(
          "Golden Top-5 recall / precision",
          "Recall ≥98% · precision ≥88–90%",
          "Run the existing 50-PDF evaluation in Case Pipeline. No latest result is persisted to this dashboard; diagnostic scores are not live-model accuracy.",
        ),
        pending(
          "Senior-CDCS shadow agreement",
          "≥92%",
          "Needs paired independent senior-checker labels and shadow observations.",
        ),
        pending(
          "Critique Saves",
          "Count withheld hallucinations / ISBP noise",
          "Saved interceptions are inspectable in Case Pipeline; dashboard aggregate by reason is not connected.",
        ),
      ],
    },
    {
      title: "Anti-automation-bias & QA oversight",
      rows: [
        metric(
          "Active-review seconds distribution",
          lcs == null
            ? "Loading case telemetry"
            : `${started.filter((c) => c.active_review_seconds < 180).length} below 180s · ${started.filter((c) => c.active_review_seconds >= 180 && c.active_review_seconds < 300).length} at 180–299s · ${started.filter((c) => c.active_review_seconds >= 300).length} at ≥300s`,
          "≥180s credited before attestation",
          "Measured",
          `${started.length} cases with credited time; ${cases.length - started.length} with no credited time. Under-review cases below the floor are not violations.`,
        ),
        pending(
          "Rapid-accept / month-end streak flags",
          "Escalate 100% accepts near minimum floor",
          "Streak escalation exists in attestation logic; a timeline and dashboard counter need wiring.",
        ),
        metric(
          "Blind-QA case selection",
          `${data.blind_qa_cases} selected / ${data.attested_reviews} attested`,
          "5% centre-stratified selection",
          "Measured",
          "Includes seeded historical QA examples; selection is not QA completion.",
        ),
        pending(
          "Blind-QA completion / discrepancy catch rate",
          "Independent completion and catch rate",
          "Needs second-line QA adjudication records and eligible sample denominators.",
        ),
      ],
    },
    {
      title: "Model inventory & immutable archive",
      rows: [
        metric(
          "Model governance ownership",
          "CRO accountable · Engineering developer",
          "Business owner: Trade Operations",
          "Control",
          "Independent validator: not assigned in prototype. Formal model risk tier / approval card: pending assessment.",
        ),
        metric(
          "Immutable archive event count",
          String(data.records.length),
          "Append-only signed case evidence",
          "Measured",
          "Local PostgreSQL immutability and signed archive mirrors; not certified production WORM storage.",
        ),
        pending(
          "HMAC / hash-chain verification rate",
          "100% verified records",
          "Existing case reconstruction verifies HMAC signatures on demand. No global verification rate or linked hash chain is implemented.",
        ),
        metric(
          "Case retention policy",
          "8 years",
          "Reconstruct retained case evidence",
          "Control",
          "retain_until is stored per event. Actual eight-year persistence and deletion/retention compliance are not empirically certified.",
        ),
        pending(
          "Decommissioned model documentation retention",
          "≥10 years",
          "No model-decommissioning registry or documentation-retention workflow yet.",
        ),
      ],
    },
  ];
}

export function ExecutiveMetrics({
  role,
  data,
  lcs = null,
}: {
  role: "CFO" | "CISO" | "CRO";
  data: any;
  lcs?: any[] | null;
}) {
  const [health, setHealth] = useState<any>(null);
  useEffect(() => {
    if (role === "CISO")
      api("/health")
        .then(setHealth)
        .catch(() => setHealth(null));
  }, [role]);
  const groups =
    role === "CFO"
      ? finance(data)
      : role === "CISO"
        ? security(data, health)
        : risk(data, lcs);
  return (
    <section
      className="executive-metrics"
      aria-label={role + " metric coverage"}
    >
      <div className="card-head">
        <div>
          <span className="eyebrow">{role} / PERFORMANCE & OVERSIGHT</span>
          <h2>Performance & oversight</h2>
          <p>
            Centre 1 snapshots and controls, with 3-centre scenarios labeled
            separately. Expand a category for details.
          </p>
        </div>
      </div>
      {groups.map((group, index) => (
        <Card key={group.title}>
          <details open={index === 0}>
            <summary>
              <strong>{group.title}</strong>
              <span>{group.rows.length} metrics</span>
            </summary>
            <div className="table-scroll">
              <table className="metric-coverage-table">
                <thead>
                  <tr>
                    <th>Metric</th>
                    <th>Current value</th>
                    <th>Target / benchmark</th>
                    <th>Scope & context</th>
                  </tr>
                </thead>
                <tbody>
                  {group.rows.map((row) => (
                    <tr key={row.name}>
                      <th scope="row">{row.name}</th>
                      <td>
                        {row.state !== "Not measured" && (
                          <Badge
                            tone={
                              row.state === "Measured"
                                ? "teal"
                                : row.state === "Scenario"
                                  ? "amber"
                                  : row.state === "Control"
                                    ? "blue"
                                    : ""
                            }
                          >
                            {row.state}
                          </Badge>
                        )}
                        <strong>
                          {row.state === "Not measured" ? "\u2014" : row.value}
                        </strong>
                      </td>
                      <td>{row.target}</td>
                      <td>
                        {row.state === "Not measured"
                          ? "Centre 1"
                          : row.state === "Control"
                            ? "Policy & controls"
                            : row.note}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </details>
        </Card>
      ))}
    </section>
  );
}
