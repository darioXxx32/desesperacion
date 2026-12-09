"""CPU and RAM in use on this host, for the adaptive score. psutil is optional."""
from __future__ import annotations

try:
    import psutil
except ImportError:  # pragma: no cover - depends on the environment
    psutil = None


SAMPLE_S = 0.1


def sample() -> tuple[float | None, float | None]:
    """(cpu %, ram %) now, or (None, None) without psutil: never an invented value."""
    if psutil is None:
        return None, None
    # A blocking 0.1 s window: a non-blocking reading right after the node starts would return 0 %.
    return float(psutil.cpu_percent(interval=SAMPLE_S)), float(psutil.virtual_memory().percent)
