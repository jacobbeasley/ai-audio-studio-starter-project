#!/usr/bin/env python3
"""
scripts/proselint.py — Standalone, zero-dependency 10-category literary prose linter.

Audits manuscript markdown files against the 10 craft violation categories defined
in `.agents/skills/prose-linting/SKILL.md` and `AGENTS.md`:
  1. Perceptual Filter Words
  2. Melodramatic Dialogue Bookisms
  3. Anatomical & Logical Redundancies
  4. Explanatory Authorial Intrusions
  5. "As-You-Know-Bob" Exposition Markers
  6. Weak Verb + Adverb Combos
  7. Passive Voice & Stative "To Be" Saturation
  8. Breathless Run-Ons (>45 words)
  9. Monotonous Sentence Length Streaks (3+ consecutive sentences within ±2 words)
 10. AI Buzzwords, Tired Clichés & Essayist Transitions

Usage:
    python scripts/proselint.py books/book-01/chapters/chapter-01.md
    python scripts/proselint.py books/book-01
    python scripts/proselint.py books/book-01 --json
    python scripts/proselint.py books/book-01 --strict
"""

from __future__ import annotations

import argparse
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


# Curated regex rules grouped by category: (regex, display_term, revision_tip)
REGEX_CATEGORIES: Dict[str, List[Tuple[str, str, str]]] = {
    "1. Perceptual Filter Words": [
        (r"\b(saw|heard|felt|noticed|smelled|realized|observed|watched)\b", "perceptual filter verb", "Remove the filter verb and deliver the sensory detail or physical event directly."),
        (r"\b(wondered if|thought that|knew that|could see|could hear|could feel)\b", "cognitive/perceptual filter", "Fuse internal perception directly into close-POV observation."),
    ],
    "2. Melodramatic Dialogue Bookisms": [
        (r"\b(hissed|barked|demanded|inquired|exclaimed|shouted|retorted|bellowed|queried|vociferated|snarled|growled|snapped|sneered|whimpered)\b", "dialogue bookism", "Prefer invisible tags ('said'/'asked') or replace with a grounded physical action beat."),
    ],
    "3. Anatomical & Logical Redundancies": [
        (r"\bnodded (his|her|their|my) head\b", "nodded head", "Prune anatomical redundancy — 'nodded' already implies the head."),
        (r"\bshrugged (his|her|their|my) shoulders\b", "shrugged shoulders", "Prune anatomical redundancy — 'shrugged' already implies the shoulders."),
        (r"\bblinked (his|her|their|my) eyes\b", "blinked eyes", "Prune anatomical redundancy — 'blinked' is sufficient."),
        (r"\bclenched (his|her|their|my)?\s*fists together\b", "clenched fists together", "Simplify to 'clenched his/her fists' or a sharper physical detail."),
        (r"\b(retreated back|reverted back|returned back|circled around|kneeled down|sat down on|stood up from)\b", "directional redundancy", "Drop the redundant directional adverb."),
        (r"\b(surrounded on all sides|past history|future plans|unexpected surprise|close proximity|end result|exact same)\b", "logical tautology", "Cut the redundant modifier."),
    ],
    "4. Explanatory Authorial Intrusions": [
        (r"\b(proving that|demonstrating that|revealing that|showing just how|which proved that|making it clear that)\b", "explanatory tail", "Cut the explanatory tail and trust the reader to deduce emotion from the action."),
        (r"\bsignaled to (him|her|them|me) that\b", "authorial intrusion", "Present the physical cue directly without explaining its meaning."),
    ],
    "5. As-You-Know-Bob Exposition": [
        (r"\b(as you know|as we both know|remember that you|as I told you before|as you are aware|needless to remind you)\b", "exposition marker", "Deliver shared history through active conflict or urgent choices instead of lecturing."),
    ],
    "6. Weak Verb + Adverb Combos": [
        (r"\bwalked (slowly|quickly|quietly|softly|carefully|briskly|heavily)\b", "walked + adverb", "Replace with a single muscular verb (e.g., 'prowled', 'strode', 'trudged')."),
        (r"\bran (quickly|fast|rapidly|frantically)\b", "ran + adverb", "Replace with a sharper verb (e.g., 'sprinted', 'bolted', 'scrambled')."),
        (r"\bsaid (angrily|softly|quietly|loudly|coldly|warmly|bitterly|sharply|sadly|nervously|forcefully)\b", "said + adverb", "Show the tone through word choice and physical action beats instead of an adverb."),
        (r"\blooked (intently|carefully|closely|quickly|nervously)\b", "looked + adverb", "Replace with a precise verb (e.g., 'studied', 'scanned', 'glanced')."),
        (r"\b(slammed forcefully|stepped quietly|whispered softly|whispered quietly|shouted loudly|shouted angrily)\b", "redundant verb + adverb", "Cut the redundant adverb or pick a stronger verb."),
    ],
    "7. Passive Voice & Stative Saturation": [
        (r"\b(there was|there were|there had been)\b", "expletive stative ('there was/were')", "Shift the concrete actor or sensory subject into the opening of the sentence."),
        (r"\b(was being|were being)\b", "progressive passive", "Rewrite in active voice with a concrete subject."),
        (r"\b(was|were) (opened|closed|seen|heard|held|broken|taken|made|pushed|pulled|struck|shaken|watched|followed) (by|in)\b", "passive voice", "Put the actor in the subject position for direct narrative force."),
    ],
    "10. AI Buzzwords, Clichés & Essayist Transitions": [
        (r"\btapestry\b", "tapestry", "Overused AI metaphor (e.g., 'tapestry of life'). Replace with concrete sensory detail."),
        (r"\bdelve\b", "delve", "Overused AI verb. Use a simpler, concrete verb."),
        (r"\btestament\b", "testament", "Used lazily to assign significance. Show the weight through concrete detail."),
        (r"\bbeacon\b", "beacon", "Overused metaphor for hope or guidance."),
        (r"\bshimmering\b", "shimmering", "Overused AI sensory adjective."),
        (r"\brealm\b", "realm", "Generic abstract noun favored by LLMs."),
        (r"\blabyrinth(ine)?\b", "labyrinth / labyrinthine", "Overused metaphor for corridors, streets, or thoughts."),
        (r"\bdance of\b|\bdancing shadows\b", "dance of / dancing shadows", "Cliché lighting or movement phrasing."),
        (r"\bcrescendo\b|\bsymphony\b", "crescendo / symphony", "Overused auditory metaphor."),
        (r"\bpivotal\b|\bintricate\b|\bjuxtapos(ition|ed)\b|\bcanvas\b", "pivotal / intricate / juxtaposition / canvas", "Clinical or cliché descriptor that avoids specific physical detail."),
        (r"\b(leverage|utilize|embark|augment|underscore|harness|streamline)\b", "corporate/AI verb", "Replace corporate vocabulary with grounded narrative verbs."),
        (r"\b(robust|seamless|vibrant|transformative|innovative|comprehensive|daunting|unwavering)\b", "AI modifier", "Replace generic abstract modifiers with tangible detail."),
        (r"\b(landscape|paradigm|ecosystem|intricacies|complexities)\b", "abstract AI noun", "Show the concrete physical details instead of naming them abstractly."),
        (r"breath (she|he|they|I) didn't know (she|he|they|I) (was|were) holding", "breath didn't know holding", "Heavily overused physical reaction cliché."),
        (r"\b(cold sweat|sigh of relief|heart skipped a beat|eyes locked)\b", "tired cliché", "Find a fresh, character-specific physical reaction."),
        (r"shiver(s)? down (her|his|their|my|the) spine\b", "shiver down the spine", "Overused fear/cold cliché."),
        (r"time (seemed to stand still|stood still)\b", "time stood still", "Stretch subjective time through micro-sensory beats instead."),
        (r"opened (his|her|their|my) mouth to .* but\b", "opened mouth to... but", "Cliché hesitation beat."),
        (r"\bnot only\b.*\bbut also\b", "not only... but also", "Essayist syntax that weakens narrative momentum."),
        (r"\b(on the other hand|in that moment|needless to say|it is important to note|to say the least|serves as)\b", "essayist filler", "Cut analytical framing and keep the prose inside the scene."),
        (r"\b(moreover|furthermore|consequently|accordingly|hence|nonetheless|notwithstanding|indeed)\b", "essayist transition", "Sterile academic transition that breaks fiction immersion."),
        (r"\b(began to|started to|seemed to|appeared to)\b", "throat-clearing filter", "Delete the softening filter and use the active verb directly."),
    ],
}

SENTENCE_SPLIT_RE = re.compile(
    r'(?<=[.!?])["”’\'\)\]]*\s+(?!\w+\s+(?:said|asked|replied|whispered|muttered|murmured|answered|added|called)\b)(?=[A-Z“"\'‘(])'
)
NON_MANUSCRIPT_NAMES = {
    "readme.md",
    "agents.md",
    "outline.md",
    "writing-state.md",
    "series-bible.md",
    "skill.md",
}


def _is_skipped_line(line: str) -> bool:
    s = line.strip()
    if not s:
        return True
    if s.startswith("#") or s.startswith(">"):
        return True
    if re.match(r"^(?:---|\*\*\*|___|[*]\s*[*]\s*[*])$", s):
        return True
    if re.match(r"^[A-Z_]{3,}\s*:", s):
        return True
    return False


def _split_paragraphs_with_lines(text: str) -> List[Tuple[int, str]]:
    """Groups contiguous non-skipped lines into paragraphs with starting 1-based line numbers."""
    paragraphs: List[Tuple[int, str]] = []
    buf: List[str] = []
    start_line = 0
    for idx, line in enumerate(text.splitlines(), start=1):
        if _is_skipped_line(line):
            if buf:
                paragraphs.append((start_line, " ".join(buf)))
                buf = []
            continue
        if not buf:
            start_line = idx
        buf.append(line.strip())
    if buf:
        paragraphs.append((start_line, " ".join(buf)))
    return paragraphs


def analyze_text(text: str, runon_threshold: int = 45) -> Tuple[Dict[str, List[Dict[str, Any]]], int]:
    """Analyzes manuscript text across all 10 craft violation categories."""
    results: Dict[str, List[Dict[str, Any]]] = {
        "1. Perceptual Filter Words": [],
        "2. Melodramatic Dialogue Bookisms": [],
        "3. Anatomical & Logical Redundancies": [],
        "4. Explanatory Authorial Intrusions": [],
        "5. As-You-Know-Bob Exposition": [],
        "6. Weak Verb + Adverb Combos": [],
        "7. Passive Voice & Stative Saturation": [],
        "8. Breathless Run-Ons": [],
        "9. Monotonous Sentence Length Streaks": [],
        "10. AI Buzzwords, Clichés & Essayist Transitions": [],
    }
    total_matches = 0

    # Categories 1-7 and 10: line-level regex matching
    for line_idx, line in enumerate(text.splitlines(), start=1):
        if _is_skipped_line(line):
            continue
        for category, patterns in REGEX_CATEGORIES.items():
            for regex, term, tip in patterns:
                for match in re.finditer(regex, line, re.IGNORECASE):
                    results[category].append(
                        {
                            "line_number": line_idx,
                            "start_col": match.start(),
                            "end_col": match.end(),
                            "term": term,
                            "match_text": match.group(0),
                            "context": line.strip(),
                            "description": tip,
                        }
                    )
                    total_matches += 1

    # Categories 8 & 9: sentence rhythm analysis per paragraph
    for start_line, para in _split_paragraphs_with_lines(text):
        sentences = [s.strip() for s in SENTENCE_SPLIT_RE.split(para) if s.strip()]
        word_counts: List[int] = []
        for sent in sentences:
            wc = len(re.findall(r"\b[\w']+\b", sent))
            word_counts.append(wc)
            if wc > runon_threshold:
                preview = sent if len(sent) <= 115 else sent[:112] + "..."
                results["8. Breathless Run-Ons"].append(
                    {
                        "line_number": start_line,
                        "start_col": 0,
                        "end_col": len(sent),
                        "term": f"{wc}-word sentence",
                        "match_text": f"{wc} words",
                        "context": preview,
                        "description": f"Sentence has {wc} words (>{runon_threshold}). Break into rhythmic breath units for readability and TTS flow.",
                    }
                )
                total_matches += 1

        # Detect 3+ consecutive sentences of nearly identical length (spread <= 2 words, length >= 5 words)
        i = 0
        while i <= len(word_counts) - 3:
            window = word_counts[i : i + 3]
            if min(window) >= 5 and (max(window) - min(window)) <= 2:
                # Extend streak while maintaining tight spread
                j = i + 3
                while j < len(word_counts):
                    ext = word_counts[i : j + 1]
                    if min(ext) >= 5 and (max(ext) - min(ext)) <= 2:
                        j += 1
                    else:
                        break
                streak_counts = word_counts[i:j]
                preview = sentences[i] if len(sentences[i]) <= 115 else sentences[i][:112] + "..."
                results["9. Monotonous Sentence Length Streaks"].append(
                    {
                        "line_number": start_line,
                        "start_col": 0,
                        "end_col": 0,
                        "term": f"{len(streak_counts)} similar sentences ({streak_counts} words)",
                        "match_text": ", ".join(str(c) for c in streak_counts),
                        "context": preview,
                        "description": "3+ consecutive sentences share nearly identical word counts. Vary short, medium, and long clauses for pacing.",
                    }
                )
                total_matches += 1
                i = j
            else:
                i += 1

    return results, total_matches


def collect_target_files(target: Path) -> List[Path]:
    """Resolves a chapter file, book directory, or workspace directory into chapter markdown files."""
    if target.is_file():
        return [target]

    # Book directory with chapters/
    chapters_sub = target / "chapters"
    if chapters_sub.is_dir():
        return sorted(
            p
            for p in chapters_sub.glob("*.md")
            if not p.name.lower().endswith("-outline.md") and p.name.lower() not in NON_MANUSCRIPT_NAMES
        )

    # Workspace root with books/*/chapters/
    books_sub = target / "books"
    if books_sub.is_dir():
        found: List[Path] = []
        for book_dir in sorted(books_sub.iterdir()):
            ch_dir = book_dir / "chapters"
            if ch_dir.is_dir():
                found.extend(
                    sorted(
                        p
                        for p in ch_dir.glob("*.md")
                        if not p.name.lower().endswith("-outline.md") and p.name.lower() not in NON_MANUSCRIPT_NAMES
                    )
                )
        if found:
            return found

    # Generic directory walk
    found = []
    for root, dirs, files in os.walk(target):
        dirs[:] = [d for d in dirs if d not in {".git", ".agents", ".venv", "__pycache__", "dist", "scripts"}]
        for fn in sorted(files):
            low = fn.lower()
            if low.endswith(".md") and not low.endswith("-outline.md") and low not in NON_MANUSCRIPT_NAMES:
                found.append(Path(root) / fn)
    return sorted(found)


def filter_results(
    results: Dict[str, List[Dict[str, Any]]],
    category_filters: Optional[List[str]],
) -> Tuple[Dict[str, List[Dict[str, Any]]], int]:
    if not category_filters:
        return results, sum(len(v) for v in results.values())
    needles = [c.strip().lower() for c in category_filters if c.strip()]
    filtered = {
        cat: items
        for cat, items in results.items()
        if any(n in cat.lower() for n in needles)
    }
    return filtered, sum(len(v) for v in filtered.values())


def print_report(results: Dict[str, List[Dict[str, Any]]], total_matches: int, file_path: Path) -> None:
    print("=" * 80)
    print(f"PROSE LINT REPORT: {file_path.name}")
    print(f"Path: {file_path}")
    print("=" * 80)

    if total_matches == 0:
        print("[OK] Clean prose! No craft violations detected across audited categories.")
        print("=" * 80)
        return

    for category, matches in results.items():
        if not matches:
            continue
        print(f"\n[*] {category} ({len(matches)} issue{'s' if len(matches) != 1 else ''})")
        print("-" * 80)
        for m in sorted(matches, key=lambda x: (x["line_number"], x["start_col"])):
            context = m["context"]
            match_text = m["match_text"]
            if match_text and m["end_col"] > m["start_col"] and match_text.lower() in context.lower():
                highlighted = re.sub(
                    re.escape(match_text),
                    f"[{match_text.upper()}]",
                    context,
                    count=1,
                    flags=re.IGNORECASE,
                )
            else:
                highlighted = context
            if len(highlighted) > 120:
                highlighted = highlighted[:117] + "..."
            print(f"  Line {m['line_number']:03d} | {highlighted}")
            print(f"           Tip: {m['description']}")

    print("\n" + "=" * 80)
    print(f"Summary: Found {total_matches} stylistic issue(s) in {file_path.name}.")
    print("=" * 80)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Zero-dependency 10-category literary prose linter for novel manuscripts.",
    )
    parser.add_argument("path", help="Chapter .md file, book directory (e.g. books/book-01), or workspace root.")
    parser.add_argument("--json", action="store_true", help="Output structured JSON report for AI agents.")
    parser.add_argument("--strict", action="store_true", help="Exit with code 1 if any prose issues are detected.")
    parser.add_argument(
        "--category",
        action="append",
        help="Filter to categories matching this substring (can be repeated, e.g. --category filter --category buzzword).",
    )
    parser.add_argument(
        "--max-sentence-words",
        type=int,
        default=45,
        help="Word-count threshold for flagging breathless run-on sentences (default: 45).",
    )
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
            print(json.dumps({"files": [], "total_issues": 0}, indent=2))
        else:
            print("No manuscript markdown files found to analyze.")
        return 0

    total_issues_all = 0
    json_files: List[Dict[str, Any]] = []

    for fp in files:
        text = fp.read_text(encoding="utf-8", errors="replace")
        raw_results, _ = analyze_text(text, runon_threshold=args.max_sentence_words)
        results, total = filter_results(raw_results, args.category)
        total_issues_all += total

        if args.json:
            json_files.append(
                {
                    "path": str(fp),
                    "total_issues": total,
                    "categories": {k: v for k, v in results.items() if v},
                }
            )
        else:
            print_report(results, total, fp)

    if args.json:
        print(json.dumps({"files": json_files, "total_issues": total_issues_all}, indent=2))
    elif len(files) > 1:
        print(f"\n[TOTAL] Issues across {len(files)} files: {total_issues_all}")
        print("=" * 80)

    if args.strict and total_issues_all > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
