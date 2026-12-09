// Pure SVG builders. Each returns a node tree (see dom.js); no DOM access here.
// Colour comes from CSS classes (s0..s7), so both themes work. Marks differ by shape.
import { T } from "./i18n.js";
import { fmtNum, fmtMiB, fmtMiBShort, isNum } from "./format.js";

export const SHAPES = ["circle", "square", "triangle", "diamond", "plus", "cross", "ring", "bar"];
const SERIES = 8;
export const seriesClass = (i) => `s${i % SERIES}`;

export const ALPHA_ORDER = [10, 1, 0.5, 0.1];
// Alpha axis order: from almost IID to heterogeneous, so all values are shown in decreasing order.
export function alphaOrder(values = []) {
  const nums = values.map((v) => (typeof v === "number" ? v : typeof v === "string" && v.trim() !== "" ? Number(v) : NaN)).filter(Number.isFinite);
  return [...new Set(nums)].sort((a, b) => b - a);
}

// Fixed method order: colour and shape follow it even when a method is filtered out.
export const METHOD_ORDER = ["fedavg", "fedavgm", "fedadam"];
export function methodRank(method) {
  const i = METHOD_ORDER.indexOf(String(method ?? "").trim().toLowerCase());
  return i < 0 ? METHOD_ORDER.length : i;
}
export const methodClass = (method) => seriesClass(methodRank(method));
export const methodShape = (method) => SHAPES[methodRank(method) % SERIES];

// Policy groups of the communication and Jain charts, in display order.
export const POLICY_GROUP_ORDER = ["cenfl", "round_robin", "lottery", "adaptive", "hysteresis"];
export function policyGroupOrder(values = []) {
  const present = new Set(values);
  return POLICY_GROUP_ORDER.filter((v) => present.has(v));
}

// Relay geometry: the round step never drops below RELAY_MIN_STEP px (narrower charts scroll), and the
// handoff size is printed on the step only from RELAY_TEXT_STEP px; below that it stays in the tooltip.
export const RELAY_MIN_STEP = 26;
export const RELAY_TEXT_STEP = 48;
// Event marks drawn on the relay chart and in its legend: [shape, letter].
export const RELAY_MARKS = {
  down: ["cross", "D"],
  up: ["ring", "U"],
  lost: ["triangle", "P"],
  failover: ["diamond", "F"],
  state_lost: ["square", "E"],
};

const f = (x) => (Number.isFinite(x) ? Math.round(x * 100) / 100 : 0);
const node = (tag, attrs = {}, children = []) => ({ tag, attrs, children });
const txt = (content, attrs = {}) => ({ tag: "text", attrs, children: [], text: content });
const title = (content) => ({ tag: "title", attrs: {}, children: [], text: content });
const svg = (w, h, label, children, cls = "chart") =>
  node("svg", { viewBox: `0 0 ${f(w)} ${f(h)}`, width: f(w), height: f(h), role: "img", "aria-label": label, class: cls }, children);

function emptySvg(label, w, h, msg) {
  return svg(w, h, label, [txt(msg, { x: f(w / 2), y: f(h / 2), class: "empty", "text-anchor": "middle" })]);
}

// Marker shapes: client identity and mark kinds both use them.
export function markerNode(shape, x, y, r, cls) {
  switch (shape) {
    case "square":
      return node("rect", { x: f(x - r), y: f(y - r), width: f(2 * r), height: f(2 * r), class: cls });
    case "triangle":
      return node("polygon", { points: `${f(x)},${f(y - r)} ${f(x + r)},${f(y + r)} ${f(x - r)},${f(y + r)}`, class: cls });
    case "diamond":
      return node("polygon", { points: `${f(x)},${f(y - r)} ${f(x + r)},${f(y)} ${f(x)},${f(y + r)} ${f(x - r)},${f(y)}`, class: cls });
    case "plus":
      return node("path", { d: `M${f(x - r)} ${f(y)}H${f(x + r)}M${f(x)} ${f(y - r)}V${f(y + r)}`, class: `${cls} open` });
    case "cross":
      return node("path", { d: `M${f(x - r)} ${f(y - r)}L${f(x + r)} ${f(y + r)}M${f(x + r)} ${f(y - r)}L${f(x - r)} ${f(y + r)}`, class: `${cls} open` });
    case "ring":
      return node("circle", { cx: f(x), cy: f(y), r: f(r), class: `${cls} open` });
    case "bar":
      return node("rect", { x: f(x - r), y: f(y - r / 3), width: f(2 * r), height: f((2 * r) / 3), class: cls });
    default:
      return node("circle", { cx: f(x), cy: f(y), r: f(r), class: cls });
  }
}

// Min and max with padding; a flat range gets a fixed padding so the scale never divides by zero.
function domain(vals, minPad) {
  let lo = Math.min(...vals);
  let hi = Math.max(...vals);
  if (hi - lo < 1e-12) {
    const p = Math.max(Math.abs(hi) * 0.05, minPad);
    return [lo - p, hi + p];
  }
  const p = (hi - lo) * 0.08;
  return [lo - p, hi + p];
}

const round9 = (v) => Math.round(v * 1e9) / 1e9;

// Smallest 1, 2, 5 or 10 times a power of ten that is at least span / maxTicks.
export function niceStep(span, maxTicks = 5) {
  if (!(span > 0)) return 1;
  const raw = span / maxTicks;
  const pow = 10 ** Math.floor(Math.log10(raw));
  const m = raw / pow;
  return round9((m <= 1 ? 1 : m <= 2 ? 2 : m <= 5 ? 5 : 10) * pow);
}

// Y scale. 'unit' is [0, 1]. 'zero' starts at 0 (or below, if the data does) and ends on a nice tick at or above
// the data. 'fit' brackets the data (error bars included by the caller) with a little padding and clean ticks.
export function fitYScale(values) {
  const vals = values.filter(isNum);
  if (!vals.length) return { lo: 0, hi: 1, step: niceStep(1, 5) };
  const lo0 = Math.min(...vals);
  const hi0 = Math.max(...vals);
  const span = hi0 - lo0;
  const pad = span > 1e-12 ? span * 0.08 : Math.max(Math.abs(hi0) * 0.05, 0.01);
  const step = niceStep(span + 2 * pad, 5);
  const lo = round9(Math.floor((lo0 - pad) / step + 1e-9) * step);
  const hi = round9(Math.ceil((hi0 + pad) / step - 1e-9) * step);
  return { lo, hi: hi > lo ? hi : round9(lo + step), step };
}

export function yScale(values, mode = "zero") {
  if (mode === "unit") return { lo: 0, hi: 1, step: niceStep(1, 5) };
  if (mode === "fit") return fitYScale(values);
  const lo0 = Math.min(0, ...values);
  const hi0 = Math.max(0, ...values);
  const step = niceStep(hi0 - lo0, 4);
  const lo = round9(Math.floor(lo0 / step + 1e-9) * step);
  const hi = round9(Math.max(Math.ceil(hi0 / step - 1e-9), 1) * step);
  return { lo, hi, step };
}

export function ticksOf(lo, hi, step) {
  const out = [];
  const n = Math.round((hi - lo) / step);
  for (let k = 0; k <= n; k++) out.push(round9(lo + k * step));
  return out;
}

// Integer ticks from 1 to total: every round when there are few, otherwise 1 and multiples of a round step.
export function roundTicks(total, maxTicks = 7) {
  const n = Number.isFinite(total) ? Math.max(1, Math.floor(total)) : 1;
  if (n <= maxTicks) return Array.from({ length: n }, (_, i) => i + 1);
  for (const step of [2, 5, 10, 20, 25, 50, 100, 250, 500, 1000]) {
    const ticks = [1];
    for (let k = step; k <= n; k += step) ticks.push(k);
    if (ticks.length <= maxTicks) return ticks;
  }
  return [1];
}

// Horizontal offsets, in px, for points that share an x across series: a small fan so error bars stay apart.
export function seriesXOffsets(series = [], step = 4) {
  const groups = new Map();
  series.forEach((s, si) => {
    if (s.reference) return;
    for (const p of s.points ?? []) {
      if (!isNum(p.x)) continue;
      const key = String(p.x);
      const list = groups.get(key) ?? [];
      if (!list.includes(si)) list.push(si);
      groups.set(key, list);
    }
  });
  const out = series.map(() => new Map());
  for (const [key, list] of groups) {
    if (list.length < 2) continue;
    list.sort((a, b) => a - b).forEach((si, i) => {
      out[si].set(key, (i - (list.length - 1) / 2) * step);
    });
  }
  return out;
}

// Moves labels down until every pair is at least minGap px apart, preserving their input order.
export function spreadLabels(items = [], minGap = 12) {
  const list = items.map((it, i) => ({ ...it, i })).sort((a, b) => a.y - b.y || a.i - b.i);
  for (let i = 1; i < list.length; i++) {
    const min = list[i - 1].y + minGap;
    if (list[i].y < min) list[i].y = min;
  }
  return list.sort((a, b) => a.i - b.i).map(({ i, ...it }) => it);
}

// Line chart. Options: xRounds (integer round ticks 1..R, x padded by half a round), or xTicks / xDomain for
// other axes; yMode 'unit' ([0, 1], clamped), 'zero' (from 0, nice ticks) or 'fit' (brackets the data and error
// bars); yFormat(value, decimals); valueFormat (last-value label and tooltip); xName (tooltip). Each point has a
// title and can take keyboard focus. A series may set reference: true (dashed horizontal line at its first value,
// no markers), cls (colour class) and shape. labelSpread keeps the end labels 12 px apart; dodge fans points that
// share an x so overlapping error bars can be told apart.
export function lineChart({
  series = [], label, width = 480, height = 240, xTicks, xRounds, xDomain, xName = (x) => fmtNum(x, 0),
  yMode = "zero", yFormat = (v, d) => fmtNum(v, d), valueFormat = (v) => fmtNum(v, 2), emptyLabel = T.chartNoData,
  labelSpread = false, dodge = false,
} = {}) {
  const clean = series.map((s) => ({ ...s, points: s.points.filter((p) => isNum(p.x) && isNum(p.y)) }));
  const all = clean.flatMap((s) => s.points);
  if (!all.length) return emptySvg(label, width, height, emptyLabel);
  const clampY = (v) => (yMode === "unit" ? Math.min(1, Math.max(0, v)) : v);
  const L = 56, RM = 56, TP = 16, B = 32;
  const xs = all.map((p) => p.x);
  const [x0, x1] = xDomain ?? (xRounds ? [0.5, Math.max(xRounds, ...xs) + 0.5] : domain(xs, 1));
  const scaleValues = all.flatMap((p) => {
    const vals = [p.y];
    if (yMode === "fit" && isNum(p.err)) vals.push(p.y - p.err, p.y + p.err);
    return vals;
  });
  const { lo: y0, hi: y1, step } = yScale(scaleValues, yMode);
  const decimals = Math.max(0, -Math.floor(Math.log10(step)));
  const sx = (x) => L + ((x - x0) / (x1 - x0)) * (width - L - RM);
  const sy = (y) => TP + (1 - (y - y0) / (y1 - y0)) * (height - TP - B);
  const kids = [];
  for (const v of ticksOf(y0, y1, step)) {
    kids.push(node("line", { x1: L, x2: width - RM, y1: f(sy(v)), y2: f(sy(v)), class: "gridline" }));
    kids.push(txt(yFormat(v, decimals), { x: L - 8, y: f(sy(v) + 4), class: "axis", "text-anchor": "end" }));
  }
  const ticks =
    xTicks ??
    (xRounds
      ? roundTicks(Math.max(xRounds, ...xs)).map((t) => ({ x: t, label: fmtNum(t, 0) }))
      : [0, 1, 2, 3, 4].map((i) => {
          const v = x0 + ((x1 - x0) * i) / 4;
          return { x: v, label: fmtNum(v, 0) };
        }));
  for (const tk of ticks) {
    kids.push(txt(tk.label, { x: f(sx(tk.x)), y: height - 8, class: "axis", "text-anchor": "middle" }));
  }
  const offsets = dodge ? seriesXOffsets(clean) : null;
  const dxOf = (i, x) => offsets?.[i]?.get(String(x)) ?? 0;
  const endLabels = [];
  clean.forEach((s, i) => {
    const cls = s.cls ?? seriesClass(i);
    const shape = s.shape ?? SHAPES[i % SERIES];
    const who = s.name ? `${s.name} · ` : "";
    const pts = s.points.map((p) => ({ ...p, y: clampY(p.y) }));
    if (s.reference) {
      if (pts.length) kids.push(node("line", { x1: L, x2: width - RM, y1: f(sy(pts[0].y)), y2: f(sy(pts[0].y)), class: `ref ${cls}` }));
      return;
    }
    if (pts.length > 1) {
      kids.push(node("polyline", { points: pts.map((p) => `${f(sx(p.x) + dxOf(i, p.x))},${f(sy(p.y))}`).join(" "), class: `ln ${cls}`, fill: "none" }));
    }
    for (const p of pts) {
      const px = sx(p.x) + dxOf(i, p.x);
      if (isNum(p.err)) {
        kids.push(node("line", { x1: f(px), x2: f(px), y1: f(sy(p.y - p.err)), y2: f(sy(p.y + p.err)), class: `ln ${cls}` }));
      }
      kids.push(
        node("g", { class: "pt", tabindex: "0" }, [
          title(`${who}${xName(p.x)}: ${valueFormat(p.y)}`),
          markerNode(shape, px, sy(p.y), 3.5, `mk ${cls}`),
        ]),
      );
    }
    if (pts.length) {
      const end = pts.reduce((a, b) => (b.x >= a.x ? b : a));
      const dx = dxOf(i, end.x);
      if (labelSpread) endLabels.push({ x: end.x, dx, y: sy(end.y) + 4, text: valueFormat(end.y) });
      else kids.push(txt(valueFormat(end.y), { x: f(sx(end.x) + dx + 6), y: f(sy(end.y) + 4), class: "value" }));
    }
  });
  if (labelSpread && endLabels.length) {
    for (const it of spreadLabels(endLabels, 15)) {
      kids.push(txt(it.text, { x: f(sx(it.x) + it.dx + 6), y: f(it.y), class: "value" }));
    }
  }
  return svg(width, height, label, kids);
}

export function barChart({ bars, label, width = 480, emptyLabel = T.chartNoData, fmt = (v) => fmtNum(v, 3) }) {
  const items = bars.filter((b) => isNum(b.score));
  if (!items.length) return emptySvg(label, width, 96, emptyLabel);
  const LEFT = 120, RIGHT = 128, ROW = 32, TOP = 8;
  const max = Math.max(...items.map((b) => b.score), 1e-12);
  const barW = width - LEFT - RIGHT;
  const kids = [];
  items.forEach((b, i) => {
    const yy = TOP + i * ROW;
    const w = Math.max(0, (b.score / max) * barW);
    kids.push(txt(b.id, { x: LEFT - 8, y: f(yy + ROW / 2 + 4), class: "axis", "text-anchor": "end" }));
    kids.push(node("rect", { x: LEFT, y: f(yy + 6), width: f(w), height: ROW - 12, class: `bar ${seriesClass(i)}${b.winner ? " winner" : ""}` }));
    kids.push(txt(`${fmt(b.score)}${b.winner ? ` · ${T.winner}` : ""}`, { x: f(LEFT + w + 8), y: f(yy + ROW / 2 + 4), class: "value" }));
  });
  return svg(width, TOP * 2 + items.length * ROW, label, kids);
}

// Column chart: items = [{label, sub, value, err}]. err, when finite, draws a whisker from value - err to value + err.
// Items without a finite value are left out; sub is a second line under the label.
export function columnChart({ items, label, width = 480, height = 240, yMode = "zero", fmt = (v) => fmtNum(v, 2), emptyLabel = T.chartNoData }) {
  const cols = items.filter((it) => isNum(it.value));
  if (!cols.length) return emptySvg(label, width, height, emptyLabel);
  const L = 56, RM = 16, TP = 24, B = 48;
  const clampY = (v) => (yMode === "unit" ? Math.min(1, Math.max(0, v)) : v);
  const reach = cols.flatMap((it) => (isNum(it.err) ? [it.value - it.err, it.value + it.err] : [it.value])).map(clampY);
  const { lo: y0, hi: y1, step } = yScale(reach, yMode);
  const decimals = Math.max(0, -Math.floor(Math.log10(step)));
  const sy = (y) => TP + (1 - (y - y0) / (y1 - y0)) * (height - TP - B);
  const colW = (width - L - RM) / cols.length;
  const bw = Math.min(64, colW * 0.6);
  const base = sy(0);
  const kids = [];
  for (const v of ticksOf(y0, y1, step)) {
    kids.push(node("line", { x1: L, x2: width - RM, y1: f(sy(v)), y2: f(sy(v)), class: "gridline" }));
    kids.push(txt(fmtNum(v, decimals), { x: L - 8, y: f(sy(v) + 4), class: "axis", "text-anchor": "end" }));
  }
  cols.forEach((it, i) => {
    const cls = seriesClass(i);
    const cx = L + colW * i + colW / 2;
    const top = sy(clampY(it.value));
    const hasErr = isNum(it.err);
    const errTop = hasErr ? sy(clampY(it.value + it.err)) : top;
    const errBot = hasErr ? sy(clampY(it.value - it.err)) : top;
    const name = `${it.label}${it.sub ? ` · ${it.sub}` : ""}`;
    const parts = [node("rect", { x: f(cx - bw / 2), y: f(Math.min(top, base)), width: f(bw), height: f(Math.abs(base - top)), class: `bar ${cls}` })];
    if (hasErr) {
      parts.push(node("line", { x1: f(cx), x2: f(cx), y1: f(errTop), y2: f(errBot), class: `ln ${cls}` }));
      parts.push(node("line", { x1: f(cx - 4), x2: f(cx + 4), y1: f(errTop), y2: f(errTop), class: `ln ${cls}` }));
      parts.push(node("line", { x1: f(cx - 4), x2: f(cx + 4), y1: f(errBot), y2: f(errBot), class: `ln ${cls}` }));
    }
    parts.push(txt(fmt(it.value), { x: f(cx), y: f(Math.min(errTop, top) - 6), class: "value", "text-anchor": "middle" }));
    kids.push(node("g", { class: "pt", tabindex: "0" }, [title(`${name}: ${fmt(it.value)}`), ...parts]));
    kids.push(txt(it.label, { x: f(cx), y: height - B + 16, class: "axis", "text-anchor": "middle" }));
    if (it.sub) kids.push(txt(it.sub, { x: f(cx), y: height - B + 32, class: "axis", "text-anchor": "middle" }));
  });
  return svg(width, height, label, kids);
}

// Geometry of a grouped-column chart: every group reserves one slot per method, even when a slot has no value.
export function groupedColumnLayout({ width = 480, groups = 0, methods = 0, left = 56, right = 16, fill = 0.72, gap = 2 } = {}) {
  const plotW = Math.max(0, width - left - right);
  const groupW = groups > 0 ? plotW / groups : plotW;
  const innerW = groupW * fill;
  const slotW = methods > 0 ? innerW / methods : innerW;
  const barW = Math.max(2, slotW - gap);
  const groupX = (gi) => left + groupW * gi;
  const center = (gi) => left + groupW * (gi + 0.5);
  const cx = (gi, mi) => left + groupW * gi + (groupW - innerW) / 2 + slotW * (mi + 0.5);
  return { left, right, plotW, groupW, innerW, slotW, barW, groupX, center, cx };
}

// Grouped columns: groups = [{label, values: [{value, err} | null, ...]}], methods = [{key, name, cls, shape}].
// A null slot stays empty. The value is always in the bar's <title>; it is printed above the bar only when it fits.
export function groupedColumns({
  groups = [], methods = [], label, width = 480, height = 240, yMode = "zero",
  fmt = (v) => fmtNum(v, 2), emptyLabel = T.chartNoData,
} = {}) {
  const usable = groups.some((g) => (g.values ?? []).some((it) => isNum(it?.value)));
  if (!groups.length || !methods.length || !usable) return emptySvg(label, width, height, emptyLabel);
  const L = 56, RM = 16, TP = 24, B = 48;
  const clampY = (v) => (yMode === "unit" ? Math.min(1, Math.max(0, v)) : v);
  const reach = groups
    .flatMap((g) => (g.values ?? []).flatMap((it) => {
      if (!isNum(it?.value)) return [];
      return isNum(it.err) ? [it.value - it.err, it.value + it.err] : [it.value];
    }))
    .map(clampY);
  const { lo: y0, hi: y1, step } = yScale(reach, yMode);
  const decimals = Math.max(0, -Math.floor(Math.log10(step)));
  const sy = (y) => TP + (1 - (y - y0) / (y1 - y0)) * (height - TP - B);
  const geo = groupedColumnLayout({ width, groups: groups.length, methods: methods.length });
  const kids = [];
  for (const v of ticksOf(y0, y1, step)) {
    kids.push(node("line", { x1: geo.left, x2: width - RM, y1: f(sy(v)), y2: f(sy(v)), class: "gridline" }));
    kids.push(txt(fmtNum(v, decimals), { x: geo.left - 8, y: f(sy(v) + 4), class: "axis", "text-anchor": "end" }));
  }
  groups.forEach((g, gi) => {
    kids.push(txt(g.label, { x: f(geo.center(gi)), y: height - B + 18, class: "axis", "text-anchor": "middle" }));
  });
  methods.forEach((m, mi) => {
    const cls = m.cls ?? methodClass(m.key ?? m.name);
    groups.forEach((g, gi) => {
      const it = g.values?.[mi];
      if (!isNum(it?.value)) return;
      const cx = geo.cx(gi, mi);
      const top = sy(clampY(it.value));
      const base = sy(clampY(0));
      const hasErr = isNum(it.err);
      const errTop = hasErr ? sy(clampY(it.value + it.err)) : top;
      const errBot = hasErr ? sy(clampY(it.value - it.err)) : top;
      const name = `${g.label} · ${m.name ?? m.key ?? ""}`;
      const valueText = fmt(it.value);
      const parts = [
        node("rect", {
          x: f(cx - geo.barW / 2), y: f(Math.min(top, base)), width: f(geo.barW), height: f(Math.abs(base - top)), class: `bar ${cls}`,
        }, [title(`${name}: ${valueText}`)]),
      ];
      if (hasErr) {
        parts.push(node("line", { x1: f(cx), x2: f(cx), y1: f(errTop), y2: f(errBot), class: `ln ${cls}` }));
        parts.push(node("line", { x1: f(cx - 4), x2: f(cx + 4), y1: f(errTop), y2: f(errTop), class: `ln ${cls}` }));
        parts.push(node("line", { x1: f(cx - 4), x2: f(cx + 4), y1: f(errBot), y2: f(errBot), class: `ln ${cls}` }));
      }
      if (valueText.length * 7 <= Math.max(0, geo.slotW - 2)) {
        parts.push(txt(valueText, { x: f(cx), y: f(Math.min(errTop, top) - 6), class: "value", "text-anchor": "middle" }));
      }
      kids.push(node("g", { class: "pt", tabindex: "0" }, parts));
    });
  });
  return svg(width, height, label, kids);
}

// Relay: one lane per node, one column per round. The round step fills the width (at least RELAY_MIN_STEP px).
// The baton is a line in the holder's lane; a step between lanes carries the handoff size; marks show events.
export function relayChart({ model, label, width = 760, lane = 36, left = 96, top = 24, right = 16, bottom = 8 }) {
  const lanes = model.lanes;
  if (!lanes.length) return emptySvg(label, 240, 120, T.chartNoData);
  const total = Math.max(model.total, 1);
  const step = Math.max(RELAY_MIN_STEP, (width - left - right) / total);
  const W = left + total * step + right;
  const H = top + lanes.length * lane + bottom;
  const laneOf = new Map(lanes.map((id, i) => [id, i]));
  const yOf = (id) => top + laneOf.get(id) * lane + lane / 2;
  const xOf = (r) => left + (r - 1) * step;
  const cxOf = (r) => xOf(r) + step / 2;
  const guides = [];
  lanes.forEach((id, i) => {
    const yy = top + i * lane + lane / 2;
    guides.push(node("line", { x1: left, x2: W - right, y1: f(yy), y2: f(yy), class: "guide" }));
    guides.push(markerNode(SHAPES[i % SERIES], 12, yy, 5, `mk ${seriesClass(i)}`));
    guides.push(txt(id, { x: left - 12, y: f(yy + 4), class: "axis", "text-anchor": "end" }));
  });
  const rounds = [];
  for (let r = 1; r <= total; r++) {
    rounds.push(txt(String(r), { x: f(cxOf(r)), y: f(top - 8), class: "axis", "text-anchor": "middle" }));
  }
  const bands = [];
  const baton = [];
  let prev = null;
  for (const rd of model.rounds) {
    if (rd.skipped) bands.push(node("rect", { x: f(xOf(rd.round)), y: f(top), width: f(step), height: f(lanes.length * lane), class: "band" }));
    if (!rd.holder || !laneOf.has(rd.holder)) continue;
    const i = laneOf.get(rd.holder);
    const yy = yOf(rd.holder);
    const x = xOf(rd.round);
    if (prev && prev.holder !== rd.holder) {
      const py = yOf(prev.holder);
      const bytes = rd.handoffBytes ?? 0;
      baton.push(node("line", { x1: f(x), x2: f(x), y1: f(py), y2: f(yy), class: "step" }, [title(T.handoffTip(prev.holder, rd.holder, fmtMiB(bytes)))]));
      if (bytes >= 0.05 * 1024 * 1024 && step >= RELAY_TEXT_STEP) {
        // Centred in the round column, on the band between the lanes next to the target lane: clear of lines and marks.
        const by = py < yy ? yy - lane / 2 : yy + lane / 2;
        baton.push(txt(fmtMiBShort(bytes), { x: f(x + step / 2), y: f(by + 4), class: "axis", "text-anchor": "middle" }));
      }
    }
    baton.push(node("line", { x1: f(x), x2: f(x + step), y1: f(yy), y2: f(yy), class: `ln baton ${seriesClass(i)}`, "stroke-width": 4 }));
    baton.push(markerNode(SHAPES[i % SERIES], x + step / 2, yy, 5, `mk ${seriesClass(i)}`));
    prev = rd;
  }
  const holderAt = new Map(model.rounds.map((rd) => [rd.round, rd.holder]));
  // Marks on the same node and round are placed side by side, in the order they happened.
  const groups = new Map();
  for (const m of model.marks) {
    if (!RELAY_MARKS[m.kind]) continue;
    const id = m.kind === "state_lost" ? holderAt.get(m.round) : m.client;
    if (!laneOf.has(id)) continue;
    const key = `${m.round}|${id}`;
    const g = groups.get(key) ?? { round: m.round, id, kinds: [] };
    g.kinds.push(m.kind);
    groups.set(key, g);
  }
  const marks = [];
  for (const g of groups.values()) {
    g.kinds.forEach((kind, k) => {
      const [shape, letter] = RELAY_MARKS[kind];
      const mx = cxOf(g.round) + 16 + k * 26;
      const my = yOf(g.id);
      marks.push(markerNode(shape, mx, my, 5, "mark"));
      marks.push(txt(letter, { x: f(mx + 7), y: f(my + 4), class: "mark-label" }));
    });
  }
  return svg(W, H, label, [...bands, ...guides, ...rounds, ...baton, ...marks], "chart relay");
}

// Relay legend: each entry draws the chart's own baton, dashed step, band or mark, beside its text.
export function relayLegendNodes(text) {
  const icon = (kids) => node("svg", { viewBox: "0 0 40 16", width: 40, height: 16, class: "legend-icon", "aria-hidden": "true", focusable: "false" }, kids);
  const markIcon = (kind) => {
    const [shape, letter] = RELAY_MARKS[kind];
    return icon([markerNode(shape, 8, 8, 5, "mark"), txt(letter, { x: 17, y: 12, class: "lg-letter" })]);
  };
  const items = [
    ["holder", icon([node("line", { x1: 0, x2: 40, y1: 8, y2: 8, class: "baton" }), markerNode("circle", 20, 8, 4, "mk")])],
    ["handoff", icon([node("line", { x1: 20, x2: 20, y1: 0, y2: 16, class: "step" })])],
    ["down", markIcon("down")],
    ["up", markIcon("up")],
    ["lost", markIcon("lost")],
    ["failover", markIcon("failover")],
    ["stateLost", markIcon("state_lost")],
    ["skipped", icon([node("rect", { x: 0, y: 2, width: 40, height: 12, class: "band" })])],
  ];
  return items.map(([key, ic]) => node("li", { class: "legend-item" }, [ic, { text: text[key] }]));
}

// Stacked columns: groups = [{label, values: {key: number}}], segments = [{key, label}]. A shared yDomain makes
// separate figures comparable; yFormat labels the y ticks (values are already in the unit of the data).
export function stackedBars({
  groups, segments, label, width = 480, height = 240, emptyLabel = T.chartNoData,
  fmt = (v) => fmtNum(v, 2), yDomain = null, yFormat = (v, d) => fmtNum(v, d),
}) {
  const val = (g, sg) => (isNum(g.values[sg.key]) && g.values[sg.key] > 0 ? g.values[sg.key] : 0);
  const totals = groups.map((g) => segments.reduce((s, sg) => s + val(g, sg), 0));
  const max = Math.max(0, ...totals);
  if (!groups.length || max <= 0) return emptySvg(label, width, height, emptyLabel);
  const L = 40, R = 16, TP = 24, B = 40;
  const domain = yDomain && yDomain.hi >= max && yDomain.hi > yDomain.lo ? yDomain : yScale([max], "zero");
  const { lo: y0, hi: y1, step } = domain;
  const decimals = Math.max(0, -Math.floor(Math.log10(step)));
  const plotH = height - TP - B;
  const sy = (v) => height - B - ((v - y0) / (y1 - y0)) * plotH;
  const colW = (width - L - R) / groups.length;
  const bw = Math.min(64, colW * 0.6);
  const kids = [];
  for (const v of ticksOf(y0, y1, step)) {
    kids.push(node("line", { x1: L, x2: width - R, y1: f(sy(v)), y2: f(sy(v)), class: "gridline" }));
    kids.push(txt(yFormat(v, decimals), { x: L - 8, y: f(sy(v) + 4), class: "axis", "text-anchor": "end" }));
  }
  groups.forEach((g, gi) => {
    const cx = L + colW * gi + colW / 2;
    let acc = 0;
    segments.forEach((sg, si) => {
      const v = val(g, sg);
      if (v <= 0) return;
      const yb = sy(acc);
      const yt = sy(acc + v);
      kids.push(node("rect", { x: f(cx - bw / 2), y: f(yt), width: f(bw), height: f(yb - yt), class: `seg ${sg.cls ?? seriesClass(si)}` }));
      acc += v;
    });
    kids.push(txt(fmt(totals[gi]), { x: f(cx), y: f(sy(totals[gi]) - 6), class: "value", "text-anchor": "middle" }));
    kids.push(txt(g.label, { x: f(cx), y: height - B + 18, class: "axis", "text-anchor": "middle" }));
  });
  return svg(width, height, label, kids);
}

// Partition preview: rows = clients, cols = classes; opacity scales with the count.
export function heatmap({ rowLabels, colLabels, matrix, label, cell = 28, emptyLabel = T.chartNoData }) {
  const val = (v) => (isNum(v) && v > 0 ? v : 0);
  const max = Math.max(0, ...matrix.flat().map(val));
  if (!rowLabels.length || !colLabels.length || max <= 0) return emptySvg(label, 240, 96, emptyLabel);
  const L = 72, TP = 40;
  const W = L + colLabels.length * cell + 8;
  const H = TP + rowLabels.length * cell + 8;
  const kids = [];
  colLabels.forEach((c, j) => kids.push(txt(String(c), { x: f(L + j * cell + cell / 2), y: TP - 8, class: "axis", "text-anchor": "middle" })));
  rowLabels.forEach((r, i) => {
    kids.push(txt(r, { x: L - 8, y: f(TP + i * cell + cell / 2 + 4), class: "axis", "text-anchor": "end" }));
    colLabels.forEach((_, j) => {
      const v = val(matrix[i]?.[j]);
      const x = L + j * cell;
      const y = TP + i * cell;
      kids.push(node("rect", { x: f(x), y: f(y), width: cell - 2, height: cell - 2, class: "heat", "fill-opacity": f((v / max) * 0.6) }));
      kids.push(txt(fmtNum(v, 0), { x: f(x + cell / 2 - 1), y: f(y + cell / 2 + 4), class: "cell-text", "text-anchor": "middle" }));
    });
  });
  return svg(W, H, label, kids, "chart heat-map");
}

// Legend entries: marker shape plus text, so colour is never the only signal. Markers are 12 px. An item may be
// a string, or {name, cls, shape} to keep a fixed colour/shape when other series are filtered out.
export function legendNodes(items) {
  return items.map((item, i) => {
    const spec = item && typeof item === "object" ? item : { name: item };
    const cls = spec.cls ?? seriesClass(i);
    const shape = typeof spec.shape === "string" ? spec.shape : SHAPES[(isNum(spec.shape) ? spec.shape : i) % SERIES];
    return node("span", { class: `key ${cls}` }, [
      svg(12, 12, "", [markerNode(shape, 6, 6, 5, `mk ${cls}`)], "icon"),
      { text: spec.name },
    ]);
  });
}
