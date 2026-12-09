"""Shared interfaces of the final project. Contract: contracts/semifl.md.

Frozen: implementation modules import from here and never redefine these types.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Callable, Protocol

import numpy as np

Weights = dict[str, np.ndarray]  # parameter name -> float32 array
Emit = Callable[[dict], None]    # receives one JSON-safe event (see contract)

DATASETS = ("fashion", "cifar10", "har", "synthetic")
PARADIGMS = ("traditional", "cenfl", "semifl")
METHODS = ("fedavg", "fedavgm", "fedadam")
POLICIES = ("round_robin", "lottery", "hysteresis", "adaptive")
RUNTIMES = ("sim", "tcp")
ALPHAS = (10.0, 1.0, 0.5, 0.1)
SERVER_ID = "server"


class NodeUnavailable(RuntimeError):
    """A node did not answer: it is disconnected, dead or timed out."""

    def __init__(self, client_id: str, detail: str = ""):
        super().__init__(f"{client_id} unavailable {detail}".strip())
        self.client_id = client_id


class RunStopped(RuntimeError):
    """The user stopped the run."""


@dataclass
class Fault:
    """Scheduled fault. phase: 'start' = before selection, 'aggregate' = after the
    updates arrived and before the commit. client may be 'aggregator' (whoever
    holds the role at that moment)."""
    round: int
    client: str
    action: str = "down"   # down | up
    phase: str = "start"   # start | aggregate


@dataclass
class RunConfig:
    dataset: str = "fashion"
    paradigm: str = "semifl"
    method: str = "fedavg"
    policy: str = "hysteresis"
    alpha: float = 0.5
    seed: int = 11
    clients: int = 4
    rounds: int = 20
    local_epochs: int = 1
    batch_size: int = 32
    lr: float = 0.05              # client SGD
    momentum: float = 0.0         # client SGD momentum (fresh each round)
    server_lr: float = 1.0        # FedAvgM; FedAdam uses adam_lr
    server_momentum: float = 0.9
    adam_lr: float = 0.01
    adam_tau: float = 1e-3
    max_train: int = 12000        # training samples kept (all clients together)
    hr_margin: float = 0.25       # keep the holder while its cost is within this margin of the best
    hr_max_turns: int = 3         # consecutive successful turns before the role must move
    hr_cooldown: int = 2          # selections a failed or disconnected holder stays excluded
    runtime: str = "sim"
    faults: list[Fault] = field(default_factory=list)

    def validate(self) -> "RunConfig":
        self.faults = [f if isinstance(f, Fault) else Fault(**f) for f in self.faults]
        checks = [
            (self.dataset in DATASETS, "dataset"), (self.paradigm in PARADIGMS, "paradigm"),
            (self.method in METHODS, "method"), (self.policy in POLICIES, "policy"),
            (self.runtime in RUNTIMES, "runtime"), (0 < self.alpha <= 1000, "alpha"),
            (2 <= self.clients <= 16, "clients"), (1 <= self.rounds <= 500, "rounds"),
            (1 <= self.local_epochs <= 20, "local_epochs"), (1 <= self.batch_size <= 1024, "batch_size"),
            (0 < self.lr <= 10, "lr"), (0 <= self.momentum < 1, "momentum"),
            (0 < self.server_lr <= 10, "server_lr"), (0 <= self.server_momentum < 1, "server_momentum"),
            (0 < self.adam_lr <= 10, "adam_lr"), (0 < self.adam_tau <= 1, "adam_tau"),
            (100 <= self.max_train <= 60000, "max_train"), (0 <= self.hr_margin <= 10, "hr_margin"),
            (1 <= self.hr_max_turns <= 500, "hr_max_turns"), (0 <= self.hr_cooldown <= 500, "hr_cooldown"),
            (0 <= self.seed < 2**31, "seed"),
        ]
        bad = [name for ok, name in checks if not ok]
        ids = {f"c{i + 1}" for i in range(self.clients)} | {SERVER_ID, "aggregator"}
        for f in self.faults:
            if f.client not in ids or f.action not in ("down", "up") or f.phase not in ("start", "aggregate") or f.round < 1:
                bad.append("faults")
        if bad:
            raise ValueError("invalid config: " + ", ".join(sorted(set(bad))))
        return self

    @classmethod
    def from_dict(cls, data: dict) -> "RunConfig":
        """Rejects unknown keys (TypeError), then validates (ValueError; a wrong type may raise TypeError)."""
        return cls(**data).validate()

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Update:
    client_id: str
    n_samples: int
    delta: Weights                # trained - received


@dataclass
class GlobalState:
    """What an aggregator needs to continue: committed model + optimizer state."""
    version: int
    weights: Weights
    opt_state: dict[str, Weights] = field(default_factory=dict)  # e.g. {"m": ..., "v": ...}


def weights_bytes(w: Weights) -> int:
    return int(sum(a.nbytes for a in w.values()))


def state_bytes(s: GlobalState) -> int:
    return weights_bytes(s.weights) + sum(weights_bytes(w) for w in s.opt_state.values())


class Aggregator(Protocol):
    """Global update rule. Stateless object: the state lives in GlobalState."""
    name: str

    def init_state(self, weights: Weights) -> GlobalState: ...          # version 0
    def step(self, state: GlobalState, updates: list[Update]) -> GlobalState: ...  # version + 1, pure


@dataclass
class Telemetry:
    """Last self-reported node measurements; may be stale or noisy."""
    bandwidth_mbps: float
    agg_seconds: float


@dataclass
class Resources:
    """Host load a node reports for the adaptive score: CPU and RAM in use (%), RTT in ms.

    cpu and ram are None when the node cannot measure them (psutil missing)."""
    cpu: float | None
    ram: float | None
    latency_ms: float


@dataclass
class SelectionContext:
    round: int                    # 1-based
    eligible: list[str]           # sorted ids of nodes that answer now
    previous: str | None          # node holding the committed state
    n_clients: int
    model_bytes: int
    state_bytes: int              # what a handoff would move
    telemetry: dict[str, Telemetry]
    counts: dict[str, int]        # committed rounds per client as aggregator
    resources: dict[str, Resources] = field(default_factory=dict)  # filled for the adaptive policy


@dataclass
class Decision:
    aggregator: str
    scores: dict[str, float] = field(default_factory=dict)  # lower is better; JSON-safe
    reason: str = ""              # one short Spanish sentence for the UI
    terms: dict[str, dict[str, float]] = field(default_factory=dict)  # adaptive: weighted score terms
    higher_is_better: bool = False  # adaptive scores are points, the others are costs


class Policy(Protocol):
    name: str

    def select(self, ctx: SelectionContext) -> Decision: ...
    def observe(self, aggregator: str, ok: bool) -> None: ...  # ok=False: failed in the role
    def observe_alive(self, client_id: str, alive: bool) -> None: ...  # once per round per client


@dataclass
class TrainReport:
    client_id: str
    n_samples: int
    loss: float
    down_bytes: int               # 0 for the aggregator itself
    up_bytes: int
    train_seconds: float = 0.0    # measured by the TCP runtime, 0 in sim
    down_seconds: float = 0.0
    up_seconds: float = 0.0


@dataclass
class CommitReport:
    version: int
    participants: list[str]
    agg_seconds: float = 0.0


class NodeHandle(Protocol):
    """One node as the engine sees it. Any call may raise NodeUnavailable(id)."""
    client_id: str

    def ping(self) -> bool: ...                       # never raises
    def install(self, state: GlobalState) -> None: ...
    def export_state(self) -> GlobalState | None: ...  # committed state, None if it holds none
    def model(self) -> tuple[int, Weights] | None: ...  # newest (version, weights) it knows
    def handoff(self, target: "NodeHandle") -> tuple[int, float]: ...  # (bytes, seconds); target then holds the state
    def train(self, round: int, attempt: int, source: "NodeHandle") -> TrainReport: ...
    def commit(self, round: int, attempt: int, participants: list[str]) -> CommitReport: ...
    def telemetry(self) -> Telemetry | None: ...      # measured; None in sim
    def close(self) -> None: ...


class Timing(Protocol):
    """Modelled time of the sim runtime. Deterministic for a seed."""

    def transfer_seconds(self, src: str, dst: str, nbytes: int, round: int, fanout: int) -> float: ...
    def train_seconds(self, client_id: str, n_samples: int, epochs: int, round: int) -> float: ...
    def agg_seconds(self, client_id: str, nbytes: int, n_updates: int, round: int) -> float: ...
    def telemetry(self, client_id: str, round: int) -> Telemetry: ...  # value seen at the end of `round` (0 = initial)


@dataclass
class DataBundle:
    """Arrays ready for torch. X float32 (already normalized), y int64."""
    name: str
    num_classes: int
    input_shape: tuple[int, ...]
    X_train: np.ndarray
    y_train: np.ndarray
    X_val: np.ndarray
    y_val: np.ndarray
    X_test: np.ndarray
    y_test: np.ndarray
