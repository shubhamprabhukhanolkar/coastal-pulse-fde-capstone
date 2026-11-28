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
const pagination = page.getByRole("navigation", { name: "Case pagination" });
const search = page.getByRole("textbox", { name: "Search presentations" });
const rowIds = () => page.locator(".lc-identity > a").allTextContents();
try {
  await page.goto("http://localhost:5173/login");
  await page.getByRole("button", { name: /Trade Operations/ }).click();
  const response = page.waitForResponse(
    (r) =>
      r.url().endsWith("/api/v1/presentations") &&
      r.request().method() === "GET",
  );
  await page.getByRole("button", { name: "Enter local workbench" }).click();
  const cases = await (await response).json();
  await page.locator(".lc-row").first().waitFor();
  assert.ok(cases.length > 8);
  assert.equal(await page.locator(".lc-row").count(), 8);
  assert.equal(
    await pagination
      .getByRole("button", { name: "Previous page" })
      .isDisabled(),
    true,
  );
  assert.equal(
    await pagination
      .getByRole("button", { name: "Page 1", exact: true })
      .getAttribute("aria-current"),
    "page",
  );
  const firstPage = await rowIds();
  await pagination.getByRole("button", { name: "Next page" }).click();
  assert.equal(
    await pagination
      .getByRole("button", { name: "Page 2", exact: true })
      .getAttribute("aria-current"),
    "page",
  );
  assert.equal(await page.locator(".lc-row").count(), 8);
  assert.notDeepEqual(await rowIds(), firstPage);
  await pagination.getByRole("button", { name: "Previous page" }).click();
  assert.deepEqual(await rowIds(), firstPage);
  const lastPage = Math.ceil(cases.length / 8);
  await pagination
    .getByRole("button", { name: `Page ${lastPage}`, exact: true })
    .click();
  assert.equal(await page.locator(".lc-row").count(), cases.length % 8 || 8);
  assert.equal(
    await pagination.getByRole("button", { name: "Next page" }).isDisabled(),
    true,
  );

  // Summary cards filter the whole dataset, including cases on other pages.
  for (const [name, lane] of [
    ["Fast-Track Ready", "FAST_TRACK_READY"],
    ["Cited Pre-Check", "CITED_PRECHECK"],
    ["Sanctions Hold", "SANCTIONS_LOCKED"],
  ]) {
    const card = page.getByRole("button", { name: `View ${name} cases` });
    await card.click();
    assert.equal(await card.getAttribute("aria-pressed"), "true");
    const expected = cases.filter((c) => c.triage_lane === lane);
    assert.equal(
      await page.locator(".lc-row").count(),
      Math.min(8, expected.length),
    );
    assert.match(
      await pagination.innerText(),
      new RegExp(`of ${expected.length} cases`),
    );
    assert.equal(
      await pagination
        .getByRole("button", { name: "Page 1", exact: true })
        .getAttribute("aria-current"),
      "page",
    );
  }
  await page.getByLabel("Sort presentations").selectOption("newest");
  const fastTrack = page.getByRole("button", {
    name: "View Fast-Track Ready cases",
  });
  await fastTrack.focus();
  await page.keyboard.press("Enter");
  assert.equal(
    await page.getByLabel("Sort presentations").inputValue(),
    "newest",
  );
  assert.equal(
    await page
      .getByRole("button", { name: "View Fast-Track Ready cases" })
      .getAttribute("aria-pressed"),
    "true",
  );
  await page.locator(".queue-toolbar .tabs button").first().click();
  await pagination.getByRole("button", { name: "Page 2", exact: true }).click();
  await search.fill("LC-DEMO-20261128-04");
  assert.equal(await page.locator(".lc-row").count(), 1);
  assert.match(
    await page.locator(".lc-row").innerText(),
    /Pune Precision Auto/,
  );
  assert.equal(
    await pagination.getByRole("button", { name: "Next page" }).isDisabled(),
    true,
  );
  await search.fill("no-such-presentation");
  assert.equal(await page.locator(".lc-row").count(), 0);
  assert.equal(await pagination.count(), 0);
  await search.fill("");
  assert.equal(await page.locator(".lc-row").count(), 8);
  await pagination.getByRole("button", { name: "Page 2", exact: true }).click();
  await page.getByLabel("Sort presentations").selectOption("newest");
  assert.equal(
    await pagination
      .getByRole("button", { name: "Page 1", exact: true })
      .getAttribute("aria-current"),
    "page",
  );
  assert.equal(await page.locator(".queue-kpis .kpi").count(), 3);
  assert.equal(
    await page.getByText("Target Turnaround", { exact: true }).count(),
    0,
  );
  const cards = await page.locator(".queue-kpis .kpi").all();
  const bounds = await Promise.all(cards.map((card) => card.boundingBox()));
  const summaryBounds = await page.locator(".queue-kpis").boundingBox();
  const headingBounds = await page.locator(".queue-heading").boundingBox();
  assert.ok(
    Math.abs(
      summaryBounds.x +
        summaryBounds.width -
        headingBounds.x -
        headingBounds.width,
    ) < 1,
  );
  assert.equal(
    await page.locator(".queue-heading .queue-kpis .kpi").count(),
    3,
  );
  const simulator = page.getByRole("button", {
    name: "Simulate customer submission",
  });
  const simulatorBounds = await simulator.boundingBox();
  assert.ok(simulatorBounds.height <= 30 && simulatorBounds.width < 220);
  assert.equal(
    await page.locator(".worklist-actions .customer-simulator-button").count(),
    1,
  );
  await simulator.click();
  await page
    .getByRole("dialog", { name: "Customer submission simulator" })
    .waitFor();
  await page.getByRole("button", { name: "Close upload" }).click();
  assert.ok(
    bounds.every((b) => Math.abs(b.width - b.height) < 1 && b.width <= 150),
  );
  assert.ok(
    Math.abs(
      (bounds[0].x + bounds[2].x + bounds[2].width) / 2 -
        (summaryBounds.x + summaryBounds.width / 2),
    ) < 1,
  );
  await page.evaluate(() => scrollTo(0, 0));
  await page.waitForFunction(() =>
    [...document.querySelectorAll(".lc-row")].every(
      (row) => Number(getComputedStyle(row).opacity) > 0.99,
    ),
  );
  await page.screenshot({
    path: fileURLToPath(new URL("queue-compact-desktop.png", out)),
  });

  // A larger read-only browser fixture checks ellipses and distant pages without creating database cases.
  const manyCases = Array.from({ length: 137 }, (_, index) => ({
    ...cases[index % cases.length],
    id: `LC-PAGE-${String(index + 1).padStart(3, "0")}`,
  }));
  await page.route("**/api/v1/presentations", (route) =>
    route.fulfill({ json: manyCases }),
  );
  await page.reload();
  await pagination
    .getByRole("button", { name: "Page 18", exact: true })
    .waitFor();
  assert.ok((await pagination.locator(".pagination-ellipsis").count()) > 0);
  await pagination
    .getByRole("button", { name: "Page 18", exact: true })
    .click();
  assert.equal(await page.locator(".lc-row").count(), 1);
  assert.equal(
    await pagination.getByRole("button", { name: "Next page" }).isDisabled(),
    true,
  );
  await pagination.getByRole("button", { name: "Previous page" }).click();
  assert.equal(await page.locator(".lc-row").count(), 8);
  assert.equal(
    await pagination
      .getByRole("button", { name: "Page 17", exact: true })
      .getAttribute("aria-current"),
    "page",
  );
  await page.setViewportSize({ width: 390, height: 844 });
  await page.evaluate(
    () =>
      new Promise((resolve) =>
        requestAnimationFrame(() => requestAnimationFrame(resolve)),
      ),
  );
  const mobileBounds = await Promise.all(
    cards.map((card) => card.boundingBox()),
  );
  assert.ok(mobileBounds.every((b) => Math.abs(b.width - b.height) < 1));
  assert.ok(mobileBounds.every((b) => b.y === mobileBounds[0].y));
  await page.evaluate(() => scrollTo(0, 0));
  await page.screenshot({
    path: fileURLToPath(new URL("queue-square-mobile.png", out)),
  });
  await pagination.scrollIntoViewIfNeeded();
  await page.waitForFunction(() =>
    [...document.querySelectorAll(".lc-row")].every(
      (row) => Number(getComputedStyle(row).opacity) > 0.99,
    ),
  );
  assert.ok(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  );
  await page.screenshot({
    path: fileURLToPath(new URL("queue-pagination-mobile.png", out)),
  });
  assert.deepEqual(errors, []);
  console.log(
    "Queue checks passed: three centered square cards, working filters, eight cases per page, numbers/ellipses, previous/next boundaries, filter/search/sort resets, keyboard activation and mobile layout.",
  );
} finally {
  await browser.close();
}
