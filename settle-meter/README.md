# SettleMeter

Estimate when a recorded waveform entered a tolerance band for the last time.
Python 3.8+; no third-party packages or network access.

```sh
python settle_meter.py demo.csv --target 1 --tolerance 0.125
python settle_meter.py demo.csv --target 1 --tolerance 0.125 --interpolate --min-hold 1.25
```

Use a UTF-8 CSV with exactly `time` and `value` in either order and at least
one sample. Both columns must contain finite numbers, and time must increase
strictly. Times and hold durations use the CSV time unit; the output is a
timestamp, not an offset from the first row.

The inclusive band is `target ± tolerance` (absolute units, not a percentage).
Each out-of-band sample resets the hold. In the synthetic demo, the signal
enters at 1, exits at 2, and reenters at 3. The sampled result is **3.0**
with hold **1.0**; linear interpolation instead estimates **2.5** with hold
**1.5**. An optional minimum hold rejects a trace that ends too soon. An
already-in-band trace starts at the first recorded time.

Exit status: `0` result, `1` not observed (ends outside or insufficient hold),
`2` invalid input. Without a positive minimum hold, the last sample alone
can qualify. Floating-point rounding can affect decimal boundaries. A trace
can miss excursions between samples or after the recording ends.

中文：找出波形最后一次进入误差带的时间，可要求至少保持指定时长。

Tests: `python -m unittest -v` · [MIT license](LICENSE).
