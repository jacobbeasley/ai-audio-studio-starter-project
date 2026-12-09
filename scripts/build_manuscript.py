#!/usr/bin/env python3
"""
scripts/build_manuscript.py — Zero-dependency multi-format manuscript compiler.

Compiles `books/<book_id>/chapters/chapter-*.md` and `outline.md` metadata into:
  - md   : Unified single Markdown manuscript (<book>.md)
  - html : Self-contained, print-ready styled HTML (<book>.html — Print → Save as PDF)
  - epub : Standards-compliant EPUB 3.0 eBook (<book>.epub) with TOC & optional cover
  - txt  : Clean plain-text manuscript (<book>.txt)
  - tts  : Spoken-audio-optimized plain text (<book>_tts.txt)

Usage:
    python scripts/build_manuscript.py books/book-01 --format all
    python scripts/build_manuscript.py books/book-01 --format html epub
    python scripts/build_manuscript.py books/book-01 --format md --out books/book-01/book/book.md
    python scripts/build_manuscript.py books/book-01 --chapters 1-5 --format html
"""

from __future__ import annotations

import argparse
import datetime as _dt
import html
import json
import re
import sys
import uuid
import zipfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple

if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

SCENE_BREAK_RE = re.compile(r"^\s*(?:---|\*\*\*|___|(?:\*\s*){3,})\s*$")


# ── Metadata & Chapter Discovery ──────────────────────────────────────────────

def parse_outline_metadata(outline_path: Path) -> Dict[str, str]:
    """Extracts metadata from `outline.md` (supports both Novel Metadata block and top headers)."""
    metadata: Dict[str, str] = {}
    if not outline_path.is_file():
        return metadata

    text = outline_path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()

    # 1. Explicit ALL_CAPS: value lines anywhere near top or inside Novel Metadata block
    in_meta = False
    for line in lines:
        s = line.strip()
        if re.match(r"^#*\s*Novel Metadata\s*:?", s, re.IGNORECASE):
            in_meta = True
            continue
        if in_meta and s == "---" and metadata:
            in_meta = False
            continue
        m = re.match(r"^([A-Z][A-Z0-9_]{2,})\s*:\s*(.*)$", s)
        if m:
            key, val = m.group(1).strip(), m.group(2).strip()
            if val:
                metadata.setdefault(key, val)

    # 2. Fallback to bold markdown headers (`**Author:** ...`, `# Outline: *Title*`)
    if "NAME" not in metadata:
        m_title = re.search(r"^#\s*Outline:\s*\*?(.+?)\*?\s*$", text, re.MULTILINE)
        if m_title:
            metadata["NAME"] = m_title.group(1).strip()
    if "AUTHOR" not in metadata:
        m_auth = re.search(r"^\*\*Author:\*\*\s*(.+?)\s*$", text, re.MULTILINE)
        if m_auth:
            metadata["AUTHOR"] = m_auth.group(1).strip()

    return metadata


def get_chapter_files(chapters_dir: Path, chapter_range: Optional[Tuple[int, int]] = None) -> List[Tuple[int, Path]]:
    """Finds and numerically sorts `chapter-*.md` files (excluding `*-outline.md`)."""
    if not chapters_dir.is_dir():
        return []
    found: List[Tuple[int, Path]] = []
    for p in chapters_dir.glob("chapter-[0-9]*.md"):
        if "outline" in p.stem.lower():
            continue
        m = re.search(r"chapter-(\d+)", p.stem, re.IGNORECASE)
        if m:
            num = int(m.group(1))
            if chapter_range and not (chapter_range[0] <= num <= chapter_range[1]):
                continue
            found.append((num, p))
    found.sort(key=lambda item: item[0])
    return found


def extract_chapter_title(text: str, ch_num: int) -> str:
    for ln in text.splitlines():
        s = ln.strip()
        if s.startswith("#"):
            return re.sub(r"^#+\s*", "", s).strip()
    return f"Chapter {ch_num}"


def parse_chapter_range(spec: Optional[str]) -> Optional[Tuple[int, int]]:
    if not spec:
        return None
    m = re.match(r"^\s*(\d+)\s*(?:-\s*(\d+))?\s*$", spec)
    if not m:
        raise ValueError(f"Invalid --chapters range '{spec}'. Expected e.g. '1-5' or '3'.")
    start = int(m.group(1))
    end = int(m.group(2)) if m.group(2) else start
    return (min(start, end), max(start, end))


# ── Markdown → XHTML Inline/Block Renderer (Stdlib-Only) ──────────────────────

def _render_inline_xhtml(text: str) -> str:
    escaped = html.escape(text, quote=False)
    # Inline code
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    # Bold + Italic
    escaped = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", escaped)
    # Bold
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"__(.+?)__", r"<strong>\1</strong>", escaped)
    # Italic
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)
    escaped = re.sub(r"(?<!\w)_([^_]+)_(?!\w)", r"<em>\1</em>", escaped)
    return escaped


def markdown_to_xhtml_blocks(md_text: str) -> str:
    """Converts chapter Markdown prose to clean XHTML paragraphs, headings, blockquotes, and scene breaks."""
    blocks: List[str] = []
    para_buf: List[str] = []
    quote_buf: List[str] = []
    first_para_after_heading = False

    def flush_para() -> None:
        nonlocal first_para_after_heading
        if not para_buf:
            return
        body = _render_inline_xhtml(" ".join(para_buf))
        cls_attr = ' class="first"' if first_para_after_heading else ""
        blocks.append(f"<p{cls_attr}>{body}</p>")
        para_buf.clear()
        first_para_after_heading = False

    def flush_quote() -> None:
        if not quote_buf:
            return
        body = _render_inline_xhtml(" ".join(quote_buf))
        blocks.append(f"<blockquote><p>{body}</p></blockquote>")
        quote_buf.clear()

    for line in md_text.splitlines():
        s = line.strip()
        if not s:
            flush_para()
            flush_quote()
            continue

        if SCENE_BREAK_RE.match(s):
            flush_para()
            flush_quote()
            blocks.append('<p class="scene-break" aria-label="Scene break">* &#160; * &#160; *</p>')
            first_para_after_heading = True
            continue

        m_h = re.match(r"^(#{1,3})\s+(.*)$", s)
        if m_h:
            flush_para()
            flush_quote()
            level = min(len(m_h.group(1)), 3)
            # Inside chapters, render # as h2 so book title owns h1 in combined HTML
            tag = f"h{min(level + 1, 4)}"
            blocks.append(f"<{tag}>{_render_inline_xhtml(m_h.group(2).strip())}</{tag}>")
            first_para_after_heading = True
            continue

        if s.startswith(">"):
            flush_para()
            quote_buf.append(s.lstrip(">").strip())
            continue

        flush_quote()
        para_buf.append(s)

    flush_para()
    flush_quote()
    return "\n".join(blocks)


# ── Format Builders ───────────────────────────────────────────────────────────

def build_markdown(
    book_dir: Path,
    chapters: List[Tuple[int, Path]],
    meta: Dict[str, str],
    out_file: Path,
) -> Path:
    title = meta.get("NAME", book_dir.name.replace("-", " ").title())
    subheading = meta.get("NOVEL_SUBHEADING", "")
    author = meta.get("AUTHOR", "Author")
    about_book = meta.get("ABOUT_THIS_BOOK", "")
    about_author = meta.get("ABOUT_THE_AUTHOR", "")
    after_text = meta.get("TEXT_AFTER_NOVEL", "")

    parts: List[str] = [f"# {title}\n\n"]
    if subheading:
        parts.append(f"**{subheading}**\n\n")
    parts.append(f"*by {author}*\n\n---\n\n")

    if about_book:
        parts.append(f"## About This Book\n\n{about_book}\n\n---\n\n")
    if about_author:
        parts.append(f"## About the Author\n\n{about_author}\n\n---\n\n")

    for idx, (_, ch_path) in enumerate(chapters, start=1):
        content = ch_path.read_text(encoding="utf-8", errors="replace").strip()
        if idx > 1:
            parts.append("\n\n---\n\n")
        parts.append(content + "\n")

    parts.append("\n\n---\n\n")
    if after_text:
        parts.append(f"{after_text}\n\n")
    parts.append(
        "*The characters and events in this book are fictional. "
        "Any resemblance to real persons, living or dead, is coincidental.*\n\n"
        f"*© {author}. All rights reserved.*\n"
    )

    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text("".join(parts), encoding="utf-8")
    return out_file


BOOK_CSS = """\
@page {
  size: 6in 9in;
  margin: 0.85in 0.75in 0.9in 0.75in;
}
body {
  font-family: Georgia, "Palatino Linotype", "Book Antiqua", Palatino, serif;
  font-size: 11.5pt;
  line-height: 1.6;
  color: #1a1a1a;
  max-width: 38em;
  margin: 0 auto;
  padding: 2rem 1.5rem 4rem;
}
header.title-page {
  text-align: center;
  padding: 4rem 0 3rem;
  border-bottom: 1px solid #d4d4d4;
  margin-bottom: 2.5rem;
}
header.title-page h1 {
  font-size: 2.2rem;
  letter-spacing: 0.03em;
  margin-bottom: 0.4rem;
}
header.title-page .subtitle {
  font-style: italic;
  color: #444;
  margin: 0.4rem 0 1.2rem;
}
header.title-page .author {
  font-size: 1.15rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}
nav.toc {
  margin: 2rem 0 3rem;
  padding: 1.25rem 1.5rem;
  background: #fafafa;
  border: 1px solid #e5e5e5;
}
nav.toc h2 {
  margin-top: 0;
  font-size: 1.1rem;
  letter-spacing: 0.08em;
  text-transform: uppercase;
}
nav.toc ol {
  padding-left: 1.3rem;
  margin: 0;
}
nav.toc li {
  margin: 0.35rem 0;
}
nav.toc a {
  color: #1a1a1a;
  text-decoration: none;
}
section.chapter {
  margin-top: 3rem;
}
section.chapter h2 {
  text-align: center;
  font-size: 1.45rem;
  margin: 2rem 0 1.6rem;
  letter-spacing: 0.03em;
}
p {
  margin: 0;
  text-indent: 1.5em;
  text-align: justify;
  hyphens: auto;
}
p.first, section.frontmatter p, section.backmatter p {
  text-indent: 0;
  margin-bottom: 0.75em;
}
p.scene-break {
  text-indent: 0;
  text-align: center;
  margin: 1.6em 0;
  letter-spacing: 0.35em;
  color: #555;
}
blockquote {
  margin: 1em 2em;
  font-style: italic;
}
blockquote p {
  text-indent: 0;
}
section.backmatter {
  margin-top: 3.5rem;
  padding-top: 1.5rem;
  border-top: 1px solid #d4d4d4;
  font-size: 0.95rem;
  color: #333;
}
@media print {
  body {
    max-width: none;
    padding: 0;
    font-size: 11pt;
  }
  header.title-page {
    border-bottom: none;
    page-break-after: always;
    break-after: page;
  }
  nav.toc {
    background: none;
    border: none;
    page-break-after: always;
    break-after: page;
  }
  section.chapter {
    margin-top: 0;
    page-break-before: always;
    break-before: page;
  }
  section.backmatter {
    border-top: none;
    page-break-before: always;
    break-before: page;
  }
}
"""


def build_html(
    book_dir: Path,
    chapters: List[Tuple[int, Path]],
    meta: Dict[str, str],
    out_file: Path,
) -> Path:
    title = meta.get("NAME", book_dir.name.replace("-", " ").title())
    subheading = meta.get("NOVEL_SUBHEADING", "")
    author = meta.get("AUTHOR", "Author")
    about_book = meta.get("ABOUT_THIS_BOOK", "")
    about_author = meta.get("ABOUT_THE_AUTHOR", "")
    after_text = meta.get("TEXT_AFTER_NOVEL", "")

    toc_items: List[str] = []
    chapter_sections: List[str] = []
    for ch_num, ch_path in chapters:
        raw = ch_path.read_text(encoding="utf-8", errors="replace")
        ch_title = extract_chapter_title(raw, ch_num)
        anchor = f"chapter-{ch_num:02d}"
        toc_items.append(f'<li><a href="#{anchor}">{html.escape(ch_title)}</a></li>')
        body_html = markdown_to_xhtml_blocks(raw)
        chapter_sections.append(f'<section class="chapter" id="{anchor}">\n{body_html}\n</section>')

    front_sections: List[str] = []
    if about_book:
        front_sections.append(
            f'<section class="frontmatter"><h2>About This Book</h2><p>{_render_inline_xhtml(about_book)}</p></section>'
        )

    back_parts: List[str] = []
    if after_text:
        back_parts.append(f"<p>{_render_inline_xhtml(after_text)}</p>")
    if about_author:
        back_parts.append(f"<h3>About the Author</h3><p>{_render_inline_xhtml(about_author)}</p>")
    back_parts.append(
        "<p><em>The characters and events in this book are fictional. "
        "Any resemblance to real persons, living or dead, is coincidental.</em></p>"
    )
    back_parts.append(f"<p><em>&#169; {html.escape(author)}. All rights reserved.</em></p>")

    subtitle_html = f'<p class="subtitle">{html.escape(subheading)}</p>' if subheading else ""
    doc = (
        "<!DOCTYPE html>\n"
        '<html lang="en">\n'
        "<head>\n"
        '  <meta charset="utf-8" />\n'
        '  <meta name="viewport" content="width=device-width, initial-scale=1" />\n'
        f"  <title>{html.escape(title)} — {html.escape(author)}</title>\n"
        f"  <style>\n{BOOK_CSS}  </style>\n"
        "</head>\n"
        "<body>\n"
        '  <header class="title-page">\n'
        f"    <h1>{html.escape(title)}</h1>\n"
        f"    {subtitle_html}\n"
        f'    <p class="author">By {html.escape(author)}</p>\n'
        "  </header>\n"
        + ("\n".join(front_sections) + "\n" if front_sections else "")
        + '  <nav class="toc" aria-label="Table of Contents">\n'
        + "    <h2>Contents</h2>\n"
        + "    <ol>\n      "
        + "\n      ".join(toc_items)
        + "\n    </ol>\n"
        + "  </nav>\n"
        + "\n".join(chapter_sections)
        + '\n  <section class="backmatter">\n    '
        + "\n    ".join(back_parts)
        + "\n  </section>\n"
        + "</body>\n"
        + "</html>\n"
    )
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(doc, encoding="utf-8")
    return out_file


def _find_cover_image(book_dir: Path) -> Optional[Tuple[Path, str]]:
    candidates = [
        book_dir / "cover" / "cover.png",
        book_dir / "cover" / "cover.jpg",
        book_dir / "cover" / "cover.jpeg",
        book_dir / "cover.png",
        book_dir / "cover.jpg",
    ]
    for cand in candidates:
        if cand.is_file():
            media = "image/png" if cand.suffix.lower() == ".png" else "image/jpeg"
            return cand, media
    return None


def _epub_xhtml(title: str, body_html: str) -> str:
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        "<!DOCTYPE html>\n"
        '<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="en" lang="en">\n'
        "<head>\n"
        '  <meta charset="utf-8" />\n'
        f"  <title>{html.escape(title)}</title>\n"
        '  <link rel="stylesheet" type="text/css" href="style.css" />\n'
        "</head>\n"
        "<body>\n"
        f"{body_html}\n"
        "</body>\n"
        "</html>\n"
    )


def build_epub(
    book_dir: Path,
    chapters: List[Tuple[int, Path]],
    meta: Dict[str, str],
    out_file: Path,
) -> Path:
    """Builds a standards-compliant EPUB 3.0 archive using only stdlib zipfile."""
    title = meta.get("NAME", book_dir.name.replace("-", " ").title())
    subheading = meta.get("NOVEL_SUBHEADING", "")
    author = meta.get("AUTHOR", "Author")
    about_book = meta.get("ABOUT_THIS_BOOK", "")
    about_author = meta.get("ABOUT_THE_AUTHOR", "")
    after_text = meta.get("TEXT_AFTER_NOVEL", "")
    book_uuid = f"urn:uuid:{uuid.uuid5(uuid.NAMESPACE_DNS, f'{author}:{title}')}"
    modified = _dt.datetime.now(_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    cover_info = _find_cover_image(book_dir)

    manifest_items: List[str] = [
        '    <item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav" />',
        '    <item id="css" href="style.css" media-type="text/css" />',
        '    <item id="titlepage" href="title.xhtml" media-type="application/xhtml+xml" />',
    ]
    spine_items: List[str] = ['    <itemref idref="titlepage" />']
    nav_entries: List[str] = []
    chapter_blobs: List[Tuple[str, str]] = []

    if cover_info:
        cover_path, cover_media = cover_info
        cover_ext = ".png" if cover_media == "image/png" else ".jpg"
        cover_href = f"images/cover{cover_ext}"
        manifest_items.append(
            f'    <item id="cover-image" href="{cover_href}" media-type="{cover_media}" properties="cover-image" />'
        )
        manifest_items.append(
            '    <item id="cover" href="cover.xhtml" media-type="application/xhtml+xml" />'
        )
        spine_items.insert(0, '    <itemref idref="cover" />')

    for ch_num, ch_path in chapters:
        raw = ch_path.read_text(encoding="utf-8", errors="replace")
        ch_title = extract_chapter_title(raw, ch_num)
        item_id = f"ch{ch_num:03d}"
        href = f"chapter-{ch_num:03d}.xhtml"
        manifest_items.append(
            f'    <item id="{item_id}" href="{href}" media-type="application/xhtml+xml" />'
        )
        spine_items.append(f'    <itemref idref="{item_id}" />')
        nav_entries.append(f'      <li><a href="{href}">{html.escape(ch_title)}</a></li>')
        body_html = f'<section class="chapter">\n{markdown_to_xhtml_blocks(raw)}\n</section>'
        chapter_blobs.append((href, _epub_xhtml(ch_title, body_html)))

    manifest_items.append(
        '    <item id="backmatter" href="backmatter.xhtml" media-type="application/xhtml+xml" />'
    )
    spine_items.append('    <itemref idref="backmatter" />')

    subtitle_html = f'<p class="subtitle">{html.escape(subheading)}</p>' if subheading else ""
    about_html = f'<section class="frontmatter"><p>{_render_inline_xhtml(about_book)}</p></section>' if about_book else ""
    title_xhtml = _epub_xhtml(
        title,
        f'<header class="title-page"><h1>{html.escape(title)}</h1>{subtitle_html}'
        f'<p class="author">By {html.escape(author)}</p></header>{about_html}',
    )

    back_lines: List[str] = []
    if after_text:
        back_lines.append(f"<p>{_render_inline_xhtml(after_text)}</p>")
    if about_author:
        back_lines.append(f"<h2>About the Author</h2><p>{_render_inline_xhtml(about_author)}</p>")
    back_lines.append(
        "<p><em>The characters and events in this book are fictional. "
        "Any resemblance to real persons, living or dead, is coincidental.</em></p>"
    )
    back_lines.append(f"<p><em>&#169; {html.escape(author)}. All rights reserved.</em></p>")
    back_xhtml = _epub_xhtml("Backmatter", '<section class="backmatter">\n' + "\n".join(back_lines) + "\n</section>")

    nav_xhtml = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        "<!DOCTYPE html>\n"
        '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">\n'
        "<head>\n"
        '  <meta charset="utf-8" />\n'
        "  <title>Table of Contents</title>\n"
        '  <link rel="stylesheet" type="text/css" href="style.css" />\n'
        "</head>\n"
        "<body>\n"
        '  <nav epub:type="toc" id="toc">\n'
        "    <h1>Contents</h1>\n"
        "    <ol>\n"
        + "\n".join(nav_entries)
        + "\n    </ol>\n"
        "  </nav>\n"
        "</body>\n"
        "</html>\n"
    )

    cover_meta = '    <meta name="cover" content="cover-image" />\n' if cover_info else ""
    content_opf = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid">\n'
        '  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">\n'
        f'    <dc:identifier id="bookid">{book_uuid}</dc:identifier>\n'
        f"    <dc:title>{html.escape(title)}</dc:title>\n"
        f"    <dc:creator>{html.escape(author)}</dc:creator>\n"
        "    <dc:language>en</dc:language>\n"
        f'    <meta property="dcterms:modified">{modified}</meta>\n'
        f"{cover_meta}"
        "  </metadata>\n"
        "  <manifest>\n"
        + "\n".join(manifest_items)
        + "\n  </manifest>\n"
        "  <spine>\n"
        + "\n".join(spine_items)
        + "\n  </spine>\n"
        "</package>\n"
    )

    container_xml = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">\n'
        "  <rootfiles>\n"
        '    <rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml" />\n'
        "  </rootfiles>\n"
        "</container>\n"
    )

    out_file.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out_file, "w") as zf:
        # EPUB spec requires `mimetype` first and stored uncompressed
        zf.writestr("mimetype", "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        zf.writestr("META-INF/container.xml", container_xml, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/content.opf", content_opf, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/nav.xhtml", nav_xhtml, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/style.css", BOOK_CSS, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/title.xhtml", title_xhtml, compress_type=zipfile.ZIP_DEFLATED)
        zf.writestr("OEBPS/backmatter.xhtml", back_xhtml, compress_type=zipfile.ZIP_DEFLATED)

        if cover_info:
            cover_path, cover_media = cover_info
            cover_ext = ".png" if cover_media == "image/png" else ".jpg"
            cover_href = f"images/cover{cover_ext}"
            zf.writestr(f"OEBPS/{cover_href}", cover_path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)
            cover_xhtml = _epub_xhtml(
                "Cover",
                f'<div style="text-align:center;"><img src="{cover_href}" alt="Cover" style="max-width:100%;height:auto;" /></div>',
            )
            zf.writestr("OEBPS/cover.xhtml", cover_xhtml, compress_type=zipfile.ZIP_DEFLATED)

        for href, xhtml_text in chapter_blobs:
            zf.writestr(f"OEBPS/{href}", xhtml_text, compress_type=zipfile.ZIP_DEFLATED)

    return out_file


def build_plain_text(
    book_dir: Path,
    chapters: List[Tuple[int, Path]],
    meta: Dict[str, str],
    out_file: Path,
) -> Path:
    title = meta.get("NAME", book_dir.name.replace("-", " ").title())
    author = meta.get("AUTHOR", "Author")
    subheading = meta.get("NOVEL_SUBHEADING", "")

    parts: List[str] = [title.upper(), f"By {author}"]
    if subheading:
        parts.append(subheading)
    parts.append("\n" + "=" * 50 + "\n")

    for _, ch_path in chapters:
        content = ch_path.read_text(encoding="utf-8", errors="replace")
        content = re.sub(r"^#+\s*(.*)$", lambda m: f"\n\n{m.group(1).strip().upper()}\n", content, flags=re.MULTILINE)
        content = re.sub(r"^[ \t]*(?:---|\*\*\*|___)[ \t]*$", "\n* * *\n", content, flags=re.MULTILINE)
        content = re.sub(r"\*\*([^*]+)\*\*", r"\1", content)
        content = re.sub(r"\*([^*]+)\*", r"\1", content)
        content = re.sub(r"__([^_]+)__", r"\1", content)
        content = re.sub(r"_([^_]+)_", r"\1", content)
        content = content.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'")
        parts.append(content.strip())
        parts.append("\n\n" + "-" * 40 + "\n\n")

    parts.append(
        "\nTHE END\n\n"
        f"Copyright (c) {author}. All rights reserved.\n"
        "This book is a work of fiction.\n"
    )
    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text("\n".join(parts), encoding="utf-8")
    return out_file


def build_tts_text(
    book_dir: Path,
    chapters: List[Tuple[int, Path]],
    meta: Dict[str, str],
    out_file: Path,
) -> Path:
    title = meta.get("NAME", book_dir.name.replace("-", " ").title())
    author = meta.get("AUTHOR", "Author")

    raw_chunks = [f"... {title}. Written by {author}.\n\n"]
    for _, ch_path in chapters:
        raw_chunks.append(ch_path.read_text(encoding="utf-8", errors="replace").strip() + "\n\n---\n\n")
    text = "".join(raw_chunks)

    text = re.sub(r"^[ \t]*(?:---|\*\*\*|___)[ \t]*$", "...", text, flags=re.MULTILINE)
    text = re.sub(r"^[ \t]*#+[ \t]*", "... ", text, flags=re.MULTILINE)
    text = text.replace("#", "")
    text = text.replace("©", "Copyright").replace("—", " ... ").replace("–", " to ").replace("…", "...")
    text = re.sub(r"\s+&\s+", " and ", text).replace("&amp;", " and ")
    for tok in ("***", "___", "**", "__", "*", "`"):
        text = text.replace(tok, "")
    text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
    text = text.replace("\u201c", '"').replace("\u201d", '"').replace("\u2018", "'").replace("\u2019", "'")
    text = re.sub(r"\b([Cc]hapter\s+)0([1-9])\b", r"\1\2", text)
    for pat, repl in (
        (r"\bSt\.", "Saint"),
        (r"\bDr\.", "Doctor"),
        (r"\bMr\.", "Mister"),
        (r"\bMrs\.", "Missus"),
        (r"\bMs\.", "Miss"),
        (r"\bProf\.", "Professor"),
        (r"\bvs\.", "versus"),
        (r"\betc\.", "et cetera"),
    ):
        text = re.sub(pat, repl, text)
    text = re.sub(r"[ \t]+$", "", text, flags=re.MULTILINE)
    text = re.sub(r"\n{4,}", "\n\n\n", text).strip() + "\n"

    out_file.parent.mkdir(parents=True, exist_ok=True)
    out_file.write_text(text, encoding="utf-8")
    return out_file


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Zero-dependency manuscript compiler (Markdown, print-ready HTML, EPUB 3, Plain Text, TTS Text).",
    )
    parser.add_argument("book_dir", help="Path to book directory (e.g. books/book-01).")
    parser.add_argument(
        "--format",
        nargs="+",
        default=["all"],
        choices=["all", "md", "html", "epub", "txt", "tts"],
        help="Output format(s) to compile (default: all).",
    )
    parser.add_argument(
        "--out",
        default=None,
        help="Output directory (or single file path when compiling one format). Defaults to <book_dir>/dist/.",
    )
    parser.add_argument(
        "--chapters",
        default=None,
        help="Optional chapter range filter (e.g. '1-5' or '3').",
    )
    parser.add_argument("--json", action="store_true", help="Output compilation manifest as JSON.")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    book_dir = Path(args.book_dir).resolve()
    if not book_dir.is_dir():
        print(f"Error: Book directory not found: {book_dir}", file=sys.stderr)
        return 2

    try:
        ch_range = parse_chapter_range(args.chapters)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    chapters = get_chapter_files(book_dir / "chapters", chapter_range=ch_range)
    if not chapters:
        print(f"Error: No chapter-*.md files found in {book_dir / 'chapters'}", file=sys.stderr)
        return 1

    meta = parse_outline_metadata(book_dir / "outline.md")
    formats = ["md", "html", "epub", "txt", "tts"] if "all" in args.format else list(dict.fromkeys(args.format))
    stem = book_dir.name

    out_arg = Path(args.out).resolve() if args.out else (book_dir / "dist")
    single_file_target = len(formats) == 1 and out_arg.suffix.lower() in {".md", ".html", ".epub", ".txt"}

    def resolve_out(fmt: str) -> Path:
        if single_file_target:
            return out_arg
        ext_map = {"md": f"{stem}.md", "html": f"{stem}.html", "epub": f"{stem}.epub", "txt": f"{stem}.txt", "tts": f"{stem}_tts.txt"}
        return out_arg / ext_map[fmt]

    builders = {
        "md": build_markdown,
        "html": build_html,
        "epub": build_epub,
        "txt": build_plain_text,
        "tts": build_tts_text,
    }

    outputs: Dict[str, str] = {}
    for fmt in formats:
        built = builders[fmt](book_dir, chapters, meta, resolve_out(fmt))
        outputs[fmt] = str(built)

    if args.json:
        print(
            json.dumps(
                {
                    "book_dir": str(book_dir),
                    "title": meta.get("NAME", stem),
                    "chapters_compiled": len(chapters),
                    "outputs": outputs,
                },
                indent=2,
            )
        )
    else:
        print(f"Compiled {len(chapters)} chapter(s) from '{meta.get('NAME', stem)}':")
        for fmt, path_str in outputs.items():
            print(f"  [{fmt.upper():4s}] {path_str}")
        if "html" in outputs:
            print("Tip: Open the .html file in any browser and use Print -> Save as PDF for a print-ready book PDF.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
