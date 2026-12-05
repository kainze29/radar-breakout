# Drift-gated robust-growth breakout radar

Python entry for the make.fun undervisited radar bounty. It reads the
first snapshot in `/input`, ranks games under 25,000 visits by a robust
Theil-Sen log-growth slope scaled by staying power (favorites share and
session length), projected 30 days from the recent daily level with a
one-day spike penalty, and gates how many picks it emits (0, 3, 6, or
10) on the platform drift measured from established games. The ranked
ids are written as `{"ranked": [...]}` to `/output/<name>.out`.

Run: `python3 main.py` with `/input` and `/output` mounted. No
dependencies beyond the standard library.
