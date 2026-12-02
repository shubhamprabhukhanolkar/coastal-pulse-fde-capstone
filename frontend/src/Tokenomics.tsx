import { Coins } from "lucide-react";
import { Badge, Card } from "./components";

const number = (value: unknown, digits = 2) =>
  value == null
    ? "—"
    : Number(value).toLocaleString("en-IN", { maximumFractionDigits: digits });
const rupees = (value: unknown) =>
  value == null
    ? "—"
    : new Intl.NumberFormat("en-IN", {
        style: "currency",
        currency: "INR",
        maximumFractionDigits: 4,
      }).format(Number(value));

export function Tokenomics({ data }: { data: any }) {
  const costs = data.processing_costs || {},
    usage = costs.tokenomics || {};
  const totals = usage.totals || {},
    average = usage.per_case || {};
  const prices = (data.pricing || []).filter((rate: any) =>
    (usage.models || []).includes(rate.model_id),
  );
  return (
    <Card className="tokenomics-card">
      <section aria-label="Case tokenomics">
        <div className="card-head">
          <div>
            <span className="eyebrow">CFO / RECORDED PROCESSING USAGE</span>
            <h2>
              <Coins size={19} /> Tokenomics
            </h2>
            <p>
              {number(costs.case_count || 0, 0)} cases / runs ·{" "}
              {number(usage.known_calls || 0, 0)} known-usage model calls
            </p>
          </div>
          <Badge tone="teal">PILOT CENTRE 1 • LIVE</Badge>
        </div>
        <div className="tokenomics-stats">
          {[
            [
              "Average tokens / case",
              number(average.total_tokens),
              "Input + visible output + reasoning",
            ],
            [
              "AI cost / case",
              rupees(costs.ai_per_case_inr),
              "Known processing spend ÷ cases / runs",
            ],
            [
              "AI + allocation / case",
              rupees(costs.allocated_per_case_inr),
              `${rupees(data.infra_side_cost_inr)} fixed gateway / archive allocation`,
            ],
            [
              "Model calls / case",
              number(usage.calls_per_case),
              "Includes recorded retries and corrections",
            ],
          ].map(([label, value, detail]) => (
            <div key={label}>
              <span>{label}</span>
              <strong>{value}</strong>
              <small>{detail}</small>
            </div>
          ))}
        </div>
        <div className="tokenomics-details">
          <div>
            <h3>Token usage breakdown</h3>
            <div className="table-scroll">
              <table aria-label="Processing token breakdown">
                <thead>
                  <tr>
                    <th>Tokens</th>
                    <th>Total</th>
                    <th>Average / case</th>
                  </tr>
                </thead>
                <tbody>
                  {[
                    ["Input", "input_tokens"],
                    ["Cached input", "cached_tokens"],
                    ["Visible output", "output_tokens"],
                    ["Reasoning", "thinking_tokens"],
                    ["Total usage", "total_tokens"],
                  ].map(([label, key]) => (
                    <tr key={key}>
                      <th scope="row">{label}</th>
                      <td>{number(totals[key] ?? 0, 0)}</td>
                      <td>{number(average[key])}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <small>
              Cached input is included in input totals; it is not added again.
            </small>
          </div>
          <div>
            <h3>Cost basis</h3>
            <div className="tokenomics-cost-basis">
              <div>
                <span>Total recorded AI spend</span>
                <strong>{rupees(costs.known_ai_inr)}</strong>
              </div>
              <div>
                <span>Case processing + allocation</span>
                <strong>{rupees(costs.allocated_total_inr)}</strong>
              </div>
              <div>
                <span>Configured exchange rate</span>
                <strong>
                  {data.usd_to_inr_rate == null
                    ? "—"
                    : `₹${number(data.usd_to_inr_rate)} / USD`}
                </strong>
              </div>
            </div>
            <details>
              <summary>Model rates · USD per 1M tokens</summary>
              <div className="table-scroll">
                <table aria-label="Configured token prices">
                  <thead>
                    <tr>
                      <th>Model</th>
                      <th>Input</th>
                      <th>Cached</th>
                      <th>Output / reasoning</th>
                    </tr>
                  </thead>
                  <tbody>
                    {prices.map((rate: any) => (
                      <tr key={rate.model_id}>
                        <td>{rate.model_id}</td>
                        <td>${Number(rate.input_per_million).toFixed(2)}</td>
                        <td>${Number(rate.cache_per_million).toFixed(3)}</td>
                        <td>${Number(rate.output_per_million).toFixed(2)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </details>
            <small>
              Uses configured pricing and recorded usage; separate from the
              3-centre ROI scenario.
            </small>
          </div>
        </div>
        <p className="tokenomics-scope">
          {number(costs.operational_cases || 0, 0)} customer processing cases +{" "}
          {number(costs.pipeline_runs || 0, 0)} completed pipeline runs. Repeat
          runs count separately. Assistant chat is excluded.{" "}
          {number(costs.unknown_usage_calls || 0, 0)} calls with unknown usage
          are excluded from known tokens and spend.
        </p>
      </section>
    </Card>
  );
}
