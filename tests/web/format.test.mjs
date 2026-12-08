import { test } from "node:test";
import assert from "node:assert/strict";
import {
  fmtNum, fmtPct, fmtMiB, fmtMiBShort, fmtSeconds, fmtMeanStd, fmtRound, eventLine, eventFlag, eventStrong,
  statusLabel, runLabel, runTime,
} from "../../dashboard/static/js/format.js";
import { T } from "../../dashboard/static/js/i18n.js";

test("numbers use a decimal comma and a dash when missing", () => {
  assert.equal(fmtNum(0.5, 3), "0,500");
  assert.equal(fmtNum(NaN), "—");
  assert.equal(fmtNum(null), "—");
  assert.equal(fmtNum(Infinity), "—");
});

test("percent, MiB and seconds", () => {
  assert.equal(fmtPct(0.5), "50,0 %");
  assert.equal(fmtPct(undefined), "—");
  assert.equal(fmtMiB(1048576), "1,00 MiB");
  assert.equal(fmtMiB(NaN), "—");
  assert.equal(fmtSeconds(12.34), "12,3 s");
  assert.equal(fmtSeconds(NaN), "—");
});

test("short MiB for printed handoff labels", () => {
  assert.equal(fmtMiBShort(1048576), "1,0 MiB");
  assert.equal(fmtMiBShort(12 * 1048576), "12 MiB");
  assert.equal(fmtMiBShort(NaN), "—");
});

test("mean ± std, with n-less single values when std is missing", () => {
  assert.equal(fmtMeanStd(0.8, 0.02), "0,800 ± 0,020");
  assert.equal(fmtMeanStd(0.8, NaN), "0,800");
  assert.equal(fmtMeanStd(NaN, 0.1), "—");
});

test("round labels", () => {
  assert.equal(fmtRound(3, 10), "3 / 10");
  assert.equal(fmtRound(3, 0), "3");
  assert.equal(fmtRound(NaN, 10), "—");
});

test("event lines are Spanish and tolerate unknown types", () => {
  assert.equal(eventLine({ type: "failover", round: 2, client: "c2" }), "Fallo del agregador · Ronda 2 · c2");
  assert.equal(eventLine({ type: "run_finished" }), "Fin");
  assert.equal(eventLine({ type: "unknown_kind" }), "unknown_kind");
});

test("log lines carry the detail that matters", () => {
  assert.equal(
    eventLine({ type: "round_committed", round: 3, detail: { aggregator: "c3", accuracy: 0.7 } }),
    "Ronda confirmada · Ronda 3 · agregador c3 · exactitud de validación 70,0 %",
  );
  assert.equal(
    eventLine({ type: "aggregator_selected", round: 2, detail: { aggregator: "c2", reason: "Menor costo", attempt: 1 } }),
    "Agregador elegido · Ronda 2 · c2 · motivo: Menor costo",
  );
  assert.equal(
    eventLine({ type: "handoff", round: 2, detail: { source: "c1", target: "c2", bytes: 104857.6 } }),
    "Traspaso · Ronda 2 · c1 → c2 · 0,10 MiB",
  );
  assert.equal(
    eventLine({ type: "failover", round: 2, client: "c2", detail: { phase: "aggregate", attempt: 1 } }),
    "Fallo del agregador · Ronda 2 · c2 · fase: agregación · intento 1",
  );
  assert.equal(
    eventLine({ type: "state_lost", detail: { round: 4, from: 3, to: 2 } }),
    "Estado perdido · Ronda 4 · de la versión 3 a la versión 2",
  );
});

test("failures, disconnections and lost state get a letter mark and strong text", () => {
  assert.equal(eventFlag("failover"), "F");
  assert.equal(eventFlag("client_down"), "D");
  assert.equal(eventFlag("state_lost"), "E");
  assert.equal(eventFlag("client_update"), null);
  assert.equal(eventStrong("state_lost"), true);
  assert.equal(eventStrong("failover"), true);
  assert.equal(eventStrong("client_update"), false);
});

test("statuses are translated and never shown raw", () => {
  assert.equal(statusLabel("interrupted"), "Interrumpida");
  assert.equal(statusLabel("completed"), "Completada");
  assert.equal(statusLabel("weird"), "Estado desconocido");
  assert.equal(statusLabel("constructor"), "Estado desconocido");
});

test("run labels name the setup, the status and the time from the id", () => {
  const run = {
    id: "run_20261201_093045_ab12cd34ef",
    status: "completed",
    config: { dataset: "har", paradigm: "semifl", method: "fedadam", policy: "hysteresis", alpha: 0.5, seed: 11, runtime: "sim" },
  };
  assert.equal(runLabel(run), "HAR · Semidescentralizado · FedAdam · HR · α 0,5 · semilla 11 · Completada · 01/12/2026 09:30");
  assert.equal(
    runLabel({ id: "x", status: "interrupted", config: { dataset: "synthetic", paradigm: "traditional", seed: 22 } }),
    "Sintético · Tradicional · semilla 22 · Interrumpida",
  );
});

test("run times come from the id only when it has a valid one", () => {
  assert.equal(runTime("run_20261201_093045_ab"), "01/12/2026 09:30");
  assert.equal(runTime("run_20261301_093045_ab"), null);
  assert.equal(runTime("nightly"), null);
});

test("the HR policy has its Spanish display name and short label", () => {
  assert.equal(T.option.hysteresis, "HR (histéresis con relevo)");
  assert.equal(T.shortPolicy.hysteresis, "HR");
  assert.equal(T.shortVariant.hysteresis, "HR");
  assert.equal(T.scoresHint, "coste estimado en segundos (menor es mejor)");
});

test("the state-lost notice names the round and the version", () => {
  assert.equal(
    T.stateLostNotice(4, 2),
    "Estado del optimizador perdido en la ronda 4: el modelo continuó desde la versión 2 con momentos reiniciados.",
  );
});
