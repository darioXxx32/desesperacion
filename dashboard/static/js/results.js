// Resultados: one row of filters, the charts that follow it, and two folded blocks: the table of mean ± std and
// the comparison of past runs.
import { T } from "./i18n.js";
import { api } from "./api.js";
import { h, mount } from "./dom.js";
import { initialState, applyEvents, curvePoints } from "./store.js";
import {
  lineChart, stackedBars, legendNodes, alphaOrder, methodClass, methodRank, methodShape, policyGroupOrder,
  groupedColumns, yScale, POLICY_GROUP_ORDER,
} from "./charts.js";
import { fmtMeanStd, fmtNum, fmtPct, fmtSeconds, isNum, numLabel, runLabel, runLabelShort } from "./format.js";
import { fold, segmented } from "./widgets.js";
import {
  MIB, MIN_N, cellOf, defaultAlpha, matchesFilter, payloadSplit, pivotResults, sortRows, statOf, variantOf, variantRank,
} from "./pivot.js";

const MAX_COMPARE = 4;
const COMMAND_GRID = "python -m experiments.grid --profile preliminary";
const COMMAND_ANALYZE = "python -m experiments.analyze";
const F1 = "test_macro_f1";

// Table columns: sort key, header, and the first sort direction (text ascending, numbers descending).
// Dataset and alpha are shown only when the filters leave more than one; n only when a cell is incomplete.
const COLUMNS = [
  { key: "dataset", head: T.colDataset, kind: "text" },
  { key: "alpha", head: T.alphaSign, kind: "num" },
  { key: "method", head: T.colMethod, kind: "text" },
  { key: "policy", head: T.colSystem, kind: "text" },
  { key: "test_accuracy", head: T.colAccuracy, kind: "num" },
  { key: "test_macro_f1", head: T.colF1, kind: "num" },
  { key: "total_bytes", head: T.colMiB, kind: "num" },
  { key: "seconds_comm", head: T.colComm, kind: "num" },
  { key: "handoffs", head: T.colHandoffs, kind: "num" },
  { key: "jain", head: T.colJain, kind: "num" },
  { key: "n", head: T.colN, kind: "num" },
];

// Scale (bytes to MiB) and decimals of each shown metric.
const SHOWN = {
  test_accuracy: { scale: 0.01, digits: 1 },
  test_macro_f1: { scale: 0.01, digits: 1 },
  total_bytes: { scale: MIB, digits: 2 },
  seconds_comm: { scale: 1, digits: 1 },
  handoffs: { scale: 1, digits: 1 },
  jain: { scale: 1, digits: 2 },
};

const label = (v) => T.option[v] ?? v;
const or = (v) => (v ? label(v) : T.dash);
const shortVariant = (r) => {
  const v = variantOf(r);
  return T.shortVariant[v] ?? (v || T.dash);
};
const statText = (row, metric) => {
  const { scale, digits } = SHOWN[metric];
  const st = statOf(cellOf(row, metric), scale);
  return fmtMeanStd(st.mean, st.std, digits);
};
const nText = (n) => (n === null ? T.dash : n < MIN_N ? `${n}*` : String(n));

// Legend entry for the dashed reference, drawn as the same dash as the chart.
const refKey = () =>
  h("span", { class: "key s7" }, [
    h("svg", { viewBox: "0 0 16 12", width: 16, height: 12, class: "icon", "aria-hidden": "true", focusable: "false" }, [
      h("line", { x1: 0, x2: 16, y1: 6, y2: 6, class: "ref" }),
    ]),
    T.traditionalRef,
  ]);

const figure = (caption, chart, note = null) =>
  h("figure", { class: "fig" }, [h("figcaption", {}, [caption, note ? h("small", {}, [note]) : null]), chart]);

// Macro F1 against alpha, one panel per dataset. SemiFL and CenFL have the same quality, so a line is drawn from
// the CenFL row, and from the SemiFL row only where no CenFL row is among the filtered rows.
// The dashed line is the traditional (centralised) reference of the dataset; it does not follow the filters.
function f1Figures(rows, all) {
  const picks = new Map();
  for (const r of rows) {
    if (r.alpha === null || (r.paradigm !== "cenfl" && r.paradigm !== "semifl")) continue;
    const k = [r.dataset, r.method, r.alpha].join("|");
    const cur = picks.get(k);
    if (!cur || (cur.paradigm === "semifl" && r.paradigm === "cenfl")) picks.set(k, r);
  }
  const list = [...picks.values()];
  const alphas = alphaOrder(list.map((r) => r.alpha));
  const datasets = [...new Set(list.map((r) => r.dataset))].sort();
  const figs = datasets.map((ds) => {
    const lines = new Map();
    for (const r of list) {
      if (r.dataset !== ds) continue;
      const st = statOf(cellOf(r, F1));
      if (!isNum(st.mean)) continue;
      const method = r.method || r.paradigm;
      const pts = lines.get(method) ?? [];
      pts.push({ x: alphas.indexOf(r.alpha), y: st.mean, err: st.std });
      lines.set(method, pts);
    }
    const methods = [...lines.keys()].sort((a, b) => methodRank(a) - methodRank(b) || String(a).localeCompare(String(b)));
    const refs = all
      .filter((r) => r.dataset === ds && r.paradigm === "traditional")
      .map((r) => statOf(cellOf(r, F1)).mean)
      .filter(isNum);
    const ref = refs.length ? refs.reduce((a, b) => a + b, 0) / refs.length : null;
    const series = methods.map((method) => ({
      name: or(method),
      points: lines.get(method),
      cls: methodClass(method),
      shape: methodShape(method),
    }));
    if (ref !== null) series.push({ name: T.traditionalRef, points: [{ x: 0, y: ref }], reference: true, cls: "s7" });
    const caption = datasets.length > 1 ? `${T.f1VsAlpha} · ${label(ds)}` : T.f1VsAlpha;
    const chart = lineChart({
      series,
      label: caption,
      xTicks: alphas.map((a, i) => ({ x: i, label: numLabel(a) })),
      xDomain: [-0.5, alphas.length - 0.5],
      yMode: "fit",
      yFormat: (v) => fmtPct(v, 0),
      valueFormat: (v) => fmtPct(v, 1),
      labelSpread: true,
      dodge: true,
    });
    return figure(caption, chart, datasets.length > 1 ? null : T.f1Note);
  });
  return figs.length ? figs : [h("p", { class: "muted" }, [T.chartNoData])];
}

// Payload per run in MiB, stacked by model and handoff; one panel per method. Rows are the chosen dataset and alpha.
// All panels share one y scale and one legend, so their heights can be compared.
function payloadFigures(rows) {
  const panels = new Map();
  for (const r of rows) {
    if (!r.method) continue; // traditional training sends nothing
    const k = r.method;
    const list = panels.get(k) ?? [];
    list.push(r);
    panels.set(k, list);
  }
  const segments = [
    { key: "model", label: T.payloadModel, cls: "s7" },
    { key: "handoff", label: T.payloadHandoff, cls: "s6" },
  ];
  const toMiB = (v) => (v === null ? null : v / MIB);
  const prepared = [...panels.keys()]
    .sort((a, b) => methodRank(a) - methodRank(b) || String(a).localeCompare(String(b)))
    .map((k) => {
      const groups = [...panels.get(k)]
        .sort((a, b) => variantRank(a) - variantRank(b))
        .map((r) => {
          const split = payloadSplit(r);
          return { label: shortVariant(r), values: { model: toMiB(split.model), handoff: toMiB(split.handoff) } };
        });
      const total = Math.max(0, ...groups.map((g) => segments.reduce((s, sg) => s + (isNum(g.values[sg.key]) ? g.values[sg.key] : 0), 0)));
      return { k, groups, total };
    });
  const max = Math.max(0, ...prepared.map((p) => p.total));
  const yDomain = yScale([max], "zero");
  const figs = prepared.map(({ k, groups }) => {
    const caption = `${T.payload} · ${label(k)}`;
    return figure(caption,
      stackedBars({
        groups, segments, label: caption, yDomain,
        fmt: (v) => fmtNum(v, 1),
        yFormat: (v, d) => fmtNum(v, d),
      }),
    );
  });
  return { figs, legend: h("div", { class: "legend" }, legendNodes(segments.map((s) => ({ name: s.label, cls: s.cls, shape: "square" })))) };
}

// Grouped columns by policy and method; the whisker is the std when n >= 2. A missing method keeps its empty slot.
function policyColumnFigure(rows, metric, caption, { yMode, fmt }) {
  const stats = new Map();
  const present = [];
  const methodsSet = new Set();
  for (const r of rows) {
    const variant = variantOf(r);
    if (!POLICY_GROUP_ORDER.includes(variant)) continue;
    const st = statOf(cellOf(r, metric));
    if (!isNum(st.mean)) continue;
    const method = r.method || "";
    stats.set(`${variant}|${method}`, st);
    present.push(variant);
    methodsSet.add(method);
  }
  const methods = [...methodsSet].sort((a, b) => methodRank(a) - methodRank(b) || String(a).localeCompare(String(b)));
  const groups = policyGroupOrder(present).map((variant) => ({
    label: T.shortVariant[variant] ?? variant,
    values: methods.map((method) => {
      const st = stats.get(`${variant}|${method}`);
      return st ? { value: st.mean, err: st.std } : null;
    }),
  }));
  const methodsMeta = methods.map((method) => ({ key: method, name: or(method), cls: methodClass(method), shape: methodShape(method) }));
  const chart = groupedColumns({ groups, methods: methodsMeta, label: caption, yMode, fmt });
  return figure(caption, chart);
}

export function mountResults(root, { options, client = api }) {
  const view = {
    rows: [],
    runs: [],
    loading: true,
    resultsError: null,
    runsError: null,
    filter: { dataset: "", paradigm: "", policy: "", method: "", alpha: "" },
    sort: null,
    compare: [],
    details: new Map(),
    xAxis: "round",
    started: false,
  };
  const open = { table: false, compare: false };
  let pendingFocus = null;
  const runName = (id) => {
    const r = view.runs.find((x) => x.id === id);
    return r ? runLabelShort(r) : id;
  };

  function filterNode() {
    const pick = (key, text, values, labelOf) =>
      h("label", { class: "inline" }, [
        text,
        " ",
        h(
          "select",
          { id: `flt-${key}` },
          [
            h("option", { value: "", selected: view.filter[key] === "" }, [T.all]),
            ...values.map((v) => h("option", { value: String(v), selected: view.filter[key] === String(v) }, [labelOf(v)])),
          ],
          {
            change: (e) => {
              view.filter[key] = e.target.value;
              pendingFocus = `flt-${key}`;
              render();
            },
          },
        ),
      ]);
    // Segments list only what the results hold, in the reading order of the charts.
    const seg = (key, text, values, labelOf) =>
      segmented(`flt-${key}`, text, [...values.map((v) => [String(v), labelOf(v)]), ["", T.all]], view.filter[key], (v) => {
        view.filter[key] = v;
        // A dataset without the chosen alpha gets its own default instead of an empty view.
        const held = view.rows.filter((r) => !view.filter.dataset || r.dataset === view.filter.dataset);
        if (view.filter.alpha && !held.some((r) => String(r.alpha) === view.filter.alpha)) {
          view.filter.alpha = String(defaultAlpha(held, view.filter.dataset) ?? "");
        }
        pendingFocus = `flt-${key}-${v}`;
        render();
      });
    const datasets = ["fashion", "cifar10", "har"].filter((d) => view.rows.some((r) => r.dataset === d));
    for (const r of view.rows) if (!datasets.includes(r.dataset)) datasets.push(r.dataset);
    const alphas = alphaOrder(view.rows.filter((r) => !view.filter.dataset || r.dataset === view.filter.dataset).map((r) => r.alpha));
    const reading = h("div", { class: "filters" }, [
      seg("dataset", T.colDataset, datasets, (v) => T.shortDataset[v] ?? v),
      h("span", { class: "seg-label" }, [T.alphaSign]),
      seg("alpha", T.colAlpha, alphas, numLabel),
      h("div", { class: "filters-more" }, [
        pick("method", T.colMethod, options.methods ?? [], label),
        pick("policy", T.colPolicy, options.policies ?? [], label),
        pick("paradigm", T.colParadigm, options.paradigms ?? [], label),
      ]),
    ]);
    return reading;
  }

  function setSort(key) {
    const kind = COLUMNS.find((c) => c.key === key)?.kind ?? "num";
    const first = kind === "text" ? "asc" : "desc";
    const second = first === "asc" ? "desc" : "asc";
    if (view.sort?.key !== key) view.sort = { key, dir: first };
    else if (view.sort.dir === first) view.sort = { key, dir: second };
    else view.sort = null;
    pendingFocus = `sort-${key}`;
    render();
  }

  function tableSection(matched) {
    if (!matched.length) {
      return h("p", { class: "muted" }, [T.noResults]);
    }
    const shown = sortRows(matched, view.sort);
    const many = (key) => new Set(shown.map((r) => r[key]).filter((v) => v !== null && v !== "")).size > 1;
    const lowN = shown.some((r) => r.n !== null && r.n < MIN_N);
    const columns = COLUMNS.filter((c) => (c.key === "dataset" || c.key === "alpha" ? many(c.key) : c.key !== "n" || lowN));
    const head = columns.map((c) => {
      const active = view.sort?.key === c.key;
      const asc = active && view.sort.dir === "asc";
      const arrow = active ? (asc ? " ▲" : " ▼") : "";
      return h(
        "th",
        { scope: "col", class: c.kind === "num" ? "num" : false, "aria-sort": active ? (asc ? "ascending" : "descending") : "none" },
        [h("button", { type: "button", class: "th-btn", id: `sort-${c.key}` }, [`${c.head}${arrow}`], { click: () => setSort(c.key) })],
      );
    });
    const cell = {
      dataset: (r) => label(r.dataset),
      alpha: (r) => (r.alpha === null ? T.dash : numLabel(r.alpha)),
      method: (r) => or(r.method),
      policy: (r) => shortVariant(r),
      n: (r) => nText(r.n),
    };
    const body = shown.map((r) => h("tr", {}, columns.map((c) =>
      h("td", { class: c.kind === "num" ? (c.key === "n" && r.n < MIN_N ? "num low" : "num") : false }, [cell[c.key] ? cell[c.key](r) : statText(r, c.key)]))));
    return fold("fold-table", T.tableTitle, T.rowCount(shown.length), open.table, (on) => { open.table = on; }, [
      h("div", { class: "table-scroll", tabindex: "0", role: "region", "aria-label": T.tableTitle }, [
        h("table", {}, [h("thead", {}, [h("tr", {}, head)]), h("tbody", {}, body)]),
      ]),
      lowN ? h("p", { class: "hint" }, [T.lowN]) : null,
    ]);
  }

  // Payload, communication and Jain show one dataset and alpha: the filters, or else the first dataset and the
  // preferred default alpha (0,5, 0,1, 1, 10) that has rows for it.
  function chartsNode(matched) {
    const dataset = view.filter.dataset || view.rows[0]?.dataset || "";
    const alpha = view.filter.alpha !== "" ? Number(view.filter.alpha) : defaultAlpha(matched, dataset);
    const sel = matched.filter((r) => r.dataset === dataset && (r.alpha === alpha || r.alpha === null));
    const f1 = f1Figures(view.rows.filter((r) => matchesFilter(r, { ...view.filter, alpha: "" })), view.rows);
    const payload = payloadFigures(sel);
    const methods = [...new Set(matched.map((r) => r.method).filter(Boolean))].sort((a, b) => methodRank(a) - methodRank(b));
    const traditional = view.rows.some((r) => r.dataset === dataset && r.paradigm === "traditional");
    const legend = h("div", { class: "legend" }, [
      ...legendNodes(methods.map((m) => ({ name: or(m), cls: methodClass(m), shape: methodShape(m) }))),
      traditional ? refKey() : null,
    ]);
    const where = [view.filter.dataset ? null : label(dataset), alpha === null ? null : `${T.alphaSign} = ${numLabel(alpha)}`].filter(Boolean).join(" · ");
    return h("div", {}, [
      h("section", { class: "panel" }, [
        legend,
        h("div", { class: f1.length > 1 ? "figs figs-3" : "figs figs-2" }, f1.length > 1 ? f1 : [...f1, policyColumnFigure(sel, "seconds_comm", `${T.commTitle} · ${where}`, { yMode: "zero", fmt: (v) => fmtSeconds(v) })]),
        f1.length > 1
          ? h("div", { class: "figs figs-2" }, [
            policyColumnFigure(sel, "seconds_comm", `${T.commTitle} · ${where}`, { yMode: "zero", fmt: (v) => fmtSeconds(v) }),
            policyColumnFigure(sel, "jain", `${T.jainTitle} · ${where}`, { yMode: "unit", fmt: (v) => fmtNum(v, 2) }),
          ])
          : null,
      ]),
      h("section", { class: "panel" }, [
        payload.figs.length ? payload.legend : null,
        h("div", { class: "figs figs-2" }, [
          ...payload.figs,
          f1.length > 1 ? null : policyColumnFigure(sel, "jain", `${T.jainTitle} · ${where}`, { yMode: "unit", fmt: (v) => fmtNum(v, 2) }),
        ]),
      ]),
    ]);
  }

  function emptyNode() {
    return h("section", {}, [
      h("h2", {}, [T.tableTitle]),
      h("p", {}, [
        `${T.emptyResults.lead} `,
        h("code", {}, [COMMAND_GRID]),
        ` ${T.emptyResults.mid} `,
        h("code", {}, [COMMAND_ANALYZE]),
        T.emptyResults.end,
      ]),
    ]);
  }

  // A picker adds runs; each chosen run is a line that can be taken off.
  function compareChecks() {
    const done = view.runs.filter((r) => r.status === "completed");
    if (!done.length) return h("p", { class: "muted" }, [T.noRunsList]);
    const full = view.compare.length >= MAX_COMPARE;
    const rest = done.filter((r) => !view.compare.includes(r.id));
    const legend = legendNodes(view.compare.map(runName));
    return h("div", {}, [
      h("ul", { class: "picked" }, view.compare.map((id, i) => h("li", {}, [
        legend[i],
        h("button", { type: "button", class: "btn small", "aria-label": `${T.remove} ${runName(id)}` }, [T.remove], { click: () => toggleCompare(id, false) }),
      ]))),
      h("select", { id: "cmp-add", "aria-label": T.compareAdd, disabled: full || !rest.length }, [
        h("option", { value: "", selected: true }, [full ? T.compareLimit : T.compareAdd]),
        ...rest.map((r) => h("option", { value: r.id, title: runLabel(r) }, [runName(r.id)])),
      ], { change: (e) => { pendingFocus = "cmp-add"; if (e.target.value) toggleCompare(e.target.value, true); } }),
    ]);
  }

  function compareNode() {
    const picks = view.compare.map((id) => ({ id, d: view.details.get(id) })).filter((x) => x.d?.state);
    const errors = view.compare.filter((id) => view.details.get(id)?.error);
    const loading = view.compare.some((id) => view.details.get(id)?.loading);
    if (!view.compare.length) return null;
    return h("div", {}, [
      segmented("x-axis", T.xAxis, [["round", T.xRounds], ["mib", T.xMiB], ["seconds", T.xSeconds]], view.xAxis, (v) => {
        view.xAxis = v;
        pendingFocus = `x-axis-${v}`;
        render();
      }),
      ...errors.map((id) => h("p", { class: "alert", role: "alert" }, [`${runName(id)}: ${T.errServer}`])),
      loading ? h("p", { class: "muted" }, [T.loading]) : null,
      picks.length
        ? lineChart({
          series: picks.map((x) => ({ name: runName(x.id), points: curvePoints(x.d.state, view.xAxis) })),
          label: T.compare,
          width: 1040,
          height: 300,
          labelSpread: true,
          yMode: "unit",
          yFormat: (v) => fmtPct(v, 0),
          valueFormat: (v) => fmtPct(v, 1),
          xRounds: view.xAxis === "round" ? Math.max(1, ...picks.flatMap((x) => curvePoints(x.d.state, "round").map((p) => p.x))) : undefined,
        })
        : null,
    ]);
  }

  async function toggleCompare(id, on) {
    if (on) {
      if (view.compare.length < MAX_COMPARE && !view.compare.includes(id)) view.compare = [...view.compare, id];
      if (!view.details.has(id)) loadDetail(id);
    } else {
      view.compare = view.compare.filter((x) => x !== id);
    }
    render();
  }

  async function loadDetail(id) {
    view.details.set(id, { loading: true });
    render();
    try {
      const d = await client.run(id);
      view.details.set(id, { state: applyEvents(initialState(id, d.status), d.events ?? []) });
    } catch {
      view.details.set(id, { error: T.errServer });
    }
    render();
  }

  function render() {
    const ready = !view.loading && view.rows.length > 0;
    const matched = view.rows.filter((r) => matchesFilter(r, view.filter));
    const tree = h("div", { class: "results" }, [
      view.loading ? h("p", { class: "muted" }, [T.loading]) : null,
      view.resultsError ? h("p", { class: "alert", role: "alert" }, [view.resultsError]) : null,
      view.runsError ? h("p", { class: "alert", role: "alert" }, [view.runsError]) : null,
      ready ? filterNode() : null,
      ready && !matched.length ? h("p", { class: "muted" }, [T.noResults]) : null,
      ready && matched.length ? chartsNode(matched) : null,
      !view.loading && !view.resultsError && !view.rows.length ? emptyNode() : null,
      h("section", { class: "panel folds" }, [
        ready && matched.length ? tableSection(matched) : null,
        fold("fold-compare", T.compare, null, open.compare, (on) => { open.compare = on; }, [compareChecks(), compareNode()]),
      ]),
    ]);
    mount(root, tree);
    if (pendingFocus) {
      document.getElementById(pendingFocus)?.focus();
      pendingFocus = null;
    }
  }

  async function load() {
    view.loading = true;
    render();
    const [res, runs] = await Promise.allSettled([client.results(), client.runs()]);
    // Default order, so that the first CenFL or SemiFL row of a group is the same on every render.
    view.rows = res.status === "fulfilled" ? sortRows(pivotResults(res.value), null) : [];
    view.resultsError = res.status === "rejected" ? T.errServer : null;
    view.runs = runs.status === "fulfilled" ? runs.value ?? [] : [];
    view.runsError = runs.status === "rejected" ? T.errServer : null;
    view.loading = false;
    // First visit: one dataset and one alpha, so that the charts and the table show the same cells.
    if (view.rows.length && !view.started) {
      view.started = true;
      view.filter.dataset = view.rows.some((r) => r.dataset === "fashion") ? "fashion" : view.rows[0].dataset;
      const alpha = defaultAlpha(view.rows, view.filter.dataset);
      view.filter.alpha = alpha === null ? "" : String(alpha);
    }
    render();
  }

  load();
  return { show: load };
}
