import path from "node:path";
import fs from "node:fs";
import assert from "node:assert/strict";
import { pathToFileURL } from "node:url";
const { chromium } = await import(pathToFileURL(path.resolve(".performance/tools/node_modules/playwright/index.mjs")).href);
const chartChunk = fs.readdirSync("web/.next/static/chunks").find(name => name.endsWith(".js") && fs.readFileSync("web/.next/static/chunks/" + name, "utf8").includes("recharts-wrapper"));
assert.ok(chartChunk, "production Recharts chunk");
const out = { date: new Date().toISOString(), chartChunk, checks: [], errors: [] };
const series = ids => ids.map((id, j) => ({ id, label: id, unit: "fixture", observations: Array.from({ length: 365 }, (_, i) => ({ date: new Date(Date.UTC(2025, 11, 8 + i)).toISOString().slice(0, 10), value: 100 + j + i / 10 })) }));
for (const channel of ["chrome", "msedge"]) {
  const browser = await chromium.launch({ channel, headless: true });
  const context = await browser.newContext(); const page = await context.newPage();
  page.on("pageerror", e => out.errors.push({ channel, message: e.message }));
  await page.route("**/api/market/*", route => { const key = new URL(route.request().url()).pathname.split("/").pop(); return route.fulfill({ status: 200, contentType: "application/json", body: JSON.stringify({ success: true, data: { series: series(key === "oil" ? ["RWTC", "RBRTE"] : key === "freight" ? ["KCCI", "KUWI", "KUEI", "KNEI"] : ["EXIM_USDKRW"]) }, source: "fixture", fetchedAt: "2026-12-07T00:00:00Z", error: null }) }); });
  let fail = true;
  await page.route("**/" + chartChunk, route => fail ? route.abort("connectionfailed") : route.continue());
  await page.goto("http://127.0.0.1:4321/"); await page.locator("input[name=email]").fill("user@fixture.local"); await page.locator("input[name=password]").fill("FixtureOnly123!"); await page.locator("button[type=submit]").click(); await page.waitForURL("**/protected/executive");
  await page.getByText("차트를 불러오지 못했습니다.", { exact: true }).first().waitFor();
  assert.equal(await page.locator(".boost-metric").count(), 7); assert.equal(await page.locator(".boost-header").count(), 1);
  out.checks.push({ name: channel + ": chunk failure retains seven real KPIs and application shell", status: "PASS" });
  fail = false;
  await page.getByRole("alert").filter({ hasText: "차트를 불러오지 못했습니다." }).first().getByRole("button", { name: "새로고침" }).click();
  await page.waitForFunction(() => document.querySelectorAll("path.recharts-line-curve[d]").length >= 3);
  assert.equal(await page.locator(".recharts-wrapper").count(), 3);
  out.checks.push({ name: channel + ": explicit reload recovers all three charts after chunk failure", status: "PASS" });
  await context.close(); await browser.close();
}
fs.writeFileSync(".performance/chart-failure-regression.json", JSON.stringify(out, null, 2));
assert.equal(out.errors.length, 0); console.log(JSON.stringify(out));
