#!/usr/bin/env python3
"""
scripts/crutch_words.py — Zero-dependency personal crutch-word, proximity-echo & readability analyzer.

Complements `scripts/proselint.py` by catching manuscript-specific repetition blind spots:
  1. Top overused content words (filtering common English stopwords)
  2. `-ly` adverb density per 1,000 words
  3. Close-proximity word echoes (same >=5-letter non-stopword repeated within `--window` words)
  4. Sentence-length distribution & Flesch-Kincaid Reading Grade Level (pure-Python syllable heuristic)

Usage:
    python scripts/crutch_words.py books/book-01/chapters/chapter-01.md
    python scripts/crutch_words.py books/book-01 --top 15 --window 25
    python scripts/crutch_words.py books/book-01 --json
"""

from __future__ import annotations

import argparse
import collections
import json
import os
import re
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

WORD_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
SENTENCE_END_RE = re.compile(r"[.!?]+(?:[\"”’'\)\]]|\s|$)")
NON_MANUSCRIPT_NAMES = {
    "readme.md",
    "agents.md",
    "outline.md",
    "writing-state.md",
    "series-bible.md",
    "skill.md",
}

STOPWORDS = {
    "the", "and", "that", "have", "for", "not", "with", "you", "this", "but", "his",
    "from", "they", "say", "her", "she", "will", "one", "all", "would", "there", "their",
    "what", "out", "about", "who", "get", "which", "when", "make", "can", "like", "time",
    "him", "know", "take", "into", "year", "your", "some", "could", "them", "see", "other",
    "than", "then", "now", "look", "only", "come", "its", "over", "also", "back", "after",
    "use", "two", "how", "our", "work", "first", "well", "way", "even", "new", "want",
    "because", "any", "these", "give", "day", "most", "was", "were", "are", "been", "had",
    "has", "did", "does", "done", "said", "asked", "into", "onto", "upon", "down", "here",
    "more", "much", "very", "still", "where", "while", "before", "through", "between",
    "under", "again", "never", "always", "around", "behind", "across", "against", "without",
    "within", "toward", "towards", "something", "nothing", "everything", "someone",
    "didn't", "wasn't", "couldn't", "wouldn't", "shouldn't", "don't", "can't", "won't",
    "isn't", "aren't", "hadn't", "it's", "that's", "there's", "he's", "she's", "i'm",
    "you're", "we're", "they're", "i'd", "he'd", "she'd", "they'd", "i've", "we've",
}

NON_ADVERB_LY = {
    "only", "family", "early", "daily", "belly", "ally", "rally", "reply", "supply",
    "apply", "fly", "rely", "july", "holy", "ugly", "friendly", "lonely", "lovely",
    "likely", "unlikely", "elderly", "chilly", "silly", "billy", "lilly", "molly",
    "polly", "sally", "emily", "italy", "assembly", "monopoly", "butterfly",
}


def estimate_syllables(word: str) -> int:
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w:
        return 0
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    groups = re.findall(r"[aeiouy]{1,2}", w)
    return max(1, len(groups))


def _strip_non_prose(text: str) -> str:
    lines: List[str] = []
    for ln in text.splitlines():
        s = ln.strip()
        if not s or s.startswith("#") or re.match(r"^(?:---|\*\*\*|___)$", s):
            continue
        lines.append(ln)
    return "\n".join(lines)


def analyze_text(text: str, top_n: int = 12, echo_window: int = 25, min_echo_len: int = 5) -> Dict[str, Any]:
    prose = _strip_non_prose(text)
    raw_words = WORD_RE.findall(prose)
    words_low = [w.lower() for w in raw_words]
    total_words = len(words_low)

    sentence_count = max(1, len(SENTENCE_END_RE.findall(prose))) if total_words else 0
    syllable_count = sum(estimate_syllables(w) for w in words_low)

    if total_words and sentence_count:
        fk_grade = round(
            0.39 * (total_words / sentence_count) + 11.8 * (syllable_count / total_words) - 15.59,
            1,
        )
        avg_sent_len = round(total_words / sentence_count, 1)
    else:
        fk_grade = 0.0
        avg_sent_len = 0.0

    # Content-word frequencies & -ly adverbs
    content_counts: collections.Counter[str] = collections.Counter()
    adverb_counts: collections.Counter[str] = collections.Counter()
    for w in words_low:
        if len(w) >= 4 and w not in STOPWORDS:
            content_counts[w] += 1
        if len(w) >= 5 and w.endswith("ly") and w not in NON_ADVERB_LY and w not in STOPWORDS:
            adverb_counts[w] += 1

    total_adverbs = sum(adverb_counts.values())
    adverb_per_1k = round((total_adverbs / total_words) * 1000.0, 1) if total_words else 0.0

    # Proximity echoes: same >= min_echo_len non-stopword repeated within `echo_window` words
    last_seen: Dict[str, int] = {}
    echoes: List[Dict[str, Any]] = []
    for idx, w in enumerate(words_low):
        if len(w) < min_echo_len or w in STOPWORDS:
            continue
        prev_idx = last_seen.get(w)
        if prev_idx is not None:
            dist = idx - prev_idx
            if 1 <= dist <= echo_window:
                lo = max(0, prev_idx - 3)
                hi = min(total_words, idx + 4)
                snippet = " ".join(raw_words[lo:hi])
                echoes.append({"word": w, "distance_words": dist, "snippet": snippet})
        last_seen[w] = idx

    return {
        "total_words": total_words,
        "sentences": sentence_count,
        "avg_sentence_words": avg_sent_len,
        "flesch_kincaid_grade": fk_grade,
        "ly_adverbs_total": total_adverbs,
        "ly_adverbs_per_1000w": adverb_per_1k,
        "top_crutch_words": [
            {"word": w, "count": c, "per_1000w": round((c / total_words) * 1000.0, 1) if total_words else 0.0}
            for w, c in content_counts.most_common(top_n)
        ],
        "top_ly_adverbs": [
            {"word": w, "count": c}
            for w, c in adverb_counts.most_common(min(top_n, 10))
        ],
        "proximity_echoes": echoes[:40],
        "proximity_echoes_total": len(echoes),
    }


def collect_target_files(target: Path) -> List[Path]:
    if target.is_file():
        return [target]
    chapters_sub = target / "chapters"
    if chapters_sub.is_dir():
        return sorted(
            p
            for p in chapters_sub.glob("*.md")
            if not p.name.lower().endswith("-outline.md") and p.name.lower() not in NON_MANUSCRIPT_NAMES
        )
    books_sub = target / "books"
    if books_sub.is_dir():
        found: List[Path] = []
        for bd in sorted(books_sub.iterdir()):
            ch = bd / "chapters"
            if ch.is_dir():
                found.extend(
                    sorted(
                        p
                        for p in ch.glob("*.md")
                        if not p.name.lower().endswith("-outline.md") and p.name.lower() not in NON_MANUSCRIPT_NAMES
                    )
                )
        if found:
            return found
    found = []
    for root, dirs, files in os.walk(target):
        dirs[:] = [d for d in dirs if d not in {".git", ".agents", ".venv", "__pycache__", "dist", "scripts"}]
        for fn in sorted(files):
            low = fn.lower()
            if low.endswith(".md") and not low.endswith("-outline.md") and low not in NON_MANUSCRIPT_NAMES:
                found.append(Path(root) / fn)
    return sorted(found)


def print_report(path_label: str, rep: Dict[str, Any]) -> None:
    print("=" * 80)
    print(f"CRUTCH WORDS, ECHOES & READABILITY: {path_label}")
    print("=" * 80)
    print(
        f"Words: {rep['total_words']:,} | Sentences: {rep['sentences']} "
        f"(avg {rep['avg_sentence_words']:.1f}w) | Flesch-Kincaid Grade: {rep['flesch_kincaid_grade']:.1f}"
    )
    print(
        f"-ly Adverbs: {rep['ly_adverbs_total']} ({rep['ly_adverbs_per_1000w']:.1f} per 1,000 words) | "
        f"Proximity Echoes: {rep['proximity_echoes_total']}"
    )

    if rep["top_crutch_words"]:
        print("\nTop Content Words:")
        for item in rep["top_crutch_words"]:
            print(f"  - {item['word']:<18} {item['count']:>4}x  ({item['per_1000w']:>4.1f}/1k)")

    if rep["top_ly_adverbs"]:
        print("\nTop -ly Adverbs:")
        print("  " + ", ".join(f"{x['word']} ({x['count']}x)" for x in rep["top_ly_adverbs"]))

    if rep["proximity_echoes"]:
        print("\nClose-Proximity Echoes (repeated within window):")
        for e in rep["proximity_echoes"][:15]:
            print(f"  - '{e['word']}' ({e['distance_words']}w apart): ...{e['snippet']}...")
    print("=" * 80)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Zero-dependency crutch-word, proximity-echo, and readability analyzer.",
    )
    parser.add_argument("path", help="Chapter .md file, book directory (e.g. books/book-01), or workspace root.")
    parser.add_argument("--top", type=int, default=12, help="Number of top overused content words to show (default: 12).")
    parser.add_argument("--window", type=int, default=25, help="Word window for detecting proximity echoes (default: 25).")
    parser.add_argument("--json", action="store_true", help="Output structured JSON report.")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    target = Path(args.path)
    if not target.exists():
        print(f"Error: Path does not exist: {target}", file=sys.stderr)
        return 2

    files = collect_target_files(target)
    if not files:
        if args.json:
            print(json.dumps({"files": []}, indent=2))
        else:
            print("No manuscript markdown files found to analyze.")
        return 0

    file_reports: List[Dict[str, Any]] = []
    for fp in files:
        rep = analyze_text(fp.read_text(encoding="utf-8", errors="replace"), top_n=args.top, echo_window=args.window)
        rep["path"] = str(fp)
        file_reports.append(rep)
        if not args.json:
            print_report(fp.name, rep)

    if args.json:
        print(json.dumps({"files": file_reports}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
