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

Mastermind runs locally by default. The tests also run the client against a local HTTP server. The original handout names `POST /game` and a guess endpoint. The live option sends `game_id` and `guess` to `/guess` by default; use `--guess-path` if the service documents another path. The [course API documentation](https://mastermind.darkube.app/docs/index.html) did not respond during verification, so the live endpoint has not been checked.
