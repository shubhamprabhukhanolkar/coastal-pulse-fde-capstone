// Capture local synthetic portal screens only. No chat or AI-run requests are sent.
import { chromium } from "@playwright/test";
import { mkdir } from "node:fs/promises";
import path from "node:path";
const out = path.resolve("../.runtime/teammate-guide");
await mkdir(out, { recursive: true });
const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 1000 }, reducedMotion: "reduce" });
await page.route("**/api/v1/chat", (route) => route.abort());
await page.route("**/api/v1/demo-bundles/analyze", (route) => route.abort());
async function settled() {
  await page.waitForFunction(() => [...document.querySelectorAll('.card, .lc-row')].every((node) => Number(getComputedStyle(node).opacity) > .99));
}
try {
  await page.goto("http://localhost:5173/login");
  await page.getByRole("button", { name: /Trade Operations/ }).click();
  await page.getByRole("button", { name: "Enter local workbench" }).click();
  await page.locator(".lc-row").first().waitFor();
  await settled();
  await page.screenshot({ path: path.join(out, "queue.png") });
  await page.getByRole("textbox", { name: "Search presentations" }).fill("LC-DEMO-20261128-04");
  await page.getByRole("link", { name: "Open workbench" }).click();
  const evidence = page.locator(".evidence-review");
  await evidence.waitFor();
  await settled();
  await evidence.screenshot({ path: path.join(out, "evidence.png") });
  const goods = evidence.locator("tbody tr").filter({ hasText: "Invoice goods" });
  await goods.locator(".evidence-source").click();
  await page.locator(".comparator canvas").waitFor();
  await page.waitForFunction(() => [...document.querySelectorAll('.comparator canvas')].some((canvas) => canvas.width > 0));
  await settled();
  await page.locator(".comparator").screenshot({ path: path.join(out, "source-comparator.png") });
  await page.goto("http://localhost:5173/agents");
  await page.getByRole("heading", { name: "Supervised agent topology" }).waitFor();
  await settled();
  await page.locator(".topology").screenshot({ path: path.join(out, "agents.png") });
  console.log("Captured queue, evidence, source comparator and topology from localhost; no model calls.");
} finally { await browser.close(); }
