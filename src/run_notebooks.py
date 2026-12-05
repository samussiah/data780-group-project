"""Run the analysis notebooks in order, saving their outputs in place.

Usage (from the repository root):

    python src/run_notebooks.py               # run every notebook, 01 onwards
    python src/run_notebooks.py --from 03     # run 03, 04, 05 ... (01 and 02 already done)
    python src/run_notebooks.py --only 02 04  # run just these
    python src/run_notebooks.py --list        # show what would run, then stop

Notebooks are the files ``notebooks/NN_*.ipynb``, run in order of NN. Each one
runs top to bottom in a fresh kernel, with ``notebooks/`` as the working
directory, exactly as "Restart Kernel and Run All" would. Outputs are saved
back into the notebook, and figures are written to docs/md/figures/ by
``save_figure``.

Later notebooks read files that earlier ones write (notebook 01 builds
data/features/), so the run stops at the first failing notebook. The failing
notebook is still saved, with the traceback in the cell that failed.
"""
from __future__ import annotations

import argparse
import asyncio
import sys
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError

REPO = Path(__file__).resolve().parents[1]
NOTEBOOKS = REPO / "notebooks"


def find_notebooks() -> dict[str, Path]:
    """Map two-digit prefix -> notebook path, for notebooks/NN_*.ipynb."""
    found = {}
    for path in sorted(NOTEBOOKS.glob("[0-9][0-9]_*.ipynb")):
        prefix = path.name[:2]
        if prefix in found:
            raise SystemExit(f"Two notebooks share prefix {prefix}: {found[prefix].name}, {path.name}")
        found[prefix] = path
    return found


def run_notebook(path: Path, timeout: int | None, kernel: str) -> None:
    """Execute ``path`` in a fresh kernel and write the outputs back to it."""
    nb = nbformat.read(path, as_version=4)
    client = NotebookClient(
        nb,
        timeout=timeout,  # per cell, in seconds; None = no limit
        kernel_name=kernel,
        resources={"metadata": {"path": str(path.parent)}},  # working directory
    )
    try:
        client.execute()
    finally:
        nbformat.write(nb, path)  # save outputs even when a cell fails


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--from", dest="start", metavar="NN", help="start at this notebook number")
    group.add_argument("--only", nargs="+", metavar="NN", help="run only these notebook numbers")
    parser.add_argument("--timeout", type=int, default=None, metavar="SECONDS",
                        help="fail any single cell that runs longer than this (default: no limit)")
    parser.add_argument("--kernel", default="python3", help="Jupyter kernel to use (default: python3)")
    parser.add_argument("--list", action="store_true", help="list the notebooks that would run and stop")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if sys.platform == "win32":
        # pyzmq, which Jupyter kernels talk through, needs the selector event loop on Windows.
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    notebooks = find_notebooks()
    requested = args.only or ([args.start] if args.start else [])
    unknown = [n.zfill(2) for n in requested if n.zfill(2) not in notebooks]
    if unknown:
        raise SystemExit(f"No notebook numbered {', '.join(unknown)}. Available: {', '.join(notebooks)}")

    if args.only:
        selected = [notebooks[n.zfill(2)] for n in sorted(args.only)]
    elif args.start:
        selected = [p for n, p in notebooks.items() if n >= args.start.zfill(2)]
    else:
        selected = list(notebooks.values())

    for path in selected:
        print(f"  {path.relative_to(REPO).as_posix()}")
    if args.list:
        return

    total = time.perf_counter()
    for i, path in enumerate(selected, 1):
        name = path.relative_to(REPO).as_posix()
        print(f"\n[{i}/{len(selected)}] {name} ...", flush=True)
        start = time.perf_counter()
        try:
            run_notebook(path, args.timeout, args.kernel)
        except CellExecutionError as err:
            # The error's text already holds the failing cell's source and traceback.
            print(f"FAILED after {time.perf_counter() - start:.0f}s: {name}\n{err}", file=sys.stderr)
            print("Outputs up to the failing cell were saved. Later notebooks were not run.", file=sys.stderr)
            raise SystemExit(1)
        print(f"done in {time.perf_counter() - start:.0f}s")

    print(f"\nAll {len(selected)} notebook(s) ran in {(time.perf_counter() - total) / 60:.1f} min.")


if __name__ == "__main__":
    main()
