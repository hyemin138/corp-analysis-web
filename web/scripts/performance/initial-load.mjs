import path from "node:path";
import { pathToFileURL } from "node:url";
import fs from "node:fs";
import crypto from "node:crypto";
const { chromium } = await import(pathToFileURL(path.resolve(".performance/tools/node_modules/playwright/index.mjs")).href);
const versions = [{ label: "main", port: 4320 }, { label: "phase1", port: 4322 }, { label: "phase2", port: 4321 }];
const samples = Number(process.env.PERF_SAMPLES || 10);
const profiles = process.env.PERF_PROFILE ? [process.env.PERF_PROFILE] : ["loopback", "12Mbps-40ms"];
const output = process.env.PERF_OUTPUT || ".performance/initial-load-results.json";
const result = { environment: { date: new Date().toISOString(), viewport: { width: 1600, height: 900 }, samples, profiles, marketFixtureDelayMs: 150, authFixture: "local Supabase Auth protocol; no production credentials", main: "6f82d78", checkpoint: "bb0eb3b", order: "rotated main/phase1/phase2 per sample; browser-cold and same-context warm reported separately", milestones: "real data/plot DOM plus two animation frames; successful period/anchor interactions measured separately; not field INP" }, runs: [] };
result.environment.httpCache = "disabled by page.route API fixture; warm means same-context reload, not HTTP-cache-warm";
const sha = (s) => crypto.createHash("sha256").update(s).digest("hex");
const series = (ids) => ids.map((id, j) => ({ id, label: id, unit: id === "KCCI" ? "pt" : "fixture-unit", observations: Array.from({ length: 365 }, (_, i) => ({ date: new Date(Date.UTC(2025, 11, 8 + i)).toISOString().slice(0, 10), value: 100 + j * 10 + i / 10 })) }));
const browser = await chromium.launch({ channel: "chrome", headless: true });
result.environment.chrome = browser.version();
function observeStartup() {
  window.__startup = { events: [], longTasks: [], lcp: [], shifts: [], pdf: [], boot: [] };
  const scheduled = new Set();
  const mark = (name) => window.__startup.events.push({ name, time: performance.now() });
  const painted = (name) => { if (scheduled.has(name)) return; scheduled.add(name); requestAnimationFrame(() => requestAnimationFrame(() => mark(name))); };
  const check = () => {
    if (document.querySelectorAll(".boost-market-panel").length === 3) painted("main-shell");
    if (document.querySelectorAll(".boost-market-panel .boost-metric").length === 7) painted("main-data");
    const charts = [...document.querySelectorAll(".recharts-wrapper")];
    if (charts.length === 3 && charts.every(c => c.querySelector("path.recharts-line-curve[d]")?.getAttribute("d")?.length > 10)) painted("main-charts");
  };
  new MutationObserver(check).observe(document, { subtree: true, childList: true, attributes: true, attributeFilter: ["d"] });
  const fetchOriginal = window.fetch;
  window.fetch = function (...args) { const url = String(args[0]); if (url.includes("/api/market/")) mark("request:" + url); return fetchOriginal.apply(this, args); };
  const append = Node.prototype.appendChild;
  Node.prototype.appendChild = function (node) { const start = performance.now(); const value = append.call(this, node); if (node.nodeName === "SCRIPT" && node.textContent.length > 1000) window.__startup.boot.push({ bytes: node.textContent.length, start, durationMs: performance.now() - start }); return value; };
  const bytes = Uint8Array.from;
  Uint8Array.from = function (source, ...args) { const start = performance.now(); const value = bytes.call(this, source, ...args); if (typeof source === "string" && source.length > 1000000) window.__startup.pdf.push({ bytes: source.length, start, durationMs: performance.now() - start }); return value; };
  for (const [type, key] of [["longtask", "longTasks"], ["largest-contentful-paint", "lcp"], ["layout-shift", "shifts"]]) try { new PerformanceObserver(list => window.__startup[key].push(...list.getEntries().map(e => ({ start: e.startTime, duration: e.duration, value: e.value, recentInput: e.hadRecentInput })))).observe({ type, buffered: true }); } catch {}
}
async function snapshot(page) {
  return page.evaluate(() => ({ timeOrigin: performance.timeOrigin, navigation: performance.getEntriesByType("navigation").map(n => ({ dnsMs: n.domainLookupEnd - n.domainLookupStart, connectMs: n.connectEnd - n.connectStart, tlsMs: n.secureConnectionStart ? n.connectEnd - n.secureConnectionStart : null, redirectMs: n.redirectEnd - n.redirectStart, ttfbMs: n.responseStart - n.requestStart, responseMs: n.responseEnd - n.responseStart, domInteractiveMs: n.domInteractive, loadMs: n.loadEventEnd, encoded: n.encodedBodySize, decoded: n.decodedBodySize })), paint: performance.getEntriesByType("paint").map(p => ({ name: p.name, time: p.startTime })), resources: performance.getEntriesByType("resource").map(r => ({ path: new URL(r.name).pathname, type: r.initiatorType, start: r.startTime, responseStart: r.responseStart, end: r.responseEnd, encoded: r.encodedBodySize, decoded: r.decodedBodySize })), observed: window.__startup }));
}
const cpu = async (cdp) => Object.fromEntries((await cdp.send("Performance.getMetrics")).metrics.map(x => [x.name, x.value]));
const waitMain = async (page) => page.waitForFunction(() => window.__startup.events.some(e => e.name === "main-charts"), null, { timeout: 30000 });
try {
  for (const profile of profiles) for (let repeat = 0; repeat < samples; repeat++) {
    const order = versions.map((_, i) => versions[(i + repeat) % versions.length]);
    for (const version of order) {
      const context = await browser.newContext({ viewport: result.environment.viewport });
      await context.addInitScript(observeStartup);
      const page = await context.newPage(); const errors = []; page.on("pageerror", e => errors.push(e.message));
      const cdp = await context.newCDPSession(page); await cdp.send("Network.enable"); await cdp.send("Performance.enable");
      if (profile !== "loopback") await cdp.send("Network.emulateNetworkConditions", { offline: false, latency: 40, downloadThroughput: 1500000, uploadThroughput: 750000 });
      await page.route("**/api/market/*", async route => { await new Promise(resolve => setTimeout(resolve, 150)); const key = new URL(route.request().url()).pathname.split("/").pop(); await route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify({ success: true, data: { series: series(key === "oil" ? ["RWTC", "RBRTE"] : key === "freight" ? ["KCCI", "KUWI", "KUEI", "KNEI"] : ["EXIM_USDKRW"]) }, source: "fixture", fetchedAt: "2026-12-07T00:00:00Z", error: null }) }); });
      const base = "http://127.0.0.1:" + version.port;
      await page.goto(base + "/"); await page.locator("button[type=submit]").waitFor(); await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
      await page.waitForFunction(() => performance.getEntriesByName("first-contentful-paint").length > 0);
      const coldLanding = await snapshot(page);
      await page.reload(); await page.locator("button[type=submit]").waitFor(); await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
      await page.waitForFunction(() => performance.getEntriesByName("first-contentful-paint").length > 0);
      const warmLanding = await snapshot(page);
      await page.locator("input[name=email]").fill("user@fixture.local"); await page.locator("input[name=password]").fill("FixtureOnly123!");
      const beforeAuth = await (await context.request.get("http://127.0.0.1:4319/events")).json();
      const loginCpu = await cpu(cdp); const loginStart = Date.now();
      await page.locator("button[type=submit]").click(); await page.waitForURL("**/protected/executive"); const loginUrlMs = Date.now() - loginStart;
      await waitMain(page); const main = await snapshot(page); const mainCpu = await cpu(cdp);
      const marker = name => main.timeOrigin + main.observed.events.find(e => e.name === name).time - loginStart;
      const mainDataMs = marker("main-data"); const mainChartsMs = marker("main-charts");
      const actionStart = Date.now(); const period = page.locator(".boost-market-panel").first().getByRole("button", { name: "1년", exact: true }); await period.click(); await page.waitForFunction(() => [...document.querySelectorAll('.boost-market-panel button[aria-pressed="true"]')].some(b => b.textContent === "1년"));
      const mainUsableMs = Date.now() - loginStart; const interactionMs = Date.now() - actionStart;
      const mainTextSha = sha((await page.locator(".boost-metric").allTextContents()).join("\n"));
      const reportStart = Date.now(); await page.locator('a[href="/protected/a"]').first().click(); await page.waitForURL("**/protected/a"); await page.waitForSelector("iframe");
      let frame; for (let i = 0; i < 200; i++) { frame = page.frames().find(f => f.url().includes("/api/dashboard-report")); if (frame) break; await page.waitForTimeout(10); }
      if (!frame) throw new Error("Report frame missing");
      await frame.waitForFunction(() => { const a = document.getElementById("tgl-page-A"); return a && !a.hidden && document.getElementById("tgl-style-A")?.media === "all"; });
      await frame.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))); const reportDataMs = Date.now() - reportStart;
      await frame.waitForFunction(() => document.querySelectorAll("#tgl-page-A svg polygon").length >= 2 && document.querySelectorAll("#tgl-page-A svg circle").length >= 2); await frame.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))); const reportSvgMs = Date.now() - reportStart;
      await frame.waitForFunction(() => !document.getElementById("tgl-page-A").getAnimations({ subtree: true }).some(a => a.playState === "running")); const reportSteadyMs = Date.now() - reportStart;
      const aLink = frame.locator('#tgl-page-A .report-nav a[href^="#"]').first(); const href = await aLink.getAttribute("href"); await aLink.click(); await frame.waitForFunction(h => decodeURIComponent(location.hash) === "#A/" + h.slice(1), href); const reportUsableMs = Date.now() - reportStart;
      await frame.waitForLoadState("load"); const reportLoadMs = Date.now() - reportStart; const report = await snapshot(frame); const reportCpu = await cpu(cdp);
      const afterAuth = await (await context.request.get("http://127.0.0.1:4319/events")).json();
      const run = { version: version.label, profile, repeat, coldLanding, warmLanding, loginUrlMs, mainDataMs, mainChartsMs, mainUsableMs, interactionMs, mainTextSha, main, reportDataMs, reportSvgMs, reportSteadyMs, reportUsableMs, reportLoadMs, report, cpu: { login: loginCpu, main: mainCpu, report: reportCpu }, authEvents: afterAuth.slice(beforeAuth.length), errors };
      result.runs.push(run); console.log(JSON.stringify({ version: version.label, profile, repeat, loginUrlMs, mainDataMs, mainChartsMs, reportDataMs, reportSvgMs, reportSteadyMs, reportLoadMs, errors }));
      await context.close();
    }
  }
  result.summary = [];
  for (const profile of profiles) for (const version of versions) {
    const rows = result.runs.filter(r => r.profile === profile && r.version === version.label); const entry = { version: version.label, profile, n: rows.length };
    for (const metric of ["loginUrlMs", "mainDataMs", "mainChartsMs", "mainUsableMs", "reportDataMs", "reportSvgMs", "reportSteadyMs", "reportUsableMs", "reportLoadMs"]) { const values = rows.map(r => r[metric]).sort((a, b) => a - b); entry[metric] = { median: values.length % 2 ? values[Math.floor(values.length / 2)] : (values[values.length / 2 - 1] + values[values.length / 2]) / 2, p90: values[Math.ceil(values.length * .9) - 1] }; }
    result.summary.push(entry);
  }
  fs.writeFileSync(output, JSON.stringify(result, null, 2));
} catch (error) { fs.writeFileSync(".performance/initial-load-partial.json", JSON.stringify(result, null, 2)); throw error; }
finally { await browser.close(); }
