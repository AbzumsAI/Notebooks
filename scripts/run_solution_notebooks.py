from pathlib import Path
from tempfile import TemporaryDirectory

import nbformat
from nbclient import NotebookClient

from sync_solution_notebooks import sync

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    stale = sync(check=True)
    if stale:
        print(f"Answer cells out of date: {', '.join(stale)}")
        return 1
    directory = ROOT / "solutions" / "notebooks"
    names = [f"assignment{number}_solution.ipynb" for number in range(1, 8)]
    for name in [*names, "hw8_practice.ipynb"]:
        path = directory / name
        notebook = nbformat.read(path, as_version=4)
        nbformat.validate(notebook)
        with TemporaryDirectory() as folder:
            NotebookClient(
                notebook, timeout=60, kernel_name="python3",
                resources={"metadata": {"path": folder}}, skip_cells_with_tag="",
            ).execute()
        if any(cell.execution_count is None for cell in notebook.cells if cell.cell_type == "code"):
            raise RuntimeError(f"Did not execute every code cell in {path.name}")
        if name == "hw8_practice.ipynb":
            plots = sum("image/png" in output.get("data", {}) for cell in notebook.cells
                        for output in cell.get("outputs", []))
            if plots != 2:
                raise RuntimeError(f"Expected two plot figures, got {plots}")
        print(f"Executed {path.name}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
