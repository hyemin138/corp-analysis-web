import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { createHash } from "node:crypto";
import { readReportAssets } from "../lib/dashboard-report.ts";

const original = await readFile("features/dashboard/report/report.html", "utf8");
const tag = (html, id) => html.match(new RegExp('<script id="' + id + '"[^>]*>[\\s\\S]*?<\\/script>'))?.[0];
const digest = bytes => createHash("sha256").update(bytes).digest("hex");
const assets = await readReportAssets();

test("all research JSON and C executable payloads survive without modification", () => {
  for (const id of ["taewoong-offline-data", "tgl-code-A", "tgl-code-B", "tgl-code-C", "tgl-code-D"]) {
    assert.ok(tag(original, id));
    assert.equal(digest(tag(assets.html, id)), digest(tag(original, id)), id);
  }
});

test("PDF bytes remain identical while startup performs no base64 conversion", () => {
  const encoded = tag(original, "tgl-research-pdf").replace(/^<script[^>]*>|<\/script>$/g, "").trim();
  assert.equal(digest(assets.pdf), digest(Buffer.from(encoded, "base64")));
  assert.equal(assets.pdf.subarray(0, 5).toString(), "%PDF-");
  assert.match(tag(assets.html, "tgl-research-pdf"), />\s*<\/script>$/);
  assert.match(tag(assets.html, "tgl-research-pdf-init"), /\/api\/dashboard-report\/pdf/);
  assert.doesNotMatch(tag(assets.html, "tgl-research-pdf-init"), /atob|Uint8Array/);
});

test("A boot precedes large C payloads and final health marker follows all assets", () => {
  const boot = assets.html.indexOf("function boot(k)");
  const data = assets.html.indexOf('<script id="taewoong-offline-data"');
  const code = assets.html.indexOf('<script id="tgl-code-C"');
  const ready = assets.html.indexOf('window.dispatchEvent(new Event("tw-report-assets-ready"))');
  const end = assets.html.indexOf('<script id="tgl-research-pdf-init"');
  assert.ok(boot >= 0 && boot < data && data < code && code < ready && ready < end);
  assert.match(assets.html.slice(boot, data), /if\(k==="C"&&!window.twCReady\)/);
  assert.match(assets.html.slice(code, ready), /<\/script><script>window.twCReady=true;$/);
  assert.match(assets.html, /if\(route\(\)\[0\]===\"C\"\)render\(\)/);
});
