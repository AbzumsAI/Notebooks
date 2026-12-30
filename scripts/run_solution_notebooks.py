from pathlib import Path
from tempfile import TemporaryDirectory

import nbformat
from nbclient import NotebookClient


ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    for number in range(1, 8):
        path = ROOT / "solutions" / "notebooks" / f"assignment{number}_solution.ipynb"
        notebook = nbformat.read(path, as_version=4)
        nbformat.validate(notebook)
        with TemporaryDirectory() as folder:
            NotebookClient(
                notebook, timeout=60, kernel_name="python3",
                resources={"metadata": {"path": folder}}, skip_cells_with_tag="",
            ).execute()
        if any(cell.execution_count is None for cell in notebook.cells if cell.cell_type == "code"):
            raise RuntimeError(f"Did not execute every code cell in {path.name}")
        print(f"Executed {path.name}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
