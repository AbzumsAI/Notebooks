# Local setup

I usually run these notebooks with JupyterLab or VS Code.

A simple setup is:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install notebook jupyterlab numpy pandas matplotlib matplotlib-inline openpyxl jinja2
```

Use the same environment when installing any package needed by an assignment.

The Pandas notebook uses `openpyxl` for Excel files and `jinja2` for styled tables. Install `pyarrow` too to try the optional Parquet example.

Run `python scripts/run_lesson_notebooks.py` to check the class notebooks and masterclasses. It runs in temporary folders, supplies sample input for the prompts, and checks that only the marked error examples raise exceptions.
