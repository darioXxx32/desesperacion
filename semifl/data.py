"""Dataset loading, splitting and Dirichlet partitions for the semifl project.

Contract: contracts/semifl.md.  Only the public helpers at the bottom of this
module are used by the rest of the project; file formats stay here.
"""
from __future__ import annotations

import builtins
import codecs
import gzip
import io
import pickle
import posixpath
import struct
import tarfile
import zipfile
from pathlib import Path

import numpy as np

from .types import DataBundle

FASHION_BASE_URL = "https://raw.githubusercontent.com/zalandoresearch/fashion-mnist/master/data/fashion/"
FASHION_FILES = {
    "train_images": "train-images-idx3-ubyte.gz",
    "train_labels": "train-labels-idx1-ubyte.gz",
    "test_images": "t10k-images-idx3-ubyte.gz",
    "test_labels": "t10k-labels-idx1-ubyte.gz",
}
CIFAR_FILE = "cifar-10-python.tar.gz"
HAR_FILE = "har.zip"
_STD_FLOOR = 1e-6
_DATASETS = ("fashion", "cifar10", "har", "synthetic")


def _require(path: Path) -> Path:
    if not path.is_file() or path.stat().st_size == 0:
        raise FileNotFoundError(
            f"{path} is missing; run python experiments/prepare_data.py to download it"
        )
    return path


def _normalise_globals() -> dict[tuple[str, str], object]:
    """The only globals a CIFAR pickle may ask for."""
    safe: dict[tuple[str, str], object] = {
        ("numpy", "ndarray"): np.ndarray,
        ("numpy", "dtype"): np.dtype,
        # Python 3 protocol-2 pickles encode bytes through this codec.
        ("_codecs", "encode"): codecs.encode,
    }
    containers = {
        "set": builtins.set,
        "frozenset": builtins.frozenset,
        "bytearray": builtins.bytearray,
        "dict": builtins.dict,
        "list": builtins.list,
        "tuple": builtins.tuple,
    }
    for module_name in ("builtins", "__builtin__"):
        for name, value in containers.items():
            safe[(module_name, name)] = value
    try:
        import numpy._core.multiarray as multiarray
    except ImportError:
        import numpy.core.multiarray as multiarray
    for module_name in ("numpy._core.multiarray", "numpy.core.multiarray"):
        for name in ("_reconstruct", "scalar"):
            if hasattr(multiarray, name):
                safe[(module_name, name)] = getattr(multiarray, name)
    return safe


_SAFE_GLOBALS = _normalise_globals()


class _RestrictedUnpickler(pickle.Unpickler):
    """Unpickler that never resolves arbitrary callables from the archive."""

    def find_class(self, module: str, name: str):
        safe = _SAFE_GLOBALS.get((module, name))
        if safe is not None:
            return safe
        raise pickle.UnpicklingError(f"forbidden global {module}.{name}")


def _restricted_unpickle(payload: bytes):
    return _RestrictedUnpickler(io.BytesIO(payload), encoding="bytes").load()


def _read_idx_images(path: Path) -> np.ndarray:
    with gzip.open(path, "rb") as handle:
        payload = handle.read()
    if len(payload) < 16:
        raise ValueError(f"{path}: truncated IDX header")
    magic, count, rows, cols = struct.unpack(">IIII", payload[:16])
    if magic != 2051:
        raise ValueError(f"{path}: unexpected magic {magic}")
    expected = count * rows * cols
    data = np.frombuffer(payload, dtype=np.uint8, offset=16)
    if data.size != expected:
        raise ValueError(f"{path}: expected {expected} pixels, found {data.size}")
    return data.reshape(count, rows, cols)


def _read_idx_labels(path: Path) -> np.ndarray:
    with gzip.open(path, "rb") as handle:
        payload = handle.read()
    if len(payload) < 8:
        raise ValueError(f"{path}: truncated IDX header")
    magic, count = struct.unpack(">II", payload[:8])
    if magic != 2049:
        raise ValueError(f"{path}: unexpected magic {magic}")
    data = np.frombuffer(payload, dtype=np.uint8, offset=8)
    if data.size != count:
        raise ValueError(f"{path}: expected {count} labels, found {data.size}")
    return data.astype(np.int64)


def _load_fashion(root: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    raw = root / "raw"
    paths = {key: _require(raw / name) for key, name in FASHION_FILES.items()}
    X_train = _read_idx_images(paths["train_images"])
    y_train = _read_idx_labels(paths["train_labels"])
    X_test = _read_idx_images(paths["test_images"])
    y_test = _read_idx_labels(paths["test_labels"])
    if len(X_train) != len(y_train) or len(X_test) != len(y_test):
        raise ValueError("Fashion-MNIST image and label counts differ")
    return X_train[:, None], y_train, X_test[:, None], y_test


def _zip_name(name: str) -> str:
    return name.replace("\\", "/").lower()


def _find_member(members: dict[str, bytes], suffix: str) -> bytes:
    suffix = "/" + suffix.replace("\\", "/").lower().lstrip("/")
    for name, payload in members.items():
        if ("/" + name.replace("\\", "/").lower()).endswith(suffix):
            return payload
    raise ValueError(f"archive member {suffix[1:]} not found")


def _archive_members(path: Path, suffixes: tuple[str, ...] | None = None) -> dict[str, bytes]:
    """Read required archive members in memory; never extract to the filesystem."""
    def wanted(name):
        return suffixes is None or any(('/' + _zip_name(name)).endswith('/' + s.lower()) for s in suffixes)

    path = _require(path)
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as archive:
            names = [info.filename for info in archive.infolist() if not info.is_dir()]
            if any(_zip_name(name).endswith("train/x_train.txt") for name in names):
                return {name: archive.read(name) for name in names if wanted(name)}
            nested = [name for name in names if name.lower().endswith(".zip")]
            if not nested:
                raise ValueError(f"{path}: UCI HAR training files not found")
            with zipfile.ZipFile(io.BytesIO(archive.read(nested[0]))) as inner:
                return {
                    info.filename: inner.read(info)
                    for info in inner.infolist()
                    if not info.is_dir() and wanted(info.filename)
                }
    with tarfile.open(path, "r:*") as archive:
        members = {}
        for info in archive.getmembers():
            if not info.isfile() or not wanted(info.name):
                continue
            handle = archive.extractfile(info)
            if handle is not None:
                members[info.name] = handle.read()
        return members


def _cifar_batch(payload: bytes) -> tuple[np.ndarray, np.ndarray]:
    obj = _restricted_unpickle(payload)
    if not isinstance(obj, dict):
        raise ValueError("CIFAR batch is not a mapping")

    def field(key: str):
        for candidate in (key, key.encode()):
            if candidate in obj:
                return obj[candidate]
        raise ValueError(f"CIFAR batch has no {key!r} field")

    data = np.asarray(field("data"), dtype=np.uint8)
    labels = np.asarray(field("labels"), dtype=np.int64)
    if data.ndim != 2 or data.shape[1] != 3 * 32 * 32 or len(data) != len(labels):
        raise ValueError("CIFAR batch has an unexpected shape")
    return data.reshape(-1, 3, 32, 32), labels


def _load_cifar10(root: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    members = _archive_members(root / "raw" / CIFAR_FILE)
    batches = sorted(
        (name, payload)
        for name, payload in members.items()
        if posixpath.basename(name.replace("\\", "/")).startswith("data_batch_")
    )
    if not batches:
        raise ValueError("CIFAR archive has no data_batch_* members")
    train_parts = [_cifar_batch(payload) for _, payload in batches]
    test_payload = _find_member(members, "test_batch")
    X_test, y_test = _cifar_batch(test_payload)
    X_train = np.concatenate([part[0] for part in train_parts], axis=0)
    y_train = np.concatenate([part[1] for part in train_parts], axis=0)
    return X_train, y_train, X_test, y_test


def _read_text_array(members: dict[str, bytes], suffix: str) -> np.ndarray:
    payload = _find_member(members, suffix)
    return np.loadtxt(io.StringIO(payload.decode("utf-8")))


def _load_har(root: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    members = _archive_members(root / "raw" / HAR_FILE, (
        'train/X_train.txt', 'train/y_train.txt', 'test/X_test.txt', 'test/y_test.txt'))
    X_train = np.atleast_2d(_read_text_array(members, "train/X_train.txt")).astype(np.float32)
    y_train = _read_text_array(members, "train/y_train.txt").astype(np.int64).reshape(-1) - 1
    X_test = np.atleast_2d(_read_text_array(members, "test/X_test.txt")).astype(np.float32)
    y_test = _read_text_array(members, "test/y_test.txt").astype(np.int64).reshape(-1) - 1
    if len(X_train) != len(y_train) or len(X_test) != len(y_test):
        raise ValueError("UCI HAR feature and label counts differ")
    return X_train, y_train, X_test, y_test


def _synthetic(seed: int) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    rng = np.random.default_rng([int(seed), 2024])
    prototypes = rng.integers(32, 224, size=(6, 1, 8, 8), dtype=np.uint8)

    def draw(per_class: int) -> tuple[np.ndarray, np.ndarray]:
        labels = np.repeat(np.arange(6, dtype=np.int64), per_class)
        images = prototypes[labels].astype(np.int16)
        images += rng.normal(0.0, 16.0, size=images.shape).astype(np.int16)
        images = np.clip(images, 0, 255).astype(np.uint8)
        order = rng.permutation(len(labels))
        return images[order], labels[order]

    X_train, y_train = draw(500)
    X_test, y_test = draw(100)
    return X_train, y_train, X_test, y_test


def _stratified_indices(y: np.ndarray, n: int, rng: np.random.Generator) -> np.ndarray:
    """Seeded draw of n indices, keeping the class proportions of y."""
    n = min(int(n), len(y))
    if n <= 0:
        return np.empty(0, dtype=np.int64)
    if n >= len(y):
        return rng.permutation(len(y)).astype(np.int64)
    classes, counts = np.unique(y, return_counts=True)
    shares = n * counts / len(y)
    take = np.floor(shares).astype(np.int64)
    remaining = n - int(take.sum())
    if remaining:
        order = np.argsort(-(shares - take), kind="stable")
        take[order[:remaining]] += 1
    take = np.minimum(take, counts)
    pieces = []
    for label, k in zip(classes, take):
        if k:
            pool = np.flatnonzero(y == label)
            pieces.append(rng.permutation(pool)[: int(k)])
    return rng.permutation(np.concatenate(pieces)).astype(np.int64)


def _complement(n: int, indices: np.ndarray) -> np.ndarray:
    mask = np.ones(n, dtype=bool)
    mask[np.asarray(indices, dtype=np.int64)] = False
    return np.flatnonzero(mask).astype(np.int64)


def _split_indices(y: np.ndarray, max_train: int, seed: int) -> tuple[np.ndarray, np.ndarray]:
    y = np.asarray(y)
    n = len(y)
    rng = np.random.default_rng(seed)
    n_train = min(int(max_train), n)
    remainder = n - n_train
    if remainder < max(1, n // 10) and n > 1:
        # Keep a usable validation set when the official train set is exhausted.
        n_val = min(max(1, n // 10), n - 1)
        val_idx = _stratified_indices(y, n_val, rng)
        rest = _complement(n, val_idx)
        train_idx = rest[_stratified_indices(y[rest], min(int(max_train), len(rest)), rng)]
        return train_idx.astype(np.int64), val_idx.astype(np.int64)
    train_idx = _stratified_indices(y, n_train, rng)
    rest = _complement(n, train_idx)
    val_idx = rest[_stratified_indices(y[rest], min(2000, len(rest)), rng)]
    return train_idx.astype(np.int64), val_idx.astype(np.int64)


def _normalise_images(parts: list[np.ndarray], train: np.ndarray) -> list[np.ndarray]:
    base = train.astype(np.float32) / 255.0
    mean = base.mean(axis=(0, 2, 3), keepdims=True)
    std = np.maximum(base.std(axis=(0, 2, 3), keepdims=True), _STD_FLOOR)
    return [((part.astype(np.float32) / 255.0) - mean) / std for part in parts]


def _normalise_features(parts: list[np.ndarray], train: np.ndarray) -> list[np.ndarray]:
    base = train.astype(np.float32)
    mean = base.mean(axis=0, keepdims=True)
    std = np.maximum(base.std(axis=0, keepdims=True), _STD_FLOOR)
    return [(part.astype(np.float32) - mean) / std for part in parts]


def load_dataset(name: str, seed: int = 0, max_train: int = 12000, root: str = "data") -> DataBundle:
    """Load one dataset with disjoint train/validation/test splits and normalise it."""
    name = str(name).lower()
    if name not in _DATASETS:
        raise ValueError(f"unknown dataset {name!r}; expected one of {_DATASETS}")
    root_path = Path(root)

    if name == "synthetic":
        X_train, y_train, X_test, y_test = _synthetic(seed)
        num_classes = 6
    elif name == "fashion":
        X_train, y_train, X_test, y_test = _load_fashion(root_path)
        num_classes = 10
    elif name == "cifar10":
        X_train, y_train, X_test, y_test = _load_cifar10(root_path)
        num_classes = 10
    else:
        X_train, y_train, X_test, y_test = _load_har(root_path)
        num_classes = 6

    train_idx, val_idx = _split_indices(y_train, max_train, seed)
    if name == "har":
        X_train, X_val, X_test = _normalise_features(
            [X_train[train_idx], X_train[val_idx], X_test],
            X_train[train_idx],
        )
    else:
        X_train, X_val, X_test = _normalise_images(
            [X_train[train_idx], X_train[val_idx], X_test],
            X_train[train_idx],
        )
    return DataBundle(
        name=name,
        num_classes=num_classes,
        input_shape=tuple(int(v) for v in X_train.shape[1:]),
        X_train=X_train.astype(np.float32, copy=False),
        y_train=np.asarray(y_train[train_idx], dtype=np.int64),
        X_val=X_val.astype(np.float32, copy=False),
        y_val=np.asarray(y_train[val_idx], dtype=np.int64),
        X_test=X_test.astype(np.float32, copy=False),
        y_test=np.asarray(y_test, dtype=np.int64),
    )


def dirichlet_partition(
    y: np.ndarray,
    n_clients: int,
    alpha: float,
    seed: int,
    min_size: int = 10,
) -> list[np.ndarray]:
    """Split every class with Dirichlet proportions, redrawing until min_size holds."""
    y = np.asarray(y, dtype=np.int64)
    n_clients = int(n_clients)
    if n_clients < 1:
        raise ValueError("n_clients must be positive")
    if alpha <= 0:
        raise ValueError("alpha must be positive")
    classes = np.unique(y)
    rng = np.random.default_rng(seed)
    for _ in range(1000):
        pieces: list[list[np.ndarray]] = [[] for _ in range(n_clients)]
        for label in classes:
            indices = rng.permutation(np.flatnonzero(y == label))
            proportions = rng.dirichlet(np.full(n_clients, float(alpha)))
            cuts = (np.cumsum(proportions)[:-1] * len(indices)).astype(np.int64)
            for client, chunk in enumerate(np.split(indices, cuts)):
                pieces[client].append(chunk)
        parts = [
            np.concatenate(chunks).astype(np.int64)
            if chunks
            else np.empty(0, dtype=np.int64)
            for chunks in pieces
        ]
        if all(len(part) >= int(min_size) for part in parts):
            return parts
    raise ValueError(f"could not satisfy min_size={min_size} in 1000 draws")


def partition_stats(y: np.ndarray, parts: list[np.ndarray], num_classes: int) -> dict:
    """Per-client class counts and the usual heterogeneity indicators."""
    y = np.asarray(y, dtype=np.int64)
    counts = np.zeros((len(parts), int(num_classes)), dtype=np.int64)
    sizes = np.zeros(len(parts), dtype=np.int64)
    for client, part in enumerate(parts):
        idx = np.asarray(part, dtype=np.int64)
        sizes[client] = len(idx)
        if len(idx):
            counts[client] = np.bincount(y[idx], minlength=num_classes)[:num_classes]
    entropies = np.zeros(len(parts), dtype=np.float64)
    if num_classes > 1:
        for client, row in enumerate(counts):
            if sizes[client] > 0:
                probs = row / sizes[client]
                positive = probs[probs > 0]
                entropies[client] = -np.sum(positive * np.log(positive)) / np.log(num_classes)
    mean_size = float(sizes.mean()) if len(sizes) else 0.0
    return {
        "counts": counts.tolist(),
        "sizes": sizes.tolist(),
        "mean_entropy": float(entropies.mean()) if len(entropies) else 0.0,
        "missing": int(np.sum(counts == 0)),
        "size_cv": float(np.std(sizes, ddof=1) / mean_size) if len(sizes) > 1 and mean_size else 0.0,
    }
