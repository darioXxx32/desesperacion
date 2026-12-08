import { test } from "node:test";
import assert from "node:assert/strict";
import { eventShort, runLabelShort } from "../../dashboard/static/js/format.js";
import { visibleLog } from "../../dashboard/static/js/store.js";

const run = (over = {}, config = {}) => ({
  id: "run_20261201_093000_ab", status: "completed",
  config: { dataset: "har", paradigm: "semifl", policy: "hysteresis", method: "fedadam", alpha: 0.5, seed: 11, ...config }, ...over,
});

test("short run labels keep what tells runs apart", () => {
  assert.equal(runLabelShort(run()), "HAR · HR · FedAdam · α 0,5 · s11 · 01/12 09:30");
  assert.equal(runLabelShort(run({ status: "running" })), "HAR · HR · FedAdam · α 0,5 · s11 · 01/12 09:30 · en curso");
  assert.equal(runLabelShort(run({}, { paradigm: "cenfl" })), "HAR · CenFL · FedAdam · α 0,5 · s11 · 01/12 09:30");
  assert.equal(runLabelShort(run({ id: "x" }, { paradigm: "traditional" })), "HAR · Tradicional · s11");
});

test("short log lines name the round and what happened", () => {
  assert.deepEqual(eventShort({ type: "aggregator_selected", round: 2, detail: { aggregator: "c4" } }), { round: "R2", text: "c4 agrega" });
  assert.deepEqual(eventShort({ type: "client_down", round: 3, client: "c1" }), { round: "R3", text: "c1 cae" });
  assert.deepEqual(eventShort({ type: "round_committed", round: 3, detail: { accuracy: 0.965 } }), { round: "R3", text: "96,5 %" });
  assert.equal(eventShort({ type: "handoff", round: 1, detail: { source: "c1", target: "c2", bytes: 1048576 } }).text, "c1 → c2 · 1,00 MiB");
  assert.deepEqual(eventShort({ type: "constructor" }), { round: "", text: "constructor" });
});

test("the changes log drops elections that keep the holder, and the full log keeps them", () => {
  const pick = (round, aggregator) => ({ type: "aggregator_selected", round, detail: { aggregator } });
  const state = { log: [pick(1, "c3"), pick(2, "c3"), pick(3, "c4"), pick(4, "c3")] };
  assert.deepEqual(visibleLog(state, true).map((e) => e.round), [4, 3, 1]);
  assert.equal(visibleLog(state, false).length, 4);
});
