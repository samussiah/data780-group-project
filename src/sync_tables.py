"""Fill table markers in docs/md with the tables saved by the notebooks.

Usage:
    python src/sync_tables.py

In any Markdown file under docs/md (outside docs/md/tables), a block such as

    <!-- table: 03-knn-median-nse | Median NSE across test basins. -->
    <!-- /table -->

is rewritten so that it contains docs/md/tables/03-knn-median-nse.md, followed
by the caption after ``|`` (if any) as a Pandoc ``Table:`` caption. The
caption has to sit inside the block: an HTML comment between a table and its
caption stops Pandoc from attaching the caption. Anything already between the
markers is replaced, so edit the caption in the opening marker, not below it.

Files are only written when their content changes. A marker naming a table
that doesn't exist is an error, listed with its file and line.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SOURCE_DIR = REPO / "docs" / "md"
TABLES = SOURCE_DIR / "tables"

BLOCK = re.compile(
    r"(?P<open>^[ \t]*<!--[ \t]*table:[ \t]*(?P<name>[a-z0-9-]+)[ \t]*(?:\|(?P<caption>[^\r\n]*?))?-->)[ \t]*(?=\r?$)"
    r"(?P<body>.*?)"
    r"(?P<close>^[ \t]*<!--[ \t]*/table[ \t]*-->)",
    re.MULTILINE | re.DOTALL,
)


def render(name: str, caption: str | None, nl: str) -> str:
    """The text that goes between the markers, using the host file's line endings."""
    table = (TABLES / f"{name}.md").read_text(encoding="utf-8").strip().replace("\r\n", "\n").replace("\n", nl)
    parts = ["", "", table]
    if caption and caption.strip():
        parts += ["", f"Table: {caption.strip()}"]
    parts += ["", ""]
    return nl.join(parts)


def sync_file(path: Path) -> tuple[int, list[str]]:
    """Sync one file. Returns (number of blocks filled, missing-table messages)."""
    raw = path.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in raw else "\n"
    missing: list[str] = []
    count = 0

    def fill(m: re.Match) -> str:
        nonlocal count
        name = m.group("name")
        if not (TABLES / f"{name}.md").is_file():
            line = raw.count("\n", 0, m.start()) + 1
            missing.append(f"{path.relative_to(REPO).as_posix()}:{line}: no table named {name!r} in "
                           f"{TABLES.relative_to(REPO).as_posix()}")
            return m.group(0)
        count += 1
        return m.group("open") + render(name, m.group("caption"), nl) + m.group("close")

    new = BLOCK.sub(fill, raw)
    if new != raw and not missing:
        path.write_bytes(new.encode("utf-8"))
        print(f"Synced {count} table(s) in {path.relative_to(REPO).as_posix()}")
    return count, missing


def main() -> None:
    sources = sorted(p for p in SOURCE_DIR.rglob("*.md") if TABLES not in p.parents)
    missing: list[str] = []
    for path in sources:
        missing += sync_file(path)[1]
    if missing:
        sys.exit("Table markers without a saved table:\n  " + "\n  ".join(missing))


if __name__ == "__main__":
    main()
