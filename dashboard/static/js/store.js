// Pure reducer: run events -> view state. No DOM, no mutation of inputs.
// Events are applied in seq order: duplicates are ignored, out-of-order ones wait in `pending`.

const MIB = 1024 * 1024;

const blankRound = (round) => ({
  round,
  attempt: 0,
  aggregator: null,
  previous: null,
  reason: "",
  scores: {},
  eligible: [],
  handoffs: [],
  committed: false,
  version: null,
  participants: [],
  val: null,
  bytes: null,
  seconds: null,
  cum: null,
  skipped: null,
});

export function initialState(runId = null, status = "idle") {
  return {
    runId,
    status,
    error: null,
    config: null,
    clients: [],
    clientData: {},
    modelBytes: 0,
    stateBytes: 0,
    timeKind: "modelled",
    rounds: {},
    marks: [],
    alive: {},
    log: [],
    cumulative: { bytes: 0, seconds: 0 },
    summary: null,
    lastSeq: 0,
    pending: {},
  };
}

export function latestRound(state) {
  return Object.keys(state.rounds).reduce((m, k) => Math.max(m, Number(k)), 0);
}

function patchRound(s, r, patch) {
  const cur = s.rounds[r] ?? blankRound(r);
  return { ...s, rounds: { ...s.rounds, [r]: { ...cur, ...patch(cur) } } };
}

function addMark(s, mark) {
  return { ...s, marks: [...s.marks, mark] };
}

const LOG_CAP = 200;
// Marks that make a round out of the ordinary: a commit of such a round is not a normal commit.
const ATTENTION = new Set(["failover", "state_lost", "lost", "skipped"]);

function attention(s, r) {
  return (s.rounds[r]?.attempt ?? 1) > 1 || s.marks.some((m) => m.round === r && ATTENTION.has(m.kind));
}

// What a log line needs beyond its type. Read from the event, before it is applied.
function logDetail(s, ev, r) {
  switch (ev.type) {
    case "round_committed":
      return { aggregator: ev.aggregator ?? null, accuracy: ev.val?.accuracy ?? null, version: ev.version ?? null, normal: !attention(s, r) };
    case "aggregator_selected":
      return { aggregator: ev.aggregator ?? null, reason: ev.reason ?? "", attempt: ev.attempt ?? 1 };
    case "handoff":
      return { source: ev.source ?? null, target: ev.target ?? null, bytes: ev.bytes ?? 0 };
    case "failover":
      return { failed: ev.failed ?? null, phase: ev.phase ?? null, attempt: ev.attempt ?? null };
    case "state_lost":
      return { round: r, from: ev.from_version ?? null, to: ev.to_version ?? null };
    case "round_skipped":
      return { reason: ev.reason ?? "" };
    case "run_finished":
      return { status: ev.status ?? null };
    case "run_error":
      return { message: ev.message ?? "" };
    default:
      return {};
  }
}

function fold(s, ev) {
  const r = Number.isInteger(ev.round) ? ev.round : latestRound(s);
  const base = {
    ...s,
    log: [
      ...s.log,
      {
        seq: ev.seq,
        t: ev.t,
        type: ev.type,
        round: Number.isInteger(ev.round) ? ev.round : undefined,
        client: ev.client ?? ev.failed,
        detail: logDetail(s, ev, r),
      },
    ],
  };
  switch (ev.type) {
    case "run_started": {
      const clients = (ev.clients ?? []).map((c) => c.id);
      return {
        ...base,
        status: "running",
        config: ev.config ?? null,
        clients,
        clientData: Object.fromEntries(clients.map((c) => [c, { samples: 0, updates: 0, loss: null }])),
        modelBytes: ev.model_bytes ?? 0,
        stateBytes: ev.state_bytes ?? 0,
        timeKind: ev.config?.runtime === "tcp" ? "measured" : "modelled",
        alive: Object.fromEntries(clients.map((c) => [c, true])),
      };
    }
    case "aggregator_selected":
      return patchRound(base, r, () => ({
        attempt: ev.attempt,
        aggregator: ev.aggregator,
        previous: ev.previous ?? null,
        reason: ev.reason ?? "",
        scores: ev.scores ?? {},
        terms: ev.terms ?? {},
        higherIsBetter: ev.higher_is_better === true,
        eligible: ev.eligible ?? [],
      }));
    case "handoff":
      return patchRound(base, r, (c) => ({
        handoffs: [...c.handoffs, { source: ev.source, target: ev.target, bytes: ev.bytes ?? 0, seconds: ev.seconds ?? 0 }],
      }));
    case "round_committed":
      return {
        ...patchRound(base, r, () => ({
          committed: true,
          version: ev.version ?? null,
          aggregator: ev.aggregator ?? null,
          participants: ev.participants ?? [],
          val: ev.val ?? null,
          bytes: ev.bytes ?? null,
          seconds: ev.seconds ?? null,
          cum: ev.cumulative ?? null,
          skipped: null,
        })),
        cumulative: ev.cumulative ?? base.cumulative,
        updatesOk: (base.updatesOk ?? 0) + (ev.participants?.length ?? 0),
      };
    case "client_update": {
      const id = ev.client;
      if (!id) return base;
      const old = base.clientData[id] ?? { samples: 0, updates: 0, loss: null };
      return { ...base, clientData: { ...base.clientData,
        [id]: { samples: Number(ev.n_samples ?? old.samples), updates: old.updates + 1, loss: ev.loss ?? old.loss } } };
    }
    case "client_down":
    case "client_up":
      return {
        ...addMark(base, { kind: ev.type === "client_down" ? "down" : "up", round: r, client: ev.client }),
        alive: { ...base.alive, [ev.client]: ev.type === "client_up" },
      };
    case "client_lost":
      return addMark(base, { kind: "lost", round: r, client: ev.client });
    case "failover":
      return addMark(base, { kind: "failover", round: r, client: ev.failed, attempt: ev.attempt });
    case "state_lost":
      return addMark(base, { kind: "state_lost", round: r, from: ev.from_version, to: ev.to_version });
    case "round_skipped": {
      const marked = addMark(base, { kind: "skipped", round: r, reason: ev.reason ?? "" });
      return patchRound(marked, r, () => ({ skipped: ev.reason ?? "" }));
    }
    case "run_finished":
      return { ...base, status: ev.status ?? "completed", summary: ev.summary ?? null };
    case "run_error":
      return { ...base, status: "error", error: ev.message ?? "" };
    default:
      return base;
  }
}

// Applies one event. Duplicates and malformed events return the same state.
export function applyEvent(state, ev) {
  if (!ev || typeof ev !== "object" || !Number.isInteger(ev.seq) || ev.seq <= state.lastSeq || state.pending[ev.seq]) {
    return state;
  }
  let s = { ...state, pending: { ...state.pending, [ev.seq]: ev } };
  for (;;) {
    const next = s.pending[s.lastSeq + 1];
    if (!next) return s;
    const pending = { ...s.pending };
    delete pending[next.seq];
    s = { ...fold({ ...s, pending }, next), lastSeq: next.seq };
  }
}

export function applyEvents(state, events) {
  return (events ?? []).reduce(applyEvent, state);
}

// ---- selectors (pure) ----

export function roundList(state) {
  return Object.values(state.rounds).sort((a, b) => a.round - b.round);
}

export function holderOf(state) {
  const r = latestRound(state);
  const rec = state.rounds[r];
  return rec ? { round: r, aggregator: rec.aggregator, reason: rec.reason } : null;
}

export function lastCommit(state) {
  return roundList(state).filter((c) => c.committed).pop() ?? null;
}

export function lanesOf(state) {
  const lanes = [...state.clients];
  for (const rec of roundList(state)) {
    if (rec.aggregator && !lanes.includes(rec.aggregator)) lanes.push(rec.aggregator);
  }
  return lanes;
}

// Relay chart input: one entry per round with its holder and the bytes handed off in it.
export function relayModel(state, total) {
  const rounds = roundList(state).map((rec) => ({
    round: rec.round,
    holder: rec.aggregator,
    handoffBytes: rec.handoffs.reduce((sum, h) => sum + h.bytes, 0),
    skipped: rec.skipped !== null,
  }));
  return {
    lanes: lanesOf(state),
    total: Math.max(Number.isInteger(total) ? total : 0, latestRound(state)),
    rounds,
    marks: state.marks,
  };
}

export function valSeries(state) {
  return roundList(state)
    .filter((c) => c.committed && c.val)
    .map((c) => ({ round: c.round, accuracy: c.val.accuracy, loss: c.val.loss, macro_f1: c.val.macro_f1 }));
}

// Per-round cost of committed rounds: seconds and MiB moved in that round.
export function perRoundCost(state) {
  return roundList(state)
    .filter((c) => c.committed && c.bytes && c.seconds)
    .map((c) => ({
      round: c.round,
      seconds: c.seconds.total,
      mib: (c.bytes.down + c.bytes.up + c.bytes.state + c.bytes.wasted) / MIB,
    }));
}

// Validation accuracy against x: 'round', 'mib' (accumulated) or 'seconds' (accumulated).
export function curvePoints(state, x) {
  return roundList(state)
    .filter((c) => c.committed && c.val && c.cum)
    .map((c) => ({
      x: x === "mib" ? c.cum.bytes / MIB : x === "seconds" ? c.cum.seconds : c.round,
      y: c.val.accuracy,
    }));
}

// Winner = lowest estimated cost in seconds, or highest adaptive score (points). `terms` holds the
// weighted parts of an adaptive score, for the stacked bar.
export function scoreBars(state) {
  const rec = state.rounds[latestRound(state)];
  const higher = rec?.higherIsBetter === true;
  const entries = Object.entries(rec?.scores ?? {}).filter(([, v]) => Number.isFinite(v));
  const best = entries.reduce((m, [, v]) => (higher ? Math.max(m, v) : Math.min(m, v)), higher ? -Infinity : Infinity);
  return entries.map(([id, score]) => ({ id, score, winner: score === best, higher, terms: rec?.terms?.[id] ?? null }));
}

// Drops the election lines that keep the holder of the line before: nothing changed.
function withoutRepeats(rows) {
  let holder = null;
  return rows.filter((e) => {
    if (e.type !== "aggregator_selected") return true;
    const same = e.detail?.aggregator !== undefined && e.detail.aggregator === holder;
    holder = e.detail?.aggregator ?? holder;
    return !same;
  });
}

// Log lines, newest first, at most LOG_CAP. 'Solo cambios' drops client updates and normal commits.
export function visibleLog(state, onlyChanges = false) {
  const rows = onlyChanges
    ? withoutRepeats(state.log.filter((e) => e.type !== "client_update" && !(e.type === "round_committed" && e.detail?.normal === true)))
    : state.log;
  return rows.slice(-LOG_CAP).reverse();
}

// The latest state_lost mark (round and versions), or null.
export function lastStateLost(state) {
  for (let i = state.marks.length - 1; i >= 0; i--) {
    if (state.marks[i].kind === "state_lost") return state.marks[i];
  }
  return null;
}

// Which run the live view shows after a poll. An explicit request wins. A run the user picked stays, and so does
// a running run. Otherwise the first running run is attached, else the current run, else the newest.
export function pickRunId({ runs = [], selectedId = null, manual = false, wanted = null } = {}) {
  if (wanted) return wanted;
  const current = runs.find((r) => r.id === selectedId);
  if (current && (manual || current.status === "running")) return current.id;
  const running = runs.find((r) => r.status === "running");
  if (running) return running.id;
  if (current) return current.id;
  return runs[0]?.id ?? null;
}
