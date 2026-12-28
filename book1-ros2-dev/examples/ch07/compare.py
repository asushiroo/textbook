"""Compare benchmark angles only at common, externally synchronized sample times."""
from csv import DictReader
from math import isfinite, sqrt
from pathlib import Path
from sys import argv


def load(path):
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        rows = [(int(row['event_ms']), float(row['boom_rad'])) for row in DictReader(f)]
    if not rows or any(not isfinite(q) for t, q in rows):
        raise ValueError('empty run or non-finite angle')
    if any(a[0] >= b[0] for a, b in zip(rows, rows[1:])):
        raise ValueError('event times must strictly increase')
    return rows


def compare(a, b):
    if [t for t, _ in a] != [t for t, _ in b]:
        raise ValueError('event times differ; align first')
    errors = [y - x for (_, x), (_, y) in zip(a, b)]
    return sqrt(sum(e*e for e in errors)/len(errors)), max(map(abs, errors))


if __name__ == '__main__':
    real, sim = map(load, argv[1:])
    rms, peak = compare(real, sim)
    print(f'n={len(real)} rmse_rad={rms:.6f} max_abs_rad={peak:.6f}')
