import { chromium } from "@playwright/test";
import assert from "node:assert/strict";

const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
await page.route("**/api/v1/**/heartbeat", (r) =>
  r.fulfill({ json: { active_seconds: 0, required_seconds: 180 } }),
);
try {
  await page.goto("http://localhost:5173/login");
  await page.getByRole("button", { name: /Trade Operations/ }).click();
  await page.getByRole("button", { name: "Enter local workbench" }).click();
  await page.locator(".lc-row").first().waitFor();
  const cases = await page.evaluate(async () => {
    const response = await fetch("/api/v1/presentations", {
      headers: {
        Authorization: "Bearer " + sessionStorage.getItem("coastal_token"),
      },
    });
    if (!response.ok) throw new Error("Queue API returned " + response.status);
    return response.json();
  });
  const expected = new Map(cases.map((lc) => [lc.id, lc]));
  const seen = new Set();
  while (true) {
    for (const row of await page.locator(".lc-row").all()) {
      const text = await row.innerText();
      const id = text.match(/LC-[A-Z0-9-]+/)[0];
      const lc = expected.get(id);
      assert.ok(lc, "Unexpected queue case " + id);
      assert.ok(!seen.has(id), "Duplicate queue case " + id);
      seen.add(id);
      const summary = lc.document_summary;
      const invoice =
        summary.invoice_amount == null
          ? "Not extracted"
          : summary.invoice_currency +
            " " +
            Number(summary.invoice_amount).toLocaleString("en-US", {
              minimumFractionDigits: 2,
              maximumFractionDigits: 2,
            });
      assert.equal(
        await row.locator(".lc-amount > span").first().innerText(),
        "Invoice " + invoice,
        id,
      );
      assert.ok(
        text.includes(
          "Invoice date " + (summary.invoice_date || "Not extracted"),
        ),
        id + " invoice date",
      );
      assert.ok(
        text.includes("Shipped " + (summary.shipment_date || "Not extracted")),
        id + " shipment date",
      );
    }
    const next = page.getByRole("button", { name: "Next page", exact: true });
    if (await next.isDisabled()) break;
    await next.click();
  }
  assert.equal(
    seen.size,
    cases.length,
    "Check every case across all queue pages",
  );
  console.log(
    "Verified submitted-document amounts and dates for ALL " +
      seen.size +
      " queue cases across pagination.",
  );
  for (const [id, amount, invoiceDate, shipment] of [
    ["LC-DEMO-20261128-01", "60,010.00", "2026-11-13", "2026-11-16"],
    ["LC-DEMO-20261128-04", "108,650.00", "2026-11-11", "2026-11-17"],
  ]) {
    await page.getByRole("textbox", { name: "Search presentations" }).fill(id);
    await page.waitForFunction(
      (value) =>
        document.querySelector(".lc-amount")?.textContent.includes(value),
      amount,
    );
    const queue = await page.locator(".lc-row").innerText();
    assert.ok(queue.includes("Invoice USD " + amount));
    assert.ok(queue.includes("LC limit USD 125,000.00"));
    assert.ok(queue.includes(invoiceDate) && queue.includes(shipment));
    await page
      .getByRole("link", { name: "Open workbench", exact: true })
      .click();
    await page.locator(".page-heading.compact h1").waitFor();
    const heading = await page.locator(".page-heading.compact").innerText();
    assert.ok(heading.includes("Invoice USD " + amount));
    assert.ok(heading.includes("LC limit USD 125,000.00"));
    assert.ok(heading.includes(invoiceDate) && heading.includes(shipment));
    await page.getByRole("link", { name: "Triage Queue", exact: true }).click();
    await page.locator(".lc-row").first().waitFor();
  }
  console.log(
    "Document display passed: queue and workbench show varied invoice totals/dates, separately labeled USD 125,000 LC limits. No actual review changed.",
  );
} finally {
  await browser.close();
}
