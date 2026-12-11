import test from "node:test";
import assert from "node:assert/strict";
import { reportHash, reportDestination } from "../lib/report-navigation.ts";

test("preserves the existing report anchor allowlist", () => {
  for (const part of ["A", "B", "C", "D"]) assert.equal(reportHash(part, null), part);
  assert.equal(reportHash("A", "A/cash-flow"), "A/cash-flow");
  assert.equal(reportHash("D", "D/d-market"), "D/d-market");
  for (const route of ["market", "context", "compare", "forecast", "cross", "conclusion"]) {
    assert.equal(reportHash("C", route), route);
    assert.equal(reportDestination(route), "/protected/c?reportHash=" + route);
  }
  assert.equal(reportHash("A", "B"), "A");
  assert.equal(reportHash("C", "C/forecast"), "C");
});

test("iframe messages cannot select another origin or arbitrary app route", () => {
  for (const hash of [null, {}, [], "", "__proto__", "constructor", "https://example.com", "//example.com", "A/../../admin", "A/x?y", "A/" + "x".repeat(201)]) {
    assert.equal(reportDestination(hash), null);
  }
  assert.equal(reportDestination("B"), "/protected/b");
  assert.equal(reportDestination("D/d-market"), "/protected/d?reportHash=D%2Fd-market");
});
