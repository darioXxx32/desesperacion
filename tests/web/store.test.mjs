// Reducer tests on a fabricated event list (no data files). Run: node --test tests/web/
import { test } from "node:test";
import assert from "node:assert/strict";
import {
  initialState, applyEvent, applyEvents, roundList, holderOf, valSeries, relayModel,
  curvePoints, scoreBars, perRoundCost, latestRound, pickRunId, visibleLog, lastStateLost,
} from "../../dashboard/static/js/store.js";

const config = { dataset: "synthetic", paradigm: "semifl", method: "fedavg", policy: "hysteresis", runtime: "sim", rounds: 4, clients: 3 };
const MIB = 1024 * 1024;

const EVENTS = [
  { seq: 1, t: 0, type: "run_started", config, clients: [{ id: "c1" }, { id: "c2" }, { id: "c3" }], model_bytes: 100, state_bytes: 100 },
  { seq: 2, t: 1, type: "aggregator_selected", round: 1, attempt: 1, aggregator: "c1", previous: null, scores: {}, reason: "Ronda inicial", eligible: ["c1", "c2", "c3"] },
  { seq: 3, t: 2, type: "round_committed", round: 1, version: 1, aggregator: "c1", participants: ["c2", "c3"], val: { loss: 1.2, accuracy: 0.4, macro_f1: 0.3 }, bytes: { down: 200, up: 200, state: 0, wasted: 0 }, seconds: { total: 2 }, cumulative: { bytes: 400, seconds: 2 } },
  { seq: 4, t: 3, type: "aggregator_selected", round: 2, attempt: 1, aggregator: "c2", previous: "c1", scores: { c2: 0.4, c3: 0.7 }, reason: "Menor costo", eligible: ["c1", "c2", "c3"] },
  { seq: 5, t: 4, type: "handoff", round: 2, source: "c1", target: "c2", bytes: 100, seconds: 0.1 },
  { seq: 6, t: 5, type: "client_down", round: 2, client: "c3" },
  { seq: 7, t: 6, type: "failover", round: 2, attempt: 1, failed: "c2", phase: "aggregate" },
  { seq: 8, t: 7, type: "aggregator_selected", round: 2, attempt: 2, aggregator: "c1", previous: "c1", scores: { c1: 0.2 }, reason: "Reintento", eligible: ["c1", "c3"] },
  { seq: 9, t: 8, type: "round_committed", round: 2, version: 2, aggregator: "c1", participants: ["c1", "c3"], val: { loss: 0.9, accuracy: 0.6, macro_f1: 0.55 }, bytes: { down: 200, up: 200, state: 100, wasted: 50 }, seconds: { total: 2 }, cumulative: { bytes: 1050, seconds: 4 } },
  { seq: 10, t: 9, type: "client_up", round: 3, client: "c3" },
  { seq: 11, t: 10, type: "aggregator_selected", round: 3, attempt: 1, aggregator: "c3", previous: "c1", scores: { c1: 0.6, c3: 0.3 }, reason: "Mejor puntuación", eligible: ["c1", "c2", "c3"] },
  { seq: 12, t: 11, type: "handoff", round: 3, source: "c1", target: "c3", bytes: 100, seconds: 0.2 },
  { seq: 13, t: 12, type: "client_lost", round: 3, client: "c2" },
  { seq: 14, t: 13, type: "round_committed", round: 3, version: 3, aggregator: "c3", participants: ["c3"], val: { loss: 0.7, accuracy: 0.7, macro_f1: 0.68 }, bytes: { down: 100, up: 100, state: 0, wasted: 0 }, seconds: { total: 1 }, cumulative: { bytes: 1350, seconds: 5 } },
  { seq: 15, t: 14, type: "aggregator_selected", round: 4, attempt: 1, aggregator: "c1", previous: "c3", scores: {}, reason: "Rotación", eligible: ["c1"] },
  { seq: 16, t: 15, type: "state_lost", from_version: 3, to_version: 2 },
  { seq: 17, t: 16, type: "round_skipped", round: 4, reason: "sin_participantes" },
  { seq: 18, t: 17, type: "run_finished", status: "completed", summary: { status: "completed", rounds_committed: 3 } },
];

function deepFreeze(o) {
  if (o && typeof o === "object" && !Object.isFrozen(o)) {
    Object.freeze(o);
    Object.values(o).forEach(deepFreeze);
  }
  return o;
}

const full = () => applyEvents(initialState("run-1", "running"), EVENTS);

test("in-order replay builds rounds, handoffs and the final status", () => {
  const s = full();
  assert.equal(s.status, "completed");
  assert.deepEqual(s.summary, { status: "completed", rounds_committed: 3 });
  assert.equal(s.lastSeq, 18);
  assert.deepEqual(Object.keys(s.rounds).map(Number), [1, 2, 3, 4]);
  assert.equal(s.rounds[2].attempt, 2, "failover re-selects with attempt + 1");
  assert.equal(s.rounds[2].aggregator, "c1");
  assert.equal(s.rounds[2].handoffs.length, 1);
  assert.equal(s.rounds[3].aggregator, "c3");
  assert.equal(s.rounds[4].skipped, "sin_participantes");
  assert.equal(s.rounds[4].committed, false);
});

test("marks record down, failover, lost, state_lost and skipped", () => {
  const kinds = full().marks.map((m) => m.kind);
  assert.deepEqual(kinds, ["down", "failover", "up", "lost", "state_lost", "skipped"]);
  const lost = full().marks.find((m) => m.kind === "state_lost");
  assert.equal(lost.round, 4, "state_lost has no round in the event: it is attributed to the latest round");
  assert.equal(lost.from, 3);
  assert.equal(lost.to, 2);
});

test("out-of-order replay by seq gives the same state as in-order", () => {
  const reversed = [...EVENTS].reverse();
  const interleaved = EVENTS.filter((_, i) => i % 2 === 1).concat(EVENTS.filter((_, i) => i % 2 === 0));
  const expected = full();
  assert.deepEqual(applyEvents(initialState("run-1", "running"), reversed), expected);
  assert.deepEqual(applyEvents(initialState("run-1", "running"), interleaved), expected);
});

test("a gap holds later events in pending until the missing seq arrives", () => {
  let s = initialState("run-1", "running");
  s = applyEvents(s, EVENTS.slice(0, 3));
  s = applyEvent(s, EVENTS[4]);
  assert.equal(s.lastSeq, 3);
  assert.ok(s.pending[5], "seq 5 waits for seq 4");
  s = applyEvent(s, EVENTS[3]);
  assert.equal(s.lastSeq, 5);
  assert.deepEqual(s.pending, {});
});

test("duplicated events (replay after reconnect) are ignored", () => {
  const twice = applyEvents(initialState("run-1", "running"), [...EVENTS, ...EVENTS]);
  assert.deepEqual(twice, full());
});

test("malformed events leave the state unchanged", () => {
  const s = full();
  assert.equal(applyEvent(s, null), s);
  assert.equal(applyEvent(s, { type: "round_committed" }), s, "no seq");
  assert.equal(applyEvent(s, { seq: 1.5, type: "x" }), s, "non-integer seq");
  assert.equal(applyEvent(s, { seq: 0, type: "x" }), s, "seq below 1");
});

test("the reducer never mutates its input (frozen state and events)", () => {
  const frozenEvents = deepFreeze(EVENTS.map((e) => ({ ...e })));
  const frozenState = deepFreeze(initialState("run-1", "running"));
  assert.doesNotThrow(() => applyEvents(frozenState, frozenEvents));
});

test("selectors: holder, lanes, relay model and curves", () => {
  const s = full();
  assert.equal(latestRound(s), 4);
  assert.deepEqual(holderOf(s), { round: 4, aggregator: "c1", reason: "Rotación" });
  assert.deepEqual(roundList(s).map((r) => r.round), [1, 2, 3, 4]);
  assert.deepEqual(valSeries(s).map((v) => v.round), [1, 2, 3]);
  assert.deepEqual(curvePoints(s, "round"), [{ x: 1, y: 0.4 }, { x: 2, y: 0.6 }, { x: 3, y: 0.7 }]);
  assert.deepEqual(curvePoints(s, "mib"), [{ x: 400 / MIB, y: 0.4 }, { x: 1050 / MIB, y: 0.6 }, { x: 1350 / MIB, y: 0.7 }]);
  const model = relayModel(s, 4);
  assert.deepEqual(model.lanes, ["c1", "c2", "c3"]);
  assert.equal(model.total, 4);
  assert.equal(model.rounds[1].handoffBytes, 100);
  assert.equal(model.rounds[3].skipped, true);
});

test("score bars mark the lowest score as the winner", () => {
  // Up to seq 11: the latest round is 3, whose selection carries scores c1 = 0.6, c3 = 0.3.
  const bars = scoreBars(applyEvents(initialState(), EVENTS.slice(0, 11)));
  assert.deepEqual(bars.map((b) => [b.id, b.winner]), [["c1", false], ["c3", true]]);
});

test("per-round cost uses committed rounds only", () => {
  const cost = perRoundCost(full());
  assert.deepEqual(cost.map((c) => c.round), [1, 2, 3]);
  assert.equal(cost[1].mib, (200 + 200 + 100 + 50) / MIB);
});

test("tcp runs are labelled measured, sim runs modelled", () => {
  const tcp = applyEvent(initialState(), { seq: 1, type: "run_started", config: { ...config, runtime: "tcp" }, clients: [], model_bytes: 0, state_bytes: 0 });
  assert.equal(tcp.timeKind, "measured");
  assert.equal(full().timeKind, "modelled");
});

test("run_error sets the error status and message", () => {
  const s = applyEvent(initialState("run-2", "running"), { seq: 1, type: "run_error", message: "fallo de disco" });
  assert.equal(s.status, "error");
  assert.equal(s.error, "fallo de disco");
});

test("log entries keep the detail their line needs, read before the event is applied", () => {
  const log = full().log;
  const commit1 = log.find((e) => e.type === "round_committed" && e.round === 1);
  assert.equal(commit1.detail.aggregator, "c1");
  assert.equal(commit1.detail.accuracy, 0.4);
  assert.equal(commit1.detail.normal, true, "round 1 had no failover");
  const commit2 = log.find((e) => e.type === "round_committed" && e.round === 2);
  assert.equal(commit2.detail.normal, false, "round 2 failed over");
  const handoff = log.find((e) => e.type === "handoff" && e.round === 2);
  assert.deepEqual(handoff.detail, { source: "c1", target: "c2", bytes: 100 });
  const lost = log.find((e) => e.type === "state_lost");
  assert.deepEqual(lost.detail, { round: 4, from: 3, to: 2 });
});

test("the log is newest first; 'Solo cambios' drops client updates and normal commits", () => {
  assert.equal(visibleLog(full(), false)[0].type, "run_finished");
  const changes = visibleLog(full(), true);
  assert.ok(!changes.some((e) => e.type === "client_update"));
  assert.deepEqual(changes.filter((e) => e.type === "round_committed").map((e) => e.round), [3, 2], "rounds 2 and 3 are not normal");
  assert.ok(changes.some((e) => e.type === "failover"));
});

test("pickRunId keeps a hand-picked run and attaches to a running one otherwise", () => {
  const runs = [
    { id: "run_b", status: "completed" },
    { id: "run_a", status: "running" },
    { id: "run_c", status: "running" },
  ];
  assert.equal(pickRunId({ runs }), "run_a", "no selection: the first running run");
  assert.equal(pickRunId({ runs, selectedId: "run_c", manual: true }), "run_c", "a hand pick stays");
  assert.equal(pickRunId({ runs, selectedId: "run_b", manual: false }), "run_a", "attaches to a run started elsewhere");
  assert.equal(pickRunId({ runs, selectedId: "run_c", manual: false }), "run_c", "a running run is not switched");
  assert.equal(pickRunId({ runs, selectedId: "run_b", manual: true }), "run_b", "a hand-picked finished run stays");
  assert.equal(pickRunId({ runs: [{ id: "run_b", status: "completed" }], selectedId: "run_b" }), "run_b");
  assert.equal(pickRunId({ runs, selectedId: "run_b", manual: true, wanted: "run_c" }), "run_c", "an explicit request wins");
  assert.equal(pickRunId({ runs: [] }), null);
});

test("the state-lost notice follows the latest state_lost", () => {
  assert.deepEqual(lastStateLost(full()), { kind: "state_lost", round: 4, from: 3, to: 2 });
  assert.equal(lastStateLost(initialState()), null);
});
