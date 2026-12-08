// Pure formatting helpers. No DOM. Decimal comma, as in Spanish.
import { T } from "./i18n.js";

const MIB = 1024 * 1024;
// Own keys only: 'constructor' or 'toString' must not resolve to a function.
const own = (obj, key) => (Object.prototype.hasOwnProperty.call(obj, key) ? obj[key] : undefined);

export function isNum(x) {
  return typeof x === "number" && Number.isFinite(x);
}

export function fmtNum(x, digits = 2) {
  if (!isNum(x)) return T.dash;
  return x.toFixed(digits).replace(".", ",");
}

// Plain number for labels such as alpha values: 0.1 -> "0,1".
export function numLabel(v) {
  return String(v).replace(".", ",");
}

export function fmtPct(x, digits = 1) {
  if (!isNum(x)) return T.dash;
  return `${fmtNum(x * 100, digits)} %`;
}

export function fmtMiB(bytes) {
  if (!isNum(bytes)) return T.dash;
  return `${fmtNum(bytes / MIB, 2)} MiB`;
}

// Short size for printed handoff labels: "1,0 MiB", "12 MiB". The full size is in the tooltip.
export function fmtMiBShort(bytes) {
  if (!isNum(bytes)) return T.dash;
  const mib = bytes / MIB;
  return `${fmtNum(mib, mib >= 10 ? 0 : 1)} MiB`;
}

export function fmtSeconds(s) {
  if (!isNum(s)) return T.dash;
  return `${fmtNum(s, 1)} s`;
}

export function fmtMeanStd(mean, std, digits = 3) {
  if (!isNum(mean)) return T.dash;
  if (!isNum(std)) return fmtNum(mean, digits);
  return `${fmtNum(mean, digits)} ± ${fmtNum(std, digits)}`;
}

export function fmtRound(r, total) {
  if (!Number.isInteger(r)) return T.dash;
  return Number.isInteger(total) && total > 0 ? `${r} / ${total}` : `${r}`;
}

// Run status as the user reads it. Raw status values are never shown.
export function statusLabel(status) {
  return own(T.status, status) ?? T.unknownStatus;
}

// Start time from a run id (run_YYYYMMDD_HHMMSS_xxxx): "01/12/2026 09:30", or null when the id has none.
export function runTime(id) {
  const m = /(\d{4})(\d{2})(\d{2})_(\d{2})(\d{2})\d{2}/.exec(String(id ?? ""));
  if (!m) return null;
  const [, y, mo, d, hh, mi] = m;
  if (+mo < 1 || +mo > 12 || +d < 1 || +d > 31 || +hh > 23 || +mi > 59) return null;
  return `${d}/${mo}/${y} ${hh}:${mi}`;
}

// Selector and list label: "HAR · Semidescentralizado · FedAdam · HR · α 0,5 · semilla 11 · Completada · 01/12/2026 09:30".
// Traditional runs have no method, policy or alpha; CenFL runs have no policy.
export function runLabel(run) {
  const c = run?.config ?? {};
  const parts = [c.dataset ? (own(T.shortDataset, c.dataset) ?? c.dataset) : T.dash];
  parts.push(own(T.option, c.paradigm) ?? c.paradigm ?? T.dash);
  if (c.paradigm !== "traditional") {
    parts.push(own(T.option, c.method) ?? c.method ?? T.dash);
    if (c.paradigm === "semifl") parts.push(own(T.shortPolicy, c.policy) ?? c.policy ?? T.dash);
    parts.push(`${T.alphaSign} ${c.alpha == null ? T.dash : numLabel(c.alpha)}`);
  }
  parts.push(`${T.seedWord} ${c.seed ?? T.dash}`, statusLabel(run?.status));
  const time = runTime(run?.id);
  if (time) parts.push(time);
  return parts.join(" · ");
}

// Selector text: only what tells runs apart. The full label goes in the tooltip.
// "HAR · HR · FedAdam · α 0,5 · s11 · 01/12 09:30"; the status is added only when it is not "completed".
export function runLabelShort(run) {
  const c = run?.config ?? {};
  const parts = [c.dataset ? (own(T.shortDataset, c.dataset) ?? c.dataset) : T.dash];
  const system = c.paradigm === "semifl" ? c.policy : c.paradigm;
  parts.push(own(T.shortVariant, system) ?? system ?? T.dash);
  if (c.paradigm !== "traditional") {
    parts.push(own(T.option, c.method) ?? c.method ?? T.dash);
    parts.push(`${T.alphaSign} ${c.alpha == null ? T.dash : numLabel(c.alpha)}`);
  }
  parts.push(`s${c.seed ?? T.dash}`);
  const time = runTime(run?.id);
  if (time) parts.push(time.replace(/\/\d{4}/, ""));
  if (run?.status && run.status !== "completed") parts.push(statusLabel(run.status).toLowerCase());
  return parts.join(" · ");
}

// Log line in a few words: the round apart, then what happened. eventLine keeps the full text for the tooltip.
export function eventShort(entry) {
  const d = entry.detail ?? {};
  const r = Number.isInteger(entry.round) ? entry.round : Number.isInteger(d.round) ? d.round : null;
  const who = entry.client ?? d.aggregator ?? "";
  const fn = own(T.short, entry.type);
  let text;
  if (entry.type === "handoff") text = `${d.source ?? T.dash} → ${d.target ?? T.dash}${isNum(d.bytes) ? ` · ${fmtMiB(d.bytes)}` : ""}`;
  else if (entry.type === "round_committed") text = isNum(d.accuracy) ? fmtPct(d.accuracy) : T.short.round_committed("");
  else if (entry.type === "round_skipped") text = T.short.round_skipped(own(T.skipReason, d.reason) ?? d.reason ?? "");
  else if (entry.type === "run_finished") text = d.status ? statusLabel(d.status) : T.event.run_finished;
  else if (entry.type === "run_error") text = d.message ?? T.event.run_error;
  else text = fn ? fn(who) : own(T.event, entry.type) ?? entry.type;
  return { round: r === null ? "" : `R${r}`, text };
}

// Event types whose log lines are failures, disconnections or lost state: strong text.
const STRONG = new Set(["client_down", "client_lost", "failover", "state_lost", "run_error"]);
export const eventStrong = (type) => STRONG.has(type);

// Letter mark shown before a log line (the same letters as the relay chart); null when there is none.
export const eventFlag = (type) => own(T.flag, type) ?? null;

// One log line in Spanish, with the detail the event carries. Unknown types show their own name.
export function eventLine(entry) {
  const d = entry.detail ?? {};
  const label = T.event[entry.type] ?? entry.type;
  const round = Number.isInteger(entry.round) ? entry.round : Number.isInteger(d.round) ? d.round : null;
  const parts = [];
  if (round !== null) parts.push(`${T.round} ${round}`);
  switch (entry.type) {
    case "round_committed":
      if (d.aggregator) parts.push(`${T.detail.agg} ${d.aggregator}`);
      if (isNum(d.accuracy)) parts.push(`${T.detail.acc} ${fmtPct(d.accuracy)}`);
      break;
    case "aggregator_selected":
      if (d.aggregator) parts.push(d.aggregator);
      if (d.reason) parts.push(`${T.detail.reason}: ${d.reason}`);
      if (d.attempt > 1) parts.push(`${T.detail.attempt} ${d.attempt}`);
      break;
    case "handoff":
      parts.push(`${d.source ?? T.dash} → ${d.target ?? T.dash}`);
      if (isNum(d.bytes)) parts.push(fmtMiB(d.bytes));
      break;
    case "failover":
      if (entry.client) parts.push(entry.client);
      if (d.phase) parts.push(`${T.detail.phase}: ${own(T.phase, d.phase) ?? d.phase}`);
      if (isNum(d.attempt)) parts.push(`${T.detail.attempt} ${d.attempt}`);
      break;
    case "state_lost":
      if (isNum(d.from) && isNum(d.to)) parts.push(T.detail.fromTo(d.from, d.to));
      break;
    case "round_skipped":
      if (d.reason) parts.push(own(T.skipReason, d.reason) ?? d.reason);
      break;
    case "run_finished":
      if (d.status) parts.push(statusLabel(d.status));
      break;
    case "run_error":
      if (d.message) parts.push(d.message);
      break;
    default:
      if (entry.client) parts.push(entry.client);
  }
  return parts.length ? `${label} · ${parts.join(" · ")}` : label;
}
