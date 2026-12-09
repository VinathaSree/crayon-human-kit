"""
birdseye_characters_40_60.py — Cinema-Grade 40° & 60° Bird's-Eye Foreshortened Character,
Expanded Pantheon & Mahabharata Day 1 Cast (27 Canons incl. Bhishma, Abhimanyu, Drona,
Duryodhana, Shalya, Shweta, Yudhishthira, Karna, Arjuna, Bhima & Krishna), HD Anime 1080p
Golden Kurukshetra Overhead Rim-Lighting & Crisp Inter-Tier Cast Shadows, Overhead Female
Saree/Spinning Kicks, Brahma 4-Head Lotus-Crown Quartet, Aerial Gada Leap-Smash & Crane-Up
40°->60° Tilt Parity (kit v96.0.0).

Provides true continuous trigonometric foreshortening across 40° (elevated high-angle)
to 60° (steep bird's-eye) camera pitches in the warm, grainy Crayon Shin-chan storybook
aesthetic (strictly zero pure black, zero pure white, zero neon RGB, zero cold cyan).

Public API:
    - PITCH_PRESETS: {"high_angle_40": 40.0, "birdseye_60": 60.0}
    - SUPPORTED_CANONS: 27 pantheon & Mahabharata Day 1 canons (durga, shiva, vishnu,
      rama, hanuman, ravana, mahisha, kali, krishna, ganesha, kartikeya, indra, brahma,
      saraswati, arjuna, sita, draupadi, narada, karna, bhima, bhishma, abhimanyu, drona,
      duryodhana, shalya, shweta, yudhishthira)
    - SUPPORTED_ACTIONS: ("idle", "combat_strike", "multi_arm_fan", "saree_kick",
      "spinning_kick", "leap_smash", "charge")
    - CANON_PALETTES: warm crayon palettes for all 27 canons
    - render_birdseye_character_svg(...) -> str  (<g> fragment with scoped <defs>)
    - birdseye_character_frame(...) -> str       (complete <svg> with crayon_human.DEFS)
    - birdseye_duel_40_60_frame(...) -> str      (two foreshortened fighters + clash sparks)
    - USAGE_NOTES: dict
"""

from __future__ import annotations

import difflib
import itertools
import math
import re
from typing import Any, Dict, List, Optional, Tuple, Union

try:
    import crayon_human
    _CRAYON_DEFS = crayon_human.DEFS
except Exception:
    _CRAYON_DEFS = (
        '<filter id="crayon" x="-6%" y="-6%" width="112%" height="112%">'
        '<feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="4" result="warp"/>'
        '<feDisplacementMap in="SourceGraphic" in2="warp" scale="4.5" result="wob"/>'
        '</filter>'
    )


# ---------------------------------------------------------------------------
# Constants, Presets & Warm Crayon Storybook Palette (Zero-Tolerance Compliant)
# ---------------------------------------------------------------------------


_UID_COUNTER = itertools.count(1)


def _sanitize_uid(raw: str, fallback: str = "be") -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "_", str(raw or "")).strip("_")
    if not cleaned or not (cleaned[0].isalpha() or cleaned[0] == "_"):
        cleaned = f"{fallback}_{cleaned}" if cleaned else fallback
    return cleaned


def _next_uid(prefix: str, uid: Optional[str] = None) -> str:
    if uid is not None and str(uid).strip():
        return _sanitize_uid(str(uid), prefix)
    return f"{_sanitize_uid(prefix, 'be')}_{next(_UID_COUNTER)}"

def _scoped_crayon_defs(tag: str) -> str:
    """Scope crayon/bgcrayon/paper filter IDs to `tag` so fragments are self-contained and collision-free."""
    s = _CRAYON_DEFS
    for fid in ("crayon", "bgcrayon", "paper"):
        s = s.replace(f'id="{fid}"', f'id="{tag}_{fid}"')
        s = s.replace(f"url(#{fid})", f"url(#{tag}_{fid})")
    return s

PITCH_PRESETS: Dict[str, float] = {
    "high_angle_40": 40.0,
    "birdseye_60": 60.0,
}

SUPPORTED_CANONS: Tuple[str, ...] = (
    "durga",
    "shiva",
    "vishnu",
    "rama",
    "hanuman",
    "ravana",
    "mahisha",
    "kali",
    "krishna",
    "ganesha",
    "kartikeya",
    "indra",
    "brahma",
    "saraswati",
    "arjuna",
    "sita",
    "draupadi",
    "narada",
    "karna",
    "bhima",
    "bhishma",
    "abhimanyu",
    "drona",
    "duryodhana",
    "shalya",
    "shweta",
    "yudhishthira",
)

SUPPORTED_ACTIONS: Tuple[str, ...] = (
    "idle",
    "walk",
    "combat_strike",
    "multi_arm_fan",
    "saree_kick",
    "spinning_kick",
    "leap_smash",
    "charge",
)

AERIAL_CHAR_ALIASES: Dict[str, str] = {
    # Core & Pantheon epithets / spelling variants
    "maa_durga": "durga",
    "devi_durga": "durga",
    "shakti": "durga",
    "ambika": "durga",
    "parvati": "durga",
    "chamunda": "durga",
    "shiv": "shiva",
    "mahadev": "shiva",
    "mahadeva": "shiva",
    "bholenath": "shiva",
    "shankar": "shiva",
    "shankara": "shiva",
    "rudra": "shiva",
    "nataraja": "shiva",
    "neelkanth": "shiva",
    "narayana": "vishnu",
    "narayan": "vishnu",
    "hari": "vishnu",
    "padmanabha": "vishnu",
    "ram": "rama",
    "shri_rama": "rama",
    "shri_ram": "rama",
    "raghava": "rama",
    "raghunandan": "rama",
    "ramachandra": "rama",
    "bajrangbali": "hanuman",
    "pawanputra": "hanuman",
    "maruti": "hanuman",
    "anjaneya": "hanuman",
    "kesarinandan": "hanuman",
    "ravan": "ravana",
    "dashanan": "ravana",
    "dashanana": "ravana",
    "lankesh": "ravana",
    "mahishasura": "mahisha",
    "mahishasur": "mahisha",
    "mahakali": "kali",
    "kalika": "kali",
    "maa_kali": "kali",
    "kanha": "krishna",
    "govinda": "krishna",
    "govind": "krishna",
    "madhava": "krishna",
    "vasudeva": "krishna",
    "murlidhar": "krishna",
    "keshava": "krishna",
    "gopal": "krishna",
    "shyam": "krishna",
    "ganesh": "ganesha",
    "ganpati": "ganesha",
    "ganapati": "ganesha",
    "vinayaka": "ganesha",
    "lambodara": "ganesha",
    "vighnaharta": "ganesha",
    "murugan": "kartikeya",
    "skanda": "kartikeya",
    "subrahmanya": "kartikeya",
    "shanmukha": "kartikeya",
    "devraj": "indra",
    "devaraja": "indra",
    "shakra": "indra",
    "chaturmukha": "brahma",
    "prajapati": "brahma",
    "pitamaha_brahma": "brahma",
    "sharada": "saraswati",
    "veenapani": "saraswati",
    "vagdevi": "saraswati",
    "arjun": "arjuna",
    "partha": "arjuna",
    "dhananjaya": "arjuna",
    "kiriti": "arjuna",
    "savyasachi": "arjuna",
    "janaki": "sita",
    "vaidehi": "sita",
    "maithili": "sita",
    "panchali": "draupadi",
    "yajnaseni": "draupadi",
    "krishnaa": "draupadi",
    "narad": "narada",
    "devarshi": "narada",
    "devarshi_narada": "narada",
    "karn": "karna",
    "radheya": "karna",
    "suryaputra": "karna",
    "angraj": "karna",
    "vasusena": "karna",
    "bheem": "bhima",
    "bhimasena": "bhima",
    "vrikodara": "bhima",
    "bhishm": "bhishma",
    "pitamaha": "bhishma",
    "gangaputra": "bhishma",
    "devavrata": "bhishma",
    "saubhadra": "abhimanyu",
    "dronacharya": "drona",
    "acharya_drona": "drona",
    "suyodhana": "duryodhana",
    "madra_king": "shalya",
    "commander_shweta": "shweta",
    "yudhishthir": "yudhishthira",
    "dharmaraja": "yudhishthira",
    "ajatasatru": "yudhishthira",
}

AERIAL_POSE_ALIASES: Dict[str, str] = {
    "heroic": "idle",
    "stand": "idle",
    "standing": "idle",
    "ready": "idle",
    "calm": "idle",
    "poised": "idle",
    "default": "idle",
    "meditate": "idle",
    "walking": "walk",
    "stride": "walk",
    "march": "walk",
    "patrol": "walk",
    "stroll": "walk",
    "attack": "combat_strike",
    "strike": "combat_strike",
    "slash": "combat_strike",
    "combat": "combat_strike",
    "fight": "combat_strike",
    "bow": "combat_strike",
    "draw": "combat_strike",
    "shoot": "combat_strike",
    "thrust": "combat_strike",
    "fan": "multi_arm_fan",
    "multi_arm": "multi_arm_fan",
    "divine_fan": "multi_arm_fan",
    "manifest": "multi_arm_fan",
    "unleash": "multi_arm_fan",
    "mandala": "multi_arm_fan",
    "kick": "saree_kick",
    "high_kick": "saree_kick",
    "sari_kick": "saree_kick",
    "spin": "spinning_kick",
    "spin_kick": "spinning_kick",
    "whirl_kick": "spinning_kick",
    "tornado_kick": "spinning_kick",
    "leap": "leap_smash",
    "jump": "leap_smash",
    "smash": "leap_smash",
    "gada_leap": "leap_smash",
    "slam": "leap_smash",
    "dive": "leap_smash",
    "dash": "charge",
    "run": "charge",
    "sprint": "charge",
    "rush": "charge",
    "advance": "charge",
}

AERIAL_CAMERA_ALIASES: Dict[str, float] = {
    "high_angle_40": 40.0,
    "40": 40.0,
    "40deg": 40.0,
    "high": 40.0,
    "high_angle": 40.0,
    "elevated": 40.0,
    "establishing": 40.0,
    "crane_50": 50.0,
    "50": 50.0,
    "50deg": 50.0,
    "crane": 50.0,
    "mid": 50.0,
    "medium": 50.0,
    "birdseye_60": 60.0,
    "60": 60.0,
    "60deg": 60.0,
    "birdseye": 60.0,
    "birds_eye": 60.0,
    "overhead": 60.0,
    "top_down": 60.0,
    "steep": 60.0,
    "dramatic": 60.0,
}

# Canonical Warm Crayon Inks & Neutrals
INK = "#2a1d14"           # Deep Sepia Ink
INK_INDIGO = "#2a1f45"    # Primary Indigo Crayon Ink
INK_SOFT = "#4a3222"      # Soft Sepia Outline
SHADOW_PLUM = "#4e3954"   # Warm Plum Ground Shadow
SHADOW_UMBER = "#5c422c"  # Warm Umber Shadow
PARCHMENT = "#f4ead6"     # Storybook Parchment
PARCHMENT_DEEP = "#e5d3b3"
IVORY = "#faf2dc"         # Warm Ivory Highlight
CREAM = "#fff4d2"         # Butter Cream Specular
GOLD = "#e6b443"          # Warm Temple Gold
GOLD_DEEP = "#b68024"     # Antique Gold Shade
GOLD_BRIGHT = "#f7dc84"   # Warm Gold Highlight
CRIMSON = "#b82d24"       # Vermilion-Crimson
CRIMSON_DEEP = "#851c17"
CRIMSON_LIGHT = "#d64a38"
SAFFRON = "#e28c32"       # Warm Saffron
SAFFRON_DEEP = "#b8641c"
EMBER = "#df6e26"         # Sacred Flame Orange
AMBER_ARC = "#f4c452"     # Warm Lightning Amber (Vajra)
STEEL = "#c8c4bc"         # Warm Forged Steel (never cold blue-gray)
STEEL_SHADE = "#8c867e"
WOOD = "#8c542a"          # Sandalwood Bow/Shaft
WOOD_DARK = "#5e361a"
BAMBOO = "#d4a85a"        # Warm Bansuri Bamboo
BAMBOO_SHADE = "#a47832"
RUBY = "#c43028"
EMERALD = "#328256"       # Warm Peacock / Forest Emerald (H ~ 147°, safe)
EMERALD_DEEP = "#245a3d"
SAPPHIRE = "#426a9c"      # Warm Cobalt-Sapphire (H ~ 213°, safe)
INDIGO_DARK = "#261f3d"   # Deep Warm Indigo (Kali hair/accents)
INDIGO_MID = "#3e3562"

# Canon-specific warm palettes (15 Pantheon Canons)
CANON_PALETTES: Dict[str, Dict[str, str]] = {
    "durga": {
        "skin": "#f2c69a",
        "skin_shade": "#d89f70",
        "hair": "#2f201a",
        "garment": "#b82b24",
        "garment_shade": "#871b16",
        "garment_hi": "#d64c3a",
        "trim": "#ecc04c",
        "blouse": "#e69c32",
        "drape": "#c9382a",
        "halo_inner": "#fae296",
        "halo_outer": "#e28832",
        "crown_base": "#e6b443",
        "crown_shade": "#b68024",
    },
    "shiva": {
        "skin": "#9ebad9",        # Warm ash-sky blue (H ~ 212°, safe)
        "skin_shade": "#7492b8",
        "hair": "#3e281d",
        "garment": "#de8e32",     # Tiger-skin ochre
        "garment_shade": "#b5691c",
        "garment_hi": "#f0b458",
        "trim": "#3c2416",        # Tiger stripes
        "blouse": "#9ebad9",
        "drape": "#527a5a",       # Vasuki serpent green-olive
        "halo_inner": "#f8ecc8",
        "halo_outer": "#d9a248",
        "crown_base": "#442c20",
        "crown_shade": "#2c1b13",
    },
    "vishnu": {
        "skin": "#7ea2d2",        # Warm neela blue (H ~ 214°, safe)
        "skin_shade": "#587ab0",
        "hair": "#2c2024",
        "garment": "#e8b338",     # Pitambara gold
        "garment_shade": "#ba841e",
        "garment_hi": "#f7d46c",
        "trim": "#c43828",
        "blouse": "#7ea2d2",
        "drape": "#c8402e",       # Crimson uttariya
        "halo_inner": "#fae69e",
        "halo_outer": "#e49630",
        "crown_base": "#e8b644",
        "crown_shade": "#b57e20",
    },
    "rama": {
        "skin": "#88acd8",        # Gentle sky-blue (H ~ 213°, safe)
        "skin_shade": "#6286b6",
        "hair": "#2d201c",
        "garment": "#e4a634",     # Saffron-gold dhoti
        "garment_shade": "#b67c1c",
        "garment_hi": "#f4c864",
        "trim": "#b83626",
        "blouse": "#88acd8",
        "drape": "#d8be8e",       # Sacred shawl / uttariya
        "halo_inner": "#faf0c8",
        "halo_outer": "#e29a3a",
        "crown_base": "#e4b242",
        "crown_shade": "#b27c20",
    },
    "hanuman": {
        "skin": "#d9884c",        # Warm terracotta-saffron fur
        "skin_shade": "#ae602c",
        "hair": "#6b381e",
        "garment": "#cc3a28",     # Sindoor-vermilion dhoti
        "garment_shade": "#962418",
        "garment_hi": "#e25c42",
        "trim": "#ebc04a",
        "blouse": "#d9884c",
        "drape": "#e89834",
        "halo_inner": "#fae296",
        "halo_outer": "#e07628",
        "crown_base": "#e6b443",
        "crown_shade": "#b47c22",
    },
    "ravana": {
        "skin": "#875c44",        # Deep bronze-umber
        "skin_shade": "#5e3c2a",
        "hair": "#2b1d18",
        "garment": "#761f22",     # Imperial maroon dhoti
        "garment_shade": "#4e1416",
        "garment_hi": "#9c3234",
        "trim": "#dfb040",
        "blouse": "#c69232",      # Golden breastplate armor
        "drape": "#9c2620",       # War cape
        "halo_inner": "#e8b468",
        "halo_outer": "#a8442a",
        "crown_base": "#d9a438",
        "crown_shade": "#9e6c1c",
    },
    "mahisha": {
        "skin": "#6e564a",        # Heavy asura charcoal-bronze
        "skin_shade": "#4c3a32",
        "hair": "#2c1e18",
        "garment": "#8e2820",     # Crimson battle loincloth
        "garment_shade": "#5e1814",
        "garment_hi": "#b43c30",
        "trim": "#cfa03c",
        "blouse": "#5a4840",      # Bronze-iron war chestplate
        "drape": "#4a3832",
        "halo_inner": "#d88c48",
        "halo_outer": "#8c3424",
        "crown_base": "#4a3830",
        "crown_shade": "#2e221c",
    },
    # ---- 8 Fresh v74 Pantheon Canons ----
    "kali": {
        "skin": "#453e66",        # Deep warm indigo-violet skin (H ~ 250°, safe)
        "skin_shade": "#2e2848",
        "hair": "#241d38",        # Flowing dark-indigo wild hair fan
        "garment": "#9e2420",     # Fierce crimson battle drape
        "garment_shade": "#6c1614",
        "garment_hi": "#c63c30",
        "trim": "#e6b443",
        "blouse": "#3c3558",      # Dark-indigo torso with skull garland
        "drape": "#b82d24",       # Crimson aura shawl
        "halo_inner": "#f2a462",
        "halo_outer": "#b02a20",
        "crown_base": "#d89c36",
        "crown_shade": "#98661c",
    },
    "krishna": {
        "skin": "#6e92c6",        # Warm neela-blue skin (H ~ 215°, safe)
        "skin_shade": "#4e6ea4",
        "hair": "#281e2a",
        "garment": "#eab838",     # Radiant golden Pitambara drape
        "garment_shade": "#be861c",
        "garment_hi": "#fae07c",
        "trim": "#c63826",
        "blouse": "#6e92c6",
        "drape": "#d9462e",       # Crimson-saffron uttariya
        "halo_inner": "#fcf0b2",
        "halo_outer": "#e69c32",
        "crown_base": "#eab642",
        "crown_shade": "#b67e1e",
    },
    "ganesha": {
        "skin": "#e8a87c",        # Warm vermilion-peach elephant skin
        "skin_shade": "#c47e52",
        "hair": "#462c1e",
        "garment": "#e4a234",     # Auspicious saffron-gold dhoti
        "garment_shade": "#b67418",
        "garment_hi": "#f6ca62",
        "trim": "#c23224",
        "blouse": "#e8a87c",
        "drape": "#cc3c28",       # Vermilion shoulder shawl
        "halo_inner": "#fbe69e",
        "halo_outer": "#e2842c",
        "crown_base": "#eab846",
        "crown_shade": "#b87f20",
    },
    "kartikeya": {
        "skin": "#efc08c",        # Warm golden-wheat youthful skin
        "skin_shade": "#cf9660",
        "hair": "#32221c",
        "garment": "#c83c26",     # Martial crimson-vermilion dhoti
        "garment_shade": "#942416",
        "garment_hi": "#e45e40",
        "trim": "#ecc04c",
        "blouse": "#dfa438",      # Golden warrior breastplate
        "drape": "#e48c30",       # Flowing saffron war sash
        "halo_inner": "#fce89e",
        "halo_outer": "#df7426",
        "crown_base": "#ecc04a",
        "crown_shade": "#ba8222",
    },
    "indra": {
        "skin": "#e8b878",        # Sunlit golden-amber Devaraja skin
        "skin_shade": "#c28c4e",
        "hair": "#2f2018",
        "garment": "#3b4f78",     # Royal storm-indigo dhoti (H ~ 220°, safe)
        "garment_shade": "#263554",
        "garment_hi": "#566e9e",
        "trim": "#ecc04c",
        "blouse": "#d8a43a",      # Golden celestial kavacha armor
        "drape": "#e49632",       # Saffron-gold royal cape
        "halo_inner": "#fbf0b4",
        "halo_outer": "#e2982c",
        "crown_base": "#eec24c",
        "crown_shade": "#b67e1c",
    },
    "brahma": {
        "skin": "#e8b688",        # Warm rose-saffron sage skin
        "skin_shade": "#c48e60",
        "hair": "#ede2ca",        # Sacred ivory-silver beard/locks
        "garment": "#efe0be",     # Pure ivory-parchment dhoti
        "garment_shade": "#d2be94",
        "garment_hi": "#f8f0dc",
        "trim": "#d6842c",
        "blouse": "#e8b688",
        "drape": "#d9682e",       # Sacred saffron-terracotta uttariya
        "halo_inner": "#fbf0c8",
        "halo_outer": "#e29c3a",
        "crown_base": "#e6b443",
        "crown_shade": "#b27c20",
    },
    "saraswati": {
        "skin": "#f5dac0",        # Luminous warm ivory-peach skin
        "skin_shade": "#d9b694",
        "hair": "#2c1f1a",
        "garment": "#f6eedb",     # White-ivory lotus nivi sari
        "garment_shade": "#ddd0b4",
        "garment_hi": "#fbf5e6",
        "trim": "#e6b443",        # Golden zari lotus border
        "blouse": "#efe2c4",      # Warm cream-gold choli
        "drape": "#f2e6ca",       # Flowing ivory-gold pallu
        "halo_inner": "#fcf5d8",
        "halo_outer": "#e4be64",
        "crown_base": "#e8bc4e",
        "crown_shade": "#b88628",
    },
    "arjuna": {
        "skin": "#d8a274",        # Warm bronze-tan Kshatriya skin
        "skin_shade": "#b07a4e",
        "hair": "#2b1e1a",
        "garment": "#2f6b4c",     # Royal Pandava forest-emerald dhoti
        "garment_shade": "#1f4b34",
        "garment_hi": "#488c68",
        "trim": "#e8b644",
        "blouse": "#cfa042",      # Golden-bronze archer kavacha
        "drape": "#c63c28",       # Crimson warrior uttariya
        "halo_inner": "#fae8a4",
        "halo_outer": "#dc8c32",
        "crown_base": "#e8be56",  # Iconic silver-gold Kiriti diadem
        "crown_shade": "#b0862e",
    },
    # ---- 3 Fresh v75 Pantheon Canons ----
    "sita": {
        "skin": "#f4cb9e",        # Warm luminous Mithila peach-gold skin
        "skin_shade": "#d9a474",
        "hair": "#2d1f18",
        "garment": "#e89a30",     # Auspicious saffron-marigold lotus nivi sari
        "garment_shade": "#be721c",
        "garment_hi": "#f8be58",
        "trim": "#c63224",        # Vermilion-gold zari border
        "blouse": "#c63224",      # Vermilion silk choli
        "drape": "#e48c28",       # Flowing marigold pallu
        "halo_inner": "#fcf0b8",
        "halo_outer": "#e69c38",
        "crown_base": "#ecc04c",
        "crown_shade": "#b88222",
    },
    "draupadi": {
        "skin": "#dca274",        # Warm radiant bronze-gold Panchali skin
        "skin_shade": "#b67c50",
        "hair": "#2b1c16",        # Flowing dark-sepia unbound wavy locks
        "garment": "#9c202c",     # Regal deep garnet-crimson Panchali sari
        "garment_shade": "#6e141e",
        "garment_hi": "#c43844",
        "trim": "#ecc04c",        # Radiant temple-gold zari border
        "blouse": "#d8982c",      # Antique gold choli
        "drape": "#b42834",       # Spiralling garnet-gold pallu
        "halo_inner": "#fae094",
        "halo_outer": "#d65a28",
        "crown_base": "#eab844",
        "crown_shade": "#b47c1e",
    },
    "narada": {
        "skin": "#efc08e",        # Warm golden-peach Devarshi sage skin
        "skin_shade": "#ca9664",
        "hair": "#4c3020",        # Coiled ascetic jata bun in warm sepia
        "garment": "#f2e4c4",     # Pure ivory-cream ascetic dhoti
        "garment_shade": "#d4c096",
        "garment_hi": "#faf2dc",
        "trim": "#e28c32",        # Saffron dhoti border
        "blouse": "#efc08e",      # Bare sage torso with janeu & uttariya
        "drape": "#e28c32",       # Flowing saffron uttariya shawl
        "halo_inner": "#fcf2c4",
        "halo_outer": "#e6a438",
        "crown_base": "#4c3020",
        "crown_shade": "#3a2216",
    },
    # ---- v83 Surya-Putra Canon ----
    "karna": {
        "skin": "#dea674",        # Sun-kissed golden-bronze Kshatriya skin
        "skin_shade": "#b47c4e",
        "hair": "#2c1e18",
        "garment": "#b82e24",     # Imperial Anga crimson-vermilion dhoti
        "garment_shade": "#841c16",
        "garment_hi": "#d84c38",
        "trim": "#ecc04c",        # Radiant temple-gold zari border
        "blouse": "#e2ae3c",      # Divine Surya Kavacha golden chest armour
        "drape": "#d87a28",       # Billowing saffron-crimson royal uttariya
        "halo_inner": "#fcf0b4",
        "halo_outer": "#e4922c",
        "crown_base": "#ecc04c",  # Radiant Surya-diadem crown
        "crown_shade": "#b67e1e",
    },
    # ---- v86 Pandava Colossus Canon ----
    "bhima": {
        "skin": "#d69464",        # Warm heroic bronze-ochre Pandava skin
        "skin_shade": "#aa6a3e",
        "hair": "#2c1d16",
        "garment": "#b83024",     # Royal Pandava vermilion-crimson dhoti
        "garment_shade": "#841c14",
        "garment_hi": "#da523c",
        "trim": "#ecc04c",        # Radiant temple-gold zari border
        "blouse": "#d69464",      # Broad-shouldered warrior torso with royal sash
        "drape": "#df8a2e",       # Billowing saffron-gold warrior uttariya
        "halo_inner": "#fce89e",
        "halo_outer": "#df7a28",
        "crown_base": "#e6b443",  # Golden warrior patta / Kiriti diadem
        "crown_shade": "#b47c1e",
    },
    # ---- v96 Mahabharata Day 1 Aerial Hero Cast ----
    "bhishma": {
        "skin": "#e2b88c",        # Dignified aged Kshatriya warm ivory-tan skin
        "skin_shade": "#bc8e64",
        "hair": "#e6dfd0",        # White-silver braided hair & beard (warm ivory-silver)
        "garment": "#f0e6cc",     # Immaculate Pitamaha white-ivory dhoti
        "garment_shade": "#d2c4a2",
        "garment_hi": "#f8f1de",
        "trim": "#e6b443",        # Radiant temple-gold zari border
        "blouse": "#ede2c8",      # White-and-gold Pitamaha kavacha breastplate
        "drape": "#e8dec6",       # Flowing silver-ivory uttariya shawl
        "halo_inner": "#fcf3cc",
        "halo_outer": "#dfb256",
        "crown_base": "#d8ccb0",  # Silver-gold Pitamaha crown
        "crown_shade": "#a89878",
    },
    "abhimanyu": {
        "skin": "#e4b282",        # Youthful sunlit golden-bronze Pandava skin
        "skin_shade": "#be8858",
        "hair": "#2d1f18",
        "garment": "#d87a24",     # Youthful Pandava saffron-marigold dhoti
        "garment_shade": "#a45414",
        "garment_hi": "#f2a84a",
        "trim": "#ecc04c",        # Bright temple-gold zari border
        "blouse": "#e69a34",      # Saffron-gold Pandava youthful kavacha armour
        "drape": "#cc4428",       # Dynamic crimson-saffron warrior uttariya
        "halo_inner": "#fcf0b2",
        "halo_outer": "#e6942e",
        "crown_base": "#ecc04c",  # Golden crescent diadem
        "crown_shade": "#b87e1e",
    },
    "drona": {
        "skin": "#deb082",        # Mature sandalwood-tan Acharya sage skin
        "skin_shade": "#b68458",
        "hair": "#e2d9c6",        # Silver sage topknot & beard (warm silver-ivory)
        "garment": "#eee2c4",     # Pure ivory-parchment Brahmin-warrior dhoti
        "garment_shade": "#cdbe9a",
        "garment_hi": "#f8f0dc",
        "trim": "#e28c32",        # Saffron sacred border
        "blouse": "#deb082",      # Bare sage torso with ivory yajnopavita & saffron uttariya
        "drape": "#d97a28",       # Flowing saffron-ochre preceptor shawl
        "halo_inner": "#fcf2c6",
        "halo_outer": "#dfa23e",
        "crown_base": "#dcd2be",  # Coiled silver sage topknot
        "crown_shade": "#a89c86",
    },
    "duryodhana": {
        "skin": "#c98c60",        # Strong bronze-copper Kuru royal skin
        "skin_shade": "#9c643e",
        "hair": "#281a14",
        "garment": "#8e1e20",     # Deep imperial Kuru crimson-maroon dhoti
        "garment_shade": "#5e1214",
        "garment_hi": "#b83432",
        "trim": "#e6b443",        # Heavy royal gold trim
        "blouse": "#9c2220",      # Crimson-gold Kuru spiked kavacha armour
        "drape": "#a82422",       # Imperial crimson-gold war cape
        "halo_inner": "#f6c878",
        "halo_outer": "#b83a24",
        "crown_base": "#e6b443",  # Tall royal Hastinapura golden crown
        "crown_shade": "#a8701a",
    },
    "shalya": {
        "skin": "#cf9468",        # Sun-weathered warm Madra bronze-tan skin
        "skin_shade": "#a46c44",
        "hair": "#2b1d16",
        "garment": "#9c3224",     # Deep terracotta-crimson Madra war dhoti
        "garment_shade": "#6e1e16",
        "garment_hi": "#c44c38",
        "trim": "#d8a23c",        # Antique bronze-gold trim
        "blouse": "#b47438",      # Bronze-crimson Madra war armour
        "drape": "#b84428",       # Crimson-bronze uttariya
        "halo_inner": "#fae49c",
        "halo_outer": "#cc702a",
        "crown_base": "#cfa042",  # Bronze-gold Madra war crown
        "crown_shade": "#966820",
    },
    "shweta": {
        "skin": "#e2b486",        # Radiant warm golden-tan Kshatriya skin
        "skin_shade": "#bc8c60",
        "hair": "#2b1e18",
        "garment": "#f2ead6",     # Radiant Pandava Day 1 Commander white-ivory dhoti
        "garment_shade": "#d4c8aa",
        "garment_hi": "#faf4e4",
        "trim": "#ecc04c",        # Radiant temple-gold commander trim
        "blouse": "#f0e8d2",      # Radiant white-and-gold commander kavacha armour
        "drape": "#ebe0c4",       # Luminous ivory-gold commander cape
        "halo_inner": "#fcf6d4",
        "halo_outer": "#e4b242",
        "crown_base": "#ece2c8",  # Radiant white-and-gold commander crown
        "crown_shade": "#b8a67e",
    },
    "yudhishthira": {
        "skin": "#e4b684",        # Serene golden-wheat Dharmaraja skin
        "skin_shade": "#be8e5c",
        "hair": "#2b1e18",
        "garment": "#e6b446",     # Royal saffron-gold Pandava dhoti
        "garment_shade": "#b88420",
        "garment_hi": "#f6d478",
        "trim": "#b83024",        # Auspicious crimson-gold zari border
        "blouse": "#d8a43e",      # Royal saffron-gold Dharmaraja kavacha
        "drape": "#e8d8b2",       # Serene ivory-saffron royal uttariya
        "halo_inner": "#fcf2c4",
        "halo_outer": "#e2a438",
        "crown_base": "#eab844",  # Tall royal Dharmaraja golden crown
        "crown_shade": "#b47c1e",
    },
}


USAGE_NOTES: Dict[str, Any] = {
    "version": "99.0.0",
    "when_to_use": (
        "Use birdseye_characters_40_60 whenever a shot tilts upward to an elevated 40° "
        "high-angle or steep 60° bird's-eye camera looking down on mythological deities, "
        "Mahabharata Day 1 heroes, or asura warriors across all 27 supported canons (Durga, "
        "Shiva, Vishnu, Rama, Hanuman, Ravana, Mahisha, Kali, Krishna, Ganesha, Kartikeya, "
        "Indra, Brahma, Saraswati, Arjuna, Sita, Draupadi, Narada, Karna, Bhima, Bhishma, "
        "Abhimanyu, Drona, Duryodhana, Shalya, Shweta, Yudhishthira)—especially elevated 40° & 60° "
        "female saree kicks (nivi & veeragachche with billowing pleats, zari hem arcs, "
        "spiralling pallu, and payal sparkles), smooth 2 <-> 4 <-> 8 dynamic radial arm "
        "manifestation/retraction (manifest_t / retract_t) in a warm-gold mandala halo, "
        "overhead weapon-reach smear arcs, Ravana's 10-head radial crown arc, Brahma's "
        "4-head cardinal crown cluster, Narada's top-down jata bun & Mahati Veena, "
        "concentric crater shockwaves, or two-fighter aerial duels with clash sparks."
    ),
    "avoid_when": (
        "Avoid birdseye_characters_40_60 for eye-level dialogue close-ups, lip-sync facial "
        "acting, or pure side-profile walks where full facial expressions and horizontal "
        "posture are the focus (use 'crayon_human', 'human_face_control', or 'combat_motion' instead)."
    ),
    "recommended_views": {
        "high_angle_40": (
            "40° elevated high-angle establishing or combat shot: preserves brow/eyes/nose "
            "readability under the crown rim while revealing concentric crown rings, broad "
            "foreshortened shoulders tapering to hips, and flared sari/dhoti hem."
        ),
        "birdseye_60": (
            "60° steep bird's-eye dramatic overhead shot: emphasizes sculpted concentric "
            "kirita-mukuta / jatamukuta / 6-point Kartikeya / 4-head Brahma / 10-head Ravana "
            "crown clusters, Kali's dark-indigo hair fan, Ganesha's broad elephant ears and "
            "curved trunk, Krishna's mor-pankh crest, radial 360° weapon wheel with sweeping "
            "motion smears, and pitch-accurate sin(pitch) grounded elliptical drop shadows."
        ),
        "tilt_sweep_40_to_60": (
            "Continuous animated camera crane tilt from 40° to 60° during a weapon unleash, "
            "multi-arm fan, or shockwave crater impact with zero popping or clipping."
        ),
    },
    "pantheon_canons": {
        "v73_core": ["durga", "shiva", "vishnu", "rama", "hanuman", "ravana", "mahisha"],
        "v74_expanded": [
            "kali (dark-indigo hair fan, skull garland, crimson khadga)",
            "krishna (peacock-feather mor-pankh crest, golden pitambara, bansuri flute)",
            "ganesha (broad elephant ears, curved overhead trunk, golden mukuta, modak bowl)",
            "kartikeya (6-pointed radiant crown, golden Vel spear)",
            "indra (tall Kirita crown, crackling amber Vajra)",
            "brahma (4-head radial crown cluster at 60°, Veda scroll, kamandalu)",
            "saraswati (white-ivory lotus nivi sari, Saraswati veena)",
            "arjuna (Kiriti diadem, Gandiva bow, Akshaya quiver)",
        ],
        "v75_fresh_cast": [
            "sita (saffron-marigold lotus nivi sari, jasmine gajra hair bun, Mithila tiara, lotus & diya)",
            "draupadi (garnet-gold Panchali sari, unbound wavy dark-sepia locks, yajna ember flame, saree-kick ready)",
            "narada (top-down coiled jata bun, Mahati Veena with musical ripples, kartal clappers, saffron uttariya)",
        ],
        "v96_mahabharata_day1_cast": [
            "bhishma (white-silver braided beard/hair crest, white-and-gold kavacha, silver-gold crown, tall celestial bow)",
            "abhimanyu (youthful Pandava saffron-gold armour, crescent diadem, war bow & spinning chakra)",
            "drona (silver sage topknot & beard, ivory yajnopavita, saffron uttariya, golden war bow)",
            "duryodhana (crimson-gold Kuru spiked armour, tall royal crown, heavy golden gada mace & shield)",
            "shalya (bronze-crimson Madra war armour, bronze-gold war crown, forged war spear & bow)",
            "shweta (radiant white-and-gold Pandava Day 1 Commander armour, commander crown, tall bow & dual quivers)",
            "yudhishthira (royal saffron-gold Dharmaraja kavacha, tall golden crown, Dharma spear & shield)",
        ],
    },
    "v75_upgrades": {
        "overhead_saree_kicks": (
            "saree_kick upgraded across both nivi and veeragachche drapes for Durga, Kali, "
            "Draupadi, Sita, and Saraswati: foreshortened kicking leg extends cleanly outside "
            "parted billowing elliptical silk pleats with sweeping golden zari hem arcs, "
            "spiralling counter-motion pallu ribbon, and golden payal strike sparkles (zero clipping)."
        ),
        "dynamic_arm_manifestation": (
            "Pass manifest_t (0.0 -> 1.0) or retract_t (1.0 -> 0.0) to render_birdseye_character_svg, "
            "birdseye_character_frame, or birdseye_duel_40_60_frame to smoothly manifest/retract "
            "2 <-> 4 <-> 8 arms radiating around foreshortened shoulders in a warm-gold mandala halo."
        ),
        "duel_clash_upgrade": (
            "birdseye_duel_40_60_frame adds richer grounded contact shadows under both fighters "
            "and multi-layered 360° overhead clash sparks, shockwave rings, and hot ember streaks."
        ),
    },
    "v83_upgrades": {
        "foreshortened_3d_taper": (
            "True 40° high-angle and 60° steep bird's-eye overhead perspective with stronger "
            "elevation scaling, inter-tier cast shadows (crown-to-brow, head-to-shoulders, "
            "torso-to-hips), and sculpted tapered 3D limbs with keyura armlets & kankana bangles."
        ),
        "overhead_kavacha_pauldrons": (
            "Sculpted overhead kavacha breastplates, domed layered skandha shoulder pauldrons, "
            "and lamellar waist tassets for Karna (Surya Kavacha + Kundala), Arjuna (Pandava "
            "lamellar kavacha), Ravana (imperial ridged Asura armour), Indra, Kartikeya, and Mahisha."
        ),
        "multi_arm_4_6_8_10_spread": (
            "Crisp top-down radial 4/6/8/10-arm spreads (Shiva 4, Vishnu 4, Durga 8, Ravana 10) "
            "with depth-ordered overlap and smooth 2 <-> 4 <-> 6 <-> 8 <-> 10 manifest_t support."
        ),
        "banarasi_kanchipuram_drapes": (
            "Undulating pleated silk sari & dhoti hem ellipses with double zari korvai temple "
            "borders, Banarasi gold butti weave dots, cel-shaded fold troughs, and variable-width "
            "billowing 3D pallu/uttariya ribbons casting soft shadows onto the ground plane."
        ),
        "grounded_sun_contact_shadows": (
            "Two-part grounded contact occlusion ovals directly beneath each planted foot plus "
            "directional sun-cast body/drape/weapon-spread shadows eliminating any flat 2D sticker look."
        ),
    },
    "v86_upgrades": {
        "overhead_saree_and_spinning_kicks": (
            "Upgraded overhead saree_kick and new spinning_kick poses at 40° & 60° for Durga, "
            "Kali, Draupadi (plus Sita & Saraswati) supporting Banarasi (nivi), Nauvari (nauvari), "
            "and Veeragachche drapes: foreshortened swirling elliptical pleat arcs, woven golden "
            "korvai temple-triangle zari hem sweep, sculpted variable-width trailing pallu spiral "
            "with ground shadow & tassels, unobstructed arm counter-balance, and crisp grounded "
            "pivot-foot contact shadow with rotational dust-torque ring."
        ),
        "brahma_four_head_lotus_quartet": (
            "Upgraded Brahma's 4-head top-down Chaturmukha cluster into a crisp 4-directional "
            "cardinal lotus-crown quartet (North/South/East/West) united by an 8-petal Brahma-Kamal "
            "lotus collar, outward-facing directional beards/ears, lotus-petal scalloped crown rims, "
            "and clean radial separation across 40° and 60° crane-up tilts."
        ),
        "hanuman_bhima_aerial_gada_leap": (
            "Added Bhima canon (20th pantheon canon) and new leap_smash action for Hanuman, Bhima, "
            "and warriors: elevates the entire airborne figure in true 3D z-altitude with tucked "
            "aerial legs, overhead two-handed/soaring Gada smash smear arc, vertical ascent speed "
            "lines, and true nadir altitude shadow separation pinned directly on the z=0 ground plane."
        ),
        "crane_up_tilt_continuity": (
            "Continuous 40° -> 60° camera crane-up tilt across saree_kick, spinning_kick, "
            "Brahma 4-head quartet, and leap_smash with zero popping, zero border clipping, "
            "zero duplicate SVG IDs, and 100% warm-crayon palette compliance."
        ),
    },
    "v96_upgrades": {
        "mahabharata_day1_aerial_cast": (
            "Added 7 native 40° & 60° Mahabharata Day 1 heroes (bhishma, abhimanyu, drona, "
            "duryodhana, shalya, shweta, yudhishthira) alongside existing krishna, arjuna, "
            "bhima, and karna—each with bespoke overhead regalia, armour/kavacha, silver "
            "braided beards/topknots, crescent diadem, Kuru spiked pauldrons, tall bows, and spears."
        ),
        "hd_anime_rim_lighting_and_cast_shadows": (
            "Added subtle golden Kurukshetra rim-light crescents along crown tops, shoulder "
            "pauldrons, tapered limbs, and weapon edges plus crisp two-tier inter-tier cast "
            "shadows (crown-to-brow, head-to-shoulders, pauldron-to-arm, torso-to-hips) so "
            "40° and 60° overhead cuts pop like high-budget 1080p Japanese anime battle frames."
        ),
    },
    "v99_upgrades": {
        "aerial_proportion_and_headwear_harmony": (
            "Eliminated flattened oval-sticker heads, disconnected foreshortened shoulders/arms, "
            "and rigid circular skirt blobs across 40° (high_angle_40) and 60° (birdseye_60): "
            "sculpted 3D cranial-to-jaw head silhouettes, sleek waisted v98 Kirita crowns with "
            "filigree diadem rims, Krishna's natural S-curved Mor-Pankh peacock feather quill "
            "with layered barbs over a sleek patta headband, and Shiva's organic coiled Jata "
            "dreadlocks with a luminous sculpted crescent moon and delicate Ganga cascade."
        ),
        "anatomical_shoulders_drape_and_stride": (
            "Added sculpted deltoid-to-torso shoulder yokes, organic Bézier-contoured upper/lower "
            "arms with fixed archer draw-arm depth ordering, asymmetric wind-and-stride-responsive "
            "dhoti/sari pleat folds, shoulder-anchored S-wave pallu/uttariya wind sweep, grounded "
            "directional drop shadows, and smooth walking/combat stride leg separation ('walk' action)."
        ),
        "agent_ergonomics": (
            "Added forgiving AERIAL_CHAR_ALIASES, AERIAL_POSE_ALIASES, AERIAL_CAMERA_ALIASES, "
            "normalize_aerial_character(...), normalize_aerial_camera(...), normalize_aerial_pose(...) "
            "with difflib typo hints, list_aerial_characters(), and one-line render_aerial_hero("
            "canon, camera='high_angle_40', pose='heroic', phase=0.5, ...) with full NaN/Inf safety "
            "and 100% backward compatibility."
        ),
    },
    "recommended_sfx": {
        "durga_multi_arm_fan": ["weapon_summon_shimmer", "shankha_conch_blow", "blade_slash_whoosh"],
        "kali_khadga_sweep": ["blade_slash_whoosh", "fire_whoosh_ignite", "impact_thunder_thump"],
        "krishna_bansuri_chakra": ["weapon_summon_shimmer", "shankha_conch_blow"],
        "ganesha_blessing": ["shankha_conch_blow", "weapon_summon_shimmer"],
        "indra_vajra_strike": ["vajra_lightning_crack", "impact_thunder_thump", "astra_charge_hum"],
        "kartikeya_vel_strike": ["blade_slash_whoosh", "weapon_summon_shimmer", "impact_thunder_thump"],
        "shiva_trishula_strike": ["astra_charge_hum", "impact_thunder_thump", "vajra_lightning_crack"],
        "saree_kick": ["kick_whoosh_impact", "blade_slash_whoosh", "impact_thunder_thump"],
        "spinning_kick": ["kick_whoosh_impact", "blade_slash_whoosh", "weapon_summon_shimmer"],
        "leap_smash": ["mace_swing_whoosh", "impact_thunder_thump", "earth_quake_rumble"],
        "crane_up_reveal": ["shankha_conch_blow", "weapon_summon_shimmer", "astra_charge_hum"],
        "birdseye_duel": ["blade_slash_whoosh", "impact_thunder_thump", "fire_whoosh_ignite", "shankha_conch_blow"],
        "mahabharata_day1_clash": ["shankha_conch_blow", "bow_twang_release", "mace_swing_whoosh", "impact_thunder_thump"],
    },
}


# ---------------------------------------------------------------------------
# Numeric Safety & 3D-to-2D Foreshortening Projection Helpers
# ---------------------------------------------------------------------------

def _safe_float(val: Any, default: float, lo: Optional[float] = None, hi: Optional[float] = None) -> float:
    try:
        f = float(val)
        if not math.isfinite(f):
            f = default
    except (TypeError, ValueError):
        f = default
    if lo is not None and f < lo:
        f = lo
    if hi is not None and f > hi:
        f = hi
    return f


def _clean_token(raw: Any) -> str:
    s = str(raw or "").strip().lower()
    s = s.replace("°", "deg").replace("'", "").replace("’", "")
    s = re.sub(r"[\s\-]+", "_", s)
    s = re.sub(r"[^a-z0-9_]+", "", s)
    return s.strip("_")


def list_aerial_characters() -> List[str]:
    """Return all 27 canonical aerial character keys supported at 40° & 60°."""
    return list(SUPPORTED_CANONS)


def normalize_aerial_character(name: Any, fallback: Optional[str] = None) -> str:
    """
    Resolve a character name or epithet (e.g., 'Shri Rama', 'Mahadev', 'Kanha', 'Maa Durga')
    to its canonical key in SUPPORTED_CANONS. Provides difflib typo hints on unknown input
    unless a fallback is explicitly supplied.
    """
    key = _clean_token(name)
    if key in CANON_PALETTES:
        return key
    if key in AERIAL_CHAR_ALIASES:
        return AERIAL_CHAR_ALIASES[key]
    # Strip common honorific prefixes
    for pref in ("lord_", "shri_", "sri_", "maa_", "devi_", "bhagwan_", "maharaj_", "maharaja_", "acharya_", "king_", "prince_"):
        if key.startswith(pref):
            stripped = key[len(pref):]
            if stripped in CANON_PALETTES:
                return stripped
            if stripped in AERIAL_CHAR_ALIASES:
                return AERIAL_CHAR_ALIASES[stripped]
    if fallback is not None:
        return fallback
    vocab = sorted(set(SUPPORTED_CANONS) | set(AERIAL_CHAR_ALIASES.keys()))
    matches = difflib.get_close_matches(key, vocab, n=3, cutoff=0.52)
    hint = f" Did you mean: {', '.join(matches)}?" if matches else ""
    raise ValueError(
        f"Unknown aerial character {name!r}.{hint} "
        f"Use list_aerial_characters() to inspect all {len(SUPPORTED_CANONS)} supported canons."
    )


def normalize_aerial_pose(pose: Any, fallback: Optional[str] = None) -> str:
    """
    Resolve a pose/action name or alias (e.g., 'heroic', 'walk', 'attack', 'kick')
    to a canonical action in SUPPORTED_ACTIONS with difflib typo hints.
    """
    key = _clean_token(pose)
    if key in SUPPORTED_ACTIONS:
        return key
    if key in AERIAL_POSE_ALIASES:
        return AERIAL_POSE_ALIASES[key]
    if fallback is not None:
        return fallback
    vocab = sorted(set(SUPPORTED_ACTIONS) | set(AERIAL_POSE_ALIASES.keys()))
    matches = difflib.get_close_matches(key, vocab, n=3, cutoff=0.52)
    hint = f" Did you mean: {', '.join(matches)}?" if matches else ""
    raise ValueError(
        f"Unknown aerial pose/action {pose!r}.{hint} "
        f"Valid poses: {', '.join(SUPPORTED_ACTIONS)} (or aliases like 'heroic', 'stride', 'attack')."
    )


def normalize_aerial_camera(camera: Any, fallback: Optional[float] = None) -> float:
    """
    Resolve a camera pitch preset, alias, or angle in degrees (25°–75°) with NaN/Inf safety
    and difflib typo hints for unknown preset names.
    """
    if isinstance(camera, (int, float)) and not isinstance(camera, bool):
        return _safe_float(camera, 40.0 if fallback is None else fallback, 25.0, 75.0)
    if camera is None:
        return 40.0 if fallback is None else fallback
    raw_str = str(camera).strip()
    key = _clean_token(raw_str)
    if key in PITCH_PRESETS:
        return PITCH_PRESETS[key]
    if key in AERIAL_CAMERA_ALIASES:
        return AERIAL_CAMERA_ALIASES[key]
    # Try parsing numeric string like "45", "52.5", "60°", "40deg"
    num_str = raw_str.lower().replace("°", "").replace("deg", "").strip()
    try:
        val = float(num_str)
        if math.isfinite(val):
            return max(25.0, min(75.0, val))
        return 40.0 if fallback is None else fallback
    except ValueError:
        pass
    if fallback is not None:
        return fallback
    vocab = sorted(set(PITCH_PRESETS.keys()) | set(AERIAL_CAMERA_ALIASES.keys()))
    matches = difflib.get_close_matches(key, vocab, n=3, cutoff=0.50)
    hint = f" Did you mean: {', '.join(matches)}?" if matches else ""
    raise ValueError(
        f"Unknown aerial camera {camera!r}.{hint} "
        f"Use 'high_angle_40', 'birdseye_60', 'crane_50', or a pitch angle in degrees (25..75)."
    )


def _resolve_pitch(camera_pitch_deg: Union[float, int, str]) -> float:
    return normalize_aerial_camera(camera_pitch_deg, fallback=40.0)


def _fmt(v: float) -> str:
    if not math.isfinite(v):
        return "0"
    return f"{v:.1f}"


class _BirdseyeProj:
    """
    Continuous orthographic-with-foreshortening 3D->2D camera projector.

    Coordinate frame (character local units, ~160u tall):
      - x3: lateral right (+) / left (-)
      - y3: ground depth toward viewer (+) / away (-)
      - z3: vertical elevation above ground plane (0 = feet, 155 = crown tip)
    """

    def __init__(self, pitch_deg: float, facing: int = 1):
        self.pitch_deg = _resolve_pitch(pitch_deg)
        self.rad = math.radians(self.pitch_deg)
        self.cos_p = math.cos(self.rad)
        self.sin_p = math.sin(self.rad)
        # Normalized steepness: 0.0 at 40 deg, 1.0 at 60 deg
        self.t_steep = max(0.0, min(1.0, (self.pitch_deg - 40.0) / 20.0))
        self.facing = -1 if int(_safe_float(facing, 1)) < 0 else 1

    def persp(self, z3: float) -> float:
        """True overhead perspective magnification: crown/shoulders closer to camera than feet."""
        return 1.0 + 0.00205 * z3 * self.sin_p

    def pt(self, x3: float, y3: float, z3: float) -> Tuple[float, float]:
        p = self.persp(z3)
        sx = x3 * self.facing * p
        sy = y3 * self.sin_p * p - z3 * self.cos_p
        return (sx, sy)

    def ellipse_radii(self, rx: float, ry: float, z3: float = 0.0) -> Tuple[float, float]:
        """Horizontal circle/ellipse at height z3 projected onto screen."""
        p = self.persp(z3)
        return (rx * p, ry * self.sin_p * p)

    def sun_shadow_pt(self, x3: float, y3: float, z3: float) -> Tuple[float, float]:
        """Project an elevated 3D point onto the z=0 ground plane along a warm late-afternoon sun ray."""
        sun_k = 0.34 * (1.10 - 0.38 * self.t_steep)
        gx = x3 + z3 * sun_k
        gy = y3 + z3 * 0.22 * (1.05 - 0.25 * self.t_steep)
        return self.pt(gx, gy, 0.0)


# ---------------------------------------------------------------------------
# Modular Weapon & Sacred Prop Renderers (Foreshortened Overhead / High-Angle)
# ---------------------------------------------------------------------------

def _draw_weapon(
    wtype: str,
    hx: float,
    hy: float,
    angle_deg: float,
    scale: float,
    phase: float,
    uid: str,
) -> str:
    """Render a crisp hand-drawn mythological weapon or sacred icon anchored at hand (hx, hy)."""
    s = scale
    parts: List[str] = [
        f'<g transform="translate({_fmt(hx)},{_fmt(hy)}) rotate({_fmt(angle_deg)}) scale({_fmt(s)})">'
    ]
    if wtype == "trishula":
        parts.append(
            f'<line x1="0" y1="36" x2="0" y2="-48" stroke="{WOOD_DARK}" stroke-width="5.6" stroke-linecap="round"/>'
            f'<line x1="0" y1="36" x2="0" y2="-48" stroke="{GOLD}" stroke-width="2.8" stroke-linecap="round"/>'
            f'<path d="M-17,-46 Q0,-35 17,-46" fill="none" stroke="{GOLD_DEEP}" stroke-width="5.4" stroke-linecap="round"/>'
            f'<path d="M-17,-46 Q0,-35 17,-46" fill="none" stroke="{GOLD}" stroke-width="2.8" stroke-linecap="round"/>'
            f'<path d="M-5,-44 L0,-80 L5,-44 Z" fill="{STEEL}" stroke="{INK}" stroke-width="2.3" stroke-linejoin="round"/>'
            f'<path d="M-16,-45 Q-23,-60 -13,-73 Q-12,-58 -8,-45 Z" fill="{STEEL}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
            f'<path d="M16,-45 Q23,-60 13,-73 Q12,-58 8,-45 Z" fill="{STEEL}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
            f'<path d="M0,-38 Q11,-31 18,-22" fill="none" stroke="{CRIMSON}" stroke-width="3.5" stroke-linecap="round"/>'
            f'<circle cx="0" cy="-44" r="4.5" fill="{RUBY}" stroke="{INK}" stroke-width="1.9"/>'
        )
    elif wtype == "chakra":
        spin = (phase * 360.0) % 360.0
        spokes = []
        for k in range(12):
            a = math.radians(k * 30.0)
            x1, y1 = math.cos(a) * 8.0, math.sin(a) * 8.0
            x2, y2 = math.cos(a) * 20.0, math.sin(a) * 20.0
            tx, ty = math.cos(a + 0.14) * 26.0, math.sin(a + 0.14) * 26.0
            spokes.append(
                f'<line x1="{_fmt(x1)}" y1="{_fmt(y1)}" x2="{_fmt(x2)}" y2="{_fmt(y2)}" stroke="{GOLD_DEEP}" stroke-width="2.2"/>'
                f'<path d="M{_fmt(x2)},{_fmt(y2)} L{_fmt(tx)},{_fmt(ty)} L{_fmt(math.cos(a+0.28)*18)},{_fmt(math.sin(a+0.28)*18)} Z" '
                f'fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'
            )
        parts.append(
            f'<g transform="translate(0,-24) rotate({_fmt(spin)})">'
            f'<circle cx="0" cy="0" r="25" fill="{SAFFRON}" opacity="0.28"/>'
            f'<circle cx="0" cy="0" r="19" fill="none" stroke="{GOLD}" stroke-width="5.2"/>'
            f'<circle cx="0" cy="0" r="19" fill="none" stroke="{INK}" stroke-width="2.0"/>'
            + "".join(spokes)
            + f'<circle cx="0" cy="0" r="7.5" fill="{CRIMSON}" stroke="{INK}" stroke-width="2.0"/>'
            f'<circle cx="0" cy="0" r="3.2" fill="{CREAM}"/>'
            f'</g>'
        )
    elif wtype == "gada":
        parts.append(
            f'<line x1="0" y1="22" x2="0" y2="-30" stroke="{GOLD_DEEP}" stroke-width="5.6" stroke-linecap="round"/>'
            f'<line x1="0" y1="22" x2="0" y2="-30" stroke="{GOLD}" stroke-width="2.8" stroke-linecap="round"/>'
            f'<ellipse cx="0" cy="-43" rx="15.5" ry="17.5" fill="{GOLD}" stroke="{INK}" stroke-width="2.4"/>'
            f'<path d="M-13,-44 A13.5,15.5 0 0,1 6,-57" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="3.6" stroke-linecap="round" opacity="0.88"/>'
            f'<path d="M-11,-46 A11.5,13.5 0 0,1 3,-55" fill="none" stroke="{CREAM}" stroke-width="1.8" stroke-linecap="round" opacity="0.92"/>'
            f'<path d="M-12,-43 Q0,-57 12,-43" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.2" stroke-linecap="round"/>'
            f'<line x1="-14" y1="-43" x2="14" y2="-43" stroke="{GOLD_DEEP}" stroke-width="2.4"/>'
            f'<circle cx="0" cy="-60" r="4.4" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.8"/>'
        )
    elif wtype == "sword":
        parts.append(
            f'<rect x="-9" y="-4" width="18" height="4.8" rx="2" fill="{GOLD}" stroke="{INK}" stroke-width="1.9"/>'
            f'<line x1="0" y1="0" x2="0" y2="14" stroke="{WOOD_DARK}" stroke-width="4.4" stroke-linecap="round"/>'
            f'<path d="M-4,-4 Q-8,-34 7,-65 Q13,-35 5,-4 Z" fill="{STEEL}" stroke="{INK}" stroke-width="2.3" stroke-linejoin="round"/>'
            f'<path d="M-3,-8 Q-6,-34 6,-62" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.6" stroke-linecap="round" opacity="0.82"/>'
            f'<path d="M0,-8 Q-2,-30 6,-54" fill="none" stroke="{CREAM}" stroke-width="1.8" stroke-linecap="round"/>'
        )
    elif wtype == "khadga":
        # Kali's fierce wide-tipped curved crimson sacrificial sword
        parts.append(
            f'<rect x="-10" y="-4" width="20" height="5.4" rx="2.2" fill="{GOLD}" stroke="{INK}" stroke-width="2.0"/>'
            f'<line x1="0" y1="1" x2="0" y2="16" stroke="{WOOD_DARK}" stroke-width="4.8" stroke-linecap="round"/>'
            f'<circle cx="0" cy="18" r="4.2" fill="{GOLD}" stroke="{INK}" stroke-width="1.8"/>'
            f'<path d="M-5,-4 Q-10,-32 -2,-56 Q10,-72 22,-60 Q14,-44 10,-28 Q9,-14 6,-4 Z" '
            f'fill="{CRIMSON}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<path d="M-2,-8 Q-5,-32 4,-54 Q11,-61 17,-57" fill="none" stroke="{CRIMSON_LIGHT}" stroke-width="3.0" stroke-linecap="round"/>'
            f'<path d="M4,-10 Q3,-30 10,-48" fill="none" stroke="{IVORY}" stroke-width="1.8" stroke-linecap="round" opacity="0.78"/>'
            f'<circle cx="7" cy="-46" r="2.8" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.2"/>'
        )
    elif wtype == "bansuri":
        # Krishna's warm bamboo flute with finger holes, red silk wrap & golden tassel
        parts.append(
            f'<line x1="-38" y1="-4" x2="40" y2="-4" stroke="{INK}" stroke-width="10.2" stroke-linecap="round"/>'
            f'<line x1="-38" y1="-4" x2="40" y2="-4" stroke="{BAMBOO}" stroke-width="6.4" stroke-linecap="round"/>'
            f'<line x1="-36" y1="-5.6" x2="38" y2="-5.6" stroke="{CREAM}" stroke-width="1.6" stroke-linecap="round" opacity="0.75"/>'
            f'<rect x="-26" y="-8" width="5" height="8" rx="1.5" fill="{CRIMSON}" stroke="{INK}" stroke-width="1.2"/>'
            f'<rect x="26" y="-8" width="5" height="8" rx="1.5" fill="{CRIMSON}" stroke="{INK}" stroke-width="1.2"/>'
            f'<circle cx="-12" cy="-4" r="1.8" fill="{INK}"/>'
            f'<circle cx="-4" cy="-4" r="1.8" fill="{INK}"/>'
            f'<circle cx="4" cy="-4" r="1.8" fill="{INK}"/>'
            f'<circle cx="12" cy="-4" r="1.8" fill="{INK}"/>'
            f'<circle cx="20" cy="-4" r="1.8" fill="{INK}"/>'
            f'<path d="M36,-2 Q44,6 40,16" fill="none" stroke="{GOLD}" stroke-width="2.6" stroke-linecap="round"/>'
            f'<circle cx="40" cy="17" r="3.4" fill="{CRIMSON}" stroke="{INK}" stroke-width="1.4"/>'
        )
    elif wtype == "modak_bowl":
        # Ganesha's golden bowl heaped with warm saffron-ivory steamed modaks
        parts.append(
            f'<path d="M-20,-10 C-20,6 -10,14 0,14 C10,14 20,6 20,-10 Z" fill="{GOLD}" stroke="{INK}" stroke-width="2.3" stroke-linejoin="round"/>'
            f'<ellipse cx="0" cy="-10" rx="20" ry="6.5" fill="{GOLD_DEEP}" stroke="{INK}" stroke-width="2.0"/>'
            f'<path d="M-12,-10 Q-7,-26 -2,-10 Z" fill="{IVORY}" stroke="{INK}" stroke-width="1.7" stroke-linejoin="round"/>'
            f'<path d="M2,-10 Q7,-26 12,-10 Z" fill="{IVORY}" stroke="{INK}" stroke-width="1.7" stroke-linejoin="round"/>'
            f'<path d="M-6,-12 Q0,-31 6,-12 Z" fill="{CREAM}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="-21" r="2.2" fill="{SAFFRON}"/>'
        )
    elif wtype == "vel":
        # Kartikeya's iconic radiant leaf-shaped golden Vel spear with crimson tassel
        parts.append(
            f'<line x1="0" y1="38" x2="0" y2="-36" stroke="{WOOD_DARK}" stroke-width="6.0" stroke-linecap="round"/>'
            f'<line x1="0" y1="38" x2="0" y2="-36" stroke="{GOLD}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<ellipse cx="0" cy="-36" rx="7.5" ry="4.5" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.8"/>'
            f'<path d="M0,-38 C-16,-44 -14,-66 0,-86 C14,-66 16,-44 0,-38 Z" '
            f'fill="{GOLD}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<path d="M0,-44 C-7,-49 -6,-64 0,-77 C6,-64 7,-49 0,-44 Z" '
            f'fill="{GOLD_BRIGHT}" stroke="{GOLD_DEEP}" stroke-width="1.5"/>'
            f'<line x1="0" y1="-44" x2="0" y2="-78" stroke="{CREAM}" stroke-width="1.9" stroke-linecap="round"/>'
            f'<path d="M-2,-33 Q-14,-24 -16,-12" fill="none" stroke="{CRIMSON}" stroke-width="3.6" stroke-linecap="round"/>'
            f'<circle cx="0" cy="-56" r="3.4" fill="{RUBY}" stroke="{INK}" stroke-width="1.4"/>'
        )
    elif wtype == "vajra":
        # Indra's crackling amber double-ended thunderbolt with animated lightning arcs
        spark_j = math.sin(phase * math.tau * 2.0) * 3.5
        parts.append(
            f'<circle cx="0" cy="-16" r="28" fill="{AMBER_ARC}" opacity="0.24"/>'
            f'<rect x="-5.5" y="-24" width="11" height="16" rx="4" fill="{GOLD_DEEP}" stroke="{INK}" stroke-width="2.0"/>'
            f'<circle cx="0" cy="-16" r="6.2" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="2.0"/>'
            # Top 3-prong thunder head
            f'<path d="M0,-24 L-12,-40 L-6,-56 L0,-44 L6,-56 L12,-40 Z" fill="{GOLD}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
            f'<path d="M-3,-26 L0,-62 L3,-26 Z" fill="{AMBER_ARC}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
            # Bottom 3-prong thunder head
            f'<path d="M0,-8 L-12,8 L-6,24 L0,12 L6,24 L12,8 Z" fill="{GOLD}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
            f'<path d="M-3,-6 L0,30 L3,-6 Z" fill="{AMBER_ARC}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
            # Warm crackling amber lightning arcs
            f'<polyline points="-18,-48 -24,-34 -16,-24 -22,-10" fill="none" stroke="{AMBER_ARC}" stroke-width="3.0" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<polyline points="18,-46 25,-32 16,-20 22,-8" fill="none" stroke="{CREAM}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<polyline points="-14,{_fmt(-58+spark_j)} 0,-68 14,{_fmt(-56-spark_j)}" fill="none" stroke="{EMBER}" stroke-width="2.4" stroke-linecap="round"/>'
        )
    elif wtype == "veena":
        # Saraswati's ornate long Saraswati Veena with twin gourds & carved yali scroll
        parts.append(
            f'<line x1="-44" y1="8" x2="46" y2="-28" stroke="{INK}" stroke-width="10.5" stroke-linecap="round"/>'
            f'<line x1="-44" y1="8" x2="46" y2="-28" stroke="{WOOD}" stroke-width="6.2" stroke-linecap="round"/>'
            # Main lower resonator gourd (kudam)
            f'<circle cx="-36" cy="10" r="16.5" fill="{SAFFRON_DEEP}" stroke="{INK}" stroke-width="2.4"/>'
            f'<circle cx="-36" cy="10" r="11.5" fill="{SAFFRON}" stroke="{GOLD_BRIGHT}" stroke-width="1.8"/>'
            f'<circle cx="-36" cy="10" r="4.2" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.3"/>'
            # Upper gourd (tumba)
            f'<circle cx="26" cy="-14" r="10.5" fill="{GOLD_DEEP}" stroke="{INK}" stroke-width="2.1"/>'
            f'<circle cx="26" cy="-14" r="6.2" fill="{GOLD}" stroke="{INK}" stroke-width="1.3"/>'
            # Carved scroll head
            f'<path d="M44,-27 C54,-32 56,-20 48,-16" fill="none" stroke="{GOLD}" stroke-width="4.2" stroke-linecap="round"/>'
            f'<circle cx="48" cy="-16" r="3.4" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.4"/>'
            # Golden strings
            f'<line x1="-30" y1="4" x2="40" y2="-24" stroke="{CREAM}" stroke-width="1.4"/>'
            f'<line x1="-28" y1="8" x2="42" y2="-20" stroke="{GOLD_BRIGHT}" stroke-width="1.2"/>'
        )
    elif wtype == "veda":
        # Sacred palm-leaf Veda manuscript (pothi) tied with crimson cord
        parts.append(
            f'<rect x="-18" y="-18" width="36" height="22" rx="4" fill="{IVORY}" stroke="{INK}" stroke-width="2.2"/>'
            f'<rect x="-16" y="-14" width="32" height="14" rx="2" fill="{PARCHMENT}" stroke="{GOLD_DEEP}" stroke-width="1.4"/>'
            f'<line x1="-12" y1="-10" x2="12" y2="-10" stroke="{INK_SOFT}" stroke-width="1.5"/>'
            f'<line x1="-12" y1="-5" x2="10" y2="-5" stroke="{INK_SOFT}" stroke-width="1.5"/>'
            f'<line x1="0" y1="-18" x2="0" y2="4" stroke="{CRIMSON}" stroke-width="3.6"/>'
            f'<circle cx="0" cy="-7" r="3.2" fill="{GOLD}" stroke="{INK}" stroke-width="1.3"/>'
        )
    elif wtype == "kamandalu":
        # Brahma's sacred golden-copper water pot
        parts.append(
            f'<ellipse cx="0" cy="-4" rx="13.5" ry="15.0" fill="{GOLD}" stroke="{INK}" stroke-width="2.3"/>'
            f'<path d="M-8,-17 L-5,-25 L5,-25 L8,-17 Z" fill="{GOLD_DEEP}" stroke="{INK}" stroke-width="2.0" stroke-linejoin="round"/>'
            f'<path d="M12,-8 Q22,-16 20,-24" fill="none" stroke="{GOLD}" stroke-width="4.2" stroke-linecap="round"/>'
            f'<path d="M-10,-14 Q0,-30 10,-14" fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>'
            f'<circle cx="-4" cy="-7" r="3.0" fill="{CREAM}" opacity="0.72"/>'
        )
    elif wtype == "mala":
        # Prayer bead rosary loop (japa mala)
        beads = []
        for k in range(10):
            a = math.radians(k * 36.0)
            bx = math.cos(a) * 11.5
            by = -12.0 + math.sin(a) * 13.5
            beads.append(f'<circle cx="{_fmt(bx)}" cy="{_fmt(by)}" r="3.2" fill="{SAFFRON_DEEP}" stroke="{INK}" stroke-width="1.4"/>')
        parts.append("".join(beads) + f'<circle cx="0" cy="-26" r="4.0" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.5"/>')
    elif wtype == "ankusha":
        # Elephant goad (Ganesha / Indra)
        parts.append(
            f'<line x1="0" y1="24" x2="0" y2="-46" stroke="{WOOD_DARK}" stroke-width="5.2" stroke-linecap="round"/>'
            f'<line x1="0" y1="24" x2="0" y2="-46" stroke="{GOLD}" stroke-width="2.6" stroke-linecap="round"/>'
            f'<path d="M-3,-44 L0,-66 L3,-44 Z" fill="{STEEL}" stroke="{INK}" stroke-width="2.0"/>'
            f'<path d="M0,-44 Q18,-48 16,-30 Q10,-38 0,-36 Z" fill="{GOLD}" stroke="{INK}" stroke-width="2.1" stroke-linejoin="round"/>'
        )
    elif wtype == "gandiva":
        # Arjuna's celestial ornate Gandiva bow with twin golden lotus tips & aura
        parts.append(
            f'<path d="M-4,-58 Q-32,-28 -16,0 Q-32,28 -4,58" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="11.0" opacity="0.34" stroke-linecap="round"/>'
            f'<path d="M-4,-58 Q-32,-28 -16,0 Q-32,28 -4,58" fill="none" stroke="{INK}" stroke-width="8.0" stroke-linecap="round"/>'
            f'<path d="M-4,-58 Q-32,-28 -16,0 Q-32,28 -4,58" fill="none" stroke="{GOLD}" stroke-width="4.8" stroke-linecap="round"/>'
            f'<path d="M-6,-56 Q-31,-28 -18,0 Q-31,28 -6,56" fill="none" stroke="{CREAM}" stroke-width="1.8" stroke-linecap="round" opacity="0.88"/>'
            f'<path d="M-4,-58 Q-30,-28 -16,0 Q-30,28 -4,58" fill="none" stroke="{CRIMSON}" stroke-width="2.2" stroke-dasharray="7 9" stroke-linecap="round"/>'
            f'<circle cx="-4" cy="-58" r="4.6" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.7"/>'
            f'<circle cx="-4" cy="58" r="4.6" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.7"/>'
            f'<line x1="-4" y1="-56" x2="-4" y2="56" stroke="{CREAM}" stroke-width="2.3"/>'
        )
    elif wtype == "tall_bow":
        # Bhishma & Shweta's towering ivory-and-gold celestial war bow with golden Kurukshetra rim-light
        parts.append(
            f'<path d="M-4,-66 Q-36,-32 -17,0 Q-36,32 -4,66" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="12.0" opacity="0.30" stroke-linecap="round"/>'
            f'<path d="M-4,-66 Q-36,-32 -17,0 Q-36,32 -4,66" fill="none" stroke="{INK}" stroke-width="8.4" stroke-linecap="round"/>'
            f'<path d="M-4,-66 Q-36,-32 -17,0 Q-36,32 -4,66" fill="none" stroke="{IVORY}" stroke-width="5.0" stroke-linecap="round"/>'
            f'<path d="M-6,-64 Q-35,-32 -19,0 Q-35,32 -6,64" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.4" stroke-linecap="round" opacity="0.92"/>'
            f'<path d="M-4,-66 Q-34,-32 -17,0 Q-34,32 -4,66" fill="none" stroke="{GOLD_DEEP}" stroke-width="2.0" stroke-dasharray="6 10" stroke-linecap="round"/>'
            f'<circle cx="-4" cy="-66" r="5.0" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="-4" cy="66" r="5.0" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="-17" cy="0" r="4.2" fill="{GOLD}" stroke="{INK}" stroke-width="1.6"/>'
            f'<line x1="-4" y1="-64" x2="-4" y2="64" stroke="{CREAM}" stroke-width="2.4"/>'
        )
    elif wtype == "spear":
        # Shalya & Yudhishthira's long bronze/gold-shafted war spear with forged steel blade & golden rim-light
        parts.append(
            f'<line x1="0" y1="42" x2="0" y2="-40" stroke="{INK}" stroke-width="6.8" stroke-linecap="round"/>'
            f'<line x1="0" y1="42" x2="0" y2="-40" stroke="{WOOD}" stroke-width="3.8" stroke-linecap="round"/>'
            f'<line x1="-1.0" y1="40" x2="-1.0" y2="-38" stroke="{GOLD_BRIGHT}" stroke-width="1.4" stroke-linecap="round" opacity="0.78"/>'
            f'<ellipse cx="0" cy="-40" rx="6.8" ry="4.0" fill="{GOLD}" stroke="{INK}" stroke-width="1.8"/>'
            f'<path d="M0,-42 C-11,-50 -10,-66 0,-88 C10,-66 11,-50 0,-42 Z" fill="{STEEL}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<path d="M-8,-54 Q-7,-68 0,-85" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.6" stroke-linecap="round" opacity="0.88"/>'
            f'<line x1="0" y1="-46" x2="0" y2="-82" stroke="{CREAM}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<path d="M-2,-36 Q-14,-26 -16,-14" fill="none" stroke="{CRIMSON}" stroke-width="3.4" stroke-linecap="round"/>'
            f'<circle cx="0" cy="-54" r="2.8" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.2"/>'
        )
    elif wtype == "bow":
        parts.append(
            f'<path d="M-2,-48 Q-25,-22 -14,0 Q-25,22 -2,48" fill="none" stroke="{INK}" stroke-width="7.2" stroke-linecap="round"/>'
            f'<path d="M-2,-48 Q-25,-22 -14,0 Q-25,22 -2,48" fill="none" stroke="{WOOD}" stroke-width="4.4" stroke-linecap="round"/>'
            f'<path d="M-4,-46 Q-24,-22 -16,0 Q-24,22 -4,46" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="1.8" stroke-linecap="round" opacity="0.82"/>'
            f'<path d="M-2,-48 Q-23,-22 -14,0 Q-23,22 -2,48" fill="none" stroke="{GOLD}" stroke-width="1.9" stroke-dasharray="6 10" stroke-linecap="round"/>'
            f'<line x1="-2" y1="-46" x2="-2" y2="46" stroke="{IVORY}" stroke-width="2.0"/>'
        )
    elif wtype == "arrow":
        parts.append(
            f'<line x1="0" y1="24" x2="0" y2="-48" stroke="{WOOD}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<path d="M-5.8,-42 L0,-58 L5.8,-42 Z" fill="{STEEL}" stroke="{INK}" stroke-width="1.9" stroke-linejoin="round"/>'
            f'<path d="M-6,22 L0,12 L6,22 L0,18 Z" fill="{CRIMSON}" stroke="{INK}" stroke-width="1.5"/>'
        )
    elif wtype == "shankha":
        parts.append(
            f'<path d="M0,-26 C12,-22 14,-4 6,8 C2,14 -8,10 -10,2 C-12,-10 -8,-22 0,-26 Z" '
            f'fill="{IVORY}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
            f'<path d="M-4,-14 Q4,-10 2,0 Q-2,6 -6,2" fill="none" stroke="{GOLD_DEEP}" stroke-width="1.9" stroke-linecap="round"/>'
        )
    elif wtype == "lotus":
        parts.append(
            f'<line x1="0" y1="12" x2="0" y2="-10" stroke="{EMERALD}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<path d="M0,-10 C-14,-16 -16,-30 -6,-28 C-4,-38 4,-38 6,-28 C16,-30 14,-16 0,-10 Z" '
            f'fill="#e68a92" stroke="{INK}" stroke-width="2.0" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="-22" r="4.5" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.5"/>'
        )
    elif wtype == "damaru":
        parts.append(
            f'<path d="M-11,-18 L11,-18 L3,-4 L11,10 L-11,10 L-3,-4 Z" fill="{SAFFRON}" stroke="{INK}" stroke-width="2.1" stroke-linejoin="round"/>'
            f'<ellipse cx="0" cy="-18" rx="11" ry="3.8" fill="{IVORY}" stroke="{INK}" stroke-width="1.8"/>'
            f'<ellipse cx="0" cy="10" rx="11" ry="3.8" fill="{IVORY}" stroke="{INK}" stroke-width="1.8"/>'
            f'<path d="M3,-4 Q14,-8 15,0" fill="none" stroke="{CRIMSON}" stroke-width="2.0" stroke-linecap="round"/>'
            f'<circle cx="15" cy="1" r="2.6" fill="{GOLD}" stroke="{INK}" stroke-width="1.4"/>'
        )
    elif wtype == "shield":
        parts.append(
            f'<circle cx="0" cy="-12" r="21" fill="{CRIMSON_DEEP}" stroke="{INK}" stroke-width="2.4"/>'
            f'<circle cx="0" cy="-12" r="15" fill="none" stroke="{GOLD}" stroke-width="3.0"/>'
            f'<circle cx="0" cy="-12" r="5.5" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.8"/>'
        )
    elif wtype == "mahati_veena":
        # Narada's iconic long stick-veena (Mahati) with twin carved gourds, golden frets & warm sound ripples
        ripple = 0.5 + 0.5 * math.sin(phase * math.tau * 2.0)
        parts.append(
            f'<line x1="-50" y1="14" x2="52" y2="-32" stroke="{INK}" stroke-width="9.4" stroke-linecap="round"/>'
            f'<line x1="-50" y1="14" x2="52" y2="-32" stroke="{WOOD}" stroke-width="5.2" stroke-linecap="round"/>'
            # Lower & upper carved tumbi gourds
            f'<circle cx="-36" cy="12" r="14.5" fill="{SAFFRON_DEEP}" stroke="{INK}" stroke-width="2.3"/>'
            f'<circle cx="-36" cy="12" r="9.5" fill="{SAFFRON}" stroke="{GOLD_BRIGHT}" stroke-width="1.6"/>'
            f'<circle cx="-36" cy="12" r="3.4" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.2"/>'
            f'<circle cx="30" cy="-18" r="12.0" fill="{GOLD_DEEP}" stroke="{INK}" stroke-width="2.1"/>'
            f'<circle cx="30" cy="-18" r="7.5" fill="{GOLD}" stroke="{GOLD_BRIGHT}" stroke-width="1.4"/>'
            # Carved peacock/scroll finial
            f'<path d="M50,-31 C60,-36 62,-24 54,-20" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="3.8" stroke-linecap="round"/>'
            # Golden strings & frets
            f'<line x1="-32" y1="6" x2="46" y2="-28" stroke="{CREAM}" stroke-width="1.5"/>'
            f'<line x1="-30" y1="10" x2="48" y2="-24" stroke="{GOLD_BRIGHT}" stroke-width="1.2"/>'
            # Warm devotional musical shimmer arcs
            f'<path d="M-8,-14 Q4,-26 16,-18" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.2" opacity="{_fmt(0.45 + 0.45*ripple)}" stroke-linecap="round"/>'
            f'<path d="M-12,-22 Q4,-38 22,-26" fill="none" stroke="{SAFFRON}" stroke-width="1.8" opacity="{_fmt(0.32 + 0.40*ripple)}" stroke-linecap="round"/>'
        )
    elif wtype == "kartal":
        # Narada's wooden devotional clappers (kartal) with brass jingles
        clap = 3.0 * math.sin(phase * math.tau * 2.0)
        parts.append(
            f'<rect x="-12" y="{_fmt(-16 - clap)}" width="24" height="7.5" rx="3" fill="{WOOD}" stroke="{INK}" stroke-width="2.0"/>'
            f'<rect x="-12" y="{_fmt(-4 + clap)}" width="24" height="7.5" rx="3" fill="{WOOD}" stroke="{INK}" stroke-width="2.0"/>'
            f'<circle cx="-5" cy="{_fmt(-12 - clap)}" r="2.6" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.1"/>'
            f'<circle cx="5" cy="{_fmt(-12 - clap)}" r="2.6" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.1"/>'
            f'<circle cx="-5" cy="{_fmt(0 + clap)}" r="2.6" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.1"/>'
            f'<circle cx="5" cy="{_fmt(0 + clap)}" r="2.6" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.1"/>'
        )
    elif wtype == "diya":
        # Auspicious terracotta/golden oil lamp with warm flickering flame (Sita)
        flick = 2.4 * math.sin(phase * math.tau * 2.0)
        parts.append(
            f'<circle cx="0" cy="-16" r="16" fill="{GOLD_BRIGHT}" opacity="0.34"/>'
            f'<path d="M-15,-4 C-12,8 12,8 15,-4 C8,-8 -8,-8 -15,-4 Z" fill="{GOLD}" stroke="{INK}" stroke-width="2.1" stroke-linejoin="round"/>'
            f'<path d="M0,-6 C-7,-12 -6,-22 {_fmt(flick*0.4)},-28 C6,-22 7,-12 0,-6 Z" fill="{EMBER}" stroke="{INK}" stroke-width="1.7" stroke-linejoin="round"/>'
            f'<path d="M0,-8 C-3.5,-13 -3,-18 {_fmt(flick*0.2)},-22 C3,-18 3.5,-13 0,-8 Z" fill="{CREAM}"/>'
        )
    elif wtype == "shakti":
        # Karna's radiant golden-crimson Vasavi Shakti celestial dart
        parts.append(
            f'<circle cx="0" cy="-54" r="20" fill="{AMBER_ARC}" opacity="0.28"/>'
            f'<line x1="0" y1="36" x2="0" y2="-40" stroke="{INK}" stroke-width="6.8" stroke-linecap="round"/>'
            f'<line x1="0" y1="36" x2="0" y2="-40" stroke="{GOLD}" stroke-width="3.6" stroke-linecap="round"/>'
            f'<path d="M-11,-38 L0,-84 L11,-38 L0,-46 Z" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<path d="M-5,-44 L0,-74 L5,-44 Z" fill="{CREAM}"/>'
            f'<path d="M-10,-32 Q-18,-22 -14,-10" fill="none" stroke="{CRIMSON}" stroke-width="3.4" stroke-linecap="round"/>'
            f'<path d="M10,-32 Q18,-22 14,-10" fill="none" stroke="{EMBER}" stroke-width="3.4" stroke-linecap="round"/>'
            f'<circle cx="0" cy="-42" r="4.8" fill="{RUBY}" stroke="{INK}" stroke-width="1.6"/>'
        )
    elif wtype == "axe":
        parts.append(
            f'<line x1="0" y1="28" x2="0" y2="-48" stroke="{WOOD_DARK}" stroke-width="5.8" stroke-linecap="round"/>'
            f'<path d="M0,-44 C18,-56 26,-42 22,-22 C16,-14 6,-20 0,-28 Z" fill="{STEEL_SHADE}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<path d="M0,-44 C-18,-56 -26,-42 -22,-22 C-16,-14 -6,-20 0,-28 Z" fill="{STEEL}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="-36" r="4.5" fill="{GOLD}" stroke="{INK}" stroke-width="1.8"/>'
        )
    else:
        parts.append(
            f'<circle cx="0" cy="-16" r="13" fill="{EMBER}" opacity="0.45"/>'
            f'<path d="M0,-32 C10,-22 12,-10 0,-6 C-12,-10 -10,-22 0,-32 Z" fill="{GOLD_BRIGHT}" stroke="{CRIMSON}" stroke-width="2.0"/>'
        )
    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# Crown / Headgear Renderers (40° Elevated Rim + 60° Sculpted Concentric Rings)
# ---------------------------------------------------------------------------

def _draw_concentric_crown_stack(
    proj: _BirdseyeProj,
    hx3: float,
    hy3: float,
    hz3: float,
    h_scale: float,
    crown_tiers: List[Tuple[float, float, float, str, str]],
    jewel_col: str,
    six_point_crest: bool = False,
    lotus_collar: bool = False,
) -> str:
    """
    Sculpted 3D concentric crown tiers with bevel rings, radial flutes visible at 60°,
    front jewel rosette, and top kalasha finial.
    """
    sub: List[str] = []
    p = proj.persp(hz3) * h_scale

    # Optional 8-petal Brahma-Kamal lotus-petal scalloped rim around crown base
    if lotus_collar and crown_tiers:
        lz = crown_tiers[0][0] - 1.5
        lx_c, ly_c = proj.pt(hx3, hy3 - 2.0, lz)
        lrx, lry = proj.ellipse_radii(crown_tiers[0][1] * 1.24 * h_scale, crown_tiers[0][2] * 1.24 * h_scale, lz)
        irx_l, iry_l = proj.ellipse_radii(crown_tiers[0][1] * 0.78 * h_scale, crown_tiers[0][2] * 0.78 * h_scale, lz)
        for kp in range(8):
            ap = math.radians(kp * 45.0)
            p_in = (lx_c + math.cos(ap) * irx_l, ly_c + math.sin(ap) * iry_l)
            p_tip = (lx_c + math.cos(ap) * lrx, ly_c + math.sin(ap) * lry)
            p_l = (lx_c + math.cos(ap - 0.28) * lrx * 0.90, ly_c + math.sin(ap - 0.28) * lry * 0.90)
            p_r = (lx_c + math.cos(ap + 0.28) * lrx * 0.90, ly_c + math.sin(ap + 0.28) * lry * 0.90)
            sub.append(
                f'<path d="M{_fmt(p_in[0])},{_fmt(p_in[1])} Q{_fmt(p_l[0])},{_fmt(p_l[1])} {_fmt(p_tip[0])},{_fmt(p_tip[1])} '
                f'Q{_fmt(p_r[0])},{_fmt(p_r[1])} {_fmt(p_in[0])},{_fmt(p_in[1])} Z" '
                f'fill="#e69aa0" stroke="{INK}" stroke-width="{_fmt(1.5*h_scale)}" stroke-linejoin="round"/>'
                f'<path d="M{_fmt(p_in[0])},{_fmt(p_in[1])} L{_fmt(p_tip[0])},{_fmt(p_tip[1])}" '
                f'stroke="{GOLD_BRIGHT}" stroke-width="{_fmt(1.1*h_scale)}" opacity="0.82"/>'
            )

    # Optional 6-pointed radiant solar crown base (Kartikeya)
    if six_point_crest:
        bz = hz3 + 12.0
        bx, by = proj.pt(hx3, hy3 - 1.5, bz)
        brx, bry = proj.ellipse_radii(34.0 * h_scale, 31.0 * h_scale, bz)
        irx, iry = proj.ellipse_radii(18.0 * h_scale, 16.5 * h_scale, bz)
        star_pts: List[str] = []
        for k in range(12):
            ang = math.radians(k * 30.0 - 90.0)
            rx_k = brx if k % 2 == 0 else irx
            ry_k = bry if k % 2 == 0 else iry
            star_pts.append(f"{_fmt(bx + math.cos(ang)*rx_k)},{_fmt(by + math.sin(ang)*ry_k)}")
        sub.append(
            f'<polygon points="{" ".join(star_pts)}" fill="{GOLD_BRIGHT}" stroke="{INK}" '
            f'stroke-width="{_fmt(2.2*h_scale)}" stroke-linejoin="round"/>'
        )

    # Sleek v99 Kirita-Mukuta waisted taper (slimmer, sculpted concentric depth, zero chunky donut stack)
    for idx, (tz, trx, try_, col_fill, col_rim) in enumerate(crown_tiers):
        sleek_k = 0.92 - 0.03 * min(idx, 3)
        tx, ty = proj.pt(hx3, hy3 - 2.0, tz)
        erx, ery = proj.ellipse_radii(trx * sleek_k * h_scale, try_ * sleek_k * h_scale, tz)
        if idx > 0:
            pz, prx, pry, _, _ = crown_tiers[idx - 1]
            prev_k = 0.92 - 0.03 * min(idx - 1, 3)
            px0, py0 = proj.pt(hx3, hy3 - 2.0, pz)
            perx, _ = proj.ellipse_radii(prx * prev_k * h_scale, pry * prev_k * h_scale, pz)
            # Subtle concave Kirita-waist curve connecting lower ring to upper ring
            mid_y = (py0 + ty) * 0.5
            mid_rx = (perx + erx) * 0.46
            sub.append(
                f'<path d="M{_fmt(px0 - perx)},{_fmt(py0)} Q{_fmt(px0 - mid_rx)},{_fmt(mid_y)} {_fmt(tx - erx)},{_fmt(ty)} '
                f'L{_fmt(tx + erx)},{_fmt(ty)} Q{_fmt(px0 + mid_rx)},{_fmt(mid_y)} {_fmt(px0 + perx)},{_fmt(py0)} Z" '
                f'fill="{col_fill}" stroke="{INK}" stroke-width="{_fmt(1.8*h_scale)}" stroke-linejoin="round"/>'
            )
            # Right-side shadow facet along the Kirita wall for crisp 3D cylinder modeling
            sub.append(
                f'<path d="M{_fmt(px0 + perx*0.35)},{_fmt(py0)} Q{_fmt(px0 + mid_rx*0.52)},{_fmt(mid_y)} {_fmt(tx + erx*0.35)},{_fmt(ty)} '
                f'L{_fmt(tx + erx)},{_fmt(ty)} Q{_fmt(px0 + mid_rx)},{_fmt(mid_y)} {_fmt(px0 + perx)},{_fmt(py0)} Z" '
                f'fill="{SHADOW_UMBER}" opacity="0.22"/>'
            )
        sub.append(
            f'<ellipse cx="{_fmt(tx)}" cy="{_fmt(ty)}" rx="{_fmt(erx)}" ry="{_fmt(ery)}" '
            f'fill="{col_rim}" stroke="{INK}" stroke-width="{_fmt(1.8*h_scale)}"/>'
        )
        # Subtle inter-tier cast shadow beneath upper crown rings for crisp 3D depth separation
        if idx > 0 and erx > 5.5:
            sub.append(
                f'<path d="M{_fmt(tx - erx*0.90)},{_fmt(ty + ery*0.18)} '
                f'A{_fmt(erx*0.94)},{_fmt(ery*0.92)} 0 0,0 {_fmt(tx + erx*0.90)},{_fmt(ty + ery*0.18)}" '
                f'fill="none" stroke="{SHADOW_UMBER}" stroke-width="{_fmt(2.0*h_scale)}" stroke-linecap="round" opacity="0.30"/>'
            )
        # Sleek sunlit golden rim-light crescent along upper-left crown contour
        if erx > 5.8:
            sub.append(
                f'<path d="M{_fmt(tx - erx*0.90)},{_fmt(ty + ery*0.04)} '
                f'A{_fmt(erx*0.90)},{_fmt(ery*0.90)} 0 0,1 {_fmt(tx + erx*0.28)},{_fmt(ty - ery*0.88)}" '
                f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="{_fmt(2.6*h_scale)}" stroke-linecap="round" opacity="0.76"/>'
                f'<path d="M{_fmt(tx - erx*0.76)},{_fmt(ty + ery*0.06)} '
                f'A{_fmt(erx*0.76)},{_fmt(ery*0.76)} 0 0,1 {_fmt(tx + erx*0.18)},{_fmt(ty - ery*0.74)}" '
                f'fill="none" stroke="{CREAM}" stroke-width="{_fmt(1.5*h_scale)}" stroke-linecap="round" opacity="0.88"/>'
            )
        # Inner concentric bevel groove & delicate filigree flutes
        if idx in (0, 1) and erx > 7.5:
            sub.append(
                f'<ellipse cx="{_fmt(tx)}" cy="{_fmt(ty)}" rx="{_fmt(erx*0.80)}" ry="{_fmt(ery*0.80)}" '
                f'fill="none" stroke="{GOLD_DEEP}" stroke-width="{_fmt(1.2*h_scale)}" opacity="0.72"/>'
            )
            if idx == 0:
                # Refined scalloped patta diadem crest along front hairline
                n_pearls = 8
                for kp in range(n_pearls):
                    ap = math.radians(kp * (360.0 / n_pearls))
                    px_p = tx + math.cos(ap) * erx * 0.90
                    py_p = ty + math.sin(ap) * ery * 0.90
                    sub.append(
                        f'<circle cx="{_fmt(px_p)}" cy="{_fmt(py_p)}" r="{_fmt(1.45*h_scale)}" '
                        f'fill="{CREAM}" stroke="{GOLD_DEEP}" stroke-width="{_fmt(0.75*h_scale)}"/>'
                    )
            if proj.t_steep > 0.22 or idx == 0:
                for sp in range(8):
                    a = math.radians(sp * 45.0)
                    x1 = tx + math.cos(a) * erx * 0.56
                    y1 = ty + math.sin(a) * ery * 0.56
                    x2 = tx + math.cos(a) * erx * 0.92
                    y2 = ty + math.sin(a) * ery * 0.92
                    sub.append(
                        f'<line x1="{_fmt(x1)}" y1="{_fmt(y1)}" x2="{_fmt(x2)}" y2="{_fmt(y2)}" '
                        f'stroke="{INK_SOFT}" stroke-width="{_fmt(1.0*h_scale)}" opacity="{_fmt(0.24 + 0.30*proj.t_steep)}"/>'
                    )

    # Sculpted teardrop front diadem jewel rosette (centered on crown patta)
    jx, jy = proj.pt(hx3, hy3 + 13.5 * h_scale, hz3 + 13.5)
    sub.append(
        f'<path d="M{_fmt(jx)},{_fmt(jy - 4.8*p)} Q{_fmt(jx + 4.2*p)},{_fmt(jy)} {_fmt(jx)},{_fmt(jy + 4.0*p)} '
        f'Q{_fmt(jx - 4.2*p)},{_fmt(jy)} {_fmt(jx)},{_fmt(jy - 4.8*p)} Z" '
        f'fill="{jewel_col}" stroke="{INK}" stroke-width="{_fmt(1.4*h_scale)}" stroke-linejoin="round"/>'
        f'<circle cx="{_fmt(jx - 0.8*p)}" cy="{_fmt(jy - 1.2*p)}" r="{_fmt(1.2*p)}" fill="{CREAM}"/>'
    )
    # Sleek tapered Kalasha lotus-bud finial (not a bulky ball)
    fz = crown_tiers[-1][0] + 5.0
    fx, fy = proj.pt(hx3, hy3 - 2.0, fz)
    ftx, fty = proj.pt(hx3, hy3 - 2.0, fz + 8.0)
    sub.append(
        f'<path d="M{_fmt(fx - 3.6*p)},{_fmt(fy + 1.5*p)} Q{_fmt(fx - 3.2*p)},{_fmt(fy - 3.0*p)} {_fmt(ftx)},{_fmt(fty)} '
        f'Q{_fmt(fx + 3.2*p)},{_fmt(fy - 3.0*p)} {_fmt(fx + 3.6*p)},{_fmt(fy + 1.5*p)} '
        f'Q{_fmt(fx)},{_fmt(fy + 3.6*p)} {_fmt(fx - 3.6*p)},{_fmt(fy + 1.5*p)} Z" '
        f'fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="{_fmt(1.5*h_scale)}" stroke-linejoin="round"/>'
        f'<circle cx="{_fmt(fx - 0.9*p)}" cy="{_fmt(fy - 0.8*p)}" r="{_fmt(1.2*p)}" fill="{CREAM}"/>'
    )
    return "".join(sub)


def _draw_crown_and_head(
    canon: str,
    pal: Dict[str, str],
    proj: _BirdseyeProj,
    head_x: float,
    head_y: float,
    head_z: float,
    phase: float,
    uid: str,
) -> str:
    """
    Render foreshortened head, facial cues (visible at 40°, tucked under brow at 60°),
    and concentric overhead crown / jatamukuta / buffalo horns / Ganesha ears & trunk /
    Krishna mor-pankh / Kali dark-indigo hair fan / Kartikeya 6-point crown /
    Brahma 4-head cardinal cluster / Ravana 10-head radial crown arc.
    """
    parts: List[str] = []
    t_steep = proj.t_steep  # 0 at 40°, 1 at 60°
    cos_p = proj.cos_p
    sway = math.sin(phase * math.tau)

    def _single_head(
        hx3: float,
        hy3: float,
        hz3: float,
        h_scale: float = 1.0,
        show_face: bool = True,
        beard: bool = False,
        dir_hint: str = "front",
        lotus_crown: bool = False,
    ) -> str:
        sub: List[str] = []
        cx, cy = proj.pt(hx3, hy3, hz3)
        p = proj.persp(hz3) * h_scale
        hrx = (27.0 if canon == "ganesha" else 24.5) * p
        hry = ((24.0 if canon == "ganesha" else 22.5) * (0.90 - 0.16 * t_steep)) * p

        # Kali's unmistakable flowing dark-indigo hair fan billowing outward behind crown/shoulders
        if canon == "kali":
            for k in range(-4, 5):
                ang = math.radians(k * 22.0)
                reach = (82.0 + 16.0 * abs(math.cos(ang))) * h_scale
                wisp_sway = 8.0 * math.sin(phase * math.tau + k * 0.7)
                w0 = proj.pt(hx3 + math.sin(ang) * 14.0, hy3 - 12.0, hz3 + 4.0)
                w1 = proj.pt(hx3 + math.sin(ang) * reach * 0.62 + wisp_sway * 0.4, hy3 - 26.0 - math.cos(ang) * 28.0, hz3 - 8.0)
                w2 = proj.pt(hx3 + math.sin(ang) * reach + wisp_sway, hy3 - 34.0 - math.cos(ang) * 44.0, hz3 - 26.0)
                w_thick = (17.0 - abs(k) * 1.3) * h_scale
                sub.append(
                    f'<path d="M{_fmt(w0[0])},{_fmt(w0[1])} Q{_fmt(w1[0])},{_fmt(w1[1])} {_fmt(w2[0])},{_fmt(w2[1])}" '
                    f'fill="none" stroke="{INK}" stroke-width="{_fmt(w_thick + 3.6)}" stroke-linecap="round"/>'
                    f'<path d="M{_fmt(w0[0])},{_fmt(w0[1])} Q{_fmt(w1[0])},{_fmt(w1[1])} {_fmt(w2[0])},{_fmt(w2[1])}" '
                    f'fill="none" stroke="{INDIGO_DARK}" stroke-width="{_fmt(w_thick)}" stroke-linecap="round"/>'
                    f'<path d="M{_fmt(w0[0])},{_fmt(w0[1])} Q{_fmt(w1[0])},{_fmt(w1[1])} {_fmt(w2[0])},{_fmt(w2[1])}" '
                    f'fill="none" stroke="{INDIGO_MID}" stroke-width="{_fmt(w_thick * 0.34)}" stroke-dasharray="10 7" stroke-linecap="round"/>'
                )

        # Ganesha's broad foreshortened elephant ears fanning wide laterally!
        if canon == "ganesha":
            for side in (-1, 1):
                flap = 4.0 * sway * side
                e_root = proj.pt(hx3 + side * 20.0 * h_scale, hy3 - 2.0, hz3 + 2.0)
                e_top = proj.pt(hx3 + side * (56.0 + flap) * h_scale, hy3 - 14.0, hz3 + 12.0)
                e_out = proj.pt(hx3 + side * (64.0 + flap) * h_scale, hy3 + 6.0, hz3 - 4.0)
                e_bot = proj.pt(hx3 + side * (40.0 + flap * 0.5) * h_scale, hy3 + 18.0, hz3 - 16.0)
                sub.append(
                    f'<path d="M{_fmt(e_root[0])},{_fmt(e_root[1])} Q{_fmt(e_top[0])},{_fmt(e_top[1])} {_fmt(e_out[0])},{_fmt(e_out[1])} '
                    f'Q{_fmt(e_bot[0])},{_fmt(e_bot[1])} {_fmt(e_root[0])},{_fmt(e_root[1] + 8*p)} Z" '
                    f'fill="{pal["skin"]}" stroke="{INK}" stroke-width="{_fmt(2.5*h_scale)}" stroke-linejoin="round"/>'
                    f'<path d="M{_fmt(e_root[0] + side*6*p)},{_fmt(e_root[1] + 2*p)} '
                    f'Q{_fmt((e_top[0]+e_out[0])*0.48)},{_fmt((e_top[1]+e_out[1])*0.52)} {_fmt((e_out[0]+e_bot[0])*0.48)},{_fmt((e_out[1]+e_bot[1])*0.52)} '
                    f'Q{_fmt(e_root[0] + side*12*p)},{_fmt(e_root[1] + 10*p)} {_fmt(e_root[0] + side*6*p)},{_fmt(e_root[1] + 2*p)} Z" '
                    f'fill="#d68c72" opacity="0.72"/>'
                )

        # Draupadi's iconic unbound dark-sepia wavy hair cascade (mukta-keshi)
        if canon == "draupadi":
            for k in range(-3, 4):
                ang = math.radians(k * 20.0)
                reach = (72.0 + 14.0 * abs(math.cos(ang))) * h_scale
                wisp_sway = 7.0 * math.sin(phase * math.tau + k * 0.65)
                w0 = proj.pt(hx3 + math.sin(ang) * 13.0, hy3 - 10.0, hz3 + 3.0)
                w1 = proj.pt(hx3 + math.sin(ang) * reach * 0.58 + wisp_sway * 0.4, hy3 - 24.0 - math.cos(ang) * 24.0, hz3 - 10.0)
                w2 = proj.pt(hx3 + math.sin(ang) * reach + wisp_sway, hy3 - 30.0 - math.cos(ang) * 38.0, hz3 - 28.0)
                w_thick = (14.5 - abs(k) * 1.1) * h_scale
                sub.append(
                    f'<path d="M{_fmt(w0[0])},{_fmt(w0[1])} Q{_fmt(w1[0])},{_fmt(w1[1])} {_fmt(w2[0])},{_fmt(w2[1])}" '
                    f'fill="none" stroke="{INK}" stroke-width="{_fmt(w_thick + 3.2)}" stroke-linecap="round"/>'
                    f'<path d="M{_fmt(w0[0])},{_fmt(w0[1])} Q{_fmt(w1[0])},{_fmt(w1[1])} {_fmt(w2[0])},{_fmt(w2[1])}" '
                    f'fill="none" stroke="{pal["hair"]}" stroke-width="{_fmt(w_thick)}" stroke-linecap="round"/>'
                    f'<path d="M{_fmt(w0[0])},{_fmt(w0[1])} Q{_fmt(w1[0])},{_fmt(w1[1])} {_fmt(w2[0])},{_fmt(w2[1])}" '
                    f'fill="none" stroke="#5a3c2e" stroke-width="{_fmt(w_thick * 0.28)}" stroke-dasharray="9 7" stroke-linecap="round"/>'
                )

        # Bhishma's unmistakable flowing white-silver braided hair crest fanning behind crown/shoulders
        if canon == "bhishma":
            for k in range(-3, 4):
                ang = math.radians(k * 20.0)
                reach = (58.0 + 12.0 * abs(math.cos(ang))) * h_scale
                wisp_sway = 4.5 * math.sin(phase * math.tau + k * 0.6)
                w0 = proj.pt(hx3 + math.sin(ang) * 12.0, hy3 - 10.0, hz3 + 4.0)
                w1 = proj.pt(hx3 + math.sin(ang) * reach * 0.56 + wisp_sway * 0.4, hy3 - 22.0 - math.cos(ang) * 20.0, hz3 - 6.0)
                w2 = proj.pt(hx3 + math.sin(ang) * reach + wisp_sway, hy3 - 28.0 - math.cos(ang) * 32.0, hz3 - 20.0)
                w_thick = (11.5 - abs(k) * 0.9) * h_scale
                sub.append(
                    f'<path d="M{_fmt(w0[0])},{_fmt(w0[1])} Q{_fmt(w1[0])},{_fmt(w1[1])} {_fmt(w2[0])},{_fmt(w2[1])}" '
                    f'fill="none" stroke="{INK}" stroke-width="{_fmt(w_thick + 3.0)}" stroke-linecap="round"/>'
                    f'<path d="M{_fmt(w0[0])},{_fmt(w0[1])} Q{_fmt(w1[0])},{_fmt(w1[1])} {_fmt(w2[0])},{_fmt(w2[1])}" '
                    f'fill="none" stroke="{pal["hair"]}" stroke-width="{_fmt(w_thick)}" stroke-linecap="round"/>'
                    f'<path d="M{_fmt(w0[0])},{_fmt(w0[1])} Q{_fmt(w1[0])},{_fmt(w1[1])} {_fmt(w2[0])},{_fmt(w2[1])}" '
                    f'fill="none" stroke="{CREAM}" stroke-width="{_fmt(w_thick * 0.30)}" stroke-dasharray="6 5" stroke-linecap="round"/>'
                )

        # Hair back halo / side locks visible from above
        if canon in ("durga", "vishnu", "rama", "krishna", "saraswati", "kartikeya", "arjuna", "karna", "sita", "draupadi", "bhishma", "abhimanyu", "drona", "duryodhana", "shalya", "shweta", "yudhishthira"):
            sub.append(
                f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy - 4*p)}" rx="{_fmt(hrx*1.12)}" ry="{_fmt(hry*1.08)}" '
                f'fill="{pal["hair"]}" stroke="{INK}" stroke-width="{_fmt(2.2*h_scale)}"/>'
            )

        # Sculpted 3D cranial-to-jaw silhouette (eliminates flattened oval-sticker head!)
        face_cy = cy + (9.2 * cos_p) * p
        face_rx = hrx * (0.86 - 0.04 * t_steep)
        face_ry = (22.2 * (1.02 - 0.32 * t_steep)) * p
        jaw_taper = 0.72 + 0.08 * t_steep
        chin_y = face_cy + face_ry * (1.08 - 0.06 * t_steep)
        brow_top_y = face_cy - face_ry * 0.92
        sub.append(
            f'<path d="M{_fmt(cx - face_rx)},{_fmt(face_cy - face_ry*0.14)} '
            f'C{_fmt(cx - face_rx*1.02)},{_fmt(brow_top_y)} {_fmt(cx + face_rx*1.02)},{_fmt(brow_top_y)} {_fmt(cx + face_rx)},{_fmt(face_cy - face_ry*0.14)} '
            f'C{_fmt(cx + face_rx*0.96)},{_fmt(face_cy + face_ry*0.58)} {_fmt(cx + face_rx*jaw_taper*0.55)},{_fmt(chin_y)} {_fmt(cx)},{_fmt(chin_y)} '
            f'C{_fmt(cx - face_rx*jaw_taper*0.55)},{_fmt(chin_y)} {_fmt(cx - face_rx*0.96)},{_fmt(face_cy + face_ry*0.58)} {_fmt(cx - face_rx)},{_fmt(face_cy - face_ry*0.14)} Z" '
            f'fill="{pal["skin"]}" stroke="{INK}" stroke-width="{_fmt(2.2*h_scale)}" stroke-linejoin="round"/>'
        )
        # Warm 2-tone jaw/cheek cel shadow + subtle warm Shin-chan cheek blush at 40°
        sub.append(
            f'<path d="M{_fmt(cx - face_rx*0.86)},{_fmt(face_cy + face_ry*0.24)} '
            f'Q{_fmt(cx)},{_fmt(chin_y + 0.6*p)} {_fmt(cx + face_rx*0.86)},{_fmt(face_cy + face_ry*0.24)} '
            f'Q{_fmt(cx)},{_fmt(face_cy + face_ry*0.66)} {_fmt(cx - face_rx*0.86)},{_fmt(face_cy + face_ry*0.24)} Z" '
            f'fill="{pal["skin_shade"]}" opacity="0.48"/>'
        )
        if t_steep < 0.78 and canon not in ("mahisha", "ravana", "kali"):
            bl_y = face_cy + (6.0 * cos_p) * p
            bl_op = 0.24 * (1.0 - t_steep * 0.8)
            for bside in (-1, 1):
                sub.append(
                    f'<ellipse cx="{_fmt(cx + bside*face_rx*0.54)}" cy="{_fmt(bl_y)}" rx="{_fmt(4.2*p)}" ry="{_fmt(2.3*p)}" '
                    f'fill="#d97a66" opacity="{_fmt(bl_op)}"/>'
                )

        # Ears & golden kundala earrings (Karna gets radiant oversized Surya-Kundala discs!)
        if canon != "ganesha":
            ear_y = face_cy - 1.5 * p
            for side in (-1, 1):
                ex = cx + side * hrx * 0.94
                sub.append(
                    f'<circle cx="{_fmt(ex)}" cy="{_fmt(ear_y)}" r="{_fmt(4.4*p)}" fill="{pal["skin"]}" stroke="{INK}" stroke-width="{_fmt(1.8*h_scale)}"/>'
                )
                if canon == "karna":
                    ky = ear_y + 5.2 * cos_p * p
                    sub.append(
                        f'<circle cx="{_fmt(ex)}" cy="{_fmt(ky)}" r="{_fmt(7.6*p)}" fill="{AMBER_ARC}" opacity="0.34"/>'
                        f'<circle cx="{_fmt(ex)}" cy="{_fmt(ky)}" r="{_fmt(5.4*p)}" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="{_fmt(1.8*h_scale)}"/>'
                        f'<circle cx="{_fmt(ex)}" cy="{_fmt(ky)}" r="{_fmt(2.4*p)}" fill="{CREAM}"/>'
                    )
                else:
                    sub.append(
                        f'<circle cx="{_fmt(ex)}" cy="{_fmt(ear_y + 4.5*cos_p*p)}" r="{_fmt(3.8*p)}" fill="{GOLD}" stroke="{INK}" stroke-width="{_fmt(1.6*h_scale)}"/>'
                    )
        # Crisp two-tier anime cel cast shadow from crown rim onto upper brow
        sub.append(
            f'<path d="M{_fmt(cx - hrx*0.86)},{_fmt(face_cy - face_ry*0.28)} '
            f'Q{_fmt(cx)},{_fmt(face_cy + face_ry*0.04)} {_fmt(cx + hrx*0.86)},{_fmt(face_cy - face_ry*0.28)} '
            f'Q{_fmt(cx)},{_fmt(face_cy - face_ry*0.56)} {_fmt(cx - hrx*0.86)},{_fmt(face_cy - face_ry*0.28)} Z" '
            f'fill="{SHADOW_UMBER}" opacity="0.34"/>'
            f'<path d="M{_fmt(cx - hrx*0.76)},{_fmt(face_cy - face_ry*0.34)} '
            f'Q{_fmt(cx)},{_fmt(face_cy - face_ry*0.10)} {_fmt(cx + hrx*0.76)},{_fmt(face_cy - face_ry*0.34)} '
            f'Q{_fmt(cx)},{_fmt(face_cy - face_ry*0.56)} {_fmt(cx - hrx*0.76)},{_fmt(face_cy - face_ry*0.34)} Z" '
            f'fill="{INK_SOFT}" opacity="0.28"/>'
        )

        if show_face:
            # Facial features: expressive at 40°, compact under brow at 60°
            eye_y = face_cy + (2.0 - 1.5 * t_steep) * p
            brow_y = eye_y - (5.6 * cos_p) * p
            eye_rx = 4.9 * p
            eye_ry = max(1.6 * p, (4.0 * (1.0 - 0.56 * t_steep)) * p)
            eye_dx = 9.0 * p

            # Tilak / Bindi / Tripundra
            tilak_y = brow_y - 2.6 * p
            if canon in ("durga", "saraswati", "sita", "draupadi"):
                sub.append(
                    f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(tilak_y)}" rx="{_fmt(2.6*p)}" ry="{_fmt(3.8*p)}" fill="{CRIMSON}" stroke="{INK}" stroke-width="1.0"/>'
                )
            elif canon == "kali":
                sub.append(
                    f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(tilak_y)}" rx="{_fmt(3.0*p)}" ry="{_fmt(4.8*p)}" fill="{CRIMSON}" stroke="{GOLD_BRIGHT}" stroke-width="1.2"/>'
                )
            elif canon in ("shiva", "ravana", "ganesha", "kartikeya"):
                for dy in (-2.5, 0.0, 2.5):
                    sub.append(
                        f'<line x1="{_fmt(cx-7.5*p)}" y1="{_fmt(tilak_y+dy*cos_p*p)}" x2="{_fmt(cx+7.5*p)}" y2="{_fmt(tilak_y+dy*cos_p*p)}" '
                        f'stroke="{IVORY}" stroke-width="{_fmt(1.6*h_scale)}" stroke-linecap="round"/>'
                    )
                sub.append(
                    f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(tilak_y)}" rx="{_fmt(2.1*p)}" ry="{_fmt(3.4*p)}" fill="{CRIMSON}"/>'
                )
            elif canon in ("vishnu", "rama", "krishna", "narada"):
                sub.append(
                    f'<path d="M{_fmt(cx-3.2*p)},{_fmt(tilak_y-3.5*p)} L{_fmt(cx-2.5*p)},{_fmt(tilak_y+2.5*p)} '
                    f'L{_fmt(cx+2.5*p)},{_fmt(tilak_y+2.5*p)} L{_fmt(cx+3.2*p)},{_fmt(tilak_y-3.5*p)}" '
                    f'fill="none" stroke="{IVORY}" stroke-width="{_fmt(1.9*h_scale)}" stroke-linecap="round"/>'
                    f'<line x1="{_fmt(cx)}" y1="{_fmt(tilak_y-3.0*p)}" x2="{_fmt(cx)}" y2="{_fmt(tilak_y+2.2*p)}" stroke="{CRIMSON}" stroke-width="{_fmt(1.6*h_scale)}"/>'
                )
            elif canon in ("drona",):
                for dy in (-2.2, 0.0, 2.2):
                    sub.append(
                        f'<line x1="{_fmt(cx-6.8*p)}" y1="{_fmt(tilak_y+dy*cos_p*p)}" x2="{_fmt(cx+6.8*p)}" y2="{_fmt(tilak_y+dy*cos_p*p)}" '
                        f'stroke="{IVORY}" stroke-width="{_fmt(1.5*h_scale)}" stroke-linecap="round"/>'
                    )
                sub.append(
                    f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(tilak_y)}" rx="{_fmt(2.0*p)}" ry="{_fmt(3.0*p)}" fill="{CRIMSON}"/>'
                )
            elif canon in ("bhishma", "yudhishthira"):
                sub.append(
                    f'<line x1="{_fmt(cx)}" y1="{_fmt(tilak_y-3.4*p)}" x2="{_fmt(cx)}" y2="{_fmt(tilak_y+2.6*p)}" '
                    f'stroke="{IVORY}" stroke-width="{_fmt(3.0*h_scale)}" stroke-linecap="round"/>'
                    f'<line x1="{_fmt(cx)}" y1="{_fmt(tilak_y-2.6*p)}" x2="{_fmt(cx)}" y2="{_fmt(tilak_y+2.0*p)}" '
                    f'stroke="{CRIMSON}" stroke-width="{_fmt(1.4*h_scale)}" stroke-linecap="round"/>'
                )
            elif canon in ("hanuman", "indra", "brahma", "arjuna", "karna", "bhima", "abhimanyu", "duryodhana", "shalya", "shweta"):
                sub.append(
                    f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(tilak_y)}" rx="{_fmt(2.5*p)}" ry="{_fmt(3.4*p)}" fill="{CRIMSON}"/>'
                )

            for side in (-1, 1):
                ex = cx + side * eye_dx
                sub.append(
                    f'<path d="M{_fmt(ex - side*5.8*p)},{_fmt(brow_y + 1.2*p)} Q{_fmt(ex)},{_fmt(brow_y - 2.8*p)} {_fmt(ex + side*5.4*p)},{_fmt(brow_y)}" '
                    f'fill="none" stroke="{INK}" stroke-width="{_fmt(2.1*h_scale)}" stroke-linecap="round"/>'
                )
                if t_steep < 0.86:
                    sclera_col = "#f7dcb4" if canon in ("ravana", "mahisha", "kali") else IVORY
                    sub.append(
                        f'<ellipse cx="{_fmt(ex)}" cy="{_fmt(eye_y)}" rx="{_fmt(eye_rx)}" ry="{_fmt(eye_ry)}" '
                        f'fill="{sclera_col}" stroke="{INK}" stroke-width="{_fmt(1.4*h_scale)}"/>'
                        f'<circle cx="{_fmt(ex)}" cy="{_fmt(eye_y + 0.4*p)}" r="{_fmt(min(eye_ry*0.85, 2.4*p))}" fill="{INK}"/>'
                    )

            if canon == "ganesha":
                # Curved overhead elephant trunk + whole left tusk & broken right tusk
                t0 = proj.pt(hx3, hy3 + 14.0 * h_scale, hz3 - 2.0)
                t1 = proj.pt(hx3 - 4.0 * h_scale, hy3 + 38.0 * h_scale, hz3 - 14.0)
                t2 = proj.pt(hx3 - 22.0 * h_scale, hy3 + 46.0 * h_scale, hz3 - 20.0)
                t3 = proj.pt(hx3 - 28.0 * h_scale, hy3 + 34.0 * h_scale, hz3 - 16.0)
                # Tusks
                tk_l0 = proj.pt(hx3 - 11.0 * h_scale, hy3 + 16.0 * h_scale, hz3 - 8.0)
                tk_l1 = proj.pt(hx3 - 20.0 * h_scale, hy3 + 30.0 * h_scale, hz3 - 14.0)
                tk_r0 = proj.pt(hx3 + 11.0 * h_scale, hy3 + 16.0 * h_scale, hz3 - 8.0)
                tk_r1 = proj.pt(hx3 + 15.0 * h_scale, hy3 + 22.0 * h_scale, hz3 - 11.0)
                sub.append(
                    f'<line x1="{_fmt(tk_l0[0])}" y1="{_fmt(tk_l0[1])}" x2="{_fmt(tk_l1[0])}" y2="{_fmt(tk_l1[1])}" '
                    f'stroke="{INK}" stroke-width="{_fmt(6.4*h_scale)}" stroke-linecap="round"/>'
                    f'<line x1="{_fmt(tk_l0[0])}" y1="{_fmt(tk_l0[1])}" x2="{_fmt(tk_l1[0])}" y2="{_fmt(tk_l1[1])}" '
                    f'stroke="{IVORY}" stroke-width="{_fmt(3.4*h_scale)}" stroke-linecap="round"/>'
                    f'<line x1="{_fmt(tk_r0[0])}" y1="{_fmt(tk_r0[1])}" x2="{_fmt(tk_r1[0])}" y2="{_fmt(tk_r1[1])}" '
                    f'stroke="{INK}" stroke-width="{_fmt(6.0*h_scale)}" stroke-linecap="round"/>'
                    f'<line x1="{_fmt(tk_r0[0])}" y1="{_fmt(tk_r0[1])}" x2="{_fmt(tk_r1[0])}" y2="{_fmt(tk_r1[1])}" '
                    f'stroke="{IVORY}" stroke-width="{_fmt(3.2*h_scale)}" stroke-linecap="round"/>'
                    f'<path d="M{_fmt(t0[0])},{_fmt(t0[1])} C{_fmt(t1[0])},{_fmt(t1[1])} {_fmt(t2[0])},{_fmt(t2[1])} {_fmt(t3[0])},{_fmt(t3[1])}" '
                    f'fill="none" stroke="{INK}" stroke-width="{_fmt(17.5*h_scale)}" stroke-linecap="round"/>'
                    f'<path d="M{_fmt(t0[0])},{_fmt(t0[1])} C{_fmt(t1[0])},{_fmt(t1[1])} {_fmt(t2[0])},{_fmt(t2[1])} {_fmt(t3[0])},{_fmt(t3[1])}" '
                    f'fill="none" stroke="{pal["skin"]}" stroke-width="{_fmt(12.6*h_scale)}" stroke-linecap="round"/>'
                    f'<path d="M{_fmt(t0[0])},{_fmt(t0[1])} C{_fmt(t1[0])},{_fmt(t1[1])} {_fmt(t2[0])},{_fmt(t2[1])} {_fmt(t3[0])},{_fmt(t3[1])}" '
                    f'fill="none" stroke="{pal["skin_shade"]}" stroke-width="{_fmt(9.5*h_scale)}" stroke-dasharray="2 7" stroke-linecap="round" opacity="0.55"/>'
                    f'<circle cx="{_fmt(t3[0])}" cy="{_fmt(t3[1])}" r="{_fmt(4.2*h_scale)}" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.5"/>'
                )
            else:
                nose_y = eye_y + (5.8 * cos_p) * p
                sub.append(
                    f'<path d="M{_fmt(cx - 2.2*p)},{_fmt(nose_y)} Q{_fmt(cx)},{_fmt(nose_y + 2.5*p)} {_fmt(cx + 2.2*p)},{_fmt(nose_y)}" '
                    f'fill="none" stroke="{INK_SOFT}" stroke-width="{_fmt(1.6*h_scale)}" stroke-linecap="round"/>'
                )
                if t_steep < 0.72:
                    mouth_y = nose_y + (5.4 * cos_p) * p
                    if canon in ("ravana", "mahisha", "duryodhana", "shalya"):
                        sub.append(
                            f'<path d="M{_fmt(cx-10*p)},{_fmt(mouth_y+1*p)} Q{_fmt(cx-4*p)},{_fmt(mouth_y-3.5*p)} {_fmt(cx)},{_fmt(mouth_y-1*p)} '
                            f'Q{_fmt(cx+4*p)},{_fmt(mouth_y-3.5*p)} {_fmt(cx+10*p)},{_fmt(mouth_y+1*p)}" '
                            f'fill="none" stroke="{INK}" stroke-width="{_fmt(2.4*h_scale)}" stroke-linecap="round"/>'
                        )
                    elif canon == "kali":
                        sub.append(
                            f'<path d="M{_fmt(cx - 5.8*p)},{_fmt(mouth_y)} Q{_fmt(cx)},{_fmt(mouth_y + 6.5*p)} {_fmt(cx + 5.8*p)},{_fmt(mouth_y)} Z" '
                            f'fill="{CRIMSON}" stroke="{INK}" stroke-width="{_fmt(1.6*h_scale)}"/>'
                        )
                    else:
                        sub.append(
                            f'<path d="M{_fmt(cx - 5.4*p)},{_fmt(mouth_y)} Q{_fmt(cx)},{_fmt(mouth_y + 2.2*p)} {_fmt(cx + 5.4*p)},{_fmt(mouth_y)}" '
                            f'fill="none" stroke="{INK}" stroke-width="{_fmt(1.8*h_scale)}" stroke-linecap="round"/>'
                        )
                if beard or canon in ("bhishma", "drona"):
                    # Directional sage/elder beard readable at both 40° & 60° (Brahma, Bhishma braided beard, Drona silver beard)
                    if dir_hint == "left":
                        sub.append(
                            f'<path d="M{_fmt(cx - hrx*0.35)},{_fmt(face_cy - 3*p)} '
                            f'Q{_fmt(cx - hrx*1.38)},{_fmt(face_cy + 5*p)} {_fmt(cx - hrx*0.95)},{_fmt(face_cy + face_ry*0.95)} '
                            f'Q{_fmt(cx - hrx*0.30)},{_fmt(face_cy + face_ry*0.55)} {_fmt(cx - hrx*0.35)},{_fmt(face_cy - 3*p)} Z" '
                            f'fill="{IVORY}" stroke="{INK}" stroke-width="{_fmt(1.7*h_scale)}" stroke-linejoin="round"/>'
                        )
                    elif dir_hint == "right":
                        sub.append(
                            f'<path d="M{_fmt(cx + hrx*0.35)},{_fmt(face_cy - 3*p)} '
                            f'Q{_fmt(cx + hrx*1.38)},{_fmt(face_cy + 5*p)} {_fmt(cx + hrx*0.95)},{_fmt(face_cy + face_ry*0.95)} '
                            f'Q{_fmt(cx + hrx*0.30)},{_fmt(face_cy + face_ry*0.55)} {_fmt(cx + hrx*0.35)},{_fmt(face_cy - 3*p)} Z" '
                            f'fill="{IVORY}" stroke="{INK}" stroke-width="{_fmt(1.7*h_scale)}" stroke-linejoin="round"/>'
                        )
                    elif canon == "bhishma":
                        # Pitamaha Bhishma's long white-silver braided beard with golden clasp (visible at 40° & 60°!)
                        by_b = face_cy + face_ry * 0.62
                        b_len = (24.0 * cos_p + 11.0 * t_steep) * p
                        sub.append(
                            f'<path d="M{_fmt(cx - hrx*0.64)},{_fmt(by_b - 3*p)} '
                            f'Q{_fmt(cx - hrx*0.32)},{_fmt(by_b + b_len*0.68)} {_fmt(cx)},{_fmt(by_b + b_len)} '
                            f'Q{_fmt(cx + hrx*0.32)},{_fmt(by_b + b_len*0.68)} {_fmt(cx + hrx*0.64)},{_fmt(by_b - 3*p)} Z" '
                            f'fill="{pal["hair"]}" stroke="{INK}" stroke-width="{_fmt(1.9*h_scale)}" stroke-linejoin="round"/>'
                            f'<path d="M{_fmt(cx - hrx*0.34)},{_fmt(by_b + b_len*0.26)} L{_fmt(cx)},{_fmt(by_b + b_len*0.44)} L{_fmt(cx + hrx*0.34)},{_fmt(by_b + b_len*0.26)}" '
                            f'fill="none" stroke="#a69882" stroke-width="{_fmt(1.5*h_scale)}" stroke-linecap="round"/>'
                            f'<path d="M{_fmt(cx - hrx*0.24)},{_fmt(by_b + b_len*0.54)} L{_fmt(cx)},{_fmt(by_b + b_len*0.72)} L{_fmt(cx + hrx*0.24)},{_fmt(by_b + b_len*0.54)}" '
                            f'fill="none" stroke="#a69882" stroke-width="{_fmt(1.5*h_scale)}" stroke-linecap="round"/>'
                            f'<circle cx="{_fmt(cx)}" cy="{_fmt(by_b + b_len*0.86)}" r="{_fmt(2.8*p)}" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.2"/>'
                        )
                    elif canon == "drona":
                        # Acharya Drona's pointed silver sage beard
                        by_b = face_cy + face_ry * 0.64
                        b_len = (18.0 * cos_p + 8.5 * t_steep) * p
                        sub.append(
                            f'<path d="M{_fmt(cx - hrx*0.58)},{_fmt(by_b - 2*p)} Q{_fmt(cx)},{_fmt(by_b + b_len)} {_fmt(cx + hrx*0.58)},{_fmt(by_b - 2*p)} Z" '
                            f'fill="{pal["hair"]}" stroke="{INK}" stroke-width="{_fmt(1.8*h_scale)}" stroke-linejoin="round"/>'
                            f'<line x1="{_fmt(cx)}" y1="{_fmt(by_b)}" x2="{_fmt(cx)}" y2="{_fmt(by_b + b_len*0.74)}" stroke="{CREAM}" stroke-width="{_fmt(1.4*h_scale)}" stroke-linecap="round"/>'
                        )
                    elif t_steep < 0.92:
                        by_b = face_cy + face_ry * 0.68
                        sub.append(
                            f'<path d="M{_fmt(cx - hrx*0.58)},{_fmt(by_b - 2*p)} Q{_fmt(cx)},{_fmt(by_b + (14*cos_p + 5*t_steep)*p)} {_fmt(cx + hrx*0.58)},{_fmt(by_b - 2*p)} Z" '
                            f'fill="{IVORY}" stroke="{INK}" stroke-width="{_fmt(1.7*h_scale)}" stroke-linejoin="round"/>'
                        )

        # ----- CROWN / JATAMUKUTA / HORNS / MOR-PANKH (True 3D stacked concentric rings!) -----
        if canon == "shiva":
            # Organic sculpted coiled Jatamukuta (braided dreadlock dome + rudraksha headband + luminous Chandra + tapered Ganga cascade)
            bx, by = proj.pt(hx3, hy3 - 1.5, hz3 + 7.5)
            brx, bry = proj.ellipse_radii(24.6 * h_scale, 21.8 * h_scale, hz3 + 7.5)
            # Swept side-temple matted locks framing the brow
            for lside in (-1, 1):
                lk0 = proj.pt(hx3 + lside * 16.0 * h_scale, hy3 - 2.0, hz3 + 9.0)
                lk1 = proj.pt(hx3 + lside * 27.0 * h_scale, hy3 - 12.0, hz3 + 2.0)
                lk2 = proj.pt(hx3 + lside * 25.0 * h_scale, hy3 - 20.0, hz3 - 10.0)
                sub.append(
                    f'<path d="M{_fmt(lk0[0])},{_fmt(lk0[1])} Q{_fmt(lk1[0])},{_fmt(lk1[1])} {_fmt(lk2[0])},{_fmt(lk2[1])}" '
                    f'fill="none" stroke="{INK}" stroke-width="{_fmt(8.2*h_scale)}" stroke-linecap="round"/>'
                    f'<path d="M{_fmt(lk0[0])},{_fmt(lk0[1])} Q{_fmt(lk1[0])},{_fmt(lk1[1])} {_fmt(lk2[0])},{_fmt(lk2[1])}" '
                    f'fill="none" stroke="#462d20" stroke-width="{_fmt(5.0*h_scale)}" stroke-linecap="round"/>'
                )
            sub.append(
                f'<ellipse cx="{_fmt(bx)}" cy="{_fmt(by)}" rx="{_fmt(brx)}" ry="{_fmt(bry)}" '
                f'fill="{pal["crown_base"]}" stroke="{INK}" stroke-width="{_fmt(2.1*h_scale)}"/>'
            )
            # Beaded rudraksha circlet hugging the Jata hairline
            for kr in range(12):
                ar = math.radians(kr * 30.0)
                rx_r = bx + math.cos(ar) * brx * 0.94
                ry_r = by + math.sin(ar) * bry * 0.94
                sub.append(
                    f'<circle cx="{_fmt(rx_r)}" cy="{_fmt(ry_r)}" r="{_fmt(2.0*h_scale)}" '
                    f'fill="{SAFFRON_DEEP}" stroke="{INK}" stroke-width="{_fmt(0.95*h_scale)}"/>'
                    f'<circle cx="{_fmt(rx_r - 0.5*h_scale)}" cy="{_fmt(ry_r - 0.5*h_scale)}" r="{_fmt(0.65*h_scale)}" fill="{GOLD_BRIGHT}"/>'
                )
            # Sculpted coiled Jata dome (offset gently backward with natural braided lock arcs, not flat bullseye circles)
            tiers = [
                (hz3 + 12.0, 21.8, 19.6, "#492f22", -1.5),
                (hz3 + 21.0, 17.6, 15.8, "#3e261b", -2.5),
                (hz3 + 29.5, 13.2, 12.0, "#503425", -3.2),
                (hz3 + 37.0, 8.2, 7.6, "#3b2419", -3.6),
            ]
            for idx_t, (tz, trx, try_, tcol, y_off) in enumerate(tiers):
                tx, ty = proj.pt(hx3, hy3 + y_off, tz)
                erx, ery = proj.ellipse_radii(trx * h_scale, try_ * h_scale, tz)
                # Overlapping braided coil silhouette
                sub.append(
                    f'<ellipse cx="{_fmt(tx)}" cy="{_fmt(ty)}" rx="{_fmt(erx)}" ry="{_fmt(ery)}" '
                    f'fill="{tcol}" stroke="{INK}" stroke-width="{_fmt(1.85*h_scale)}"/>'
                    f'<path d="M{_fmt(tx - erx*0.80)},{_fmt(ty + ery*0.12)} '
                    f'C{_fmt(tx - erx*0.42)},{_fmt(ty - ery*0.86)} {_fmt(tx + erx*0.42)},{_fmt(ty - ery*0.86)} {_fmt(tx + erx*0.76)},{_fmt(ty - ery*0.10)}" '
                    f'fill="none" stroke="#855e46" stroke-width="{_fmt(1.8*h_scale)}" stroke-linecap="round" opacity="0.72"/>'
                    f'<path d="M{_fmt(tx - erx*0.58)},{_fmt(ty + ery*0.36)} '
                    f'Q{_fmt(tx)},{_fmt(ty + ery*0.76)} {_fmt(tx + erx*0.64)},{_fmt(ty + ery*0.24)}" '
                    f'fill="none" stroke="#6c4935" stroke-width="{_fmt(1.4*h_scale)}" stroke-dasharray="5 3" stroke-linecap="round" opacity="0.80"/>'
                )
            # Luminous sculpted crescent moon (Chandra) cradled gracefully on right contour of Jata
            mx, my = proj.pt(hx3 + 15.0 * h_scale, hy3 - 2.0, hz3 + 27.0)
            sub.append(
                f'<circle cx="{_fmt(mx + 1.0*p)}" cy="{_fmt(my - 1.0*p)}" r="{_fmt(12.5*p)}" fill="{GOLD_BRIGHT}" opacity="0.22"/>'
                f'<circle cx="{_fmt(mx + 0.8*p)}" cy="{_fmt(my - 0.8*p)}" r="{_fmt(8.6*p)}" fill="{CREAM}" opacity="0.34"/>'
                f'<path d="M{_fmt(mx - 3.5*p)},{_fmt(my - 8.2*p)} '
                f'A{_fmt(9.4*p)},{_fmt(9.4*p)} 0 1,0 {_fmt(mx + 8.0*p)},{_fmt(my + 5.2*p)} '
                f'A{_fmt(6.6*p)},{_fmt(6.6*p)} 0 1,1 {_fmt(mx - 3.5*p)},{_fmt(my - 8.2*p)} Z" '
                f'fill="{CREAM}" stroke="{INK}" stroke-width="{_fmt(1.6*h_scale)}" stroke-linejoin="round"/>'
            )
            # Delicate tapered sacred Ganga water-ribbon arcing gracefully from Jata crest with mist droplets
            gx0, gy0 = proj.pt(hx3 - 4.0, hy3 - 4.0, hz3 + 38.0)
            gx1, gy1 = proj.pt(hx3 - 24.0 + 3.0 * sway, hy3 - 18.0, hz3 + 46.0)
            gx2, gy2 = proj.pt(hx3 - 38.0 + 4.0 * sway, hy3 - 10.0, hz3 + 20.0)
            sub.append(
                f'<path d="M{_fmt(gx0)},{_fmt(gy0)} Q{_fmt(gx1)},{_fmt(gy1)} {_fmt(gx2)},{_fmt(gy2)}" '
                f'fill="none" stroke="{INK_SOFT}" stroke-width="{_fmt(5.4*h_scale)}" stroke-linecap="round" opacity="0.72"/>'
                f'<path d="M{_fmt(gx0)},{_fmt(gy0)} Q{_fmt(gx1)},{_fmt(gy1)} {_fmt(gx2)},{_fmt(gy2)}" '
                f'fill="none" stroke="#8ab4dc" stroke-width="{_fmt(3.4*h_scale)}" stroke-linecap="round"/>'
                f'<path d="M{_fmt(gx0)},{_fmt(gy0)} Q{_fmt(gx1)},{_fmt(gy1)} {_fmt(gx2)},{_fmt(gy2)}" '
                f'fill="none" stroke="{IVORY}" stroke-width="{_fmt(1.5*h_scale)}" stroke-dasharray="5 5" stroke-linecap="round"/>'
                f'<circle cx="{_fmt(gx2 - 2.0*p)}" cy="{_fmt(gy2 + 4.0*p)}" r="{_fmt(2.0*p)}" fill="{IVORY}" stroke="#7aa4cc" stroke-width="0.9"/>'
                f'<circle cx="{_fmt(gx2 + 3.0*p)}" cy="{_fmt(gy2 + 7.5*p)}" r="{_fmt(1.4*p)}" fill="{IVORY}" opacity="0.85"/>'
            )
        elif canon == "mahisha":
            hx_top, hy_top = proj.pt(hx3, hy3 - 2.0, hz3 + 12.0)
            hrx_t, hry_t = proj.ellipse_radii(24.5 * h_scale, 21.5 * h_scale, hz3 + 12.0)
            sub.append(
                f'<ellipse cx="{_fmt(hx_top)}" cy="{_fmt(hy_top)}" rx="{_fmt(hrx_t)}" ry="{_fmt(hry_t)}" '
                f'fill="{pal["crown_base"]}" stroke="{INK}" stroke-width="{_fmt(2.4*h_scale)}"/>'
                f'<ellipse cx="{_fmt(hx_top)}" cy="{_fmt(hy_top)}" rx="{_fmt(hrx_t*0.65)}" ry="{_fmt(hry_t*0.65)}" '
                f'fill="{GOLD_DEEP}" stroke="{INK}" stroke-width="{_fmt(1.8*h_scale)}"/>'
            )
            for side in (-1, 1):
                h0 = proj.pt(hx3 + side * 18.0 * h_scale, hy3 - 2.0, hz3 + 10.0)
                h1 = proj.pt(hx3 + side * 54.0 * h_scale, hy3 + 4.0, hz3 + 18.0)
                h2 = proj.pt(hx3 + side * 46.0 * h_scale, hy3 + 24.0, hz3 + 38.0)
                h3 = proj.pt(hx3 + side * 20.0 * h_scale, hy3 + 4.0, hz3 + 20.0)
                sub.append(
                    f'<path d="M{_fmt(h0[0])},{_fmt(h0[1])} Q{_fmt(h1[0])},{_fmt(h1[1])} {_fmt(h2[0])},{_fmt(h2[1])} '
                    f'Q{_fmt(h1[0] - side*10)},{_fmt(h1[1] - 6)} {_fmt(h3[0])},{_fmt(h3[1])} Z" '
                    f'fill="#3a2a24" stroke="{INK}" stroke-width="{_fmt(2.4*h_scale)}" stroke-linejoin="round"/>'
                    f'<path d="M{_fmt(h0[0])},{_fmt(h0[1])} Q{_fmt(h1[0])},{_fmt(h1[1])} {_fmt(h2[0])},{_fmt(h2[1])}" '
                    f'fill="none" stroke="#80685a" stroke-width="{_fmt(1.8*h_scale)}" stroke-dasharray="4 5"/>'
                )
        elif canon == "indra":
            # Tall 6-tier Kirita-Mukuta crown
            indra_tiers = [
                (hz3 + 9.0, 26.0, 23.0, pal["crown_base"], GOLD_BRIGHT),
                (hz3 + 19.0, 22.5, 20.0, pal["crown_shade"], pal["crown_base"]),
                (hz3 + 29.0, 18.5, 16.5, pal["crown_base"], GOLD_BRIGHT),
                (hz3 + 39.0, 14.5, 13.0, pal["crown_shade"], pal["crown_base"]),
                (hz3 + 49.0, 10.2, 9.2, pal["crown_base"], GOLD_BRIGHT),
                (hz3 + 58.0, 5.6, 5.2, GOLD_BRIGHT, CREAM),
            ]
            sub.append(_draw_concentric_crown_stack(proj, hx3, hy3, hz3, h_scale, indra_tiers, SAPPHIRE))
        elif canon == "kartikeya":
            # 6-pointed radiant solar crown (Shanmukha)
            kart_tiers = [
                (hz3 + 10.0, 24.5, 21.8, pal["crown_base"], GOLD_BRIGHT),
                (hz3 + 20.0, 19.5, 17.5, pal["crown_shade"], pal["crown_base"]),
                (hz3 + 30.0, 14.2, 12.8, pal["crown_base"], GOLD_BRIGHT),
                (hz3 + 39.0, 8.6, 7.8, GOLD_BRIGHT, CREAM),
            ]
            sub.append(_draw_concentric_crown_stack(proj, hx3, hy3, hz3, h_scale, kart_tiers, RUBY, six_point_crest=True))
        elif canon == "krishna":
            # Lush dark curling crown locks + sleek royal gold patta headband + graceful S-curved Mor-Pankh peacock feather!
            kx_h, ky_h = proj.pt(hx3, hy3 - 2.0, hz3 + 10.5)
            krx_h, kry_h = proj.ellipse_radii(24.0 * h_scale, 21.2 * h_scale, hz3 + 10.5)
            sub.append(
                f'<ellipse cx="{_fmt(kx_h)}" cy="{_fmt(ky_h)}" rx="{_fmt(krx_h)}" ry="{_fmt(kry_h)}" '
                f'fill="{pal["hair"]}" stroke="{INK}" stroke-width="{_fmt(2.0*h_scale)}"/>'
                # Sculpted dark hair swirl highlights
                f'<path d="M{_fmt(kx_h - krx_h*0.65)},{_fmt(ky_h + kry_h*0.05)} '
                f'A{_fmt(krx_h*0.65)},{_fmt(kry_h*0.65)} 0 0,1 {_fmt(kx_h + krx_h*0.35)},{_fmt(ky_h - kry_h*0.58)}" '
                f'fill="none" stroke="#4a384c" stroke-width="{_fmt(2.2*h_scale)}" stroke-linecap="round" opacity="0.72"/>'
            )
            # Sleek low-profile 2-tier golden diadem headband (patta) with ruby center jewel
            krish_tiers = [
                (hz3 + 10.0, 23.2, 20.4, pal["crown_base"], GOLD_BRIGHT),
                (hz3 + 18.0, 15.8, 14.0, pal["crown_shade"], GOLD),
            ]
            sub.append(_draw_concentric_crown_stack(proj, hx3, hy3, hz3, h_scale * 0.94, krish_tiers, RUBY))
            # Graceful S-curved Mor-Pankh peacock feather nestled into the right-rear headband with soft radiating barbs!
            f_base = proj.pt(hx3 - 2.0, hy3 - 3.0, hz3 + 21.0)
            f_c1 = proj.pt(hx3 - 14.0 + 2.0 * sway, hy3 - 16.0, hz3 + 34.0)
            f_c2 = proj.pt(hx3 - 22.0 + 4.0 * sway, hy3 - 26.0, hz3 + 42.0)
            f_tip = proj.pt(hx3 - 30.0 + 5.0 * sway, hy3 - 32.0, hz3 + 48.0)
            # Soft emerald-gold feather barb fronds along the curved quill
            for kb, frac in enumerate((0.36, 0.54, 0.72)):
                bx_f = f_base[0] * (1.0 - frac) + f_tip[0] * frac
                by_f = f_base[1] * (1.0 - frac) + f_tip[1] * frac
                blen = (6.5 + 3.0 * kb) * p
                sub.append(
                    f'<path d="M{_fmt(bx_f)},{_fmt(by_f)} Q{_fmt(bx_f - blen*0.9)},{_fmt(by_f - blen*0.1)} {_fmt(bx_f - blen*1.1)},{_fmt(by_f - blen*0.7)}" '
                    f'fill="none" stroke="{EMERALD}" stroke-width="{_fmt(2.2*h_scale)}" stroke-linecap="round" opacity="0.86"/>'
                    f'<path d="M{_fmt(bx_f)},{_fmt(by_f)} Q{_fmt(bx_f + blen*0.2)},{_fmt(by_f - blen*0.8)} {_fmt(bx_f + blen*0.7)},{_fmt(by_f - blen*1.0)}" '
                    f'fill="none" stroke="{EMERALD}" stroke-width="{_fmt(2.2*h_scale)}" stroke-linecap="round" opacity="0.86"/>'
                )
            sub.append(
                f'<path d="M{_fmt(f_base[0])},{_fmt(f_base[1])} C{_fmt(f_c1[0])},{_fmt(f_c1[1])} {_fmt(f_c2[0])},{_fmt(f_c2[1])} {_fmt(f_tip[0])},{_fmt(f_tip[1])}" '
                f'fill="none" stroke="{INK}" stroke-width="{_fmt(3.4*h_scale)}" stroke-linecap="round"/>'
                f'<path d="M{_fmt(f_base[0])},{_fmt(f_base[1])} C{_fmt(f_c1[0])},{_fmt(f_c1[1])} {_fmt(f_c2[0])},{_fmt(f_c2[1])} {_fmt(f_tip[0])},{_fmt(f_tip[1])}" '
                f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="{_fmt(1.6*h_scale)}" stroke-linecap="round"/>'
                # Sculpted teardrop iridescent Mor-Pankh eye-plume proportioned harmoniously with the crown
                f'<g transform="translate({_fmt(f_tip[0])},{_fmt(f_tip[1])}) rotate({_fmt(-34.0 * proj.facing)})">'
                f'<path d="M0,{_fmt(14.5*p)} C{_fmt(-12.5*p)},{_fmt(9.0*p)} {_fmt(-13.5*p)},{_fmt(-7.5*p)} 0,{_fmt(-16.0*p)} '
                f'C{_fmt(13.5*p)},{_fmt(-7.5*p)} {_fmt(12.5*p)},{_fmt(9.0*p)} 0,{_fmt(14.5*p)} Z" '
                f'fill="{EMERALD}" stroke="{INK}" stroke-width="{_fmt(1.8*h_scale)}" stroke-linejoin="round"/>'
                f'<ellipse cx="0" cy="{_fmt(-1.2*p)}" rx="{_fmt(8.2*p)}" ry="{_fmt(10.5*p)}" fill="{GOLD}" stroke="{EMERALD_DEEP}" stroke-width="{_fmt(1.2*h_scale)}"/>'
                f'<ellipse cx="0" cy="{_fmt(-2.0*p)}" rx="{_fmt(5.0*p)}" ry="{_fmt(6.6*p)}" fill="{SAPPHIRE}" stroke="{INK}" stroke-width="{_fmt(1.1*h_scale)}"/>'
                f'<ellipse cx="0" cy="{_fmt(-2.8*p)}" rx="{_fmt(2.5*p)}" ry="{_fmt(3.4*p)}" fill="{INDIGO_DARK}"/>'
                f'<circle cx="{_fmt(-1.2*p)}" cy="{_fmt(-4.2*p)}" r="{_fmt(1.2*p)}" fill="{CREAM}"/>'
                f'</g>'
            )
        elif canon == "narada":
            # Devarshi Narada's unmistakable top-down coiled ascetic Jata bun + rudraksha cord & tulsi accent
            # Base hair cap
            bx, by = proj.pt(hx3, hy3 - 2.0, hz3 + 9.0)
            brx, bry = proj.ellipse_radii(23.5 * h_scale, 21.0 * h_scale, hz3 + 9.0)
            sub.append(
                f'<ellipse cx="{_fmt(bx)}" cy="{_fmt(by)}" rx="{_fmt(brx)}" ry="{_fmt(bry)}" '
                f'fill="{pal["crown_base"]}" stroke="{INK}" stroke-width="{_fmt(2.2*h_scale)}"/>'
            )
            # Elevated concentric top-down coiled jata bun tiers
            jata_tiers = [
                (hz3 + 18.0, 17.5, 16.0, "#523422"),
                (hz3 + 27.0, 14.5, 13.5, "#42281a"),
                (hz3 + 35.0, 10.5, 9.8, "#583926"),
                (hz3 + 41.0, 6.2, 5.8, "#3a2216"),
            ]
            for tz, trx, try_, tcol in jata_tiers:
                tx, ty = proj.pt(hx3, hy3 - 4.0, tz)
                erx, ery = proj.ellipse_radii(trx * h_scale, try_ * h_scale, tz)
                sub.append(
                    f'<ellipse cx="{_fmt(tx)}" cy="{_fmt(ty)}" rx="{_fmt(erx)}" ry="{_fmt(ery)}" '
                    f'fill="{tcol}" stroke="{INK}" stroke-width="{_fmt(2.0*h_scale)}"/>'
                    f'<ellipse cx="{_fmt(tx)}" cy="{_fmt(ty)}" rx="{_fmt(erx*0.70)}" ry="{_fmt(ery*0.70)}" '
                    f'fill="none" stroke="#744e36" stroke-width="{_fmt(1.3*h_scale)}" stroke-dasharray="4 3" opacity="0.78"/>'
                )
            # Rudraksha / saffron cord tied around base of jata bun + sacred wooden pin
            cx_r, cy_r = proj.pt(hx3, hy3 - 3.5, hz3 + 20.0)
            rrx, rry = proj.ellipse_radii(18.5 * h_scale, 16.8 * h_scale, hz3 + 20.0)
            sub.append(
                f'<ellipse cx="{_fmt(cx_r)}" cy="{_fmt(cy_r)}" rx="{_fmt(rrx)}" ry="{_fmt(rry)}" '
                f'fill="none" stroke="{SAFFRON}" stroke-width="{_fmt(3.2*h_scale)}" stroke-dasharray="5 3"/>'
                f'<line x1="{_fmt(cx_r - rrx*1.25)}" y1="{_fmt(cy_r - 2.0)}" x2="{_fmt(cx_r + rrx*1.25)}" y2="{_fmt(cy_r + 2.0)}" '
                f'stroke="{GOLD_BRIGHT}" stroke-width="{_fmt(2.6*h_scale)}" stroke-linecap="round"/>'
                f'<circle cx="{_fmt(cx_r + rrx*1.25)}" cy="{_fmt(cy_r + 2.0)}" r="{_fmt(3.2*p)}" fill="{GOLD}" stroke="{INK}" stroke-width="1.3"/>'
            )
        elif canon == "sita":
            # Sita's dark braided hair bun ringed with white-ivory jasmine gajra + delicate Mithila golden tiara
            # Back hair bun (clearly visible from 40° & 60° overhead)
            bun_x, bun_y = proj.pt(hx3, hy3 - 18.0 * h_scale, hz3 + 12.0)
            bun_rx, bun_ry = proj.ellipse_radii(16.5 * h_scale, 15.0 * h_scale, hz3 + 12.0)
            sub.append(
                f'<ellipse cx="{_fmt(bun_x)}" cy="{_fmt(bun_y)}" rx="{_fmt(bun_rx)}" ry="{_fmt(bun_ry)}" '
                f'fill="{pal["hair"]}" stroke="{INK}" stroke-width="{_fmt(2.2*h_scale)}"/>'
            )
            # Jasmine gajra flower ring around bun
            for k in range(10):
                a = math.radians(k * 36.0)
                gx = bun_x + math.cos(a) * bun_rx * 0.96
                gy = bun_y + math.sin(a) * bun_ry * 0.96
                sub.append(
                    f'<circle cx="{_fmt(gx)}" cy="{_fmt(gy)}" r="{_fmt(3.6*p)}" fill="{IVORY}" stroke="{INK_SOFT}" stroke-width="1.2"/>'
                    f'<circle cx="{_fmt(gx)}" cy="{_fmt(gy)}" r="{_fmt(1.3*p)}" fill="{GOLD_BRIGHT}"/>'
                )
            # Crown hair cap & golden maang-tikka parting
            hx_t, hy_t = proj.pt(hx3, hy3 - 2.0, hz3 + 10.0)
            hrx_t, hry_t = proj.ellipse_radii(23.5 * h_scale, 20.5 * h_scale, hz3 + 10.0)
            sub.append(
                f'<ellipse cx="{_fmt(hx_t)}" cy="{_fmt(hy_t)}" rx="{_fmt(hrx_t)}" ry="{_fmt(hry_t)}" '
                f'fill="{pal["hair"]}" stroke="{INK}" stroke-width="{_fmt(2.1*h_scale)}"/>'
            )
            # Delicate 3-tier golden Mithila tiara diadem
            sita_tiers = [
                (hz3 + 12.0, 23.0, 20.0, pal["crown_base"], GOLD_BRIGHT),
                (hz3 + 20.0, 16.5, 14.5, pal["crown_shade"], pal["crown_base"]),
                (hz3 + 27.0, 9.5, 8.5, GOLD_BRIGHT, CREAM),
            ]
            sub.append(_draw_concentric_crown_stack(proj, hx3, hy3 + 2.0, hz3, h_scale * 0.92, sita_tiers, EMERALD))
        elif canon == "draupadi":
            # Draupadi's royal Panchala golden headband diadem + sindoor/maang-tikka over dark hair
            hx_t, hy_t = proj.pt(hx3, hy3 - 2.0, hz3 + 10.0)
            hrx_t, hry_t = proj.ellipse_radii(24.0 * h_scale, 21.0 * h_scale, hz3 + 10.0)
            sub.append(
                f'<ellipse cx="{_fmt(hx_t)}" cy="{_fmt(hy_t)}" rx="{_fmt(hrx_t)}" ry="{_fmt(hry_t)}" '
                f'fill="{pal["hair"]}" stroke="{INK}" stroke-width="{_fmt(2.2*h_scale)}"/>'
            )
            draup_tiers = [
                (hz3 + 11.0, 24.5, 21.5, pal["crown_base"], GOLD_BRIGHT),
                (hz3 + 20.0, 18.0, 16.0, pal["crown_shade"], pal["crown_base"]),
                (hz3 + 28.0, 11.2, 10.0, GOLD_BRIGHT, CREAM),
            ]
            sub.append(_draw_concentric_crown_stack(proj, hx3, hy3 + 1.0, hz3, h_scale * 0.94, draup_tiers, RUBY))
        elif canon == "bhishma":
            # Pitamaha Bhishma's noble silver-gold 5-tier crown over white-silver hair
            bhishma_tiers = [
                (hz3 + 9.0, 25.5, 22.5, pal["crown_base"], IVORY),
                (hz3 + 19.0, 21.2, 18.8, GOLD, GOLD_BRIGHT),
                (hz3 + 29.0, 16.2, 14.4, pal["crown_base"], IVORY),
                (hz3 + 38.0, 10.8, 9.6, GOLD_DEEP, GOLD_BRIGHT),
                (hz3 + 46.0, 5.6, 5.0, GOLD_BRIGHT, CREAM),
            ]
            sub.append(_draw_concentric_crown_stack(proj, hx3, hy3, hz3, h_scale, bhishma_tiers, SAPPHIRE))
        elif canon == "abhimanyu":
            # Youthful Abhimanyu's dark hair cap + iconic sweeping golden Crescent Diadem!
            hx_t, hy_t = proj.pt(hx3, hy3 - 2.0, hz3 + 10.0)
            hrx_t, hry_t = proj.ellipse_radii(24.0 * h_scale, 21.2 * h_scale, hz3 + 10.0)
            sub.append(
                f'<ellipse cx="{_fmt(hx_t)}" cy="{_fmt(hy_t)}" rx="{_fmt(hrx_t)}" ry="{_fmt(hry_t)}" '
                f'fill="{pal["hair"]}" stroke="{INK}" stroke-width="{_fmt(2.2*h_scale)}"/>'
            )
            abhi_tiers = [
                (hz3 + 11.0, 24.5, 21.6, SAFFRON, GOLD_BRIGHT),
                (hz3 + 19.5, 17.5, 15.5, GOLD_DEEP, GOLD),
                (hz3 + 26.5, 10.2, 9.2, GOLD_BRIGHT, CREAM),
            ]
            sub.append(_draw_concentric_crown_stack(proj, hx3, hy3, hz3, h_scale * 0.94, abhi_tiers, RUBY))
            # Prominent golden crescent diadem horns arcing forward & upward
            c_mid = proj.pt(hx3, hy3 + 14.0 * h_scale, hz3 + 24.0)
            c_l = proj.pt(hx3 - 28.0 * h_scale, hy3 + 4.0 * h_scale, hz3 + 38.0)
            c_r = proj.pt(hx3 + 28.0 * h_scale, hy3 + 4.0 * h_scale, hz3 + 38.0)
            c_in = proj.pt(hx3, hy3 + 10.0 * h_scale, hz3 + 30.0)
            sub.append(
                f'<path d="M{_fmt(c_l[0])},{_fmt(c_l[1])} Q{_fmt(c_mid[0])},{_fmt(c_mid[1] + 6.0*p)} {_fmt(c_r[0])},{_fmt(c_r[1])} '
                f'Q{_fmt(c_in[0])},{_fmt(c_in[1])} {_fmt(c_l[0])},{_fmt(c_l[1])} Z" '
                f'fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="{_fmt(2.0*h_scale)}" stroke-linejoin="round"/>'
                f'<path d="M{_fmt(c_l[0])},{_fmt(c_l[1])} Q{_fmt(c_mid[0])},{_fmt(c_mid[1] + 3.0*p)} {_fmt(c_r[0])},{_fmt(c_r[1])}" '
                f'fill="none" stroke="{CREAM}" stroke-width="{_fmt(1.8*h_scale)}" stroke-linecap="round"/>'
                f'<circle cx="{_fmt(c_mid[0])}" cy="{_fmt(c_mid[1])}" r="{_fmt(4.2*p)}" fill="{RUBY}" stroke="{INK}" stroke-width="1.4"/>'
            )
        elif canon == "drona":
            # Acharya Drona's coiled silver sage topknot (shikha/jata bun) + saffron cord & golden rim-light
            bx, by = proj.pt(hx3, hy3 - 2.0, hz3 + 9.0)
            brx, bry = proj.ellipse_radii(23.8 * h_scale, 21.2 * h_scale, hz3 + 9.0)
            sub.append(
                f'<ellipse cx="{_fmt(bx)}" cy="{_fmt(by)}" rx="{_fmt(brx)}" ry="{_fmt(bry)}" '
                f'fill="{pal["hair"]}" stroke="{INK}" stroke-width="{_fmt(2.2*h_scale)}"/>'
            )
            drona_tiers = [
                (hz3 + 18.0, 17.2, 15.6, "#dfd6c2"),
                (hz3 + 26.5, 13.8, 12.6, "#d0c6b0"),
                (hz3 + 34.0, 9.6, 8.8, "#e8e0ce"),
                (hz3 + 40.0, 5.6, 5.2, "#c6bba4"),
            ]
            for tz, trx, try_, tcol in drona_tiers:
                tx, ty = proj.pt(hx3, hy3 - 4.0, tz)
                erx, ery = proj.ellipse_radii(trx * h_scale, try_ * h_scale, tz)
                sub.append(
                    f'<ellipse cx="{_fmt(tx)}" cy="{_fmt(ty)}" rx="{_fmt(erx)}" ry="{_fmt(ery)}" '
                    f'fill="{tcol}" stroke="{INK}" stroke-width="{_fmt(2.0*h_scale)}"/>'
                    f'<path d="M{_fmt(tx - erx*0.86)},{_fmt(ty + ery*0.04)} A{_fmt(erx*0.86)},{_fmt(ery*0.86)} 0 0,1 {_fmt(tx + erx*0.26)},{_fmt(ty - ery*0.84)}" '
                    f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="{_fmt(2.2*h_scale)}" stroke-linecap="round" opacity="0.80"/>'
                )
            cx_r, cy_r = proj.pt(hx3, hy3 - 3.5, hz3 + 20.0)
            rrx, rry = proj.ellipse_radii(18.2 * h_scale, 16.5 * h_scale, hz3 + 20.0)
            sub.append(
                f'<ellipse cx="{_fmt(cx_r)}" cy="{_fmt(cy_r)}" rx="{_fmt(rrx)}" ry="{_fmt(rry)}" '
                f'fill="none" stroke="{SAFFRON}" stroke-width="{_fmt(3.4*h_scale)}" stroke-dasharray="5 3"/>'
                f'<ellipse cx="{_fmt(cx_r)}" cy="{_fmt(cy_r)}" rx="{_fmt(rrx*0.88)}" ry="{_fmt(rry*0.88)}" '
                f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="{_fmt(1.6*h_scale)}"/>'
            )
        elif canon == "duryodhana":
            # Imperial Hastinapura crimson-and-gold 5-tier royal crown with flared Kuru brow spikes
            dury_tiers = [
                (hz3 + 9.0, 26.5, 23.4, CRIMSON_DEEP, GOLD_BRIGHT),
                (hz3 + 19.5, 22.0, 19.4, pal["crown_base"], GOLD_BRIGHT),
                (hz3 + 30.0, 17.2, 15.2, CRIMSON, pal["crown_base"]),
                (hz3 + 40.0, 11.8, 10.4, pal["crown_shade"], GOLD_BRIGHT),
                (hz3 + 49.0, 6.0, 5.4, GOLD_BRIGHT, CREAM),
            ]
            sub.append(_draw_concentric_crown_stack(proj, hx3, hy3, hz3, h_scale, dury_tiers, RUBY))
            # Flared royal Kuru crown side-fins
            for side in (-1, 1):
                f0 = proj.pt(hx3 + side * 22.0 * h_scale, hy3, hz3 + 12.0)
                f1 = proj.pt(hx3 + side * 36.0 * h_scale, hy3 - 4.0, hz3 + 26.0)
                f2 = proj.pt(hx3 + side * 24.0 * h_scale, hy3 - 2.0, hz3 + 26.0)
                sub.append(
                    f'<polygon points="{_fmt(f0[0])},{_fmt(f0[1])} {_fmt(f1[0])},{_fmt(f1[1])} {_fmt(f2[0])},{_fmt(f2[1])}" '
                    f'fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="{_fmt(1.8*h_scale)}" stroke-linejoin="round"/>'
                )
        elif canon == "shalya":
            # Bronze-crimson Madra 4-tier war crown
            shalya_tiers = [
                (hz3 + 9.0, 25.0, 22.0, pal["crown_shade"], GOLD),
                (hz3 + 19.0, 20.2, 17.8, CRIMSON_DEEP, pal["crown_base"]),
                (hz3 + 29.0, 14.8, 13.2, pal["crown_base"], GOLD_BRIGHT),
                (hz3 + 38.0, 8.8, 7.8, GOLD_BRIGHT, CREAM),
            ]
            sub.append(_draw_concentric_crown_stack(proj, hx3, hy3, hz3, h_scale, shalya_tiers, RUBY))
        elif canon == "shweta":
            # Radiant white-and-gold Pandava Day 1 Commander crown with golden crest finial
            shweta_tiers = [
                (hz3 + 9.0, 25.5, 22.5, IVORY, GOLD_BRIGHT),
                (hz3 + 19.0, 20.8, 18.4, GOLD, IVORY),
                (hz3 + 29.0, 15.6, 13.8, pal["crown_base"], GOLD_BRIGHT),
                (hz3 + 38.0, 10.2, 9.2, GOLD_BRIGHT, CREAM),
            ]
            sub.append(_draw_concentric_crown_stack(proj, hx3, hy3, hz3, h_scale, shweta_tiers, EMERALD))
        elif canon == "yudhishthira":
            # Tall 5-tier royal Dharmaraja golden crown with serene emerald jewel
            yudhi_tiers = [
                (hz3 + 9.0, 25.8, 22.8, pal["crown_base"], GOLD_BRIGHT),
                (hz3 + 19.5, 21.4, 19.0, pal["crown_shade"], pal["crown_base"]),
                (hz3 + 30.0, 16.5, 14.6, pal["crown_base"], GOLD_BRIGHT),
                (hz3 + 40.0, 11.2, 10.0, pal["crown_shade"], pal["crown_base"]),
                (hz3 + 49.0, 5.8, 5.2, GOLD_BRIGHT, CREAM),
            ]
            sub.append(_draw_concentric_crown_stack(proj, hx3, hy3, hz3, h_scale, yudhi_tiers, EMERALD))
        else:
            crown_tiers = [
                (hz3 + 9.0, 25.5, 22.5, pal["crown_base"], GOLD_BRIGHT),
                (hz3 + 19.0, 21.0, 18.5, pal["crown_shade"], pal["crown_base"]),
                (hz3 + 29.0, 16.0, 14.2, pal["crown_base"], GOLD_BRIGHT),
                (hz3 + 38.0, 10.6, 9.6, pal["crown_shade"], pal["crown_base"]),
                (hz3 + 46.0, 5.4, 5.0, GOLD_BRIGHT, CREAM),
            ]
            if canon in ("hanuman", "saraswati", "kali"):
                crown_tiers = crown_tiers[:4]
            elif canon == "ganesha":
                crown_tiers = [
                    (hz3 + 10.0, 27.5, 24.5, pal["crown_base"], GOLD_BRIGHT),
                    (hz3 + 20.0, 22.0, 19.5, pal["crown_shade"], pal["crown_base"]),
                    (hz3 + 30.0, 16.2, 14.4, pal["crown_base"], GOLD_BRIGHT),
                    (hz3 + 39.0, 10.2, 9.2, pal["crown_shade"], pal["crown_base"]),
                    (hz3 + 47.0, 5.2, 4.8, GOLD_BRIGHT, CREAM),
                ]
            jewel_col = RUBY if canon in ("durga", "ravana", "hanuman", "kali", "ganesha", "brahma") else (
                SAPPHIRE if canon in ("saraswati", "arjuna") else EMERALD
            )
            sub.append(_draw_concentric_crown_stack(proj, hx3, hy3, hz3, h_scale, crown_tiers, jewel_col, lotus_collar=lotus_crown))

        return "".join(sub)

    if canon == "ravana":
        # 10-head Ravana: smooth continuous expansion into a grand radial crown arc at 60°!
        arc_spread = 1.0 + 0.22 * t_steep
        depth_fan = 1.0 + 0.35 * t_steep
        arc_specs = [
            (-4, -84.0 * arc_spread, -40.0 * depth_fan, 0.58),
            (5, 88.0 * arc_spread, -42.0 * depth_fan, 0.56),
            (-3, -65.0 * arc_spread, -28.0 * depth_fan, 0.64),
            (4, 71.0 * arc_spread, -30.0 * depth_fan, 0.62),
            (-2, -47.0 * arc_spread, -17.0 * depth_fan, 0.70),
            (3, 53.0 * arc_spread, -19.0 * depth_fan, 0.68),
            (-1, -29.0 * arc_spread, -7.0 * depth_fan, 0.76),
            (2, 35.0 * arc_spread, -9.0 * depth_fan, 0.74),
            (1, 18.0 * arc_spread, -3.5 * depth_fan, 0.80),
        ]
        sorted_specs = sorted(arc_specs, key=lambda t: t[1])
        c_pts = [proj.pt(head_x + dx, head_y + dy, head_z - 6.0) for _, dx, dy, _ in sorted_specs]
        d_arch = "M" + " L".join(f"{_fmt(x)},{_fmt(y)}" for x, y in c_pts)
        # Overhead radial crown-arc halo band at 60°
        parts.append(
            f'<path d="{d_arch}" fill="none" stroke="{INK}" stroke-width="14.0" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d_arch}" fill="none" stroke="{GOLD_DEEP}" stroke-width="10.5" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d_arch}" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="4.8" stroke-linecap="round" stroke-linejoin="round"/>'
        )
        for _, dx, dy, sc in arc_specs:
            parts.append(_single_head(head_x + dx, head_y + dy, head_z - 4.0, h_scale=sc))
        parts.append(_single_head(head_x, head_y + 4.0, head_z + 4.0, h_scale=1.04))
    elif canon == "brahma":
        # 4-Head Top-Down Lotus-Crown Quartet (Chaturmukha) — crisp 4-directional cardinal rosette at 40° & 60°!
        spread_x = 34.0 + 11.0 * t_steep
        spread_y = 29.0 + 12.0 * t_steep
        rear_scale = 0.80 + 0.08 * t_steep
        side_scale = 0.84 + 0.05 * t_steep
        front_scale = 0.92 + 0.02 * t_steep

        # Sculpted 8-petal Brahma-Kamal lotus collar uniting all 4 cardinal heads
        cx_c, cy_c = proj.pt(head_x, head_y, head_z - 4.0)
        crx, cry = proj.ellipse_radii(50.0 + 6.0 * t_steep, 44.0 + 6.0 * t_steep, head_z - 4.0)
        parts.append(
            f'<ellipse cx="{_fmt(cx_c)}" cy="{_fmt(cy_c)}" rx="{_fmt(crx * 1.08)}" ry="{_fmt(cry * 1.08)}" '
            f'fill="{GOLD_BRIGHT}" opacity="0.24"/>'
        )
        for kp in range(8):
            ap = math.radians(kp * 45.0 + 22.5)
            p0 = (cx_c + math.cos(ap) * crx * 0.42, cy_c + math.sin(ap) * cry * 0.42)
            p_tip = (cx_c + math.cos(ap) * crx * 1.06, cy_c + math.sin(ap) * cry * 1.06)
            p_l = (cx_c + math.cos(ap - 0.24) * crx * 0.86, cy_c + math.sin(ap - 0.24) * cry * 0.86)
            p_r = (cx_c + math.cos(ap + 0.24) * crx * 0.86, cy_c + math.sin(ap + 0.24) * cry * 0.86)
            parts.append(
                f'<path d="M{_fmt(p0[0])},{_fmt(p0[1])} Q{_fmt(p_l[0])},{_fmt(p_l[1])} {_fmt(p_tip[0])},{_fmt(p_tip[1])} '
                f'Q{_fmt(p_r[0])},{_fmt(p_r[1])} {_fmt(p0[0])},{_fmt(p0[1])} Z" '
                f'fill="#e69aa0" stroke="{INK}" stroke-width="1.9" stroke-linejoin="round"/>'
            )
        parts.append(
            f'<ellipse cx="{_fmt(cx_c)}" cy="{_fmt(cy_c)}" rx="{_fmt(crx * 0.68)}" ry="{_fmt(cry * 0.68)}" '
            f'fill="{GOLD}" stroke="{INK}" stroke-width="2.2"/>'
            f'<ellipse cx="{_fmt(cx_c)}" cy="{_fmt(cy_c)}" rx="{_fmt(crx * 0.50)}" ry="{_fmt(cry * 0.50)}" '
            f'fill="{GOLD_BRIGHT}" stroke="{GOLD_DEEP}" stroke-width="1.6"/>'
        )
        # Cardinal golden mandala rays linking the 4 lotus-crown centers
        n_pt = proj.pt(head_x, head_y - spread_y * 1.08, head_z + 18.0)
        s_pt = proj.pt(head_x, head_y + spread_y * 0.96, head_z + 18.0)
        w_pt = proj.pt(head_x - spread_x * 1.08, head_y - 2.0, head_z + 15.0)
        e_pt = proj.pt(head_x + spread_x * 1.08, head_y - 2.0, head_z + 15.0)
        parts.append(
            f'<line x1="{_fmt(n_pt[0])}" y1="{_fmt(n_pt[1])}" x2="{_fmt(s_pt[0])}" y2="{_fmt(s_pt[1])}" '
            f'stroke="{GOLD_BRIGHT}" stroke-width="3.2" opacity="0.65"/>'
            f'<line x1="{_fmt(w_pt[0])}" y1="{_fmt(w_pt[1])}" x2="{_fmt(e_pt[0])}" y2="{_fmt(e_pt[1])}" '
            f'stroke="{GOLD_BRIGHT}" stroke-width="3.2" opacity="0.65"/>'
        )
        # 1. North (Rear) Head — ivory rear-hair halo + crisp lotus-crown
        parts.append(_single_head(head_x, head_y - spread_y * 1.08, head_z + 3.0, h_scale=rear_scale, show_face=False, beard=False, dir_hint="rear", lotus_crown=True))
        # 2. West (Left) & East (Right) Heads — outward-facing directional beards + lotus-crowns
        parts.append(_single_head(head_x - spread_x * 1.08, head_y - 2.0, head_z, h_scale=side_scale, show_face=True, beard=True, dir_hint="left", lotus_crown=True))
        parts.append(_single_head(head_x + spread_x * 1.08, head_y - 2.0, head_z, h_scale=side_scale, show_face=True, beard=True, dir_hint="right", lotus_crown=True))
        # 3. South (Front) Head — full front sage face + white-ivory beard + lotus-crown
        parts.append(_single_head(head_x, head_y + spread_y * 0.96, head_z + 5.0, h_scale=front_scale, show_face=True, beard=True, dir_hint="front", lotus_crown=True))
    else:
        parts.append(_single_head(head_x, head_y, head_z, h_scale=1.0))

    return "".join(parts)


# ---------------------------------------------------------------------------
# Garment Drape Ellipses & Trailing Pallu / Uttariya Ribbons
# ---------------------------------------------------------------------------

def _draw_garment_and_legs(
    canon: str,
    pal: Dict[str, str],
    proj: _BirdseyeProj,
    action: str,
    saree_style: str,
    phase: float,
    uid: str,
    alt_z: float = 0.0,
) -> str:
    """
    Render foreshortened feet, legs (including elevated 40° & 60° overhead saree_kick /
    spinning_kick geometry with swirling Banarasi & Nauvari pleat arcs, golden korvai zari
    hem sweep, sculpted variable-width trailing pallu spiral, grounded pivot-foot shadow,
    and Hanuman/Bhima tucked airborne leap_smash legs), and flowing pallu/uttariya ribbons.
    """
    parts: List[str] = []
    sway = math.sin(phase * math.tau)
    is_kick_act = action in ("saree_kick", "spinning_kick")
    is_spin_kick = (action == "spinning_kick")
    is_leap = (action == "leap_smash" and alt_z > 4.0)
    # Full kick envelope peaks cleanly at phase=0.5 (and stays strong across spinning_kick)
    kick_env = (0.38 + 0.62 * math.sin(phase * math.pi)) if is_spin_kick else (math.sin(phase * math.pi) if action == "saree_kick" else 0.0)
    charge_lean = 1.0 if action == "charge" else 0.0
    is_sari_canon = canon in ("durga", "saraswati", "kali", "sita", "draupadi")
    is_saree_kick = (is_kick_act and kick_env > 0.08)
    swirl_rad = (phase * math.tau * 1.15) if is_spin_kick else (kick_env * 0.95)

    # 1. Dynamic walking / combat stride leg separation from above (eliminates rigid parallel-oval feet!)
    is_walk = (action == "walk")
    is_combat = (action == "combat_strike")
    walk_cyc = math.sin(phase * math.tau) if is_walk else 0.0
    combat_stride = (0.45 + 0.55 * math.sin(phase * math.pi)) if is_combat else 0.0
    if is_saree_kick:
        l_foot = (-28.0, 24.0, 2.0 + alt_z)
        r_foot_rest = (19.0, 16.0, 2.0 + alt_z)
    elif is_walk:
        # Smooth alternating walking stride seen from 40° & 60° overhead
        l_foot = (-17.5, 4.0 + 24.0 * walk_cyc, 2.0 + max(0.0, -walk_cyc) * 6.0 + alt_z)
        r_foot_rest = (17.5, 4.0 - 24.0 * walk_cyc, 2.0 + max(0.0, walk_cyc) * 6.0 + alt_z)
    elif is_combat or action == "charge":
        # Grounded martial lunge: leading right foot forward, braced left foot trailing back
        lunge = 1.0 if action == "charge" else combat_stride
        l_foot = (-22.0, -8.0 - 16.0 * lunge, 2.0 + alt_z)
        r_foot_rest = (21.0, 18.0 + 18.0 * lunge, 2.0 + alt_z)
    else:
        # Natural contrapposto stance (subtle organic foot offset, never stiff parallel ovals)
        l_foot = (-18.0, 4.0 - 3.0 * sway, 2.0 + alt_z)
        r_foot_rest = (19.0, 14.0 + 3.0 * sway, 2.0 + alt_z)

    if is_leap:
        # Tucked airborne knees & bent feet soaring cleanly above ground plane!
        for side, fx_off, fy_off, fz_off in ((-1, -34.0, 28.0, 4.0), (1, 32.0, 34.0, 10.0)):
            hp = proj.pt(side * 16.0, 6.0, 52.0 + alt_z)
            kn = proj.pt(side * 40.0, 24.0, 26.0 + alt_z)
            ft = proj.pt(fx_off, fy_off, fz_off + alt_z)
            parts.append(
                f'<line x1="{_fmt(hp[0])}" y1="{_fmt(hp[1])}" x2="{_fmt(kn[0])}" y2="{_fmt(kn[1])}" '
                f'stroke="{INK}" stroke-width="20.0" stroke-linecap="round"/>'
                f'<line x1="{_fmt(hp[0])}" y1="{_fmt(hp[1])}" x2="{_fmt(kn[0])}" y2="{_fmt(kn[1])}" '
                f'stroke="{pal["garment"]}" stroke-width="15.0" stroke-linecap="round"/>'
                f'<line x1="{_fmt(kn[0])}" y1="{_fmt(kn[1])}" x2="{_fmt(ft[0])}" y2="{_fmt(ft[1])}" '
                f'stroke="{INK}" stroke-width="16.5" stroke-linecap="round"/>'
                f'<line x1="{_fmt(kn[0])}" y1="{_fmt(kn[1])}" x2="{_fmt(ft[0])}" y2="{_fmt(ft[1])}" '
                f'stroke="{pal["skin"]}" stroke-width="12.0" stroke-linecap="round"/>'
                f'<ellipse cx="{_fmt(ft[0])}" cy="{_fmt(ft[1])}" rx="11.5" ry="7.8" fill="{pal["skin"]}" stroke="{INK}" stroke-width="2.1"/>'
                f'<circle cx="{_fmt(ft[0])}" cy="{_fmt(ft[1] - 3.5)}" r="5.5" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.4"/>'
            )
    else:
        # Grounded pivot-foot contact-occlusion shadow & rotational dust-torque ring during saree_kick / spinning_kick
        if is_saree_kick:
            pfx, pfy = proj.pt(l_foot[0], l_foot[1], 0.0)
            sh_prx, sh_pry = proj.ellipse_radii(22.0 + 6.0 * kick_env, 18.0 + 4.0 * kick_env, 0.0)
            drx, dry = proj.ellipse_radii(28.0 * kick_env + 14.0, 23.0 * kick_env + 11.0, 0.5)
            parts.append(
                # Crisp grounded pivot-foot shadow anchoring the spinning body on z=0
                f'<ellipse cx="{_fmt(pfx + 2.0 * proj.facing)}" cy="{_fmt(pfy + 3.0)}" rx="{_fmt(sh_prx * 1.18)}" ry="{_fmt(sh_pry * 1.18)}" '
                f'fill="{SHADOW_PLUM}" opacity="0.38"/>'
                f'<ellipse cx="{_fmt(pfx)}" cy="{_fmt(pfy + 2.0)}" rx="{_fmt(sh_prx * 0.78)}" ry="{_fmt(sh_pry * 0.76)}" '
                f'fill="{INK_SOFT}" opacity="0.58"/>'
                # Rotational pivot-dust torque ring around planted heel
                f'<ellipse cx="{_fmt(pfx)}" cy="{_fmt(pfy + 3.0)}" rx="{_fmt(drx)}" ry="{_fmt(dry)}" '
                f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.8" stroke-dasharray="9 5" opacity="{_fmt(0.76*kick_env)}"/>'
                f'<path d="M{_fmt(pfx - drx*1.12)},{_fmt(pfy + 2.0)} A{_fmt(drx*1.12)},{_fmt(dry*1.12)} 0 0,0 {_fmt(pfx + drx*0.65)},{_fmt(pfy + dry*0.92)}" '
                f'fill="none" stroke="{SAFFRON}" stroke-width="3.6" stroke-linecap="round" opacity="{_fmt(0.62*kick_env)}"/>'
            )

        feet_under_skirt = (l_foot,) if is_saree_kick else (l_foot, r_foot_rest)
        for f_idx, (fx3, fy3, fz3) in enumerate(feet_under_skirt):
            # Foreshortened lower calf connecting garment hem cleanly to each striding foot
            calf_top = proj.pt(fx3 * 0.72, fy3 * 0.52, 26.0 + alt_z)
            fx, fy = proj.pt(fx3, fy3, fz3)
            erx, ery = proj.ellipse_radii(9.8, 14.6, fz3)
            foot_yaw = (-14.0 if f_idx == 0 else 12.0) * proj.facing
            parts.append(
                f'<line x1="{_fmt(calf_top[0])}" y1="{_fmt(calf_top[1])}" x2="{_fmt(fx)}" y2="{_fmt(fy - 2.0)}" '
                f'stroke="{INK}" stroke-width="14.2" stroke-linecap="round"/>'
                f'<line x1="{_fmt(calf_top[0])}" y1="{_fmt(calf_top[1])}" x2="{_fmt(fx)}" y2="{_fmt(fy - 2.0)}" '
                f'stroke="{pal["skin"]}" stroke-width="10.0" stroke-linecap="round"/>'
                f'<g transform="translate({_fmt(fx)},{_fmt(fy)}) rotate({_fmt(foot_yaw)})">'
                f'<ellipse cx="0" cy="0" rx="{_fmt(erx)}" ry="{_fmt(ery)}" '
                f'fill="{pal["skin"]}" stroke="{INK}" stroke-width="2.0"/>'
                f'<ellipse cx="0" cy="{_fmt(-3.2)}" rx="{_fmt(erx*0.82)}" ry="{_fmt(ery*0.38)}" '
                f'fill="none" stroke="{GOLD}" stroke-width="2.6"/>'
                f'</g>'
            )

    # 2. Foreshortened Lower Garment (Swirling Banarasi/Nauvari Sari Pleat Ellipse / Dhoti Ellipse)
    hem_z = (16.0 if is_leap else 8.0) + alt_z
    waist_z = 60.0 + alt_z
    flare = (1.42 + 0.18 * kick_env) if is_spin_kick else (
        1.35 + 0.16 * kick_env if is_saree_kick else (
            1.28 if action == "multi_arm_fan" else (1.22 if is_leap else (1.16 if action == "charge" else 1.04))
        )
    )
    kick_shift_x = (-16.0 * kick_env if is_spin_kick else -12.0 * kick_env) if is_saree_kick else 0.0
    kick_shift_y = 6.0 * kick_env if is_saree_kick else 4.0 * sway * 0.4
    hx, hy = proj.pt(kick_shift_x, kick_shift_y, hem_z)
    wx, wy = proj.pt(0.0, 0.0, waist_z)
    base_rx = 54.0 if is_sari_canon else (50.0 if canon == "ganesha" else 44.0)
    base_ry = 46.0 if is_sari_canon else (42.0 if canon == "ganesha" else 36.0)
    hem_rx, hem_ry = proj.ellipse_radii(base_rx * flare, base_ry * flare, hem_z)
    waist_rx, waist_ry = proj.ellipse_radii(
        30.0 if canon == "ganesha" else 23.0,
        24.0 if canon == "ganesha" else 18.5,
        waist_z,
    )

    if is_sari_canon:
        if saree_style in ("veeragachche", "nauvari"):
            # Warrior-tucked twin-leg pleated kachcha drape + dynamic billowing back pleat fan
            if is_saree_kick:
                # Billowing elliptical back-pleat tail whipping behind the kick pivot
                bx_t, by_t = proj.pt(-24.0 * kick_env, -6.0, hem_z + 4.0)
                brx_t, bry_t = proj.ellipse_radii(48.0 * flare, 38.0 * flare, hem_z + 4.0)
                parts.append(
                    f'<ellipse cx="{_fmt(bx_t)}" cy="{_fmt(by_t)}" rx="{_fmt(brx_t)}" ry="{_fmt(bry_t)}" '
                    f'fill="{pal["garment_shade"]}" stroke="{INK}" stroke-width="2.5"/>'
                    f'<ellipse cx="{_fmt(bx_t)}" cy="{_fmt(by_t - 2.0)}" rx="{_fmt(brx_t*0.90)}" ry="{_fmt(bry_t*0.88)}" '
                    f'fill="{pal["garment"]}" stroke="{pal["trim"]}" stroke-width="3.8"/>'
                )
                # Golden korvai temple-triangle zari border along the swirling Nauvari/Veeragachche fan
                for kt in range(14):
                    at = math.radians(kt * (360.0 / 14.0)) + swirl_rad * 0.45
                    tx_in = bx_t + math.cos(at) * brx_t * 0.76
                    ty_in = by_t - 1.5 + math.sin(at) * bry_t * 0.76
                    tx_l = bx_t + math.cos(at - 0.11) * brx_t * 0.89
                    ty_l = by_t - 1.5 + math.sin(at - 0.11) * bry_t * 0.89
                    tx_r = bx_t + math.cos(at + 0.11) * brx_t * 0.89
                    ty_r = by_t - 1.5 + math.sin(at + 0.11) * bry_t * 0.89
                    parts.append(
                        f'<polygon points="{_fmt(tx_in)},{_fmt(ty_in)} {_fmt(tx_l)},{_fmt(ty_l)} {_fmt(tx_r)},{_fmt(ty_r)}" '
                        f'fill="{GOLD_BRIGHT}" opacity="0.86"/>'
                    )
                # Sweeping swirling elliptical Nauvari/Veeragachche silk pleat arcs with highlight ridges
                for k in range(-5, 6):
                    ang = math.radians(145.0 + k * 24.0) + swirl_rad * 0.55
                    px = bx_t + math.cos(ang) * brx_t * 0.90
                    py = by_t + math.sin(ang) * bry_t * 0.88
                    # Tangential swirl control point for dramatic rotational whip
                    tang_x = -math.sin(ang) * 14.0 * kick_env * proj.facing
                    tang_y = math.cos(ang) * 10.0 * kick_env * proj.sin_p
                    parts.append(
                        f'<path d="M{_fmt(wx + k*2.0)},{_fmt(wy)} Q{_fmt((wx+px)*0.5 + tang_x)},{_fmt((wy+py)*0.5 + tang_y)} {_fmt(px)},{_fmt(py)}" '
                        f'fill="none" stroke="{pal["garment_shade"]}" stroke-width="2.6" stroke-linecap="round"/>'
                    )
                    if k % 2 == 0:
                        parts.append(
                            f'<path d="M{_fmt(wx + k*2.0 + 2.0)},{_fmt(wy + 1.0)} Q{_fmt((wx+px)*0.5 + tang_x + 2.5)},{_fmt((wy+py)*0.5 + tang_y - 1.5)} {_fmt(px + 2.0)},{_fmt(py - 1.5)}" '
                            f'fill="none" stroke="{pal["garment_hi"]}" stroke-width="1.7" stroke-linecap="round" opacity="0.72"/>'
                        )
                # Swirling outer golden korvai zari hem sweep around warrior drape
                parts.append(
                    f'<path d="M{_fmt(bx_t - brx_t*0.92)},{_fmt(by_t + bry_t*0.10)} '
                    f'A{_fmt(brx_t*0.96)},{_fmt(bry_t*0.94)} 0 1,0 {_fmt(bx_t + brx_t*0.86)},{_fmt(by_t + bry_t*0.32)}" '
                    f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="5.4" stroke-linecap="round" opacity="0.88"/>'
                    f'<path d="M{_fmt(bx_t - brx_t*0.92)},{_fmt(by_t + bry_t*0.10)} '
                    f'A{_fmt(brx_t*0.96)},{_fmt(bry_t*0.94)} 0 1,0 {_fmt(bx_t + brx_t*0.86)},{_fmt(by_t + bry_t*0.32)}" '
                    f'fill="none" stroke="{CREAM}" stroke-width="2.0" stroke-dasharray="8 5" stroke-linecap="round"/>'
                )
                # Planted-leg Nauvari/kachcha cuff ellipse clearly framing the grounded pivot foot
                lx, ly = proj.pt(-22.0 * flare * 0.72, 8.0, hem_z + 3.0)
                lrx, lry = proj.ellipse_radii(26.0 * flare * 0.85, 22.0 * flare * 0.85, hem_z + 3.0)
                parts.append(
                    f'<ellipse cx="{_fmt(lx)}" cy="{_fmt(ly)}" rx="{_fmt(lrx)}" ry="{_fmt(lry)}" '
                    f'fill="{pal["garment"]}" stroke="{INK}" stroke-width="2.4"/>'
                    f'<ellipse cx="{_fmt(lx)}" cy="{_fmt(ly)}" rx="{_fmt(lrx*0.85)}" ry="{_fmt(lry*0.85)}" '
                    f'fill="none" stroke="{pal["trim"]}" stroke-width="3.4" stroke-dasharray="8 4"/>'
                )
            else:
                for side in (-1, 1):
                    lx, ly = proj.pt(side * 18.0 * flare, 4.0 + side * 4.0 * sway, hem_z + 2.0)
                    lrx, lry = proj.ellipse_radii(30.0 * flare, 26.0 * flare, hem_z + 2.0)
                    parts.append(
                        f'<ellipse cx="{_fmt(lx)}" cy="{_fmt(ly)}" rx="{_fmt(lrx)}" ry="{_fmt(lry)}" '
                        f'fill="{pal["garment"]}" stroke="{INK}" stroke-width="2.4"/>'
                        f'<ellipse cx="{_fmt(lx)}" cy="{_fmt(ly)}" rx="{_fmt(lrx*0.86)}" ry="{_fmt(lry*0.86)}" '
                        f'fill="none" stroke="{pal["trim"]}" stroke-width="3.2" stroke-dasharray="8 4"/>'
                    )
        else:
            # Natural undulating Banarasi/Kanchipuram pleated silk sari hem ellipse!
            n_wave = 36
            outer_pts: List[str] = []
            zari_pts: List[str] = []
            for kw in range(n_wave):
                aw = (kw / n_wave) * math.tau
                ripple = 1.0 + 0.048 * math.sin(aw * 9.0 + sway * 1.6)
                ox = hx + math.cos(aw) * hem_rx * ripple
                oy = hy + math.sin(aw) * hem_ry * ripple
                outer_pts.append(f"{_fmt(ox)},{_fmt(oy)}")
                zx = hx + math.cos(aw) * hem_rx * 0.86 * ripple
                zy = hy - 1.5 + math.sin(aw) * hem_ry * 0.86 * ripple
                zari_pts.append(f"{_fmt(zx)},{_fmt(zy)}")
            parts.append(
                f'<polygon points="{" ".join(outer_pts)}" fill="{pal["garment_shade"]}" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
                f'<polygon points="{" ".join(zari_pts)}" fill="{pal["garment"]}" stroke="{pal["trim"]}" stroke-width="5.2" stroke-linejoin="round"/>'
                f'<polygon points="{" ".join(zari_pts)}" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.2" stroke-dasharray="8 5" stroke-linejoin="round"/>'
            )
            # Kanchipuram korvai temple-triangle zari border motifs along front/outer hem
            for kt in range(16):
                at = math.radians(kt * 22.5 + 11.0)
                tx_in = hx + math.cos(at) * hem_rx * 0.78
                ty_in = hy - 1.5 + math.sin(at) * hem_ry * 0.78
                tx_l = hx + math.cos(at - 0.10) * hem_rx * 0.87
                ty_l = hy - 1.5 + math.sin(at - 0.10) * hem_ry * 0.87
                tx_r = hx + math.cos(at + 0.10) * hem_rx * 0.87
                ty_r = hy - 1.5 + math.sin(at + 0.10) * hem_ry * 0.87
                parts.append(
                    f'<polygon points="{_fmt(tx_in)},{_fmt(ty_in)} {_fmt(tx_l)},{_fmt(ty_l)} {_fmt(tx_r)},{_fmt(ty_r)}" '
                    f'fill="{GOLD_BRIGHT}" opacity="0.82"/>'
                )
            # Banarasi gold zari butti weave dots across silk expanse
            for kb in range(10):
                ab = math.radians(kb * 36.0 + 18.0)
                bx_d = hx + math.cos(ab) * hem_rx * 0.64
                by_d = hy - 2.0 + math.sin(ab) * hem_ry * 0.64
                parts.append(
                    f'<circle cx="{_fmt(bx_d)}" cy="{_fmt(by_d)}" r="2.1" fill="{GOLD_BRIGHT}" opacity="0.76"/>'
                )
            # Sweeping golden korvai zari hem arc & swirling Banarasi pleat whip along outer perimeter
            if is_saree_kick:
                z0 = (hx - hem_rx * 0.94, hy - 3.0)
                z1 = (hx + hem_rx * 0.14, hy + hem_ry * 1.04)
                z2 = (hx + hem_rx * 0.96, hy + hem_ry * 0.12)
                parts.append(
                    f'<path d="M{_fmt(z0[0])},{_fmt(z0[1])} Q{_fmt(z1[0])},{_fmt(z1[1])} {_fmt(z2[0])},{_fmt(z2[1])}" '
                    f'fill="none" stroke="{SAFFRON}" stroke-width="10.5" stroke-linecap="round" opacity="0.38"/>'
                    f'<path d="M{_fmt(z0[0])},{_fmt(z0[1])} Q{_fmt(z1[0])},{_fmt(z1[1])} {_fmt(z2[0])},{_fmt(z2[1])}" '
                    f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="6.4" stroke-linecap="round" opacity="0.92"/>'
                    f'<path d="M{_fmt(z0[0])},{_fmt(z0[1])} Q{_fmt(z1[0])},{_fmt(z1[1])} {_fmt(z2[0])},{_fmt(z2[1])}" '
                    f'fill="none" stroke="{CREAM}" stroke-width="2.4" stroke-dasharray="10 5" stroke-linecap="round"/>'
                )
                # Outer swirling silk ribbon echo for rotational spinning momentum
                if is_spin_kick:
                    parts.append(
                        f'<ellipse cx="{_fmt(hx)}" cy="{_fmt(hy)}" rx="{_fmt(hem_rx * 1.10)}" ry="{_fmt(hem_ry * 1.08)}" '
                        f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="3.2" stroke-dasharray="22 14" opacity="{_fmt(0.66 * kick_env)}"/>'
                    )
            # Curved cel-shaded swirling Banarasi silk pleat troughs + warm sheen highlights
            for k in range(-6, 7):
                ang = k * 0.24 + sway * 0.08 - (0.42 * kick_env + (0.35 * math.sin(swirl_rad) if is_spin_kick else 0.0) if is_saree_kick else 0.0)
                px = hx + math.sin(ang) * hem_rx * 0.87
                py = hy + math.cos(ang) * hem_ry * 0.84
                swirl_bend = (-16.0 if is_spin_kick else -12.0) * kick_env * proj.facing if is_saree_kick else math.sin(ang) * 4.5
                cx_p = (wx + px) * 0.5 + swirl_bend
                cy_p = (wy + py) * 0.5 + (10.0 * kick_env if is_saree_kick else 3.0)
                parts.append(
                    f'<path d="M{_fmt(wx + k*2.2)},{_fmt(wy)} Q{_fmt(cx_p)},{_fmt(cy_p)} {_fmt(px)},{_fmt(py)}" '
                    f'fill="none" stroke="{pal["garment_shade"]}" stroke-width="2.5" stroke-linecap="round"/>'
                )
                if k % 2 == 0:
                    parts.append(
                        f'<path d="M{_fmt(wx + k*2.2 + 2.2)},{_fmt(wy + 1.0)} Q{_fmt(cx_p + 2.6)},{_fmt(cy_p - 1.0)} {_fmt(px + 2.0)},{_fmt(py - 1.0)}" '
                        f'fill="none" stroke="{pal["garment_hi"]}" stroke-width="1.8" stroke-linecap="round" opacity="0.72"/>'
                    )
            if canon == "saraswati":
                for k in range(10):
                    ang = math.radians(k * 36.0)
                    lx = hx + math.cos(ang) * hem_rx * 0.80
                    ly = hy + math.sin(ang) * hem_ry * 0.78
                    parts.append(
                        f'<circle cx="{_fmt(lx)}" cy="{_fmt(ly)}" r="3.4" fill="#e69ca4" stroke="{GOLD_DEEP}" stroke-width="1.2"/>'
                    )
            parts.append(
                f'<polygon points="{" ".join(outer_pts)}" fill="none" stroke="{INK}" stroke-width="2.0" stroke-linejoin="round"/>'
            )

        # Upper skirt cone (parted cleanly on kick side so kicking leg emerges with ZERO clipping!)
        if is_saree_kick:
            right_edge_x = hx + hem_rx * 0.52 * proj.facing
            left_edge_x = hx - hem_rx * 0.88 * proj.facing
            parts.append(
                f'<path d="M{_fmt(wx - waist_rx * proj.facing)},{_fmt(wy)} '
                f'L{_fmt(left_edge_x)},{_fmt(hy - 2.0)} '
                f'Q{_fmt(hx - 6.0 * proj.facing)},{_fmt(hy + hem_ry * 0.92)} {_fmt(right_edge_x)},{_fmt(hy + hem_ry * 0.42)} '
                f'L{_fmt(wx + waist_rx * 0.85 * proj.facing)},{_fmt(wy)} Z" '
                f'fill="{pal["garment"]}" stroke="{INK}" stroke-width="2.3" stroke-linejoin="round"/>'
                # Sweeping central front pleat ribbon billowing counter-direction
                f'<path d="M{_fmt(wx - 7.0)},{_fmt(wy)} '
                f'Q{_fmt(hx - 24.0 * proj.facing)},{_fmt((wy + hy) * 0.5 + 14.0)} {_fmt(hx - 28.0 * proj.facing)},{_fmt(hy + hem_ry * 0.78)} '
                f'L{_fmt(hx + 6.0 * proj.facing)},{_fmt(hy + hem_ry * 0.72)} '
                f'Q{_fmt(wx + 2.0)},{_fmt((wy + hy) * 0.5 + 8.0)} {_fmt(wx + 7.5)},{_fmt(wy)} Z" '
                f'fill="{pal["garment_hi"]}" stroke="{pal["trim"]}" stroke-width="2.8" stroke-linejoin="round"/>'
            )
        else:
            parts.append(
                f'<path d="M{_fmt(wx - waist_rx)},{_fmt(wy)} L{_fmt(hx - hem_rx*0.88)},{_fmt(hy - 2.0)} '
                f'A{_fmt(hem_rx*0.88)},{_fmt(hem_ry*0.86)} 0 0,0 {_fmt(hx + hem_rx*0.88)},{_fmt(hy - 2.0)} '
                f'L{_fmt(wx + waist_rx)},{_fmt(wy)} Z" fill="{pal["garment"]}" stroke="{INK}" stroke-width="2.3" stroke-linejoin="round"/>'
                f'<path d="M{_fmt(wx - 7.5)},{_fmt(wy)} L{_fmt(hx - 15.0)},{_fmt(hy + hem_ry*0.74)} '
                f'L{_fmt(hx + 15.0)},{_fmt(hy + hem_ry*0.74)} L{_fmt(wx + 7.5)},{_fmt(wy)} Z" '
                f'fill="{pal["garment_hi"]}" stroke="{pal["trim"]}" stroke-width="2.6" stroke-linejoin="round"/>'
            )
    else:
        # Sculpted asymmetric stride-responsive pleated dhoti (eliminates rigid circular skirt blob!)
        stride_bias = (0.16 * walk_cyc) if is_walk else (0.18 * combat_stride if is_combat else (0.20 if action == "charge" else 0.05 * sway))
        d_pts: List[str] = []
        for kd in range(32):
            ad = (kd / 32.0) * math.tau
            # Organic bilateral thigh-drape lobing + subtle wind/stride hem undulation
            lobe = 1.0 + 0.095 * math.cos(ad * 2.0) + 0.055 * math.sin(ad * 5.0 + sway * 1.4) + stride_bias * math.sin(ad)
            d_pts.append(f"{_fmt(hx + math.cos(ad)*hem_rx*0.86*lobe)},{_fmt(hy + math.sin(ad)*hem_ry*0.88*lobe)}")
        # Sculpted waist-to-hem S-curved side drapes wrapping both legs naturally
        left_hip = (wx - waist_rx * 1.04, wy + 2.0)
        right_hip = (wx + waist_rx * 1.04, wy + 2.0)
        left_hem = (hx - hem_rx * (0.86 - 0.06 * stride_bias), hy + 2.0 - 4.0 * stride_bias)
        right_hem = (hx + hem_rx * (0.86 + 0.06 * stride_bias), hy + 2.0 + 4.0 * stride_bias)
        parts.append(
            f'<polygon points="{" ".join(d_pts)}" fill="{pal["garment_shade"]}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<path d="M{_fmt(left_hip[0])},{_fmt(left_hip[1])} '
            f'Q{_fmt((left_hip[0]+left_hem[0])*0.5 - 5.0)},{_fmt((left_hip[1]+left_hem[1])*0.5)} {_fmt(left_hem[0])},{_fmt(left_hem[1])} '
            f'Q{_fmt(hx - hem_rx*0.24)},{_fmt(hy + hem_ry*0.92)} {_fmt(hx)},{_fmt(hy + hem_ry*0.72)} '
            f'Q{_fmt(hx + hem_rx*0.24)},{_fmt(hy + hem_ry*0.96 + 6.0*stride_bias)} {_fmt(right_hem[0])},{_fmt(right_hem[1])} '
            f'Q{_fmt((right_hip[0]+right_hem[0])*0.5 + 5.0)},{_fmt((right_hip[1]+right_hem[1])*0.5)} {_fmt(right_hip[0])},{_fmt(right_hip[1])} Z" '
            f'fill="{pal["garment"]}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
            # Central pleated kachcha front drape panel fluttering organically with stride
            f'<path d="M{_fmt(wx - 7.5)},{_fmt(wy + 2.0)} '
            f'Q{_fmt(hx - 12.0 + 6.0*stride_bias)},{_fmt((wy+hy)*0.55)} {_fmt(hx - 13.0 + 9.0*stride_bias)},{_fmt(hy + hem_ry*0.76)} '
            f'Q{_fmt(hx + 4.0*stride_bias)},{_fmt(hy + hem_ry*0.90)} {_fmt(hx + 13.0 + 9.0*stride_bias)},{_fmt(hy + hem_ry*0.74)} '
            f'Q{_fmt(hx + 11.0 + 4.0*stride_bias)},{_fmt((wy+hy)*0.55)} {_fmt(wx + 7.5)},{_fmt(wy + 2.0)} Z" '
            f'fill="{pal["garment_hi"]}" stroke="{pal["trim"]}" stroke-width="2.1" stroke-linejoin="round" opacity="0.90"/>'
        )
        # Subtle curved dhoti fold ribs + inner zari piping
        for kf in (-3, -2, -1, 1, 2, 3):
            afx = hx + kf * (hem_rx * 0.21)
            afy = hy + hem_ry * (0.64 - abs(kf) * 0.08)
            parts.append(
                f'<path d="M{_fmt(wx + kf*4.2)},{_fmt(wy + 3.0)} Q{_fmt((wx+afx)*0.5 + kf*2.0)},{_fmt((wy+afy)*0.5)} {_fmt(afx)},{_fmt(afy)}" '
                f'fill="none" stroke="{pal["garment_shade"]}" stroke-width="2.0" stroke-linecap="round" opacity="0.72"/>'
            )
        parts.append(
            f'<path d="M{_fmt(hx - hem_rx*0.78)},{_fmt(hy - 2.0)} '
            f'A{_fmt(hem_rx*0.78)},{_fmt(hem_ry*0.76)} 0 0,0 {_fmt(hx + hem_rx*0.78)},{_fmt(hy - 2.0)}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.0" stroke-dasharray="6 4" opacity="0.82"/>'
        )
        if canon == "shiva":
            for k in (-2, -1, 0, 1, 2):
                sx0 = wx + k * 7.5
                sx1 = hx + k * 12.5
                parts.append(
                    f'<path d="M{_fmt(sx0)},{_fmt(wy + 6)} Q{_fmt((sx0+sx1)*0.5 + 4)},{_fmt((wy+hy)*0.5)} {_fmt(sx1)},{_fmt(hy + hem_ry*0.45)}" '
                    f'fill="none" stroke="{pal["trim"]}" stroke-width="3.0" stroke-linecap="round"/>'
                )
        elif canon == "krishna":
            parts.append(
                f'<path d="M{_fmt(wx - 6.0)},{_fmt(wy)} L{_fmt(hx - 13.0)},{_fmt(hy + hem_ry*0.70)} '
                f'L{_fmt(hx + 13.0)},{_fmt(hy + hem_ry*0.70)} L{_fmt(wx + 6.0)},{_fmt(wy)} Z" '
                f'fill="{pal["garment_hi"]}" stroke="{pal["trim"]}" stroke-width="2.5" stroke-linejoin="round"/>'
                f'<path d="M{_fmt(hx - hem_rx*0.82)},{_fmt(hy)} '
                f'A{_fmt(hem_rx*0.82)},{_fmt(hem_ry*0.80)} 0 0,0 {_fmt(hx + hem_rx*0.82)},{_fmt(hy)}" '
                f'fill="none" stroke="{pal["trim"]}" stroke-width="4.4" stroke-linecap="round"/>'
            )
        else:
            parts.append(
                f'<path d="M{_fmt(hx - hem_rx*0.82)},{_fmt(hy)} '
                f'A{_fmt(hem_rx*0.82)},{_fmt(hem_ry*0.80)} 0 0,0 {_fmt(hx + hem_rx*0.82)},{_fmt(hy)}" '
                f'fill="none" stroke="{pal["trim"]}" stroke-width="4.0" stroke-linecap="round"/>'
            )

    # 2b. Foreshortened Overhead Kicking Leg, Sweeping Zari Hem Arc & Golden Payal Sparkles
    # Drawn OVER the parted skirt channel so ZERO skirt clipping occurs at 40° or 60°!
    if is_saree_kick:
        spin_yaw = (0.38 * math.sin(phase * math.tau)) if is_spin_kick else 0.0
        cos_y, sin_y = math.cos(spin_yaw), math.sin(spin_yaw)
        def _rot_kick(kx: float, ky: float, kz: float) -> Tuple[float, float, float]:
            return (16.0 + kx * cos_y - ky * sin_y, 6.0 + kx * sin_y + ky * cos_y, kz)
        hip_3d = (16.0, 6.0, 56.0 + alt_z)
        knee_3d = _rot_kick(46.0 * kick_env, 28.0 * kick_env, 46.0 + 22.0 * kick_env + alt_z)
        ankle_3d = _rot_kick(96.0 * kick_env, 56.0 * kick_env, 18.0 + 42.0 * kick_env + alt_z)
        foot_3d = _rot_kick(114.0 * kick_env, 66.0 * kick_env, 14.0 + 48.0 * kick_env + alt_z)

        p_hip = proj.pt(*hip_3d)
        p_knee = proj.pt(*knee_3d)
        p_ank = proj.pt(*ankle_3d)
        p_ft = proj.pt(*foot_3d)

        # Ground shadow beneath extended kicking foot for 3D aerial height cue
        sh_ft = proj.pt(foot_3d[0], foot_3d[1], 0.0)
        sh_rx_k, sh_ry_k = proj.ellipse_radii(18.0 * kick_env + 6.0, 12.0 * kick_env + 4.0, 0.0)
        parts.append(
            f'<ellipse cx="{_fmt(sh_ft[0])}" cy="{_fmt(sh_ft[1])}" rx="{_fmt(sh_rx_k)}" ry="{_fmt(sh_ry_k)}" '
            f'fill="{SHADOW_PLUM}" opacity="{_fmt(0.32 * kick_env)}"/>'
        )

        # Sweeping golden zari hem arc trailing beneath & behind the kicking leg
        za0 = proj.pt(-10.0, 44.0, 24.0)
        za1 = proj.pt(48.0 * kick_env + 18.0, 74.0 * kick_env + 22.0, 32.0 * kick_env + 14.0)
        za2 = proj.pt(96.0 * kick_env + 26.0, 44.0 * kick_env + 10.0, 44.0 * kick_env + 16.0)
        parts.append(
            f'<path d="M{_fmt(za0[0])},{_fmt(za0[1])} Q{_fmt(za1[0])},{_fmt(za1[1])} {_fmt(za2[0])},{_fmt(za2[1])}" '
            f'fill="none" stroke="{SAFFRON}" stroke-width="11.0" stroke-linecap="round" opacity="{_fmt(0.42 * kick_env)}"/>'
            f'<path d="M{_fmt(za0[0])},{_fmt(za0[1])} Q{_fmt(za1[0])},{_fmt(za1[1])} {_fmt(za2[0])},{_fmt(za2[1])}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="6.4" stroke-linecap="round" opacity="{_fmt(0.86 * kick_env)}"/>'
            f'<path d="M{_fmt(za0[0])},{_fmt(za0[1])} Q{_fmt(za1[0])},{_fmt(za1[1])} {_fmt(za2[0])},{_fmt(za2[1])}" '
            f'fill="none" stroke="{CREAM}" stroke-width="2.4" stroke-dasharray="10 6" stroke-linecap="round" opacity="{_fmt(0.92 * kick_env)}"/>'
        )

        # Draped thigh sheath + billowing pleated silk flare wrapping hip -> knee
        th_w = 22.0 if saree_style in ("veeragachche", "nauvari") else 24.5
        parts.append(
            f'<line x1="{_fmt(p_hip[0])}" y1="{_fmt(p_hip[1])}" x2="{_fmt(p_knee[0])}" y2="{_fmt(p_knee[1])}" '
            f'stroke="{INK}" stroke-width="{_fmt(th_w + 4.4)}" stroke-linecap="round"/>'
            f'<line x1="{_fmt(p_hip[0])}" y1="{_fmt(p_hip[1])}" x2="{_fmt(p_knee[0])}" y2="{_fmt(p_knee[1])}" '
            f'stroke="{pal["garment"]}" stroke-width="{_fmt(th_w)}" stroke-linecap="round"/>'
            f'<line x1="{_fmt(p_hip[0])}" y1="{_fmt(p_hip[1])}" x2="{_fmt(p_knee[0])}" y2="{_fmt(p_knee[1])}" '
            f'stroke="{pal["garment_hi"]}" stroke-width="{_fmt(th_w * 0.42)}" stroke-linecap="round"/>'
        )
        # Billowing silk cuff & zari border right at the knee/mid-calf parting
        cuff_pt = (p_knee[0] * 0.65 + p_ank[0] * 0.35, p_knee[1] * 0.65 + p_ank[1] * 0.35)
        parts.append(
            f'<path d="M{_fmt(p_hip[0])},{_fmt(p_hip[1] + 5.0)} '
            f'Q{_fmt(p_knee[0] - 8.0 * proj.facing)},{_fmt(p_knee[1] + 22.0)} {_fmt(cuff_pt[0] - 10.0 * proj.facing)},{_fmt(cuff_pt[1] + 12.0)} '
            f'L{_fmt(cuff_pt[0] + 6.0 * proj.facing)},{_fmt(cuff_pt[1] - 6.0)} Z" '
            f'fill="{pal["garment_hi"]}" stroke="{INK}" stroke-width="2.1" stroke-linejoin="round"/>'
            f'<path d="M{_fmt(cuff_pt[0] - 10.0 * proj.facing)},{_fmt(cuff_pt[1] + 12.0)} '
            f'Q{_fmt(cuff_pt[0] - 2.0 * proj.facing)},{_fmt(cuff_pt[1] + 3.0)} {_fmt(cuff_pt[0] + 6.0 * proj.facing)},{_fmt(cuff_pt[1] - 6.0)}" '
            f'fill="none" stroke="{pal["trim"]}" stroke-width="4.2" stroke-linecap="round"/>'
        )

        # Foreshortened lower calf & ankle extending cleanly past the zari cuff
        calf_col = pal["garment"] if saree_style in ("veeragachche", "nauvari") else pal["skin"]
        parts.append(
            f'<line x1="{_fmt(p_knee[0])}" y1="{_fmt(p_knee[1])}" x2="{_fmt(p_ank[0])}" y2="{_fmt(p_ank[1])}" '
            f'stroke="{INK}" stroke-width="16.8" stroke-linecap="round"/>'
            f'<line x1="{_fmt(p_knee[0])}" y1="{_fmt(p_knee[1])}" x2="{_fmt(p_ank[0])}" y2="{_fmt(p_ank[1])}" '
            f'stroke="{calf_col}" stroke-width="12.2" stroke-linecap="round"/>'
        )
        if saree_style in ("veeragachche", "nauvari"):
            # Ornate golden zari warrior-drape cuff just above the bare ankle
            ank_cuff = (p_knee[0] * 0.25 + p_ank[0] * 0.75, p_knee[1] * 0.25 + p_ank[1] * 0.75)
            parts.append(
                f'<line x1="{_fmt(ank_cuff[0])}" y1="{_fmt(ank_cuff[1])}" x2="{_fmt(p_ank[0])}" y2="{_fmt(p_ank[1])}" '
                f'stroke="{pal["skin"]}" stroke-width="10.2" stroke-linecap="round"/>'
                f'<circle cx="{_fmt(ank_cuff[0])}" cy="{_fmt(ank_cuff[1])}" r="7.4" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="3.6"/>'
            )

        # Pointed striking foot + vermilion alta accent + ornate golden payal anklet with ghungroo bells
        ft_ang = math.degrees(math.atan2(p_ft[1] - p_ank[1], p_ft[0] - p_ank[0]))
        parts.append(
            f'<g transform="translate({_fmt(p_ft[0])},{_fmt(p_ft[1])}) rotate({_fmt(ft_ang)})">'
            f'<ellipse cx="0" cy="0" rx="13.0" ry="7.4" fill="{pal["skin"]}" stroke="{INK}" stroke-width="2.1"/>'
            f'<ellipse cx="3.0" cy="0" rx="8.0" ry="4.4" fill="{CRIMSON_LIGHT}" opacity="0.45"/>'
            f'</g>'
            f'<circle cx="{_fmt(p_ank[0])}" cy="{_fmt(p_ank[1])}" r="7.2" fill="none" stroke="{INK}" stroke-width="4.4"/>'
            f'<circle cx="{_fmt(p_ank[0])}" cy="{_fmt(p_ank[1])}" r="7.2" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.6"/>'
        )
        # Ghungroo beads around payal
        for b in range(5):
            ba = math.radians(b * 72.0 + phase * 180.0)
            bx = p_ank[0] + math.cos(ba) * 7.8
            by = p_ank[1] + math.sin(ba) * 7.8
            parts.append(f'<circle cx="{_fmt(bx)}" cy="{_fmt(by)}" r="2.2" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="0.9"/>')

        # Golden Payal Strike Sparkles radiating from the kicking foot/ankle!
        sp_cx, sp_cy = p_ft[0] + 10.0 * proj.facing, p_ft[1] + 2.0
        sp_r = 16.0 * kick_env + 6.0
        parts.append(
            f'<circle cx="{_fmt(sp_cx)}" cy="{_fmt(sp_cy)}" r="{_fmt(sp_r * 1.25)}" fill="{GOLD_BRIGHT}" opacity="{_fmt(0.28 * kick_env)}"/>'
            f'<circle cx="{_fmt(sp_cx)}" cy="{_fmt(sp_cy)}" r="{_fmt(sp_r * 0.85)}" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.2" stroke-dasharray="5 4" opacity="{_fmt(0.82 * kick_env)}"/>'
        )
        for sk in range(6):
            sa = math.radians(sk * 60.0 + phase * 120.0)
            sd = sp_r * (1.15 if sk % 2 == 0 else 1.55)
            sx = sp_cx + math.cos(sa) * sd
            sy = sp_cy + math.sin(sa) * sd * 0.86
            sr = (6.5 if sk % 2 == 0 else 4.5) * kick_env + 1.5
            # 4-point warm gold/cream star glint
            parts.append(
                f'<path d="M{_fmt(sx)},{_fmt(sy - sr)} L{_fmt(sx + sr*0.32)},{_fmt(sy - sr*0.32)} '
                f'L{_fmt(sx + sr)},{_fmt(sy)} L{_fmt(sx + sr*0.32)},{_fmt(sy + sr*0.32)} '
                f'L{_fmt(sx)},{_fmt(sy + sr)} L{_fmt(sx - sr*0.32)},{_fmt(sy + sr*0.32)} '
                f'L{_fmt(sx - sr)},{_fmt(sy)} L{_fmt(sx - sr*0.32)},{_fmt(sy - sr*0.32)} Z" '
                f'fill="{CREAM if sk % 2 == 0 else GOLD_BRIGHT}" stroke="{EMBER}" stroke-width="1.1"/>'
            )

    # Waistband (serpent belt for Ganesha, golden kamarbandh for others)
    if canon == "ganesha":
        parts.append(
            f'<ellipse cx="{_fmt(wx)}" cy="{_fmt(wy)}" rx="{_fmt(waist_rx*1.08)}" ry="{_fmt(waist_ry*0.98)}" '
            f'fill="#4e7854" stroke="{INK}" stroke-width="2.4"/>'
            f'<circle cx="{_fmt(wx + waist_rx*0.98)}" cy="{_fmt(wy + 3.0)}" r="4.8" fill="#5e8c64" stroke="{INK}" stroke-width="1.7"/>'
        )
    else:
        parts.append(
            f'<ellipse cx="{_fmt(wx)}" cy="{_fmt(wy)}" rx="{_fmt(waist_rx*1.04)}" ry="{_fmt(waist_ry*0.95)}" '
            f'fill="{GOLD}" stroke="{INK}" stroke-width="2.2"/>'
        )

    # 3. Trailing Pallu / Uttariya / War Cape Ribbon sweeping dynamically in 3D!
    if is_saree_kick and is_sari_canon:
        # Sculpted variable-width spiralling counter-motion pallu ribbon with ground shadow, dual korvai borders & tassels!
        spin_whip = 1.18 if is_spin_kick else 1.0
        sp3 = [
            (-24.0, -8.0, 92.0 + alt_z),
            ((-76.0 - 16.0 * kick_env) * spin_whip, -54.0 - 14.0 * sway, 82.0 + alt_z),
            ((-132.0 - 18.0 * kick_env) * spin_whip, -14.0 + 14.0 * sway, 54.0 + alt_z),
            ((-130.0 - 14.0 * kick_env) * spin_whip, 38.0 - 10.0 * sway, 28.0 + alt_z),
            ((-96.0 - 10.0 * kick_env) * spin_whip, 64.0 + 8.0 * sway, 16.0 + alt_z),
            ((-68.0 - 6.0 * kick_env) * spin_whip, 46.0 + 6.0 * sway, 10.0 + alt_z),
        ]
        # Ground-plane cast shadow beneath spiralling pallu
        sh_sp = [proj.sun_shadow_pt(*pt3) for pt3 in sp3]
        d_sh_sp = (
            f"M{_fmt(sh_sp[0][0])},{_fmt(sh_sp[0][1])} "
            f"C{_fmt(sh_sp[1][0])},{_fmt(sh_sp[1][1])} {_fmt(sh_sp[2][0])},{_fmt(sh_sp[2][1])} {_fmt(sh_sp[3][0])},{_fmt(sh_sp[3][1])} "
            f"S{_fmt(sh_sp[4][0])},{_fmt(sh_sp[4][1])} {_fmt(sh_sp[5][0])},{_fmt(sh_sp[5][1])}"
        )
        parts.append(
            f'<path d="{d_sh_sp}" fill="none" stroke="{SHADOW_PLUM}" stroke-width="19.0" stroke-linecap="round" opacity="0.24"/>'
        )
        # Sample two smooth cubic segments to build a tapered billowing silk spiral polygon
        p2d = [proj.pt(*pt3) for pt3 in sp3]
        # Reflect control point for C2-continuous S-curve second cubic
        cp4_a = (2.0 * p2d[3][0] - p2d[2][0], 2.0 * p2d[3][1] - p2d[2][1])
        segs = [(p2d[0], p2d[1], p2d[2], p2d[3]), (p2d[3], cp4_a, p2d[4], p2d[5])]
        u_edge: List[Tuple[float, float]] = []
        l_edge: List[Tuple[float, float]] = []
        c_pts_s: List[Tuple[float, float]] = []
        total_steps = 16
        for idx_step in range(total_steps + 1):
            u_glob = idx_step / total_steps
            seg_i = 0 if u_glob <= 0.5 else 1
            t = (u_glob * 2.0) if seg_i == 0 else ((u_glob - 0.5) * 2.0)
            q0, q1, q2, q3 = segs[seg_i]
            mt = 1.0 - t
            sx = mt**3 * q0[0] + 3 * mt**2 * t * q1[0] + 3 * mt * t**2 * q2[0] + t**3 * q3[0]
            sy = mt**3 * q0[1] + 3 * mt**2 * t * q1[1] + 3 * mt * t**2 * q2[1] + t**3 * q3[1]
            dx = 3 * mt**2 * (q1[0] - q0[0]) + 6 * mt * t * (q2[0] - q1[0]) + 3 * t**2 * (q3[0] - q2[0])
            dy = 3 * mt**2 * (q1[1] - q0[1]) + 6 * mt * t * (q2[1] - q1[1]) + 3 * t**2 * (q3[1] - q2[1])
            dlen = max(1e-3, math.hypot(dx, dy))
            nx, ny = -dy / dlen, dx / dlen
            half_w = 6.2 + 9.2 * (u_glob ** 0.78) + 2.0 * math.sin(u_glob * math.pi * 3.0)
            c_pts_s.append((sx, sy))
            u_edge.append((sx + nx * half_w, sy + ny * half_w))
            l_edge.append((sx - nx * half_w, sy - ny * half_w))
        poly_sp = " ".join(f"{_fmt(x)},{_fmt(y)}" for x, y in (u_edge + list(reversed(l_edge))))
        d_u_sp = "M" + " L".join(f"{_fmt(x)},{_fmt(y)}" for x, y in u_edge)
        d_l_sp = "M" + " L".join(f"{_fmt(x)},{_fmt(y)}" for x, y in l_edge)
        d_c_sp = "M" + " L".join(f"{_fmt(x)},{_fmt(y)}" for x, y in c_pts_s)
        parts.append(
            f'<polygon points="{poly_sp}" fill="{pal["drape"]}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<path d="{d_c_sp}" fill="none" stroke="{pal["garment_hi"]}" stroke-width="4.6" stroke-linecap="round" opacity="0.60"/>'
            f'<path d="{d_u_sp}" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<path d="{d_l_sp}" fill="none" stroke="{GOLD}" stroke-width="2.8" stroke-linecap="round"/>'
            f'<path d="{d_c_sp}" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.0" stroke-dasharray="7 6" stroke-linecap="round" opacity="0.78"/>'
        )
        # Ornate golden zari end-panel bar & 5 fluttering fringe tassels at spiral tip
        ue, le = u_edge[-1], l_edge[-1]
        up, lp = u_edge[-2], l_edge[-2]
        parts.append(
            f'<polygon points="{_fmt(up[0])},{_fmt(up[1])} {_fmt(ue[0])},{_fmt(ue[1])} '
            f'{_fmt(le[0])},{_fmt(le[1])} {_fmt(lp[0])},{_fmt(lp[1])}" '
            f'fill="{GOLD}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'
        )
        tdx = c_pts_s[-1][0] - c_pts_s[-2][0]
        tdy = c_pts_s[-1][1] - c_pts_s[-2][1]
        tlen = max(1e-3, math.hypot(tdx, tdy))
        tdx, tdy = tdx / tlen * 10.0, tdy / tlen * 10.0
        for kt in range(5):
            ft = (kt + 0.5) / 5.0
            fx0 = ue[0] * (1.0 - ft) + le[0] * ft
            fy0 = ue[1] * (1.0 - ft) + le[1] * ft
            parts.append(
                f'<line x1="{_fmt(fx0)}" y1="{_fmt(fy0)}" x2="{_fmt(fx0 + tdx)}" y2="{_fmt(fy0 + tdy)}" '
                f'stroke="{GOLD_BRIGHT}" stroke-width="2.2" stroke-linecap="round"/>'
                f'<circle cx="{_fmt(fx0 + tdx)}" cy="{_fmt(fy0 + tdy)}" r="1.8" fill="{CREAM}"/>'
            )
    else:
        # Sculpted shoulder-anchored S-wave wind-swept pallu / uttariya / royal cape with ground shadow & zari fringe!
        ribbon_pull = 1.42 if action in ("charge", "saree_kick", "walk") else (1.24 if canon in ("narada", "karna", "arjuna", "rama") else 1.12)
        wind_side = 1.0 if canon in ("krishna", "narada") else -1.0
        wind_wave = 14.0 * math.sin(phase * math.tau + (0.7 if wind_side > 0 else 0.0))
        r3_0 = (wind_side * 22.0, -6.0, 95.0 + alt_z)
        r3_1 = (wind_side * 54.0 * ribbon_pull, -32.0 - wind_wave, 74.0 + alt_z * 0.85)
        r3_2 = (wind_side * 86.0 * ribbon_pull, -8.0 + wind_wave * 1.15, 36.0 + alt_z * 0.62)
        r3_3 = (wind_side * 112.0 * ribbon_pull, 18.0 - wind_wave * 0.85, 16.0 + alt_z * 0.40)
        # Soft cast shadow of floating pallu on ground plane z=0
        sh_r0 = proj.sun_shadow_pt(*r3_0)
        sh_r1 = proj.sun_shadow_pt(*r3_1)
        sh_r2 = proj.sun_shadow_pt(*r3_2)
        sh_r3 = proj.sun_shadow_pt(*r3_3)
        parts.append(
            f'<path d="M{_fmt(sh_r0[0])},{_fmt(sh_r0[1])} C{_fmt(sh_r1[0])},{_fmt(sh_r1[1])} {_fmt(sh_r2[0])},{_fmt(sh_r2[1])} {_fmt(sh_r3[0])},{_fmt(sh_r3[1])}" '
            f'fill="none" stroke="{SHADOW_PLUM}" stroke-width="18.0" stroke-linecap="round" opacity="0.24"/>'
        )
        # Sample cubic Bezier spine to build an organic tapering silk ribbon polygon
        p0, p1, p2, p3 = proj.pt(*r3_0), proj.pt(*r3_1), proj.pt(*r3_2), proj.pt(*r3_3)
        n_seg = 12
        upper_edge: List[Tuple[float, float]] = []
        lower_edge: List[Tuple[float, float]] = []
        spine_pts: List[Tuple[float, float]] = []
        for ks in range(n_seg + 1):
            t = ks / n_seg
            mt = 1.0 - t
            sx = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
            sy = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
            dx = 3 * mt**2 * (p1[0] - p0[0]) + 6 * mt * t * (p2[0] - p1[0]) + 3 * t**2 * (p3[0] - p2[0])
            dy = 3 * mt**2 * (p1[1] - p0[1]) + 6 * mt * t * (p2[1] - p1[1]) + 3 * t**2 * (p3[1] - p2[1])
            dlen = max(1e-3, math.hypot(dx, dy))
            nx, ny = -dy / dlen, dx / dlen
            # Ribbon flares smoothly from 6.5u at shoulder to 14.5u billowing tail
            half_w = 6.5 + 8.0 * (t ** 0.85) + 1.8 * math.sin(t * math.pi * 2.0 + sway)
            spine_pts.append((sx, sy))
            upper_edge.append((sx + nx * half_w, sy + ny * half_w))
            lower_edge.append((sx - nx * half_w, sy - ny * half_w))
        poly_ribbon = " ".join(f"{_fmt(x)},{_fmt(y)}" for x, y in (upper_edge + list(reversed(lower_edge))))
        d_upper = "M" + " L".join(f"{_fmt(x)},{_fmt(y)}" for x, y in upper_edge)
        d_lower = "M" + " L".join(f"{_fmt(x)},{_fmt(y)}" for x, y in lower_edge)
        d_mid = "M" + " L".join(f"{_fmt(x)},{_fmt(y)}" for x, y in spine_pts)
        parts.append(
            f'<polygon points="{poly_ribbon}" fill="{pal["drape"]}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
            f'<path d="{d_mid}" fill="none" stroke="{pal["garment_hi"]}" stroke-width="4.2" stroke-linecap="round" opacity="0.52"/>'
            f'<path d="{d_upper}" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.8" stroke-linecap="round"/>'
            f'<path d="{d_lower}" fill="none" stroke="{GOLD}" stroke-width="2.6" stroke-linecap="round"/>'
        )
        # Banarasi zari end-panel bar & delicate golden fringe tassels at tail
        u_end, l_end = upper_edge[-1], lower_edge[-1]
        u_prev, l_prev = upper_edge[-2], lower_edge[-2]
        parts.append(
            f'<polygon points="{_fmt(u_prev[0])},{_fmt(u_prev[1])} {_fmt(u_end[0])},{_fmt(u_end[1])} '
            f'{_fmt(l_end[0])},{_fmt(l_end[1])} {_fmt(l_prev[0])},{_fmt(l_prev[1])}" '
            f'fill="{GOLD}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'
        )
        tx_dir = (p3[0] - spine_pts[-2][0])
        ty_dir = (p3[1] - spine_pts[-2][1])
        t_len = max(1e-3, math.hypot(tx_dir, ty_dir))
        tx_dir, ty_dir = tx_dir / t_len * 8.5, ty_dir / t_len * 8.5
        for kt in range(4):
            f_t = (kt + 0.5) / 4.0
            fx0 = u_end[0] * (1.0 - f_t) + l_end[0] * f_t
            fy0 = u_end[1] * (1.0 - f_t) + l_end[1] * f_t
            parts.append(
                f'<line x1="{_fmt(fx0)}" y1="{_fmt(fy0)}" x2="{_fmt(fx0 + tx_dir)}" y2="{_fmt(fy0 + ty_dir)}" '
                f'stroke="{GOLD_BRIGHT}" stroke-width="2.1" stroke-linecap="round"/>'
            )

    if canon == "hanuman":
        t0 = proj.pt(0.0, -18.0, 48.0 + alt_z)
        t1 = proj.pt(54.0, -48.0 - 14.0 * sway, 58.0 + alt_z * 0.85)
        t2 = proj.pt(86.0, -24.0 + 18.0 * sway, 86.0 + alt_z * 0.72)
        t3 = proj.pt(68.0, -6.0 + 12.0 * sway, 108.0 + alt_z * 0.65)
        parts.append(
            f'<path d="M{_fmt(t0[0])},{_fmt(t0[1])} C{_fmt(t1[0])},{_fmt(t1[1])} {_fmt(t2[0])},{_fmt(t2[1])} {_fmt(t3[0])},{_fmt(t3[1])}" '
            f'fill="none" stroke="{INK}" stroke-width="11.0" stroke-linecap="round"/>'
            f'<path d="M{_fmt(t0[0])},{_fmt(t0[1])} C{_fmt(t1[0])},{_fmt(t1[1])} {_fmt(t2[0])},{_fmt(t2[1])} {_fmt(t3[0])},{_fmt(t3[1])}" '
            f'fill="none" stroke="{pal["skin"]}" stroke-width="6.8" stroke-linecap="round"/>'
            f'<circle cx="{_fmt(t3[0])}" cy="{_fmt(t3[1])}" r="6.5" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.9"/>'
        )

    return "".join(parts)


# ---------------------------------------------------------------------------
# Multi-Arm 360° Radial Weapon Fan, Action Articulation & Overhead Smear Arcs
# ---------------------------------------------------------------------------

def _draw_overhead_weapon_smear_arcs(
    canon: str,
    proj: _BirdseyeProj,
    action: str,
    phase: float,
    strike: float,
    alt_z: float = 0.0,
) -> str:
    """
    Sweeping overhead weapon-reach smear arcs in warm crayon gold/saffron/crimson/ivory.
    Amplified smoothly as pitch approaches 60° to showcase 360° radial weapon velocity.
    """
    parts: List[str] = []
    if action == "idle":
        return ""

    smear_primary = CRIMSON_LIGHT if canon == "kali" else (AMBER_ARC if canon == "indra" else GOLD_BRIGHT)
    smear_core = IVORY if canon != "kali" else CREAM
    wheel_z = 94.0 + alt_z

    if action == "multi_arm_fan":
        # Full 360° segmented radial motion smear arcs ringing the weapon wheel
        r_outer = 128.0
        spin_deg = phase * 360.0
        for k in range(4):
            a0 = math.radians(spin_deg + k * 90.0)
            a1 = math.radians(spin_deg + k * 90.0 + 48.0)
            am = 0.5 * (a0 + a1)
            p0 = proj.pt(math.cos(a0) * r_outer, math.sin(a0) * r_outer * 0.84, wheel_z)
            pm = proj.pt(math.cos(am) * (r_outer + 14.0), math.sin(am) * (r_outer + 14.0) * 0.84, wheel_z + 4.0)
            p1 = proj.pt(math.cos(a1) * r_outer, math.sin(a1) * r_outer * 0.84, wheel_z)
            op = 0.42 + 0.30 * proj.t_steep
            parts.append(
                f'<path d="M{_fmt(p0[0])},{_fmt(p0[1])} Q{_fmt(pm[0])},{_fmt(pm[1])} {_fmt(p1[0])},{_fmt(p1[1])}" '
                f'fill="none" stroke="{smear_primary}" stroke-width="8.0" stroke-linecap="round" opacity="{_fmt(op)}"/>'
                f'<path d="M{_fmt(p0[0])},{_fmt(p0[1])} Q{_fmt(pm[0])},{_fmt(pm[1])} {_fmt(p1[0])},{_fmt(p1[1])}" '
                f'fill="none" stroke="{smear_core}" stroke-width="2.6" stroke-linecap="round" opacity="{_fmt(op + 0.16)}"/>'
            )
    elif action == "combat_strike" and strike > 0.12:
        # Wide sweeping overhead slash arc + secondary trailing smear
        s0 = proj.pt(-88.0, 52.0, 88.0)
        s1 = proj.pt(14.0, 128.0, 82.0)
        s2 = proj.pt(112.0, 44.0, 92.0)
        s0b = proj.pt(-74.0, 34.0, 92.0)
        s1b = proj.pt(12.0, 102.0, 86.0)
        s2b = proj.pt(94.0, 28.0, 96.0)
        parts.append(
            f'<path d="M{_fmt(s0[0])},{_fmt(s0[1])} Q{_fmt(s1[0])},{_fmt(s1[1])} {_fmt(s2[0])},{_fmt(s2[1])}" '
            f'fill="none" stroke="{smear_primary}" stroke-width="11.5" stroke-linecap="round" opacity="{_fmt(0.80*strike)}"/>'
            f'<path d="M{_fmt(s0[0])},{_fmt(s0[1])} Q{_fmt(s1[0])},{_fmt(s1[1])} {_fmt(s2[0])},{_fmt(s2[1])}" '
            f'fill="none" stroke="{smear_core}" stroke-width="3.8" stroke-linecap="round" opacity="{_fmt(0.92*strike)}"/>'
            f'<path d="M{_fmt(s0b[0])},{_fmt(s0b[1])} Q{_fmt(s1b[0])},{_fmt(s1b[1])} {_fmt(s2b[0])},{_fmt(s2b[1])}" '
            f'fill="none" stroke="{SAFFRON}" stroke-width="5.2" stroke-linecap="round" opacity="{_fmt(0.55*strike)}"/>'
        )
    elif action == "spinning_kick":
        # Sweeping 240° golden-crimson rotational kick & silk vortex smear ring
        r_sw = 118.0
        base_deg = phase * 360.0
        for k in range(3):
            a0 = math.radians(base_deg + k * 120.0)
            a1 = math.radians(base_deg + k * 120.0 + 62.0)
            am = 0.5 * (a0 + a1)
            p0 = proj.pt(math.cos(a0) * r_sw, math.sin(a0) * r_sw * 0.86, 48.0 + alt_z)
            pm = proj.pt(math.cos(am) * (r_sw + 18.0), math.sin(am) * (r_sw + 18.0) * 0.86, 52.0 + alt_z)
            p1 = proj.pt(math.cos(a1) * r_sw, math.sin(a1) * r_sw * 0.86, 48.0 + alt_z)
            parts.append(
                f'<path d="M{_fmt(p0[0])},{_fmt(p0[1])} Q{_fmt(pm[0])},{_fmt(pm[1])} {_fmt(p1[0])},{_fmt(p1[1])}" '
                f'fill="none" stroke="{smear_primary}" stroke-width="9.0" stroke-linecap="round" opacity="0.62"/>'
                f'<path d="M{_fmt(p0[0])},{_fmt(p0[1])} Q{_fmt(pm[0])},{_fmt(pm[1])} {_fmt(p1[0])},{_fmt(p1[1])}" '
                f'fill="none" stroke="{smear_core}" stroke-width="3.0" stroke-linecap="round" opacity="0.82"/>'
            )
    elif action == "leap_smash":
        # Dramatic overhead Gada aerial smash arc + crackling impact-wind crescent!
        g0 = proj.pt(-72.0, -48.0, 126.0 + alt_z)
        g1 = proj.pt(26.0, -10.0, 168.0 + alt_z)
        g2 = proj.pt(112.0, 68.0, 118.0 + alt_z)
        parts.append(
            f'<path d="M{_fmt(g0[0])},{_fmt(g0[1])} Q{_fmt(g1[0])},{_fmt(g1[1])} {_fmt(g2[0])},{_fmt(g2[1])}" '
            f'fill="none" stroke="{EMBER}" stroke-width="15.0" stroke-linecap="round" opacity="0.46"/>'
            f'<path d="M{_fmt(g0[0])},{_fmt(g0[1])} Q{_fmt(g1[0])},{_fmt(g1[1])} {_fmt(g2[0])},{_fmt(g2[1])}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="8.5" stroke-linecap="round" opacity="0.86"/>'
            f'<path d="M{_fmt(g0[0])},{_fmt(g0[1])} Q{_fmt(g1[0])},{_fmt(g1[1])} {_fmt(g2[0])},{_fmt(g2[1])}" '
            f'fill="none" stroke="{CREAM}" stroke-width="3.2" stroke-linecap="round" opacity="0.92"/>'
        )
    elif action == "charge":
        # Forward-sweeping wind/speed chevron arcs from overhead
        for side in (-1, 1):
            c0 = proj.pt(side * 42.0, 74.0, 86.0 + alt_z)
            c1 = proj.pt(side * 86.0, 26.0, 82.0 + alt_z)
            c2 = proj.pt(side * 98.0, -34.0, 74.0 + alt_z)
            parts.append(
                f'<path d="M{_fmt(c0[0])},{_fmt(c0[1])} Q{_fmt(c1[0])},{_fmt(c1[1])} {_fmt(c2[0])},{_fmt(c2[1])}" '
                f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="5.0" stroke-linecap="round" opacity="0.58"/>'
            )

    return "".join(parts)


def _smoothstep(edge0: float, edge1: float, x: float) -> float:
    if edge1 <= edge0:
        return 1.0 if x >= edge1 else 0.0
    t = max(0.0, min(1.0, (x - edge0) / (edge1 - edge0)))
    return t * t * (3.0 - 2.0 * t)


def _resolve_manifest_t(
    manifest_t: Optional[float],
    retract_t: Optional[float],
) -> Tuple[float, bool]:
    """
    Resolve dynamic arm manifestation factor in [0.0, 1.0] plus whether dynamic
    manifestation/retraction was explicitly requested.
      - manifest_t=0.0 -> 2 arms; 0.5 -> 4 arms; 1.0 -> 8 arms (full radial fan)
      - retract_t=0.0  -> full arms; 1.0 -> retracted to 2 arms
      - both None      -> (1.0, False) for 100% backward compatibility
    """
    if manifest_t is not None:
        return (_safe_float(manifest_t, 1.0, 0.0, 1.0), True)
    if retract_t is not None:
        return (1.0 - _safe_float(retract_t, 0.0, 0.0, 1.0), True)
    return (1.0, False)


def _draw_arm_manifestation_mandala(
    proj: _BirdseyeProj,
    manifest_val: float,
    phase: float,
    intensity: float = 1.0,
) -> str:
    """
    Warm-gold sacred mandala halo radiating around the foreshortened shoulders at 40° & 60°
    during 2 <-> 4 <-> 8 dynamic arm manifestation/retraction or multi-arm radial fan.
    """
    if intensity <= 0.02:
        return ""
    sh_z = 94.0
    cx, cy = proj.pt(0.0, -4.0, sh_z)
    r_base = 64.0 + 48.0 * manifest_val
    rx, ry = proj.ellipse_radii(r_base, r_base * 0.90, sh_z)
    irx, iry = proj.ellipse_radii(r_base * 0.68, r_base * 0.62, sh_z)
    spin = phase * 45.0
    op = max(0.18, min(0.92, intensity * (0.42 + 0.50 * manifest_val)))

    parts: List[str] = [
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(rx * 1.12)}" ry="{_fmt(ry * 1.12)}" '
        f'fill="{SAFFRON}" opacity="{_fmt(op * 0.22)}"/>',
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
        f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="4.2" opacity="{_fmt(op * 0.85)}"/>',
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(rx * 0.88)}" ry="{_fmt(ry * 0.88)}" '
        f'fill="none" stroke="{GOLD}" stroke-width="2.4" stroke-dasharray="10 6" opacity="{_fmt(op * 0.90)}"/>',
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(irx)}" ry="{_fmt(iry)}" '
        f'fill="none" stroke="{CREAM}" stroke-width="2.0" stroke-dasharray="5 5" opacity="{_fmt(op * 0.78)}"/>',
    ]
    # 8-petal warm-gold mandala lotus rays radiating around the shoulders
    for k in range(8):
        ang = math.radians(k * 45.0 + spin)
        p_in = (cx + math.cos(ang) * irx * 0.65, cy + math.sin(ang) * iry * 0.65)
        p_out = (cx + math.cos(ang) * rx * 1.04, cy + math.sin(ang) * ry * 1.04)
        p_l = (cx + math.cos(ang - 0.16) * rx * 0.82, cy + math.sin(ang - 0.16) * ry * 0.82)
        p_r = (cx + math.cos(ang + 0.16) * rx * 0.82, cy + math.sin(ang + 0.16) * ry * 0.82)
        parts.append(
            f'<path d="M{_fmt(p_in[0])},{_fmt(p_in[1])} Q{_fmt(p_l[0])},{_fmt(p_l[1])} {_fmt(p_out[0])},{_fmt(p_out[1])} '
            f'Q{_fmt(p_r[0])},{_fmt(p_r[1])} {_fmt(p_in[0])},{_fmt(p_in[1])} Z" '
            f'fill="{GOLD_BRIGHT}" stroke="{GOLD_DEEP}" stroke-width="1.3" opacity="{_fmt(op * 0.44)}"/>'
        )
    return "".join(parts)


def _draw_arms_and_weapons(
    canon: str,
    pal: Dict[str, str],
    proj: _BirdseyeProj,
    action: str,
    phase: float,
    uid: str,
    manifest_t: Optional[float] = None,
    retract_t: Optional[float] = None,
    alt_z: float = 0.0,
) -> str:
    """
    Render 2, 4, 6, or 8 foreshortened arms in true 3D radial arcs around the shoulders,
    supporting smooth 2 <-> 4 <-> 8 dynamic overhead arm manifestation/retraction in a
    warm-gold mandala halo at 40° and 60°, holding canon-authentic weapons with dynamic
    bent-elbow silhouettes and overhead smears.
    """
    parts: List[str] = []
    pulse = math.sin(phase * math.tau)
    strike = math.sin(phase * math.pi) if action == "combat_strike" else 0.0
    fan_boost = 1.15 if action == "multi_arm_fan" else 1.0
    m_val, is_explicit_manifest = _resolve_manifest_t(manifest_t, retract_t)

    arm_specs: List[Tuple[int, float, Tuple[float, float, float], Tuple[float, float, float], str, float]] = []

    is_kick_act = action in ("saree_kick", "spinning_kick")

    if canon == "durga":
        # Ordered in symmetric pairs (2 -> 4 -> 6 -> 8) for smooth 2 <-> 4 <-> 8 manifestation!
        # During saree_kick / spinning_kick, raise lower-right kicking-corridor arms clear so the kicking leg & zari sweep read 100% cleanly!
        arm_specs = [
            # Pair 0 (Primary 2 arms): Trishula & Sword
            (-1, 95.0, (-68.0, -18.0, 102.0), (-110.0 * fan_boost, -4.0, 114.0), "trishula", -58.0),
            (1, 95.0, (68.0, -22.0 if is_kick_act else -18.0, 108.0 if is_kick_act else 102.0), (112.0 * fan_boost, -12.0 if is_kick_act else -4.0, 122.0 if is_kick_act else 114.0), "sword", 46.0),
            # Pair 1 (4-arm tier): Chakra & Lotus
            (-1, 98.0, (-56.0, -44.0, 118.0), (-90.0 * fan_boost, -28.0, 132.0), "chakra", -28.0),
            (1, 98.0, (56.0, -46.0, 120.0), (92.0 * fan_boost, -32.0, 134.0), "lotus", 28.0),
            # Pair 2 (6-arm tier): Bow & Arrow
            (-1, 92.0, (-64.0, 16.0, 86.0), (-98.0 * fan_boost, 34.0, 92.0), "bow", -92.0),
            (1, 92.0, (68.0, -2.0 if is_kick_act else 16.0, 98.0 if is_kick_act else 86.0), (104.0 * fan_boost, 8.0 if is_kick_act else 34.0, 104.0 if is_kick_act else 92.0), "arrow", 72.0),
            # Pair 3 (8-arm tier): Shankha & Gada (lifted clear of kicking leg during saree_kick / spinning_kick!)
            (-1, 89.0, (-48.0, 38.0, 74.0), (-68.0 * fan_boost, 62.0, 78.0), "shankha", -125.0),
            (1, 94.0 if is_kick_act else 89.0, (58.0, -34.0 if is_kick_act else 38.0, 112.0 if is_kick_act else 74.0), (96.0 * fan_boost, -46.0 if is_kick_act else 62.0, 128.0 if is_kick_act else 78.0), "gada", 16.0 if is_kick_act else 120.0),
        ]
    elif canon == "shiva":
        trishula_thrust = 44.0 * strike
        arm_specs = [
            (1, 92.0, (54.0, 24.0 + trishula_thrust * 0.5, 86.0), (76.0, 62.0 + trishula_thrust, 84.0), "trishula", 148.0 if action == "combat_strike" else 42.0),
            (-1, 92.0, (-52.0, 22.0, 82.0), (-74.0, 48.0, 78.0), "shankha", -115.0),
            (-1, 98.0, (-60.0, -24.0, 108.0), (-96.0 * fan_boost, -18.0, 122.0), "damaru", -25.0),
            (1, 98.0, (60.0, -24.0, 108.0), (96.0 * fan_boost, -18.0, 122.0), "agni", 20.0),
        ]
    elif canon == "vishnu":
        arm_specs = [
            (1, 98.0, (60.0, -26.0, 110.0), (96.0 * fan_boost, -20.0, 124.0), "chakra", 15.0),
            (-1, 98.0, (-60.0, -26.0, 110.0), (-96.0 * fan_boost, -20.0, 124.0), "shankha", -25.0),
            (1, 92.0, (52.0, 26.0, 82.0), (76.0, 54.0, 78.0), "gada", 125.0),
            (-1, 92.0, (-52.0, 26.0, 82.0), (-76.0, 54.0, 78.0), "lotus", -125.0),
        ]
    elif canon == "rama":
        draw_pull = 14.0 * (0.5 + 0.5 * pulse) + 12.0 * strike
        arm_specs = [
            (-1, 96.0, (-56.0, 24.0, 95.0), (-92.0, 48.0, 98.0), "bow", -115.0),
            (1, 97.0, (60.0, -10.0 - draw_pull * 0.35, 102.0), (42.0, 28.0 - draw_pull * 0.45, 104.0), "arrow", -115.0),
        ]
    elif canon == "hanuman":
        if action == "leap_smash":
            # Soaring overhead Gada smash high above shoulders + dynamic aerial balance arm!
            smash_t = math.sin(phase * math.pi)
            arm_specs = [
                (1, 98.0, (64.0, -28.0 + 36.0 * smash_t, 126.0), (76.0, 12.0 + 48.0 * smash_t, 142.0), "gada", 18.0 + 44.0 * smash_t),
                (-1, 96.0, (-62.0, -24.0, 106.0), (-96.0, -16.0, 118.0), "agni", -42.0),
            ]
        else:
            swing = 36.0 * strike
            arm_specs = [
                (1, 96.0, (58.0, 14.0 + swing * 0.5, 98.0), (88.0, 40.0 + swing, 102.0), "gada", 45.0 + 55.0 * strike),
                (-1, 96.0, (-54.0, -18.0, 96.0), (-82.0, -22.0, 106.0), "agni", -35.0),
            ]
    elif canon == "bhima":
        if action == "leap_smash":
            # Vrikodara Bhima's colossal aerial Gada leap smash!
            smash_t = math.sin(phase * math.pi)
            arm_specs = [
                (1, 98.0, (66.0, -26.0 + 38.0 * smash_t, 128.0), (80.0, 14.0 + 50.0 * smash_t, 146.0), "gada", 22.0 + 48.0 * smash_t),
                (-1, 96.0, (-64.0, -18.0, 108.0), (-94.0, 12.0, 114.0), "shield", -68.0),
            ]
        else:
            swing = 38.0 * strike
            arm_specs = [
                (1, 96.0, (60.0, 16.0 + swing * 0.5, 98.0), (92.0, 44.0 + swing, 102.0), "gada", 48.0 + 56.0 * strike),
                (-1, 96.0, (-56.0, 18.0, 92.0), (-84.0, 46.0, 88.0), "shield", -118.0),
            ]
    elif canon == "ravana":
        # Full 10-arm radial Dashanana weapon spread (5 symmetric pairs: 2 <-> 4 <-> 6 <-> 8 <-> 10!)
        arm_specs = [
            # Pair 0 (Primary front-mid): Chandrahasa Sword & Trishula
            (1, 98.0, (66.0, -30.0, 108.0), (112.0 * fan_boost, -24.0, 120.0), "sword", 36.0),
            (-1, 98.0, (-66.0, -30.0, 108.0), (-112.0 * fan_boost, -24.0, 120.0), "trishula", -42.0),
            # Pair 1 (Upper-rear crest): Chakra & Battle Axe
            (1, 101.0, (52.0, -52.0, 122.0), (88.0 * fan_boost, -44.0, 134.0), "chakra", 18.0),
            (-1, 101.0, (-52.0, -52.0, 122.0), (-88.0 * fan_boost, -44.0, 134.0), "axe", -24.0),
            # Pair 2 (Mid-lateral): Gada & Bow
            (1, 95.0, (70.0, 4.0, 95.0), (114.0 * fan_boost, 14.0, 96.0), "gada", 78.0),
            (-1, 95.0, (-70.0, 4.0, 95.0), (-114.0 * fan_boost, 14.0, 96.0), "bow", -92.0),
            # Pair 3 (Lower-mid): Arrow & Shield
            (1, 91.0, (60.0, 32.0, 82.0), (92.0 * fan_boost, 52.0, 80.0), "arrow", 112.0),
            (-1, 91.0, (-60.0, 32.0, 82.0), (-92.0 * fan_boost, 52.0, 80.0), "shield", -118.0),
            # Pair 4 (Lower-front): Agni & Shankha
            (1, 88.0, (42.0, 50.0, 72.0), (62.0 * fan_boost, 76.0, 70.0), "agni", 142.0),
            (-1, 88.0, (-42.0, 50.0, 72.0), (-62.0 * fan_boost, 76.0, 70.0), "shankha", -142.0),
        ]
    elif canon == "kali":
        # 4-arm fierce Kali (expands to 8-arm Mahakali fan when manifest_t > 0.65!)
        slash = 38.0 * strike
        arm_specs = [
            (1, 98.0, (62.0, -24.0 + slash * 0.4, 114.0), (98.0 * fan_boost, (-8.0 if is_kick_act else 10.0) + slash, 124.0), "khadga", 44.0 + 52.0 * strike),
            (-1, 98.0, (-62.0, -24.0, 110.0), (-96.0 * fan_boost, -12.0, 122.0), "trishula", -42.0),
            (1, 92.0, (58.0, -10.0 if is_kick_act else 26.0, 98.0 if is_kick_act else 84.0), (90.0, 4.0 if is_kick_act else 56.0, 102.0 if is_kick_act else 82.0), "agni", 68.0 if is_kick_act else 115.0),
            (-1, 92.0, (-54.0, 26.0, 84.0), (-80.0, 56.0, 82.0), "damaru", -120.0),
        ]
        if is_explicit_manifest and m_val > 0.55:
            arm_specs.extend([
                (-1, 96.0, (-66.0, -44.0, 120.0), (-102.0 * fan_boost, -34.0, 132.0), "chakra", -28.0),
                (1, 96.0, (66.0, -44.0, 120.0), (102.0 * fan_boost, -34.0, 132.0), "sword", 28.0),
                (-1, 90.0, (-60.0, 4.0, 92.0), (-96.0 * fan_boost, 18.0, 96.0), "bow", -86.0),
                (1, 90.0, (60.0, 4.0, 92.0), (96.0 * fan_boost, 18.0, 96.0), "gada", 84.0),
            ])
    elif canon == "krishna":
        arm_specs = [
            (-1, 95.0, (-44.0, 22.0, 92.0), (-16.0, 44.0, 94.0), "bansuri", 12.0),
            (1, 95.0, (48.0, 24.0, 92.0), (22.0, 46.0, 94.0), "lotus" if action == "idle" else "chakra", 18.0),
        ]
        if action in ("multi_arm_fan", "combat_strike") or (is_explicit_manifest and m_val > 0.25):
            arm_specs.extend([
                (1, 99.0, (62.0, -22.0, 110.0), (96.0 * fan_boost, -14.0, 124.0), "chakra", 16.0),
                (-1, 99.0, (-62.0, -22.0, 110.0), (-96.0 * fan_boost, -14.0, 124.0), "shankha", -28.0),
            ])
    elif canon == "ganesha":
        arm_specs = [
            (-1, 90.0, (-54.0, 24.0, 80.0), (-72.0, 56.0, 78.0), "modak_bowl", -12.0),
            (1, 90.0, (54.0, 24.0, 80.0), (74.0, 54.0, 78.0), "lotus", 118.0),
            (-1, 98.0, (-62.0, -22.0, 108.0), (-94.0 * fan_boost, -12.0, 118.0), "axe", -32.0),
            (1, 98.0, (62.0, -22.0, 108.0), (94.0 * fan_boost, -12.0, 118.0), "ankusha", 28.0),
        ]
    elif canon == "kartikeya":
        thrust = 42.0 * strike
        arm_specs = [
            (1, 97.0, (60.0, 16.0 + thrust * 0.5, 102.0), (94.0 * fan_boost, 46.0 + thrust, 108.0), "vel", 36.0 + 62.0 * strike),
            (-1, 97.0, (-58.0, 18.0, 96.0), (-86.0 * fan_boost, 46.0, 94.0), "shield", -115.0),
            (1, 99.0, (60.0, -28.0, 112.0), (94.0 * fan_boost, -22.0, 124.0), "sword", 32.0),
            (-1, 99.0, (-60.0, -28.0, 112.0), (-94.0 * fan_boost, -22.0, 124.0), "bow", -56.0),
        ]
    elif canon == "indra":
        bolt = 36.0 * strike
        arm_specs = [
            (1, 98.0, (62.0, 12.0 + bolt * 0.5, 108.0), (96.0 * fan_boost, 34.0 + bolt, 118.0), "vajra", 32.0 + 48.0 * strike),
            (-1, 98.0, (-62.0, -20.0, 110.0), (-96.0 * fan_boost, -14.0, 120.0), "ankusha", -32.0),
            (1, 91.0, (54.0, -26.0, 94.0), (86.0, -34.0, 104.0), "bow", 48.0),
            (-1, 91.0, (-54.0, 26.0, 84.0), (-78.0, 56.0, 82.0), "shield", -122.0),
        ]
    elif canon == "brahma":
        arm_specs = [
            (-1, 91.0, (-52.0, 26.0, 82.0), (-74.0, 56.0, 80.0), "kamandalu", -16.0),
            (1, 91.0, (52.0, 26.0, 82.0), (74.0, 56.0, 80.0), "lotus", 118.0),
            (-1, 98.0, (-58.0, -22.0, 108.0), (-92.0 * fan_boost, -14.0, 120.0), "veda", -14.0),
            (1, 98.0, (58.0, -22.0, 108.0), (92.0 * fan_boost, -14.0, 120.0), "mala", 18.0),
        ]
    elif canon == "saraswati":
        arm_specs = [
            (-1, 91.0, (-46.0, 24.0, 86.0), (-16.0, 48.0, 86.0), "veena", 8.0),
            (1, 91.0, (48.0, 22.0, 86.0), (24.0, 44.0, 88.0), "lotus", 28.0),
            (-1, 98.0, (-58.0, -24.0, 108.0), (-90.0 * fan_boost, -16.0, 120.0), "veda", -12.0),
            (1, 98.0, (58.0, -24.0, 108.0), (90.0 * fan_boost, -16.0, 120.0), "mala", 16.0),
        ]
    elif canon == "arjuna":
        draw_pull = 16.0 * (0.5 + 0.5 * pulse) + 14.0 * strike
        arm_specs = [
            (-1, 96.0, (-58.0, 26.0, 96.0), (-94.0 * fan_boost, 50.0, 98.0), "gandiva", -115.0),
            (1, 97.0, (62.0, -10.0 - draw_pull * 0.35, 102.0), (44.0, 28.0 - draw_pull * 0.45, 104.0), "arrow", -115.0),
        ]
    elif canon == "karna":
        thrust = 32.0 * strike
        arm_specs = [
            (-1, 96.0, (-56.0, 24.0, 96.0), (-90.0 * fan_boost, 48.0, 98.0), "bow", -114.0),
            (1, 96.0, (56.0, 12.0 + thrust * 0.5, 102.0), (88.0 * fan_boost, 44.0 + thrust, 108.0), "shakti", 36.0 + 48.0 * strike),
        ]
    elif canon == "bhishma":
        # Pitamaha Bhishma drawing his towering ivory-and-gold celestial war bow
        draw_pull = 22.0 * (0.5 + 0.5 * pulse) + 18.0 * strike
        arm_specs = [
            (-1, 96.0, (-58.0, 26.0, 98.0), (-96.0 * fan_boost, 52.0, 100.0), "tall_bow", -115.0),
            (1, 96.0, (52.0, -8.0 - draw_pull * 0.4, 98.0), (20.0, 22.0 - draw_pull, 96.0), "arrow", -115.0),
        ]
    elif canon == "abhimanyu":
        # Youthful Abhimanyu: Pandava war bow in left hand + spinning Chakra in right hand!
        spin_push = 28.0 * strike
        arm_specs = [
            (-1, 96.0, (-54.0, 24.0, 96.0), (-88.0 * fan_boost, 48.0, 98.0), "bow", -114.0),
            (1, 97.0, (56.0, 10.0 + spin_push * 0.5, 106.0), (92.0 * fan_boost, 36.0 + spin_push, 114.0), "chakra", 24.0 + 38.0 * strike),
        ]
    elif canon == "drona":
        # Acharya Drona drawing his golden war bow
        draw_pull = 18.0 * (0.5 + 0.5 * pulse) + 16.0 * strike
        arm_specs = [
            (-1, 96.0, (-54.0, 24.0, 96.0), (-90.0 * fan_boost, 48.0, 98.0), "gandiva", -115.0),
            (1, 96.0, (48.0, -6.0 - draw_pull * 0.4, 98.0), (20.0, 20.0 - draw_pull, 96.0), "arrow", -115.0),
        ]
    elif canon == "duryodhana":
        # Crown Prince Duryodhana wielding his heavy golden Kuru Gada mace & royal shield!
        if action == "leap_smash":
            smash_t = math.sin(phase * math.pi)
            arm_specs = [
                (1, 98.0, (66.0, -26.0 + 38.0 * smash_t, 128.0), (80.0, 14.0 + 50.0 * smash_t, 146.0), "gada", 22.0 + 48.0 * smash_t),
                (-1, 96.0, (-64.0, -18.0, 108.0), (-94.0, 12.0, 114.0), "shield", -68.0),
            ]
        else:
            swing = 40.0 * strike
            arm_specs = [
                (1, 97.0, (62.0, 16.0 + swing * 0.5, 100.0), (94.0 * fan_boost, 46.0 + swing, 104.0), "gada", 46.0 + 58.0 * strike),
                (-1, 96.0, (-56.0, 20.0, 92.0), (-84.0, 48.0, 88.0), "shield", -118.0),
            ]
    elif canon == "shalya":
        # Madra King Shalya: forged war spear in right hand + war bow in left hand
        thrust = 38.0 * strike
        arm_specs = [
            (1, 97.0, (60.0, 14.0 + thrust * 0.5, 102.0), (94.0 * fan_boost, 46.0 + thrust, 108.0), "spear", 36.0 + 54.0 * strike),
            (-1, 96.0, (-56.0, 22.0, 94.0), (-88.0 * fan_boost, 46.0, 96.0), "bow", -112.0),
        ]
    elif canon == "shweta":
        # Pandava Day 1 Commander Shweta drawing his radiant white-and-gold tall bow
        draw_pull = 20.0 * (0.5 + 0.5 * pulse) + 18.0 * strike
        arm_specs = [
            (-1, 96.0, (-56.0, 26.0, 96.0), (-94.0 * fan_boost, 50.0, 98.0), "tall_bow", -115.0),
            (1, 96.0, (50.0, -8.0 - draw_pull * 0.4, 98.0), (20.0, 22.0 - draw_pull, 96.0), "arrow", -115.0),
        ]
    elif canon == "yudhishthira":
        # Dharmaraja Yudhishthira: Dharma war spear & royal shield
        thrust = 34.0 * strike
        arm_specs = [
            (1, 97.0, (58.0, 14.0 + thrust * 0.5, 100.0), (92.0 * fan_boost, 44.0 + thrust, 106.0), "spear", 34.0 + 50.0 * strike),
            (-1, 96.0, (-54.0, 20.0, 92.0), (-82.0, 46.0, 88.0), "shield", -116.0),
        ]
    elif canon == "sita":
        # Graceful Devi Sita: lotus & warm glowing diya (counter-balanced arms during saree_kick)
        if action == "saree_kick":
            arm_specs = [
                (-1, 94.0, (-56.0, -20.0, 100.0), (-88.0, -14.0, 108.0), "lotus", -34.0),
                (1, 94.0, (54.0, 12.0, 96.0), (80.0, 26.0, 102.0), "diya", 22.0),
            ]
        else:
            arm_specs = [
                (-1, 94.0, (-48.0, 18.0, 90.0), (-64.0, 44.0, 92.0), "lotus", -22.0),
                (1, 94.0, (48.0, 20.0, 90.0), (62.0, 46.0, 92.0), "diya", 14.0),
            ]
    elif canon == "draupadi":
        # Fierce Panchali Draupadi: yajna ember flame & lotus/sword (dynamic balance in saree_kick / spinning_kick)
        if is_kick_act:
            arm_specs = [
                (-1, 95.0, (-60.0, -26.0, 106.0), (-96.0, -20.0, 118.0), "agni", -38.0),
                (1, 95.0, (58.0, -14.0, 104.0), (88.0, -4.0, 114.0), "lotus", 24.0),
            ]
        else:
            arm_specs = [
                (1, 95.0, (54.0, 16.0 + 28.0 * strike, 96.0), (82.0, 42.0 + 36.0 * strike, 102.0), "sword" if action == "combat_strike" else "agni", 34.0 + 40.0 * strike),
                (-1, 95.0, (-50.0, 18.0, 92.0), (-72.0, 44.0, 94.0), "lotus", -28.0),
            ]
    elif canon == "narada":
        # Devarshi Narada playing Mahati Veena prominently across front + wooden kartal clappers!
        arm_specs = [
            (-1, 94.0, (-52.0, 26.0, 92.0), (-22.0, 58.0, 94.0), "mahati_veena", 10.0),
            (1, 94.0, (54.0, 20.0, 94.0), (78.0, 46.0, 98.0), "kartal", 24.0),
        ]
    else:  # mahisha
        swing = 34.0 * strike
        arm_specs = [
            (1, 96.0, (60.0, 14.0 + swing * 0.5, 96.0), (92.0, 44.0 + swing, 96.0), "axe", 55.0 + 48.0 * strike),
            (-1, 96.0, (-56.0, 20.0, 90.0), (-82.0, 48.0, 84.0), "shield", -120.0),
        ]

    # Render warm-gold radial mandala halo around foreshortened shoulders during manifestation/fan
    show_mandala = (
        (is_explicit_manifest and len(arm_specs) > 2 and m_val > 0.04)
        or (action == "multi_arm_fan" and len(arm_specs) >= 4)
    )
    if show_mandala:
        m_int = 1.0 if is_explicit_manifest else 0.72
        parts.append(_draw_arm_manifestation_mandala(proj, m_val, phase, intensity=m_int))

    # Render overhead weapon-reach smear arcs behind hands/weapons for depth
    parts.append(_draw_overhead_weapon_smear_arcs(canon, proj, action, phase, strike, alt_z=alt_z))

    def _tapered_limb_svg(
        p_a: Tuple[float, float],
        p_b: Tuple[float, float],
        r_a: float,
        r_b: float,
        fill_col: str,
        shade_col: str,
        is_upper: bool = False,
    ) -> str:
        dx = p_b[0] - p_a[0]
        dy = p_b[1] - p_a[1]
        L = max(1e-3, math.hypot(dx, dy))
        nx, ny = -dy / L, dx / L
        a_l = (p_a[0] + nx * r_a, p_a[1] + ny * r_a)
        a_r = (p_a[0] - nx * r_a, p_a[1] - ny * r_a)
        b_l = (p_b[0] + nx * r_b, p_b[1] + ny * r_b)
        b_r = (p_b[0] - nx * r_b, p_b[1] - ny * r_b)
        # Organic bicep/forearm muscle belly swell (eliminates rigid straight-tube limbs!)
        swell = 1.16 if is_upper else 1.09
        m_r = (r_a * 0.56 + r_b * 0.44) * swell
        mx, my = p_a[0] + dx * 0.42, p_a[1] + dy * 0.42
        m_l = (mx + nx * m_r, my + ny * m_r)
        m_r_pt = (mx - nx * m_r, my - ny * m_r)
        # Underside warm cel-shade strip + sunlit golden Kurukshetra anime rim highlight
        sh_a = (p_a[0] - nx * r_a * 0.24, p_a[1] - ny * r_a * 0.24)
        sh_b = (p_b[0] - nx * r_b * 0.24, p_b[1] - ny * r_b * 0.24)
        rim_a = (p_a[0] + nx * r_a * 0.64, p_a[1] + ny * r_a * 0.64)
        rim_m = (mx + nx * m_r * 0.66, my + ny * m_r * 0.66)
        rim_b = (p_b[0] + nx * r_b * 0.64, p_b[1] + ny * r_b * 0.64)
        deltoid = ""
        if is_upper:
            # Rounded deltoid shoulder cap anchoring arm seamlessly into the shoulder yoke
            deltoid = (
                f'<circle cx="{_fmt(p_a[0])}" cy="{_fmt(p_a[1])}" r="{_fmt(r_a * 1.18)}" '
                f'fill="{fill_col}" stroke="{INK}" stroke-width="2.0"/>'
            )
        return (
            deltoid
            + f'<path d="M{_fmt(a_l[0])},{_fmt(a_l[1])} Q{_fmt(m_l[0])},{_fmt(m_l[1])} {_fmt(b_l[0])},{_fmt(b_l[1])} '
            f'A{_fmt(r_b)},{_fmt(r_b)} 0 0,1 {_fmt(b_r[0])},{_fmt(b_r[1])} '
            f'Q{_fmt(m_r_pt[0])},{_fmt(m_r_pt[1])} {_fmt(a_r[0])},{_fmt(a_r[1])} '
            f'A{_fmt(r_a)},{_fmt(r_a)} 0 0,1 {_fmt(a_l[0])},{_fmt(a_l[1])} Z" '
            f'fill="{fill_col}" stroke="{INK}" stroke-width="2.1" stroke-linejoin="round"/>'
            f'<polygon points="{_fmt(sh_a[0])},{_fmt(sh_a[1])} {_fmt(sh_b[0])},{_fmt(sh_b[1])} '
            f'{_fmt(b_r[0])},{_fmt(b_r[1])} {_fmt(a_r[0])},{_fmt(a_r[1])}" '
            f'fill="{shade_col}" opacity="0.44"/>'
            f'<path d="M{_fmt(rim_a[0])},{_fmt(rim_a[1])} Q{_fmt(rim_m[0])},{_fmt(rim_m[1])} {_fmt(rim_b[0])},{_fmt(rim_b[1])}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="1.6" stroke-linecap="round" opacity="0.54"/>'
        )

    # Sort arms back-to-front by elevation/depth so higher raised radial arms overlap lower arms cleanly
    indexed_arms = list(enumerate(arm_specs))
    indexed_arms.sort(key=lambda item: (item[1][3][2], item[1][3][1]))

    for idx, (side, sh_z, elb3, hnd3, wtype, wang) in indexed_arms:
        # Smooth 2 <-> 4 <-> 6 <-> 8 <-> 10 pair manifestation envelope
        pair_idx = idx // 2
        if not is_explicit_manifest or pair_idx == 0:
            ext = 1.0
        elif pair_idx == 1:
            ext = _smoothstep(0.08, 0.42, m_val)
        elif pair_idx == 2:
            ext = _smoothstep(0.32, 0.64, m_val)
        elif pair_idx == 3:
            ext = _smoothstep(0.54, 0.82, m_val)
        else:
            ext = _smoothstep(0.72, 0.98, m_val)

        if ext <= 0.03:
            continue

        bob = 4.5 * math.sin(phase * math.tau + idx * 0.85)
        sh_x3 = side * (30.0 if canon == "ganesha" else 26.0)
        sh_y3 = -2.0
        # Interpolate elbow and hand smoothly outward from shoulder during manifestation
        e_x3 = sh_x3 + (elb3[0] - sh_x3) * ext
        e_y3 = sh_y3 + (elb3[1] - sh_y3) * ext
        e_z3 = sh_z + (elb3[2] - sh_z) * ext + bob * ext
        h_x3 = sh_x3 + (hnd3[0] - sh_x3) * ext
        h_y3 = sh_y3 + (hnd3[1] - sh_y3) * ext
        h_z3 = sh_z + (hnd3[2] - sh_z) * ext + bob * 1.2 * ext

        sh = proj.pt(sh_x3, sh_y3, sh_z + alt_z)
        el = proj.pt(e_x3, e_y3, e_z3 + alt_z)
        hn = proj.pt(h_x3, h_y3, h_z3 + alt_z)

        # Perspective-scaled tapered limb radii (broader deltoid -> elbow -> slender wrist)
        base_r = 7.6 if canon in ("mahisha", "ravana", "hanuman", "ganesha", "bhima", "duryodhana") else (6.6 if canon in ("karna", "arjuna", "indra", "kartikeya", "bhishma", "shalya", "shweta", "yudhishthira") else 5.9)
        r_sh = base_r * proj.persp(sh_z + alt_z) * 0.96
        r_el = base_r * 0.80 * proj.persp(e_z3 + alt_z)
        r_wr = base_r * 0.62 * proj.persp(h_z3 + alt_z)
        arm_op = 0.25 + 0.75 * ext
        w_scale = (1.18 if (wtype == "gada" and (action == "leap_smash" or canon == "duryodhana")) else 0.94) * (0.35 + 0.65 * ext) * (0.94 + 0.08 * proj.persp(h_z3 + alt_z * 0.5))

        # Golden energy emergence aura around manifesting secondary/tertiary arms
        if is_explicit_manifest and pair_idx > 0 and ext < 0.96:
            parts.append(
                f'<polyline points="{_fmt(sh[0])},{_fmt(sh[1])} {_fmt(el[0])},{_fmt(el[1])} {_fmt(hn[0])},{_fmt(hn[1])}" '
                f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="{_fmt(r_sh * 2.0 + 10.0)}" stroke-linecap="round" stroke-linejoin="round" opacity="{_fmt(0.55 * (1.0 - ext * 0.5))}"/>'
                f'<circle cx="{_fmt(hn[0])}" cy="{_fmt(hn[1])}" r="{_fmt(18.0 * ext)}" fill="{GOLD_BRIGHT}" opacity="{_fmt(0.45 * (1.0 - ext * 0.4))}"/>'
            )

        arm_group_open = f'<g opacity="{_fmt(arm_op)}">' if arm_op < 0.99 else ""
        arm_group_close = "</g>" if arm_op < 0.99 else ""
        parts.append(arm_group_open)
        parts.append(_draw_weapon(wtype, hn[0], hn[1], wang * proj.facing + bob * 1.4, w_scale, phase, f"{uid}_w{idx}"))

        # Sculpted organic deltoid + tapered upper arm & forearm
        parts.append(_tapered_limb_svg(sh, el, r_sh * 1.12, r_el * 1.05, pal["skin"], pal["skin_shade"], is_upper=True))
        parts.append(_tapered_limb_svg(el, hn, r_el * 1.02, r_wr, pal["skin"], pal["skin_shade"], is_upper=False))

        # Ornate Keyura armlet band aligned perpendicular to upper arm
        ku_x, ku_y = (sh[0] + el[0]) * 0.5, (sh[1] + el[1]) * 0.5
        ku_ang = math.degrees(math.atan2(el[1] - sh[1], el[0] - sh[0]))
        parts.append(
            f'<g transform="translate({_fmt(ku_x)},{_fmt(ku_y)}) rotate({_fmt(ku_ang)})">'
            f'<rect x="-3.4" y="{_fmt(-r_el * 1.06)}" width="6.8" height="{_fmt(r_el * 2.12)}" rx="2.5" '
            f'fill="{GOLD}" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="0" cy="0" r="{_fmt(max(2.0, r_el * 0.36))}" fill="{RUBY if canon in ("durga", "ravana", "karna", "kali") else GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.0"/>'
            f'</g>'
        )

        # Layered Kankana gold wrist bangles near hand
        wk_x = el[0] * 0.22 + hn[0] * 0.78
        wk_y = el[1] * 0.22 + hn[1] * 0.78
        wk_ang = math.degrees(math.atan2(hn[1] - el[1], hn[0] - el[0]))
        parts.append(
            f'<g transform="translate({_fmt(wk_x)},{_fmt(wk_y)}) rotate({_fmt(wk_ang)})">'
            f'<rect x="-2.8" y="{_fmt(-r_wr * 1.15)}" width="5.6" height="{_fmt(r_wr * 2.30)}" rx="2.0" '
            f'fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.4"/>'
            f'</g>'
            # Sculpted fist/hand grasping weapon
            f'<circle cx="{_fmt(hn[0])}" cy="{_fmt(hn[1])}" r="{_fmt(r_wr * 1.24)}" '
            f'fill="{pal["skin"]}" stroke="{INK}" stroke-width="2.0"/>'
            f'<circle cx="{_fmt(hn[0] - 1.2)}" cy="{_fmt(hn[1] - 1.2)}" r="{_fmt(r_wr * 0.48)}" fill="{GOLD_BRIGHT}" opacity="0.72"/>'
        )
        parts.append(arm_group_close)

    return "".join(parts)


# ---------------------------------------------------------------------------
# Ground Styles & Concentric Shockwave / Crater FX
# ---------------------------------------------------------------------------

def _draw_ground_plane(
    ground_style: str,
    pitch_deg: float,
    width: int,
    height: int,
    bg: str,
    uid: str,
) -> str:
    """Render pitch-accurate 40°/60° perspective ground surface (tiles, slabs, battlefield)."""
    sin_p = math.sin(math.radians(pitch_deg))
    cx, cy = width * 0.5, height * 0.56
    parts: List[str] = [f'<rect x="0" y="0" width="{width}" height="{height}" fill="{bg}"/>']

    if ground_style == "temple_mandapa":
        for idx, r in enumerate((560, 430, 310, 200, 110)):
            col = "#eadbc0" if idx % 2 == 0 else "#dfd0b0"
            parts.append(
                f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(r)}" ry="{_fmt(r * sin_p)}" '
                f'fill="{col}" stroke="{INK_SOFT}" stroke-width="2.4" opacity="0.88"/>'
            )
        for k in range(12):
            ang = math.radians(k * 30.0)
            x2 = cx + math.cos(ang) * 560
            y2 = cy + math.sin(ang) * 560 * sin_p
            parts.append(
                f'<line x1="{_fmt(cx)}" y1="{_fmt(cy)}" x2="{_fmt(x2)}" y2="{_fmt(y2)}" '
                f'stroke="{INK_SOFT}" stroke-width="1.8" opacity="0.35"/>'
            )
    elif ground_style == "battlefield":
        parts.append(f'<rect x="0" y="0" width="{width}" height="{height}" fill="#e6cfa8"/>')
        for row in range(9):
            ry = 60 + row * (height / 8.5)
            parts.append(
                f'<path d="M0,{_fmt(ry)} Q{_fmt(width*0.35)},{_fmt(ry - 14*sin_p)} {_fmt(width*0.7)},{_fmt(ry + 10*sin_p)} T{width},{_fmt(ry)}" '
                f'fill="none" stroke="#c8a878" stroke-width="{_fmt(12 + (row%3)*6)}" opacity="0.42"/>'
            )
        for px, py, pr in [(180, 160, 8), (1090, 190, 10), (240, 580, 9), (1040, 560, 11), (920, 140, 7)]:
            parts.append(
                f'<ellipse cx="{px}" cy="{py}" rx="{pr}" ry="{_fmt(pr*sin_p)}" fill="#b69060" stroke="{INK_SOFT}" stroke-width="1.6" opacity="0.72"/>'
            )
    elif ground_style == "lanka_terrace":
        pts = []
        for k in range(8):
            ang = math.radians(k * 45.0 + 22.5)
            pts.append((cx + math.cos(ang) * 540, cy + math.sin(ang) * 540 * sin_p))
        poly = " ".join(f"{_fmt(x)},{_fmt(y)}" for x, y in pts)
        parts.append(
            f'<rect x="0" y="0" width="{width}" height="{height}" fill="#8e9a98"/>'
            f'<polygon points="{poly}" fill="#e6be6c" stroke="{INK}" stroke-width="3.2"/>'
            f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="340" ry="{_fmt(340*sin_p)}" fill="#f0d494" stroke="{GOLD_DEEP}" stroke-width="2.6"/>'
        )
    else:  # "courtyard"
        parts.append(f'<rect x="0" y="0" width="{width}" height="{height}" fill="{bg}"/>')
        step_x = 128
        step_y = max(48.0, 112.0 * sin_p)
        for ix in range(-2, 13):
            x = ix * step_x
            parts.append(
                f'<line x1="{_fmt(x + (cx - x)*0.12)}" y1="0" x2="{_fmt(x - (cx - x)*0.08)}" y2="{height}" '
                f'stroke="#c6ae88" stroke-width="2.0" opacity="0.52"/>'
            )
        y = 40.0
        while y < height:
            parts.append(
                f'<line x1="0" y1="{_fmt(y)}" x2="{width}" y2="{_fmt(y)}" stroke="#c6ae88" stroke-width="2.0" opacity="0.52"/>'
            )
            y += step_y
        parts.append(
            f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="260" ry="{_fmt(260*sin_p)}" '
            f'fill="#ede0c6" stroke="{INK_SOFT}" stroke-width="2.2" opacity="0.72"/>'
            f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="175" ry="{_fmt(175*sin_p)}" '
            f'fill="none" stroke="{GOLD_DEEP}" stroke-width="2.4" stroke-dasharray="10 8" opacity="0.65"/>'
        )

    return "".join(parts)


def _draw_crater_shockwave(
    cx: float,
    cy: float,
    pitch_deg: float,
    phase: float,
    radius: float = 240.0,
) -> str:
    """Concentric fractured crater & golden-ochre shockwave rings on the ground plane."""
    sin_p = math.sin(math.radians(pitch_deg))
    pulse = 0.88 + 0.14 * math.sin(phase * math.tau)
    r = radius * pulse
    parts: List[str] = []

    parts.append(
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(r*1.22)}" ry="{_fmt(r*1.22*sin_p)}" '
        f'fill="{SAFFRON}" opacity="0.16"/>'
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(r*1.08)}" ry="{_fmt(r*1.08*sin_p)}" '
        f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="5.6" opacity="0.80"/>'
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(r*0.86)}" ry="{_fmt(r*0.86*sin_p)}" '
        f'fill="#cbb288" stroke="{INK_SOFT}" stroke-width="2.6" opacity="0.84"/>'
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(r*0.56)}" ry="{_fmt(r*0.56*sin_p)}" '
        f'fill="#b4966a" stroke="{INK}" stroke-width="2.4" opacity="0.88"/>'
    )

    for k in range(12):
        ang = math.radians(k * 30.0 + 11.0)
        x1 = cx + math.cos(ang) * r * 0.34
        y1 = cy + math.sin(ang) * r * 0.34 * sin_p
        xm = cx + math.cos(ang + 0.08) * r * 0.68
        ym = cy + math.sin(ang + 0.08) * r * 0.68 * sin_p
        x2 = cx + math.cos(ang - 0.04) * r * 1.02
        y2 = cy + math.sin(ang - 0.04) * r * 1.02 * sin_p
        parts.append(
            f'<polyline points="{_fmt(x1)},{_fmt(y1)} {_fmt(xm)},{_fmt(ym)} {_fmt(x2)},{_fmt(y2)}" '
            f'fill="none" stroke="{INK}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" opacity="0.82"/>'
        )
        if k % 2 == 0:
            dx = cx + math.cos(ang) * r * 0.96
            dy = cy + math.sin(ang) * r * 0.96 * sin_p - 6.0 * (0.5 + 0.5 * math.sin(phase * math.tau + k))
            parts.append(
                f'<ellipse cx="{_fmt(dx)}" cy="{_fmt(dy)}" rx="9.0" ry="{_fmt(6.8*sin_p)}" '
                f'fill="#9c7c56" stroke="{INK}" stroke-width="1.8"/>'
            )

    return "".join(parts)



# ---------------------------------------------------------------------------
# Perspective Prabhamandala Halo & Overhead Kavacha / Pauldron Armour Plates
# ---------------------------------------------------------------------------

def _draw_prabhamandala_halo(
    canon: str,
    pal: Dict[str, str],
    proj: _BirdseyeProj,
    halo_x: float,
    halo_y: float,
    halo_rx: float,
    halo_ry: float,
    phase: float,
    tag: str,
) -> str:
    """Multi-ring perspective-tilted concentric Prabhamandala halo with lotus petal scallops."""
    if canon == "mahisha":
        return ""
    spin = phase * 30.0
    parts: List[str] = [
        f'<ellipse cx="{_fmt(halo_x)}" cy="{_fmt(halo_y)}" rx="{_fmt(halo_rx * 1.06)}" ry="{_fmt(halo_ry * 1.06)}" '
        f'fill="url(#{tag}_halo)"/>',
        f'<ellipse cx="{_fmt(halo_x)}" cy="{_fmt(halo_y)}" rx="{_fmt(halo_rx * 0.88)}" ry="{_fmt(halo_ry * 0.88)}" '
        f'fill="none" stroke="{GOLD}" stroke-width="2.2" opacity="0.62"/>',
        f'<ellipse cx="{_fmt(halo_x)}" cy="{_fmt(halo_y)}" rx="{_fmt(halo_rx * 0.74)}" ry="{_fmt(halo_ry * 0.74)}" '
        f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.6" stroke-dasharray="9 5" opacity="0.86"/>',
        f'<ellipse cx="{_fmt(halo_x)}" cy="{_fmt(halo_y)}" rx="{_fmt(halo_rx * 0.56)}" ry="{_fmt(halo_ry * 0.56)}" '
        f'fill="none" stroke="{CREAM}" stroke-width="1.6" opacity="0.58"/>',
    ]
    n_petals = 12
    for kp in range(n_petals):
        ang = math.radians(kp * (360.0 / n_petals) + spin)
        x_in = halo_x + math.cos(ang) * halo_rx * 0.74
        y_in = halo_y + math.sin(ang) * halo_ry * 0.74
        x_out = halo_x + math.cos(ang) * halo_rx * 0.94
        y_out = halo_y + math.sin(ang) * halo_ry * 0.94
        x_l = halo_x + math.cos(ang - 0.14) * halo_rx * 0.82
        y_l = halo_y + math.sin(ang - 0.14) * halo_ry * 0.82
        x_r = halo_x + math.cos(ang + 0.14) * halo_rx * 0.82
        y_r = halo_y + math.sin(ang + 0.14) * halo_ry * 0.82
        parts.append(
            f'<path d="M{_fmt(x_in)},{_fmt(y_in)} Q{_fmt(x_l)},{_fmt(y_l)} {_fmt(x_out)},{_fmt(y_out)} '
            f'Q{_fmt(x_r)},{_fmt(y_r)} {_fmt(x_in)},{_fmt(y_in)} Z" '
            f'fill="{GOLD_BRIGHT}" stroke="{GOLD_DEEP}" stroke-width="1.0" opacity="0.46"/>'
        )
    return "".join(parts)


def _draw_overhead_kavacha_and_pauldrons(
    canon: str,
    pal: Dict[str, str],
    proj: _BirdseyeProj,
    sh_c: Tuple[float, float],
    ws_c: Tuple[float, float],
    sh_rx: float,
    sh_ry: float,
    ws_rx: float,
) -> str:
    """
    Render sculpted overhead Kavacha breastplate, layered domed Skandha shoulder pauldrons,
    and lamellar waist-tasset plates for armoured warriors (Karna, Arjuna, Ravana, Indra,
    Kartikeya, Mahisha).
    """
    armoured = (
        "karna", "arjuna", "ravana", "indra", "kartikeya", "mahisha",
        "bhishma", "abhimanyu", "duryodhana", "shalya", "shweta", "yudhishthira",
    )
    if canon not in armoured:
        return ""

    parts: List[str] = []
    cx, cy = sh_c[0], sh_c[1]
    plate_hi = IVORY if canon in ("bhishma", "shweta") else (GOLD_BRIGHT if canon != "mahisha" else "#9c8878")
    plate_mid = pal["blouse"]
    plate_shade = "#b8a888" if canon in ("bhishma", "shweta") else (
        CRIMSON_DEEP if canon == "duryodhana" else (
            "#7a4820" if canon == "shalya" else (GOLD_DEEP if canon != "mahisha" else "#3e302a")
        )
    )
    gem_col = RUBY if canon in ("karna", "ravana", "kartikeya", "duryodhana", "shalya", "abhimanyu") else (
        EMERALD if canon in ("arjuna", "shweta", "yudhishthira") else (SAPPHIRE if canon in ("indra", "bhishma") else EMBER)
    )

    # 1. Sculpted overhead Kavacha chest-plate with bevelled rim & lamellar ribs
    mid_y = (cy + ws_c[1]) * 0.52
    parts.append(
        f'<path d="M{_fmt(cx - sh_rx * 0.84)},{_fmt(cy + sh_ry * 0.12)} '
        f'Q{_fmt(cx)},{_fmt(cy + sh_ry * 0.58)} {_fmt(cx + sh_rx * 0.84)},{_fmt(cy + sh_ry * 0.12)} '
        f'L{_fmt(ws_c[0] + ws_rx * 0.90)},{_fmt(ws_c[1] - 2.0)} '
        f'Q{_fmt(ws_c[0])},{_fmt(ws_c[1] + 9.0 * proj.sin_p)} {_fmt(ws_c[0] - ws_rx * 0.90)},{_fmt(ws_c[1] - 2.0)} Z" '
        f'fill="{plate_mid}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
        # Curved bevel highlight across upper pectorals
        f'<path d="M{_fmt(cx - sh_rx * 0.68)},{_fmt(cy + sh_ry * 0.30)} '
        f'Q{_fmt(cx)},{_fmt(cy + sh_ry * 0.68)} {_fmt(cx + sh_rx * 0.68)},{_fmt(cy + sh_ry * 0.30)}" '
        f'fill="none" stroke="{plate_hi}" stroke-width="2.6" stroke-linecap="round" opacity="0.82"/>'
        # Lamellar waist-tasset horizontal lames
        f'<path d="M{_fmt(ws_c[0] - ws_rx * 0.88)},{_fmt(ws_c[1] - 6.0)} '
        f'Q{_fmt(ws_c[0])},{_fmt(ws_c[1] + 4.0 * proj.sin_p)} {_fmt(ws_c[0] + ws_rx * 0.88)},{_fmt(ws_c[1] - 6.0)}" '
        f'fill="none" stroke="{plate_shade}" stroke-width="2.2" stroke-linecap="round"/>'
    )

    # 2. Canon-specific chest insignia (Karna's Surya sun-disc, Arjuna's cross-straps, Ravana's horned ribs)
    if canon == "karna":
        # Radiant 8-ray Surya Kavacha solar medallion on chest
        parts.append(
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(mid_y + 2.0)}" r="10.5" fill="{AMBER_ARC}" opacity="0.34"/>'
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(mid_y + 2.0)}" r="7.2" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(mid_y + 2.0)}" r="3.4" fill="{CRIMSON}" stroke="{GOLD_DEEP}" stroke-width="1.1"/>'
        )
        for kr in range(8):
            ar = math.radians(kr * 45.0)
            parts.append(
                f'<line x1="{_fmt(cx + math.cos(ar)*7.4)}" y1="{_fmt(mid_y + 2.0 + math.sin(ar)*6.2)}" '
                f'x2="{_fmt(cx + math.cos(ar)*12.2)}" y2="{_fmt(mid_y + 2.0 + math.sin(ar)*10.2)}" '
                f'stroke="{CREAM}" stroke-width="1.8" stroke-linecap="round"/>'
            )
    elif canon == "arjuna":
        # Pandava twin quiver cross-straps + emerald sternum crest
        parts.append(
            f'<line x1="{_fmt(cx - sh_rx*0.62)}" y1="{_fmt(cy + 2.0)}" x2="{_fmt(ws_c[0] + ws_rx*0.62)}" y2="{_fmt(ws_c[1])}" '
            f'stroke="{CRIMSON_DEEP}" stroke-width="4.4" stroke-linecap="round"/>'
            f'<line x1="{_fmt(cx + sh_rx*0.62)}" y1="{_fmt(cy + 2.0)}" x2="{_fmt(ws_c[0] - ws_rx*0.62)}" y2="{_fmt(ws_c[1])}" '
            f'stroke="{CRIMSON_DEEP}" stroke-width="4.4" stroke-linecap="round"/>'
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(mid_y + 1.5)}" r="5.6" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(mid_y + 1.5)}" r="3.0" fill="{EMERALD}"/>'
        )
    elif canon == "ravana":
        # Imperial ridged crimson-and-gold Asura chest ribs + central ruby boss
        parts.append(
            f'<path d="M{_fmt(cx - sh_rx*0.66)},{_fmt(mid_y - 2.0)} Q{_fmt(cx)},{_fmt(mid_y + 8.0)} {_fmt(cx + sh_rx*0.66)},{_fmt(mid_y - 2.0)}" '
            f'fill="none" stroke="{CRIMSON_DEEP}" stroke-width="3.6" stroke-linecap="round"/>'
            f'<polygon points="{_fmt(cx)},{_fmt(mid_y - 5.5)} {_fmt(cx + 6.5)},{_fmt(mid_y + 2.0)} '
            f'{_fmt(cx)},{_fmt(mid_y + 9.5)} {_fmt(cx - 6.5)},{_fmt(mid_y + 2.0)}" '
            f'fill="{RUBY}" stroke="{GOLD_BRIGHT}" stroke-width="1.8" stroke-linejoin="round"/>'
        )
    elif canon == "bhishma":
        # Pitamaha Bhishma's white-and-gold kavacha with twin golden V-filigree & sapphire crest
        parts.append(
            f'<path d="M{_fmt(cx - sh_rx*0.66)},{_fmt(cy + 4.0)} L{_fmt(cx)},{_fmt(mid_y + 8.0)} L{_fmt(cx + sh_rx*0.66)},{_fmt(cy + 4.0)}" '
            f'fill="none" stroke="{GOLD}" stroke-width="3.8" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(mid_y + 2.0)}" r="6.8" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(mid_y + 2.0)}" r="3.4" fill="{SAPPHIRE}"/>'
        )
    elif canon == "abhimanyu":
        # Youthful Pandava saffron-gold kavacha with crimson cross-straps & golden crescent emblem
        parts.append(
            f'<line x1="{_fmt(cx - sh_rx*0.60)}" y1="{_fmt(cy + 2.0)}" x2="{_fmt(ws_c[0] + ws_rx*0.58)}" y2="{_fmt(ws_c[1])}" '
            f'stroke="{CRIMSON}" stroke-width="3.8" stroke-linecap="round"/>'
            f'<line x1="{_fmt(cx + sh_rx*0.60)}" y1="{_fmt(cy + 2.0)}" x2="{_fmt(ws_c[0] - ws_rx*0.58)}" y2="{_fmt(ws_c[1])}" '
            f'stroke="{CRIMSON}" stroke-width="3.8" stroke-linecap="round"/>'
            f'<path d="M{_fmt(cx - 7.5)},{_fmt(mid_y + 1.0)} Q{_fmt(cx)},{_fmt(mid_y + 8.5)} {_fmt(cx + 7.5)},{_fmt(mid_y + 1.0)}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(mid_y + 1.5)}" r="3.4" fill="{RUBY}" stroke="{INK}" stroke-width="1.2"/>'
        )
    elif canon == "duryodhana":
        # Kuru crimson-gold spiked chestplate with heavy golden V-ribs & imperial ruby diamond
        parts.append(
            f'<path d="M{_fmt(cx - sh_rx*0.70)},{_fmt(cy + 3.0)} L{_fmt(cx)},{_fmt(mid_y + 10.0)} L{_fmt(cx + sh_rx*0.70)},{_fmt(cy + 3.0)}" '
            f'fill="none" stroke="{GOLD}" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M{_fmt(cx - sh_rx*0.58)},{_fmt(mid_y - 2.0)} Q{_fmt(cx)},{_fmt(mid_y + 7.0)} {_fmt(cx + sh_rx*0.58)},{_fmt(mid_y - 2.0)}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.4" stroke-linecap="round"/>'
            f'<polygon points="{_fmt(cx)},{_fmt(mid_y - 6.0)} {_fmt(cx + 6.8)},{_fmt(mid_y + 2.0)} '
            f'{_fmt(cx)},{_fmt(mid_y + 10.0)} {_fmt(cx - 6.8)},{_fmt(mid_y + 2.0)}" '
            f'fill="{RUBY}" stroke="{GOLD_BRIGHT}" stroke-width="2.0" stroke-linejoin="round"/>'
        )
    elif canon == "shalya":
        # Bronze-crimson Madra war armour with bold crimson chevron & antique gold boss
        parts.append(
            f'<path d="M{_fmt(cx - sh_rx*0.64)},{_fmt(cy + 4.0)} L{_fmt(cx)},{_fmt(mid_y + 9.0)} L{_fmt(cx + sh_rx*0.64)},{_fmt(cy + 4.0)}" '
            f'fill="none" stroke="{CRIMSON_DEEP}" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(mid_y + 2.0)}" r="5.8" fill="{GOLD}" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(mid_y + 2.0)}" r="2.8" fill="{RUBY}"/>'
        )
    elif canon == "shweta":
        # Radiant white-and-gold Pandava Day 1 Commander breastplate with sunlit chevron & emerald crest
        parts.append(
            f'<path d="M{_fmt(cx - sh_rx*0.68)},{_fmt(cy + 3.0)} L{_fmt(cx)},{_fmt(mid_y + 9.0)} L{_fmt(cx + sh_rx*0.68)},{_fmt(cy + 3.0)}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(mid_y + 2.0)}" r="6.4" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(mid_y + 2.0)}" r="3.2" fill="{EMERALD}"/>'
        )
    elif canon == "yudhishthira":
        # Royal saffron-gold Dharmaraja kavacha with serene dharma-lotus medallion
        parts.append(
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(mid_y + 2.0)}" r="7.2" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(mid_y + 2.0)}" r="3.6" fill="{EMERALD}" stroke="{GOLD_DEEP}" stroke-width="1.1"/>'
        )
    else:
        parts.append(
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(mid_y + 1.5)}" r="5.5" fill="{gem_col}" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="{_fmt(cx - 1.2)}" cy="{_fmt(mid_y + 0.3)}" r="1.8" fill="{CREAM}"/>'
        )

    # 3. Domed Layered Skandha Shoulder Pauldrons (left & right, true overhead elliptical domes)
    for side in (-1, 1):
        px = cx + side * sh_rx * 0.84
        py = cy + 1.5
        prx = sh_rx * 0.44
        pry = sh_ry * 0.72
        rot = side * 18.0 * proj.facing
        parts.append(
            f'<g transform="translate({_fmt(px)},{_fmt(py)}) rotate({_fmt(rot)})">'
            # Crisp inter-tier cast shadow directly beneath pauldron onto upper arm/chest
            f'<ellipse cx="{_fmt(side * 2.2)}" cy="{_fmt(3.4)}" rx="{_fmt(prx * 1.02)}" ry="{_fmt(pry * 0.96)}" '
            f'fill="{SHADOW_UMBER}" opacity="0.34"/>'
            # Outer pauldron lame
            f'<ellipse cx="0" cy="0" rx="{_fmt(prx)}" ry="{_fmt(pry)}" fill="{plate_shade}" stroke="{INK}" stroke-width="2.2"/>'
            # Middle domed plate
            f'<ellipse cx="{_fmt(-side * 1.4)}" cy="-1.2" rx="{_fmt(prx * 0.82)}" ry="{_fmt(pry * 0.80)}" '
            f'fill="{plate_mid}" stroke="{INK}" stroke-width="1.7"/>'
            # Inner sun-catch bevel & boss jewel
            f'<ellipse cx="{_fmt(-side * 2.2)}" cy="-2.2" rx="{_fmt(prx * 0.56)}" ry="{_fmt(pry * 0.52)}" '
            f'fill="{plate_hi}" opacity="0.68"/>'
            # HD Anime Golden Kurukshetra rim-light crescent along sunlit upper pauldron arc
            f'<path d="M{_fmt(-prx * 0.84)},{_fmt(-pry * 0.14)} A{_fmt(prx * 0.88)},{_fmt(pry * 0.88)} 0 0,1 {_fmt(prx * 0.42)},{_fmt(-pry * 0.82)}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="3.0" stroke-linecap="round" opacity="0.84"/>'
            f'<path d="M{_fmt(-prx * 0.72)},{_fmt(-pry * 0.16)} A{_fmt(prx * 0.74)},{_fmt(pry * 0.74)} 0 0,1 {_fmt(prx * 0.28)},{_fmt(-pry * 0.72)}" '
            f'fill="none" stroke="{CREAM}" stroke-width="1.5" stroke-linecap="round" opacity="0.90"/>'
            f'<circle cx="0" cy="0" r="{_fmt(max(2.6, prx * 0.22))}" fill="{gem_col}" stroke="{INK}" stroke-width="1.3"/>'
            # Twin armor rivets
            f'<circle cx="{_fmt(side * prx * 0.58)}" cy="{_fmt(-pry * 0.36)}" r="1.5" fill="{CREAM}" stroke="{INK}" stroke-width="0.8"/>'
            f'<circle cx="{_fmt(side * prx * 0.58)}" cy="{_fmt(pry * 0.36)}" r="1.5" fill="{CREAM}" stroke="{INK}" stroke-width="0.8"/>'
        )
        if canon in ("ravana", "mahisha", "duryodhana"):
            # Fierce swept horn-flange / Kuru spikes on outer pauldron rim
            spike_col = GOLD_BRIGHT if canon == "duryodhana" else plate_hi
            parts.append(
                f'<path d="M{_fmt(side * prx * 0.70)},{_fmt(-pry * 0.28)} '
                f'L{_fmt(side * prx * 1.32)},{_fmt(-pry * 0.52)} '
                f'L{_fmt(side * prx * 0.84)},{_fmt(pry * 0.18)} Z" '
                f'fill="{spike_col}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'
            )
            if canon == "duryodhana":
                parts.append(
                    f'<path d="M{_fmt(side * prx * 0.54)},{_fmt(pry * 0.16)} '
                    f'L{_fmt(side * prx * 1.18)},{_fmt(pry * 0.44)} '
                    f'L{_fmt(side * prx * 0.62)},{_fmt(pry * 0.54)} Z" '
                    f'fill="{GOLD}" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>'
                )
        parts.append("</g>")

    return "".join(parts)

# ---------------------------------------------------------------------------
# Public API Functions
# ---------------------------------------------------------------------------

def render_birdseye_character_svg(
    canon: str = "durga",
    camera_pitch_deg: Union[float, int, str] = 40.0,
    action: str = "multi_arm_fan",
    phase: float = 0.5,
    cx: float = 640.0,
    cy: float = 360.0,
    scale: float = 1.0,
    facing: int = 1,
    saree_style: str = "nivi",
    uid: Optional[str] = None,
    manifest_t: Optional[float] = None,
    retract_t: Optional[float] = None,
) -> str:
    """
    Render a foreshortened 40°-60° bird's-eye mythological character as an embeddable
    <g> fragment with scoped <defs>.
    """
    c_key = normalize_aerial_character(canon, fallback="durga")
    pal = CANON_PALETTES[c_key]

    act_key = normalize_aerial_pose(action, fallback="multi_arm_fan")

    raw_ss = str(saree_style or "").strip().lower()
    s_style = raw_ss if raw_ss in ("veeragachche", "nauvari") else "nivi"
    pitch = _resolve_pitch(camera_pitch_deg)
    ph = _safe_float(phase, 0.5) % 1.0
    cx_f = _safe_float(cx, 640.0)
    cy_f = _safe_float(cy, 360.0)
    sc_f = _safe_float(scale, 1.0, 0.1, 4.0)
    tag = _next_uid(f"be_{c_key}_{int(pitch)}", uid)

    proj = _BirdseyeProj(pitch_deg=pitch, facing=facing)
    bob_z = 3.5 * math.sin(ph * math.tau)
    lean_y = 14.0 if act_key in ("charge", "combat_strike") else 0.0
    # True 3D aerial altitude elevation for Hanuman / Bhima leap_smash!
    leap_env = (max(0.0, math.sin(ph * math.pi)) ** 0.72) if act_key == "leap_smash" else 0.0
    alt_z = 90.0 * leap_env

    scoped_defs = (
        f'<defs>{_scoped_crayon_defs(tag)}'
        f'<radialGradient id="{tag}_halo" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{pal["halo_inner"]}" stop-opacity="0.88"/>'
        f'<stop offset="62%" stop-color="{pal["halo_outer"]}" stop-opacity="0.48"/>'
        f'<stop offset="100%" stop-color="{pal["halo_outer"]}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'</defs>'
    )

    layers: List[str] = []

    # 1. Grounded Sun-Cast Contact Shadows (or True Nadir Altitude Shadow Separation for leap_smash!)
    fan_shadow_mult = 1.22 if act_key in ("multi_arm_fan", "saree_kick", "spinning_kick") else 1.0
    base_sh_rx = (72.0 if c_key in ("durga", "kali", "ravana", "saraswati", "ganesha", "sita", "draupadi") else 62.0) * fan_shadow_mult
    base_sh_ry = 56.0 * fan_shadow_mult
    sh_rx = base_sh_rx
    sh_ry = base_sh_ry * proj.sin_p

    if act_key == "leap_smash" and leap_env > 0.05:
        # True altitude shadow separation pinned directly on z=0 beneath the airborne body!
        alt_shrink = 1.0 - 0.30 * leap_env
        nadir_pt = proj.pt(0.0, 4.0, 0.0)
        sun_air_pt = proj.sun_shadow_pt(0.0, 4.0, 62.0 + alt_z * 0.65)
        n_rx, n_ry = sh_rx * alt_shrink, sh_ry * alt_shrink
        layers.append(
            # Launch/impact dust shockwave ring on the ground plane beneath the airborne leap
            f'<ellipse cx="{_fmt(nadir_pt[0])}" cy="{_fmt(nadir_pt[1])}" '
            f'rx="{_fmt(sh_rx * (1.28 + 0.35 * leap_env))}" ry="{_fmt(sh_ry * (1.28 + 0.35 * leap_env))}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="3.6" stroke-dasharray="12 8" opacity="{_fmt(0.68 * leap_env)}"/>'
            f'<ellipse cx="{_fmt(nadir_pt[0])}" cy="{_fmt(nadir_pt[1])}" '
            f'rx="{_fmt(sh_rx * (1.02 + 0.20 * leap_env))}" ry="{_fmt(sh_ry * (1.02 + 0.20 * leap_env))}" '
            f'fill="none" stroke="{SAFFRON}" stroke-width="2.4" opacity="{_fmt(0.45 * leap_env)}"/>'
            # Directional sun-cast penumbra displaced by altitude
            f'<ellipse cx="{_fmt(sun_air_pt[0])}" cy="{_fmt(sun_air_pt[1])}" '
            f'rx="{_fmt(n_rx * 0.96)}" ry="{_fmt(n_ry * 0.90)}" fill="{SHADOW_PLUM}" opacity="{_fmt(0.24 - 0.06 * leap_env)}"/>'
            # Crisp nadir altitude shadow directly beneath the airborne body on z=0
            f'<ellipse cx="{_fmt(nadir_pt[0])}" cy="{_fmt(nadir_pt[1])}" '
            f'rx="{_fmt(n_rx * 0.92)}" ry="{_fmt(n_ry * 0.88)}" fill="{SHADOW_PLUM}" opacity="{_fmt(0.42 - 0.10 * leap_env)}"/>'
            f'<ellipse cx="{_fmt(nadir_pt[0])}" cy="{_fmt(nadir_pt[1])}" '
            f'rx="{_fmt(n_rx * 0.56)}" ry="{_fmt(n_ry * 0.54)}" fill="{SHADOW_UMBER}" opacity="{_fmt(0.50 - 0.14 * leap_env)}"/>'
        )
        # Vertical ascent wind-streak speed lines bridging the ground nadir shadow up to the airborne body!
        for sx_off, sy_off, len_k in ((-38.0, 10.0, 0.82), (0.0, 18.0, 0.95), (36.0, 8.0, 0.78)):
            p_bot = proj.pt(sx_off, sy_off, 6.0)
            p_top = proj.pt(sx_off, sy_off, 14.0 + alt_z * len_k)
            layers.append(
                f'<line x1="{_fmt(p_bot[0])}" y1="{_fmt(p_bot[1])}" x2="{_fmt(p_top[0])}" y2="{_fmt(p_top[1])}" '
                f'stroke="{CREAM if sx_off == 0.0 else GOLD_BRIGHT}" stroke-width="{_fmt(3.2 if sx_off == 0.0 else 2.2)}" '
                f'stroke-dasharray="14 8" stroke-linecap="round" opacity="{_fmt(0.68 * leap_env)}"/>'
            )
    else:
        # Directional sun-cast torso/crown projected shadow center on z=0 ground plane
        sun_body_pt = proj.sun_shadow_pt(0.0, lean_y * 0.3, 62.0)
        sun_head_pt = proj.sun_shadow_pt(0.0, lean_y * 0.4, 118.0)
        layers.append(
            # Soft directional sun-cast penumbra extending along sun vector
            f'<ellipse cx="{_fmt(sun_body_pt[0])}" cy="{_fmt(sun_body_pt[1])}" '
            f'rx="{_fmt(sh_rx * 1.04)}" ry="{_fmt(sh_ry * 0.96)}" fill="{SHADOW_PLUM}" opacity="0.28"/>'
            f'<ellipse cx="{_fmt(sun_head_pt[0])}" cy="{_fmt(sun_head_pt[1])}" '
            f'rx="{_fmt(sh_rx * 0.56)}" ry="{_fmt(sh_ry * 0.52)}" fill="{SHADOW_PLUM}" opacity="0.22"/>'
            # Core hem-base ambient occlusion shadow directly beneath garment
            f'<ellipse cx="{_fmt(sun_body_pt[0] * 0.35)}" cy="{_fmt(sun_body_pt[1] * 0.35)}" '
            f'rx="{_fmt(sh_rx * 0.72)}" ry="{_fmt(sh_ry * 0.68)}" fill="{SHADOW_UMBER}" opacity="0.46"/>'
        )
        # Tight dark contact-occlusion ovals directly under each planted/striding foot (zero floating!)
        if act_key in ("saree_kick", "spinning_kick"):
            foot_anchors = [(-28.0, 24.0)]
        elif act_key == "walk":
            w_cyc = math.sin(ph * math.tau)
            foot_anchors = [(-17.5, 4.0 + 24.0 * w_cyc), (17.5, 4.0 - 24.0 * w_cyc)]
        elif act_key in ("combat_strike", "charge"):
            lunge_s = 1.0 if act_key == "charge" else (0.45 + 0.55 * math.sin(ph * math.pi))
            foot_anchors = [(-22.0, -8.0 - 16.0 * lunge_s), (21.0, 18.0 + 18.0 * lunge_s)]
        else:
            sw_s = math.sin(ph * math.tau)
            foot_anchors = [(-18.0, 4.0 - 3.0 * sw_s), (19.0, 14.0 + 3.0 * sw_s)]
        for fax, fay in foot_anchors:
            fpt = proj.pt(fax, fay, 0.0)
            frx, fry = proj.ellipse_radii(15.5, 19.0, 0.0)
            layers.append(
                f'<ellipse cx="{_fmt(fpt[0] + 3.0 * proj.facing)}" cy="{_fmt(fpt[1] + 2.2)}" '
                f'rx="{_fmt(frx * 1.15)}" ry="{_fmt(fry * 1.08)}" fill="{SHADOW_PLUM}" opacity="0.34"/>'
                f'<ellipse cx="{_fmt(fpt[0] + 1.5 * proj.facing)}" cy="{_fmt(fpt[1] + 1.5)}" '
                f'rx="{_fmt(frx * 0.86)}" ry="{_fmt(fry * 0.82)}" fill="{INK_SOFT}" opacity="0.52"/>'
            )

    # 2. Perspective-tilted multi-ring divine halo (Prabhamandala) behind crown/shoulders
    halo_x, halo_y = proj.pt(0.0, -14.0 + lean_y * 0.4, 126.0 + bob_z + alt_z)
    halo_rx = (92.0 if c_key in ("brahma", "ravana", "kali", "karna") else 80.0) * proj.persp(126.0 + alt_z * 0.5)
    halo_ry = halo_rx * (0.42 + 0.56 * proj.cos_p)
    layers.append(_draw_prabhamandala_halo(c_key, pal, proj, halo_x, halo_y, halo_rx, halo_ry, ph, tag))

    # 3. Lower garment drape ellipse, feet & trailing pallu/uttariya
    layers.append(_draw_garment_and_legs(c_key, pal, proj, act_key, s_style, ph, tag, alt_z=alt_z))

    # 4. Archers' golden/ivory arrow quiver(s) peeking behind shoulders
    if c_key in ("rama", "arjuna", "karna", "bhishma", "abhimanyu", "drona", "shalya", "shweta"):
        quiver_sides = (-1, 1) if c_key in ("arjuna", "karna", "bhishma", "shweta") else (1,)
        for qside in quiver_sides:
            qx, qy = proj.pt(qside * 26.0, -22.0, 108.0 + bob_z + alt_z)
            layers.append(
                f'<g transform="translate({_fmt(qx)},{_fmt(qy)}) rotate({_fmt(qside * 28.0 * proj.facing)})">'
                f'<rect x="-8" y="-14" width="16" height="28" rx="4" fill="{GOLD_DEEP}" stroke="{INK}" stroke-width="2.0"/>'
                f'<path d="M-6,-14 L-9,-24 L-3,-20 L0,-26 L3,-20 L9,-24 L6,-14 Z" fill="{CRIMSON}" stroke="{INK}" stroke-width="1.6"/>'
                f'</g>'
            )

    # 5. Multi-arm radial weapon fan, dynamic 2 <-> 4 <-> 8 manifestation & overhead smear arcs
    layers.append(_draw_arms_and_weapons(c_key, pal, proj, act_key, ph, tag, manifest_t=manifest_t, retract_t=retract_t, alt_z=alt_z))

    # 6. Broad shoulders & foreshortened torso/chest with true shoulder-to-hip taper
    sh_z = 96.0 + bob_z + alt_z
    ws_z = 60.0 + bob_z * 0.5 + alt_z
    sh_c = proj.pt(0.0, lean_y * 0.5, sh_z)
    ws_c = proj.pt(0.0, lean_y * 0.2, ws_z)
    base_sh_w = 45.0 if c_key in ("bhima", "duryodhana") else (43.0 if c_key in ("mahisha", "ravana", "hanuman", "ganesha") else (41.0 if c_key == "bhishma" else (38.8 if c_key in ("indra", "kartikeya", "arjuna", "karna", "shalya", "shweta", "yudhishthira") else (36.5 if c_key in ("abhimanyu", "drona") else 35.0))))
    base_ws_w = 31.0 if c_key == "ganesha" else (21.5 if c_key in ("durga", "saraswati", "kali", "sita", "draupadi") else 24.0)
    # Taper tightens smoothly as camera pitch steepens from 40° -> 60°
    sh_rx_t, sh_ry_t = proj.ellipse_radii(base_sh_w * (1.0 + 0.05 * proj.t_steep), 24.5, sh_z)
    ws_rx_t, _ = proj.ellipse_radii(base_ws_w * (1.0 - 0.08 * proj.t_steep), 18.0, ws_z)

    layers.append(
        f'<path d="M{_fmt(sh_c[0] - sh_rx_t)},{_fmt(sh_c[1])} '
        f'L{_fmt(ws_c[0] - ws_rx_t)},{_fmt(ws_c[1])} '
        f'Q{_fmt(ws_c[0])},{_fmt(ws_c[1] + 10.5 * proj.sin_p)} {_fmt(ws_c[0] + ws_rx_t)},{_fmt(ws_c[1])} '
        f'L{_fmt(sh_c[0] + sh_rx_t)},{_fmt(sh_c[1])} Z" '
        f'fill="{pal["blouse"]}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
        # Foreshortened side-flank depth shading along torso taper
        f'<path d="M{_fmt(sh_c[0] - sh_rx_t)},{_fmt(sh_c[1])} '
        f'L{_fmt(ws_c[0] - ws_rx_t)},{_fmt(ws_c[1])} '
        f'L{_fmt(ws_c[0] - ws_rx_t*0.62)},{_fmt(ws_c[1] + 3.0)} '
        f'L{_fmt(sh_c[0] - sh_rx_t*0.66)},{_fmt(sh_c[1] + 2.0)} Z" '
        f'fill="{pal["skin_shade"]}" opacity="0.34"/>'
        f'<ellipse cx="{_fmt(sh_c[0])}" cy="{_fmt(sh_c[1])}" rx="{_fmt(sh_rx_t)}" ry="{_fmt(sh_ry_t)}" '
        f'fill="{pal["blouse"]}" stroke="{INK}" stroke-width="2.4"/>'
        # Subtle overhead shoulder-cap highlight + HD Anime Golden Kurukshetra shoulder rim-light crescent
        f'<ellipse cx="{_fmt(sh_c[0])}" cy="{_fmt(sh_c[1] - 2.0)}" rx="{_fmt(sh_rx_t*0.76)}" ry="{_fmt(sh_ry_t*0.56)}" '
        f'fill="{IVORY}" opacity="0.20"/>'
        f'<path d="M{_fmt(sh_c[0] - sh_rx_t*0.92)},{_fmt(sh_c[1] - sh_ry_t*0.10)} '
        f'A{_fmt(sh_rx_t*0.92)},{_fmt(sh_ry_t*0.92)} 0 0,1 {_fmt(sh_c[0] + sh_rx_t*0.42)},{_fmt(sh_c[1] - sh_ry_t*0.86)}" '
        f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="3.2" stroke-linecap="round" opacity="0.72"/>'
        # Crisp two-tier torso-over-hip cast shadow separating upper body from waist/drape
        f'<ellipse cx="{_fmt(ws_c[0])}" cy="{_fmt(ws_c[1] + 5.0 * proj.sin_p)}" rx="{_fmt(ws_rx_t * 1.10)}" ry="{_fmt(8.8 * proj.sin_p)}" '
        f'fill="{SHADOW_UMBER}" opacity="0.38"/>'
        f'<ellipse cx="{_fmt(ws_c[0])}" cy="{_fmt(ws_c[1] + 3.2 * proj.sin_p)}" rx="{_fmt(ws_rx_t * 0.96)}" ry="{_fmt(5.4 * proj.sin_p)}" '
        f'fill="{INK_SOFT}" opacity="0.26"/>'
    )

    # 6b. Sculpted overhead Kavacha breastplate & domed Skandha shoulder pauldrons
    layers.append(_draw_overhead_kavacha_and_pauldrons(c_key, pal, proj, sh_c, ws_c, sh_rx_t, sh_ry_t, ws_rx_t))

    # Necklaces / Vasuki serpent / Kali skull garland / Sacred janeu
    nk_rx, nk_ry = sh_rx_t * 0.66, sh_ry_t * 0.78
    if c_key == "shiva":
        layers.append(
            f'<ellipse cx="{_fmt(sh_c[0])}" cy="{_fmt(sh_c[1] + 2.0)}" rx="{_fmt(nk_rx)}" ry="{_fmt(nk_ry)}" '
            f'fill="none" stroke="{INK}" stroke-width="8.5"/>'
            f'<ellipse cx="{_fmt(sh_c[0])}" cy="{_fmt(sh_c[1] + 2.0)}" rx="{_fmt(nk_rx)}" ry="{_fmt(nk_ry)}" '
            f'fill="none" stroke="{pal["drape"]}" stroke-width="4.8"/>'
            f'<circle cx="{_fmt(sh_c[0] + nk_rx*0.85)}" cy="{_fmt(sh_c[1] + 4.0)}" r="5.5" fill="{pal["drape"]}" stroke="{INK}" stroke-width="1.8"/>'
        )
    elif c_key == "kali":
        # Iconic skull garland (Mundamala) draped across Kali's chest/shoulders
        layers.append(
            f'<ellipse cx="{_fmt(sh_c[0])}" cy="{_fmt(sh_c[1] + 4.0)}" rx="{_fmt(nk_rx*1.10)}" ry="{_fmt(nk_ry*1.08)}" '
            f'fill="none" stroke="{CRIMSON_DEEP}" stroke-width="3.4"/>'
        )
        for k in range(9):
            ang = math.radians(15.0 + k * 19.0)
            skx = sh_c[0] + math.cos(ang) * nk_rx * 1.10
            sky = sh_c[1] + 4.0 + math.sin(ang) * nk_ry * 1.08
            layers.append(
                f'<circle cx="{_fmt(skx)}" cy="{_fmt(sky)}" r="4.8" fill="{IVORY}" stroke="{INK}" stroke-width="1.5"/>'
                f'<circle cx="{_fmt(skx - 1.5)}" cy="{_fmt(sky - 0.5)}" r="1.0" fill="{INK}"/>'
                f'<circle cx="{_fmt(skx + 1.5)}" cy="{_fmt(sky - 0.5)}" r="1.0" fill="{INK}"/>'
            )
    elif c_key == "krishna":
        # Vaijayanti garland of forest blossoms + gold necklace
        layers.append(
            f'<ellipse cx="{_fmt(sh_c[0])}" cy="{_fmt(sh_c[1] + 4.0)}" rx="{_fmt(nk_rx*1.08)}" ry="{_fmt(nk_ry*1.06)}" '
            f'fill="none" stroke="{IVORY}" stroke-width="6.2"/>'
            f'<ellipse cx="{_fmt(sh_c[0])}" cy="{_fmt(sh_c[1] + 4.0)}" rx="{_fmt(nk_rx*1.08)}" ry="{_fmt(nk_ry*1.06)}" '
            f'fill="none" stroke="{CRIMSON}" stroke-width="3.2" stroke-dasharray="4 6"/>'
            f'<ellipse cx="{_fmt(sh_c[0])}" cy="{_fmt(sh_c[1] + 2.5)}" rx="{_fmt(nk_rx*0.84)}" ry="{_fmt(nk_ry*0.84)}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="3.0"/>'
        )
    elif c_key == "drona":
        # Acharya Drona's prominent ivory yajnopavita (sacred thread), diagonal saffron uttariya & rudraksha mala
        u0 = (sh_c[0] - sh_rx_t * 0.72, sh_c[1] - sh_ry_t * 0.25)
        u1 = (ws_c[0] + ws_rx_t * 0.68, ws_c[1] + 2.0)
        j0 = (sh_c[0] - sh_rx_t * 0.54, sh_c[1] - sh_ry_t * 0.16)
        j1 = (ws_c[0] + ws_rx_t * 0.80, ws_c[1] + 3.0)
        layers.append(
            f'<line x1="{_fmt(u0[0])}" y1="{_fmt(u0[1])}" x2="{_fmt(u1[0])}" y2="{_fmt(u1[1])}" '
            f'stroke="{INK}" stroke-width="10.2" stroke-linecap="round"/>'
            f'<line x1="{_fmt(u0[0])}" y1="{_fmt(u0[1])}" x2="{_fmt(u1[0])}" y2="{_fmt(u1[1])}" '
            f'stroke="{SAFFRON}" stroke-width="6.8" stroke-linecap="round"/>'
            f'<line x1="{_fmt(j0[0])}" y1="{_fmt(j0[1])}" x2="{_fmt(j1[0])}" y2="{_fmt(j1[1])}" '
            f'stroke="{INK}" stroke-width="5.2" stroke-linecap="round"/>'
            f'<line x1="{_fmt(j0[0])}" y1="{_fmt(j0[1])}" x2="{_fmt(j1[0])}" y2="{_fmt(j1[1])}" '
            f'stroke="{IVORY}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<ellipse cx="{_fmt(sh_c[0])}" cy="{_fmt(sh_c[1] + 3.0)}" rx="{_fmt(nk_rx * 0.94)}" ry="{_fmt(nk_ry * 0.94)}" '
            f'fill="none" stroke="{WOOD}" stroke-width="4.4" stroke-dasharray="4 4"/>'
        )
    elif c_key == "narada":
        # Narada's sacred saffron uttariya draped diagonally across shoulders + ivory janeu & rudraksha mala
        u0 = (sh_c[0] - sh_rx_t * 0.72, sh_c[1] - sh_ry_t * 0.25)
        u1 = (ws_c[0] + ws_rx_t * 0.65, ws_c[1] + 2.0)
        layers.append(
            f'<line x1="{_fmt(u0[0])}" y1="{_fmt(u0[1])}" x2="{_fmt(u1[0])}" y2="{_fmt(u1[1])}" '
            f'stroke="{INK}" stroke-width="11.0" stroke-linecap="round"/>'
            f'<line x1="{_fmt(u0[0])}" y1="{_fmt(u0[1])}" x2="{_fmt(u1[0])}" y2="{_fmt(u1[1])}" '
            f'stroke="{SAFFRON}" stroke-width="7.4" stroke-linecap="round"/>'
            f'<line x1="{_fmt(u0[0])}" y1="{_fmt(u0[1])}" x2="{_fmt(u1[0])}" y2="{_fmt(u1[1])}" '
            f'stroke="{GOLD_BRIGHT}" stroke-width="2.0" stroke-dasharray="6 4" stroke-linecap="round"/>'
            f'<ellipse cx="{_fmt(sh_c[0])}" cy="{_fmt(sh_c[1] + 3.0)}" rx="{_fmt(nk_rx * 0.92)}" ry="{_fmt(nk_ry * 0.92)}" '
            f'fill="none" stroke="{WOOD}" stroke-width="4.4" stroke-dasharray="4 4"/>'
        )
    elif c_key == "bhima":
        # Vrikodara Bhima's diagonal royal crimson-gold warrior sash + ivory yajnopavita & gold kantha
        s0 = (sh_c[0] - sh_rx_t * 0.76, sh_c[1] - sh_ry_t * 0.22)
        s1 = (ws_c[0] + ws_rx_t * 0.72, ws_c[1] + 2.0)
        layers.append(
            f'<line x1="{_fmt(s0[0])}" y1="{_fmt(s0[1])}" x2="{_fmt(s1[0])}" y2="{_fmt(s1[1])}" '
            f'stroke="{INK}" stroke-width="11.5" stroke-linecap="round"/>'
            f'<line x1="{_fmt(s0[0])}" y1="{_fmt(s0[1])}" x2="{_fmt(s1[0])}" y2="{_fmt(s1[1])}" '
            f'stroke="{CRIMSON}" stroke-width="7.8" stroke-linecap="round"/>'
            f'<line x1="{_fmt(s0[0])}" y1="{_fmt(s0[1])}" x2="{_fmt(s1[0])}" y2="{_fmt(s1[1])}" '
            f'stroke="{GOLD_BRIGHT}" stroke-width="2.2" stroke-dasharray="7 4" stroke-linecap="round"/>'
            f'<ellipse cx="{_fmt(sh_c[0])}" cy="{_fmt(sh_c[1] + 3.0)}" rx="{_fmt(nk_rx)}" ry="{_fmt(nk_ry)}" '
            f'fill="none" stroke="{GOLD_DEEP}" stroke-width="6.4"/>'
            f'<ellipse cx="{_fmt(sh_c[0])}" cy="{_fmt(sh_c[1] + 3.0)}" rx="{_fmt(nk_rx)}" ry="{_fmt(nk_ry)}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="3.2" stroke-dasharray="5 3"/>'
        )
    else:
        layers.append(
            f'<ellipse cx="{_fmt(sh_c[0])}" cy="{_fmt(sh_c[1] + 3.0)}" rx="{_fmt(nk_rx)}" ry="{_fmt(nk_ry)}" '
            f'fill="none" stroke="{GOLD_DEEP}" stroke-width="6.4"/>'
            f'<ellipse cx="{_fmt(sh_c[0])}" cy="{_fmt(sh_c[1] + 3.0)}" rx="{_fmt(nk_rx)}" ry="{_fmt(nk_ry)}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="3.2" stroke-dasharray="5 3"/>'
        )

    # 6c. Crisp two-tier HD Anime inter-tier cast shadow of head/crown falling onto upper shoulders
    layers.append(
        f'<ellipse cx="{_fmt(sh_c[0] + 6.5 * proj.facing)}" cy="{_fmt(sh_c[1] + 7.0 * proj.sin_p)}" '
        f'rx="{_fmt(sh_rx_t * 0.64)}" ry="{_fmt(sh_ry_t * 0.62)}" fill="{SHADOW_UMBER}" opacity="0.34"/>'
        f'<ellipse cx="{_fmt(sh_c[0] + 3.0 * proj.facing)}" cy="{_fmt(sh_c[1] + 4.2 * proj.sin_p)}" '
        f'rx="{_fmt(sh_rx_t * 0.48)}" ry="{_fmt(sh_ry_t * 0.46)}" fill="{INK_SOFT}" opacity="0.34"/>'
    )

    # 7. Head & Concentric Crown / Jatamukuta / Horns / Ganesha / Mor-Pankh / Brahma 4-Head / Ravana 10-Head Arc
    layers.append(_draw_crown_and_head(c_key, pal, proj, 0.0, lean_y * 0.7, 120.0 + bob_z + alt_z, ph, tag))

    return (
        f'<g id="{tag}" transform="translate({_fmt(cx_f)},{_fmt(cy_f)}) scale({_fmt(sc_f)})">'
        + scoped_defs
        + f'<g filter="url(#{tag}_crayon)">'
        + "".join(layers)
        + "</g></g>"
    )


def birdseye_character_frame(
    canon: str = "durga",
    camera_pitch_deg: Union[float, int, str] = 40.0,
    action: str = "multi_arm_fan",
    phase: float = 0.5,
    width: int = 1280,
    height: int = 720,
    ground_style: str = "courtyard",
    include_crater: bool = False,
    bg: str = PARCHMENT,
    uid: Optional[str] = None,
    saree_style: Optional[str] = None,
    manifest_t: Optional[float] = None,
    retract_t: Optional[float] = None,
) -> str:
    """
    Render a complete 1280x720 <svg> frame of a foreshortened 40°-60° character
    with crayon_human.DEFS embedded, pitch-matched ground plane, optional shockwave
    crater, and warm paper-grain vignette (zero border clipping, NaN/Inf safe).
    """
    w = int(_safe_float(width, 1280, 320, 3840))
    h = int(_safe_float(height, 720, 240, 2160))
    pitch = _resolve_pitch(camera_pitch_deg)
    ph = _safe_float(phase, 0.5) % 1.0
    tag = _next_uid(f"bef_{canon}_{int(pitch)}", uid)

    canon = normalize_aerial_character(canon, fallback="durga")
    act_norm = normalize_aerial_pose(action, fallback="multi_arm_fan")
    leap_pad = (max(0.0, math.sin(ph * math.pi)) ** 0.72) if act_norm == "leap_smash" else 0.0
    anchor_x = w * 0.5
    anchor_y = h * (0.68 - 0.06 * ((pitch - 40.0) / 20.0) + 0.095 * leap_pad)
    char_scale = min(w / 1280.0, h / 720.0) * (1.68 if act_norm == "leap_smash" else 1.85)

    ground_svg = _draw_ground_plane(ground_style, pitch, w, h, bg or PARCHMENT, tag)
    crater_svg = _draw_crater_shockwave(anchor_x, anchor_y + 10.0, pitch, ph, radius=255.0 * (w / 1280.0)) if include_crater else ""
    char_svg = render_birdseye_character_svg(
        canon=canon,
        camera_pitch_deg=pitch,
        action=action,
        phase=ph,
        cx=anchor_x,
        cy=anchor_y,
        scale=char_scale,
        facing=1,
        saree_style=saree_style if saree_style is not None else ("nauvari" if act_norm == "spinning_kick" else ("veeragachche" if act_norm == "saree_kick" else "nivi")),
        uid=f"{tag}_ch",
        manifest_t=manifest_t,
        retract_t=retract_t,
    )

    vignette = (
        f'<radialGradient id="{tag}_vig" cx="50%" cy="50%" r="72%">'
        f'<stop offset="68%" stop-color="{PARCHMENT}" stop-opacity="0.0"/>'
        f'<stop offset="100%" stop-color="#6b4e32" stop-opacity="0.24"/>'
        f'</radialGradient>'
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f'<defs>{_scoped_crayon_defs(tag)}{vignette}</defs>'
        f'{ground_svg}'
        f'{crater_svg}'
        f'{char_svg}'
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{tag}_vig)" pointer-events="none"/>'
        f'</svg>'
    )


def birdseye_duel_40_60_frame(
    attacker: str = "durga",
    defender: str = "mahisha",
    camera_pitch_deg: Union[float, int, str] = 50.0,
    phase: float = 0.5,
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
    attacker_manifest_t: Optional[float] = None,
    defender_manifest_t: Optional[float] = None,
    attacker_action: Optional[str] = None,
    defender_action: Optional[str] = None,
) -> str:
    """
    Render two foreshortened 40°-60° fighters clashing over a concentric shockwave crater
    with grounded contact shadows, optional dynamic 2 <-> 4 <-> 8 arm manifestation, and
    rich multi-layered warm crayon overhead clash sparks (zero border clipping, NaN/Inf safe).
    """
    w = int(_safe_float(width, 1280, 320, 3840))
    h = int(_safe_float(height, 720, 240, 2160))
    pitch = _resolve_pitch(camera_pitch_deg)
    ph = _safe_float(phase, 0.5) % 1.0
    tag = _next_uid(f"bduel_{attacker}_{defender}_{int(pitch)}", uid)

    cx, cy = w * 0.5, h * 0.62
    sc = min(w / 1280.0, h / 720.0) * 1.50
    sin_p = math.sin(math.radians(pitch))
    clash_lunge = 28.0 * math.sin(ph * math.pi)
    atk_x = cx - 255.0 * (w / 1280.0) + clash_lunge
    atk_y = cy + 16.0
    def_x = cx + 260.0 * (w / 1280.0) - clash_lunge
    def_y = cy - 12.0

    ground_svg = _draw_ground_plane("battlefield", pitch, w, h, "#e6cfa8", tag)
    crater_svg = _draw_crater_shockwave(cx, cy + 12.0, pitch, ph, radius=315.0 * (w / 1280.0))

    # Richer grounded contact shadows anchoring both fighters & central clash energy
    duel_shadows = (
        f'<g opacity="0.90">'
        f'<ellipse cx="{_fmt(atk_x + 8.0)}" cy="{_fmt(atk_y + 12.0)}" rx="{_fmt(130.0 * sc / 1.5)}" ry="{_fmt(84.0 * sin_p * sc / 1.5)}" fill="{SHADOW_PLUM}" opacity="0.34"/>'
        f'<ellipse cx="{_fmt(atk_x + 4.0)}" cy="{_fmt(atk_y + 8.0)}" rx="{_fmt(82.0 * sc / 1.5)}" ry="{_fmt(50.0 * sin_p * sc / 1.5)}" fill="{SHADOW_UMBER}" opacity="0.46"/>'
        f'<ellipse cx="{_fmt(def_x - 8.0)}" cy="{_fmt(def_y + 12.0)}" rx="{_fmt(124.0 * sc / 1.5)}" ry="{_fmt(80.0 * sin_p * sc / 1.5)}" fill="{SHADOW_PLUM}" opacity="0.34"/>'
        f'<ellipse cx="{_fmt(def_x - 4.0)}" cy="{_fmt(def_y + 8.0)}" rx="{_fmt(78.0 * sc / 1.5)}" ry="{_fmt(48.0 * sin_p * sc / 1.5)}" fill="{SHADOW_UMBER}" opacity="0.46"/>'
        # Grounded clash-zone shadow reflection directly beneath overhead weapon impact
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy + 14.0)}" rx="{_fmt(92.0 * (w / 1280.0))}" ry="{_fmt(58.0 * sin_p * (w / 1280.0))}" fill="{SAFFRON}" opacity="0.22"/>'
        f'</g>'
    )

    atk_act = attacker_action or ("combat_strike" if attacker not in ("durga", "kali") else "multi_arm_fan")
    def_act = defender_action or "combat_strike"

    atk_svg = render_birdseye_character_svg(
        canon=attacker,
        camera_pitch_deg=pitch,
        action=atk_act,
        phase=ph,
        cx=atk_x,
        cy=atk_y,
        scale=sc,
        facing=1,
        saree_style="veeragachche",
        uid=f"{tag}_atk",
        manifest_t=attacker_manifest_t,
    )

    def_svg = render_birdseye_character_svg(
        canon=defender,
        camera_pitch_deg=pitch,
        action=def_act,
        phase=(ph + 0.15) % 1.0,
        cx=def_x,
        cy=def_y,
        scale=sc,
        facing=-1,
        saree_style="nivi",
        uid=f"{tag}_def",
        manifest_t=defender_manifest_t,
    )

    # Richer multi-layered overhead clash sparks, shockwave rings & directional ember streaks
    clash_y = cy - 48.0
    star_r = (52.0 + 22.0 * math.sin(ph * math.tau)) * (w / 1280.0)
    spokes: List[str] = []
    for k in range(12):
        ang = math.radians(k * 30.0 + ph * 90.0)
        r_out = star_r * (1.06 if k % 2 == 0 else 0.50)
        x2 = cx + math.cos(ang) * r_out
        y2 = clash_y + math.sin(ang) * r_out * (0.68 + 0.22 * sin_p)
        spokes.append(f"{_fmt(x2)},{_fmt(y2)}")

    spark_streaks: List[str] = []
    for k in range(14):
        ang = math.radians(k * (360.0 / 14.0) + ph * 140.0)
        r1 = star_r * (0.72 + 0.14 * (k % 2))
        r2 = star_r * (1.65 + 0.45 * ((k * 3) % 3) * 0.5)
        x1 = cx + math.cos(ang) * r1
        y1 = clash_y + math.sin(ang) * r1 * (0.68 + 0.22 * sin_p)
        x2 = cx + math.cos(ang) * r2
        y2 = clash_y + math.sin(ang) * r2 * (0.68 + 0.22 * sin_p)
        col = CREAM if k % 3 == 0 else (GOLD_BRIGHT if k % 3 == 1 else EMBER)
        sw = 3.8 if k % 2 == 0 else 2.4
        spark_streaks.append(
            f'<line x1="{_fmt(x1)}" y1="{_fmt(y1)}" x2="{_fmt(x2)}" y2="{_fmt(y2)}" '
            f'stroke="{col}" stroke-width="{_fmt(sw)}" stroke-linecap="round" opacity="0.88"/>'
        )
        if k % 2 == 0:
            ex = cx + math.cos(ang + 0.08) * (r2 + 12.0)
            ey = clash_y + math.sin(ang + 0.08) * (r2 + 12.0) * (0.68 + 0.22 * sin_p)
            spark_streaks.append(
                f'<circle cx="{_fmt(ex)}" cy="{_fmt(ey)}" r="3.4" fill="{GOLD_BRIGHT}" stroke="{CRIMSON}" stroke-width="1.2"/>'
            )

    clash_fx = (
        f'<g filter="url(#{tag}_crayon)">'
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(clash_y)}" rx="{_fmt(star_r*1.75)}" ry="{_fmt(star_r*1.75*sin_p*0.85)}" '
        f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="4.2" stroke-dasharray="14 8" opacity="0.72"/>'
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(clash_y)}" rx="{_fmt(star_r*1.28)}" ry="{_fmt(star_r*0.92)}" '
        f'fill="{SAFFRON}" opacity="0.34"/>'
        + "".join(spark_streaks)
        + f'<polygon points="{" ".join(spokes)}" fill="{GOLD_BRIGHT}" stroke="{CRIMSON}" stroke-width="2.8" stroke-linejoin="round"/>'
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(clash_y)}" r="{_fmt(star_r*0.32)}" fill="{CREAM}" stroke="{EMBER}" stroke-width="2.0"/>'
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(clash_y)}" r="{_fmt(star_r*0.16)}" fill="{IVORY}"/>'
        f'</g>'
    )

    vignette = (
        f'<radialGradient id="{tag}_vig" cx="50%" cy="50%" r="72%">'
        f'<stop offset="66%" stop-color="{PARCHMENT}" stop-opacity="0.0"/>'
        f'<stop offset="100%" stop-color="#5e4024" stop-opacity="0.28"/>'
        f'</radialGradient>'
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f'<defs>{_scoped_crayon_defs(tag)}{vignette}</defs>'
        f'{ground_svg}'
        f'{crater_svg}'
        f'{duel_shadows}'
        f'{def_svg}'
        f'{atk_svg}'
        f'{clash_fx}'
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{tag}_vig)" pointer-events="none"/>'
        f'</svg>'
    )


def render_aerial_hero(
    canon: str = "rama",
    camera: Union[float, int, str] = "high_angle_40",
    pose: str = "heroic",
    phase: float = 0.5,
    width: int = 1280,
    height: int = 720,
    ground_style: str = "courtyard",
    include_crater: bool = False,
    bg: str = PARCHMENT,
    uid: Optional[str] = None,
    saree_style: Optional[str] = None,
    manifest_t: Optional[float] = None,
    retract_t: Optional[float] = None,
    as_fragment: bool = False,
    cx: float = 640.0,
    cy: float = 360.0,
    scale: float = 1.0,
    facing: int = 1,
) -> str:
    """
    One-line ergonomic aerial hero renderer (v99.0.0).

    Accepts forgiving aliases for canon (e.g. 'Shri Rama', 'Mahadev', 'Kanha', 'Maa Durga'),
    camera ('high_angle_40', 'birdseye_60', 'overhead', or any pitch angle in degrees 25–75),
    and pose ('heroic', 'walk', 'stride', 'attack', 'kick', 'spin_kick', 'leap', 'fan', 'charge').
    Raises ValueError with difflib typo hints on unrecognized strings, and is 100% NaN/Inf safe.
    """
    c_norm = normalize_aerial_character(canon)
    pitch = normalize_aerial_camera(camera)
    act_norm = normalize_aerial_pose(pose)
    ph = _safe_float(phase, 0.5) % 1.0
    m_safe = _safe_float(manifest_t, 1.0, 0.0, 1.0) if manifest_t is not None else None
    r_safe = _safe_float(retract_t, 0.0, 0.0, 1.0) if retract_t is not None else None

    if as_fragment:
        return render_birdseye_character_svg(
            canon=c_norm,
            camera_pitch_deg=pitch,
            action=act_norm,
            phase=ph,
            cx=_safe_float(cx, 640.0),
            cy=_safe_float(cy, 360.0),
            scale=_safe_float(scale, 1.0, 0.1, 4.0),
            facing=-1 if int(_safe_float(facing, 1)) < 0 else 1,
            saree_style=saree_style or ("nauvari" if act_norm == "spinning_kick" else ("veeragachche" if act_norm == "saree_kick" else "nivi")),
            uid=uid,
            manifest_t=m_safe,
            retract_t=r_safe,
        )

    return birdseye_character_frame(
        canon=c_norm,
        camera_pitch_deg=pitch,
        action=act_norm,
        phase=ph,
        width=int(_safe_float(width, 1280, 320, 3840)),
        height=int(_safe_float(height, 720, 240, 2160)),
        ground_style=ground_style,
        include_crater=bool(include_crater),
        bg=bg or PARCHMENT,
        uid=uid,
        saree_style=saree_style,
        manifest_t=m_safe,
        retract_t=r_safe,
    )
