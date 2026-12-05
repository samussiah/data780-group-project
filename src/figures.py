"""Save notebook figures to docs/md/figures/ for use in the paper.

Usage, in a notebook, in place of ``plt.show()``:

    from figures import save_figure
    save_figure("04-knn-median-score-by-k")

Names must start with the two-digit number of the notebook that makes the
figure (``03-...`` comes from ``notebooks/03_*.ipynb``). That prefix is the
link from the paper back to the code. Use the same name as the figure's label
in Markdown: ``{#fig:04-knn-median-score-by-k}``.

The PNG also records the source notebook and the git commit in its metadata.
To read them back:

    from PIL import Image
    Image.open("docs/md/figures/04-knn-median-score-by-k.png").text
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

import matplotlib.pyplot as plt

REPO = Path(__file__).resolve().parents[1]
FIGURES = REPO / "docs" / "md" / "figures"
NOTEBOOKS = REPO / "notebooks"
NAME = re.compile(r"^(\d{2})-[a-z0-9]+(?:-[a-z0-9]+)*$")
DPI = 300


def _git_commit() -> str:
    """Return the short HEAD commit, marked '-dirty' if there are uncommitted changes."""
    try:
        def git(*args: str) -> str:
            return subprocess.run(
                ["git", *args], cwd=REPO, capture_output=True, text=True, check=True
            ).stdout.strip()

        commit = git("rev-parse", "--short", "HEAD")
        return commit + ("-dirty" if git("status", "--porcelain") else "")
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def _source_notebook(prefix: str) -> str:
    """Find the notebook whose file name starts with the figure's two-digit prefix."""
    matches = sorted(NOTEBOOKS.glob(f"{prefix}_*.ipynb"))
    if len(matches) != 1:
        raise ValueError(
            f"Figure prefix {prefix!r} should match exactly one notebook in "
            f"{NOTEBOOKS.relative_to(REPO)}; found {[m.name for m in matches]}"
        )
    return matches[0].relative_to(REPO).as_posix()


def save_figure(name: str, fig: plt.Figure | None = None, show: bool = True) -> Path:
    """Save ``fig`` (default: the current figure) to docs/md/figures/<name>.png.

    Parameters
    ----------
    name
        Lowercase, hyphenated, starting with the notebook's two-digit number,
        e.g. ``"03-cluster-profiles"``. No extension.
    fig
        The figure to save. Defaults to ``plt.gcf()``, which also covers
        seaborn's figure-level plots (``relplot``, ``catplot`` ...).
    show
        Display the figure afterwards, as ``plt.show()`` would.
    """
    match = NAME.match(name)
    if match is None:
        raise ValueError(
            f"Figure name {name!r} must look like '03-short-description': a "
            "two-digit notebook number, then lowercase words joined by hyphens."
        )
    fig = fig if fig is not None else plt.gcf()
    FIGURES.mkdir(parents=True, exist_ok=True)
    path = FIGURES / f"{name}.png"
    fig.savefig(
        path,
        dpi=DPI,
        bbox_inches="tight",
        facecolor="white",
        metadata={
            "Title": name,
            "Source": _source_notebook(match.group(1)),
            "Commit": _git_commit(),
        },
    )
    print(f"Saved {path.relative_to(REPO).as_posix()}")
    if show:
        plt.show()
    return path
