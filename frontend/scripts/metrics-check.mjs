import { chromium } from "@playwright/test";
import assert from "node:assert/strict";
const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
try {
  const counts = {};
  for (const role of ["cfo", "ciso", "cro"]) {
    const login = await page.request.post(
      "http://localhost:5173/api/v1/auth/login",
      { data: { persona: role } },
    );
    assert.ok(login.ok());
    const { access_token } = await login.json();
    await page.goto("http://localhost:5173/login");
    await page.evaluate(
      (token) => sessionStorage.setItem("coastal_token", token),
      access_token,
    );
    await page.goto("http://localhost:5173/exec/" + role);
    const section = page.getByRole("region", {
      name: role.toUpperCase() + " metric coverage",
    });
    await section.waitFor();
    await section
      .locator("details")
      .evaluateAll((nodes) => nodes.forEach((n) => (n.open = true)));
    assert.equal(await section.locator("details").count(), 4);
    const text = await section.innerText();
    assert.ok(
      !/Not measured|awaiting telemetry|functionality pending|not connected|not exposed|instrumentation/i.test(
        text,
      ),
    );
    assert.ok(
      !text.includes("NaN") &&
        !text.includes("undefined") &&
        !text.includes("?"),
    );
    counts[role] = {
      total: await section.locator("tbody tr").count(),
      pending: await section
        .locator("tbody tr")
        .filter({ hasText: "\u2014" })
        .count(),
    };
    if (role === "cfo") {
      assert.ok(text.includes("17.1527"));
      assert.ok(text.includes("visible output"));
    }
    if (role === "ciso") {
      assert.ok(text.includes("SYNTHETIC_PRECHECK_LIVE"));
      assert.ok(text.includes("TLS 1.3 / AES-256"));
    }
    if (role === "cro") {
      assert.ok(text.includes("Blind-QA completion"));
      assert.ok(text.includes("Decommissioned model"));
    }
    for (const theme of ["light", "dark"]) {
      await page.evaluate(
        (t) => (document.documentElement.dataset.theme = t),
        theme,
      );
      assert.ok(await section.isVisible());
    }
    await page.setViewportSize({ width: 390, height: 844 });
    const box = await section.boundingBox();
    assert.ok(box.width <= 390, role + " metrics fit mobile width");
    await page.setViewportSize({ width: 1440, height: 1000 });
    await section.screenshot({ path: "../.runtime/" + role + "-metrics.png" });
  }
  assert.deepEqual(errors, []);
  console.log(JSON.stringify({ passed: true, counts }, null, 2));
} finally {
  await browser.close();
}
