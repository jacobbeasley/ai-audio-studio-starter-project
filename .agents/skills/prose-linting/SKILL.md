---
name: Prose Linting & AI De-biasing
description: Audit and rewrite 10 prose-craft violations (filter words, bookisms, redundancies, intrusions, rhythm streaks).
---

# Skill: Prose Linting and AI De-biasing

## Purpose
This skill defines the workflow for analyzing manuscript drafts for AI-typical voice patterns, perceptual filter words, melodramatic dialogue bookisms, anatomical/logical redundancies, authorial intrusions, and sentence pacing issues. It outlines concrete techniques for rewriting these lines to preserve a clean, specific, muscular close third-person literary narrative.

---

## Step 1 — Run the Prose Linter

In **AI Audio Studio**, call `run_proselint` on the chapter path or raw text. In external coding agents (VS Code, GitHub Copilot, Claude Code, Antigravity IDE, Cursor) or a terminal, run the bundled zero-dependency script:

### Lint a single chapter:
```bash
python scripts/proselint.py books/book-01/chapters/chapter-01.md
```

### Lint all chapters in the current book directory (or emit JSON for agents):
```bash
python scripts/proselint.py books/book-01
python scripts/proselint.py books/book-01 --json
```

---

## Step 2 — Analyze the 10 Craft Violation Categories

The linter flags issues across 10 literary craft categories. For each category, apply the corresponding revision strategy:

### 1. Perceptual Filter Words (Distancing POV)
*   **Flagged Words:** *saw, heard, felt, noticed, smelled, realized, wondered if, thought that, observed, watched.*
*   **The Issue:** Filter words place a lens between the reader and the scene, reporting that the character observed the event rather than delivering the event directly.
*   **Revision Strategy:** Eradicate the filter verb and let the physical reality or sensory detail happen directly.
    *   *Flawed:* "She heard the distant howling of wolves echoing through the frozen pines, and she noticed the temperature dropping rapidly."
    *   *Revised:* "A distant howling of wolves echoed through the frozen pines as the temperature plummeted."

### 2. Melodramatic Dialogue Bookisms
*   **Flagged Words:** *hissed, barked, demanded, inquired, exclaimed, shouted, retorted, bellowed, queried, vociferated, snarled.*
*   **The Issue:** Melodramatic dialogue tags draw attention away from what the character is saying and disrupt rhythm.
*   **Revision Strategy:** Use invisible tags (*said*, *asked*) or replace the tag with a physical action beat that grounds emotion and space.
    *   *Flawed:* "'Where were you on the night of the fifth?' Detective Rivera demanded forcefully."
    *   *Revised:* "Rivera tapped his fountain pen against the open file. 'Where were you on the night of the fifth?'"

### 3. Anatomical & Logical Redundancies
*   **Flagged Phrases:** *nodded his head, shrugged her shoulders, retreated back, blinked his eyes, clenched fists together, surrounded on all sides, past history, future plans.*
*   **The Issue:** Words that repeat meaning already inherent in the verb or noun create clutter.
*   **Revision Strategy:** Strip the anatomical or logical repetition so the prose stays crisp.
    *   *Flawed:* "Maya shrugged her shoulders indifferently and retreated back toward the rear airlock."
    *   *Revised:* "Maya shrugged and retreated toward the airlock."

### 4. Explanatory Authorial Intrusions & Tails
*   **Flagged Phrases:** *proving that, demonstrating that, revealing that, showing just how, signaled to him that, which proved that.*
*   **The Issue:** Authorial hand-holding that adds an analytical explanation to an already clear dramatic action.
*   **Revision Strategy:** Cut the explanatory tail and let the physical action stand on its own.
    *   *Flawed:* "Valerie's hands trembled as she typed the passcode into the safe, showing just how terrified she was that the guards would discover her in the vault."
    *   *Revised:* "Valerie's hands trembled as she typed the passcode into the safe."

### 5. "As-You-Know-Bob" Exposition Markers
*   **Flagged Phrases:** *as you know, as we both know, remember that you, as I told you before, as you are aware.*
*   **The Issue:** Characters reciting shared history out loud purely for the reader's benefit.
*   **Revision Strategy:** Delete artificial dialogue explanations and deliver essential lore through active conflict or urgent tactical choices.
    *   *Flawed:* "'As you know, Frank, Don Moretti took over the family after your brother was killed two years ago,' Sal said."
    *   *Revised:* "'Don Moretti sits in your brother's chair now, Frank. You walk into that dockyard alone, and you join him in the bay.'"

### 6. Weak Verb + Adverb Combos
*   **Flagged Phrases:** *walked slowly, ran quickly, said angrily, looked intently, slammed forcefully, stepped quietly.*
*   **The Issue:** Pairing a generic verb with an adverb creates soft, bloated prose.
*   **Revision Strategy:** Replace the verb-adverb pair with a single, muscular action verb.
    *   *Flawed:* "Commander Vance walked very quietly down the metal corridor, looking carefully at every shadow."
    *   *Revised:* "Commander Vance prowled the metal corridor, scanning every shadow."

### 7. Passive Voice & Stative "To Be" Saturation
*   **Flagged Phrases:** *there was, there were, was opened by, were held in, was being, was seen by.*
*   **The Issue:** Stative verbs put distance between the reader and the action, turning active characters into passive observers.
*   **Revision Strategy:** Shift the real actor into the subject position for direct narrative force.
    *   *Flawed:* "There was a strange sound heard in the attic, and the old floorboards were shaken by the wind."
    *   *Revised:* "A strange sound echoed from the attic as the wind shook the old floorboards."

### 8. Breathless Run-Ons & Accidental Rhymes
*   **Flagged Issues:** Sentences exceeding 40–45 words without comma/semicolon breath breaks, or accidental phoneme repetitions.
*   **The Issue:** Causes physical discomfort when read aloud or synthesized via TTS.
*   **Revision Strategy:** Break the run-on into rhythmic breath units; replace rhyming words with precise synonyms.

### 9. Monotonous Sentence Length Streaks
*   **Flagged Issues:** 3 or more consecutive sentences having nearly identical word counts.
*   **The Issue:** Creates a monotonous, flat rhythm that lulls the reader into disengagement.
*   **Revision Strategy:** Intentionally vary sentence lengths—short sentences for tension, medium sentences for action, long sentences for lyrical reflection.

### 10. AI Buzzwords & Essayist Transitions
*   **Flagged Words:** *tapestry, delve, testament, beacon, shimmering, realm, labyrinthine, symphony, juxtaposition, moreover, furthermore, consequently, serves as.*
*   **The Issue:** Abstract corporate or academic vocabulary favored by LLMs that breaks fiction immersion.
*   **Revision Strategy:** Replace the metaphor with concrete physical details of the scene itself.
    *   *Flawed:* "The market was a tapestry of colors and sounds, a testament to the city's ancient trade roots."
    *   *Revised:* "Crates of dried cloves and bright saffron bags blocked the narrow lanes. Sellers shouted prices over the rattle of cartwheels on cobblestones."

---

## Step 3 — Systematically De-Bias Prose

When drafting or revising, proactively follow these rules to prevent AI artifacts:

1.  **Trust Concrete Sensory Details:** Ground the scene in sounds, smells, textures, and temperatures.
2.  **Maintain Close Third Interiority:** Only describe what the viewpoint protagonist perceives; fuse internal realizations into physical reactions.
3.  **Ensure Dialogue Subtext:** Characters speak with tactics (verb per line) and use mundane proxies and physical props to talk around the truth.
