# WaveEdges

Measure rising threshold crossings and edge-to-edge periods in transient
waveform CSV exports. WaveEdges reads the file locally and prints JSON.
Python 3.8+; no third-party packages.

```sh
python wave_edges.py demo.csv --time time_s --signal voltage_v --threshold 0.5
```

The synthetic demo yields three crossings (0.5, 2.5 and 4.5 ms), two periods
of 2 ms, and an aggregate frequency of **500 Hz**. Supply a UTF-8 CSV with
a header and at least two sample rows. Column names are case-sensitive.
Times must be finite, strictly increasing, and **in seconds**. Signal and
threshold values must be finite. Other columns are ignored.

A crossing requires a below-threshold sample followed by an above-threshold
sample. Time is linearly interpolated. On an exact-threshold plateau between
below and above, the first plateau sample is used. A touch that returns below
or a leading plateau does not count.

`mean_frequency_hz` is cycles divided by time between first and last edges,
and is `null` for fewer than three edges. Noise can add crossings and sparse
sampling can miss them. This does not prove periodicity. Invalid input exits
with code 2 and prints a diagnostic to stderr.

中文：读取波形 CSV，按阈值找上升沿，计算周期与频率。数据在本地处理。

Tests: `python -m unittest -v` · [MIT license](LICENSE).
