"""Replay all counties with the original settings. Save the monthly panel."""
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
from hashlib import sha256
from itertools import repeat
from pathlib import Path

import numpy as np

from replay import DATA, SCORE_START, read_series, replay

PANEL = Path("output/panel.npz")


@contextmanager
def load_panel(path=PANEL, source=DATA):
    with np.load(path) as panel:
        if ("source_sha256" not in panel.files
                or panel["source_sha256"].item() != sha256(source.read_bytes()).hexdigest()):
            raise ValueError("Missing or stale CSV fingerprint. Rebuild with uv run panel.py")
        yield panel


def evaluate(months, rates):
    return [tuple(row.values()) for row in replay(months, rates) if row["month"] >= SCORE_START]


def build_panel(months, series, pool):
    fields = list(next(replay(months, next(iter(series.values())))))
    dtype = [(name, "U7" if name == "month" else float) for name in fields]
    rows = pool.map(evaluate, repeat(months), series.values(), chunksize=8)
    return np.array(list(rows), dtype=dtype)


if __name__ == "__main__":
    fingerprint = sha256(DATA.read_bytes()).hexdigest()
    months, series = read_series(DATA)
    with ProcessPoolExecutor(max_workers=4) as pool:
        panel = build_panel(months, series, pool)
    if sha256(DATA.read_bytes()).hexdigest() != fingerprint:
        raise ValueError("CSV changed during replay. Run uv run panel.py again")
    PANEL.parent.mkdir(exist_ok=True)
    np.savez(PANEL, source_sha256=fingerprint, codes=list(series),
             **{name: panel[name] for name in panel.dtype.names})
    print("County-month panel", panel.shape)
