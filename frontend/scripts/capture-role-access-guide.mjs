// Read-only access verification and screenshots for the role guide. No model calls.
import { chromium } from '@playwright/test';
import { mkdir, writeFile } from 'node:fs/promises';
import path from 'node:path';
const out = path.resolve('../.runtime/role-access-guide');
await mkdir(out, { recursive: true });
const browser = await chromium.launch({ channel: 'chrome', headless: true });
const results = [];
try {
  for (const [persona, label, title] of [
    ['checker', /Trade Operations/, 'Every presentation.'],
    ['cfo', /^Finance/, 'Value you can trace. Costs you can see.'],
    ['ciso', /^Security/, 'Trust has a boundary. Make it visible.'],
    ['cro', /Risk & Assurance/, 'Human judgment. An unbroken record.'],
  ]) {
    const context = await browser.newContext({ viewport: { width: 1440, height: 1000 }, reducedMotion: 'reduce' });
    const page = await context.newPage();
    await page.route('**/api/v1/**', async route => {
      const req = route.request();
      if (req.method() !== 'GET' && !req.url().endsWith('/auth/login')) return route.abort();
      return route.continue();
    });
    await page.goto('http://localhost:5173/login');
    await page.getByRole('button', { name: label }).click();
    await page.getByRole('button', { name: 'Enter local workbench' }).click();
    await page.getByRole('heading', { name: title, exact: false }).waitFor();
    await page.waitForFunction(() => [...document.querySelectorAll('.card, .lc-row')].every(n => Number(getComputedStyle(n).opacity) > .99));
    await page.screenshot({ path: path.join(out, `${persona}-home.png`) });
    const links = await page.locator('aside nav a').evaluateAll(nodes => nodes.map(n => ({ text: n.textContent.trim(), href: n.getAttribute('href') })));
    await page.getByRole('link', { name: 'Agent Orchestrator', exact: true }).click();
    await page.getByRole('heading', { name: 'Supervised agent topology', exact: true }).waitFor();
    results.push({ persona, sidebar: links, orchestratorAccessible: true });
    if (persona === 'checker') {
      await page.getByRole('link', { name: 'Commercial & FinOps', exact: true }).click();
      await page.getByRole('heading', { name: 'CFO authorization required' }).waitFor();
      await page.screenshot({ path: path.join(out, 'checker-cfo-restricted.png') });
    }
    await context.close();
  }
  await writeFile(path.join(out, 'browser-access-check.json'), JSON.stringify(results, null, 2));
  console.log('Verified shared navigation and orchestrator access for all four roles; captured CXO homes and checker restriction. No model or mutation calls.');
} finally { await browser.close(); }
