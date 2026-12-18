#!/usr/bin/env python3
"""Write a local Markdown summary of changed Git paths, not patch contents."""

import argparse
import os
import subprocess
import sys

LABELS = dict(A="Added", M="Modified", D="Deleted", R="Renamed",
              C="Copied", T="Type changed")
CONFLICTS = {"DD", "AU", "UD", "UA", "DU", "AA", "UU"}
SAFE_PUNCTUATION = " ._/-"


def path_literal(raw):
    """Return one Markdown-safe code span, preserving odd bytes and controls."""
    name = raw.decode("utf-8", "surrogateescape")
    output = []
    for char in name:
        value = ord(char)
        if char.isalnum() or char in SAFE_PUNCTUATION:
            output.append(char)
        elif char in "\n\r\t":
            output.append({"\n": r"\n", "\r": r"\r", "\t": r"\t"}[char])
        elif 0xDC80 <= value <= 0xDCFF:
            output.append(r"\x%02x" % (value - 0xDC00))
        elif value <= 0x7f:
            output.append(r"\x%02x" % value)
        elif value <= 0xffff:
            output.append(r"\u%04x" % value)
        else:
            output.append(r"\U%08x" % value)
    # Markdown removes one leading/trailing padding space if both are present.
    return '` ' + "".join(output) + ' `'


def parse_status(data):
    if data and not data.endswith(b"\0"):
        raise ValueError("incomplete status output")
    fields = iter(data.split(b"\0")[:-1])
    groups = {"Staged": [], "Unstaged": [], "Untracked": [], "Conflicts": []}
    for record in fields:
        if len(record) < 4 or record[2:3] != b" ":
            raise ValueError("invalid status record")
        status = record[:2].decode("ascii")
        path = path_literal(record[3:])
        if status == "??":
            groups["Untracked"].append(path)
            continue
        if status in CONFLICTS:
            groups["Conflicts"].append(f"{path} ({status})")
            continue
        previous = None
        if any(code in "RC" for code in status):
            source = next(fields, b"")
            if not source:
                raise ValueError("missing rename or copy source")
            previous = path_literal(source)
        for code, section in zip(status, ("Staged", "Unstaged")):
            if code == " ":
                continue
            if code not in LABELS:
                raise ValueError("unknown status code")
            display = f"{previous} → {path}" if code in "RC" else path
            groups[section].append(f"{LABELS[code]}: {display}")
    return groups


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="directory inside the Git working tree")
    args = parser.parse_args(argv)
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1",
               GIT_PROTOCOL_FROM_USER="0", GIT_ALLOW_PROTOCOL="")
    try:
        result = subprocess.run(
            ["git", "-C", args.repo, "-c", "core.fsmonitor=false",
             "-c", "core.untrackedCache=false", "status", "--porcelain=v1", "-z",
             "--untracked-files=all", "--renames", "--ignore-submodules=dirty"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, check=False,
        )
        if result.returncode:
            print("Git status failed; check that --repo points inside a readable Git working tree.",
                  file=sys.stderr)
            return 1
        groups = parse_status(result.stdout)
    except (OSError, ValueError):
        print("Git status failed; unable to run Git or interpret its status output.",
              file=sys.stderr)
        return 1
    lines = ["# DiffBrief", "",
             "Paths may contain sensitive information. Review before sharing.", ""]
    for section, items in groups.items():
        if items:
            lines.extend([f"## {section}", "", *(f"- {item}" for item in items), ""])
    if not any(groups.values()):
        lines.append("No changes.")
    sys.stdout.buffer.write(("\n".join(lines).rstrip() + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
