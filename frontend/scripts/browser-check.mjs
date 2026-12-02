import { chromium } from "@playwright/test";
import assert from "node:assert/strict";
import { mkdir, writeFile } from "node:fs/promises";
const out = "../.runtime/browser";
await mkdir(out, { recursive: true });
const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await browser.newPage({
  viewport: { width: 1440, height: 1000 },
  reducedMotion: "reduce",
});
const errors = [],
  checks = [];
page.on("pageerror", (e) => errors.push(e.message));
// Browser checks exercise UI without paid model calls or changing operational demo reviews.
await page.route("**/api/v1/chat", (r) =>
  r.fulfill({
    contentType: "text/event-stream",
    body:
      "data: " +
      JSON.stringify({
        event: "complete",
        text: "Role-aware local test response",
        citations: [],
        sources: [],
        actions: [],
        gateway: { mode: "DIAGNOSTIC", provider: "LOCAL" },
      }) +
      "\n\n",
  }),
);
await page.route("**/api/v1/**/heartbeat", (r) =>
  r.fulfill({ json: { active_seconds: 0, required_seconds: 180 } }),
);
const matrix = {
  checker: ["Triage Queue", "Case Workbench", "Portal Assistant"],
  cfo: [
    "Commercial & FinOps",
    "SLA & Volume Pulse",
    "Case Pipeline",
    "Portal Assistant",
  ],
  ciso: [
    "Security & Residency",
    "Security Envelope",
    "Case Pipeline",
    "Portal Assistant",
  ],
  cro: [
    "Model Risk & Audit",
    "Prompt Governance",
    "QA Case Audit",
    "Case Pipeline",
    "Portal Assistant",
  ],
};
const home = {
  checker: "/queue",
  cfo: "/exec/cfo",
  ciso: "/exec/ciso",
  cro: "/exec/cro",
};
const names = {
  checker: "Trade Operations • Senior CDCS",
  cfo: "Finance • CFO",
  ciso: "Security • CISO",
  cro: "Risk & Assurance • CRO",
};
async function switchTo(role) {
  await page
    .getByRole("button", { name: "Switch Demo Persona", exact: true })
    .click();
  await page.getByRole("button", { name: names[role], exact: true }).click();
  await page.waitForURL("**" + home[role]);
  await page.locator("aside nav a").first().waitFor();
}
async function sidebar(role) {
  assert.deepEqual(
    await page
      .locator("aside nav a")
      .evaluateAll((ns) => ns.map((n) => n.getAttribute("aria-label"))),
    matrix[role],
  );
  checks.push(role + " exact sidebar");
}
async function redirect(role, path) {
  await page.goto("http://localhost:5173" + path);
  await page.waitForURL("**" + home[role]);
  await page.getByRole("status").filter({ hasText: "authorized" }).waitFor();
  checks.push(role + " rejects " + path);
}
try {
  await page.goto("http://localhost:5173/login");
  await page.getByRole("button", { name: /Trade Operations/ }).click();
  await page.getByRole("button", { name: "Enter local workbench" }).click();
  await page.locator(".lc-row").first().waitFor();
  await sidebar("checker");
  const total = await page.evaluate(async () => {
    let r = await fetch("/api/v1/presentations", {
      headers: {
        Authorization: "Bearer " + sessionStorage.getItem("coastal_token"),
      },
    });
    return (await r.json()).length;
  });
  const all = page.getByRole("button", { name: /All bundles/ });
  assert.match(await all.innerText(), new RegExp("" + total));
  checks.push("All bundles equals API total " + total);
  assert.equal(await page.locator(".lc-row").count(), 8);
  let ids = new Set();
  while (true) {
    for (const id of await page
      .locator(".lc-row")
      .evaluateAll((ns) =>
        ns.map((n) => n.textContent.match(/LC-[A-Z0-9-]+/)[0]),
      ))
      ids.add(id);
    let next = page.getByRole("button", { name: "Next page", exact: true });
    if (await next.isDisabled()) break;
    await next.click();
  }
  assert.equal(ids.size, total);
  checks.push("All cases reachable through pagination");
  await page
    .getByRole("textbox", { name: "Search presentations" })
    .fill("LC-DEMO-20261128-04");
  await page.getByRole("link", { name: "Open workbench", exact: true }).click();
  await page
    .getByRole("heading", { name: "Source document comparator" })
    .waitFor();
  assert.match(
    await page
      .getByRole("link", { name: "Case Workbench", exact: true })
      .getAttribute("href"),
    /20261128-04$/,
  );
  await page
    .getByRole("heading", { name: "Evidence Copilot", exact: false })
    .waitFor();
  checks.push("Dynamic last-case link and Evidence Copilot");
  await page
    .getByRole("button", { name: "Report AI Issue", exact: true })
    .first()
    .click();
  const feedback = page.getByRole("dialog", {
    name: "Report AI Issue",
    exact: true,
  });
  await feedback.waitFor();
  assert.ok((await feedback.innerText()).includes("LC clause:"));
  await page
    .getByRole("textbox", { name: "AI issue explanation" })
    .fill("Check this comparison against the original cited document.");
  await page.route("**/api/v1/findings/*/feedback", (r) =>
    r.fulfill({ json: { status: "RECORDED" } }),
  );
  await page
    .getByRole("button", { name: "Submit AI Issue", exact: true })
    .click();
  await page
    .getByText("AI issue recorded for CRO review.", { exact: true })
    .waitFor();
  checks.push("Source-linked checker AI feedback in workbench");

  await page.route(
    "**/api/v1/presentations/LC-DEMO-20261128-04",
    async (route) => {
      const res = await route.fetch();
      const data = await res.json();
      data.findings[0].status = "CONFIRMED";
      await route.fulfill({ json: data });
    },
  );
  await page.reload();
  await page
    .getByRole("button", {
      name: "Draft Early RM Discrepancy Alert",
      exact: true,
    })
    .click();
  await page
    .getByRole("dialog", { name: "Early RM Discrepancy Alert" })
    .waitFor();
  assert.match(await page.locator("#rm-draft").innerText(), /LC expiry:.*2026/);
  assert.match(await page.locator("#rm-draft").innerText(), /Verbatim:/);
  await page.getByRole("button", { name: "Close", exact: true }).click();
  await page.unroute("**/api/v1/presentations/LC-DEMO-20261128-04");
  checks.push("RM draft uses confirmed evidence without email");

  await redirect("checker", "/agents");
  await redirect("checker", "/prompts");
  await page
    .getByRole("button", { name: "Toggle light and dark theme" })
    .click();
  const theme = await page.evaluate(() =>
    localStorage.getItem("coastal_theme"),
  );
  const sound = page.getByRole("switch", { name: "Interface sounds" });
  await sound.click();
  await switchTo("cfo");
  assert.equal(await sound.getAttribute("aria-checked"), "true");
  await sidebar("cfo");
  await page.locator(".kpi").first().waitFor();
  assert.equal(
    await page
      .locator(".kpi-context")
      .filter({ hasText: "3-CENTRE PORTAL SCALE" })
      .count(),
    4,
  );
  assert.equal(
    await page.evaluate(() => localStorage.getItem("coastal_theme")),
    theme,
  );
  checks.push("CFO scope labels and theme preserved");
  await page
    .getByRole("link", { name: "SLA & Volume Pulse", exact: true })
    .click();
  await page.locator(".lc-row").first().waitFor();
  assert.equal(
    await page
      .getByRole("link", { name: "Open workbench", exact: true })
      .count(),
    0,
  );
  assert.equal(await page.locator(".customer-simulator-button").count(), 0);
  assert.equal(await page.locator('select[aria-label^="Assign "]').count(), 0);
  await redirect("cfo", "/workbench/LC-2026-8842");
  await redirect("cfo", "/prompts");
  await switchTo("ciso");
  await sidebar("ciso");
  await page
    .getByRole("link", { name: "Security Envelope", exact: true })
    .click();
  await page
    .getByRole("heading", { name: "Security Envelope", exact: true })
    .waitFor();
  assert.equal(await page.locator("textarea").count(), 0);
  assert.equal(
    await page
      .getByRole("button", { name: /Propose|Activate|Restore/ })
      .count(),
    0,
  );
  await redirect("ciso", "/queue");
  await switchTo("cro");
  await sidebar("cro");
  await page.locator(".kpi-value").first().waitFor();
  assert.match(await page.locator(".kpi-value").first().innerText(), /7\.7/);
  checks.push("CRO seeded 7.7% dismissal");
  await page.getByRole("link", { name: "QA Case Audit", exact: true }).click();
  await page
    .getByRole("textbox", { name: "Search presentations" })
    .fill("LC-DEMO-20261128-04");
  await page.getByRole("link", { name: "Open workbench", exact: true }).click();
  await page.locator(".audit-banner").waitFor();
  assert.equal(await page.locator(".synthetic-analysis").count(), 0);
  assert.equal(await page.locator(".review-gate").count(), 0);
  assert.equal(
    await page
      .getByRole("button", { name: "Confirm observation", exact: true })
      .count(),
    0,
  );
  checks.push("CRO read-only audit view");
  await page.getByRole("link", { name: "Case Pipeline", exact: true }).click();
  await page
    .getByText("Quality, security & saved evidence", { exact: true })
    .click();
  await page.getByRole("button", { name: "Evaluate 50 PDF bundles" }).waitFor();
  assert.equal(
    await page
      .getByRole("link", { name: "Orchestrator & 50-PDF Eval", exact: true })
      .count(),
    0,
  );
  assert.equal(await page.locator(".chat-messages").count(), 0);
  checks.push("Pipeline assurance without redundant navigation");
  await page
    .getByRole("link", { name: "Portal Assistant", exact: true })
    .click();
  await page.getByRole("button", { name: "Guide my next step" }).waitFor();
  assert.equal(await page.locator(".copilot-dock").count(), 0);
  await page.setViewportSize({ width: 390, height: 844 });
  await page.waitForFunction(
    () => document.documentElement.scrollWidth <= innerWidth,
  );
  assert.ok(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  );
  checks.push("Mobile assistant fits");
  assert.deepEqual(errors, []);
  await writeFile(
    out + "/result.json",
    JSON.stringify({ checks, errors }, null, 2),
  );
  console.log(JSON.stringify({ passed: checks.length, checks }, null, 2));
} catch (e) {
  await page.screenshot({ path: out + "/failure.png", fullPage: true });
  throw e;
} finally {
  await browser.close();
}
