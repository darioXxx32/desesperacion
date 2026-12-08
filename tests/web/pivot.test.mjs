import { test } from "node:test";
import assert from "node:assert/strict";
import {
  MIB, pivotResults, cellOf, statOf, payloadSplit, variantOf, compareDefault, matchesFilter, sortRows, toNum, isLowN,
} from "../../dashboard/static/js/pivot.js";

// Short key for a row, so ordering can be checked in one line.
const key = (r) => [r.dataset, r.alpha ?? "-", r.method || "-", variantOf(r)].join("|");

const long = [
  { dataset: "fashion", paradigm: "cenfl", policy: "", method: "fedavg", alpha: "0.1", metric: "test_macro_f1", mean: "0.7855", std: "0.0352", n: "3" },
  { dataset: "fashion", paradigm: "cenfl", policy: "", method: "fedavg", alpha: "0.1", metric: "total_bytes", mean: "1000", std: "", n: "1" },
  { dataset: "fashion", paradigm: "cenfl", policy: "", method: "fedavg", alpha: "0.1", metric: "bogus", mean: "1", std: "", n: "3" },
  { dataset: "fashion", paradigm: "semifl", policy: "hysteresis", method: "fedavg", alpha: "0.1", metric: "test_macro_f1", mean: null, std: null, n: "2" },
];

test("toNum keeps finite numbers and turns empty or bad values into null", () => {
  assert.equal(toNum("0.5"), 0.5);
  assert.equal(toNum(2), 2);
  assert.equal(toNum(""), null);
  assert.equal(toNum("  "), null);
  assert.equal(toNum(null), null);
  assert.equal(toNum(undefined), null);
  assert.equal(toNum(NaN), null);
  assert.equal(toNum("abc"), null);
});

test("pivot gives one row per dataset, paradigm, policy, method and alpha, with each metric kept", () => {
  const rows = pivotResults(long);
  assert.equal(rows.length, 2, "the cenfl row and the semifl hysteresis row");
  const cenfl = rows.find((r) => r.paradigm === "cenfl");
  assert.equal(cenfl.alpha, 0.1, "alpha is a number");
  assert.equal(cenfl.policy, "");
  assert.equal(cenfl.n, 3, "row n is the largest metric n");
  assert.deepEqual(cellOf(cenfl, "test_macro_f1"), { mean: 0.7855, std: 0.0352, n: 3 });
  assert.equal(cellOf(cenfl, "total_bytes").std, null, "an empty std is null");
  assert.equal(cellOf(cenfl, "bogus").mean, null, "unknown metrics are ignored");
  assert.equal(cellOf(cenfl, "jain").mean, null, "a missing metric reads as null");
});

test("pivot of nothing, or of a non-array, is empty", () => {
  assert.deepEqual(pivotResults([]), []);
  assert.deepEqual(pivotResults(null), []);
  assert.deepEqual(pivotResults({ rows: [] }), []);
});

test("a cell with fewer than two runs has no std; scale divides mean and std", () => {
  assert.deepEqual(statOf({ mean: 2 * MIB, std: MIB, n: 3 }, MIB), { mean: 2, std: 1, n: 3 });
  assert.equal(statOf({ mean: 0.5, std: 0.1, n: 1 }).std, null);
  assert.equal(statOf({ mean: 0.5, std: 0.1, n: null }).std, null);
  assert.equal(statOf({ mean: null, std: null, n: null }).mean, null);
});

test("rows with fewer than three runs are flagged", () => {
  const rows = pivotResults(long);
  assert.equal(isLowN(rows.find((r) => r.paradigm === "semifl")), true, "n = 2");
  assert.equal(isLowN(rows.find((r) => r.paradigm === "cenfl")), false, "n = 3");
});

test("payload: handoff = handoffs × state_bytes, model = the rest of total_bytes", () => {
  const row = pivotResults([
    { dataset: "f", paradigm: "semifl", policy: "hysteresis", method: "fedavg", alpha: "0.1", metric: "total_bytes", mean: "100", std: "", n: "3" },
    { dataset: "f", paradigm: "semifl", policy: "hysteresis", method: "fedavg", alpha: "0.1", metric: "handoffs", mean: "2", std: "", n: "3" },
    { dataset: "f", paradigm: "semifl", policy: "hysteresis", method: "fedavg", alpha: "0.1", metric: "state_bytes", mean: "10", std: "", n: "3" },
  ])[0];
  assert.deepEqual(payloadSplit(row), { model: 80, handoff: 20 });
});

test("payload: zero handoffs means no handoff bytes, even without a state size", () => {
  const row = pivotResults([
    { dataset: "f", paradigm: "traditional", policy: "", method: "", alpha: "", metric: "total_bytes", mean: "50", std: "", n: "3" },
    { dataset: "f", paradigm: "traditional", policy: "", method: "", alpha: "", metric: "handoffs", mean: "0", std: "", n: "3" },
  ])[0];
  assert.deepEqual(payloadSplit(row), { model: 50, handoff: 0 });
});

test("payload: a missing total or handoff count gives no split", () => {
  const row = pivotResults([
    { dataset: "f", paradigm: "cenfl", policy: "", method: "fedavg", alpha: "0.1", metric: "state_bytes", mean: "10", std: "", n: "3" },
  ])[0];
  assert.deepEqual(payloadSplit(row), { model: null, handoff: null });
});

const rows = [
  { dataset: "har", alpha: 0.1, method: "fedavg", paradigm: "cenfl", policy: "" },
  { dataset: "fashion", alpha: 0.1, method: "fedavg", paradigm: "semifl", policy: "hysteresis" },
  { dataset: "fashion", alpha: 10, method: "fedavg", paradigm: "semifl", policy: "round_robin" },
  { dataset: "fashion", alpha: 0.1, method: "fedavg", paradigm: "cenfl", policy: "" },
  { dataset: "fashion", alpha: 0.1, method: "fedavg", paradigm: "traditional", policy: "" },
  { dataset: "fashion", alpha: 0.1, method: "fedavg", paradigm: "semifl", policy: "lottery" },
  { dataset: "fashion", alpha: null, method: "", paradigm: "traditional", policy: "" },
  { dataset: "fashion", alpha: 0.1, method: "fedadam", paradigm: "cenfl", policy: "" },
];

test("default order: dataset, alpha descending, method, then traditional, cenfl, round_robin, lottery, hysteresis", () => {
  const sorted = [...rows].sort(compareDefault).map(key);
  assert.deepEqual(sorted, [
    "fashion|10|fedavg|round_robin",
    "fashion|0.1|fedadam|cenfl",
    "fashion|0.1|fedavg|traditional",
    "fashion|0.1|fedavg|cenfl",
    "fashion|0.1|fedavg|lottery",
    "fashion|0.1|fedavg|hysteresis",
    "fashion|-|-|traditional",
    "har|0.1|fedavg|cenfl",
  ]);
});

test("sorting by a column keeps the default order for ties and puts missing values last", () => {
  const asc = sortRows(rows, { key: "alpha", dir: "asc" }).map(key);
  assert.equal(asc[0], "fashion|0.1|fedadam|cenfl");
  assert.equal(asc.at(-1), "fashion|-|-|traditional", "null alpha last");
  const desc = sortRows(rows, { key: "alpha", dir: "desc" }).map(key);
  assert.equal(desc[0], "fashion|10|fedavg|round_robin");
  assert.equal(desc.at(-1), "fashion|-|-|traditional", "null alpha still last");
  assert.deepEqual(sortRows(rows, null).map(key), [...rows].sort(compareDefault).map(key));
  assert.deepEqual(sortRows(rows, { key: "nope", dir: "asc" }).map(key), [...rows].sort(compareDefault).map(key));
});

test("filters: '' matches all; an alpha filter never matches a row without alpha", () => {
  const byAlpha = rows.filter((r) => matchesFilter(r, { dataset: "", paradigm: "", policy: "", method: "", alpha: "0.1" }));
  assert.equal(byAlpha.length, 6);
  assert.ok(byAlpha.every((r) => r.alpha === 0.1));
  const hysteresis = rows.filter((r) => matchesFilter(r, { paradigm: "semifl", policy: "hysteresis" }));
  assert.deepEqual(hysteresis.map(key), ["fashion|0.1|fedavg|hysteresis"]);
  assert.equal(matchesFilter(rows[0], {}), true);
});
