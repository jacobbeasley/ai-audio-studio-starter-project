---
name: Genre Customization
description: Tailor AGENTS.md, chapter-writing, and outlining rules to a target genre using C.R.A.F.T. negative constraints.
---

# Skill: Genre Customization & C.R.A.F.T. Scaffolding

## Purpose
This skill describes how to adapt `AGENTS.md`, chapter drafting prompts, and outlining skills to specific fiction genres using the **C.R.A.F.T. Prompt Framework (Ch 27)** and curated **Genre-Specific Negative Constraint (Taboo) Libraries**.

---

## Step 1 — The C.R.A.F.T. Prompt Scaffolding (Ch 27)

When configuring the agent for a target genre, format system instructions using C.R.A.F.T.:

*   **Context:** Explicit time period, cultural backdrop, and physical environment.
*   **Role:** Specialized literary persona (e.g., "Hardboiled 1940s Noir Detective Author", "Hard Sci-Fi Systems Engineer", "Regency Romance Stylist").
*   **Action:** Explicit scene or chapter drafting objectives with emotional value shifts.
*   **Format & Style:** Sentence cadence, dialogue formatting, sensory layering requirements.
*   **Taboos (Negative Constraints):** Strict blacklist of banned words, clichés, and genre tropes.

---

## Step 2 — Genre-Specific Negative Constraint (Taboo) Libraries

Apply the corresponding taboo list to `AGENTS.md` and drafting prompts:

### 1. Sci-Fi & Cyberpunk Taboos:
*   *Banned Words:* `futuristic`, `alien-looking`, `bizarre`, `technobabble`, `quantum magic`, `beeping console`.
*   *Rules:* No generic space jargon. Ground technology in specific mechanical textures (ozone, humming transformers, worn copper contacts, cooling fans).

### 2. Mystery & Crime Thriller Taboos:
*   *Banned Clichés:* `cold sweat`, `shiver down the spine`, `evil smirk`, `twirled his mustache`, `blood boiled`.
*   *Rules:* No villain speeches explaining the crime. Keep dialogue tactical (verb per line) and deliver clues through physical evidence without authorial hand-holding.

### 3. High Fantasy & Historical Fiction Taboos:
*   *Banned Terms:* Modern idioms (`at the end of the day`, `touch base`, `needless to say`), generic weapons (`a basic sword`, `some armor`).
*   *Rules:* Name specific historical weapons (*cross-hilted arming sword*, *notched billhook*); ground magic in physical biological costs (anemia, exhaustion).

### 4. Romance & Regency Drama Taboos:
*   *Banned Clichés:* `eyes locked across the room`, `breath caught in her throat`, `waves of passion`, `heart skipped a beat`.
*   *Rules:* Negotiation and boundaries precede intimacy. Use environmental props (teacups, lace gloves, letters) to mirror unspoken desire and emotional vulnerability.

### 5. Gothic & Horror Taboos:
*   *Banned Words:* `spooky`, `creepy`, `terrifying`, `inexplicable sense of dread`, `jumped out of his skin`.
*   *Rules:* Ground fear in subjective time distortion, physiological micro-beats (pulse in eardrums, shallow breathing), and visceral sensory decay (mildew, rust, cold damp stone).

---

## Step 3 — Apply Customizations to Workspace

> [!IMPORTANT]
> **Schema Preservation Rule (AI Audio Studio Compatibility):**
> Genre customization tailors **prose voice, Role, C.R.A.F.T. Taboos, and Tone Notes only**. **Never** rename, remove, or reformat canonical `##` headings, metadata keys (`NAME:`, `AUTHOR:`, etc.), character block syntax, or Markdown table columns in `outline.md`, `writing-state.md`, or `series-bible.md` — doing so breaks AI Audio Studio's parsers.

1. Update `AGENTS.md` with the selected Role and Taboo list (preserving its `## Canonical Context & State Sync Protocol` and `## Supporting Resources & Skills Index` sections).
2. Update the content inside `## Tone and Voice Notes` in `books/book-[N]/outline.md`.
3. Verify that prose linting (`run_proselint` in AI Audio Studio or `python scripts/proselint.py <chapter.md>` via CLI) and schema checks (`python scripts/continuity_check.py books/book-[N]`) run cleanly against the genre draft.
