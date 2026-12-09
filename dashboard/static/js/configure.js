// Configurar: presets, the fields that define an experiment, and folded blocks for the other settings, the faults,
// the sweep and the partition preview. A sticky bar holds the main action and its validation message.
import { T } from "./i18n.js";
import { api, ApiError } from "./api.js";
import { h, mount } from "./dom.js";
import { FIELDS, PRESETS, SWEEP_SEEDS, applies, validateConfig, payloadFor, faultTargets } from "./schema.js";
import { expandSweep, sweepCount, sweepStatus } from "./sweep.js";
import { heatmap } from "./charts.js";
import { fmtNum, numLabel } from "./format.js";
import { fold } from "./widgets.js";

// The fields that define an experiment are always in view; the rest are under "Más ajustes".
const MAIN = ["dataset", "alpha", "paradigm", "policy", "method", "seed", "rounds", "runtime"];

// Form fields that a sweep dimension follows: a sweep value equal to the field's last value moves with the field.
const SWEEP_DIM = { dataset: "datasets", seed: "seeds", paradigm: "paradigms", alpha: "alphas", method: "methods", policy: "policies" };

const toggled = (arr, v, on) => (on ? (arr.includes(v) ? arr : [...arr, v]) : arr.filter((x) => x !== v));

export function mountConfigure(root, { options, navigate, client = api }) {
  const defaults = { ...(options.defaults ?? {}), faults: [] };
  let cfg = { ...defaults, faults: [] };
  let sel = {};
  let synced = {};
  let attempted = false;
  let submitting = false;
  let serverError = null;
  let queued = [];
  let sweepErr = false;
  let part = { loading: false, data: null, error: null };
  let pendingFocus = null;
  const open = { more: false, faults: false, sweep: false, part: false };

  const available = (v) => options.available?.[v] !== false;
  const label = (v) => T.option[v] ?? v;
  const errorsNow = () => (attempted ? validateConfig(payloadFor(cfg, defaults), options) : {});
  const invalid = (p) => Object.keys(validateConfig(p, options)).length > 0;
  const sweepPayloads = () => expandSweep(sel, cfg).map((c) => payloadFor(c, defaults));

  // The sweep starts from the single configuration: one value in each dimension.
  function resetSweep() {
    sel = {
      datasets: [cfg.dataset],
      seeds: [cfg.seed],
      paradigms: [cfg.paradigm],
      alphas: [cfg.alpha],
      methods: [cfg.method],
      policies: [cfg.policy],
    };
    synced = Object.fromEntries(Object.keys(SWEEP_DIM).map((k) => [k, cfg[k]]));
  }

  function followSweep(key, value) {
    const dim = SWEEP_DIM[key];
    if (!dim) return;
    const from = synced[key];
    synced[key] = value;
    if (from === value) return;
    sel[dim] = [...new Set(sel[dim].map((v) => (v === from ? value : v)))];
  }

  function render() {
    const tree = h("div", { class: "configure" }, [
      h("div", { class: "presets", role: "group", "aria-label": T.presets }, [
        h("span", { class: "presets-label" }, [T.presets]),
        ...PRESETS.map((p) => h("button", { type: "button", class: "btn small", id: `preset-${p.id}`, title: T.presetTip[p.id] }, [T.preset[p.id]], {
          click: () => { pendingFocus = `preset-${p.id}`; applyPreset(p); },
        })),
      ]),
      formNode(),
      stickyNode(),
    ]);
    mount(root, tree);
    if (cfg.runtime === "tcp") refreshHub();
    if (pendingFocus) {
      document.getElementById(pendingFocus)?.focus();
      pendingFocus = null;
    }
  }

  function applyPreset(p) {
    cfg = { ...defaults, ...p.values, faults: (p.values.faults ?? []).map((f) => ({ ...f })) };
    resetSweep();
    serverError = null;
    queued = [];
    sweepErr = false;
    render();
  }

  let hubText = "";
  async function refreshHub() {
    let text;
    try {
      const hub = await client.hub();
      text = !hub?.enabled ? T.hubOff : hub.connected.length ? T.hubSome(hub.connected) : T.hubNone;
    } catch {
      return;
    }
    hubText = text;
    const note = document.getElementById("hub-note");
    if (note) note.textContent = text;
  }

  function unavailableNote() {
    const missing = (options.datasets ?? []).filter((v) => !available(v));
    if (!missing.length) return null;
    return h("div", { class: "note" }, [
      T.unavailable,
      ...missing.map((v) => h("p", {}, [h("code", {}, [`python experiments/prepare_data.py --dataset ${v}`])])),
    ]);
  }

  function fieldNode(f, errors) {
    const id = `f-${f.key}`;
    const err = errors[f.key];
    const attrs = {
      id,
      name: f.key,
      "aria-invalid": err ? "true" : null,
      "aria-describedby": err ? `e-${f.key}` : null,
    };
    let control;
    if (f.kind === "select") {
      const items = (options[f.options] ?? []).map((v) => {
        const off = f.key === "dataset" && !available(v);
        return h("option", { value: v, selected: cfg[f.key] === v, disabled: off }, [off ? `${label(v)} · ${T.notAvailable}` : label(v)]);
      });
      control = h("select", attrs, items, {
        change: (e) => {
          cfg[f.key] = e.target.value;
          followSweep(f.key, cfg[f.key]);
          pendingFocus = id;
          render();
        },
      });
    } else {
      const v = cfg[f.key];
      const step = String(f.step ?? (f.kind === "int" ? 1 : "any"));
      control = h("input", { ...attrs, type: "number", step, value: typeof v === "number" && !Number.isNaN(v) ? String(v) : "" }, [], {
        input: (e) => {
          cfg[f.key] = e.target.value === "" ? NaN : Number(e.target.value);
        },
        change: () => {
          followSweep(f.key, cfg[f.key]);
          pendingFocus = id;
          render();
        },
      });
    }
    return h("div", { class: "field" }, [
      h("label", { for: id }, [T.field[f.key]]),
      control,
      err ? h("p", { class: "err", id: `e-${f.key}` }, [T[err]]) : null,
      f.key === "dataset" ? unavailableNote() : null,
      f.key === "runtime" && cfg.runtime === "tcp" ? h("div", { class: "note", id: "hub-note" }, [hubText]) : null,
    ]);
  }

  function fieldsNode(keys, errors) {
    const fields = keys.map((k) => FIELDS.find((f) => f.key === k)).filter((f) => applies(f, cfg));
    return h("div", { class: "field-grid" }, fields.map((f) => fieldNode(f, errors)));
  }

  const folded = (key, title, note, children) =>
    fold(`fold-${key}`, title, note, open[key], (on) => {
      open[key] = on;
      if (key === "part" && on && !part.data && !part.loading && !part.error) previewPartition();
    }, children);

  function choice(values, current, onChange, labelOf) {
    return h(
      "select",
      {},
      values.map((v) => h("option", { value: v, selected: v === current }, [labelOf(v)])),
      { change: (e) => onChange(e.target.value) },
    );
  }

  function faultsNode(errors) {
    const targets = faultTargets(cfg);
    const rows = cfg.faults.map((fault, i) =>
      h("div", { class: "fault-row" }, [
        h("label", {}, [T.faultRound, " ", h("input", { type: "number", min: "1", step: "1", value: String(fault.round ?? "") }, [], {
          input: (e) => {
            fault.round = Number(e.target.value);
          },
        })]),
        h("label", {}, [T.faultClient, " ", choice(targets, fault.client, (v) => { fault.client = v; }, (v) => v)]),
        h("label", {}, [T.faultAction, " ", choice(["down", "up"], fault.action, (v) => { fault.action = v; }, (v) => (v === "down" ? T.down : T.up))]),
        h("label", {}, [T.faultPhase, " ", choice(["start", "aggregate"], fault.phase, (v) => { fault.phase = v; }, (v) => (v === "start" ? T.start : T.aggregate))]),
        h("button", { type: "button", class: "btn" }, [T.removeFault], {
          click: () => {
            cfg.faults = cfg.faults.filter((_, j) => j !== i);
            render();
          },
        }),
        errors[`fault${i}`] ? h("p", { class: "err" }, [T.errFault]) : null,
      ]),
    );
    return folded("faults", T.groupFaults, cfg.faults.length ? String(cfg.faults.length) : T.faultNone, [
      ...rows,
      h("button", { type: "button", class: "btn small", id: "btn-add-fault" }, [T.addFault], {
        click: () => {
          cfg.faults = [...cfg.faults, { round: 1, client: "aggregator", action: "down", phase: "start" }];
          pendingFocus = "btn-add-fault";
          render();
        },
      }),
    ]);
  }

  function formNode() {
    const errors = errorsNow();
    const more = FIELDS.map((f) => f.key).filter((k) => !MAIN.includes(k));
    return h(
      "form",
      { class: "config", novalidate: true },
      [
        serverError ? h("p", { class: "alert", role: "alert" }, [serverError]) : null,
        queued.length
          ? h("p", { class: "ok", role: "status" }, [
            T.queued(queued),
            " ",
            h("button", { type: "button", class: "btn", id: "btn-open-run" }, [T.openRun], { click: () => navigate(queued[0]) }),
          ])
          : null,
        h("section", { class: "panel" }, [fieldsNode(MAIN, errors)]),
        h("section", { class: "panel folds" }, [
          folded("more", T.moreSettings, null, [fieldsNode(more, errors)]),
          cfg.paradigm !== "traditional" ? faultsNode(errors) : null,
          sweepNode(),
          cfg.paradigm !== "traditional" ? partitionNode() : null,
        ]),
      ],
      { submit: (e) => { e.preventDefault(); submitSweep(); } },
    );
  }

  async function submitSweep() {
    attempted = true;
    const payloads = sweepPayloads();
    if (!payloads.length || payloads.some(invalid)) {
      sweepErr = true;
      // A folded field with an error is shown.
      const bad = Object.keys(validateConfig(payloadFor(cfg, defaults), options));
      if (bad.some((k) => !MAIN.includes(k) && !k.startsWith("fault"))) open.more = true;
      if (bad.some((k) => k.startsWith("fault"))) open.faults = true;
      pendingFocus = "btn-start";
      render();
      return;
    }
    sweepErr = false;
    await send(payloads);
  }

  // Queues the runs, then shows the live view that follows the first of them.
  async function send(payloads) {
    submitting = true;
    serverError = null;
    queued = [];
    render();
    try {
      const res = await client.submit(payloads);
      queued = Array.isArray(res?.ids) ? res.ids : [];
    } catch (e) {
      serverError = e instanceof ApiError && e.status === 400 ? e.message : T.errServer;
    } finally {
      submitting = false;
      render();
    }
    if (queued.length) navigate(queued[0]);
  }

  function sweepNode() {
    const count = sweepCount(sel);
    const box = (key, legend, values, labelOf) =>
      h("fieldset", {}, [
        h("legend", {}, [legend]),
        ...values.map((v, i) => {
          const id = `sw-${key}-${i}`;
          const off = key === "datasets" && !available(v);
          return h("label", { class: "check" }, [
            h("input", { id, type: "checkbox", value: String(v), checked: sel[key].includes(v), disabled: off }, [], {
              change: (e) => {
                sel[key] = toggled(sel[key], v, e.target.checked);
                pendingFocus = id;
                render();
              },
            }),
            `${labelOf(v)}${off ? ` · ${T.notAvailable}` : ""}`,
          ]);
        }),
      ]);
    return folded("sweep", T.sweepTitle, count > 1 ? T.sweepCount(count) : T.sweepOff, [
      h("div", { class: "sweep-grid" }, [
        box("datasets", T.sweep.datasets, options.datasets ?? [], label),
        box("alphas", T.sweep.alphas, options.alphas ?? [], numLabel),
        box("methods", T.sweep.methods, options.methods ?? [], label),
        box("paradigms", T.sweep.paradigms, options.paradigms ?? [], label),
        box("policies", T.sweep.policies, options.policies ?? [], label),
        box("seeds", T.sweep.seeds, SWEEP_SEEDS, String),
      ]),
    ]);
  }

  // The main action, always in view: how many runs it queues and whether the form can be sent.
  function stickyNode() {
    const count = sweepCount(sel);
    const status = sweepStatus(count);
    const mismatch = (attempted || sweepErr) && status === "ok" && sweepPayloads().some(invalid);
    const msg = status === "too-many" ? T.sweepTooMany : status === "empty" ? T.sweepEmpty : mismatch ? T.errSummary : count > 1 ? T.sweepCount(count) : "";
    const bad = status !== "ok" || mismatch;
    return h("div", { class: "sticky-bar" }, [
      h("p", { class: bad ? "alert" : "count", role: "status" }, [msg]),
      h(
        "button",
        { type: "button", id: "btn-start", class: "btn primary", disabled: status !== "ok" || submitting },
        [submitting ? T.pending : count > 1 ? `${T.startRuns} (${count})` : T.startRuns],
        { click: submitSweep },
      ),
    ]);
  }

  async function previewPartition() {
    part = { loading: true, data: null, error: null };
    render();
    try {
      const p = payloadFor(cfg, defaults);
      const data = await client.partition({ dataset: p.dataset, alpha: p.alpha, seed: p.seed, clients: p.clients, max_train: p.max_train });
      part = { loading: false, data, error: null };
    } catch (e) {
      part = { loading: false, data: null, error: e instanceof ApiError && e.status === 400 ? e.message : T.errServer };
    }
    render();
  }

  function partitionNode() {
    const d = part.data;
    let body = null;
    if (part.loading) body = h("p", { class: "muted" }, [T.loading]);
    else if (part.error) body = h("p", { class: "alert", role: "alert" }, [part.error]);
    else if (d && Array.isArray(d.counts) && d.counts.length) {
      body = h("div", {}, [
        heatmap({
          rowLabels: d.counts.map((_, i) => `c${i + 1}`),
          colLabels: (d.counts[0] ?? []).map((_, j) => String(j)),
          matrix: d.counts,
          label: T.partition,
        }),
        h("dl", { class: "kpis-list" }, [
          h("dt", {}, [T.partitionEntropy]), h("dd", {}, [fmtNum(d.mean_entropy, 2)]),
          h("dt", {}, [T.partitionMissing]), h("dd", {}, [String(d.missing ?? T.dash)]),
          h("dt", {}, [T.partitionSizeCv]), h("dd", {}, [fmtNum(d.size_cv, 2)]),
          h("dt", {}, [T.partitionSizes]), h("dd", {}, [(d.sizes ?? []).join(" · ")]),
        ]),
      ]);
    }
    return folded("part", T.partition, null, [
      body,
      h("button", { type: "button", class: "btn small", id: "btn-partition", disabled: part.loading }, [T.partitionBtn], {
        click: () => { pendingFocus = "btn-partition"; previewPartition(); },
      }),
    ]);
  }

  resetSweep();
  render();
  return {};
}
