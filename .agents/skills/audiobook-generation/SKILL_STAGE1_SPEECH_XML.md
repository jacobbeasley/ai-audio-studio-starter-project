---
name: Audiobook Speech & Style XML Conversion (Stage 1)
description: Process for converting raw novel manuscripts into structured Dramatic Audio XML with deep character voice profiling, situational scene directing, prompt-first voice design, and 100% verbatim text integrity.
---

# Skill: Audiobook Speech & Style XML Conversion (Stage 1)

## Purpose
This skill defines the first stage of producing a dramatic audiobook or radio theatre production. It takes raw manuscript chapters (`chapters/chapter-*.md`) and converts them into structured Dramatic Audio XML (`book/audiobook.audio.xml`), registering prompt-first voice profiles in `book/audio_assets.xml`.

> **XML-Only Workflow:** Start by running `python scripts/audio_xml.py generate books/book-01` to stub out `book/audio_assets.xml` and a verbatim `book/audiobook.audio.xml`, then refine character profiles, speaker assignments, and delivery styles in XML. Open the workspace in **AI Audio Studio** for actual audio synthesis.

---

## 🔒 Golden Rule: 100% Verbatim Text Integrity (Zero Alteration)

> [!IMPORTANT]
> **Strict Non-Destructive Directing**:
> Stage 1 must **NEVER** edit, rewrite, paraphrase, summarize, omit, or alter any word of the author's manuscript text.
> - The text content inside `<speech>...</speech>` tags must remain **100% verbatim** as written in the chapter.
> - Directing is performed **strictly** via XML metadata: tag boundaries, speaker IDs, `style="..."`, `instruct="..."`, `speed="..."`, `pitch="..."`, and narrative `<pause>` elements.

---

## Step 0 — The 5-Dimension Character Voice Analysis Protocol

Before generating the XML markup, inspect `outline.md` (and the series bible/character profiles) to analyze every character across 5 distinct dimensions:

### 1. The 5 Voice Dimensions:
1. **Age & Vocal Physiology**:
   - Exact age bracket and physical condition of the vocal cords: child (bright, unformed), adolescent (cracking, agile), young adult (clear, energetic), middle-aged (resonant, mature), elderly (brittle, reedy, breathy rasp), or physical traits (smoker's rasp, barrel-chested baritone, sinus resonance).
2. **Accent, Dialect & Regional Cadence**:
   - Geographic origin and social class markers: e.g. Edinburgh Scottish brogue, Oxford RP, Danish-inflected English, Southern Appalachian drawl, Brooklyn working-class, Midwest flat vowels, Transatlantic clipped cadence.
3. **Gender & Baseline Vocal Register**:
   - Vocal weight and baseline pitch: deep bass-baritone, warm resonant baritone, rich smokey contralto, bright agile tenor, soft breathy mezzo-soprano (`pitch="-2"` to `pitch="+2"` semitone offset).
4. **Personality & Psychological Defense Mechanisms**:
   - How trauma, fear, and core personality express acoustically:
     - *Guarded / Cynical*: Tight consonants, monotone pitch, deadpan cadence, clipped phrase endings.
     - *Anxious / Vulnerable*: Shallow breath intakes, hesitant cadence, rising terminal pitch, breathy vocal fry.
     - *Authoritative / Commanding*: Measured, unhurried tempo, deep chest resonance, decisive downward inflections.
     - *Warm / Empathic*: Soft melodious contours, relaxed mid-tempo delivery, open vowels.
5. **Base Identity vs. Delivery Style Separation Protocol**:
   - **Base Persona (`<voice><instruct>`)**: Define ONLY persistent physical vocal traits to anchor consistent timbre:
     1. **Gender** (e.g. `Adult male`, `Young adult female`)
     2. **Age Bracket** (e.g. `mid-30s`, `early-20s`)
     3. **Accent / Dialect** (e.g. `Received Pronunciation British accent`, `Scottish Edinburgh brogue`)
     4. **Baseline Vocal Register & Timbre** (e.g. `warm resonant baritone`, `breathy contralto`)
     5. **Articulation** (e.g. `sharp intellect, razor-thin clipped cadence, precise articulation`)
   - **Default Delivery Style (`<style name="default">`)**: Define the character's typical conversational delivery pacing and somatic baseline (e.g. `Rapid, emotionally detached delivery` or `Clear, measured cadence and grounded reflective pacing`).
   - **Named Delivery Styles (`<style name="...">`)**: Define situational emotions (e.g. `deductive`, `cool`, `whisper`, `tense`, `weary`).
   - **CRITICAL**: Keeping pacing and emotional modifiers out of the base `<instruct>` prevents prompt contradictions (e.g. avoiding "rapid" in base conflicting with "slow, unhurried" in a cool style).

### 2. Character Voice Dossier Examples:
- **Narrator**:
  - Base: `instruct="Adult male (mid-30s), Received Pronunciation British accent, warm resonant baritone, observant literary fiction narrator."`
  - Default Style: `instruct="Clear, measured cadence and grounded reflective pacing."`
  - Formal Style: `instruct="Authoritative, crisp, clear chapter heading announcement."`
- **Dr. John Watson**:
  - Base: `instruct="Adult male (early 30s), British army doctor, warm, grounded, courageous baritone."`
  - Default Style: `instruct="Slightly wheezy and out-of-breath vocal delivery with physical exertion rasp."`
- **Sherlock Holmes**:
  - Base: `instruct="Young adult male (early 30s), Received Pronunciation British accent, sharp intellect, razor-thin clipped cadence, precise articulation."`
  - Default Style: `instruct="Rapid, emotionally detached delivery."`
  - Deductive Style: `instruct="Rapid, razor-sharp deduction, confident and energetic."`
  - Cool Style: `instruct="Slow, relaxed, unhurried, quietly authoritative, calm and collected delivery."`

---

## Step 1 — Parse Document Structure & Metadata

1. **Examine Document Hierarchy**:
   - Extract novel title, author name, copyright, and frontmatter.
   - Separate chapters into `<chapter number="N" title="Title">` blocks.
2. **Mandatory Spoken `<frontmatter>` Block**:
   - Every production script MUST include an explicit `<frontmatter>` block announcing the title, author, and audiobook introduction before Chapter 1:
     ```xml
     <frontmatter>
       <speech speaker="narrator" style="formal" instruct="Authoritative, crisp, clear book title and author announcement.">
         A Study in Digital Scarlet. Written by Arthur Conan Doyle and Antigravity. Produced by Radio Theatre.
       </speech>
       <pause duration="2.0s"/>
     </frontmatter>
     ```
3. **Explicit Spoken Chapter Introductions**:
   - Chapter numbers and titles are metadata for splitting tracks. The listener will **not** hear them unless spoken aloud.
   - For every chapter, generate an explicit narrator line introducing the chapter:
     ```xml
     <chapter number="1" title="The Lift">
       <speech speaker="narrator" style="formal" instruct="Clear authoritative chapter title announcement.">
         Chapter 1. "The Lift"
       </speech>
       <pause duration="1.2s"/>
       ...
     ```

---

## Step 2 — Dialogue Separation & Voice Assignment

1. **Separate Dialogue from Narration**:
   - Break dialogue blocks so that character speech and narrative dialogue tags (e.g. `she said`, `he replied coldly`) are separate `<speech>` elements:
     ```xml
     <speech speaker="tommy" style="casual" instruct="Relaxed, conversational cadence.">
       "You're going to get soot on those pants,"
     </speech>
     <speech speaker="narrator" instruct="Observant, measured literary tone.">
       he said.
     </speech>

     <speech speaker="elena" style="weary" speed="0.95" pitch="-1" instruct="Low-energy, flat, tired delivery.">
       "They're already dirty,"
     </speech>
     <speech speaker="narrator">
       she said.
     </speech>
     ```
2. **Assign Voice IDs & Mandatory Speaker Checks**:
   - Use lowercase identifier names (e.g. `narrator`, `watson`, `holmes`, `lestrade`, `hope`).
   - **CRITICAL**: Every character who speaks MUST have an explicit `<voice>` entry registered in `book/audio_assets.xml`, and their spoken words MUST be wrapped in `<speech speaker="character_id">`.
   - **NEVER** leave a character's spoken dialogue inside a `<speech speaker="narrator">` block. The narrator voice is reserved EXCLUSIVELY for non-dialogue narration and narrative beats (e.g., `he said`, `she glanced up`).

---

## Step 3 — Scene Somatic Directing & Intonation Styles

Direct individual dialogue and narration lines according to the **physical environment** and **somatic pressure** of the scene:

1. **Acoustic & Environmental Directing**:
   - *Intimate / Close Whisper*: `instruct="Close to mic, dry intimate whisper, shallow breathy intake."`
   - *Shouting Over Noise*: `instruct="Projected full chest voice, strained vocal cords, urgent shouting over loud wind."`
   - *Echoing Hall / Distance*: `instruct="Projected resonant voice, calling out across an open hall."`

2. **Somatic & Physiological State Directing**:
   - *Exhaustion / Weariness*: `speed="0.92" pitch="-1" instruct="Heavy vocal fry, weary sigh, low-energy slurred cadence."`
   - *Suppressed Tears / Grief*: `speed="0.90" instruct="Tight constricted throat, voice trembling on vowels, fighting back tears."`
   - *Panic / High Adrenaline*: `speed="1.10" pitch="1" instruct="Rapid staccato cadence, shallow ragged breaths, terrified and urgent."`
   - *Pain / Shivering*: `speed="0.95" instruct="Teeth chattering, strained breathy delivery, breathless gasps between words."`
   - *Deadpan Sarcasm*: `speed="1.0" instruct="Monotone flat delivery, slight pause before final word, dry cynical wit."`

3. **Tempo & Pitch Offsets**:
   - `speed="0.88"` to `speed="1.15"` for dynamic conversational tempo.
   - `pitch="-2"` to `pitch="+2"` for semitone vocal adjustments.

---

## Step 4 — Pacing & Pauses

1. **Scene Transitions (`---` or `***`)**:
   - Insert a dramatic scene pause: `<pause duration="1.8s"/>`.
2. **Paragraph & Dramatic Beats**:
   - Insert breathing pauses between narrative beats: `<pause duration="0.4s"/>` to `<pause duration="0.8s"/>`.
3. **Post-Announcement Beat**:
   - After chapter title announcements: `<pause duration="1.2s"/>`.

---

## Step 5 — Register Prompt-First Voices in `book/audio_assets.xml`

By default, all character profiles use **pure natural language Voice Design prompts** via `<instruct>` elements. No reference `.wav` files are required:

### 3-Layer Prompt Combination Architecture

Qwen3-TTS synthesizes character speech by hierarchically combining three layers:
1. **Layer 1 (Base Voice)**: Defined in `<voice><instruct>...</instruct></voice>` (e.g. age, accent, gender, vocal timbre).
2. **Layer 2 (Active Style)**:
   - If `style="xyz"` is specified on `<speech>` / `<style>`: appends `<style name="xyz">` prompt and inherits its `speed`/`pitch`.
   - If `style` is omitted: automatically falls back to `<style name="default">` if defined on the `<voice>` element.
   - If no default style is defined: no style prompt is appended.
3. **Layer 3 (Inline Override)**: Any inline `instruct="..."` attribute on `<speech>` or `<style>` tags is appended to the prompt for fine-grained line directing.

All layers are normalized with a single space, preserving the exact punctuation from each source.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<audio-assets id="book-assets">
  <include file="../../../audio/shared_assets.xml"/>

  <voices>
    <!-- 1. Narrator Profile (with optional default style) -->
    <voice id="narrator" name="Narrator" speed="1.0" pitch="0">
      <instruct>Observant, warm, measured literary fiction narrator with clear cadence, neutral accent, and immersive reflective pacing.</instruct>
      <style name="default" speed="1.0" pitch="0" instruct="Clear measured pacing and grounded reflective delivery."/>
      <style name="formal" speed="1.0" pitch="0" instruct="Authoritative, crisp, clear chapter heading and structural announcement."/>
      <style name="atmospheric" speed="0.95" pitch="-1" instruct="Deep, evocative, quiet, reflective literary narration with measured rhythm."/>
      <style name="tense" speed="1.05" pitch="0" instruct="Heightened urgency, tight breathless cadence, building narrative tension."/>
      <style name="somber" speed="0.92" pitch="-1" instruct="Grave, subdued, quiet, melancholic storytelling."/>
    </voice>

    <!-- 2. Protagonist Voice Profile (Prompt-Only) -->
    <voice id="elena" name="Elena" speed="0.96" pitch="0">
      <instruct>Young adult female (mid-20s), neutral crisp accent, soft intimate contralto with a breathless, guarded vulnerability and observant cadence.</instruct>
      <style name="default" speed="0.96" pitch="0" instruct="Guarded, watchful, quiet conversational delivery."/>
      <style name="whisper" speed="0.90" pitch="-1" instruct="Close to mic, soft breathless whisper, suppressed tears, intimate and vulnerable."/>
      <style name="tense" speed="1.05" pitch="1" instruct="Fast shallow breaths, high stakes, tense and alert."/>
      <style name="weary" speed="0.92" pitch="-1" instruct="Exhausted, low vocal fry, quiet resignation."/>
      <style name="confrontational" speed="1.08" pitch="1" instruct="Sharp biting consonants, defensive, suppressed anger."/>
    </voice>

    <!-- 3. Co-Lead Voice Profile (Prompt-Only) -->
    <voice id="marcus" name="Marcus" speed="1.0" pitch="-1">
      <instruct>Adult male (early 30s), measured baritone, dry wit, calm authoritative tone with deliberate articulation.</instruct>
      <style name="weary" speed="0.95" pitch="0" instruct="Exhausted, low energy, sighing flat tone."/>
      <style name="whisper" speed="0.90" pitch="-1" instruct="Breathless quiet whisper, intimate."/>
      <style name="sarcastic" speed="1.02" pitch="0" instruct="Dry deadpan sarcasm, downward terminal inflection."/>
    </voice>

    <!-- 4. Supporting / Antagonist Voice Profile (Prompt-Only) -->
    <voice id="marcus" name="Marcus" speed="1.0" pitch="-2">
      <instruct>Middle-aged male (late 40s), deep baritone with a gravelly, resonant texture, authoritative, measured, and cynical.</instruct>
      <style name="shouted_anger" speed="1.10" pitch="1" instruct="Projected loud voice, sharp aggressive consonants, furious."/>
      <style name="menacing" speed="0.92" pitch="-1" instruct="Low quiet growl, unhurried chilling cadence, suppressed violence."/>
    </voice>
  </voices>
</audio-assets>
```

Save the completed Stage 1 production script to `book/audiobook.audio.xml`, then run the validation & XML-repair pass (fixing any unescaped `&`, malformed tags, or unregistered cast IDs) and verify 100% verbatim integrity before proceeding:

```bash
python scripts/audio_xml.py validate books/book-01/book/audiobook.audio.xml --fix
python scripts/audio_xml.py verify-verbatim books/book-01/chapters/chapter-01.md books/book-01/book/audiobook.audio.xml --chapter 1
```

