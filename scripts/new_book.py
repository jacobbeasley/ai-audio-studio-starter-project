#!/usr/bin/env python3
"""
scripts/new_book.py — Zero-dependency scaffolder for adding new books or chapters to a workspace.

Mirrors AI Audio Studio's canonical directory layout (`books/<book_id>/`) so multi-book
series can be expanded cleanly from VS Code, GitHub Copilot, Claude Code, Antigravity IDE,
Cursor, or any terminal.

Subcommands:
    book         Scaffold a new book directory (`books/book-02/`, outline, ledger, Chapter 1, Audio XML)
    add-chapter  Add a new chapter (`chapter-NN.md`, `chapter-NN-outline.md`, and optional Audio XML stub)

Usage:
    python scripts/new_book.py book --id book-02 --title "The Second Tide" --author "M. Vance"
    python scripts/new_book.py add-chapter books/book-01 --title "High Water"
    python scripts/new_book.py add-chapter books/book-01 --number 4 --title "High Water"
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional
from xml.sax.saxutils import escape as xml_escape

if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


def _slugify_book_id(raw: str) -> str:
    clean = re.sub(r"[^a-zA-Z0-9_\-]+", "-", (raw or "").lower().strip()).strip("-")
    return clean or "book-02"


def _next_book_id(books_dir: Path) -> str:
    highest = 0
    if books_dir.is_dir():
        for d in books_dir.iterdir():
            if d.is_dir():
                m = re.match(r"^book-(\d+)$", d.name, re.IGNORECASE)
                if m:
                    highest = max(highest, int(m.group(1)))
    return f"book-{highest + 1:02d}"


def _next_chapter_number(chapters_dir: Path) -> int:
    highest = 0
    if chapters_dir.is_dir():
        for p in chapters_dir.glob("chapter-[0-9]*.md"):
            if "outline" in p.stem.lower():
                continue
            m = re.search(r"chapter-(\d+)", p.stem, re.IGNORECASE)
            if m:
                highest = max(highest, int(m.group(1)))
    return highest + 1


def _cmd_book(args: argparse.Namespace) -> int:
    ws_root = Path(args.workspace).resolve()
    books_dir = ws_root / "books"
    book_id = _slugify_book_id(args.id) if args.id else _next_book_id(books_dir)
    title = (args.title or book_id.replace("-", " ").title()).strip()
    author = (args.author or "Author").strip()
    genre = (args.genre or "Fiction").strip()

    book_dir = books_dir / book_id
    book_xml_dir = book_dir / "book"
    chapters_dir = book_dir / "chapters"
    cover_dir = book_dir / "cover"
    dist_dir = book_dir / "dist" / "radio-theatre"
    audio_dir = book_dir / "audio" / "multitrack-stems"
    auditions_dir = book_dir / "generated" / "auditions"

    for d in (book_xml_dir, chapters_dir, cover_dir, dist_dir, audio_dir, auditions_dir):
        d.mkdir(parents=True, exist_ok=True)

    created_files: List[str] = []

    def _write_if_needed(path: Path, content: str) -> None:
        if path.exists() and not args.force:
            return
        path.write_text(content, encoding="utf-8")
        created_files.append(str(path.relative_to(ws_root).as_posix()))

    _write_if_needed(
        book_dir / "outline.md",
        f"# Outline: *{title}*\n"
        f"### {genre}\n\n"
        f"## Novel Metadata:\n"
        f"NAME: {title}\n"
        f"NOVEL_SUBHEADING: A {genre} Novel\n"
        f"AUTHOR: {author}\n"
        f"ABOUT_THIS_BOOK: {args.logline or 'A new literary novel.'}\n\n"
        f"## Position in Series\n"
        f"- **What came before:** Previous volume or standalone opening.\n"
        f"- **What this book must do:** Establish core conflict and character arcs.\n"
        f"- **What comes after:** TBD\n\n"
        f"## Logline\n"
        f"{args.logline or 'A new literary novel.'}\n\n"
        f"## Plot Summary\n"
        f"{args.logline or 'A new literary novel.'}\n\n"
        f"## Characters (This Book)\n"
        f"**POV Character — Protagonist**\n"
        f"- **Emotional starting state:** Starting equilibrium\n"
        f"- **What they want in this book:** TBD\n"
        f"- **Flaw tested:** TBD\n"
        f"- **How they change:** TBD\n\n"
        f"## Settings\n"
        f"**Primary Setting**\n"
        f"- Grounded, evocative setting.\n"
        f"- Emotional register: {genre}\n\n"
        f"## Themes\n"
        f"1. Core dramatic question.\n\n"
        f"## Chapter List\n"
        f'### Chapter 1 — "The Opening of {title}"\n'
        f"Opening chapter synopsis.\n"
        f"**Hook:** Opening dramatic disturbance.\n\n"
        f"## Subplot Tracker\n"
        f"| Subplot | Description | Chapters Active | Connects to Series Arc? |\n"
        f"|---|---|---|---|\n\n"
        f"## Tone and Voice Notes\n"
        f"{genre}.\n",
    )

    _write_if_needed(
        book_dir / "writing-state.md",
        f"# Writing State: *{title}*\n\n"
        f"## Status\n"
        f"- **Current chapter:** Chapter 1\n"
        f"- **Last completed chapter:** —\n"
        f"- **Book started:** —\n"
        f"- **Book completed:** —\n"
        f"- **Approximate total word count:** 0\n\n"
        f"## Active Threads\n"
        f"| Thread | Introduced in | Status | Expected payoff |\n"
        f"|---|---|---|---|\n"
        f"| Opening hook & inciting incident | Chapter 1 | Open | Act 1 break |\n\n"
        f"## Character State\n"
        f"| Character | Current state / situation |\n"
        f"|---|---|\n"
        f"| Protagonist | Starting equilibrium |\n\n"
        f"## Continuity Flags\n"
        f"| Detail | Established in | Notes |\n"
        f"|---|---|---|\n\n"
        f"## Completed Chapters\n"
        f"| Chapter | Title | Words (est.) | Hook | Date |\n"
        f"|---|---|---|---|---|\n",
    )

    _write_if_needed(
        chapters_dir / "chapter-01-outline.md",
        "# Chapter 1 Outline\n\n- Scene 1: Opening hook.\n",
    )

    _write_if_needed(
        chapters_dir / "chapter-01.md",
        "# Chapter 1\n\n",
    )

    _write_if_needed(
        book_xml_dir / "audio_assets.xml",
        '<?xml version="1.0" encoding="utf-8"?>\n'
        "<audio-assets>\n"
        '  <voices base_dir="voices">\n'
        '    <voice id="narrator" name="Narrator" default_file="narrator.wav" speed="1.0" pitch="0">\n'
        "      <instruct>Observant, warm, measured literary fiction narrator with clear cadence and neutral American accent.</instruct>\n"
        "    </voice>\n"
        "  </voices>\n"
        '  <ambiences base_dir="ambience" />\n'
        '  <musics base_dir="music" />\n'
        '  <sfxes base_dir="sfx" />\n'
        "</audio-assets>\n",
    )

    esc_title = xml_escape(title, {'"': "&quot;"})
    esc_author = xml_escape(author, {'"': "&quot;"})
    ch1_title = f"The Opening of {title}"
    esc_ch1 = xml_escape(ch1_title, {'"': "&quot;"})
    _write_if_needed(
        book_xml_dir / "audiobook.audio.xml",
        '<?xml version="1.0" encoding="utf-8"?>\n'
        f'<audiobook title="{esc_title}" author="{esc_author}" assets="audio_assets.xml">\n'
        "  <frontmatter>\n"
        f'    <speech speaker="narrator" style="formal">{xml_escape(title)}. Written by {xml_escape(author)}.</speech>\n'
        '    <pause duration="2.0s" />\n'
        "  </frontmatter>\n"
        f'  <chapter number="1" title="{esc_ch1}">\n'
        f'    <speech speaker="narrator" style="formal">Chapter 1. {xml_escape(ch1_title)}</speech>\n'
        '    <pause duration="1.2s" />\n'
        "  </chapter>\n"
        "</audiobook>\n",
    )

    payload: Dict[str, Any] = {
        "book_id": book_id,
        "title": title,
        "book_dir": str(book_dir),
        "created_files": created_files,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"[OK] Scaffolded book '{title}' at {book_dir}")
        for rel in created_files:
            print(f"  + {rel}")
    return 0


def _cmd_add_chapter(args: argparse.Namespace) -> int:
    book_dir = Path(args.book_dir).resolve()
    if not book_dir.is_dir():
        print(f"Error: Book directory not found: {book_dir}", file=sys.stderr)
        return 2

    chapters_dir = book_dir / "chapters"
    chapters_dir.mkdir(parents=True, exist_ok=True)
    ch_num = args.number if args.number is not None else _next_chapter_number(chapters_dir)
    ch_title = (args.title or f"Chapter {ch_num}").strip()
    heading = ch_title if ch_title.lower().startswith(f"chapter {ch_num}") else f"Chapter {ch_num}: {ch_title}"

    ch_file = chapters_dir / f"chapter-{ch_num:02d}.md"
    outline_file = chapters_dir / f"chapter-{ch_num:02d}-outline.md"
    created: List[str] = []

    if not ch_file.exists() or args.force:
        ch_file.write_text(f"# {heading}\n\n", encoding="utf-8")
        created.append(str(ch_file))

    if not outline_file.exists() or args.force:
        outline_file.write_text(
            f'# Chapter {ch_num} Outline: "{ch_title}"\n\n'
            f"## Chapter Goal\nTBD\n\n"
            f"## Scenes\n\n"
            f"### Scene 1 — Opening\n"
            f"- **Location:** TBD\n"
            f"- **Active Bridging Hook:** TBD\n",
            encoding="utf-8",
        )
        created.append(str(outline_file))

    xml_updated = False
    xml_path = book_dir / "book" / "audiobook.audio.xml"
    if not args.no_xml and xml_path.is_file():
        try:
            tree = ET.parse(str(xml_path))
            root = tree.getroot()
            if root.find(f"chapter[@number='{ch_num}']") is None:
                ch_el = ET.SubElement(root, "chapter", attrib={"number": str(ch_num), "title": ch_title})
                sp = ET.SubElement(ch_el, "speech", attrib={"speaker": "narrator", "style": "formal"})
                sp.text = f"Chapter {ch_num}. {ch_title}"
                ET.SubElement(ch_el, "pause", attrib={"duration": "1.2s"})
                ET.indent(tree, space="  ")
                tree.write(str(xml_path), encoding="utf-8", xml_declaration=True)
                xml_updated = True
        except ET.ParseError:
            pass

    payload = {
        "book_dir": str(book_dir),
        "chapter_number": ch_num,
        "title": ch_title,
        "created_files": created,
        "audiobook_xml_updated": xml_updated,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"[OK] Added Chapter {ch_num:02d} ('{ch_title}') in {book_dir.name}")
        for f in created:
            print(f"  + {f}")
        if xml_updated:
            print(f"  ~ Appended <chapter number=\"{ch_num}\"> stub to {xml_path.name}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Zero-dependency book and chapter scaffolder for AI Audio Studio workspaces.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_book = sub.add_parser("book", help="Scaffold a new book under books/<book_id>/.")
    p_book.add_argument("--workspace", default=".", help="Workspace root directory (default: .).")
    p_book.add_argument("--id", default=None, help="Book folder ID (e.g. book-02; auto-increments if omitted).")
    p_book.add_argument("--title", default=None, help="Book title.")
    p_book.add_argument("--author", default="Author", help="Author name.")
    p_book.add_argument("--genre", default="Fiction", help="Genre & tone.")
    p_book.add_argument("--logline", default="", help="Optional one-sentence logline.")
    p_book.add_argument("--force", action="store_true", help="Overwrite existing starter files.")
    p_book.add_argument("--json", action="store_true", help="Output JSON summary.")

    p_ch = sub.add_parser("add-chapter", help="Add a new chapter markdown + outline stub to an existing book.")
    p_ch.add_argument("book_dir", help="Path to book directory (e.g. books/book-01).")
    p_ch.add_argument("--number", type=int, default=None, help="Chapter number (defaults to next sequential number).")
    p_ch.add_argument("--title", default=None, help="Chapter title.")
    p_ch.add_argument("--no-xml", action="store_true", help="Skip appending a chapter stub to book/audiobook.audio.xml.")
    p_ch.add_argument("--force", action="store_true", help="Overwrite existing chapter files.")
    p_ch.add_argument("--json", action="store_true", help="Output JSON summary.")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "book":
        return _cmd_book(args)
    if args.command == "add-chapter":
        return _cmd_add_chapter(args)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
