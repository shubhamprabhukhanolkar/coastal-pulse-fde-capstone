import { chromium } from "@playwright/test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
try {
  for (const role of ["cfo", "ciso", "cro"]) {
    const auth = await page.request.post(
      "http://localhost:5173/api/v1/auth/login",
      { data: { persona: role } },
    );
    const { access_token } = await auth.json();
    const context = await page.request.get(
      "http://localhost:5173/api/v1/assistant/context",
      { headers: { Authorization: "Bearer " + access_token } },
    );
    const knowledge = await context.json();
    assert.deepEqual(knowledge.knowledge_files, [
      "portal_guide_kb.md",
      "business_process_kb.md",
      role + "_metrics_kb.md",
    ]);
    assert.ok(
      knowledge.prompts.some((p) => p.id.startsWith(role + "_metric_")),
    );
    const text = await readFile(
      "../backend/app/knowledge/" + role + "_metrics_kb.md",
      "utf8",
    );
    const block = text.split("## ")[1];
    const [id, title] = block.split("\n")[0].split(" | ");
    const answer = block
      .split("\n")
      .find((s) => s.startsWith("A: "))
      .slice(3);
    // UI source rendering is checked with a deterministic response; backend pytest exercises actual retrieval/generation/critique.
    await page.route("**/api/v1/chat", (route) =>
      route.fulfill({
        contentType: "text/event-stream",
        body:
          "data: " +
          JSON.stringify({
            event: "complete",
            text: answer,
            citations: [
              {
                doc_name: role + "_metrics_kb.md#" + id,
                page_number: 1,
                verbatim_quote: answer,
              },
            ],
            sources: [
              { id, title, file: role + "_metrics_kb.md", quote: answer },
            ],
            actions: [],
            gateway: { mode: "DIAGNOSTIC", provider: "LOCAL" },
            critic: "VERIFIED",
          }) +
          "\n\n",
      }),
    );
    await page.goto("http://localhost:5173/login");
    await page.evaluate(
      (t) => sessionStorage.setItem("coastal_token", t),
      access_token,
    );
    await page.goto("http://localhost:5173/exec/" + role);
    await page
      .locator(".copilot-dock")
      .filter({ hasText: role.toUpperCase() })
      .click();
    await page
      .getByText("Understand your dashboard metrics.", { exact: true })
      .waitFor();
    const suggestions = page.locator(".copilot .suggestion");
    assert.equal(await suggestions.count(), 3);
    await suggestions.first().click();
    await page
      .locator(".chat-message.assistant cite")
      .filter({ hasText: role + "_metrics_kb.md#" + id })
      .waitFor();
    await page.unroute("**/api/v1/chat");
  }
  assert.deepEqual(errors, []);
  console.log(
    "Role metric context and dashboard chatbot citation UI passed for CFO, CISO and CRO.",
  );
} finally {
  await browser.close();
}
