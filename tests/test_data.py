"""Tests for the data track: fixtures only, no downloads and no data files."""
from __future__ import annotations

import contextlib
import gzip
import hashlib
import io
import pickle
import struct
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

import numpy as np

from semifl.data import (
    _archive_members,
    _cifar_batch,
    _restricted_unpickle,
    _split_indices,
    dirichlet_partition,
    load_dataset,
    partition_stats,
)


class ArchiveMemoryTests(unittest.TestCase):
    def test_har_does_not_read_unused_inertial_signals(self):
        for nested in (False, True):
            with self.subTest(nested=nested), tempfile.TemporaryDirectory() as tmp:
                payload = io.BytesIO()
                with zipfile.ZipFile(payload, 'w') as inner:
                    inner.writestr('UCI HAR Dataset/train/X_train.txt', '1 2\n')
                    inner.writestr('UCI HAR Dataset/train/Inertial Signals/unused.txt', 'unused')
                path = Path(tmp) / 'har.zip'
                if nested:
                    with zipfile.ZipFile(path, 'w') as outer:
                        outer.writestr('UCI HAR Dataset.zip', payload.getvalue())
                else:
                    path.write_bytes(payload.getvalue())
                original = zipfile.ZipFile.read
                seen = []
                def track(archive, name, *args, **kwargs):
                    seen.append(name.filename if isinstance(name, zipfile.ZipInfo) else name)
                    return original(archive, name, *args, **kwargs)
                with mock.patch.object(zipfile.ZipFile, 'read', track):
                    members = _archive_members(path, ('train/X_train.txt',))
                self.assertEqual(list(members.values()), [b'1 2\n'])
                self.assertFalse(any('unused' in name for name in seen))


def _write_idx_images(path: Path, X: np.ndarray) -> None:
    X = np.asarray(X, dtype=np.uint8)
    count, rows, cols = X.shape
    with gzip.open(path, "wb") as handle:
        handle.write(struct.pack(">IIII", 2051, count, rows, cols))
        handle.write(X.tobytes())


def _write_idx_labels(path: Path, y: np.ndarray) -> None:
    y = np.asarray(y, dtype=np.uint8)
    with gzip.open(path, "wb") as handle:
        handle.write(struct.pack(">II", 2049, len(y)))
        handle.write(y.tobytes())


def _make_fashion(root: Path, n_train: int = 40, n_test: int = 12) -> None:
    raw = root / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(41)
    X_train = rng.integers(0, 256, size=(n_train, 28, 28), dtype=np.uint8)
    X_test = rng.integers(0, 256, size=(n_test, 28, 28), dtype=np.uint8)
    y_train = np.arange(n_train) % 10
    y_test = np.arange(n_test) % 10
    _write_idx_images(raw / "train-images-idx3-ubyte.gz", X_train)
    _write_idx_labels(raw / "train-labels-idx1-ubyte.gz", y_train)
    _write_idx_images(raw / "t10k-images-idx3-ubyte.gz", X_test)
    _write_idx_labels(raw / "t10k-labels-idx1-ubyte.gz", y_test)


def _add_tar_member(archive: tarfile.TarFile, name: str, payload: bytes) -> None:
    info = tarfile.TarInfo(name)
    info.size = len(payload)
    archive.addfile(info, io.BytesIO(payload))


def _make_cifar(root: Path, per_batch: int = 2, n_test: int = 6) -> None:
    raw = root / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(42)
    with tarfile.open(raw / "cifar-10-python.tar.gz", "w:gz") as archive:
        for batch in range(1, 6):
            data = rng.integers(0, 256, size=(per_batch, 3072), dtype=np.uint8)
            labels = (np.arange(per_batch) + batch) % 10
            payload = pickle.dumps({b"data": data, b"labels": labels}, protocol=2)
            _add_tar_member(archive, f"cifar-10-batches-py/data_batch_{batch}", payload)
        data = rng.integers(0, 256, size=(n_test, 3072), dtype=np.uint8)
        labels = np.arange(n_test) % 10
        payload = pickle.dumps({"data": data, "labels": labels}, protocol=2)
        _add_tar_member(archive, "cifar-10-batches-py/test_batch", payload)


def _text(values: np.ndarray, fmt: str) -> bytes:
    buffer = io.StringIO()
    np.savetxt(buffer, values, fmt=fmt)
    return buffer.getvalue().encode("utf-8")


def _make_har(root: Path, n_train: int = 24, n_test: int = 12, n_features: int = 8) -> None:
    raw = root / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    base = np.arange(1, n_features + 1, dtype=np.float32)
    X_train = np.tile(base, (n_train, 1))
    X_test = np.tile(base + 10.0, (n_test, 1))
    y_train = (np.arange(n_train) % 6 + 1).astype(np.int64)
    y_test = (np.arange(n_test) % 6 + 1).astype(np.int64)
    inner_buffer = io.BytesIO()
    with zipfile.ZipFile(inner_buffer, "w") as inner:
        inner.writestr("UCI HAR Dataset/train/X_train.txt", _text(X_train, "%.6f"))
        inner.writestr("UCI HAR Dataset/train/y_train.txt", _text(y_train, "%d"))
        inner.writestr("UCI HAR Dataset/test/X_test.txt", _text(X_test, "%.6f"))
        inner.writestr("UCI HAR Dataset/test/y_test.txt", _text(y_test, "%d"))
    with zipfile.ZipFile(raw / "har.zip", "w") as outer:
        outer.writestr("UCI HAR Dataset.zip", inner_buffer.getvalue())


class PrepareTests(unittest.TestCase):
    def test_download_is_atomic_and_skips_existing(self) -> None:
        from experiments.prepare_data import download as download_file

        class Response(io.BytesIO):
            def __enter__(self):
                return self

            def __exit__(self, *exc_info):
                self.close()

        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "raw" / "archive.bin"
            payload = b"tiny-download-payload"
            output = io.StringIO()
            with mock.patch("urllib.request.urlopen", return_value=Response(payload)) as opened:
                with contextlib.redirect_stdout(output):
                    download_file("https://example.test/archive.bin", target)

            self.assertEqual(target.read_bytes(), payload)
            self.assertFalse(target.with_name(target.name + ".part").exists())
            self.assertEqual(opened.call_count, 1)
            text = output.getvalue()
            self.assertIn("https://example.test/archive.bin", text)
            self.assertIn(f"{len(payload)} bytes", text)
            self.assertIn(hashlib.sha256(payload).hexdigest(), text)

            with mock.patch("urllib.request.urlopen", side_effect=AssertionError("network")):
                with contextlib.redirect_stdout(io.StringIO()):
                    download_file("https://example.test/archive.bin", target)

            failed_target = Path(tmp) / "raw" / "failed.bin"
            with contextlib.redirect_stdout(io.StringIO()):
                with mock.patch("urllib.request.urlopen", return_value=Response(b"partial")):
                    with mock.patch("shutil.copyfileobj", side_effect=OSError("broken transfer")):
                        with self.assertRaises(OSError):
                            download_file("https://example.test/failed.bin", failed_target)
            self.assertFalse(failed_target.exists())
            self.assertFalse(failed_target.with_name(failed_target.name + ".part").exists())


class DatasetTests(unittest.TestCase):
    def test_fashion_loader_and_normalisation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_fashion(root)
            bundle = load_dataset("fashion", seed=3, max_train=20, root=tmp)

            self.assertEqual(bundle.name, "fashion")
            self.assertEqual(bundle.num_classes, 10)
            self.assertEqual(bundle.input_shape, (1, 28, 28))
            self.assertEqual(len(bundle.X_train), 20)
            self.assertEqual(len(bundle.X_val), 20)
            self.assertEqual(len(bundle.X_test), 12)
            self.assertEqual(bundle.X_train.dtype, np.float32)
            self.assertEqual(bundle.y_train.dtype, np.int64)
            self.assertTrue(np.allclose(bundle.X_train.mean(axis=(0, 2, 3)), 0.0, atol=1e-5))
            self.assertTrue(np.allclose(bundle.X_train.std(axis=(0, 2, 3)), 1.0, atol=1e-5))

    def test_image_normalisation_uses_train_statistics(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw = root / "raw"
            raw.mkdir()
            X_train = np.zeros((20, 28, 28), dtype=np.uint8)
            X_test = np.full((6, 28, 28), 200, dtype=np.uint8)
            y_train = np.arange(20) % 10
            y_test = np.arange(6) % 10
            _write_idx_images(raw / "train-images-idx3-ubyte.gz", X_train)
            _write_idx_labels(raw / "train-labels-idx1-ubyte.gz", y_train)
            _write_idx_images(raw / "t10k-images-idx3-ubyte.gz", X_test)
            _write_idx_labels(raw / "t10k-labels-idx1-ubyte.gz", y_test)

            bundle = load_dataset("fashion", seed=4, max_train=10, root=tmp)
            self.assertTrue(np.allclose(bundle.X_train, 0.0))
            self.assertTrue(np.allclose(bundle.X_val, 0.0))
            self.assertTrue(np.all(np.isfinite(bundle.X_test)))
            self.assertFalse(np.allclose(bundle.X_test, 0.0))

    def test_cifar_loader_and_channel_first_rows(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_cifar(root)
            bundle = load_dataset("cifar10", seed=2, max_train=6, root=tmp)

            self.assertEqual(bundle.name, "cifar10")
            self.assertEqual(bundle.num_classes, 10)
            self.assertEqual(bundle.input_shape, (3, 32, 32))
            self.assertEqual(bundle.X_train.shape, (6, 3, 32, 32))
            self.assertEqual(len(bundle.X_val), 4)
            self.assertEqual(len(bundle.X_test), 6)

            data = np.zeros((2, 3072), dtype=np.uint8)
            data[:, :1024] = 10
            data[:, 1024:2048] = 20
            data[:, 2048:] = 30
            raw = _restricted_unpickle(pickle.dumps({b"data": data, b"labels": [0, 1]}))
            images, labels = _cifar_batch(
                pickle.dumps({b"data": raw[b"data"], b"labels": raw[b"labels"]})
            )
            self.assertEqual(images.shape, (2, 3, 32, 32))
            self.assertEqual(float(images[:, 0].mean()), 10.0)
            self.assertEqual(float(images[:, 1].mean()), 20.0)
            self.assertEqual(float(images[:, 2].mean()), 30.0)
            np.testing.assert_array_equal(labels, [0, 1])

    def test_har_loader_nested_zip_and_train_only_normalisation(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_har(root)
            bundle = load_dataset("har", seed=1, max_train=12, root=tmp)

            self.assertEqual(bundle.name, "har")
            self.assertEqual(bundle.num_classes, 6)
            self.assertEqual(bundle.input_shape, (8,))
            self.assertEqual(len(bundle.X_train), 12)
            self.assertEqual(len(bundle.X_val), 12)
            self.assertEqual(len(bundle.X_test), 12)
            self.assertEqual(int(bundle.y_train.min()), 0)
            self.assertEqual(int(bundle.y_test.max()), 5)
            self.assertTrue(np.allclose(bundle.X_train.mean(axis=0), 0.0, atol=1e-5))
            self.assertTrue(np.all(np.isfinite(bundle.X_test)))
            self.assertFalse(np.allclose(bundle.X_test, 0.0))

    def test_synthetic_is_deterministic_and_learnable(self) -> None:
        first = load_dataset("synthetic", seed=5, max_train=3000)
        second = load_dataset("synthetic", seed=5, max_train=3000)

        self.assertEqual(first.name, "synthetic")
        self.assertEqual(first.num_classes, 6)
        self.assertEqual(first.input_shape, (1, 8, 8))
        self.assertEqual(len(first.X_train) + len(first.X_val), 3000)
        self.assertEqual(len(first.X_test), 600)
        self.assertEqual(len(np.unique(first.y_train)), 6)
        self.assertEqual(len(np.unique(first.y_test)), 6)
        self.assertTrue(np.allclose(first.X_train.mean(axis=(0, 2, 3)), 0.0, atol=1e-5))
        np.testing.assert_array_equal(first.X_train, second.X_train)
        np.testing.assert_array_equal(first.y_train, second.y_train)
        np.testing.assert_array_equal(first.X_test, second.X_test)

    def test_split_is_stratified_and_disjoint(self) -> None:
        y = np.arange(100) % 10
        train, val = _split_indices(y, 80, seed=7)
        self.assertEqual(len(train), 80)
        self.assertEqual(len(val), 20)
        self.assertEqual(len(np.intersect1d(train, val)), 0)
        np.testing.assert_array_equal(np.sort(np.concatenate([train, val])), np.arange(100))
        np.testing.assert_array_equal(np.bincount(y[train], minlength=10), np.full(10, 8))
        np.testing.assert_array_equal(np.bincount(y[val], minlength=10), np.full(10, 2))

        fallback_train, fallback_val = _split_indices(y, 100, seed=7)
        self.assertEqual(len(fallback_train), 90)
        self.assertEqual(len(fallback_val), 10)
        self.assertEqual(len(np.intersect1d(fallback_train, fallback_val)), 0)

    def test_missing_files_name_the_prepare_script(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("fashion", "cifar10", "har"):
                with self.subTest(name=name):
                    with self.assertRaisesRegex(FileNotFoundError, "prepare_data.py"):
                        load_dataset(name, root=tmp)

    def test_forbidden_pickle_global_is_refused(self) -> None:
        class Evil:
            def __reduce__(self):
                return (eval, ("1 + 1",))

        payload = pickle.dumps(Evil(), protocol=2)
        with self.assertRaises(pickle.UnpicklingError):
            _restricted_unpickle(payload)

        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp) / "raw"
            raw.mkdir()
            with tarfile.open(raw / "cifar-10-python.tar.gz", "w:gz") as archive:
                _add_tar_member(archive, "cifar-10-batches-py/data_batch_1", payload)
            with self.assertRaises(pickle.UnpicklingError):
                load_dataset("cifar10", root=tmp)


class PartitionTests(unittest.TestCase):
    def test_dirichlet_is_exact_and_seeded(self) -> None:
        y = np.repeat(np.arange(6), 100)
        first = dirichlet_partition(y, 4, alpha=0.5, seed=9, min_size=10)
        second = dirichlet_partition(y, 4, alpha=0.5, seed=9, min_size=10)

        self.assertEqual(len(first), 4)
        self.assertTrue(all(len(part) >= 10 for part in first))
        joined = np.concatenate(first)
        np.testing.assert_array_equal(np.sort(joined), np.arange(len(y)))
        for left, right in zip(first, second):
            np.testing.assert_array_equal(left, right)

    def test_min_size_failure(self) -> None:
        with self.assertRaises(ValueError):
            dirichlet_partition(np.arange(20), 4, alpha=0.5, seed=0, min_size=100)

    def test_entropy_orders_alphas(self) -> None:
        y = np.repeat(np.arange(6), 200)
        entropies = []
        for alpha in (0.1, 1.0, 10.0):
            parts = dirichlet_partition(y, 4, alpha=alpha, seed=123, min_size=5)
            entropies.append(partition_stats(y, parts, 6)["mean_entropy"])
        self.assertEqual(entropies, sorted(entropies))
        self.assertLess(entropies[0], entropies[-1])

    def test_partition_stats(self) -> None:
        y = np.array([0, 0, 1, 1, 2])
        parts = [np.array([0, 1]), np.array([2, 3]), np.array([4])]
        stats = partition_stats(y, parts, 3)

        self.assertEqual(stats["counts"], [[2, 0, 0], [0, 2, 0], [0, 0, 1]])
        self.assertEqual(stats["sizes"], [2, 2, 1])
        self.assertEqual(stats["missing"], 6)
        self.assertAlmostEqual(stats["mean_entropy"], 0.0)
        self.assertAlmostEqual(stats["size_cv"], float(np.std([2, 2, 1], ddof=1) / np.mean([2, 2, 1])))

        mixed_y = np.array([0, 0, 1, 1, 2, 2, 2, 2])
        mixed_parts = [np.array([0, 1, 2, 3]), np.array([4, 5, 6, 7])]
        mixed = partition_stats(mixed_y, mixed_parts, 3)
        self.assertEqual(mixed["size_cv"], 0.0)
        expected = (np.log(2) / np.log(3)) / 2
        self.assertAlmostEqual(mixed["mean_entropy"], float(expected))


if __name__ == "__main__":
    unittest.main()
