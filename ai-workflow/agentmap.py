"""Read-only, metadata-only preview of local AGENTS instruction files."""
import argparse
from contextlib import ExitStack
import os
from pathlib import Path
import stat


NAMES = ("AGENTS.override.md", "AGENTS.md")


def preview(root, target):
    if os.name != "posix" or not hasattr(os, "O_NOFOLLOW"):
        raise ValueError("a POSIX filesystem with no-follow directory opens is required")
    if not target or Path(target).is_absolute() or ".." in Path(target).parts:
        raise ValueError("target must be a root-relative path without '..'")
    root = Path(root)
    if ".." in root.parts:
        raise ValueError("root must not contain '..'")
    root = root.absolute()
    parts = Path(target).parts
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    with ExitStack() as stack:
        def directory(name, parent=None):
            fd = os.open(name, flags, dir_fd=parent)
            stack.callback(os.close, fd)
            return fd

        current = directory(root.anchor)
        for part in root.parts[1:]:
            current = directory(part, current)
        chain = [(Path("."), current)]
        relative = Path(".")
        for index, part in enumerate(parts):
            info = os.stat(part, dir_fd=current, follow_symlinks=False)
            if stat.S_ISDIR(info.st_mode):
                current = directory(part, current)
                relative /= part
                chain.append((relative, current))
            elif not (index == len(parts) - 1 and stat.S_ISREG(info.st_mode)):
                raise ValueError("target must be an existing regular file or directory; no symlinks")

        rows = []
        for relative, fd in chain:
            for name in NAMES:
                try:
                    info = os.stat(name, dir_fd=fd, follow_symlinks=False)
                except FileNotFoundError:
                    continue
                if stat.S_ISREG(info.st_mode):
                    rows.append((info.st_size, (relative / name).as_posix()))
                    break
        return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, help="explicit search boundary")
    parser.add_argument("target", help="existing file or directory relative to root")
    args = parser.parse_args()
    try:
        rows = preview(args.root, args.target)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    for size, path in rows:
        # Escape separators and control characters in unusual directory names.
        safe = "".join(c if c.isprintable() and c != "\\" else
                       c.encode("unicode_escape").decode("ascii") for c in path)
        print(f"{size}\t{safe}")


if __name__ == "__main__":
    main()
