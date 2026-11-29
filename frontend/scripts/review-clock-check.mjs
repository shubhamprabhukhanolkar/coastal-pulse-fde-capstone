import { chromium } from "@playwright/test";
import assert from "node:assert/strict";

const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
let confirmed = 176;
let beats = 0;
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
await page.addInitScript(() => {
  window.__reviewFocused = true;
  Object.defineProperty(document, "hasFocus", {
    value: () => window.__reviewFocused,
  });
});
await page.route("**/api/v1/presentations/LC-2026-8841", async (route) => {
  const response = await route.fetch();
  const data = await response.json();
  await route.fulfill({
    json: {
      ...data,
      active_review_seconds: 176,
      attested: false,
      review_notes: null,
      findings: [],
    },
  });
});
await page.route("**/api/v1/**/heartbeat", (route) => {
  beats++;
  return route.fulfill({
    json: { active_seconds: confirmed, required_seconds: 180 },
  });
});
async function timeIs(value) {
  await page.waitForFunction(
    (v) =>
      document
        .querySelector(".review-timer")
        ?.textContent.replace(/\s/g, "")
        .startsWith(v),
    value,
  );
}
try {
  await page.goto("http://localhost:5173/login");
  await page.getByRole("button", { name: /Trade Operations/ }).click();
  await page.getByRole("button", { name: "Enter local workbench" }).click();
  await page.locator(".lc-row").first().waitFor();
  await page.goto("http://localhost:5173/workbench/LC-2026-8841");
  await timeIs("02:56");
  await timeIs("02:57");
  await timeIs("02:58");
  await timeIs("02:59");
  await timeIs("03:00");
  await page.locator(".review-gate input[type=checkbox]").check();
  const attest = page.getByRole("button", {
    name: "Attest & copy notes for Trade UI",
  });
  assert.equal(
    await attest.isDisabled(),
    true,
    "Preview time must never unlock attestation",
  );
  await page
    .getByRole("status")
    .filter({ hasText: "Confirming review time" })
    .waitFor();
  await page.evaluate(() => {
    window.__reviewFocused = false;
  });
  const frozen = await page.locator(".review-timer").innerText();
  await page.waitForTimeout(2100);
  assert.equal(
    await page.locator(".review-timer").innerText(),
    frozen,
    "Blur pauses the display",
  );
  assert.ok(beats <= 3, "No heartbeat request every second");
  confirmed = 180;
  await page.evaluate(() => {
    window.__reviewFocused = true;
  });
  await page.waitForFunction(
    () =>
      ![...document.querySelectorAll(".review-gate button")].find((b) =>
        b.textContent.includes("Attest & copy"),
      )?.disabled,
  );
  await page
    .getByRole("link", { name: "Portal Assistant", exact: true })
    .click();
  await page.getByRole("button", { name: "Guide my next step" }).waitFor();
  const before = beats;
  await page.waitForTimeout(5200);
  assert.equal(beats, before, "Leaving workbench cleans up timers");
  assert.deepEqual(errors, []);
  console.log(
    "Review clock passed: one-second ticks, blur pause, server-only attestation, five-second heartbeat cadence and route cleanup. All review responses mocked; no actual review or attestation changed.",
  );
} finally {
  await browser.close();
}
