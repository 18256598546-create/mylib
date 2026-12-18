#!/usr/bin/env python3
"""Estimate when a recorded waveform finishes entering an inclusive band."""
import argparse
import csv
import math


def finite(number):
    value = float(number)
    if not math.isfinite(value):
        raise ValueError("expected a finite number")
    return value


def read_trace(path):
    with open(path, encoding="utf-8-sig", newline="") as handle:
        rows = csv.reader(handle, strict=True)
        try:
            header = next(rows, [])
            if len(header) != 2 or set(header) != {"time", "value"}:
                raise ValueError("CSV header must contain time and value")
            ti, vi = header.index("time"), header.index("value")
            previous = None
            for row in rows:
                if not row:
                    continue
                try:
                    if len(row) != 2:
                        raise ValueError("expected exactly two fields")
                    t, v = finite(row[ti]), finite(row[vi])
                    if previous is not None and t <= previous:
                        raise ValueError("time must be strictly increasing")
                except ValueError as exc:
                    raise ValueError(f"CSV line {rows.line_num}: {exc}") from exc
                previous = t
                yield t, v
        except csv.Error as exc:
            raise ValueError(f"CSV line {rows.line_num}: {exc}") from exc


def crossing(outside, inside, boundary):
    t0, v0 = outside
    t1, v1 = inside
    if v1 == boundary:
        return t1
    if math.isfinite(v1 - v0):
        ratio = (boundary - v0) / (v1 - v0)
    else:
        ratio = (boundary / 2 - v0 / 2) / (v1 / 2 - v0 / 2)
    return max(t0, min(t1, (1 - ratio) * t0 + ratio * t1))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", help="UTF-8 CSV with time,value columns")
    parser.add_argument("--target", required=True, type=finite)
    parser.add_argument("--tolerance", required=True, type=finite, help="absolute half-width")
    parser.add_argument("--min-hold", type=finite, default=0, help="minimum observed time in band")
    parser.add_argument("--interpolate", action="store_true", help="estimate entry between samples")
    args = parser.parse_args()
    if args.tolerance < 0 or args.min_hold < 0:
        parser.error("tolerance and minimum hold must be nonnegative")
    low, high = args.target - args.tolerance, args.target + args.tolerance
    if not math.isfinite(low) or not math.isfinite(high):
        parser.error("tolerance band bounds must be finite")

    last = outside = entry = None
    try:
        for t, v in read_trace(args.csv):
            last = t
            if not low <= v <= high:
                outside, entry = (t, v), None
            elif entry is None:
                entry = t
                if args.interpolate and outside is not None:
                    boundary = low if outside[1] < low else high
                    entry = crossing(outside, (t, v), boundary)
        if last is None:
            raise ValueError("CSV has no samples")
        if entry is not None and not math.isfinite(last - entry):
            raise ValueError("observed hold duration exceeds numeric range")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))

    if entry is None:
        print("Not observed: trace ends outside the band.")
        return 1
    hold = last - entry
    if hold < args.min_hold:
        print(f"Not observed: insufficient hold ({hold!r} < {args.min_hold!r}).")
        return 1
    print(f"Settling time: {entry!r}")
    print(f"Observed hold: {hold!r}")
    print("Based on recorded samples only; not proof of future settling.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
