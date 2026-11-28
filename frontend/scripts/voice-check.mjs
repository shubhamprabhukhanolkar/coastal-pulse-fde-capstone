import { chromium } from "@playwright/test";
import assert from "node:assert/strict";

const browser = await chromium.launch({ channel: "chrome", headless: true });
const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
const errors = [];
page.on("pageerror", (error) => errors.push(error.message));
await page.addInitScript(() => {
  window.__voice = { spoken: [], canceled: 0, aborted: 0 };
  Object.defineProperty(window, "speechSynthesis", {
    value: {
      cancel() {
        window.__voice.canceled++;
      },
      getVoices() {
        return [];
      },
      speak(utterance) {
        window.__voice.spoken.push(utterance.text);
      },
      pause() {},
      resume() {},
      paused: false,
    },
  });
  window.SpeechRecognition = class {
    start() {
      window.__recognition = this;
    }
    stop() {
      this.onend?.();
    }
    abort() {
      window.__voice.aborted++;
      this.onend?.();
    }
  };
});
let queries = 0;
await page.route("**/api/v1/chat", async (route) => {
  queries++;
  const answer = {
    event: "complete",
    text: "Open Triage Queue to review your presentations.",
    gateway: { model: "voice-test", provider: "local", mode: "diagnostic" },
    sources: [],
  };
  await route.fulfill({
    contentType: "text/event-stream",
    body: `data: ${JSON.stringify(answer)}\n\n`,
  });
});
try {
  await page.goto("http://localhost:5173/login");
  await page.getByRole("button", { name: /Trade Operations/ }).click();
  await page.getByRole("button", { name: "Enter local workbench" }).click();
  await page.getByRole("link", { name: "AI Portal Assistant" }).click();
  const draft = page.getByRole("textbox", { name: "Ask AI Portal Assistant" });
  await page.getByRole("button", { name: "Guide my next step" }).waitFor();
  await draft.fill("Please explain");
  await page.getByRole("button", { name: "Start voice dictation" }).click();
  assert.equal(await draft.getAttribute("readonly"), "");
  await page.evaluate(() => {
    window.__recognition.onresult({ results: [[{ transcript: "the queue" }]] });
    window.__recognition.onresult({
      results: [[{ transcript: "the triage queue" }]],
    });
  });
  await page.getByRole("button", { name: "Stop dictation" }).click();
  assert.equal(await draft.inputValue(), "Please explain the triage queue");
  assert.equal(queries, 0, "Dictation must not send automatically");
  await draft.fill("How do I find a presentation?");
  await page.getByRole("button", { name: "Send question" }).click();
  await page.getByRole("button", { name: "Read answer aloud" }).waitFor();
  await page.getByRole("button", { name: "Read answer aloud" }).click();
  assert.deepEqual(await page.evaluate(() => window.__voice.spoken), [
    "Open Triage Queue to review your presentations.",
  ]);
  await page.getByRole("button", { name: "Stop reading answer" }).click();
  await page.getByRole("button", { name: "Read answer aloud" }).click();
  await page.getByRole("button", { name: "Start voice dictation" }).click();
  assert.equal(
    await page.getByRole("button", { name: "Stop reading answer" }).count(),
    0,
  );
  await page.evaluate(() => {
    window.__recognition.onerror({ error: "not-allowed" });
    window.__recognition.onend();
  });
  assert.match(
    await page.locator(".portal-voice-notice").innerText(),
    /denied/,
  );
  await page.getByRole("button", { name: "Start voice dictation" }).click();
  await page.getByRole("button", { name: "Back to assistant home" }).click();
  assert.ok(await page.evaluate(() => window.__voice.aborted > 0));
  assert.equal(
    await page.getByRole("button", { name: "Stop dictation" }).count(),
    0,
  );
  await page.setViewportSize({ width: 390, height: 844 });
  assert.ok(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  );
  await page.screenshot({
    path: "../.runtime/browser/voice-mobile.png",
    fullPage: true,
  });
  await page.evaluate(() => {
    delete window.SpeechRecognition;
    delete window.webkitSpeechRecognition;
  });
  // Remount to verify feature detection without recognition support.
  await page.getByRole("link", { name: "Triage Queue" }).click();
  await page.getByRole("link", { name: "AI Portal Assistant" }).click();
  assert.equal(
    await page
      .getByRole("button", { name: "Start voice dictation" })
      .isDisabled(),
    true,
  );
  assert.equal(await draft.isEditable(), true);
  assert.deepEqual(errors, []);
  console.log(
    "Voice checks passed: editable dictation, interim replacement, explicit send, read/stop, voice coordination, permission error, home cleanup, mobile fit, unsupported browser. Browser speech APIs mocked; no microphone or AI calls used.",
  );
} finally {
  await browser.close();
}
