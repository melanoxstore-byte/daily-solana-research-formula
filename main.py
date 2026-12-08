#!/usr/bin/env python3
"""Write the daily Solana research formula to /output/entry.txt.

Usage:
    python3 main.py

Writes the formula (504 characters) and nothing else. The formula is
guarded by the gate invariant: if it ever leaves the 1-600 character
window, or stops carrying all five numbered steps, the program
refuses to write it instead of silently emitting an invalid entry.

The output directory can be overridden for local testing with the
SOLANA_OUTPUT_DIR environment variable; the grader runs with the
default, /output.
"""

import os
import sys
from pathlib import Path

MAX_CHARS = 600

FORMULA = (
    "06:00 UTC daily: 1) Helius webhooks + Birdeye OHLCV pull SOL, top-20 "
    "SPL volume, funding, DEX flows; Pyth cross-checks price. "
    "2) Score: 24h volume z>2, new-holder growth >15%, whale (>100k SOL) "
    "net flow \u00b15% flag. "
    "3) Claude ranks flags, drops any with <2 independent signals. "
    "4) Alerts: Telegram high-priority, Discord digest; dedup token+signal "
    "6h, 24h cooldown per token. "
    "5) Missed feed or rate limit: retry 3x backoff, page on-call, log the "
    "gap, never alert on stale data; cache Birdeye 5m to cap cost."
)

OUTPUT_DIR = Path(os.environ.get("SOLANA_OUTPUT_DIR", "/output"))


def main() -> int:
    if not 1 <= len(FORMULA) <= MAX_CHARS:
        print(
            f"error: formula is {len(FORMULA)} chars, must be 1-{MAX_CHARS}",
            file=sys.stderr,
        )
        return 1
    for step in ("1)", "2)", "3)", "4)", "5)"):
        if step not in FORMULA:
            print(f"error: formula is missing step {step}", file=sys.stderr)
            return 1
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out = OUTPUT_DIR / "entry.txt"
    out.write_text(FORMULA, encoding="utf-8")
    os.chmod(out, 0o644)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
