"""Extract an exact event grid from audit.py CSV without rounding or interpolation."""
import argparse
import csv
from math import isfinite
from pathlib import Path


def extract(src, origin_ns, step_ms, count):
    if step_ms <= 0 or count <= 0:
        raise ValueError('step and count must be positive')
    samples = {}
    last = None
    with src.open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            t, q = int(row['header_ns']), float(row['boom_rad'])
            if t <= 0 or (last is not None and t <= last) or not isfinite(q):
                raise ValueError('invalid state or non-increasing header time')
            samples[t] = q
            last = t
    grid = []
    for i in range(count):
        ms = i * step_ms
        t = origin_ns + ms * 1_000_000
        if t not in samples:
            raise ValueError(f'no exact sample at event_ms={ms}; check alignment')
        grid.append((ms, samples[t]))
    return grid


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('result', type=Path)
    parser.add_argument('--origin-ns', required=True, type=int)
    parser.add_argument('--step-ms', required=True, type=int)
    parser.add_argument('--count', required=True, type=int)
    args = parser.parse_args()
    rows = extract(args.source, args.origin_ns, args.step_ms, args.count)
    with args.result.open('x', encoding='utf-8', newline='') as f:
        out = csv.writer(f)
        out.writerow(['event_ms', 'boom_rad'])
        out.writerows(rows)
    print(f'rows={len(rows)} first_ms={rows[0][0]} last_ms={rows[-1][0]}')
