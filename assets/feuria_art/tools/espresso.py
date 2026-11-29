#!/usr/bin/env python3
"""Throttled espresso client for many parallel agents.

Usage: python3 feuria_art/tools/espresso.py OUT.svg "prompt"
All callers share a lock so request *starts* are spaced >= 1.3 s apart (espresso allows ~1/s);
ask_f13.py itself retries 429s. Writes OUT.svg only if a real <svg> came back. Exit 1 otherwise.
"""
import fcntl, subprocess, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOCK = ROOT / "feuria_art" / ".espresso.lock"
GAP = 1.3

out, prompt = Path(sys.argv[1]), sys.argv[2]
LOCK.touch()
with open(LOCK, "r+") as f:
    fcntl.flock(f, fcntl.LOCK_EX)
    last = float(f.read() or 0)
    wait = last + GAP - time.time()
    if wait > 0:
        time.sleep(wait)
    f.seek(0); f.truncate(); f.write(str(time.time())); f.flush()
    fcntl.flock(f, fcntl.LOCK_UN)
for attempt in range(3):
    r = subprocess.run([sys.executable, str(ROOT / "ask_f13.py"), prompt], capture_output=True, text=True, timeout=420)
    if r.returncode == 0 and r.stdout.lstrip().startswith("<svg"):
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(r.stdout)
        print(f"ok {out} ({len(r.stdout)} bytes)")
        sys.exit(0)
    time.sleep(3 * (attempt + 1))
print(f"FAILED {out}: {(r.stderr or r.stdout)[:300]}", file=sys.stderr)
sys.exit(1)
