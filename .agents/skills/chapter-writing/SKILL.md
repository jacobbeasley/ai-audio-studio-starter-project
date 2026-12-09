---
name: Chapter Writing
description: Draft chapters via alignment interview, scene blueprints (proportion budgets, dialogue tactics), and craft review.
---

# Skill: Writing a Chapter

## Purpose
This skill describes the full process for writing a single chapter of the novel, from reading canon context through the interactive alignment interview, scene blueprinting, drafting, and final 12-directive quality & canon sync review. It prioritizes emotional continuity, tactical dialogue, sensory grounding, and prose music over speed.

---

## Step 1 — Read Canonical Context (`series-bible.md`, `outline.md`, `writing-state.md`)

Before planning or drafting, read these files (in AI Audio Studio, you may also call `get_book_metadata`):

1. **`series-bible.md` (workspace root, if present)** — Immutable world rules, recurring character physical traits/scars/arcs, factions, locations, and series timeline.
2. **`books/book-[N]/writing-state.md`** — Current character states/inventories, active threads, continuity flags, and any outline deviations from prior chapters.
3. **`books/book-[N]/outline.md`** — Chapter title & summary, Act/pacing register, adjacent chapters ($N-1$ ending and $N+1$ setup), character Ghost/Lie/Want/Need profiles, setting entries, and active subplots.
4. **Prior chapter ending** — Read the final paragraphs of `chapters/chapter-[N-1].md` for immediate scene handoff.

---

## Step 2 — The Interactive "Grill-Me" Alignment Interview

Before generating the chapter blueprint, the agent initiates the **Grill-Me Alignment Interview** to clarify creative decisions and nuances with the author.

> [!TIP]
> **Bypass Option:** If the author specifies `--no-grill` or says *"draft autonomously without grilling"*, skip directly to generating the scene outline.

### Standard Grill-Me Questions:
1. **Pacing & Proportion Budget (Ch 10):** *"Which moments in this chapter should be summarized in 1–2 quick sentences (low-stakes routine/travel), and which pivotal moment should be expanded in subjective time with granular micro-beats?"*
2. **Dialogue Tactics Duel (Ch 11):** *"In the main dialogue confrontation, what is the tactical action verb driving each speaker (e.g., Character A attacks via guilt-trip; Character B shields via deflection)?"*
3. **Subtext Proxies & Prop Mirroring (Ch 12):** *"What mundane surface topic (a dry cleaning receipt, an overdue invoice) or physical prop (a teacup, a lighter) will the characters use to talk around the unspoken conflict?"*
4. **Turning Point Value Shift (Ch 14):** *"What specific event, revelation, or choice flips the chapter's emotional charge from positive to negative (or negative to positive)?"*

Log the author's answers directly into `chapters/chapter-[number]-outline.md`.

---

## Step 3 — Create the Chapter Blueprint

Create `chapters/chapter-[number]-outline.md` using the updated schema:

```markdown
# Chapter [Number] Outline: "[Chapter Title]"

## Position in Story
- **Act / Section:** [e.g., Act Two, Part One]
- **Preceding chapter:** [Chapter N-1 title] — ends with [emotional state / last event]
- **Following chapter:** [Chapter N+1 title] — needs to begin with [emotional state / first condition]

## Chapter Goal
One sentence: what must be true at the end of this chapter that was not true at the beginning?

## Pacing and Proportion Budget
- **Transition Summaries (Low Stakes):** [List beats/travel to condense into 1-2 bridging sentences]
- **Subjective Time Expansions (High Stakes):** [List the pivotal climax moments to expand in granular micro-sensory beats]

## Dialogue Tactics and Subtext Proxy Matrix
- **Key Exchange:** [Characters involved]
- **Speaker A Tactic:** [Action verb: e.g. Provoke / Interrogate / Guilt-Trip]
- **Speaker B Tactic:** [Action verb: e.g. Deflect / Shield / Mock]
- **Surface Proxy / Prop:** [Mundane topic or physical object mirroring unsaid tension]

## Scene Value Shifts
- **Starting Emotional Charge:** [+ Hopeful / - Defiant / - Vulnerable]
- **Turning Point Stimulus:** [The reveal or action that flips the value]
- **Ending Emotional Charge:** [- Betrayed / - Defeated / + Triumphant]

## Continuity Notes
- Threads arriving from prior chapters: [Unresolved beats or objects]
- Threads to hand off to next chapter: [Details to leave open]

## Scenes

### Scene 1 — [Brief title]
- **Location:** [Setting name]
- **Characters present:** [List]
- **Active Bridging Hook:** [Opening sentence linking prior context to new action]
- **Action/Reaction Progression:** [2-4 sentences tracking cause-and-effect beats]
- **Resonant Ringing Closure:** [Final lingering image or beat]

### Scene 2 — [Brief title]
[Repeat structure]

### Scene 3 — [Brief title]
[Repeat structure]

## Chapter Arc Summary
A two-to-three sentence statement of the chapter's emotional trajectory.
```

---

## Step 4 — Review for Continuity Before Drafting

Perform a pre-flight continuity check:
1. **Prior chapter handoff:** Read the last paragraph of `chapter-[N-1].md`. Does Scene 1 pick up naturally?
2. **Future chapter setup:** Does the final scene plant what Chapter $N+1$ needs?
3. **Active subplots:** Is at least one active subplot acknowledged or advanced?
4. **Character voice & wound:** Does character behavior express their **Ghost** and **Lie**?

---

## Step 5 — Write Each Scene

Open `chapters/chapter-[number].md` and draft scene-by-scene in order, applying all **12 Core Craft Directives** in `AGENTS.md` (sentence music, muscular verbs, economy, visceral sensory grounding, known-to-new flow, active bridging hooks & resonant closures, deep POV with zero filter words, invisible dialogue tags & action beats, subtextual restraint, proportion/subjective time, tactical dialogue, and subtext proxies).

### Unblocking Protocol (Ch 28):
If drafting stalls or feels predictable:
1. **Divergent Phase:** Generate 10 wildly different narrative directions (varying tone, physical actions, third-party interruptions, secrets).
2. **Convergent Phase:** Apply the **Third-Option Rule**—select the option that forces a difficult moral choice or escalates stakes in an unexpected direction, then integrate it.

---

## Step 6 — Quality Review, Continuity Audit & Canon Sync

1. **Prose Linting:** Run prose linting (`run_proselint` in AI Audio Studio, `python scripts/proselint.py books/book-[N]/chapters/chapter-[number].md` via CLI, or manual audit against `prose-linting/SKILL.md`) and revise until all craft violations (filter words, bookisms, redundancies, intrusions, rhythm streaks) are resolved.
2. **Continuity & Word Count Check:** Verify the chapter against `series-bible.md`, `outline.md`, and `writing-state.md` (via `run_continuity_audit` in AI Audio Studio, or `python scripts/continuity_check.py books/book-[N]` and `python scripts/wordcount.py books/book-[N]` in external editors).
3. **Update `writing-state.md`:** Record the completed chapter, updated character states/inventories, new/resolved threads, and continuity flags (via `sync_story_ledger` + `edit_file` in AI Audio Studio, or editing `writing-state.md` directly). Update `outline.md` if beats deviated.
4. **Update `series-bible.md` (when universe canon changes):** If the chapter introduced or altered recurring characters (scars, deaths, arc shifts), new locations/factions, world rules, timeline dates, or cross-book threads, update `series-bible.md` immediately.
