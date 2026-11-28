import assert from "node:assert/strict";
import { mkdir } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import { chromium } from "@playwright/test";

const out = new URL("../../.runtime/browser/", import.meta.url);
await mkdir(out, { recursive: true });
const browser = await chromium.launch({
  channel: process.env.CI ? "chromium" : "chrome",
  headless: true,
});
const page = await browser.newPage({
  viewport: { width: 1440, height: 1000 },
  reducedMotion: "reduce",
});
const errors = [];
page.on("pageerror", (error) => errors.push(error.message));
try {
  await page.goto(process.env.DEMO_CHECK_URL || "http://localhost:5173/login");
  await page.getByRole("button", { name: /Trade Operations/ }).click();
  await page.getByRole("button", { name: "Enter local workbench" }).click();
  await page.getByRole("heading", { name: /Every presentation/ }).waitFor();
  await page
    .getByRole("textbox", { name: "Search presentations" })
    .fill("LC-DEMO-20261128-04");
  const submittedCase = page.locator(".lc-row").filter({
    has: page.getByRole("link", { name: "LC-DEMO-20261128-04", exact: true }),
  });
  await submittedCase.waitFor();
  assert.match(await submittedCase.innerText(), /Previously submitted/);
  assert.match(await submittedCase.innerText(), /7 PDFs extracted/);
  assert.match(await submittedCase.innerText(), /Pre-check complete/);
  assert.match(await submittedCase.innerText(), /2 cited findings/);
  assert.match(await submittedCase.innerText(), /Awaiting analyst review/);
  await submittedCase.getByRole("link", { name: "Open workbench" }).click();
  await page
    .getByRole("heading", { name: "Source document comparator" })
    .waitFor();
  assert.match(
    await page.locator(".page-heading").innerText(),
    /Pune Precision Auto/,
  );
  assert.match(
    await page.locator(".workbench-layout").innerText(),
    /Invoice goods differ/,
  );
  await page.getByRole("link", { name: "Triage queue", exact: true }).click();
  await page
    .getByRole("button", { name: "Simulate customer submission" })
    .click();
  const modal = page.getByRole("dialog");
  await modal.getByRole("button", { name: "Synthetic demo library" }).click();
  const selector = modal.getByLabel("Synthetic demo bundle");
  await selector.locator("option").nth(24).waitFor({ state: "attached" });
  assert.equal(await selector.locator("option").count(), 25);
  await selector.selectOption({
    label: "13. Himalayan EngiCast — GoodsMismatch Alone",
  });
  assert.equal(await modal.locator(".file-list > div").count(), 7);
  assert.match(await modal.innerText(), /presentation date 2026-11-28/);
  assert.match(await modal.innerText(), /no external AI calls/);
  await page.screenshot({
    path: fileURLToPath(new URL("demo-library-desktop.png", out)),
    fullPage: true,
  });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.evaluate(() => new Promise((resolve) => requestAnimationFrame(() => requestAnimationFrame(resolve))));
  const layout = await page.evaluate(() => ({
    width: innerWidth,
    contentWidth: document.documentElement.scrollWidth,
    overflowing: [...document.querySelectorAll("body *")].filter((element) => element.getBoundingClientRect().right > innerWidth + 1).slice(0, 12).map((element) => ({ className: element.className, right: element.getBoundingClientRect().right })),
  }));
  assert.ok(
    layout.contentWidth <= layout.width, JSON.stringify(layout),
  );
  assert.ok(
    await modal.evaluate(
      (element) => element.scrollWidth <= element.clientWidth,
    ),
  );
  await page.screenshot({
    path: fileURLToPath(new URL("demo-library-mobile.png", out)),
    fullPage: true,
  });
  await page.setViewportSize({ width: 1440, height: 1000 });
  await modal.getByRole("button", { name: "Run assistive pre-check" }).click();
  const open = modal.getByRole("button", { name: "Open presentation" });
  await open.waitFor({ timeout: 30000 });
  assert.match(await modal.innerText(), /Cited pre-check/);
  assert.match(await modal.innerText(), /CritiqueAgent/);
  await open.click();
  await page
    .getByRole("heading", { name: "Source document comparator" })
    .waitFor();
  assert.match(
    await page.locator(".page-heading").innerText(),
    /Himalayan EngiCast/,
  );
  assert.match(
    await page.locator(".workbench-layout").innerText(),
    /Invoice goods differ/,
  );
  await page.locator("canvas").waitFor();
  await page.screenshot({
    path: fileURLToPath(new URL("demo-workbench.png", out)),
    fullPage: true,
  });
  assert.deepEqual(errors, []);
  console.log(
    "Demo browser check passed: preloaded customer cases, extraction/results/review status, existing cited workbench, 25 scenarios, mobile layout and simulated submission.",
  );
} finally {
  await browser.close();
}
