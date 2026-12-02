import { chromium } from "@playwright/test";
import assert from "node:assert/strict";
import { mkdir, readFile } from "node:fs/promises";

await mkdir("../.runtime/dashboard-metrics", { recursive: true });
const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 1050 }, reducedMotion: "reduce" });
const errors = []; page.on("pageerror", e => errors.push(e.message));
const n = value => Number(value).toLocaleString("en-IN", { maximumFractionDigits: 2 });
const inr = value => new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 4 }).format(Number(value));
async function login(role) {
  const response = await page.request.post("http://localhost:5173/api/v1/auth/login", { data: { persona: role } });
  const auth = await response.json();
  await page.goto("http://localhost:5173/login");
  await page.evaluate(t => sessionStorage.setItem("coastal_token", t), auth.access_token);
  await page.goto("http://localhost:5173/exec/" + role);
  const data = await page.request.get("http://localhost:5173/api/v1/exec/" + role, { headers: { Authorization: "Bearer " + auth.access_token } });
  return data.json();
}
try {
  const finance = await login("cfo"), costs = finance.processing_costs;
  const tokenomics = page.getByLabel("Case tokenomics");
  await tokenomics.getByRole("heading", { name: "Tokenomics", exact: true }).waitFor();
  const stat = label => tokenomics.locator(".tokenomics-stats > div").filter({ has: page.getByText(label, { exact: true }) }).locator("strong");
  assert.equal(await stat("Average tokens / case").innerText(), n(costs.tokenomics.per_case.total_tokens));
  assert.equal(await stat("AI cost / case").innerText(), inr(costs.ai_per_case_inr));
  assert.equal(await stat("AI + allocation / case").innerText(), inr(costs.allocated_per_case_inr));
  assert.equal(await stat("Model calls / case").innerText(), n(costs.tokenomics.calls_per_case));
  await tokenomics.getByText("Model rates · USD per 1M tokens", { exact: true }).click();
  await tokenomics.getByRole("table", { name: "Configured token prices" }).waitFor();
  for (const theme of ["dark", "light"]) {
    await page.evaluate(t => document.documentElement.dataset.theme = t, theme);
    await page.waitForTimeout(350);
    await tokenomics.screenshot({ path: `../.runtime/dashboard-metrics/cfo-tokenomics-${theme}.png` });
  }
  await page.setViewportSize({ width: 390, height: 844 });
  await page.waitForTimeout(350);
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), "CFO tokenomics overflow");
  await page.setViewportSize({ width: 1440, height: 1050 });

  await login("ciso");
  const security = page.getByLabel("CISO threat incident report");
  await security.getByRole("button", { name: "Scan existing bundles", exact: true }).waitFor();
  const scanned = page.waitForResponse(r => r.url().endsWith("/security/synthetic-scan") && r.request().method() === "POST");
  await security.getByRole("button", { name: "Scan existing bundles", exact: true }).click();
  const scanResponse = await scanned; assert.equal(scanResponse.status(), 200);
  const report = (await scanResponse.json()).scan;
  assert.equal(report.bundles_scanned, 25);
  assert.equal(report.model_calls, 0);
  await security.getByRole("button", { name: "Scan existing bundles", exact: true }).waitFor();
  assert.match(await security.innerText(), new RegExp(report.documents_scanned + " PDFs"));
  const threatStat = label => security.locator(".threat-stats > div").filter({ has: page.getByText(label, { exact: true }) }).locator("strong");
  assert.equal(await threatStat("SWIFT / payment flags").innerText(), String(report.counts.SWIFT_PAYMENT));
  assert.equal(await threatStat("Prompt injections").innerText(), String(report.counts.PROMPT_INJECTION));
  const filter = security.getByLabel("Threat incident category");
  await filter.selectOption("SWIFT_PAYMENT");
  assert.equal(await security.getByRole("table", { name: "Synthetic threat incidents" }).locator("tbody tr").count(), report.counts.SWIFT_PAYMENT);
  await filter.selectOption("ALL");
  const downloaded = page.waitForEvent("download");
  await security.getByRole("button", { name: "Download threat incident report" }).click();
  const download = await downloaded;
  await download.saveAs("../.runtime/dashboard-metrics/synthetic-incidents.json");
  const exported = JSON.parse(await readFile("../.runtime/dashboard-metrics/synthetic-incidents.json", "utf8"));
  assert.equal(exported.scan.total_incidents, report.total_incidents);
  assert.equal(exported.scan.scope, "EXISTING_SYNTHETIC_LC_BUNDLES");
  for (const theme of ["dark", "light"]) {
    await page.evaluate(t => document.documentElement.dataset.theme = t, theme);
    await page.waitForTimeout(350);
    await security.screenshot({ path: `../.runtime/dashboard-metrics/ciso-threats-${theme}.png` });
  }
  await page.setViewportSize({ width: 390, height: 844 }); await page.waitForTimeout(350);
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), "CISO threats overflow");
  await page.setViewportSize({ width: 1440, height: 1050 });

  const risk = await login("cro");
  const oversight = page.getByLabel("CRO threat incident report");
  await oversight.getByRole("heading", { name: "Threat & incident report", exact: true }).waitFor();
  assert.equal(risk.threats.scan.total_incidents, report.total_incidents);
  await oversight.screenshot({ path: "../.runtime/dashboard-metrics/cro-threats.png" });
  await page.setViewportSize({ width: 390, height: 844 }); await page.waitForTimeout(350);
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), "CRO threats overflow");
  assert.deepEqual(errors, []);
  console.log(JSON.stringify({ passed: true, tokenomics: costs.tokenomics, scan: { bundles: report.bundles_scanned, documents: report.documents_scanned, counts: report.counts }, checks: ["CFO token and cost averages match API", "configured prices", "CISO existing-corpus scan", "category filter", "JSON download", "CRO shared incident report", "dark/light/mobile"] }, null, 2));
} finally { await browser.close(); }
