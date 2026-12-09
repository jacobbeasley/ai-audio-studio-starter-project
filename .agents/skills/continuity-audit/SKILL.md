---
name: Continuity & Canon Audit
description: Audit timeline, character states, inventories, scars, and world rules across series-bible, outline, ledger, and chapters.
---

# Skill: Continuity & Canon Audit

## Purpose
This skill provides a focused, repeatable canon and continuity audit after completing an Act, a Book, or a major developmental revision. It combines automated structural checks (`scripts/continuity_check.py`) with a deep narrative cross-check across `series-bible.md`, `books/book-XX/outline.md`, `writing-state.md`, and drafted `chapters/chapter-*.md`.

---

## Step 1 — Run Automated Structural & Drift Checks

In **AI Audio Studio**, call `run_continuity_audit`. In external coding editors or a terminal, run the bundled zero-dependency scripts:

```bash
python scripts/continuity_check.py books/book-01
python scripts/wordcount.py books/book-01
```

Review the automated output for:
- Unresolved drafting placeholders (`TODO`, `TBD`, `FIXME`, `[TK]`, `{{...}}`).
- Proper-noun spelling drift (e.g., `Kaelen` vs. `Kaelin`, inconsistent location spellings).
- Chapter numbering gaps or mismatches between `outline.md` and `chapters/chapter-*.md`.
- Characters listed in `outline.md` / `series-bible.md` who vanish unexpectedly in the Character Appearance Matrix.

---

## Step 2 — Deep Narrative Canon Cross-Check

Read `series-bible.md` (if present), `books/book-XX/outline.md`, `writing-state.md`, and the target chapter range, auditing five dimensions:

1. **Timeline & Chronology:** Days of week, travel durations, seasons, weather handoffs, and ages align across consecutive chapters.
2. **Physical Continuity & Inventories:** Injuries, scars, worn clothing, carried keys/weapons/documents, and props persist accurately between scenes.
3. **Knowledge & Secrets Ledger:** Characters never act on information they haven't learned yet, and never forget major revelations.
4. **World & Magic/Tech Rules:** Every scene respects the hard limits established in `series-bible.md`.
5. **Subplot & Promise Tracking:** Every Chekhov's gun, open thread, and foreshadowing beat planted in earlier chapters is either paid off or tracked in `writing-state.md`.

---

## Step 3 — Produce a Prioritized Canon Repair Checklist

Present findings grouped by severity:
- **Critical (Plot/Timeline Contradictions):** Impossible chronology, dead/absent characters appearing, broken world rules.
- **Moderate (Inventory/Trait Drift):** Changed eye color, missing scar, misplaced prop, spelling drift.
- **Minor (Ledger Lag):** Completed chapters or new recurring locations not yet synced to `writing-state.md` or `series-bible.md`.

For each item, cite the exact file and line/scene, state the contradiction, and propose the minimal surgical fix.

---

## Step 4 — Apply Approved Fixes & Sync Canon

Once the author approves the checklist:
1. Apply targeted prose/spelling fixes to the affected `chapters/chapter-XX.md` files.
2. Sync `writing-state.md` (and `outline.md` if beats shifted).
3. Promote any new or altered universe-level canon to `series-bible.md`.
4. Re-run `python scripts/continuity_check.py books/book-01 --strict` to confirm zero remaining structural warnings or placeholders.
