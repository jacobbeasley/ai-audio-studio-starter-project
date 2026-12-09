---
name: Cover Design & Visual Art Direction
description: Create image-tool-agnostic book cover concepts, character/setting visual sheets, typography briefs, and cover/cover.png specs.
---

# Skill: Cover Design & Visual Art Direction

## Purpose
This skill guides extracting visual anchors from `series-bible.md` and `outline.md`, maintaining character and setting visual consistency across any image generator (Midjourney, Flux, Ideogram, DALL-E, Imagen, Nano Banana, Photoshop, Canva, or local diffusion tools), and assembling a print- and eBook-ready cover at `books/book-[N]/cover/cover.png`.

---

## Step 1 — Extract Book Visual Anchors

Read `series-bible.md` (if present, for canonical character appearance and world aesthetics) and `books/book-[N]/outline.md`, then extract:
1. **Genre & Mood:** Palette temperature and lighting style (e.g., cold rain-slicked slate blue vs. warm candlelit amber).
2. **Protagonist Visual Signature:** Exact immutable physical markers (age, build, scars, eye color, hair, signature clothing, worn accessories).
3. **Primary Key Location:** Architectural style, weather, time of day, and depth cues.
4. **Symbolic Object:** Recurring thematic prop (e.g., tarnished compass, crimson ledger, cracked watch) for minimalist or symbolic covers.

---

## Step 2 — Build a Reusable Visual Identity Sheet

To keep faces, wardrobe, and atmosphere consistent across cover concepts and marketing art in any image-generation tool:

1. **Canonical Prompt Anchor Block:** Write a fixed 2–3 sentence visual anchor paragraph describing the character's permanent traits and wardrobe, and reuse it verbatim across every prompt.
2. **Reference Image Workflow:** Generate one clean portrait/costume reference sheet first, then supply it as a character/style reference in your preferred image generator.
3. **Art-Direction Guardrails (Negative Constraints):** Explicitly steer away from generic glossy AI look (`plastic skin, generic neon glow, cluttered background, illegible garbled text, extra limbs, low-contrast thumbnail`).
4. **Leave Safe Typography Zones:** Reserve clean low-detail negative space in the upper third (title) and lower fifth (author name) so typography stays legible at small retail thumbnail sizes.

---

## Step 3 — Draft 3–5 Distinct Cover Concepts

Draft complete, ready-to-paste image briefs covering distinct visual angles and save notes to `books/book-[N]/cover/cover-brief.md` (and generated drafts in `books/book-[N]/cover/variations/`):

- **Concept A (Character-Focused):** Dramatic portrait or silhouette emphasizing the protagonist's emotional state or signature prop.
- **Concept B (Atmospheric Setting):** Wide environmental composition establishing scale, mood, and world texture.
- **Concept C (Symbolic Minimalism):** High-contrast graphic focal object with generous negative space and strong thumbnail readability.

---

## Step 4 — Typography & Thumbnail Legibility Check

1. **Font Pairing:** Match genre conventions (classic Serif for literary/historical; crisp Sans-Serif or Display for sci-fi/thriller; hand-crafted serif/script accents for fantasy/romance).
2. **Thumbnail Test:** Shrink the cover to ~150px wide — confirm the title, focal silhouette, and genre tone read instantly.
3. **Hierarchy:** Title largest, author name balanced at bottom or top, optional subtitle/series tagline clearly secondary.

---

## Step 5 — Final Export Specifications

Save the finished cover image to **`books/book-[N]/cover/cover.png`** (automatically picked up by **AI Audio Studio** and embedded by `python scripts/build_manuscript.py --format epub`):
- **eBook Cover (KDP / Wide / EPUB):** 1600 × 2560 px (1:1.6 aspect ratio), RGB PNG/JPEG.
- **Audiobook Square Cover (ACX / M4B):** Optional 3000 × 3000 px square crop (`books/book-[N]/cover/audiobook_cover.png`).
- **Print Paperback Wrap:** 300 DPI CMYK/RGB full wrap (front + spine + back) calculated from final trim size and page count.
