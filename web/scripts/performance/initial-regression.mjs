import path from "node:path";
import fs from "node:fs";
import crypto from "node:crypto";
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
const { chromium } = await import(pathToFileURL(path.resolve(".performance/tools/node_modules/playwright/index.mjs")).href);
const base = "http://127.0.0.1:4321";
const out = { date: new Date().toISOString(), checks: [], errors: [] };
const pass = name => { out.checks.push({ name, status: "PASS" }); console.log("PASS", name); };
const hash = bytes => crypto.createHash("sha256").update(bytes).digest("hex");
const original = fs.readFileSync("web/features/dashboard/report/report.html", "utf8");
const encoded = original.match(/<script id="tgl-research-pdf"[^>]*>([\s\S]*?)<\/script>/)[1].trim();
const pdfSha = hash(Buffer.from(encoded, "base64"));
const dataSha = hash(original.match(/<script id="taewoong-offline-data"[^>]*>([\s\S]*?)<\/script>/)[1]);
for (const channel of ["chrome", "msedge"]) {
  const browser = await chromium.launch({ channel, headless: true });
  const context = await browser.newContext({ viewport: { width: 1600, height: 900 }, acceptDownloads: true });
  const page = await context.newPage(); page.on("pageerror", e => out.errors.push({ channel, message: e.message }));
  await page.route("**/api/market/*", route => route.fulfill({ status: 502, contentType: "application/json", body: JSON.stringify({ success: false, data: null, error: "fixture" }) }));
  const denied = await context.request.get(base + "/api/dashboard-report/pdf");
  assert.equal(denied.status(), 401); assert.equal(denied.headers()["cache-control"], "no-store"); pass(channel + ": PDF unauthenticated access denied");
  const landing = await page.goto(base + "/"); assert.equal(landing.status(), 200); assert.equal(new URL(page.url()).pathname, "/");
  await page.locator("input[name=email]").fill("user@fixture.local"); await page.locator("input[name=password]").fill("FixtureOnly123!");
  await page.locator("button[type=submit]").click(); await page.waitForURL("**/protected/executive"); pass(channel + ": direct root login form authenticates successfully");
  await page.goto(base + "/"); await page.waitForURL("**/protected/executive"); pass(channel + ": authenticated root redirects to protected main");
  const pdf = await context.request.get(base + "/api/dashboard-report/pdf");
  assert.equal(pdf.status(), 200); assert.equal(pdf.headers()["content-type"], "application/pdf"); assert.equal(pdf.headers()["cache-control"], "private, no-store");
  assert.equal(pdf.headers()["x-frame-options"], "SAMEORIGIN"); assert.equal(hash(await pdf.body()), pdfSha); pass(channel + ": authenticated PDF exact bytes and private security headers");
  const pdfRequests = []; const collect = r => { if (new URL(r.url()).pathname === "/api/dashboard-report/pdf") pdfRequests.push(r.url()); }; page.on("request", collect);
  await page.locator('a[href="/protected/a"]').first().click(); await page.waitForSelector("iframe");
  let frame; for (let i = 0; i < 100; i++) { frame = page.frames().find(f => f.url().includes("/api/dashboard-report")); if (frame) break; await page.waitForTimeout(20); }
  await frame.waitForLoadState("load"); assert.equal(pdfRequests.length, 0); pass(channel + ": analysis startup makes no PDF request");
  const viewLink = frame.locator('#tgl-page-A a[data-tgl-report="view"]').first();
  const viewDisclosure = viewLink.locator("xpath=ancestor::details[1]");
  if (await viewDisclosure.count() && await viewDisclosure.getAttribute("open") === null) await viewDisclosure.locator("summary").first().click();
  const [viewer] = await Promise.all([context.waitForEvent("page"), viewLink.click({ timeout: 10000 })]);
  await viewer.waitForURL("**/api/dashboard-report/pdf"); await viewer.close(); pass(channel + ": PDF view opens authenticated document in a new tab");
  const link = frame.locator("#tgl-page-A a[data-tgl-report][download]").first();
  const disclosure = link.locator("xpath=ancestor::details[1]");
  if (await disclosure.count() && await disclosure.getAttribute("open") === null) await disclosure.locator("summary").first().click();
  assert.equal(new URL(await link.getAttribute("href"), base).pathname, "/api/dashboard-report/pdf");
  const [download] = await Promise.all([page.waitForEvent("download"), link.click()]); const stream = await download.createReadStream(); const chunks = []; for await (const chunk of stream) chunks.push(chunk);
  assert.equal(hash(Buffer.concat(chunks)), pdfSha); pass(channel + ": existing PDF download returns identical complete document");
  page.off("request", collect);
  for (const route of ["market", "context", "compare", "forecast"]) {
    await page.goto(base + "/protected/c?reportHash=" + route); await page.waitForSelector("iframe");
    for (let i = 0; i < 100; i++) { frame = page.frames().find(f => f.url().includes("/api/dashboard-report")); if (frame) break; await page.waitForTimeout(20); }
    await frame.waitForLoadState("load"); await frame.waitForSelector("#root canvas");
    assert.equal(await frame.evaluate(() => location.hash), "#" + route);
  }
  pass(channel + ": all four C direct routes initialize after reordered payload");
  // C runtime consumes the JSON tag; compare the authenticated transport instead.
  const html = await (await context.request.get(base + "/api/dashboard-report")).text();
  assert.equal(hash(html.match(/<script id="taewoong-offline-data"[^>]*>([\s\S]*?)<\/script>/)[1]), dataSha); pass(channel + ": complete research JSON remains in original HTML response");
  const cdp = await context.newCDPSession(page); await cdp.send("Network.enable");
  await cdp.send("Network.emulateNetworkConditions", { offline: false, latency: 40, downloadThroughput: 200000, uploadThroughput: 750000 });
  await page.goto(base + "/protected/c?reportHash=forecast", { waitUntil: "commit" }); await page.waitForSelector("iframe");
  for (let i = 0; i < 200; i++) { frame = page.frames().find(f => f.url().includes("/api/dashboard-report")); if (frame) break; await page.waitForTimeout(20); }
  await frame.waitForFunction(() => window.twWaitingForC === true);
  pass(channel + ": C waits for complete payload during a slow initial transfer");
  await page.locator('a[href="/protected/d"]').first().click(); await page.waitForURL("**/protected/d");
  await frame.waitForLoadState("load"); await frame.waitForSelector("#tgl-page-D:not([hidden])");
  assert.equal(await frame.locator("#tgl-page-C").getAttribute("hidden"), ""); pass(channel + ": early C to D navigation settles on D after payload completion");
  await page.locator('a[href="/protected/c"]').first().click(); await frame.waitForSelector("#root canvas"); await frame.waitForSelector("#tgl-page-C:not([hidden])"); pass(channel + ": C remains usable after early navigation away");
  await context.clearCookies(); assert.equal((await context.request.get(base + "/api/dashboard-report/pdf")).status(), 401); pass(channel + ": PDF access revoked after session removal");
  await context.close(); await browser.close();
}
fs.writeFileSync(".performance/initial-regression.json", JSON.stringify(out, null, 2));
assert.equal(out.errors.length, 0);
