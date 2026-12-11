import path from "node:path";
import fs from "node:fs";
import { pathToFileURL } from "node:url";
const { chromium } = await import(pathToFileURL(path.resolve(".performance/tools/node_modules/playwright/index.mjs")).href);
const versions = [{ version: "main", port: 4320 }, { version: "phase1", port: 4322 }, { version: "phase2", port: 4321 }];
const out = { definition: "C first direct entry: document load, active C, canvas presence, two frames, and 100ms quiet for instrumented Canvas2D methods; approximation, not all deferred charts", runs: [] };
out.httpCache = "disabled by page.route API fixture";
const browser = await chromium.launch({ channel: "chrome", headless: true });
try {
  for (const profile of ["loopback", "12Mbps-40ms"]) for (let repeat = 0; repeat < 5; repeat++) for (const version of versions.map((_, i) => versions[(i + repeat) % 3])) {
    const context = await browser.newContext({ viewport: { width: 1600, height: 900 } });
    await context.addInitScript(() => { window.__draws = new WeakMap(); for (const key of ["clearRect", "fill", "stroke", "drawImage", "fillText", "strokeText"]) { const original = CanvasRenderingContext2D.prototype[key]; CanvasRenderingContext2D.prototype[key] = function (...args) { window.__draws.set(this.canvas, performance.now()); return original.apply(this, args); }; } });
    const page = await context.newPage(); const errors = []; page.on("pageerror", e => errors.push(e.message));
    await page.route("**/api/market/*", r => r.fulfill({ status: 502, contentType: "application/json", body: '{"success":false,"data":null,"error":"fixture"}' }));
    await page.goto("http://127.0.0.1:" + version.port + "/auth/login"); await page.locator("input[name=email]").fill("user@fixture.local"); await page.locator("input[name=password]").fill("FixtureOnly123!"); await page.locator("button[type=submit]").click(); await page.waitForURL("**/protected/executive");
    const cdp = await context.newCDPSession(page); await cdp.send("Network.enable"); if (profile !== "loopback") await cdp.send("Network.emulateNetworkConditions", { offline: false, latency: 40, downloadThroughput: 1500000, uploadThroughput: 750000 });
    const started = Date.now(); await page.goto("http://127.0.0.1:" + version.port + "/protected/c"); await page.waitForSelector("iframe");
    let frame; for (let i = 0; i < 200; i++) { frame = page.frames().find(f => f.url().includes("/api/dashboard-report")); if (frame) break; await page.waitForTimeout(20); }
    await frame.waitForLoadState("load"); await frame.waitForSelector("#tgl-page-C:not([hidden])"); await frame.waitForSelector("#root canvas");
    await frame.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
    await frame.waitForFunction(() => [...document.querySelectorAll("#tgl-page-C canvas")].filter(c => c.getBoundingClientRect().width && c.getBoundingClientRect().height).every(c => performance.now() - (window.__draws.get(c) || 0) > 100));
    out.runs.push({ version: version.version, profile, repeat, durationMs: Date.now() - started, errors }); await context.close();
  }
  out.summary = [];
  for (const profile of ["loopback", "12Mbps-40ms"]) for (const { version } of versions) { const values = out.runs.filter(r => r.version === version && r.profile === profile).map(r => r.durationMs).sort((a, b) => a - b); out.summary.push({ version, profile, n: values.length, median: values[2], p90: values[4] }); }
  fs.writeFileSync(".performance/direct-c-entry.json", JSON.stringify(out, null, 2)); console.log(JSON.stringify(out.summary));
} finally { await browser.close(); }
