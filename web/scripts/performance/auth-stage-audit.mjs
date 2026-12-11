import path from "node:path";
import fs from "node:fs";
import { pathToFileURL } from "node:url";
const { chromium } = await import(pathToFileURL(path.resolve(".performance/tools/node_modules/playwright/index.mjs")).href);
const browser = await chromium.launch({ channel: "chrome", headless: true });
const out = { scope: "isolated document requests; page closed to exclude Next link prefetch; injected latency is not production latency", runs: [] };
try {
  for (const [version, port] of [["main", 4320], ["phase1", 4322], ["phase2", 4321]]) {
    const context = await browser.newContext(); const page = await context.newPage();
    await page.route("**/api/market/*", r => r.fulfill({ status: 502, contentType: "application/json", body: '{"success":false,"data":null,"error":"fixture"}' }));
    await page.goto("http://127.0.0.1:" + port + "/auth/login"); await page.locator("input[name=email]").fill("user@fixture.local"); await page.locator("input[name=password]").fill("FixtureOnly123!"); await page.locator("button[type=submit]").click(); await page.waitForURL("**/protected/executive"); await page.close();
    for (const delay of [0, 100]) {
      await context.request.get("http://127.0.0.1:4319/fixture/auth-delay?ms=" + delay);
      for (const pathname of ["/protected/executive", "/protected/a", "/api/dashboard-report"]) {
        const before = await (await context.request.get("http://127.0.0.1:4319/events")).json();
        const started = Date.now(); const response = await context.request.get("http://127.0.0.1:" + port + pathname); await response.body();
        const durationMs = Date.now() - started; const after = await (await context.request.get("http://127.0.0.1:4319/events")).json();
        out.runs.push({ version, delay, pathname, status: response.status(), durationMs, authEvents: after.slice(before.length) });
      }
    }
    await context.request.get("http://127.0.0.1:4319/fixture/auth-delay?ms=0"); await context.close();
  }
  fs.writeFileSync(".performance/auth-stage-audit.json", JSON.stringify(out, null, 2)); console.log(JSON.stringify(out));
} finally {
  await fetch("http://127.0.0.1:4319/fixture/auth-delay?ms=0"); await browser.close();
}
