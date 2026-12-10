// En vivo: run status first, then the relay chart, curves, estimated policy costs, nodes and the log.
// The run list is polled every few seconds while the page is visible. A run the user picked stays; otherwise a
// running run is followed as soon as one starts.
import { T } from "./i18n.js";
import { api, openStream } from "./api.js";
import { h, mount } from "./dom.js";
import {
  initialState, applyEvent, holderOf, lastCommit, lastStateLost, relayModel, valSeries, perRoundCost,
  curvePoints, scoreBars, latestRound, pickRunId, visibleLog,
} from "./store.js";
import { relayChart, lineChart, legendNodes, relayLegendNodes, heatmap } from "./charts.js";
import { segmented } from "./widgets.js";
import {
  fmtNum, fmtPct, fmtMiB, fmtSeconds, fmtRound, eventLine, eventShort, eventStrong, statusLabel, runLabel, runLabelShort,
} from "./format.js";

const SCORE_TERMS = ["cpu_free", "ram_free", "network", "reliability", "fairness"];

export const POLL_MS = 3000;
const RELAY_FALLBACK_WIDTH = 760;

// Legend entries in the order of relayLegendNodes, and the relay marks that make each one worth showing.
const LEGEND_KINDS = ["holder", "handoff", "down", "up", "lost", "failover", "state_lost", "skipped"];

const skeleton = () =>
  h("div", { class: "live" }, [
    h("div", { "data-region": "head" }),
    h("div", { "data-region": "kpis" }),
    h("section", { class: "panel" }, [
      h("h2", {}, [T.relay]),
      h("div", { class: "relay-scroll", "data-region": "relay" }),
      h("div", { "data-region": "legend" }),
    ]),
    h("div", { class: "grid" }, [
      h("section", { class: "panel", "data-region": "curves" }),
      h("section", { class: "panel", "data-region": "nodes" }),
    ]),
    h("section", { class: "panel", "data-region": "log" }),
  ]);

const kpi = (k, v, title = null) => h("div", { class: "kpi", title }, [h("dt", {}, [k]), h("dd", {}, [v])]);

export function mountLive(root, { api: client = api, pollMs = POLL_MS } = {}) {
  mount(root, skeleton());
  const view = {
    runs: [],
    loaded: false,
    loadError: null,
    wanted: null,
    manual: false,
    selectedId: null,
    state: initialState(),
    version: 0,
    stream: null,
    conn: "idle",
    pending: new Set(),
    stopPending: false,
    actionError: null,
    onlyChanges: true,
    metric: "accuracy",
    partition: null,
    partitionLoading: false,
  };
  let scheduled = false;
  let reqSeq = 0;

  const widthOf = (name) => root.querySelector(`[data-region="${name}"]`)?.clientWidth || RELAY_FALLBACK_WIDTH;

  const innerWidth = (name) => {
    const el = root.querySelector(`[data-region="${name}"]`);
    const pad = el ? 2 * parseFloat(getComputedStyle(el).paddingLeft || "0") : 0;
    return Math.max(280, (el?.clientWidth || RELAY_FALLBACK_WIDTH) - pad);
  };

  // The stream says whether the run runs; the last poll can correct a stream that missed its end.
  function isRunning() {
    const polled = view.runs.find((r) => r.id === view.selectedId)?.status;
    return view.state.status === "running" && (polled === undefined || polled === "running");
  }

  function selectRun(id) {
    if (view.stream && view.selectedId === id) return;
    view.stream?.close();
    const meta = view.runs.find((r) => r.id === id);
    view.selectedId = id;
    view.state = initialState(id, meta?.status ?? "idle");
    view.version++;
    view.stopPending = false;
    view.actionError = null;
    view.pending.clear();
    view.conn = "connecting";
    view.stream = openStream(id, {
      onEvent: (ev) => {
        const next = applyEvent(view.state, ev);
        if (next !== view.state) {
          view.state = next;
          view.version++;
        }
        if (view.state.status !== "running") view.stopPending = false;
        schedule();
      },
      onState: (st) => {
        view.conn = st;
        schedule();
      },
    });
    schedule();
  }

  // The user picked a run in the selector: it stays selected until they pick another.
  function pick(id) {
    view.manual = true;
    selectRun(id);
  }

  async function refreshRuns() {
    const seq = ++reqSeq;
    let runs = null;
    try {
      runs = await client.runs();
    } catch {
      runs = null;
    }
    if (seq !== reqSeq) return;
    view.loaded = true;
    view.loadError = runs ? null : T.errServer;
    if (runs) {
      view.runs = runs;
      const target = pickRunId({ runs, selectedId: view.selectedId, manual: view.manual, wanted: view.wanted });
      view.wanted = null;
      if (target) selectRun(target);
    }
    schedule();
  }

  async function toggle(id) {
    if (!isRunning() || view.pending.has(id)) return;
    const runId = view.selectedId;
    const alive = view.state.alive[id] !== false;
    view.pending.add(id);
    view.actionError = null;
    schedule();
    try {
      await client.setClient(runId, id, !alive);
    } catch {
      view.actionError = T.actionError;
    } finally {
      view.pending.delete(id);
      schedule();
    }
  }

  async function stop() {
    if (!isRunning() || view.stopPending) return;
    const runId = view.selectedId;
    view.stopPending = true;
    view.actionError = null;
    schedule();
    try {
      await client.stop(runId);
    } catch {
      view.stopPending = false;
      view.actionError = T.actionError;
      schedule();
    }
  }

  function buildHead() {
    if (view.loadError) {
      return h("p", { class: "alert", role: "alert" }, [view.loadError, " ", h("button", { type: "button", class: "btn" }, [T.retry], { click: refreshRuns })]);
    }
    if (!view.loaded) return h("p", { class: "muted" }, [T.loading]);
    if (!view.runs.length) return h("p", {}, [T.noRuns, " ", h("a", { href: "#configurar" }, [T.toConfigure])]);
    const s = view.state;
    const running = isRunning();
    const options = view.runs.map((r) =>
      h("option", { value: r.id, selected: r.id === view.selectedId, title: runLabel(r) }, [runLabelShort(r)]));
    return h("div", { class: "run-bar" }, [
      h("div", { class: "row" }, [
        h("select", { id: "run-select", "aria-label": T.runSelect }, options, { change: (e) => pick(e.target.value) }),
        h("span", { class: `status st-${s.status}` }, [statusLabel(s.status)]),
        view.conn === "reconnecting" ? h("span", { class: "conn", role: "status" }, [T.connRecon]) : null,
        running
          ? h("button", { type: "button", id: "btn-stop", class: "btn push", disabled: view.stopPending }, [view.stopPending ? T.stopping : T.stop], { click: stop })
          : null,
      ]),
      view.actionError ? h("p", { class: "alert", role: "alert" }, [view.actionError]) : null,
      s.error ? h("p", { class: "alert", role: "alert" }, [s.error]) : null,
    ]);
  }

  function buildKpis() {
    if (!view.selectedId) return h("p", { class: "muted" }, [T.noRunSelected]);
    const s = view.state;
    const hold = holderOf(s);
    const last = lastCommit(s);
    const kind = s.timeKind === "measured" ? T.measured : T.modelled;
    const holder = hold?.aggregator;
    const at = s.clients.indexOf(holder);
    const cells = [
      kpi(T.round, fmtRound(hold?.round, s.config?.rounds)),
      kpi(T.aggregator, at >= 0 ? legendNodes(s.clients)[at] : holder ?? T.dash),
      kpi(T.valAccShort, fmtPct(last?.val?.accuracy)),
    ];
    if (s.summary?.test) cells.push(kpi(T.testAccShort, fmtPct(s.summary.test.accuracy)));
    cells.push(kpi(T.traffic, fmtMiB(s.cumulative.bytes)), kpi(`${T.time} ${kind}`, fmtSeconds(s.cumulative.seconds)));
    // AV/MiB: accepted updates per MiB moved so far (the team's communication-efficiency metric).
    if (s.cumulative.bytes > 0 && s.updatesOk) cells.push(kpi(T.avPerMib, fmtNum((s.updatesOk * 1048576) / s.cumulative.bytes, 2)));
    const lost = lastStateLost(s);
    return h("div", {}, [
      h("dl", { class: "kpi-row" }, cells),
      lost ? h("p", { class: "notice", role: "status", title: T.stateLostNotice(lost.round, lost.to) }, [T.stateLostShort(lost.round)]) : null,
    ]);
  }

  function buildRelay(width) {
    if (!view.selectedId) return h("p", { class: "muted" }, [T.noRunSelected]);
    const s = view.state;
    return relayChart({ model: relayModel(s, s.config?.rounds), label: T.relay, width, left: 56 });
  }

  // Only the marks that happened in this run are explained.
  function buildLegend() {
    const s = view.state;
    const kinds = new Set(s.marks.map((m) => m.kind));
    const model = relayModel(s, s.config?.rounds);
    if (model.rounds.some((r) => r.skipped)) kinds.add("skipped");
    if (model.rounds.some((r) => r.handoffBytes > 0)) kinds.add("handoff");
    return h("ul", { class: "legend" }, relayLegendNodes(T.legend).filter((_, i) => kinds.has(LEGEND_KINDS[i])));
  }

  const METRICS = {
    accuracy: { points: (s) => curvePoints(s, "round"), yMode: "unit", yFormat: (v) => fmtPct(v, 0), valueFormat: (v) => fmtPct(v, 1) },
    f1: { points: (s) => valSeries(s).map((v) => ({ x: v.round, y: v.macro_f1 })), yMode: "unit", yFormat: (v) => fmtPct(v, 0), valueFormat: (v) => fmtPct(v, 1) },
    loss: { points: (s) => valSeries(s).map((v) => ({ x: v.round, y: v.loss })), valueFormat: (v) => fmtNum(v, 2) },
    seconds: { points: (s) => perRoundCost(s).map((c) => ({ x: c.round, y: c.seconds })), valueFormat: fmtSeconds },
    mib: { points: (s) => perRoundCost(s).map((c) => ({ x: c.round, y: c.mib })), valueFormat: (v) => `${fmtNum(v, 2)} MiB` },
  };

  function buildCurves(width) {
    const s = view.state;
    const { points, ...look } = METRICS[view.metric];
    const rounds = Math.max(s.config?.rounds ?? 0, latestRound(s), 1);
    return h("div", {}, [
      segmented("metric", T.metricLabel, Object.keys(METRICS).map((k) => [k, T.metric[k]]), view.metric, (k) => {
        view.metric = k;
        schedule();
      }),
      lineChart({
        series: [{ points: points(s) }], label: T.metric[view.metric], xRounds: rounds, width, height: 264,
        xName: (x) => `${T.round} ${fmtNum(x, 0)}`, ...look,
      }),
    ]);
  }

  // Adaptive score: one segment per weighted term, in the order of SCORE_TERMS.
  function termRects(terms, max) {
    let x = 0;
    return SCORE_TERMS.map((k, j) => {
      const w = (100 * (terms[k] ?? 0)) / max;
      const rect = h("rect", { x: x.toFixed(2), y: 0, width: Math.max(0, w).toFixed(2), height: 8, class: `term t${j}` });
      x += w;
      return rect;
    });
  }
  const termTitle = (terms) => SCORE_TERMS.map((k) => `${T.term[k]} ${fmtNum(terms[k] ?? 0, 2)}`).join(" · ");
  const termLegend = () => h("p", { class: "term-legend" }, SCORE_TERMS.map((k, j) => h("span", {}, [h("i", { class: `t${j}` }), T.term[k]])));

  // One line per node: who it is, its estimated cost in seconds, whether it holds the role, and its switch while the run is live.
  function buildNodes() {
    const s = view.state;
    const running = isRunning();
    const hold = holderOf(s);
    const legend = legendNodes(s.clients);
    const scores = new Map(scoreBars(s).map((b) => [b.id, b]));
    const max = Math.max(1e-12, ...[...scores.values()].map((b) => b.score));
    const rows = s.clients.map((id, i) => {
      const alive = s.alive[id] !== false;
      const busy = view.pending.has(id);
      const bar = scores.get(id);
      return h("li", { class: alive ? "node-row" : "node-row off" }, [
        legend[i],
        h("span", { class: "node-bar" }, [
          bar
            ? h("svg", { viewBox: "0 0 100 8", preserveAspectRatio: "none", class: `s${i % 8}`, "aria-hidden": "true" },
              bar.terms ? termRects(bar.terms, max) : [
                h("rect", { x: 0, y: 0, width: Math.max(1, (100 * bar.score) / max).toFixed(1), height: 8, class: hold?.aggregator === id ? "bar" : "bar dim" }),
              ])
            : null,
        ]),
        h("span", { class: "node-score", title: bar?.terms ? termTitle(bar.terms) : "" }, [bar ? (bar.higher ? fmtNum(bar.score, 2) : fmtSeconds(bar.score)) : ""]),
        h("span", { class: "node-state" }, [!alive ? T.nodeDown : hold?.aggregator === id ? T.holds : ""]),
        running
          ? h("button", { type: "button", id: `node-btn-${i}`, class: "btn small", disabled: busy }, [busy ? T.pending : alive ? T.disconnect : T.connect], { click: () => toggle(id) })
          : null,
      ]);
    });
    const dataRows = s.clients.map((id) => {
      const d = s.clientData?.[id] ?? { samples: 0, updates: 0, loss: null };
      return h("tr", {}, [h("td", {}, [id]), h("td", {}, [String(d.samples || "—")]),
        h("td", {}, [String(d.updates || 0)]), h("td", {}, [d.loss == null ? "—" : fmtNum(d.loss, 3)])]);
    });
    return h("div", {}, [
      h("h2", {}, [T.nodes, scores.size ? h("small", {}, [[...scores.values()][0].higher ? T.scoresHintPoints : T.scoresHint]) : null]),
      [...scores.values()].some((b) => b.terms) ? termLegend() : null,
      rows.length ? h("ul", { class: "nodes" }, rows) : h("p", { class: "muted" }, [T.noEvents]),
      hold?.reason ? h("p", { class: "hint" }, [hold.reason]) : null,
      h("button", { type: "button", class: "btn small", disabled: view.partitionLoading }, [view.partitionLoading ? "Calculando partición..." : "Ver contenido por clase"], { click: async () => {
        view.partitionLoading = true; schedule();
        try { view.partition = await client.partition({ dataset: s.config.dataset, alpha: s.config.alpha ?? 1, seed: s.config.seed ?? 11, clients: s.config.clients ?? s.clients.length, max_train: s.config.max_train ?? 12000 }); }
        catch { view.partition = { error: "No se pudo calcular la partición" }; }
        view.partitionLoading = false; schedule();
      }}),
      view.partition?.counts ? h("div", { class: "partition-live" }, [
        heatmap({ rowLabels: view.partition.counts.map((_, i) => `c${i + 1}`), colLabels: view.partition.counts[0].map((_, i) => `Clase ${i}`), matrix: view.partition.counts, label: "Contenido de las particiones" }),
        h("p", { class: "hint" }, [`Entropía media: ${Number(view.partition.mean_entropy ?? 0).toFixed(2)} · tamaños: ${(view.partition.sizes ?? []).join(" · ")}`]),
      ]) : view.partition?.error ? h("p", { class: "alert" }, [view.partition.error]) : null,
      h("h3", {}, ["Datos por cliente"]),
      h("div", { class: "client-partitions" }, s.clients.map((id, i) => {
        const d = s.clientData?.[id] ?? { samples: 0, updates: 0, loss: null };
        const pct = Math.min(100, Math.max(4, Number(d.samples || 0) / Math.max(1, ...s.clients.map((c) => Number(s.clientData?.[c]?.samples || 0))) * 100));
        return h("div", { class: "client-partition", style: `--delay:${i * 80}ms` }, [
          h("div", { class: "client-partition-head" }, [h("strong", {}, [id]), h("span", {}, [`${d.samples || 0} muestras`])]),
          h("div", { class: "client-partition-bar" }, [h("i", { style: `width:${pct}%` })]),
          h("small", {}, [`${d.updates || 0} actualizaciones · pérdida ${d.loss == null ? "—" : fmtNum(d.loss, 3)}`]),
        ]);
      })),
      /*
      dataRows.length ? h("table", { class: "data-table" }, [h("thead", {}, [h("tr", {}, [h("th", {}, ["Cliente"]), h("th", {}, ["Muestras"]), h("th", {}, ["Actualizaciones"]), h("th", {}, ["Pérdida"]])]), h("tbody", {}, dataRows)]) : h("p", { class: "muted" }, ["Sin datos de clientes todavía"]),
      */
    ]);
  }

  function buildLog() {
    const lines = visibleLog(view.state, view.onlyChanges).map((e) => {
      const { round, text } = eventShort(e);
      return h("li", { title: eventLine(e), class: eventStrong(e.type) ? "strong" : false }, [h("span", { class: "r" }, [round]), text]);
    });
    return h("div", {}, [
      h("div", { class: "panel-head" }, [
        h("h2", {}, [T.log]),
        segmented("log", T.log, [["changes", T.logChanges], ["all", T.logAll]], view.onlyChanges ? "changes" : "all", (k) => {
          view.onlyChanges = k === "changes";
          schedule();
        }),
      ]),
      lines.length ? h("div", { class: "log-scroll", tabindex: "0", role: "region", "aria-label": T.log }, [h("ol", { class: "log" }, lines)]) : h("p", { class: "muted" }, [T.noEvents]),
    ]);
  }

  // Each region re-renders only when its key changes. The focused control is put back afterwards.
  const regions = [
    {
      name: "head",
      key: () => JSON.stringify([view.runs.map((r) => [r.id, r.status]), view.loaded, view.loadError, view.selectedId, view.state.status, view.stopPending, view.conn, view.actionError]),
      build: buildHead,
    },
    { name: "kpis", key: () => `${view.version}`, build: buildKpis },
    { name: "relay", key: () => `${view.version}|${widthOf("relay")}`, build: () => buildRelay(widthOf("relay")) },
    { name: "legend", key: () => `${view.version}`, build: buildLegend },
    { name: "curves", key: () => `${view.version}|${view.metric}|${innerWidth("curves")}`, build: () => buildCurves(innerWidth("curves")) },
    {
      name: "nodes",
      key: () => JSON.stringify([view.version, isRunning(), [...view.pending], view.partition, view.partitionLoading]),
      build: buildNodes,
    },
    { name: "log", key: () => `${view.version}|${view.onlyChanges}`, build: buildLog },
  ].map((r) => ({ ...r, el: root.querySelector(`[data-region="${r.name}"]`), last: undefined }));

  function paint() {
    scheduled = false;
    const active = root.contains(document.activeElement) ? document.activeElement.id : "";
    for (const r of regions) {
      const k = r.key();
      if (k !== r.last) {
        r.last = k;
        mount(r.el, r.build());
      }
    }
    if (active) root.querySelector(`[id="${active}"]`)?.focus({ preventScroll: true });
  }

  function schedule() {
    if (scheduled) return;
    scheduled = true;
    requestAnimationFrame(paint);
  }

  const pollNow = () => {
    if (document.visibilityState === "visible") refreshRuns();
  };
  setInterval(pollNow, pollMs);
  document.addEventListener("visibilitychange", pollNow);
  window.addEventListener("resize", schedule);

  return {
    show() {
      schedule();
      refreshRuns();
    },
    openRun(id) {
      view.manual = true;
      view.wanted = id;
      schedule();
      refreshRuns();
    },
  };
}
