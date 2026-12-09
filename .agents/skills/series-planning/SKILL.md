---
name: Series Planning & Story Bible
description: Architect multi-book series arcs, standardized Story Bible #tags, and cross-book continuity tracking.
---

# Skill: Series Planning & Story Bible Architecture

## Purpose
This skill defines the framework for planning multi-book series, scoping story formats (Novella vs. Standalone vs. Series), maintaining a centralized **Story Bible** using standardized metadata tags (`#tag`), and tracking cross-book continuity ledgers.

---

## Step 1 — Story Scope Alignment (Ch 17)

Before outlining, align narrative scope with the appropriate story container:

| Format | Target Length | Narrative Scope | Cast & Setting Bounds |
| :--- | :--- | :--- | :--- |
| **Novella** | 20,000–50,000 words | Single protagonist, tight timeline (hours to days) | Single core location, laser-focused thematic arc |
| **Standalone Novel** | 70,000–100,000 words | 1–3 viewpoint characters, multi-location setting | Complete resolution of external Want and internal Need |
| **Series Fiction** | 200,000+ words across books | Ensemble cast, expansive world-building | Self-contained book climaxes + overarching series macro-thread |

### Balancing Installment Arcs with Series Threads (Ch 17):
Every individual book in a series must deliver a **self-contained dramatic climax** resolving the immediate book goal while advancing the overarching macro-conflict. Never end an installment mid-scene or leave the primary book plot unresolved.

---

## Step 2 — Story Bible 5-Step Organization Workflow (Ch 22)

Process all raw world-building notes through the 5-step organization workflow:
1. **Brainstorming:** Free-writing raw lore without formatting.
2. **Detailed Planning:** Isolating concepts into clean, dedicated entries.
3. **Organizing with Standardized Taxonomy:** Applying headers, metadata tags (`#tag`), and cross-links.
4. **Maintaining Consistency:** Cross-referencing against previously established canon rules.
5. **Updating Living Documents:** Updating entries whenever drafting decisions change established facts.

### Standardized Tag Taxonomy:
- `#character/protagonist`, `#character/antagonist`, `#character/supporting`
- `#location/city`, `#location/estate`, `#location/wilderness`
- `#faction/military`, `#faction/guild`, `#faction/corporate`
- `#system/magic-rule`, `#system/tech-limit`, `#system/law`
- `#timeline/event`, `#item/artifact`

### Standardized Cross-Referencing Template:
```markdown
# [Entry Name] (`#tag/category`)

## Overview & Metadata
- **Category:** [Character / Location / Faction / Rule]
- **Associated Faction:** [[Factions/faction_name.md]] (`#faction/...`)
- **Primary Location:** [[Locations/location_name.md]] (`#location/...`)

## Core Properties / Canon Constraints
- Specific physical markers or immutable world rules.
- Established timeline dates and historical milestones.

## Narrative Function & Dynamic
- Core dynamic in the story and emotional stakes.
```

---

## Step 3 — Cross-Book Continuity Ledger (Canonical `series-bible.md` Schema)

Maintain the workspace root `series-bible.md` using these exact `##` headings, character blocks, and Markdown tables so both external coding agents and **AI Audio Studio's** Series Bible parser read every entry cleanly (you may include `#tag` markers inside descriptions and notes):

```markdown
# Series Bible: *<Series Title>*
### <Genre / Series Subtitle>

---

## Series Premise

<High-level multi-book premise and central dramatic question.>

---

## World Rules

- <Immutable rule of physics, magic, technology, law, or geography (`#system/...`)>

---

## Arc 1: <Arc Name>

| Book | Title | POV Character | Book Problem | Series Thread Advanced |
|---|---|---|---|---|
| Book 1 | <Book Title> | <POV Name> | <Core book conflict> | <Macro-thread milestone> |

---

## Character Registry

**<Character Name>** — Age <X>. <Role and brief bio (`#character/protagonist`)>
- **Physical description:** <Permanent physical traits, scars, build>
- **How they talk:** <Cadence, verbal tics, vocal register>
- **How they respond to fear:** <Defense mechanism>
- **What they notice first:** <Sensory filter>
- **What they care about most:** <Core value>
- **What they get wrong:** <The Lie / blind spot>

---

## Series Continuity Log

| Fact | Established In | Notes |
|---|---|---|
| <Permanent scar, death, date, or world event> | Book 1, Ch 4 | <Cross-book implication> |
```

---

## Step 4 — Automated Continuity Auditing & Per-Book Sync (Ch 29)

When checking a new volume or chapter against the Story Bible (via `run_continuity_audit` in AI Audio Studio or direct cross-check), compare `[CANON RULES]` against `[MANUSCRIPT SCENE]`:
- Verify travel times against established terrain distances.
- Check character physical traits and weapon inventory.
- Ensure magic or technology adheres strictly to established system costs and limitations.
- **Sync Direction:** Each book's `outline.md` and `writing-state.md` track book-local beats and chapter state; promote any universe-level canon changes (recurring characters, permanent scars/deaths, new locations/factions, world rules, timeline dates, cross-book threads) back into root `series-bible.md`.
