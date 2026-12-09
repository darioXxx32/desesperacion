"""Aggregator-selection policies: round_robin, lottery and hysteresis. Contract: contracts/semifl.md.

Every policy chooses only from ctx.eligible; an empty set raises ValueError. Policy objects keep their own state.
HR ("histéresis con relevo") is our proposal: keep the current aggregator while its estimated cost stays
within a margin, relay the role after a turn limit, and cool down a node that fails or goes down in the role.
"""
from __future__ import annotations

from collections import defaultdict
from math import isfinite
from statistics import median

import numpy as np

from semifl.types import Decision, Policy, RunConfig, SelectionContext

DEFAULT_MBPS = 10.0
DEFAULT_AGG_SECONDS = 0.05


def make_policy(config: RunConfig) -> Policy:
    if config.policy == "round_robin":
        return RoundRobin()
    if config.policy == "lottery":
        return Lottery(config.seed)
    if config.policy == "adaptive":
        return Adaptive()
    if config.policy == "hysteresis":
        return Hysteresis(config.hr_margin, config.hr_max_turns, config.hr_cooldown)
    raise ValueError(f"unknown policy: {config.policy!r}")


def _eligible(ctx: SelectionContext) -> list[str]:
    if not ctx.eligible:
        raise ValueError("no eligible client to choose from")
    return sorted(ctx.eligible)


def _ewma(old: float | None, new: float) -> float:
    return new if old is None else 0.5 * new + 0.5 * old


def _number(value: float) -> str:
    """Short number with a decimal comma, as used in Spanish."""
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return text.replace(".", ",")


class RoundRobin:
    """Next eligible id in the cyclic order c1..cK after the last choice. First choice: c1."""
    name = "round_robin"

    def __init__(self) -> None:
        self._pos = -1  # cycle position of the last choice

    def select(self, ctx: SelectionContext) -> Decision:
        eligible = set(_eligible(ctx))
        k = ctx.n_clients
        for step in range(k):
            pos = (self._pos + 1 + step) % k
            cid = f"c{pos + 1}"
            if cid in eligible:
                self._pos = pos
                return Decision(cid, {}, f"Elegido {cid} por turno: siguiente disponible en el orden c1..c{k}.")
        raise ValueError(f"no eligible client in c1..c{k}")

    def observe(self, aggregator: str, ok: bool) -> None:
        """Round robin keeps no reliability or queue state."""

    def observe_alive(self, client_id: str, alive: bool) -> None:
        """Round robin keeps no reliability or queue state."""


class Lottery:
    """Uniform over the eligible clients: one draw per call from its own generator."""
    name = "lottery"

    def __init__(self, seed: int) -> None:
        self._rng = np.random.default_rng([seed, 7919])

    def select(self, ctx: SelectionContext) -> Decision:
        pool = _eligible(ctx)
        cid = pool[int(self._rng.integers(len(pool)))]
        return Decision(cid, {}, f"Elegido {cid} por sorteo uniforme entre {len(pool)} disponibles.")

    def observe(self, aggregator: str, ok: bool) -> None:
        """A lottery does not learn."""

    def observe_alive(self, client_id: str, alive: bool) -> None:
        """A lottery does not learn."""


class Hysteresis:
    """HR: keep within a cost margin, relay after the turn limit, cool down failed holders."""
    name = "hysteresis"

    def __init__(self, margin: float = 0.25, max_turns: int = 3, cooldown: int = 2) -> None:
        self.margin = margin
        self.max_turns = max_turns
        self.cooldown = cooldown
        self._bw: dict[str, float] = {}   # EWMA of telemetry bandwidth, Mbps
        self._agg: dict[str, float] = {}  # EWMA of telemetry agg_seconds
        self._turns = 0                   # successful turns of the counted holder
        self._counted: str | None = None  # node those turns belong to
        self._cooldowns: dict[str, int] = defaultdict(int)

    def select(self, ctx: SelectionContext) -> Decision:
        eligible = _eligible(ctx)
        if any(not t.bandwidth_mbps > 0 or not t.agg_seconds >= 0 for t in ctx.telemetry.values()):
            raise ValueError("telemetry needs bandwidth_mbps > 0 and agg_seconds >= 0")
        for cid, t in ctx.telemetry.items():
            self._bw[cid] = _ewma(self._bw.get(cid), t.bandwidth_mbps)
            self._agg[cid] = _ewma(self._agg.get(cid), t.agg_seconds)

        excluded = [cid for cid in eligible if self._cooldowns[cid] > 0]
        candidates = [cid for cid in eligible if self._cooldowns[cid] <= 0]
        fallback = not candidates
        if fallback:
            candidates = eligible
        for cid in list(self._cooldowns):  # R = 2 excludes a node from exactly the next two selections
            if self._cooldowns[cid] > 0:
                self._cooldowns[cid] -= 1

        bw_default = median(self._bw.values()) if self._bw else DEFAULT_MBPS
        agg_default = median(self._agg.values()) if self._agg else DEFAULT_AGG_SECONDS
        k_e = len(eligible)
        costs: dict[str, float] = {}
        for cid in eligible:
            bw = self._bw.get(cid, bw_default)
            agg = self._agg.get(cid, agg_default)
            moved = 0 if cid == ctx.previous else ctx.state_bytes
            costs[cid] = (2 * (k_e - 1) * ctx.model_bytes + moved) * 8 / (bw * 1e6) + agg

        holder = ctx.previous
        turns = self._turns if self._counted == holder else 0
        best = min(candidates, key=lambda cid: (costs[cid], cid))
        holder_in = holder is not None and holder in candidates
        if holder_in and turns < self.max_turns and costs[holder] <= (1 + self.margin) * costs[best]:
            chosen = holder
            reason = (f"Mantiene {holder}: su costo no supera al mejor en más de {_number(100 * self.margin)} % "
                      f"(turno {turns + 1} de {self.max_turns}).")
        elif holder_in and turns >= self.max_turns and len(candidates) > 1:
            pool = [cid for cid in candidates if cid != holder]
            chosen = min(pool, key=lambda cid: (costs[cid], cid))
            reason = (f"Relevo: {holder} llegó al límite de {self.max_turns} turnos; "
                      f"elige {chosen} por menor costo.")
        else:
            chosen = best
            cooled = excluded and (fallback or any(costs[cid] < costs[chosen] for cid in excluded))
            if cooled and fallback:
                reason = (f"Enfriamiento: todos los elegibles están en espera; "
                          f"elige {chosen} por menor costo ({_number(costs[chosen])} s).")
            elif cooled:
                blocked = min(excluded, key=lambda cid: (costs[cid], cid))
                reason = (f"Enfriamiento: {blocked} sigue en espera; "
                          f"elige {chosen} por menor costo ({_number(costs[chosen])} s).")
            else:
                reason = f"Elegido {chosen} por menor costo ({_number(costs[chosen])} s)."
        return Decision(chosen, {cid: costs[cid] for cid in candidates}, reason)

    def observe(self, aggregator: str, ok: bool) -> None:
        if ok:
            if aggregator == self._counted:
                self._turns += 1
            else:
                self._counted = aggregator
                self._turns = 1
        else:
            self._cooldowns[aggregator] = self.cooldown
            self._turns = 0

    def observe_alive(self, client_id: str, alive: bool) -> None:
        if not alive and client_id == self._counted:
            self._cooldowns[client_id] = self.cooldown
            self._turns = 0


# Weights of the team's adaptive score (AggregatorSelector): they sum to one.
SCORE_WEIGHTS = {"cpu_free": 0.30, "ram_free": 0.20, "network": 0.25, "reliability": 0.15, "fairness": 0.10}


class Adaptive:
    """Adaptive score: the eligible client with the most free resources, best link and record wins.

    score = 0.30 (1 - cpu/100) + 0.20 (1 - ram/100) + 0.25 / (1 + latency_ms/100)
            + 0.15 reliability + 0.10 / (1 + times selected)

    reliability is the share of this client's turns as aggregator that ended in a commit (1 before
    its first turn). A client without CPU, RAM and latency measurements cannot be scored and is
    skipped; if nobody can be scored yet, the least selected client is chosen.
    """
    name = "adaptive"

    def __init__(self, weights: dict[str, float] | None = None) -> None:
        self.weights = dict(SCORE_WEIGHTS if weights is None else weights)
        if set(self.weights) != set(SCORE_WEIGHTS) or any(not isfinite(w) or w < 0 for w in self.weights.values()) \
                or abs(sum(self.weights.values()) - 1.0) > 1e-9:
            raise ValueError("score weights must be nonnegative and sum to one")
        self._picks: dict[str, int] = {}
        self._tries: dict[str, int] = {}
        self._oks: dict[str, int] = {}

    def reliability(self, cid: str) -> float:
        tries = self._tries.get(cid, 0)
        return self._oks.get(cid, 0) / tries if tries else 1.0

    def score_terms(self, cid: str, res) -> dict[str, float]:
        if res is None or res.cpu is None or res.ram is None:
            raise ValueError("no resource measurement")
        cpu, ram, lat = float(res.cpu), float(res.ram), float(res.latency_ms)
        if not all(isfinite(v) for v in (cpu, ram, lat)) or not (0 <= cpu <= 100 and 0 <= ram <= 100 and lat >= 0):
            raise ValueError("resource measurement out of range")
        factors = {"cpu_free": 1 - cpu / 100, "ram_free": 1 - ram / 100, "network": 1 / (1 + lat / 100),
                    "reliability": self.reliability(cid), "fairness": 1 / (1 + self._picks.get(cid, 0))}
        return {name: self.weights[name] * factors[name] for name in SCORE_WEIGHTS}

    def select(self, ctx: SelectionContext) -> Decision:
        eligible = _eligible(ctx)
        terms: dict[str, dict[str, float]] = {}
        for cid in eligible:
            try:
                terms[cid] = self.score_terms(cid, ctx.resources.get(cid))
            except (ValueError, TypeError):
                continue
        if terms:
            totals = {cid: sum(t.values()) for cid, t in terms.items()}
            chosen = max(sorted(totals), key=lambda cid: totals[cid])
            parts = terms[chosen]
            reason = (f"Mayor puntaje: {chosen} con {_number(totals[chosen])} "
                      f"(CPU {_number(parts['cpu_free'])}, RAM {_number(parts['ram_free'])}, "
                      f"red {_number(parts['network'])}, fiabilidad {_number(parts['reliability'])}, "
                      f"equidad {_number(parts['fairness'])}).")
        else:
            totals = {}
            chosen = min(eligible, key=lambda cid: (self._picks.get(cid, 0), int(cid[1:])))
            reason = f"Sin mediciones de recursos todavía: elige al menos usado, {chosen}."
        self._picks[chosen] = self._picks.get(chosen, 0) + 1
        return Decision(aggregator=chosen, scores={c: round(v, 6) for c, v in totals.items()}, reason=reason,
                        terms={c: {k: round(v, 6) for k, v in t.items()} for c, t in terms.items()},
                        higher_is_better=True)

    def observe(self, aggregator: str, ok: bool) -> None:
        self._tries[aggregator] = self._tries.get(aggregator, 0) + 1
        if ok:
            self._oks[aggregator] = self._oks.get(aggregator, 0) + 1

    def observe_alive(self, client_id: str, alive: bool) -> None:
        """Reliability counts turns as aggregator only."""
