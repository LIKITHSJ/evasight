import assert from "node:assert/strict";
import { test } from "node:test";
import { agreement, distinct, median, number, passes } from "../src/data.ts";
import type { DiagnosticRun } from "../src/data.ts";

test("undefined metrics remain unavailable", () => {
  assert.equal(number(null), "—");
  assert.equal(median([null, undefined, 5, 1]), 3);
  assert.equal(median([null]), null);
});

test("rank comparison uses magnitude, ties and unavailable vectors", () => {
  assert.deepEqual(agreement([1, -1, 4], [1, 1, -4]), { rank: 1, overlap: 1 });
  assert.deepEqual(agreement(null, [1]), { rank: null, overlap: null });
  assert.equal(agreement([0, 0], [1, -2]).rank, null);
});

test("replay is excluded from distinct quality counts", () => {
  const record: DiagnosticRun = { index: 0, seed: 42, weights: [1], heldout_r2: 0.4, anchor_error: 0.03 };
  assert.equal(distinct([record, record, { ...record, seed: 43 }]).length, 2);
  assert.equal(passes(record, "lime"), false);
  assert.equal(passes({ ...record, heldout_r2: 0.5 }, "lime"), true);
  assert.equal(passes({ ...record, heldout_r2: 0.8, anchor_error: 0.051 }, "lime"), false);
  assert.equal(passes({ ...record, residual: -0.021 }, "shap"), false);
});
