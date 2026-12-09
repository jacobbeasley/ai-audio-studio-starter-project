#!/usr/bin/env python3
"""
scripts/audio_xml.py — Zero-dependency Audiobook & Radio Theatre XML stubber, validator & verbatim checker.

XML-ONLY TOOL: This script prepares, stubs, and validates Dramatic Audio XML files
(`book/audio_assets.xml`, `book/audiobook.audio.xml`, and optional `book/soundscape_inventory.yaml`)
for use with `.agents/skills/audiobook-generation/`. It does NOT synthesize audio —
open the workspace in **AI Audio Studio** to audition voices, render TTS/SFX/music, and master MP3/M4B files.

Subcommands:
    generate         Stub out `book/audio_assets.xml` + `book/audiobook.audio.xml` from manuscript chapters
    validate         Check XML syntax, cast registration, mastering dB safety, and estimated runtime
    verify-verbatim  Verify 100% word-for-word verbatim integrity between chapter markdown and XML speech

Usage:
    python scripts/audio_xml.py generate books/book-01
    python scripts/audio_xml.py generate books/book-01 --mark-unmatched --init-soundscape
    python scripts/audio_xml.py validate books/book-01/book/audiobook.audio.xml
    python scripts/audio_xml.py verify-verbatim books/book-01/chapters/chapter-01.md books/book-01/book/audiobook.audio.xml --chapter 1
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from xml.sax.saxutils import escape as xml_escape

if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

SCENE_BREAK_RE = re.compile(r"^\s*(?:---|\*\*\*|___|(?:\*\s*){3,})\s*$")
PUNCT_RE = re.compile(r"[^\w\s]")


# ── Helpers: Outline, Cast & Settings Extraction ──────────────────────────────

def _slugify_voice_id(name: str) -> str:
    clean = re.sub(r"[^a-z0-9]+", "_", name.lower().strip()).strip("_")
    return clean or "character"


def _parse_outline_meta(outline_path: Path) -> Dict[str, str]:
    meta: Dict[str, str] = {}
    if not outline_path.is_file():
        return meta
    text = outline_path.read_text(encoding="utf-8", errors="replace")
    for m in re.finditer(r"^([A-Z][A-Z0-9_]{2,})\s*:\s*(.+)$", text, re.MULTILINE):
        meta.setdefault(m.group(1).strip(), m.group(2).strip())
    if "NAME" not in meta:
        m_h1 = re.search(r"^#\s*Outline:\s*\*?(.+?)\*?\s*$", text, re.MULTILINE)
        if m_h1:
            meta["NAME"] = m_h1.group(1).strip()
    if "AUTHOR" not in meta:
        m_auth = re.search(r"^\*\*Author:\*\*\s*(.+?)\s*$", text, re.MULTILINE)
        if m_auth:
            meta["AUTHOR"] = m_auth.group(1).strip()
    return meta


def _extract_cast_from_markdown(md_path: Path) -> List[Tuple[str, str]]:
    """Extracts (voice_id, display_name) pairs from outline.md or series-bible.md character sections."""
    if not md_path.is_file():
        return []
    text = md_path.read_text(encoding="utf-8", errors="replace")
    found: Dict[str, str] = {}
    in_chars = False
    skip_labels = {
        "core cast", "supporting cast", "new characters", "pov character", "narrator",
        "role", "age", "ghost", "lie", "want", "need", "protagonist", "antagonist",
        "setting", "tone", "physical description", "emotional starting state",
        "flaw tested", "faith", "gift",
    }

    def _register(raw_name: str) -> None:
        name = re.sub(r"\s*\((?:age\s*)?\d+\)", "", raw_name, flags=re.IGNORECASE).strip().rstrip("*:-—")
        for prefix in ("POV Character", "Supporting Cast", "Core Cast", "New Character"):
            if name.lower().startswith(prefix.lower()):
                name = re.sub(r"^" + re.escape(prefix) + r"\s*[-—:]\s*", "", name, flags=re.IGNORECASE).strip()
        if not name or name.lower() in skip_labels:
            return
        first_tok = name.split()[0]
        vid = _slugify_voice_id(first_tok if len(first_tok) >= 3 else name)
        found.setdefault(vid, name)

    for line in text.splitlines():
        s = line.strip()
        if re.match(r"^##\s+", s):
            in_chars = bool(re.search(r"character|cast", s, re.IGNORECASE))
            continue
        if not in_chars:
            continue
        # Canonical BookService bold block: `**POV Character — Elena Vance (age 28)**`, `**Supporting Cast — Marcus Hale:** ...`, `**Elena Vance** — Age 28.`
        m_bold = re.match(r"^\*\*([^*]+?)\*\*(?:\s|$)", s)
        if m_bold:
            _register(m_bold.group(1))
            continue
        # Legacy `### Elena Vance (Age 28)`
        m_h3 = re.match(r"^###\s+\*{0,2}([^(\*\n—–:\-]+)", s)
        if m_h3:
            _register(m_h3.group(1))
            continue
        # Legacy `- **Elena Vance:** ...`
        m_bul = re.match(r"^[-*]\s+\*\*([^*:(\n]+?):?\*\*", s)
        if m_bul:
            cand = m_bul.group(1).strip().rstrip(":")
            if not re.match(r"^(?:what|how)\s+(?:she|he|they)\b", cand, re.IGNORECASE):
                _register(cand)

    return list(found.items())


def _extract_settings_from_outline(outline_path: Path) -> List[str]:
    """Extracts setting names from `## Settings` in outline.md (canonical **Name** and legacy ### Name)."""
    if not outline_path.is_file():
        return []
    text = outline_path.read_text(encoding="utf-8", errors="replace")
    locations: List[str] = []
    in_settings = False
    for line in text.splitlines():
        s = line.strip()
        if re.match(r"^##\s+", s):
            in_settings = bool(re.search(r"setting|location|world", s, re.IGNORECASE))
            continue
        if not in_settings:
            continue
        m_bold = re.match(r"^\*\*([^*:\n]+?)\*\*\s*$", s)
        if m_bold:
            loc = m_bold.group(1).strip()
            if loc:
                locations.append(loc)
            continue
        m_h3 = re.match(r"^###\s+\*{0,2}([^(\*\n—–:]+)", s)
        if m_h3:
            loc = m_h3.group(1).strip().rstrip("*:")
            if loc:
                locations.append(loc)
        else:
            m_bul = re.match(r"^[-*]\s+\*\*([^*:\n]+?):?\*\*", s)
            if m_bul:
                loc = m_bul.group(1).strip().rstrip(":")
                if loc and loc.lower() not in {"tone", "register", "emotional register", "atmosphere"}:
                    locations.append(loc)
    return locations


def _load_existing_voice_ids(assets_path: Path) -> Dict[str, str]:
    """Returns {voice_id: display_name} from an existing audio_assets.xml."""
    voices: Dict[str, str] = {}
    if not assets_path.is_file():
        return voices
    try:
        tree = ET.parse(str(assets_path))
        for v in tree.getroot().findall(".//voice"):
            vid = (v.get("id") or "").strip().lower()
            if vid:
                voices[vid] = (v.get("name") or vid.title()).strip()
    except ET.ParseError:
        pass
    return voices


# ── audio_assets.xml Stubbing & Non-Destructive Sync ──────────────────────────

def _voice_stub_element(vid: str, display_name: str) -> ET.Element:
    v_el = ET.Element("voice", attrib={"id": vid, "name": display_name, "speed": "1.0", "pitch": "0"})
    inst = ET.SubElement(v_el, "instruct")
    if vid == "narrator":
        inst.text = "Observant, warm, measured literary fiction narrator with clear cadence and neutral accent."
        ET.SubElement(v_el, "style", attrib={"name": "default", "speed": "1.0", "pitch": "0", "instruct": "Clear, measured pacing and grounded reflective delivery."})
        ET.SubElement(v_el, "style", attrib={"name": "formal", "speed": "1.0", "pitch": "0", "instruct": "Authoritative, crisp chapter title and structural announcement."})
    else:
        inst.text = f"TODO: Define 5-dimension base voice profile for {display_name} (gender, age, accent, vocal register, articulation)."
        ET.SubElement(v_el, "style", attrib={"name": "default", "speed": "1.0", "pitch": "0", "instruct": "Natural conversational baseline pacing."})
    return v_el


def ensure_audio_assets_xml(
    assets_path: Path,
    discovered_cast: List[Tuple[str, str]],
    sync_existing: bool = True,
    force: bool = False,
) -> Tuple[Path, List[str]]:
    """
    Creates `book/audio_assets.xml` if missing (or when `force=True`), or
    non-destructively appends missing `<voice>` stubs when `sync_existing=True`.
    Returns (assets_path, newly_added_voice_ids).
    """
    assets_path.parent.mkdir(parents=True, exist_ok=True)
    added: List[str] = []

    if assets_path.is_file() and not force:
        if not sync_existing:
            return assets_path, added
        tree = ET.parse(str(assets_path))
        root = tree.getroot()
        voices_el = root.find("voices")
        if voices_el is None:
            voices_el = ET.SubElement(root, "voices", attrib={"base_dir": "voices"})
        existing_ids = {
            (v.get("id") or "").strip().lower()
            for v in voices_el.findall("voice")
        }
        desired = [("narrator", "Narrator")] + discovered_cast
        for vid, name in desired:
            vid_low = vid.strip().lower()
            if vid_low and vid_low not in existing_ids:
                voices_el.append(_voice_stub_element(vid_low, name))
                existing_ids.add(vid_low)
                added.append(vid_low)
        if added:
            ET.indent(tree, space="  ")
            tree.write(str(assets_path), encoding="utf-8", xml_declaration=True)
        return assets_path, added

    # Create fresh audio_assets.xml matching AI Audio Studio schema
    root = ET.Element("audio-assets", attrib={"id": "book-assets"})
    voices_el = ET.SubElement(root, "voices", attrib={"base_dir": "voices"})
    seen: set[str] = set()
    for vid, name in [("narrator", "Narrator")] + discovered_cast:
        vid_low = vid.strip().lower()
        if vid_low and vid_low not in seen:
            voices_el.append(_voice_stub_element(vid_low, name))
            seen.add(vid_low)
            added.append(vid_low)

    ET.SubElement(root, "ambiences", attrib={"base_dir": "ambience"})
    ET.SubElement(root, "musics", attrib={"base_dir": "music"})
    ET.SubElement(root, "sfxes", attrib={"base_dir": "sfx"})
    ET.SubElement(
        root,
        "master-mix",
        attrib={
            "speech_duck_db": "-6dB",
            "speech_duck_attack": "0.15s",
            "speech_duck_release": "0.60s",
            "master_sample_rate": "24000",
        },
    )

    tree = ET.ElementTree(root)
    ET.indent(tree, space="  ")
    tree.write(str(assets_path), encoding="utf-8", xml_declaration=True)
    return assets_path, added


def ensure_soundscape_inventory(
    yaml_path: Path,
    book_dir: Path,
    book_title: str,
    locations: List[str],
    force: bool = False,
) -> bool:
    """Stubs out `book/soundscape_inventory.yaml` for Stage 2 sonic continuity if absent."""
    if yaml_path.is_file() and not force:
        return False
    lines = [
        "# soundscape_inventory.yaml — Radio Theatre Sonic Continuity Ledger",
        f'novel_title: "{book_title}"',
        f'book_dir: "books/{book_dir.name}"',
        "",
        "locations:",
    ]
    if locations:
        for loc in locations:
            lines.extend(
                [
                    f'  - name: "{loc}"',
                    '    ambience_ref: "TODO_AMBIENCE_ID"',
                    '    default_volume: "-22dB"',
                    '    description: "TODO: Ambient room tone or environmental loop"',
                ]
            )
    else:
        lines.extend(
            [
                '  - name: "Primary Setting"',
                '    ambience_ref: "TODO_AMBIENCE_ID"',
                '    default_volume: "-22dB"',
                '    description: "TODO: Ambient room tone or environmental loop"',
            ]
        )
    lines.extend(
        [
            "",
            "leitmotifs:",
            '  - theme: "Main Theme"',
            '    music_ref: "TODO_MUSIC_ID"',
            '    default_volume: "-20dB"',
            '    description: "TODO: Opening / closing emotional score bed"',
            "",
            "chapter_history: []",
            "",
        ]
    )
    yaml_path.parent.mkdir(parents=True, exist_ok=True)
    yaml_path.write_text("\n".join(lines), encoding="utf-8")
    return True


# ── Prose Segmentation (Mirrors BookService.segment_prose) ────────────────────

def _match_speaker_in_tag(tag_text: str, known_voices: Dict[str, str]) -> Optional[str]:
    """Matches a known character voice ID or display name inside an adjacent dialogue tag."""
    for vid, name in known_voices.items():
        if vid == "narrator":
            continue
        # Match full name, first name, or voice ID
        candidates = {vid, name}
        if " " in name:
            candidates.add(name.split()[0])
        for cand in candidates:
            if len(cand) >= 2 and re.search(r"\b" + re.escape(cand) + r"\b", tag_text, re.IGNORECASE):
                return vid
    return None


def segment_chapter_prose(
    chapter_text: str,
    known_voices: Dict[str, str],
    unmatched_speaker: str = "narrator",
) -> Tuple[str, List[Dict[str, Any]]]:
    """
    Splits chapter markdown into verbatim speech & pause events, mirroring
    AI Audio Studio's `BookService.segment_prose()` while preserving 100% of prose words.
    Returns (chapter_title, events).
    """
    chapter_title = ""
    events: List[Dict[str, Any]] = []
    paragraphs: List[str] = []
    buf: List[str] = []

    for line in chapter_text.splitlines():
        s = line.strip()
        if not s:
            if buf:
                paragraphs.append(" ".join(buf))
                buf = []
            continue
        if re.match(r"^#{1,3}\s+", s):
            if buf:
                paragraphs.append(" ".join(buf))
                buf = []
            heading = re.sub(r"^#{1,3}\s+", "", s).strip()
            if not chapter_title:
                chapter_title = re.sub(r"^Chapter\s+\d+\s*[:—–\-]?\s*", "", heading, flags=re.IGNORECASE).strip() or heading
            continue
        if SCENE_BREAK_RE.match(s):
            if buf:
                paragraphs.append(" ".join(buf))
                buf = []
            paragraphs.append("__SCENE_BREAK__")
            continue
        buf.append(s)
    if buf:
        paragraphs.append(" ".join(buf))

    for p_idx, para in enumerate(paragraphs):
        if para == "__SCENE_BREAK__":
            events.append({"type": "pause", "duration": "1.8s"})
            continue

        # Split on straight or curly double-quoted dialogue spans
        parts = re.split(r'([“"][^”"\n]+[”"])', para)
        for i, raw_part in enumerate(parts):
            raw = raw_part.strip()
            if not raw:
                continue
            is_quote = len(raw) > 1 and raw[0] in ('"', "“") and raw[-1] in ('"', "”")
            if is_quote:
                speaker: Optional[str] = None
                if i + 1 < len(parts):
                    speaker = _match_speaker_in_tag(parts[i + 1], known_voices)
                if not speaker and i > 0:
                    speaker = _match_speaker_in_tag(parts[i - 1], known_voices)
                events.append(
                    {
                        "type": "speech",
                        "speaker": speaker or unmatched_speaker,
                        "text": raw,
                        "is_quote": True,
                    }
                )
            else:
                events.append(
                    {
                        "type": "speech",
                        "speaker": "narrator",
                        "text": raw,
                        "is_quote": False,
                    }
                )

        # Breathing pause between paragraphs (unless next item is already a scene break)
        if p_idx + 1 < len(paragraphs) and paragraphs[p_idx + 1] != "__SCENE_BREAK__":
            events.append({"type": "pause", "duration": "0.5s"})

    return chapter_title, events


def render_audiobook_xml(
    title: str,
    author: str,
    chapter_blocks: List[Tuple[int, str, List[Dict[str, Any]]]],
    assets_rel: str = "audio_assets.xml",
    include_frontmatter: bool = True,
) -> str:
    esc_title = xml_escape(title, {'"': "&quot;"})
    esc_author = xml_escape(author, {'"': "&quot;"})
    lines: List[str] = [
        '<?xml version="1.0" encoding="utf-8"?>',
        f'<audiobook title="{esc_title}" author="{esc_author}" assets="{xml_escape(assets_rel)}">',
    ]

    if include_frontmatter:
        lines.extend(
            [
                "  <frontmatter>",
                f'    <speech speaker="narrator" style="formal">{xml_escape(title)}. Written by {xml_escape(author)}.</speech>',
                '    <pause duration="2.0s" />',
                "  </frontmatter>",
            ]
        )

    for ch_num, ch_title, events in chapter_blocks:
        display_ch_title = ch_title or f"Chapter {ch_num}"
        esc_ch_title = xml_escape(display_ch_title, {'"': "&quot;"})
        lines.append(f'  <chapter number="{ch_num}" title="{esc_ch_title}">')
        announcement = (
            display_ch_title
            if display_ch_title.lower().startswith(f"chapter {ch_num}")
            else f"Chapter {ch_num}. {display_ch_title}"
        )
        lines.append(f'    <speech speaker="narrator" style="formal">{xml_escape(announcement)}</speech>')
        lines.append('    <pause duration="1.2s" />')
        for ev in events:
            if ev["type"] == "pause":
                lines.append(f'    <pause duration="{ev["duration"]}" />')
            else:
                sp = xml_escape(ev["speaker"], {'"': "&quot;"})
                lines.append(f'    <speech speaker="{sp}">{xml_escape(ev["text"])}</speech>')
        lines.append('    <pause duration="1.5s" />')
        lines.append("  </chapter>")

    lines.append("</audiobook>\n")
    return "\n".join(lines)


# ── Verbatim Integrity Validator (Mirrors xml_conversion_service.py) ──────────

def normalize_tokens(text: str) -> List[str]:
    t = (
        text.replace("“", '"')
        .replace("”", '"')
        .replace("‘", "'")
        .replace("’", "'")
        .replace("—", " ")
        .replace("–", " ")
        .replace("…", " ")
    )
    return PUNCT_RE.sub(" ", t).lower().split()


def strip_markdown_structure(text: str) -> str:
    lines: List[str] = []
    for ln in (text or "").splitlines():
        s = ln.strip()
        if re.match(r"^#{1,3}\s*Chapter\b", s, re.IGNORECASE):
            continue
        if SCENE_BREAK_RE.match(s):
            continue
        lines.append(ln)
    return "\n".join(lines).strip()


def extract_speech_tokens_from_xml(
    xml_text: str,
    chapter_num: Optional[int] = None,
    chapter_title: str = "",
) -> List[str]:
    root = ET.fromstring(xml_text)
    target_nodes: List[ET.Element] = []

    if chapter_num is not None:
        ch_el = root.find(f".//chapter[@number='{chapter_num}']")
        if ch_el is None:
            raise ValueError(f"Chapter {chapter_num} not found in XML script.")
        target_nodes = [ch_el]
    else:
        chapters = root.findall(".//chapter")
        target_nodes = chapters if chapters else [root]

    speech_blocks: List[str] = []
    for node in target_nodes:
        for elem in node.iter():
            if elem.tag.lower() in ("speech", "speak", "narrator", "dialogue"):
                style = (elem.get("style") or "").strip().lower()
                txt = "".join(elem.itertext()).strip()
                if style == "formal" and chapter_num is not None and f"chapter {chapter_num}" in txt.lower():
                    continue
                if style == "formal" and chapter_num is None and re.match(r"^chapter\s+\d+\b", txt, re.IGNORECASE):
                    continue
                speech_blocks.append(txt)

    tokens = normalize_tokens(" ".join(speech_blocks))
    if chapter_num is not None and len(tokens) >= 2 and tokens[0] == "chapter" and tokens[1] == str(chapter_num):
        tokens = tokens[2:]
        if chapter_title:
            title_toks = normalize_tokens(chapter_title)
            if tokens[: len(title_toks)] == title_toks:
                tokens = tokens[len(title_toks) :]
    return tokens


def verify_verbatim(
    original_prose: str,
    xml_text: str,
    chapter_num: Optional[int] = None,
    chapter_title: str = "",
) -> Tuple[bool, str, List[str], int, int]:
    orig_tokens = normalize_tokens(strip_markdown_structure(original_prose))
    xml_tokens = extract_speech_tokens_from_xml(xml_text, chapter_num=chapter_num, chapter_title=chapter_title)

    if orig_tokens == xml_tokens:
        return True, f"100% Verbatim match ({len(orig_tokens)} words identical).", [], len(orig_tokens), len(xml_tokens)

    def _preview(toks: List[str]) -> str:
        if len(toks) <= 12:
            return " ".join(toks)
        return f"{' '.join(toks[:6])} ... {' '.join(toks[-6:])} ({len(toks)} words)"

    matcher = difflib.SequenceMatcher(None, orig_tokens, xml_tokens)
    discrepancies: List[str] = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "delete":
            discrepancies.append(f"Omission: Dropped '{_preview(orig_tokens[i1:i2])}' (words {i1 + 1}-{i2})")
        elif tag == "insert":
            discrepancies.append(f"Addition: Inserted '{_preview(xml_tokens[j1:j2])}' (words {j1 + 1}-{j2})")
        elif tag == "replace":
            discrepancies.append(
                f"Paraphrase: '{_preview(orig_tokens[i1:i2])}' altered to '{_preview(xml_tokens[j1:j2])}' (words {i1 + 1}-{i2})"
            )

    summary = (
        f"Verbatim Integrity Failure: {len(discrepancies)} discrepancy(ies). "
        f"Original={len(orig_tokens)} words; XML={len(xml_tokens)} words."
    )
    return False, summary, discrepancies, len(orig_tokens), len(xml_tokens)


# ── Pre-Flight XML & Mastering Validator ──────────────────────────────────────

def _parse_db(val: Optional[str]) -> Optional[float]:
    if not val:
        return None
    s = val.strip().lower()
    if s.endswith("db"):
        s = s[:-2].strip()
    try:
        return float(s)
    except ValueError:
        return None


def repair_xml_text(text: str) -> Tuple[str, int]:
    """Escapes bare `&` outside valid XML entities and strips XML-illegal control characters."""
    fixed, amp_count = re.subn(
        r"&(?!(?:amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);)",
        "&amp;",
        text,
    )
    fixed, ctrl_count = re.subn(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", fixed)
    return fixed, amp_count + ctrl_count


def _parse_xml_with_optional_fix(xml_path: Path, auto_fix: bool) -> Tuple[Optional[ET.Element], Optional[str], Optional[str]]:
    """
    Parses `xml_path`. When `auto_fix=True` and parsing fails, attempts safe XML escaping repair
    and writes back only if the repaired text parses cleanly.
    Returns (root_or_none, error_or_none, info_note_or_none).
    """
    try:
        return ET.parse(str(xml_path)).getroot(), None, None
    except ET.ParseError as exc:
        if not auto_fix:
            return None, f"Malformed XML in {xml_path.name}: {exc}", None
        raw = xml_path.read_text(encoding="utf-8", errors="replace")
        repaired, fix_count = repair_xml_text(raw)
        if fix_count == 0:
            return None, f"Malformed XML in {xml_path.name}: {exc} (no auto-fixable escaping issues found)", None
        try:
            root = ET.fromstring(repaired)
        except ET.ParseError as exc2:
            return (
                None,
                f"Malformed XML in {xml_path.name}: {exc2} (auto-fix escaped {fix_count} issue(s), manual fix still required)",
                None,
            )
        xml_path.write_text(repaired, encoding="utf-8")
        return root, None, f"Auto-fixed {fix_count} XML escaping issue(s) in {xml_path.name}."


def validate_audio_xml(script_path: Path, assets_path: Optional[Path] = None, auto_fix: bool = False) -> Dict[str, Any]:
    errors: List[str] = []
    warnings: List[str] = []
    info: List[str] = []

    if not script_path.is_file():
        return {"ok": False, "errors": [f"Script not found: {script_path}"], "warnings": [], "info": [], "stats": {}}

    root, parse_err, fix_note = _parse_xml_with_optional_fix(script_path, auto_fix=auto_fix)
    if fix_note:
        info.append(fix_note)
    if parse_err or root is None:
        return {"ok": False, "errors": [parse_err or "Malformed XML"], "warnings": [], "info": info, "stats": {}}

    # Locate audio_assets.xml
    resolved_assets = assets_path
    if resolved_assets is None:
        attr_assets = root.get("assets")
        if attr_assets:
            cand = (script_path.parent / attr_assets).resolve()
            if cand.is_file():
                resolved_assets = cand
        if resolved_assets is None and (script_path.parent / "audio_assets.xml").is_file():
            resolved_assets = (script_path.parent / "audio_assets.xml").resolve()

    known_voices: Dict[str, str] = {}
    if resolved_assets and resolved_assets.is_file():
        assets_root, assets_err, assets_fix_note = _parse_xml_with_optional_fix(resolved_assets, auto_fix=auto_fix)
        if assets_fix_note:
            info.append(assets_fix_note)
        if assets_err or assets_root is None:
            errors.append(assets_err or f"Malformed XML in {resolved_assets.name}")
        else:
            for v in assets_root.findall(".//voice"):
                vid = (v.get("id") or "").strip().lower()
                if vid:
                    known_voices[vid] = (v.get("name") or vid.title()).strip()
    else:
        warnings.append("No audio_assets.xml found alongside script; skipping cast registration check.")

    speaker_counts: Dict[str, int] = {}
    total_words = 0
    chapters = root.findall("chapter")
    todo_count = 0

    for ch in chapters:
        ch_num = ch.get("number", "?")
        active_amb: set[str] = set()
        active_mus: set[str] = set()

        for elem in ch:
            tag = elem.tag.lower()
            if tag in ("speech", "speak"):
                speaker = (elem.get("speaker") or elem.get("voice") or "narrator").strip()
                sp_low = speaker.lower()
                text = "".join(elem.itertext()).strip()
                words = len(text.split())
                total_words += words
                speaker_counts[sp_low] = speaker_counts.get(sp_low, 0) + 1

                if sp_low == "todo_speaker":
                    todo_count += 1
                elif known_voices and sp_low not in known_voices and sp_low != "narrator":
                    warnings.append(f"[Ch {ch_num}] Speaker '{speaker}' is not registered in audio_assets.xml.")
            elif tag == "ambience":
                action = (elem.get("action") or "start").strip().lower()
                ref = (elem.get("ref") or elem.get("id") or "ambience").strip()
                if action == "start":
                    active_amb.add(ref)
                    db = _parse_db(elem.get("volume"))
                    if db is not None and db > -14.0:
                        errors.append(f"[Ch {ch_num}] Ambience '{ref}' volume {db:g}dB exceeds safe max (-16dB); target -18dB to -26dB.")
                    elif db is not None and (db > -16.0 or db < -30.0):
                        warnings.append(f"[Ch {ch_num}] Ambience '{ref}' volume {db:g}dB outside typical range (-18dB to -26dB).")
                elif action == "stop":
                    if ref in active_amb:
                        active_amb.discard(ref)
                    else:
                        active_amb.clear()
            elif tag == "music":
                action = (elem.get("action") or "start").strip().lower()
                ref = (elem.get("ref") or elem.get("id") or "music").strip()
                if action == "start":
                    active_mus.add(ref)
                    db = _parse_db(elem.get("volume"))
                    if db is not None and db > -14.0:
                        errors.append(f"[Ch {ch_num}] Music '{ref}' volume {db:g}dB exceeds safe max (-14dB); target -16dB to -24dB.")
                    elif db is not None and (db > -15.0 or db < -28.0):
                        warnings.append(f"[Ch {ch_num}] Music '{ref}' volume {db:g}dB outside typical range (-16dB to -24dB).")
                elif action == "stop":
                    if ref in active_mus:
                        active_mus.discard(ref)
                    else:
                        active_mus.clear()
            elif tag == "sfx":
                db = _parse_db(elem.get("gain") or elem.get("volume"))
                if db is not None and db > 0.0:
                    warnings.append(f"[Ch {ch_num}] SFX '{elem.get('ref') or elem.get('sound') or 'sfx'}' gain {db:g}dB > 0dB may clip.")

        if active_amb:
            warnings.append(f"[Ch {ch_num}] Active ambience track(s) not stopped before chapter end: {', '.join(sorted(active_amb))}")
        if active_mus:
            warnings.append(f"[Ch {ch_num}] Active music track(s) not stopped before chapter end: {', '.join(sorted(active_mus))}")

    if todo_count > 0:
        warnings.append(f"Found {todo_count} uncast dialogue line(s) still tagged speaker='TODO_SPEAKER'.")

    est_minutes = round(total_words / 150.0, 1)
    info.append(f"Parsed {len(chapters)} chapter(s), {total_words:,} spoken words (~{est_minutes} min at 150 wpm).")
    info.append(f"Speakers ({len(speaker_counts)}): {', '.join(f'{k} ({v})' for k, v in sorted(speaker_counts.items()))}")

    return {
        "ok": len(errors) == 0,
        "script": str(script_path),
        "assets": str(resolved_assets) if resolved_assets else None,
        "errors": errors,
        "warnings": warnings,
        "info": info,
        "stats": {
            "chapters": len(chapters),
            "words": total_words,
            "estimated_minutes": est_minutes,
            "speakers": speaker_counts,
            "todo_speakers": todo_count,
        },
    }


# ── CLI Commands ──────────────────────────────────────────────────────────────

def _cmd_generate(args: argparse.Namespace) -> int:
    target = Path(args.target).resolve()
    if not target.exists():
        print(f"Error: Path not found: {target}", file=sys.stderr)
        return 2

    if target.is_file():
        # Single chapter markdown file
        book_dir = target.parent.parent if target.parent.name == "chapters" else target.parent
        m = re.search(r"chapter-(\d+)", target.stem, re.IGNORECASE)
        ch_num = int(m.group(1)) if m else 1
        chapter_files = [(ch_num, target)]
    else:
        book_dir = target
        chapters_dir = book_dir / "chapters"
        chapter_files = []
        if chapters_dir.is_dir():
            for p in chapters_dir.glob("chapter-[0-9]*.md"):
                if "outline" in p.stem.lower():
                    continue
                m = re.search(r"chapter-(\d+)", p.stem, re.IGNORECASE)
                if m:
                    chapter_files.append((int(m.group(1)), p))
            chapter_files.sort(key=lambda x: x[0])

    if not chapter_files:
        print(f"Error: No chapter-*.md files found for {target}", file=sys.stderr)
        return 1

    outline_path = book_dir / "outline.md"
    meta = _parse_outline_meta(outline_path)
    title = meta.get("NAME", book_dir.name.replace("-", " ").title())
    author = meta.get("AUTHOR", "Author")

    # Discover cast from outline.md, workspace series-bible.md, and optional --speakers
    ws_root = book_dir.parent.parent if book_dir.parent.name == "books" else book_dir.parent
    discovered_cast: List[Tuple[str, str]] = []
    seen_cast: set[str] = set()
    for src in (outline_path, ws_root / "series-bible.md"):
        for vid, name in _extract_cast_from_markdown(src):
            if vid not in seen_cast:
                discovered_cast.append((vid, name))
                seen_cast.add(vid)
    if args.speakers:
        for raw_sp in args.speakers.split(","):
            s = raw_sp.strip()
            if s:
                vid = _slugify_voice_id(s)
                if vid not in seen_cast:
                    discovered_cast.append((vid, s))
                    seen_cast.add(vid)

    book_xml_dir = book_dir / "book"
    book_xml_dir.mkdir(parents=True, exist_ok=True)
    assets_path = Path(args.assets).resolve() if args.assets else (book_xml_dir / "audio_assets.xml")

    assets_path, added_voices = ensure_audio_assets_xml(
        assets_path,
        discovered_cast,
        sync_existing=not args.no_sync_assets,
        force=args.force,
    )
    known_voices = _load_existing_voice_ids(assets_path)
    unmatched = "TODO_SPEAKER" if args.mark_unmatched else "narrator"

    written_scripts: List[Path] = []
    if args.per_chapter:
        for ch_num, ch_path in chapter_files:
            raw = ch_path.read_text(encoding="utf-8", errors="replace")
            ch_title, events = segment_chapter_prose(raw, known_voices, unmatched_speaker=unmatched)
            out_path = book_xml_dir / f"chapter{ch_num:02d}.audio.xml"
            if out_path.exists() and not args.force:
                print(f"Skipping existing {out_path.name} (pass --force to overwrite).")
                continue
            xml_str = render_audiobook_xml(
                title=title,
                author=author,
                chapter_blocks=[(ch_num, ch_title, events)],
                assets_rel=assets_path.name,
                include_frontmatter=(ch_num == chapter_files[0][0]),
            )
            out_path.write_text(xml_str, encoding="utf-8")
            written_scripts.append(out_path)
    else:
        chapter_blocks: List[Tuple[int, str, List[Dict[str, Any]]]] = []
        for ch_num, ch_path in chapter_files:
            raw = ch_path.read_text(encoding="utf-8", errors="replace")
            ch_title, events = segment_chapter_prose(raw, known_voices, unmatched_speaker=unmatched)
            chapter_blocks.append((ch_num, ch_title, events))

        default_out = (
            book_xml_dir / f"chapter{chapter_files[0][0]:02d}.audio.xml"
            if target.is_file()
            else book_xml_dir / "audiobook.audio.xml"
        )
        out_path = Path(args.out).resolve() if args.out else default_out
        if out_path.exists() and not args.force:
            print(f"Notice: Overwriting existing {out_path.name} skipped without --force. Pass --force to replace it.")
        else:
            xml_str = render_audiobook_xml(
                title=title,
                author=author,
                chapter_blocks=chapter_blocks,
                assets_rel=assets_path.name,
                include_frontmatter=True,
            )
            out_path.write_text(xml_str, encoding="utf-8")
            written_scripts.append(out_path)

    soundscape_created = False
    soundscape_path = book_xml_dir / "soundscape_inventory.yaml"
    if args.init_soundscape:
        locations = _extract_settings_from_outline(outline_path)
        soundscape_created = ensure_soundscape_inventory(soundscape_path, book_dir, title, locations, force=args.force)

    payload = {
        "book_dir": str(book_dir),
        "audio_assets_xml": str(assets_path),
        "added_voices": added_voices,
        "scripts_written": [str(p) for p in written_scripts],
        "soundscape_inventory": str(soundscape_path) if soundscape_created else None,
        "note": "XML files generated only. Open this workspace in AI Audio Studio to audition voices and render audio.",
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"[OK] Audio assets manifest: {assets_path} (added voices: {', '.join(added_voices) or 'none'})")
        for p in written_scripts:
            print(f"[OK] Audiobook XML script : {p}")
        if soundscape_created:
            print(f"[OK] Soundscape ledger    : {soundscape_path}")
        print("Next: Refine speaker IDs, delivery styles, and Stage 2 sound cues in XML, then open in AI Audio Studio to render audio.")
    return 0


def _cmd_validate(args: argparse.Namespace) -> int:
    script_path = Path(args.xml_path).resolve()
    assets_path = Path(args.assets).resolve() if args.assets else None
    report = validate_audio_xml(script_path, assets_path=assets_path, auto_fix=args.fix)

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print("=" * 78)
        print(f"AUDIO XML VALIDATION: {script_path.name}")
        print("=" * 78)
        for line in report["info"]:
            print(f"  [INFO] {line}")
        for w in report["warnings"]:
            print(f"  [WARN] {w}")
        for e in report["errors"]:
            print(f"  [ERR ] {e}")
        print("=" * 78)
        status = "PASS" if report["ok"] else "FAIL"
        print(f"Result: {status} ({len(report['errors'])} error(s), {len(report['warnings'])} warning(s))")
    return 0 if report["ok"] else 1


def _cmd_verify_verbatim(args: argparse.Namespace) -> int:
    chapter_path = Path(args.chapter_md).resolve()
    xml_path = Path(args.xml_path).resolve()
    if not chapter_path.is_file():
        print(f"Error: Chapter markdown not found: {chapter_path}", file=sys.stderr)
        return 2
    if not xml_path.is_file():
        print(f"Error: Audio XML script not found: {xml_path}", file=sys.stderr)
        return 2

    ch_num = args.chapter
    if ch_num is None:
        m = re.search(r"chapter-(\d+)", chapter_path.stem, re.IGNORECASE)
        if m:
            ch_num = int(m.group(1))

    prose = chapter_path.read_text(encoding="utf-8", errors="replace")
    xml_text = xml_path.read_text(encoding="utf-8", errors="replace")
    try:
        is_valid, summary, discrepancies, orig_wc, xml_wc = verify_verbatim(prose, xml_text, chapter_num=ch_num)
    except Exception as exc:
        print(f"Error verifying verbatim integrity: {exc}", file=sys.stderr)
        return 2

    if args.json:
        print(
            json.dumps(
                {
                    "ok": is_valid,
                    "summary": summary,
                    "chapter_number": ch_num,
                    "original_words": orig_wc,
                    "xml_words": xml_wc,
                    "discrepancies": discrepancies,
                },
                indent=2,
            )
        )
    else:
        print(f"[{'OK' if is_valid else 'FAIL'}] {summary}")
        for d in discrepancies[:25]:
            print(f"  - {d}")
        if len(discrepancies) > 25:
            print(f"  ... and {len(discrepancies) - 25} more.")
    return 0 if is_valid else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Zero-dependency Dramatic Audio XML stubber, validator, and verbatim integrity checker (XML-only).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_gen = sub.add_parser("generate", aliases=["init"], help="Stub out book/audio_assets.xml and book/audiobook.audio.xml.")
    p_gen.add_argument("target", help="Book directory (e.g. books/book-01) or single chapter .md file.")
    p_gen.add_argument("-o", "--out", default=None, help="Explicit output path for the generated .audio.xml file.")
    p_gen.add_argument("--assets", default=None, help="Explicit path to audio_assets.xml (default: <book>/book/audio_assets.xml).")
    p_gen.add_argument("--speakers", default=None, help="Comma-separated extra character names to stub into audio_assets.xml.")
    p_gen.add_argument("--mark-unmatched", action="store_true", help="Tag unmatched dialogue lines as speaker='TODO_SPEAKER' instead of 'narrator'.")
    p_gen.add_argument("--per-chapter", action="store_true", help="Generate separate book/chapterXX.audio.xml files instead of combined audiobook.audio.xml.")
    p_gen.add_argument("--init-soundscape", action="store_true", help="Also stub out book/soundscape_inventory.yaml from outline.md settings.")
    p_gen.add_argument("--no-sync-assets", action="store_true", help="Do not append missing cast stubs to an existing audio_assets.xml.")
    p_gen.add_argument("--force", action="store_true", help="Overwrite existing XML / soundscape files.")
    p_gen.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_val = sub.add_parser("validate", help="Validate XML structure, cast refs, Stage 2 dB limits, and runtime.")
    p_val.add_argument("xml_path", help="Path to *.audio.xml file.")
    p_val.add_argument("--assets", default=None, help="Optional explicit path to audio_assets.xml.")
    p_val.add_argument("--fix", action="store_true", help="Auto-fix common XML escaping issues (e.g. bare '&') in script & assets XML.")
    p_val.add_argument("--json", action="store_true", help="Emit JSON output.")

    p_ver = sub.add_parser("verify-verbatim", help="Verify 100% word-for-word match between chapter markdown and XML speech.")
    p_ver.add_argument("chapter_md", help="Path to source chapter markdown file.")
    p_ver.add_argument("xml_path", help="Path to *.audio.xml file.")
    p_ver.add_argument("--chapter", type=int, default=None, help="Chapter number inside combined audiobook.audio.xml (auto-detected from filename).")
    p_ver.add_argument("--json", action="store_true", help="Emit JSON output.")

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command in ("generate", "init"):
        return _cmd_generate(args)
    if args.command == "validate":
        return _cmd_validate(args)
    if args.command == "verify-verbatim":
        return _cmd_verify_verbatim(args)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
