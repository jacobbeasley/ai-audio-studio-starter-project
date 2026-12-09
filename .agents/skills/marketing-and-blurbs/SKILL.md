---
name: Marketing & Retail Blurb Generation
description: Write high-converting 4-part retail book blurbs, Amazon KDP metadata/keywords, and promotional copy.
---

# Skill: Marketing & Retail Blurb Generation

## Purpose
This skill produces high-converting retail book copy, back-cover sales blurbs, Amazon KDP search metadata, and promotional advertising copy using the **4-Part Retail Blurb Engine (Ch 34)**.

> **Canonical Context:** Read `outline.md` and `series-bible.md` (if present) first to ensure accurate series numbering, character names, and lore terminology without spoilers.

---

## The 4-Part Retail Blurb Engine (Ch 34)

A retail book blurb is not a plot synopsis; it is a sales pitch designed to make a reader click "Buy" within 30 seconds.

```mermaid
graph TD
    Part1[1. The Hook<br/>1-2 Punchy Dramatic Lines] --> Part2[2. Character & Conflict<br/>Ordinary World & Inciting Crisis]
    Part2 --> Part3[3. Escalation & Stakes<br/>Antagonist Pressure & Cost of Failure]
    Part3 --> Part4[4. The Cliffhanger Question<br/>Unresolved Moral Dilemma]
```

### 1. The Hook (1–2 Sentences)
An arresting, high-contrast premise statement:
> *One dead CEO. A locked penthouse suite. And a bloodstained key that belongs to his own partner.*

### 2. The Character & Conflict
Introduce the protagonist, their identity, and the crisis that shatters their world:
> *Homicide Detective Marcus Vance has spent fifteen years cleaning up Chicago's deadliest streets. But when a high-profile tech mogul is executed in cold blood, the evidence room points straight to the man who has covered Vance's back for a decade.*

### 3. The Escalation & Stakes
Introduce the antagonist's pressure, the shrinking time limit, and the catastrophic consequence of failure:
> *Framed for murder and hunted by his own precinct, Vance is thrust into a frozen urban wasteland where trusting the wrong ally means a bullet in the dark. With a federal hit squad closing in and forty-eight hours before the evidence is purged, Vance must wage a one-man war against the city's elite.*

### 4. The Cliffhanger Question
Conclude with an unresolved dilemma that forces the reader to buy now:
> *How far would you go to expose the truth when the man holding the gun used to be your brother?*

---

## Amazon KDP Search Keywords & BISAC Codes

### 1. The 7 High-Intent Search Keywords Formula:
Generate 7 long-tail, high-intent keyword phrases combining:
1. `[Subgenre + Tone]` (e.g. *gritty police procedural thriller*)
2. `[Core Conflict / Trope]` (e.g. *partner betrayal crime fiction*)
3. `[Setting / Atmosphere]` (e.g. *chicago winter murder mystery*)
4. `[Protagonist Archetype]` (e.g. *framed cop rogue investigator*)
5. `[Pacing Descriptor]` (e.g. *fast paced conspiracy thriller*)
6. `[Thematic Tension]` (e.g. *moral dilemma suspense novel*)
7. `[Series / Format]` (e.g. *hardboiled detective fiction series*)

### 2. BISAC Subject Codes:
Select 2 precise, deep-tier BISAC categories:
- Primary: `FICTION / Mystery & Detective / Police Procedural`
- Secondary: `FICTION / Thrillers / Crime`

---

## Interactive Blurb Generation Prompt

To generate a complete sales package for a novel, execute:

```text
Act as a commercial publishing copywriter.

Using the novel outline at books/book-[N]/outline.md:
1. Generate a 4-part retail sales blurb (The Hook, Character & Conflict, Escalation & Stakes, Cliffhanger Question).
2. Generate 7 high-intent Amazon KDP search keywords.
3. Recommend 2 specific BISAC subject categories.
4. Generate 3 short, punchy A/B headline hooks for Amazon ad campaigns.
```
