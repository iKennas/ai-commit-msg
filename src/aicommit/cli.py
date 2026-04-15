import os
import stat
import sys
from pathlib import Path

from .diff import staged_diff, staged_files
from .generate import generate

HOOK = """#!/bin/sh
# installed by ai-commit-msg
case "$2" in
  ""|message)
    aicommit run "$1"
    ;;
esac
"""


def _install():
    hooks = Path(".git/hooks")
    if not hooks.exists():
        print("not a git repository (no .git/hooks)", file=sys.stderr)
        return 1
    path = hooks / "prepare-commit-msg"
    path.write_text(HOOK)
    path.chmod(path.stat().st_mode | stat.S_IEXEC | stat.S_IXGRP | stat.S_IXOTH)
    print(f"installed hook at {path}")
    return 0


def _run(msg_file):
    # don't overwrite an existing message (merge, amend, -m, template)
    existing = Path(msg_file).read_text(encoding="utf-8")
    meaningful = [l for l in existing.splitlines() if l.strip() and not l.startswith("#")]
    if meaningful:
        return 0
    message = generate(staged_diff(), staged_files())
    Path(msg_file).write_text(message + "\n" + existing, encoding="utf-8")
    return 0


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    if not argv:
        print("usage: aicommit [install|run <msgfile>]", file=sys.stderr)
        return 2
    if argv[0] == "install":
        return _install()
    if argv[0] == "run" and len(argv) > 1:
        return _run(argv[1])
    print(f"unknown command: {argv[0]}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
