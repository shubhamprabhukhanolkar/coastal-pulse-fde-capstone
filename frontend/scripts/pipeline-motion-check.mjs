import { chromium } from "@playwright/test";
import assert from "node:assert/strict";

const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1500, height: 1100 } });
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
// A timed local ReadableStream exercises real browser stream handling and
// intermediate states without model charges or changes to customer cases.
await page.addInitScript(() => {
  localStorage.setItem("coastal_ui_sounds", "false");
  window.__pipelineTest = {
    cues: [],
    counter: 0,
    emitted: [],
    oscillators: 0,
    scenario: "success",
    done: false,
    result: null,
  };
  window.addEventListener("coastal-pipeline-cue", (e) =>
    window.__pipelineTest.cues.push(e.detail.kind),
  );
  window.AudioContext = class {
    state = "running";
    currentTime = 0;
    destination = {};
    async resume() {}
    createOscillator() {
      return {
        frequency: { value: 0 },
        connect() {},
        disconnect() {},
        start() {
          window.__pipelineTest.oscillators++;
        },
        stop() {
          this.onended?.();
        },
      };
    }
    createGain() {
      return {
        gain: {
          setValueAtTime() {},
          linearRampToValueAtTime() {},
          exponentialRampToValueAtTime() {},
          cancelScheduledValues() {},
          setTargetAtTime() {},
        },
        connect() {},
        disconnect() {},
      };
    }
  };
  const original = window.fetch.bind(window);
  window.fetch = async (input, init) => {
    const path = String(input);
    if (path.includes("/executive-pipeline/runs/MOTION-ONLY"))
      return new Response(
        JSON.stringify({
          ...window.__pipelineTest.result,
          status: window.__pipelineTest.done ? "COMPLETE" : "RUNNING",
          trace: [],
        }),
      );
    if (!path.endsWith("/executive-pipeline/run")) return original(input, init);
    const test = window.__pipelineTest;
    test.done = false;
    test.counter++;
    const runId = "MOTION-ONLY-" + test.counter;
    const event = (agent, status, message = agent + " " + status) => ({
      agent,
      status,
      message,
    });
    let events = [
      event("OrchestratorSupervisor", "RUNNING"),
      event("IntakeSandboxGate", "RUNNING"),
      event("IntakeSandboxGate", "DONE"),
      event("CitedFieldExtractionAgent", "RUNNING"),
    ];
    if (test.scenario === "retry")
      events.push(
        event("CitedFieldExtractionAgent", "RETRY"),
        event("CitedFieldExtractionAgent", "RUNNING"),
      );
    if (test.scenario === "blocked")
      events = [
        event("OrchestratorSupervisor", "RUNNING"),
        event("IntakeSandboxGate", "RUNNING"),
        event("IntakeSandboxGate", "BLOCKED"),
      ];
    else
      events.push(
        event("CitedFieldExtractionAgent", "DONE"),
        event("DeterministicUCP600Engine", "RUNNING"),
        event("SanctionsPreScreenService", "RUNNING"),
        event("DeterministicUCP600Engine", "DONE"),
        event("SanctionsPreScreenService", "DONE"),
        event("ExtractorCrossDocAgent", "RUNNING"),
        event("SemanticEvidenceCritic", "RUNNING"),
        event("SemanticEvidenceCritic", "DONE"),
        event("ExtractorCrossDocAgent", "DONE"),
        event("CritiqueAgent", "RUNNING"),
        event("CritiqueAgent", "DONE"),
        event("TriageRouter", "RUNNING"),
        event("TriageRouter", "DONE"),
      );
    events.push(
      event("AuditArchive", "DONE"),
      event("OrchestratorSupervisor", "DONE"),
    );
    test.result = {
      run_id: runId,
      status: "COMPLETE",
      bundle_id: JSON.parse(init.body).bundle_id,
      mode: test.scenario === "blocked" ? "INCOMPLETE" : "LIVE",
      lane: test.scenario === "blocked" ? "SECURITY_BLOCKED" : "CITED_PRECHECK",
      document_count: 7,
      finding_count: test.scenario === "blocked" ? 0 : 2,
      evidence_gaps: [],
      costs: [],
      known_cost_inr: "0",
      trace: events,
    };
    return new Response(
      new ReadableStream({
        async start(controller) {
          const encoder = new TextEncoder();
          for (const e of events) {
            test.emitted.push(e.agent + ":" + e.status);
            controller.enqueue(
              encoder.encode(
                "data: " + JSON.stringify({ ...e, run_id: runId }) + "\n\n",
              ),
            );
            await new Promise((r) =>
              setTimeout(
                r,
                e.status === "RETRY" ||
                  (e.agent === "SemanticEvidenceCritic" &&
                    e.status === "RUNNING")
                  ? 1100
                  : e.status === "RUNNING"
                    ? 450
                    : 55,
              ),
            );
          }
          test.done = true;
          controller.enqueue(
            encoder.encode(
              "data: " +
                JSON.stringify({ event: "complete", result: test.result }) +
                "\n\n",
            ),
          );
          controller.close();
        },
      }),
      { headers: { "Content-Type": "text/event-stream" } },
    );
  };
});

try {
  const auth = await page.request.post(
    "http://localhost:5173/api/v1/auth/login",
    { data: { persona: "cfo" } },
  );
  const { access_token } = await auth.json();
  await page.goto("http://localhost:5173/login");
  await page.evaluate(
    (t) => sessionStorage.setItem("coastal_token", t),
    access_token,
  );
  await page.goto("http://localhost:5173/pipeline");
  const dropdown = page.getByRole("combobox", {
    name: "Select synthetic case",
  });
  await page.waitForFunction(
    () =>
      document.querySelectorAll("#pipeline-case-select option").length === 26,
  );
  const bundle = await dropdown
    .locator("option")
    .filter({ hasText: /04.*Pune Precision Auto/ })
    .getAttribute("value");
  await dropdown.selectOption(bundle);
  assert.equal(await page.getByRole("radio").count(), 0);
  assert.deepEqual(
    await page.evaluate(() => window.__pipelineTest.cues),
    [],
    "restoring a saved result is silent",
  );
  await page.getByRole("button", { name: "Run", exact: true }).click();
  await page.locator(".pipeline-edge.running").first().waitFor();
  assert.ok((await page.locator(".pipeline-packet animateMotion").count()) > 0);
  await page
    .getByRole("heading", { name: "Execution result", exact: true })
    .waitFor();
  assert.equal(await page.locator(".pipeline-edge.done").count(), 10);
  assert.deepEqual(
    await page.evaluate(() => window.__pipelineTest.cues),
    [],
    "muted execution stays silent",
  );
  assert.equal(await page.evaluate(() => window.__pipelineTest.oscillators), 0);

  await page.getByRole("switch", { name: "Interface sounds" }).click();
  await page.evaluate(() => {
    window.__pipelineTest.scenario = "retry";
  });
  await page.getByRole("button", { name: "Run", exact: true }).click();
  const amber = await (
    await page.waitForFunction(() => {
      const line = document.querySelector(
        ".pipeline-edge.retry .pipeline-edge-line",
      );
      return line && getComputedStyle(line).getPropertyValue("--edge-color");
    })
  ).jsonValue();
  const blue = await (
    await page.waitForFunction(() => {
      const line = document.querySelector(
        '.pipeline-edge[data-to="SemanticEvidenceCritic"].running .pipeline-edge-line',
      );
      return line && getComputedStyle(line).getPropertyValue("--edge-color");
    })
  ).jsonValue();
  assert.notEqual(amber, blue);
  await page
    .locator(".execution-topology")
    .screenshot({ path: "../.runtime/pipeline-active-critic.png" });
  await page
    .getByRole("heading", { name: "Execution result", exact: true })
    .waitFor();
  const cues = await page.evaluate(() => window.__pipelineTest.cues);
  assert.ok(
    ["start", "stage", "critic", "retry", "complete"].every((c) =>
      cues.includes(c),
    ),
    JSON.stringify(cues),
  );
  assert.ok((await page.evaluate(() => window.__pipelineTest.oscillators)) > 0);

  await page.evaluate(() => {
    window.__pipelineTest.scenario = "blocked";
  });
  await page.getByRole("button", { name: "Run", exact: true }).click();
  await page
    .locator(".pipeline-edge.blocked")
    .first()
    .waitFor({ state: "attached" });
  await page
    .getByRole("heading", { name: "Execution result", exact: true })
    .waitFor();
  assert.ok((await page.locator(".pipeline-edge.skipped").count()) > 0);
  assert.equal(
    await page.locator(".pipeline-edge.done").count(),
    0,
    "blocked intake never becomes a passed handoff",
  );
  assert.equal(
    await page.evaluate(() => window.__pipelineTest.cues.at(-1)),
    "blocked",
  );

  await page.getByRole("switch", { name: "Interface sounds" }).click();
  const before = await page.evaluate(() => window.__pipelineTest.oscillators);
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.evaluate(() => {
    window.__pipelineTest.scenario = "success";
  });
  await page.getByRole("button", { name: "Run", exact: true }).click();
  await page.locator(".pipeline-edge.running").first().waitFor();
  assert.equal(await page.locator(".pipeline-packet animateMotion").count(), 0);
  assert.equal(
    await page
      .locator(".pipeline-edge-line.flowing")
      .first()
      .evaluate((e) => getComputedStyle(e).animationName),
    "none",
  );
  await page
    .getByRole("heading", { name: "Execution result", exact: true })
    .waitFor();
  assert.equal(
    await page.evaluate(() => window.__pipelineTest.oscillators),
    before,
  );
  await page.setViewportSize({ width: 390, height: 844 });
  await page.waitForFunction(
    () => document.documentElement.scrollWidth <= innerWidth,
  );
  assert.ok(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
    "no page overflow on mobile",
  );
  assert.deepEqual(errors, []);
  console.log(
    "Streaming state colors, animated critic arrows, retry/blocked paths, muted/enabled sound, reduced motion and mobile passed.",
  );
} catch (error) {
  console.error(
    JSON.stringify(
      await page.evaluate(() => ({
        test: window.__pipelineTest,
        buttons: [...document.querySelectorAll(".execution-node")].map(
          (e) => e.className,
        ),
        error: document.querySelector(".error-box")?.textContent,
      })),
      null,
      2,
    ),
  );
  throw error;
} finally {
  await browser.close();
}
