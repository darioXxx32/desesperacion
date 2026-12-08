"""Server-side update rules: FedAvg, FedAvgM and FedAdam. Contract: contracts/semifl.md.

Each step is a pure function: it computes in float64 and returns new float32 arrays.
Inputs are never mutated. Updates are summed in client_id order, so the result does not depend on their order.
"""
from __future__ import annotations

import numpy as np

from semifl.types import Aggregator, GlobalState, RunConfig, Update, Weights


def make_aggregator(config: RunConfig) -> Aggregator:
    if config.method == "fedavg":
        return FedAvg()
    if config.method == "fedavgm":
        return FedAvgM(config.server_lr, config.server_momentum)
    if config.method == "fedadam":
        return FedAdam(config.adam_lr, config.adam_tau)
    raise ValueError(f"unknown method: {config.method!r}")


def _as_f64(arrays: Weights) -> dict[str, np.ndarray]:
    return {k: np.array(v, dtype=np.float64) for k, v in arrays.items()}


def _as_f32(arrays: dict[str, np.ndarray]) -> Weights:
    return {k: np.array(v, dtype=np.float32) for k, v in arrays.items()}


def _filled(weights: Weights, value: float) -> Weights:
    return {k: np.full(v.shape, value, dtype=np.float32) for k, v in weights.items()}


def _check_state(state: GlobalState, opt_names: tuple[str, ...]) -> None:
    """Refuses a state with the wrong optimizer entries, so that nothing is reset silently."""
    if set(state.opt_state) != set(opt_names):
        raise ValueError(f"state holds {sorted(state.opt_state)}, expected {sorted(opt_names)}")
    for name, arrays in state.opt_state.items():
        if arrays.keys() != state.weights.keys() or any(arrays[k].shape != state.weights[k].shape for k in arrays):
            raise ValueError(f"optimizer state {name!r} does not match the model")


def _weighted_delta(weights: Weights, updates: list[Update]) -> dict[str, np.ndarray]:
    """d = sum_k n_k / N * delta_k, in float64, summed in client_id order."""
    if not updates:
        raise ValueError("no updates to aggregate")
    ids = [u.client_id for u in updates]
    if len(set(ids)) != len(ids):
        raise ValueError("an update was given twice")
    total = sum(u.n_samples for u in updates)
    if any(u.n_samples < 0 for u in updates) or total <= 0:
        raise ValueError("n_samples must be >= 0 and sum to a positive number")
    d = {k: np.zeros(v.shape, dtype=np.float64) for k, v in weights.items()}
    for u in sorted(updates, key=lambda u: u.client_id):
        if u.delta.keys() != weights.keys():
            raise ValueError(f"update {u.client_id} has other parameter names than the model")
        for k in d:
            if u.delta[k].shape != weights[k].shape:
                raise ValueError(f"update {u.client_id}: shape of {k} differs from the model")
            d[k] += (u.n_samples / total) * np.asarray(u.delta[k], dtype=np.float64)
    return d


class FedAvg:
    """w + d (McMahan et al. 2017). No state."""
    name = "fedavg"

    def init_state(self, weights: Weights) -> GlobalState:
        return GlobalState(0, _as_f32(weights), {})

    def step(self, state: GlobalState, updates: list[Update]) -> GlobalState:
        _check_state(state, ())
        d = _weighted_delta(state.weights, updates)
        w = _as_f64(state.weights)
        return GlobalState(state.version + 1, _as_f32({k: w[k] + d[k] for k in w}), {})


class FedAvgM:
    """m = beta*m + d; w + server_lr*m (Hsu et al. 2019). State {"m"}, m0 = 0."""
    name = "fedavgm"

    def __init__(self, server_lr: float, beta: float) -> None:
        self.server_lr = server_lr
        self.beta = beta

    def init_state(self, weights: Weights) -> GlobalState:
        return GlobalState(0, _as_f32(weights), {"m": _filled(weights, 0.0)})

    def step(self, state: GlobalState, updates: list[Update]) -> GlobalState:
        _check_state(state, ("m",))
        d = _weighted_delta(state.weights, updates)
        w = _as_f64(state.weights)
        m = {k: self.beta * v + d[k] for k, v in _as_f64(state.opt_state["m"]).items()}
        new_w = {k: w[k] + self.server_lr * m[k] for k in w}
        return GlobalState(state.version + 1, _as_f32(new_w), {"m": _as_f32(m)})


class FedAdam:
    """m = 0.9 m + 0.1 d; v = 0.99 v + 0.01 d^2; w + adam_lr * m / (sqrt(v) + tau) (Reddi et al. 2021).
    State {"m", "v"}, m0 = 0, v0 = tau^2, no bias correction."""
    name = "fedadam"

    def __init__(self, lr: float, tau: float) -> None:
        self.lr = lr
        self.tau = tau

    def init_state(self, weights: Weights) -> GlobalState:
        return GlobalState(0, _as_f32(weights), {"m": _filled(weights, 0.0), "v": _filled(weights, self.tau ** 2)})

    def step(self, state: GlobalState, updates: list[Update]) -> GlobalState:
        _check_state(state, ("m", "v"))
        d = _weighted_delta(state.weights, updates)
        w = _as_f64(state.weights)
        old_m = _as_f64(state.opt_state["m"])
        old_v = _as_f64(state.opt_state["v"])
        m = {k: 0.9 * old_m[k] + 0.1 * d[k] for k in d}
        v = {k: 0.99 * old_v[k] + 0.01 * d[k] ** 2 for k in d}
        new_w = {k: w[k] + self.lr * m[k] / (np.sqrt(v[k]) + self.tau) for k in w}
        return GlobalState(state.version + 1, _as_f32(new_w), {"m": _as_f32(m), "v": _as_f32(v)})
