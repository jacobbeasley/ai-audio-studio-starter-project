---
name: Beta Reader Feedback Synthesis
description: Cluster beta reader feedback into prioritized revision plans separating symptoms from prescriptions (Gaiman's rule).
---

# Skill: Beta Reader Feedback Synthesis

## Purpose
This skill processes raw critique reports from multiple human or AI beta readers. It applies the **Neil Gaiman Diagnostic vs. Prescription Filter (Ch 32)**, isolates true reader pain points from flawed reader-suggested fixes, clusters critiques into consensus patterns, and generates an actionable 3-step revision roadmap.

> **Canonical Context:** Cross-check proposed fixes against `series-bible.md` (if present), `outline.md`, and `writing-state.md` so revisions never break established canon.

---

## The Neil Gaiman Triage Framework (Ch 32)

> *"When people tell you something's wrong or doesn't work for them, they are almost always right. When they tell you exactly how to fix it, they are almost always wrong."*

```mermaid
graph TD
    Raw[Raw Beta Reader Critiques] --> Filter{Neil Gaiman Filter}
    Filter -- Diagnostic Problem --> Accept[Isolate Pain Point:<br/>Boredom, Confusion, Disconnect]
    Filter -- Prescribed Fix --> Reject[Discard Bad Solution:<br/>Random Plot Fixes & Trope Additions]
    Accept --> Cluster[Consensus Clustering:<br/>4 Functional Buckets]
    Cluster --> Roadmap[3-Step Actionable Revision Roadmap]
```

---

## Step 1 — Ingest Raw Beta Reports

Collect 3 to 10 feedback reports containing chapter-by-chapter reactions, inline comments, or post-reading questionnaires.

---

## Step 2 — Separate Diagnostics from Prescriptions

For every piece of reader feedback, split into two columns:

| Reader Raw Statement | Diagnostic Problem (Keep) | Prescribed Solution (Discard) |
| :--- | :--- | :--- |
| *"I was bored during Chapter 4 and think you should add a high-speed car chase."* | **Diagnostic:** Chapter 4 has a pacing sag; stakes and conflict are not active. | **Prescription:** Add a random car chase (rejected: does not fit character logic). |
| *"I hated the protagonist in Scene 2; you should make him save a puppy."* | **Diagnostic:** Protagonist's actions in Scene 2 feel maliciously unmotivated. | **Prescription:** Add a cliché save-the-cat trope (rejected). |

---

## Step 3 — Cluster into the 4 Functional Buckets

Group isolated diagnostic issues into consensus clusters:

1.  **Pacing & Engagement Sags:** Where did multiple readers skim, lose interest, or feel the story stalled?
2.  **Character Empathy & Motivation:** Where did readers find character decisions unearned, unmotivated, or irritating?
3.  **Clarity & World Orientation:** Where were readers confused about physical geography, rules, or who was speaking?
4.  **Plot Logic & Continuity:** Where did readers spot plot holes, dropped clues, or unearned coincidences?

---

## Step 4 — Formulate the 3-Step Actionable Revision Roadmap

Synthesize consensus clusters into concrete authorial tasks:

```markdown
# Beta Feedback Revision Roadmap

## 1. Pacing & Structural Edits
- [ ] **Chapter 4:** Condense the 15-page travel scene into a 2-paragraph bridging summary; expand the interrogation confrontation by 4 pages.

## 2. Character & Motivation Anchoring
- [ ] **Chapter 2:** Plant Marcus's Ghost (the death of his rookie partner) in Scene 1 to justify his cold reaction in Scene 2.

## 3. Polish & Sensory Clarifications
- [ ] **Chapter 7:** Clarify the physical layout of the warehouse before the shootout begins.
```
