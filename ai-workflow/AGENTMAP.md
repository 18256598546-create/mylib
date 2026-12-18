# AgentMap

AgentMap previews local instruction-file locations and byte sizes along a
single path. It is a standalone, read-only Python 3.8+ CLI for POSIX systems
with directory-relative and no-follow filesystem operations. It uses only
the standard library.

```sh
python3 agentmap.py --root /path/to/project src/module.py
```

The target must be an existing regular file or directory, relative to the
explicit root. Use `.` to preview the root itself. AgentMap checks the root,
then each directory down to the target directory (the containing directory
if the target is a file; that parent is a hypothetical start directory). Each directory contributes at most one regular
file: `AGENTS.override.md` if present, otherwise `AGENTS.md`. Non-regular
instruction entries, including symlinks, are ignored. Each output row is
`size-in-bytes<TAB>root-relative-path`. No matches means no rows. The tool
rejects absolute targets, any `..` component, and symlinked root or target
components. Invalid or inaccessible paths exit with status 2.

AgentMap does not open instruction files to read their bodies, modify the
tree, or execute anything it discovers. The report is a filesystem preview,
not an authoritative account of instructions loaded by Codex or other
agents. It doesn't check global instructions, alternate filenames, load
budgets, file contents or actual runtime behavior. This preview lists zero-byte files
like any other candidate; Codex may skip empty instruction files. For Codex runtime
behavior, see [Custom instructions with AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md).

## Synthetic demo

Run from the directory containing `agentmap.py`:

```sh
demo=$(mktemp -d)
mkdir -p "$demo/project/src"
printf 'root\n' > "$demo/project/AGENTS.md"
printf 'ignored\n' > "$demo/project/src/AGENTS.md"
printf 'local\n' > "$demo/project/src/AGENTS.override.md"
touch "$demo/project/src/example.py"
python3 agentmap.py --root "$demo/project" src/example.py
```

Expected output (columns separated by tabs):

```text
5	AGENTS.md
6	src/AGENTS.override.md
```

On systems where the temporary directory path is itself a symlink, use
`demo=$(cd "$demo" && pwd -P)` before passing it to AgentMap.

## Tests

```sh
python3 -B -m unittest -v
```

MIT licensed; see [LICENSE](LICENSE).
