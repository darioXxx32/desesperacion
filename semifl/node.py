"""Node state and training.

NodeCore holds a node's weights, inbox and training with data-in/data-out methods, so a remote
wrapper (tcp) can call it with payloads instead of peers. LocalNode adapts it to NodeHandle for the
in-process runtime; set_alive(False) makes every call except ping raise NodeUnavailable.

Rules kept here:
- A node that only trained keeps (version, weights) as its newest model, never an export_state.
- A node holding a committed copy (installed or committed) exports it; a handoff leaves the source's copy as is.
- An update is stored once per (round, attempt, client); updates for any other round or attempt are ignored.
"""
from __future__ import annotations

import threading
from typing import Callable

import numpy as np

from semifl.types import (
    Aggregator,
    CommitReport,
    GlobalState,
    NodeUnavailable,
    TrainReport,
    Update,
    Weights,
    state_bytes,
    weights_bytes,
)

TrainFn = Callable[[Weights, int], tuple[Weights, float]]  # (weights, round) -> (delta, loss)


def _copy_weights(w: Weights) -> Weights:
    return {name: np.array(a, copy=True) for name, a in w.items()}


def _copy_state(s: GlobalState) -> GlobalState:
    return GlobalState(
        version=int(s.version),
        weights=_copy_weights(s.weights),
        opt_state={name: _copy_weights(w) for name, w in s.opt_state.items()},
    )


class NodeCore:
    """Weights, inbox and training of one node. Thread-safe for the calls the engine makes."""

    def __init__(self, client_id: str, n_samples: int, train_fn: TrainFn, aggregator: Aggregator):
        self.client_id = client_id
        self.n_samples = int(n_samples)
        self._train_fn = train_fn
        self._aggregator = aggregator
        self._lock = threading.RLock()
        self._committed: GlobalState | None = None          # committed copy; None if it never held state
        self._newest: tuple[int, Weights] | None = None     # newest (version, weights) it knows
        self._key: tuple[int, int] | None = None            # (round, attempt) currently served
        self._inbox: dict[str, Update] = {}                 # client_id -> update for self._key

    def install(self, state: GlobalState) -> None:
        with self._lock:
            self._committed = _copy_state(state)
            self._newest = (int(state.version), _copy_weights(state.weights))

    def export_state(self) -> GlobalState | None:
        with self._lock:
            return None if self._committed is None else _copy_state(self._committed)

    def model(self) -> tuple[int, Weights] | None:
        with self._lock:
            if self._newest is None:
                return None
            version, weights = self._newest
            return version, _copy_weights(weights)

    def get_model_for(self, round: int, attempt: int) -> tuple[int, Weights]:
        """Serves the committed model to a trainer and opens (round, attempt) for updates."""
        with self._lock:
            if self._committed is None:
                raise ValueError(f"{self.client_id} holds no committed state")
            self._open(int(round), int(attempt))
            return self._committed.version, _copy_weights(self._committed.weights)

    def local_update(self, round: int, attempt: int, version: int, weights: Weights) -> tuple[Update, float]:
        delta, loss = self._train_fn(_copy_weights(weights), int(round))
        with self._lock:
            if self._newest is None or int(version) >= self._newest[0]:
                self._newest = (int(version), _copy_weights(weights))
        return Update(client_id=self.client_id, n_samples=self.n_samples, delta=delta), float(loss)

    def receive_update(self, round: int, attempt: int, update: Update) -> bool:
        """Stores an update for the open (round, attempt). Returns False if it was a duplicate or stale."""
        key = (int(round), int(attempt))
        with self._lock:
            if key != self._key or update.client_id in self._inbox:
                return False
            self._inbox[update.client_id] = update
            return True

    def commit(self, round: int, attempt: int, participants: list[str]) -> CommitReport:
        """Aggregates exactly `participants` into the next committed version."""
        key = (int(round), int(attempt))
        with self._lock:
            if self._committed is None:
                raise ValueError(f"{self.client_id} holds no committed state")
            if key != self._key:
                raise ValueError(f"commit for {key} but {self._key} is open")
            if not participants:
                raise ValueError("commit without participants")
            missing = [p for p in participants if p not in self._inbox]
            if missing:
                raise ValueError(f"missing updates from {missing}")
            updates = [self._inbox[p] for p in participants]
            new_state = self._aggregator.step(self._committed, updates)
            self._committed = _copy_state(new_state)
            self._newest = (int(new_state.version), _copy_weights(new_state.weights))
            self._key = None  # late updates for this round are ignored
            self._inbox = {}
            return CommitReport(version=int(new_state.version), participants=list(participants))

    def _open(self, round: int, attempt: int) -> None:
        key = (round, attempt)
        if self._key != key:
            self._key = key
            self._inbox = {}


class LocalNode:
    """NodeHandle over a NodeCore in this process. While down, every call except ping raises NodeUnavailable."""

    def __init__(self, core: NodeCore):
        self.core = core
        self.client_id = core.client_id
        self._alive = True

    def set_alive(self, alive: bool) -> None:
        self._alive = bool(alive)  # state is kept across a disconnection

    def _up(self) -> None:
        if not self._alive:
            raise NodeUnavailable(self.client_id, "(disconnected)")

    def ping(self) -> bool:
        return self._alive

    def install(self, state: GlobalState) -> None:
        self._up()
        self.core.install(state)

    def export_state(self) -> GlobalState | None:
        self._up()
        return self.core.export_state()

    def model(self) -> tuple[int, Weights] | None:
        self._up()
        return self.core.model()

    def get_model_for(self, round: int, attempt: int) -> tuple[int, Weights]:
        self._up()
        return self.core.get_model_for(round, attempt)

    def local_update(self, round: int, attempt: int, version: int, weights: Weights) -> tuple[Update, float]:
        self._up()
        return self.core.local_update(round, attempt, version, weights)

    def receive_update(self, round: int, attempt: int, update: Update) -> bool:
        self._up()
        return self.core.receive_update(round, attempt, update)

    def handoff(self, target: "LocalNode") -> tuple[int, float]:
        """Copies this node's committed state to `target`. Returns (bytes, 0.0); the engine times it."""
        self._up()
        state = self.core.export_state()
        if state is None:
            raise ValueError(f"{self.client_id} holds no committed state to hand off")
        target.install(state)  # NodeUnavailable(target) if the target is down
        return state_bytes(state), 0.0

    def train(self, round: int, attempt: int, source: "LocalNode") -> TrainReport:
        """Downloads the model from `source` (the aggregator), trains, and sends the update back to it."""
        self._up()
        if source is self:
            version, weights = self.core.get_model_for(round, attempt)
            update, loss = self.core.local_update(round, attempt, version, weights)
            self.core.receive_update(round, attempt, update)
            return TrainReport(client_id=self.client_id, n_samples=self.core.n_samples,
                               loss=loss, down_bytes=0, up_bytes=0)
        version, weights = source.get_model_for(round, attempt)  # NodeUnavailable(source) if it is down
        update, loss = self.core.local_update(round, attempt, version, weights)
        source.receive_update(round, attempt, update)
        return TrainReport(client_id=self.client_id, n_samples=self.core.n_samples, loss=loss,
                           down_bytes=weights_bytes(weights), up_bytes=weights_bytes(update.delta))

    def commit(self, round: int, attempt: int, participants: list[str]) -> CommitReport:
        self._up()
        return self.core.commit(round, attempt, participants)

    def telemetry(self):
        return None  # in-process nodes report no measurements; the sim uses Timing

    def close(self) -> None:
        return None
