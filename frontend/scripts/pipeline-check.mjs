import { chromium } from "@playwright/test";
import assert from "node:assert/strict";
const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 1050 } });
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
try {
  for (const role of ["cfo", "ciso", "cro"]) {
    const login = await page.request.post(
      "http://localhost:5173/api/v1/auth/login",
      { data: { persona: role } },
    );
    const { access_token } = await login.json();
    await page.goto("http://localhost:5173/login");
    await page.evaluate(
      (t) => sessionStorage.setItem("coastal_token", t),
      access_token,
    );
    await page.goto("http://localhost:5173/exec/" + role);
    await page
      .getByRole("link", { name: "Case Pipeline", exact: true })
      .click();
    await page.waitForURL("**/pipeline");
    await page
      .locator(".execution-cases input")
      .first()
      .waitFor({ state: "attached" });
    // Start with a fresh selection. Backend execution and real providers are tested separately.
    const selector = page.locator(".execution-selector details");
    await selector.evaluate((e) => (e.open = true));
    const radios = page.getByRole("radio");
    assert.equal(await radios.count(), 25);
    const radio = page.getByRole("radio", { name: /04.*Pune Precision Auto/ });
    await radio.check();
    const stages = [
      "OrchestratorSupervisor",
      "IntakeSandboxGate",
      "CitedFieldExtractionAgent",
      "SanctionsPreScreenService",
      "DeterministicUCP600Engine",
      "ExtractorCrossDocAgent",
      "SemanticEvidenceCritic",
      "CritiqueAgent",
      "TriageRouter",
      "AuditArchive",
    ];
    const result = {
      run_id: "UI-ONLY",
      status: "COMPLETE",
      mode: "LIVE",
      lane: "CITED_PRECHECK",
      document_count: 7,
      finding_count: 2,
      trace: [],
      evidence_gaps: [],
      bundle_id: await radio.inputValue(),
    };
    if (role === "cfo")
      Object.assign(result, {
        known_cost_inr: "1.13",
        costs: [
          {
            action: "synthetic_fields",
            model: "test",
            fallback: false,
            input: 100,
            cached: 0,
            output: 20,
            reasoning: 0,
            inr: ".5",
            status: "SUCCESS",
          },
        ],
      });
    if (role === "cro")
      result.findings = [
        {
          title: "Synthetic comparison",
          clause: "Trusted clause",
          quote: "Source quote",
          document: "Invoice.pdf",
        },
      ];
    await page.route("**/api/v1/executive-pipeline/run", async (route) => {
      assert.equal(route.request().method(), "POST");
      assert.equal(route.request().postDataJSON().bundle_id, result.bundle_id);
      await new Promise((r) => setTimeout(r, 450));
      const events = stages.flatMap((agent) => [
        { agent, status: "RUNNING", message: "Started" },
        { agent, status: "DONE", message: "Completed" },
      ]);
      events.push({ event: "complete", result });
      await route.fulfill({
        contentType: "text/event-stream",
        body: events.map((e) => "data: " + JSON.stringify(e) + "\n\n").join(""),
      });
    });
    await page.getByRole("button", { name: "Run", exact: true }).click();
    await page
      .getByRole("heading", { name: "Execution result", exact: true })
      .waitFor();
    assert.equal(await page.locator(".execution-node.done").count(), 9);
    await page
      .getByRole("button", { name: "Inspect Cited field extraction" })
      .click();
    if (role === "cfo")
      await page.locator(".execution-cost").getByText(/0.50/).waitFor();
    else assert.equal(await page.locator(".execution-cost").count(), 0);
    for (const theme of ["light", "dark"]) {
      await page.evaluate(
        (t) => (document.documentElement.dataset.theme = t),
        theme,
      );
      await page.waitForTimeout(350);
      await page
        .locator(".execution-workspace")
        .screenshot({
          path: "../.runtime/" + role + "-pipeline-" + theme + ".png",
        });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    assert.ok(
      (await page.locator(".execution-workspace").boundingBox()).width <= 390,
    );
    await page.setViewportSize({ width: 1440, height: 1050 });
    await page.unroute("**/api/v1/executive-pipeline/run");
  }
  assert.deepEqual(errors, []);
  console.log(
    "Dedicated pipeline tabs: 25 radio cases, Run POST, event-driven statuses, role lenses, light/dark and mobile passed.",
  );
} finally {
  await browser.close();
}
