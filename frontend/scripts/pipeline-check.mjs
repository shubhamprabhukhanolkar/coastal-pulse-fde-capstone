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
    const dropdown = page.getByRole("combobox", {
      name: "Select synthetic case",
    });
    await page.waitForFunction(
      () =>
        document.querySelectorAll("#pipeline-case-select option").length === 26,
    );
    assert.equal(await dropdown.locator("option").count(), 26);
    assert.equal(await page.getByRole("radio").count(), 0);
    const selectedOption = dropdown
      .locator("option")
      .filter({ hasText: /04.*Pune Precision Auto/ });
    const bundleId = await selectedOption.getAttribute("value");
    await dropdown.selectOption(bundleId);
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
      bundle_id: bundleId,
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
      assert.equal(
        route.request().postDataJSON().force_fallback,
        role !== "cfo",
      );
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
    if (role !== "cfo") {
      await page
        .getByText("Quality, security & saved evidence", { exact: true })
        .click();
      await page.getByLabel("Use fallback model on next run").check();
    }
    await page.getByRole("button", { name: "Run", exact: true }).click();
    await page
      .getByRole("heading", { name: "Execution result", exact: true })
      .waitFor();
    assert.equal(await page.locator(".execution-node.done").count(), 9);
    await page
      .getByRole("button", { name: "Inspect Cited field extraction" })
      .click();
    assert.equal(await page.locator(".pipeline-edge.done").count(), 10);
    assert.ok(
      (await page.locator(".execution-inspector").boundingBox()).height <= 421,
    );
    if (role === "cfo") {
      await page.locator(".execution-cost").getByText(/0.50/).waitFor();
      await page.getByLabel("Final case cost").getByText(/13.13/).waitFor();
      await page
        .getByRole("button", { name: "Inspect Evidence-led triage" })
        .click();
      await page
        .locator(".execution-cost")
        .getByText("No model call", { exact: true })
        .waitFor();
    } else {
      assert.equal(await page.locator(".execution-cost").count(), 0);
      await page
        .getByRole("button", { name: "Evaluate 50 PDF bundles" })
        .waitFor();
      assert.equal(
        await page
          .getByRole("link", { name: "Gateway & Sandbox Trace", exact: true })
          .count(),
        0,
      );
    }
    for (const theme of ["light", "dark"]) {
      await page.evaluate(
        (t) => (document.documentElement.dataset.theme = t),
        theme,
      );
      await page.waitForTimeout(350);
      await page.locator(".execution-workspace").screenshot({
        path: "../.runtime/" + role + "-pipeline-" + theme + ".png",
      });
    }
    await page.setViewportSize({ width: 390, height: 844 });
    assert.ok(
      (await page.locator(".execution-workspace").boundingBox()).width <= 390,
    );
    await page.setViewportSize({ width: 1440, height: 1050 });
    await page.unroute("**/api/v1/executive-pipeline/run");
    if (role !== "cfo") {
      await page.goto("http://localhost:5173/agents");
      await page.waitForURL("**/pipeline");
    }
  }
  assert.deepEqual(errors, []);
  console.log(
    "Pipeline redesign: compact 25-case dropdown, connected state-colored paths, smaller role panels, light/dark and mobile passed.",
  );
} finally {
  await browser.close();
}
