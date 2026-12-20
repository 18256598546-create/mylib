# UART Wave Clinic · UART 波形诊所

An offline 8-N-1 UART waveform viewer for FPGA and digital logic labs. See individual bit-center samples, the decoded byte, and whether the stop bit was high. No account, network access, or dependencies are needed to use the page.

## Try it / 快速试用

1. Download this directory and open [index.html](index.html) in a browser.
2. The built-in example shows two valid frames and one framing error. Select a frame number to inspect it.
3. For simulator data, import [uart_50mhz_9600.csv](uart_50mhz_9600.csv) and choose 9600 baud. At the correct rate the frames are:

| Frame | Byte | Stop bit | Result |
| --- | --- | --- | --- |
| 1 | 0x55 | 1 | Valid |
| 2 | 0x41 | 1 | Valid |
| 3 | 0x00 | 0 | Deliberate framing error |

解压后用浏览器打开 index.html。导入仿真 CSV，点第 3 帧，在 STOP 标签上方能看到停止位采样落在低电平。

## Capture format and scope

CSV header: `time_s,level`. Timestamps are strictly increasing nonnegative seconds; use binary logic levels 0 or 1. The decoder assumes idle-high, non-inverted UART, eight bits LSB first, no parity, and one stop bit. It finds falling edges, checks the start bit halfway in, and samples data and stop bits at their centers. The previous sample is held between records; use sufficiently dense samples or accurate edge timestamps. A low stop bit is a symptom rather than proof of a specific hardware fault. This is not an automatic baud detector or a generic logic analyzer.

## Reproduce and test

The CSV was exported from a **ModelSim Altera 10.1d RTL simulation**, not measured on a board. The testbench uses a 50 MHz clock with 5,208 clock cycles per UART bit. In a ModelSim terminal, from `hdl/`, run `vsim -c -do simulate.do`. It exports the CSV into that directory.

Run the 18 automated checks with Node.js 24 or later:

```sh
node --test test.cjs ui.test.cjs modelsim.test.cjs
```

The test suite includes positive and negative cases for the ModelSim capture and script-level checks of the offline page. `layout.html` is the HTML template; inserting `uart.js` at the core marker produces the self-contained `index.html`. The UI tests do not replace device-level verification.

[MIT license](LICENSE).
