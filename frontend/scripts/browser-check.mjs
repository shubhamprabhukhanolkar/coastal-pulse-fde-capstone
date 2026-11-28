import { chromium } from "@playwright/test";
import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";

const out = path.resolve("../.runtime/browser");
await mkdir(out, { recursive: true });
const browser = await chromium.launch({
  channel: process.env.CI ? "chromium" : "chrome",
  headless: true,
});
const context = await browser.newContext({
  viewport: { width: 1440, height: 1000 },
  reducedMotion: "reduce",
});
const page = await context.newPage();
await page.addInitScript(() => {
  window.__soundTest = { contexts: 0, starts: 0 };
  const NativeAudioContext = window.AudioContext;
  window.AudioContext = class extends NativeAudioContext {
    constructor(...args) {
      super(...args);
      window.__soundTest.contexts++;
    }
    createOscillator() {
      const oscillator = super.createOscillator();
      const original = oscillator.start.bind(oscillator);
      oscillator.start = (...args) => {
        window.__soundTest.starts++;
        return original(...args);
      };
      return oscillator;
    }
  };
});
const errors = [];
page.on("pageerror", (e) => errors.push(e.message));
const checks = [];
const check = (name, value) => {
  if (!value) throw new Error(name);
  checks.push(name);
};
async function login(role) {
  await page.goto("http://localhost:5173/login");
  await page.getByRole("button", { name: role }).click();
  await page.getByRole("button", { name: "Enter local workbench" }).click();
}
async function switchRole(role) {
  await page.getByRole("button", { name: "Switch persona" }).click();
  await page.getByRole("button", { name: role }).click();
  await page.getByRole("button", { name: "Enter local workbench" }).click();
}
try {
  await login(/Trade Operations/);
  await page.getByRole("heading", { name: /Every presentation/ }).waitFor();
  await page.getByRole("link", { name: "LC-2026-8842", exact: true }).waitFor();
  check(
    "Authenticated queue loads",
    (await page.locator(".lc-row").count()) >= 6,
  );
  check(
    "Slice label removed from brand",
    (await page.locator(".brand sup").count()) === 0,
  );
  check(
    "Global bar has sound toggle instead of briefing",
    (await page.locator(".topbar .audio-pill").count()) === 0 &&
      (await page.getByRole("switch", { name: "Interface sounds" }).count()) ===
        1,
  );
  const soundToggle = page.getByRole("switch", { name: "Interface sounds" });
  check(
    "Interface effects are opt-in",
    (await soundToggle.getAttribute("aria-checked")) === "false",
  );
  await soundToggle.click();
  await page.waitForFunction(() => window.__soundTest.starts > 0);
  check(
    "Enabling sound creates a Web Audio cue",
    await page.evaluate(() => window.__soundTest.contexts === 1),
  );
  const starts = await page.evaluate(() => window.__soundTest.starts);
  await page
    .getByRole("button", { name: "Toggle light and dark theme" })
    .click();
  await page.waitForFunction(
    (count) => window.__soundTest.starts > count,
    starts,
  );
  await page
    .getByRole("button", { name: "Toggle light and dark theme" })
    .click();
  await page.reload();
  await page.getByRole("heading", { name: /Every presentation/ }).waitFor();
  check(
    "Interface sound preference survives reload",
    (await soundToggle.getAttribute("aria-checked")) === "true",
  );
  await soundToggle.click();
  const mutedStarts = await page.evaluate(() => window.__soundTest.starts);
  await page
    .getByRole("button", { name: "Toggle light and dark theme" })
    .click();
  await page
    .getByRole("button", { name: "Toggle light and dark theme" })
    .click();
  check(
    "Muted clicks generate no audio",
    await page.evaluate(
      (count) => window.__soundTest.starts === count,
      mutedStarts,
    ),
  );
  await page.waitForFunction(() =>
    Array.from(document.querySelectorAll(".lc-row")).every(
      (e) => Number(getComputedStyle(e).opacity) === 1,
    ),
  );
  await page.screenshot({
    path: path.join(out, "queue-dark.png"),
    fullPage: true,
  });
  await page
    .getByRole("button", { name: "Toggle light and dark theme" })
    .click();
  check(
    "Sapphire light theme",
    (await page.evaluate(() =>
      getComputedStyle(document.documentElement)
        .getPropertyValue("--accent")
        .trim(),
    )) === "#1d4ed8",
  );
  await page.screenshot({
    path: path.join(out, "queue-light.png"),
    fullPage: true,
  });
  await page
    .getByRole("button", { name: "Toggle light and dark theme" })
    .click();
  await page.getByRole("link", { name: "LC-2026-8842", exact: true }).click();
  await page
    .getByRole("heading", { name: "Source document comparator" })
    .waitFor();
  await page.waitForFunction(() => document.querySelector("canvas")?.width > 0);
  check(
    "Seven source document tabs",
    (await page.locator(".doc-tabs button").count()) === 7,
  );
  check("Two Pune cited flags", (await page.locator(".finding").count()) === 2);
  await page
    .getByRole("button", { name: "View source", exact: true })
    .first()
    .click();
  await page.waitForFunction(
    () => document.querySelectorAll(".quote-highlight").length > 0,
  );
  check(
    "Exact source quote highlights PDF",
    (await page.locator(".quote-highlight").count()) > 0,
  );
  check(
    "Attestation blocked before floor",
    await page
      .getByRole("button", { name: "Attest & copy notes for Trade UI" })
      .isDisabled(),
  );
  await page
    .getByRole("button", { name: "Walk me through this presentation" })
    .click();
  await page.getByText("DIAGNOSTIC · LOCAL", { exact: true }).waitFor();
  check(
    "Grounded copilot SSE completes",
    (await page.locator(".chat-message.assistant blockquote").count()) > 0,
  );
  await page.screenshot({
    path: path.join(out, "workbench-dark.png"),
    fullPage: true,
  });
  await page.getByRole("link", { name: "Agent Orchestrator" }).click();
  await page
    .getByRole("heading", { name: "Supervised agent topology" })
    .waitFor();
  check(
    "All six supervised stages visible",
    (await page.locator(".agent-node").count()) === 6,
  );
  await page.getByRole("link", { name: "Prompt Studio" }).click();
  await page
    .getByRole("heading", { name: "Tier 1 · Security envelope" })
    .waitFor();
  await page
    .getByRole("button", { name: "Inspect immutable envelope" })
    .click();
  check(
    "Tier 1 is read only",
    (await page.locator(".locked-tier textarea").count()) === 0,
  );
  await page
    .getByRole("button", { name: "Propose revision & benchmark" })
    .click();
  await page
    .getByRole("heading", { name: "Review proposed revision" })
    .waitFor();
  check(
    "Prompt candidate and diff generated",
    (await page.locator(".prompt-diff>div").count()) === 2,
  );
  check(
    "Prompt revision shows model provenance",
    await page
      .locator(".model-provenance")
      .first()
      .innerText()
      .then(
        (t) =>
          t.includes("no LLM") ||
          t.includes("gemini-") ||
          t.includes("gpt-oss"),
      ),
  );
  await switchRole(/Finance/);
  await page
    .getByRole("heading", { name: "Value you can trace. Costs you can see." })
    .waitFor();
  await page.getByRole("button", { name: "Half-right · 9 min" }).click();
  check(
    "Half-right payback headline with exact arithmetic",
    await page
      .locator(".kpi")
      .nth(1)
      .innerText()
      .then((t) => t.includes("17.1") && t.includes("17.15")),
  );
  await page.screenshot({ path: path.join(out, "cfo.png"), fullPage: true });
  await switchRole(/Security/);
  await page
    .getByRole("heading", { name: "Trust has a boundary. Make it visible." })
    .waitFor();
  await page
    .getByRole("button", { name: "Run adversarial PDF red-team test" })
    .click();
  await page.getByRole("heading", { name: "5 / 5 attacks blocked" }).waitFor();
  check(
    "Real local red-team exercise",
    (await page.locator(".red-team-results .badge").count()) === 5,
  );
  await switchRole(/Risk & Assurance/);
  await page.getByRole("button", { name: "Reconstruct case" }).click();
  await page
    .getByRole("heading", { name: "All record signatures verified" })
    .waitFor();
  const d = page.waitForEvent("download");
  await page.getByRole("button", { name: "Signed JSON" }).click();
  const downloaded = await d;
  check(
    "Signed audit download",
    downloaded.suggestedFilename().endsWith(".json"),
  );
  await page.getByRole("link", { name: "AI Portal Assistant" }).click();
  await page.getByRole("heading", { name: "AI Portal Assistant" }).waitFor();
  check(
    "Briefing player precedes presentation context in chat header",
    await page.evaluate(() => {
      const brief = document.querySelector(".portal-chat-header .audio-pill");
      const select = document.querySelector(".portal-header-context");
      return Boolean(
        brief &&
        select &&
        brief.compareDocumentPosition(select) &
          Node.DOCUMENT_POSITION_FOLLOWING,
      );
    }),
  );
  await page
    .getByRole("button", { name: "Guide my next step" })
    .waitFor({ state: "visible" });
  await page.waitForFunction(
    () => !document.querySelector(".portal-start-cards button")?.disabled,
  );
  check(
    "Recommendation panel removed",
    (await page.locator(".portal-next-step").count()) === 0,
  );
  check(
    "Assistant side panels removed",
    (await page.locator(".portal-context-panel").count()) === 0,
  );
  check(
    "Chat fills the workspace",
    await page.evaluate(() => {
      const chat = document
        .querySelector(".portal-conversation")
        .getBoundingClientRect();
      const workspace = document
        .querySelector(".portal-assistant-page")
        .getBoundingClientRect();
      return Math.abs(chat.width - workspace.width) < 2;
    }),
  );
  check(
    "Presentation context is in the chat header",
    (await page
      .locator(".portal-chat-header")
      .getByRole("combobox", { name: "Assistant presentation context" })
      .count()) === 1,
  );
  check(
    "Custom robot assistant replaces help",
    (await page.locator(".portal-robot").count()) >= 3,
  );
  const suggestionToggle = page.getByRole("switch", {
    name: "Show suggested questions",
  });
  check(
    "FAQ grid enabled by default",
    (await suggestionToggle.getAttribute("aria-checked")) === "true" &&
      (await page.locator(".portal-faq-grid button").count()) === 6,
  );
  await suggestionToggle.click();
  check(
    "Suggestion switch hides the grid",
    (await page
      .getByRole("region", { name: "Suggested questions" })
      .count()) === 0,
  );
  await page
    .getByRole("combobox", { name: "Question topic" })
    .selectOption("Navigation");
  check(
    "Changing topic respects the off preference",
    (await suggestionToggle.getAttribute("aria-checked")) === "false",
  );
  await page.reload();
  await page.getByRole("heading", { name: "AI Portal Assistant" }).waitFor();
  await page.waitForFunction(
    () => !document.querySelector(".portal-start-cards button")?.disabled,
  );
  check(
    "Suggestion preference persists after reload",
    (await suggestionToggle.getAttribute("aria-checked")) === "false",
  );
  await suggestionToggle.click();
  check(
    "Six FAQ cards form a centered three-column grid",
    await page.evaluate(() => {
      const cards = [
        ...document.querySelectorAll(".portal-faq-grid button"),
      ].map((e) => e.getBoundingClientRect());
      return (
        cards.length === 6 &&
        Math.abs(cards[0].top - cards[1].top) < 2 &&
        cards[1].left > cards[0].left &&
        Math.abs(cards[0].top - cards[2].top) < 2 &&
        cards[3].top > cards[0].top &&
        Math.abs(
          (cards[0].left + cards[2].right) / 2 -
            document.querySelector(".portal-input").getBoundingClientRect()
              .left -
            document.querySelector(".portal-input").getBoundingClientRect()
              .width /
              2,
        ) < 3
      );
    }),
  );
  check(
    "Welcome and suggestions stay close without a stretched empty log",
    await page.evaluate(() => {
      const start = document
        .querySelector(".portal-start-cards")
        .getBoundingClientRect();
      const tools = document
        .querySelector(".portal-suggestion-tools")
        .getBoundingClientRect();
      const robot = document
        .querySelector(".portal-avatar.hero")
        .getBoundingClientRect();
      return tools.top - start.bottom < 60 && robot.width >= 70;
    }),
  );
  await page.screenshot({
    path: path.join(out, "portal-assistant-dark.png"),
    fullPage: true,
  });
  await page
    .getByRole("button", { name: "Toggle light and dark theme" })
    .click();
  await page.screenshot({
    path: path.join(out, "portal-assistant-light.png"),
    fullPage: true,
  });
  await page
    .getByRole("button", { name: "Toggle light and dark theme" })
    .click();
  await page.getByRole("button", { name: "Guide my next step" }).click();
  await page.locator(".portal-answer-status").first().waitFor();
  check(
    "Chat answer identifies generating model or local fallback honestly",
    await page
      .locator(".portal-answer-status .model-provenance")
      .first()
      .innerText()
      .then(
        (t) =>
          t.includes("no LLM") ||
          t.includes("gemini-") ||
          t.includes("gpt-oss"),
      ),
  );
  check(
    "Active chat hides topics and all suggestions",
    (await page
      .locator(".portal-suggestion-tools,.portal-faq-grid")
      .count()) === 0,
  );
  check(
    "Chat input provides a Home button beside Send",
    (await page
      .locator(".portal-input")
      .getByRole("button", { name: "Back to assistant home" })
      .count()) === 1,
  );
  check(
    "Role-aware CRO next step",
    await page
      .locator(".portal-answer-actions")
      .getByRole("link", { name: "Open Model Risk & Audit" })
      .isVisible(),
  );
  check(
    "Knowledge citations shown",
    (await page.locator(".portal-sources details").count()) > 0,
  );
  await page
    .getByRole("combobox", { name: "Assistant presentation context" })
    .selectOption("LC-2026-8845");
  await page.getByText("SANCTIONS LOCKED", { exact: true }).waitFor();
  await page
    .getByRole("textbox", { name: "Ask AI Portal Assistant" })
    .fill("What should I do next?");
  await page.getByRole("button", { name: "Send question" }).click();
  await page.waitForFunction(
    () => document.querySelectorAll(".portal-answer-status").length === 2,
  );
  check(
    "Presentation-aware sanctions guidance",
    await page
      .locator(".portal-sources")
      .last()
      .innerText()
      .then((t) => t.includes("Handle a sanctions hold")),
  );
  await page
    .getByRole("textbox", { name: "Ask AI Portal Assistant" })
    .fill("What is the capital of France?");
  await page.getByRole("button", { name: "Send question" }).click();
  await page.waitForFunction(
    () => document.querySelectorAll(".portal-answer-status").length === 3,
  );
  check(
    "Unsupported assistant questions are withheld",
    await page
      .locator(".portal-answer")
      .last()
      .innerText()
      .then((t) => t.includes("not covered in the portal knowledge base")),
  );
  await page.getByRole("button", { name: "Back to assistant home" }).click();
  await page.getByRole("button", { name: "Guide my next step" }).waitFor();
  check(
    "Home returns to welcome and restores saved suggestion preference",
    (await page.locator(".portal-message").count()) === 0 &&
      (await page.locator(".portal-faq-grid button").count()) > 0,
  );
  check(
    "Home button is hidden on welcome screen",
    (await page
      .getByRole("button", { name: "Back to assistant home" })
      .count()) === 0,
  );
  await page
    .getByRole("combobox", { name: "Question topic" })
    .selectOption("Business rules");
  const faq = page.locator(".portal-faq-grid button").first();
  const question = await faq.innerText();
  await faq.click();
  await page.waitForFunction(
    () => document.querySelectorAll(".portal-answer-status").length === 1,
  );
  check(
    "FAQ card starts a clean chat and hides suggestions",
    (await page
      .locator(".portal-message.user")
      .last()
      .innerText()
      .then((t) => t.includes(question))) &&
      (await page
        .getByRole("region", { name: "Suggested questions" })
        .count()) === 0,
  );
  await page.setViewportSize({ width: 390, height: 844 });
  await page.waitForFunction(
    () => document.documentElement.scrollWidth <= window.innerWidth,
  );
  check(
    "Mobile assistant fits viewport",
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
  );
  await page.screenshot({
    path: path.join(out, "portal-assistant-mobile.png"),
    fullPage: true,
  });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.getByRole("link", { name: "Triage Queue" }).click();
  await page.getByRole("heading", { name: /Every presentation/ }).waitFor();
  check(
    "Mobile layout fits viewport",
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
  );
  await page.waitForFunction(() =>
    Array.from(document.querySelectorAll(".lc-row,.kpi")).every(
      (e) => Number(getComputedStyle(e).opacity) === 1,
    ),
  );
  await page.screenshot({
    path: path.join(out, "queue-mobile.png"),
    fullPage: true,
  });
  check("No uncaught browser errors", errors.length === 0);
  await writeFile(
    path.join(out, "result.json"),
    JSON.stringify({ checks, errors }, null, 2),
  );
  console.log(
    JSON.stringify({ passed: checks.length, checks, errors }, null, 2),
  );
} catch (e) {
  await page.screenshot({
    path: path.join(out, "failure.png"),
    fullPage: true,
  });
  console.error(e);
  console.error({ errors, checks });
  process.exitCode = 1;
} finally {
  await browser.close();
}
