import path from "node:path";
import fs from "node:fs";
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
const { chromium } = await import(pathToFileURL(path.resolve(".performance/tools/node_modules/playwright/index.mjs")).href);
const source = fs.readFileSync("web/features/dashboard/report/report.html", "utf8");
const completeLength = source.match(/<script id="tgl-code-C"[^>]*>([\s\S]*?)<\/script>/)[1].length;
const out = { definition: "Real link click in standalone authenticated report and synthetic iframe C to D to forecast hashchanges while C script text is incomplete; never prints source payload", checks: [], states: [], errors: [] };
const base = "http://127.0.0.1:4321";
for (const channel of ["chrome", "msedge"]) {
  const browser = await chromium.launch({ channel, headless: true });
  try {
    for (const mode of ["standalone-real-click", "iframe-synthetic-hash"]) {
      const context = await browser.newContext({ viewport: { width: 1600, height: 900 } }); const page = await context.newPage();
      page.on("pageerror", e => out.errors.push({ channel, mode, message: e.message }));
      await page.route("**/api/market/*", r => r.fulfill({ status: 502, contentType: "application/json", body: '{"success":false,"data":null,"error":"fixture"}' }));
      await page.goto(base + "/auth/login"); await page.locator("input[name=email]").fill("user@fixture.local"); await page.locator("input[name=password]").fill("FixtureOnly123!"); await page.locator("button[type=submit]").click(); await page.waitForURL("**/protected/executive");
      const cdp = await context.newCDPSession(page); await cdp.send("Network.enable"); await cdp.send("Network.emulateNetworkConditions", { offline: false, latency: 40, downloadThroughput: 200000, uploadThroughput: 750000 });
      await page.goto(base + (mode === "standalone-real-click" ? "/api/dashboard-report#D" : "/protected/c"), { waitUntil: "commit" });
      let target = page;
      if (mode !== "standalone-real-click") { await page.waitForSelector("iframe"); for (let i = 0; i < 200; i++) { target = page.frames().find(f => f.url().includes("/api/dashboard-report")); if (target) break; await page.waitForTimeout(20); } }
      await target.waitForFunction(length => { const el = document.getElementById("tgl-code-C"); return document.readyState === "loading" && el && el.textContent.length > 0 && el.textContent.length < length && !window.twCReady; }, completeLength, { polling: 10, timeout: 30000 });
      const before = await target.evaluate(() => ({ parsedCharacters: document.getElementById("tgl-code-C").textContent.length, ready: window.twCReady === true, documentState: document.readyState }));
      assert.ok(before.parsedCharacters > 0 && before.parsedCharacters < completeLength); assert.equal(before.ready, false);
      if (mode === "standalone-real-click") await page.locator('#tgl-page-D a[href="#C"]:visible').first().click();
      else {
        await target.evaluate(() => { location.hash = "D"; });
        await target.waitForFunction(() => !document.getElementById("tgl-page-D").hidden && !window.twCReady);
        await target.evaluate(() => { location.hash = "forecast"; });
      }
      await target.waitForFunction(() => window.twWaitingForC === true && !window.twCReady);
      assert.equal(await target.locator("#root canvas").count(), 0);
      out.checks.push({ name: channel + ": " + mode + " holds incomplete C code without executing it", status: "PASS" });
      await target.waitForFunction(() => window.twCReady === true); await target.waitForSelector("#root canvas"); await target.waitForLoadState("load");
      assert.equal(await target.evaluate(() => location.hash), mode === "standalone-real-click" ? "#C" : "#forecast");
      out.checks.push({ name: channel + ": " + mode + " renders current C route after complete payload", status: "PASS" });
      out.states.push({ channel, mode, before, completeLength, finalCanvasCount: await target.locator("#root canvas").count() });
      await context.close();
    }
  } finally { await browser.close(); }
}
fs.writeFileSync(".performance/c-stream-regression.json", JSON.stringify(out, null, 2)); console.log(JSON.stringify(out)); assert.equal(out.errors.length, 0);
