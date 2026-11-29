// Optional local smoke test: requires configured model access; uses real LLM calls.
import { chromium } from "@playwright/test";
import assert from "node:assert/strict";

const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
try {
  await page.goto("http://localhost:5173/login");
  await page.getByRole("button", { name: /Trade Operations/ }).click();
  await page.getByRole("button", { name: "Enter local workbench" }).click();
  await page
    .getByRole("button", { name: "Open Portal Assistant", exact: true })
    .click();
  const question = await page.evaluate(async () => {
    const response = await fetch("/api/v1/assistant/context", {
      headers: {
        Authorization: "Bearer " + sessionStorage.getItem("coastal_token"),
      },
    });
    const context = await response.json();
    return context.prompts.find((p) => p.id === "review_floor").question;
  });
  const input = page.getByRole("textbox", {
    name: "Copilot message",
    exact: true,
  });
  await input.fill(question);
  const responsePromise = page.waitForResponse(
    (r) => r.url().endsWith("/api/v1/chat") && r.request().method() === "POST",
    { timeout: 180000 },
  );
  await page.getByRole("button", { name: "Send message", exact: true }).click();
  const response = await responsePromise;
  const final = (await response.text())
    .split("\n")
    .filter((line) => line.startsWith("data: "))
    .map((line) => JSON.parse(line.slice(6)))
    .find((e) => e.event === "complete");
  assert.equal(final.gateway.mode, "LIVE", JSON.stringify(final.gateway));
  assert.equal(final.gateway.answer_type, "llm_generated");
  assert.equal(final.critic, "VERIFIED");
  assert.ok(final.citations.length > 0);
  assert.ok(final.pipeline.some((s) => s.method === "reviewed_question_match"));
  await page
    .locator(".chat-message.assistant .model-provenance")
    .filter({ hasText: /Gemini|Groq/ })
    .waitFor();
  console.log(
    JSON.stringify({
      mode: final.gateway.mode,
      provider: final.gateway.provider,
      model: final.gateway.model,
      repair_attempts: final.gateway.repair_attempts,
      sources: final.sources.map((s) => s.id),
    }),
  );
  // A separate mocked response verifies an honest visible explanation when fallback is necessary.
  await page.route("**/api/v1/chat", (route) =>
    route.fulfill({
      contentType: "text/event-stream",
      body:
        "data: " +
        JSON.stringify({
          event: "complete",
          text: "Verified local guidance.",
          critic: "VERIFIED",
          gateway: {
            mode: "DIAGNOSTIC",
            provider: "LOCAL",
            reason:
              "Generated answer withheld after one correction: unsupported evidence",
          },
        }) +
        "\n\n",
    }),
  );
  await input.fill("Show the fallback explanation test");
  await page.getByRole("button", { name: "Send message", exact: true }).click();
  await page
    .locator(".assistant-fallback")
    .filter({ hasText: "could not be verified" })
    .waitFor();
  assert.deepEqual(errors, []);
  console.log(
    "Q assistant verified: real LLM generation, citations, model badge and visible fallback reason. No case review changed.",
  );
} finally {
  await browser.close();
}
