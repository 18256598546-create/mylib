# SweepDiff

**Compare two CSV exports by test condition, not by row number.**

A simulation or benchmark can export the same conditions in a different order. SweepDiff aligns rows by the columns you choose, flags missing conditions, and tells you which values exceeded tolerance. No spreadsheet sorting or third-party packages required.

## Try it

Download this folder or clone the repository and enter `sweepdiff/`. With Python 3.8+:

```sh
python sweepdiff.py baseline.csv candidate.csv --key corner --key temp_c --value vref_v --abs-tol 0.0001
```

The included synthetic example has three conditions. One fails:

```text
key=('SS', '125') column='vref_v' baseline=1.14500 candidate=1.14470 delta=0.00030 tolerance=0.0001
FAIL | matched rows: 3 | values compared: 3 | out of tolerance: 1 | missing: 0 | extra: 0
```

The allowed difference is `max(abs_tol, rel_tol × abs(baseline))`. Both default to zero; use `--rel-tol 0.01` for 1%. A value exactly on the limit passes. Repeat `--value` to compare more columns with the same tolerance, or run the command separately when metrics have different units or tolerances.

- Keys compare as literal CSV strings: `25` and `25.0` are different keys. No resampling or interpolation.
- Missing or extra keys fail the comparison. Duplicate keys, missing columns, malformed rows, and non-finite numbers are input errors.
- Exit status: `0` within tolerance, `1` differences, `2` invalid input. `--limit` changes display only, not the verdict.
- UTF-8 CSV (BOM accepted). Inputs are read locally and never modified or uploaded.

## Tests and license

```sh
python -m unittest -v
```

[MIT](LICENSE). The included CSVs are synthetic examples, not real design or benchmark data.
