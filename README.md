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

Each tool folder includes a one-command example, tests, and an MIT license. The CSV examples are synthetic.

中文：四个无需额外依赖的小工具：对比仿真扫参结果、从波形算频率、测量波形进入误差带的时间、对 CSV 整行去重。每个目录都有示例和运行方法。

Also here: [小问题博物馆 / Little Question Museum](little-question-museum/).
