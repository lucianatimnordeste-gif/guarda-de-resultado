---
name: guarda-de-resultado
description: Detects a stuck automatic task by watching its RESULT number (items done), not whether the process is alive or the file was touched. Use when a robot, cron job or long run should be producing output and you must prove it still is, or before saying "it is running".
---

# guarda-de-resultado: result, not pulse

Standard library Python only. Script: `scripts/guarda_de_resultado.py`.

## Rule
"The process is alive" and "the file was rewritten" prove nothing. Only a NUMBER that rises proves work: lines written, items reviewed, rows saved.

## Steps
1. Pick the result number: a file with a count, or a command that prints one (`wc -l < out.log`).
2. Run on a schedule (cron, Task Scheduler) or by hand: `python scripts/guarda_de_resultado.py check --state state.json --counter-file done.txt --max-idle 30`
3. Exit 0 = rising (the message shows the measured rate per hour). Exit 1 = stuck for `--max-idle` minutes: diagnose from the log, isolate the broken piece, fix, run again and show the number rising. Exit 2 = counter unreadable: fix the counter first.
4. `--on-stall "cmd"` runs a command when stuck (restart, alert).
5. Give time estimates only from the measured rate, never from the theoretical speed.
6. Report "fixed" only after the number rose in a later check.

## Limits
- It reads the first integer in the file or command output.
- One counter per state file. For several tasks, use one state file each.
- `--counter-cmd` and `--on-stall` are trusted shell text written by the user.
