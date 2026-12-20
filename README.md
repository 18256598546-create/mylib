# mylib · Small tools for AI coding and simulation

## AI coding

- [DiffBrief](ai-workflow/DIFFBRIEF.md): check which files changed in Git without copying patches into a chat.
- [AgentMap](ai-workflow/AGENTMAP.md): preview repository instruction files along a target path.

See the [AI coding quick start](ai-workflow/).

## Simulation and measurement

Dependency-free command-line tools for checking simulation sweeps, measuring transient waveforms, and cleaning CSV exports. The Python and Node.js demos run locally and do not require a simulator license.

| Tool | When to use it | Synthetic demo |
| --- | --- | --- |
| [SweepDiff](sweepdiff/) | Compare two runs by corner, temperature, or any CSV key even if rows moved. | Finds a 0.3 mV change that exceeds a 0.1 mV limit. |
| [WaveEdges](wave-edges/) | Find rising threshold crossings, periods, and frequency. | 3 rising edges, 2 cycles, 500 Hz. |
| [SettleMeter](settle-meter/) | Measure the last entry into a tolerance band and check the recorded hold time. | Finds an interpolated entry at 2.5, with a hold of 1.5. |
| [CSV Row Dedupe](csv-row-dedupe/) | Remove exact duplicate data rows while preserving order (Node.js). | Cleans a sweep export with a repeated row. |
| [UART Wave Clinic](uart-wave-clinic/) | Inspect UART samples and flags in an offline browser. | Decode two valid bytes and one deliberate framing error from a ModelSim capture. |

Each tool folder includes a one-command example, tests, and an MIT license. Example CSVs are generated for demos or exported from a controlled simulation.

中文：无需额外依赖：对比扫参结果、从波形算频率、测量稳定时间、CSV 整行去重，以及 UART 离线解码。每个目录都有示例和运行方法。

Also here: [小问题博物馆 / Little Question Museum](little-question-museum/).
