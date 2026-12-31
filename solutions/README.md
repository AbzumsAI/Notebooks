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

## Mastermind API

The terminal game runs locally unless you pass `--live`. In live mode it starts a game with `POST /game`, then sends `game_id` and `guess` to `POST /guess`. The `black` count gives the digits in the right place, and `white` gives the right digits in other positions.

```powershell
python solutions/python/assignment7_solution.py --live
python scripts/check_mastermind_live.py
```

The check starts one game and uses the server's clues to finish it in at most six guesses. Both commands accept `--base-url` and `--guess-path` for a course server at a different address.

The [original course host](https://mastermind.darkube.app/docs/index.html) resolves to a private address, and the game request timed out from the test network. The terminal game and the live check passed against a local HTTP server.
