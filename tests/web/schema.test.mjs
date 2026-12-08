import { test } from "node:test";
import assert from "node:assert/strict";
import { validateConfig, payloadFor, applies, FIELDS, faultTargets, PRESETS } from "../../dashboard/static/js/schema.js";

const OPTIONS = {
  datasets: ["fashion", "cifar10", "har", "synthetic"],
  paradigms: ["traditional", "cenfl", "semifl"],
  methods: ["fedavg", "fedavgm", "fedadam"],
  policies: ["round_robin", "lottery", "hysteresis"],
  runtimes: ["sim", "tcp"],
};
const DEFAULTS = {
  dataset: "fashion", paradigm: "semifl", method: "fedavg", policy: "hysteresis", alpha: 0.5, seed: 11, clients: 4,
  max_train: 12000, rounds: 20, local_epochs: 1, batch_size: 32, lr: 0.05, momentum: 0, server_lr: 1,
  server_momentum: 0.9, adam_lr: 0.01, adam_tau: 0.001, hr_margin: 0.25, hr_max_turns: 3, hr_cooldown: 2, runtime: "sim",
};
const good = () => ({ ...DEFAULTS, faults: [] });

test("a default semifl config is valid", () => {
  assert.deepEqual(validateConfig(good(), OPTIONS), {});
});

test("alpha 0 and clients 17 are out of range (negative cases)", () => {
  assert.deepEqual(validateConfig({ ...good(), alpha: 0 }, OPTIONS), { alpha: "errRange" });
  assert.deepEqual(validateConfig({ ...good(), clients: 17 }, OPTIONS), { clients: "errRange" });
});

test("NaN and fractional integers are rejected", () => {
  assert.deepEqual(validateConfig({ ...good(), lr: NaN }, OPTIONS), { lr: "errNumber" });
  assert.deepEqual(validateConfig({ ...good(), rounds: 2.5 }, OPTIONS), { rounds: "errInteger" });
});

test("HR parameters stay within their contract ranges", () => {
  assert.deepEqual(validateConfig({ ...good(), hr_margin: -0.05 }, OPTIONS), { hr_margin: "errRange" });
  assert.deepEqual(validateConfig({ ...good(), hr_margin: 10.05 }, OPTIONS), { hr_margin: "errRange" });
  assert.deepEqual(validateConfig({ ...good(), hr_margin: 10 }, OPTIONS), {});
  assert.deepEqual(validateConfig({ ...good(), hr_max_turns: 0 }, OPTIONS), { hr_max_turns: "errRange" });
  assert.deepEqual(validateConfig({ ...good(), hr_max_turns: 501 }, OPTIONS), { hr_max_turns: "errRange" });
  assert.deepEqual(validateConfig({ ...good(), hr_max_turns: 2.5 }, OPTIONS), { hr_max_turns: "errInteger" });
  assert.deepEqual(validateConfig({ ...good(), hr_cooldown: -1 }, OPTIONS), { hr_cooldown: "errRange" });
  assert.deepEqual(validateConfig({ ...good(), hr_cooldown: 501 }, OPTIONS), { hr_cooldown: "errRange" });
  assert.deepEqual(validateConfig({ ...good(), hr_cooldown: 0 }, OPTIONS), {});
  assert.deepEqual(validateConfig({ ...good(), hr_margin: NaN }, OPTIONS), { hr_margin: "errNumber" });
});

test("HR fields carry the contract step", () => {
  const byKey = Object.fromEntries(FIELDS.map((f) => [f.key, f]));
  assert.equal(byKey.hr_margin.step, 0.05);
  assert.deepEqual([byKey.hr_margin.min, byKey.hr_margin.max], [0, 10]);
  assert.deepEqual([byKey.hr_max_turns.min, byKey.hr_max_turns.max], [1, 500]);
  assert.deepEqual([byKey.hr_cooldown.min, byKey.hr_cooldown.max], [0, 500]);
});

test("datasets and policies must come from the server options", () => {
  assert.deepEqual(validateConfig({ ...good(), dataset: "mnist" }, OPTIONS), { dataset: "errChoice" });
  assert.deepEqual(validateConfig({ ...good(), policy: "random" }, OPTIONS), { policy: "errChoice" });
});

test("a fault must name a known target, action and phase", () => {
  const ok = { round: 3, client: "aggregator", action: "down", phase: "aggregate" };
  assert.deepEqual(validateConfig({ ...good(), faults: [ok] }, OPTIONS), {});
  assert.deepEqual(validateConfig({ ...good(), faults: [{ ...ok, client: "c9" }] }, OPTIONS), { fault0: "errFault" });
  assert.deepEqual(validateConfig({ ...good(), faults: [{ ...ok, action: "kill" }] }, OPTIONS), { fault0: "errFault" });
  assert.deepEqual(validateConfig({ ...good(), faults: [{ ...ok, round: 0 }] }, OPTIONS), { fault0: "errFault" });
});

test("server is a fault target only for cenfl", () => {
  assert.ok(!faultTargets({ ...good(), paradigm: "semifl" }).includes("server"));
  assert.ok(faultTargets({ ...good(), paradigm: "cenfl" }).includes("server"));
});

test("hidden fields are not checked, and payloadFor resets them to defaults", () => {
  const trad = { ...good(), paradigm: "traditional", hr_margin: 9, method: "nope", faults: [{ round: 1, client: "c1" }] };
  assert.deepEqual(validateConfig(trad, OPTIONS), {});
  const payload = payloadFor({ ...good(), paradigm: "cenfl", hr_margin: 9 }, DEFAULTS);
  assert.equal(payload.hr_margin, DEFAULTS.hr_margin, "policy and HR fields do not apply to cenfl");
  assert.deepEqual(payloadFor(trad, DEFAULTS).faults, [], "traditional carries no faults");
});

test("applicability follows the paradigm, policy and method", () => {
  const byKey = Object.fromEntries(FIELDS.map((f) => [f.key, f]));
  assert.equal(applies(byKey.method, { paradigm: "traditional" }), false);
  assert.equal(applies(byKey.policy, { paradigm: "cenfl" }), false);
  assert.equal(applies(byKey.hr_margin, { paradigm: "semifl", policy: "round_robin" }), false);
  assert.equal(applies(byKey.hr_margin, { paradigm: "semifl", policy: "hysteresis" }), true);
  assert.equal(applies(byKey.hr_cooldown, { paradigm: "semifl", policy: "hysteresis" }), true);
  assert.equal(applies(byKey.server_lr, { method: "fedadam" }), false);
  assert.equal(applies(byKey.adam_lr, { method: "fedadam" }), true);
});

test("every preset is a valid config once defaults are applied", () => {
  for (const p of PRESETS) {
    const cfg = { ...DEFAULTS, ...p.values };
    assert.deepEqual(validateConfig(cfg, OPTIONS), {}, p.id);
  }
});

test("presets cover CenFL, traditional and the 4-process TCP run", () => {
  const byId = Object.fromEntries(PRESETS.map((p) => [p.id, p.values]));
  assert.equal(byId.cenfl.paradigm, "cenfl");
  assert.equal(byId.traditional.paradigm, "traditional");
  assert.deepEqual([byId.tcp4.runtime, byId.tcp4.dataset, byId.tcp4.rounds, byId.tcp4.clients], ["tcp", "har", 10, 4]);
  for (const id of ["demo", "failover", "tcp4"]) assert.equal(byId[id].policy, "hysteresis", id);
});
