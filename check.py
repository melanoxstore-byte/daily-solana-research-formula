#!/usr/bin/env python3
"""Check that main.py meets the bounty gate.

Gate checked (sealed scorer, RULES.txt):
  1. main.py exits successfully, from any working directory.
  2. /output/entry.txt is UTF-8 text of 1 to 600 characters.
  3. The text is not only white space.
  4. Two runs produce byte-identical output (deterministic).

Plus the brief's own requirements, checked locally:
  5. The formula is ordered steps (1-5) for daily Solana research
     and alerting, with data sources, models and tools named.
  6. It states when it runs, the signals that trigger a decision,
     the alert routing and dedup, and how it fails safely.

Local runs use a temporary output directory via SOLANA_OUTPUT_DIR,
since /output belongs to the grader's sandbox.

Usage:
    python3 check.py
"""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

MAX_CHARS = 600

EXPECTED = (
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


def run_main(outdir: Path) -> subprocess.CompletedProcess:
    here = Path(__file__).resolve().parent
    env = dict(os.environ, SOLANA_OUTPUT_DIR=str(outdir))
    return subprocess.run(
        [sys.executable, str(here / "main.py")],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


def main() -> int:
    with tempfile.TemporaryDirectory() as d1, tempfile.TemporaryDirectory() as d2:
        r1 = run_main(Path(d1))
        r2 = run_main(Path(d2))
        if r1.returncode != 0 or r2.returncode != 0:
            print(f"FAIL: main.py exited {r1.returncode}/{r2.returncode}")
            print(r1.stderr, end="")
            print(r2.stderr, end="")
            return 1
        if r1.stderr or r2.stderr:
            print(f"FAIL: main.py wrote to stderr: {r1.stderr!r} {r2.stderr!r}")
            return 1
        b1 = (Path(d1) / "entry.txt").read_bytes()
        b2 = (Path(d2) / "entry.txt").read_bytes()
        if b1 != b2:
            print("FAIL: two runs produced different output (not deterministic)")
            return 1
        text = b1.decode("utf-8")
        if text != EXPECTED:
            print("FAIL: output differs from the expected formula")
            print(f"got:      {text!r}")
            print(f"expected: {EXPECTED!r}")
            return 1

    if not 1 <= len(text) <= MAX_CHARS:
        print(f"FAIL: formula is {len(text)} chars, must be 1-{MAX_CHARS}")
        return 1
    if not text.strip():
        print("FAIL: formula is only white space")
        return 1
    for step in ("1)", "2)", "3)", "4)", "5)"):
        if step not in text:
            print(f"FAIL: formula is missing step {step}")
            return 1
    for needle in (
        "06:00 UTC", "Helius", "Birdeye", "Pyth", "Claude",
        "Telegram", "Discord", "z>2", "dedup", "retry 3x",
        "never alert on stale data",
    ):
        if needle not in text:
            print(f"FAIL: formula is missing {needle!r}")
            return 1

    print(f"OK: 5 steps, {len(text)} chars (limit {MAX_CHARS}), deterministic")
    print(f"OK: {text}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
