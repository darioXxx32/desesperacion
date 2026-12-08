import { test } from "node:test";
import assert from "node:assert/strict";
import {
  ALPHA_ORDER, METHOD_ORDER, alphaOrder, groupedColumnLayout, groupedColumns, legendNodes, lineChart, methodClass,
  spreadLabels, yScale,
} from "../../dashboard/static/js/charts.js";
import { DEFAULT_ALPHA_ORDER, defaultAlpha } from "../../dashboard/static/js/pivot.js";

// Collects every node of a tree.
function all(n, out = []) {
  if (!n || typeof n !== "object") return out;
  out.push(n);
  for (const c of n.children ?? []) all(c, out);
  return out;
}
const tags = (tree, tag) => all(tree).filter((n) => n.tag === tag);
const bars = (tree) => tags(tree, "rect").filter((n) => n.attrs.class?.startsWith("bar"));

test("alpha axis runs from almost IID to heterogeneous, evenly on the index axis", () => {
  assert.deepEqual(ALPHA_ORDER, [10, 1, 0.5, 0.1]);
  assert.deepEqual(alphaOrder([0.1, 1, 0.5, 10]), [10, 1, 0.5, 0.1]);
  assert.deepEqual(alphaOrder([0.1, 0.5]), [0.5, 0.1]);
  assert.deepEqual(alphaOrder(["0.1", "10", "0.5"]), [10, 0.5, 0.1], "numeric strings are accepted");
  assert.deepEqual(alphaOrder([2, 10, 0.5]), [10, 2, 0.5], "other values also stay in decreasing order");
});

test("the fitted y range includes the error bars and the traditional reference line", () => {
  const scale = yScale([0.15, 0.85, 0.95], "fit");
  assert.ok(scale.lo <= 0.15, `lower bound ${scale.lo} covers the whisker`);
  assert.ok(scale.hi >= 0.95, `upper bound ${scale.hi} covers the reference`);
  const tree = lineChart({
    series: [
      { points: [{ x: 0, y: 0.5, err: 0.35 }, { x: 1, y: 0.6, err: 0.1 }] },
      { points: [{ x: 0, y: 0.95 }], reference: true, cls: "s7" },
    ],
    label: "x",
    yMode: "fit",
    yFormat: (v) => String(v),
  });
  const yTicks = all(tree)
    .filter((n) => n.tag === "text" && n.attrs.class === "axis" && n.attrs["text-anchor"] === "end")
    .map((n) => Number(n.text));
  assert.ok(Math.min(...yTicks) <= 0.15, "the lower whisker is inside the axis");
  assert.ok(Math.max(...yTicks) >= 0.95, "the reference line is inside the axis");
});

test("end-of-line labels are spread at least 12 px apart", () => {
  const spread = spreadLabels([{ id: "a", y: 100 }, { id: "b", y: 101 }, { id: "c", y: 100.5 }], 12);
  const ys = [...spread].sort((a, b) => a.y - b.y).map((it) => it.y);
  for (let i = 1; i < ys.length; i++) assert.ok(ys[i] - ys[i - 1] >= 12, "neighbouring labels do not touch");
  assert.deepEqual(spread.map((it) => it.id), ["a", "b", "c"], "input order is preserved");

  const tree = lineChart({
    series: [
      { name: "FedAvg", points: [{ x: 0, y: 0.5 }, { x: 1, y: 0.5 }] },
      { name: "FedAdam", points: [{ x: 0, y: 0.5 }, { x: 1, y: 0.5 }] },
    ],
    label: "x",
    labelSpread: true,
  });
  const labels = all(tree).filter((n) => n.tag === "text" && n.attrs.class === "value");
  assert.equal(labels.length, 2);
  assert.ok(Math.abs(Number(labels[0].attrs.y) - Number(labels[1].attrs.y)) >= 12);
});

test("grouped columns leave an empty slot where a method has no value", () => {
  const methods = ["fedavg", "fedavgm", "fedadam"].map((m) => ({ key: m, name: m, cls: methodClass(m) }));
  const tree = groupedColumns({
    groups: [{ label: "CenFL", values: [{ value: 2 }, { value: null }, { value: 3 }] }],
    methods,
    label: "x",
  });
  const drawn = bars(tree);
  assert.equal(drawn.length, 2, "the missing middle method is not drawn");
  const layout = groupedColumnLayout({ width: 480, groups: 1, methods: 3 });
  const centers = drawn.map((b) => Number(b.attrs.x) + Number(b.attrs.width) / 2);
  assert.ok(centers.some((x) => Math.abs(x - layout.cx(0, 0)) < 0.5), "first method keeps its slot");
  assert.ok(!centers.some((x) => Math.abs(x - layout.cx(0, 1)) < 0.5), "missing method slot stays empty");
  assert.ok(centers.some((x) => Math.abs(x - layout.cx(0, 2)) < 0.5), "third method keeps its slot");
  assert.ok(drawn.every((b) => b.children.some((c) => c.tag === "title")), "the value is in the bar title");
});

test("default alpha for a dataset follows 0,5 > 0,1 > 1 > 10", () => {
  assert.deepEqual(DEFAULT_ALPHA_ORDER, [0.5, 0.1, 1, 10]);
  const rows = (alphas) => alphas.map((alpha) => ({ dataset: "fashion", alpha }));
  assert.equal(defaultAlpha(rows([10, 0.1, 0.5]), "fashion"), 0.5);
  assert.equal(defaultAlpha(rows([10, 0.1]), "fashion"), 0.1);
  assert.equal(defaultAlpha(rows([10, 1]), "fashion"), 1);
  assert.equal(defaultAlpha(rows([10]), "fashion"), 10);
  assert.equal(defaultAlpha([{ dataset: "fashion", alpha: "0.1" }], "fashion"), 0.1, "string alphas are accepted");
  assert.equal(defaultAlpha(rows([0.5]), "har"), null, "another dataset does not decide the alpha");
  assert.equal(defaultAlpha([{ dataset: "fashion", alpha: null }], "fashion"), null);
});

test("method colours keep the fixed FedAvg, FedAvgM, FedAdam order when one is filtered out", () => {
  assert.deepEqual(METHOD_ORDER, ["fedavg", "fedavgm", "fedadam"]);
  assert.equal(methodClass("fedavg"), "s0");
  assert.equal(methodClass("fedavgm"), "s1");
  assert.equal(methodClass("fedadam"), "s2");

  const visible = ["fedavg", "fedadam"].map((m) => ({ key: m, name: m, cls: methodClass(m) }));
  const tree = groupedColumns({ groups: [{ label: "CenFL", values: [{ value: 1 }, { value: 2 }] }], methods: visible, label: "x" });
  assert.deepEqual(bars(tree).map((b) => b.attrs.class), ["bar s0", "bar s2"], "FedAdam stays s2");
  assert.deepEqual(legendNodes(visible).map((n) => n.attrs.class), ["key s0", "key s2"]);
});

test("a dodged line chart keeps points at the same x apart", () => {
  const series = [0.8, 0.81].map((y, i) => ({ name: `m${i}`, points: [{ x: 0, y, err: 0.02 }, { x: 1, y, err: 0.02 }] }));
  const lines = tags(lineChart({ series, label: "t", yMode: "fit", dodge: true, labelSpread: true }), "polyline");
  assert.equal(lines.length, 2);
  assert.notEqual(lines[0].attrs.points.split(",")[0], lines[1].attrs.points.split(",")[0]);
});
