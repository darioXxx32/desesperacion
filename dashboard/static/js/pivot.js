// Pure helpers for the Resultados view. No DOM.
// summary.csv is long: one row per metric, dataset,paradigm,policy,method,alpha,metric,mean,std,n.
// Empty policy, method, alpha, mean, std or n arrive as null or ''.

export const MIB = 1024 * 1024;
// Cells with fewer runs than this are flagged as incomplete.
export const MIN_N = 3;

export const METRICS = [
  "test_accuracy", "test_macro_f1", "test_loss", "total_bytes", "bytes_per_round", "state_bytes",
  "seconds_total", "seconds_comm", "handoffs", "jain", "rounds_to_90",
];

// Traditional, then CenFL, then the SemiFL policies: the last level of the default order.
export const VARIANT_ORDER = ["traditional", "cenfl", "round_robin", "lottery", "adaptive", "hysteresis"];

const text = (v) => (v === null || v === undefined ? "" : String(v).trim());

// A finite number, or null for '', null, undefined and anything that is not a finite number.
export function toNum(v) {
  if (typeof v === "number") return Number.isFinite(v) ? v : null;
  const s = text(v);
  if (s === "") return null;
  const n = Number(s);
  return Number.isFinite(n) ? n : null;
}

// One row per (dataset, paradigm, policy, method, alpha). Each metric keeps its own mean, std and n;
// the row's n is the largest n among its metrics. Unknown metric names are ignored.
export function pivotResults(long) {
  const rows = new Map();
  for (const r of Array.isArray(long) ? long : []) {
    if (!r || typeof r !== "object") continue;
    const metric = text(r.metric);
    if (!METRICS.includes(metric)) continue;
    const dataset = text(r.dataset);
    const paradigm = text(r.paradigm);
    const policy = text(r.policy);
    const method = text(r.method);
    const alpha = toNum(r.alpha);
    const key = [dataset, paradigm, policy, method, alpha ?? ""].join("|");
    let row = rows.get(key);
    if (!row) {
      row = { dataset, paradigm, policy, method, alpha, n: null, metrics: {} };
      rows.set(key, row);
    }
    const n = toNum(r.n);
    row.metrics[metric] = { mean: toNum(r.mean), std: toNum(r.std), n };
    if (n !== null) row.n = row.n === null ? n : Math.max(row.n, n);
  }
  return [...rows.values()];
}

// One metric of a pivoted row as { mean, std, n }; all null when the row has no such metric.
export function cellOf(row, metric) {
  const c = row?.metrics?.[metric];
  return c ?? { mean: null, std: null, n: null };
}

// Mean and std of a cell, both divided by scale. The std is dropped below two runs: one run has no spread.
export function statOf(cell, scale = 1) {
  const c = cell ?? {};
  const hasStd = typeof c.std === "number" && typeof c.n === "number" && c.n >= 2;
  return {
    mean: typeof c.mean === "number" ? c.mean / scale : null,
    std: hasStd ? c.std / scale : null,
    n: typeof c.n === "number" ? c.n : null,
  };
}

export const isLowN = (row) => row.n !== null && row.n < MIN_N;

// Payload of one row, in bytes. The handoff part is handoffs × state_bytes (one state per handoff);
// the model part is the rest of total_bytes. Both null when a needed mean is missing.
export function payloadSplit(row) {
  const total = cellOf(row, "total_bytes").mean;
  const handoffs = cellOf(row, "handoffs").mean;
  const state = cellOf(row, "state_bytes").mean;
  const handoff = handoffs === 0 ? 0 : handoffs !== null && state !== null ? handoffs * state : null;
  if (total === null || handoff === null) return { model: null, handoff: null };
  return { model: Math.max(0, total - handoff), handoff };
}

// Policy for SemiFL rows, paradigm for the others: traditional, cenfl, round_robin, lottery or hysteresis.
export const variantOf = (row) => (row.paradigm === "semifl" ? row.policy : row.paradigm);

export function variantRank(row) {
  const i = VARIANT_ORDER.indexOf(variantOf(row));
  return i < 0 ? VARIANT_ORDER.length : i;
}

// Preferred default alpha: the first value in this order that has rows for the chosen dataset.
export const DEFAULT_ALPHA_ORDER = [0.5, 0.1, 1, 10];
export function defaultAlpha(rows, dataset) {
  const alphas = new Set();
  for (const r of Array.isArray(rows) ? rows : []) {
    if (r?.dataset !== dataset) continue;
    const a = toNum(r.alpha);
    if (a !== null) alphas.add(a);
  }
  const preferred = DEFAULT_ALPHA_ORDER.find((a) => alphas.has(a));
  if (preferred !== undefined) return preferred;
  return [...alphas].sort((a, b) => b - a)[0] ?? null;
}

// Rows without an alpha sort after the ones with one.
const descNullsLast = (a, b) => (a === b ? 0 : a === null ? 1 : b === null ? -1 : b - a);

// Default order: dataset, alpha descending, method, then traditional, CenFL and the SemiFL policies.
export function compareDefault(a, b) {
  return (
    a.dataset.localeCompare(b.dataset) ||
    descNullsLast(a.alpha, b.alpha) ||
    a.method.localeCompare(b.method) ||
    variantRank(a) - variantRank(b) ||
    variantOf(a).localeCompare(variantOf(b)) ||
    a.paradigm.localeCompare(b.paradigm)
  );
}

// Filter values are strings; '' means all. A row without an alpha matches no alpha value.
export function matchesFilter(row, filter = {}) {
  const ok = (key) => !filter[key] || String(row[key] ?? "") === String(filter[key]);
  return ["dataset", "paradigm", "policy", "method", "alpha"].every(ok);
}

const meanOf = (metric) => (r) => statOf(cellOf(r, metric)).mean;

// The value each sortable column sorts by. Missing values always sort last, in both directions.
export const SORT_VALUE = {
  dataset: (r) => r.dataset || null,
  paradigm: (r) => r.paradigm || null,
  policy: (r) => r.policy || null,
  method: (r) => r.method || null,
  alpha: (r) => r.alpha,
  test_accuracy: meanOf("test_accuracy"),
  test_macro_f1: meanOf("test_macro_f1"),
  total_bytes: meanOf("total_bytes"),
  seconds_comm: meanOf("seconds_comm"),
  handoffs: meanOf("handoffs"),
  jain: meanOf("jain"),
  n: (r) => r.n,
};

// Rows in table order: the default order, or one column (asc or desc) with the default order as tie-break.
export function sortRows(rows, sort = null) {
  const base = [...rows].sort(compareDefault);
  const known = sort && Object.prototype.hasOwnProperty.call(SORT_VALUE, sort.key);
  if (!known) return base;
  const get = SORT_VALUE[sort.key];
  const sign = sort.dir === "desc" ? -1 : 1;
  return base.sort((a, b) => {
    const x = get(a);
    const y = get(b);
    if (x === null && y === null) return 0;
    if (x === null) return 1;
    if (y === null) return -1;
    const c = typeof x === "string" ? x.localeCompare(y) : x - y;
    return sign * c;
  });
}
