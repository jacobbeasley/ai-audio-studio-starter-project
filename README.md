# {{book_title}}

*A novel workspace by **{{author}}** — {{genre}} ({{act_framework}} · {{pov}})*

Welcome to your book workspace! Everything in this folder is plain text (Markdown and XML), so you can write inside **AI Audio Studio** *or* open this exact same folder in any AI-powered code editor (**VS Code**, **GitHub Copilot**, **Claude Code**, **Antigravity IDE**, **Cursor**, etc.) — and all of your writing rules, story canon, skills, and helper scripts will work automatically.

---

## 1. What's Inside This Workspace?

```text
.
├── README.md                         # This getting-started guide
├── AGENTS.md                         # Your AI writing partner's craft rules & workflow index
├── series-bible.md                   # Universe canon: world rules, recurring cast, timeline
├── .agents/skills/                   # 14 specialized writing, editing & audio-XML playbooks
├── scripts/                          # Pure-Python helper scripts (no extra installs needed!)
├── .gitignore                        # Tracks manuscripts/XML/skills; ignores huge audio renders
└── books/
    └── book-01/
        ├── outline.md                # Book metadata, character profiles, settings & chapter list
        ├── writing-state.md          # Live continuity ledger (completed chapters, open threads)
        ├── chapters/
        │   ├── chapter-01-outline.md # Scene-by-scene beats for Chapter 1
        │   └── chapter-01.md         # Your actual chapter prose
        ├── book/
        │   ├── audio_assets.xml      # Cast voice profiles, ambience, music & SFX registry
        │   └── audiobook.audio.xml   # Dramatic Audio XML script (for AI Audio Studio)
        ├── cover/                    # Place your cover art here (cover.png) for EPUB & Studio
        └── dist/                     # Compiled eBooks, print HTML, Markdown & audio exports
```

**The 3 files that keep your AI writing partner consistent:**
1. **`AGENTS.md`** — Tells the AI *how* to write (your voice, POV, genre, and the 12 Core Craft Directives).
2. **`series-bible.md`** — Tells the AI *what is permanently true* across your world and series.
3. **`books/book-01/outline.md` & `writing-state.md`** — Tell the AI *what happens next* and what has already happened so characters never forget a scar, secret, or clue.

---

## 2. Opening This Workspace in an AI Code Editor (Optional)

You can do everything right inside **AI Audio Studio**, or open this folder in a code editor whenever you want to collaborate with frontier coding agents on outlining, drafting, revising, or preparing audiobook XML:

- **AI Audio Studio** — Best all-in-one experience for writing **and** generating voices, auditions, sound effects, music, and final MP3/M4B audiobooks.
- **[Visual Studio Code (VS Code)](https://code.visualstudio.com/)** — Free, beginner-friendly editor. Choose **File → Open Folder…** and select this workspace folder.
  - **[GitHub Copilot in VS Code](https://code.visualstudio.com/docs/copilot/overview)** — Built right into VS Code; open Copilot Chat in **Agent** mode to read `AGENTS.md`, follow `.agents/skills/`, and edit chapters directly.
  - **[Claude Code / Claude Code for VS Code](https://docs.anthropic.com/en/docs/claude-code/overview)** — Anthropic's coding agent (available as a VS Code extension or terminal CLI) that excels at long-form literary drafting and careful multi-file revisions.
- **Google Antigravity IDE** — Automatically discovers `AGENTS.md` and `.agents/skills/` as soon as you open this folder.
- **[Cursor](https://cursor.com/)** — VS Code-based AI editor with built-in agent chat.

> **New to coding agents?** Just open this folder in your editor, open the AI chat panel, and type a normal plain-English request! If your editor doesn't auto-load `AGENTS.md`, start your first message with: *"Please read `AGENTS.md` before we begin."*

---

## 3. How Skills Work (`.agents/skills/`)

Think of **skills** as specialized recipe cards for your AI assistant. Instead of writing huge prompts from scratch, invoke any skill with a leading `/` (e.g., `/chapter-writing`) in **AI Audio Studio**, **GitHub Copilot**, **Claude Code**, **Antigravity IDE**, or **Cursor** — and edit any `SKILL.md` file in `.agents/skills/` to customize it for your book.

| Category | Skills Included |
|---|---|
| **Planning & Voice** | `/novel-outlining`, `/series-planning`, `/genre-customization` |
| **Drafting** | `/chapter-writing`, `/novel-writing` |
| **Editing & Coaching** | `/prose-linting`, `/manuscript-revision`, `/writing-coach`, `/beta-feedback-synthesis`, `/continuity-audit` |
| **Publishing & Audio XML** | `/ebook-compilation`, `/marketing-and-blurbs`, `/cover-design`, `/audiobook-generation` |

> **Tip — The "Grill-Me" Alignment Loop:** By default, your AI partner will ask 3–5 quick craft questions before outlining or drafting a chapter so the story stays *yours*. If you ever want it to skip the questions and draft immediately, just add `--no-grill` (or say *"draft without asking questions first"*).

---

## 4. Copy-Paste Example Prompts to Try

### Tailor the Workspace to Your Genre & Voice
```text
/genre-customization tailor AGENTS.md for a cozy coastal mystery with dry wit, close third-person POV, and strict taboos against melodrama and clichés.
```

### Plan Your Outline or Expand Your World
```text
/novel-outlining interview me and build a complete books/book-01/outline.md with character Ghost/Lie/Want/Need profiles, 5-pillar settings, and a full chapter list.
```

```text
/series-planning update series-bible.md with our core world rules, factions, and recurring character arcs across a trilogy.
```

### Draft a Chapter Scene-by-Scene
```text
/chapter-writing blueprint books/book-01/chapters/chapter-01-outline.md first, ask me your alignment questions, and once I approve, draft books/book-01/chapters/chapter-01.md and update writing-state.md.
```

```text
/novel-writing draft Chapter 2 --no-grill, keeping tight continuity with Chapter 1's ending and updating writing-state.md.
```

### Polish Prose, Revise & Get Professor-Level Feedback
```text
/prose-linting run python scripts/proselint.py books/book-01/chapters/chapter-01.md and rewrite every flagged filter word, bookism, and cliché without changing the plot.
```

```text
/writing-coach grade Chapter 1 (A–F) on voice, subtext, pacing, and sensory grounding, and give me specific line-level fixes.
```

```text
/manuscript-revision run a Pass 1 Structural & Pacing audit across books/book-01, and run python scripts/continuity_check.py books/book-01 to check for drift.
```

```text
/continuity-audit audit books/book-01 against series-bible.md, outline.md, and writing-state.md, and give me a prioritized Canon Repair Checklist.
```

### Compile an eBook, Print PDF, Cover Brief, or Blurb
```text
/ebook-compilation compile books/book-01 into single Markdown, print-ready HTML, and EPUB 3 using python scripts/build_manuscript.py books/book-01 --format all.
```

```text
/marketing-and-blurbs draft a 4-part retail blurb and 7 Amazon KDP search keywords for books/book-01.
```

```text
/cover-design extract visual anchors from series-bible.md and outline.md and create 3 distinct cover concepts for books/book-01/cover/cover-brief.md.
```

### Prepare Audiobook / Radio Theatre XML (for AI Audio Studio)
```text
/audiobook-generation run python scripts/audio_xml.py generate books/book-01 --init-soundscape, then refine cast voice profiles in book/audio_assets.xml, assign character speakers, styles, and sound cues in book/audiobook.audio.xml (100% verbatim), and verify with validate and verify-verbatim.
```

*(When the XML passes validation, open this workspace in **AI Audio Studio** to audition voices, render TTS/SFX/music, and export your finished MP3/M4B audiobook!)*

---

## 5. Handy Pure-Python Scripts (`scripts/`)

You (or your AI agent) can run these from a terminal in this folder — they require **Python 3.10+** and **zero extra packages**:

```bash
# Check word counts, dialogue ratio, reading time & audiobook runtime
python scripts/wordcount.py books/book-01 --target 80000

# Lint prose across all 10 literary craft categories
python scripts/proselint.py books/book-01

# Check continuity, character appearances, spelling drift & leftover TODOs
python scripts/continuity_check.py books/book-01

# Find personal crutch words, -ly adverb density, proximity echoes & readability grade
python scripts/crutch_words.py books/book-01

# Add a new book to your series or scaffold the next chapter
python scripts/new_book.py book --id book-02 --title "Book Two"
python scripts/new_book.py add-chapter books/book-01 --title "High Water"

# Compile single Markdown, print-ready HTML (Save as PDF in browser), EPUB 3, TXT & TTS text
python scripts/build_manuscript.py books/book-01 --format all

# Stub & validate Audiobook XML + audio_assets.xml (XML-only; render audio in AI Audio Studio)
python scripts/audio_xml.py generate books/book-01
python scripts/audio_xml.py validate books/book-01/book/audiobook.audio.xml
python scripts/audio_xml.py verify-verbatim books/book-01/chapters/chapter-01.md books/book-01/book/audiobook.audio.xml
```

See [scripts/README.md](scripts/README.md) for all flags (including `--json` and `--markdown`).
