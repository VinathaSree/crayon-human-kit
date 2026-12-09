"""
birdseye_vahana_flight_40_60.py — Cinema-Grade 40° & 60° Bird's-Eye Divine Vahanas,
Banking Orbital Swoops, Cloud-Break Depth & Quadruped Overhead Charge Engine (kit v86.0.0).

Provides true continuous trigonometric foreshortening across 40° (elevated high-angle)
to 60° (steep bird's-eye) camera pitches for eleven iconic mounted divine Vahanas &
celestial craft (including Pushpaka Vimana with Rama & Sita) plus organic multi-joint
avian wings, primary feather-tip lag, banking roll tilt, cloud-piercing warm-gold wind
trails, layered Swarga clouds, and perspective-locked riders in the warm, grainy Crayon
Shin-chan storybook anime aesthetic (strictly zero pure black, zero pure white, zero
neon RGB, zero cold cyan).

Public API:
    - PITCH_PRESETS: {"high_angle_40": 40.0, "birdseye_60": 60.0}
    - SUPPORTED_SPECIES: ("garuda", "simha", "airavata", "nandi", "mayura", "hamsa",
                          "mushika", "makara", "uluka", "ashva", "pushpaka_vimana")
    - SUPPORTED_ACTIONS: ("soar", "swoop", "pounce", "charge", "glide", "hover",
                          "dive_strike", "pounce_slash", "thunder_charge", "water_surge")
    - COMBAT_ACTIONS: ("dive_strike", "pounce_slash", "thunder_charge", "water_surge")
    - DEFAULT_RIDERS: dict mapping each species to its canonical mounted deity
    - render_birdseye_vahana_svg(...) -> str        (<g> fragment with scoped <defs>)
    - birdseye_vahana_frame(...) -> str             (complete <svg> with crayon_human.DEFS)
    - birdseye_vahana_tilt_frame(...) -> str        (40°->60° animated camera tilt frame)
    - birdseye_mounted_combat_frame(...) -> str     (40°/60° overhead mounted combat frame)
    - USAGE_NOTES: dict
"""

from __future__ import annotations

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
        '<feDisplacementMap in="SourceGraphic" in2="warp" scale="3.2" result="wob"/>'
        '</filter>'
    )


# ---------------------------------------------------------------------------
# Constants, Presets & Warm Crayon Storybook Palette (Zero-Tolerance Compliant)
# ---------------------------------------------------------------------------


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

SUPPORTED_SPECIES: Tuple[str, ...] = (
    "garuda",
    "simha",
    "airavata",
    "nandi",
    "mayura",
    "hamsa",
    "mushika",
    "makara",
    "uluka",
    "ashva",
    "pushpaka_vimana",
)

SUPPORTED_ACTIONS: Tuple[str, ...] = (
    "soar",
    "swoop",
    "pounce",
    "charge",
    "glide",
    "hover",
    "dive_strike",
    "pounce_slash",
    "thunder_charge",
    "water_surge",
)

COMBAT_ACTIONS: Tuple[str, ...] = (
    "dive_strike",
    "pounce_slash",
    "thunder_charge",
    "water_surge",
)

COMBAT_ACTION_DEFAULTS: Dict[str, Tuple[str, str]] = {
    "dive_strike": ("garuda", "vishnu"),
    "pounce_slash": ("simha", "durga"),
    "thunder_charge": ("airavata", "indra"),
    "water_surge": ("makara", "ganga"),
}

DEFAULT_RIDERS: Dict[str, str] = {
    "garuda": "vishnu",
    "simha": "durga",
    "airavata": "indra",
    "nandi": "shiva",
    "mayura": "kartikeya",
    "hamsa": "saraswati",
    "mushika": "ganesha",
    "makara": "ganga",
    "uluka": "lakshmi",
    "ashva": "warrior",
    "pushpaka_vimana": "rama_sita",
}

# Canonical Warm Crayon Inks & Neutrals (0 pure black, 0 pure white, 0 neon, 0 cold cyan)
INK = "#2a1d14"           # Deep Sepia Ink
INK_SOFT = "#4a3222"      # Soft Sepia Outline
INK_INDIGO = "#2a1f45"    # Warm Indigo Crayon Ink
SHADOW_PLUM = "#4e3954"   # Warm Plum Ground/Cloud Shadow
SHADOW_UMBER = "#5c422c"  # Warm Umber Shadow
PARCHMENT = "#f4ead6"     # Primary Storybook Parchment
PARCHMENT_MID = "#e8d6b6" # Aged Parchment
PARCHMENT_DEEP = "#d6be96"
IVORY = "#faf2dc"         # Warm Ivory Highlight
IVORY_SHADE = "#e6d8ba"   # Shaded Ivory
CREAM = "#fff4d2"         # Butter Cream Specular
GOLD = "#e2ad3e"          # Warm Temple Gold
GOLD_ANTIQUE = "#d49a38"  # Antique Gold
GOLD_DEEP = "#a87220"     # Deep Ochre Gold
GOLD_BRIGHT = "#f5d77e"   # Warm Gold Highlight
CRIMSON = "#b82d24"       # Vermilion-Crimson
CRIMSON_DEEP = "#821c17"  # Deep Crimson Shade
CRIMSON_LIGHT = "#d64e3a" # Warm Vermilion Accent
SAFFRON = "#e08a30"       # Warm Saffron
SAFFRON_DEEP = "#b4621c"
TERRACOTTA = "#c85e32"    # Warm Golden-Terracotta
TERRACOTTA_DEEP = "#943e1e"
OCHRE = "#d6943a"         # Golden Ochre
OCHRE_LIGHT = "#ebb966"
OCHRE_DARK = "#965e1e"
DUST_WARM = "#e4cfa8"     # Warm Dust Puff
DUST_SHADE = "#c6aa7e"

# Peacock warm-iridescent palette (strictly ZERO cold cyan)
PEACOCK_JADE = "#3b7858"       # Warm Emerald-Jade (H~149°, safe)
PEACOCK_JADE_LIGHT = "#54966e" # Soft Jade Highlight (H~144°, safe)
PEACOCK_JADE_DARK = "#28543d"  # Deep Forest Jade (H~149°, safe)
PEACOCK_INDIGO = "#385572"     # Warm Indigo-Slate (H~210°, safe)
PEACOCK_COPPER = "#b86c34"     # Warm Bronze-Copper

# Elephant & Lotus Pond warm palettes (strictly ZERO cold cyan)
ELEPHANT_BODY = "#efe5d2"      # Sacred Ivory-Parchment
ELEPHANT_SHADE = "#d4c4a8"     # Warm Taupe Shade
ELEPHANT_EAR_ROSE = "#d89488"  # Soft Terracotta-Rose Inner Ear
POND_DEEP = "#425c74"          # Warm Indigo-Slate Pond (H~209°, safe)
POND_MID = "#52708a"           # Soft Dusk-Slate Water (H~208°, safe)
POND_RIPPLE = "#d6e2e4"        # Soft Mist Ripple (low sat S~0.06, safe)
LOTUS_PAD = "#4c7a52"          # Warm Olive-Jade Lotus Leaf
LOTUS_PAD_DARK = "#365c3b"
LOTUS_PETAL = "#d86c7a"        # Warm Rose Lotus
LOTUS_PETAL_LIGHT = "#eab2b8"

# Sky & Cloud warm palette
SKY_WARM_TOP = "#d8c4a0"
SKY_WARM_MID = "#ece0c6"
SKY_HORIZON = "#f4dfc0"
CLOUD_LIGHT = "#faf2de"
CLOUD_SHADE = "#dfc9a6"
EARTH_PATCH_1 = "#c8ab7a"
EARTH_PATCH_2 = "#b49664"
EARTH_PATCH_3 = "#8d9a6c"

# Fresh v75 Vahana warm crayon palettes (strictly ZERO pure black/white, neon, or cold cyan)
MUSHIKA_BODY = "#9a8a7a"       # Warm Stone-Taupe Fur
MUSHIKA_LIGHT = "#b8a896"      # Soft Taupe Dorsal Highlight
MUSHIKA_SHADE = "#766658"      # Deep Warm Umber-Taupe
MUSHIKA_EAR_PINK = "#d89a8e"   # Terracotta-Rose Inner Ear & Nose
MUSHIKA_TAIL = "#c89688"       # Dusty-Rose Sinuous Tail

MAKARA_JADE = "#3c7258"        # Warm Emerald-Jade Body (H~151°, safe)
MAKARA_JADE_LIGHT = "#589270"  # Soft Moss-Jade Dorsal Highlight (H~145°, safe)
MAKARA_JADE_DARK = "#2a5240"   # Deep Forest-Jade Shade (H~153°, safe)
MAKARA_GOLD_SCALE = "#d8a43c"  # Golden-Jade Scalloped Dorsal Scales
MAKARA_BELLY = "#e6d2a4"       # Warm Parchment-Gold Accent

OWL_CREAM = "#f2e6cc"          # Warm Barn-Owl Cream
OWL_BUFF = "#d6b888"           # Warm Tawny-Buff Wings
OWL_UMBER = "#8a623c"          # Chestnut-Umber Wing Bars
OWL_DARK = "#5c3e26"           # Deep Sepia-Chestnut Barred Tips
OWL_TALON = "#dfa434"          # Golden Owl Talons

ASHVA_IVORY = "#f6edd8"        # Celestial Uchchaihshravas Ivory Coat
ASHVA_SHADE = "#dfd0b2"        # Warm Champagne-Taupe Coat Shade
ASHVA_MANE = "#e4b24c"         # Flowing Celestial Gold-Cream Mane
ASHVA_MANE_SHADE = "#b88228"   # Deep Antique Gold Mane Shade
ASHVA_CAPARISON = "#b82d24"    # Royal Crimson Battle Barding

# Track 2 v83 Aerial Wing, Swarga Cloud & Pushpaka Vimana warm crayon tokens (zero black/white/neon/cyan)
CLOUD_GOLD_UNDER = "#d8ba8c"   # Warm Sandstone-Ochre Cloud Underside
CLOUD_AMBER_MIST = "#ecd4a4"   # Sunlit Swarga Golden Mist
CLOUD_CREST = "#f8eed6"        # Warm Ivory-Cream Cloud Crown
GARUDA_WING_DEEP = "#a84420"   # Deep Burnt-Terracotta Covert Shade
GARUDA_FEATHER_TIP = "#7c3018" # Warm Chestnut Primary Feather Tip
HAMSA_PLUME_SHADE = "#dfd1b4"  # Warm Champagne-Ivory Wing Shadow
HAMSA_GOLD_TRIM = "#e6b850"    # Celestial Gold Wingtip Trim
VIMANA_GOLD = "#e6b340"        # Pushpaka Temple Gold Hull
VIMANA_GOLD_LIGHT = "#f4d47c"  # Sunlit Gold Highlight
VIMANA_GOLD_DEEP = "#a6701e"   # Antique Bronze-Gold Trim
VIMANA_VELVET = "#b42b24"      # Royal Crimson Dais Velvet
VIMANA_LOTUS = "#dc6e7a"       # Warm Rose Lotus Hull Petals
VIMANA_LOTUS_LIGHT = "#ebb6ba" # Soft Rose-Ivory Petal Highlight

# Rider deity warm palettes
RIDER_PALETTES: Dict[str, Dict[str, str]] = {
    "vishnu": {
        "skin": "#7ea2d2",       # Warm Neela Blue (H~214°, safe)
        "skin_shade": "#587ab0",
        "hair": "#2c2024",
        "garment": "#e6b038",    # Pitambara Gold
        "garment_shade": "#b6801e",
        "drape": "#c43a2a",      # Crimson Uttariya
        "crown": "#e6b443",
        "crown_shade": "#b47c20",
        "halo_in": "#fae69e",
        "halo_out": "#e29230",
        "weapon": "chakra",
    },
    "durga": {
        "skin": "#f0c296",
        "skin_shade": "#d4986a",
        "hair": "#2f201a",
        "garment": "#b82b24",    # Crimson Sari
        "garment_shade": "#841a15",
        "drape": "#d84c38",
        "crown": "#e6b443",
        "crown_shade": "#b47c20",
        "halo_in": "#fae296",
        "halo_out": "#e08430",
        "weapon": "trishula",
    },
    "indra": {
        "skin": "#eab888",
        "skin_shade": "#cc905e",
        "hair": "#32221a",
        "garment": "#d88a2e",    # Royal Saffron-Gold
        "garment_shade": "#a66018",
        "drape": "#b83226",
        "crown": "#ebb844",
        "crown_shade": "#b47e1e",
        "halo_in": "#faf0b8",
        "halo_out": "#de9c38",
        "weapon": "vajra",
    },
    "shiva": {
        "skin": "#9ebad9",       # Warm Ash-Sky Blue (H~212°, safe)
        "skin_shade": "#7492b8",
        "hair": "#3e281d",       # Jatamukuta Umber
        "garment": "#dc8c32",    # Tiger-Skin Ochre
        "garment_shade": "#a8621a",
        "drape": "#527a5a",      # Vasuki Serpent Olive
        "crown": "#442c20",
        "crown_shade": "#2c1b13",
        "halo_in": "#f8ecc8",
        "halo_out": "#d8a048",
        "weapon": "trishula",
    },
    "kartikeya": {
        "skin": "#ecc092",
        "skin_shade": "#cc9664",
        "hair": "#2e1f18",
        "garment": "#c83828",    # Warrior Vermilion
        "garment_shade": "#922218",
        "drape": "#e6a638",      # Golden Angavastram
        "crown": "#e6b443",
        "crown_shade": "#b27c20",
        "halo_in": "#fae49c",
        "halo_out": "#de882e",
        "weapon": "vel",
    },
    "saraswati": {
        "skin": "#f4cfb0",
        "skin_shade": "#d8a882",
        "hair": "#2c1f1a",
        "garment": "#f4ead4",    # Pure Ivory-Cream Sari
        "garment_shade": "#dcc8a4",
        "drape": "#e2ad3e",      # Gold Zari Border
        "crown": "#e6b443",
        "crown_shade": "#b47e20",
        "halo_in": "#faf2d2",
        "halo_out": "#e2b254",
        "weapon": "veena",
    },
    "ganesha": {
        "skin": "#e8a882",       # Warm Rosy-Terracotta Elephant-Headed Skin
        "skin_shade": "#c8845c",
        "hair": "#3a251c",
        "garment": "#e6a638",    # Pitambara Saffron-Gold Dhoti
        "garment_shade": "#b87a1e",
        "drape": "#c43a2a",      # Crimson Sacred Uttariya
        "crown": "#e6b443",
        "crown_shade": "#b47c20",
        "halo_in": "#fae69e",
        "halo_out": "#e29230",
        "weapon": "modak",
    },
    "ganga": {
        "skin": "#f2ccb0",       # Warm Luminous Peach-Ivory
        "skin_shade": "#d4a482",
        "hair": "#2c1f1a",
        "garment": "#f2e2c0",    # Sacred Ivory-Gold Sari
        "garment_shade": "#d6be92",
        "drape": "#3b7858",      # Warm Emerald-Jade Pallu
        "crown": "#e6b443",
        "crown_shade": "#b47c20",
        "halo_in": "#faf2d2",
        "halo_out": "#d8a852",
        "weapon": "kalasha",
    },
    "varuna": {
        "skin": "#7a9bc8",       # Warm Dusk-Indigo Blue (H~214°, safe)
        "skin_shade": "#5674a2",
        "hair": "#2a2024",
        "garment": "#e2ad3e",    # Royal Temple Gold
        "garment_shade": "#b07c1e",
        "drape": "#b82d24",      # Crimson Sovereign Drape
        "crown": "#e6b443",
        "crown_shade": "#b47c20",
        "halo_in": "#faf0b8",
        "halo_out": "#de9c38",
        "weapon": "pasha",
    },
    "lakshmi": {
        "skin": "#f2c69c",       # Warm Golden-Peach
        "skin_shade": "#d49c6e",
        "hair": "#2c1e18",
        "garment": "#c43432",    # Rich Crimson-Rose Sari
        "garment_shade": "#8c1e1c",
        "drape": "#e8b848",      # Gold Zari Border
        "crown": "#e6b443",
        "crown_shade": "#b47c20",
        "halo_in": "#fae8a4",
        "halo_out": "#e29a34",
        "weapon": "lotus",
    },
    "warrior": {
        "skin": "#e4b082",       # Warm Bronze-Peach
        "skin_shade": "#c08858",
        "hair": "#2e1f18",
        "garment": "#b83024",    # Royal Crimson Battle Armor
        "garment_shade": "#821c17",
        "drape": "#e08a30",      # Streaming Saffron Cape
        "crown": "#d49a38",      # Crested Golden Warrior Helm
        "crown_shade": "#9e6a1c",
        "halo_in": "#fae6a2",
        "halo_out": "#dc8c2e",
        "weapon": "sword",
    },
    "rama": {
        "skin": "#7ea2d2",       # Warm Neela Blue (H~214°, safe)
        "skin_shade": "#587ab0",
        "hair": "#2c2024",
        "garment": "#e6b038",    # Pitambara Royal Gold
        "garment_shade": "#b6801e",
        "drape": "#c43a2a",      # Crimson Uttariya
        "crown": "#e6b443",
        "crown_shade": "#b47c20",
        "halo_in": "#fae69e",
        "halo_out": "#e29230",
        "weapon": "bow",
    },
    "sita": {
        "skin": "#f2c89e",       # Warm Luminous Golden-Peach
        "skin_shade": "#d49c6e",
        "hair": "#2c1e18",
        "garment": "#c43432",    # Royal Crimson-Rose Sari
        "garment_shade": "#8c1e1c",
        "drape": "#e8b848",      # Gold Zari Pallu
        "crown": "#e6b443",
        "crown_shade": "#b47c20",
        "halo_in": "#fae8a4",
        "halo_out": "#e29a34",
        "weapon": "lotus",
    },
    "rama_sita": {
        "skin": "#7ea2d2",
        "skin_shade": "#587ab0",
        "hair": "#2c2024",
        "garment": "#e6b038",
        "garment_shade": "#b6801e",
        "drape": "#c43a2a",
        "crown": "#e6b443",
        "crown_shade": "#b47c20",
        "halo_in": "#fae69e",
        "halo_out": "#e29230",
        "weapon": "bow",
    },
}

USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": (
        "Use birdseye_vahana_flight_40_60 (v86.0.0) whenever a shot tilts upward to an elevated 40° "
        "high-angle or steep 60° bird's-eye view of mounted divine Vahanas in motion, celestial "
        "aerial flight, or overhead mounted combat—covering 11 mounts & craft: Garuda (Vishnu), "
        "Hamsa (Saraswati, pond glide or high-altitude Swarga flight), Mayura (Kartikeya with "
        "multi-joint jade-gold wings & 18-ocelli fan), Uluka (Lakshmi's scalloped barred-wing owl), "
        "Pushpaka Vimana (Rama & Sita seated under an open-air lotus-gold pavilion with twin "
        "celestial wing vanes), Simha (Durga), Airavata (Indra), Nandi (Shiva), Mushika (Ganesha), "
        "Makara (Ganga/Varuna), and Ashva / Uchchaihshravas, plus birdseye_mounted_combat_frame."
    ),
    "avoid_when": (
        "Avoid birdseye_vahana_flight_40_60 for eye-level side profiles, close-up animal facial "
        "acting, or ground-level chariot gallops (use 'vahana_motion', 'myth_vahana', or "
        "'animal_motion' instead)."
    ),
    "recommended_views": {
        "high_angle_40": (
            "40° elevated high-angle establishing, banking swoop, or Swarga flight shot: preserves "
            "perspective-locked deity torsos, crowns, Rama & Sita inside Pushpaka Vimana's golden "
            "pavilion, multi-joint wing camber, warm-gold cloud-piercing wind trails, and receding "
            "golden Swarga horizon depth."
        ),
        "birdseye_60": (
            "60° steep bird's-eye dramatic overhead shot: maximizes Garuda's, Hamsa's, Mayura's, "
            "and Uluka's sculpted multi-joint wingspans with primary feather-tip lag, tail-feather "
            "spread, Pushpaka Vimana's blooming lotus hull & twin wing vanes, layered Swarga cloud "
            "banks below, and overhead mounted combat arcs."
        ),
        "tilt_sweep_40_to_60": (
            "Continuous animated camera crane tilt from 40° to 60° via birdseye_vahana_tilt_frame "
            "for dramatic divine arrival, banking swoops, Pushpaka Vimana ascents, and battlefield sweeps."
        ),
        "mounted_combat_40_60": (
            "Use birdseye_mounted_combat_frame(action=...) for overhead mounted combat: "
            "'dive_strike' (Garuda slipstream + Sudarshana launch), 'pounce_slash' (Simha "
            "elliptical claw-slash + Trishula sweep), 'thunder_charge' (Airavata + Vajra thunder "
            "shockwave rings), and 'water_surge' (Makara foaming tidal V-wake surge)."
        ),
    },
    "v83_aerial_upgrades": [
        "Organic multi-joint avian wings (shoulder -> elbow -> wrist -> tip) with primary feather-tip lag & scalloped secondary coverts for Garuda, Hamsa, Mayura, and Uluka.",
        "New Pushpaka Vimana species ('pushpaka_vimana' / 'vimana' / 'pushpaka') with blooming rose-gold lotus hull, twin articulated wing vanes, open-air golden pavilion, and perspective-locked Rama & Sita.",
        "Dynamic tail-feather spread, banking roll tilt, cloud-piercing warm-gold & cream wind-ribbons with wingtip vortices, and 3-tier layered Swarga cloud depth below.",
        "Perspective-locked riders (Vishnu, Saraswati, Kartikeya, Lakshmi, Rama & Sita) anchored in 3D saddle space with contact shadows so riders never float or detach during swoops/banks.",
    ],
    "v86_aerial_orbital_and_quadruped_upgrades": [
        "Banking orbital swoops & curved flight trajectories (roll + orbital yaw) for Garuda, Mayura, Hamsa, and Pushpaka Vimana with asymmetric foreshortened wing-bank perspective.",
        "Curved tapering wingtip slipstream ribbons, curled orbital vortex accents, and two-tier altitude drop shadows cast onto the cloud sea below with subtle cloud-break mist.",
        "Overhead quadruped rhythmic spine-flex gallop for Simha, Airavata, Nandi, and Ashva with phase-lagged swaying ears, manes, tails, and golden ceremonial jhul bells/tassels.",
        "Grounded warm-ochre contact dust wakes strictly capped at opacity <= 0.36 so hooves, paws, and regal crimson-gold jhul saddle-cloths remain razor-sharp with riders locked to mid-spine.",
    ],
    "recommended_sfx": {
        "garuda_swoop": ["blade_slash_whoosh", "petal_wind_chime", "shankha_conch_blow"],
        "simha_pounce": ["impact_thunder_thump", "chariot_hooves_rumble", "fire_whoosh_ignite"],
        "airavata_charge": ["impact_thunder_thump", "chariot_hooves_rumble", "temple_bell_ghanta"],
        "nandi_charge": ["chariot_hooves_rumble", "temple_bell_ghanta", "shankha_conch_blow"],
        "mayura_glide": ["petal_wind_chime", "weapon_summon_shimmer", "blade_slash_whoosh"],
        "hamsa_glide": ["petal_wind_chime", "temple_bell_ghanta"],
        "mushika_scurry": ["temple_bell_ghanta", "petal_wind_chime"],
        "makara_surge": ["water_splash_surge", "shankha_conch_blow", "petal_wind_chime"],
        "uluka_glide": ["petal_wind_chime", "temple_bell_ghanta", "blade_slash_whoosh"],
        "ashva_gallop": ["chariot_hooves_rumble", "blade_slash_whoosh", "shankha_conch_blow"],
        "pushpaka_vimana_soar": ["petal_wind_chime", "temple_bell_ghanta", "shankha_conch_blow"],
        "dive_strike": ["blade_slash_whoosh", "chakra_spin_whir", "fire_whoosh_ignite"],
        "pounce_slash": ["blade_slash_whoosh", "impact_thunder_thump", "fire_whoosh_ignite"],
        "thunder_charge": ["impact_thunder_thump", "thunder_crack_boom", "shankha_conch_blow"],
        "water_surge": ["water_splash_surge", "impact_thunder_thump", "shankha_conch_blow"],
    },
}


# ---------------------------------------------------------------------------
# Numeric Safety, Unique ID Scoping & 3D->2D Bird's-Eye Projection Helpers
# ---------------------------------------------------------------------------

_UID_SEQ: int = 0


def _next_uid(prefix: str, uid: Optional[str] = None) -> str:
    global _UID_SEQ
    if uid is not None and str(uid).strip():
        clean = re.sub(r"[^A-Za-z0-9_-]", "_", str(uid).strip())
        return clean if clean[0].isalpha() else f"v_{clean}"
    _UID_SEQ += 1
    clean_p = re.sub(r"[^A-Za-z0-9_-]", "_", prefix)
    return f"{clean_p}_{_UID_SEQ}"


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


def _resolve_pitch(camera_pitch_deg: Union[float, int, str], preset: Optional[str] = None) -> float:
    if isinstance(preset, str) and preset.strip().lower() in PITCH_PRESETS:
        return PITCH_PRESETS[preset.strip().lower()]
    if isinstance(camera_pitch_deg, str):
        key = camera_pitch_deg.strip().lower()
        if key in PITCH_PRESETS:
            return PITCH_PRESETS[key]
    return _safe_float(camera_pitch_deg, 50.0, 25.0, 75.0)


def _fmt(v: float) -> str:
    if not math.isfinite(v):
        return "0"
    return f"{v:.1f}"


def _normalize_species(species: Any) -> str:
    s = str(species or "garuda").strip().lower()
    aliases = {
        "eagle": "garuda",
        "lion": "simha",
        "elephant": "airavata",
        "bull": "nandi",
        "peacock": "mayura",
        "swan": "hamsa",
        "mouse": "mushika",
        "mooshika": "mushika",
        "rat": "mushika",
        "crocodile": "makara",
        "sea_monster": "makara",
        "owl": "uluka",
        "horse": "ashva",
        "warhorse": "ashva",
        "uchchaihshravas": "ashva",
        "uchchaisravas": "ashva",
        "steed": "ashva",
        "vimana": "pushpaka_vimana",
        "pushpaka": "pushpaka_vimana",
        "pushpaka_chariot": "pushpaka_vimana",
        "aerial_chariot": "pushpaka_vimana",
        "chariot_vimana": "pushpaka_vimana",
    }
    s = aliases.get(s, s)
    return s if s in SUPPORTED_SPECIES else "garuda"


def _normalize_action(action: Any, species: str) -> str:
    a = str(action or "").strip().lower()
    if a in SUPPORTED_ACTIONS:
        return a
    defaults = {
        "garuda": "soar",
        "simha": "pounce",
        "airavata": "charge",
        "nandi": "charge",
        "mayura": "glide",
        "hamsa": "glide",
        "mushika": "charge",
        "makara": "glide",
        "uluka": "glide",
        "ashva": "charge",
        "pushpaka_vimana": "soar",
    }
    return defaults.get(species, "soar")


def _resolve_rider(rider: Any, species: str) -> Optional[str]:
    if rider is None:
        return None
    r = str(rider).strip().lower()
    if r in ("none", "empty", "unmounted", "false", "0"):
        return None
    if r in ("auto", "default", ""):
        return DEFAULT_RIDERS.get(species, "vishnu")
    return r if r in RIDER_PALETTES else DEFAULT_RIDERS.get(species, "vishnu")


class _VahanaProj:
    """
    Continuous 3D->2D camera projector for 40°-60° bird's-eye mounted Vahanas.

    Local coordinate frame (centered at ground/plane directly under mount torso):
      - x3: forward (+) / backward (-) along travel direction (flipped by facing)
      - y3: lateral depth toward bottom of screen (+) / top of screen (-)
      - z3: vertical elevation above mount ground plane (0 = ground/water, 120 = crown)
    Supports banking roll (bank_deg) around x3 and orbital heading turn (yaw_deg) around z3.
    """

    def __init__(
        self,
        pitch_deg: float,
        facing: int = 1,
        bank_deg: float = 0.0,
        yaw_deg: float = 0.0,
    ):
        self.pitch_deg = _resolve_pitch(pitch_deg)
        self.rad = math.radians(self.pitch_deg)
        self.cos_p = math.cos(self.rad)
        self.sin_p = math.sin(self.rad)
        self.t_steep = max(0.0, min(1.0, (self.pitch_deg - 40.0) / 20.0))
        self.facing = -1 if int(_safe_float(facing, 1)) < 0 else 1
        self.bank_deg = _safe_float(bank_deg, 0.0, -35.0, 35.0)
        b_rad = math.radians(self.bank_deg)
        self.cos_b = math.cos(b_rad)
        self.sin_b = math.sin(b_rad)
        self.yaw_deg = _safe_float(yaw_deg, 0.0, -32.0, 32.0)
        y_rad = math.radians(self.yaw_deg)
        self.cos_y = math.cos(y_rad)
        self.sin_y = math.sin(y_rad)

    def persp(self, z3: float) -> float:
        return 1.0 + 0.00145 * z3 * self.sin_p

    def wing_bank_asym(self, side: int) -> Tuple[float, float, float]:
        """
        Asymmetric foreshortened wing-bank perspective multipliers for side (-1 far, +1 near):
        returns (span_scale, sweep_x_shift, lift_z_bias).
        The outer/raised wing extends gracefully into the turn while the inner/low wing
        foreshortens and tucks slightly toward the cloud sea.
        """
        bn = _safe_float(self.bank_deg / 24.0, 0.0, -1.25, 1.25)
        span_scale = 1.0 + 0.14 * side * bn
        sweep_x_shift = -10.0 * side * bn
        lift_z_bias = 12.0 * side * bn
        return (span_scale, sweep_x_shift, lift_z_bias)

    def pt(self, x3: float, y3: float, z3: float) -> Tuple[float, float]:
        # 1. Banking roll around local forward (x3) axis
        yb = y3 * self.cos_b - z3 * self.sin_b
        zb = y3 * self.sin_b + z3 * self.cos_b
        # 2. Orbital heading yaw around vertical (z3) axis
        xy = x3 * self.cos_y - yb * self.sin_y
        yy = x3 * self.sin_y + yb * self.cos_y
        p = self.persp(zb)
        sx = xy * self.facing * p
        sy = yy * self.sin_p * p - zb * self.cos_p
        return (sx, sy)

    def pt_nobank(self, x3: float, y3: float, z3: float = 0.0) -> Tuple[float, float]:
        xy = x3 * self.cos_y - y3 * self.sin_y
        yy = x3 * self.sin_y + y3 * self.cos_y
        p = self.persp(z3)
        sx = xy * self.facing * p
        sy = yy * self.sin_p * p - z3 * self.cos_p
        return (sx, sy)

    def ellipse_radii(self, rx: float, ry: float, z3: float = 0.0) -> Tuple[float, float]:
        p = self.persp(z3)
        return (abs(rx) * p, abs(ry) * self.sin_p * p)


def _poly_pts(pts: List[Tuple[float, float]]) -> str:
    return " ".join(f"{_fmt(x)},{_fmt(y)}" for x, y in pts)


# ---------------------------------------------------------------------------
# Foreshortened Overhead Mounted Deity Renderer (40°–60°)
# ---------------------------------------------------------------------------

def _draw_cloud_sea_drop_shadow(
    proj: _VahanaProj,
    altitude: float,
    rx_base: float,
    ry_base: float,
    phase: float,
    avian_silhouette: bool = False,
) -> str:
    """
    Projects a subtle, atmospheric two-tier altitude drop shadow onto the Swarga
    cloud sea below, shifted dynamically by altitude and banking roll, plus a soft
    sunlit cloud-break mist wisp where the banked lower wing slices near the cloud deck.
    """
    parts: List[str] = []
    alt_c = _safe_float(altitude, 0.62, 0.08, 1.0)
    bn = _safe_float(proj.bank_deg / 24.0, 0.0, -1.25, 1.25)
    sh_dx = -34.0 - 52.0 * alt_c - 10.0 * abs(bn)
    sh_dy = 48.0 + 64.0 * alt_c + 18.0 * bn
    sh_sc = max(0.46, 0.92 - 0.34 * alt_c)
    op_outer = max(0.11, min(0.24, 0.25 - 0.10 * alt_c))
    op_core = max(0.09, min(0.20, 0.21 - 0.09 * alt_c))

    # Soft elongated cloud-sea penumbra halo beneath the shadow
    s_c = proj.pt_nobank(sh_dx, sh_dy, 0.0)
    pen_rx, pen_ry = proj.ellipse_radii(rx_base * 1.08 * sh_sc, ry_base * 0.68 * sh_sc, 0.0)
    parts.append(
        f'<ellipse cx="{_fmt(s_c[0])}" cy="{_fmt(s_c[1])}" rx="{_fmt(pen_rx)}" ry="{_fmt(pen_ry)}" '
        f'fill="{SHADOW_PLUM}" opacity="{_fmt(op_outer * 0.42)}"/>'
    )

    if avian_silhouette:
        # Sculpted foreshortened bird-wing silhouette cast on the cloud deck
        s_l = proj.pt_nobank(sh_dx - 16.0 * sh_sc, sh_dy - ry_base * 1.06 * sh_sc, 0.0)
        s_r = proj.pt_nobank(sh_dx - 16.0 * sh_sc, sh_dy + ry_base * 1.06 * sh_sc, 0.0)
        s_h = proj.pt_nobank(sh_dx + rx_base * 0.82 * sh_sc, sh_dy, 0.0)
        s_t = proj.pt_nobank(sh_dx - rx_base * 0.96 * sh_sc, sh_dy, 0.0)
        parts.append(
            f'<path d="M {_fmt(s_h[0])},{_fmt(s_h[1])} '
            f'C {_fmt(s_c[0]+30*proj.facing)},{_fmt((s_c[1]+s_l[1])*0.42)} {_fmt(s_l[0]+20*proj.facing)},{_fmt(s_l[1]+8)} {_fmt(s_l[0])},{_fmt(s_l[1])} '
            f'C {_fmt(s_l[0]-30*proj.facing)},{_fmt((s_c[1]+s_l[1])*0.62)} {_fmt(s_t[0]+16*proj.facing)},{_fmt((s_c[1]+s_l[1])*0.30)} {_fmt(s_t[0])},{_fmt(s_t[1])} '
            f'C {_fmt(s_t[0]+16*proj.facing)},{_fmt((s_c[1]+s_r[1])*0.30)} {_fmt(s_r[0]-30*proj.facing)},{_fmt((s_c[1]+s_r[1])*0.62)} {_fmt(s_r[0])},{_fmt(s_r[1])} '
            f'C {_fmt(s_r[0]+20*proj.facing)},{_fmt(s_r[1]-8)} {_fmt(s_c[0]+30*proj.facing)},{_fmt((s_c[1]+s_r[1])*0.42)} {_fmt(s_h[0])},{_fmt(s_h[1])} Z" '
            f'fill="{SHADOW_PLUM}" opacity="{_fmt(op_core)}"/>'
        )
    else:
        crx, cry = proj.ellipse_radii(rx_base * sh_sc, ry_base * sh_sc, 0.0)
        parts.append(
            f'<ellipse cx="{_fmt(s_c[0])}" cy="{_fmt(s_c[1])}" rx="{_fmt(crx)}" ry="{_fmt(cry)}" '
            f'fill="{SHADOW_PLUM}" opacity="{_fmt(op_core)}"/>'
        )

    # Subtle sunlit cloud-break mist puff drifting past the shadow edge
    ph = _safe_float(phase, 0.5) % 1.0
    m_drift = 18.0 * math.sin(ph * math.tau)
    mc = proj.pt_nobank(sh_dx + 34.0 * sh_sc - m_drift, sh_dy - 24.0 * sh_sc, 2.0)
    mrx, mry = proj.ellipse_radii(54.0 * sh_sc, 22.0 * sh_sc, 2.0)
    parts.append(
        f'<ellipse cx="{_fmt(mc[0])}" cy="{_fmt(mc[1])}" rx="{_fmt(mrx)}" ry="{_fmt(mry)}" '
        f'fill="{CLOUD_CREST}" opacity="0.26"/>'
    )
    return "".join(parts)


def _draw_cloud_piercing_trails(
    proj: _VahanaProj,
    wt_l: Tuple[float, float, float],
    wt_r: Tuple[float, float, float],
    tail_pt: Tuple[float, float, float],
    phase: float,
    intensity: float = 1.0,
    warm_gold: bool = True,
) -> str:
    """
    Draws curved orbital banking wingtip slipstream ribbons (tapered warm-gold &
    butter-cream ribbons + curled vortex wisps + cloud-break mist) streaming along
    the curved flight path behind aerial Vahanas & Pushpaka Vimana.
    """
    parts: List[str] = []
    ph = _safe_float(phase, 0.5) % 1.0
    inten = _safe_float(intensity, 1.0, 0.3, 1.8)
    bn = _safe_float(proj.bank_deg / 20.0, 0.0, -1.5, 1.5)
    # Orbital turn curvature pulls trailing slipstreams gracefully into the turn arc
    arc_pull = 42.0 * bn

    for side, (wx, wy, wz) in ((-1, wt_l), (1, wt_r)):
        w_curl = 9.0 * math.sin(ph * math.tau + side * 0.65)
        w_curl2 = 13.0 * math.cos(ph * math.tau - side * 0.85)
        # Curved orbital path points trailing from each banked wingtip
        p0 = proj.pt(wx + 4.0, wy, wz)
        p1 = proj.pt(wx - 62.0 * inten, wy + side * (10.0 + w_curl * 0.5) - arc_pull * 0.32, wz - 5.0)
        p2 = proj.pt(wx - 134.0 * inten, wy + side * (18.0 + w_curl2 * 0.45) - arc_pull * 0.86, wz - 13.0)
        p3 = proj.pt(wx - 196.0 * inten, wy + side * (12.0 - w_curl * 0.45) - arc_pull * 1.48, wz - 20.0)

        # Tapered filled slipstream ribbon (broad near wingtip wake, tapering to a point)
        rw = 5.4 * inten
        p0_u = (p0[0], p0[1] - rw * 0.55)
        p0_d = (p0[0], p0[1] + rw * 0.55)
        p1_u = (p1[0], p1[1] - rw * 1.05)
        p1_d = (p1[0], p1[1] + rw * 1.05)
        p2_u = (p2[0], p2[1] - rw * 0.58)
        p2_d = (p2[0], p2[1] + rw * 0.58)
        if warm_gold:
            parts.append(
                f'<path d="M {_fmt(p0_u[0])},{_fmt(p0_u[1])} C {_fmt(p1_u[0])},{_fmt(p1_u[1])} '
                f'{_fmt(p2_u[0])},{_fmt(p2_u[1])} {_fmt(p3[0])},{_fmt(p3[1])} '
                f'C {_fmt(p2_d[0])},{_fmt(p2_d[1])} {_fmt(p1_d[0])},{_fmt(p1_d[1])} '
                f'{_fmt(p0_d[0])},{_fmt(p0_d[1])} Z" '
                f'fill="{GOLD_BRIGHT}" opacity="0.38"/>'
            )
            parts.append(
                f'<path d="M {_fmt(p0[0])},{_fmt(p0[1])} C {_fmt(p1[0])},{_fmt(p1[1])} '
                f'{_fmt(p2[0])},{_fmt(p2[1])} {_fmt(p3[0])},{_fmt(p3[1])}" '
                f'fill="none" stroke="{SAFFRON}" stroke-width="{_fmt(2.5 * inten)}" '
                f'stroke-linecap="round" opacity="0.56" stroke-dasharray="48 16" '
                f'stroke-dashoffset="{_fmt(-ph * 128.0)}"/>'
            )
        # Crisp butter-cream aerodynamic core ribbon
        parts.append(
            f'<path d="M {_fmt(p0[0])},{_fmt(p0[1])} C {_fmt(p1[0])},{_fmt(p1[1])} '
            f'{_fmt(p2[0])},{_fmt(p2[1])} {_fmt(p3[0])},{_fmt(p3[1])}" '
            f'fill="none" stroke="{CREAM}" stroke-width="{_fmt(2.4 * inten)}" '
            f'stroke-linecap="round" opacity="0.80"/>'
        )
        # Secondary cloud-break mist ribbon + curled wingtip vortex tail
        q0 = proj.pt(wx - 18.0, wy - side * 12.0, wz - 3.0)
        q1 = proj.pt(wx - 84.0 * inten, wy - side * (4.0 - w_curl * 0.4) - arc_pull * 0.45, wz - 9.0)
        q2 = proj.pt(wx - 154.0 * inten, wy + side * (10.0 + w_curl2 * 0.4) - arc_pull * 1.12, wz - 16.0)
        parts.append(
            f'<path d="M {_fmt(q0[0])},{_fmt(q0[1])} Q {_fmt(q1[0])},{_fmt(q1[1])} {_fmt(q2[0])},{_fmt(q2[1])}" '
            f'fill="none" stroke="{CLOUD_CREST}" stroke-width="{_fmt(3.0 * inten)}" '
            f'stroke-linecap="round" opacity="0.44" stroke-dasharray="30 14" '
            f'stroke-dashoffset="{_fmt(-ph * 88.0)}"/>'
        )
        # Curled warm-amber vortex tip puff at orbital trail end
        vrx, vry = proj.ellipse_radii(10.0 * inten, 6.5 * inten, wz - 18.0)
        parts.append(
            f'<ellipse cx="{_fmt(p3[0])}" cy="{_fmt(p3[1])}" rx="{_fmt(vrx)}" ry="{_fmt(max(vry, 3.2))}" '
            f'fill="{CLOUD_AMBER_MIST}" opacity="0.28"/>'
        )

    # Central orbital tail slipstream shimmer
    tx, ty, tz = tail_pt
    t0 = proj.pt(tx, ty, tz)
    t1 = proj.pt(tx - 64.0 * inten, ty + 7.0 * math.sin(ph * math.tau) - arc_pull * 0.38, tz - 5.0)
    t2 = proj.pt(tx - 134.0 * inten, ty - 5.0 * math.cos(ph * math.tau) - arc_pull * 0.96, tz - 12.0)
    parts.append(
        f'<path d="M {_fmt(t0[0])},{_fmt(t0[1])} Q {_fmt(t1[0])},{_fmt(t1[1])} {_fmt(t2[0])},{_fmt(t2[1])}" '
        f'fill="none" stroke="{GOLD_BRIGHT if warm_gold else CREAM}" stroke-width="{_fmt(2.3 * inten)}" '
        f'stroke-linecap="round" opacity="0.48" stroke-dasharray="28 14" '
        f'stroke-dashoffset="{_fmt(-ph * 84.0)}"/>'
    )
    return "".join(parts)


def _draw_quadruped_dust_wake(
    proj: _VahanaProj,
    contact_pts: List[Tuple[float, float, float]],
    phase: float,
    scale_r: float = 1.0,
    seismic_rings: bool = False,
) -> str:
    """
    Renders grounded warm-ochre contact dust wakes & subtle sweeping hoof/paw dust
    ribbons strictly capped at opacity <= 0.36 so hooves, paws, fetlocks, and regal
    crimson-gold jhul saddle-cloths stay razor-sharp.
    """
    parts: List[str] = []
    ph = _safe_float(phase, 0.5) % 1.0
    sr = _safe_float(scale_r, 1.0, 0.5, 1.8)

    # Optional soft concentric seismic rings for heavy Airavata charge (strictly <= 0.34)
    if seismic_rings:
        sc = proj.pt_nobank(0.0, 12.0, 0.0)
        for k in range(2):
            rt = (ph + k * 0.5) % 1.0
            rrx, rry = proj.ellipse_radii((92.0 + 72.0 * rt) * sr, (54.0 + 40.0 * rt) * sr, 0.0)
            rop = min(0.34, max(0.0, 0.34 * (1.0 - rt)))
            parts.append(
                f'<ellipse cx="{_fmt(sc[0])}" cy="{_fmt(sc[1])}" rx="{_fmt(rrx)}" ry="{_fmt(rry)}" '
                f'fill="none" stroke="{DUST_SHADE}" stroke-width="{_fmt(3.8 - 1.8 * rt)}" opacity="{_fmt(rop)}"/>'
            )

    # Sweeping warm-ochre contact dust wake ribbons & soft ground puffs (strictly <= 0.36)
    for hx3, hy3, beat_off in contact_pts:
        dt = (ph + beat_off) % 1.0
        if dt < 0.72:
            u = dt / 0.72
            op_puff = min(0.35, max(0.0, 0.35 * (1.0 - u * 0.88)))
            op_rib = min(0.34, max(0.0, 0.34 * (1.0 - u * 0.85)))
            p_start = proj.pt_nobank(hx3 - 6.0 * u, hy3, 1.5)
            p_mid = proj.pt_nobank(hx3 - (36.0 + 30.0 * u) * sr, hy3 + (7.0 if hy3 >= 0 else -7.0) * u, 2.0)
            p_end = proj.pt_nobank(hx3 - (72.0 + 46.0 * u) * sr, hy3 + (14.0 if hy3 >= 0 else -14.0) * u, 3.0)
            # Soft warm-ochre trailing dust wake ribbon (capped <= 0.34)
            parts.append(
                f'<path d="M {_fmt(p_start[0])},{_fmt(p_start[1])} Q {_fmt(p_mid[0])},{_fmt(p_mid[1])} {_fmt(p_end[0])},{_fmt(p_end[1])}" '
                f'fill="none" stroke="{OCHRE_DARK}" stroke-width="{_fmt((9.5 - 4.0 * u) * sr)}" '
                f'stroke-linecap="round" opacity="{_fmt(op_rib)}"/>'
            )
            # Billowing warm-ochre ground contact puffs (no dark stroke; strictly <= 0.35)
            prx = (14.0 + 22.0 * u) * sr
            pry = (9.5 + 15.0 * u) * sr * proj.sin_p
            parts.append(
                f'<ellipse cx="{_fmt(p_mid[0])}" cy="{_fmt(p_mid[1])}" rx="{_fmt(prx)}" ry="{_fmt(max(pry, 5.0))}" '
                f'fill="{OCHRE}" opacity="{_fmt(op_puff)}"/>'
            )
            parts.append(
                f'<ellipse cx="{_fmt(p_end[0])}" cy="{_fmt(p_end[1])}" rx="{_fmt(prx * 0.78)}" ry="{_fmt(max(pry * 0.78, 4.0))}" '
                f'fill="{DUST_SHADE}" opacity="{_fmt(op_puff * 0.88)}"/>'
            )

    return "".join(parts)


def _draw_mounted_rider(
    rider: str,
    proj: _VahanaProj,
    rx3: float,
    ry3: float,
    rz3: float,
    phase: float,
    tag: str,
    scale_mod: float = 1.0,
) -> str:
    """
    Draws a foreshortened 40°-60° mounted deity strictly perspective-locked in 3D
    on the Vahana's saddle/howdah/vimana dais so riders never float or detach during
    swoops or banking rolls. Supports dual 'rama_sita' seating for Pushpaka Vimana.
    """
    if rider == "rama_sita":
        # Render Rama (left/far side) and Sita (right/near side) seated side-by-side
        # strictly perspective-locked on the Pushpaka Vimana velvet dais!
        s_pair = scale_mod * 0.86
        r_svg = _draw_mounted_rider("rama", proj, rx3 + 10.0, ry3 - 21.0 * scale_mod, rz3, phase, tag, scale_mod=s_pair)
        s_svg = _draw_mounted_rider("sita", proj, rx3 - 8.0, ry3 + 21.0 * scale_mod, rz3, phase, tag, scale_mod=s_pair)
        return f'<g class="birdseye-rider-rama-sita">{r_svg}{s_svg}</g>'

    pal = RIDER_PALETTES.get(rider, RIDER_PALETTES["vishnu"])
    s = scale_mod
    # Lock directly to mount's 3D saddle rz3 (tiny breathing micro-settle only, never floats)
    bob = 0.7 * math.sin(phase * math.tau)
    lean = 5.5 * proj.t_steep

    parts: List[str] = []

    # 0. Grounded 3D saddle contact shadow directly beneath seated rider
    cs_x, cs_y = proj.pt(rx3, ry3, rz3 + 1.0 * s)
    cs_rx, cs_ry = proj.ellipse_radii(24.0 * s, 26.0 * s, rz3 + 1.0 * s)
    parts.append(
        f'<ellipse cx="{_fmt(cs_x)}" cy="{_fmt(cs_y)}" rx="{_fmt(cs_rx)}" ry="{_fmt(cs_ry)}" '
        f'fill="{SHADOW_UMBER}" opacity="0.34"/>'
    )

    # 1. Perspective-tilted divine halo behind crown
    hx, hy = proj.pt(rx3 - 10.0 * s, ry3, rz3 + 56.0 * s + bob)
    hrx, hry = proj.ellipse_radii(30.0 * s, 26.0 * s, rz3 + 56.0 * s)
    hry = max(hry, 18.0 * s * (1.0 - 0.15 * proj.t_steep))
    parts.append(
        f'<ellipse cx="{_fmt(hx)}" cy="{_fmt(hy)}" rx="{_fmt(hrx)}" ry="{_fmt(hry)}" '
        f'fill="url(#{tag}_rhalo)" stroke="{GOLD_DEEP}" stroke-width="1.8" opacity="0.88"/>'
    )
    # Subtle sun-ray ticks on halo
    for k in range(8):
        ang = math.radians(k * 45.0 + phase * 30.0)
        x1 = hx + math.cos(ang) * (hrx * 0.78)
        y1 = hy + math.sin(ang) * (hry * 0.78)
        x2 = hx + math.cos(ang) * (hrx * 1.08)
        y2 = hy + math.sin(ang) * (hry * 1.08)
        parts.append(
            f'<line x1="{_fmt(x1)}" y1="{_fmt(y1)}" x2="{_fmt(x2)}" y2="{_fmt(y2)}" '
            f'stroke="{GOLD_BRIGHT}" stroke-width="1.8" stroke-linecap="round" opacity="0.72"/>'
        )

    # 2. Flowing trailing scarf / uttariya / sari pallu projected strictly in 3D
    wave1 = 8.0 * math.sin(phase * math.tau)
    wave2 = 11.0 * math.sin(phase * math.tau - 1.1)
    p_sh_l = proj.pt(rx3 - 4.0 * s, ry3 - 17.0 * s, rz3 + 30.0 * s + bob)
    p_sh_l2 = proj.pt(rx3 - 6.0 * s, ry3 - 11.0 * s, rz3 + 28.0 * s + bob)
    p_m1 = proj.pt(rx3 - 42.0 * s, ry3 - 22.0 * s + wave1, rz3 + 25.0 * s)
    p_m1b = proj.pt(rx3 - 42.0 * s, ry3 - 13.0 * s + wave1, rz3 + 23.0 * s)
    p_e1 = proj.pt(rx3 - 76.0 * s, ry3 - 15.0 * s + wave2, rz3 + 21.0 * s)
    p_e1b = proj.pt(rx3 - 80.0 * s, ry3 - 7.0 * s + wave2, rz3 + 19.0 * s)
    parts.append(
        f'<path d="M {_fmt(p_sh_l[0])},{_fmt(p_sh_l[1])} '
        f'Q {_fmt(p_m1[0])},{_fmt(p_m1[1])} {_fmt(p_e1[0])},{_fmt(p_e1[1])} '
        f'L {_fmt(p_e1b[0])},{_fmt(p_e1b[1])} '
        f'Q {_fmt(p_m1b[0])},{_fmt(p_m1b[1])} {_fmt(p_sh_l2[0])},{_fmt(p_sh_l2[1])} Z" '
        f'fill="{pal["drape"]}" stroke="{INK}" stroke-width="2.0" stroke-linejoin="round"/>'
    )
    p_sh_r = proj.pt(rx3 - 4.0 * s, ry3 + 17.0 * s, rz3 + 30.0 * s + bob)
    p_sh_r2 = proj.pt(rx3 - 6.0 * s, ry3 + 11.0 * s, rz3 + 28.0 * s + bob)
    p_m2 = proj.pt(rx3 - 42.0 * s, ry3 + 22.0 * s - wave1, rz3 + 25.0 * s)
    p_m2b = proj.pt(rx3 - 42.0 * s, ry3 + 13.0 * s - wave1, rz3 + 23.0 * s)
    p_e2 = proj.pt(rx3 - 74.0 * s, ry3 + 17.0 * s - wave2, rz3 + 21.0 * s)
    p_e2b = proj.pt(rx3 - 78.0 * s, ry3 + 9.0 * s - wave2, rz3 + 19.0 * s)
    parts.append(
        f'<path d="M {_fmt(p_sh_r[0])},{_fmt(p_sh_r[1])} '
        f'Q {_fmt(p_m2[0])},{_fmt(p_m2[1])} {_fmt(p_e2[0])},{_fmt(p_e2[1])} '
        f'L {_fmt(p_e2b[0])},{_fmt(p_e2b[1])} '
        f'Q {_fmt(p_m2b[0])},{_fmt(p_m2b[1])} {_fmt(p_sh_r2[0])},{_fmt(p_sh_r2[1])} Z" '
        f'fill="{pal["drape"]}" stroke="{INK}" stroke-width="2.0" stroke-linejoin="round"/>'
    )

    # 3. Perspective-locked seated thighs / lower garment hugging the saddle pad
    for side in (-1, 1):
        kn = proj.pt(rx3 + 12.0 * s, ry3 + side * 16.0 * s, rz3 + 4.0 * s)
        krx, kry = proj.ellipse_radii(13.0 * s, 9.0 * s, rz3 + 4.0 * s)
        parts.append(
            f'<ellipse cx="{_fmt(kn[0])}" cy="{_fmt(kn[1])}" rx="{_fmt(krx)}" ry="{_fmt(max(kry, 6.0 * s))}" '
            f'fill="{pal["garment_shade"]}" stroke="{INK}" stroke-width="2.0"/>'
        )
    lx, ly = proj.pt(rx3 + 3.0 * s, ry3, rz3 + 7.0 * s + bob * 0.3)
    lrx, lry = proj.ellipse_radii(23.0 * s, 25.0 * s, rz3 + 7.0 * s)
    parts.append(
        f'<ellipse cx="{_fmt(lx)}" cy="{_fmt(ly)}" rx="{_fmt(lrx)}" ry="{_fmt(lry)}" '
        f'fill="{pal["garment"]}" stroke="{INK}" stroke-width="2.3"/>'
    )
    parts.append(
        f'<ellipse cx="{_fmt(lx - 3 * proj.facing)}" cy="{_fmt(ly + 2)}" '
        f'rx="{_fmt(lrx * 0.72)}" ry="{_fmt(lry * 0.68)}" '
        f'fill="{pal["garment_shade"]}" opacity="0.45"/>'
    )

    # 4. Foreshortened torso & broad shoulders
    tx, ty = proj.pt(rx3 + lean * 0.3, ry3, rz3 + 28.0 * s + bob)
    trx, try_ = proj.ellipse_radii(18.0 * s, 24.0 * s, rz3 + 28.0 * s)
    # At 40° torso has more vertical presence; at 60° shoulders widen across top
    torso_fill = pal["garment"] if rider in ("durga", "saraswati", "lakshmi", "sita") else pal["skin"]
    parts.append(
        f'<ellipse cx="{_fmt(tx)}" cy="{_fmt(ty)}" rx="{_fmt(trx)}" ry="{_fmt(max(try_, 14.0 * s))}" '
        f'fill="{torso_fill}" stroke="{INK}" stroke-width="2.3"/>'
    )
    # Golden sacred necklace / hara arc
    parts.append(
        f'<path d="M {_fmt(tx - trx * 0.45)},{_fmt(ty + 4 * s)} '
        f'Q {_fmt(tx + trx * 0.25 * proj.facing)},{_fmt(ty + 11 * s)} {_fmt(tx + trx * 0.55)},{_fmt(ty + 2 * s)}" '
        f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.6" stroke-linecap="round"/>'
    )

    # 5. Arms & Iconic Mounted Weapon (foreshortened)
    w_swing = 6.0 * math.sin(phase * math.tau + 0.5)
    # Far arm (reins / mudra)
    fa0 = proj.pt(rx3 + 4.0 * s, ry3 - 19.0 * s, rz3 + 31.0 * s + bob)
    fa1 = proj.pt(rx3 + 28.0 * s, ry3 - 22.0 * s, rz3 + 24.0 * s + bob)
    parts.append(
        f'<path d="M {_fmt(fa0[0])},{_fmt(fa0[1])} Q {_fmt((fa0[0]+fa1[0])*0.5)},{_fmt((fa0[1]+fa1[1])*0.5 - 4)} '
        f'{_fmt(fa1[0])},{_fmt(fa1[1])}" fill="none" stroke="{INK}" stroke-width="{_fmt(11.0 * s)}" stroke-linecap="round"/>'
    )
    parts.append(
        f'<path d="M {_fmt(fa0[0])},{_fmt(fa0[1])} Q {_fmt((fa0[0]+fa1[0])*0.5)},{_fmt((fa0[1]+fa1[1])*0.5 - 4)} '
        f'{_fmt(fa1[0])},{_fmt(fa1[1])}" fill="none" stroke="{pal["skin"]}" stroke-width="{_fmt(7.2 * s)}" stroke-linecap="round"/>'
    )

    # Near arm (raised with divine weapon)
    na0 = proj.pt(rx3 + 4.0 * s, ry3 + 20.0 * s, rz3 + 32.0 * s + bob)
    na1 = proj.pt(rx3 + 18.0 * s, ry3 + 34.0 * s, rz3 + 46.0 * s + bob + w_swing * 0.4)
    parts.append(
        f'<path d="M {_fmt(na0[0])},{_fmt(na0[1])} Q {_fmt((na0[0]+na1[0])*0.5)},{_fmt((na0[1]+na1[1])*0.5 + 3)} '
        f'{_fmt(na1[0])},{_fmt(na1[1])}" fill="none" stroke="{INK}" stroke-width="{_fmt(11.0 * s)}" stroke-linecap="round"/>'
    )
    parts.append(
        f'<path d="M {_fmt(na0[0])},{_fmt(na0[1])} Q {_fmt((na0[0]+na1[0])*0.5)},{_fmt((na0[1]+na1[1])*0.5 + 3)} '
        f'{_fmt(na1[0])},{_fmt(na1[1])}" fill="none" stroke="{pal["skin"]}" stroke-width="{_fmt(7.2 * s)}" stroke-linecap="round"/>'
    )

    # Weapon icon at hand na1
    wtype = pal["weapon"]
    wx, wy = na1
    if wtype == "chakra":
        # Sudarshana Chakra spinning golden disc
        cr = 15.0 * s
        parts.append(
            f'<circle cx="{_fmt(wx)}" cy="{_fmt(wy)}" r="{_fmt(cr)}" '
            f'fill="{GOLD_BRIGHT}" stroke="{CRIMSON}" stroke-width="2.4"/>'
        )
        for k in range(8):
            ang = math.radians(k * 45.0 + phase * 180.0)
            parts.append(
                f'<line x1="{_fmt(wx + math.cos(ang)*cr*0.4)}" y1="{_fmt(wy + math.sin(ang)*cr*0.4)}" '
                f'x2="{_fmt(wx + math.cos(ang)*cr*1.15)}" y2="{_fmt(wy + math.sin(ang)*cr*1.15)}" '
                f'stroke="{SAFFRON}" stroke-width="2.2" stroke-linecap="round"/>'
            )
        parts.append(f'<circle cx="{_fmt(wx)}" cy="{_fmt(wy)}" r="{_fmt(cr*0.32)}" fill="{IVORY}" stroke="{INK}" stroke-width="1.6"/>')
    elif wtype == "trishula":
        # Golden-shafted Trishula angled forward-upward
        p_bot = proj.pt(rx3 - 14.0 * s, ry3 + 28.0 * s, rz3 + 16.0 * s + bob)
        p_top = proj.pt(rx3 + 46.0 * s, ry3 + 40.0 * s, rz3 + 72.0 * s + bob + w_swing * 0.5)
        parts.append(
            f'<line x1="{_fmt(p_bot[0])}" y1="{_fmt(p_bot[1])}" x2="{_fmt(p_top[0])}" y2="{_fmt(p_top[1])}" '
            f'stroke="{INK}" stroke-width="5.2" stroke-linecap="round"/>'
        )
        parts.append(
            f'<line x1="{_fmt(p_bot[0])}" y1="{_fmt(p_bot[1])}" x2="{_fmt(p_top[0])}" y2="{_fmt(p_top[1])}" '
            f'stroke="{GOLD}" stroke-width="2.8" stroke-linecap="round"/>'
        )
        # 3 prongs
        dx, dy = p_top[0] - p_bot[0], p_top[1] - p_bot[1]
        ang = math.atan2(dy, dx)
        px, py = -math.sin(ang), math.cos(ang)
        pr_len = 16.0 * s
        pr_w = 10.0 * s
        tip_c = (p_top[0] + math.cos(ang) * pr_len, p_top[1] + math.sin(ang) * pr_len)
        tip_l = (p_top[0] + math.cos(ang) * (pr_len * 0.85) + px * pr_w, p_top[1] + math.sin(ang) * (pr_len * 0.85) + py * pr_w)
        tip_r = (p_top[0] + math.cos(ang) * (pr_len * 0.85) - px * pr_w, p_top[1] + math.sin(ang) * (pr_len * 0.85) - py * pr_w)
        parts.append(
            f'<path d="M {_fmt(tip_l[0])},{_fmt(tip_l[1])} Q {_fmt(p_top[0] + px*pr_w*0.9)},{_fmt(p_top[1] + py*pr_w*0.9)} '
            f'{_fmt(p_top[0])},{_fmt(p_top[1])} Q {_fmt(p_top[0] - px*pr_w*0.9)},{_fmt(p_top[1] - py*pr_w*0.9)} '
            f'{_fmt(tip_r[0])},{_fmt(tip_r[1])} M {_fmt(p_top[0])},{_fmt(p_top[1])} L {_fmt(tip_c[0])},{_fmt(tip_c[1])}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="3.0" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    elif wtype == "vajra":
        # Golden double-pronged Vajra thunderbolt
        vlen = 18.0 * s
        parts.append(
            f'<path d="M {_fmt(wx - vlen)},{_fmt(wy - 6*s)} L {_fmt(wx)},{_fmt(wy)} L {_fmt(wx + vlen)},{_fmt(wy + 6*s)} '
            f'M {_fmt(wx - vlen*0.8)},{_fmt(wy + 7*s)} L {_fmt(wx)},{_fmt(wy)} L {_fmt(wx + vlen*0.8)},{_fmt(wy - 7*s)}" '
            f'fill="none" stroke="{INK}" stroke-width="4.4" stroke-linecap="round"/>'
        )
        parts.append(
            f'<path d="M {_fmt(wx - vlen)},{_fmt(wy - 6*s)} L {_fmt(wx)},{_fmt(wy)} L {_fmt(wx + vlen)},{_fmt(wy + 6*s)} '
            f'M {_fmt(wx - vlen*0.8)},{_fmt(wy + 7*s)} L {_fmt(wx)},{_fmt(wy)} L {_fmt(wx + vlen*0.8)},{_fmt(wy - 7*s)}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.4" stroke-linecap="round"/>'
        )
        parts.append(f'<circle cx="{_fmt(wx)}" cy="{_fmt(wy)}" r="{_fmt(4.5*s)}" fill="{SAFFRON}" stroke="{INK}" stroke-width="1.6"/>')
    elif wtype == "vel":
        # Kartikeya's golden Vel leaf-spear
        p_bot = proj.pt(rx3 - 18.0 * s, ry3 + 26.0 * s, rz3 + 18.0 * s + bob)
        p_top = proj.pt(rx3 + 52.0 * s, ry3 + 38.0 * s, rz3 + 68.0 * s + bob + w_swing * 0.4)
        parts.append(
            f'<line x1="{_fmt(p_bot[0])}" y1="{_fmt(p_bot[1])}" x2="{_fmt(p_top[0])}" y2="{_fmt(p_top[1])}" '
            f'stroke="{INK}" stroke-width="4.8" stroke-linecap="round"/>'
        )
        parts.append(
            f'<line x1="{_fmt(p_bot[0])}" y1="{_fmt(p_bot[1])}" x2="{_fmt(p_top[0])}" y2="{_fmt(p_top[1])}" '
            f'stroke="{GOLD}" stroke-width="2.4" stroke-linecap="round"/>'
        )
        dx, dy = p_top[0] - p_bot[0], p_top[1] - p_bot[1]
        ang = math.atan2(dy, dx)
        px, py = -math.sin(ang), math.cos(ang)
        tip = (p_top[0] + math.cos(ang) * 20.0 * s, p_top[1] + math.sin(ang) * 20.0 * s)
        ml = (p_top[0] + math.cos(ang) * 7.0 * s + px * 7.5 * s, p_top[1] + math.sin(ang) * 7.0 * s + py * 7.5 * s)
        mr = (p_top[0] + math.cos(ang) * 7.0 * s - px * 7.5 * s, p_top[1] + math.sin(ang) * 7.0 * s - py * 7.5 * s)
        parts.append(
            f'<polygon points="{_poly_pts([p_top, ml, tip, mr])}" '
            f'fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="2.0" stroke-linejoin="round"/>'
        )
    elif wtype == "veena":
        # Saraswati's sandalwood Veena held across lap
        v1 = proj.pt(rx3 + 22.0 * s, ry3 - 26.0 * s, rz3 + 22.0 * s + bob)
        v2 = proj.pt(rx3 + 12.0 * s, ry3 + 32.0 * s, rz3 + 34.0 * s + bob)
        parts.append(
            f'<line x1="{_fmt(v1[0])}" y1="{_fmt(v1[1])}" x2="{_fmt(v2[0])}" y2="{_fmt(v2[1])}" '
            f'stroke="{INK}" stroke-width="6.4" stroke-linecap="round"/>'
        )
        parts.append(
            f'<line x1="{_fmt(v1[0])}" y1="{_fmt(v1[1])}" x2="{_fmt(v2[0])}" y2="{_fmt(v2[1])}" '
            f'stroke="{OCHRE_DARK}" stroke-width="3.6" stroke-linecap="round"/>'
        )
        parts.append(f'<circle cx="{_fmt(v1[0])}" cy="{_fmt(v1[1])}" r="{_fmt(11.0*s)}" fill="{TERRACOTTA}" stroke="{INK}" stroke-width="2.0"/>')
        parts.append(f'<circle cx="{_fmt(v2[0])}" cy="{_fmt(v2[1])}" r="{_fmt(7.5*s)}" fill="{GOLD}" stroke="{INK}" stroke-width="1.8"/>')
    elif wtype == "modak":
        # Golden bowl with peaked ivory-cream modak sweet
        parts.append(f'<ellipse cx="{_fmt(wx)}" cy="{_fmt(wy + 2.5*s)}" rx="{_fmt(10.5*s)}" ry="{_fmt(6.5*s)}" fill="{GOLD}" stroke="{INK}" stroke-width="1.8"/>')
        parts.append(
            f'<path d="M {_fmt(wx - 6.5*s)},{_fmt(wy + 1.5*s)} Q {_fmt(wx)},{_fmt(wy - 12.0*s)} {_fmt(wx + 6.5*s)},{_fmt(wy + 1.5*s)} Z" '
            f'fill="{CREAM}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
        )
    elif wtype == "kalasha":
        # Sacred golden water kalasha pot with coconut & mango leaves
        parts.append(f'<circle cx="{_fmt(wx)}" cy="{_fmt(wy + 2.0*s)}" r="{_fmt(9.5*s)}" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.9"/>')
        parts.append(f'<ellipse cx="{_fmt(wx)}" cy="{_fmt(wy - 6.0*s)}" rx="{_fmt(6.0*s)}" ry="{_fmt(3.4*s)}" fill="{TERRACOTTA}" stroke="{INK}" stroke-width="1.6"/>')
        for side in (-1, 1):
            parts.append(
                f'<ellipse cx="{_fmt(wx + side*6.5*s)}" cy="{_fmt(wy - 4.5*s)}" rx="{_fmt(4.2*s)}" ry="{_fmt(2.2*s)}" '
                f'fill="{LOTUS_PAD}" stroke="{INK}" stroke-width="1.2"/>'
            )
    elif wtype == "pasha":
        # Varuna's golden braided pasha noose
        parts.append(
            f'<ellipse cx="{_fmt(wx + 6*s*proj.facing)}" cy="{_fmt(wy)}" rx="{_fmt(13.0*s)}" ry="{_fmt(8.5*s)}" '
            f'fill="none" stroke="{INK}" stroke-width="4.4"/>'
        )
        parts.append(
            f'<ellipse cx="{_fmt(wx + 6*s*proj.facing)}" cy="{_fmt(wy)}" rx="{_fmt(13.0*s)}" ry="{_fmt(8.5*s)}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.4"/>'
        )
    elif wtype == "lotus":
        # Lakshmi's blooming warm-rose sacred lotus
        for k in range(6):
            ang = math.radians(k * 60.0 + phase * 18.0)
            lx_p = wx + math.cos(ang) * 7.5 * s
            ly_p = wy + math.sin(ang) * 5.8 * s
            parts.append(
                f'<ellipse cx="{_fmt(lx_p)}" cy="{_fmt(ly_p)}" rx="{_fmt(5.8*s)}" ry="{_fmt(3.8*s)}" '
                f'fill="{LOTUS_PETAL if k % 2 == 0 else LOTUS_PETAL_LIGHT}" stroke="{INK}" stroke-width="1.4"/>'
            )
        parts.append(f'<circle cx="{_fmt(wx)}" cy="{_fmt(wy)}" r="{_fmt(3.8*s)}" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.3"/>')
    elif wtype == "sword":
        # Royal warrior's curved golden-hilted khanda sword
        p_bot = proj.pt(rx3 + 10.0 * s, ry3 + 28.0 * s, rz3 + 38.0 * s + bob)
        p_tip = proj.pt(rx3 + 58.0 * s, ry3 + 46.0 * s, rz3 + 68.0 * s + bob + w_swing * 0.5)
        parts.append(
            f'<line x1="{_fmt(p_bot[0])}" y1="{_fmt(p_bot[1])}" x2="{_fmt(p_tip[0])}" y2="{_fmt(p_tip[1])}" '
            f'stroke="{INK}" stroke-width="6.4" stroke-linecap="round"/>'
        )
        parts.append(
            f'<line x1="{_fmt(p_bot[0])}" y1="{_fmt(p_bot[1])}" x2="{_fmt(p_tip[0])}" y2="{_fmt(p_tip[1])}" '
            f'stroke="{IVORY}" stroke-width="3.4" stroke-linecap="round"/>'
        )
        parts.append(f'<circle cx="{_fmt(p_bot[0])}" cy="{_fmt(p_bot[1])}" r="{_fmt(5.0*s)}" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.6"/>')
    elif wtype == "bow":
        # Rama's arched golden Kodanda bow held upright-forward
        b_top = proj.pt(rx3 + 26.0 * s, ry3 - 10.0 * s, rz3 + 68.0 * s + bob)
        b_mid = proj.pt(rx3 + 40.0 * s, ry3 + 12.0 * s, rz3 + 42.0 * s + bob)
        b_bot = proj.pt(rx3 + 16.0 * s, ry3 + 28.0 * s, rz3 + 16.0 * s + bob)
        parts.append(
            f'<line x1="{_fmt(b_top[0])}" y1="{_fmt(b_top[1])}" x2="{_fmt(b_bot[0])}" y2="{_fmt(b_bot[1])}" '
            f'stroke="{CREAM}" stroke-width="1.6" opacity="0.86"/>'
        )
        parts.append(
            f'<path d="M {_fmt(b_top[0])},{_fmt(b_top[1])} Q {_fmt(b_mid[0])},{_fmt(b_mid[1])} {_fmt(b_bot[0])},{_fmt(b_bot[1])}" '
            f'fill="none" stroke="{INK}" stroke-width="5.2" stroke-linecap="round"/>'
        )
        parts.append(
            f'<path d="M {_fmt(b_top[0])},{_fmt(b_top[1])} Q {_fmt(b_mid[0])},{_fmt(b_mid[1])} {_fmt(b_bot[0])},{_fmt(b_bot[1])}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.8" stroke-linecap="round"/>'
        )

    # 6. Head & Foreshortened Crown / Jatamukuta
    head_x, head_y = proj.pt(rx3 + 4.0 * s + lean * 0.4, ry3, rz3 + 49.0 * s + bob)
    hr = 14.5 * s
    # Hair back
    parts.append(
        f'<ellipse cx="{_fmt(head_x - 3 * proj.facing)}" cy="{_fmt(head_y)}" '
        f'rx="{_fmt(hr * 1.05)}" ry="{_fmt(hr * 0.96)}" fill="{pal["hair"]}" stroke="{INK}" stroke-width="2.2"/>'
    )
    # Visible face crescent under crown rim (stronger at 40°, foreshortened at 60°)
    face_vis = 1.0 - 0.52 * proj.t_steep
    parts.append(
        f'<ellipse cx="{_fmt(head_x + 4.5 * s * proj.facing)}" cy="{_fmt(head_y + 4.0 * s * face_vis)}" '
        f'rx="{_fmt(hr * 0.82)}" ry="{_fmt(hr * 0.72 * face_vis + 4.0 * s)}" '
        f'fill="{pal["skin"]}" stroke="{INK}" stroke-width="2.0"/>'
    )
    # Special overhead Ganesha elephant ears, curved trunk & tusk
    if rider == "ganesha":
        for side in (-1, 1):
            ge = proj.pt(rx3 + 1.0 * s, ry3 + side * 19.0 * s, rz3 + 48.0 * s + bob)
            parts.append(
                f'<ellipse cx="{_fmt(ge[0])}" cy="{_fmt(ge[1])}" rx="{_fmt(8.5 * s)}" ry="{_fmt(6.4 * s)}" '
                f'fill="{pal["skin"]}" stroke="{INK}" stroke-width="1.9"/>'
            )
            parts.append(
                f'<ellipse cx="{_fmt(ge[0])}" cy="{_fmt(ge[1])}" rx="{_fmt(4.6 * s)}" ry="{_fmt(3.4 * s)}" '
                f'fill="{MUSHIKA_EAR_PINK}" opacity="0.78"/>'
            )
        gt0 = proj.pt(rx3 + 13.0 * s, ry3, rz3 + 45.0 * s + bob)
        gt1 = proj.pt(rx3 + 24.0 * s, ry3 + 5.0 * s, rz3 + 38.0 * s + bob)
        gt2 = proj.pt(rx3 + 22.0 * s, ry3 + 11.0 * s, rz3 + 41.0 * s + bob)
        parts.append(
            f'<path d="M {_fmt(gt0[0])},{_fmt(gt0[1])} Q {_fmt(gt1[0])},{_fmt(gt1[1])} {_fmt(gt2[0])},{_fmt(gt2[1])}" '
            f'fill="none" stroke="{INK}" stroke-width="{_fmt(7.6 * s)}" stroke-linecap="round"/>'
        )
        parts.append(
            f'<path d="M {_fmt(gt0[0])},{_fmt(gt0[1])} Q {_fmt(gt1[0])},{_fmt(gt1[1])} {_fmt(gt2[0])},{_fmt(gt2[1])}" '
            f'fill="none" stroke="{pal["skin"]}" stroke-width="{_fmt(4.6 * s)}" stroke-linecap="round"/>'
        )
        # Single iconic ivory tusk
        tk0 = proj.pt(rx3 + 14.0 * s, ry3 - 6.0 * s, rz3 + 43.0 * s + bob)
        tk1 = proj.pt(rx3 + 22.0 * s, ry3 - 10.0 * s, rz3 + 41.0 * s + bob)
        parts.append(
            f'<line x1="{_fmt(tk0[0])}" y1="{_fmt(tk0[1])}" x2="{_fmt(tk1[0])}" y2="{_fmt(tk1[1])}" '
            f'stroke="{IVORY}" stroke-width="{_fmt(3.0 * s)}" stroke-linecap="round"/>'
        )

    # Eyes & tilak visible at 40° (foreshortened cleanly at 60°)
    if face_vis > 0.42:
        ex = head_x + 7.5 * s * proj.facing
        ey = head_y + 5.0 * s * face_vis
        parts.append(f'<circle cx="{_fmt(ex)}" cy="{_fmt(ey - 3.0 * s)}" r="{_fmt(1.8 * s)}" fill="{INK}"/>')
        parts.append(f'<circle cx="{_fmt(ex)}" cy="{_fmt(ey + 3.0 * s)}" r="{_fmt(1.8 * s)}" fill="{INK}"/>')
        parts.append(f'<circle cx="{_fmt(ex - 2.0 * s * proj.facing)}" cy="{_fmt(ey)}" r="{_fmt(1.7 * s)}" fill="{CRIMSON}"/>')

    # Concentric Crown Top (Kirita-Mukuta or Shiva Jatamukuta)
    cx_c, cy_c = proj.pt(rx3 + 2.0 * s, ry3, rz3 + 60.0 * s + bob)
    crx, cry = proj.ellipse_radii(14.5 * s, 13.5 * s, rz3 + 60.0 * s)
    cry = max(cry, 8.5 * s)
    parts.append(
        f'<ellipse cx="{_fmt(cx_c)}" cy="{_fmt(cy_c)}" rx="{_fmt(crx)}" ry="{_fmt(cry)}" '
        f'fill="{pal["crown"]}" stroke="{INK}" stroke-width="2.2"/>'
    )
    # Crown upper tier ring
    cx_t, cy_t = proj.pt(rx3 + 1.0 * s, ry3, rz3 + 70.0 * s + bob)
    parts.append(
        f'<ellipse cx="{_fmt(cx_t)}" cy="{_fmt(cy_t)}" rx="{_fmt(crx * 0.62)}" ry="{_fmt(cry * 0.62)}" '
        f'fill="{GOLD_BRIGHT if rider != "shiva" else pal["crown"]}" stroke="{INK}" stroke-width="1.9"/>'
    )
    # Finial jewel or Shiva crescent moon
    if rider == "shiva":
        parts.append(
            f'<path d="M {_fmt(cx_t - 5*s)},{_fmt(cy_t - 2*s)} A {_fmt(6*s)},{_fmt(6*s)} 0 1,0 {_fmt(cx_t + 5*s)},{_fmt(cy_t - 2*s)} '
            f'A {_fmt(4.5*s)},{_fmt(4.5*s)} 0 1,1 {_fmt(cx_t - 5*s)},{_fmt(cy_t - 2*s)} Z" '
            f'fill="{CREAM}" stroke="{INK}" stroke-width="1.4"/>'
        )
    else:
        parts.append(
            f'<circle cx="{_fmt(cx_t)}" cy="{_fmt(cy_t - 2.0 * s)}" r="{_fmt(3.4 * s)}" '
            f'fill="{CRIMSON_LIGHT}" stroke="{INK}" stroke-width="1.5"/>'
        )

    return f'<g class="birdseye-rider-{rider}">' + "".join(parts) + "</g>"


# ---------------------------------------------------------------------------
# Vahana 1: GARUDA (Vishnu mounted) — Outstretched Wings, Multi-Joint Flap & Altitude Shadow
# ---------------------------------------------------------------------------

def _draw_garuda(
    proj: _VahanaProj,
    phase: float,
    action: str,
    altitude: float,
    rider: Optional[str],
    tag: str,
) -> str:
    parts: List[str] = []
    # Organic multi-joint flap kinematics: shoulder leads, elbow/wrist lags 0.13, primary tips lag 0.26
    flap_amp = 48.0 if action in ("swoop", "dive_strike") else (42.0 if action == "soar" else 30.0)
    sh_flap = math.sin(phase * math.tau)
    wr_flap = math.sin((phase - 0.13) * math.tau)
    tip_flap = math.sin((phase - 0.26) * math.tau)
    body_bob = -7.5 * sh_flap

    # 1. Sculpted two-tier altitude drop shadow cast onto the Swarga cloud sea below
    parts.append(
        _draw_cloud_sea_drop_shadow(
            proj,
            altitude=altitude,
            rx_base=106.0,
            ry_base=184.0,
            phase=phase,
            avian_silhouette=True,
        )
    )

    # 2. Curved orbital wingtip slipstream ribbons off banked wingtips & tail
    sp_l, sw_l, lz_l = proj.wing_bank_asym(-1)
    sp_r, sw_r, lz_r = proj.wing_bank_asym(1)
    z_tip_ref = 36.0 + body_bob + tip_flap * flap_amp * 0.96
    parts.append(
        _draw_cloud_piercing_trails(
            proj,
            wt_l=(-8.0 + sw_l, -204.0 * sp_l, z_tip_ref + lz_l),
            wt_r=(-8.0 + sw_r, 204.0 * sp_r, z_tip_ref + lz_r),
            tail_pt=(-112.0, 0.0, 24.0 + body_bob),
            phase=phase,
            intensity=1.22 if action in ("swoop", "dive_strike") else 0.98,
            warm_gold=True,
        )
    )

    # 3. Organic multi-joint curved avian wing renderer with asymmetric banking foreshortening
    def _wing(side: int) -> str:
        wp: List[str] = []
        sp_m, sw_x, lz_b = proj.wing_bank_asym(side)
        z0 = 36.0 + body_bob
        z_sh = z0 + sh_flap * flap_amp * 0.32
        z_el = z0 + (sh_flap * 0.45 + wr_flap * 0.55) * flap_amp * 0.64 + 6.0 + lz_b * 0.45
        z_wr = z0 + wr_flap * flap_amp * 0.84 + 9.0 + lz_b * 0.78
        z_tp = z0 + tip_flap * flap_amp * 1.12 + 4.0 + lz_b

        # Leading-edge skeletal joints (curved avian sweep + asymmetric bank foreshortening)
        j_root = proj.pt(26.0, side * 20.0, z_sh)
        j_elbow = proj.pt(44.0 + sw_x * 0.35, side * (82.0 * sp_m), z_el)
        j_wrist = proj.pt(32.0 + sw_x * 0.72, side * (144.0 * sp_m), z_wr)
        j_tip = proj.pt(-8.0 + sw_x, side * (206.0 * sp_m), z_tp)

        # Trailing-edge sculpted curve
        t_out = proj.pt(-44.0 + sw_x * 0.75, side * (158.0 * sp_m), z_tp - 6.0)
        t_mid = proj.pt(-56.0 + sw_x * 0.35, side * (94.0 * sp_m), z_el - 8.0)
        t_root = proj.pt(-44.0, side * 20.0, z_sh - 5.0)

        # 3a. 7 Lush curved primary flight feathers fanning outward from wingtip with primary tip lag
        for i in range(7):
            u = i / 6.0
            lag_i = math.sin((phase - 0.20 - 0.12 * (1.0 - u)) * math.tau)
            bx = 16.0 - 54.0 * u + sw_x * (1.0 - 0.35 * u)
            by = side * ((182.0 - 58.0 * u) * sp_m)
            bz = z_wr * (0.30 + 0.58 * u) + z_tp * (0.70 - 0.58 * u)
            flen = 54.0 - 16.0 * u
            fsplay = 46.0 * (1.0 - u * 0.68) * sp_m
            fx = bx - flen
            fy = by + side * fsplay
            fz = bz + lag_i * 11.0 * (1.0 - 0.42 * u) - 2.5
            p_b1 = proj.pt(bx + 9.0, by - side * 5.0, bz + 1.0)
            p_b2 = proj.pt(bx - 10.0, by - side * 7.0, bz - 1.5)
            p_c1 = proj.pt((bx + fx) * 0.5 + 11.0, (by + fy) * 0.5 + side * 8.0, (bz + fz) * 0.5 + 2.0)
            p_c2 = proj.pt((bx + fx) * 0.5 - 8.0, (by + fy) * 0.5 - side * 6.0, (bz + fz) * 0.5 - 1.0)
            p_tip = proj.pt(fx, fy, fz)
            fcol = GOLD_BRIGHT if i % 2 == 0 else OCHRE
            wp.append(
                f'<path d="M {_fmt(p_b1[0])},{_fmt(p_b1[1])} Q {_fmt(p_c1[0])},{_fmt(p_c1[1])} {_fmt(p_tip[0])},{_fmt(p_tip[1])} '
                f'Q {_fmt(p_c2[0])},{_fmt(p_c2[1])} {_fmt(p_b2[0])},{_fmt(p_b2[1])} Z" '
                f'fill="{fcol}" stroke="{INK}" stroke-width="1.9" stroke-linejoin="round"/>'
            )
            # Warm chestnut feather-tip shading accent + central rachis quill
            p_q = proj.pt(bx * 0.35 + fx * 0.65, by * 0.35 + fy * 0.65, bz * 0.35 + fz * 0.65)
            wp.append(
                f'<line x1="{_fmt(p_q[0])}" y1="{_fmt(p_q[1])}" x2="{_fmt(p_tip[0])}" y2="{_fmt(p_tip[1])}" '
                f'stroke="{GARUDA_FEATHER_TIP}" stroke-width="1.7" stroke-linecap="round" opacity="0.72"/>'
            )

        # 3b. Main curved golden-terracotta wing airfoil membrane
        wp.append(
            f'<path d="M {_fmt(j_root[0])},{_fmt(j_root[1])} '
            f'Q {_fmt(j_elbow[0])},{_fmt(j_elbow[1])} {_fmt(j_wrist[0])},{_fmt(j_wrist[1])} '
            f'Q {_fmt((j_wrist[0] + j_tip[0]) * 0.52)},{_fmt((j_wrist[1] + j_tip[1]) * 0.48)} {_fmt(j_tip[0])},{_fmt(j_tip[1])} '
            f'Q {_fmt(t_out[0])},{_fmt(t_out[1])} {_fmt(t_mid[0])},{_fmt(t_mid[1])} '
            f'Q {_fmt(t_root[0])},{_fmt(t_root[1])} {_fmt(t_root[0])},{_fmt(t_root[1])} Z" '
            f'fill="url(#{tag}_garuda_wing)" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
        )

        # 3c. Scalloped secondary flight feather arcs across mid-wing
        for k in range(5):
            u = k / 4.0
            sx0 = -10.0 - 18.0 * u
            sy0 = side * (36.0 + 92.0 * u)
            sz0 = z_sh * (1.0 - u) + z_wr * u
            sc_a = proj.pt(sx0 + 14.0, sy0 - side * 8.0, sz0 + 1.0)
            sc_m = proj.pt(sx0 - 14.0, sy0 + side * 4.0, sz0 - 2.0)
            sc_b = proj.pt(sx0 + 8.0, sy0 + side * 14.0, sz0)
            wp.append(
                f'<path d="M {_fmt(sc_a[0])},{_fmt(sc_a[1])} Q {_fmt(sc_m[0])},{_fmt(sc_m[1])} {_fmt(sc_b[0])},{_fmt(sc_b[1])}" '
                f'fill="none" stroke="{TERRACOTTA_DEEP}" stroke-width="2.1" stroke-linecap="round" opacity="0.62"/>'
            )

        # 3d. Terracotta-crimson upper covert shoulder band + sunlit butter-cream leading rim
        c1 = proj.pt(8.0, side * 34.0, z_sh + 2.5)
        c2 = proj.pt(14.0, side * 88.0, z_el + 2.5)
        c3 = proj.pt(4.0, side * 142.0, z_wr + 1.5)
        wp.append(
            f'<path d="M {_fmt(j_root[0])},{_fmt(j_root[1])} Q {_fmt(j_elbow[0])},{_fmt(j_elbow[1])} {_fmt(j_wrist[0])},{_fmt(j_wrist[1])} '
            f'Q {_fmt(c3[0])},{_fmt(c3[1])} {_fmt(c2[0])},{_fmt(c2[1])} '
            f'Q {_fmt(c1[0])},{_fmt(c1[1])} {_fmt(j_root[0])},{_fmt(j_root[1])} Z" '
            f'fill="{TERRACOTTA}" stroke="{INK}" stroke-width="2.1" stroke-linejoin="round"/>'
        )
        wp.append(
            f'<path d="M {_fmt(j_root[0])},{_fmt(j_root[1])} Q {_fmt(j_elbow[0])},{_fmt(j_elbow[1])} {_fmt(j_wrist[0])},{_fmt(j_wrist[1])}" '
            f'fill="none" stroke="{CREAM}" stroke-width="2.8" stroke-linecap="round" opacity="0.80"/>'
        )
        return "".join(wp)

    # Far wing first
    parts.append(_wing(-1))

    # 4. Broad 7-feather fanning tail with dynamic swoop spread & golden terminal trim
    z_tail = 27.0 + body_bob
    tail_spread = 48.0 + 10.0 * math.sin(phase * math.tau) + (8.0 if action in ("swoop", "dive_strike") else 0.0)
    for k in range(-3, 4):
        frac = k / 3.0
        t_len = 114.0 - abs(k) * 7.5
        p0 = proj.pt(-38.0, frac * 11.0, z_tail)
        p_l = proj.pt(-t_len * 0.72, frac * tail_spread * 0.75 - 7.5, z_tail - 2.0)
        p_tip = proj.pt(-t_len, frac * tail_spread, z_tail - 4.5)
        p_r = proj.pt(-t_len * 0.72, frac * tail_spread * 0.75 + 7.5, z_tail - 2.0)
        fc = TERRACOTTA if k % 2 == 0 else GOLD
        parts.append(
            f'<path d="M {_fmt(p0[0])},{_fmt(p0[1])} Q {_fmt(p_l[0])},{_fmt(p_l[1])} {_fmt(p_tip[0])},{_fmt(p_tip[1])} '
            f'Q {_fmt(p_r[0])},{_fmt(p_r[1])} {_fmt(p0[0])},{_fmt(p0[1])} Z" '
            f'fill="{fc}" stroke="{INK}" stroke-width="2.0" stroke-linejoin="round"/>'
        )
        # Golden feather tip band
        p_band = proj.pt(-t_len * 0.88, frac * tail_spread * 0.88, z_tail - 3.5)
        parts.append(f'<circle cx="{_fmt(p_band[0])}" cy="{_fmt(p_band[1])}" r="3.2" fill="{GOLD_BRIGHT}" opacity="0.85"/>')

    # 5. Muscular avian-divine torso, feathered neck ruff & ornate crimson-gold saddle
    bx, by = proj.pt(6.0, 0.0, 34.0 + body_bob)
    brx, bry = proj.ellipse_radii(56.0, 29.0, 34.0 + body_bob)
    parts.append(
        f'<ellipse cx="{_fmt(bx)}" cy="{_fmt(by)}" rx="{_fmt(brx)}" ry="{_fmt(bry)}" '
        f'fill="{GOLD}" stroke="{INK}" stroke-width="2.6"/>'
    )
    # Feathered ivory-cream shoulder/neck ruff
    rf = proj.pt(44.0, 0.0, 40.0 + body_bob)
    rfrx, rfry = proj.ellipse_radii(22.0, 24.0, 40.0 + body_bob)
    parts.append(
        f'<ellipse cx="{_fmt(rf[0])}" cy="{_fmt(rf[1])}" rx="{_fmt(rfrx)}" ry="{_fmt(rfry)}" '
        f'fill="{IVORY}" stroke="{INK}" stroke-width="2.2"/>'
    )
    # Ornate crimson-gold saddle pad (Vishnu sits strictly locked here)
    sx, sy = proj.pt(-4.0, 0.0, 38.0 + body_bob)
    srx, sry = proj.ellipse_radii(32.0, 24.0, 38.0 + body_bob)
    parts.append(
        f'<ellipse cx="{_fmt(sx)}" cy="{_fmt(sy)}" rx="{_fmt(srx)}" ry="{_fmt(sry)}" '
        f'fill="{CRIMSON}" stroke="{GOLD_BRIGHT}" stroke-width="2.6"/>'
    )

    # 6. Regal foreshortened Garuda head, swept golden crest plumes & aquiline curved beak
    hx, hy = proj.pt(66.0, 0.0, 46.0 + body_bob)
    hrx, hry = proj.ellipse_radii(23.0, 18.0, 46.0 + body_bob)
    parts.append(
        f'<ellipse cx="{_fmt(hx)}" cy="{_fmt(hy)}" rx="{_fmt(hrx)}" ry="{_fmt(max(hry, 13.5))}" '
        f'fill="{IVORY}" stroke="{INK}" stroke-width="2.4"/>'
    )
    # Swept-back golden eagle crest plumes
    for side in (-1, 1):
        cp0 = proj.pt(58.0, side * 8.0, 52.0 + body_bob)
        cp1 = proj.pt(36.0, side * 18.0, 56.0 + body_bob)
        cp2 = proj.pt(44.0, side * 10.0, 48.0 + body_bob)
        parts.append(
            f'<polygon points="{_poly_pts([cp0, cp1, cp2])}" '
            f'fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
        )
    # Curved aquiline golden beak
    b_l = proj.pt(78.0, -7.5, 44.0 + body_bob)
    b_r = proj.pt(78.0, 7.5, 44.0 + body_bob)
    b_tip = proj.pt(106.0, 0.0, 36.0 + body_bob)
    parts.append(
        f'<polygon points="{_poly_pts([b_l, b_tip, b_r])}" '
        f'fill="{SAFFRON}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
    )
    # Fierce eagle eyes with golden brow rim
    for side in (-1, 1):
        ex, ey = proj.pt(74.0, side * 9.5, 48.0 + body_bob)
        parts.append(f'<circle cx="{_fmt(ex)}" cy="{_fmt(ey)}" r="3.6" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.4"/>')
        parts.append(f'<circle cx="{_fmt(ex + 0.8 * proj.facing)}" cy="{_fmt(ey)}" r="1.9" fill="{INK}"/>')
    # Garuda royal crownlet
    cx_g, cy_g = proj.pt(58.0, 0.0, 56.0 + body_bob)
    parts.append(
        f'<ellipse cx="{_fmt(cx_g)}" cy="{_fmt(cy_g)}" rx="10.5" ry="7.8" '
        f'fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="2.0"/>'
    )
    parts.append(f'<circle cx="{_fmt(cx_g)}" cy="{_fmt(cy_g - 1.5)}" r="3.0" fill="{CRIMSON_LIGHT}"/>')

    # 7. Near wing
    parts.append(_wing(1))

    # 8. Perspective-locked Mounted Rider (Vishnu by default)
    if rider:
        parts.append(_draw_mounted_rider(rider, proj, -4.0, 0.0, 38.0 + body_bob, phase, tag, scale_mod=0.92))

    return "".join(parts)


# ---------------------------------------------------------------------------
# Vahana 2: SIMHA (Durga mounted) — Spine-Undulating Pounce, Radial Mane & Crimson Jhul
# ---------------------------------------------------------------------------

def _draw_simha(
    proj: _VahanaProj,
    phase: float,
    action: str,
    altitude: float,
    rider: Optional[str],
    tag: str,
) -> str:
    parts: List[str] = []
    # Rhythmic spine-flex gallop/pounce cycle (compression/extension + lateral S-wave)
    stride = math.sin(phase * math.tau)
    stride_cos = math.cos(phase * math.tau)
    ear_lag = math.sin((phase - 0.14) * math.tau)
    leap_z = max(0.0, stride) * (24.0 if action == "pounce" else 15.0)
    spine_stretch = 1.0 + 0.15 * stride
    arch_z = 6.5 * math.sin((phase - 0.10) * math.tau)
    y_hind = 8.5 * stride_cos
    y_mid = -4.5 * stride_cos
    y_head = 6.0 * math.sin((phase + 0.15) * math.tau)

    # 1. Grounded warm-plum shadow
    sh_c = proj.pt_nobank(0.0, 12.0 + y_mid * 0.35, 0.0)
    sh_rx, sh_ry = proj.ellipse_radii(98.0 * spine_stretch, 44.0, 0.0)
    parts.append(
        f'<ellipse cx="{_fmt(sh_c[0])}" cy="{_fmt(sh_c[1])}" '
        f'rx="{_fmt(sh_rx)}" ry="{_fmt(sh_ry)}" fill="{SHADOW_PLUM}" opacity="0.28"/>'
    )

    # 2. Grounded warm-ochre contact dust wakes (strictly capped opacity <= 0.36)
    parts.append(
        _draw_quadruped_dust_wake(
            proj,
            contact_pts=[
                (-66.0, -24.0, 0.00),
                (-62.0, 26.0, 0.25),
                (64.0, -24.0, 0.55),
                (68.0, 24.0, 0.78),
            ],
            phase=phase,
            scale_r=1.05,
        )
    )

    # 3. Four muscular foreshortened legs & paws driven by spine-flex gallop
    leg_specs = [
        (-52.0 * spine_stretch, -24.0 + y_hind * 0.6, -78.0 * spine_stretch - 20.0 * stride, -30.0 + y_hind * 0.4, max(0.0, -stride) * 15.0),
        (46.0 * spine_stretch, -24.0 + y_head * 0.35, 78.0 * spine_stretch + 24.0 * stride, -32.0 + y_head * 0.25, max(0.0, stride) * 23.0),
        (-52.0 * spine_stretch, 24.0 + y_hind * 0.6, -74.0 * spine_stretch - 16.0 * stride_cos, 30.0 + y_hind * 0.4, max(0.0, -stride_cos) * 13.0),
        (46.0 * spine_stretch, 24.0 + y_head * 0.35, 82.0 * spine_stretch + 24.0 * stride, 32.0 + y_head * 0.25, max(0.0, stride) * 25.0),
    ]
    for hip_x, hip_y, paw_x, paw_y, paw_z in leg_specs:
        p0 = proj.pt(hip_x, hip_y, 26.0 + leap_z)
        p1 = proj.pt((hip_x + paw_x) * 0.5, (hip_y + paw_y) * 0.5, 14.0 + leap_z * 0.5 + paw_z * 0.5)
        p2 = proj.pt(paw_x, paw_y, paw_z)
        parts.append(
            f'<path d="M {_fmt(p0[0])},{_fmt(p0[1])} Q {_fmt(p1[0])},{_fmt(p1[1])} {_fmt(p2[0])},{_fmt(p2[1])}" '
            f'fill="none" stroke="{INK}" stroke-width="18.0" stroke-linecap="round"/>'
        )
        parts.append(
            f'<path d="M {_fmt(p0[0])},{_fmt(p0[1])} Q {_fmt(p1[0])},{_fmt(p1[1])} {_fmt(p2[0])},{_fmt(p2[1])}" '
            f'fill="none" stroke="{OCHRE}" stroke-width="13.0" stroke-linecap="round"/>'
        )
        parts.append(
            f'<ellipse cx="{_fmt(p2[0])}" cy="{_fmt(p2[1])}" rx="11.0" ry="{_fmt(8.0 * proj.sin_p + 2.5)}" '
            f'fill="{OCHRE_LIGHT}" stroke="{INK}" stroke-width="2.1"/>'
        )

    # 4. S-curving tufted lion tail whipping with phase lag
    t0 = proj.pt(-68.0 * spine_stretch, y_hind, 34.0 + leap_z)
    t1 = proj.pt(-106.0 * spine_stretch, -18.0 - y_hind * 1.4, 42.0 + leap_z)
    t2 = proj.pt(-130.0 * spine_stretch, 14.0 + y_hind * 1.8, 49.0 + leap_z)
    parts.append(
        f'<path d="M {_fmt(t0[0])},{_fmt(t0[1])} Q {_fmt(t1[0])},{_fmt(t1[1])} {_fmt(t2[0])},{_fmt(t2[1])}" '
        f'fill="none" stroke="{INK}" stroke-width="8.5" stroke-linecap="round"/>'
    )
    parts.append(
        f'<path d="M {_fmt(t0[0])},{_fmt(t0[1])} Q {_fmt(t1[0])},{_fmt(t1[1])} {_fmt(t2[0])},{_fmt(t2[1])}" '
        f'fill="none" stroke="{OCHRE}" stroke-width="4.5" stroke-linecap="round"/>'
    )
    parts.append(
        f'<ellipse cx="{_fmt(t2[0])}" cy="{_fmt(t2[1])}" rx="9.5" ry="6.5" '
        f'fill="{OCHRE_DARK}" stroke="{INK}" stroke-width="2.0"/>'
    )

    # 5. Muscular spine-flexing overhead lion torso (hindquarters -> arched waist -> shoulders)
    hq = proj.pt(-42.0 * spine_stretch, y_hind * 0.72, 34.0 + leap_z)
    hq_rx, hq_ry = proj.ellipse_radii(38.0, 28.0, 34.0 + leap_z)
    parts.append(
        f'<ellipse cx="{_fmt(hq[0])}" cy="{_fmt(hq[1])}" rx="{_fmt(hq_rx)}" ry="{_fmt(hq_ry)}" '
        f'fill="{OCHRE}" stroke="{INK}" stroke-width="2.5"/>'
    )
    mid_z = 36.0 + leap_z + arch_z * 0.65
    mid = proj.pt(2.0, y_mid, mid_z)
    m_rx, m_ry = proj.ellipse_radii(49.0 * spine_stretch, 30.0, mid_z)
    parts.append(
        f'<ellipse cx="{_fmt(mid[0])}" cy="{_fmt(mid[1])}" rx="{_fmt(m_rx)}" ry="{_fmt(m_ry)}" '
        f'fill="{OCHRE_LIGHT}" stroke="{INK}" stroke-width="2.5"/>'
    )

    # 6. Ornate crimson jhul saddle cloth with gold zari border & swaying golden bells/tassels
    j_z = 39.0 + leap_z + arch_z * 0.65
    j_pts = [
        proj.pt(-34.0 * spine_stretch, -31.0 + y_mid, j_z - 1.0),
        proj.pt(22.0 * spine_stretch, -32.0 + y_mid, j_z + 1.0),
        proj.pt(26.0 * spine_stretch, 32.0 + y_mid, j_z + 1.0),
        proj.pt(-30.0 * spine_stretch, 31.0 + y_mid, j_z - 1.0),
    ]
    parts.append(
        f'<polygon points="{_poly_pts(j_pts)}" '
        f'fill="{CRIMSON}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
    )
    j_in = [
        proj.pt(-27.0 * spine_stretch, -24.0 + y_mid, j_z),
        proj.pt(16.0 * spine_stretch, -25.0 + y_mid, j_z + 2.0),
        proj.pt(19.0 * spine_stretch, 25.0 + y_mid, j_z + 2.0),
        proj.pt(-23.0 * spine_stretch, 24.0 + y_mid, j_z),
    ]
    parts.append(
        f'<polygon points="{_poly_pts(j_in)}" '
        f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.4" stroke-linejoin="round"/>'
    )
    # Swaying golden tassels/bells along near jhul hem
    for b_idx, bx3 in enumerate((-24.0, -4.0, 16.0)):
        b_sway = 5.0 * math.sin((phase - 0.12 - b_idx * 0.08) * math.tau)
        bp = proj.pt(bx3 * spine_stretch + b_sway, 34.0 + y_mid, j_z - 4.0)
        parts.append(f'<circle cx="{_fmt(bp[0])}" cy="{_fmt(bp[1])}" r="4.4" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.5"/>')

    # 7. Radial Golden-Ochre Mane Collar with dynamic swaying tufts
    mc_x, mc_y = proj.pt(56.0 * spine_stretch, y_head * 0.75, 44.0 + leap_z + arch_z * 0.35)
    mrx, mry = proj.ellipse_radii(45.0, 47.0, 44.0 + leap_z)
    mry = max(mry, 32.0)
    mane_pts: List[Tuple[float, float]] = []
    for k in range(28):
        tuft_wave = 0.06 * math.sin(phase * math.tau + k * 0.65)
        ang = math.radians(k * (360.0 / 28.0) + 6.5 * stride)
        r_mult = (1.08 + tuft_wave) if k % 2 == 0 else 0.78
        mane_pts.append((mc_x + math.cos(ang) * mrx * r_mult, mc_y + math.sin(ang) * mry * r_mult))
    parts.append(
        f'<polygon points="{_poly_pts(mane_pts)}" '
        f'fill="url(#{tag}_simha_mane)" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>'
    )

    # 8. Foreshortened Lion Head, Swaying Rounded Ears & Snout
    hz = 46.0 + leap_z + arch_z * 0.3
    head = proj.pt(72.0 * spine_stretch, y_head, hz)
    hrx, hry = proj.ellipse_radii(24.0, 21.0, hz)
    parts.append(
        f'<ellipse cx="{_fmt(head[0])}" cy="{_fmt(head[1])}" rx="{_fmt(hrx)}" ry="{_fmt(max(hry, 16.0))}" '
        f'fill="{OCHRE_LIGHT}" stroke="{INK}" stroke-width="2.3"/>'
    )
    for side in (-1, 1):
        ear = proj.pt(62.0 * spine_stretch - 2.5 * ear_lag, y_head + side * (19.0 + 2.8 * ear_lag), hz + 6.0)
        parts.append(f'<circle cx="{_fmt(ear[0])}" cy="{_fmt(ear[1])}" r="7.2" fill="{OCHRE}" stroke="{INK}" stroke-width="2.0"/>')
        parts.append(f'<circle cx="{_fmt(ear[0])}" cy="{_fmt(ear[1])}" r="3.4" fill="{TERRACOTTA}"/>')
        eye = proj.pt(81.0 * spine_stretch, y_head + side * 9.0, hz + 1.0)
        parts.append(f'<circle cx="{_fmt(eye[0])}" cy="{_fmt(eye[1])}" r="2.6" fill="{INK}"/>')
    nose = proj.pt(92.0 * spine_stretch, y_head, hz - 3.0)
    parts.append(f'<ellipse cx="{_fmt(nose[0])}" cy="{_fmt(nose[1])}" rx="5.5" ry="4.2" fill="{CRIMSON_DEEP}" stroke="{INK}" stroke-width="1.6"/>')

    # 9. Mounted Rider strictly locked to spine-flex saddle (Durga by default)
    if rider:
        parts.append(_draw_mounted_rider(rider, proj, -4.0, y_mid, j_z + 1.0, phase, tag, scale_mod=0.95))

    return "".join(parts)


# ---------------------------------------------------------------------------
# Vahana 3: AIRAVATA (Indra mounted) — 4-Tusked Overhead Elephant, Rose Ears & Howdah
# ---------------------------------------------------------------------------

def _draw_airavata(
    proj: _VahanaProj,
    phase: float,
    action: str,
    altitude: float,
    rider: Optional[str],
    tag: str,
) -> str:
    parts: List[str] = []
    stomp = math.sin(phase * math.tau)
    stomp_c = math.cos(phase * math.tau)
    ear_flap = math.sin((phase + 0.08) * math.tau)
    ear_lag = math.sin((phase - 0.14) * math.tau)
    trunk_sway = math.sin(phase * math.tau - 0.6)
    heave = 5.5 * abs(stomp)
    body_sway = 5.0 * stomp_c

    # 1. Grounded shadow & capped warm-ochre contact dust wake + seismic rings (opacity <= 0.36)
    sh_c = proj.pt_nobank(0.0, 14.0 + body_sway * 0.3, 0.0)
    sh_rx, sh_ry = proj.ellipse_radii(108.0, 62.0, 0.0)
    parts.append(
        f'<ellipse cx="{_fmt(sh_c[0])}" cy="{_fmt(sh_c[1])}" rx="{_fmt(sh_rx)}" ry="{_fmt(sh_ry)}" '
        f'fill="{SHADOW_PLUM}" opacity="0.28"/>'
    )
    parts.append(
        _draw_quadruped_dust_wake(
            proj,
            contact_pts=[
                (-54.0, -34.0, 0.0),
                (44.0, -34.0, 0.5),
                (-50.0, 34.0, 0.5),
                (46.0, 34.0, 0.0),
            ],
            phase=phase,
            scale_r=1.18,
            seismic_rings=True,
        )
    )

    # 2. Four sturdy pillar legs with golden anklets
    for lx3, ly3, ph_s in [(-50.0, -34.0, 0.0), (44.0, -34.0, 0.5), (-48.0, 34.0, 0.5), (46.0, 34.0, 0.0)]:
        step_x = 10.0 * math.sin((phase + ph_s) * math.tau)
        step_z = max(0.0, math.sin((phase + ph_s) * math.tau)) * 10.0
        p_top = proj.pt(lx3, ly3, 36.0 + heave)
        p_ft = proj.pt(lx3 + step_x, ly3, step_z)
        parts.append(
            f'<line x1="{_fmt(p_top[0])}" y1="{_fmt(p_top[1])}" x2="{_fmt(p_ft[0])}" y2="{_fmt(p_ft[1])}" '
            f'stroke="{INK}" stroke-width="26.0" stroke-linecap="round"/>'
        )
        parts.append(
            f'<line x1="{_fmt(p_top[0])}" y1="{_fmt(p_top[1])}" x2="{_fmt(p_ft[0])}" y2="{_fmt(p_ft[1])}" '
            f'stroke="{ELEPHANT_BODY}" stroke-width="20.0" stroke-linecap="round"/>'
        )
        # Golden anklet band
        p_ank = proj.pt(lx3 + step_x * 0.85, ly3, step_z + 6.0)
        parts.append(
            f'<ellipse cx="{_fmt(p_ank[0])}" cy="{_fmt(p_ank[1])}" rx="12.0" ry="5.0" '
            f'fill="none" stroke="{GOLD}" stroke-width="3.0"/>'
        )

    # 3. Broad overhead ivory-parchment elephant back with rhythmic shoulder sway
    b_c = proj.pt(-4.0, body_sway * 0.65, 50.0 + heave)
    b_rx, b_ry = proj.ellipse_radii(78.0, 54.0, 50.0 + heave)
    parts.append(
        f'<ellipse cx="{_fmt(b_c[0])}" cy="{_fmt(b_c[1])}" rx="{_fmt(b_rx)}" ry="{_fmt(b_ry)}" '
        f'fill="{ELEPHANT_BODY}" stroke="{INK}" stroke-width="2.8"/>'
    )
    parts.append(
        f'<ellipse cx="{_fmt(b_c[0] - 8*proj.facing)}" cy="{_fmt(b_c[1] + 4)}" '
        f'rx="{_fmt(b_rx * 0.82)}" ry="{_fmt(b_ry * 0.78)}" fill="{ELEPHANT_SHADE}" opacity="0.45"/>'
    )

    # 4. Ornate crimson-gold royal jhul caparison & swaying golden temple bells
    j_c = proj.pt(-8.0, body_sway * 0.75, 54.0 + heave)
    j_rx, j_ry = proj.ellipse_radii(54.0, 50.0, 54.0 + heave)
    parts.append(
        f'<ellipse cx="{_fmt(j_c[0])}" cy="{_fmt(j_c[1])}" rx="{_fmt(j_rx)}" ry="{_fmt(j_ry)}" '
        f'fill="{CRIMSON}" stroke="{GOLD_BRIGHT}" stroke-width="3.0"/>'
    )
    for b_idx, bx3 in enumerate((-34.0, -8.0, 18.0)):
        b_sw = 5.2 * math.sin((phase - 0.15 - b_idx * 0.08) * math.tau)
        bp = proj.pt(bx3 + b_sw, 49.0 + body_sway * 0.75, 48.0 + heave)
        parts.append(f'<circle cx="{_fmt(bp[0])}" cy="{_fmt(bp[1])}" r="5.0" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.6"/>')

    # 5. Wide flapping rose-lined ears with secondary tip lag
    for side in (-1, 1):
        fl = 15.0 * ear_flap
        e0 = proj.pt(58.0, body_sway * 0.4 + side * 24.0, 62.0 + heave)
        e1 = proj.pt(38.0 - fl * 0.55, body_sway * 0.4 + side * (88.0 + abs(fl) * 0.48), 60.0 + heave + 6.5 * ear_lag)
        e2 = proj.pt(6.0 - fl * 0.35, body_sway * 0.4 + side * (76.0 + abs(fl) * 0.35), 46.0 + heave + 3.0 * ear_lag)
        e3 = proj.pt(28.0, body_sway * 0.4 + side * 30.0, 40.0 + heave)
        parts.append(
            f'<path d="M {_fmt(e0[0])},{_fmt(e0[1])} C {_fmt(e1[0])},{_fmt(e1[1])} {_fmt(e2[0])},{_fmt(e2[1])} '
            f'{_fmt(e3[0])},{_fmt(e3[1])} Z" '
            f'fill="{ELEPHANT_BODY}" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>'
        )
        # Warm rose inner-ear flush
        er1 = proj.pt(38.0 - fl * 0.4, side * 68.0, 58.0 + heave + 3.0 * ear_flap)
        er2 = proj.pt(16.0 - fl * 0.2, side * 58.0, 46.0 + heave)
        parts.append(
            f'<path d="M {_fmt(e0[0])},{_fmt(e0[1])} C {_fmt(er1[0])},{_fmt(er1[1])} {_fmt(er2[0])},{_fmt(er2[1])} '
            f'{_fmt(e3[0])},{_fmt(e3[1])} Z" fill="{ELEPHANT_EAR_ROSE}" opacity="0.78"/>'
        )

    # 6. Four iconic curved ivory tusks with gold bands!
    tusk_defs = [
        (76.0, -24.0, 122.0, -40.0, 36.0),
        (78.0, -13.0, 118.0, -20.0, 33.0),
        (78.0, 13.0, 118.0, 20.0, 33.0),
        (76.0, 24.0, 122.0, 40.0, 36.0),
    ]
    for bx, by, tx, ty, tz in tusk_defs:
        p0 = proj.pt(bx, by, tz + heave)
        pm = proj.pt((bx + tx) * 0.52, (by + ty) * 0.56, tz - 4.0 + heave)
        p1 = proj.pt(tx, ty, tz + 6.0 + heave)
        parts.append(
            f'<path d="M {_fmt(p0[0])},{_fmt(p0[1])} Q {_fmt(pm[0])},{_fmt(pm[1])} {_fmt(p1[0])},{_fmt(p1[1])}" '
            f'fill="none" stroke="{INK}" stroke-width="8.0" stroke-linecap="round"/>'
        )
        parts.append(
            f'<path d="M {_fmt(p0[0])},{_fmt(p0[1])} Q {_fmt(pm[0])},{_fmt(pm[1])} {_fmt(p1[0])},{_fmt(p1[1])}" '
            f'fill="none" stroke="{IVORY}" stroke-width="4.6" stroke-linecap="round"/>'
        )
        # Golden tusk ring
        parts.append(f'<circle cx="{_fmt(pm[0])}" cy="{_fmt(pm[1])}" r="3.2" fill="{GOLD}"/>')

    # 7. Swaying S-curved trunk reaching forward
    tr0 = proj.pt(82.0, 0.0, 46.0 + heave)
    tr1 = proj.pt(112.0, 16.0 * trunk_sway, 34.0 + heave)
    tr2 = proj.pt(136.0, -18.0 * trunk_sway, 40.0 + heave + 8.0 * abs(trunk_sway))
    parts.append(
        f'<path d="M {_fmt(tr0[0])},{_fmt(tr0[1])} Q {_fmt(tr1[0])},{_fmt(tr1[1])} {_fmt(tr2[0])},{_fmt(tr2[1])}" '
        f'fill="none" stroke="{INK}" stroke-width="18.0" stroke-linecap="round"/>'
    )
    parts.append(
        f'<path d="M {_fmt(tr0[0])},{_fmt(tr0[1])} Q {_fmt(tr1[0])},{_fmt(tr1[1])} {_fmt(tr2[0])},{_fmt(tr2[1])}" '
        f'fill="none" stroke="{ELEPHANT_BODY}" stroke-width="13.2" stroke-linecap="round"/>'
    )

    # 8. Broad domed elephant crown with golden ceremonial head-plate (Nettipattam)
    hd = proj.pt(68.0, 0.0, 62.0 + heave)
    hrx, hry = proj.ellipse_radii(32.0, 30.0, 62.0 + heave)
    parts.append(
        f'<ellipse cx="{_fmt(hd[0])}" cy="{_fmt(hd[1])}" rx="{_fmt(hrx)}" ry="{_fmt(hry)}" '
        f'fill="{ELEPHANT_BODY}" stroke="{INK}" stroke-width="2.6"/>'
    )
    # Golden forehead ornament
    np = proj.pt(82.0, 0.0, 60.0 + heave)
    parts.append(
        f'<ellipse cx="{_fmt(np[0])}" cy="{_fmt(np[1])}" rx="12.0" ry="15.0" '
        f'fill="{GOLD}" stroke="{INK}" stroke-width="2.0"/>'
    )
    parts.append(f'<circle cx="{_fmt(np[0])}" cy="{_fmt(np[1])}" r="4.5" fill="{CRIMSON}"/>')

    # 9. Ornate Golden Howdah Seat & Mounted Indra
    h_base = [
        proj.pt(-38.0, -28.0, 60.0 + heave),
        proj.pt(20.0, -28.0, 60.0 + heave),
        proj.pt(20.0, 28.0, 60.0 + heave),
        proj.pt(-38.0, 28.0, 60.0 + heave),
    ]
    parts.append(
        f'<polygon points="{_poly_pts(h_base)}" '
        f'fill="{GOLD}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
    )

    # Mounted Indra strictly locked to the howdah center
    if rider:
        parts.append(_draw_mounted_rider(rider, proj, -10.0, body_sway * 0.75, 58.0 + heave, phase, tag, scale_mod=0.88))

    # Howdah 4 golden canopy pillars & ornate foreshortened pavilion rim (semi-open so Indra stays clear)
    for px3, py3 in [(-34.0, -24.0), (16.0, -24.0), (-34.0, 24.0), (16.0, 24.0)]:
        pb = proj.pt(px3, py3, 60.0 + heave)
        pt = proj.pt(px3, py3, 108.0 + heave)
        parts.append(
            f'<line x1="{_fmt(pb[0])}" y1="{_fmt(pb[1])}" x2="{_fmt(pt[0])}" y2="{_fmt(pt[1])}" '
            f'stroke="{INK}" stroke-width="4.6" stroke-linecap="round"/>'
        )
        parts.append(
            f'<line x1="{_fmt(pb[0])}" y1="{_fmt(pb[1])}" x2="{_fmt(pt[0])}" y2="{_fmt(pt[1])}" '
            f'stroke="{GOLD_BRIGHT}" stroke-width="2.4" stroke-linecap="round"/>'
        )
    # Translucent carved gold canopy rim overhead (framed cleanly behind/above Indra's crown)
    c_rim = [
        proj.pt(-36.0, -26.0, 108.0 + heave),
        proj.pt(18.0, -26.0, 108.0 + heave),
        proj.pt(18.0, 26.0, 108.0 + heave),
        proj.pt(-36.0, 26.0, 108.0 + heave),
    ]
    parts.append(
        f'<polygon points="{_poly_pts(c_rim)}" '
        f'fill="{GOLD}" fill-opacity="0.28" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
    )
    parts.append(
        f'<polygon points="{_poly_pts(c_rim)}" '
        f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="1.6" stroke-linejoin="round"/>'
    )

    return "".join(parts)


# ---------------------------------------------------------------------------
# Vahana 4: NANDI (Shiva mounted) — Broad Ivory Shoulders, Curved Horns & Bell Jhul
# ---------------------------------------------------------------------------

def _draw_nandi(
    proj: _VahanaProj,
    phase: float,
    action: str,
    altitude: float,
    rider: Optional[str],
    tag: str,
) -> str:
    parts: List[str] = []
    gallop = math.sin(phase * math.tau)
    gallop_c = math.cos(phase * math.tau)
    ear_lag = math.sin((phase - 0.14) * math.tau)
    bob = 8.5 * abs(gallop)
    spine_stretch = 1.0 + 0.08 * gallop
    y_mid = -4.2 * gallop_c
    y_head = 5.0 * math.sin((phase + 0.12) * math.tau)

    # 1. Grounded shadow & warm-ochre contact dust wake (strictly capped opacity <= 0.36)
    sh_c = proj.pt_nobank(-4.0, 12.0 + y_mid * 0.3, 0.0)
    sh_rx, sh_ry = proj.ellipse_radii(98.0 * spine_stretch, 48.0, 0.0)
    parts.append(
        f'<ellipse cx="{_fmt(sh_c[0])}" cy="{_fmt(sh_c[1])}" rx="{_fmt(sh_rx)}" ry="{_fmt(sh_ry)}" '
        f'fill="{SHADOW_PLUM}" opacity="0.28"/>'
    )
    parts.append(
        _draw_quadruped_dust_wake(
            proj,
            contact_pts=[
                (-56.0, -24.0, 0.0),
                (48.0, -24.0, 0.45),
                (-52.0, 24.0, 0.20),
                (52.0, 24.0, 0.65),
            ],
            phase=phase,
            scale_r=1.06,
        )
    )

    # 2. Charging hooved legs
    for lx3, ly3, ph_s in [(-52.0, -24.0, 0.0), (48.0, -24.0, 0.45), (-48.0, 24.0, 0.2), (52.0, 24.0, 0.65)]:
        sw = 22.0 * math.sin((phase + ph_s) * math.tau)
        lz = max(0.0, math.sin((phase + ph_s) * math.tau)) * 16.0
        p0 = proj.pt(lx3 * spine_stretch, ly3 + y_mid * 0.5, 28.0 + bob)
        p1 = proj.pt(lx3 * spine_stretch + sw, ly3 + y_mid * 0.3, lz)
        parts.append(f'<line x1="{_fmt(p0[0])}" y1="{_fmt(p0[1])}" x2="{_fmt(p1[0])}" y2="{_fmt(p1[1])}" stroke="{INK}" stroke-width="16.0" stroke-linecap="round"/>')
        parts.append(f'<line x1="{_fmt(p0[0])}" y1="{_fmt(p0[1])}" x2="{_fmt(p1[0])}" y2="{_fmt(p1[1])}" stroke="{IVORY}" stroke-width="11.2" stroke-linecap="round"/>')
        parts.append(f'<ellipse cx="{_fmt(p1[0])}" cy="{_fmt(p1[1])}" rx="7.5" ry="5.5" fill="{INK_SOFT}" stroke="{INK}" stroke-width="1.8"/>')

    # 2b. Swaying sacred ivory bull tail
    t0 = proj.pt(-68.0 * spine_stretch, -y_mid, 34.0 + bob)
    t1 = proj.pt(-102.0 * spine_stretch, 14.0 * gallop_c, 32.0 + bob)
    t2 = proj.pt(-126.0 * spine_stretch, -12.0 * gallop_c, 28.0 + bob)
    parts.append(f'<path d="M {_fmt(t0[0])},{_fmt(t0[1])} Q {_fmt(t1[0])},{_fmt(t1[1])} {_fmt(t2[0])},{_fmt(t2[1])}" fill="none" stroke="{INK}" stroke-width="7.6" stroke-linecap="round"/>')
    parts.append(f'<path d="M {_fmt(t0[0])},{_fmt(t0[1])} Q {_fmt(t1[0])},{_fmt(t1[1])} {_fmt(t2[0])},{_fmt(t2[1])}" fill="none" stroke="{IVORY}" stroke-width="4.2" stroke-linecap="round"/>')
    parts.append(f'<ellipse cx="{_fmt(t2[0])}" cy="{_fmt(t2[1])}" rx="7.0" ry="4.8" fill="{PARCHMENT_DEEP}" stroke="{INK}" stroke-width="1.6"/>')

    # 3. Broad sacred ivory-cream shoulders & spine-flexing bovine torso
    body = proj.pt(0.0, y_mid, 40.0 + bob)
    brx, bry = proj.ellipse_radii(72.0 * spine_stretch, 40.0, 40.0 + bob)
    parts.append(
        f'<ellipse cx="{_fmt(body[0])}" cy="{_fmt(body[1])}" rx="{_fmt(brx)}" ry="{_fmt(bry)}" '
        f'fill="{IVORY}" stroke="{INK}" stroke-width="2.6"/>'
    )
    parts.append(
        f'<ellipse cx="{_fmt(body[0] - 8*proj.facing)}" cy="{_fmt(body[1] + 4)}" '
        f'rx="{_fmt(brx * 0.78)}" ry="{_fmt(bry * 0.76)}" fill="{IVORY_SHADE}" opacity="0.52"/>'
    )
    # Sacred dorsal hump
    hump = proj.pt(32.0 * spine_stretch, y_head * 0.45, 52.0 + bob)
    hrx, hry = proj.ellipse_radii(24.0, 22.0, 52.0 + bob)
    parts.append(
        f'<ellipse cx="{_fmt(hump[0])}" cy="{_fmt(hump[1])}" rx="{_fmt(hrx)}" ry="{_fmt(hry)}" '
        f'fill="{CREAM}" stroke="{INK}" stroke-width="2.2"/>'
    )

    # 4. Crimson-gold jhul with swaying golden temple bells along hem
    j_pts = [
        proj.pt(-42.0 * spine_stretch, -34.0 + y_mid, 42.0 + bob),
        proj.pt(18.0 * spine_stretch, -35.0 + y_mid, 44.0 + bob),
        proj.pt(20.0 * spine_stretch, 35.0 + y_mid, 44.0 + bob),
        proj.pt(-40.0 * spine_stretch, 34.0 + y_mid, 42.0 + bob),
    ]
    parts.append(
        f'<polygon points="{_poly_pts(j_pts)}" '
        f'fill="{CRIMSON}" stroke="{GOLD_BRIGHT}" stroke-width="2.8" stroke-linejoin="round"/>'
    )
    for b_idx, bx3 in enumerate((-30.0, -10.0, 10.0)):
        bell_sway = 5.5 * math.sin((phase - 0.14 - b_idx * 0.09) * math.tau)
        bp = proj.pt(bx3 * spine_stretch + bell_sway, 37.0 + y_mid, 36.0 + bob)
        parts.append(f'<circle cx="{_fmt(bp[0])}" cy="{_fmt(bp[1])}" r="5.4" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.8"/>')

    # 5. Foreshortened bull head, swaying ivory ears & wide crescent-curved horns with gold tip caps
    hd = proj.pt(76.0 * spine_stretch, y_head, 44.0 + bob)
    hdrx, hdry = proj.ellipse_radii(25.0, 19.0, 44.0 + bob)
    parts.append(
        f'<ellipse cx="{_fmt(hd[0])}" cy="{_fmt(hd[1])}" rx="{_fmt(hdrx)}" ry="{_fmt(max(hdry, 14.0))}" '
        f'fill="{IVORY}" stroke="{INK}" stroke-width="2.4"/>'
    )
    for side in (-1, 1):
        # Swaying bull ear behind horn base
        ea = proj.pt(60.0 * spine_stretch - 2.5 * ear_lag, y_head + side * (22.0 + 3.0 * ear_lag), 46.0 + bob)
        parts.append(f'<ellipse cx="{_fmt(ea[0])}" cy="{_fmt(ea[1])}" rx="9.0" ry="5.0" fill="{IVORY_SHADE}" stroke="{INK}" stroke-width="1.8"/>')
        h0 = proj.pt(66.0 * spine_stretch, y_head + side * 14.0, 50.0 + bob)
        hm = proj.pt(68.0 * spine_stretch, y_head + side * 44.0, 58.0 + bob)
        ht = proj.pt(90.0 * spine_stretch, y_head + side * 50.0, 66.0 + bob)
        parts.append(
            f'<path d="M {_fmt(h0[0])},{_fmt(h0[1])} Q {_fmt(hm[0])},{_fmt(hm[1])} {_fmt(ht[0])},{_fmt(ht[1])}" '
            f'fill="none" stroke="{INK}" stroke-width="9.5" stroke-linecap="round"/>'
        )
        parts.append(
            f'<path d="M {_fmt(h0[0])},{_fmt(h0[1])} Q {_fmt(hm[0])},{_fmt(hm[1])} {_fmt(ht[0])},{_fmt(ht[1])}" '
            f'fill="none" stroke="{PARCHMENT_DEEP}" stroke-width="5.4" stroke-linecap="round"/>'
        )
        parts.append(f'<circle cx="{_fmt(ht[0])}" cy="{_fmt(ht[1])}" r="4.2" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.5"/>')

    # 6. Mounted Rider strictly locked to spine-flex saddle (Shiva by default)
    if rider:
        parts.append(_draw_mounted_rider(rider, proj, -10.0, y_mid, 44.0 + bob, phase, tag, scale_mod=0.94))

    return "".join(parts)


# ---------------------------------------------------------------------------
# Vahana 5: MAYURA (Kartikeya mounted) — Spectacular 18-Ocelli Iridescent Peacock Fan
# ---------------------------------------------------------------------------

def _draw_mayura(
    proj: _VahanaProj,
    phase: float,
    action: str,
    altitude: float,
    rider: Optional[str],
    tag: str,
) -> str:
    parts: List[str] = []
    sh_flap = math.sin(phase * math.tau)
    wr_flap = math.sin((phase - 0.14) * math.tau)
    tip_flap = math.sin((phase - 0.27) * math.tau)
    shimmer = 0.5 + 0.5 * math.sin(phase * math.tau * 2.0)
    bob = -5.5 * sh_flap

    # 1. Two-tier altitude drop shadow cast onto the Swarga cloud sea below
    parts.append(
        _draw_cloud_sea_drop_shadow(
            proj,
            altitude=altitude,
            rx_base=142.0,
            ry_base=138.0,
            phase=phase,
            avian_silhouette=False,
        )
    )

    # 2. Curved orbital wingtip slipstream ribbons off banked peacock wings & fan
    sp_l, sw_l, lz_l = proj.wing_bank_asym(-1)
    sp_r, sw_r, lz_r = proj.wing_bank_asym(1)
    z_tip_ref = 34.0 + bob + tip_flap * 32.0
    parts.append(
        _draw_cloud_piercing_trails(
            proj,
            wt_l=(-8.0 + sw_l, -162.0 * sp_l, z_tip_ref + lz_l),
            wt_r=(-8.0 + sw_r, 162.0 * sp_r, z_tip_ref + lz_r),
            tail_pt=(-184.0, 0.0, 24.0 + bob),
            phase=phase,
            intensity=0.98,
            warm_gold=True,
        )
    )

    # 3. Spectacular 18-Ocelli Iridescent Peacock Tail Fan (strictly ZERO cold cyan!)
    z_fan = 28.0 + bob
    fan_origin = proj.pt(-24.0, 0.0, z_fan)
    fan_sway = 5.5 * math.sin(phase * math.tau)
    fan_spread = 78.0 + 4.0 * math.cos(phase * math.tau)

    # Fan base plumage wedge (warm emerald-jade with scalloped outer perimeter)
    wedge_pts: List[Tuple[float, float]] = [fan_origin]
    for k in range(15):
        ang_deg = -fan_spread + k * (2.0 * fan_spread / 14.0) + fan_sway * 0.4
        rad = math.radians(ang_deg)
        scallop = 172.0 if k % 2 == 0 else 160.0
        fx = -24.0 - math.cos(rad) * scallop
        fy = math.sin(rad) * (scallop * 0.94)
        wedge_pts.append(proj.pt(fx, fy, z_fan - 4.0))
    parts.append(
        f'<polygon points="{_poly_pts(wedge_pts)}" '
        f'fill="url(#{tag}_mayura_fan)" stroke="{INK}" stroke-width="2.5" stroke-linejoin="round"/>'
    )

    # Draw 18 ocelli feathers (11 outer + 7 inner) with warm emerald-jade, antique gold & indigo-slate
    ocelli_rows = [
        (11, 152.0, 144.0, 74.0, 1.0),
        (7, 106.0, 100.0, 58.0, 0.84),
    ]
    ocelli_idx = 0
    for count, rad_x, rad_y, half_ang, oscale in ocelli_rows:
        for i in range(count):
            frac = i / max(1, count - 1)
            ang_deg = -half_ang + frac * (2.0 * half_ang) + fan_sway * 0.45
            rad = math.radians(ang_deg)
            ox3 = -24.0 - math.cos(rad) * rad_x
            oy3 = math.sin(rad) * rad_y
            oz3 = z_fan - 2.0 + 3.0 * math.sin(phase * math.tau + ocelli_idx * 0.5)
            p_oc = proj.pt(ox3, oy3, oz3)
            parts.append(
                f'<line x1="{_fmt(fan_origin[0])}" y1="{_fmt(fan_origin[1])}" '
                f'x2="{_fmt(p_oc[0])}" y2="{_fmt(p_oc[1])}" '
                f'stroke="{GOLD_ANTIQUE}" stroke-width="1.8" opacity="0.68"/>'
            )
            sh_i = 0.88 + 0.16 * math.sin(phase * math.tau * 2.0 + ocelli_idx * 0.7)
            rx_o, ry_o = proj.ellipse_radii(14.5 * oscale * sh_i, 12.0 * oscale * sh_i, oz3)
            ry_o = max(ry_o, 7.5 * oscale)
            parts.append(
                f'<ellipse cx="{_fmt(p_oc[0])}" cy="{_fmt(p_oc[1])}" rx="{_fmt(rx_o)}" ry="{_fmt(ry_o)}" '
                f'fill="{PEACOCK_COPPER}" stroke="{INK}" stroke-width="1.8"/>'
            )
            parts.append(
                f'<ellipse cx="{_fmt(p_oc[0])}" cy="{_fmt(p_oc[1])}" rx="{_fmt(rx_o*0.76)}" ry="{_fmt(ry_o*0.76)}" '
                f'fill="{GOLD_ANTIQUE}"/>'
            )
            parts.append(
                f'<ellipse cx="{_fmt(p_oc[0])}" cy="{_fmt(p_oc[1])}" rx="{_fmt(rx_o*0.52)}" ry="{_fmt(ry_o*0.52)}" '
                f'fill="{PEACOCK_JADE_LIGHT if shimmer > 0.5 else PEACOCK_JADE}"/>'
            )
            parts.append(
                f'<ellipse cx="{_fmt(p_oc[0])}" cy="{_fmt(p_oc[1])}" rx="{_fmt(rx_o*0.28)}" ry="{_fmt(ry_o*0.28)}" '
                f'fill="{PEACOCK_INDIGO}"/>'
            )
            ocelli_idx += 1

    # 4. Organic multi-joint jade-and-gold gliding wings with asymmetric bank foreshortening
    def _mayura_wing(side: int) -> str:
        wp: List[str] = []
        sp_m, sw_x, lz_b = proj.wing_bank_asym(side)
        z0 = 34.0 + bob
        z_sh = z0 + sh_flap * 14.0
        z_wr = z0 + wr_flap * 26.0 + 4.0 + lz_b * 0.65
        z_tp = z0 + tip_flap * 34.0 + 2.0 + lz_b

        j_root = proj.pt(28.0, side * 18.0, z_sh)
        j_elbow = proj.pt(38.0 + sw_x * 0.35, side * (72.0 * sp_m), z_wr)
        j_wrist = proj.pt(24.0 + sw_x * 0.70, side * (124.0 * sp_m), z_wr * 0.8 + z_tp * 0.2)
        j_tip = proj.pt(-8.0 + sw_x, side * (164.0 * sp_m), z_tp)
        t_out = proj.pt(-38.0 + sw_x * 0.72, side * (122.0 * sp_m), z_tp - 5.0)
        t_mid = proj.pt(-42.0 + sw_x * 0.35, side * (72.0 * sp_m), z_wr - 6.0)
        t_root = proj.pt(-30.0, side * 18.0, z_sh - 4.0)

        # 6 curved splayed primary feathers with tip lag
        for i in range(6):
            u = i / 5.0
            lag_i = math.sin((phase - 0.18 - 0.12 * (1.0 - u)) * math.tau)
            bx = 16.0 - 48.0 * u + sw_x * (1.0 - 0.35 * u)
            by = side * ((142.0 - 46.0 * u) * sp_m)
            bz = z_wr * (0.4 + 0.5 * u) + z_tp * (0.6 - 0.5 * u)
            fx = bx - (38.0 - 12.0 * u)
            fy = by + side * (28.0 * (1.0 - u * 0.72))
            fz = bz + lag_i * 8.0 * (1.0 - 0.4 * u) - 2.0
            p_b1 = proj.pt(bx + 6.0, by - side * 4.0, bz + 1.0)
            p_b2 = proj.pt(bx - 7.0, by - side * 5.0, bz - 1.0)
            p_c = proj.pt((bx + fx) * 0.5 + 5.0, (by + fy) * 0.5 + side * 4.0, (bz + fz) * 0.5 + 1.5)
            p_tip = proj.pt(fx, fy, fz)
            fcol = PEACOCK_JADE_LIGHT if i % 2 == 0 else PEACOCK_COPPER
            wp.append(
                f'<path d="M {_fmt(p_b1[0])},{_fmt(p_b1[1])} Q {_fmt(p_c[0])},{_fmt(p_c[1])} {_fmt(p_tip[0])},{_fmt(p_tip[1])} '
                f'L {_fmt(p_b2[0])},{_fmt(p_b2[1])} Z" '
                f'fill="{fcol}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
            )

        # Main curved emerald-jade wing airfoil
        wp.append(
            f'<path d="M {_fmt(j_root[0])},{_fmt(j_root[1])} Q {_fmt(j_elbow[0])},{_fmt(j_elbow[1])} {_fmt(j_wrist[0])},{_fmt(j_wrist[1])} '
            f'Q {_fmt((j_wrist[0]+j_tip[0])*0.52)},{_fmt((j_wrist[1]+j_tip[1])*0.48)} {_fmt(j_tip[0])},{_fmt(j_tip[1])} '
            f'Q {_fmt(t_out[0])},{_fmt(t_out[1])} {_fmt(t_mid[0])},{_fmt(t_mid[1])} '
            f'Q {_fmt(t_root[0])},{_fmt(t_root[1])} {_fmt(t_root[0])},{_fmt(t_root[1])} Z" '
            f'fill="{PEACOCK_JADE}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
        )
        # Bronze-gold covert shoulder band + cream-gold leading rim
        c1 = proj.pt(12.0, side * 66.0, z_wr + 2.0)
        wp.append(
            f'<path d="M {_fmt(j_root[0])},{_fmt(j_root[1])} Q {_fmt(j_elbow[0])},{_fmt(j_elbow[1])} {_fmt(j_wrist[0])},{_fmt(j_wrist[1])} '
            f'Q {_fmt(c1[0])},{_fmt(c1[1])} {_fmt(j_root[0])},{_fmt(j_root[1])} Z" '
            f'fill="{PEACOCK_COPPER}" stroke="{INK}" stroke-width="1.8" opacity="0.88"/>'
        )
        wp.append(
            f'<path d="M {_fmt(j_root[0])},{_fmt(j_root[1])} Q {_fmt(j_elbow[0])},{_fmt(j_elbow[1])} {_fmt(j_wrist[0])},{_fmt(j_wrist[1])}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.6" stroke-linecap="round" opacity="0.85"/>'
        )
        return "".join(wp)

    parts.append(_mayura_wing(-1))

    # 5. Peacock torso, crimson-gold saddle, graceful indigo-slate neck & golden crest
    body = proj.pt(6.0, 0.0, 36.0 + bob)
    brx, bry = proj.ellipse_radii(48.0, 27.0, 36.0 + bob)
    parts.append(
        f'<ellipse cx="{_fmt(body[0])}" cy="{_fmt(body[1])}" rx="{_fmt(brx)}" ry="{_fmt(bry)}" '
        f'fill="{PEACOCK_INDIGO}" stroke="{INK}" stroke-width="2.5"/>'
    )
    sad = proj.pt(0.0, 0.0, 38.0 + bob)
    sdx, sdy = proj.ellipse_radii(27.0, 22.0, 38.0 + bob)
    parts.append(
        f'<ellipse cx="{_fmt(sad[0])}" cy="{_fmt(sad[1])}" rx="{_fmt(sdx)}" ry="{_fmt(sdy)}" '
        f'fill="{CRIMSON}" stroke="{GOLD_BRIGHT}" stroke-width="2.4"/>'
    )
    # Graceful neck & head
    n0 = proj.pt(44.0, 0.0, 38.0 + bob)
    n1 = proj.pt(80.0, 4.0 * sh_flap, 54.0 + bob)
    parts.append(
        f'<line x1="{_fmt(n0[0])}" y1="{_fmt(n0[1])}" x2="{_fmt(n1[0])}" y2="{_fmt(n1[1])}" '
        f'stroke="{INK}" stroke-width="14.5" stroke-linecap="round"/>'
    )
    parts.append(
        f'<line x1="{_fmt(n0[0])}" y1="{_fmt(n0[1])}" x2="{_fmt(n1[0])}" y2="{_fmt(n1[1])}" '
        f'stroke="{PEACOCK_INDIGO}" stroke-width="9.8" stroke-linecap="round"/>'
    )
    parts.append(f'<circle cx="{_fmt(n1[0])}" cy="{_fmt(n1[1])}" r="11.8" fill="{PEACOCK_INDIGO}" stroke="{INK}" stroke-width="2.2"/>')
    bk = proj.pt(100.0, 4.0 * sh_flap, 51.0 + bob)
    parts.append(
        f'<polygon points="{_poly_pts([(n1[0], n1[1]-4.2), bk, (n1[0], n1[1]+4.2)])}" '
        f'fill="{GOLD}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
    )
    for k in (-1, 0, 1):
        cr = proj.pt(68.0, 4.0 * sh_flap + k * 7.5, 67.0 + bob)
        parts.append(f'<line x1="{_fmt(n1[0])}" y1="{_fmt(n1[1])}" x2="{_fmt(cr[0])}" y2="{_fmt(cr[1])}" stroke="{GOLD_BRIGHT}" stroke-width="1.9"/>')
        parts.append(f'<circle cx="{_fmt(cr[0])}" cy="{_fmt(cr[1])}" r="2.8" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.2"/>')

    # Near wing
    parts.append(_mayura_wing(1))

    # 6. Perspective-locked Mounted Rider (Kartikeya by default)
    if rider:
        parts.append(_draw_mounted_rider(rider, proj, 0.0, 0.0, 38.0 + bob, phase, tag, scale_mod=0.90))

    return "".join(parts)


# ---------------------------------------------------------------------------
# Vahana 6: HAMSA (Saraswati mounted) — S-Curved Neck, Lotus-Pond Wake Ripples & Pads
# ---------------------------------------------------------------------------

def _draw_hamsa(
    proj: _VahanaProj,
    phase: float,
    action: str,
    altitude: float,
    rider: Optional[str],
    tag: str,
) -> str:
    parts: List[str] = []
    is_flying = action in ("soar", "swoop", "hover") or _safe_float(altitude, 0.0) > 0.12
    sh_flap = math.sin(phase * math.tau)
    wr_flap = math.sin((phase - 0.14) * math.tau)
    tip_flap = math.sin((phase - 0.26) * math.tau)
    bob = (-5.5 * sh_flap) if is_flying else (3.0 * sh_flap)

    if is_flying:
        # 1A. Aerial Swarga flight: cloud-sea drop shadow + curved orbital wingtip slipstream ribbons
        parts.append(
            _draw_cloud_sea_drop_shadow(
                proj,
                altitude=altitude,
                rx_base=106.0,
                ry_base=156.0,
                phase=phase,
                avian_silhouette=True,
            )
        )
        sp_l, sw_l, lz_l = proj.wing_bank_asym(-1)
        sp_r, sw_r, lz_r = proj.wing_bank_asym(1)
        z_tip_ref = 30.0 + bob + tip_flap * 32.0
        parts.append(
            _draw_cloud_piercing_trails(
                proj,
                wt_l=(-20.0 + sw_l, -164.0 * sp_l, z_tip_ref + lz_l),
                wt_r=(-20.0 + sw_r, 164.0 * sp_r, z_tip_ref + lz_r),
                tail_pt=(-98.0, 0.0, 22.0 + bob),
                phase=phase,
                intensity=0.98,
                warm_gold=True,
            )
        )
    else:
        # 1B. Serene Lotus-Pond Glide: concentric wake ripples, lotus pads & blooming lotuses
        for k in range(4):
            rt = (phase + k * 0.25) % 1.0
            wc = proj.pt_nobank(-18.0 - 52.0 * rt, 0.0, 0.0)
            wrx, wry = proj.ellipse_radii(82.0 + 98.0 * rt, 48.0 + 64.0 * rt, 0.0)
            op = 0.68 * (1.0 - rt)
            parts.append(
                f'<ellipse cx="{_fmt(wc[0])}" cy="{_fmt(wc[1])}" rx="{_fmt(wrx)}" ry="{_fmt(wry)}" '
                f'fill="none" stroke="{POND_RIPPLE}" stroke-width="{_fmt(3.4 - 1.6*rt)}" opacity="{_fmt(op)}"/>'
            )
        pad_locs = [(-138.0, -76.0, 26.0), (118.0, -68.0, 22.0), (-118.0, 82.0, 28.0), (108.0, 76.0, 24.0)]
        for idx, (px3, py3, pr) in enumerate(pad_locs):
            drift = 8.0 * math.sin(phase * math.tau + idx * 1.4)
            pc = proj.pt_nobank(px3 + drift, py3, 0.0)
            prx, pry = proj.ellipse_radii(pr, pr * 0.92, 0.0)
            parts.append(
                f'<ellipse cx="{_fmt(pc[0])}" cy="{_fmt(pc[1])}" rx="{_fmt(prx)}" ry="{_fmt(pry)}" '
                f'fill="{LOTUS_PAD}" stroke="{INK}" stroke-width="2.0"/>'
            )
            parts.append(
                f'<line x1="{_fmt(pc[0])}" y1="{_fmt(pc[1])}" x2="{_fmt(pc[0] + prx * 0.9)}" y2="{_fmt(pc[1])}" '
                f'stroke="{POND_MID}" stroke-width="3.2" stroke-linecap="round"/>'
            )
            if idx in (0, 3):
                for p_i in range(6):
                    ang = math.radians(p_i * 60.0 + idx * 20.0)
                    lx = pc[0] + math.cos(ang) * 9.0
                    ly = pc[1] + math.sin(ang) * 9.0 * proj.sin_p
                    parts.append(
                        f'<ellipse cx="{_fmt(lx)}" cy="{_fmt(ly)}" rx="6.5" ry="4.2" '
                        f'fill="{LOTUS_PETAL if p_i % 2 == 0 else LOTUS_PETAL_LIGHT}" stroke="{INK}" stroke-width="1.4"/>'
                    )
                parts.append(f'<circle cx="{_fmt(pc[0])}" cy="{_fmt(pc[1])}" r="3.6" fill="{GOLD_BRIGHT}"/>')
        # Soft water reflection shadow
        sc = proj.pt_nobank(0.0, 6.0, 0.0)
        srx, sry = proj.ellipse_radii(86.0, 48.0, 0.0)
        parts.append(
            f'<ellipse cx="{_fmt(sc[0])}" cy="{_fmt(sc[1])}" rx="{_fmt(srx)}" ry="{_fmt(sry)}" '
            f'fill="{SHADOW_PLUM}" opacity="0.26"/>'
        )

    # 2. Organic multi-joint ivory-cream swan wings with primary feather-tip lag
    wing_span = 1.0 if is_flying else 0.72
    flap_scale = 34.0 if is_flying else 14.0

    def _hamsa_wing(side: int) -> str:
        wp: List[str] = []
        sp_m, sw_x, lz_b = proj.wing_bank_asym(side) if is_flying else (1.0, 0.0, 0.0)
        eff_span = wing_span * sp_m
        z0 = 24.0 + bob
        z_sh = z0 + sh_flap * flap_scale * 0.35
        z_wr = z0 + wr_flap * flap_scale * 0.76 + 8.0 + lz_b * 0.65
        z_tp = z0 + tip_flap * flap_scale * 1.05 + 4.0 + lz_b

        j_root = proj.pt(28.0, side * 20.0, z_sh)
        j_elbow = proj.pt(32.0 + sw_x * 0.35, side * (74.0 * eff_span), z_wr)
        j_wrist = proj.pt(12.0 + sw_x * 0.70, side * (126.0 * eff_span), z_wr * 0.8 + z_tp * 0.2)
        j_tip = proj.pt(-24.0 + sw_x, side * (166.0 * eff_span), z_tp)
        t_out = proj.pt(-68.0 + sw_x * 0.72, side * (120.0 * eff_span), z_tp - 5.0)
        t_mid = proj.pt(-72.0 + sw_x * 0.35, side * (68.0 * eff_span), z_wr - 6.0)
        t_root = proj.pt(-54.0, side * 18.0, z_sh - 4.0)

        # 6 graceful curved ivory primary feathers with tip lag
        for i in range(6):
            u = i / 5.0
            lag_i = math.sin((phase - 0.18 - 0.11 * (1.0 - u)) * math.tau)
            bx = 4.0 - 54.0 * u + sw_x * (1.0 - 0.35 * u)
            by = side * ((144.0 - 46.0 * u) * eff_span)
            bz = z_wr * (0.35 + 0.55 * u) + z_tp * (0.65 - 0.55 * u)
            fx = bx - (42.0 - 12.0 * u)
            fy = by + side * ((30.0 * (1.0 - u * 0.75)) * wing_span)
            fz = bz + lag_i * (9.0 if is_flying else 4.5) * (1.0 - 0.4 * u) - 2.0
            p_b1 = proj.pt(bx + 6.0, by - side * 4.0, bz + 1.0)
            p_b2 = proj.pt(bx - 7.0, by - side * 5.0, bz - 1.0)
            p_c = proj.pt((bx + fx) * 0.5 + 5.0, (by + fy) * 0.5 + side * 4.0, (bz + fz) * 0.5 + 1.5)
            p_tip = proj.pt(fx, fy, fz)
            fcol = CREAM if i % 2 == 0 else IVORY
            wp.append(
                f'<path d="M {_fmt(p_b1[0])},{_fmt(p_b1[1])} Q {_fmt(p_c[0])},{_fmt(p_c[1])} {_fmt(p_tip[0])},{_fmt(p_tip[1])} '
                f'L {_fmt(p_b2[0])},{_fmt(p_b2[1])} Z" '
                f'fill="{fcol}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
            )

        # Main curved swan wing airfoil
        wp.append(
            f'<path d="M {_fmt(j_root[0])},{_fmt(j_root[1])} Q {_fmt(j_elbow[0])},{_fmt(j_elbow[1])} {_fmt(j_wrist[0])},{_fmt(j_wrist[1])} '
            f'Q {_fmt((j_wrist[0]+j_tip[0])*0.52)},{_fmt((j_wrist[1]+j_tip[1])*0.48)} {_fmt(j_tip[0])},{_fmt(j_tip[1])} '
            f'Q {_fmt(t_out[0])},{_fmt(t_out[1])} {_fmt(t_mid[0])},{_fmt(t_mid[1])} '
            f'Q {_fmt(t_root[0])},{_fmt(t_root[1])} {_fmt(t_root[0])},{_fmt(t_root[1])} Z" '
            f'fill="{IVORY}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
        )
        # Soft champagne-ivory covert feather contour + celestial gold leading highlight
        c1 = proj.pt(-8.0, side * (62.0 * wing_span), z_wr + 1.0)
        c2 = proj.pt(-24.0, side * (112.0 * wing_span), z_tp - 1.0)
        wp.append(
            f'<path d="M {_fmt(j_root[0])},{_fmt(j_root[1])} Q {_fmt(c1[0])},{_fmt(c1[1])} {_fmt(c2[0])},{_fmt(c2[1])}" '
            f'fill="none" stroke="{HAMSA_PLUME_SHADE}" stroke-width="3.2" stroke-linecap="round"/>'
        )
        wp.append(
            f'<path d="M {_fmt(j_root[0])},{_fmt(j_root[1])} Q {_fmt(j_elbow[0])},{_fmt(j_elbow[1])} {_fmt(j_wrist[0])},{_fmt(j_wrist[1])}" '
            f'fill="none" stroke="{HAMSA_GOLD_TRIM}" stroke-width="2.3" stroke-linecap="round" opacity="0.78"/>'
        )
        return "".join(wp)

    parts.append(_hamsa_wing(-1))

    # 3. Fanned 5-feather ivory swan tail
    z_tail = 20.0 + bob
    t_spread = 32.0 + 5.0 * math.sin(phase * math.tau)
    for k in range(-2, 3):
        frac = k / 2.0
        p0 = proj.pt(-50.0, frac * 9.0, z_tail)
        p1 = proj.pt(-98.0 + abs(k) * 7.0, frac * t_spread - 6.0, z_tail + 2.0)
        p2 = proj.pt(-98.0 + abs(k) * 7.0, frac * t_spread + 6.0, z_tail + 2.0)
        parts.append(
            f'<polygon points="{_poly_pts([p0, p1, p2])}" '
            f'fill="{CREAM if k % 2 == 0 else IVORY}" stroke="{INK}" stroke-width="1.9" stroke-linejoin="round"/>'
        )

    # 4. Swan body & golden-rose lotus saddle pad
    bd = proj.pt(-4.0, 0.0, 22.0 + bob)
    brx, bry = proj.ellipse_radii(64.0, 34.0, 22.0 + bob)
    parts.append(
        f'<ellipse cx="{_fmt(bd[0])}" cy="{_fmt(bd[1])}" rx="{_fmt(brx)}" ry="{_fmt(bry)}" '
        f'fill="{IVORY}" stroke="{INK}" stroke-width="2.5"/>'
    )
    sad = proj.pt(-8.0, 0.0, 25.0 + bob)
    sdx, sdy = proj.ellipse_radii(28.0, 23.0, 25.0 + bob)
    parts.append(
        f'<ellipse cx="{_fmt(sad[0])}" cy="{_fmt(sad[1])}" rx="{_fmt(sdx)}" ry="{_fmt(sdy)}" '
        f'fill="{LOTUS_PETAL}" stroke="{GOLD_BRIGHT}" stroke-width="2.4"/>'
    )

    # 5. Graceful S-curved neck & coral-saffron swan beak
    s0 = proj.pt(48.0, 0.0, 26.0 + bob)
    s1 = proj.pt(68.0, -9.0 * sh_flap, 54.0 + bob)
    s2 = proj.pt(98.0, 5.0 * sh_flap, 65.0 + bob)
    parts.append(
        f'<path d="M {_fmt(s0[0])},{_fmt(s0[1])} C {_fmt(s1[0])},{_fmt(s1[1])} {_fmt(s1[0]+14*proj.facing)},{_fmt(s2[1]-8)} {_fmt(s2[0])},{_fmt(s2[1])}" '
        f'fill="none" stroke="{INK}" stroke-width="15.0" stroke-linecap="round"/>'
    )
    parts.append(
        f'<path d="M {_fmt(s0[0])},{_fmt(s0[1])} C {_fmt(s1[0])},{_fmt(s1[1])} {_fmt(s1[0]+14*proj.facing)},{_fmt(s2[1]-8)} {_fmt(s2[0])},{_fmt(s2[1])}" '
        f'fill="none" stroke="{IVORY}" stroke-width="10.4" stroke-linecap="round"/>'
    )
    parts.append(f'<circle cx="{_fmt(s2[0])}" cy="{_fmt(s2[1])}" r="11.2" fill="{IVORY}" stroke="{INK}" stroke-width="2.2"/>')
    bk = proj.pt(120.0, 5.0 * sh_flap, 61.0 + bob)
    parts.append(
        f'<polygon points="{_poly_pts([(s2[0], s2[1]-4.5), bk, (s2[0], s2[1]+4.5)])}" '
        f'fill="{SAFFRON}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
    )
    parts.append(f'<circle cx="{_fmt(s2[0] + 3*proj.facing)}" cy="{_fmt(s2[1] - 3)}" r="2.2" fill="{INK}"/>')

    # 6. Near wing
    parts.append(_hamsa_wing(1))

    # 7. Perspective-locked Mounted Rider (Saraswati by default)
    if rider:
        parts.append(_draw_mounted_rider(rider, proj, -8.0, 0.0, 25.0 + bob, phase, tag, scale_mod=0.92))

    return "".join(parts)

# ---------------------------------------------------------------------------
# Vahana 7: MUSHIKA (Ganesha mounted) — Sculpted Top-Down Ears, Sweeping Whiskers,
# Crimson-Gold Zari Jhul, Modak Pouch & Sinuous Swaying Tail
# ---------------------------------------------------------------------------

def _draw_mushika(
    proj: _VahanaProj,
    phase: float,
    action: str,
    altitude: float,
    rider: Optional[str],
    tag: str,
) -> str:
    parts: List[str] = []
    scurry = math.sin(phase * math.tau * 2.0)
    scurry_c = math.cos(phase * math.tau * 2.0)
    tail_wave = math.sin(phase * math.tau)
    bob = 3.5 * abs(scurry)

    # 1. Grounded warm-plum shadow + nimble scurrying paw-dust puffs
    sh_c = proj.pt_nobank(-4.0, 10.0, 0.0)
    sh_rx, sh_ry = proj.ellipse_radii(92.0, 44.0, 0.0)
    parts.append(
        f'<ellipse cx="{_fmt(sh_c[0])}" cy="{_fmt(sh_c[1])}" rx="{_fmt(sh_rx)}" ry="{_fmt(sh_ry)}" '
        f'fill="{SHADOW_PLUM}" opacity="0.28"/>'
    )
    for k in range(3):
        dt = (phase + k * 0.33) % 1.0
        dc = proj.pt_nobank(-74.0 - 48.0 * dt, (k - 1) * 14.0, 2.0)
        dr = 8.0 + 14.0 * dt
        parts.append(
            f'<ellipse cx="{_fmt(dc[0])}" cy="{_fmt(dc[1])}" rx="{_fmt(dr)}" ry="{_fmt(dr * proj.sin_p)}" '
            f'fill="{DUST_WARM}" stroke="{DUST_SHADE}" stroke-width="1.5" opacity="{_fmt(0.52 * (1.0 - dt))}"/>'
        )

    # 2. Sinuous swaying long mouse tail trailing behind
    t0 = proj.pt(-64.0, 0.0, 18.0 + bob)
    t1 = proj.pt(-106.0, 22.0 * tail_wave, 14.0 + bob)
    t2 = proj.pt(-144.0, -24.0 * tail_wave, 12.0 + bob)
    t3 = proj.pt(-176.0, 16.0 * tail_wave, 10.0 + bob)
    parts.append(
        f'<path d="M {_fmt(t0[0])},{_fmt(t0[1])} C {_fmt(t1[0])},{_fmt(t1[1])} {_fmt(t2[0])},{_fmt(t2[1])} {_fmt(t3[0])},{_fmt(t3[1])}" '
        f'fill="none" stroke="{INK}" stroke-width="9.2" stroke-linecap="round"/>'
    )
    parts.append(
        f'<path d="M {_fmt(t0[0])},{_fmt(t0[1])} C {_fmt(t1[0])},{_fmt(t1[1])} {_fmt(t2[0])},{_fmt(t2[1])} {_fmt(t3[0])},{_fmt(t3[1])}" '
        f'fill="none" stroke="{MUSHIKA_TAIL}" stroke-width="5.2" stroke-linecap="round"/>'
    )

    # 3. Four nimble scurrying rosy-taupe paws
    paw_specs = [
        (-44.0, -28.0, 0.0),
        (36.0, -24.0, 0.5),
        (-42.0, 28.0, 0.5),
        (38.0, 24.0, 0.0),
    ]
    for px3, py3, ph_off in paw_specs:
        sw = 14.0 * math.sin((phase * 2.0 + ph_off) * math.tau)
        pz = max(0.0, math.sin((phase * 2.0 + ph_off) * math.tau)) * 7.0
        p_hip = proj.pt(px3, py3 * 0.72, 16.0 + bob)
        p_ft = proj.pt(px3 + sw, py3, pz)
        parts.append(
            f'<line x1="{_fmt(p_hip[0])}" y1="{_fmt(p_hip[1])}" x2="{_fmt(p_ft[0])}" y2="{_fmt(p_ft[1])}" '
            f'stroke="{INK}" stroke-width="11.0" stroke-linecap="round"/>'
        )
        parts.append(
            f'<line x1="{_fmt(p_hip[0])}" y1="{_fmt(p_hip[1])}" x2="{_fmt(p_ft[0])}" y2="{_fmt(p_ft[1])}" '
            f'stroke="{MUSHIKA_EAR_PINK}" stroke-width="6.8" stroke-linecap="round"/>'
        )
        parts.append(
            f'<ellipse cx="{_fmt(p_ft[0])}" cy="{_fmt(p_ft[1])}" rx="7.2" ry="{_fmt(5.0 * proj.sin_p + 2.0)}" '
            f'fill="{MUSHIKA_EAR_PINK}" stroke="{INK}" stroke-width="1.8"/>'
        )

    # 4. Plump pear-shaped foreshortened mouse torso
    rump = proj.pt(-24.0, 0.0, 28.0 + bob)
    rrx, rry = proj.ellipse_radii(48.0, 38.0, 28.0 + bob)
    parts.append(
        f'<ellipse cx="{_fmt(rump[0])}" cy="{_fmt(rump[1])}" rx="{_fmt(rrx)}" ry="{_fmt(rry)}" '
        f'fill="url(#{tag}_mushika_fur)" stroke="{INK}" stroke-width="2.6"/>'
    )
    chest = proj.pt(20.0, 0.0, 26.0 + bob)
    crx, cry = proj.ellipse_radii(38.0, 29.0, 26.0 + bob)
    parts.append(
        f'<ellipse cx="{_fmt(chest[0])}" cy="{_fmt(chest[1])}" rx="{_fmt(crx)}" ry="{_fmt(cry)}" '
        f'fill="{MUSHIKA_BODY}" stroke="{INK}" stroke-width="2.4"/>'
    )
    parts.append(
        f'<ellipse cx="{_fmt(rump[0] + 4 * proj.facing)}" cy="{_fmt(rump[1] - 3)}" '
        f'rx="{_fmt(rrx * 0.65)}" ry="{_fmt(rry * 0.56)}" fill="{MUSHIKA_LIGHT}" opacity="0.45"/>'
    )

    # 5. Crimson-gold zari jhul saddle blanket + side modak pouch
    j_pts = [
        proj.pt(-42.0, -34.0, 32.0 + bob),
        proj.pt(16.0, -32.0, 33.0 + bob),
        proj.pt(18.0, 32.0, 33.0 + bob),
        proj.pt(-40.0, 34.0, 32.0 + bob),
    ]
    parts.append(
        f'<polygon points="{_poly_pts(j_pts)}" '
        f'fill="{CRIMSON}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
    )
    j_in = [
        proj.pt(-35.0, -27.0, 33.0 + bob),
        proj.pt(10.0, -25.0, 34.0 + bob),
        proj.pt(12.0, 25.0, 34.0 + bob),
        proj.pt(-33.0, 27.0, 33.0 + bob),
    ]
    parts.append(
        f'<polygon points="{_poly_pts(j_in)}" '
        f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.5" stroke-linejoin="round"/>'
    )
    # Plump golden-saffron modak pouch strapped to the near flank with peeking modaks
    mp_c = proj.pt(-14.0, 37.0, 28.0 + bob)
    parts.append(
        f'<ellipse cx="{_fmt(mp_c[0])}" cy="{_fmt(mp_c[1])}" rx="15.0" ry="12.5" '
        f'fill="{SAFFRON}" stroke="{INK}" stroke-width="2.1"/>'
    )
    parts.append(
        f'<ellipse cx="{_fmt(mp_c[0])}" cy="{_fmt(mp_c[1] - 3)}" rx="11.5" ry="6.2" '
        f'fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.6"/>'
    )
    for mx_off in (-4.5, 4.5):
        parts.append(
            f'<path d="M {_fmt(mp_c[0] + mx_off - 4.2)},{_fmt(mp_c[1] - 2.0)} '
            f'Q {_fmt(mp_c[0] + mx_off)},{_fmt(mp_c[1] - 12.5)} {_fmt(mp_c[0] + mx_off + 4.2)},{_fmt(mp_c[1] - 2.0)} Z" '
            f'fill="{CREAM}" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>'
        )

    # 6. Pointed mouse head, sculpted top-down rounded ears & sweeping whiskers
    h_back = proj.pt(44.0, 0.0, 30.0 + bob)
    h_l = proj.pt(56.0, -20.0, 28.0 + bob)
    h_r = proj.pt(56.0, 20.0, 28.0 + bob)
    nose = proj.pt(96.0, 0.0, 23.0 + bob)
    parts.append(
        f'<path d="M {_fmt(h_l[0])},{_fmt(h_l[1])} Q {_fmt(h_back[0])},{_fmt(h_back[1] - 18)} {_fmt(h_back[0])},{_fmt(h_back[1])} '
        f'Q {_fmt(h_back[0])},{_fmt(h_back[1] + 18)} {_fmt(h_r[0])},{_fmt(h_r[1])} '
        f'Q {_fmt((h_r[0] + nose[0]) * 0.55)},{_fmt((h_r[1] + nose[1]) * 0.55)} {_fmt(nose[0])},{_fmt(nose[1])} '
        f'Q {_fmt((h_l[0] + nose[0]) * 0.55)},{_fmt((h_l[1] + nose[1]) * 0.55)} {_fmt(h_l[0])},{_fmt(h_l[1])} Z" '
        f'fill="{MUSHIKA_BODY}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
    )
    # Sculpted top-down rounded ears (iconic large ears readable at both 40° & 60°)
    for side in (-1, 1):
        ear_sway = 2.5 * scurry_c * side
        ec = proj.pt(46.0, side * 26.0 + ear_sway, 42.0 + bob)
        erx, ery = proj.ellipse_radii(18.0, 20.0, 42.0 + bob)
        ery = max(ery, 14.5)
        parts.append(
            f'<ellipse cx="{_fmt(ec[0])}" cy="{_fmt(ec[1])}" rx="{_fmt(erx)}" ry="{_fmt(ery)}" '
            f'fill="{MUSHIKA_BODY}" stroke="{INK}" stroke-width="2.3"/>'
        )
        parts.append(
            f'<ellipse cx="{_fmt(ec[0] + 2.5 * proj.facing)}" cy="{_fmt(ec[1])}" rx="{_fmt(erx * 0.62)}" ry="{_fmt(ery * 0.62)}" '
            f'fill="{MUSHIKA_EAR_PINK}" stroke="{INK_SOFT}" stroke-width="1.3"/>'
        )
        # Expressive dark eyes
        ey = proj.pt(70.0, side * 10.5, 31.0 + bob)
        parts.append(f'<circle cx="{_fmt(ey[0])}" cy="{_fmt(ey[1])}" r="3.2" fill="{INK}"/>')
        parts.append(f'<circle cx="{_fmt(ey[0] + 1.0 * proj.facing)}" cy="{_fmt(ey[1] - 1.0)}" r="1.1" fill="{CREAM}"/>')

        # 3 sweeping whiskers per side
        for wk in (-1, 0, 1):
            w0 = proj.pt(86.0, side * 7.0, 24.0 + bob)
            w_mid = proj.pt(90.0 + wk * 6.0, side * 26.0, 24.0 + bob)
            w_end = proj.pt(84.0 + wk * 12.0, side * (46.0 + 3.0 * scurry), 22.0 + bob)
            parts.append(
                f'<path d="M {_fmt(w0[0])},{_fmt(w0[1])} Q {_fmt(w_mid[0])},{_fmt(w_mid[1])} {_fmt(w_end[0])},{_fmt(w_end[1])}" '
                f'fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round"/>'
            )

    # Rosy twitching nose tip
    parts.append(f'<circle cx="{_fmt(nose[0])}" cy="{_fmt(nose[1])}" r="5.2" fill="{MUSHIKA_EAR_PINK}" stroke="{INK}" stroke-width="1.8"/>')

    # 7. Mounted Rider (Ganesha by default)
    if rider:
        parts.append(_draw_mounted_rider(rider, proj, -10.0, 0.0, 34.0 + bob, phase, tag, scale_mod=0.92))

    return "".join(parts)


# ---------------------------------------------------------------------------
# Vahana 8: MAKARA (Ganga / Varuna mounted) — Curled Snout, Golden-Jade Scalloped
# Dorsal Scales, 3-Lobed Tail Fin & Warm-Indigo V-Wake Ripples (ZERO Cold Cyan!)
# ---------------------------------------------------------------------------

def _draw_makara(
    proj: _VahanaProj,
    phase: float,
    action: str,
    altitude: float,
    rider: Optional[str],
    tag: str,
) -> str:
    parts: List[str] = []
    swim = math.sin(phase * math.tau)
    swim_c = math.cos(phase * math.tau)
    surge_boost = 1.35 if action == "water_surge" else 1.0
    bob = 3.0 * swim

    # 1. Warm-indigo water V-wake ripples slicing backward from Makara's snout & flanks
    for k in range(4):
        wt = (phase + k * 0.25) % 1.0
        for side in (-1, 1):
            p_bow = proj.pt_nobank(94.0 - 28.0 * wt, side * (10.0 + 10.0 * wt), 0.0)
            p_mid = proj.pt_nobank(-12.0 - 46.0 * wt, side * (58.0 + 42.0 * wt), 0.0)
            p_aft = proj.pt_nobank(-136.0 - 52.0 * wt, side * (104.0 + 58.0 * wt), 0.0)
            op = 0.68 * (1.0 - wt)
            parts.append(
                f'<path d="M {_fmt(p_bow[0])},{_fmt(p_bow[1])} Q {_fmt(p_mid[0])},{_fmt(p_mid[1])} {_fmt(p_aft[0])},{_fmt(p_aft[1])}" '
                f'fill="none" stroke="{POND_RIPPLE}" stroke-width="{_fmt((4.2 - 2.0 * wt) * surge_boost)}" '
                f'stroke-linecap="round" opacity="{_fmt(op)}"/>'
            )
            if k % 2 == 0:
                parts.append(
                    f'<path d="M {_fmt(p_bow[0])},{_fmt(p_bow[1])} Q {_fmt(p_mid[0])},{_fmt(p_mid[1])} {_fmt(p_aft[0])},{_fmt(p_aft[1])}" '
                    f'fill="none" stroke="{CREAM}" stroke-width="1.8" stroke-linecap="round" opacity="{_fmt(op * 0.62)}"/>'
                )

    # 2. Submerged dark warm-plum/indigo shadow under Makara
    sh_c = proj.pt_nobank(-6.0, 8.0, 0.0)
    sh_rx, sh_ry = proj.ellipse_radii(118.0, 44.0, 0.0)
    parts.append(
        f'<ellipse cx="{_fmt(sh_c[0])}" cy="{_fmt(sh_c[1])}" rx="{_fmt(sh_rx)}" ry="{_fmt(sh_ry)}" '
        f'fill="{SHADOW_PLUM}" opacity="0.28"/>'
    )

    # 3. Four webbed aquatic paddles stroking through the warm-indigo water
    for lx3, ly3, ph_s in [(-34.0, -34.0, 0.0), (36.0, -32.0, 0.5), (-34.0, 34.0, 0.5), (36.0, 32.0, 0.0)]:
        st = 14.0 * math.sin((phase + ph_s) * math.tau)
        p0 = proj.pt(lx3, ly3 * 0.72, 16.0 + bob)
        p1 = proj.pt(lx3 - 10.0 + st, ly3 * 1.48, 8.0 + bob)
        p2 = proj.pt(lx3 - 26.0 + st * 0.7, ly3 * 1.18, 6.0 + bob)
        parts.append(
            f'<polygon points="{_poly_pts([p0, p1, p2])}" '
            f'fill="{MAKARA_JADE_DARK}" stroke="{INK}" stroke-width="2.1" stroke-linejoin="round"/>'
        )
        parts.append(
            f'<line x1="{_fmt(p0[0])}" y1="{_fmt(p0[1])}" x2="{_fmt(p1[0])}" y2="{_fmt(p1[1])}" '
            f'stroke="{MAKARA_GOLD_SCALE}" stroke-width="2.0" stroke-linecap="round"/>'
        )

    # 4. Sinuous undulating aquatic tail & 3-lobed lotus tail fin
    tail_sway1 = 16.0 * swim
    tail_sway2 = -22.0 * swim_c
    t_root = proj.pt(-56.0, tail_sway1 * 0.35, 18.0 + bob)
    t_mid = proj.pt(-102.0, tail_sway1, 16.0 + bob)
    t_tip = proj.pt(-140.0, tail_sway2, 16.0 + bob)
    parts.append(
        f'<path d="M {_fmt(t_root[0])},{_fmt(t_root[1])} Q {_fmt(t_mid[0])},{_fmt(t_mid[1])} {_fmt(t_tip[0])},{_fmt(t_tip[1])}" '
        f'fill="none" stroke="{INK}" stroke-width="22.0" stroke-linecap="round"/>'
    )
    parts.append(
        f'<path d="M {_fmt(t_root[0])},{_fmt(t_root[1])} Q {_fmt(t_mid[0])},{_fmt(t_mid[1])} {_fmt(t_tip[0])},{_fmt(t_tip[1])}" '
        f'fill="none" stroke="{MAKARA_JADE}" stroke-width="16.5" stroke-linecap="round"/>'
    )
    # 3-lobed tail fin (left fluke, central lotus lobe, right fluke)
    for lobe_idx, (lx_off, ly_off, l_col) in enumerate([
        (-36.0, -34.0, MAKARA_JADE_LIGHT),
        (-46.0, 0.0, MAKARA_GOLD_SCALE),
        (-36.0, 34.0, MAKARA_JADE_LIGHT),
    ]):
        f_a = proj.pt(-136.0, tail_sway2, 16.0 + bob)
        f_c = proj.pt(-140.0 + lx_off * 0.65, tail_sway2 + ly_off * 0.72, 18.0 + bob)
        f_tip = proj.pt(-140.0 + lx_off, tail_sway2 + ly_off, 14.0 + bob)
        f_b = proj.pt(-146.0 + lx_off * 0.4, tail_sway2 + ly_off * 0.25, 14.0 + bob)
        parts.append(
            f'<path d="M {_fmt(f_a[0])},{_fmt(f_a[1])} Q {_fmt(f_c[0])},{_fmt(f_c[1])} {_fmt(f_tip[0])},{_fmt(f_tip[1])} '
            f'Q {_fmt(f_b[0])},{_fmt(f_b[1])} {_fmt(f_a[0])},{_fmt(f_a[1])} Z" '
            f'fill="{l_col}" stroke="{INK}" stroke-width="2.1" stroke-linejoin="round"/>'
        )

    # 5. Muscular aquatic torso with golden-jade scalloped dorsal scales
    body = proj.pt(0.0, 0.0, 22.0 + bob)
    brx, bry = proj.ellipse_radii(72.0, 36.0, 22.0 + bob)
    parts.append(
        f'<ellipse cx="{_fmt(body[0])}" cy="{_fmt(body[1])}" rx="{_fmt(brx)}" ry="{_fmt(bry)}" '
        f'fill="url(#{tag}_makara_body)" stroke="{INK}" stroke-width="2.6"/>'
    )
    # Overlapping golden-jade scalloped dorsal scales down the spine & flanks
    for sx3 in (-54.0, -36.0, -18.0, 0.0, 18.0, 36.0):
        for side in (-1, 0, 1):
            sy3 = side * 16.0
            sc_p = proj.pt(sx3, sy3, 27.0 + bob)
            srx, sry = proj.ellipse_radii(11.0, 8.5, 27.0 + bob)
            sc_col = MAKARA_GOLD_SCALE if side == 0 else MAKARA_JADE_LIGHT
            parts.append(
                f'<ellipse cx="{_fmt(sc_p[0])}" cy="{_fmt(sc_p[1])}" rx="{_fmt(srx)}" ry="{_fmt(max(sry, 5.5))}" '
                f'fill="{sc_col}" stroke="{INK}" stroke-width="1.6"/>'
            )

    # 6. Crimson-gold lotus saddle pad mid-back
    sad = proj.pt(-8.0, 0.0, 30.0 + bob)
    sdx, sdy = proj.ellipse_radii(30.0, 24.0, 30.0 + bob)
    parts.append(
        f'<ellipse cx="{_fmt(sad[0])}" cy="{_fmt(sad[1])}" rx="{_fmt(sdx)}" ry="{_fmt(sdy)}" '
        f'fill="{CRIMSON}" stroke="{GOLD_BRIGHT}" stroke-width="2.5"/>'
    )

    # 7. Iconic Makara head, scalloped gill-frills & curled upward trunk-snout
    hd = proj.pt(68.0, 0.0, 28.0 + bob)
    hdrx, hdry = proj.ellipse_radii(28.0, 24.0, 28.0 + bob)
    parts.append(
        f'<ellipse cx="{_fmt(hd[0])}" cy="{_fmt(hd[1])}" rx="{_fmt(hdrx)}" ry="{_fmt(max(hdry, 17.0))}" '
        f'fill="{MAKARA_JADE}" stroke="{INK}" stroke-width="2.5"/>'
    )
    # Cheek gill-frills & golden brow ridges
    for side in (-1, 1):
        gf0 = proj.pt(52.0, side * 19.0, 28.0 + bob)
        gf1 = proj.pt(38.0, side * 36.0, 30.0 + bob)
        gf2 = proj.pt(60.0, side * 30.0, 28.0 + bob)
        parts.append(
            f'<polygon points="{_poly_pts([gf0, gf1, gf2])}" '
            f'fill="{MAKARA_GOLD_SCALE}" stroke="{INK}" stroke-width="1.9" stroke-linejoin="round"/>'
        )
        ey = proj.pt(74.0, side * 12.0, 34.0 + bob)
        parts.append(f'<circle cx="{_fmt(ey[0])}" cy="{_fmt(ey[1])}" r="4.2" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.6"/>')
        parts.append(f'<circle cx="{_fmt(ey[0] + 1.0 * proj.facing)}" cy="{_fmt(ey[1])}" r="1.9" fill="{INK}"/>')

    # Curled mythological Makara snout spiraling upward-forward
    sn0 = proj.pt(88.0, 0.0, 26.0 + bob)
    sn1 = proj.pt(118.0, 4.0 * swim, 28.0 + bob)
    sn2 = proj.pt(126.0, -6.0 * swim, 46.0 + bob)
    sn3 = proj.pt(108.0, -3.0 * swim, 50.0 + bob)
    parts.append(
        f'<path d="M {_fmt(sn0[0])},{_fmt(sn0[1])} C {_fmt(sn1[0])},{_fmt(sn1[1])} {_fmt(sn2[0])},{_fmt(sn2[1])} {_fmt(sn3[0])},{_fmt(sn3[1])}" '
        f'fill="none" stroke="{INK}" stroke-width="14.0" stroke-linecap="round"/>'
    )
    parts.append(
        f'<path d="M {_fmt(sn0[0])},{_fmt(sn0[1])} C {_fmt(sn1[0])},{_fmt(sn1[1])} {_fmt(sn2[0])},{_fmt(sn2[1])} {_fmt(sn3[0])},{_fmt(sn3[1])}" '
        f'fill="none" stroke="{MAKARA_JADE_LIGHT}" stroke-width="9.4" stroke-linecap="round"/>'
    )
    parts.append(f'<circle cx="{_fmt(sn3[0])}" cy="{_fmt(sn3[1])}" r="4.8" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.6"/>')

    # 8. Mounted Rider (Ganga by default, or Varuna)
    if rider:
        parts.append(_draw_mounted_rider(rider, proj, -8.0, 0.0, 30.0 + bob, phase, tag, scale_mod=0.92))

    return "".join(parts)


# ---------------------------------------------------------------------------
# Vahana 9: ULUKA (Lakshmi mounted) — Broad Silent Barred Wingspan, Tufted Brow
# Feathers, Golden Talons & Altitude Shadow
# ---------------------------------------------------------------------------

def _draw_uluka(
    proj: _VahanaProj,
    phase: float,
    action: str,
    altitude: float,
    rider: Optional[str],
    tag: str,
) -> str:
    parts: List[str] = []
    sh_flap = math.sin(phase * math.tau)
    wr_flap = math.sin((phase - 0.14) * math.tau)
    tip_lag = math.sin((phase - 0.26) * math.tau)
    body_bob = -5.5 * sh_flap

    # 1. Sculpted altitude-offset owl cloud shadow drifting below
    alt_c = _safe_float(altitude, 0.60, 0.05, 1.0)
    sh_dx = -32.0 - 46.0 * alt_c
    sh_dy = 44.0 + 60.0 * alt_c
    sh_sc = max(0.52, 0.94 - 0.32 * alt_c)
    sh_op = max(0.16, 0.34 - 0.14 * alt_c)
    s_c = proj.pt_nobank(sh_dx, sh_dy, 0.0)
    srx, sry = proj.ellipse_radii(104.0 * sh_sc, 174.0 * sh_sc, 0.0)
    parts.append(
        f'<ellipse cx="{_fmt(s_c[0])}" cy="{_fmt(s_c[1])}" rx="{_fmt(srx)}" ry="{_fmt(sry)}" '
        f'fill="{SHADOW_PLUM}" opacity="{_fmt(sh_op)}"/>'
    )

    # 2. Cloud-piercing warm-gold & cream silent-glide wind-ribbons off owl wingtips
    z_tip_ref = 34.0 + body_bob + tip_lag * 32.0
    parts.append(
        _draw_cloud_piercing_trails(
            proj,
            wt_l=(-6.0, -186.0, z_tip_ref),
            wt_r=(-6.0, 186.0, z_tip_ref),
            tail_pt=(-94.0, 0.0, 24.0 + body_bob),
            phase=phase,
            intensity=0.88,
            warm_gold=True,
        )
    )

    # 3. Organic multi-joint broad rounded barred owl wings (NO floating oval dots!)
    def _owl_wing(side: int) -> str:
        wp: List[str] = []
        z0 = 34.0 + body_bob
        z_sh = z0 + sh_flap * 14.0
        z_wr = z0 + wr_flap * 26.0 + 4.0
        z_tp = z0 + tip_lag * 34.0 + 2.0

        w_root = proj.pt(32.0, side * 20.0, z_sh)
        w_elbow = proj.pt(48.0, side * 86.0, z_wr)
        w_wrist = proj.pt(34.0, side * 148.0, z_wr * 0.75 + z_tp * 0.25)
        w_tip = proj.pt(0.0, side * 192.0, z_tp)
        w_tr1 = proj.pt(-56.0, side * 148.0, z_tp - 5.0)
        w_tr2 = proj.pt(-64.0, side * 84.0, z_wr - 6.0)
        w_back = proj.pt(-42.0, side * 20.0, z_sh - 4.0)

        # 3a. 6 Broad rounded silent primary owl flight feathers fanning smoothly at wingtip
        for i in range(6):
            u = i / 5.0
            lag_i = math.sin((phase - 0.18 - 0.11 * (1.0 - u)) * math.tau)
            bx = 14.0 - 52.0 * u
            by = side * (176.0 - 46.0 * u)
            bz = z_wr * (0.30 + 0.55 * u) + z_tp * (0.70 - 0.55 * u)
            fx = bx - (32.0 - 8.0 * u)
            fy = by + side * (34.0 * (1.0 - u * 0.65))
            fz = bz + lag_i * 8.0 * (1.0 - 0.4 * u) - 2.0
            p_b1 = proj.pt(bx + 10.0, by - side * 4.0, bz + 1.0)
            p_b2 = proj.pt(bx - 10.0, by - side * 6.0, bz - 1.5)
            p_c1 = proj.pt((bx + fx) * 0.5 + 10.0, (by + fy) * 0.5 + side * 8.0, (bz + fz) * 0.5 + 1.5)
            p_c2 = proj.pt((bx + fx) * 0.5 - 9.0, (by + fy) * 0.5 - side * 6.0, (bz + fz) * 0.5 - 1.0)
            p_tip = proj.pt(fx, fy, fz)
            fcol = OWL_CREAM if i % 2 == 0 else OWL_BUFF
            wp.append(
                f'<path d="M {_fmt(p_b1[0])},{_fmt(p_b1[1])} Q {_fmt(p_c1[0])},{_fmt(p_c1[1])} {_fmt(p_tip[0])},{_fmt(p_tip[1])} '
                f'Q {_fmt(p_c2[0])},{_fmt(p_c2[1])} {_fmt(p_b2[0])},{_fmt(p_b2[1])} Z" '
                f'fill="{fcol}" stroke="{INK}" stroke-width="1.9" stroke-linejoin="round"/>'
            )
            # Dark barred band across outer primary tip
            p_bar = proj.pt(bx * 0.35 + fx * 0.65, by * 0.35 + fy * 0.65, bz * 0.35 + fz * 0.65)
            wp.append(
                f'<circle cx="{_fmt(p_bar[0])}" cy="{_fmt(p_bar[1])}" r="2.8" fill="{OWL_DARK}" opacity="0.72"/>'
            )

        # 3b. Broad curved owl wing airfoil membrane
        wp.append(
            f'<path d="M {_fmt(w_root[0])},{_fmt(w_root[1])} '
            f'Q {_fmt(w_elbow[0])},{_fmt(w_elbow[1])} {_fmt(w_wrist[0])},{_fmt(w_wrist[1])} '
            f'Q {_fmt((w_wrist[0]+w_tip[0])*0.55)},{_fmt((w_wrist[1]+w_tip[1])*0.48)} {_fmt(w_tip[0])},{_fmt(w_tip[1])} '
            f'Q {_fmt(w_tr1[0])},{_fmt(w_tr1[1])} {_fmt(w_tr2[0])},{_fmt(w_tr2[1])} '
            f'Q {_fmt(w_back[0])},{_fmt(w_back[1])} {_fmt(w_back[0])},{_fmt(w_back[1])} Z" '
            f'fill="url(#{tag}_owl_wing)" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
        )
        # 3c. Signature concentric barred owl plumage arcs following wing camber
        for b_idx, (bx_f, bx_b, by_s, b_col) in enumerate([
            (30.0, -48.0, 62.0, OWL_UMBER),
            (28.0, -54.0, 102.0, OWL_DARK),
            (18.0, -44.0, 140.0, OWL_UMBER),
        ]):
            zb = z_sh * (1.0 - 0.32 * b_idx) + z_tp * (0.32 * b_idx)
            b0 = proj.pt(bx_f, side * by_s, zb + 1.5)
            bm = proj.pt((bx_f + bx_b) * 0.5, side * (by_s + 16.0), zb + 1.0)
            b1 = proj.pt(bx_b, side * by_s, zb - 1.5)
            wp.append(
                f'<path d="M {_fmt(b0[0])},{_fmt(b0[1])} Q {_fmt(bm[0])},{_fmt(bm[1])} {_fmt(b1[0])},{_fmt(b1[1])}" '
                f'fill="none" stroke="{b_col}" stroke-width="5.0" stroke-linecap="round" opacity="0.76"/>'
            )
        # Soft cream leading-edge silent-comb highlight
        wp.append(
            f'<path d="M {_fmt(w_root[0])},{_fmt(w_root[1])} Q {_fmt(w_elbow[0])},{_fmt(w_elbow[1])} {_fmt(w_wrist[0])},{_fmt(w_wrist[1])}" '
            f'fill="none" stroke="{CREAM}" stroke-width="2.6" stroke-linecap="round" opacity="0.78"/>'
        )
        return "".join(wp)

    parts.append(_owl_wing(-1))

    # 4. Rounded 7-feather barred owl tail fan with dynamic spread
    z_tail = 26.0 + body_bob
    t_spread = 36.0 + 6.0 * math.sin(phase * math.tau)
    for k in range(-3, 4):
        frac = k / 3.0
        p0 = proj.pt(-38.0, frac * 10.0, z_tail)
        p1 = proj.pt(-92.0 + abs(k) * 5.5, frac * t_spread - 6.5, z_tail - 3.0)
        p2 = proj.pt(-92.0 + abs(k) * 5.5, frac * t_spread + 6.5, z_tail - 3.0)
        parts.append(
            f'<polygon points="{_poly_pts([p0, p1, p2])}" '
            f'fill="{OWL_BUFF if k % 2 == 0 else OWL_UMBER}" stroke="{INK}" stroke-width="1.9" stroke-linejoin="round"/>'
        )

    # 5. Golden talons visible beneath flanks
    for side in (-1, 1):
        tal = proj.pt(12.0, side * 28.0, 14.0 + body_bob)
        for tc in (-1, 0, 1):
            t_tip = proj.pt(26.0 + tc * 3.0, side * (32.0 + tc * 4.5), 10.0 + body_bob)
            parts.append(
                f'<line x1="{_fmt(tal[0])}" y1="{_fmt(tal[1])}" x2="{_fmt(t_tip[0])}" y2="{_fmt(t_tip[1])}" '
                f'stroke="{INK}" stroke-width="4.6" stroke-linecap="round"/>'
            )
            parts.append(
                f'<line x1="{_fmt(tal[0])}" y1="{_fmt(tal[1])}" x2="{_fmt(t_tip[0])}" y2="{_fmt(t_tip[1])}" '
                f'stroke="{OWL_TALON}" stroke-width="2.5" stroke-linecap="round"/>'
            )

    # 6. Plump warm-cream owl torso & crimson-gold velvet saddle pad
    bd = proj.pt(2.0, 0.0, 34.0 + body_bob)
    brx, bry = proj.ellipse_radii(49.0, 33.0, 34.0 + body_bob)
    parts.append(
        f'<ellipse cx="{_fmt(bd[0])}" cy="{_fmt(bd[1])}" rx="{_fmt(brx)}" ry="{_fmt(bry)}" '
        f'fill="{OWL_CREAM}" stroke="{INK}" stroke-width="2.6"/>'
    )
    sad = proj.pt(-4.0, 0.0, 38.0 + body_bob)
    srx, sry = proj.ellipse_radii(29.0, 24.0, 38.0 + body_bob)
    parts.append(
        f'<ellipse cx="{_fmt(sad[0])}" cy="{_fmt(sad[1])}" rx="{_fmt(srx)}" ry="{_fmt(sry)}" '
        f'fill="{CRIMSON}" stroke="{GOLD_BRIGHT}" stroke-width="2.5"/>'
    )

    # 7. Broad owl head, heart-shaped facial disc, tufted brow feathers & curved golden beak
    hd = proj.pt(56.0, 0.0, 44.0 + body_bob)
    hrx, hry = proj.ellipse_radii(25.0, 26.0, 44.0 + body_bob)
    parts.append(
        f'<ellipse cx="{_fmt(hd[0])}" cy="{_fmt(hd[1])}" rx="{_fmt(hrx)}" ry="{_fmt(max(hry, 18.5))}" '
        f'fill="{OWL_CREAM}" stroke="{INK}" stroke-width="2.5"/>'
    )
    # Prominent swept tufted brow feathers (ear-tufts)
    for side in (-1, 1):
        tf0 = proj.pt(52.0, side * 14.0, 52.0 + body_bob)
        tf1 = proj.pt(34.0, side * 36.0, 59.0 + body_bob)
        tf2 = proj.pt(44.0, side * 18.0, 48.0 + body_bob)
        parts.append(
            f'<polygon points="{_poly_pts([tf0, tf1, tf2])}" '
            f'fill="{OWL_UMBER}" stroke="{INK}" stroke-width="2.0" stroke-linejoin="round"/>'
        )
        # Facial disc rim & luminous golden-amber owl eyes
        ey = proj.pt(68.0, side * 10.5, 45.0 + body_bob)
        parts.append(f'<circle cx="{_fmt(ey[0])}" cy="{_fmt(ey[1])}" r="7.4" fill="{OWL_BUFF}" opacity="0.55"/>')
        parts.append(f'<circle cx="{_fmt(ey[0])}" cy="{_fmt(ey[1])}" r="5.5" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.8"/>')
        parts.append(f'<circle cx="{_fmt(ey[0] + 1.0 * proj.facing)}" cy="{_fmt(ey[1])}" r="2.5" fill="{INK}"/>')
    bk_l = proj.pt(74.0, -5.0, 42.0 + body_bob)
    bk_r = proj.pt(74.0, 5.0, 42.0 + body_bob)
    bk_t = proj.pt(89.0, 0.0, 38.0 + body_bob)
    parts.append(
        f'<polygon points="{_poly_pts([bk_l, bk_t, bk_r])}" '
        f'fill="{OWL_TALON}" stroke="{INK}" stroke-width="1.9" stroke-linejoin="round"/>'
    )

    # 8. Near wing
    parts.append(_owl_wing(1))

    # 9. Perspective-locked Mounted Rider (Lakshmi by default)
    if rider:
        parts.append(_draw_mounted_rider(rider, proj, -4.0, 0.0, 38.0 + body_bob, phase, tag, scale_mod=0.92))

    return "".join(parts)


# ---------------------------------------------------------------------------
# Vahana 10: ASHVA / UCHCHAIHSHRAVAS (Royal Warrior mounted) — Top-Down Arched Neck,
# Flowing Mane/Tail & 4-Beat Gallop Hoof-Dust Arcs
# ---------------------------------------------------------------------------

def _draw_ashva(
    proj: _VahanaProj,
    phase: float,
    action: str,
    altitude: float,
    rider: Optional[str],
    tag: str,
) -> str:
    parts: List[str] = []
    # Rhythmic 4-beat spine-flex gallop cycle
    gallop = math.sin(phase * math.tau)
    gallop_c = math.cos(phase * math.tau)
    ear_lag = math.sin((phase - 0.14) * math.tau)
    leap_z = max(0.0, gallop) * 15.0
    spine_stretch = 1.0 + 0.12 * gallop
    arch_z = 5.5 * math.sin((phase - 0.10) * math.tau)
    y_hind = 6.5 * gallop_c
    y_mid = -4.0 * gallop_c
    y_head = 5.5 * math.sin((phase + 0.14) * math.tau)

    # 1. Grounded warm-plum shadow
    sh_c = proj.pt_nobank(-2.0, 12.0 + y_mid * 0.3, 0.0)
    sh_rx, sh_ry = proj.ellipse_radii(104.0 * spine_stretch, 42.0, 0.0)
    parts.append(
        f'<ellipse cx="{_fmt(sh_c[0])}" cy="{_fmt(sh_c[1])}" rx="{_fmt(sh_rx)}" ry="{_fmt(sh_ry)}" '
        f'fill="{SHADOW_PLUM}" opacity="0.28"/>'
    )

    # 2. 4-Beat Gallop Warm-Ochre Contact Dust Wakes (strictly capped opacity <= 0.36)
    hoof_beats = [
        (-62.0, -24.0, 0.00),
        (-56.0, 24.0, 0.25),
        (52.0, -24.0, 0.55),
        (58.0, 24.0, 0.80),
    ]
    parts.append(_draw_quadruped_dust_wake(proj, contact_pts=hoof_beats, phase=phase, scale_r=1.08))

    # 3. Four muscular 4-beat galloping legs with razor-sharp hooves & golden fetlock bands
    for lx3, ly3, beat_off in hoof_beats:
        ph_b = (phase + beat_off) * math.tau
        sw = 28.0 * math.sin(ph_b)
        lz = max(0.0, math.sin(ph_b)) * 18.0
        y_hip_off = y_hind * 0.5 if lx3 < 0 else y_head * 0.3
        p0 = proj.pt(lx3 * spine_stretch, ly3 * 0.82 + y_hip_off, 34.0 + leap_z)
        p1 = proj.pt(lx3 * spine_stretch + sw * 0.55, ly3 + y_hip_off * 0.6, 17.0 + leap_z * 0.5 + lz * 0.5)
        p2 = proj.pt(lx3 * spine_stretch + sw, ly3 + y_hip_off * 0.3, lz)
        parts.append(
            f'<path d="M {_fmt(p0[0])},{_fmt(p0[1])} Q {_fmt(p1[0])},{_fmt(p1[1])} {_fmt(p2[0])},{_fmt(p2[1])}" '
            f'fill="none" stroke="{INK}" stroke-width="14.0" stroke-linecap="round"/>'
        )
        parts.append(
            f'<path d="M {_fmt(p0[0])},{_fmt(p0[1])} Q {_fmt(p1[0])},{_fmt(p1[1])} {_fmt(p2[0])},{_fmt(p2[1])}" '
            f'fill="none" stroke="{ASHVA_IVORY}" stroke-width="9.4" stroke-linecap="round"/>'
        )
        parts.append(f'<ellipse cx="{_fmt(p2[0])}" cy="{_fmt(p2[1])}" rx="6.8" ry="5.0" fill="{INK_SOFT}" stroke="{INK}" stroke-width="1.7"/>')
        parts.append(f'<circle cx="{_fmt(p2[0] - 2.0 * proj.facing)}" cy="{_fmt(p2[1] - 3.0)}" r="3.2" fill="{GOLD_BRIGHT}"/>')

    # 4. Flowing celestial tail streaming in layered golden-cream S-ribbons
    tw = 16.0 * gallop_c
    t0 = proj.pt(-66.0 * spine_stretch, y_hind * 0.7, 38.0 + leap_z)
    t1 = proj.pt(-110.0 * spine_stretch, -15.0 + tw, 36.0 + leap_z)
    t2 = proj.pt(-154.0 * spine_stretch, 14.0 - tw * 0.85, 30.0 + leap_z)
    parts.append(
        f'<path d="M {_fmt(t0[0])},{_fmt(t0[1])} Q {_fmt(t1[0])},{_fmt(t1[1])} {_fmt(t2[0])},{_fmt(t2[1])} '
        f'Q {_fmt(t1[0] + 6 * proj.facing)},{_fmt(t1[1] + 16)} {_fmt(t0[0])},{_fmt(t0[1] + 8)} Z" '
        f'fill="{ASHVA_MANE}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
    )
    parts.append(
        f'<path d="M {_fmt(t0[0])},{_fmt(t0[1])} Q {_fmt(t1[0])},{_fmt(t1[1] + 4)} {_fmt(t2[0])},{_fmt(t2[1] + 2)}" '
        f'fill="none" stroke="{CREAM}" stroke-width="2.6" stroke-linecap="round" opacity="0.82"/>'
    )

    # 5. Sleek spine-flexing equine torso & royal crimson-gold battle caparison
    mid_z = 42.0 + leap_z + arch_z * 0.6
    body = proj.pt(0.0, y_mid, mid_z)
    brx, bry = proj.ellipse_radii(73.0 * spine_stretch, 32.0, mid_z)
    parts.append(
        f'<ellipse cx="{_fmt(body[0])}" cy="{_fmt(body[1])}" rx="{_fmt(brx)}" ry="{_fmt(bry)}" '
        f'fill="{ASHVA_IVORY}" stroke="{INK}" stroke-width="2.6"/>'
    )
    parts.append(
        f'<ellipse cx="{_fmt(body[0] - 8 * proj.facing)}" cy="{_fmt(body[1] + 4)}" '
        f'rx="{_fmt(brx * 0.78)}" ry="{_fmt(bry * 0.72)}" fill="{ASHVA_SHADE}" opacity="0.48"/>'
    )
    # Royal crimson-gold battle barding / saddle cloth + swaying golden hem bells
    j_z = mid_z + 3.0
    j_pts = [
        proj.pt(-38.0 * spine_stretch, -30.0 + y_mid, j_z),
        proj.pt(24.0 * spine_stretch, -31.0 + y_mid, j_z + 1.0),
        proj.pt(26.0 * spine_stretch, 31.0 + y_mid, j_z + 1.0),
        proj.pt(-36.0 * spine_stretch, 30.0 + y_mid, j_z),
    ]
    parts.append(
        f'<polygon points="{_poly_pts(j_pts)}" '
        f'fill="{ASHVA_CAPARISON}" stroke="{GOLD_BRIGHT}" stroke-width="2.6" stroke-linejoin="round"/>'
    )
    for b_idx, bx3 in enumerate((-26.0, -6.0, 14.0)):
        b_sw = 4.8 * math.sin((phase - 0.14 - b_idx * 0.08) * math.tau)
        bp = proj.pt(bx3 * spine_stretch + b_sw, 33.0 + y_mid, j_z - 4.0)
        parts.append(f'<circle cx="{_fmt(bp[0])}" cy="{_fmt(bp[1])}" r="4.2" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.5"/>')

    # 6. Top-down arched equine neck, billowing golden mane & sculpted head
    n0 = proj.pt(48.0 * spine_stretch, y_mid * 0.5, 46.0 + leap_z + arch_z * 0.4)
    n1 = proj.pt(76.0 * spine_stretch, y_head * 0.75, 68.0 + leap_z + arch_z * 0.25)
    n2 = proj.pt(96.0 * spine_stretch, y_head, 60.0 + leap_z + arch_z * 0.2)
    parts.append(
        f'<path d="M {_fmt(n0[0])},{_fmt(n0[1])} Q {_fmt(n1[0])},{_fmt(n1[1])} {_fmt(n2[0])},{_fmt(n2[1])}" '
        f'fill="none" stroke="{INK}" stroke-width="24.0" stroke-linecap="round"/>'
    )
    parts.append(
        f'<path d="M {_fmt(n0[0])},{_fmt(n0[1])} Q {_fmt(n1[0])},{_fmt(n1[1])} {_fmt(n2[0])},{_fmt(n2[1])}" '
        f'fill="none" stroke="{ASHVA_IVORY}" stroke-width="18.5" stroke-linecap="round"/>'
    )
    # Flowing celestial mane locks streaming back with phase-lagged wave
    for mk in range(5):
        u = mk / 4.0
        m_wave = 10.0 * math.sin((phase - 0.12 - u * 0.15) * math.tau)
        mx0 = (48.0 + 36.0 * u) * spine_stretch
        my0 = y_mid * (1.0 - u) + y_head * u
        mz0 = 52.0 + 18.0 * math.sin(u * math.pi) + leap_z
        mp0 = proj.pt(mx0, my0, mz0)
        mp1 = proj.pt(mx0 - 28.0, my0 + (13.0 if mk % 2 == 0 else -13.0) + m_wave, mz0 - 4.0)
        parts.append(
            f'<path d="M {_fmt(mp0[0])},{_fmt(mp0[1])} Q {_fmt((mp0[0] + mp1[0]) * 0.5)},{_fmt(mp1[1] - 4)} {_fmt(mp1[0])},{_fmt(mp1[1])}" '
            f'fill="none" stroke="{INK}" stroke-width="7.4" stroke-linecap="round"/>'
        )
        parts.append(
            f'<path d="M {_fmt(mp0[0])},{_fmt(mp0[1])} Q {_fmt((mp0[0] + mp1[0]) * 0.5)},{_fmt(mp1[1] - 4)} {_fmt(mp1[0])},{_fmt(mp1[1])}" '
            f'fill="none" stroke="{ASHVA_MANE if mk % 2 == 0 else GOLD_BRIGHT}" stroke-width="4.4" stroke-linecap="round"/>'
        )

    # Sculpted equine head, swaying alert ears, golden bridle & muzzle
    hl = proj.pt(88.0 * spine_stretch, y_head - 13.0, 62.0 + leap_z)
    hr = proj.pt(88.0 * spine_stretch, y_head + 13.0, 62.0 + leap_z)
    muz = proj.pt(122.0 * spine_stretch, y_head, 52.0 + leap_z)
    parts.append(
        f'<polygon points="{_poly_pts([hl, muz, hr])}" '
        f'fill="{ASHVA_IVORY}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
    )
    br_l = proj.pt(104.0 * spine_stretch, y_head - 7.5, 57.0 + leap_z)
    br_r = proj.pt(104.0 * spine_stretch, y_head + 7.5, 57.0 + leap_z)
    parts.append(f'<line x1="{_fmt(br_l[0])}" y1="{_fmt(br_l[1])}" x2="{_fmt(br_r[0])}" y2="{_fmt(br_r[1])}" stroke="{GOLD_BRIGHT}" stroke-width="3.2"/>')
    for side in (-1, 1):
        ea0 = proj.pt(86.0 * spine_stretch, y_head + side * 10.0, 66.0 + leap_z)
        ea1 = proj.pt(75.0 * spine_stretch - 3.5 * ear_lag, y_head + side * (19.0 + 3.0 * ear_lag), 75.0 + leap_z)
        parts.append(f'<line x1="{_fmt(ea0[0])}" y1="{_fmt(ea0[1])}" x2="{_fmt(ea1[0])}" y2="{_fmt(ea1[1])}" stroke="{INK}" stroke-width="5.6" stroke-linecap="round"/>')
        parts.append(f'<line x1="{_fmt(ea0[0])}" y1="{_fmt(ea0[1])}" x2="{_fmt(ea1[0])}" y2="{_fmt(ea1[1])}" stroke="{ASHVA_IVORY}" stroke-width="3.0" stroke-linecap="round"/>')
        ey = proj.pt(96.0 * spine_stretch, y_head + side * 9.0, 60.0 + leap_z)
        parts.append(f'<circle cx="{_fmt(ey[0])}" cy="{_fmt(ey[1])}" r="2.4" fill="{INK}"/>')

    # 7. Mounted Rider strictly locked to spine-flex saddle (Royal Warrior by default)
    if rider:
        parts.append(_draw_mounted_rider(rider, proj, -8.0, y_mid, j_z + 1.0, phase, tag, scale_mod=0.94))

    return "".join(parts)


# ---------------------------------------------------------------------------
# Vahana 11: PUSHPAKA VIMANA (Rama & Sita mounted) — Blooming Lotus-Gold Hull,
# Articulated Twin Wing Vanes, Open-Air Pavilion & Cloud-Piercing Trails
# ---------------------------------------------------------------------------

def _draw_pushpaka_vimana(
    proj: _VahanaProj,
    phase: float,
    action: str,
    altitude: float,
    rider: Optional[str],
    tag: str,
) -> str:
    parts: List[str] = []
    gl = math.sin(phase * math.tau)
    sh_flap = math.sin(phase * math.tau)
    wr_flap = math.sin((phase - 0.14) * math.tau)
    tip_flap = math.sin((phase - 0.26) * math.tau)
    hover_bob = 5.0 * gl

    # 1. Two-tier altitude drop shadow cast onto the Swarga cloud sea below
    parts.append(
        _draw_cloud_sea_drop_shadow(
            proj,
            altitude=altitude,
            rx_base=134.0,
            ry_base=158.0,
            phase=phase,
            avian_silhouette=False,
        )
    )

    # 2. Curved orbital wingtip slipstream ribbons + drifting lotus petals
    sp_l, sw_l, lz_l = proj.wing_bank_asym(-1)
    sp_r, sw_r, lz_r = proj.wing_bank_asym(1)
    z_tip_ref = 30.0 + hover_bob + tip_flap * 16.0
    parts.append(
        _draw_cloud_piercing_trails(
            proj,
            wt_l=(-24.0 + sw_l, -178.0 * sp_l, z_tip_ref + lz_l),
            wt_r=(-24.0 + sw_r, 178.0 * sp_r, z_tip_ref + lz_r),
            tail_pt=(-122.0, 0.0, 22.0 + hover_bob),
            phase=phase,
            intensity=1.14,
            warm_gold=True,
        )
    )
    # Drifting sacred rose-lotus petals trailing behind Pushpaka Vimana
    for k in range(6):
        pt_t = (phase + k * 0.167) % 1.0
        px3 = -96.0 - 110.0 * pt_t
        py3 = ((k % 3) - 1) * 34.0 + 14.0 * math.sin(phase * math.tau + k * 1.1)
        pz3 = 22.0 + hover_bob - 10.0 * pt_t
        pp = proj.pt(px3, py3, pz3)
        parts.append(
            f'<ellipse cx="{_fmt(pp[0])}" cy="{_fmt(pp[1])}" rx="5.5" ry="3.2" '
            f'fill="{VIMANA_LOTUS if k % 2 == 0 else VIMANA_LOTUS_LIGHT}" '
            f'stroke="{INK_SOFT}" stroke-width="1.0" opacity="{_fmt(0.86 * (1.0 - pt_t))}"/>'
        )

    # 3. Warm-gold celestial levitation aura beneath keel
    au = proj.pt(0.0, 0.0, 12.0 + hover_bob)
    arx, ary = proj.ellipse_radii(92.0, 66.0, 12.0 + hover_bob)
    parts.append(
        f'<ellipse cx="{_fmt(au[0])}" cy="{_fmt(au[1])}" rx="{_fmt(arx)}" ry="{_fmt(ary)}" '
        f'fill="url(#{tag}_combat_glow)" opacity="0.72"/>'
    )

    # 4. Articulated twin celestial swan-wing stabilizer vanes with asymmetric bank perspective
    def _vimana_wing(side: int) -> str:
        wp: List[str] = []
        sp_m, sw_x, lz_b = proj.wing_bank_asym(side)
        z0 = 26.0 + hover_bob
        z_sh = z0 + sh_flap * 8.0
        z_wr = z0 + wr_flap * 15.0 + 5.0 + lz_b * 0.62
        z_tp = z0 + tip_flap * 21.0 + 3.0 + lz_b

        j_root = proj.pt(28.0, side * 46.0, z_sh)
        j_elbow = proj.pt(36.0 + sw_x * 0.35, side * (102.0 * sp_m), z_wr)
        j_wrist = proj.pt(14.0 + sw_x * 0.70, side * (148.0 * sp_m), z_wr * 0.75 + z_tp * 0.25)
        j_tip = proj.pt(-26.0 + sw_x, side * (180.0 * sp_m), z_tp)
        t_out = proj.pt(-64.0 + sw_x * 0.72, side * (136.0 * sp_m), z_tp - 4.0)
        t_mid = proj.pt(-72.0 + sw_x * 0.35, side * (86.0 * sp_m), z_wr - 4.0)
        t_root = proj.pt(-56.0, side * 44.0, z_sh - 3.0)

        # 6 sculpted ivory-and-gold celestial wing plumes with tip lag
        for i in range(6):
            u = i / 5.0
            lag_i = math.sin((phase - 0.16 - 0.10 * (1.0 - u)) * math.tau)
            bx = 4.0 - 52.0 * u + sw_x * (1.0 - 0.35 * u)
            by = side * ((158.0 - 44.0 * u) * sp_m)
            bz = z_wr * (0.35 + 0.55 * u) + z_tp * (0.65 - 0.55 * u)
            fx = bx - (38.0 - 10.0 * u)
            fy = by + side * (26.0 * (1.0 - u * 0.72))
            fz = bz + lag_i * 6.5 * (1.0 - 0.35 * u) - 1.5
            p_b1 = proj.pt(bx + 6.0, by - side * 4.0, bz + 1.0)
            p_b2 = proj.pt(bx - 7.0, by - side * 5.0, bz - 1.0)
            p_c = proj.pt((bx + fx) * 0.5 + 5.0, (by + fy) * 0.5 + side * 4.0, (bz + fz) * 0.5 + 1.0)
            p_tip = proj.pt(fx, fy, fz)
            fcol = CREAM if i % 2 == 0 else VIMANA_GOLD_LIGHT
            wp.append(
                f'<path d="M {_fmt(p_b1[0])},{_fmt(p_b1[1])} Q {_fmt(p_c[0])},{_fmt(p_c[1])} {_fmt(p_tip[0])},{_fmt(p_tip[1])} '
                f'L {_fmt(p_b2[0])},{_fmt(p_b2[1])} Z" '
                f'fill="{fcol}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
            )

        # Curved golden-ivory stabilizer wing body
        wp.append(
            f'<path d="M {_fmt(j_root[0])},{_fmt(j_root[1])} Q {_fmt(j_elbow[0])},{_fmt(j_elbow[1])} {_fmt(j_wrist[0])},{_fmt(j_wrist[1])} '
            f'Q {_fmt((j_wrist[0]+j_tip[0])*0.52)},{_fmt((j_wrist[1]+j_tip[1])*0.48)} {_fmt(j_tip[0])},{_fmt(j_tip[1])} '
            f'Q {_fmt(t_out[0])},{_fmt(t_out[1])} {_fmt(t_mid[0])},{_fmt(t_mid[1])} '
            f'Q {_fmt(t_root[0])},{_fmt(t_root[1])} {_fmt(t_root[0])},{_fmt(t_root[1])} Z" '
            f'fill="url(#{tag}_vimana_wing)" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
        )
        wp.append(
            f'<path d="M {_fmt(j_root[0])},{_fmt(j_root[1])} Q {_fmt(j_elbow[0])},{_fmt(j_elbow[1])} {_fmt(j_wrist[0])},{_fmt(j_wrist[1])}" '
            f'fill="none" stroke="{CREAM}" stroke-width="2.6" stroke-linecap="round" opacity="0.86"/>'
        )
        return "".join(wp)

    parts.append(_vimana_wing(-1))

    # 5. Blooming 12-petal rose-and-gold lotus hull apron flaring gracefully around the chariot
    z_hull = 24.0 + hover_bob
    for k in range(12):
        ang = math.radians(k * 30.0)
        cx_p = math.cos(ang) * 74.0
        cy_p = math.sin(ang) * 50.0
        tip_p = proj.pt(math.cos(ang) * 124.0, math.sin(ang) * 90.0, z_hull + 5.0)
        b_l = proj.pt(cx_p - math.sin(ang) * 22.0, cy_p + math.cos(ang) * 18.0, z_hull - 2.0)
        b_r = proj.pt(cx_p + math.sin(ang) * 22.0, cy_p - math.cos(ang) * 18.0, z_hull - 2.0)
        p_col = VIMANA_LOTUS if k % 2 == 0 else VIMANA_LOTUS_LIGHT
        parts.append(
            f'<path d="M {_fmt(b_l[0])},{_fmt(b_l[1])} Q {_fmt(tip_p[0])},{_fmt(tip_p[1])} {_fmt(b_r[0])},{_fmt(b_r[1])} Z" '
            f'fill="{p_col}" stroke="{INK}" stroke-width="2.0" stroke-linejoin="round"/>'
        )
        # Delicate warm-gold central petal vein
        p_in = proj.pt(math.cos(ang) * 86.0, math.sin(ang) * 58.0, z_hull + 1.0)
        parts.append(
            f'<line x1="{_fmt(p_in[0])}" y1="{_fmt(p_in[1])}" x2="{_fmt(tip_p[0])}" y2="{_fmt(tip_p[1])}" '
            f'stroke="{GOLD_BRIGHT}" stroke-width="1.4" opacity="0.72"/>'
        )

    # 6. Carved golden Pushpaka boat-chariot hull & ornate swan-head prow
    h_c = proj.pt(2.0, 0.0, z_hull + 4.0)
    hrx, hry = proj.ellipse_radii(90.0, 56.0, z_hull + 4.0)
    parts.append(
        f'<ellipse cx="{_fmt(h_c[0])}" cy="{_fmt(h_c[1])}" rx="{_fmt(hrx)}" ry="{_fmt(hry)}" '
        f'fill="url(#{tag}_vimana_gold)" stroke="{INK}" stroke-width="2.8"/>'
    )
    # Inner carved gold gallery rail
    parts.append(
        f'<ellipse cx="{_fmt(h_c[0])}" cy="{_fmt(h_c[1])}" rx="{_fmt(hrx * 0.84)}" ry="{_fmt(hry * 0.82)}" '
        f'fill="none" stroke="{VIMANA_GOLD_DEEP}" stroke-width="2.6"/>'
    )
    # Golden swan-prow finial at front bow
    pr0 = proj.pt(86.0, 0.0, z_hull + 8.0)
    pr1 = proj.pt(118.0, 0.0, z_hull + 26.0)
    pr2 = proj.pt(132.0, 0.0, z_hull + 20.0)
    parts.append(
        f'<path d="M {_fmt(pr0[0])},{_fmt(pr0[1])} Q {_fmt(pr1[0])},{_fmt(pr1[1])} {_fmt(pr2[0])},{_fmt(pr2[1])}" '
        f'fill="none" stroke="{INK}" stroke-width="11.0" stroke-linecap="round"/>'
    )
    parts.append(
        f'<path d="M {_fmt(pr0[0])},{_fmt(pr0[1])} Q {_fmt(pr1[0])},{_fmt(pr1[1])} {_fmt(pr2[0])},{_fmt(pr2[1])}" '
        f'fill="none" stroke="{VIMANA_GOLD_LIGHT}" stroke-width="6.8" stroke-linecap="round"/>'
    )
    parts.append(f'<circle cx="{_fmt(pr2[0])}" cy="{_fmt(pr2[1])}" r="4.6" fill="{CRIMSON_LIGHT}" stroke="{INK}" stroke-width="1.5"/>')

    # Streaming saffron-crimson ceremonial stern banners
    for side in (-1, 1):
        b0 = proj.pt(-82.0, side * 22.0, z_hull + 10.0)
        b1 = proj.pt(-126.0, side * (28.0 + 9.0 * gl), z_hull + 8.0)
        b2 = proj.pt(-162.0, side * (22.0 - 8.0 * gl), z_hull + 4.0)
        parts.append(
            f'<path d="M {_fmt(b0[0])},{_fmt(b0[1])} Q {_fmt(b1[0])},{_fmt(b1[1])} {_fmt(b2[0])},{_fmt(b2[1])}" '
            f'fill="none" stroke="{CRIMSON}" stroke-width="5.6" stroke-linecap="round" opacity="0.88"/>'
        )
        parts.append(
            f'<path d="M {_fmt(b0[0])},{_fmt(b0[1])} Q {_fmt(b1[0])},{_fmt(b1[1])} {_fmt(b2[0])},{_fmt(b2[1])}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.0" stroke-linecap="round" opacity="0.90"/>'
        )

    # 7. Plush crimson-gold royal velvet dais (Rama & Sita sit perspective-locked here)
    dais = [
        proj.pt(-44.0, -34.0, z_hull + 10.0),
        proj.pt(38.0, -34.0, z_hull + 10.0),
        proj.pt(38.0, 34.0, z_hull + 10.0),
        proj.pt(-44.0, 34.0, z_hull + 10.0),
    ]
    parts.append(
        f'<polygon points="{_poly_pts(dais)}" '
        f'fill="{VIMANA_VELVET}" stroke="{GOLD_BRIGHT}" stroke-width="2.8" stroke-linejoin="round"/>'
    )

    # Near wing before pavilion & riders
    parts.append(_vimana_wing(1))

    # 8. Far pavilion pillars (drawn behind riders)
    for px3, py3 in [(-40.0, -32.0), (34.0, -32.0)]:
        pb = proj.pt(px3, py3, z_hull + 10.0)
        pt = proj.pt(px3, py3, z_hull + 68.0)
        parts.append(f'<line x1="{_fmt(pb[0])}" y1="{_fmt(pb[1])}" x2="{_fmt(pt[0])}" y2="{_fmt(pt[1])}" stroke="{INK}" stroke-width="5.0" stroke-linecap="round"/>')
        parts.append(f'<line x1="{_fmt(pb[0])}" y1="{_fmt(pb[1])}" x2="{_fmt(pt[0])}" y2="{_fmt(pt[1])}" stroke="{VIMANA_GOLD_LIGHT}" stroke-width="2.6" stroke-linecap="round"/>')

    # 9. Perspective-locked Riders (Rama & Sita side-by-side by default)
    if rider:
        parts.append(_draw_mounted_rider(rider, proj, -4.0, 0.0, z_hull + 10.0, phase, tag, scale_mod=0.90))

    # 10. Near pavilion pillars & open-framed translucent golden Shikhara canopy rim
    for px3, py3 in [(-40.0, 32.0), (34.0, 32.0)]:
        pb = proj.pt(px3, py3, z_hull + 10.0)
        pt = proj.pt(px3, py3, z_hull + 68.0)
        parts.append(f'<line x1="{_fmt(pb[0])}" y1="{_fmt(pb[1])}" x2="{_fmt(pt[0])}" y2="{_fmt(pt[1])}" stroke="{INK}" stroke-width="5.0" stroke-linecap="round"/>')
        parts.append(f'<line x1="{_fmt(pb[0])}" y1="{_fmt(pb[1])}" x2="{_fmt(pt[0])}" y2="{_fmt(pt[1])}" stroke="{VIMANA_GOLD_LIGHT}" stroke-width="2.6" stroke-linecap="round"/>')
    c_rim = [
        proj.pt(-42.0, -34.0, z_hull + 68.0),
        proj.pt(36.0, -34.0, z_hull + 68.0),
        proj.pt(36.0, 34.0, z_hull + 68.0),
        proj.pt(-42.0, 34.0, z_hull + 68.0),
    ]
    parts.append(
        f'<polygon points="{_poly_pts(c_rim)}" '
        f'fill="{VIMANA_GOLD}" fill-opacity="0.22" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
    )
    parts.append(
        f'<polygon points="{_poly_pts(c_rim)}" '
        f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="1.8" stroke-linejoin="round"/>'
    )
    # Four corner golden kalasha finials on canopy rim
    for px3, py3 in [(-42.0, -34.0), (36.0, -34.0), (36.0, 34.0), (-42.0, 34.0)]:
        kf = proj.pt(px3, py3, z_hull + 74.0)
        parts.append(f'<circle cx="{_fmt(kf[0])}" cy="{_fmt(kf[1])}" r="4.0" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.4"/>')

    return "".join(parts)


# ---------------------------------------------------------------------------
# 40° & 60° Overhead Mounted Combat FX Overlays (Zero Cold Cyan / Zero Neon)
# ---------------------------------------------------------------------------

def _draw_mounted_combat_fx(
    action: str,
    species: str,
    proj: _VahanaProj,
    phase: float,
    tag: str,
) -> str:
    """
    Renders pitch-projected overhead mounted combat FX overlays for:
      - dive_strike: Garuda golden slipstream chevrons + surging Sudarshana Chakra launch
      - pounce_slash: Simha elliptical 3-claw slash arcs + Trishula sweep crescent
      - thunder_charge: Airavata concentric Vajra thunder shockwave rings + golden bolts
      - water_surge: Makara foaming V-wake tidal surge crests + sacred water-vortex rings
    """
    parts: List[str] = []
    ph = _safe_float(phase, 0.5) % 1.0

    if action == "dive_strike":
        # 1. Golden aerodynamic dive slipstream ribbons sweeping past wings & head
        for side in (-1, 1):
            for k in range(2):
                y_off = side * (92.0 + k * 68.0)
                p0 = proj.pt(124.0 - k * 24.0, y_off * 0.55, 48.0)
                p1 = proj.pt(-10.0, y_off, 42.0)
                p2 = proj.pt(-164.0, y_off * 1.12, 30.0)
                parts.append(
                    f'<path d="M {_fmt(p0[0])},{_fmt(p0[1])} Q {_fmt(p1[0])},{_fmt(p1[1])} {_fmt(p2[0])},{_fmt(p2[1])}" '
                    f'fill="none" stroke="{GOLD_BRIGHT if k == 0 else CREAM}" stroke-width="{_fmt(4.4 - k * 1.4)}" '
                    f'stroke-linecap="round" opacity="0.82" stroke-dasharray="36 16" stroke-dashoffset="{_fmt(-ph * 104.0)}"/>'
                )
        # 2. Surging Sudarshana Chakra launched forward along a glowing saffron-gold arc
        launch_t = 0.25 + 0.75 * ph
        cx3 = 52.0 + 112.0 * launch_t
        cy3 = 26.0 - 18.0 * launch_t
        cz3 = 72.0 - 14.0 * launch_t
        c_hand = proj.pt(26.0, 34.0, 74.0)
        c_mid = proj.pt((26.0 + cx3) * 0.5, (34.0 + cy3) * 0.5 + 18.0, 78.0)
        c_now = proj.pt(cx3, cy3, cz3)
        parts.append(
            f'<path d="M {_fmt(c_hand[0])},{_fmt(c_hand[1])} Q {_fmt(c_mid[0])},{_fmt(c_mid[1])} {_fmt(c_now[0])},{_fmt(c_now[1])}" '
            f'fill="none" stroke="{SAFFRON}" stroke-width="11.0" stroke-linecap="round" opacity="0.46"/>'
        )
        parts.append(
            f'<path d="M {_fmt(c_hand[0])},{_fmt(c_hand[1])} Q {_fmt(c_mid[0])},{_fmt(c_mid[1])} {_fmt(c_now[0])},{_fmt(c_now[1])}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="5.0" stroke-linecap="round" opacity="0.86"/>'
        )
        # Blazing spinning Sudarshana Chakra disc
        crx, cry = proj.ellipse_radii(28.0, 26.0, cz3)
        cry = max(cry, 18.0)
        parts.append(
            f'<ellipse cx="{_fmt(c_now[0])}" cy="{_fmt(c_now[1])}" rx="{_fmt(crx * 1.35)}" ry="{_fmt(cry * 1.35)}" '
            f'fill="url(#{tag}_combat_glow)" opacity="0.72"/>'
        )
        # 12 serrated golden-crimson chakra blades
        blade_pts: List[Tuple[float, float]] = []
        for k in range(24):
            ang = math.radians(k * 15.0 + ph * 360.0)
            rm = 1.18 if k % 2 == 0 else 0.76
            blade_pts.append((c_now[0] + math.cos(ang) * crx * rm, c_now[1] + math.sin(ang) * cry * rm))
        parts.append(
            f'<polygon points="{_poly_pts(blade_pts)}" fill="{GOLD_BRIGHT}" stroke="{CRIMSON}" stroke-width="2.2" stroke-linejoin="round"/>'
        )
        parts.append(
            f'<ellipse cx="{_fmt(c_now[0])}" cy="{_fmt(c_now[1])}" rx="{_fmt(crx * 0.42)}" ry="{_fmt(cry * 0.42)}" '
            f'fill="{CREAM}" stroke="{INK}" stroke-width="1.8"/>'
        )

    elif action == "pounce_slash":
        # 1. Elliptical 3-claw golden-vermilion slash arcs ahead of Simha's leaping paws
        for k in range(3):
            off = (k - 1) * 16.0
            p0 = proj.pt(88.0 + off * 0.3, -58.0 + off, 28.0)
            pm = proj.pt(144.0 + off * 0.4, 2.0 + off, 20.0)
            p1 = proj.pt(96.0 + off * 0.3, 64.0 + off, 14.0)
            parts.append(
                f'<path d="M {_fmt(p0[0])},{_fmt(p0[1])} Q {_fmt(pm[0])},{_fmt(pm[1])} {_fmt(p1[0])},{_fmt(p1[1])}" '
                f'fill="none" stroke="{CRIMSON_LIGHT}" stroke-width="{_fmt(9.5 - abs(k - 1) * 2.0)}" stroke-linecap="round" opacity="0.62"/>'
            )
            parts.append(
                f'<path d="M {_fmt(p0[0])},{_fmt(p0[1])} Q {_fmt(pm[0])},{_fmt(pm[1])} {_fmt(p1[0])},{_fmt(p1[1])}" '
                f'fill="none" stroke="{CREAM}" stroke-width="{_fmt(4.2 - abs(k - 1) * 0.8)}" stroke-linecap="round" opacity="0.92"/>'
            )
        # 2. Durga's Trishula overhead golden crescent sweep smear
        sw0 = proj.pt(18.0, 56.0, 96.0)
        swm = proj.pt(118.0, 44.0, 88.0)
        sw1 = proj.pt(136.0, -34.0, 74.0)
        parts.append(
            f'<path d="M {_fmt(sw0[0])},{_fmt(sw0[1])} Q {_fmt(swm[0])},{_fmt(swm[1])} {_fmt(sw1[0])},{_fmt(sw1[1])}" '
            f'fill="none" stroke="{SAFFRON}" stroke-width="16.0" stroke-linecap="round" opacity="0.44"/>'
        )
        parts.append(
            f'<path d="M {_fmt(sw0[0])},{_fmt(sw0[1])} Q {_fmt(swm[0])},{_fmt(swm[1])} {_fmt(sw1[0])},{_fmt(sw1[1])}" '
            f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="7.2" stroke-linecap="round" opacity="0.88"/>'
        )
        parts.append(
            f'<path d="M {_fmt(sw0[0])},{_fmt(sw0[1])} Q {_fmt(swm[0])},{_fmt(swm[1])} {_fmt(sw1[0])},{_fmt(sw1[1])}" '
            f'fill="none" stroke="{CREAM}" stroke-width="2.8" stroke-linecap="round" opacity="0.92"/>'
        )

    elif action == "thunder_charge":
        # 1. Concentric Vajra thunder shockwave rings expanding across the ground plane
        sc = proj.pt_nobank(24.0, 8.0, 0.0)
        for k in range(3):
            rt = (ph + k * 0.33) % 1.0
            rrx, rry = proj.ellipse_radii(98.0 + 96.0 * rt, 62.0 + 62.0 * rt, 0.0)
            op = 0.76 * (1.0 - rt)
            parts.append(
                f'<ellipse cx="{_fmt(sc[0])}" cy="{_fmt(sc[1])}" rx="{_fmt(rrx)}" ry="{_fmt(rry)}" '
                f'fill="none" stroke="{SAFFRON}" stroke-width="{_fmt(8.0 - 3.5 * rt)}" opacity="{_fmt(op * 0.55)}"/>'
            )
            parts.append(
                f'<ellipse cx="{_fmt(sc[0])}" cy="{_fmt(sc[1])}" rx="{_fmt(rrx)}" ry="{_fmt(rry)}" '
                f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="{_fmt(3.8 - 1.5 * rt)}" opacity="{_fmt(op)}"/>'
            )
        # 2. Branching warm-gold Vajra thunderbolts crackling from Indra's raised Vajra
        v_src = proj.pt(14.0, 32.0, 102.0)
        bolt_targets = [
            (138.0, -48.0, 10.0),
            (156.0, 18.0, 6.0),
            (116.0, 74.0, 8.0),
        ]
        for b_i, (tx3, ty3, tz3) in enumerate(bolt_targets):
            j1 = proj.pt(14.0 + (tx3 - 14.0) * 0.38, 32.0 + (ty3 - 32.0) * 0.38 + (16.0 if b_i % 2 == 0 else -16.0), 74.0)
            j2 = proj.pt(14.0 + (tx3 - 14.0) * 0.72, 32.0 + (ty3 - 32.0) * 0.72 - (14.0 if b_i % 2 == 0 else -14.0), 38.0)
            jt = proj.pt(tx3, ty3, tz3)
            d_str = f"M {_fmt(v_src[0])},{_fmt(v_src[1])} L {_fmt(j1[0])},{_fmt(j1[1])} L {_fmt(j2[0])},{_fmt(j2[1])} L {_fmt(jt[0])},{_fmt(jt[1])}"
            parts.append(f'<path d="{d_str}" fill="none" stroke="{SAFFRON}" stroke-width="8.0" stroke-linejoin="round" stroke-linecap="round" opacity="0.52"/>')
            parts.append(f'<path d="{d_str}" fill="none" stroke="{GOLD_BRIGHT}" stroke-width="4.2" stroke-linejoin="round" stroke-linecap="round"/>')
            parts.append(f'<path d="{d_str}" fill="none" stroke="{CREAM}" stroke-width="2.0" stroke-linejoin="round" stroke-linecap="round"/>')
            parts.append(f'<circle cx="{_fmt(jt[0])}" cy="{_fmt(jt[1])}" r="7.5" fill="{GOLD_BRIGHT}" opacity="0.72"/>')

    elif action == "water_surge":
        # 1. Foaming warm-indigo tidal surge bow-wave crests & spiraling splash ribbons
        for side in (-1, 1):
            p0 = proj.pt(128.0, side * 12.0, 18.0)
            p1 = proj.pt(76.0, side * 78.0, 32.0 + 8.0 * math.sin(ph * math.tau))
            p2 = proj.pt(-24.0, side * 114.0, 14.0)
            parts.append(
                f'<path d="M {_fmt(p0[0])},{_fmt(p0[1])} Q {_fmt(p1[0])},{_fmt(p1[1])} {_fmt(p2[0])},{_fmt(p2[1])}" '
                f'fill="none" stroke="{POND_MID}" stroke-width="14.0" stroke-linecap="round" opacity="0.58"/>'
            )
            parts.append(
                f'<path d="M {_fmt(p0[0])},{_fmt(p0[1])} Q {_fmt(p1[0])},{_fmt(p1[1])} {_fmt(p2[0])},{_fmt(p2[1])}" '
                f'fill="none" stroke="{POND_RIPPLE}" stroke-width="6.5" stroke-linecap="round" opacity="0.88"/>'
            )
            parts.append(
                f'<path d="M {_fmt(p0[0])},{_fmt(p0[1])} Q {_fmt(p1[0])},{_fmt(p1[1])} {_fmt(p2[0])},{_fmt(p2[1])}" '
                f'fill="none" stroke="{CREAM}" stroke-width="2.6" stroke-linecap="round" opacity="0.86"/>'
            )
        # 2. Concentric sacred water-vortex rings pulsing ahead of the surge
        vc = proj.pt_nobank(92.0, 0.0, 0.0)
        for k in range(2):
            rt = (ph + k * 0.5) % 1.0
            vrx, vry = proj.ellipse_radii(42.0 + 78.0 * rt, 28.0 + 52.0 * rt, 0.0)
            op = 0.72 * (1.0 - rt)
            parts.append(
                f'<ellipse cx="{_fmt(vc[0])}" cy="{_fmt(vc[1])}" rx="{_fmt(vrx)}" ry="{_fmt(vry)}" '
                f'fill="none" stroke="{POND_RIPPLE}" stroke-width="{_fmt(4.6 - 2.0 * rt)}" opacity="{_fmt(op)}"/>'
            )
            parts.append(
                f'<ellipse cx="{_fmt(vc[0])}" cy="{_fmt(vc[1])}" rx="{_fmt(vrx * 0.78)}" ry="{_fmt(vry * 0.78)}" '
                f'fill="none" stroke="{GOLD_BRIGHT}" stroke-width="2.0" opacity="{_fmt(op * 0.65)}"/>'
            )

    return f'<g class="birdseye-combat-fx-{action}">' + "".join(parts) + "</g>"


# ---------------------------------------------------------------------------
# Pitch-Matched Storybook Environment Planes (Sky/Cloud, Earth, Lotus Pond)
# ---------------------------------------------------------------------------

def _draw_environment_bg(
    species: str,
    pitch: float,
    phase: float,
    width: int,
    height: int,
    bg: str,
    tag: str,
    action: str = "",
) -> str:
    t_steep = max(0.0, min(1.0, (pitch - 40.0) / 20.0))
    scroll_x = (phase * 160.0) % 320.0
    parts: List[str] = []

    is_aerial_env = species in ("garuda", "mayura", "uluka", "pushpaka_vimana") or (
        species == "hamsa" and action in ("soar", "swoop", "hover")
    )

    if is_aerial_env:
        # Layer 1: Warm sunlit Swarga golden sky gradient + receding horizon glow at 40°
        parts.append(f'<rect x="0" y="0" width="{width}" height="{height}" fill="url(#{tag}_sky)"/>')
        if t_steep < 0.76:
            h_y = height * (0.15 - 0.15 * t_steep)
            op_h = max(0.0, 0.58 * (1.0 - t_steep / 0.76))
            parts.append(
                f'<path d="M 0,{_fmt(h_y + 48)} Q {_fmt(width*0.25)},{_fmt(h_y)} {_fmt(width*0.52)},{_fmt(h_y + 30)} '
                f'T {width},{_fmt(h_y + 20)} L {width},0 L 0,0 Z" fill="{SKY_WARM_TOP}" opacity="{_fmt(op_h)}"/>'
            )
            # Subtle Swarga sunlit amber horizon band
            parts.append(
                f'<rect x="0" y="{_fmt(max(0.0, h_y - 12))}" width="{width}" height="46" '
                f'fill="{CLOUD_AMBER_MIST}" opacity="{_fmt(op_h * 0.48)}"/>'
            )
        # Subtle warm golden sun-shafts slanting across Swarga depth
        for s_i in range(3):
            sx = width * (0.18 + s_i * 0.30) - scroll_x * 0.15
            parts.append(
                f'<polygon points="{_fmt(sx)},0 {_fmt(sx + 110)},0 {_fmt(sx - 90)},{height} {_fmt(sx - 200)},{height}" '
                f'fill="{CREAM}" opacity="0.11"/>'
            )

        # Layer 2: Distant patchwork earth & deep amber cloud-sea strata (slow parallax)
        for i in range(5):
            fx = ((i * 310.0 - scroll_x * 0.45) % (width + 280)) - 140
            fy = height * (0.26 + 0.15 * (i % 4))
            fc = (EARTH_PATCH_1, EARTH_PATCH_2, EARTH_PATCH_3)[i % 3]
            parts.append(
                f'<ellipse cx="{_fmt(fx)}" cy="{_fmt(fy)}" rx="158" ry="{_fmt(48 + 28 * t_steep)}" '
                f'fill="{fc}" opacity="0.20"/>'
            )
        # Far lower-altitude Swarga cloud shelf (warm ochre-cream haze)
        for j in range(4):
            fx = ((j * 360.0 + 80.0 - scroll_x * 0.72) % (width + 360)) - 180
            fy = height * (0.20 + 0.22 * j)
            parts.append(
                f'<g opacity="0.52">'
                f'<ellipse cx="{_fmt(fx)}" cy="{_fmt(fy + 8)}" rx="185" ry="{_fmt(54 + 22 * t_steep)}" fill="{CLOUD_GOLD_UNDER}"/>'
                f'<ellipse cx="{_fmt(fx - 38)}" cy="{_fmt(fy - 2)}" rx="125" ry="{_fmt(42 + 16 * t_steep)}" fill="{CLOUD_AMBER_MIST}"/>'
                f'</g>'
            )

        # Layer 3: Mid-altitude sculpted billowing Ghibli-crayon Swarga cumulus banks
        cloud_specs = [
            (170, 0.22, 138), (650, 0.80, 168), (1060, 0.28, 146),
            (370, 0.68, 140), (930, 0.73, 154), (1190, 0.54, 124),
        ]
        for idx, (cx0, fy_r, rx_c) in enumerate(cloud_specs):
            cx = ((cx0 - scroll_x * (1.05 + 0.22 * (idx % 2))) % (width + 360)) - 180
            cy = height * fy_r
            ry_c = rx_c * (0.38 + 0.18 * t_steep)
            parts.append(
                f'<g opacity="0.88">'
                f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy + 13)}" rx="{_fmt(rx_c * 1.04)}" ry="{_fmt(ry_c * 0.94)}" fill="{CLOUD_GOLD_UNDER}"/>'
                f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy + 6)}" rx="{_fmt(rx_c * 0.96)}" ry="{_fmt(ry_c * 0.88)}" fill="{CLOUD_SHADE}"/>'
                f'<ellipse cx="{_fmt(cx - rx_c*0.26)}" cy="{_fmt(cy - 2)}" rx="{_fmt(rx_c*0.64)}" ry="{_fmt(ry_c*0.84)}" fill="{CLOUD_CREST}"/>'
                f'<ellipse cx="{_fmt(cx + rx_c*0.24)}" cy="{_fmt(cy + 1)}" rx="{_fmt(rx_c*0.58)}" ry="{_fmt(ry_c*0.78)}" fill="{CLOUD_LIGHT}"/>'
                f'<ellipse cx="{_fmt(cx - rx_c*0.02)}" cy="{_fmt(cy - 8)}" rx="{_fmt(rx_c*0.48)}" ry="{_fmt(ry_c*0.66)}" fill="{CREAM}" opacity="0.72"/>'
                f'<path d="M {_fmt(cx - rx_c*0.72)},{_fmt(cy + 8)} Q {_fmt(cx)},{_fmt(cy + ry_c*0.72)} {_fmt(cx + rx_c*0.72)},{_fmt(cy + 8)}" '
                f'fill="none" stroke="{INK_SOFT}" stroke-width="1.5" stroke-linecap="round" opacity="0.24"/>'
                f'</g>'
            )
        # Fast-parallax high-altitude wispy cloud-piercing mist streaks
        for m_i in range(4):
            mx = ((m_i * 340.0 - scroll_x * 1.65) % (width + 320)) - 160
            my = height * (0.14 + 0.24 * m_i)
            parts.append(
                f'<line x1="{_fmt(mx)}" y1="{_fmt(my)}" x2="{_fmt(mx + 145)}" y2="{_fmt(my + 4)}" '
                f'stroke="{CREAM}" stroke-width="3.2" stroke-linecap="round" opacity="0.34"/>'
            )
    elif species in ("hamsa", "makara"):
        # Warm dusk-indigo lotus pond
        parts.append(f'<rect x="0" y="0" width="{width}" height="{height}" fill="url(#{tag}_pond)"/>')
        # Soft sunlit water caustics bands
        for k in range(6):
            wy = height * (0.14 + k * 0.14)
            wx = ((k * 230.0 - scroll_x * 0.4) % (width + 200)) - 100
            parts.append(
                f'<ellipse cx="{_fmt(wx)}" cy="{_fmt(wy)}" rx="165" ry="{_fmt(18 + 14 * t_steep)}" '
                f'fill="{POND_RIPPLE}" opacity="0.14"/>'
            )
    else:
        # Grounded sandstone-ochre sacred courtyard / battlefield for Simha, Airavata, Nandi
        parts.append(f'<rect x="0" y="0" width="{width}" height="{height}" fill="{bg or PARCHMENT}"/>')
        parts.append(f'<rect x="0" y="0" width="{width}" height="{height}" fill="url(#{tag}_ground)"/>')
        # Perspective-foreshortened flagstones / dust track lines
        rows = 7
        for r in range(rows):
            frac = (r + 0.5) / rows
            gy = height * (0.12 + 0.84 * (frac ** (1.28 - 0.26 * t_steep)))
            parts.append(
                f'<line x1="0" y1="{_fmt(gy)}" x2="{width}" y2="{_fmt(gy)}" '
                f'stroke="{INK_SOFT}" stroke-width="1.6" opacity="0.16"/>'
            )
        cols = 8
        for c in range(cols + 1):
            bx = width * (c / cols)
            top_x = width * 0.5 + (bx - width * 0.5) * (0.62 + 0.24 * t_steep)
            parts.append(
                f'<line x1="{_fmt(top_x)}" y1="0" x2="{_fmt(bx)}" y2="{height}" '
                f'stroke="{INK_SOFT}" stroke-width="1.5" opacity="0.13"/>'
            )

    return f'<g class="birdseye-vahana-env-{species}">' + "".join(parts) + "</g>"


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def render_birdseye_vahana_svg(
    species: str = "garuda",
    rider: Optional[str] = "auto",
    action: str = "soar",
    phase: float = 0.5,
    camera_pitch_deg: Union[float, int, str] = 50.0,
    cx: float = 640.0,
    cy: float = 360.0,
    scale: float = 1.0,
    facing: int = 1,
    altitude: float = 0.5,
    uid: Optional[str] = None,
) -> str:
    """
    Render a foreshortened 40°-60° overhead divine Vahana + mounted deity as an SVG <g>
    fragment with scoped <defs> (zero duplicate IDs, full NaN/Inf safety).
    """
    sp = _normalize_species(species)
    act = _normalize_action(action, sp)
    rd = _resolve_rider(rider, sp)
    ph = _safe_float(phase, 0.5) % 1.0
    pitch = _resolve_pitch(camera_pitch_deg)
    x0 = _safe_float(cx, 640.0)
    y0 = _safe_float(cy, 360.0)
    sc = _safe_float(scale, 1.0, 0.15, 5.0)
    fac = -1 if int(_safe_float(facing, 1)) < 0 else 1
    alt = _safe_float(altitude, 0.5, 0.0, 1.0)
    tag = _next_uid(f"bv_{sp}", uid)

    # Banking orbital swoop roll, orbital heading yaw & curved flight-path arc
    # for Garuda, Mayura, Hamsa (aerial), Pushpaka Vimana, and Uluka
    bank = 0.0
    yaw = 0.0
    orb_dx = 0.0
    orb_dy = 0.0
    if sp == "garuda":
        swoop_bias = 11.5 if act == "dive_strike" else (9.5 if act == "swoop" else 2.5)
        bank = 15.5 * math.sin(ph * math.tau) + swoop_bias
        yaw = 13.0 * math.cos(ph * math.tau) + (6.0 if act in ("swoop", "dive_strike") else 0.0)
        orb_dx = 16.0 * math.sin(ph * math.tau) * sc
        orb_dy = -14.0 * math.cos(ph * math.tau) * sc
    elif sp == "mayura":
        swoop_bias = 8.0 if act == "swoop" else 2.5
        bank = 13.0 * math.sin(ph * math.tau + 0.25) + swoop_bias
        yaw = 11.0 * math.cos(ph * math.tau + 0.25)
        orb_dx = 14.0 * math.sin(ph * math.tau + 0.25) * sc
        orb_dy = -12.0 * math.cos(ph * math.tau + 0.25) * sc
    elif sp == "uluka":
        bank = 10.0 * math.sin(ph * math.tau + 0.2)
        yaw = 8.0 * math.cos(ph * math.tau + 0.2)
    elif sp == "pushpaka_vimana":
        swoop_bias = 8.5 if act == "swoop" else 3.0
        bank = 12.0 * math.sin(ph * math.tau + 0.15) + swoop_bias
        yaw = 11.5 * math.cos(ph * math.tau + 0.15) + (4.5 if act == "swoop" else 0.0)
        orb_dx = 15.0 * math.sin(ph * math.tau + 0.15) * sc
        orb_dy = -12.0 * math.cos(ph * math.tau + 0.15) * sc
    elif sp == "hamsa" and (act in ("soar", "swoop", "hover") or alt > 0.12):
        swoop_bias = 7.5 if act == "swoop" else 2.0
        bank = 12.0 * math.sin(ph * math.tau + 0.25) + swoop_bias
        yaw = 10.5 * math.cos(ph * math.tau + 0.25)
        orb_dx = 13.0 * math.sin(ph * math.tau + 0.25) * sc
        orb_dy = -11.0 * math.cos(ph * math.tau + 0.25) * sc

    x0 = x0 + orb_dx
    y0 = y0 + orb_dy
    proj = _VahanaProj(pitch_deg=pitch, facing=fac, bank_deg=bank, yaw_deg=yaw)

    # Scoped gradients for this vahana instance
    defs = (
        f'<defs>'
        f'<radialGradient id="{tag}_rhalo" cx="50%" cy="50%" r="55%">'
        f'<stop offset="0%" stop-color="{CREAM}" stop-opacity="0.95"/>'
        f'<stop offset="62%" stop-color="{GOLD_BRIGHT}" stop-opacity="0.72"/>'
        f'<stop offset="100%" stop-color="{SAFFRON}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{tag}_combat_glow" cx="50%" cy="50%" r="55%">'
        f'<stop offset="0%" stop-color="{CREAM}" stop-opacity="0.92"/>'
        f'<stop offset="55%" stop-color="{GOLD_BRIGHT}" stop-opacity="0.58"/>'
        f'<stop offset="100%" stop-color="{SAFFRON}" stop-opacity="0.0"/>'
        f'</radialGradient>'
        f'<linearGradient id="{tag}_garuda_wing" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{TERRACOTTA}"/>'
        f'<stop offset="52%" stop-color="{GOLD}"/>'
        f'<stop offset="100%" stop-color="{GOLD_BRIGHT}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{tag}_simha_mane" cx="50%" cy="50%" r="55%">'
        f'<stop offset="0%" stop-color="{OCHRE_LIGHT}"/>'
        f'<stop offset="65%" stop-color="{SAFFRON_DEEP}"/>'
        f'<stop offset="100%" stop-color="{TERRACOTTA_DEEP}"/>'
        f'</radialGradient>'
        f'<radialGradient id="{tag}_mayura_fan" cx="80%" cy="50%" r="72%">'
        f'<stop offset="0%" stop-color="{PEACOCK_INDIGO}"/>'
        f'<stop offset="52%" stop-color="{PEACOCK_JADE}"/>'
        f'<stop offset="100%" stop-color="{PEACOCK_JADE_DARK}"/>'
        f'</radialGradient>'
        f'<radialGradient id="{tag}_mushika_fur" cx="45%" cy="40%" r="60%">'
        f'<stop offset="0%" stop-color="{MUSHIKA_LIGHT}"/>'
        f'<stop offset="65%" stop-color="{MUSHIKA_BODY}"/>'
        f'<stop offset="100%" stop-color="{MUSHIKA_SHADE}"/>'
        f'</radialGradient>'
        f'<linearGradient id="{tag}_makara_body" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{MAKARA_JADE_LIGHT}"/>'
        f'<stop offset="55%" stop-color="{MAKARA_JADE}"/>'
        f'<stop offset="100%" stop-color="{MAKARA_JADE_DARK}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{tag}_owl_wing" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{OWL_CREAM}"/>'
        f'<stop offset="58%" stop-color="{OWL_BUFF}"/>'
        f'<stop offset="100%" stop-color="{OWL_UMBER}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{tag}_vimana_gold" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{VIMANA_GOLD_LIGHT}"/>'
        f'<stop offset="55%" stop-color="{VIMANA_GOLD}"/>'
        f'<stop offset="100%" stop-color="{VIMANA_GOLD_DEEP}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{tag}_vimana_wing" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{CREAM}"/>'
        f'<stop offset="52%" stop-color="{IVORY}"/>'
        f'<stop offset="100%" stop-color="{VIMANA_GOLD_LIGHT}"/>'
        f'</linearGradient>'
        f'{_scoped_crayon_defs(tag)}'
        f'</defs>'
    )

    if sp == "garuda":
        body = _draw_garuda(proj, ph, act, alt, rd, tag)
    elif sp == "simha":
        body = _draw_simha(proj, ph, act, alt, rd, tag)
    elif sp == "airavata":
        body = _draw_airavata(proj, ph, act, alt, rd, tag)
    elif sp == "nandi":
        body = _draw_nandi(proj, ph, act, alt, rd, tag)
    elif sp == "mayura":
        body = _draw_mayura(proj, ph, act, alt, rd, tag)
    elif sp == "hamsa":
        body = _draw_hamsa(proj, ph, act, alt, rd, tag)
    elif sp == "mushika":
        body = _draw_mushika(proj, ph, act, alt, rd, tag)
    elif sp == "makara":
        body = _draw_makara(proj, ph, act, alt, rd, tag)
    elif sp == "uluka":
        body = _draw_uluka(proj, ph, act, alt, rd, tag)
    elif sp == "pushpaka_vimana":
        body = _draw_pushpaka_vimana(proj, ph, act, alt, rd, tag)
    else:
        body = _draw_ashva(proj, ph, act, alt, rd, tag)

    if act in COMBAT_ACTIONS:
        body += _draw_mounted_combat_fx(act, sp, proj, ph, tag)

    return (
        f'<g id="{tag}" class="birdseye-vahana-{sp}" transform="translate({_fmt(x0)},{_fmt(y0)}) scale({_fmt(sc)})">'
        f'{defs}'
        f'<g filter="url(#{tag}_crayon)">{body}</g>'
        f'</g>'
    )


def birdseye_vahana_frame(
    species: str = "garuda",
    rider: Optional[str] = "auto",
    action: str = "soar",
    phase: float = 0.5,
    camera_pitch_deg: Union[float, int, str] = 50.0,
    preset: Optional[str] = None,
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT,
    uid: Optional[str] = None,
) -> str:
    """
    Render a complete 1280x720 <svg> frame of a foreshortened 40°-60° mounted divine
    Vahana with embedded crayon_human.DEFS, pitch-matched environment, warm parchment
    vignette, zero duplicate IDs, and zero border clipping.
    """
    sp = _normalize_species(species)
    act = _normalize_action(action, sp)
    w = int(_safe_float(width, 1280, 320, 3840))
    h = int(_safe_float(height, 720, 240, 2160))
    pitch = _resolve_pitch(camera_pitch_deg, preset=preset)
    ph = _safe_float(phase, 0.5) % 1.0
    tag = _next_uid(f"bvf_{sp}_{int(pitch)}", uid)

    # Safe framing scale & anchor so wings/fans/crowns never clip frame borders
    base_scale = min(w / 1280.0, h / 720.0)
    sp_scales = {
        "garuda": 1.50,
        "simha": 2.05,
        "airavata": 1.88,
        "nandi": 1.98,
        "mayura": 1.66,
        "hamsa": 1.84,
        "mushika": 1.96,
        "makara": 1.76,
        "uluka": 1.50,
        "ashva": 1.86,
        "pushpaka_vimana": 1.54,
    }
    sc = base_scale * sp_scales.get(sp, 1.48)
    is_aerial = sp in ("garuda", "mayura", "uluka", "pushpaka_vimana") or (
        sp == "hamsa" and act in ("soar", "swoop", "hover")
    )
    if act in COMBAT_ACTIONS:
        sc *= 0.88
        cx = w * 0.44
        cy = h * (0.53 if is_aerial else 0.57)
    else:
        cx = w * (0.52 if is_aerial else 0.50)
        cy = h * (0.52 if is_aerial else 0.56)
    alt = 0.62 if is_aerial else 0.0

    env_defs = (
        f'<linearGradient id="{tag}_sky" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{SKY_WARM_TOP}"/>'
        f'<stop offset="48%" stop-color="{SKY_WARM_MID}"/>'
        f'<stop offset="100%" stop-color="{SKY_HORIZON}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{tag}_pond" cx="50%" cy="48%" r="70%">'
        f'<stop offset="0%" stop-color="{POND_MID}"/>'
        f'<stop offset="100%" stop-color="{POND_DEEP}"/>'
        f'</radialGradient>'
        f'<radialGradient id="{tag}_ground" cx="50%" cy="54%" r="68%">'
        f'<stop offset="0%" stop-color="{PARCHMENT}"/>'
        f'<stop offset="100%" stop-color="{PARCHMENT_DEEP}"/>'
        f'</radialGradient>'
        f'<radialGradient id="{tag}_vig" cx="50%" cy="50%" r="74%">'
        f'<stop offset="68%" stop-color="{PARCHMENT}" stop-opacity="0.0"/>'
        f'<stop offset="100%" stop-color="#5e4024" stop-opacity="0.24"/>'
        f'</radialGradient>'
    )

    env_svg = _draw_environment_bg(sp, pitch, ph, w, h, bg or PARCHMENT, tag, action=act)
    vahana_svg = render_birdseye_vahana_svg(
        species=sp,
        rider=rider,
        action=act,
        phase=ph,
        camera_pitch_deg=pitch,
        cx=cx,
        cy=cy,
        scale=sc,
        facing=1,
        altitude=alt,
        uid=f"{tag}_vh",
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f'<defs>{_scoped_crayon_defs(tag)}{env_defs}</defs>'
        f'{env_svg}'
        f'{vahana_svg}'
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{tag}_vig)" pointer-events="none"/>'
        f'</svg>'
    )


def birdseye_vahana_tilt_frame(
    species: str = "mayura",
    rider: Optional[str] = "auto",
    phase: float = 0.5,
    pitch_start: float = 40.0,
    pitch_end: float = 60.0,
    width: int = 1280,
    height: int = 720,
    uid: Optional[str] = None,
) -> str:
    """
    Render a continuous 40°->60° animated camera crane tilt frame for a mounted Vahana.
    Smoothly eases camera_pitch_deg from pitch_start to pitch_end across phase in [0, 1].
    """
    ph = _safe_float(phase, 0.5)
    t_clamped = max(0.0, min(1.0, ph))
    # Smoothstep ease for cinematic camera crane tilt
    ease = t_clamped * t_clamped * (3.0 - 2.0 * t_clamped)
    p0 = _resolve_pitch(pitch_start)
    p1 = _resolve_pitch(pitch_end)
    pitch_now = p0 + (p1 - p0) * ease
    sp = _normalize_species(species)
    act = _normalize_action("", sp)
    tag = _next_uid(f"bvt_{sp}", uid)
    return birdseye_vahana_frame(
        species=sp,
        rider=rider,
        action=act,
        phase=ph % 1.0,
        camera_pitch_deg=pitch_now,
        width=width,
        height=height,
        bg=PARCHMENT,
        uid=tag,
    )


def birdseye_mounted_combat_frame(
    action: str = "dive_strike",
    species: Optional[str] = None,
    rider: Optional[str] = "auto",
    phase: float = 0.5,
    camera_pitch_deg: Union[float, int, str] = 50.0,
    preset: Optional[str] = None,
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT,
    uid: Optional[str] = None,
) -> str:
    """
    Render a complete 40°-60° overhead mounted combat <svg> frame with pitch-matched
    ground/altitude shadows and rider firmly locked on the foreshortened saddle.

    Supported combat actions:
      - 'dive_strike': Garuda dives with golden slipstream + Sudarshana Chakra launch (Vishnu)
      - 'pounce_slash': Simha pounces with elliptical claw-slash + Trishula sweep (Durga)
      - 'thunder_charge': Airavata charges with Vajra thunder shockwave rings (Indra)
      - 'water_surge': Makara surges with warm-indigo tidal V-wake crests (Ganga/Varuna)
    """
    act_raw = str(action or "dive_strike").strip().lower()
    act = act_raw if act_raw in COMBAT_ACTIONS else "dive_strike"
    default_sp, default_rd = COMBAT_ACTION_DEFAULTS[act]
    sp = _normalize_species(species) if species is not None and str(species).strip() else default_sp
    rd = default_rd if (rider is None or str(rider).strip().lower() in ("auto", "default", "")) else rider
    tag = _next_uid(f"bvc_{act}_{sp}", uid)
    return birdseye_vahana_frame(
        species=sp,
        rider=rd,
        action=act,
        phase=phase,
        camera_pitch_deg=camera_pitch_deg,
        preset=preset,
        width=width,
        height=height,
        bg=bg,
        uid=tag,
    )
