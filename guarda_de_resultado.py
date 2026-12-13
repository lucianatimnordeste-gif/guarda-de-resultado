"""guarda-de-resultado: alarm on the RESULT number, not on a pulse.

Usage:
  python guarda_de_resultado.py check --state state.json --counter-file done.txt --max-idle 30 [--on-stall "cmd"]
  python guarda_de_resultado.py check --state state.json --counter-cmd "wc -l < out.log" --max-idle 30
Exit 0 = number is rising (or first reading), 1 = stalled for max-idle minutes, 2 = counter unreadable.
Standard library only.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time


def read_counter(counter_file=None, counter_cmd=None):
    """First integer found in the file or command output; None if there is none."""
    if counter_cmd:
        text = subprocess.run(counter_cmd, shell=True, capture_output=True, text=True).stdout
    else:
        try:
            with open(counter_file) as f:
                text = f.read()
        except OSError:
            return None
    m = re.search(r"\d+", text)
    return int(m.group()) if m else None


def check(state_path, value, max_idle_min, now=None):
    """Compare value with the saved state. Return (status, message); status is 'ok' or 'stalled'."""
    now = time.time() if now is None else now
    state = {}
    if os.path.exists(state_path):
        with open(state_path) as f:
            state = json.load(f)
    if "value" not in state or value > state["value"]:
        rate = ""
        if "value" in state:  # only a measured rate, never a guess
            per_h = (value - state["value"]) * 3600 / max(now - state["since"], 1)
            rate = " (%.1f per hour)" % per_h
        with open(state_path, "w") as f:
            json.dump({"value": value, "since": now}, f)
        return "ok", "result is %d%s" % (value, rate)
    idle = (now - state["since"]) / 60
    if idle >= max_idle_min:  # equal or lower than before counts as no progress
        return "stalled", "STALLED: result stuck at %d for %.0f min (limit %d)" % (state["value"], idle, max_idle_min)
    return "ok", "no new result for %.0f min (limit %d)" % (idle, max_idle_min)


def main(argv=None):
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--state", required=True)
    c.add_argument("--counter-file")
    c.add_argument("--counter-cmd")
    c.add_argument("--max-idle", type=int, default=30, help="minutes without the number rising")
    c.add_argument("--on-stall", help="shell command to run when stalled")
    a = p.parse_args(argv)
    if bool(a.counter_file) == bool(a.counter_cmd):
        p.error("give exactly one of --counter-file or --counter-cmd")
    value = read_counter(a.counter_file, a.counter_cmd)
    if value is None:
        print("counter unreadable")
        return 2
    status, msg = check(a.state, value, a.max_idle)
    print(msg)
    if status == "stalled":
        if a.on_stall:
            subprocess.run(a.on_stall, shell=True)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
