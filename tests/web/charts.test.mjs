import { test } from "node:test";
import assert from "node:assert/strict";
import {
  lineChart, barChart, columnChart, relayChart, relayLegendNodes, stackedBars, heatmap, markerNode, legendNodes, SHAPES,
  niceStep, yScale, roundTicks, RELAY_MIN_STEP, POLICY_GROUP_ORDER, policyGroupOrder,
} from "../../dashboard/static/js/charts.js";
import { T } from "../../dashboard/static/js/i18n.js";

// Collects every node of a tree.
function all(n, out = []) {
  if (!n || typeof n !== "object") return out;
  out.push(n);
  for (const c of n.children ?? []) all(c, out);
  return out;
}
const tags = (tree, tag) => all(tree).filter((n) => n.tag === tag);
const texts = (tree) => all(tree).filter((n) => n.text !== undefined).map((n) => n.text);

// No NaN/Infinity/undefined may reach an attribute or a coordinate.
function assertNoBadNumbers(tree) {
  for (const n of all(tree)) {
    for (const [k, v] of Object.entries(n.attrs ?? {})) {
      const s = String(v);
      assert.ok(!/NaN|Infinity|undefined/.test(s), `bad value in ${n.tag}.${k}: ${s}`);
    }
  }
}

const EMPTY = "Sin datos suficientes";

test("lineChart with no series shows the empty label and no line", () => {
  const tree = lineChart({ series: [], label: "x" });
  assert.deepEqual(texts(tree), [EMPTY]);
  assert.equal(tags(tree, "polyline").length, 0);
  assertNoBadNumbers(tree);
});

test("lineChart with one point draws a marker, not a line", () => {
  const tree = lineChart({ series: [{ points: [{ x: 1, y: 0.5 }] }], label: "x" });
  assert.equal(tags(tree, "polyline").length, 0);
  assert.equal(tags(tree, "circle").length, 1);
  assertNoBadNumbers(tree);
});

test("lineChart with a flat series still has a finite scale", () => {
  const tree = lineChart({ series: [{ points: [{ x: 1, y: 0.5 }, { x: 2, y: 0.5 }] }], label: "x" });
  assertNoBadNumbers(tree);
});

test("lineChart drops NaN points instead of drawing them (negative case)", () => {
  const tree = lineChart({ series: [{ points: [{ x: 1, y: NaN }, { x: 2, y: 0.4 }, { x: NaN, y: 0.9 }] }], label: "x" });
  assert.equal(tags(tree, "circle").length, 1, "only the finite point is marked");
  assertNoBadNumbers(tree);
});

test("lineChart with only NaN data is empty", () => {
  const tree = lineChart({ series: [{ points: [{ x: NaN, y: NaN }] }], label: "x" });
  assert.deepEqual(texts(tree), [EMPTY]);
});

test("lineChart error bars use the err field", () => {
  const tree = lineChart({ series: [{ points: [{ x: 1, y: 0.5, err: 0.1 }, { x: 2, y: 0.6, err: NaN }] }], label: "x" });
  const bars = tags(tree, "line").filter((n) => n.attrs.class?.startsWith("ln"));
  assert.equal(bars.length, 1);
});

test("round axes show integer ticks from 1 to R, never a negative or padded tick", () => {
  const tree = lineChart({ series: [{ points: [{ x: 1, y: 0.4 }, { x: 22, y: 0.6 }] }], label: "x", xRounds: 22 });
  const labels = texts(tree);
  for (const t of ["1", "5", "10", "15", "20"]) assert.ok(labels.includes(t), `tick ${t}`);
  assert.ok(!labels.includes("-1"));
  assert.ok(!labels.includes("0"), "no x tick below round 1");
});

test("loss axes start at zero on a nice scale; accuracy stays inside [0, 1]", () => {
  const loss = lineChart({ series: [{ points: [{ x: 1, y: 0.83 }, { x: 2, y: 0.4 }] }], label: "x", yFormat: (v) => String(v) });
  assert.ok(texts(loss).includes("0"), "the axis starts at 0");
  assert.ok(texts(loss).includes("1"), "the top tick is a nice value above the data");

  const acc = lineChart({ series: [{ points: [{ x: 1, y: 1.4 }, { x: 2, y: -0.2 }] }], label: "x", yMode: "unit", yFormat: (v) => String(v) });
  for (const c of tags(acc, "circle")) {
    assert.ok(Number(c.attrs.cy) >= 16 && Number(c.attrs.cy) <= 208, `point inside the plot: ${c.attrs.cy}`);
  }
  assert.ok(texts(acc).includes("0") && texts(acc).includes("1"));
  assert.ok(!texts(acc).includes("1.4") && !texts(acc).includes("-0.2"));
});

test("each point has a title tooltip and keyboard focus; the line end carries the last value", () => {
  const tree = lineChart({
    series: [{ points: [{ x: 1, y: 0.4 }, { x: 2, y: 0.6 }] }],
    label: "x",
    valueFormat: (v) => `${v} u`,
    xName: (x) => `Ronda ${x}`,
  });
  const focusable = all(tree).filter((n) => n.attrs?.tabindex === "0");
  assert.equal(focusable.length, 2);
  assert.deepEqual(focusable.map((g) => g.children[0].text), ["Ronda 1: 0.4 u", "Ronda 2: 0.6 u"]);
  assert.ok(texts(tree).includes("0.6 u"), "last value label");
});

test("policy groups keep a fixed order with HR last", () => {
  assert.deepEqual(POLICY_GROUP_ORDER, ["cenfl", "round_robin", "lottery", "adaptive", "hysteresis"]);
  assert.deepEqual(policyGroupOrder(["hysteresis", "cenfl", "lottery"]), ["cenfl", "lottery", "hysteresis"]);
});

test("nice steps are 1, 2 or 5 times a power of ten", () => {
  assert.equal(niceStep(1, 5), 0.2);
  assert.equal(niceStep(1000, 4), 500);
  assert.equal(niceStep(0.83, 4), 0.5);
});

test("round ticks are integers from 1 to R", () => {
  assert.deepEqual(roundTicks(5), [1, 2, 3, 4, 5]);
  assert.deepEqual(roundTicks(22), [1, 5, 10, 15, 20]);
  const t12 = roundTicks(12);
  assert.equal(t12[0], 1);
  assert.equal(t12.at(-1), 12);
  assert.ok(t12.length <= 7);
  assert.deepEqual(roundTicks(1), [1]);
});

test("zero-based y scales end on a nice tick at or above the data; unit scales are [0, 1]", () => {
  const s = yScale([0.83, 0.4], "zero");
  assert.equal(s.lo, 0);
  assert.equal(s.hi, 1);
  assert.equal(s.step, 0.5);
  assert.deepEqual(yScale([0.3], "unit"), { lo: 0, hi: 1, step: 0.2 });
});

test("barChart marks only the winner and skips NaN scores", () => {
  const tree = barChart({
    bars: [{ id: "c1", score: 0.6, winner: false }, { id: "c2", score: NaN, winner: false }, { id: "c3", score: 0.3, winner: true }],
    label: "x",
  });
  const rects = tags(tree, "rect");
  assert.equal(rects.length, 2);
  assert.equal(rects.filter((r) => r.attrs.class.includes("winner")).length, 1);
  assert.ok(texts(tree).some((t) => t.endsWith("ganador")), "the winner is also named in text");
  assertNoBadNumbers(tree);
});

test("barChart with no finite scores is empty", () => {
  assert.deepEqual(texts(barChart({ bars: [{ id: "c1", score: NaN }], label: "x" })), [EMPTY]);
  assert.deepEqual(texts(barChart({ bars: [], label: "x" })), [EMPTY]);
});

const model = (over = {}) => ({
  lanes: ["c1", "c2", "c3"],
  total: 4,
  rounds: [
    { round: 1, holder: "c1", handoffBytes: 0, skipped: false },
    { round: 2, holder: "c2", handoffBytes: 1048576, skipped: false },
    { round: 3, holder: "c2", handoffBytes: 0, skipped: false },
    { round: 4, holder: null, handoffBytes: 0, skipped: true },
  ],
  marks: [
    { kind: "down", round: 2, client: "c3" },
    { kind: "failover", round: 2, client: "c2" },
    { kind: "state_lost", round: 3, from: 3, to: 2 },
    { kind: "skipped", round: 4, reason: "sin_participantes" },
  ],
  ...over,
});

test("relayChart draws the baton, the handoff step with its size, and marks", () => {
  const tree = relayChart({ model: model(), label: "relevo", width: 760 });
  const batons = tags(tree, "line").filter((n) => n.attrs.class?.includes("baton"));
  assert.equal(batons.length, 4 - 1, "one baton segment per round that has a holder (round 4 has none)");
  assert.equal(tags(tree, "line").filter((n) => n.attrs.class === "step").length, 1, "one change of holder (c1 to c2)");
  assert.ok(texts(tree).includes("1,0 MiB"), "handoff size written on the step");
  assert.ok(tags(tree, "rect").some((r) => r.attrs.class === "band"), "skipped round shown as a band");
  assert.ok(texts(tree).includes("D") && texts(tree).includes("F") && texts(tree).includes("E"));
  assertNoBadNumbers(tree);
});

test("relayChart with no lanes is empty and a state_lost on an unknown lane is skipped", () => {
  assert.deepEqual(texts(relayChart({ model: model({ lanes: [] }), label: "x" })), [EMPTY]);
  const tree = relayChart({ model: model({ marks: [{ kind: "down", round: 1, client: "c9" }] }), label: "x" });
  assert.ok(!texts(tree).includes("D"), "a mark for an unknown lane is not drawn");
});

test("the round step fills the container width", () => {
  const tree = relayChart({ model: model({ total: 4 }), label: "x", width: 760 });
  assert.equal(tree.attrs.width, 760);
});

test("below the minimum step the chart keeps 26 px per round and scrolls", () => {
  const tree = relayChart({ model: model({ total: 40 }), label: "x", width: 760 });
  assert.equal(tree.attrs.width, 96 + 40 * RELAY_MIN_STEP + 16);
});

test("handoff size is printed only from 48 px per round, otherwise it stays in the tooltip", () => {
  const printed = relayChart({ model: model(), label: "x", width: 760 });
  assert.ok(texts(printed).includes("1,0 MiB"));
  const squeezed = relayChart({ model: model({ total: 12 }), label: "x", width: 400 });
  assert.ok(!texts(squeezed).includes("1,0 MiB"), "no printed label at 26 px");
  assert.ok(texts(squeezed).some((t) => t === T.handoffTip("c1", "c2", "1,00 MiB")), "the tooltip keeps the size");
});

test("two marks on the same node and round sit side by side", () => {
  const tree = relayChart({
    model: model({ marks: [{ kind: "down", round: 2, client: "c2" }, { kind: "failover", round: 2, client: "c2" }] }),
    label: "x",
    width: 760,
  });
  const letters = all(tree).filter((n) => n.attrs?.class === "mark-label");
  const d = letters.find((n) => n.text === "D");
  const f = letters.find((n) => n.text === "F");
  assert.ok(d && f);
  assert.equal(d.attrs.y, f.attrs.y, "same lane");
  assert.ok(d.attrs.x < f.attrs.x, "D before F, side by side");
});

test("the relay legend draws one icon beside each entry", () => {
  const items = relayLegendNodes(T.legend);
  assert.equal(items.length, 8);
  for (const li of items) {
    assert.equal(li.children[0].tag, "svg");
    assert.equal(typeof li.children[1].text, "string");
  }
  assert.equal(items[1].children[1].text, T.legend.handoff);
  assertNoBadNumbers({ tag: "g", attrs: {}, children: items });
});

test("stackedBars with zero totals is empty, with values it has one column per group", () => {
  assert.deepEqual(texts(stackedBars({ groups: [], segments: [], label: "x" })), [EMPTY]);
  assert.deepEqual(texts(stackedBars({ groups: [{ label: "a", values: {} }], segments: [{ key: "m" }], label: "x" })), [EMPTY]);
  const tree = stackedBars({
    groups: [{ label: "fedavg", values: { model: 2, handoff: 1 } }, { label: "fedadam", values: { model: NaN, handoff: 4 } }],
    segments: [{ key: "model", label: "Modelo" }, { key: "handoff", label: "Traspaso" }],
    label: "x",
  });
  assert.equal(tags(tree, "rect").filter((r) => r.attrs.class.startsWith("seg")).length, 3);
  assertNoBadNumbers(tree);
});

test("heatmap with an all-zero matrix is empty; otherwise each cell carries its count", () => {
  assert.deepEqual(texts(heatmap({ rowLabels: ["c1"], colLabels: ["0"], matrix: [[0]], label: "x" })), [EMPTY]);
  const tree = heatmap({ rowLabels: ["c1", "c2"], colLabels: ["0", "1"], matrix: [[3, NaN], [0, 7]], label: "x" });
  assert.equal(tags(tree, "rect").filter((r) => r.attrs.class === "heat").length, 4);
  assertNoBadNumbers(tree);
});

test("markers cover every shape and never emit NaN", () => {
  for (const shape of [...SHAPES, "unknown"]) {
    assertNoBadNumbers(markerNode(shape, 10, 10, 4, "mk s0"));
  }
});

test("a reference series is one dashed line with no markers", () => {
  const tree = lineChart({
    series: [{ points: [{ x: 0, y: 0.8 }], reference: true, cls: "s7" }, { name: "FedAvg", points: [{ x: 0, y: 0.7 }, { x: 1, y: 0.75 }] }],
    label: "x",
    yMode: "unit",
  });
  const refs = tags(tree, "line").filter((n) => n.attrs.class?.startsWith("ref"));
  assert.equal(refs.length, 1);
  assert.equal(refs[0].attrs.class, "ref s7");
  assert.equal(all(tree).filter((n) => n.attrs?.class === "pt").length, 2, "only the other series' two points are marked");
  assertNoBadNumbers(tree);
});

test("columnChart draws one column per finite value and whiskers only where there is an error", () => {
  const tree = columnChart({
    items: [{ label: "CenFL", value: 2, err: 0.5 }, { label: "HR", value: NaN }, { label: "Lotería", value: 3 }],
    label: "x",
  });
  assert.equal(tags(tree, "rect").length, 2);
  const whiskers = tags(tree, "line").filter((n) => n.attrs.class?.startsWith("ln"));
  assert.equal(whiskers.length, 3, "stem and two caps, for the one item with an error");
  assert.ok(texts(tree).includes("CenFL") && texts(tree).includes("Lotería"));
  assert.ok(!texts(tree).includes("HR"), "a column without a value is not drawn");
  assertNoBadNumbers(tree);
});

test("columnChart with no finite values is empty", () => {
  assert.deepEqual(texts(columnChart({ items: [{ label: "a", value: NaN }], label: "x" })), [EMPTY]);
  assert.deepEqual(texts(columnChart({ items: [], label: "x" })), [EMPTY]);
});

test("legend entries pair a shape with text, and the markers are 12 px", () => {
  const legend = legendNodes(["c1", "c2"]);
  assert.equal(legend.length, 2);
  assert.equal(legend[1].children[1].text, "c2");
  assert.equal(legend[1].children[0].attrs.width, 12);
});
