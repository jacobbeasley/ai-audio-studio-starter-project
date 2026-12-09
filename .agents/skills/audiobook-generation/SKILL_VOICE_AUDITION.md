---
name: Voice Audition & Casting Prompt Tuning
description: Iterative casting review loop to refine natural-language voice design prompts, speed, and pitch in book/audio_assets.xml alongside AI Audio Studio auditions.
---

# Skill: Voice Audition & Casting Prompt Tuning

## Purpose
This skill provides an interactive casting and voice-direction review loop for refining `<voice>` definitions in `books/book-XX/book/audio_assets.xml`.

> [!IMPORTANT]
> **Audio Playback Happens in AI Audio Studio:**
> External coding agents edit and validate `book/audio_assets.xml` only; actual audition `.wav` clips are synthesized and played inside the **AI Audio Studio** desktop application (Voice Casting / Directing Deck).

---

## Step 1 — Ensure All Cast Voices Are Stubbed in `book/audio_assets.xml`

Run the XML stubber to make sure every character in `outline.md` / `series-bible.md` has a `<voice>` entry in `book/audio_assets.xml`:

```bash
python scripts/audio_xml.py generate books/book-01
python scripts/audio_xml.py validate books/book-01/book/audiobook.audio.xml
```

---

## Step 2 — Audition Voices in AI Audio Studio

1. Open this workspace in **AI Audio Studio**.
2. Open the **Voice Casting / Directing Deck** for the book and generate baseline + style audition samples for each character in `book/audio_assets.xml`:
   - **Baseline Voice:** Pure physical vocal traits (`<voice><instruct>`) — evaluates age, gender, accent, and natural timbre.
   - **Default Style (`<style name="default">`):** Evaluates conversational pacing and somatic baseline.
   - **Situational Styles (`whisper`, `tense`, `weary`, `formal`, etc.):** Evaluates emotional range without losing core vocal identity.

---

## Step 3 — Character-by-Character Feedback & XML Prompt Tuning

Walk through the author's listening notes for each character:
1. **Physical Voice Timbre:** Does the voice match age, gender, dialect, and vocal weight?
2. **Standard Delivery Pacing:** Is the baseline speed too rushed or too slow?
3. **Emotional Styles:** Are named styles clearly differentiated without contradicting the base `<instruct>`?

Update `book/audio_assets.xml` directly based on feedback (keeping persistent physical identity in `<instruct>` and pacing/emotion inside `<style>`):

```xml
<voice id="holmes" name="Sherlock Holmes" speed="1.0" pitch="0">
  <!-- Base Physical Identity -->
  <instruct>Young adult male in early 30s, Received Pronunciation British accent, sharp intellect, razor-thin clipped cadence, precise articulation.</instruct>
  <!-- Default Conversational Delivery -->
  <style name="default" speed="1.05" pitch="1" instruct="Rapid, emotionally detached delivery." />
  <!-- Situational Styles -->
  <style name="deductive" speed="1.08" pitch="1" instruct="Rapid, razor-sharp deduction, confident and energetic." />
  <style name="cool" speed="0.95" pitch="-1" instruct="Slow, relaxed, unhurried, quietly authoritative delivery." />
</voice>
```

Re-run `python scripts/audio_xml.py validate books/book-01/book/audiobook.audio.xml` after editing, then re-audition the updated character inside **AI Audio Studio**.

---

## Step 4 — Lock Approved Casting

Once the author approves a character's voice inside AI Audio Studio, save/lock the approved reference audio in Studio (which updates `default_file` on `<voice>` in `book/audio_assets.xml` for consistent voice-clone synthesis across all chapters).

---

## Pro Directing Tips for Voice Design Prompts

- **Age & Texture:** Use physiological cues like `"warm resonant baritone"`, `"vocal cord rasp"`, `"creaky vocal fry"`, `"bright youthful resonance"`, or `"brittle reedy elderly tone"`.
- **Accent Calibration:** Specify nuance such as `"subtle Danish lilt on vowels"` or `"grounded working-class Yorkshire cadence"`.
- **Speed Offsets:** `speed="0.88"`–`0.95` for measured, somber, or weary characters; `speed="1.05"`–`1.12` for energetic, urgent, or sharp-tongued characters.
- **Pitch Offsets:** `pitch="-2"` to `"-1"` adds chest depth; `pitch="+1"` to `"+2"` adds youthful brightness.
