---
name: Novel Writing
description: Orchestrate full multi-chapter novel drafting, writing-state continuity tracking, and outline deviation management.
---

# Skill: Writing a Novel

## Purpose
This skill describes how to systematically write a full novel from a completed outline, chapter by chapter. It uses [chapter-writing/SKILL.md](../chapter-writing/SKILL.md) as the execution method for each chapter, integrates the **Story Bible Continuity Assistant** (Ch 29), and applies the **Divergent Ideation Unblocking Protocol** (Ch 28).

---

## Prerequisites

Before beginning the novel draft, verify the following are in place:

- [ ] `series-bible.md` (workspace root, if present) has been read for universe rules, recurring cast, factions, and timeline.
- [ ] `outline.md` is complete and internally consistent — logline, synopsis, 5-pillar settings, Ghost/Lie character profiles, Want vs. Need climax collisions, full chapter list with structural milestones, and tone notes.
- [ ] All chapter entries define specific emotional turning point value shifts.
- [ ] `writing-state.md` is initialized under `books/book-[N]/`.
- [ ] You have read the full outline start to finish and confirmed causality.

---

## Working State File & Story Bible Assistant (Ch 29)

Before writing Chapter 1, verify `books/book-[N]/writing-state.md` exists. To ensure **AI Audio Studio** parses every table and status field cleanly, preserve this exact canonical Markdown schema (using Markdown tables — never bullet checkboxes — for threads, character states, flags, and completed chapters):

```markdown
# Writing State: *<Book Title>*

## Status
- **Current chapter:** Chapter 1
- **Last completed chapter:** —
- **Book started:** YYYY-MM-DD
- **Book completed:** —
- **Approximate total word count:** 0

## Active Threads
| Thread | Introduced in | Status | Expected payoff |
|---|---|---|---|
| <Thread description> | Chapter 1 | Open | <Target chapter / climax> |

## Character State
| Character | Current state / situation |
|---|---|
| <Character Name> | <Location, injuries, inventory, emotional state, secrets> |

## Continuity Flags
| Detail | Established in | Notes |
|---|---|---|
| <Canon fact / prop / date> | Chapter 1 | <Constraint to remember> |

## Completed Chapters
| Chapter | Title | Words (est.) | Hook | Date |
|---|---|---|---|---|
| 1 | <Chapter Title> | 3,200 | <Closing hook> | YYYY-MM-DD |
```

### Automated Continuity Audit Protocol:
Before drafting any chapter, structure a quick verification check:
```text
[CANON RULES]
- Timeline / Date established: [Date]
- Character physical traits & inventories: [List active assets]
- Travel distances & world limitations: [List active constraints]

[MANUSCRIPT SCENE TO AUDIT]
- Review previous chapter ending and verify Scene 1 handoff.
```

---

## The Writing Process

### For each chapter, in order:

**1. Update `writing-state.md` to mark the chapter as in-progress.**

**2. Execute [chapter-writing/SKILL.md](../chapter-writing/SKILL.md) in full:**
1. Read `series-bible.md` (if present), `outline.md`, `writing-state.md`, and adjacent chapter endings.
2. Conduct the interactive **Grill-Me Alignment Interview** (Proportion budget, dialogue tactics, subtext proxies, value shifts). Bypass with `--no-grill` if specified.
3. Generate `chapters/chapter-[N]-outline.md`.
4. Perform continuity check against `series-bible.md` and `writing-state.md`.
5. Draft `chapters/chapter-[N].md` scene by scene applying the 12 Core Craft Directives in `AGENTS.md`.
6. Review against outline, run prose linting (`run_proselint` in AI Audio Studio or `python scripts/proselint.py books/book-[N]/chapters/chapter-[N].md`), and check pacing/progress (`python scripts/wordcount.py books/book-[N]` & `python scripts/continuity_check.py books/book-[N]`).

**3. Update `writing-state.md` and `series-bible.md` after completing the chapter:**
- Move chapter to Completed Chapters table in `writing-state.md`, update Character State snapshots, add/close open threads, and log new **Continuity Flags** (via `sync_story_ledger` + `edit_file` in AI Audio Studio, or editing directly).
- **Series Bible Promotion:** Update `series-bible.md` whenever the chapter introduces or changes universe-level canon (new/updated recurring characters, permanent scars/deaths, new locations/factions, world rules, timeline dates, or cross-book threads).

---

## Handling Outline Deviations & Unblocking Protocol (Ch 28)

During drafting, if a scene stalls or takes an unexpected creative turn:

### Divergent Ideation Unblocking:
1. **Divergent Phase:** Generate 10 radically different ways the scene could unfold (varying tone, physical discovery, third-party intrusion, secret revelation).
2. **Convergent Phase (Third-Option Rule):** Reject the first cliché idea and second reactive idea. Select the option that forces a difficult moral choice or escalates dramatic stakes.
3. **Synchronize Canon:** Update `outline.md`, `writing-state.md`, and (if universe-level canon changed) `series-bible.md` immediately before proceeding.

---

## Act-Level Pacing Check (Ch 10, 23)

At the end of each act, before proceeding to the next, perform a proportion and pacing audit:

### Act One check (25% Milestone):
- Ordinary world, Ghost, and Lie established?
- Inciting incident disrupted status quo; Break into Act Two represents an irreversible choice?

### Act Two check (50% Midpoint & 75% All Is Lost):
- Midpoint reversal shifted protagonist from passive reaction to active attack?
- Subplots advanced regularly without stalling?
- All Is Lost / Dark Night of the Soul forced protagonist to confront their Lie?

### Act Three check (Climax & Resolution):
- Climax Collision forced protagonist to choose between outer Want and inner Need?
- Every major thread resolved or deliberately non-resolved?
- Proportions match emotional investment?

---

## Quick Reference Workflow

| When | Do this |
|---|---|
| Before Chapter 1 | Verify outline is complete; create `writing-state.md` |
| Before each chapter | Run Grill-Me interview; check prior chapter ending and thread log |
| During each chapter | Follow [chapter-writing/SKILL.md](../chapter-writing/SKILL.md); apply 12 craft directives; proselint |
| If stalled | Run Divergent 10-option brainstorming + Third-Option selection |
| After each chapter | Update character states, threads, flags, completed table |
| At Act milestones | Perform act-level proportion and pacing checks |
