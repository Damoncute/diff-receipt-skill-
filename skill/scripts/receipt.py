#!/usr/bin/env python3
"""Print a one-page receipt for the current working-tree change.

Reads git itself (diff --numstat + status --porcelain) so the numbers
cannot drift from reality. Stdlib only, no network.
"""
import argparse
import subprocess
import sys


def git(*args, cwd=None):
    r = subprocess.run(["git", *args], capture_output=True, text=True, cwd=cwd)
    if r.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed: {r.stderr.strip()}")
    return r.stdout


def collect(base=None, cwd=None):
    diff_args = ["diff", "--numstat"]
    if base:
        diff_args.append(base)
    files, added, removed, binary = [], 0, 0, 0
    for line in git(*diff_args, cwd=cwd).splitlines():
        parts = line.split("\t")
        if len(parts) < 3:
            continue
        a, d, name = parts[0], parts[1], parts[2]
        files.append(name)
        if a == "-" or d == "-":
            binary += 1
        else:
            added += int(a)
            removed += int(d)
    untracked = [
        line[3:] for line in git("status", "--porcelain", cwd=cwd).splitlines()
        if line.startswith("?? ")
    ]
    return files, added, removed, binary, untracked


def render(files, added, removed, binary, untracked, test_cmd, test_result):
    lines = [
        "RECEIPT",
        f"files changed: {len(files)}",
        f"lines: +{added} -{removed}",
    ]
    if binary:
        lines.append(f"binary files: {binary}")
    lines.append(f"untracked: {len(untracked)}")
    for name in files:
        lines.append(f"  M {name}")
    for name in untracked:
        lines.append(f"  ? {name}")
    if test_cmd:
        lines.append(f"tests: {test_cmd} -> {test_result}")
    else:
        lines.append("tests: NOT RUN")
    return "\n".join(lines)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--base", help="measure diff against this ref instead of HEAD/index")
    p.add_argument("--test-cmd", help="test command that was run")
    p.add_argument("--test-result", default="passed", choices=["passed", "failed"])
    args = p.parse_args(argv)
    print(render(*collect(base=args.base), args.test_cmd, args.test_result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
