from argparse import ArgumentParser
import ast
from pathlib import Path

import nbformat


ROOT = Path(__file__).resolve().parents[1] / "solutions"


def solution_source(path: Path) -> str:
    source = path.read_text(encoding="utf-8")
    statements = ast.parse(source).body
    last = statements[-1]
    # The final terminal entry point would block a notebook on input.
    if isinstance(last, ast.If) and ast.unparse(last.test) == "__name__ == '__main__'":
        source = "".join(source.splitlines(keepends=True)[: last.lineno - 1])
    return source.rstrip()


def sync(check: bool) -> list[str]:
    stale = []
    for number in range(1, 8):
        name = f"assignment{number}_solution"
        path = ROOT / "notebooks" / f"{name}.ipynb"
        notebook = nbformat.read(path, as_version=4)
        cell = next(item for item in notebook.cells if item.id == "answer" and item.cell_type == "code")
        expected = solution_source(ROOT / "python" / f"{name}.py")
        if cell.source.rstrip() == expected:
            continue
        stale.append(path.name)
        if not check:
            cell.source = expected
            for code in (item for item in notebook.cells if item.cell_type == "code"):
                code.outputs = []
                code.execution_count = None
            nbformat.write(notebook, path)
    return stale


def main() -> int:
    parser = ArgumentParser(description="Keep the Python answer cells in sync with the scripts")
    parser.add_argument("--check", action="store_true", help="Report differences without writing")
    args = parser.parse_args()
    stale = sync(args.check)
    if stale and args.check:
        print(f"Answer cells out of date: {', '.join(stale)}")
        return 1
    print(f"Updated {len(stale)} answer cells" if stale else "All answer cells match their scripts")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
