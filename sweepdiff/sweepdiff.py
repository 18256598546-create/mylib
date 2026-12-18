#!/usr/bin/env python3
"""Compare two numerical CSV exports by exact, optionally compound row keys."""
import argparse
import csv
from decimal import Decimal, InvalidOperation, localcontext
import sys


def number(text):
    if len(text) > 256:
        raise ValueError("numeric fields must be at most 256 characters")
    try:
        value = Decimal(text)
    except InvalidOperation:
        raise ValueError("expected a finite decimal number") from None
    if not value.is_finite():
        raise ValueError("expected a finite decimal number")
    if not value:
        return Decimal(0)
    if len(value.as_tuple().digits) > 100 or abs(value.adjusted()) > 1000:
        raise ValueError("number exceeds the supported 100 digits or exponent range")
    return value


def load(path, keys, columns):
    rows = {}
    with open(path, encoding="utf-8-sig", newline="") as source:
        records = csv.reader(source, strict=True)
        header = next(records, [])
        if not header or any(not name for name in header) or len(set(header)) != len(header):
            raise ValueError(f"{path}: empty or invalid CSV header")
        missing = [name for name in keys + columns if name not in header]
        if missing:
            raise ValueError(f"{path}: missing columns {missing!r}")
        key_idx = [header.index(name) for name in keys]
        val_idx = [header.index(name) for name in columns]
        for row in records:
            if not row:
                continue
            location = f"{path}:{records.line_num}"
            if len(row) != len(header):
                raise ValueError(f"{location}: expected {len(header)} fields, got {len(row)}")
            key = tuple(row[i] for i in key_idx)
            if any(not part for part in key):
                raise ValueError(f"{location}: empty key field")
            if key in rows:
                raise ValueError(f"{location}: duplicate key {key!r}")
            try:
                rows[key] = tuple(number(row[i]) for i in val_idx)
            except ValueError as exc:
                raise ValueError(f"{location}: {exc}") from None
    if not rows:
        raise ValueError(f"{path}: no data rows")
    return rows


def compare(baseline, candidate, columns, absolute, relative, limit):
    missing = sorted(baseline.keys() - candidate.keys())
    extra = sorted(candidate.keys() - baseline.keys())
    shared = sorted(baseline.keys() & candidate.keys())
    shown = 0
    bad = 0

    def detail(message):
        nonlocal shown
        if shown < limit:
            print(message)
            shown += 1

    for key in missing:
        detail(f"missing candidate key={key!r}")
    for key in extra:
        detail(f"extra candidate key={key!r}")
    with localcontext() as context:
        context.prec = 2400
        for key in shared:
            for column, ref, val in zip(columns, baseline[key], candidate[key]):
                delta = abs(val - ref)
                tolerance = max(absolute, relative * abs(ref))
                if delta > tolerance:
                    bad += 1
                    detail(f"key={key!r} column={column!r} baseline={ref} candidate={val}"
                           f" delta={delta} tolerance={tolerance}")
    total = len(missing) + len(extra) + bad
    if total > shown:
        print(f"{total - shown} additional differences omitted")
    print(f"{'FAIL' if total else 'PASS'} | matched rows: {len(shared)}"
          f" | values compared: {len(shared) * len(columns)} | out of tolerance: {bad}"
          f" | missing: {len(missing)} | extra: {len(extra)}")
    return int(bool(total))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline")
    parser.add_argument("candidate")
    parser.add_argument("--key", action="append", required=True, help="key column (repeatable)")
    parser.add_argument("--value", action="append", required=True, help="numeric column (repeatable)")
    parser.add_argument("--abs-tol", default="0", help="absolute tolerance (default: 0)")
    parser.add_argument("--rel-tol", default="0", help="relative fraction, e.g. 0.01 (default: 0)")
    parser.add_argument("--limit", type=int, default=20, help="max printed differences (default: 20)")
    args = parser.parse_args(argv)
    try:
        columns = args.key + args.value
        if len(columns) != len(set(columns)):
            raise ValueError("each selected column must be unique")
        absolute, relative = number(args.abs_tol), number(args.rel_tol)
        if min(absolute, relative, args.limit) < 0:
            raise ValueError("tolerances and limit must be nonnegative")
        baseline = load(args.baseline, args.key, args.value)
        candidate = load(args.candidate, args.key, args.value)
        return compare(baseline, candidate, args.value, absolute, relative, args.limit)
    except (OSError, ValueError, csv.Error) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
