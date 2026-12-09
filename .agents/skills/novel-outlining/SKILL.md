---
name: Novel Outlining
description: Build novel outlines with Ghost/Lie character arcs, 5-pillar worldbuilding, structural templates, and beat alignment.
---

# Skill: Outlining a Novel

## Purpose
This skill describes how to build a full novel outline from a premise. It integrates deep character psychology (**The Ghost & The Lie**, **Wants vs. Needs**), multi-pillar world-building, structural frameworks (Three-Act Structure, Save the Cat!, Hero's Journey), and macro-structural defect repair.

---

## Pre-Flight — Read Existing Canon
If `series-bible.md` exists at the workspace root, read it first (in AI Audio Studio, you may also call `get_book_metadata`) so the new book's outline honors established universe rules, recurring characters, factions, and timeline.

---

## Step 0 — The Interactive "Grill-Me" Outlining Interview

Before drafting `outline.md`, the agent interviews the author on fundamental story architecture.

> [!TIP]
> **Bypass Option:** If the author specifies `--no-grill` or says *"draft outline autonomously without grilling"*, skip directly to generating the outline.

### Standard Outlining Grill-Me Questions:
1. **The Ghost and The Lie (Ch 18):** *"What specific formative backstory wound (The Ghost) does your protagonist carry, and what flawed misbelief (The Lie) did they adopt to protect themselves from being hurt again?"*
2. **Wants vs. Needs Climax Collision (Ch 19):** *"What is their tangible external goal (The Want), what is their internal psychological truth (The Need), and what impossible choice will force them to collide at the climax?"*
3. **The Dark Mirror Antagonist (Ch 20):** *"What is the antagonist's righteous internal moral logic ('hero of their own story'), and how are they designed as a dark mirror to exploit the protagonist's specific Lie?"*
4. **Structural Framework (Ch 23–25):** *"Which structural template should we use for the chapter list?*
   - *Option A: Classic Three-Act Structure (25 / 50 / 25 split with 5 milestones)*
   - *Option B: Save the Cat! 15-Beat Sheet (with Opening vs. Final Image visual bookends)*
   - *Option C: The Hero's Journey (Departure, Initiation, Ordeal, and Community Elixir)"*
5. **5-Pillar World-Building (Ch 21):** *"How do geography and ecological resources in your primary setting dictate the local laws, social hierarchy, and historical conflicts?"*

---

## Step 1 — Outline Structure & Canonical Schema

To guarantee seamless compatibility with **AI Audio Studio's** outline parser and GUI, always structure `books/book-[N]/outline.md` using these exact top-level `##` headings and key formats:

```markdown
# Outline: *<Book Title>*
### <Genre / Tone Subtitle>

## Novel Metadata:
NAME: <Book Title>
NOVEL_SUBHEADING: <Series or Book Subheading>
AUTHOR: <Author Name>
ABOUT_THIS_BOOK: <2–4 sentence back cover blurb>
ABOUT_THE_AUTHOR: <Optional author bio>
TEXT_AFTER_NOVEL: <Optional backmatter / acknowledgements>

## Position in Series
- **What came before:** ...
- **What this book must do:** ...
- **What comes after:** ...

## Logline
<1–2 sentence high-concept hook>

## Plot Summary
<3–6 paragraph full plot summary in present tense>

## Characters (This Book)
**POV Character — <Name> (age <X>)**
- **Emotional starting state:** ...
- **What they want in this book:** ...
- **Flaw tested:** ...
- **How they change:** ...

**Supporting Cast — <Name>:** <Role and arc note>

## Settings
**<Location Name>**
- <Sensory and 5-pillar details>
- Emotional register: <mood>

## Themes
1. <Thematic tension phrased as a question>

## Chapter List
### Chapter 1 — "<Evocative Chapter Title>"
<3–6 sentence chapter synopsis covering dramatic beats, conflict, and value shift.>
**Hook:** <Specific cliffhanger or closing turn.>

## Subplot Tracker
| Subplot | Description | Chapters Active | Connects to Series Arc? |
|---|---|---|---|

## Tone and Voice Notes
<Prose register, POV rules, and C.R.A.F.T. taboos>
```

### 1. Header & Novel Metadata
```text
Novel Metadata:
NAME: Novel Title Here
ABOUT_THIS_BOOK: A short description of the book.
ABOUT_THE_AUTHOR: Author biography details.
NOVEL_SUBHEADING: A Novel
AUTHOR: Author Name
TEXT_AFTER_NOVEL: Acknowledgements or back matter text.
```

---

### 2. Logline & Premise (Ch 16)
- **Logline:** One sentence naming protagonist, inciting disruption, and internal stakes.
  > *In [setting], a [protagonist description] [meets/discovers/faces] [situation] — forcing them to confront [internal stakes].*
- **Formatting Scope:** Standalone novel (70–100k words), Novella (20–50k words), or Series Book 1 (Ch 17).

---

### 3. Plot Synopsis (Expanding Architecture)
Three to six paragraphs written in present tense, third person. Tracks causality (*because of this, that happened*) from the ordinary world through the inciting incident, midpoint reversal, all-is-lost crisis, climax collision, and resolution.

---

### 4. Setting & The 5 Pillars of World-Building (Ch 21)
For each major recurring location, articulate the five interconnected pillars:
1. **Geography:** Physical terrain, climate, natural borders, and architecture.
2. **History:** Defining conflicts, technological eras, and ancestral events.
3. **Society:** Class structures, governance, religious beliefs, and cultural taboos.
4. **Systems & Rules:** Magic systems, law enforcement, economy, or physics limitations.
5. **Ecology & Science:** Flora, fauna, natural resources, and environmental hazards.
*Enforce cause-and-effect:* Show how geography and ecology dictate society and law.

---

### 5. Characters & Deep Psychology (Ch 18–20)

#### Main Characters:
- **Name, Age, Role, Physical Description** (specific markers, signature prop).
- **The Ghost (Backstory Wound):** Concrete past event that caused emotional pain.
- **The Lie (Worldview Misbelief):** The false philosophy adopted to avoid being hurt again.
- **Present-Day Flawed Decisions:** How the Lie actively sabotages their relationships/goals.
- **Tangible Outer Goal (The Want):** Observable, specific external plot objective.
- **Internal Psychological Truth (The Need):** What they must embrace to heal.
- **Climax Collision:** The exact moment forcing a sacrifice between Want and Need.
- **Default Verbal Tactic & Tempo:** Preferred dialogue action (e.g. *attacks via sarcasm*, *shields via silence*; clipped vs. flowing syntax).

#### Antagonist(s) (Ch 20):
- **Righteous Internal Moral Logic:** How they view themselves as the hero of their own story.
- **Dark Mirror Alignment:** How they embody the extreme, unredeemed version of the protagonist's Lie.
- **Psychological Strategy:** How they exploit the protagonist's greatest internal weakness.

#### Supporting Characters:
- Role, function (mirror, catalyst, confessor), and one specific memorable detail.

---

### 6. Themes
A bulleted list of 4–8 thematic tensions phrased as questions (not morals).
- *e.g., "Parental love as both shelter and cage"* or *"What happens when honesty costs more than survival."*

---

### 7. Story Structure & Complete Chapter List (Ch 23–25)

Choose the agreed structural template:

#### Option A: Three-Act Structure (25 / 50 / 25 Split)
*   **Act One (0–25%):** Ordinary World, Inciting Incident (10–12%), Break into Act Two (25%).
*   **Act Two, Part One (25–50%):** Rising conflict, tests, subplots activate.
*   **Midpoint Reversal (50%):** Major revelation shifts protagonist from reaction to action.
*   **Act Two, Part Two (50–75%):** Bad guys close in, stakes escalate.
*   **All Is Lost / Dark Night of the Soul (75%):** Apparent total defeat; confronting the Lie.
*   **Act Three (75–100%):** Climax Collision (85–90%), resolution and new equilibrium.

#### Option B: Save the Cat! (15-Beat Architecture)
Opening Image (1%), Theme Stated (5%), Set-Up (1–10%), Catalyst (10%), Debate (10–20%), Break into Two (20%), B Story (22%), Fun & Games (20–50%), Midpoint (50%), Bad Guys Close In (50–75%), All Is Lost (75%), Dark Night of the Soul (75–80%), Break into Three (80%), Finale (80–99%), Final Image (100% — mirror bookend).

#### Option C: The Hero's Journey
Departure (Call, Refusal, Mentor, Threshold) $\rightarrow$ Initiation (Tests, Inmost Cave, Ordeal symbolic death, Reward) $\rightarrow$ Return (Road Back, Resurrection, Community-Healing Elixir).

**MANDATORY — Complete Chapter-by-Chapter List:**
In `outline.md`, you **MUST** include a `## Chapter List` section containing **every chapter** from Chapter 1 through the final chapter across all acts (typically 12–25+ chapters for a novel; never output only act summaries, placeholders, or `...`). Do **not** insert `---` horizontal rules between chapters inside `## Chapter List`. Use this exact Markdown format so both human readers and AI Audio Studio's parser read every chapter cleanly:

```markdown
## Chapter List

### Chapter 1 — "<Evocative Chapter Title>"
<3–6 sentence synopsis: what happens, character goals/conflict, why it matters emotionally, and what changes.>
**Hook:** <Specific cliffhanger, closing turn, or emotional escalation.>

### Chapter 2 — "<Evocative Chapter Title>"
<3–6 sentence synopsis covering dramatic beats, conflict, and value shift.>
**Hook:** <Closing hook.>
```

---

### 8. Subplot Summary
Table tracking secondary plot arcs, thematic alignment, and activation chapters.

---

### 9. Tone Notes & C.R.A.F.T. Constraints (Ch 27, 31)
- **Prose Register:** Vocabulary level, sentence music target.
- **Negative Constraints (Taboos):** Banned clichés, tropes, or overused AI vocabulary.
- **Authorial Sovereignty:** Grounding rules for voice authenticity.

---

## Step 2 — Macro-Structural Defect Diagnostics (Ch 16)

Before finalizing, audit the outline for the three most common structural flaws:

1. **Sagging Act II:** If the middle feels like wandering, insert an escalating **Midpoint Reversal** that forces the protagonist onto the offensive.
2. **Unearned Climax:** If the resolution relies on luck or deus ex machina, rewrite the climax so the protagonist succeeds (or fails) solely through their own agency and sacrifice.
3. **Dropped Subplots:** Verify that every introduced relationship or side mystery has an intentional payoff before or during the climax.

---

## Step 3 — Initialize Ledger & Sync Series Bible
After finalizing `books/book-[N]/outline.md`:
1. Initialize or update `books/book-[N]/writing-state.md` with starting character states, active threads, and continuity flags.
2. Promote any newly invented universe-level canon (recurring characters, locations, factions, immutable world rules, timeline milestones, or cross-book threads) into workspace root `series-bible.md`.
