import fs from "node:fs";
import crypto from "node:crypto";
import zlib from "node:zlib";
import { readReportAssets } from "../../lib/dashboard-report.ts";
const original = fs.readFileSync("web/features/dashboard/report/report.html", "utf8");
process.chdir("web");
const assets = await readReportAssets();
const hash = value => crypto.createHash("sha256").update(value).digest("hex");
const tag = (html, id) => html.match(new RegExp('<script id="' + id + '"[^>]*>([\\s\\S]*?)<\\/script>'))[1];
const out = {
  original: { bytes: Buffer.byteLength(original), gzip: zlib.gzipSync(original).length, sha: hash(original) },
  served: { bytes: Buffer.byteLength(assets.html), gzip: zlib.gzipSync(assets.html).length, sha: hash(assets.html) },
  scripts: ["taewoong-offline-data", "tgl-code-A", "tgl-code-B", "tgl-code-C", "tgl-code-D"].map(id => ({ id, bytes: Buffer.byteLength(tag(original, id)), originalSha: hash(tag(original, id)), servedSha: hash(tag(assets.html, id)) })),
  pdf: { bytes: assets.pdf.length, sha: hash(assets.pdf), originalDecodedSha: hash(Buffer.from(tag(original, "tgl-research-pdf").trim(), "base64")) },
};
fs.writeFileSync("../.performance/report-assets-audit.json", JSON.stringify(out, null, 2)); console.log(JSON.stringify(out));
