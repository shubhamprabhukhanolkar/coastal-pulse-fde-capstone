import assert from "node:assert/strict";
import { mkdir, readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { chromium } from "@playwright/test";

const out = new URL("../../.runtime/browser/", import.meta.url);
await mkdir(out, { recursive: true });
const proof = JSON.parse(
  await readFile(
    new URL("../../.runtime/synthetic-ai-proof-04.json", import.meta.url),
    "utf8",
  ),
);
const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await browser.newPage({
  viewport: { width: 1440, height: 1000 },
  reducedMotion: "reduce",
});
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
try {
  await page.goto("http://localhost:5173/login");
  await page.getByRole("button", { name: /Trade Operations/ }).click();
  await page.getByRole("button", { name: "Enter local workbench" }).click();
  await page
    .getByRole("textbox", { name: "Search presentations" })
    .fill("LC-DEMO-20261128-04");
  const assignment = page.getByRole("combobox", {
    name: "Assign LC-DEMO-20261128-04",
  });
  await assignment.waitFor();
  const previous = await assignment.inputValue();
  const assigned = page.waitForResponse(
    (r) => r.url().endsWith("/assign") && r.request().method() === "POST",
  );
  await assignment.selectOption("demo-leela");
  assert.equal((await assigned).status(), 200);
  await page.waitForFunction(
    () =>
      !document.querySelector('select[aria-label="Assign LC-DEMO-20261128-04"]')
        .disabled,
  );
  assert.equal(await assignment.inputValue(), "demo-leela");
  assert.match(await page.locator(".lc-row").innerText(), /Simulated SLA/);
  const restored = page.waitForResponse(
    (r) => r.url().endsWith("/assign") && r.request().method() === "POST",
  );
  await assignment.selectOption(previous);
  assert.equal((await restored).status(), 200);
  await page.getByRole("link", { name: "Open workbench" }).click();
  await page
    .getByRole("heading", { name: "Extracted evidence comparison" })
    .waitFor();
  assert.equal(await page.locator(".evidence-table tbody tr").count(), 11);
  const goods = page
    .locator(".evidence-table tbody tr")
    .filter({ hasText: "Invoice goods" });
  assert.match(await goods.innerText(), /41Cr4/);
  assert.match(await goods.innerText(), /42CrMo4/);
  await goods.locator(".evidence-source").click();
  await page.locator(".clause-diff").waitFor();
  assert.match(
    await page.locator(".clause-diff").innerText(),
    /Goods: Precision steel shafts Grade 42CrMo4/,
  );
  const runButton = page.getByRole("button", {
    name: "Run AI pre-check (synthetic)",
  });
  assert.equal(await runButton.isEnabled(), true);
  // Only the UI submission is mocked; the proof above came from a separate real-model localhost smoke test.
  await page.route("**/api/v1/demo-bundles/analyze", (route) =>
    route.fulfill({
      contentType: "text/event-stream",
      body:
        "data: " +
        JSON.stringify({
          agent: "CitedFieldExtractionAgent",
          status: "DONE",
          message: "UI fixture: field extraction complete",
        }) +
        "\n\n" +
        "data: " +
        JSON.stringify({
          event: "complete",
          lc_id: proof.lc_id,
          lane: proof.lane,
        }) +
        "\n\n",
    }),
  );
  await runButton.click();
  await page
    .getByRole("button", { name: "Open analyzed presentation" })
    .click();
  await page.waitForURL("**/workbench/" + proof.lc_id);
  await page
    .getByRole("heading", { name: "Extracted evidence comparison" })
    .waitFor();
  await page.waitForFunction(() =>
    /gemini|groq/i.test(
      document.querySelector(".evidence-review .model-provenance")
        ?.textContent || "",
    ),
  );
  assert.match(
    await page.locator(".evidence-review .model-provenance").innerText(),
    /gemini|groq/i,
  );
  assert.ok(
    await page
      .getByText("AI extracted · quote verified", { exact: true })
      .count(),
  );
  await page.evaluate(() => scrollTo(0, 0));
  await page.waitForFunction(() => [...document.querySelectorAll('.evidence-review, .synthetic-analysis')].every((node) => Number(getComputedStyle(node).opacity) > .99));
  await page.screenshot({
    path: fileURLToPath(new URL("prototype-evidence-desktop.png", out)),
  });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.evaluate(
    () =>
      new Promise((resolve) =>
        requestAnimationFrame(() => requestAnimationFrame(resolve)),
      ),
  );
  assert.ok(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  );
  assert.ok(
    await page
      .locator(".evidence-table-scroll")
      .evaluate((e) => e.scrollWidth > e.clientWidth),
  );
  await page.screenshot({
    path: fileURLToPath(new URL("prototype-evidence-mobile.png", out)),
  });
  assert.deepEqual(errors, []);
  console.log(
    "Prototype checks passed: assignment/restore, simulated SLA, 11 evidence checks, citation navigation, AI-run controls, real model provenance, and mobile table scrolling.",
  );
} finally {
  await browser.close();
}
