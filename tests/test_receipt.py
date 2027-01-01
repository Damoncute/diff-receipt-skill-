#!/usr/bin/env python3
"""Self-test: build a throwaway git repo, change files, check the receipt."""
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "skill" / "scripts"))
import receipt  # noqa: E402


def sh(*args, cwd):
    subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        sh("git", "init", "-q", cwd=tmp)
        sh("git", "config", "user.email", "test@example.invalid", cwd=tmp)
        sh("git", "config", "user.name", "Test", cwd=tmp)
        Path(tmp, "a.txt").write_text("one\ntwo\nthree\n")
        sh("git", "add", ".", cwd=tmp)
        sh("git", "commit", "-qm", "init", cwd=tmp)

        # Modify: +1 line, -1 line; add one untracked file.
        Path(tmp, "a.txt").write_text("one\nTWO\nthree\nfour\n")
        Path(tmp, "new.txt").write_text("fresh\n")

        files, added, removed, binary, untracked = receipt.collect(cwd=tmp)
        assert files == ["a.txt"], files
        assert (added, removed, binary) == (2, 1, 0), (added, removed, binary)
        assert untracked == ["new.txt"], untracked

        text = receipt.render(files, added, removed, binary, untracked,
                                "python3 tests/test_receipt.py", "passed")
        for needle in ["RECEIPT", "files changed: 1", "lines: +2 -1",
                       "untracked: 1", "M a.txt", "? new.txt",
                       "tests: python3 tests/test_receipt.py -> passed"]:
            assert needle in text, f"missing {needle!r} in:\n{text}"

        no_test = receipt.render([], 0, 0, 0, [], None, "passed")
        assert "tests: NOT RUN" in no_test
        assert "files changed: 0" in no_test

    print("ALL TESTS PASSED (3 groups: collect, render, no-test flag)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
