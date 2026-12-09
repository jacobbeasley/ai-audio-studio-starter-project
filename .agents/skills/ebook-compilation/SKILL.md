---
name: eBook Compilation & Publishing Packaging
description: Compile markdown chapters into print-ready EPUB/PDF manuscripts with retail metadata and sales packages.
---

# Skill: eBook Compilation & Publishing Packaging

## Purpose
This skill describes how to compile raw markdown chapters into professionally formatted digital and print book files (EPUB, PDF, Print-Ready DOCX), generate the **4-Part Retail Sales Blurb Package** (Ch 34), and evaluate **Distribution Strategy (KDP Select vs. Going Wide)** (Ch 33, 34).

---

## Step 1 — Verify Manuscript Completeness

Before compilation, read `outline.md` and `series-bible.md` (if present) and verify:
- [ ] All chapters are drafted and passed prose linting (`run_proselint` in AI Audio Studio or `python scripts/proselint.py books/book-01` via CLI).
- [ ] Continuity check passes with zero leftover `TODO` / `[TK]` placeholders (`python scripts/continuity_check.py books/book-01`).
- [ ] `outline.md` header contains populated `Novel Metadata` (NAME, ABOUT_THIS_BOOK, ABOUT_THE_AUTHOR, NOVEL_SUBHEADING, AUTHOR, TEXT_AFTER_NOVEL).
- [ ] High-resolution book cover image exists at `books/book-[N]/cover/cover.png` (optional, automatically embedded in EPUB 3).

---

## Step 2 — Compile Manuscript (Zero Dependencies)

Run the bundled pure-Python compiler to build a unified Markdown manuscript, print-ready styled HTML, standards-compliant **EPUB 3** eBook (with TOC and cover embedding), clean plain text, and TTS text — with **no Pandoc or Calibre required**:

```bash
# Build all formats into books/book-01/dist/ (.md, .html, .epub, .txt, _tts.txt)
python scripts/build_manuscript.py books/book-01 --format all

# Or compile specific formats:
python scripts/build_manuscript.py books/book-01 --format md html epub
```

- **Print-Ready PDF (Zero Installs):** Open `books/book-01/dist/book-01.html` in any web browser and choose **Print → Save as PDF** (chapter page breaks, margins, and book serif typography are built into `@media print` CSS).
- **EPUB 3 eBook:** `books/book-01/dist/book-01.epub` is ready to preview in Apple Books, Calibre, or KDP Previewer.

---

## Step 3 — Optional Advanced Typesetting (Pandoc / Calibre / AI Audio Studio)

If you need custom LaTeX print PDFs or Word `.docx` exports:
- **In AI Audio Studio:** Use **Export Manuscript** to generate styled `.docx`, `.md`, `.txt`, and `.tts.txt`.
- **With Pandoc (optional external tool):**
```bash
pandoc books/book-01/dist/book-01.md -o books/book-01/dist/manuscript_print.pdf --pdf-engine=xelatex --toc
```

---

## Step 4 — The 4-Part Retail Sales Blurb Engine (Ch 34)

Generate high-converting retail copy for Amazon KDP, Apple Books, and dust jackets using the 4-part engine:

1. **The Hook (1–2 sentences):** A punchy dramatic premise that grabs attention immediately.
2. **The Character & Conflict:** Introducing the protagonist, their ordinary world, and the inciting crisis.
3. **The Escalation & Stakes:** Raising the heat, introducing the antagonist, and establishing catastrophic stakes of failure.
4. **The Cliffhanger Question:** Concluding with an unresolved dilemma that forces the reader to buy.

### Example 4-Part Blurb Schema:
```markdown
### [THE HOOK]
*One dead CEO. A locked penthouse suite. And a bloodstained key that belongs to his own partner.*

### [THE CHARACTER & CONFLICT]
Homicide Detective Marcus Vance has spent fifteen years cleaning up Chicago's deadliest streets. But when a high-profile tech mogul is executed in cold blood, the evidence room points straight to the man who has covered Vance's back for a decade.

### [THE ESCALATION & STAKES]
Framed for murder and hunted by his own precinct, Vance is thrust into a frozen urban wasteland where trusting the wrong ally means a bullet in the dark. With a federal hit squad closing in and forty-eight hours before the evidence is purged, Vance must wage a one-man war against the city's elite.

### [THE CLIFFHANGER QUESTION]
*How far would you go to expose the truth when the man holding the gun used to be your brother?*
```

---

## Step 5 — Target Search Metadata & BISAC Categories (Ch 34)

Generate 7 high-intent Amazon KDP search keywords and 2 BISAC subject codes tailored to audience search patterns:

### Metadata Package Example:
- **7 Amazon Search Keywords:**
  1. `gritty police procedural thriller`
  2. `partner betrayal crime fiction`
  3. `chicago detective murder mystery`
  4. `conspiracy action suspense novel`
  5. `framed cop rogue investigator`
  6. `noir winter urban crime drama`
  7. `hardboiled detective fiction series`
- **2 BISAC Categories:**
  1. `FICTION / Mystery & Detective / Police Procedural`
  2. `FICTION / Thrillers / Crime`

---

## Step 6 — Distribution Strategy Matrix (Ch 33, 34)

Evaluate the optimal distribution path based on genre and volume:

| Distribution Architecture | Best Fit When | Advantages | Trade-Offs |
| :--- | :--- | :--- | :--- |
| **KDP Select (Amazon Exclusive)** | High-volume series (Romance, LitRPG, Sci-Fi, Thrillers) | Kindle Unlimited page-read royalties, Countdown deals | Locked to Amazon; cannot sell anywhere else |
| **Going Wide (Multi-Retailer)** | Standalone literary fiction, international audience, direct sales | Sells on Apple, B&N, Kobo, OverDrive library networks | Requires individual platform management or aggregators (Draft2Digital) |
