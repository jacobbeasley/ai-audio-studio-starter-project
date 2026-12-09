---
name: Manuscript Revision
description: Run 6-pass modular manuscript revision: structural triage, deep line editing, beta diagnostics, and craft grading.
---

# Skill: Manuscript Revision

## Purpose
This skill defines the post-draft revision workflow. It organizes editing into a **Modular 6-Pass Review Loop** matching the craft rubrics from *Learning to Write Novels with AI*, integrates automated prose linting, and applies the Neil Gaiman diagnostic filter to synthesize beta reader critique reports.

---

## Pre-Flight — Read Canon Context
Before editing, read `series-bible.md` (if present), current book `outline.md`, and `writing-state.md` (or call `get_book_metadata` in AI Audio Studio) so line and developmental revisions never contradict established canon.

---

## Step 1 — Run Automated Prose Linting

Begin by running prose linting (`run_proselint` in AI Audio Studio, or `python scripts/proselint.py books/book-01/chapters/chapter-[N].md` via CLI) and a continuity audit (`python scripts/continuity_check.py books/book-01`) to catch mechanical issues, AI clichés, and leftover placeholders.
Resolve all flagged filter words, melodramatic tags, redundancies, authorial intrusions, and sentence length streaks before manual line editing.

---

## Step 2 — The Modular 6-Pass Revision Loop

Execute each pass systematically. Do not attempt all six simultaneously.

```mermaid
graph TD
    P1[Pass 1: Sonic & Music Pass<br/>Read-Aloud & Cadence] --> P2[Pass 2: Strong Verbs & Economy<br/>Adverbs & Redundancies]
    P2 --> P3[Pass 3: Concrete Anchoring & Deep POV<br/>Filter Words & Sensory Layers]
    P3 --> P4[Pass 4: Paragraph Flow & Arcs<br/>Known-to-New & Bridging Hooks]
    P4 --> P5[Pass 5: Tactical Dialogue & Subtext<br/>Verbal Duels & Prop Mirroring]
    P5 --> P6[Pass 6: Proportion & Subjective Time<br/>Transition Bridges & Climax Beats]
```

### Pass 1 — Sonic & Music Pass (Ch 1)
*   **The Read-Aloud Test:** Read the text aloud (or audition audio blocks inside **AI Audio Studio**).
*   **Sentence Length Variance:** Ensure a dynamic mix of short (tension), medium (narrative), and long (lyric) sentences.
*   **Breath Capacity & Flow:** Break any sentences exceeding 40 words into rhythmic clauses; eliminate tongue-twisters and accidental internal rhymes.

### Pass 2 — Strong Verbs & Economy Pass (Ch 2, 3)
*   **Muscular Verbs:** Replace weak verb + adverb combos with single precise action verbs (`slammed forcefully` $\rightarrow$ `slammed`; `walked slowly` $\rightarrow$ `prowled`).
*   **Passive Elimination:** Convert passive constructions (`was opened by`) into active subject-verb actions.
*   **Redundancy Pruning:** Cut anatomical repetitions (*nodded head*, *shrugged shoulders*) and crutch words (*just*, *really*, *began to*).

### Pass 3 — Concrete Anchoring & Deep POV Pass (Ch 4, 7)
*   **Eradicate Filter Words:** Strip all instances of *saw, heard, felt, noticed, realized, wondered if*. Drop the reader behind the eyes of the protagonist.
*   **Visceral Sensory Grounding:** Ensure each scene contains at least two distinct non-visual sensory layers (smells, acoustic resonance, temperatures, textures).
*   **Noun Specificity:** Replace generic category nouns (*car, drink, weapon*) with concrete specifics (*'82 Buick, sweating gin and tonic, iron broadsword*).

### Pass 4 — Paragraph Flow & Arcs Pass (Ch 5, 6)
*   **Known-to-New Contract:** Verify that sentences open with familiar context before introducing new details.
*   **Active Bridging Hooks:** Ensure paragraph and scene openings bridge prior context and launch immediate action.
*   **Resonant Ringing Closures:** Replace flat administrative closings with memorable images, thematic echoes, or cliffhanger beats.

### Pass 5 — Tactical Dialogue & Subtext Pass (Ch 8, 11–13, 15)
*   **Tactical Action Verbs:** Ensure every line of dialogue carries an active verb (*attack, deflect, shield, soothe, provoke*).
*   **Subtext Proxies & Prop Mirroring:** Replace on-the-nose declarations with proxy conversations (dry cleaning, broken heater) and environmental prop interactions (tearing napkins, scraping steak knife).
*   **Kill "As-You-Know-Bob":** Weaponize necessary lore inside urgent conflict and tactical choices.
*   **Action Beat Speaker ID:** Replace speech tags with physical action beats that ground space and emotion.

### Pass 6 — Proportion & Subjective Time Pass (Ch 10)
*   **Transition Condensation:** Compress low-stakes travel, waking up, and routine into single-sentence bridges.
*   **Subjective Time Expansion:** Stretch pivotal climaxes, confrontations, and terror beats using granular micro-sensory details and physiological reactions.

---

## Step 3 — Beta Reader Diagnostic Synthesis (Ch 32)

When processing reader critique reports, apply Neil Gaiman's rule:
> *"When people tell you something's wrong or doesn't work for them, they are almost always right. When they tell you exactly how to fix it, they are almost always wrong."*

1.  **Isolate Diagnostics (The Problem):** Flag where readers experienced boredom, confusion, emotional disconnect, or pacing sags.
2.  **Discard Prescriptions (The Bad Fix):** Discard reader-suggested plot solutions that violate tone, character psychology, or world logic (e.g. "add a random dragon attack").
3.  **Synthesize Consensus Clusters:** Group feedback from multiple readers into functional categories: Pacing, Character Empathy, World Clarity, and Plot Logic.
4.  **Execute 3-Step Root Fix:** Formulate a revision plan that solves the diagnostic root cause using your own authorial vision.

---

## Step 4 — Master's-Level Craft Evaluation Prompt

To run an automated grading pass on a revised chapter, execute this prompt in the writing session:

```text
Act as a strict creative writing professor evaluating this revised chapter on a master's-level scale (A to F).

Evaluate strictly on:
1. Sentence Music & Economy (Variance, active verbs, zero filler/redundancy).
2. Deep POV & Sensory Grounding (Zero filter words, multi-sensory concrete anchors).
3. Tactical Dialogue & Subtext (Verbal duels, proxy topics, prop mirroring, zero As-You-Know-Bob).
4. Proportion & Pacing (Transition bridges vs. stretched climax beats).

For each criterion, quote specific lines from my draft and assign a letter grade with required revision notes.
```

---

## Step 5 — Post-Revision Canon & Ledger Sync
After finalizing revisions:
1. Update `writing-state.md` (and `outline.md` if scene outcomes changed) to reflect revised character states, props, or plot beats.
2. Promote any altered universe-level canon (recurring character traits/scars/deaths, locations, factions, world rules, timeline dates, or cross-book threads) to `series-bible.md`.
