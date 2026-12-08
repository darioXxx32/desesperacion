// Field rules for RunConfig (mirrors semifl/types.py validate) and form applicability. Pure.
const notTrad = (c) => c.paradigm !== "traditional";
const isSemi = (c) => c.paradigm === "semifl";
const isHr = (c) => isSemi(c) && c.policy === "hysteresis";

// kind: select | int | number. gt/lt are exclusive bounds, min/max inclusive.
export const FIELDS = [
  { key: "dataset", group: "data", kind: "select", options: "datasets" },
  { key: "alpha", group: "data", kind: "number", gt: 0, max: 1000, applies: notTrad },
  { key: "seed", group: "data", kind: "int", min: 0, max: 2 ** 31 - 1 },
  { key: "clients", group: "data", kind: "int", min: 2, max: 16, applies: notTrad },
  { key: "max_train", group: "data", kind: "int", min: 100, max: 60000 },
  { key: "paradigm", group: "algo", kind: "select", options: "paradigms" },
  { key: "method", group: "algo", kind: "select", options: "methods", applies: notTrad },
  { key: "policy", group: "algo", kind: "select", options: "policies", applies: isSemi },
  { key: "server_lr", group: "algo", kind: "number", gt: 0, max: 10, applies: (c) => c.method === "fedavgm" },
  { key: "server_momentum", group: "algo", kind: "number", min: 0, lt: 1, applies: (c) => c.method === "fedavgm" },
  { key: "adam_lr", group: "algo", kind: "number", gt: 0, max: 10, applies: (c) => c.method === "fedadam" },
  { key: "adam_tau", group: "algo", kind: "number", gt: 0, max: 1, applies: (c) => c.method === "fedadam" },
  { key: "rounds", group: "train", kind: "int", min: 1, max: 500 },
  { key: "local_epochs", group: "train", kind: "int", min: 1, max: 20 },
  { key: "batch_size", group: "train", kind: "int", min: 1, max: 1024 },
  { key: "lr", group: "train", kind: "number", gt: 0, max: 10 },
  { key: "momentum", group: "train", kind: "number", min: 0, lt: 1 },
  { key: "hr_margin", group: "hr", kind: "number", min: 0, max: 10, step: 0.05, applies: isHr },
  { key: "hr_max_turns", group: "hr", kind: "int", min: 1, max: 500, applies: isHr },
  { key: "hr_cooldown", group: "hr", kind: "int", min: 0, max: 500, applies: isHr },
  { key: "runtime", group: "env", kind: "select", options: "runtimes", applies: notTrad },
];

export const FAULT_ACTIONS = ["down", "up"];
export const FAULT_PHASES = ["start", "aggregate"];
export const SWEEP_SEEDS = [11, 22, 33, 44, 55];

export function applies(field, cfg) {
  return !field.applies || field.applies(cfg);
}

export function clientIds(n) {
  return Array.from({ length: n }, (_, i) => `c${i + 1}`);
}

// Fault targets: client ids, the role holder, and the fixed server only for CenFL.
export function faultTargets(cfg) {
  const ids = [...clientIds(cfg.clients), "aggregator"];
  if (cfg.paradigm === "cenfl") ids.push("server");
  return ids;
}

function checkNumber(field, v, cfg) {
  if (typeof v !== "number" || Number.isNaN(v)) return "errNumber";
  if (field.kind === "int" && !Number.isInteger(v)) return "errInteger";
  if (field.share) {
    return v >= 1 / cfg.clients && v <= 1 ? null : "errShare";
  }
  const bad =
    (field.gt !== undefined && !(v > field.gt)) ||
    (field.min !== undefined && !(v >= field.min)) ||
    (field.max !== undefined && !(v <= field.max)) ||
    (field.lt !== undefined && !(v < field.lt));
  return bad ? "errRange" : null;
}

// Returns {field key -> message code}. Only applicable fields are checked.
export function validateConfig(cfg, options) {
  const errors = {};
  for (const f of FIELDS) {
    if (!applies(f, cfg)) continue;
    const v = cfg[f.key];
    let code = null;
    if (f.kind === "select") {
      const allowed = options?.[f.options] ?? [];
      code = allowed.includes(v) ? null : "errChoice";
    } else {
      code = checkNumber(f, v, cfg);
    }
    if (code) errors[f.key] = code;
  }
  if (cfg.paradigm !== "traditional") {
    cfg.faults.forEach((fault, i) => {
      const ok =
        faultTargets(cfg).includes(fault.client) &&
        FAULT_ACTIONS.includes(fault.action) &&
        FAULT_PHASES.includes(fault.phase) &&
        Number.isInteger(fault.round) &&
        fault.round >= 1;
      if (!ok) errors[`fault${i}`] = "errFault";
    });
  }
  return errors;
}

// Hidden fields go back to their server defaults, so the payload is always valid.
export function payloadFor(cfg, defaults) {
  const out = { ...cfg, faults: cfg.paradigm === "traditional" ? [] : cfg.faults.map((f) => ({ ...f })) };
  for (const f of FIELDS) {
    if (!applies(f, cfg) && f.key in defaults) out[f.key] = defaults[f.key];
  }
  return out;
}

export const PRESETS = [
  { id: "demo", values: { dataset: "synthetic", paradigm: "semifl", method: "fedavg", policy: "hysteresis", rounds: 6, clients: 4, faults: [] } },
  { id: "iid", values: { dataset: "fashion", alpha: 10, faults: [] } },
  { id: "noniid", values: { dataset: "fashion", alpha: 0.1, faults: [] } },
  {
    id: "failover",
    values: {
      dataset: "synthetic", paradigm: "semifl", method: "fedavg", policy: "hysteresis", rounds: 6, clients: 4,
      faults: [{ round: 3, client: "aggregator", action: "down", phase: "aggregate" }],
    },
  },
  { id: "cenfl", values: { dataset: "synthetic", paradigm: "cenfl", method: "fedavg", rounds: 6, clients: 4, faults: [] } },
  { id: "traditional", values: { dataset: "synthetic", paradigm: "traditional", rounds: 6, faults: [] } },
  {
    id: "tcp4",
    values: { dataset: "har", paradigm: "semifl", method: "fedavg", policy: "hysteresis", runtime: "tcp", rounds: 10, clients: 4, faults: [] },
  },
];
