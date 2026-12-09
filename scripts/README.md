# Workspace Utility Scripts

All scripts in `scripts/` use **pure Python 3 (standard library only — zero `pip install` dependencies)** so they run out of the box in any terminal, VS Code, GitHub Copilot, Claude Code, Antigravity IDE, or Cursor.

| Script | Purpose | Quick Command |
|---|---|---|
| `proselint.py` | 10-category literary prose linter (filter words, bookisms, redundancies, intrusions, run-ons, rhythm streaks, AI buzzwords) | `python scripts/proselint.py books/book-01` |
| `wordcount.py` | Word counts, scene/dialogue ratios, reading & audiobook runtime, target progress, and missing-chapter flags | `python scripts/wordcount.py books/book-01 --target 80000` |
| `build_manuscript.py` | Compile chapters into single Markdown (`.md`), print-ready `.html` (Save as PDF in any browser), **EPUB 3** (`.epub`), plain `.txt`, and spoken `.tts.txt` | `python scripts/build_manuscript.py books/book-01 --format all` |
| `audio_xml.py` | **XML-only** audiobook stubber (`book/audio_assets.xml` + `book/audiobook.audio.xml` + optional `soundscape_inventory.yaml`), validator, and 100% verbatim integrity checker | `python scripts/audio_xml.py generate books/book-01` |
| `continuity_check.py` | Character appearance matrix, proper-noun spelling-drift checker, unresolved `TODO`/`[TK]` finder, and outline/chapter sync audit | `python scripts/continuity_check.py books/book-01` |
| `crutch_words.py` | Top overused content words, `-ly` adverb density, close-proximity word echoes, and Flesch-Kincaid reading grade | `python scripts/crutch_words.py books/book-01` |
| `new_book.py` | Scaffold a new book (`books/book-02/`) or append a new chapter + outline + Audio XML stub | `python scripts/new_book.py book --id book-02 --title "Book Two"` |

> **Tip for AI Agents:** Every script supports `--help` and `--json` for structured machine-readable output.
>
> **Note on Audio Rendering:** `scripts/audio_xml.py` prepares and validates XML production files only. To audition voices, fetch/generate audio assets, synthesize speech, and master MP3/M4B audiobooks, open this workspace in **AI Audio Studio**.
