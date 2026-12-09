#!/usr/bin/env python3
"""
scripts/wordcount.py — Zero-dependency manuscript word count, pacing & progress analyzer.

Scans a book directory (e.g. `books/book-01`) or an entire workspace (`books/`),
cross-references `outline.md` for planned chapters, and reports:
  - Per-chapter word count, scene count, paragraph count, and average sentence length
  - Dialogue-to-narration ratio (% of words inside straight or curly quotes)
  - Estimated reading time (~250 wpm) and audiobook runtime (~150 wpm)
  - Progress toward an optional `--target` word count
  - Flags for stub chapters (<100w), length outliers, and planned chapters not yet drafted

Usage:
    python scripts/wordcount.py books/book-01
    python scripts/wordcount.py books/book-01 --target 80000
    python scripts/wordcount.py books/book-01 --markdown
    python scripts/wordcount.py . --json
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

WORD_RE = re.compile(r"\b[\w']+\b")
QUOTE_RE = re.compile(r'[“"][^”"\n]+[”"]')
SCENE_BREAK_RE = re.compile(r"^\s*(?:---|\*\*\*|___|(?:\*\s*){3,})\s*$")
SENTENCE_END_RE = re.compile(r"[.!?]+(?:[\"”’'\)\]]|\s|$)")


def _parse_outline(outline_path: Path) -> Tuple[str, Dict[int, str]]:
    """Extracts book title and planned chapter titles from outline.md."""
    if not outline_path.is_file():
        return "", {}
    text = outline_path.read_text(encoding="utf-8", errors="replace")
    title = ""
    m_name = re.search(r"^NAME\s*:\s*(.+)$", text, re.MULTILINE)
    if m_name:
        title = m_name.group(1).strip()
    else:
        m_h1 = re.search(r"^#\s*Outline:\s*\*?(.+?)\*?\s*$", text, re.MULTILINE)
        if m_h1:
            title = m_h1.group(1).strip()

    planned: Dict[int, str] = {}
    # Match `### Chapter 1 — "Title"` or `### Chapter 1: Title`
    for m in re.finditer(r'^###\s+Chapter\s+(\d+)\s*(?:[—–:\-]\s*["“]?(.+?)["”]?)?\s*$', text, re.MULTILINE | re.IGNORECASE):
        num = int(m.group(1))
        ch_title = (m.group(2) or "").strip()
        planned[num] = ch_title
    # Also match `- **Chapter 01:** Title`
    if not planned:
        for m in re.finditer(r"^\s*[-*]\s*\*\*Chapter\s+(\d+)\s*:?\*\*\s*(.+?)(?:\s*\(\d+\s+words\))?\s*$", text, re.MULTILINE | re.IGNORECASE):
            num = int(m.group(1))
            planned[num] = m.group(2).strip()

    return title, planned


def _extract_heading(text: str) -> str:
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("#"):
            return re.sub(r"^#+\s*", "", s).strip()
    return ""


def analyze_chapter(chapter_path: Path, chapter_num: int, planned_title: str = "") -> Dict[str, Any]:
    raw = chapter_path.read_text(encoding="utf-8", errors="replace")
    lines = raw.splitlines()

    prose_lines: List[str] = []
    scene_breaks = 0
    for ln in lines:
        s = ln.strip()
        if s.startswith("#"):
            continue
        if SCENE_BREAK_RE.match(s):
            scene_breaks += 1
            continue
        prose_lines.append(ln)

    prose = "\n".join(prose_lines).strip()
    words = WORD_RE.findall(prose)
    word_count = len(words)

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", prose) if p.strip()]
    para_count = len(paragraphs)

    dialogue_words = sum(len(WORD_RE.findall(q)) for q in QUOTE_RE.findall(prose))
    dialogue_pct = round((dialogue_words / word_count) * 100.0, 1) if word_count else 0.0

    sentence_count = len(SENTENCE_END_RE.findall(prose))
    if sentence_count == 0 and word_count > 0:
        sentence_count = 1
    avg_sentence_len = round(word_count / sentence_count, 1) if sentence_count else 0.0

    heading = _extract_heading(raw)
    title = planned_title or heading or f"Chapter {chapter_num}"

    return {
        "number": chapter_num,
        "file": chapter_path.name,
        "title": title,
        "status": "stub" if word_count < 100 else "drafted",
        "words": word_count,
        "scenes": (scene_breaks + 1) if word_count > 0 else 0,
        "paragraphs": para_count,
        "sentences": sentence_count,
        "avg_sentence_words": avg_sentence_len,
        "dialogue_words": dialogue_words,
        "dialogue_pct": dialogue_pct,
        "reading_minutes": round(word_count / 250.0, 1),
        "audio_minutes": round(word_count / 150.0, 1),
        "flags": ["STUB"] if word_count < 100 else [],
    }


def analyze_book(book_dir: Path, target_words: Optional[int] = None) -> Dict[str, Any]:
    book_dir = book_dir.resolve()
    outline_title, planned = _parse_outline(book_dir / "outline.md")
    title = outline_title or book_dir.name.replace("-", " ").title()

    chapters_dir = book_dir / "chapters"
    chapter_files: Dict[int, Path] = {}
    if chapters_dir.is_dir():
        for p in chapters_dir.glob("chapter-*.md"):
            if "outline" in p.stem.lower():
                continue
            m = re.search(r"chapter-(\d+)", p.stem, re.IGNORECASE)
            if m:
                chapter_files[int(m.group(1))] = p

    all_nums = sorted(set(chapter_files.keys()) | set(planned.keys()))
    chapters: List[Dict[str, Any]] = []
    for num in all_nums:
        if num in chapter_files:
            chapters.append(analyze_chapter(chapter_files[num], num, planned_title=planned.get(num, "")))
        else:
            chapters.append(
                {
                    "number": num,
                    "file": f"chapter-{num:02d}.md",
                    "title": planned.get(num) or f"Chapter {num}",
                    "status": "missing",
                    "words": 0,
                    "scenes": 0,
                    "paragraphs": 0,
                    "sentences": 0,
                    "avg_sentence_words": 0.0,
                    "dialogue_words": 0,
                    "dialogue_pct": 0.0,
                    "reading_minutes": 0.0,
                    "audio_minutes": 0.0,
                    "flags": ["MISSING"],
                }
            )

    # Outlier detection on drafted chapters
    drafted_wcs = [c["words"] for c in chapters if c["status"] == "drafted"]
    if len(drafted_wcs) >= 4:
        med = statistics.median(drafted_wcs)
        if med > 0:
            for c in chapters:
                if c["status"] == "drafted":
                    if c["words"] < med * 0.5:
                        c["flags"].append("SHORT")
                    elif c["words"] > med * 1.8:
                        c["flags"].append("LONG")

    total_words = sum(c["words"] for c in chapters)
    total_scenes = sum(c["scenes"] for c in chapters)
    total_paragraphs = sum(c["paragraphs"] for c in chapters)
    total_dialogue = sum(c["dialogue_words"] for c in chapters)
    total_sentences = sum(c["sentences"] for c in chapters)
    avg_sentence = round(total_words / total_sentences, 1) if total_sentences else 0.0
    dialogue_pct = round((total_dialogue / total_words) * 100.0, 1) if total_words else 0.0

    result: Dict[str, Any] = {
        "book_id": book_dir.name,
        "title": title,
        "path": str(book_dir),
        "chapters_total": len(chapters),
        "chapters_drafted": sum(1 for c in chapters if c["status"] == "drafted"),
        "chapters_stub": sum(1 for c in chapters if c["status"] == "stub"),
        "chapters_missing": sum(1 for c in chapters if c["status"] == "missing"),
        "total_words": total_words,
        "total_scenes": total_scenes,
        "total_paragraphs": total_paragraphs,
        "avg_words_per_chapter": round(total_words / len(drafted_wcs), 1) if drafted_wcs else 0.0,
        "avg_sentence_words": avg_sentence,
        "dialogue_pct": dialogue_pct,
        "reading_minutes": round(total_words / 250.0, 1),
        "audio_minutes": round(total_words / 150.0, 1),
        "chapters": chapters,
    }
    if target_words and target_words > 0:
        result["target_words"] = target_words
        result["target_pct"] = round((total_words / target_words) * 100.0, 1)
    return result


def discover_books(target: Path) -> List[Path]:
    target = target.resolve()
    if (target / "chapters").is_dir() or (target / "outline.md").is_file():
        return [target]
    books_sub = target / "books"
    search_root = books_sub if books_sub.is_dir() else target
    books = [
        d
        for d in sorted(search_root.iterdir())
        if d.is_dir() and ((d / "chapters").is_dir() or (d / "outline.md").is_file())
    ]
    return books


def _fmt_duration(minutes: float) -> str:
    total_min = int(round(minutes))
    hrs, mins = divmod(total_min, 60)
    if hrs > 0:
        return f"{hrs}h {mins:02d}m"
    return f"{mins}m"


def _progress_bar(pct: float, width: int = 24) -> str:
    clamped = max(0.0, min(100.0, pct))
    filled = int(round((clamped / 100.0) * width))
    return "[" + ("#" * filled) + ("-" * (width - filled)) + f"] {pct:.1f}%"


def format_markdown(report: Dict[str, Any]) -> str:
    lines = [
        f"## Word Count Summary: {report['title']} (`{report['book_id']}`)",
        "",
        f"- **Total Words:** {report['total_words']:,}",
        f"- **Chapters:** {report['chapters_drafted']} drafted, {report['chapters_stub']} stub, {report['chapters_missing']} missing",
        f"- **Dialogue Ratio:** {report['dialogue_pct']:.1f}% | **Avg Sentence:** {report['avg_sentence_words']:.1f} words",
        f"- **Estimated Time:** ~{_fmt_duration(report['reading_minutes'])} reading | ~{_fmt_duration(report['audio_minutes'])} audiobook",
    ]
    if "target_words" in report:
        lines.append(f"- **Target Progress:** {report['total_words']:,} / {report['target_words']:,} ({report['target_pct']:.1f}%)")
    lines.extend(
        [
            "",
            "| Ch | Title | Words | Scenes | Dialogue | Avg Sent | Audio | Flags |",
            "|---:|---|---:|---:|---:|---:|---:|---|",
        ]
    )
    for c in report["chapters"]:
        flags = ", ".join(c["flags"]) if c["flags"] else "-"
        lines.append(
            f"| {c['number']:02d} | {c['title']} | {c['words']:,} | {c['scenes']} | "
            f"{c['dialogue_pct']:.0f}% | {c['avg_sentence_words']:.1f} | {_fmt_duration(c['audio_minutes'])} | {flags} |"
        )
    return "\n".join(lines)


def format_text(report: Dict[str, Any]) -> str:
    lines = [
        "=" * 86,
        f"MANUSCRIPT WORD COUNT SUMMARY: {report['title']} ({report['book_id']})",
        "=" * 86,
        f"{'Ch':>3}  {'Title':<32}  {'Words':>7}  {'Scn':>3}  {'Dial%':>5}  {'AvgS':>5}  {'Audio':>7}  Flags",
        "-" * 86,
    ]
    for c in report["chapters"]:
        title = c["title"] if len(c["title"]) <= 32 else c["title"][:29] + "..."
        flags = ",".join(c["flags"])
        lines.append(
            f"{c['number']:>3}  {title:<32}  {c['words']:>7,}  {c['scenes']:>3}  "
            f"{c['dialogue_pct']:>4.0f}%  {c['avg_sentence_words']:>5.1f}  {_fmt_duration(c['audio_minutes']):>7}  {flags}"
        )
    lines.extend(
        [
            "-" * 86,
            f"Total Words: {report['total_words']:,} across {report['chapters_drafted']} drafted chapter(s) "
            f"(avg {report['avg_words_per_chapter']:,.0f}/ch | {report['total_scenes']} scenes)",
            f"Dialogue: {report['dialogue_pct']:.1f}% | Avg Sentence: {report['avg_sentence_words']:.1f}w | "
            f"Read: ~{_fmt_duration(report['reading_minutes'])} | Audiobook: ~{_fmt_duration(report['audio_minutes'])}",
        ]
    )
    if "target_words" in report:
        lines.append(
            f"Target ({report['target_words']:,}w): {_progress_bar(report['target_pct'])}"
        )
    lines.append("=" * 86)
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Zero-dependency manuscript word count, pacing, and progress analyzer.",
    )
    parser.add_argument("path", nargs="?", default=".", help="Book directory (e.g. books/book-01) or workspace root (default: .).")
    parser.add_argument("--target", type=int, default=None, help="Target book word count for progress tracking (e.g. 80000).")
    parser.add_argument("--markdown", action="store_true", help="Output a Markdown summary table ready for writing-state.md.")
    parser.add_argument("--json", action="store_true", help="Output structured JSON for AI coding agents.")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    target = Path(args.path)
    if not target.exists():
        print(f"Error: Path does not exist: {target}", file=sys.stderr)
        return 2

    books = discover_books(target)
    if not books:
        if args.json:
            print(json.dumps({"books": [], "series_total_words": 0}, indent=2))
        else:
            print(f"No book directories (with chapters/ or outline.md) found under: {target}")
        return 0

    reports = [analyze_book(b, target_words=args.target) for b in books]
    series_total = sum(r["total_words"] for r in reports)

    if args.json:
        payload = {"books": reports, "series_total_words": series_total}
        print(json.dumps(payload, indent=2))
        return 0

    for idx, rep in enumerate(reports):
        if idx > 0:
            print()
        print(format_markdown(rep) if args.markdown else format_text(rep))

    if len(reports) > 1:
        print(f"\nSeries Total: {series_total:,} words across {len(reports)} books.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
