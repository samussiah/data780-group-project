"""Render docs/presentation/slides.md to docs/presentation/slides.pptx.

Run from the repository root:

    python src/render_slides.py

slides.md is the source of truth. Its format is deliberately small:

- YAML front matter (title, subtitle, author, date) becomes the title slide.
- Each "## Heading" starts a slide.
- "- " lines are bullets (**bold** and `code` are honoured).
- "![](path)" lines are figures, with paths relative to slides.md.

For each slide the renderer tries two layouts, text beside the figures or
figures above the text, and keeps the one that shows the figures largest while
the text still fits. Speaker notes come from the matching "## Slide N" section
of speaker-notes.md.
"""
import re
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
DECK_DIR = ROOT / "docs" / "presentation"
SRC, NOTES, OUT = DECK_DIR / "slides.md", DECK_DIR / "speaker-notes.md", DECK_DIR / "slides.pptx"

W, H = 13.333, 7.5
MARGIN, GAP = 0.5, 0.25
TOP = 1.35            # content starts below the title bar
BOTTOM = H - 0.45     # leave room for the footer
NAVY = RGBColor(0x1B, 0x2A, 0x41)
BLUE = RGBColor(0x25, 0x7D, 0xE0)
GREY = RGBColor(0x66, 0x66, 0x66)
TEXT = RGBColor(0x19, 0x19, 0x19)


# ---------- parsing ----------
def parse_deck(text: str):
    meta = {}
    if text.startswith("---"):
        _, front, text = text.split("---", 2)
        for line in front.strip().splitlines():
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    slides = []
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        title, *body = block.splitlines()
        bullets = [l[2:].strip() for l in body if l.startswith("- ")]
        images = re.findall(r"^!\[[^\]]*\]\(([^)]+)\)", "\n".join(body), flags=re.M)
        slides.append({"title": title.strip(), "bullets": bullets,
                       "images": [DECK_DIR / p for p in images]})
    return meta, slides


def parse_notes(text: str) -> dict[int, str]:
    notes = {}
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        m = re.match(r"Slide (\d+)", block)
        if m:
            body = block.split("\n", 1)[1] if "\n" in block else ""
            body = re.sub(r"\*\*|`", "", body)          # strip emphasis markers
            notes[int(m.group(1))] = body.strip()
    return notes


# ---------- text ----------
def add_runs(paragraph, text: str, size: float, color=TEXT):
    for part in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text):
        if not part:
            continue
        run = paragraph.add_run()
        if part.startswith("**"):
            run.text, run.font.bold = part[2:-2], True
        elif part.startswith("`"):
            run.text, run.font.name = part[1:-1], "Consolas"
        else:
            run.text = part
        run.font.size, run.font.color.rgb = Pt(size), color


def text_height(bullets, width_in: float, size: float) -> float:
    """Rough height (inches) of a bullet list at a font size."""
    chars_per_line = max(1, int(width_in * 72 / (size * 0.52)))
    lines = sum(-(-len(re.sub(r"\*\*|`", "", b)) // chars_per_line) for b in bullets)
    return lines * size * 1.2 / 72 + len(bullets) * size * 0.6 / 72 + 0.2


def fit_font(bullets, width_in, height_in, sizes=(22, 20, 18, 17, 16, 15, 14)):
    for s in sizes:
        if text_height(bullets, width_in, s) <= height_in:
            return s
    return None


def add_bullets(slide, bullets, x, y, w, h, size):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    for i, b in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(size * 0.6)
        set_bullet(p, size)
        add_runs(p, b, size)


def set_bullet(paragraph, size):
    """Native PowerPoint bullet with a hanging indent, so wrapped lines align."""
    pPr = paragraph._p.get_or_add_pPr()
    indent = int(Pt(size * 1.1))
    pPr.set("marL", str(indent))
    pPr.set("indent", str(-indent))
    for tag, attrs in (("a:buClr", None), ("a:buFont", {"typeface": "Arial"}),
                       ("a:buChar", {"char": "•"})):
        el = pPr.makeelement(qn(tag), attrs or {})
        if tag == "a:buClr":
            el.append(el.makeelement(qn("a:srgbClr"), {"val": str(BLUE)}))
        pPr.append(el)


# ---------- layout ----------
def ratio(path: Path) -> float:
    with Image.open(path) as im:
        return im.width / im.height


def place_row(ratios, x, y, w, h):
    """Images side by side in a box; returns (boxes, total area)."""
    img_h = min(h, (w - GAP * (len(ratios) - 1)) / sum(ratios))
    used = sum(r * img_h for r in ratios) + GAP * (len(ratios) - 1)
    cx = x + (w - used) / 2
    boxes = []
    for r in ratios:
        boxes.append((cx, y, r * img_h, img_h))
        cx += r * img_h + GAP
    return boxes, sum(b[2] * b[3] for b in boxes)


def place_column(ratios, x, y, w, h):
    """Images stacked vertically in a box; returns (boxes, total area)."""
    img_w = min(w, (h - GAP * (len(ratios) - 1)) / sum(1 / r for r in ratios))
    used = sum(img_w / r for r in ratios) + GAP * (len(ratios) - 1)
    cy = y + (h - used) / 2
    boxes = []
    for r in ratios:
        boxes.append((x + (w - img_w) / 2, cy, img_w, img_w / r))
        cy += img_w / r + GAP
    return boxes, sum(b[2] * b[3] for b in boxes)


def best_layout(bullets, ratios):
    full_w, full_h = W - 2 * MARGIN, BOTTOM - TOP
    candidates = []
    if not ratios:
        size = fit_font(bullets, full_w, full_h, sizes=(26, 24, 22, 20, 18, 16))
        return {"text": (MARGIN, TOP, full_w, full_h), "size": size or 16, "images": []}
    if not bullets:
        boxes, area = place_row(ratios, MARGIN, TOP, full_w, full_h)
        return {"text": None, "size": None, "images": boxes}
    # Side: text left, figures right (stacked if several).
    for text_w in (4.2, 4.8, 5.4):
        size = fit_font(bullets, text_w, full_h)
        if size:
            img_x = MARGIN + text_w + 0.35
            boxes, area = place_column(ratios, img_x, TOP, W - MARGIN - img_x, full_h)
            candidates.append((area * (size / 22) ** 0.5, {"text": (MARGIN, TOP, text_w, full_h),
                                                           "size": size, "images": boxes}))
    # Top: figures in a row, text below.
    for text_h in (1.4, 1.8, 2.2, 2.6):
        size = fit_font(bullets, full_w, text_h, sizes=(20, 18, 17, 16, 15))
        if size:
            img_h = full_h - text_h - 0.15
            boxes, area = place_row(ratios, MARGIN, TOP, full_w, img_h)
            img_bottom = max(b[1] + b[3] for b in boxes)
            candidates.append((area * (size / 22) ** 0.5, {"text": (MARGIN, img_bottom + 0.15, full_w, text_h),
                                                           "size": size, "images": boxes}))
    if not candidates:
        raise ValueError(f"Text does not fit: {bullets}")
    return max(candidates, key=lambda c: c[0])[1]


# ---------- slides ----------
def blank(prs):
    return prs.slides.add_slide(prs.slide_layouts[6])


def add_text(slide, text, x, y, w, h, size, color=TEXT, bold=False):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    add_runs(p, f"**{text}**" if bold else text, size, color)
    return tb


def add_chrome(slide, title, number):
    add_text(slide, title, MARGIN, 0.35, W - 2 * MARGIN, 0.8, 30, NAVY, bold=True)
    bar = slide.shapes.add_shape(1, Inches(MARGIN), Inches(1.1), Inches(1.2), Inches(0.06))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE
    bar.line.fill.background()
    add_text(slide, str(number), W - MARGIN - 0.6, H - 0.42, 0.6, 0.3, 11, GREY)


def title_slide(prs, meta):
    s = blank(prs)
    band = s.shapes.add_shape(1, 0, 0, Inches(0.35), Inches(H))
    band.fill.solid()
    band.fill.fore_color.rgb = BLUE
    band.line.fill.background()
    add_text(s, meta.get("title", ""), 1.0, 2.2, 11.3, 1.2, 40, NAVY, bold=True)
    add_text(s, meta.get("subtitle", ""), 1.0, 3.4, 11.3, 0.8, 22, GREY)
    add_text(s, meta.get("author", ""), 1.0, 4.8, 11.3, 0.5, 18, TEXT)
    add_text(s, meta.get("date", ""), 1.0, 5.3, 11.3, 0.5, 16, GREY)
    return s


def main():
    meta, slides = parse_deck(SRC.read_text(encoding="utf-8"))
    notes = parse_notes(NOTES.read_text(encoding="utf-8")) if NOTES.exists() else {}

    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(W), Inches(H)

    s = title_slide(prs, meta)
    if 1 in notes:
        s.notes_slide.notes_text_frame.text = notes[1]

    for n, spec in enumerate(slides, start=2):
        s = blank(prs)
        add_chrome(s, spec["title"], n)
        layout = best_layout(spec["bullets"], [ratio(p) for p in spec["images"]])
        for path, (x, y, w, h) in zip(spec["images"], layout["images"]):
            s.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w), Inches(h))
        if layout["text"]:
            add_bullets(s, spec["bullets"], *layout["text"], layout["size"])
        if n in notes:
            s.notes_slide.notes_text_frame.text = notes[n]
        print(f"{n:2d}  {spec['title'][:45]:45s}  font {layout['size']}  figures {len(layout['images'])}")

    prs.save(OUT)
    print(f"Wrote {OUT.relative_to(ROOT)} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    main()
