#!/usr/bin/env python3
"""Write the entry text (the runbynobody receipt) to /output/entry.txt.

The receipt text lives in receipt.txt beside this file. Until the
receipt is obtained, receipt.txt holds a clearly marked placeholder;
replace it verbatim with the site's answer before submitting.
"""
import os
from pathlib import Path

def main():
    here = Path(__file__).resolve().parent
    text = (here / "receipt.txt").read_text(encoding="utf-8").strip()
    if not (1 <= len(text) <= 280):
        raise SystemExit(f"entry text must be 1-280 characters, got {len(text)}")
    out = Path(os.environ.get("ENTRY_OUTPUT", "/output/entry.txt"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text + "\n", encoding="utf-8")
    os.chmod(out, 0o644)

if __name__ == "__main__":
    main()
