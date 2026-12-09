---
name: Radio Theatre Production
description: End-to-end Dramatic Audio XML authoring workflow (book/audiobook.audio.xml & book/audio_assets.xml) for Radio Theatre productions mastered in AI Audio Studio.
---

# Skill: Radio Theatre Production (XML Directing & Studio Handoff)

## Purpose
This skill coordinates the complete Dramatic Audio XML workflow for a Radio Theatre production (`books/book-XX/book/audio_assets.xml` + `books/book-XX/book/audiobook.audio.xml` + `books/book-XX/book/soundscape_inventory.yaml`), combining **Action Beat SFX alignment (Ch 8, 41)** and **Phonetic Clarity & Acoustic Pacing checks (Ch 1, 41)**.

> [!IMPORTANT]
> **XML-Only in Code Editors:** Coding agents and `scripts/audio_xml.py` stub, direct, and validate XML scripts only. Actual TTS synthesis, voice auditioning, SFX/music downloading or generation, multi-track FFmpeg mixing, and M4B/MP3 mastering are performed in the **AI Audio Studio** desktop application.

---

## Production Workflow Overview

1. **Stage 0 — Stub Project XML Files**:
   - Initialize or sync `book/audio_assets.xml`, `book/audiobook.audio.xml`, and `book/soundscape_inventory.yaml`:
     ```bash
     python scripts/audio_xml.py generate books/book-01 --init-soundscape
     ```

2. **Stage 1 — Speech & Voice Directing (`SKILL_STAGE1_SPEECH_XML.md`)**:
   - Conduct **Phonetic Flow Auditing (Ch 41)**: eliminate homophone ambiguities and awkward consonant clusters in manuscript prose before locking XML.
   - Execute 5-dimension character voice analysis (age, accent, gender, psychology, cadence) and populate `<voice>` profiles in `book/audio_assets.xml`.
   - Direct speaker IDs, `style="..."`, `instruct="..."`, `speed`, `pitch`, and `<pause>` cues in `book/audiobook.audio.xml` while preserving **100% verbatim text integrity**.

3. **Stage 2 — Sound Design & Scoring XML (`SKILL_STAGE2_SOUND_DESIGN_XML.md`)**:
   - Maintain sonic continuity across chapters via `book/soundscape_inventory.yaml`.
   - **Action Beat SFX Alignment (Ch 8, 41):** Map physical action beats from the manuscript directly to timed `<sfx>` tags (`offset="0.1s"` to `"0.4s"`).
   - Establish chapter-start soundscapes at `0.0s` before narration and enforce clean chapter-end fade-out (`fade_out="2.5s"`–`"3.0s"`).
   - Respect mastering dB bounds: Dialogue `0dB`, Ambience `-18dB` to `-26dB`, BGM `-16dB` to `-24dB`, SFX `-2dB` to `-10dB`, Ducking `-6dB`.

4. **Stage 3 — Automated XML Pre-Flight, Repair & Verbatim Verification**:
   - Run the pure-Python validator with `--fix` to catch and auto-repair XML parsing issues (such as unescaped `&` in titles/authors/dialogue across `audiobook.audio.xml` and `audio_assets.xml`), resolve any remaining errors until `validate` exits `0`, and verify verbatim fidelity:
     ```bash
     python scripts/audio_xml.py validate books/book-01/book/audiobook.audio.xml --fix
     python scripts/audio_xml.py verify-verbatim books/book-01/chapters/chapter-01.md books/book-01/book/audiobook.audio.xml --chapter 1
     ```

5. **Stage 4 — Audition, Synthesize & Master in AI Audio Studio**:
   - Open the workspace in the **AI Audio Studio** desktop application:
     - Audition and lock cast voices (see [`SKILL_VOICE_AUDITION.md`](SKILL_VOICE_AUDITION.md)).
     - Resolve/download catalog ambience, music, and SFX cues (or generate custom cues in Studio's Audio Lab).
     - Synthesize speech stems, mix multi-track Radio Theatre layers with broadcast/ACX loudness normalization, and export chapter MP3s or omnibus M4B audiobooks with embedded chapter markers and cover art.
