# CSV Row Dedupe

Remove exact duplicate rows from simulator exports and other line-oriented CSV files. The first line stays as the header and the first occurrence of each data row wins. No third-party dependencies; tested with Node.js 24.

仿真导出的 CSV 若有重复行，可以用这个工具整行去重，保留表头和原有顺序。示例是合成数据。

## Try it

```sh
node main.mjs sample.csv result.csv
node --test test.mjs
```

The result should match [expected.csv](expected.csv). Choose a new output filename to avoid overwriting an existing output. For stdin/stdout, use `--stdin`; for batch conversion, use `--batch INPUT_DIR OUTPUT_DIR`.

## What counts as a duplicate?

- The entire line must match. Spaces, quoting, text case, and column order are significant.
- UTF-8 input supports LF and CRLF. Output uses LF. One extra empty row at the end is ignored; interior empty rows follow the usual dedupe rule.
- It does not support quoted fields spanning multiple lines, and does not compare columns independently. For comparing two runs by a key, use [SweepDiff](../sweepdiff/).
- Input and unique rows are held in memory. Test representative file sizes before using it on very large exports.

[MIT license](LICENSE).
