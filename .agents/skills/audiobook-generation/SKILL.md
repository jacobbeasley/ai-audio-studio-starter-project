---
name: Audiobook Generation
description: Prepare and validate Dramatic Audio XML (audiobook.audio.xml & audio_assets.xml) for AI Audio Studio rendering.
---

# Skill: Audiobook Generation (XML Authoring & Studio Handoff)

## Purpose
This skill governs preparing manuscript chapters for narrated audiobook and Radio Theatre production by stubbing, directing, and validating the project's canonical XML files (`books/book-XX/book/audio_assets.xml` and `books/book-XX/book/audiobook.audio.xml`), including **Phonetic Clarity & Acoustic Pacing checks** (Ch 1, 41).

> [!IMPORTANT]
> **XML-Only Scope (No Audio Rendering Here):**
> This skill and `scripts/audio_xml.py` author, stub, direct, and validate **XML files only**. They do **not** synthesize speech, generate sound effects, or render MP3/M4B files. Once your XML passes validation, open this workspace in the **AI Audio Studio** desktop application to audition voices, fetch/generate audio assets, render tracks, and master your final audiobook.

> **Canonical Context:** Before casting or scripting, read `series-bible.md` (if present, for recurring character vocal/physical traits), `outline.md`, and `book/audio_assets.xml`.

---

## Step 1 — Pre-Flight Acoustic & Phonetic Review (Ch 1, 41)

Before converting manuscript prose into Dramatic Audio XML:

1. **Phonetic Clarity Pass:** Scan text for tongue-twisters, sibilant consonant clusters, and ambiguous homophones (*night/knight*, *eye/I*) that confuse listeners.
2. **Breath Unit & Pacing Check:** Ensure sentence lengths stay comfortable for spoken TTS delivery (sentences >45 words should be punctuated with commas or split into rhythmic breath units).
3. **Run Prose Linter:** Run `run_proselint` (in AI Audio Studio) or `python scripts/proselint.py books/book-01` via CLI.

---

## Step 2 — Stub Out Project XML Files (`audio_assets.xml` & `audiobook.audio.xml`)

Run the bundled pure-Python XML stubber to initialize or update `book/audio_assets.xml` (pre-populated with Narrator and cast members extracted from `outline.md` / `series-bible.md`) and generate a verbatim Stage 1 `book/audiobook.audio.xml` skeleton:

```bash
# Stub out book/audio_assets.xml + combined book/audiobook.audio.xml
python scripts/audio_xml.py generate books/book-01 --init-soundscape

# Optional: tag unmatched dialogue as TODO_SPEAKER so every line is explicitly cast
python scripts/audio_xml.py generate books/book-01 --mark-unmatched --force
```

---

## Step 3 — Direct Stage 1 Speech & Stage 2 Sound Design XML

Load the supplementary skill guides as needed:
1. **[SKILL_STAGE1_SPEECH_XML.md](SKILL_STAGE1_SPEECH_XML.md)** — Refine 5-dimension character `<voice>` profiles in `book/audio_assets.xml`, assign `speaker="..."` and `style="..."` / `instruct="..."` tags in `book/audiobook.audio.xml`, and maintain **100% verbatim text integrity**.
2. **[SKILL_STAGE2_SOUND_DESIGN_XML.md](SKILL_STAGE2_SOUND_DESIGN_XML.md)** — Optionally enrich `book/audiobook.audio.xml` with `<ambience>`, `<music>`, and `<sfx>` cues using calibrated dB levels and `book/soundscape_inventory.yaml` continuity.
3. **[SKILL_RADIO_THEATRE.md](SKILL_RADIO_THEATRE.md)** — End-to-end multi-track Radio Theatre XML checklist.
4. **[SKILL_VOICE_AUDITION.md](SKILL_VOICE_AUDITION.md)** — Iterating on voice `<instruct>`, `speed`, and `pitch` XML prompts after listening to auditions in AI Audio Studio.

---

## Step 4 — Validate & Fix XML Parsing Issues + Verify 100% Verbatim Integrity

Before handing off to AI Audio Studio, run the validation and repair pass until both commands exit `0`:

```bash
# 1. Validate XML syntax (both audiobook.audio.xml and audio_assets.xml), auto-fix bare '&' escaping,
#    and verify cast registration and Stage 2 dB limits
python scripts/audio_xml.py validate books/book-01/book/audiobook.audio.xml --fix

# 2. If any XML syntax errors, unregistered speakers, or dB errors remain, fix them and re-run validate.
# 3. Mathematically prove 100% verbatim match against each chapter manuscript
python scripts/audio_xml.py verify-verbatim books/book-01/chapters/chapter-01.md books/book-01/book/audiobook.audio.xml --chapter 1
```

---

## Step 5 — Audio Synthesis & Mastering (in AI Audio Studio)

Once validation and verbatim checks pass:
1. Open this workspace folder in the **AI Audio Studio** desktop application.
2. **Audition & Lock Cast:** Use the Voice Casting / Directing Deck to audition each `<voice>` in `book/audio_assets.xml` and refine prompts (see [SKILL_VOICE_AUDITION.md](SKILL_VOICE_AUDITION.md)).
3. **Resolve / Generate Audio Assets:** Fetch catalog ambience/music/SFX or synthesize custom cues inside Studio.
4. **Render & Master:** Synthesize speech stems, mix multi-track Radio Theatre layers, normalize loudness (-19 to -23 LUFS / ACX or EBU R128), and export master MP3/M4B audiobook files with embedded chapter markers.
