#!/usr/bin/env python3
"""
scripts/continuity_check.py — Zero-dependency canon, ledger & manuscript integrity auditor.

Cross-checks `series-bible.md`, `books/<book_id>/outline.md`, `writing-state.md`, and
`chapters/chapter-*.md` to report:
  1. Unresolved drafting placeholders (`TODO`, `TBD`, `FIXME`, `[TK]`, `{{...}}`, `XXX`)
  2. Character Appearance Matrix across chapters (using cast extracted from outline/series-bible)
  3. Near-duplicate proper-noun spelling drift (e.g. `Kaelen` vs `Kaelin`)
  4. Structural health: chapter numbering gaps, outline metadata completeness, and outline vs. disk chapter sync

Usage:
    python scripts/continuity_check.py books/book-01
    python scripts/continuity_check.py books/book-01 --json
    python scripts/continuity_check.py .
"""

from __future__ import annotations

import argparse
import collections
import difflib
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

PLACEHOLDER_PATTERNS: List[Tuple[str, re.Pattern[str]]] = [
    ("TODO/TBD/FIXME", re.compile(r"\b(?:TODO|TBD|FIXME|XXX)\b")),
    ("TK marker", re.compile(r"\[(?:TK|TODO|TBD|INSERT[^\]]*)\]", re.IGNORECASE)),
    ("Unresolved template", re.compile(r"\{\{[^}]+\}\}")),
]

COMMON_CAPS = {
    "The", "And", "But", "For", "Nor", "Yet", "She", "Her", "His", "Him", "They", "Them",
    "Their", "There", "Here", "When", "Where", "What", "Which", "Who", "Whom", "Whose",
    "Why", "How", "This", "That", "These", "Those", "Then", "Than", "With", "From", "Into",
    "Onto", "Over", "Under", "After", "Before", "While", "Until", "Since", "Because",
    "Although", "Though", "Even", "Still", "Just", "Only", "Also", "Never", "Always",
    "Every", "Some", "Many", "Most", "More", "Much", "Very", "Well", "Back", "Down",
    "Chapter", "Part", "Book", "Prologue", "Epilogue", "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday", "January", "February", "March", "April",
    "June", "July", "August", "September", "October", "November", "December", "Mister",
    "Doctor", "Professor", "Captain", "Detective", "Officer", "Father", "Mother", "Sister",
    "Brother", "Uncle", "Aunt", "Lord", "Lady", "King", "Queen", "Sir", "Yes", "No", "Well",
    "Wait", "Look", "Stop", "Come", "Don", "Didn", "Wasn", "Isn", "Aren", "Couldn", "Wouldn",
    "Shouldn", "Won", "Can", "Nothing", "Something", "Everything", "Someone", "Everyone",
    "Nobody", "Maybe", "Perhaps", "Suddenly", "Finally", "Outside", "Inside", "Across",
    "Through", "Around", "Behind", "Between", "Against", "Without", "Within", "Toward",
    "Towards", "Beside", "Beyond", "Beneath", "Above", "Below", "Almost", "Already",
}


def _extract_cast_names(md_path: Path) -> List[str]:
    if not md_path.is_file():
        return []
    text = md_path.read_text(encoding="utf-8", errors="replace")
    names: List[str] = []
    seen: Set[str] = set()
    in_chars = False

    skip_labels = {
        "core cast", "supporting cast", "new characters", "pov character", "narrator",
        "role", "age", "ghost", "lie", "want", "need", "protagonist", "antagonist",
        "setting", "tone", "character", "current location", "emotional state",
        "physical description", "emotional starting state", "flaw tested", "faith", "gift",
    }

    def _add(raw_cand: str) -> None:
        cand = re.sub(r"\s*\((?:age\s*)?\d+\)", "", raw_cand, flags=re.IGNORECASE).strip().rstrip("*:-—")
        for prefix in ("POV Character", "Supporting Cast", "Core Cast", "New Character"):
            if cand.lower().startswith(prefix.lower()):
                cand = re.sub(r"^" + re.escape(prefix) + r"\s*[-—:]\s*", "", cand, flags=re.IGNORECASE).strip()
        if cand and cand.lower() not in skip_labels and cand.lower() not in seen:
            seen.add(cand.lower())
            names.append(cand)

    for line in text.splitlines():
        s = line.strip()
        if re.match(r"^##\s+", s):
            in_chars = bool(re.search(r"character|cast|dossier", s, re.IGNORECASE))
            continue
        if not in_chars:
            continue
        m_bold = re.match(r"^\*\*([^*]+?)\*\*(?:\s|$)", s)
        if m_bold:
            _add(m_bold.group(1))
            continue
        m_h3 = re.match(r"^###\s+\*{0,2}([^(\*\n—–:\-]+)", s)
        if m_h3:
            _add(m_h3.group(1))
            continue
        m_bul = re.match(r"^[-*]\s+\*\*([^*:(\n]+?):?\*\*", s)
        if m_bul:
            raw_b = m_bul.group(1).strip().rstrip(":")
            if not re.match(r"^(?:what|how)\s+(?:she|he|they)\b", raw_b, re.IGNORECASE):
                _add(raw_b)
    return names


def _extract_tags(md_path: Path) -> List[str]:
    if not md_path.is_file():
        return []
    text = md_path.read_text(encoding="utf-8", errors="replace")
    # Match `#tag-name` not at line start (to ignore markdown headings)
    tags = sorted(set(re.findall(r"(?<!\S)#([a-zA-Z][a-zA-Z0-9_-]{2,})\b", text)))
    return tags


def _check_outline_structure(outline_path: Path) -> Tuple[List[str], Set[int]]:
    warnings: List[str] = []
    planned_nums: Set[int] = set()
    if not outline_path.is_file():
        return ["Missing outline.md in book directory."], planned_nums

    text = outline_path.read_text(encoding="utf-8", errors="replace")
    has_name = bool(re.search(r"^NAME\s*:\s*\S+", text, re.MULTILINE))
    has_author = bool(re.search(r"^(?:AUTHOR\s*:|\*\*Author:\*\*)\s*\S+", text, re.MULTILINE))
    if not has_name:
        warnings.append("outline.md is missing `NAME: <Book Title>` metadata field.")
    if not has_author:
        warnings.append("outline.md is missing `AUTHOR:` / `**Author:**` metadata field.")
    if not re.search(r"^##\s*Chapter List\b", text, re.MULTILINE | re.IGNORECASE):
        warnings.append("outline.md is missing canonical `## Chapter List` heading expected by AI Audio Studio.")

    for m in re.finditer(r"^###\s+Chapter\s+(\d+)\b", text, re.MULTILINE | re.IGNORECASE):
        planned_nums.add(int(m.group(1)))
    if not planned_nums:
        for m in re.finditer(r"^\s*[-*]\s*\*\*Chapter\s+(\d+)\b", text, re.MULTILINE | re.IGNORECASE):
            planned_nums.add(int(m.group(1)))

    return warnings, planned_nums


def _check_writing_state_schema(ws_path: Path) -> List[str]:
    """Validates canonical AI Audio Studio headings & Markdown tables in writing-state.md."""
    if not ws_path.is_file():
        return ["Missing writing-state.md ledger in book directory."]
    text = ws_path.read_text(encoding="utf-8", errors="replace")
    warnings: List[str] = []
    if not re.search(r"^##\s*Status\b", text, re.MULTILINE | re.IGNORECASE):
        warnings.append("writing-state.md is missing canonical `## Status` section.")
    for heading in ("Active Threads", "Character State", "Continuity Flags", "Completed Chapters"):
        m = re.search(
            rf"^#{{2,3}}[^\n]*{re.escape(heading)}[^\n]*\n+(.*?)(?=\n---|\n##(?!#)|\Z)",
            text,
            re.MULTILINE | re.DOTALL | re.IGNORECASE,
        )
        if not m:
            warnings.append(f"writing-state.md is missing canonical `## {heading}` section.")
        elif "|" not in m.group(1):
            warnings.append(
                f"writing-state.md `## {heading}` should use a Markdown table (not bullet checkboxes) for AI Audio Studio compatibility."
            )
    return warnings


def _check_series_bible_schema(sb_path: Path) -> List[str]:
    """Validates canonical AI Audio Studio headings in series-bible.md (when present)."""
    if not sb_path.is_file():
        return []
    text = sb_path.read_text(encoding="utf-8", errors="replace")
    warnings: List[str] = []
    for heading in ("World Rules", "Character Registry", "Series Continuity Log"):
        if not re.search(rf"^##\s*{re.escape(heading)}\b", text, re.MULTILINE | re.IGNORECASE):
            warnings.append(f"series-bible.md is missing canonical `## {heading}` heading expected by AI Audio Studio.")
    return warnings


def _find_mid_sentence_proper_nouns(text: str) -> collections.Counter[str]:
    """Counts capitalized words appearing mid-sentence (not immediately after sentence-ending punctuation)."""
    counts: collections.Counter[str] = collections.Counter()
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        # Remove leading word of line and words right after . ! ? " “
        for m in re.finditer(r"(?<=[a-z,;:])\s+([A-Z][a-z]{3,})\b", s):
            w = m.group(1)
            if w not in COMMON_CAPS:
                counts[w] += 1
    return counts


def _detect_spelling_drift(
    noun_counts: collections.Counter[str],
    known_names: List[str],
    all_chapter_text: str = "",
) -> List[Dict[str, Any]]:
    """Finds pairs of proper nouns that are suspiciously close in spelling (likely typos/drift)."""
    counts = collections.Counter(noun_counts)
    known_firsts = {n.split()[0] for n in known_names if n and len(n.split()[0]) >= 4}
    # Ensure known cast names are counted even when they appear at sentence openings or after quotes
    for kf in known_firsts:
        occ = len(re.findall(r"\b" + re.escape(kf) + r"\b", all_chapter_text))
        if occ > counts[kf]:
            counts[kf] = occ

    vocab = sorted(counts.keys())
    seen_pairs: Set[Tuple[str, str]] = set()
    drifts: List[Dict[str, Any]] = []

    for word in vocab:
        matches = difflib.get_close_matches(word, vocab, n=4, cutoff=0.80)
        for other in matches:
            if other == word:
                continue
            # Ignore simple plural/possessive variants
            if other == word + "s" or word == other + "s":
                continue
            pair = (min(word, other), max(word, other))
            if pair in seen_pairs:
                continue
            seen_pairs.add(pair)
            c1, c2 = counts[pair[0]], counts[pair[1]]
            # Prioritize when one is a known cast member or significantly more frequent
            is_known = pair[0] in known_firsts or pair[1] in known_firsts
            if is_known or max(c1, c2) >= 2:
                drifts.append(
                    {
                        "term_a": pair[0],
                        "count_a": c1,
                        "term_b": pair[1],
                        "count_b": c2,
                        "known_cast_match": is_known,
                    }
                )
    return drifts


def audit_book(book_dir: Path) -> Dict[str, Any]:
    book_dir = book_dir.resolve()
    ws_root = book_dir.parent.parent if book_dir.parent.name == "books" else book_dir.parent
    series_bible = ws_root / "series-bible.md"
    outline_path = book_dir / "outline.md"
    writing_state_path = book_dir / "writing-state.md"
    chapters_dir = book_dir / "chapters"

    structural_warnings, planned_nums = _check_outline_structure(outline_path)
    structural_warnings.extend(_check_writing_state_schema(writing_state_path))
    structural_warnings.extend(_check_series_bible_schema(series_bible))

    # Gather cast from outline & series-bible
    cast_names: List[str] = []
    seen_low: Set[str] = set()
    for src in (outline_path, series_bible):
        for n in _extract_cast_names(src):
            if n.lower() not in seen_low:
                seen_low.add(n.lower())
                cast_names.append(n)

    series_tags = _extract_tags(series_bible)

    # Scan chapters
    chapter_files: List[Tuple[int, Path]] = []
    if chapters_dir.is_dir():
        for p in chapters_dir.glob("chapter-[0-9]*.md"):
            if "outline" in p.stem.lower():
                continue
            m = re.search(r"chapter-(\d+)", p.stem, re.IGNORECASE)
            if m:
                chapter_files.append((int(m.group(1)), p))
    chapter_files.sort(key=lambda x: x[0])

    disk_nums = [num for num, _ in chapter_files]
    if disk_nums:
        expected_range = set(range(1, max(disk_nums) + 1))
        gaps = sorted(expected_range - set(disk_nums))
        if gaps:
            structural_warnings.append(f"Chapter numbering gap(s) on disk: missing chapter(s) {gaps}.")

    if planned_nums:
        undrafted = sorted(planned_nums - set(disk_nums))
        unplanned = sorted(set(disk_nums) - planned_nums)
        if undrafted:
            structural_warnings.append(f"Planned in outline.md but no chapter file yet: {undrafted}.")
        if unplanned:
            structural_warnings.append(f"Chapter file(s) exist on disk not listed in outline.md: {unplanned}.")

    placeholders: List[Dict[str, Any]] = []
    appearance_matrix: Dict[str, List[int]] = {name: [] for name in cast_names}
    noun_counts: collections.Counter[str] = collections.Counter()
    all_texts: List[str] = []

    for ch_num, ch_path in chapter_files:
        text = ch_path.read_text(encoding="utf-8", errors="replace")
        all_texts.append(text)
        # 1. Placeholders
        for line_no, line in enumerate(text.splitlines(), start=1):
            for label, pat in PLACEHOLDER_PATTERNS:
                for m in pat.finditer(line):
                    placeholders.append(
                        {
                            "chapter": ch_num,
                            "file": ch_path.name,
                            "line": line_no,
                            "type": label,
                            "match": m.group(0),
                            "context": line.strip()[:110],
                        }
                    )

        # 2. Cast appearances
        for name in cast_names:
            first_tok = name.split()[0]
            pat = r"\b" + re.escape(first_tok if len(first_tok) >= 3 else name) + r"\b"
            if re.search(pat, text):
                appearance_matrix[name].append(ch_num)

        # 3. Proper nouns for spelling drift
        noun_counts.update(_find_mid_sentence_proper_nouns(text))

    spelling_drifts = _detect_spelling_drift(noun_counts, cast_names, "\n".join(all_texts))

    return {
        "book_id": book_dir.name,
        "path": str(book_dir),
        "chapters_scanned": len(chapter_files),
        "cast_count": len(cast_names),
        "series_tags": series_tags,
        "structural_warnings": structural_warnings,
        "placeholders": placeholders,
        "character_appearances": appearance_matrix,
        "spelling_drift_candidates": spelling_drifts,
    }


def discover_books(target: Path) -> List[Path]:
    target = target.resolve()
    if (target / "chapters").is_dir() or (target / "outline.md").is_file():
        return [target]
    books_sub = target / "books"
    root = books_sub if books_sub.is_dir() else target
    return [
        d
        for d in sorted(root.iterdir())
        if d.is_dir() and ((d / "chapters").is_dir() or (d / "outline.md").is_file())
    ]


def print_report(rep: Dict[str, Any]) -> None:
    print("=" * 80)
    print(f"CONTINUITY & CANON AUDIT: {rep['book_id']} ({rep['chapters_scanned']} chapter(s))")
    print("=" * 80)

    print("\n[1] Structural & Metadata Health")
    if not rep["structural_warnings"]:
        print("  [OK] outline.md, writing-state.md, and chapter numbering look consistent.")
    else:
        for w in rep["structural_warnings"]:
            print(f"  [WARN] {w}")

    print("\n[2] Unresolved Placeholders (TODO / TBD / [TK] / {{...}})")
    if not rep["placeholders"]:
        print("  [OK] Zero drafting placeholders left in chapter manuscripts.")
    else:
        for p in rep["placeholders"]:
            print(f"  [FLAG] {p['file']}:{p['line']} ({p['type']}: {p['match']}) -> {p['context']}")

    print("\n[3] Character Appearance Matrix")
    if not rep["character_appearances"]:
        print("  (No named characters extracted from outline.md / series-bible.md)")
    else:
        for name, chs in rep["character_appearances"].items():
            ch_str = ", ".join(f"Ch {c}" for c in chs) if chs else "(not yet mentioned)"
            print(f"  - {name:<24}: {ch_str}")

    print("\n[4] Potential Proper-Noun Spelling Drift")
    if not rep["spelling_drift_candidates"]:
        print("  [OK] No suspicious near-duplicate proper nouns detected.")
    else:
        for d in rep["spelling_drift_candidates"]:
            tag = " [cast]" if d["known_cast_match"] else ""
            print(f"  [CHECK] '{d['term_a']}' ({d['count_a']}x) vs '{d['term_b']}' ({d['count_b']}x){tag}")

    if rep["series_tags"]:
        print(f"\n[5] Series Bible Tags ({len(rep['series_tags'])}): " + ", ".join(f"#{t}" for t in rep["series_tags"]))
    print("=" * 80)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Zero-dependency canon, ledger, and manuscript continuity auditor.",
    )
    parser.add_argument("path", nargs="?", default=".", help="Book directory (e.g. books/book-01) or workspace root.")
    parser.add_argument("--json", action="store_true", help="Output structured JSON report.")
    parser.add_argument("--strict", action="store_true", help="Exit with code 1 if placeholders or structural warnings exist.")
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
            print(json.dumps({"books": []}, indent=2))
        else:
            print(f"No book directories found under: {target}")
        return 0

    reports = [audit_book(b) for b in books]
    if args.json:
        print(json.dumps({"books": reports}, indent=2))
    else:
        for idx, rep in enumerate(reports):
            if idx > 0:
                print()
            print_report(rep)

    if args.strict:
        has_issues = any(r["placeholders"] or r["structural_warnings"] for r in reports)
        return 1 if has_issues else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
