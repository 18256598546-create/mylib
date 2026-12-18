# DiffBrief

DiffBrief prints a local Markdown inventory of Git changes for review. It
reports staged changes, unstaged changes, untracked files, and unresolved
conflicts separately. A path can appear in both change sections. A detected
rename lists both the original and new paths. DiffBrief never prints patches
or source bodies. DiffBrief does not upload anything or intentionally write to the repository,
and disables Git's optional locks. Use it only in a trusted Git checkout:
Git operations can be affected by local Git configuration. No source bodies
are printed, but Git may still need to read working-tree files. Ignored files and changes inside submodules
are not listed; recorded submodule pointer changes can appear.

Requirements: Python 3.8+ and Git on PATH. No Python packages to install.

## Try it in a disposable repository

Run from the DiffBrief directory in a POSIX shell:

```sh
repo=$(mktemp -d)
git -C "$repo" init -q
printf 'synthetic sample\n' > "$repo/example.txt"
git -C "$repo" add example.txt
printf 'another synthetic sample\n' > "$repo/notes.txt"
python3 diffbrief.py --repo "$repo"
```

The report lists `example.txt` under **Staged** and `notes.txt` under
**Untracked**. When run inside the repository you want to summarize, omit
`--repo`. Output goes to stdout as UTF-8; inspect it before forwarding or
redirecting it. Paths alone can reveal private names, projects, or data.
Odd characters are represented with backslash escapes on one line.

Run the tests with `python3 -m unittest -v`.

License: MIT. See [LICENSE](LICENSE).
