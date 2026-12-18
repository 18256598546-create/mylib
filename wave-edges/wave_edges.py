"""Analyze rising threshold crossings in sampled CSV data."""
import argparse
import csv
import json
import math


def finite(value, label):
    try:
        number = float(value)
    except ValueError:
        raise ValueError(f"{label} must be a finite number") from None
    if not math.isfinite(number):
        raise ValueError(f"{label} must be a finite number")
    return number


def fraction_below(low, high, threshold):
    # Halve first only if ordinary subtraction would overflow.
    if not math.isfinite(high - low):
        low, high, threshold = low / 2, high / 2, threshold / 2
    return (threshold - low) / (high - low)


def read_edges(path, time_name, signal_name, threshold):
    if time_name == signal_name:
        raise ValueError("time and signal column names must differ")
    with open(path, encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, strict=True)
        headers = next(reader, [])
        if not headers or any(not col.strip() for col in headers):
            raise ValueError("CSV must have named columns")
        if len(set(headers)) != len(headers):
            raise ValueError("CSV column names must be unique")
        if time_name not in headers or signal_name not in headers:
            raise ValueError("requested time and signal columns must both exist")
        ti, si = headers.index(time_name), headers.index(signal_name)
        count, prev_t = 0, None
        below = plateau = None
        edges = []
        for row in reader:
            label = f"line {reader.line_num}"
            if len(row) != len(headers):
                raise ValueError(f"{label}: wrong number of fields")
            t = finite(row[ti], f"{label}: {time_name}")
            v = finite(row[si], f"{label}: {signal_name}")
            if prev_t is not None and t <= prev_t:
                raise ValueError(f"{label}: time must be strictly increasing")
            if v < threshold:
                below, plateau = (t, v), None
            elif v == threshold:
                if below is not None and plateau is None:
                    plateau = t
            else:
                if below is not None:
                    t0, v0 = below
                    f = fraction_below(v0, v, threshold)
                    dt = t - t0
                    crossing = (t0 + f * dt if math.isfinite(dt)
                                else (1 - f) * t0 + f * t)
                    edges.append(crossing if plateau is None else plateau)
                below = plateau = None
            count += 1
            prev_t = t
    if count < 2:
        raise ValueError("at least two sample rows are required")
    return count, edges


def summarize(count, edges, threshold):
    periods = [b - a for a, b in zip(edges, edges[1:])]
    if any(not math.isfinite(p) or p <= 0 for p in periods):
        raise ValueError("edge spacing is outside supported numeric precision")
    rates = [1 / p for p in periods]
    if any(not math.isfinite(r) for r in rates):
        raise ValueError("cycle frequency is outside supported numeric range")
    mean_rate = None
    if len(periods) >= 2:
        # Scale before subtracting to avoid a span overflow.
        mean_period = edges[-1] / len(periods) - edges[0] / len(periods)
        if mean_period <= 0 or not math.isfinite(1 / mean_period):
            raise ValueError("average frequency is outside supported numeric range")
        mean_rate = 1 / mean_period
    return dict(samples=count, threshold=threshold, rising_edges_s=edges,
                complete_cycles=len(periods), periods_s=periods,
                cycle_frequencies_hz=rates, mean_frequency_hz=mean_rate)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file", help="UTF-8 comma-separated input file")
    parser.add_argument("--time", required=True, help="exact time column name; values in seconds")
    parser.add_argument("--signal", required=True, help="exact signal column name")
    parser.add_argument("--threshold", required=True, help="threshold in signal units")
    args = parser.parse_args()
    try:
        threshold = finite(args.threshold, "threshold")
        count, edges = read_edges(args.csv_file, args.time, args.signal, threshold)
        report = summarize(count, edges, threshold)
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
