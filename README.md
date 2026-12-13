Português: [README.pt-BR.md](README.pt-BR.md) | English

# guarda-de-resultado

Tells you when an automatic task is stuck by watching its result number, not whether the process is alive.

It came from a real failure: a robot showed as "running" for 24 hours while producing nothing. Its alarm looked at the file's modified time, and the robot rewrote that file on every failure, so the alarm never fired. The fix is to watch a number that only rises when work is really done.

## What it does

- Reads a result number (a count in a file, or the output of a command) and saves it with the time it last rose.
- Rising number: exit 0, and it prints the measured rate per hour.
- Same or lower number for `--max-idle` minutes: exit 1 (stalled). `--on-stall "cmd"` runs a command then (restart, alert).
- Counter unreadable: exit 2.
- A rewritten file with the same number is only a pulse, and counts as stalled.

Python 3.9+, standard library only. It never touches the network.

## Install and use

```
git clone https://github.com/lucianatimnordeste-gif/guarda-de-resultado
cd guarda-de-resultado
python guarda_de_resultado.py check --state state.json --counter-file done.txt --max-idle 30
python guarda_de_resultado.py check --state state.json --counter-cmd "wc -l < out.log" --max-idle 30
```

Run it from cron or Task Scheduler every few minutes.

## Use it with Claude

The skill is one file: `guarda-de-resultado-skill.zip` at the root of this repository.

- **Claude in the browser or desktop app:** Customize > Skills > + Add, upload the ZIP. "Code execution and file creation" must be on in Settings > Capabilities.
- **Claude Code:** unzip and put the `guarda-de-resultado` folder inside `~/.claude/skills/`.

Then tell the agent: "check if this task is really producing results". This setup is a one-time step.

## Test it

```
pip install pytest
python -m pytest tests
```

MIT license.
