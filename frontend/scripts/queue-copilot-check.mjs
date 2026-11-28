import assert from "node:assert/strict";
import { mkdir } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { chromium } from "@playwright/test";

const out = new URL("../../.runtime/browser/", import.meta.url);
await mkdir(out, { recursive: true });
const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
try {
  await page.goto("http://localhost:5173/login");
  await page.getByRole("button", { name: /Trade Operations/ }).click();
  await page.getByRole("button", { name: "Enter local workbench" }).click();
  const launcher = page.getByRole("button", { name: "Open Queue Copilot" });
  await launcher.waitFor();
  assert.equal(await launcher.locator(".copilot-companion").count(), 1);
  assert.notEqual(
    await launcher
      .locator(".companion-float")
      .evaluate((node) => getComputedStyle(node).animationName),
    "none",
  );
  await page.emulateMedia({ reducedMotion: "reduce" });
  assert.equal(
    await launcher
      .locator(".companion-float")
      .evaluate((node) => getComputedStyle(node).animationName),
    "none",
  );
  await page.emulateMedia({ reducedMotion: "no-preference" });
  assert.equal(await page.locator(".sidebar .gateway").count(), 0);
  const launcherBounds = await launcher.boundingBox();
  assert.ok(launcherBounds.x > 1000);
  await launcher.locator(".icon-box").click();
  const panel = page.getByRole("dialog", { name: "Queue Copilot" });
  await panel.waitFor();
  const bounds = await panel.boundingBox();
  assert.ok(Math.abs(bounds.x + bounds.width - 1440) < 1);
  const handle = panel.getByRole("button", { name: "Move Queue Copilot" });
  const grip = await handle.boundingBox();
  await page.mouse.move(grip.x + 15, grip.y + 12);
  await page.mouse.down();
  await page.mouse.move(grip.x - 350, grip.y + 120, { steps: 12 });
  await page.mouse.up();
  const moved = await panel.boundingBox();
  assert.ok(moved.x < bounds.x - 300 && moved.y > bounds.y);
  assert.ok(moved.height <= 680);
  await handle.focus();
  await page.keyboard.press("ArrowLeft");
  assert.ok((await panel.boundingBox()).x < moved.x);
  const gripAgain = await handle.boundingBox();
  await page.mouse.move(gripAgain.x + 15, gripAgain.y + 12);
  await page.mouse.down();
  await page.mouse.move(-100, -100, { steps: 6 });
  await page.mouse.up();
  const clamped = await panel.boundingBox();
  assert.ok(clamped.x >= 0 && clamped.y >= 0);
  await panel.getByRole("button", { name: "Dock copilot to right" }).click();
  const docked = await panel.boundingBox();
  assert.ok(
    Math.abs(docked.x + docked.width - 1440) < 1 && docked.y === bounds.y,
  );
  const cases = panel.getByLabel("Copilot presentation context");
  const resizeHandle = panel.getByRole("button", {
    name: "Resize Queue Copilot",
  });
  const resizeGrip = await resizeHandle.boundingBox();
  await page.mouse.move(resizeGrip.x + 12, resizeGrip.y + 12);
  await page.mouse.down();
  await page.mouse.move(resizeGrip.x - 120, resizeGrip.y - 180, { steps: 10 });
  await page.mouse.up();
  const larger = await panel.boundingBox();
  assert.ok(
    larger.width > docked.width + 100 && larger.height < docked.height - 100,
  );
  await resizeHandle.focus();
  await page.keyboard.press("ArrowRight");
  const narrower = await panel.boundingBox();
  assert.ok(narrower.width < larger.width);
  await handle.focus();
  await page.keyboard.press("ArrowLeft");
  const afterMove = await panel.boundingBox();
  assert.equal(afterMove.width, narrower.width);
  assert.equal(afterMove.height, narrower.height);
  const shrinking = await resizeHandle.boundingBox();
  await page.mouse.move(shrinking.x + 12, shrinking.y + 12);
  await page.mouse.down();
  await page.mouse.move(1600, -100, { steps: 8 });
  await page.mouse.up();
  const minimum = await panel.boundingBox();
  assert.equal(minimum.width, 340);
  assert.equal(minimum.height, 360);
  await panel.getByRole("button", { name: "Dock copilot to right" }).click();
  const resetSize = await panel.boundingBox();
  assert.equal(resetSize.width, docked.width);
  assert.equal(resetSize.height, docked.height);
  await cases.locator("option").nth(1).waitFor({ state: "attached" });
  await cases.selectOption("LC-DEMO-20261128-04");
  await cases.selectOption("");
  // UI verification only: never call an external model from this check.
  await page.route("**/api/v1/chat", (route) =>
    route.fulfill({
      contentType: "text/event-stream",
      body:
        "data: " +
        JSON.stringify({
          event: "complete",
          text: "Fast-Track Ready is a queue priority. A qualified checker must review the evidence and make the final decision.",
          citations: [
            {
              doc_name: "portal_guide_kb.md#fast_track",
              page_number: 1,
              verbatim_quote: "Fast-Track Ready is a queue priority.",
            },
          ],
          critic: "VERIFIED",
          gateway: {
            mode: "DIAGNOSTIC",
            provider: "LOCAL",
            reason: "Mocked UI check; no external model called",
          },
        }) +
        "\n\n",
    }),
  );
  await panel
    .getByLabel("Copilot message")
    .fill(
      "What does Fast-Track Ready mean, and is a human decision still required?",
    );
  const replyPromise = page.waitForResponse(
    (r) => r.url().endsWith("/api/v1/chat"),
    { timeout: 120000 },
  );
  await panel.getByRole("button", { name: "Send message" }).click();
  const response = await replyPromise;
  assert.equal(response.status(), 200);
  const events = (await response.text())
    .split("\n")
    .filter((line) => line.startsWith("data: "))
    .map((line) => JSON.parse(line.slice(6)));
  const done = events.find((e) => e.event === "complete");
  assert.ok(done && done.citations.length && done.critic === "VERIFIED");
  assert.equal(response.request().postDataJSON().context, "portal_assistant");
  assert.equal(done.gateway.mode, "DIAGNOSTIC");
  await panel.locator(".model-provenance").waitFor();
  assert.match(await panel.locator(".model-provenance").innerText(), /no LLM/);
  await page.screenshot({
    path: fileURLToPath(new URL("queue-copilot-desktop.png", out)),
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
  const mobile = await panel.boundingBox();
  assert.ok(Math.abs(mobile.x + mobile.width - 390) < 1 && mobile.x >= 70);
  await handle.focus();
  await page.keyboard.press("ArrowLeft");
  await page.setViewportSize({ width: 320, height: 568 });
  await page.evaluate(
    () =>
      new Promise((resolve) =>
        requestAnimationFrame(() => requestAnimationFrame(resolve)),
      ),
  );
  const resized = await panel.boundingBox();
  assert.ok(
    resized.x >= 0 &&
      resized.y >= 0 &&
      resized.x + resized.width <= 321 &&
      resized.y + resized.height <= 569,
  );
  await panel.getByRole("button", { name: "Dock copilot to right" }).click();
  await page.setViewportSize({ width: 390, height: 844 });
  await page.screenshot({
    path: fileURLToPath(new URL("queue-copilot-mobile.png", out)),
  });
  await page.keyboard.press("Escape");
  await launcher.waitFor();
  await page.keyboard.press("Control+k");
  await panel.waitFor();
  assert.ok(await panel.locator(".model-provenance").count());
  await panel.getByRole("button", { name: "Close copilot" }).click();
  assert.deepEqual(errors, []);
  console.log(
    JSON.stringify({
      status: "passed",
      live_verified: false,
      checks:
        "sidebar removal, full launcher click, right panel, case selector, RAG request, mocked citations/fallback label, mobile layout, Escape and Ctrl+K",
    }),
  );
} finally {
  await browser.close();
}
