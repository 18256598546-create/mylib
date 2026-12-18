# Local AI coding tools

Two read-only command-line tools for a practical question: what context am I about to give a coding agent? Run them locally, inspect their output, and share only what the task needs. Neither tool requires an AI account or uploads your files.

| Tool | What it tells you | Requirements |
| --- | --- | --- |
| [DiffBrief](DIFFBRIEF.md) | Which paths changed in Git, separated into staged, unstaged, untracked, and conflicts. No patch or source bodies in the report. | Python 3.8+ and Git |
| [AgentMap](AGENTMAP.md) | Where a repository has candidate `AGENTS.md` files along a path, and how large they are. No instruction bodies are opened. | Python 3.8+ on supported POSIX systems, including Linux/WSL |

## Before you hand a change back to an agent

1. Confirm the working directory and inspect the instruction candidates with AgentMap. Treat it as a preview, not a log of what a specific session loaded.
2. Run DiffBrief in a trusted Git checkout to spot unintended changes. Inspect filenames as well as content before sharing; names can be private too.
3. Share the smallest relevant reproduction: expected behavior, actual behavior, and the exact check you ran. Keep credentials and private inputs out.

Each linked guide includes a disposable example. Run both test suites with `python -B -m unittest -v` from this directory. [MIT license](LICENSE).

中文：一个看 AI 改了哪些文件，不输出源码；一个检查子目录里有哪些 `AGENTS.md` 候选文件，不读取正文。
