import { test } from "node:test";
import assert from "node:assert/strict";
import { expandSweep, sweepCount, sweepStatus, MAX_RUNS } from "../../dashboard/static/js/sweep.js";

const BASE = { dataset: "fashion", paradigm: "semifl", method: "fedavg", policy: "hysteresis", alpha: 0.5, seed: 11, clients: 4 };
const ALL = {
  datasets: ["fashion"],
  seeds: [11],
  paradigms: ["traditional", "cenfl", "semifl"],
  alphas: [10, 1, 0.5, 0.1],
  methods: ["fedavg", "fedavgm", "fedadam"],
  policies: ["round_robin", "lottery", "hysteresis"],
};

test("traditional ignores alpha, method and policy: one run per dataset and seed", () => {
  const configs = expandSweep({ ...ALL, paradigms: ["traditional"] }, BASE);
  assert.equal(configs.length, 1);
  assert.equal(configs[0].paradigm, "traditional");
});

test("cenfl ignores policy: alpha x method runs", () => {
  assert.equal(sweepCount({ ...ALL, paradigms: ["cenfl"] }), 4 * 3);
});

test("semifl expands alpha x method x policy", () => {
  assert.equal(sweepCount({ ...ALL, paradigms: ["semifl"] }), 4 * 3 * 3);
});

test("mixed paradigms: 1 + 12 + 36 runs per dataset and seed", () => {
  assert.equal(sweepCount(ALL), 49);
});

test("counts multiply by datasets and seeds", () => {
  const sel = { ...ALL, datasets: ["fashion", "har"], seeds: [11, 22] };
  assert.equal(sweepCount(sel), 49 * 4);
});

test("expanded configs carry the chosen values and keep the base", () => {
  const configs = expandSweep({ ...ALL, paradigms: ["semifl"], alphas: [0.1], methods: ["fedadam"], policies: ["lottery"], seeds: [22] }, BASE);
  assert.deepEqual(configs, [{ ...BASE, dataset: "fashion", seed: 22, paradigm: "semifl", alpha: 0.1, method: "fedadam", policy: "lottery" }]);
});

test("an empty dimension yields no runs and the empty status", () => {
  assert.equal(sweepCount({ ...ALL, alphas: [] }), 1, "only traditional survives when alphas are empty");
  assert.equal(sweepCount({ ...ALL, datasets: [] }), 0);
  assert.equal(sweepStatus(sweepCount({ ...ALL, datasets: [] })), "empty");
});

test("more than 50 runs is reported as too many (negative case)", () => {
  const sel = { ...ALL, datasets: ["fashion", "cifar10"], seeds: [11, 22] };
  assert.equal(sweepCount(sel), 196);
  assert.equal(sweepStatus(sweepCount(sel)), "too-many");
  assert.equal(sweepStatus(MAX_RUNS), "ok", "the limit itself is allowed");
});
