"""Local training, evaluation and the traditional pooled baseline."""
from __future__ import annotations

import hashlib
import time

import numpy as np
import torch
from torch import nn

from .models import build_model, get_weights, init_weights, set_weights
from .types import SERVER_ID, RunStopped, weights_bytes


def local_seed(run_seed: int, round: int, client_id: str) -> int:
    """Stable per-client/per-round seed, unlike the process-dependent builtin hash."""
    raw = f"{int(run_seed)}|{int(round)}|{client_id}".encode("utf-8")
    return int.from_bytes(hashlib.sha256(raw).digest()[:8], "big") & ((1 << 63) - 1)


def _tensors(X, y) -> tuple[torch.Tensor, torch.Tensor]:
    X_t = torch.from_numpy(np.ascontiguousarray(X, dtype=np.float32))
    y_t = torch.from_numpy(np.ascontiguousarray(y, dtype=np.int64).reshape(-1))
    if X_t.shape[0] != y_t.numel():
        raise ValueError("X and y have different numbers of samples")
    return X_t, y_t


def train_local(w, X, y, config, seed, input_shape, num_classes):
    """Train one local model from ``w``; return (trained - received, mean loss)."""
    X_t, y_t = _tensors(X, y)
    n = int(y_t.numel())
    if n == 0:
        raise ValueError("empty training set")

    model = build_model(input_shape, num_classes)
    set_weights(model, w)
    model.train()
    optimizer = torch.optim.SGD(
        model.parameters(),
        lr=float(config.lr),
        momentum=float(getattr(config, "momentum", 0.0)),
    )
    loss_fn = nn.CrossEntropyLoss()
    generator = torch.Generator(device="cpu")
    generator.manual_seed(int(seed) & ((1 << 63) - 1))
    batch_size = max(1, int(config.batch_size))
    epochs = int(config.local_epochs)

    total_loss = 0.0
    seen = 0
    for _ in range(epochs):
        order = torch.randperm(n, generator=generator)
        for start in range(0, n, batch_size):
            index = order[start:start + batch_size]
            xb = X_t[index]
            yb = y_t[index]
            optimizer.zero_grad(set_to_none=True)
            loss = loss_fn(model(xb), yb)
            loss.backward()
            optimizer.step()
            count = int(yb.numel())
            total_loss += float(loss.detach()) * count
            seen += count

    trained = get_weights(model)
    delta = {
        name: (trained[name] - np.asarray(w[name], dtype=np.float32)).astype(np.float32, copy=False)
        for name in trained
    }
    return delta, total_loss / seen


def evaluate(w, X, y, input_shape, num_classes) -> dict:
    """Evaluate in batches of 512 without gradients; macro F1 averages all classes."""
    X_t, y_t = _tensors(X, y)
    n = int(y_t.numel())
    if n == 0:
        raise ValueError("empty evaluation set")

    model = build_model(input_shape, num_classes)
    set_weights(model, w)
    model.eval()
    loss_fn = nn.CrossEntropyLoss(reduction="sum")
    predictions = np.empty(n, dtype=np.int64)
    total_loss = 0.0
    with torch.no_grad():
        for start in range(0, n, 512):
            xb = X_t[start:start + 512]
            yb = y_t[start:start + 512]
            logits = model(xb)
            total_loss += float(loss_fn(logits, yb))
            predictions[start:start + int(yb.numel())] = logits.argmax(dim=1).numpy()

    truth = y_t.numpy()
    accuracy = float((predictions == truth).mean())
    f1_scores = []
    for label in range(int(num_classes)):
        tp = int(np.sum((predictions == label) & (truth == label)))
        fp = int(np.sum((predictions == label) & (truth != label)))
        fn = int(np.sum((predictions != label) & (truth == label)))
        denominator = 2 * tp + fp + fn
        f1_scores.append(0.0 if denominator == 0 else 2.0 * tp / denominator)
    return {
        "loss": total_loss / n,
        "accuracy": accuracy,
        "macro_f1": float(sum(f1_scores) / int(num_classes)),
    }


def _event(name: str, payload: dict) -> dict:
    return {"event": name, **payload}


def train_traditional(bundle, config, emit, should_stop) -> dict:
    """Train the pooled baseline, emitting the engine's event shape."""
    X = np.asarray(bundle.X_train)
    y = np.asarray(bundle.y_train).reshape(-1)
    n = int(y.size)
    num_classes = int(bundle.num_classes)
    input_shape = tuple(bundle.input_shape)
    rounds = int(config.rounds)
    epochs = int(config.local_epochs)

    w = init_weights(input_shape, num_classes, int(config.seed))
    model_bytes = weights_bytes(w)
    class_counts = np.bincount(y, minlength=num_classes).astype(int).tolist()
    config_dict = config.to_dict()
    emit(_event("run_started", {
        "config": config_dict,
        "clients": [{"id": SERVER_ID, "n_samples": n, "class_counts": class_counts}],
        "model_bytes": model_bytes,
        "state_bytes": 0,
    }))

    started = time.perf_counter()
    round_seconds = n * epochs * 4e-4 / 4.0
    seconds_total = 0.0
    best_accuracy = 0.0
    committed = 0
    zero_bytes = {"down": 0, "up": 0, "state": 0, "wasted": 0}

    for rnd in range(1, rounds + 1):
        if should_stop is not None and should_stop():
            raise RunStopped()

        emit(_event("aggregator_selected", {
            "round": rnd,
            "attempt": 1,
            "aggregator": SERVER_ID,
            "previous": None if rnd == 1 else SERVER_ID,
            "scores": {},
            "reason": "tradicional: servidor único",
            "eligible": [SERVER_ID],
        }))

        delta, loss = train_local(
            w, X, y, config,
            local_seed(config.seed, rnd, SERVER_ID),
            input_shape, num_classes,
        )
        w = {
            name: (np.asarray(w[name], dtype=np.float32) + delta[name]).astype(np.float32, copy=False)
            for name in w
        }
        val = evaluate(w, bundle.X_val, bundle.y_val, input_shape, num_classes)
        best_accuracy = max(best_accuracy, float(val["accuracy"]))
        committed = rnd
        seconds_total += round_seconds

        emit(_event("client_update", {
            "round": rnd,
            "attempt": 1,
            "client": SERVER_ID,
            "loss": float(loss),
            "n_samples": n,
            "down_bytes": 0,
            "up_bytes": 0,
            "train_seconds": round_seconds,
        }))
        emit(_event("round_committed", {
            "round": rnd,
            "version": rnd,
            "aggregator": SERVER_ID,
            "participants": [SERVER_ID],
            "val": val,
            "bytes": dict(zero_bytes),
            "seconds": {
                "total": round_seconds,
                "comm": 0.0,
                "train": round_seconds,
                "agg": 0.0,
                "handoff": 0.0,
            },
            "cumulative": {"bytes": 0, "seconds": seconds_total},
        }))

    test = evaluate(w, bundle.X_test, bundle.y_test, input_shape, num_classes)
    summary = {
        "status": "completed",
        "config": config_dict,
        "test": test,
        "val_best_accuracy": best_accuracy,
        "rounds_committed": committed,
        "rounds_skipped": 0,
        "total_bytes": 0,
        "bytes": dict(zero_bytes),
        "bytes_per_round": 0.0,
        "seconds_total": seconds_total,
        "seconds_comm": 0.0,
        "handoffs": 0,
        "failovers": 0,
        "counts": {SERVER_ID: committed},
        "jain": None,
        "model_bytes": model_bytes,
        "state_bytes": 0,
        "partition": None,
        "wall_seconds": time.perf_counter() - started,
        "time_kind": "modelled",
    }
    emit(_event("run_finished", {"status": "completed", "summary": summary}))
    return summary
