---
name: Radio Theatre Sound Design & Scoring (Stage 2)
description: Process for enriching Stage 1 Speech XML with cinematic sound design, catalog taxonomy awareness, persistent sonic continuity ledgers (soundscape_inventory.yaml), mastering volume standards, and quality pacing passes.
---

# Skill: Radio Theatre Sound Design & Scoring (Stage 2)

## Purpose
This skill defines the second stage of dramatic audio production. It takes the Stage 1 `book/audiobook.audio.xml` and enriches it with cinematic sound design XML—environmental ambiance loops, musical score beds, and timed Foley sound effects—registering sound cue references in `book/audio_assets.xml` and the continuity ledger `book/soundscape_inventory.yaml`.

> **XML-Only Scope:** This skill authors and validates sound-design XML cues only. Open the workspace in **AI Audio Studio** to download catalog assets, synthesize custom SFX/music, and render mixed audio.

---

## 🔒 Golden Rules of Radio Theatre Directing

> [!IMPORTANT]
> **Rule 1: 100% Verbatim Text Integrity (Zero Alteration)**:
> Stage 2 must **NEVER** edit, rewrite, paraphrase, summarize, omit, or alter any word of the author's dialogue or narration.
> - The text content inside `<speech>...</speech>` tags must remain **100% verbatim** as written in the chapter.
> - Sound design is added **strictly** by interleaving `<ambience>`, `<music>`, `<sfx>`, and `<pause>` elements around the untouched `<speech>` blocks.

> [!IMPORTANT]
> **Rule 2: Sonic Continuity Across Scenes & Chapters**:
> Recurring story locations and character themes must remain acoustically consistent across chapters. Always check `books/book-XX/book/soundscape_inventory.yaml` before assigning new audio cues to ensure established soundscapes are reused.

---

## 🎚️ Master Volume Calibration & Decibel Standards

> [!CAUTION]
> **Never Mix Background Music or Ambience at Full Volume (0dB)**:
> Setting BGM or Ambience to `0dB` causes severe frequency masking, drowns out speech consonants, and fatigues listener ears. Adhere strictly to the mastering decibel standards below:

| Audio Layer | Target Level Range | Baseline Default | Mixing Role & Safety Guidelines |
| :--- | :---: | :---: | :--- |
| **Spoken Dialogue** (`<speech>`) | `0dB` | **`0dB`** | Primary narrative anchor. Crisp and intelligible. Master ducking automatically attenuates background layers. |
| **Ambient Loops** (`<ambience>`) | `-18dB` to `-26dB` | **`-22dB`** | Sits underneath dialogue. Quiet room tone is `-24dB` to `-28dB`; storms/traffic are `-18dB` to `-20dB`. Never louder than `-16dB`. |
| **Background Music** (`<music>`) | `-16dB` to `-24dB` | **`-20dB`** | Emotional support. Quiet reflective guitar is `-22dB` to `-24dB`; dramatic climax swells are `-16dB` to `-18dB`. Never louder than `-14dB` during dialogue. |
| **Subtle Foley SFX** (`<sfx>`) | `-6dB` to `-12dB` | **`-8dB`** | Tactile interactions: page turns, glass clinks, footsteps, keys, cloth rustles. |
| **Action & Impact SFX** (`<sfx>`) | `0dB` to `-6dB` | **`-2dB`** | High-impact events: gunshots, explosions, thunderclaps, heavy door slams. |
| **Speech Ducking Drop** | `-6dB` to `-8dB` | **`-6dB`** | Automatic attenuation applied to Ambience + Music during active speech delivery (`attack="0.15s"`, `release="0.6s"`). |

---

## 🎭 The 8 Core Principles of Radio Theatre Directing

1. **The Figure-and-Ground Hierarchy**: Spoken dialogue is the *Figure* (front and center at `0dB`). Environmental ambience is the *Ground* (underneath at `-18dB` to `-26dB`). Music provides emotional resonance, and Foley punctuation grounds physical reality.
2. **The Three Planes of Acoustic Depth**:
   - *Foreground (Close-up / Intimate)*: Whispered confidences, dry acoustic space, breathy vocal fry.
   - *Midground (Conversational)*: Normal dialogue blocking across a room or table.
   - *Background (Distant Perspective)*: Distant sirens (`gain="-6dB"`), church bells echoing across a valley, muffled rain against a window.
3. **Specificity Over Clutter (Acoustic Landmarks)**: Use 2–3 precise sonic landmarks (e.g. ticking clock + rain on glass + floorboard creak) rather than a continuous wall of sound.
4. **Strategic Music Dynamics & Negative Space**: Music should enter at dramatic shifts and bridge scene changes. Use sudden music drop-outs for electric shocks, and embrace dramatic silence (`<pause>`).
5. **100% Verbatim Script Integrity**: Never alter the author's prose.
6. **Sonic Continuity Ledgers**: Track and reuse location soundscapes and character leitmotifs in `soundscape_inventory.yaml`.
7. **Immediate 0.0s Atmosphere Immersion**: Start the soundscape at `0.0s` before or with the chapter title announcement.
8. **Mandatory Chapter & Scene Tail Fade-Out**: Clean decay to complete silence before every chapter close.

---

## 📚 Open-Source Catalog Taxonomy Reference

AI Audio Studio indexes three extensive open-source libraries in `audio/catalogs/`:

### A. Environmental Ambiance Loops (75 Tracks / 14 Categories)
* **`mood`** (10 tracks): `mood_subtle_dread`, `mood_suspenseful_night`, `mood_melancholy_rain`, `mood_building_suspense`, `mood_fear_panic_pulse`, `mood_eldritch_dread`, `mood_haunted_stillness`, `mood_looming_presence`, `mood_stealth_infiltration`, `mood_bleak_aftermath`.
* **`urban`** (5 tracks): `urban_rainy_coffeehouse`, `urban_night_drive_car_rain`, `urban_speakeasy_jazz_lounge`, `urban_subway_car_commute`, `urban_paris_rooftop_dusk`.
* **`nature`** (5 tracks): `nature_heavy_thunderstorm`, `nature_gentle_summer_rain`, `nature_ocean_waves_cliffs`, `nature_mountain_babbling_brook`, `nature_howling_winter_blizzard`.
* **`interior`** (5 tracks): `interior_fantasy_tavern_hearth`, `interior_mountain_cabin_hearth`, `interior_grand_cathedral_library`, `interior_wizard_arcane_study`, `interior_castle_throne_room`.
* **`sci-fi-horror`** (5 tracks): `scifi_deep_space_freighter`, `scifi_cyberpunk_neon_alley`, `scifi_orbital_hydroponics_dome`, `horror_haunted_victorian_attic`, `horror_damp_stone_catacombs`.
* **`cinematic`** (5 tracks): `cinematic_dark_tension_drone`, `cinematic_noir_detective_office`, `cinematic_western_ghost_town`, `cinematic_egyptian_tomb_mystery`, `cinematic_ethereal_astral_plane`.
* **`biological`** (5 tracks): `bio_slow_heavy_heartbeat`, `bio_racing_panic_pulse`, `bio_ragged_heavy_breathing`, `bio_muffled_underwater_pulse`, `bio_deep_meditative_breath`.
* **`mechanical`** (5 tracks): `mech_steam_locomotive`, `mech_diesel_truck_idle`, `mech_vintage_car_highway`, `mech_industrial_clockwork`, `mech_factory_assembly_line`.
* **`meditative`, `ancient-war`, `modern-war`, `school`, `club`, `forum`**.

### B. Narrative Music Score Beds (131 Tracks / 20 Genres)
* **Cinematic**: Climax trailers, abyssal descent, titan awakens, temporal paradox, final reckoning.
* **Noir & Mystery**: Smoky detective brass, investigative pizzicato, midnight rain alleyways.
* **Cozy & Drama**: Central Park autumn, fireside conversations, library rain, bedtime lullabies.
* **Fantasy**: Elven sanctuary, dwarven deep forge, necromancer spire, whispering forest.
* **Sci-Fi**: Orbital drifting, neon rain on sector 4, android dream state, deep quantum pad.
* **Horror**: Subterranean dread, haunted music boxes, cellar scratching, eldritch pulse.
* **Historical & Period**: Victorian ballroom waltz, caravan through Palmyra, galleon voyages.
* **Adventure, Documentary, Hypnosis, Country, Hip-Hop, EDM, Afrobeats, Latin, Phonk, Reggae, K-Pop**.

### C. Sound Effects & Foley (813 Items)
* **Tactile Foley**: Footsteps, doors, creaks, metal gates, latches, gun cocks, glass clinks, coins, paper rustles, keys, zippers, clicks.
* **Atmospheric SFX**: Distant sirens, thunderclaps, dog barks, lightning strikes, ship horns, explosions.

---

## 🛠️ Step-by-Step Production Workflow

### Step 0 — Consult the Sonic Continuity Ledger & Catalog Taxonomy

1. **Inspect or Initialize `book/soundscape_inventory.yaml`**:
   - If it does not yet exist, stub it out from `outline.md` settings:
     ```bash
     python scripts/audio_xml.py generate books/book-01 --init-soundscape
     ```
   - Check if the chapter's locations or character leitmotifs are already registered so recurring scenes reuse identical `ref` IDs.
2. **Choose Sound Cue IDs from the Catalog Taxonomy Above**:
   - Pick descriptive cue IDs from the open-source catalog taxonomy above (or propose new descriptive IDs to generate/fetch later inside **AI Audio Studio**).

---

### Step 1 — Scene Emotional & Atmospheric Beat Breakdown

For every scene in the chapter:
1. **Physical Setting**: Look up in `soundscape_inventory.yaml` to find the established ambiance loop (or select from catalog).
2. **Dramatic & Emotional Arc**: Identify whether the mood calls for quiet contemplation, rising suspense, or action. Select or reuse a musical leitmotif.
3. **Action & Foley Timing**: Scan the narration for physical verbs (e.g. `turned the lock`, `poured the tea`, `cocked the revolver`) to score with timed `<sfx>`.

---

### Step 2 — Establish Chapter-Start Sonic Atmosphere (0.0s Entry)

At the beginning of each `<chapter>`, insert ambient background loops and opening music cues **before** or simultaneously with the narrator introduction:

```xml
<chapter number="1" title="The Lift">
  <!-- Immediate 0.0s Soundscape Entry -->
  <ambience action="start" ref="urban_rainy_coffeehouse" volume="-22dB" fade_in="2.0s" fade_out="2.0s" />
  <music action="start" ref="speakeasy_jazz_lounge" volume="-20dB" fade_in="1.5s" loop="true" />

  <speech speaker="narrator" style="formal" instruct="Clear authoritative chapter title announcement.">
    Chapter 1. "The Lift"
  </speech>
  <pause duration="1.2s"/>
```

---

### Step 3 — Multi-Track Directing & Foley Timing (100% Verbatim)

1. **Environmental Crossfades**:
   - When characters change rooms or locations, crossfade ambient loops:
     ```xml
     <!-- Exiting coffee shop to the windy riverfront -->
     <ambience action="start" ref="wind_river" volume="-18dB" fade_in="2.0s" />
     <ambience action="stop" ref="urban_rainy_coffeehouse" fade_out="2.0s" />
     ```
2. **Strategic Music Cues & Drop-Outs**:
   - Punctuate dramatic reveals by stopping music abruptly:
     ```xml
     <music action="stop" ref="speakeasy_jazz_lounge" fade_out="0.5s" />
     <sfx ref="gun_cock" offset="0.1s" gain="-2dB" />
     ```
3. **Mandatory Tactile Foley & Environmental SFX Scoring**:
   - **MANDATORY**: Scan every scene for physical action verbs (e.g. footsteps, door openings/closings, glass/mug clinks, key turns, paper rustles, phone rings/chimes, metallic latch clicks).
   - Insert corresponding `<sfx>` tags immediately adjacent to the action narration with precise timing offsets (`offset="0.1s"` to `0.4s`) and gain calibrations (`gain="-2dB"` to `-8dB`).
   - Every radio theatre production XML MUST contain active `<sfx>` elements grounding the physical reality of the scene.
     ```xml
     <speech speaker="narrator">
       He pulled the heavy brass bolt back with both hands.
     </speech>
     <sfx ref="metal_latch" offset="0.2s" gain="-4dB" />
     ```

---

### Step 4 — Mandatory Chapter & Scene End Fade-Out

At the end of every chapter, explicitly fade all active musical cues and ambient loops to complete silence:

```xml
  <!-- Final dialogue / closing narration -->
  <speech speaker="narrator">
    She turned the key and never looked back.
  </speech>

  <!-- Clean Fade-Out of All Audio Tracks -->
  <music action="stop" ref="speakeasy_jazz_lounge" fade_out="3.0s" />
  <ambience action="stop" ref="wind_river" fade_out="2.5s" />
  <pause duration="1.5s" />
</chapter>
```

---

### Step 5 — Validate & Fix XML Parsing, dB Calibration & Verbatim Integrity

Run the pure-Python validator with `--fix` (auto-repairing unescaped `&` and verifying both `audiobook.audio.xml` and `audio_assets.xml` parse cleanly), resolve any remaining XML or dB errors, and verify 100% verbatim integrity before opening AI Audio Studio:

```bash
python scripts/audio_xml.py validate books/book-01/book/audiobook.audio.xml --fix
python scripts/audio_xml.py verify-verbatim books/book-01/chapters/chapter-01.md books/book-01/book/audiobook.audio.xml --chapter 1
```

*(When you open this workspace in **AI Audio Studio**, Studio will automatically resolve/download catalog cues or let you generate custom ambience, music, and Foley assets.)*

---

### Step 6 — Update Sonic Continuity Ledger (`soundscape_inventory.yaml`)

Update `books/book-XX/book/soundscape_inventory.yaml` with any new location mappings, leitmotifs, or chapter cue histories:

```yaml
# soundscape_inventory.yaml — Radio Theatre Sonic Continuity Ledger
novel_title: "The Silent Orbit"
book_dir: "books/book-01"

locations:
  - name: "Erica's Apartment"
    ambience_ref: "urban_rainy_coffeehouse"
    category: "urban"
    default_volume: "-22dB"
    description: "Quiet interior with muffled city rain outside window"
  - name: "Riverfront Docks"
    ambience_ref: "wind_river"
    category: "nature"
    default_volume: "-18dB"
    description: "Cold gusty shoreline wind and water lapping against pylons"

leitmotifs:
  - theme: "Noir Investigation"
    music_ref: "speakeasy_jazz_lounge"
    genre: "noir"
    default_volume: "-20dB"
    description: "Muted detective brass and rainy city bass"

chapter_history:
  - chapter: 1
    title: "The Lift"
    soundscape_entry: "urban_rainy_coffeehouse"
    ambiences_used: ["urban_rainy_coffeehouse", "wind_river"]
    music_used: ["speakeasy_jazz_lounge"]
    sfx_used: ["metal_latch"]
```

---

## 🎧 Step 7 — Radio Theatre Master Quality Pass

Before compiling, run the pre-flight inspection checklist:

- [ ] **100% Verbatim Check**: Spoken words in `<speech>` exactly match the manuscript text with zero rewriting or omission.
- [ ] **Volume Calibration**: Ambience is at `-18dB` to `-26dB`, BGM at `-16dB` to `-24dB`, SFX at `-2dB` to `-10dB`. No background track exceeds `-14dB`.
- [ ] **Chapter-Start Immediacy**: Atmosphere enters at `0.0s` before the narrator title announcement.
- [ ] **SFX Density & Foley Pacing**: Sound effects punctuate specific physical actions with timing offsets (`0.2s`–`0.4s`) without cluttering dialogue.
- [ ] **Sonic Continuity**: Recurring locations reuse established ambiance loops from `soundscape_inventory.yaml`.
- [ ] **Clean Chapter Fade-Out**: All music and ambient tracks are stopped with `fade_out="2.5s"` to `3.0s` followed by `<pause duration="1.5s"/>`.
- [ ] **Validation & Verbatim Passed**: `python scripts/audio_xml.py validate` and `verify-verbatim` report zero errors.

Save the completed production file to `book/audiobook.audio.xml` and open the workspace in **AI Audio Studio** to fetch/generate audio assets and render the multi-track mix.

