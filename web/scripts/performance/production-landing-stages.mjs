import path from "node:path";
import fs from "node:fs";
import { pathToFileURL } from "node:url";
const { chromium } = await import(pathToFileURL(path.resolve(".performance/tools/node_modules/playwright/index.mjs")).href);
const browser = await chromium.launch({ channel: "chrome", headless: true });
const out = { date: new Date().toISOString(), scope: "anonymous production landing only; no login, mutation, or local-to-production improvement ratio", runs: [] };
try {
  const context = await browser.newContext(); const page = await context.newPage(); const cdp = await context.newCDPSession(page); await cdp.send("Network.enable");
  let redirects = [];
  cdp.on("Network.requestWillBeSent", event => { if (event.type === "Document" && event.redirectResponse) redirects.push({ status: event.redirectResponse.status, timing: event.redirectResponse.timing }); });
  for (let repeat = 0; repeat < 3; repeat++) {
    redirects = [];
    if (repeat === 0) await page.goto("https://corp-analysis-web.vercel.app/", { timeout: 45000 }); else await page.reload();
    await page.locator("button[type=submit]").waitFor(); await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
    await page.waitForFunction(() => performance.getEntriesByName("first-contentful-paint").length > 0);
    const timing = await page.evaluate(() => { const n = performance.getEntriesByType("navigation")[0]; return { dnsMs: n.domainLookupEnd - n.domainLookupStart, connectMs: n.connectEnd - n.connectStart, tlsMs: n.secureConnectionStart ? n.connectEnd - n.secureConnectionStart : null, redirectMs: n.redirectEnd - n.redirectStart, ttfbMs: n.responseStart - n.requestStart, responseMs: n.responseEnd - n.responseStart, domInteractiveMs: n.domInteractive, loadMs: n.loadEventEnd, paint: performance.getEntriesByType("paint").map(p => ({ name: p.name, start: p.startTime })) }; });
    out.runs.push({ repeat, cache: repeat ? "warm-reload" : "fresh-browser", redirects, ...timing });
  }
  fs.writeFileSync(".performance/production-landing-stages.json", JSON.stringify(out, null, 2)); console.log(JSON.stringify(out));
} finally { await browser.close(); }
