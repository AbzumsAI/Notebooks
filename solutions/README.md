# Solution Notes

I keep these files as checked reference answers for the starter notebooks. The Python files are easier to test, and the notebooks are easier to read beside the homework files.

Run this check from the repo root:

```powershell
python scripts/check_solution_files.py
```

To play the two terminal games from the repo root:

```powershell
python solutions/python/assignment4_solution.py
python solutions/python/assignment7_solution.py
```

## Mastermind offline

The game and its checks run with Python alone. No server needs to be installed or started. The game chooses four different digits from 1 to 6. After each guess it tells you how many digits are in the right place and how many belong in a different place.

```powershell
python scripts/check_mastermind.py
```

The check plays one local game and solves it in at most six guesses. The main solution check tries all 360 possible codes.

## Optional HTTP exercise

The local game uses the same request fields and reply format as the course client. To exercise the HTTP code, run `python scripts/check_solution_files.py --http`. That test starts and closes its own temporary server. The game and the single-game check accept `--live` for the original course API or `--base-url` for a different server.
