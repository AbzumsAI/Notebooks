from pathlib import Path
from tempfile import TemporaryDirectory

import nbformat
from nbclient import NotebookClient


ROOT = Path(__file__).resolve().parents[1]
INPUTS = {
    "session-02-variables": ("Nima", "22", "7 5"),
    "session-03-control-flow": ("4", "8", "3", "-1", "oops", "0.2 20", "1.75 70", "q"),
}
EXPECTED_ERRORS = {
    "4d59cf62": "ZeroDivisionError",
    "a172303e": "ValueError",
    "f45f2551": "TypeError",
    "a8b844f8": "IndexError",
    "c025629f": "KeyError",
    "254fc97f": "FileNotFoundError",
    "d5bfa79d": "AttributeError",
    "a5affaf1": "NameError",
    "13f9e0be": "ModuleNotFoundError",
    "29f364b7": "ValueError",
}
CHECKS = {
    "session-02-variables": (
        "assert user_name == 'Nima'",
    ),
    "session-03-control-flow": (
        "assert total == 11",
        "assert height == 1.75 and weight == 70",
    ),
    "pandas-masterclass": (
        "assert parsed['status'].tolist() == [200, 302, 500]",
        "assert parsed['size'].tolist() == [1024, 512, 256]",
        "assert parsed['method'].tolist() == ['GET', 'POST', 'GET']",
        "assert status_counts.to_dict() == {200: 1, 302: 1, 500: 1}",
        "assert len(monthly) == 4 and monthly.index.is_month_end.all()",
    ),
}


def run_lesson(path: Path) -> None:
    notebook = nbformat.read(path, as_version=4)
    nbformat.validate(notebook)
    inputs = INPUTS.get(path.stem)
    checks = list(CHECKS.get(path.stem, ()))
    if inputs is not None:
        setup = (
            f"_test_replies = iter({inputs!r})\n"
            "def input(prompt=''):\n"
            "    return next(_test_replies)"
        )
        notebook.cells.insert(0, nbformat.v4.new_code_cell(setup))
        checks.append("assert next(_test_replies, None) is None")
    if checks:
        notebook.cells.append(nbformat.v4.new_code_cell("\n".join(checks)))

    with TemporaryDirectory(prefix="abzums-lessons-") as folder:
        NotebookClient(
            notebook,
            timeout=90,
            kernel_name="python3",
            resources={"metadata": {"path": folder}},
            skip_cells_with_tag="",
        ).execute()
    cells = [cell for cell in notebook.cells if cell.cell_type == "code"]
    if not cells or any(cell.execution_count is None for cell in cells):
        raise RuntimeError(f"{path.name}: did not run every code cell")
    errors = {
        cell.id: output.ename
        for cell in cells
        for output in cell.outputs
        if output.output_type == "error"
    }
    expected = EXPECTED_ERRORS if path.stem == "session-04-functions" else {}
    if errors != expected:
        raise RuntimeError(f"{path.name}: unexpected exception examples: {errors}")
    if path.parent.name == "masterclasses" and not any(
        "image/png" in output.get("data", {}) for cell in cells for output in cell.outputs
    ):
        raise RuntimeError(f"{path.name}: no chart was displayed")
    print(f"Executed {path.name}", flush=True)


def main() -> None:
    for path in sorted((ROOT / "sessions" / "python").glob("*.ipynb")):
        run_lesson(path)
    for path in sorted((ROOT / "masterclasses").glob("*.ipynb")):
        run_lesson(path)


if __name__ == "__main__":
    main()
