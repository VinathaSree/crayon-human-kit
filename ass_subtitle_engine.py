"""HarfBuzz / libass Indic Subtitle Engine for Kit v144.0.0.

Generates ASS (Advanced SubStation Alpha) subtitle files with automatic
10-script Indic + Latin detection, per-script Noto Sans style routing so
mixed-language episodes shape every conjunct and matra cleanly via HarfBuzz
in libass, warm-crayon cinema palette (zero pure black #000000 or pure white
#FFFFFF), safe bottom positioning below ground_y_px=588, Indic grapheme-safe
long-word hard-breaking, portrait bottom safe-zone lock, auto-shrink on tall
or wide captions, safe literal ``\\N``/``\\n``/``\\h``/``{tag}`` escaping, and
properly escaped FFmpeg ``-vf ass=...`` filter construction.
"""

from __future__ import annotations

import math
import subprocess
import unicodedata
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

__all__ = [
    "DEFAULT_FONTS_DIR",
    "PALETTE_PRIMARY_ASS",
    "PALETTE_OUTLINE_ASS",
    "PALETTE_BACK_ASS",
    "SCRIPT_RANGES",
    "SCRIPT_FONT_MAP",
    "detect_script",
    "font_for_script",
    "verify_installed_fonts",
    "format_ass_timestamp",
    "wrap_subtitle_text",
    "escape_ffmpeg_filter_value",
    "build_ffmpeg_ass_filter",
    "write_ass_subtitles",
]

DEFAULT_FONTS_DIR: str = "/usr/share/fonts/truetype/noto"

# Warm-crayon cinema palette in ASS &HAABBGGRR format:
# ZERO pure black (#000000) and ZERO pure white (#FFFFFF).
# Primary text: codec-safe warm cream #EFE7D6 (239, 231, 214) -> &H00D6E7EF
PALETTE_PRIMARY_ASS: str = "&H00D6E7EF"
# Outline: warm dark umber #2A1F18 -> &H00181F2A
PALETTE_OUTLINE_ASS: str = "&H00181F2A"
# Semi-transparent warm dark umber backdrop box #1A1410 (26, 20, 16) -> &H4010141A
PALETTE_BACK_ASS: str = "&H4010141A"

# Unicode codepoint blocks for the 9 Indic scripts (Latin is the fallback).
SCRIPT_RANGES: Dict[str, Tuple[int, int]] = {
    "devanagari": (0x0900, 0x097F),
    "bengali": (0x0980, 0x09FF),
    "gurmukhi": (0x0A00, 0x0A7F),
    "gujarati": (0x0A80, 0x0AFF),
    "odia": (0x0B00, 0x0B7F),
    "tamil": (0x0B80, 0x0BFF),
    "telugu": (0x0C00, 0x0C7F),
    "kannada": (0x0C80, 0x0CFF),
    "malayalam": (0x0D00, 0x0D7F),
}

# Verified via `fc-list` installed Noto Sans families per script.
SCRIPT_FONT_MAP: Dict[str, str] = {
    "devanagari": "Noto Sans Devanagari",
    "kannada": "Noto Sans Kannada",
    "tamil": "Noto Sans Tamil",
    "telugu": "Noto Sans Telugu",
    "malayalam": "Noto Sans Malayalam",
    "bengali": "Noto Sans Bengali",
    "gujarati": "Noto Sans Gujarati",
    "odia": "Noto Sans Oriya",
    "gurmukhi": "Noto Sans Gurmukhi",
    "latin": "Noto Sans",
}

_ZERO_WIDTH_SPACE: str = "\u200b"
_COMBINING_CATEGORIES = frozenset(("Mn", "Mc", "Me"))
_JOINER_CHARS = frozenset(("\u200c", "\u200d"))


def detect_script(text: str) -> str:
    """Auto-detect the dominant script in *text* across 10 scripts.

    Supported scripts:
        ``devanagari``, ``kannada``, ``tamil``, ``telugu``, ``malayalam``,
        ``bengali``, ``gujarati``, ``odia``, ``gurmukhi``, and ``latin``.

    Counts codepoints belonging to each Indic Unicode block as well as Latin
    alphabetic characters. Returns the script with the highest count,
    defaulting to ``"latin"`` when no Indic script characters are present or
    when Latin letters outnumber any single Indic script.
    """
    if not text:
        return "latin"

    counts: Dict[str, int] = {script: 0 for script in SCRIPT_RANGES}
    latin_count = 0

    for ch in text:
        cp = ord(ch)
        matched = False
        if 0x0900 <= cp <= 0x0D7F:
            for script, (lo, hi) in SCRIPT_RANGES.items():
                if lo <= cp <= hi:
                    counts[script] += 1
                    matched = True
                    break
        if not matched and ((0x0041 <= cp <= 0x005A) or (0x0061 <= cp <= 0x007A) or (0x00C0 <= cp <= 0x024F)):
            latin_count += 1

    best_indic = max(counts, key=lambda s: counts[s])
    best_indic_count = counts[best_indic]

    if best_indic_count > 0 and best_indic_count >= latin_count:
        return best_indic
    return "latin"


def font_for_script(script: str) -> str:
    """Return the installed Noto Sans font family name for *script*."""
    return SCRIPT_FONT_MAP.get(script.lower(), SCRIPT_FONT_MAP["latin"])


def verify_installed_fonts() -> Dict[str, bool]:
    """Verify via ``fc-list`` that each mapped Noto Sans family is installed."""
    try:
        proc = subprocess.run(
            ["fc-list", ":", "family"],
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        )
        installed_families = set()
        for line in proc.stdout.splitlines():
            for fam in line.split(","):
                fam_clean = fam.strip()
                if fam_clean:
                    installed_families.add(fam_clean)
    except (OSError, subprocess.SubprocessError):
        installed_families = set()

    return {
        script: (font_name in installed_families)
        for script, font_name in SCRIPT_FONT_MAP.items()
    }


def format_ass_timestamp(sec: float) -> str:
    """Format seconds into an ASS timestamp string ``H:MM:SS.cc``."""
    clamped = max(0.0, float(sec))
    total_cs = int(round(clamped * 100.0))
    cs = total_cs % 100
    total_seconds = total_cs // 100
    s = total_seconds % 60
    total_minutes = total_seconds // 60
    m = total_minutes % 60
    h = total_minutes // 60
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def _escape_ass_text(text: str) -> str:
    """Escape ASS override tag delimiters and literal backslash escapes safely.

    Inserting U+200B (ZERO WIDTH SPACE) after every literal backslash prevents
    libass from interpreting user-provided ``\\N``, ``\\n``, or ``\\h`` as
    control sequences, while escaping ``{`` and ``}`` neutralizes any injected
    override tags such as ``{\\fs240}``.
    """
    return (
        text.replace("\\", f"\\{_ZERO_WIDTH_SPACE}")
        .replace("{", r"\{")
        .replace("}", r"\}")
    )


def _segment_grapheme_clusters(word: str) -> List[str]:
    """Split *word* into Indic-safe grapheme / aksara clusters.

    Keeps base consonants attached to their combining marks (matras, nukta,
    anusvara, visarga, virama/halant), ZWJ/ZWNJ joiners, and virama-linked
    conjuncts so hard-breaking never detaches a base consonant from its matra
    or virama.
    """
    if not word:
        return []

    clusters: List[str] = []
    current = word[0]
    for ch in word[1:]:
        cat = unicodedata.category(ch)
        prev = current[-1]
        if cat in _COMBINING_CATEGORIES or ch in _JOINER_CHARS:
            current += ch
        elif unicodedata.combining(prev) == 9 or prev == "\u200d":
            # Virama/halant (ccc=9) or ZWJ binds to the following consonant.
            current += ch
        else:
            clusters.append(current)
            current = ch
    clusters.append(current)
    return clusters


def _hard_break_word(word: str, max_chars: int) -> List[str]:
    """Break an unbroken word exceeding *max_chars* on grapheme boundaries."""
    if len(word) <= max_chars:
        return [word]

    clusters = _segment_grapheme_clusters(word)
    chunks: List[str] = []
    cur = ""

    for cluster in clusters:
        if not cur:
            if len(cluster) <= max_chars:
                cur = cluster
            else:
                # Pathological single conjunct cluster longer than max_chars:
                # split only on base+combining-mark boundaries (never detaching
                # a combining mark or joiner from its preceding base).
                sub = ""
                for ch in cluster:
                    cat = unicodedata.category(ch)
                    if (
                        sub
                        and cat not in _COMBINING_CATEGORIES
                        and ch not in _JOINER_CHARS
                        and len(sub) >= max_chars
                    ):
                        chunks.append(sub)
                        sub = ch
                    else:
                        sub += ch
                cur = sub
        elif len(cur) + len(cluster) <= max_chars:
            cur += cluster
        else:
            chunks.append(cur)
            cur = cluster

    if cur:
        chunks.append(cur)
    return chunks


def _wrap_raw_lines(text: str, max_chars_per_line: int) -> List[str]:
    """Wrap *text* into unescaped display lines of at most *max_chars_per_line*."""
    if max_chars_per_line < 1:
        raise ValueError("max_chars_per_line must be >= 1")

    raw_paragraphs = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    wrapped_lines: List[str] = []

    for para in raw_paragraphs:
        words = para.split()
        if not words:
            continue

        current_words: List[str] = []
        current_len = 0

        for word in words:
            if len(word) > max_chars_per_line:
                if current_words:
                    wrapped_lines.append(" ".join(current_words))
                    current_words = []
                    current_len = 0
                chunks = _hard_break_word(word, max_chars_per_line)
                if len(chunks) > 1:
                    wrapped_lines.extend(chunks[:-1])
                current_words = [chunks[-1]]
                current_len = len(chunks[-1])
            elif not current_words:
                current_words = [word]
                current_len = len(word)
            else:
                projected = current_len + 1 + len(word)
                if projected <= max_chars_per_line:
                    current_words.append(word)
                    current_len = projected
                else:
                    wrapped_lines.append(" ".join(current_words))
                    current_words = [word]
                    current_len = len(word)

        if current_words:
            wrapped_lines.append(" ".join(current_words))

    return wrapped_lines


def wrap_subtitle_text(text: str, max_chars_per_line: int = 44) -> str:
    """Wrap subtitle text cleanly with ``\\N``, hard-breaking long compound words.

    Normal words (``<= max_chars_per_line``) split exclusively on whitespace.
    Unbroken compound words exceeding ``max_chars_per_line`` are broken on
    Indic-safe grapheme/aksara boundaries so base consonants are never split
    from their matras or viramas, preventing horizontal edge clipping.
    """
    wrapped_lines = _wrap_raw_lines(text, max_chars_per_line=max_chars_per_line)
    escaped_lines = [_escape_ass_text(line) for line in wrapped_lines]
    return r"\N".join(escaped_lines)


def _visual_char_count(line: str) -> int:
    """Estimate horizontal advance cell count (excluding zero-width/Mn marks)."""
    count = 0
    for ch in line:
        if ch in _JOINER_CHARS or ch == _ZERO_WIDTH_SPACE:
            continue
        if unicodedata.category(ch) == "Mn":
            continue
        count += 1
    return max(1, count)


def _fit_cue_lines_and_font(
    raw_text: str,
    *,
    base_font_size: int,
    base_max_chars: int,
    width: int,
    height: int,
    margin_l: int,
    margin_r: int,
    outline_px: int = 4,
) -> Tuple[str, Optional[int]]:
    """Wrap *raw_text* and compute an optional per-cue ``\\fs`` shrink override.

    Guarantees that every rendered cue stays within:
      - vertical block height ``bh <= 0.16 * height`` (targeting ``<= 0.148 * H``),
      - horizontal inner box ``width - margin_l - margin_r`` (``edgeLR == (0, 0)``).

    Returns ``(escaped_wrapped_text, override_fs_or_None)``. Normal 1–2 line
    cues that already fit return ``override_fs=None`` so no ``{\\fs...}`` tag
    is injected unnecessarily.
    """
    avail_w = max(64, width - margin_l - margin_r - 2 * outline_px)
    # 0.148 * H keeps a comfortable safety buffer below the 0.16 * H ceiling.
    max_bh = max(24, int(math.floor(height * 0.148)))
    box_overhead = 2 * outline_px + 4
    # Conservative per-visual-char em width (covers wide Latin 'W' and wide
    # Tamil/Malayalam/Kannada/Telugu glyphs without causing libass overflow).
    char_em_w = 0.74
    line_em_h = 1.06

    def _needed_fs(lines: Sequence[str]) -> int:
        n_lines = max(1, len(lines))
        max_vis = max(_visual_char_count(ln) for ln in lines)
        fs_h = int(math.floor((max_bh - box_overhead) / (n_lines * line_em_h)))
        fs_w = int(math.floor(avail_w / (max_vis * char_em_w)))
        return max(10, min(base_font_size, fs_h, fs_w))

    lines = _wrap_raw_lines(raw_text, max_chars_per_line=base_max_chars)
    if not lines:
        return "", None

    cue_fs = _needed_fs(lines)

    # If the cue needs shrinking because it wrapped to 3+ lines, allow slightly
    # wider lines at the smaller font size (within avail_w) to reduce line count
    # and keep the subtitle as legible as possible.
    if cue_fs < base_font_size and len(lines) > 2:
        scale_up = base_font_size / float(max(10, cue_fs))
        safe_max_chars = max(
            base_max_chars,
            min(
                int(round(base_max_chars * scale_up)),
                int(math.floor(avail_w / (max(10, cue_fs) * char_em_w))),
            ),
        )
        if safe_max_chars > base_max_chars:
            candidate_lines = _wrap_raw_lines(raw_text, max_chars_per_line=safe_max_chars)
            candidate_fs = _needed_fs(candidate_lines)
            if candidate_fs >= cue_fs:
                lines = candidate_lines
                cue_fs = candidate_fs

    # Final horizontal guard: ensure no single line can overflow avail_w at cue_fs
    # (for instance, if a wide space-less chunk would exceed avail_w).
    max_safe_chars_at_fs = max(8, int(math.floor(avail_w / (max(10, cue_fs) * char_em_w))))
    if any(_visual_char_count(ln) > max_safe_chars_at_fs for ln in lines):
        lines = _wrap_raw_lines(raw_text, max_chars_per_line=max_safe_chars_at_fs)
        cue_fs = _needed_fs(lines)

    escaped_wrapped = r"\N".join(_escape_ass_text(ln) for ln in lines)
    if cue_fs < base_font_size:
        return escaped_wrapped, cue_fs
    return escaped_wrapped, None


def _style_name_for_script(script: str) -> str:
    """Return the deterministic ASS style name for *script*."""
    if script not in SCRIPT_FONT_MAP:
        script = "latin"
    return f"Sub_{script}"


def _build_style_line(
    style_name: str,
    font_name: str,
    *,
    font_size: int,
    margin_v: int,
    margin_lr: int = 48,
    margin_l: Optional[int] = None,
    margin_r: Optional[int] = None,
) -> str:
    """Build a single ASS `[V4+ Styles]` `Style:` line with warm-crayon styling."""
    # Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour,
    #         OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut,
    #         ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow,
    #         Alignment, MarginL, MarginR, MarginV, Encoding
    eff_margin_l = margin_lr if margin_l is None else int(margin_l)
    eff_margin_r = margin_lr if margin_r is None else int(margin_r)
    return (
        f"Style: {style_name},{font_name},{font_size},"
        f"{PALETTE_PRIMARY_ASS},{PALETTE_PRIMARY_ASS},"
        f"{PALETTE_OUTLINE_ASS},{PALETTE_BACK_ASS},"
        f"-1,0,0,0,100,100,0,0,3,4,0,2,{eff_margin_l},{eff_margin_r},{margin_v},1"
    )


def write_ass_subtitles(
    cues: Sequence[Tuple[float, float, str]],
    out_path: str | Path,
    *,
    width: int = 1280,
    height: int = 720,
    font_size: Optional[int] = None,
    margin_v: Optional[int] = None,
    margin_l: Optional[int] = None,
    margin_r: Optional[int] = None,
    max_chars_per_line: Optional[int] = None,
) -> Path:
    """Write a warm-crayon, multi-script ASS subtitle file to *out_path*.

    Defines per-script `[V4+ Styles]` entries so mixed-language episodes
    render every script (e.g. Devanagari, Kannada, Tamil, Telugu, Latin)
    with its dedicated Noto Sans font family via libass + HarfBuzz.

    Defaults are resolution- and aspect-ratio-aware when callers do not pass
    explicit overrides:
      - Portrait (``height > width``, e.g. 9:16 1080x1920 YouTube Shorts):
        scales ``font_size`` to ``max(22, int(height * 0.030))``, lifts
        ``margin_v`` to ``max(34, int(math.ceil(height * 0.226)) + 8)``
        (clearing Shorts bottom UI including Telugu/Kannada/Malayalam
        descenders so ``y1 <= 0.78 * H``), uses asymmetric ``MarginL=48,
        MarginR=180`` (clearing Shorts right action bar), and tightens
        ``max_chars_per_line`` to ``24``.
      - Landscape (``height <= width``, e.g. 16:9 1280x720): preserves exact
        backward-compatible defaults (``font_size=36, margin_v=34,
        margin_l=48, margin_r=48, max_chars_per_line=44``) at 720p and scales
        proportionally at higher resolutions.
      - Tall/wide cues (3–4+ lines or long unbroken compound words) receive an
        automatic per-cue ``{\\fs<N>}`` override so every caption renders with
        ``bh <= 0.16 * H`` and ``edgeLR == (0, 0)``.
    """
    is_portrait = height > width
    outline_px = 4
    if is_portrait:
        eff_font_size = max(22, int(height * 0.030)) if font_size is None else int(font_size)
        min_margin_v = max(34, int(math.ceil(height * 0.226)) + 8)
        eff_margin_v = (
            min_margin_v
            if margin_v is None
            else max(int(margin_v), min_margin_v)
        )
        eff_margin_l = (
            max(20, int(round(48 * width / 1080.0)))
            if margin_l is None
            else int(margin_l)
        )
        eff_margin_r = (
            max(72, int(round(180 * width / 1080.0)))
            if margin_r is None
            else int(margin_r)
        )
        eff_max_chars = 24 if max_chars_per_line is None else int(max_chars_per_line)
    else:
        scale_y = height / 720.0
        scale_x = width / 1280.0
        eff_font_size = max(24, int(round(36 * scale_y))) if font_size is None else int(font_size)
        eff_margin_v = max(20, int(round(34 * scale_y))) if margin_v is None else int(margin_v)
        default_lr = max(24, int(round(48 * scale_x)))
        eff_margin_l = default_lr if margin_l is None else int(margin_l)
        eff_margin_r = default_lr if margin_r is None else int(margin_r)
        eff_max_chars = 44 if max_chars_per_line is None else int(max_chars_per_line)

    dest = Path(out_path)
    dest.parent.mkdir(parents=True, exist_ok=True)

    lines: List[str] = [
        "[Script Info]",
        "; Generated by ass_subtitle_engine.py (HarfBuzz libass Indic Subtitle Engine)",
        "ScriptType: v4.00+",
        "WrapStyle: 0",
        "ScaledBorderAndShadow: yes",
        "YCbCr Matrix: TV.709",
        f"PlayResX: {width}",
        f"PlayResY: {height}",
        "",
        "[V4+ Styles]",
        (
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, "
            "OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
            "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, "
            "Alignment, MarginL, MarginR, MarginV, Encoding"
        ),
        _build_style_line(
            "Default",
            SCRIPT_FONT_MAP["latin"],
            font_size=eff_font_size,
            margin_v=eff_margin_v,
            margin_l=eff_margin_l,
            margin_r=eff_margin_r,
        ),
    ]

    for script, font_name in SCRIPT_FONT_MAP.items():
        lines.append(
            _build_style_line(
                _style_name_for_script(script),
                font_name,
                font_size=eff_font_size,
                margin_v=eff_margin_v,
                margin_l=eff_margin_l,
                margin_r=eff_margin_r,
            )
        )

    lines.extend(
        [
            "",
            "[Events]",
            "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        ]
    )

    for start_sec, end_sec, raw_text in cues:
        if not raw_text or not raw_text.strip():
            continue
        script = detect_script(raw_text)
        style_name = _style_name_for_script(script)
        start_ts = format_ass_timestamp(start_sec)
        end_ts = format_ass_timestamp(max(start_sec, end_sec))
        wrapped, override_fs = _fit_cue_lines_and_font(
            raw_text,
            base_font_size=eff_font_size,
            base_max_chars=eff_max_chars,
            width=width,
            height=height,
            margin_l=eff_margin_l,
            margin_r=eff_margin_r,
            outline_px=outline_px,
        )
        if override_fs is not None:
            dialogue_text = f"{{\\fs{override_fs}}}{wrapped}"
        else:
            dialogue_text = wrapped
        lines.append(f"Dialogue: 0,{start_ts},{end_ts},{style_name},,0,0,0,,{dialogue_text}")

    dest.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return dest


def escape_ffmpeg_filter_value(value: str) -> str:
    """Escape ``\\``, ``:``, ``'``, and filtergraph delimiters for FFmpeg ``-vf``."""
    escaped = value.replace("\\", r"\\")
    escaped = escaped.replace(":", r"\:")
    escaped = escaped.replace("=", r"\=")
    escaped = escaped.replace("'", r"\'")
    escaped = escaped.replace(",", r"\,")
    escaped = escaped.replace(";", r"\;")
    escaped = escaped.replace("[", r"\[")
    escaped = escaped.replace("]", r"\]")
    return escaped


def build_ffmpeg_ass_filter(
    ass_path: str | Path,
    fontsdir: str = DEFAULT_FONTS_DIR,
) -> str:
    """Build an FFmpeg ``-vf`` ``ass`` filter string with properly escaped paths."""
    escaped_ass = escape_ffmpeg_filter_value(str(ass_path))
    if fontsdir:
        escaped_fonts = escape_ffmpeg_filter_value(str(fontsdir))
        return f"ass=filename={escaped_ass}:fontsdir={escaped_fonts}"
    return f"ass=filename={escaped_ass}"
