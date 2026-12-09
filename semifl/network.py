"""Modelled network and compute time of the sim runtime (implements Timing).

Deterministic for a seed. Bandwidth is a log AR(1) path per client, computed from the seed alone,
so the value for (client, round) does not depend on the order of the calls.
"""
from __future__ import annotations

import hashlib
import math

import numpy as np

from semifl.types import SERVER_ID, Resources, Telemetry

BASE_MBPS = (20.0, 10.0, 5.0, 2.0)
SPEEDS = (1.5, 1.0, 0.7, 0.5)
SERVER_MBPS = 100.0
SERVER_SPEED = 4.0
RHO = 0.8
SIGMA = 0.25
LATENCY_S = 0.02
TRAIN_S_PER_SAMPLE_EPOCH = 4e-4
AGG_S_PER_BYTE_UPDATE = 2e-9
AGG_OVERHEAD_S = 0.005
TELEMETRY_NOISE = 0.10
PROBE_BYTES = 16 * 1024   # the RTT probe of the resource report
RAM_RANGE = (35.0, 75.0)  # % in use, drawn once per client and seed


def _stable_seed(*parts) -> int:
    """Process-independent 64-bit seed (hashlib, not hash())."""
    digest = hashlib.sha256(repr(parts).encode("utf-8")).digest()
    return int.from_bytes(digest[:8], "big")


class SimNetwork:
    """Timing for the sim runtime. Every query is a pure function of (seed, client, round)."""

    def __init__(self, client_ids: list[str], seed: int):
        self.seed = int(seed)
        ids = sorted(client_ids)
        order = np.random.default_rng(_stable_seed("assign", self.seed)).permutation(len(ids))
        self._base: dict[str, float] = {SERVER_ID: SERVER_MBPS}
        self._speed: dict[str, float] = {SERVER_ID: SERVER_SPEED}
        for pos, idx in enumerate(order):
            cid = ids[int(idx)]
            self._base[cid] = BASE_MBPS[pos % len(BASE_MBPS)]
            self._speed[cid] = SPEEDS[pos % len(SPEEDS)]
        self._paths: dict[str, list[float]] = {}  # cached log-bandwidth deviations, index = round

    def _deviation(self, client_id: str, round: int) -> float:
        """Log-bandwidth deviation of `client_id` at `round` (0 = initial). AR(1), extended lazily."""
        path = self._paths.setdefault(client_id, [0.0])
        base_seed = _stable_seed("bw", self.seed, client_id)
        innovation = SIGMA * math.sqrt(1.0 - RHO * RHO)
        while len(path) <= round:
            k = len(path)
            eps = float(np.random.default_rng([base_seed, k]).standard_normal())
            path.append(RHO * path[-1] + innovation * eps)
        return path[round]

    def bandwidth_mbps(self, client_id: str, round: int) -> float:
        if client_id == SERVER_ID:
            return SERVER_MBPS
        return self._base[client_id] * math.exp(self._deviation(client_id, round))

    def transfer_seconds(self, src: str, dst: str, nbytes: int, round: int, fanout: int,
                         hub: str | None = None) -> float:
        """transfer = nbytes*8 / (min(b_hub/fanout, b_other)*1e6) + 0.02 s.

        The hub is the aggregator: `src` on download, `dst` on upload. Callers pass it as `hub`;
        when omitted, `src` is the hub. A handoff has fanout 1.
        """
        hub_id = src if hub is None else hub
        other = dst if hub_id == src else src
        if hub_id not in (src, dst):
            raise ValueError(f"hub {hub_id!r} is not an endpoint of {src!r} -> {dst!r}")
        b_hub = self.bandwidth_mbps(hub_id, round)
        b_other = self.bandwidth_mbps(other, round)
        b_eff = min(b_hub / max(1, int(fanout)), b_other)
        return nbytes * 8 / (b_eff * 1e6) + LATENCY_S

    def train_seconds(self, client_id: str, n_samples: int, epochs: int, round: int) -> float:
        return n_samples * epochs * TRAIN_S_PER_SAMPLE_EPOCH / self._speed[client_id]

    def agg_seconds(self, client_id: str, nbytes: int, n_updates: int, round: int) -> float:
        return nbytes * n_updates * AGG_S_PER_BYTE_UPDATE / self._speed[client_id] + AGG_OVERHEAD_S

    def resources(self, client_id: str, round: int) -> Resources:
        """Modelled host load for the adaptive score, deterministic per (client, round).

        CPU in use grows as compute speed falls (speed 1.5 -> 25 %, 0.5 -> 75 %), RAM is a
        per-client level; both move by a few points each round. RTT is the base latency plus
        sending a 16 KiB probe over the client's link of that round."""
        rng = np.random.default_rng([_stable_seed("res", self.seed, client_id), int(round)])
        level = np.random.default_rng(_stable_seed("ram", self.seed, client_id)).uniform(*RAM_RANGE)
        cpu = 100.0 * (1.0 - self._speed[client_id] / 2.0) + 5.0 * float(rng.standard_normal())
        ram = level + 3.0 * float(rng.standard_normal())
        latency_ms = 1000.0 * (LATENCY_S + PROBE_BYTES * 8 / (self.bandwidth_mbps(client_id, round) * 1e6))
        return Resources(cpu=min(99.0, max(1.0, cpu)), ram=min(99.0, max(1.0, ram)), latency_ms=latency_ms)

    def telemetry(self, client_id: str, round: int) -> Telemetry:
        """Own link of `round` with 10% log-normal noise, deterministic per (client, round)."""
        noise_rng = np.random.default_rng([_stable_seed("tel", self.seed, client_id), int(round)])
        noise = float(noise_rng.standard_normal())
        bw = self.bandwidth_mbps(client_id, round) * math.exp(TELEMETRY_NOISE * noise)
        agg = AGG_OVERHEAD_S / self._speed[client_id]
        return Telemetry(bandwidth_mbps=bw, agg_seconds=agg)
