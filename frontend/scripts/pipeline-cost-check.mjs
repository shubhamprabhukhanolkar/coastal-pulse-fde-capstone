import { chromium } from "@playwright/test";
import assert from "node:assert/strict";

const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await browser.newPage({
  viewport: { width: 1440, height: 1050 },
  reducedMotion: "reduce",
});
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
await page.addInitScript(() => {
  const original = window.fetch.bind(window);
  window.__costProgress = {
    status: "RUNNING",
    costs: [],
    known_cost_inr: "0",
    allocated_cost_inr: "12",
    side_allocation_inr: "12",
    cost_complete: true,
    run_id: "LIVE-COST-UI",
    trace: [],
  };
  window.fetch = async (input, options) => {
    const url = typeof input === "string" ? input : input.url;
    if (url.includes("/executive-pipeline/runs/LIVE-COST-UI"))
      return new Response(JSON.stringify(window.__costProgress), {
        headers: { "Content-Type": "application/json" },
      });
    if (!url.endsWith("/executive-pipeline/run"))
      return original(input, options);
    return new Response(
      new ReadableStream({
        start(controller) {
          window.__sendCost = (item) => {
            if (item.event === "complete") window.__costProgress = item.result;
            controller.enqueue(
              new TextEncoder().encode(
                "data: " + JSON.stringify(item) + "\n\n",
              ),
            );
            if (item.event === "complete") controller.close();
          };
        },
      }),
      { headers: { "Content-Type": "text/event-stream" } },
    );
  };
});
try {
  const login = await (
    await page.request.post("http://localhost:5173/api/v1/auth/login", {
      data: { persona: "cfo" },
    })
  ).json();
  await page.goto("http://localhost:5173/login");
  await page.evaluate(
    (t) => sessionStorage.setItem("coastal_token", t),
    login.access_token,
  );
  await page.goto("http://localhost:5173/pipeline");
  const select = page.getByLabel("Select synthetic case");
  await page.waitForFunction(
    () =>
      document.querySelectorAll("#pipeline-case-select option").length === 26,
  );
  const bundle = await select.locator("option").nth(1).getAttribute("value");
  await select.selectOption(bundle);
  await page.getByRole("button", { name: "Run", exact: true }).click();
  await page.waitForFunction(() => !!window.__sendCost);
  const send = (data) => page.evaluate((item) => window.__sendCost(item), data);
  await send({
    run_id: "LIVE-COST-UI",
    agent: "CitedFieldExtractionAgent",
    status: "RUNNING",
    message: "Extracting",
  });
  const entry = (id, inr, status, action = "synthetic_fields") => ({
    id,
    action,
    inr,
    status,
    model: "test",
    fallback: false,
    input: 100,
    cached: 0,
    output: 20,
    reasoning: 0,
  });
  const first = entry("rejected", ".3", "SCHEMA_REJECTED"),
    retry = entry("retry", ".2", "SUCCESS");
  const snapshot = (costs, known, complete = true) => ({
    event: "cost_update",
    run_id: "LIVE-COST-UI",
    costs,
    known_cost_inr: known,
    allocated_cost_inr: String(12 + Number(known)),
    side_allocation_inr: "12",
    cap_inr: "85",
    cost_complete: complete,
  });
  const meter = page.getByLabel("Running case cost");
  await send(snapshot([first], ".3"));
  await meter.locator(".running-cost-value").getByText(/0\.30/).waitFor();
  assert.equal(
    await page.getByLabel("Final case cost").count(),
    0,
    "Spend must appear before completion",
  );
  assert.ok(
    await page
      .getByRole("button", { name: "Running", exact: true })
      .isDisabled(),
  );
  await send(snapshot([first, retry], ".5"));
  await meter.locator(".running-cost-value").getByText(/0\.50/).waitFor();
  await send(snapshot([first], ".3")); // Late polling must not regress the stream.
  await page.waitForTimeout(150);
  assert.match(await meter.locator(".running-cost-value").innerText(), /0\.50/);
  const unknown = entry(
    "timeout",
    "0",
    "FAILED_USAGE_UNKNOWN",
    "synthetic_semantics",
  );
  const finalUsage = snapshot([first, retry, unknown], ".5", false);
  await send(finalUsage);
  await meter.getByText("Usage unknown", { exact: true }).waitFor();
  await page.waitForTimeout(350);
  await page
    .locator(".execution-inspector")
    .screenshot({ path: "../.runtime/live-pipeline-cost.png" });
  await send({
    event: "complete",
    result: {
      ...finalUsage,
      event: undefined,
      status: "COMPLETE",
      mode: "LIVE",
      lane: "STANDARD_MANUAL_QUEUE",
      bundle_id: bundle,
      finding_count: 0,
      document_count: 7,
      trace: [],
      evidence_gaps: ["Usage unresolved"],
    },
  });
  await page
    .getByLabel("Final case cost")
    .getByText("KNOWN CASE SUBTOTAL")
    .waitFor();
  await page.getByLabel("Final case cost").getByText(/12.50/).first().waitFor();
  await page.setViewportSize({ width: 390, height: 844 });
  await page.waitForTimeout(300);
  assert.ok(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  );
  assert.deepEqual(errors, []);
  console.log(
    "Live costs passed: visible before completion, billed retries accumulate, stale snapshots do not regress totals, unknown usage stays explicit, final subtotal reconciles, mobile fits.",
  );
} finally {
  await browser.close();
}
