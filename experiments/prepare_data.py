"""Download the raw datasets used by semifl. Run from the repository root:

    python experiments/prepare_data.py [--dataset all|fashion|cifar10|har]

Every transfer goes to a temporary ``.part`` file and is renamed only after a
complete download, so a later loader never sees a half-written archive.
"""
from __future__ import annotations

import argparse
import hashlib
import shutil
import urllib.parse
import urllib.request
from pathlib import Path

FASHION_BASE_URL = "https://raw.githubusercontent.com/zalandoresearch/fashion-mnist/master/data/fashion/"
FASHION_FILES = (
    "train-images-idx3-ubyte.gz",
    "train-labels-idx1-ubyte.gz",
    "t10k-images-idx3-ubyte.gz",
    "t10k-labels-idx1-ubyte.gz",
)
# The Toronto host is authoritative but can be very slow or unavailable from
# university networks. This public mirror is byte-identical (official MD5:
# c58f30108f718f92721af3b95e74349a) and keeps a fresh clone reproducible.
CIFAR_URL = "https://huggingface.co/datasets/VerisimilitudeX/cifar10/resolve/main/cifar-10-python.tar.gz"
HAR_URL = "https://archive.ics.uci.edu/static/public/240/human+activity+recognition+using+smartphones.zip"
SOURCES = {
    "fashion": [(FASHION_BASE_URL + name, name) for name in FASHION_FILES],
    "cifar10": [(CIFAR_URL, "cifar-10-python.tar.gz")],
    "har": [(HAR_URL, "har.zip")],
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def download(url: str, target: Path) -> None:
    target = Path(target)
    if urllib.parse.urlsplit(url).scheme != "https":
        raise ValueError(f"refusing non-HTTPS source: {url}")
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.is_file() and target.stat().st_size > 0:
        print(f"[prepare] source: {url}")
        print(f"[prepare] {target}: {target.stat().st_size} bytes (already present)")
        print(f"[prepare] sha256: {sha256(target)}", flush=True)
        return

    temporary = target.with_name(target.name + ".part")
    print(f"[prepare] source: {url}")
    print(f"[prepare] downloading to {temporary}", flush=True)
    try:
        with urllib.request.urlopen(url, timeout=600) as response, open(temporary, "wb") as handle:
            shutil.copyfileobj(response, handle)
        if temporary.stat().st_size == 0:
            raise OSError(f"empty download from {url}")
        temporary.replace(target)
    finally:
        if temporary.exists():
            temporary.unlink()
    print(f"[prepare] {target}: {target.stat().st_size} bytes")
    print(f"[prepare] sha256: {sha256(target)}", flush=True)


def prepare(dataset: str, root: str = "data") -> None:
    names = tuple(SOURCES) if dataset == "all" else (dataset,)
    for name in names:
        for url, filename in SOURCES[name]:
            download(url, Path(root) / "raw" / filename)


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description="Download the raw semifl datasets")
    parser.add_argument("--dataset", choices=("all", "fashion", "cifar10", "har"), default="all")
    args = parser.parse_args(argv)
    prepare(args.dataset)


if __name__ == "__main__":
    main()
