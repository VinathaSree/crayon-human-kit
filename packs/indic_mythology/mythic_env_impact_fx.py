#!/usr/bin/env python3
"""mythic_env_impact_fx.py — Signature Mythic Environmental & Earth-Shattering Impact FX Module.

Cinema-grade 2D/2.5D environmental-impact and battlefield-shattering animations across
major Hindu mythology characters, crafted in the warm grainy Shin-chan crayon / Indian
folk-art aesthetic for `kit_v39.0.0_audit_refined_combat_and_chariots_studio`.

Supports `side`, `3/4` (`three_quarter`), `front`, and `birdseye` (`top_down` / `overhead`)
views with exact mathematical
hand-weapon synchronization via `Figure` arm-joint extraction and foot-anchored
anticipation/impact body kinematics (zero floating feet, zero border clipping).

Five Signature Environmental-Impact Moves:
  1. `shiva_tandava_stomp_frame(canon="shiva", phase=0.6, view="side", ...)`
     Shiva's cosmic Tandava foot-stomp & Trishula earth-plant cracking the battlefield
     with multi-tiered fractured craters, glowing warm-gold/vermilion subterranean veins,
     golden-vermilion damaru/crescent shockwave rings, airborne rock slabs, and cosmic embers.
  2. `vajra_thunder_crater_frame(canon="indra", phase=0.6, view="side", ...)`
     Indra raises the glowing golden Vajra to summon jagged warm-amber forked lightning
     bolts from layered twilight-plum storm clouds into a deep terraced crater with
     tumbling faceted sandstone slabs, drop shadows, and billowing smoke/dust.
  3. `blade_ground_cleave_frame(canon="durga", weapon="khadga", phase=0.6, view="side", ...)`
     Durga / Parashurama / Ravana slams a glowing blade directly into the earth, launching
     a blazing crescent ground-trench slash wake of terraced upturned rock slabs, flying
     pebbles, billowing ochre dust, and a sweeping vermilion-gold crescent energy wave.
  4. `divine_arrow_crater_frame(canon="rama", weapon="kodanda", phase=0.6, view="side", ...)`
     Rama / Arjuna looses a blazing celestial arrow from a clearly visible drawn bow that
     strikes the earth and erupts into a radiant solar-gold Astra crater ring, flared
     celestial dharma light-pillar with helical ribbons, tumbling rocks, and rising petal-sparks.
  5. `chakra_ground_carve_frame(canon="vishnu", phase=0.6, view="side", ...)`
     Vishnu / Krishna launches the spinning Sudarshana Chakra, carving a glowing molten
     furrow with scorched earth berms, heat cracks, flying rock clods, and spark fountains
     before arcing smoothly back onto his raised index finger.

Editorial & Directing Metadata:
  - `USAGE_NOTES` (structured `when_to_use`, `avoid_when`, `narration_beats`,
    `recommended_views`, `recommended_sfx` for every move).
  - `MYTHIC_ENV_IMPACT_MOVES` (ordered tuple of all 5 canonical move names).

Palette Policy:
  100% warm grainy Shin-chan crayon palette: warm ink (#2a1d14 / #2a1f45), warm parchment
  (#f4ead6 / #faf2dc), sacred ash (#d5cbb8 / #ebe3d2), saffron & temple gold (#e8a838 /
  #f6d47a), vermilion & ember (#c84228 / #d95c26), terracotta & sandstone earth (#8e3c2c /
  #b85c3a / #c9b492), warm plum storm slate (#463954 / #615170). Zero pure black, zero
  pure white, zero neon RGB, zero cold cyan.
"""

from __future__ import annotations

import inspect
import itertools
import math
import os
import re
import sys
from typing import Any, Dict, List, Optional, Sequence, Tuple

__version__ = "54.0.0"
KIT_VERSION = "54.0.0"

__all__ = [
    "__version__",
    "KIT_VERSION",
    "MYTHIC_ENV_IMPACT_MOVES",
    "BIRDSEYE_IMPACT_STYLES",
    "USAGE_NOTES",
    "MYTHIC_ENV_IMPACT_USAGE_NOTES",
    "shiva_tandava_stomp_frame",
    "vajra_thunder_crater_frame",
    "blade_ground_cleave_frame",
    "divine_arrow_crater_frame",
    "chakra_ground_carve_frame",
    "birdseye_shockwave_crater_frame",
    "mythic_env_impact_frame",
]

_HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

_UID_COUNTER = itertools.count(1)

# ---------------------------------------------------------------------------
# 1. CANONICAL WARM-CRAYON PALETTE (100% palette_audit --strict --strict-fx SAFE)
# ---------------------------------------------------------------------------

INK_WARM = "#2a1d14"          # Primary warm woodcut/crayon ink
INK_INDIGO = "#2a1f45"        # Secondary warm indigo-plum ink
INK_EARTH = "#5c3d28"         # Earthy umber linework
SHADOW_PLUM = "#5d4466"       # Warm plum cast shadow

PARCHMENT_BG = "#f4ead6"      # Primary warm storybook parchment
PARCHMENT_AGED = "#efe2c6"    # Aged parchment midtone
PARCHMENT_EDGE = "#d2b682"    # Warm vellum border/ridge
IVORY_WARM = "#faf2dc"        # Warm ivory highlight
CREAM_SOFT = "#fffaf0"        # Soft sunlit paper highlight
GOLD_CORE = "#fff4ca"         # Warm incandescent core
SOLAR_MIST = "#fffbe0"        # Soft radiant halo

ASH_LIGHT = "#ebe3d2"         # Sacred vibhuti ash light
ASH_MID = "#d5cbb8"           # Sacred vibhuti ash midtone
ASH_DARK = "#a89d8a"          # Sacred vibhuti ash shadow

GOLD_LIGHT = "#f6d47a"        # Bright sunlit gold / lightning core
GOLD_SAFFRON = "#e8a838"      # Signature warm saffron-gold
GOLD_TEMPLE = "#e0b44a"       # Canonical temple gold
GOLD_ANTIQUE = "#d49a38"      # Burnished antique gold
GOLD_DEEP = "#9c6b1c"         # Deep antique gold shadow
AMBER_LIGHTNING = "#e89228"   # Warm amber thunderbolt body
MAGMA_GLOW = "#f08c28"        # Subterranean molten amber glow
PETAL_GOLD = "#f8dc8c"        # Radiant Astra petal-spark gold

VERMILION = "#c84228"         # Signature warm vermilion
EMBER_ORANGE = "#d95c26"      # Glowing ember & spark orange
FLAME_ORANGE = "#e87a24"      # Sacred flame orange
KUMKUM_DEEP = "#8e2a22"       # Deep crimson/kumkum shadow
TERRACOTTA = "#8e3c2c"        # Rich terracotta earth & dust
TERRACOTTA_LIGHT = "#b85c3a"  # Lit terracotta rock facet
TERRACOTTA_SHADE = "#743022"  # Shaded terracotta rock facet

STEEL_LIGHT = "#c9cedc"       # Warm muted steel highlight
STEEL_MID = "#aeb8cc"         # Khadga / Trishula / Parashu steel
STEEL_DARK = "#7d889c"        # Shaded steel fuller

SANDSTONE = "#c9b492"         # Warm temple sandstone ground
OCHRE_WARM = "#d8a862"        # Sunlit ochre dust & rock highlight
OCHRE_DUST = "#e4c28a"        # Soft warm ochre billow midtone
CLAY_MID = "#b89568"          # Battlefield clay midtone
CLAY_DARK = "#8a5a3a"         # Shaded earth & boulder face
EARTH_DEEP = "#633f28"        # Deep crater & fissure interior
CRATER_UMBER = "#4d2f1e"      # Inner crater cliff wall shadow
CRATER_PIT = "#382115"        # Deepest crater core / fracture pit
DUST_PEACH = "#f2d6ae"        # Sunlit dust rim highlight
WOOD_UMBER = "#7a4e2c"        # Warm teak shaft / bow wood

STORM_DARK = "#463954"        # Warm twilight plum storm belly
STORM_MID = "#615170"         # Warm plum-slate storm cloud
STORM_LIGHT = "#857494"       # Cloud rim highlight
STORM_SKY = "#dcd1c2"         # Overcast warm parchment sky

# Canonical embedded crayon filter (deduplicated once per outer <svg>)
_CRAYON_FILTER_DEF = (
    '<filter id="crayon" x="-6%" y="-6%" width="112%" height="112%">'
    '<feTurbulence type="fractalNoise" baseFrequency="0.018" numOctaves="2" seed="4" result="warp"/>'
    '<feDisplacementMap in="SourceGraphic" in2="warp" scale="5.5" result="wob"/>'
    '<feTurbulence type="fractalNoise" baseFrequency="0.44 0.30" numOctaves="3" seed="11" result="grain"/>'
    '<feColorMatrix in="grain" type="matrix" '
    'values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  2.5 0 0 0 -0.16" result="mask"/>'
    '<feComposite in="wob" in2="mask" operator="in"/>'
    '</filter>'
)

_CRAYON_FILTER_RE = re.compile(
    r'<filter\b[^>]*\bid\s*=\s*["\']crayon["\'][^>]*>.*?</filter>',
    re.DOTALL | re.IGNORECASE,
)
_EMPTY_DEFS_RE = re.compile(r'<defs>\s*</defs>', re.DOTALL | re.IGNORECASE)

# ---------------------------------------------------------------------------
# 2. REGISTRY & STRUCTURED DIRECTING USAGE NOTES
# ---------------------------------------------------------------------------

MYTHIC_ENV_IMPACT_MOVES: Tuple[str, ...] = (
    "shiva_tandava_stomp",
    "vajra_thunder_crater",
    "blade_ground_cleave",
    "divine_arrow_crater",
    "chakra_ground_carve",
)

BIRDSEYE_IMPACT_STYLES: Tuple[str, ...] = (
    "shiva_tandava_stomp",
    "vajra_thunder_crater",
    "brahmastra_blast",
    "chakra_ground_carve",
    "blade_ground_cleave",
)

_CANON_ALIASES: Dict[str, str] = {
    "parashurama": "rishi",
    "parasurama": "rishi",
    "arjuna": "pandava",
    "arjun": "pandava",
    "bhima": "pandava",
    "yudhishthira": "pandava",
    "lakshmana": "rama",
    "devi": "durga",
    "shakti": "durga",
    "mahadev": "shiva",
    "rudra": "shiva",
    "shankar": "shiva",
    "devendra": "indra",
    "shakra": "indra",
    "narayana": "vishnu",
    "hari": "vishnu",
    "govinda": "krishna",
    "vasudeva": "krishna",
}

USAGE_NOTES: Dict[str, Dict[str, Any]] = {
    "shiva_tandava_stomp": {
        "title": "Shiva Tandava Earth-Stomp & Trishula Plant",
        "default_canon": "shiva",
        "when_to_use": (
            "Use for cosmic turning points, Rudra's righteous wrath, or awe-inspiring "
            "manifestations of Shiva's power: the opening beat of the Rudra Tandava, "
            "shattering Daksha's arrogance, halting an advancing asura host with a single "
            "earth-shaking stomp, or anchoring the Trishula to proclaim cosmic order."
        ),
        "avoid_when": (
            "Avoid during serene Kailasa meditation, gentle Parvati dialogues, or subtle "
            "devotional blessings where violent ground fissures and embers would break the "
            "contemplative mood."
        ),
        "narration_beats": [
            "Beat 1 — Cosmic Lift (phase 0.00-0.28): Tension inhale as Shiva coils and raises the "
            "Trishula while sacred vibhuti ash swirls upward ('the mountains fell silent as Mahadev lifted his foot').",
            "Beat 2 — Tandava Stomp & Trishula Plant (phase 0.28-0.55): Hard percussive verb "
            "('stomped', 'struck', 'planted') synced directly to the Trishula impact, weighty lunge, and micro camera shake.",
            "Beat 3 — Fissures & Damaru Resonance (phase 0.55-1.00): Dramatic awe beat as "
            "terraced gold-and-vermilion fissures spiderweb outward, golden-vermilion damaru/crescent shockwave rings expand, rock slabs erupt, and cosmic embers rise.",
        ],
        "recommended_views": {
            "side": "Best for showing the full body-drop arc, planted Trishula leverage, parabolic rock slabs, and fissures racing horizontally across the battlefield.",
            "3/4": "Best for cinematic heroic framing that pairs Shiva's facial expression and raised Trishula with a deep foreshortened crater spreading diagonally.",
            "front": "Best for monumental divine-awe reveals and YouTube Short scroll-stopper hooks where radial cracks and damaru rings rush straight toward the viewer.",
            "birdseye": "Best for cosmic god-view devastation: concentric warm-gold/vermilion damaru shockwave donuts, 360-degree radial fissures, billowing vibhuti-ash rings, and outward-radiating Yutapon rock slabs.",
        },
        "recommended_sfx": [
            "Lift (0.00-0.28): Deep resonant Shankha/tanpura swell + rapid dry damaru roll building intensity.",
            "Stomp (0.28-0.55): Sub-bass tectonic slam + metallic Trishula shaft ring + crisp granite crack.",
            "Resonance (0.55-1.00): Echoing double-headed damaru pulse + tumbling rock debris + crackling ember hiss.",
        ],
    },
    "vajra_thunder_crater": {
        "title": "Indra Vajra Sky-Call & Thunder Crater",
        "default_canon": "indra",
        "when_to_use": (
            "Use for sky-shattering divine retribution, mountain-cleaving legends (Indra "
            "clipping the wings of mountains or slaying Vritra), or dramatic monsoon-storm "
            "interventions where celestial thunder transforms the battlefield terrain."
        ),
        "avoid_when": (
            "Avoid in indoor palace courts, quiet forest hermitages, or low-stakes duels "
            "where storm clouds and a smoking lightning crater would feel disproportionate."
        ),
        "narration_beats": [
            "Beat 1 — Storm Gathering (phase 0.00-0.30): Darkening warm plum-indigo clouds roll "
            "in as Indra coils and lifts the golden Vajra skyward ('he raised the bone of Sage Dadhichi toward the heavens').",
            "Beat 2 — Thunder Bolt & Blast (phase 0.30-0.65): Sharp explosive syllable "
            "('thundered', 'crashed', 'shattered') timed to the jagged warm-amber forked lightning striking the crater core.",
            "Beat 3 — Terraced Crater & Tumbling Slabs (phase 0.65-1.00): Gravity beat as faceted "
            "sandstone rock slabs arc overhead with drop shadows and warm billowing smoke curls out of the glowing terraced pit.",
        ],
        "recommended_views": {
            "side": "Best for clear cause-and-effect staging: raised Vajra on the left calling forked lightning into a deep terraced crater on the right.",
            "3/4": "Best for dramatic diagonal depth linking Indra's storm-calling posture with a multi-tiered crater and airborne boulders.",
            "front": "Best for overwhelming vertical power as storm clouds and twin forked lightning bolts frame Indra directly above the viewer.",
            "birdseye": "Best for looking straight down through a parted twilight-plum storm eye as radial forked warm-amber lightning blasts a terraced crater basin and concentric thunder shockwave rings.",
        },
        "recommended_sfx": [
            "Gather (0.00-0.30): Rolling distant thunder rumble + wind gust + golden metallic Vajra hum.",
            "Strike (0.30-0.65): Whip-sharp lightning crack + explosive rock-blast transient + high-energy electric sizzle.",
            "Aftershock (0.65-1.00): Falling rock-slab thuds + low crater rumble + hissing steam and smoke.",
        ],
    },
    "blade_ground_cleave": {
        "title": "Mythic Blade Earth-Slam & Ground-Wave Furrow",
        "default_canon": "durga",
        "when_to_use": (
            "Use for ferocious battlefield finishers and terrain-splitting melee strikes: "
            "Devi Durga cleaving through Mahishasura's ranks with her Khadga, Parashurama "
            "splitting the earth with his Parashu axe, or Ravana unleashing the Chandrahasa "
            "to send a tearing crescent shockwave across Lanka's war-field."
        ),
        "avoid_when": (
            "Avoid during delicate stealth scenes, archery exchanges, or compassionate "
            "mercy beats where a violent earth-rending furrow clashes with the emotional arc."
        ),
        "narration_beats": [
            "Beat 1 — Overhead Windup (phase 0.00-0.28): Warrior coils backward and lifts the glowing "
            "blade high ('lifting the sacred steel above the dust of battle').",
            "Beat 2 — Earth-Cleaving Slam (phase 0.28-0.52): Fast downward vermilion-gold "
            "brushwork smear crescent as the warrior lunges and drives the blade straight into the battlefield floor.",
            "Beat 3 — Blazing Crescent Ground-Trench Wake (phase 0.52-1.00): Sustained momentum beat "
            "as terraced upturned rock slabs, flying pebbles, ochre dust billows, and a blazing crescent slash wave rip forward.",
        ],
        "recommended_views": {
            "side": "Best for showcasing the sweeping overhead smear arc, grounded blade contact, and horizontal tearing trench racing toward an unseen enemy.",
            "3/4": "Best for dynamic warrior silhouettes lunging into a diagonal earth-rending furrow with tumbling slabs.",
            "front": "Best for visceral first-person danger as the cleaved molten trench splits directly toward the viewer with rock slabs bursting outward.",
            "birdseye": "Best for tactical aerial battle clarity showing a blazing crescent earth-cleave furrow ripping across the terrain with upturned rock slabs and circular dust billows.",
        },
        "recommended_sfx": [
            "Windup (0.00-0.28): Resonant steel unsheath shimmer + fiery whoosh inhale.",
            "Slam (0.28-0.52): Heavy steel-on-stone cleave impact + booming bass thud.",
            "Furrow (0.52-1.00): Tearing earth-rip roar + cascading rock-slab & pebble scatter + blazing crescent slash tail.",
        ],
    },
    "divine_arrow_crater": {
        "title": "Celestial Arrow Release & Golden Dharma-Pillar Crater",
        "default_canon": "rama",
        "when_to_use": (
            "Use for legendary divine Astra releases (Rama's Kodanda, Arjuna's Gandiva, "
            "Brahmastra or Agneyastra ground-strikes) where disciplined archery prowess "
            "culminates in a radiant, awe-inspiring solar-gold Astra crater ring and pillar of dharma."
        ),
        "avoid_when": (
            "Avoid for rapid close-quarters sword brawls or comic-relief beats where a "
            "solemn celestial bow draw and towering dharma-pillar would feel over-scaled."
        ),
        "narration_beats": [
            "Beat 1 — Full Bow Draw (phase 0.00-0.32): Measured, focused narration as the "
            "archer leans into a taut draw and the arrowhead ignites ('drawing the great Kodanda to the ear').",
            "Beat 2 — Blazing Release (phase 0.32-0.52): Crisp release beat ('loosed', 'flew "
            "like a falling sun') as the fiery comet-arrow streaks downward.",
            "Beat 3 — Solar-Gold Astra Eruption (phase 0.52-1.00): Radiant payoff beat as the "
            "earth fractures into a terraced crater, a solar-gold Astra ring locks in, a flared dharma-pillar rises, and golden petal-sparks ascend.",
        ],
        "recommended_views": {
            "side": "Best for clear left-to-right archery storytelling: full drawn bow silhouette on the left, blazing trajectory, and towering dharma-pillar on the right.",
            "3/4": "Best for heroic archer framing connecting a crisp 3/4 Kodanda/Gandiva draw with an erupting golden Astra crater.",
            "front": "Best for monumental archer framing where the drawn bow cuts cleanly across the stance and the golden dharma-pillar erupts right in front.",
            "birdseye": "Best for apocalyptic Brahmastra / divine Astra scale: rotating concentric solar-gold dharma-mandala blast donuts, radial subterranean fissures, and rising petal-sparks seen from high above.",
        },
        "recommended_sfx": [
            "Draw (0.00-0.32): Taut bowstring creak + shimmering celestial chime + rising golden hum.",
            "Release (0.32-0.52): Crisp bowstring twang + blazing comet-arrow whistle.",
            "Eruption (0.52-1.00): Deep resonant gong-boom + fractured earth rumble + radiant choral-bell Astra shimmer.",
        ],
    },
    "chakra_ground_carve": {
        "title": "Sudarshana Chakra Fiery Ground-Carve & Finger Return",
        "default_canon": "vishnu",
        "when_to_use": (
            "Use for Vishnu or Krishna's unmistakable sovereign intervention: carving a "
            "molten boundary of dharma across the battlefield, sweeping away dark illusions with "
            "solar fire, and demonstrating effortless divine mastery as the Chakra curves "
            "smoothly back onto the raised index finger."
        ),
        "avoid_when": (
            "Avoid when Vishnu/Krishna is acting strictly as a calm charioteer or counselor "
            "(e.g., Gita discourse) before the moment of divine weapon invocation."
        ),
        "narration_beats": [
            "Beat 1 — Finger Launch (phase 0.00-0.22): Calm authority as the spinning "
            "Sudarshana Chakra lifts off the raised index finger ('with a gentle flick, the Sudarshana awakened').",
            "Beat 2 — Molten Ground-Carve (phase 0.22-0.66): Kinetic action beat as the "
            "serrated golden disc slices a deep molten furrow with scorched earth berms, heat cracks, flying clods, and spraying spark fountains.",
            "Beat 3 — Boomerang Return to Finger (phase 0.66-1.00): Iconic closing flourish as "
            "the Chakra arcs smoothly back onto the raised index finger with a golden starburst while the molten furrow glows below.",
        ],
        "recommended_views": {
            "side": "Best for showing the full S-curve launch, deep molten ground furrow, and sweeping boomerang arc back onto the raised index finger.",
            "3/4": "Best for balanced regal staging showing Vishnu/Krishna's poised gesture alongside a diagonal glowing furrow.",
            "front": "Best for dramatic foreground immersion as the Chakra carves molten fire and sparks directly across the foreground before looping back onto the raised finger.",
            "birdseye": "Best for showcasing the Sudarshana Chakra carving a glowing curved molten trench and scorched berm arc across the battlefield from directly overhead.",
        },
        "recommended_sfx": [
            "Launch (0.00-0.22): High crystalline spinning hum + soft solar chime.",
            "Carve (0.22-0.66): Sizzling molten earth gouge + fierce metallic buzz + crackling spark shower.",
            "Return (0.66-1.00): Rising harmonic boomerang whoosh + crisp golden bell lock on finger catch.",
        ],
    },
    "birdseye_shockwave_crater": {
        "title": "Bird's-Eye Overhead Crater Shockwaves, Brahmastra Blast Rings & Earth Fissures",
        "default_canon": "shiva",
        "when_to_use": (
            "Use for high-altitude god-view scale beats immediately following a mythic strike: "
            "Shiva Tandava stomp shockwaves, Indra Vajra storm-eye crater blasts, Brahmastra "
            "solar-mandala detonation rings, Sudarshana Chakra curved molten earth-carves, or "
            "epic terrain-splitting blade cleaves seen from high above the battlefield."
        ),
        "avoid_when": (
            "Avoid when facial acting, hand-weapon grip choreography, or close-up dialogue "
            "is the primary storytelling beat (cut to `3/4` or `front` first, then cut to `birdseye` on impact)."
        ),
        "narration_beats": [
            "Beat 1 — Epicenter Ignition (phase 0.00-0.25): Ground zero flashes incandescent gold-vermilion as the terraced crater pit opens beneath the aerial camera.",
            "Beat 2 — Shockwave Donut & Fissure Rupture (phase 0.25-0.65): Concentric warm-gold and vermilion shockwave donuts expand 360 degrees while jagged subterranean fissures spiderweb outward and Yutapon rock slabs erupt toward the lens.",
            "Beat 3 — Billowing Dust Ring & Aftershock (phase 0.65-1.00): Circular billowing dust and ash rings roll past the crater rim as embers and debris settle across the fractured terrain.",
        ],
        "recommended_views": {
            "birdseye": "Primary true nadir / top-down aerial camera view (aliases: `top_down`, `overhead`, `aerial`).",
        },
        "recommended_sfx": [
            "Ignition (0.00-0.25): Sub-bass detonation thump + sharp tectonic crack.",
            "Expansion (0.25-0.65): Sweeping supersonic shockwave whoosh + thunder/astra resonance + tumbling Yutapon rock clatter.",
            "Aftershock (0.65-1.00): Deep rolling earthquake rumble + billowing dust hiss + shimmering ember tail.",
        ],
    },
}

MYTHIC_ENV_IMPACT_USAGE_NOTES = USAGE_NOTES

# ---------------------------------------------------------------------------
# 3. SAFE MATH, SANITIZATION & GEOMETRY HELPERS
# ---------------------------------------------------------------------------


def _next_uid(prefix: str = "mei") -> str:
    return f"{prefix}_{next(_UID_COUNTER)}"


def _clean_uid(uid: Optional[str], prefix: str = "mei") -> str:
    if uid is None:
        return _next_uid(prefix)
    raw = re.sub(r"[^A-Za-z0-9_-]", "_", str(uid).strip())
    if not raw or not raw[0].isalpha():
        raw = f"{prefix}_{raw}" if raw else _next_uid(prefix)
    return raw


def _safe_float(val: Any, default: float = 0.6) -> float:
    if val is None or isinstance(val, bool):
        return default
    try:
        f = float(val)
    except (TypeError, ValueError):
        return default
    if math.isnan(f) or math.isinf(f):
        return default
    return f


def _clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else (hi if v > hi else float(v))


def _clamp01(v: float) -> float:
    return _clamp(v, 0.0, 1.0)


def _lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def _ease_out(u: float) -> float:
    u = _clamp01(u)
    return 1.0 - (1.0 - u) ** 3


def _ease_in(u: float) -> float:
    u = _clamp01(u)
    return u * u * u


def _ease_inout(u: float) -> float:
    u = _clamp01(u)
    return u * u * (3.0 - 2.0 * u)


def _hash01(n: int, seed: int = 17) -> float:
    v = math.sin(float(n) * 127.1 + float(seed) * 311.7) * 43758.5453123
    return v - math.floor(v)


def _fmt(v: float) -> str:
    return f"{_safe_float(v, 0.0):.1f}"


def _norm_view(view: Optional[str]) -> str:
    if not view:
        return "side"
    vn = str(view).strip().lower().replace("-", "_").replace("/", "_").replace("'", "").replace(" ", "_")
    if vn in ("birdseye", "birds_eye", "bird_eye", "top_down", "topdown", "overhead", "aerial", "nadir"):
        return "birdseye"
    if vn in ("front", "frontal", "front_view"):
        return "front"
    if vn in ("3_4", "34", "three_quarter", "three_quarters", "tq"):
        return "three_quarter"
    return "side"


def _safe_bg(bg: Any, default: str = PARCHMENT_BG) -> str:
    if not isinstance(bg, str) or not bg.strip():
        return default
    s = bg.strip()
    if re.fullmatch(r"#[0-9a-fA-F]{6}", s):
        low = s.lower()
        if int(low[1:], 16) in (0, 16777215):
            return default
        return s
    return default


def _strip_crayon_filter_defs(svg_chunk: str) -> str:
    out = _CRAYON_FILTER_RE.sub("", svg_chunk)
    out = _EMPTY_DEFS_RE.sub("", out)
    return out


def _smooth_open_path(pts: Sequence[Tuple[float, float]]) -> str:
    if not pts:
        return ""
    if len(pts) == 1:
        return f"M{_fmt(pts[0][0])} {_fmt(pts[0][1])}"
    if len(pts) == 2:
        return f"M{_fmt(pts[0][0])} {_fmt(pts[0][1])} L{_fmt(pts[1][0])} {_fmt(pts[1][1])}"
    segs = [f"M{_fmt(pts[0][0])} {_fmt(pts[0][1])}"]
    for i in range(1, len(pts) - 1):
        mx = 0.5 * (pts[i][0] + pts[i + 1][0])
        my = 0.5 * (pts[i][1] + pts[i + 1][1])
        segs.append(f"Q{_fmt(pts[i][0])} {_fmt(pts[i][1])} {_fmt(mx)} {_fmt(my)}")
    segs.append(f"L{_fmt(pts[-1][0])} {_fmt(pts[-1][1])}")
    return " ".join(segs)


def _tapered_ribbon_path(
    pts: Sequence[Tuple[float, float]],
    max_half_w: float,
    tip_taper: float = 0.12,
    tail_taper: float = 0.08,
) -> str:
    n = len(pts)
    if n < 2:
        return ""
    left_pts: List[Tuple[float, float]] = []
    right_pts: List[Tuple[float, float]] = []
    for i in range(n):
        t = i / float(n - 1)
        if i == 0:
            dx = pts[1][0] - pts[0][0]
            dy = pts[1][1] - pts[0][1]
        elif i == n - 1:
            dx = pts[-1][0] - pts[-2][0]
            dy = pts[-1][1] - pts[-2][1]
        else:
            dx = pts[i + 1][0] - pts[i - 1][0]
            dy = pts[i + 1][1] - pts[i - 1][1]
        dist = math.hypot(dx, dy) or 1.0
        nx = -dy / dist
        ny = dx / dist
        profile = math.sin(math.pi * _clamp01(t)) ** 0.72
        hw = max_half_w * (tail_taper + (1.0 - tail_taper) * profile)
        if t > 0.85:
            hw *= _lerp(1.0, tip_taper, (t - 0.85) / 0.15)
        left_pts.append((pts[i][0] + nx * hw, pts[i][1] + ny * hw))
        right_pts.append((pts[i][0] - nx * hw, pts[i][1] - ny * hw))
    poly = left_pts + list(reversed(right_pts))
    d = [f"M{_fmt(poly[0][0])} {_fmt(poly[0][1])}"]
    for px, py in poly[1:]:
        d.append(f"L{_fmt(px)} {_fmt(py)}")
    d.append("Z")
    return " ".join(d)


def _tapered_crack_poly(
    pts: Sequence[Tuple[float, float]],
    start_hw: float,
    end_hw: float = 0.8,
) -> str:
    """Build a jagged variable-width polygon along a polyline (wide at crater, sharp at tip)."""
    n = len(pts)
    if n < 2:
        return ""
    left_pts: List[Tuple[float, float]] = []
    right_pts: List[Tuple[float, float]] = []
    for i in range(n):
        t = i / float(n - 1)
        if i == 0:
            dx, dy = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
        elif i == n - 1:
            dx, dy = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        dist = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / dist, dx / dist
        hw = _lerp(start_hw, end_hw, t ** 0.82)
        left_pts.append((pts[i][0] + nx * hw, pts[i][1] + ny * hw))
        right_pts.append((pts[i][0] - nx * hw, pts[i][1] - ny * hw))
    poly = left_pts + list(reversed(right_pts))
    return "M" + " L".join(f"{_fmt(x)} {_fmt(y)}" for x, y in poly) + " Z"


def _star4_svg(cx: float, cy: float, r: float, color: str = GOLD_LIGHT, op: float = 0.90) -> str:
    ri = r * 0.28
    pts = [
        (cx, cy - r), (cx + ri, cy - ri),
        (cx + r, cy), (cx + ri, cy + ri),
        (cx, cy + r), (cx - ri, cy + ri),
        (cx - r, cy), (cx - ri, cy - ri),
    ]
    d = "M" + " L".join(f"{_fmt(x)} {_fmt(y)}" for x, y in pts) + " Z"
    return f'<path d="{d}" fill="{color}" opacity="{_clamp01(op):.3f}" stroke="none"/>'


def _impact_shake(u: float, t_peak: float, amp: float, seed: int = 7) -> Tuple[float, float]:
    """Damped anime impact micro-shake centered around `t_peak`."""
    dt = u - t_peak
    if dt < -0.02 or dt > 0.26:
        return 0.0, 0.0
    env = math.exp(-max(0.0, dt) * 14.0) * (1.0 if dt >= 0.0 else _clamp01((dt + 0.02) / 0.02))
    sx = math.sin(dt * 95.0 + seed * 1.7) * amp * env
    sy = math.cos(dt * 115.0 + seed * 2.3) * amp * 0.72 * env
    return sx, sy


def _apply_pivot_xform(
    pt: Tuple[float, float],
    pivot_x: float,
    pivot_y: float,
    lean_deg: float,
    sx: float,
    sy: float,
    dx_shift: float = 0.0,
    dy_shift: float = 0.0,
) -> Tuple[float, float]:
    """Apply exact SVG transform: translate(px+dx, py+dy) rotate(lean) scale(sx, sy) translate(-px, -py)."""
    lx = (pt[0] - pivot_x) * sx
    ly = (pt[1] - pivot_y) * sy
    rad = math.radians(lean_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    rx = lx * ca - ly * sa
    ry = lx * sa + ly * ca
    return (pivot_x + dx_shift + rx, pivot_y + dy_shift + ry)


# ---------------------------------------------------------------------------
# 4. EXACT CHARACTER BUILDER & HAND-WEAPON SYNC ENGINE (SIDE + 3/4 + FRONT)
# ---------------------------------------------------------------------------


def _arm_wrist_design(
    arm: Any, view: str, facing: int, sw: float, db: float = 0.0
) -> Tuple[Tuple[float, float], Tuple[float, float], Tuple[float, float]]:
    """Compute exact (shoulder, elbow, wrist) in Figure design coordinates matching crayon_human."""
    fd = 1 if facing >= 0 else -1
    ul = float(getattr(arm, "ul", 200.0))
    fl = float(getattr(arm, "fl", 198.0))
    u_ang = float(getattr(arm, "upper", 10.0))
    f_ang = float(getattr(arm, "fore", 6.0))
    dy = float(getattr(arm, "dy", 0.0))
    sd = int(getattr(arm, "sd", 1))
    is_back = bool(getattr(arm, "back", False))

    if view == "side":
        is_far = (sd == fd) or is_back
        sx = 540.0 + (fd * (14.0 + 14.0 * db) if is_far else -fd * (14.0 + 12.0 * db))
        sy = 982.0 + dy
        eff_u = (sd * u_ang) * fd
        raw_f = (sd * f_ang) * fd
        if (sd * fd) < 0 and f_ang > u_ang:
            eff_f = min(eff_u - 6.0, raw_f)
        else:
            eff_f = max(eff_u + 6.0, raw_f)
        ur = math.radians(eff_u)
        fr = math.radians(eff_f)
        ex = sx + fd * ul * math.sin(ur)
        ey = sy + ul * math.cos(ur)
        wx = ex + fd * fl * math.sin(fr)
        wy = ey + fl * math.cos(fr)
        return (sx, sy), (ex, ey), (wx, wy)
    elif view == "three_quarter":
        is_far = (sd == fd) or is_back
        sw_eff = (float(sw) * (0.72 if is_far else 0.94)) - 6.0
        sx = 540.0 + sd * sw_eff
        sy = 985.0 + dy
        ur = math.radians(u_ang)
        fr = math.radians(f_ang)
        ex = sx + sd * ul * math.sin(ur)
        ey = sy + ul * math.cos(ur)
        wx = ex + sd * fl * math.sin(fr)
        wy = ey + fl * math.cos(fr)
        return (sx, sy), (ex, ey), (wx, wy)
    else:
        sw_eff = (float(sw) - 8.0) if abs(float(sw) - 148.0) > 0.5 else 140.0
        sx = 540.0 + sd * sw_eff
        sy = 985.0 + dy
        ur = math.radians(u_ang)
        fr = math.radians(f_ang)
        ex = sx + sd * ul * math.sin(ur)
        ey = sy + ul * math.cos(ur)
        wx = ex + sd * fl * math.sin(fr)
        wy = ey + fl * math.cos(fr)
        return (sx, sy), (ex, ey), (wx, wy)


def _design_to_screen(dx: float, dy: float, cx: float, base_y: float, scale: float) -> Tuple[float, float]:
    return (cx + (dx - 540.0) * scale, base_y + (dy - 745.0) * scale)


def _select_primary_arms(arms: Sequence[Any], view: str, facing: int = 1) -> Tuple[Optional[Any], Optional[Any]]:
    """Return (primary_arm, off_arm) where primary_arm is always foreground-visible."""
    if not arms:
        return None, None
    fd = 1 if facing >= 0 else -1
    front_arms = [a for a in arms if not getattr(a, "back", False)]
    pool = front_arms if front_arms else list(arms)
    if view in ("side", "three_quarter"):
        near = [a for a in pool if int(getattr(a, "sd", 1)) == -fd]
        far = [a for a in pool if int(getattr(a, "sd", 1)) == fd]
        prim = near[0] if near else pool[0]
        off = far[0] if far else (pool[1] if len(pool) > 1 else prim)
        return prim, off
    else:
        right = [a for a in pool if int(getattr(a, "sd", 1)) == 1]
        left = [a for a in pool if int(getattr(a, "sd", 1)) == -1]
        prim = right[0] if right else pool[0]
        off = left[0] if left else (pool[1] if len(pool) > 1 else prim)
        return prim, off


def _build_synced_character(
    canon: Any,
    fallback: str,
    view: str,
    cx: float,
    base_y: float,
    scale: float,
    uid: str,
    *,
    halo: bool = False,
    expression: str = "fierce",
    prim_pose: Tuple[float, float, str] = (40.0, 80.0, "fist"),
    off_pose: Optional[Tuple[float, float, str]] = None,
    extra_arm_retract: bool = True,
    leg_stride: float = 0.0,
    facing: int = 1,
    ground_y: Optional[float] = None,
    lean_deg: float = 0.0,
    squash_y: float = 1.0,
    shift_x: float = 0.0,
    shift_y: float = 0.0,
) -> Dict[str, Any]:
    """Build a canon character with exact hand-posed arms, foot-anchored weight/lean kinematics,
    and mathematically synced screen-space hand anchors."""
    import kit_registry

    key_raw = str(canon).strip().lower() if canon is not None else ""
    key = _CANON_ALIASES.get(key_raw, key_raw) or fallback
    try:
        builder = kit_registry.get_character(key)
    except (KeyError, ValueError, TypeError):
        builder = kit_registry.get_character(fallback)

    sig = inspect.signature(builder)
    params = sig.parameters
    has_varkw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())

    desired: Dict[str, Any] = {
        "uid": uid,
        "view": view,
        "facing": 1 if facing >= 0 else -1,
        "hide_hand_weapon": True,
        "halo": bool(halo),
    }
    if "em" in params:
        desired["em"] = expression
    call_kw = {k: v for k, v in desired.items() if k in params or has_varkw}
    fig = builder(**call_kw)

    if not halo and hasattr(fig, "show_halo"):
        fig.show_halo = False

    arms = getattr(fig, "arms", [])
    prim_arm, off_arm = _select_primary_arms(arms, view=view, facing=facing)

    for a in arms:
        if hasattr(a, "hold"):
            a.hold = None
        sign_s = (int(getattr(a, "sd", 1)) * (1 if facing >= 0 else -1)) if view == "side" else 1
        if a is prim_arm:
            a.upper = float(prim_pose[0]) * sign_s
            a.fore = float(prim_pose[1]) * sign_s
            a.hand = str(prim_pose[2])
        elif off_arm is not None and a is off_arm and off_pose is not None:
            a.upper = float(off_pose[0]) * sign_s
            a.fore = float(off_pose[1]) * sign_s
            a.hand = str(off_pose[2])
        elif extra_arm_retract:
            if view == "side":
                a.upper = -18.0 * sign_s
                a.fore = -8.0 * sign_s
                a.hand = "open"
            else:
                a.upper = 48.0
                a.fore = 128.0
                a.hand = "open"

    if abs(leg_stride) > 0.01 and hasattr(fig, "legs") and isinstance(fig.legs, dict):
        if view == "side":
            fig.legs["stride"] = float(leg_stride)
        else:
            fig.legs["spread"] = float(abs(leg_stride)) * 0.55

    if hasattr(fig, "layers") and isinstance(fig.layers, dict) and hasattr(fig, "_arms"):
        fig.layers["arms"] = []
        fig.layers["arms_back"] = []
        if "hands" in fig.layers:
            fig.layers["hands"] = []
        fig._arms()

    fig.place(cx, base_y, scale=scale, flip=False)

    sw = float(getattr(fig, "sw", 148.0))
    db = 0.0
    if view in ("side", "three_quarter") and hasattr(fig, "_body_metrics_side"):
        try:
            db = float(fig._body_metrics_side().get("db", 0.0))
        except Exception:
            db = 0.0

    # Foot-anchored weight & anticipation transform
    sy_val = _clamp(squash_y, 0.85, 1.12)
    sx_val = 1.0 / math.sqrt(sy_val)
    piv_x = cx
    piv_y = ground_y if ground_y is not None else (base_y + (1898.0 - 745.0) * scale)
    has_xform = (abs(lean_deg) > 0.05) or (abs(sy_val - 1.0) > 0.002) or (abs(shift_x) > 0.1) or (abs(shift_y) > 0.1)

    def _xf(pt: Tuple[float, float]) -> Tuple[float, float]:
        if not has_xform:
            return pt
        return _apply_pivot_xform(pt, piv_x, piv_y, lean_deg, sx_val, sy_val, shift_x, shift_y)

    def _hand_info(arm_obj: Optional[Any]) -> Dict[str, Any]:
        if arm_obj is None:
            p0 = _xf((cx + 60.0 * scale, base_y + 120.0 * scale))
            return {"sx": p0[0], "sy": p0[1], "ex": cx, "ey": base_y + 100.0 * scale, "wrist": p0, "fist": p0, "tip": p0, "elbow": p0, "ang": 0.0}
        sh_d, el_d, wr_d = _arm_wrist_design(arm_obj, view=view, facing=facing, sw=sw, db=db)
        fdx = wr_d[0] - el_d[0]
        fdy = wr_d[1] - el_d[1]
        flen = math.hypot(fdx, fdy) or 1.0
        fist_d = (wr_d[0] + (fdx / flen) * 24.0, wr_d[1] + (fdy / flen) * 24.0)
        tip_d = (wr_d[0] + (fdx / flen) * 44.0, wr_d[1] + (fdy / flen) * 44.0)
        wr_s = _xf(_design_to_screen(wr_d[0], wr_d[1], cx, base_y, scale))
        fist_s = _xf(_design_to_screen(fist_d[0], fist_d[1], cx, base_y, scale))
        tip_s = _xf(_design_to_screen(tip_d[0], tip_d[1], cx, base_y, scale))
        el_s = _xf(_design_to_screen(el_d[0], el_d[1], cx, base_y, scale))
        ang = math.degrees(math.atan2(fist_s[1] - el_s[1], fist_s[0] - el_s[0]))
        return {
            "wrist": wr_s,
            "fist": fist_s,
            "tip": tip_s,
            "elbow": el_s,
            "sx": fist_s[0],
            "sy": fist_s[1],
            "ang": ang,
        }

    raw_svg = _strip_crayon_filter_defs(str(fig.svg()))
    if has_xform:
        xf_attr = (
            f' transform="translate({_fmt(piv_x + shift_x)} {_fmt(piv_y + shift_y)}) '
            f'rotate({_fmt(lean_deg)}) scale({sx_val:.4f} {sy_val:.4f}) '
            f'translate({_fmt(-piv_x)} {_fmt(-piv_y)})"'
        )
    else:
        xf_attr = ""
    return {
        "svg": f'<g id="{uid}_char"{xf_attr}>{raw_svg}</g>',
        "prim": _hand_info(prim_arm),
        "off": _hand_info(off_arm),
    }


# ---------------------------------------------------------------------------
# 5. SHARED WARM-CRAYON BACKDROP, CRATER, DEBRIS & VOLUMETRIC DUST ENGINE
# ---------------------------------------------------------------------------


def _battlefield_backdrop_svg(
    w: int,
    h: int,
    bg: str,
    uid: str,
    gy: float,
    focus_x: float,
    focus_y: float,
    *,
    stormy: bool = False,
    storm_intensity: float = 0.0,
    glow_color: str = GOLD_LIGHT,
    glow_strength: float = 0.55,
) -> Tuple[str, str]:
    """Return (defs_svg, backdrop_svg) in warm grainy Shin-chan crayon aesthetic."""
    sc = min(w / 1280.0, h / 720.0)
    bg_c = _safe_bg(bg, PARCHMENT_BG)
    gid_sky = f"{uid}_sky"
    gid_grd = f"{uid}_grd"
    gid_glow = f"{uid}_glow"
    gid_vig = f"{uid}_vig"

    sky_top = STORM_SKY if stormy else bg_c
    sky_bot = PARCHMENT_AGED if not stormy else SANDSTONE

    defs = (
        f'<linearGradient id="{gid_sky}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{sky_top}"/>'
        f'<stop offset="100%" stop-color="{sky_bot}"/>'
        f'</linearGradient>'
        f'<linearGradient id="{gid_grd}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{SANDSTONE}"/>'
        f'<stop offset="44%" stop-color="{CLAY_MID}"/>'
        f'<stop offset="100%" stop-color="{CLAY_DARK}"/>'
        f'</linearGradient>'
        f'<radialGradient id="{gid_glow}" cx="{_fmt(focus_x / max(1, w) * 100)}%" '
        f'cy="{_fmt(focus_y / max(1, h) * 100)}%" r="58%">'
        f'<stop offset="0%" stop-color="{glow_color}" stop-opacity="{0.46 * glow_strength:.3f}"/>'
        f'<stop offset="52%" stop-color="{GOLD_SAFFRON}" stop-opacity="{0.16 * glow_strength:.3f}"/>'
        f'<stop offset="100%" stop-color="{bg_c}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{gid_vig}" cx="50%" cy="48%" r="74%">'
        f'<stop offset="68%" stop-color="{INK_WARM}" stop-opacity="0"/>'
        f'<stop offset="100%" stop-color="{INK_WARM}" stop-opacity="0.24"/>'
        f'</radialGradient>'
    )

    parts: List[str] = [
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{gid_sky})"/>',
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{gid_glow})"/>',
    ]

    # Subtle radial action rays behind impact focus
    n_rays = 16
    max_r = math.hypot(w, h) * 0.88
    for i in range(n_rays):
        a0 = (2.0 * math.pi * i) / n_rays + 0.05 * _hash01(i, 29)
        span = (0.028 + 0.022 * _hash01(i, 37)) * (0.7 + 0.55 * glow_strength)
        x1 = focus_x + math.cos(a0 - span) * max_r
        y1 = focus_y + math.sin(a0 - span) * max_r
        x2 = focus_x + math.cos(a0 + span) * max_r
        y2 = focus_y + math.sin(a0 + span) * max_r
        col = GOLD_LIGHT if (i % 2 == 0) else IVORY_WARM
        op = (0.06 + 0.09 * glow_strength) * (0.7 + 0.3 * _hash01(i, 41))
        parts.append(
            f'<path d="M{_fmt(focus_x)} {_fmt(focus_y)} L{_fmt(x1)} {_fmt(y1)} '
            f'L{_fmt(x2)} {_fmt(y2)} Z" fill="{col}" opacity="{op:.3f}" stroke="none"/>'
        )

    # Storm clouds for Vajra thunder scenes
    if stormy and storm_intensity > 0.02:
        parts.append(_storm_clouds_svg(w, h, sc, storm_intensity, uid))

    # Distant mythic mountain / temple ridge silhouette (2 depth planes)
    parts.append(
        f'<path d="M0 {_fmt(gy)} Q{_fmt(w * 0.16)} {_fmt(gy - 62 * sc)} {_fmt(w * 0.34)} {_fmt(gy - 22 * sc)} '
        f'Q{_fmt(w * 0.58)} {_fmt(gy - 74 * sc)} {_fmt(w * 0.80)} {_fmt(gy - 28 * sc)} '
        f'Q{_fmt(w * 0.92)} {_fmt(gy - 46 * sc)} {_fmt(w)} {_fmt(gy - 16 * sc)} '
        f'L{_fmt(w)} {_fmt(h)} L0 {_fmt(h)} Z" fill="{PARCHMENT_EDGE}" opacity="0.48" stroke="none"/>'
    )
    parts.append(
        f'<path d="M0 {_fmt(gy)} Q{_fmt(w * 0.24)} {_fmt(gy - 28 * sc)} {_fmt(w * 0.48)} {_fmt(gy - 10 * sc)} '
        f'Q{_fmt(w * 0.76)} {_fmt(gy - 34 * sc)} {_fmt(w)} {_fmt(gy - 8 * sc)} '
        f'L{_fmt(w)} {_fmt(h)} L0 {_fmt(h)} Z" fill="{CLAY_MID}" opacity="0.28" stroke="none"/>'
    )

    # Battlefield ground plane
    parts.append(f'<rect x="0" y="{_fmt(gy)}" width="{w}" height="{_fmt(h - gy)}" fill="url(#{gid_grd})"/>')
    parts.append(
        f'<line x1="0" y1="{_fmt(gy)}" x2="{w}" y2="{_fmt(gy)}" '
        f'stroke="{INK_EARTH}" stroke-width="{_fmt(2.8 * sc)}" opacity="0.62"/>'
    )

    # Ground perspective texture streaks & scattered grit
    for k in range(14):
        gx0 = w * _hash01(k, 83)
        gy0 = gy + (h - gy) * (0.10 + 0.82 * _hash01(k, 89))
        glen = (38.0 + 96.0 * _hash01(k, 97)) * sc
        parts.append(
            f'<line x1="{_fmt(gx0)}" y1="{_fmt(gy0)}" x2="{_fmt(gx0 + glen)}" y2="{_fmt(gy0 + 2.2 * sc)}" '
            f'stroke="{EARTH_DEEP}" stroke-width="{_fmt(1.8 * sc)}" stroke-linecap="round" opacity="0.22"/>'
        )

    parts.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{gid_vig})" pointer-events="none"/>')
    return defs, "".join(parts)


def _storm_clouds_svg(w: int, h: int, sc: float, intensity: float, uid: str) -> str:
    """Multi-layered warm twilight plum-slate storm clouds with sculpted golden rim-light."""
    op = _clamp01(intensity)
    parts: List[str] = [f'<g id="{uid}_clouds" filter="url(#crayon)" opacity="{0.94 * op:.3f}">']
    # Distant misty lavender-plum upper veil
    puffs_far = [
        (0.06, 0.14, 165, 58), (0.26, 0.12, 195, 66), (0.48, 0.14, 215, 72),
        (0.70, 0.12, 205, 68), (0.90, 0.14, 180, 62),
    ]
    for fx, fy, rx, ry in puffs_far:
        parts.append(
            f'<ellipse cx="{_fmt(w * fx)}" cy="{_fmt(h * fy)}" rx="{_fmt(rx * sc)}" ry="{_fmt(ry * sc)}" '
            f'fill="{STORM_LIGHT}" stroke="none" opacity="0.58"/>'
        )
    # Mid sculpted cloud bank
    puffs_mid = [
        (0.10, 0.09, 148, 56), (0.28, 0.08, 178, 66), (0.46, 0.10, 188, 68),
        (0.66, 0.08, 182, 66), (0.84, 0.10, 168, 60), (0.98, 0.10, 130, 50),
    ]
    for fx, fy, rx, ry in puffs_mid:
        parts.append(
            f'<ellipse cx="{_fmt(w * fx)}" cy="{_fmt(h * fy)}" rx="{_fmt(rx * sc)}" ry="{_fmt(ry * sc)}" '
            f'fill="{STORM_MID}" stroke="{INK_INDIGO}" stroke-width="{_fmt(2.2 * sc)}" opacity="0.82"/>'
        )
    # Heavy foreground storm bellies
    puffs_front = [
        (0.04, 0.04, 138, 52), (0.22, 0.05, 165, 58), (0.40, 0.06, 175, 62),
        (0.60, 0.05, 192, 64), (0.78, 0.06, 174, 58), (0.94, 0.05, 148, 52),
    ]
    for fx, fy, rx, ry in puffs_front:
        parts.append(
            f'<ellipse cx="{_fmt(w * fx)}" cy="{_fmt(h * fy)}" rx="{_fmt(rx * sc)}" ry="{_fmt(ry * sc)}" '
            f'fill="{STORM_DARK}" stroke="{INK_INDIGO}" stroke-width="{_fmt(2.5 * sc)}" opacity="0.90"/>'
        )
    # Warm golden lightning under-rims glowing along cloud undersides
    for fx, fy, rx, ry in [(0.42, 0.13, 128, 22), (0.68, 0.12, 165, 28), (0.24, 0.12, 110, 18)]:
        parts.append(
            f'<ellipse cx="{_fmt(w * fx)}" cy="{_fmt(h * fy)}" rx="{_fmt(rx * sc)}" ry="{_fmt(ry * sc)}" '
            f'fill="{AMBER_LIGHTNING}" opacity="{0.28 * op:.3f}" stroke="none"/>'
        )
        parts.append(
            f'<ellipse cx="{_fmt(w * fx)}" cy="{_fmt(h * fy + 3 * sc)}" rx="{_fmt(rx * 0.58 * sc)}" ry="{_fmt(ry * 0.55 * sc)}" '
            f'fill="{GOLD_LIGHT}" opacity="{0.36 * op:.3f}" stroke="none"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _jagged_fissure_svg(
    pts: Sequence[Tuple[float, float]],
    sc: float,
    *,
    base_w: float = 10.5,
    rim_color: str = SANDSTONE,
    vein_outer: str = VERMILION,
    vein_core: str = GOLD_LIGHT,
    glow_op: float = 0.92,
    branch_seed: int = 13,
    gy_min: float = 0.0,
    h_max: float = 720.0,
) -> str:
    """Variable-width terraced fault-line with raised earth lip, deep pit, pulsing magma vein & forks."""
    if len(pts) < 2:
        return ""
    parts: List[str] = []
    # Raised sunlit rim edge offset slightly upward
    rim_pts = [(x, max(gy_min, y - 2.4 * sc)) for (x, y) in pts]
    rim_poly = _tapered_crack_poly(rim_pts, start_hw=(base_w + 4.0) * sc, end_hw=1.6 * sc)
    parts.append(f'<path d="{rim_poly}" fill="{rim_color}" opacity="{0.76 * glow_op:.3f}" stroke="none"/>')

    # Deep jagged chasm polygon
    pit_poly = _tapered_crack_poly(pts, start_hw=base_w * sc, end_hw=1.0 * sc)
    parts.append(
        f'<path d="{pit_poly}" fill="{CRATER_PIT}" stroke="{INK_WARM}" '
        f'stroke-width="{_fmt(1.8 * sc)}" stroke-linejoin="round"/>'
    )

    # Pulsing subterranean warm-amber / vermilion / gold energy vein inside the crack
    vein_d = "M" + " L".join(f"{_fmt(x)} {_fmt(y)}" for x, y in pts)
    parts.append(
        f'<path d="{vein_d}" fill="none" stroke="{vein_outer}" stroke-width="{_fmt(base_w * 0.72 * sc)}" '
        f'stroke-linecap="round" stroke-linejoin="round" opacity="{0.78 * glow_op:.3f}"/>'
    )
    parts.append(
        f'<path d="{vein_d}" fill="none" stroke="{vein_core}" stroke-width="{_fmt(base_w * 0.34 * sc)}" '
        f'stroke-linecap="round" stroke-linejoin="round" opacity="{0.95 * glow_op:.3f}"/>'
    )
    # Incandescent hot spots along the fissure
    if len(pts) >= 3:
        hot_d = "M" + " L".join(f"{_fmt(x)} {_fmt(y)}" for x, y in pts[:max(2, len(pts) - 1)])
        parts.append(
            f'<path d="{hot_d}" fill="none" stroke="{GOLD_CORE}" stroke-width="{_fmt(base_w * 0.16 * sc)}" '
            f'stroke-linecap="round" opacity="{0.88 * glow_op:.3f}"/>'
        )

    # Secondary forked tributary micro-cracks branching off mid-vertices
    if len(pts) >= 4:
        for b_i, idx in enumerate((1, 2, len(pts) - 2)):
            if idx <= 0 or idx >= len(pts) - 1:
                continue
            bx0, by0 = pts[idx]
            dx = pts[idx + 1][0] - pts[idx - 1][0]
            dy = pts[idx + 1][1] - pts[idx - 1][1]
            ang = math.atan2(dy, dx) + (0.58 if (b_i % 2 == 0) else -0.62)
            blen = (32.0 + 36.0 * _hash01(idx, branch_seed)) * sc
            bx1 = bx0 + math.cos(ang) * blen * 0.55
            by1 = _clamp(by0 + math.sin(ang) * blen * 0.32, gy_min + 2.0 * sc, h_max - 6.0 * sc)
            bx2 = bx0 + math.cos(ang + 0.25) * blen
            by2 = _clamp(by0 + math.sin(ang + 0.25) * blen * 0.45, gy_min + 2.0 * sc, h_max - 6.0 * sc)
            b_poly = _tapered_crack_poly([(bx0, by0), (bx1, by1), (bx2, by2)], start_hw=base_w * 0.46 * sc, end_hw=0.6 * sc)
            parts.append(f'<path d="{b_poly}" fill="{CRATER_PIT}" stroke="{INK_WARM}" stroke-width="{_fmt(1.1 * sc)}"/>')
            parts.append(
                f'<path d="M{_fmt(bx0)} {_fmt(by0)} L{_fmt(bx1)} {_fmt(by1)} L{_fmt(bx2)} {_fmt(by2)}" '
                f'fill="none" stroke="{vein_core}" stroke-width="{_fmt(1.6 * sc)}" stroke-linecap="round" opacity="{0.76 * glow_op:.3f}"/>'
            )
    return "".join(parts)


def _perspective_crater_svg(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    sc: float,
    *,
    gy: float,
    h: int,
    energy_u: float = 1.0,
    rim_color: str = SANDSTONE,
    vein_outer: str = VERMILION,
    vein_core: str = GOLD_LIGHT,
    n_fissures: int = 8,
    fissure_reach: float = 1.85,
    seed: int = 19,
) -> str:
    """Multi-tiered foreshortened perspective crater with jagged terraced rims, shaded cliff walls,
    glowing subterranean core, and forked fault-lines."""
    if rx <= 2.0 or ry <= 1.0 or energy_u <= 0.01:
        return ""
    parts: List[str] = ["<g>"]

    # 1. Outer jagged upheaved earth-rim polygon (replaces sterile ellipse)
    n_rim = 24
    outer_pts: List[Tuple[float, float]] = []
    mid_pts: List[Tuple[float, float]] = []
    inner_pts: List[Tuple[float, float]] = []
    for i in range(n_rim):
        ang = (2.0 * math.pi * i) / n_rim
        j1 = 0.88 + 0.24 * _hash01(i, seed)
        j2 = 0.90 + 0.20 * _hash01(i, seed + 7)
        j3 = 0.86 + 0.26 * _hash01(i, seed + 13)
        outer_pts.append((cx + math.cos(ang) * rx * 1.24 * j1, _clamp(cy + math.sin(ang) * ry * 1.26 * j1, gy - 4.0 * sc, h - 4.0 * sc)))
        mid_pts.append((cx + math.cos(ang) * rx * 0.94 * j2, _clamp(cy + math.sin(ang) * ry * 0.92 * j2 + 3.0 * sc, gy - 2.0 * sc, h - 4.0 * sc)))
        inner_pts.append((cx + math.cos(ang) * rx * 0.64 * j3, _clamp(cy + math.sin(ang) * ry * 0.58 * j3 + 6.0 * sc, gy, h - 4.0 * sc)))

    def _poly_d(ps: Sequence[Tuple[float, float]]) -> str:
        return "M" + " L".join(f"{_fmt(x)} {_fmt(y)}" for x, y in ps) + " Z"

    # Cast rim shadow on ground
    parts.append(
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy + 7.0 * sc)}" rx="{_fmt(rx * 1.32)}" ry="{_fmt(ry * 1.32)}" '
        f'fill="{INK_WARM}" opacity="0.24" stroke="none"/>'
    )
    # Tier 1: Raised jagged sandstone/terracotta crater lip
    parts.append(
        f'<path d="{_poly_d(outer_pts)}" fill="{CLAY_DARK}" stroke="{INK_WARM}" '
        f'stroke-width="{_fmt(2.8 * sc)}" stroke-linejoin="round"/>'
    )
    # Sunlit top-edge rim ridge highlight along back rim
    back_rim = [p for p in outer_pts if p[1] <= cy + 2.0 * sc]
    if len(back_rim) >= 3:
        parts.append(
            f'<path d="{_smooth_open_path(back_rim)}" fill="none" stroke="{rim_color}" '
            f'stroke-width="{_fmt(4.4 * sc)}" stroke-linecap="round" opacity="0.82"/>'
        )
    # Tier 2: Shaded inner terraced cliff wall (gives genuine 3D depth)
    parts.append(
        f'<path d="{_poly_d(mid_pts)}" fill="{CRATER_UMBER}" stroke="{INK_WARM}" '
        f'stroke-width="{_fmt(2.4 * sc)}" stroke-linejoin="round"/>'
    )
    # Crisp warm-ink cliff-wall striations along the back inner wall
    for i in range(0, n_rim, 2):
        p_out = mid_pts[i]
        p_in = inner_pts[i]
        parts.append(
            f'<line x1="{_fmt(p_out[0])}" y1="{_fmt(p_out[1])}" x2="{_fmt(p_in[0])}" y2="{_fmt(p_in[1])}" '
            f'stroke="{INK_WARM}" stroke-width="{_fmt(1.8 * sc)}" opacity="0.65"/>'
        )
    # Tier 3: Deep crater basin pit
    parts.append(
        f'<path d="{_poly_d(inner_pts)}" fill="{CRATER_PIT}" stroke="{INK_WARM}" '
        f'stroke-width="{_fmt(2.0 * sc)}" stroke-linejoin="round"/>'
    )

    # 2. Pulsing subterranean glowing energy core inside the crater pit
    glow_op = _clamp01(energy_u)
    parts.append(
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy + 6.0 * sc)}" rx="{_fmt(rx * 0.56)}" ry="{_fmt(ry * 0.46)}" '
        f'fill="{vein_outer}" opacity="{0.68 * glow_op:.3f}" stroke="none"/>'
    )
    parts.append(
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy + 6.0 * sc)}" rx="{_fmt(rx * 0.38)}" ry="{_fmt(ry * 0.30)}" '
        f'fill="{vein_core}" opacity="{0.86 * glow_op:.3f}" stroke="none"/>'
    )
    parts.append(
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy + 5.0 * sc)}" rx="{_fmt(rx * 0.20)}" ry="{_fmt(ry * 0.16)}" '
        f'fill="{GOLD_CORE}" opacity="{0.94 * glow_op:.3f}" stroke="none"/>'
    )

    # 3. Raised faceted rim-rock wedges framing the lip
    for k in range(8):
        ka = (2.0 * math.pi * k) / 8.0 + 0.25 * _hash01(k, seed + 31)
        wx = cx + math.cos(ka) * rx * 1.06
        wy = _clamp(cy + math.sin(ka) * ry * 1.06, gy - 2.0 * sc, h - 8.0 * sc)
        ww = (14.0 + 12.0 * _hash01(k, seed + 37)) * sc
        wh = (9.0 + 10.0 * _hash01(k, seed + 41)) * sc
        tilt = math.degrees(ka) * 0.18
        parts.append(
            f'<g transform="translate({_fmt(wx)} {_fmt(wy)}) rotate({_fmt(tilt)})">'
            f'<polygon points="{_fmt(-ww)},{_fmt(wh * 0.4)} {_fmt(-ww * 0.2)},{_fmt(-wh)} '
            f'{_fmt(ww * 0.9)},{_fmt(-wh * 0.2)} {_fmt(ww * 0.6)},{_fmt(wh * 0.55)}" '
            f'fill="{TERRACOTTA_LIGHT if k % 2 == 0 else SANDSTONE}" stroke="{INK_WARM}" stroke-width="{_fmt(1.8 * sc)}"/>'
            f'<polygon points="{_fmt(-ww * 0.2)},{_fmt(-wh)} {_fmt(ww * 0.9)},{_fmt(-wh * 0.2)} '
            f'{_fmt(ww * 0.6)},{_fmt(wh * 0.55)} {_fmt(0)},{_fmt(wh * 0.1)}" '
            f'fill="{CRATER_UMBER}" opacity="0.55" stroke="none"/>'
            f'</g>'
        )

    # 4. Jagged terraced radiating fault-lines with subterranean energy veins
    for k in range(n_fissures):
        ka = (2.0 * math.pi * k) / float(n_fissures) + (_hash01(k, seed + 53) - 0.5) * 0.28
        # Keep fault-lines below horizon gy
        ca, sa = math.cos(ka), math.sin(ka)
        start_x = cx + ca * rx * 0.72
        start_y = _clamp(cy + sa * ry * 0.72, gy + 2.0 * sc, h - 6.0 * sc)
        flen_x = rx * fissure_reach * (0.78 + 0.44 * _hash01(k, seed + 59))
        flen_y = ry * fissure_reach * (0.72 + 0.42 * _hash01(k, seed + 61))
        f_pts: List[Tuple[float, float]] = [(start_x, start_y)]
        for st in range(1, 5):
            tf = st / 4.0
            jit_x = (_hash01(k * 7 + st, seed + 67) - 0.5) * 24.0 * sc
            jit_y = (_hash01(k * 7 + st, seed + 71) - 0.5) * 12.0 * sc
            px = start_x + ca * flen_x * tf + jit_x
            py = _clamp(start_y + sa * flen_y * tf + jit_y, gy + 2.0 * sc, h - 6.0 * sc)
            f_pts.append((px, py))
        parts.append(
            _jagged_fissure_svg(
                f_pts, sc, base_w=8.0, rim_color=rim_color,
                vein_outer=vein_outer, vein_core=vein_core,
                glow_op=glow_op, branch_seed=seed + k * 5, gy_min=gy + 2.0 * sc, h_max=float(h),
            )
        )

    parts.append("</g>")
    return "".join(parts)


def _airborne_rock_slabs_svg(
    origin_x: float,
    origin_y: float,
    t_fly: float,
    sc: float,
    *,
    gy: float,
    h: int,
    count: int = 11,
    spread_vx: float = 290.0,
    launch_vy: float = 340.0,
    gravity: float = 520.0,
    seed: int = 53,
    pebble_count: int = 16,
    forward_bias: float = 0.0,
) -> str:
    """Dynamic faceted terracotta/sandstone rock slabs erupting along true parabolic arcs
    with tumbling rotation, ballistic motion trails, grounded drop shadows, and pebble spray."""
    if t_fly <= 0.01:
        return ""
    parts: List[str] = ["<g>"]
    t = _clamp(t_fly, 0.0, 1.15)

    # 1. Grounded drop shadows first (so they sit cleanly under airborne slabs)
    slab_states: List[Tuple[float, float, float, float, float, float, float, float, int]] = []
    for i in range(count):
        h1 = _hash01(i, seed)
        h2 = _hash01(i, seed + 11)
        h3 = _hash01(i, seed + 23)
        dir_x = (h1 - 0.5) * 2.0 + forward_bias
        vx = dir_x * (0.45 + 0.78 * h2) * spread_vx * sc
        vy0 = -(0.52 + 0.68 * h3) * launch_vy * sc
        g = gravity * sc
        px = origin_x + vx * t
        raw_y = origin_y - 10.0 * sc + vy0 * t + 0.5 * g * (t * t)
        floor_y = _clamp(origin_y + (h1 - 0.35) * 24.0 * sc, gy + 4.0 * sc, h - 10.0 * sc)
        # Subtle bounce if slab hits floor
        if raw_y > floor_y:
            py = floor_y - min(18.0 * sc, (raw_y - floor_y) * 0.25)
        else:
            py = raw_y
        alt = max(0.0, floor_y - py)
        sz = (12.0 + 16.0 * h2) * sc
        rot = i * 53.0 + t * (280.0 + 220.0 * h3) * (1.0 if i % 2 == 0 else -1.0)
        vy_now = vy0 + g * t
        slab_states.append((px, py, floor_y, alt, sz, rot, vx, vy_now, i))

        # Grounded drop shadow shrinks & softens with altitude
        sh_scale = _clamp(1.0 - alt / (280.0 * sc), 0.28, 1.0)
        parts.append(
            f'<ellipse cx="{_fmt(px)}" cy="{_fmt(floor_y)}" '
            f'rx="{_fmt(sz * 0.92 * sh_scale)}" ry="{_fmt(sz * 0.26 * sh_scale)}" '
            f'fill="{INK_WARM}" opacity="{0.34 * sh_scale:.3f}" stroke="none"/>'
        )

    # 2. Parabolic motion trails & 3D faceted rock slabs
    for px, py, floor_y, alt, sz, rot, vx, vy_now, i in slab_states:
        if alt > 8.0 * sc:
            # Curved motion streak along velocity vector
            tx1 = px - vx * 0.085
            ty1 = py - vy_now * 0.075
            tx2 = px - vx * 0.165
            ty2 = py - vy_now * 0.135 + 10.0 * sc
            parts.append(
                f'<path d="M{_fmt(px)} {_fmt(py)} Q{_fmt(tx1)} {_fmt(ty1)} {_fmt(tx2)} {_fmt(ty2)}" '
                f'fill="none" stroke="{DUST_PEACH}" stroke-width="{_fmt(max(1.8, sz * 0.22))}" '
                f'stroke-linecap="round" opacity="0.54"/>'
            )

        # Faceted 3-plane warm terracotta / sandstone rock slab
        lit_col = SANDSTONE if (i % 3 == 0) else (OCHRE_WARM if i % 3 == 1 else TERRACOTTA_LIGHT)
        mid_col = CLAY_DARK if (i % 2 == 0) else TERRACOTTA
        shd_col = CRATER_UMBER
        p0 = (-sz * 1.05, -sz * 0.18)
        p1 = (-sz * 0.25, -sz * 0.85)
        p2 = (sz * 0.92, -sz * 0.42)
        p3 = (sz * 0.78, sz * 0.56)
        p4 = (-sz * 0.45, sz * 0.72)
        pc = (sz * 0.05, sz * 0.04)

        parts.append(
            f'<g transform="translate({_fmt(px)} {_fmt(py)}) rotate({_fmt(rot)})">'
            f'<polygon points="{_fmt(p0[0])},{_fmt(p0[1])} {_fmt(p1[0])},{_fmt(p1[1])} '
            f'{_fmt(p2[0])},{_fmt(p2[1])} {_fmt(p3[0])},{_fmt(p3[1])} {_fmt(p4[0])},{_fmt(p4[1])}" '
            f'fill="{mid_col}" stroke="{INK_WARM}" stroke-width="{_fmt(2.1 * sc)}" stroke-linejoin="round"/>'
            # Sunlit top facet
            f'<polygon points="{_fmt(p0[0])},{_fmt(p0[1])} {_fmt(p1[0])},{_fmt(p1[1])} '
            f'{_fmt(p2[0])},{_fmt(p2[1])} {_fmt(pc[0])},{_fmt(pc[1])}" '
            f'fill="{lit_col}" opacity="0.88" stroke="none"/>'
            # Deep shaded underside facet
            f'<polygon points="{_fmt(pc[0])},{_fmt(pc[1])} {_fmt(p2[0])},{_fmt(p2[1])} '
            f'{_fmt(p3[0])},{_fmt(p3[1])} {_fmt(p4[0])},{_fmt(p4[1])}" '
            f'fill="{shd_col}" opacity="0.58" stroke="none"/>'
            # Facet ridge crease
            f'<polyline points="{_fmt(p0[0])},{_fmt(p0[1])} {_fmt(pc[0])},{_fmt(pc[1])} {_fmt(p2[0])},{_fmt(p2[1])}" '
            f'fill="none" stroke="{INK_WARM}" stroke-width="{_fmt(1.3 * sc)}" opacity="0.72"/>'
            f'</g>'
        )

    # 3. High-velocity pebble & grit spray
    for p_i in range(pebble_count):
        h1 = _hash01(p_i, seed + 83)
        h2 = _hash01(p_i, seed + 97)
        h3 = _hash01(p_i, seed + 109)
        vx = ((h1 - 0.5) * 2.2 + forward_bias) * (180.0 + 240.0 * h2) * sc
        vy0 = -(140.0 + 260.0 * h3) * sc
        px = origin_x + vx * t
        py = min(h - 10.0 * sc, origin_y - 6.0 * sc + vy0 * t + 0.5 * (gravity * 1.15 * sc) * (t * t))
        pr = (3.2 + 5.2 * h2) * sc
        col = SANDSTONE if p_i % 3 == 0 else (TERRACOTTA_LIGHT if p_i % 3 == 1 else CLAY_DARK)
        parts.append(
            f'<polygon points="{_fmt(px - pr)},{_fmt(py)} {_fmt(px - pr * 0.2)},{_fmt(py - pr * 0.85)} '
            f'{_fmt(px + pr)},{_fmt(py + pr * 0.25)} {_fmt(px + pr * 0.1)},{_fmt(py + pr * 0.8)}" '
            f'fill="{col}" stroke="{INK_WARM}" stroke-width="{_fmt(1.2 * sc)}" opacity="{_clamp01(1.0 - 0.25 * t):.3f}"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def _volumetric_dust_billow_svg(
    cx: float,
    cy: float,
    radius: float,
    *,
    base_col: str = OCHRE_DUST,
    shade_col: str = CLAY_MID,
    rim_col: str = IVORY_WARM,
    op: float = 0.86,
    seed: int = 11,
) -> str:
    """Multi-layer volumetric Shin-chan crayon dust/smoke/ash billow with shaded underbelly,
    sunlit ivory crest, and swirling curl lines."""
    if op <= 0.02 or radius <= 1.5:
        return ""
    parts: List[str] = [f'<g opacity="{_clamp01(op):.3f}">']
    # Grounded warm underbelly shadow
    parts.append(
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy + radius * 0.34)}" '
        f'rx="{_fmt(radius * 1.02)}" ry="{_fmt(radius * 0.34)}" '
        f'fill="{shade_col}" stroke="{INK_EARTH}" stroke-width="{_fmt(max(1.4, radius * 0.04))}" opacity="0.82"/>'
    )
    # Volumetric mid lobes
    n = 6
    for i in range(n):
        ang = (2.0 * math.pi * i) / n + _hash01(i, seed) * 0.55
        dist = radius * (0.28 + 0.32 * _hash01(i, seed + 5))
        r = radius * (0.44 + 0.26 * _hash01(i, seed + 13))
        px = cx + math.cos(ang) * dist * 1.18
        py = cy + math.sin(ang) * dist * 0.58 - radius * 0.08
        fill_c = shade_col if math.sin(ang) > 0.35 else base_col
        parts.append(
            f'<ellipse cx="{_fmt(px)}" cy="{_fmt(py)}" rx="{_fmt(r * 1.06)}" ry="{_fmt(r * 0.78)}" '
            f'fill="{fill_c}" stroke="{INK_EARTH}" stroke-width="{_fmt(max(1.5, radius * 0.042))}" opacity="0.90"/>'
        )
    # Sunlit rolling ivory top crests
    for k in range(3):
        ox = (k - 1) * radius * 0.44
        oy = -radius * (0.22 + 0.14 * (1 - abs(k - 1)))
        rx_c = radius * (0.46 - 0.06 * abs(k - 1))
        ry_c = radius * (0.30 - 0.04 * abs(k - 1))
        parts.append(
            f'<ellipse cx="{_fmt(cx + ox)}" cy="{_fmt(cy + oy)}" rx="{_fmt(rx_c)}" ry="{_fmt(ry_c)}" '
            f'fill="{rim_col}" opacity="0.72" stroke="none"/>'
        )
    # Anime swirling dust-curl line inside billow
    parts.append(
        f'<path d="M{_fmt(cx - radius * 0.55)} {_fmt(cy + radius * 0.06)} '
        f'Q{_fmt(cx - radius * 0.18)} {_fmt(cy - radius * 0.28)} {_fmt(cx + radius * 0.18)} {_fmt(cy - radius * 0.06)} '
        f'Q{_fmt(cx + radius * 0.42)} {_fmt(cy + radius * 0.12)} {_fmt(cx + radius * 0.12)} {_fmt(cy + radius * 0.22)}" '
        f'fill="none" stroke="{INK_EARTH}" stroke-width="{_fmt(max(1.3, radius * 0.036))}" '
        f'stroke-linecap="round" opacity="0.48"/>'
    )
    parts.append("</g>")
    return "".join(parts)


def _dust_billow_svg(
    cx: float,
    cy: float,
    radius: float,
    color_fill: str,
    color_rim: str,
    op: float,
    seed: int = 11,
) -> str:
    """Backward-compatible wrapper around volumetric dust billow."""
    return _volumetric_dust_billow_svg(
        cx, cy, radius, base_col=color_fill, shade_col=CLAY_MID, rim_col=color_rim, op=op, seed=seed
    )


def _ember_particles_svg(
    cx: float,
    cy: float,
    spread_x: float,
    rise_y: float,
    u: float,
    sc: float,
    count: int = 18,
    seed: int = 23,
    colors: Sequence[str] = (GOLD_LIGHT, EMBER_ORANGE, VERMILION, GOLD_CORE),
    petal_mode: bool = False,
) -> str:
    """Rising warm-crayon ember sparks, ash motes, or glowing solar petal-sparks."""
    parts: List[str] = []
    for i in range(count):
        h1 = _hash01(i, seed)
        h2 = _hash01(i, seed + 7)
        h3 = _hash01(i, seed + 19)
        px = cx + (h1 - 0.5) * 2.0 * spread_x + math.sin(u * 5.2 + i * 1.3) * 16.0 * sc
        py = cy - (h2 * 0.30 + u * (0.48 + 0.68 * h3)) * rise_y
        r = (3.4 + 5.2 * h3) * sc
        col = colors[i % len(colors)]
        op = _clamp01(0.94 * (1.0 - 0.38 * u) * (0.65 + 0.35 * h2))
        if petal_mode and (i % 2 == 0):
            rot = i * 37.0 + u * 160.0
            parts.append(
                f'<path d="M0 {_fmt(-r * 1.6)} Q{_fmt(r * 0.9)} 0 0 {_fmt(r * 1.6)} '
                f'Q{_fmt(-r * 0.9)} 0 0 {_fmt(-r * 1.6)} Z" '
                f'transform="translate({_fmt(px)} {_fmt(py)}) rotate({_fmt(rot)})" '
                f'fill="{col}" stroke="{INK_EARTH}" stroke-width="{_fmt(0.9 * sc)}" opacity="{op:.3f}"/>'
            )
        elif i % 3 == 0:
            parts.append(_star4_svg(px, py, r * 1.55, color=col, op=op))
        else:
            parts.append(
                f'<circle cx="{_fmt(px)}" cy="{_fmt(py)}" r="{_fmt(r)}" '
                f'fill="{col}" stroke="{INK_WARM}" stroke-width="{_fmt(0.9 * sc)}" opacity="{op:.3f}"/>'
            )
    return "".join(parts)


# ---------------------------------------------------------------------------
# 6. BESPOKE WARM-CRAYON WEAPON SVGs (HAND-SYNCED AT ORIGIN (0, 0))
# ---------------------------------------------------------------------------


def _trishula_svg(
    hx: float, hy: float, angle_deg: float, length: float, sc: float, glow: float = 0.7,
    up_len: Optional[float] = None, dn_len: Optional[float] = None,
) -> str:
    """Ornate Shiva Trishula anchored at grip `(hx, hy)` pointing along `angle_deg` (0 = up)."""
    up_len = float(up_len) if up_len is not None else length * 0.56
    dn_len = float(dn_len) if dn_len is not None else length * 0.44
    sw = 7.4 * sc
    pr = 33.0 * sc
    parts: List[str] = [f'<g transform="translate({_fmt(hx)} {_fmt(hy)}) rotate({_fmt(angle_deg)})">']
    if glow > 0.05:
        parts.append(
            f'<ellipse cx="0" cy="{_fmt(-up_len - pr * 0.55)}" rx="{_fmt(pr * 1.65)}" ry="{_fmt(pr * 1.85)}" '
            f'fill="{EMBER_ORANGE}" opacity="{0.22 * glow:.3f}" stroke="none"/>'
        )
        parts.append(
            f'<ellipse cx="0" cy="{_fmt(-up_len - pr * 0.55)}" rx="{_fmt(pr * 1.25)}" ry="{_fmt(pr * 1.45)}" '
            f'fill="{GOLD_LIGHT}" opacity="{0.42 * glow:.3f}" stroke="none"/>'
        )
    parts.append(
        f'<rect x="{_fmt(-sw * 0.5)}" y="{_fmt(-up_len)}" width="{_fmt(sw)}" height="{_fmt(up_len + dn_len)}" '
        f'rx="{_fmt(sw * 0.4)}" fill="{GOLD_DEEP}" stroke="{INK_WARM}" stroke-width="{_fmt(2.2 * sc)}"/>'
    )
    parts.append(
        f'<line x1="{_fmt(-sw * 0.16)}" y1="{_fmt(-up_len + 6 * sc)}" x2="{_fmt(-sw * 0.16)}" y2="{_fmt(dn_len - 4 * sc)}" '
        f'stroke="{GOLD_LIGHT}" stroke-width="{_fmt(1.8 * sc)}" opacity="0.65"/>'
    )
    parts.append(
        f'<polygon points="{_fmt(-sw * 0.72)},{_fmt(dn_len)} {_fmt(sw * 0.72)},{_fmt(dn_len)} 0,{_fmt(dn_len + 20 * sc)}" '
        f'fill="{GOLD_SAFFRON}" stroke="{INK_WARM}" stroke-width="{_fmt(2.0 * sc)}"/>'
    )
    # Tied Damaru drum near neck
    dm_y = -up_len + 24.0 * sc
    parts.append(
        f'<polygon points="{_fmt(-16 * sc)},{_fmt(dm_y - 10 * sc)} {_fmt(16 * sc)},{_fmt(dm_y - 10 * sc)} '
        f'{_fmt(5 * sc)},{_fmt(dm_y)} {_fmt(16 * sc)},{_fmt(dm_y + 10 * sc)} '
        f'{_fmt(-16 * sc)},{_fmt(dm_y + 10 * sc)} {_fmt(-5 * sc)},{_fmt(dm_y)}" '
        f'fill="{VERMILION}" stroke="{INK_WARM}" stroke-width="{_fmt(1.8 * sc)}"/>'
    )
    parts.append(
        f'<line x1="{_fmt(-15 * sc)}" y1="{_fmt(dm_y - 9 * sc)}" x2="{_fmt(15 * sc)}" y2="{_fmt(dm_y - 9 * sc)}" '
        f'stroke="{IVORY_WARM}" stroke-width="{_fmt(2.4 * sc)}"/>'
    )
    ty = -up_len
    parts.append(
        f'<path d="M{_fmt(-9 * sc)} {_fmt(ty)} L0 {_fmt(ty - pr * 2.05)} L{_fmt(9 * sc)} {_fmt(ty)} Z" '
        f'fill="{GOLD_LIGHT}" stroke="{INK_WARM}" stroke-width="{_fmt(2.3 * sc)}"/>'
    )
    parts.append(
        f'<path d="M{_fmt(-6 * sc)} {_fmt(ty + 4 * sc)} Q{_fmt(-pr * 1.15)} {_fmt(ty - pr * 0.25)} '
        f'{_fmt(-pr * 0.95)} {_fmt(ty - pr * 1.55)} Q{_fmt(-pr * 0.60)} {_fmt(ty - pr * 0.55)} '
        f'{_fmt(-4 * sc)} {_fmt(ty - 6 * sc)} Z" fill="{GOLD_SAFFRON}" stroke="{INK_WARM}" stroke-width="{_fmt(2.2 * sc)}"/>'
    )
    parts.append(
        f'<path d="M{_fmt(6 * sc)} {_fmt(ty + 4 * sc)} Q{_fmt(pr * 1.15)} {_fmt(ty - pr * 0.25)} '
        f'{_fmt(pr * 0.95)} {_fmt(ty - pr * 1.55)} Q{_fmt(pr * 0.60)} {_fmt(ty - pr * 0.55)} '
        f'{_fmt(4 * sc)} {_fmt(ty - 6 * sc)} Z" fill="{GOLD_SAFFRON}" stroke="{INK_WARM}" stroke-width="{_fmt(2.2 * sc)}"/>'
    )
    parts.append(
        f'<ellipse cx="0" cy="{_fmt(ty + 2 * sc)}" rx="{_fmt(12 * sc)}" ry="{_fmt(5.5 * sc)}" '
        f'fill="{GOLD_TEMPLE}" stroke="{INK_WARM}" stroke-width="{_fmt(1.8 * sc)}"/>'
    )
    parts.append("</g>")
    return "".join(parts)


def _vajra_svg(hx: float, hy: float, angle_deg: float, sc: float, glow: float = 0.85) -> str:
    """Glowing double-pronged golden Vajra thunderbolt anchored at center grip `(hx, hy)`."""
    parts: List[str] = [f'<g transform="translate({_fmt(hx)} {_fmt(hy)}) rotate({_fmt(angle_deg)})">']
    if glow > 0.05:
        parts.append(
            f'<ellipse cx="0" cy="0" rx="{_fmt(50 * sc)}" ry="{_fmt(98 * sc)}" '
            f'fill="{AMBER_LIGHTNING}" opacity="{0.26 * glow:.3f}" stroke="none"/>'
        )
        parts.append(
            f'<ellipse cx="0" cy="0" rx="{_fmt(34 * sc)}" ry="{_fmt(78 * sc)}" '
            f'fill="{GOLD_LIGHT}" opacity="{0.44 * glow:.3f}" stroke="none"/>'
        )
    parts.append(
        f'<rect x="{_fmt(-9 * sc)}" y="{_fmt(-22 * sc)}" width="{_fmt(18 * sc)}" height="{_fmt(44 * sc)}" '
        f'rx="{_fmt(6 * sc)}" fill="{GOLD_ANTIQUE}" stroke="{INK_WARM}" stroke-width="{_fmt(2.2 * sc)}"/>'
    )
    parts.append(
        f'<circle cx="0" cy="0" r="{_fmt(10.5 * sc)}" fill="{GOLD_LIGHT}" stroke="{INK_WARM}" stroke-width="{_fmt(2.0 * sc)}"/>'
    )
    for sgn in (-1, 1):
        y0 = sgn * 20.0 * sc
        y1 = sgn * 72.0 * sc
        ym = sgn * 45.0 * sc
        parts.append(
            f'<polygon points="{_fmt(-7 * sc)},{_fmt(y0)} {_fmt(7 * sc)},{_fmt(y0)} 0,{_fmt(y1 + sgn * 10 * sc)}" '
            f'fill="{GOLD_CORE}" stroke="{INK_WARM}" stroke-width="{_fmt(2.0 * sc)}"/>'
        )
        for xs in (-1, 1):
            parts.append(
                f'<path d="M{_fmt(xs * 6 * sc)} {_fmt(y0)} '
                f'Q{_fmt(xs * 32 * sc)} {_fmt(ym)} {_fmt(xs * 13 * sc)} {_fmt(y1)} '
                f'Q{_fmt(xs * 19 * sc)} {_fmt(ym)} {_fmt(xs * 3 * sc)} {_fmt(y0)} Z" '
                f'fill="{GOLD_SAFFRON}" stroke="{INK_WARM}" stroke-width="{_fmt(2.0 * sc)}"/>'
            )
    parts.append("</g>")
    return "".join(parts)


def _blade_weapon_svg(
    hx: float,
    hy: float,
    angle_deg: float,
    weapon: str,
    sc: float,
    glow: float = 0.85,
    length_override: Optional[float] = None,
) -> str:
    """Glowing Khadga / Parashu / Chandrahasa blade anchored at hilt grip `(hx, hy)`."""
    wn = str(weapon or "khadga").strip().lower()
    parts: List[str] = [f'<g transform="translate({_fmt(hx)} {_fmt(hy)}) rotate({_fmt(angle_deg)})">']
    if "parashu" in wn or "axe" in wn:
        L = float(length_override) if length_override is not None else 195.0 * sc
        if glow > 0.05:
            parts.append(
                f'<ellipse cx="{_fmt(L * 0.82)}" cy="{_fmt(10 * sc)}" rx="{_fmt(62 * sc)}" ry="{_fmt(68 * sc)}" '
                f'fill="{EMBER_ORANGE}" opacity="{0.36 * glow:.3f}" stroke="none"/>'
            )
        parts.append(
            f'<rect x="{_fmt(-34 * sc)}" y="{_fmt(-6 * sc)}" width="{_fmt(L + 42 * sc)}" height="{_fmt(12 * sc)}" '
            f'rx="{_fmt(5 * sc)}" fill="{WOOD_UMBER}" stroke="{INK_WARM}" stroke-width="{_fmt(2.2 * sc)}"/>'
        )
        parts.append(
            f'<path d="M{_fmt(L - 32 * sc)} {_fmt(-6 * sc)} '
            f'Q{_fmt(L - 12 * sc)} {_fmt(48 * sc)} {_fmt(L + 32 * sc)} {_fmt(56 * sc)} '
            f'Q{_fmt(L + 54 * sc)} {_fmt(12 * sc)} {_fmt(L + 28 * sc)} {_fmt(-42 * sc)} '
            f'Q{_fmt(L - 4 * sc)} {_fmt(-26 * sc)} {_fmt(L - 32 * sc)} {_fmt(-6 * sc)} Z" '
            f'fill="{STEEL_LIGHT}" stroke="{INK_WARM}" stroke-width="{_fmt(2.6 * sc)}"/>'
        )
        parts.append(
            f'<path d="M{_fmt(L + 30 * sc)} {_fmt(54 * sc)} Q{_fmt(L + 52 * sc)} {_fmt(12 * sc)} {_fmt(L + 26 * sc)} {_fmt(-40 * sc)}" '
            f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{_fmt(5.0 * sc)}" stroke-linecap="round" opacity="{0.94 * glow:.3f}"/>'
        )
    elif "chandra" in wn or "talwar" in wn:
        L = float(length_override) if length_override is not None else 215.0 * sc
        if glow > 0.05:
            parts.append(
                f'<path d="M{_fmt(14 * sc)} 0 Q{_fmt(L * 0.6)} {_fmt(-38 * sc)} {_fmt(L)} {_fmt(-16 * sc)} '
                f'Q{_fmt(L * 0.58)} {_fmt(16 * sc)} {_fmt(14 * sc)} {_fmt(14 * sc)} Z" '
                f'fill="{VERMILION}" opacity="{0.36 * glow:.3f}" stroke="none"/>'
            )
        parts.append(
            f'<rect x="{_fmt(-24 * sc)}" y="{_fmt(-6 * sc)}" width="{_fmt(34 * sc)}" height="{_fmt(12 * sc)}" '
            f'rx="{_fmt(4 * sc)}" fill="{GOLD_ANTIQUE}" stroke="{INK_WARM}" stroke-width="{_fmt(2.0 * sc)}"/>'
        )
        parts.append(
            f'<rect x="{_fmt(6 * sc)}" y="{_fmt(-20 * sc)}" width="{_fmt(10 * sc)}" height="{_fmt(40 * sc)}" '
            f'rx="{_fmt(4 * sc)}" fill="{GOLD_SAFFRON}" stroke="{INK_WARM}" stroke-width="{_fmt(2.0 * sc)}"/>'
        )
        parts.append(
            f'<path d="M{_fmt(16 * sc)} {_fmt(-8 * sc)} Q{_fmt(L * 0.62)} {_fmt(-26 * sc)} {_fmt(L)} {_fmt(-12 * sc)} '
            f'Q{_fmt(L * 0.65)} {_fmt(12 * sc)} {_fmt(16 * sc)} {_fmt(10 * sc)} Z" '
            f'fill="{STEEL_LIGHT}" stroke="{INK_WARM}" stroke-width="{_fmt(2.5 * sc)}"/>'
        )
        parts.append(
            f'<path d="M{_fmt(22 * sc)} {_fmt(7 * sc)} Q{_fmt(L * 0.64)} {_fmt(9 * sc)} {_fmt(L - 4 * sc)} {_fmt(-10 * sc)}" '
            f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{_fmt(4.0 * sc)}" stroke-linecap="round"/>'
        )
    else:
        L = float(length_override) if length_override is not None else 215.0 * sc
        if glow > 0.05:
            parts.append(
                f'<ellipse cx="{_fmt(L * 0.56)}" cy="0" rx="{_fmt(L * 0.56)}" ry="{_fmt(30 * sc)}" '
                f'fill="{EMBER_ORANGE}" opacity="{0.36 * glow:.3f}" stroke="none"/>'
            )
        parts.append(
            f'<circle cx="{_fmt(-26 * sc)}" cy="0" r="{_fmt(9 * sc)}" fill="{GOLD_SAFFRON}" stroke="{INK_WARM}" stroke-width="{_fmt(2.0 * sc)}"/>'
        )
        parts.append(
            f'<rect x="{_fmt(-22 * sc)}" y="{_fmt(-6 * sc)}" width="{_fmt(32 * sc)}" height="{_fmt(12 * sc)}" '
            f'rx="{_fmt(4 * sc)}" fill="{GOLD_DEEP}" stroke="{INK_WARM}" stroke-width="{_fmt(2.0 * sc)}"/>'
        )
        parts.append(
            f'<rect x="{_fmt(8 * sc)}" y="{_fmt(-22 * sc)}" width="{_fmt(11 * sc)}" height="{_fmt(44 * sc)}" '
            f'rx="{_fmt(4 * sc)}" fill="{GOLD_SAFFRON}" stroke="{INK_WARM}" stroke-width="{_fmt(2.2 * sc)}"/>'
        )
        parts.append(
            f'<path d="M{_fmt(19 * sc)} {_fmt(-10 * sc)} L{_fmt(L - 32 * sc)} {_fmt(-15 * sc)} '
            f'L{_fmt(L)} 0 L{_fmt(L - 32 * sc)} {_fmt(15 * sc)} L{_fmt(19 * sc)} {_fmt(10 * sc)} Z" '
            f'fill="{STEEL_LIGHT}" stroke="{INK_WARM}" stroke-width="{_fmt(2.5 * sc)}"/>'
        )
        parts.append(
            f'<line x1="{_fmt(24 * sc)}" y1="0" x2="{_fmt(L - 22 * sc)}" y2="0" '
            f'stroke="{GOLD_LIGHT}" stroke-width="{_fmt(4.0 * sc)}" stroke-linecap="round"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _drawn_bow_and_arrow_svg(
    bow_x: float,
    bow_y: float,
    draw_x: float,
    draw_y: float,
    aim_deg: float,
    draw_ratio: float,
    arrow_nocked: bool,
    weapon: str,
    sc: float,
) -> str:
    """Clearly visible ornate Kodanda/Gandiva recurve bow synced to BOTH bow hand and draw hand."""
    wn = str(weapon or "kodanda").strip().lower()
    bow_col = GOLD_SAFFRON if "gandiva" in wn else GOLD_TEMPLE
    bow_h = 122.0 * sc
    rad = math.radians(aim_deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def _rot(lx: float, ly: float) -> Tuple[float, float]:
        return (bow_x + lx * ca - ly * sa, bow_y + lx * sa + ly * ca)

    flex = 16.0 * sc * _clamp01(draw_ratio)
    top_tip = _rot(-26.0 * sc - flex, -bow_h)
    bot_tip = _rot(-26.0 * sc - flex, bow_h)
    top_ctrl1 = _rot(26.0 * sc, -bow_h * 0.48)
    top_ctrl2 = _rot(-42.0 * sc - flex * 0.5, -bow_h * 0.82)
    bot_ctrl1 = _rot(26.0 * sc, bow_h * 0.48)
    bot_ctrl2 = _rot(-42.0 * sc - flex * 0.5, bow_h * 0.82)
    mid_grip = (bow_x, bow_y)

    if arrow_nocked:
        str_mid = (draw_x, draw_y)
    else:
        vib = math.sin(draw_ratio * 40.0) * 6.0 * sc
        str_mid = _rot(-24.0 * sc + vib, 0.0)

    parts: List[str] = ["<g>"]
    parts.append(
        f'<polyline points="{_fmt(top_tip[0])},{_fmt(top_tip[1])} {_fmt(str_mid[0])},{_fmt(str_mid[1])} '
        f'{_fmt(bot_tip[0])},{_fmt(bot_tip[1])}" fill="none" stroke="{IVORY_WARM}" '
        f'stroke-width="{_fmt(3.2 * sc)}" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    bow_d = (
        f'M{_fmt(top_tip[0])} {_fmt(top_tip[1])} '
        f'C{_fmt(top_ctrl2[0])} {_fmt(top_ctrl2[1])} {_fmt(top_ctrl1[0])} {_fmt(top_ctrl1[1])} '
        f'{_fmt(mid_grip[0])} {_fmt(mid_grip[1])} '
        f'C{_fmt(bot_ctrl1[0])} {_fmt(bot_ctrl1[1])} {_fmt(bot_ctrl2[0])} {_fmt(bot_ctrl2[1])} '
        f'{_fmt(bot_tip[0])} {_fmt(bot_tip[1])}'
    )
    parts.append(
        f'<path d="{bow_d}" fill="none" stroke="{INK_WARM}" stroke-width="{_fmt(13.0 * sc)}" stroke-linecap="round"/>'
    )
    parts.append(
        f'<path d="{bow_d}" fill="none" stroke="{bow_col}" stroke-width="{_fmt(8.0 * sc)}" stroke-linecap="round"/>'
    )
    parts.append(
        f'<path d="{bow_d}" fill="none" stroke="{GOLD_LIGHT}" stroke-width="{_fmt(2.8 * sc)}" stroke-linecap="round" opacity="0.88"/>'
    )
    parts.append(
        f'<circle cx="{_fmt(bow_x)}" cy="{_fmt(bow_y)}" r="{_fmt(8.2 * sc)}" fill="{VERMILION}" stroke="{INK_WARM}" stroke-width="{_fmt(2.0 * sc)}"/>'
    )
    for tx, ty in (top_tip, bot_tip):
        parts.append(
            f'<circle cx="{_fmt(tx)}" cy="{_fmt(ty)}" r="{_fmt(6.2 * sc)}" fill="{GOLD_LIGHT}" stroke="{INK_WARM}" stroke-width="{_fmt(1.8 * sc)}"/>'
        )

    if arrow_nocked:
        adx = bow_x - draw_x
        ady = bow_y - draw_y
        alen = math.hypot(adx, ady) or 1.0
        ux, uy = adx / alen, ady / alen
        tip_x = bow_x + ux * 92.0 * sc
        tip_y = bow_y + uy * 92.0 * sc
        parts.append(_celestial_arrow_svg(draw_x, draw_y, tip_x, tip_y, sc, glow=0.95))

    parts.append("</g>")
    return "".join(parts)


def _celestial_arrow_svg(x0: float, y0: float, x1: float, y1: float, sc: float, glow: float = 0.9) -> str:
    """Blazing golden celestial arrow from tail `(x0, y0)` to arrowhead `(x1, y1)`."""
    dx, dy = x1 - x0, y1 - y0
    ang = math.degrees(math.atan2(dy, dx))
    L = math.hypot(dx, dy)
    parts: List[str] = [f'<g transform="translate({_fmt(x0)} {_fmt(y0)}) rotate({_fmt(ang)})">']
    if glow > 0.05:
        parts.append(
            f'<ellipse cx="{_fmt(L * 0.85)}" cy="0" rx="{_fmt(36 * sc)}" ry="{_fmt(19 * sc)}" '
            f'fill="{GOLD_LIGHT}" opacity="{0.50 * glow:.3f}" stroke="none"/>'
        )
        parts.append(
            f'<line x1="0" y1="0" x2="{_fmt(L)}" y2="0" stroke="{EMBER_ORANGE}" '
            f'stroke-width="{_fmt(11.5 * sc)}" stroke-linecap="round" opacity="{0.44 * glow:.3f}"/>'
        )
    parts.append(
        f'<polygon points="0,0 {_fmt(24 * sc)},{_fmt(-11 * sc)} {_fmt(32 * sc)},0 {_fmt(24 * sc)},{_fmt(11 * sc)}" '
        f'fill="{VERMILION}" stroke="{INK_WARM}" stroke-width="{_fmt(1.8 * sc)}"/>'
    )
    parts.append(
        f'<line x1="{_fmt(6 * sc)}" y1="0" x2="{_fmt(L - 12 * sc)}" y2="0" '
        f'stroke="{INK_WARM}" stroke-width="{_fmt(6.5 * sc)}" stroke-linecap="round"/>'
    )
    parts.append(
        f'<line x1="{_fmt(6 * sc)}" y1="0" x2="{_fmt(L - 12 * sc)}" y2="0" '
        f'stroke="{GOLD_LIGHT}" stroke-width="{_fmt(3.4 * sc)}" stroke-linecap="round"/>'
    )
    parts.append(
        f'<polygon points="{_fmt(L - 26 * sc)},{_fmt(-10 * sc)} {_fmt(L + 8 * sc)},0 {_fmt(L - 26 * sc)},{_fmt(10 * sc)} {_fmt(L - 18 * sc)},0" '
        f'fill="{GOLD_CORE}" stroke="{INK_WARM}" stroke-width="{_fmt(2.0 * sc)}"/>'
    )
    parts.append(_star4_svg(L, 0.0, 18.0 * sc, color=GOLD_CORE, op=0.92 * glow))
    parts.append("</g>")
    return "".join(parts)


def _sudarshana_chakra_svg(
    cx: float,
    cy: float,
    radius: float,
    rot_deg: float,
    sc: float,
    *,
    tilt_y: float = 1.0,
    glow: float = 0.95,
) -> str:
    """Serrated golden-vermilion Sudarshana Chakra with glowing lotus hub & fire ring."""
    parts: List[str] = [
        f'<g transform="translate({_fmt(cx)} {_fmt(cy)}) scale(1.0 {_fmt(tilt_y)}) rotate({_fmt(rot_deg)})">'
    ]
    if glow > 0.05:
        parts.append(
            f'<circle cx="0" cy="0" r="{_fmt(radius * 1.54)}" fill="{EMBER_ORANGE}" opacity="{0.30 * glow:.3f}" stroke="none"/>'
        )
        parts.append(
            f'<circle cx="0" cy="0" r="{_fmt(radius * 1.22)}" fill="{GOLD_LIGHT}" opacity="{0.44 * glow:.3f}" stroke="none"/>'
        )
    n_teeth = 16
    pts: List[str] = []
    for i in range(n_teeth):
        a0 = (2.0 * math.pi * i) / n_teeth
        a1 = a0 + math.pi / n_teeth * 0.65
        a2 = a0 + math.pi / n_teeth * 1.35
        r_out = radius * 1.16
        r_in = radius * 0.80
        pts.append(f"{_fmt(math.cos(a0) * r_in)},{_fmt(math.sin(a0) * r_in)}")
        pts.append(f"{_fmt(math.cos(a1) * r_out)},{_fmt(math.sin(a1) * r_out)}")
        pts.append(f"{_fmt(math.cos(a2) * r_in)},{_fmt(math.sin(a2) * r_in)}")
    parts.append(
        f'<polygon points="{" ".join(pts)}" fill="{GOLD_SAFFRON}" stroke="{INK_WARM}" stroke-width="{_fmt(2.2 * sc)}"/>'
    )
    parts.append(
        f'<circle cx="0" cy="0" r="{_fmt(radius * 0.78)}" fill="{VERMILION}" stroke="{INK_WARM}" stroke-width="{_fmt(2.2 * sc)}"/>'
    )
    parts.append(
        f'<circle cx="0" cy="0" r="{_fmt(radius * 0.56)}" fill="{GOLD_LIGHT}" stroke="{INK_WARM}" stroke-width="{_fmt(2.0 * sc)}"/>'
    )
    for i in range(8):
        ang = (2.0 * math.pi * i) / 8.0
        parts.append(
            f'<line x1="0" y1="0" x2="{_fmt(math.cos(ang) * radius * 0.56)}" y2="{_fmt(math.sin(ang) * radius * 0.56)}" '
            f'stroke="{INK_WARM}" stroke-width="{_fmt(2.2 * sc)}"/>'
        )
    parts.append(
        f'<circle cx="0" cy="0" r="{_fmt(radius * 0.24)}" fill="{GOLD_CORE}" stroke="{INK_WARM}" stroke-width="{_fmt(2.0 * sc)}"/>'
    )
    parts.append("</g>")
    return "".join(parts)


# ---------------------------------------------------------------------------
# 7. MOVE 1: SHIVA TANDAVA EARTH-STOMP & TRISHULA PLANT
# ---------------------------------------------------------------------------


def shiva_tandava_stomp_frame(
    canon: str = "shiva",
    phase: float = 0.6,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_BG,
    halo: bool = False,
    uid: Optional[str] = None,
) -> str:
    """Shiva's cosmic Tandava foot-stomp & Trishula earth-plant cracking the battlefield
    with multi-tiered fractured craters, glowing warm-gold/vermilion subterranean veins,
    golden-vermilion damaru/crescent shockwave rings, airborne rock slabs, and cosmic embers.
    """
    u = _clamp01(_safe_float(phase, 0.6))
    vn = _norm_view(view)
    if vn == "birdseye":
        return birdseye_shockwave_crater_frame(
            impact_style="shiva_tandava_stomp", canon=canon, phase=u,
            width=width, height=height, bg=bg, halo=halo, uid=uid,
        )
    w = max(320, int(width))
    h = max(240, int(height))
    sc = min(w / 1280.0, h / 720.0)
    u_id = _clean_uid(uid, "tandava")

    gy = h * 0.825
    char_sc = 0.312 * sc if vn != "front" else 0.324 * sc
    cx = w * (0.34 if vn == "side" else (0.38 if vn == "three_quarter" else 0.50))

    # Beat progression: 0.00-0.28 coiled cosmic lift, 0.28-0.52 weighty stomp & plant, 0.52-1.00 quake & damaru waves
    if u < 0.28:
        su = _ease_inout(u / 0.28)
        jump_px = -34.0 * sc * su
        lean_deg = -6.5 * su if vn != "front" else 0.0
        squash_y = _lerp(1.0, 1.03, su)
        impact_u = 0.0
        if vn == "side":
            prim_pose = (_lerp(36.0, 134.0, su), _lerp(62.0, 158.0, su), "fist")
            off_pose = (48.0, 118.0, "open")
            trishula_ang = -16.0 * (1.0 - su)
        elif vn == "three_quarter":
            prim_pose = (_lerp(42.0, 132.0, su), _lerp(64.0, 156.0, su), "fist")
            off_pose = (58.0, 118.0, "open")
            trishula_ang = -10.0 * (1.0 - su)
        else:
            prim_pose = (_lerp(36.0, 136.0, su), _lerp(56.0, 158.0, su), "fist")
            off_pose = (78.0, 128.0, "open")
            trishula_ang = 8.0 * su
        stride = -18.0 * su
    else:
        stomp_u = _clamp01((u - 0.28) / 0.22)
        se = _ease_out(stomp_u)
        jump_px = -34.0 * sc * (1.0 - _ease_in(stomp_u))
        impact_u = _clamp01((u - 0.38) / 0.62)
        # Weighty impact compression at landing then elastic settle
        recoil = math.exp(-max(0.0, u - 0.44) * 9.0) * math.sin(max(0.0, u - 0.40) * 18.0)
        squash_y = 1.0 - 0.065 * _clamp01(stomp_u * 1.4) * math.exp(-max(0.0, u - 0.44) * 4.5) + 0.015 * recoil
        lean_deg = (_lerp(-6.5, 7.5, se) - 2.0 * impact_u) if vn != "front" else 0.0
        if vn == "side":
            prim_pose = (_lerp(134.0, 62.0, se), _lerp(158.0, 88.0, se), "fist")
            off_pose = (34.0, 102.0, "open")
            trishula_ang = _lerp(-8.0, 5.0, se)
        elif vn == "three_quarter":
            prim_pose = (_lerp(132.0, 58.0, se), _lerp(156.0, 82.0, se), "fist")
            off_pose = (54.0, 114.0, "open")
            trishula_ang = _lerp(-6.0, 3.5, se)
        else:
            prim_pose = (_lerp(156.0, 48.0, se), _lerp(166.0, 34.0, se), "fist")
            off_pose = (65.0, 122.0, "open")
            trishula_ang = _lerp(8.0, -3.0, se)
        stride = _lerp(-18.0, 34.0, se)

    base_y = gy - (1898.0 - 745.0) * char_sc + jump_px
    shx, shy = _impact_shake(u, 0.44, 12.0 * sc, seed=11)

    ch_data = _build_synced_character(
        canon, "shiva", view=vn, cx=cx, base_y=base_y, scale=char_sc, uid=u_id,
        halo=halo, expression="fierce" if u >= 0.28 else "stern",
        prim_pose=prim_pose, off_pose=off_pose, leg_stride=stride,
        ground_y=gy, lean_deg=lean_deg, squash_y=squash_y,
    )
    hx, hy = ch_data["prim"]["sx"], ch_data["prim"]["sy"]

    # Trishula crown stays cleanly framed with generous headroom while butt plants firmly into crater!
    trish_up = min(116.0 * sc, max(68.0 * sc, hy - 92.0 * sc))
    trish_dn = max(112.0 * sc, (gy + 12.0 * sc) - hy) if u >= 0.36 else 124.0 * sc
    trish_len = trish_up + trish_dn
    plant_x = hx + math.sin(math.radians(trishula_ang)) * trish_dn
    stomp_x = cx + (48.0 * sc if vn != "front" else 0.0)
    impact_cx = 0.55 * plant_x + 0.45 * stomp_x if vn != "front" else cx
    impact_cy = gy + (18.0 * sc if vn != "front" else 36.0 * sc)

    defs_bg, bg_svg = _battlefield_backdrop_svg(
        w, h, bg, u_id, gy, focus_x=impact_cx, focus_y=gy - 40.0 * sc,
        glow_color=GOLD_LIGHT, glow_strength=0.48 + 0.52 * impact_u,
    )

    back_fx: List[str] = []
    front_fx: List[str] = []

    if impact_u > 0.01:
        eu = _ease_out(min(1.0, impact_u * 1.45))
        cr_rx = (195.0 if vn != "front" else 235.0) * sc * eu
        cr_ry = (44.0 if vn != "front" else 56.0) * sc * eu

        # 1. Deep multi-tiered fractured crater & glowing warm-gold/vermilion fault-lines
        back_fx.append(
            _perspective_crater_svg(
                impact_cx, impact_cy, cr_rx, cr_ry, sc,
                gy=gy, h=h, energy_u=eu * (1.0 - 0.18 * impact_u),
                rim_color=ASH_LIGHT, vein_outer=VERMILION, vein_core=GOLD_LIGHT,
                n_fissures=9 if vn != "front" else 10, fissure_reach=2.15, seed=17,
            )
        )

        # 2. Golden-vermilion Damaru & Crescent Shockwave Rings expanding from epicenter
        for ri in range(4):
            ru = _clamp01(impact_u * 1.28 - ri * 0.15)
            if ru <= 0.02:
                continue
            rx = (84.0 + 470.0 * _ease_out(ru)) * sc
            ry = rx * (0.21 if vn == "side" else (0.25 if vn == "three_quarter" else 0.29))
            op = (1.0 - ru * 0.62) * (0.90 if ri % 2 == 0 else 0.78)
            col = GOLD_LIGHT if ri % 2 == 0 else VERMILION
            sw = (8.5 - 3.2 * ru) * sc
            back_fx.append(
                f'<ellipse cx="{_fmt(impact_cx)}" cy="{_fmt(impact_cy)}" rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
                f'fill="none" stroke="{INK_WARM}" stroke-width="{_fmt(sw + 2.8 * sc)}" opacity="{op * 0.52:.3f}"/>'
            )
            back_fx.append(
                f'<ellipse cx="{_fmt(impact_cx)}" cy="{_fmt(impact_cy)}" rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
                f'fill="none" stroke="{col}" stroke-width="{_fmt(sw)}" '
                f'stroke-dasharray="{_fmt(34 * sc)} {_fmt(10 * sc)} {_fmt(12 * sc)} {_fmt(10 * sc)}" opacity="{op:.3f}"/>'
            )
        # Signature upward golden-vermilion crescent wave pulsing behind Shiva
        c_r = (115.0 + 185.0 * eu) * sc
        c_op = _clamp01((1.0 - impact_u * 0.52) * 0.72)
        back_fx.append(
            f'<path d="M{_fmt(impact_cx - c_r)} {_fmt(gy + 4 * sc)} '
            f'Q{_fmt(impact_cx)} {_fmt(gy - c_r * 0.92)} {_fmt(impact_cx + c_r)} {_fmt(gy + 4 * sc)} '
            f'Q{_fmt(impact_cx)} {_fmt(gy - c_r * 0.64)} {_fmt(impact_cx - c_r)} {_fmt(gy + 4 * sc)} Z" '
            f'fill="{VERMILION}" opacity="{c_op * 0.55:.3f}" stroke="none"/>'
        )
        back_fx.append(
            f'<path d="M{_fmt(impact_cx - c_r * 0.92)} {_fmt(gy + 4 * sc)} '
            f'Q{_fmt(impact_cx)} {_fmt(gy - c_r * 0.80)} {_fmt(impact_cx + c_r * 0.92)} {_fmt(gy + 4 * sc)} '
            f'Q{_fmt(impact_cx)} {_fmt(gy - c_r * 0.66)} {_fmt(impact_cx - c_r * 0.92)} {_fmt(gy + 4 * sc)} Z" '
            f'fill="{GOLD_LIGHT}" opacity="{c_op * 0.82:.3f}" stroke="none"/>'
        )

        # 3. Dynamic airborne faceted sandstone/terracotta rock slabs with drop shadows
        front_fx.append(
            _airborne_rock_slabs_svg(
                impact_cx, impact_cy, impact_u * 0.95, sc,
                gy=gy, h=h, count=10, spread_vx=310.0, launch_vy=315.0, gravity=480.0, seed=31,
            )
        )

        # 4. Volumetric multi-layer sacred-ash & warm-ochre dust billows hugging floor line
        billow_specs = [
            (-165, 62, 13, ASH_MID, ASH_LIGHT),
            (175, 68, 19, OCHRE_DUST, IVORY_WARM),
            (-285, 48, 23, OCHRE_DUST, DUST_PEACH),
            (315, 54, 31, ASH_MID, IVORY_WARM),
            (40, 44, 37, ASH_LIGHT, CREAM_SOFT),
        ]
        for dx_m, r_m, sd, bc, rc in billow_specs:
            bx = impact_cx + dx_m * sc * (0.50 + 0.68 * impact_u)
            by = gy + 6.0 * sc - 20.0 * sc * impact_u
            front_fx.append(
                _volumetric_dust_billow_svg(
                    bx, by, r_m * sc * (0.62 + 0.56 * impact_u),
                    base_col=bc, shade_col=CLAY_MID, rim_col=rc,
                    op=0.86 * (1.0 - 0.30 * impact_u), seed=sd,
                )
            )

        # 5. Rising cosmic vermilion/gold embers & vibhuti sparks
        front_fx.append(
            _ember_particles_svg(
                impact_cx, gy, 360.0 * sc, 340.0 * sc, impact_u, sc,
                count=26, seed=41, colors=(GOLD_CORE, GOLD_LIGHT, VERMILION, EMBER_ORANGE),
            )
        )

        # Central impact flash starburst
        if impact_u < 0.48:
            flash_op = (1.0 - impact_u / 0.48) * 0.94
            front_fx.append(_star4_svg(impact_cx, gy + 6.0 * sc, 108.0 * sc * (0.6 + 0.8 * impact_u), color=GOLD_CORE, op=flash_op))

    # Ground contact shadow dynamically scaled to Shiva's jump height
    sh_fac = _clamp(1.0 + jump_px / (120.0 * sc), 0.55, 1.05)
    shadow_svg = (
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(gy + 4 * sc)}" rx="{_fmt(84 * sc * sh_fac)}" ry="{_fmt(13 * sc * sh_fac)}" '
        f'fill="{INK_WARM}" opacity="{0.32 * sh_fac:.3f}"/>'
    )
    trish_svg = _trishula_svg(hx, hy, trishula_ang, trish_len, sc, glow=0.58 + 0.42 * impact_u, up_len=trish_up, dn_len=trish_dn)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f'<defs>{_CRAYON_FILTER_DEF}{defs_bg}</defs>'
        f'<g transform="translate({_fmt(shx)} {_fmt(shy)})">'
        f'{bg_svg}{shadow_svg}'
        f'<g filter="url(#crayon)">{"".join(back_fx)}</g>'
        f'{ch_data["svg"]}'
        f'<g filter="url(#crayon)">{trish_svg}{"".join(front_fx)}</g>'
        f'</g></svg>'
    )


# ---------------------------------------------------------------------------
# 8. MOVE 2: INDRA VAJRA THUNDER CRATER
# ---------------------------------------------------------------------------


def _lightning_bolt_svg(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    sc: float,
    *,
    seed: int = 19,
    progress: float = 1.0,
    branches: int = 3,
    thick_scale: float = 1.0,
) -> str:
    """Jagged warm-amber & sunlit-gold forked lightning bolt with tapered polygonal core
    (zero cold cyan, zero pure white)."""
    if progress <= 0.02:
        return ""
    steps = 11
    pts: List[Tuple[float, float]] = [(x0, y0)]
    for i in range(1, steps + 1):
        t = (i / float(steps)) * _clamp01(progress)
        bx = _lerp(x0, x1, t)
        by = _lerp(y0, y1, t)
        if i < steps:
            env = math.sin(math.pi * (i / float(steps)))
            jit = (_hash01(i, seed) - 0.5) * 86.0 * sc * (0.45 + 0.75 * env)
            bx += jit
        pts.append((bx, by))
    main_d = "M" + " L".join(f"{_fmt(x)} {_fmt(y)}" for x, y in pts)

    parts: List[str] = ["<g>"]
    # Wide warm vermilion-amber plasma halo
    parts.append(
        f'<path d="{main_d}" fill="none" stroke="{VERMILION}" stroke-width="{_fmt(34.0 * sc * thick_scale)}" '
        f'stroke-linecap="round" stroke-linejoin="round" opacity="0.22"/>'
    )
    parts.append(
        f'<path d="{main_d}" fill="none" stroke="{AMBER_LIGHTNING}" stroke-width="{_fmt(18.5 * sc * thick_scale)}" '
        f'stroke-linecap="round" stroke-linejoin="round" opacity="0.78"/>'
    )
    # Tapered jagged lightning trunk polygon (wider at storm cloud, razor sharp at impact)
    trunk_poly = _tapered_crack_poly(pts, start_hw=9.5 * sc * thick_scale, end_hw=3.2 * sc * thick_scale)
    parts.append(
        f'<path d="{trunk_poly}" fill="{GOLD_LIGHT}" stroke="{INK_WARM}" '
        f'stroke-width="{_fmt(1.6 * sc)}" stroke-linejoin="round"/>'
    )
    parts.append(
        f'<path d="{main_d}" fill="none" stroke="{GOLD_CORE}" stroke-width="{_fmt(4.4 * sc * thick_scale)}" '
        f'stroke-linecap="round" stroke-linejoin="round"/>'
    )

    # Jagged forked branches with secondary sub-forks
    for b in range(branches):
        idx = min(len(pts) - 2, 2 + b * 2)
        if idx < 1 or idx >= len(pts):
            continue
        sx, sy = pts[idx]
        side = -1.0 if (b % 2 == 0) else 1.0
        b_pts = [(sx, sy)]
        for k in range(1, 5):
            bx = sx + side * (26.0 + 38.0 * k) * sc + (_hash01(k + b * 7, seed + 3) - 0.5) * 32.0 * sc
            by = sy + (28.0 + 34.0 * k) * sc
            b_pts.append((bx, by))
        bd = "M" + " L".join(f"{_fmt(x)} {_fmt(y)}" for x, y in b_pts)
        parts.append(
            f'<path d="{bd}" fill="none" stroke="{EMBER_ORANGE}" stroke-width="{_fmt(11.0 * sc * thick_scale)}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="0.34"/>'
        )
        parts.append(
            f'<path d="{bd}" fill="none" stroke="{AMBER_LIGHTNING}" stroke-width="{_fmt(6.4 * sc * thick_scale)}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="0.82"/>'
        )
        parts.append(
            f'<path d="{bd}" fill="none" stroke="{GOLD_CORE}" stroke-width="{_fmt(2.5 * sc * thick_scale)}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="0.94"/>'
        )
        # Sub-fork twig
        mx, my = b_pts[2]
        tx = mx - side * 28.0 * sc
        ty = my + 34.0 * sc
        parts.append(
            f'<line x1="{_fmt(mx)}" y1="{_fmt(my)}" x2="{_fmt(tx)}" y2="{_fmt(ty)}" '
            f'stroke="{GOLD_LIGHT}" stroke-width="{_fmt(2.2 * sc * thick_scale)}" stroke-linecap="round" opacity="0.84"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def vajra_thunder_crater_frame(
    canon: str = "indra",
    phase: float = 0.6,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_BG,
    halo: bool = False,
    uid: Optional[str] = None,
) -> str:
    """Indra raises the glowing golden Vajra to summon jagged warm-amber forked lightning
    bolts from layered storm clouds that blast a deep terraced crater with tumbling rock slabs.
    """
    u = _clamp01(_safe_float(phase, 0.6))
    vn = _norm_view(view)
    if vn == "birdseye":
        return birdseye_shockwave_crater_frame(
            impact_style="vajra_thunder_crater", canon=canon, phase=u,
            width=width, height=height, bg=bg, halo=halo, uid=uid,
        )
    w = max(320, int(width))
    h = max(240, int(height))
    sc = min(w / 1280.0, h / 720.0)
    u_id = _clean_uid(uid, "vajra")

    gy = h * 0.825
    char_sc = 0.308 * sc if vn != "front" else 0.318 * sc
    cx = w * (0.26 if vn == "side" else (0.29 if vn == "three_quarter" else 0.50))
    base_y = gy - (1898.0 - 745.0) * char_sc

    raise_u = _ease_out(_clamp01(u / 0.30))
    strike_u = _clamp01((u - 0.28) / 0.32)
    crater_u = _clamp01((u - 0.36) / 0.64)

    # Weighty stance: coil back during sky-call, brace firmly with recoil on thunder impact
    lean_deg = (_lerp(-4.5, 5.5, strike_u) if vn != "front" else 0.0)
    squash_y = 1.0 - 0.045 * math.sin(_clamp01(strike_u) * math.pi)

    if vn == "side":
        prim_pose = (_lerp(42.0, 128.0, raise_u), _lerp(68.0, 154.0, raise_u), "fist")
        off_pose = (34.0, 92.0, "open")
        vajra_ang = _lerp(28.0, -14.0, raise_u)
    elif vn == "three_quarter":
        prim_pose = (_lerp(44.0, 132.0, raise_u), _lerp(66.0, 152.0, raise_u), "fist")
        off_pose = (44.0, 102.0, "open")
        vajra_ang = _lerp(22.0, -10.0, raise_u)
    else:
        prim_pose = (_lerp(42.0, 142.0, raise_u), _lerp(62.0, 158.0, raise_u), "fist")
        off_pose = (52.0, 112.0, "open")
        vajra_ang = _lerp(-18.0, 12.0, raise_u)

    shx, shy = _impact_shake(u, 0.44, 13.0 * sc, seed=29)

    ch_data = _build_synced_character(
        canon, "indra", view=vn, cx=cx, base_y=base_y, scale=char_sc, uid=u_id,
        halo=halo, expression="fierce", prim_pose=prim_pose, off_pose=off_pose,
        leg_stride=26.0 * raise_u, ground_y=gy, lean_deg=lean_deg, squash_y=squash_y,
    )
    hx, hy = ch_data["prim"]["sx"], ch_data["prim"]["sy"]
    # Keep raised Vajra safely below top edge
    hy_clamped = max(92.0 * sc, hy)

    crater_x = w * (0.71 if vn != "front" else 0.50)
    crater_y = gy + (24.0 * sc if vn != "front" else 52.0 * sc)

    defs_bg, bg_svg = _battlefield_backdrop_svg(
        w, h, bg, u_id, gy, focus_x=crater_x, focus_y=crater_y - 100.0 * sc,
        stormy=True, storm_intensity=0.58 + 0.42 * raise_u,
        glow_color=GOLD_LIGHT, glow_strength=0.48 + 0.52 * strike_u,
    )

    back_fx: List[str] = []
    front_fx: List[str] = []

    # Crackling warm-amber static corona around raised Vajra
    for k in range(6):
        ka = k * 1.05 + u * 8.0
        kr = (44.0 + 26.0 * _hash01(k, 17)) * sc
        front_fx.append(
            _star4_svg(hx + math.cos(ka) * kr, hy_clamped + math.sin(ka) * kr, 10.5 * sc, color=GOLD_CORE, op=0.86)
        )

    # Jagged warm-amber forked lightning bolts striking crater core
    if u >= 0.24:
        bolt_prog = _clamp01((u - 0.24) / 0.20)
        bolt_op = 1.0 if u < 0.74 else _clamp01(1.0 - (u - 0.74) / 0.34)
        if vn != "front":
            front_fx.append(
                f'<g opacity="{bolt_op:.3f}">'
                + _lightning_bolt_svg(w * 0.65, h * 0.08, crater_x, crater_y - 6.0 * sc, sc, seed=19, progress=bolt_prog, branches=4, thick_scale=1.08)
                + _lightning_bolt_svg(w * 0.79, h * 0.09, crater_x + 32.0 * sc, crater_y - 4.0 * sc, sc, seed=61, progress=bolt_prog, branches=2, thick_scale=0.62)
                + _lightning_bolt_svg(hx + 16.0 * sc, hy_clamped - 44.0 * sc, w * 0.56, h * 0.13, sc * 0.70, seed=43, progress=min(1.0, bolt_prog * 1.3), branches=1, thick_scale=0.68)
                + "</g>"
            )
        else:
            front_fx.append(
                f'<g opacity="{bolt_op:.3f}">'
                + _lightning_bolt_svg(w * 0.24, h * 0.08, crater_x - 68.0 * sc, crater_y - 10.0 * sc, sc * 0.94, seed=19, progress=bolt_prog, branches=3)
                + _lightning_bolt_svg(w * 0.78, h * 0.08, crater_x + 68.0 * sc, crater_y - 10.0 * sc, sc * 0.94, seed=31, progress=bolt_prog, branches=3)
                + "</g>"
            )

    # Multi-tiered smoking thunder crater, billowing dust collar & tumbling faceted rock slabs
    if crater_u > 0.01:
        cu = _ease_out(min(1.0, crater_u * 1.45))
        rx = (185.0 if vn != "front" else 235.0) * sc * cu
        ry = (46.0 if vn != "front" else 56.0) * sc * cu

        # 1. Deep multi-tiered terraced crater with pulsing amber-gold fault-lines
        front_fx.append(
            _perspective_crater_svg(
                crater_x, crater_y, rx, ry, sc,
                gy=gy, h=h, energy_u=cu * (1.0 - 0.22 * crater_u),
                rim_color=SANDSTONE, vein_outer=AMBER_LIGHTNING, vein_core=GOLD_LIGHT,
                n_fissures=9, fissure_reach=1.95, seed=29,
            )
        )

        # 2. Concentric amber thunder shockwave ring along floor
        sh_rx = rx * (1.28 + 0.55 * crater_u)
        sh_ry = ry * (1.28 + 0.55 * crater_u)
        front_fx.append(
            f'<ellipse cx="{_fmt(crater_x)}" cy="{_fmt(crater_y)}" rx="{_fmt(sh_rx)}" ry="{_fmt(sh_ry)}" '
            f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{_fmt((6.5 - 3.0 * crater_u) * sc)}" '
            f'stroke-dasharray="{_fmt(26 * sc)} {_fmt(12 * sc)}" opacity="{0.76 * (1.0 - 0.5 * crater_u):.3f}"/>'
        )

        # 3. Billowing volumetric smoke & ochre dust plumes erupting around crater collar
        smoke_specs = [
            (-145, -18, 60, 11, OCHRE_DUST, IVORY_WARM),
            (142, -22, 64, 17, OCHRE_DUST, DUST_PEACH),
            (-65, -44, 68, 23, ASH_DARK, ASH_LIGHT),
            (62, -48, 66, 29, ASH_MID, IVORY_WARM),
        ]
        for sx_off, sy_off, sr, sd, bc, rc in smoke_specs:
            px = crater_x + sx_off * sc * (0.48 + 0.68 * crater_u)
            py = crater_y + sy_off * sc - 42.0 * sc * crater_u
            front_fx.append(
                _volumetric_dust_billow_svg(
                    px, py, sr * sc * (0.58 + 0.58 * crater_u),
                    base_col=bc, shade_col=CLAY_DARK, rim_col=rc,
                    op=0.82 * (1.0 - 0.26 * crater_u), seed=sd,
                )
            )

        # 4. Dynamic airborne faceted sandstone/terracotta rock slabs with drop shadows & trails
        front_fx.append(
            _airborne_rock_slabs_svg(
                crater_x, crater_y, crater_u * 1.02, sc,
                gy=gy, h=h, count=12, spread_vx=325.0, launch_vy=385.0, gravity=520.0, seed=53,
            )
        )

        # 5. Rising electric amber sparks
        front_fx.append(
            _ember_particles_svg(
                crater_x, crater_y, 240.0 * sc, 310.0 * sc, crater_u, sc,
                count=20, seed=59, colors=(GOLD_CORE, GOLD_LIGHT, AMBER_LIGHTNING, EMBER_ORANGE),
            )
        )

        # Electric impact starburst flash at bolt touchdown
        if crater_u < 0.48:
            front_fx.append(
                _star4_svg(crater_x, crater_y - 10.0 * sc, 128.0 * sc * (0.6 + 0.7 * crater_u), color=GOLD_CORE, op=0.94 * (1.0 - crater_u / 0.48))
            )

    shadow_svg = (
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(gy + 4 * sc)}" rx="{_fmt(84 * sc)}" ry="{_fmt(13 * sc)}" '
        f'fill="{INK_WARM}" opacity="0.30"/>'
    )
    vajra_svg = _vajra_svg(hx, hy_clamped, vajra_ang, sc, glow=0.78 + 0.22 * strike_u)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f'<defs>{_CRAYON_FILTER_DEF}{defs_bg}</defs>'
        f'<g transform="translate({_fmt(shx)} {_fmt(shy)})">'
        f'{bg_svg}{shadow_svg}'
        f'<g filter="url(#crayon)">{"".join(back_fx)}</g>'
        f'{ch_data["svg"]}'
        f'<g filter="url(#crayon)">{vajra_svg}{"".join(front_fx)}</g>'
        f'</g></svg>'
    )


# ---------------------------------------------------------------------------
# 9. MOVE 3: BLADE GROUND CLEAVE & BLAZING CRESCENT GROUND-TRENCH WAKE
# ---------------------------------------------------------------------------


def blade_ground_cleave_frame(
    canon: str = "durga",
    weapon: str = "khadga",
    phase: float = 0.6,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_BG,
    halo: bool = False,
    uid: Optional[str] = None,
) -> str:
    """Durga / Parashurama / Ravana slams a glowing blade directly into the earth, launching
    a blazing crescent ground-trench slash wake of terraced upturned rock slabs, tumbling
    debris, billowing ochre dust, and a sweeping vermilion-gold crescent energy wave.
    """
    u = _clamp01(_safe_float(phase, 0.6))
    vn = _norm_view(view)
    if vn == "birdseye":
        return birdseye_shockwave_crater_frame(
            impact_style="blade_ground_cleave", canon=canon, weapon=weapon, phase=u,
            width=width, height=height, bg=bg, halo=halo, uid=uid,
        )
    w = max(320, int(width))
    h = max(240, int(height))
    sc = min(w / 1280.0, h / 720.0)
    u_id = _clean_uid(uid, "cleave")

    gy = h * 0.825
    char_sc = 0.312 * sc if vn != "front" else 0.322 * sc
    cx = w * (0.25 if vn == "side" else (0.28 if vn == "three_quarter" else 0.50))
    base_y = gy - (1898.0 - 745.0) * char_sc

    # 0.00-0.28 coiled overhead windup, 0.28-0.50 lunging earth-cleave slam, 0.50-1.00 blazing crescent trench wake
    if u < 0.28:
        wu = _ease_inout(u / 0.28)
        slam_u = 0.0
        wave_u = 0.0
        lean_deg = -8.5 * wu if vn != "front" else 0.0
        squash_y = _lerp(1.0, 0.97, wu)
        if vn == "side":
            prim_pose = (_lerp(52.0, 134.0, wu), _lerp(78.0, 158.0, wu), "fist")
            off_pose = (24.0, 82.0, "open")
            blade_ang = _lerp(-65.0, -124.0, wu)
        elif vn == "three_quarter":
            prim_pose = (_lerp(56.0, 136.0, wu), _lerp(80.0, 158.0, wu), "fist")
            off_pose = (38.0, 96.0, "open")
            blade_ang = _lerp(-68.0, -116.0, wu)
        else:
            prim_pose = (_lerp(58.0, 144.0, wu), _lerp(82.0, 160.0, wu), "fist")
            off_pose = (52.0, 118.0, "open")
            blade_ang = _lerp(-70.0, -108.0, wu)
    else:
        slam_u = _clamp01((u - 0.28) / 0.20)
        se = _ease_out(slam_u)
        wave_u = _clamp01((u - 0.36) / 0.64)
        lean_deg = (_lerp(-8.5, 11.5, se) - 2.5 * wave_u) if vn != "front" else 0.0
        squash_y = 1.0 - 0.06 * math.sin(_clamp01(slam_u) * math.pi) - 0.02 * (1.0 - wave_u)
        if vn == "side":
            prim_pose = (_lerp(134.0, 48.0, se), _lerp(158.0, 34.0, se), "fist")
            off_pose = (22.0, 96.0, "open")
            blade_ang = _lerp(-124.0, 46.0, se)
        elif vn == "three_quarter":
            prim_pose = (_lerp(136.0, 44.0, se), _lerp(158.0, 32.0, se), "fist")
            off_pose = (44.0, 106.0, "open")
            blade_ang = _lerp(-116.0, 52.0, se)
        else:
            prim_pose = (_lerp(144.0, 26.0, se), _lerp(160.0, 18.0, se), "fist")
            off_pose = (58.0, 118.0, "open")
            blade_ang = _lerp(-108.0, 78.0, se)

    shx, shy = _impact_shake(u, 0.44, 12.5 * sc, seed=37)

    ch_data = _build_synced_character(
        canon, "durga", view=vn, cx=cx, base_y=base_y, scale=char_sc, uid=u_id,
        halo=halo, expression="fierce", prim_pose=prim_pose, off_pose=off_pose,
        leg_stride=32.0 * _clamp01(u * 2.1), ground_y=gy, lean_deg=lean_deg, squash_y=squash_y,
    )
    hx, hy = ch_data["prim"]["sx"], ch_data["prim"]["sy"]

    # Ensure blade tip physically bites into the earth at slam impact!
    sin_b = math.sin(math.radians(blade_ang))
    if slam_u > 0.65 and sin_b > 0.35:
        blade_len = _clamp(((gy + 16.0 * sc) - hy) / sin_b, 195.0 * sc, 255.0 * sc)
    else:
        blade_len = 215.0 * sc
    tip_x = hx + math.cos(math.radians(blade_ang)) * blade_len
    tip_y = hy + math.sin(math.radians(blade_ang)) * blade_len
    impact_x = tip_x if vn != "front" else cx
    impact_y = gy + 14.0 * sc

    defs_bg, bg_svg = _battlefield_backdrop_svg(
        w, h, bg, u_id, gy, focus_x=impact_x + (180.0 * sc * wave_u if vn != "front" else 0.0),
        focus_y=gy - 45.0 * sc, glow_color=EMBER_ORANGE, glow_strength=0.48 + 0.52 * wave_u,
    )

    back_fx: List[str] = []
    front_fx: List[str] = []

    # Sweeping vermilion-gold downward brushwork smear crescent during slam
    if 0.24 <= u <= 0.78:
        smear_op = _clamp01(1.0 - max(0.0, u - 0.50) / 0.28)
        arc_pts: List[Tuple[float, float]] = []
        n_arc = 20
        if vn != "front":
            for i in range(n_arc):
                t = i / float(n_arc - 1)
                ang = math.radians(_lerp(-128.0, 48.0, t))
                rad = (blade_len * 0.94 + 34.0 * math.sin(t * math.pi) * sc)
                arc_pts.append((hx - 14.0 * sc + math.cos(ang) * rad, hy - 14.0 * sc + math.sin(ang) * rad))
        else:
            for i in range(n_arc):
                t = i / float(n_arc - 1)
                ang = math.radians(_lerp(-115.0, 84.0, t))
                rad = (205.0 + 30.0 * math.sin(t * math.pi)) * sc
                arc_pts.append((cx + math.cos(ang) * rad * 0.72, hy - 20.0 * sc + math.sin(ang) * rad))
        outer_smear = _tapered_ribbon_path(arc_pts, max_half_w=36.0 * sc)
        mid_smear = _tapered_ribbon_path(arc_pts[1:], max_half_w=22.0 * sc)
        inner_smear = _tapered_ribbon_path(arc_pts[3:], max_half_w=11.0 * sc)
        front_fx.append(f'<path d="{outer_smear}" fill="{VERMILION}" opacity="{0.66 * smear_op:.3f}" stroke="none"/>')
        front_fx.append(f'<path d="{mid_smear}" fill="{EMBER_ORANGE}" opacity="{0.76 * smear_op:.3f}" stroke="none"/>')
        front_fx.append(f'<path d="{inner_smear}" fill="{GOLD_CORE}" opacity="{0.92 * smear_op:.3f}" stroke="none"/>')

    # Blazing Crescent Ground-Trench Slash Wake
    if wave_u > 0.01:
        we = _ease_out(min(1.0, wave_u * 1.38))
        if vn != "front":
            furrow_start = impact_x - 24.0 * sc
            furrow_end = min(w - 58.0 * sc, furrow_start + (w * 0.56) * we)
            # 1. Deep terraced ground trench with jagged terraced rim lips & molten interior
            trench_top: List[Tuple[float, float]] = []
            trench_bot: List[Tuple[float, float]] = []
            trench_mid: List[Tuple[float, float]] = []
            n_seg = 9
            for k in range(n_seg):
                tf = k / float(n_seg - 1)
                tx = _lerp(furrow_start, furrow_end, tf)
                half_d = (14.0 + 22.0 * tf) * sc
                j1 = (_hash01(k, 17) - 0.5) * 9.0 * sc
                j2 = (_hash01(k, 23) - 0.5) * 11.0 * sc
                cy_t = gy + 20.0 * sc + 14.0 * sc * tf
                trench_top.append((tx, cy_t - half_d * 0.45 + j1))
                trench_bot.append((tx, min(h - 8.0 * sc, cy_t + half_d + j2)))
                trench_mid.append((tx, cy_t + half_d * 0.18 + j1 * 0.4))

            outer_trench = trench_top + list(reversed(trench_bot))
            ot_d = "M" + " L".join(f"{_fmt(x)} {_fmt(y)}" for x, y in outer_trench) + " Z"
            # Scorched outer lip
            front_fx.append(
                f'<path d="{ot_d}" fill="{CRATER_UMBER}" stroke="{INK_WARM}" '
                f'stroke-width="{_fmt(3.0 * sc)}" stroke-linejoin="round"/>'
            )
            # Deep jagged inner chasm + molten vermilion-gold fault vein
            front_fx.append(
                _jagged_fissure_svg(
                    trench_mid, sc, base_w=12.0, rim_color=SANDSTONE,
                    vein_outer=VERMILION, vein_core=GOLD_LIGHT,
                    glow_op=0.95, branch_seed=43, gy_min=gy + 2.0 * sc, h_max=float(h),
                )
            )

            # 2. Faceted upturned earth slabs erupting along both sides of the trench
            n_slabs = 7
            for k in range(n_slabs):
                tf = (k + 0.35) / float(n_slabs)
                sx = _lerp(furrow_start + 18.0 * sc, furrow_end - 18.0 * sc, tf)
                sh = (26.0 + 56.0 * tf) * sc * we
                sw = (30.0 + 18.0 * _hash01(k, 13)) * sc
                sy = gy + 16.0 * sc + 12.0 * sc * tf
                # Shaded back slab + lit front slab for 3D depth
                front_fx.append(
                    f'<polygon points="{_fmt(sx - sw * 0.62)},{_fmt(sy)} {_fmt(sx - sw * 0.12)},{_fmt(sy - sh)} '
                    f'{_fmt(sx + sw * 0.58)},{_fmt(sy - sh * 0.58)} {_fmt(sx + sw * 0.46)},{_fmt(sy + 8 * sc)}" '
                    f'fill="{TERRACOTTA if k % 2 == 0 else CLAY_DARK}" stroke="{INK_WARM}" stroke-width="{_fmt(2.3 * sc)}" stroke-linejoin="round"/>'
                )
                front_fx.append(
                    f'<polygon points="{_fmt(sx - sw * 0.62)},{_fmt(sy)} {_fmt(sx - sw * 0.12)},{_fmt(sy - sh)} '
                    f'{_fmt(sx + sw * 0.10)},{_fmt(sy - sh * 0.48)} {_fmt(sx - sw * 0.08)},{_fmt(sy + 4 * sc)}" '
                    f'fill="{SANDSTONE if k % 2 == 0 else OCHRE_WARM}" opacity="0.86" stroke="none"/>'
                )

            # 3. Blazing Curved Crescent Energy Slash Wave surging at the furrow head!
            wx = furrow_end
            wy = gy + 24.0 * sc
            wh = 215.0 * sc * (0.62 + 0.46 * we)
            # Sweeping crescent arc (curved anime slash blade, NOT a flat triangle)
            front_fx.append(
                f'<path d="M{_fmt(wx - 115 * sc)} {_fmt(wy + 12 * sc)} '
                f'C{_fmt(wx - 18 * sc)} {_fmt(wy - wh * 0.32)} {_fmt(wx + 22 * sc)} {_fmt(wy - wh * 0.72)} {_fmt(wx + 34 * sc)} {_fmt(wy - wh)} '
                f'C{_fmt(wx + 66 * sc)} {_fmt(wy - wh * 0.62)} {_fmt(wx + 52 * sc)} {_fmt(wy - wh * 0.14)} {_fmt(wx + 18 * sc)} {_fmt(wy + 18 * sc)} '
                f'C{_fmt(wx - 28 * sc)} {_fmt(wy + 16 * sc)} {_fmt(wx - 72 * sc)} {_fmt(wy + 14 * sc)} {_fmt(wx - 115 * sc)} {_fmt(wy + 12 * sc)} Z" '
                f'fill="{VERMILION}" stroke="{INK_WARM}" stroke-width="{_fmt(2.5 * sc)}" opacity="0.92"/>'
            )
            front_fx.append(
                f'<path d="M{_fmt(wx - 76 * sc)} {_fmt(wy + 10 * sc)} '
                f'C{_fmt(wx - 6 * sc)} {_fmt(wy - wh * 0.28)} {_fmt(wx + 24 * sc)} {_fmt(wy - wh * 0.66)} {_fmt(wx + 32 * sc)} {_fmt(wy - wh * 0.92)} '
                f'C{_fmt(wx + 50 * sc)} {_fmt(wy - wh * 0.56)} {_fmt(wx + 36 * sc)} {_fmt(wy - wh * 0.12)} {_fmt(wx + 12 * sc)} {_fmt(wy + 12 * sc)} Z" '
                f'fill="{GOLD_SAFFRON}" opacity="0.94" stroke="none"/>'
            )
            front_fx.append(
                f'<path d="M{_fmt(wx - 42 * sc)} {_fmt(wy + 8 * sc)} '
                f'C{_fmt(wx + 6 * sc)} {_fmt(wy - wh * 0.24)} {_fmt(wx + 24 * sc)} {_fmt(wy - wh * 0.56)} {_fmt(wx + 30 * sc)} {_fmt(wy - wh * 0.84)} '
                f'C{_fmt(wx + 38 * sc)} {_fmt(wy - wh * 0.46)} {_fmt(wx + 24 * sc)} {_fmt(wy - wh * 0.10)} {_fmt(wx + 6 * sc)} {_fmt(wy + 10 * sc)} Z" '
                f'fill="{GOLD_CORE}" opacity="0.96" stroke="none"/>'
            )

            # 4. Billowing warm-ochre dust clouds rolling along the furrow floor
            for bf, br, bsd in [(0.15, 52, 11), (0.52, 62, 19), (0.88, 68, 29)]:
                bx = _lerp(furrow_start, furrow_end, bf)
                front_fx.append(
                    _volumetric_dust_billow_svg(
                        bx, gy + 12.0 * sc - 14.0 * sc * bf, br * sc * (0.6 + 0.5 * we),
                        base_col=OCHRE_DUST, shade_col=CLAY_MID, rim_col=IVORY_WARM,
                        op=0.80 * (1.0 - 0.24 * wave_u), seed=bsd,
                    )
                )

            debris_cx = _lerp(furrow_start, furrow_end, 0.58)
            debris_cy = gy + 20.0 * sc
            debris_bias = 0.55
            pebble_span = max(90.0 * sc, (furrow_end - furrow_start) * 0.52)
        else:
            # Front view: deep perspective molten trench splitting straight toward the camera!
            f_top_y = gy + 4.0 * sc
            f_bot_y = _lerp(f_top_y + 24.0 * sc, h - 6.0 * sc, we)
            half_w = 205.0 * sc * we
            front_fx.append(
                f'<polygon points="{_fmt(cx - 18 * sc)},{_fmt(f_top_y)} {_fmt(cx + 18 * sc)},{_fmt(f_top_y)} '
                f'{_fmt(cx + half_w * 0.62)},{_fmt(f_bot_y)} {_fmt(cx - half_w * 0.62)},{_fmt(f_bot_y)}" '
                f'fill="{CRATER_PIT}" stroke="{INK_WARM}" stroke-width="{_fmt(3.2 * sc)}"/>'
            )
            front_fx.append(
                f'<polygon points="{_fmt(cx - 10 * sc)},{_fmt(f_top_y)} {_fmt(cx + 10 * sc)},{_fmt(f_top_y)} '
                f'{_fmt(cx + half_w * 0.36)},{_fmt(f_bot_y)} {_fmt(cx - half_w * 0.36)},{_fmt(f_bot_y)}" '
                f'fill="{VERMILION}" opacity="0.86" stroke="none"/>'
            )
            front_fx.append(
                f'<polygon points="{_fmt(cx - 5 * sc)},{_fmt(f_top_y)} {_fmt(cx + 5 * sc)},{_fmt(f_top_y)} '
                f'{_fmt(cx + half_w * 0.16)},{_fmt(f_bot_y)} {_fmt(cx - half_w * 0.16)},{_fmt(f_bot_y)}" '
                f'fill="{GOLD_CORE}" opacity="0.95" stroke="none"/>'
            )
            for sgn in (-1, 1):
                for k in range(4):
                    tf = (k + 1) / 4.0
                    sy = _lerp(f_top_y + 12.0 * sc, f_bot_y - 10.0 * sc, tf)
                    sx = cx + sgn * (28.0 + half_w * 0.68 * tf)
                    sh = (34.0 + 52.0 * tf) * sc * we
                    front_fx.append(
                        f'<polygon points="{_fmt(sx - sgn * 22 * sc)},{_fmt(sy)} {_fmt(sx + sgn * 18 * sc)},{_fmt(sy - sh)} '
                        f'{_fmt(sx + sgn * 50 * sc)},{_fmt(sy + 8 * sc)}" '
                        f'fill="{TERRACOTTA if k % 2 == 0 else SANDSTONE}" stroke="{INK_WARM}" stroke-width="{_fmt(2.4 * sc)}"/>'
                    )
                front_fx.append(
                    f'<path d="M{_fmt(cx + sgn * 14 * sc)} {_fmt(f_top_y)} '
                    f'Q{_fmt(cx + sgn * (half_w * 0.90))} {_fmt(gy - 96 * sc * we)} '
                    f'{_fmt(cx + sgn * (half_w * 1.28))} {_fmt(f_bot_y - 18 * sc)} '
                    f'Q{_fmt(cx + sgn * (half_w * 0.68))} {_fmt(gy - 12 * sc)} {_fmt(cx + sgn * 20 * sc)} {_fmt(f_bot_y)} Z" '
                    f'fill="{VERMILION}" opacity="0.78" stroke="{INK_WARM}" stroke-width="{_fmt(2.0 * sc)}"/>'
                )
                front_fx.append(
                    _volumetric_dust_billow_svg(
                        cx + sgn * half_w * 0.95, gy + 14.0 * sc, 56.0 * sc * we,
                        base_col=OCHRE_DUST, shade_col=CLAY_MID, rim_col=IVORY_WARM,
                        op=0.80 * (1.0 - 0.25 * wave_u), seed=19 + (1 if sgn > 0 else 7),
                    )
                )
            debris_cx = cx
            debris_cy = gy + 28.0 * sc
            debris_bias = 0.0
            pebble_span = 280.0 * sc * we

        # 5. Airborne faceted rock slabs with parabolic trajectories & drop shadows + embers
        front_fx.append(
            _airborne_rock_slabs_svg(
                debris_cx, debris_cy, wave_u * 0.95, sc,
                gy=gy, h=h, count=10, spread_vx=295.0, launch_vy=330.0, gravity=490.0,
                seed=71, forward_bias=debris_bias,
            )
        )
        front_fx.append(
            _ember_particles_svg(debris_cx, gy, pebble_span, 260.0 * sc, wave_u, sc, count=20, seed=67)
        )

        # Crisp impact starburst at blade-earth contact point
        if wave_u < 0.45:
            front_fx.append(
                _star4_svg(impact_x, impact_y, 92.0 * sc * (0.6 + 0.7 * wave_u), color=GOLD_CORE, op=0.92 * (1.0 - wave_u / 0.45))
            )

    shadow_svg = (
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(gy + 4 * sc)}" rx="{_fmt(86 * sc)}" ry="{_fmt(13 * sc)}" '
        f'fill="{INK_WARM}" opacity="0.30"/>'
    )
    blade_svg = _blade_weapon_svg(hx, hy, blade_ang, weapon, sc, glow=0.75 + 0.25 * slam_u, length_override=blade_len)

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f'<defs>{_CRAYON_FILTER_DEF}{defs_bg}</defs>'
        f'<g transform="translate({_fmt(shx)} {_fmt(shy)})">'
        f'{bg_svg}{shadow_svg}'
        f'<g filter="url(#crayon)">{"".join(back_fx)}</g>'
        f'{ch_data["svg"]}'
        f'<g filter="url(#crayon)">{blade_svg}{"".join(front_fx)}</g>'
        f'</g></svg>'
    )


# ---------------------------------------------------------------------------
# 10. MOVE 4: DIVINE ARROW CRATER & SOLAR-GOLD ASTRA DHARMA-PILLAR
# ---------------------------------------------------------------------------


def _dharma_mandala_ring_svg(
    cx: float, cy: float, rx: float, ry: float, rot_deg: float, sc: float, op: float, lotus_petals: bool = False
) -> str:
    """Sacred 8-spoked solar-gold Astra dharma-mandala ring flattened in ground perspective."""
    if op <= 0.02:
        return ""
    parts: List[str] = [f'<g opacity="{_clamp01(op):.3f}">']
    parts.append(
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
        f'fill="none" stroke="{INK_WARM}" stroke-width="{_fmt(7.6 * sc)}" opacity="0.48"/>'
    )
    parts.append(
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(rx)}" ry="{_fmt(ry)}" '
        f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{_fmt(4.4 * sc)}"/>'
    )
    parts.append(
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(cy)}" rx="{_fmt(rx * 0.72)}" ry="{_fmt(ry * 0.72)}" '
        f'fill="none" stroke="{GOLD_SAFFRON}" stroke-width="{_fmt(2.8 * sc)}" stroke-dasharray="{_fmt(14 * sc)} {_fmt(8 * sc)}"/>'
    )
    for i in range(8):
        ang = math.radians(rot_deg + i * 45.0)
        x1 = cx + math.cos(ang) * rx * 0.72
        y1 = cy + math.sin(ang) * ry * 0.72
        x2 = cx + math.cos(ang) * rx
        y2 = cy + math.sin(ang) * ry
        parts.append(
            f'<line x1="{_fmt(x1)}" y1="{_fmt(y1)}" x2="{_fmt(x2)}" y2="{_fmt(y2)}" '
            f'stroke="{GOLD_CORE}" stroke-width="{_fmt(2.6 * sc)}"/>'
        )
        if lotus_petals:
            # Radiant Astra lotus-petal flare outside outer rim
            a_l = ang - 0.16
            a_r = ang + 0.16
            tip_x = cx + math.cos(ang) * rx * 1.18
            tip_y = cy + math.sin(ang) * ry * 1.18
            lx = cx + math.cos(a_l) * rx * 0.98
            ly = cy + math.sin(a_l) * ry * 0.98
            rxp = cx + math.cos(a_r) * rx * 0.98
            ryp = cy + math.sin(a_r) * ry * 0.98
            parts.append(
                f'<polygon points="{_fmt(lx)},{_fmt(ly)} {_fmt(tip_x)},{_fmt(tip_y)} {_fmt(rxp)},{_fmt(ryp)}" '
                f'fill="{PETAL_GOLD}" stroke="{INK_EARTH}" stroke-width="{_fmt(1.2 * sc)}" opacity="0.88"/>'
            )
    parts.append("</g>")
    return "".join(parts)


def divine_arrow_crater_frame(
    canon: str = "rama",
    weapon: str = "kodanda",
    phase: float = 0.6,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_BG,
    halo: bool = False,
    uid: Optional[str] = None,
) -> str:
    """Rama / Arjuna looses a blazing celestial arrow from a clearly visible drawn bow
    that strikes the earth and erupts into a radiant solar-gold Astra crater ring,
    flared dharma light-pillar with helical ribbons, tumbling rocks, and rising petal-sparks.
    """
    u = _clamp01(_safe_float(phase, 0.6))
    vn = _norm_view(view)
    if vn == "birdseye":
        return birdseye_shockwave_crater_frame(
            impact_style="brahmastra_blast", canon=canon, weapon=weapon, phase=u,
            width=width, height=height, bg=bg, halo=halo, uid=uid,
        )
    w = max(320, int(width))
    h = max(240, int(height))
    sc = min(w / 1280.0, h / 720.0)
    u_id = _clean_uid(uid, "dharma_arrow")

    gy = h * 0.825
    char_sc = 0.308 * sc if vn != "front" else 0.318 * sc
    cx = w * (0.24 if vn == "side" else (0.27 if vn == "three_quarter" else 0.50))
    base_y = gy - (1898.0 - 745.0) * char_sc

    draw_u = _ease_out(_clamp01(u / 0.32))
    arrow_nocked = (u < 0.34)
    flight_u = _clamp01((u - 0.32) / 0.20)
    erupt_u = _clamp01((u - 0.48) / 0.52)

    # Disciplined archer lean: subtle back-lean at full draw, crisp release recoil settle
    lean_deg = (_lerp(-3.5, 4.0, _clamp01((u - 0.30) / 0.22)) if vn != "front" else 0.0)
    squash_y = 1.0 - 0.03 * draw_u * (1.0 - erupt_u * 0.6)

    if vn == "side":
        off_pose = (84.0, 96.0, "fist")
        prim_pose = (_lerp(28.0, -28.0, draw_u) if arrow_nocked else -42.0, _lerp(72.0, -76.0, draw_u) if arrow_nocked else -62.0, "fist")
        aim_deg = 16.0
    elif vn == "three_quarter":
        off_pose = (82.0, 96.0, "fist")
        prim_pose = (_lerp(26.0, -24.0, draw_u) if arrow_nocked else -38.0, _lerp(66.0, -68.0, draw_u) if arrow_nocked else -56.0, "fist")
        aim_deg = 18.0
    else:
        off_pose = (82.0, 96.0, "fist")
        prim_pose = (24.0, -48.0 if arrow_nocked else -65.0, "fist")
        aim_deg = 22.0

    shx, shy = _impact_shake(u, 0.52, 11.0 * sc, seed=53)

    ch_data = _build_synced_character(
        canon, "rama", view=vn, cx=cx, base_y=base_y, scale=char_sc, uid=u_id,
        halo=halo, expression="stern" if arrow_nocked else "fierce",
        prim_pose=prim_pose, off_pose=off_pose, leg_stride=26.0,
        ground_y=gy, lean_deg=lean_deg, squash_y=squash_y,
    )
    bow_x, bow_y = ch_data["off"]["sx"], ch_data["off"]["sy"]
    draw_x, draw_y = ch_data["prim"]["sx"], ch_data["prim"]["sy"]

    target_x = w * (0.73 if vn != "front" else 0.50)
    target_y = gy + (20.0 * sc if vn != "front" else 52.0 * sc)

    defs_bg, bg_svg = _battlefield_backdrop_svg(
        w, h, bg, u_id, gy, focus_x=target_x, focus_y=gy - 165.0 * sc,
        glow_color=GOLD_CORE, glow_strength=0.48 + 0.52 * erupt_u,
    )

    back_fx: List[str] = []
    front_fx: List[str] = []

    # Blazing celestial arrow in flight (0.32 - 0.56)
    if 0.32 <= u <= 0.56:
        fe = _ease_in(flight_u)
        ax_tip = _lerp(bow_x + 72.0 * sc, target_x, fe)
        ay_tip = _lerp(bow_y + 18.0 * sc, target_y, fe)
        ax_tail = _lerp(bow_x, ax_tip - (125.0 * sc if vn != "front" else 28.0 * sc), 0.72)
        ay_tail = _lerp(bow_y, ay_tip - (45.0 * sc if vn != "front" else 95.0 * sc), 0.72)
        front_fx.append(
            f'<line x1="{_fmt(bow_x)}" y1="{_fmt(bow_y)}" x2="{_fmt(ax_tip)}" y2="{_fmt(ay_tip)}" '
            f'stroke="{GOLD_LIGHT}" stroke-width="{_fmt(13.0 * sc)}" stroke-linecap="round" opacity="0.46"/>'
        )
        front_fx.append(_celestial_arrow_svg(ax_tail, ay_tail, ax_tip, ay_tip, sc * 1.15, glow=1.0))

    # Solar-Gold Astra Crater Ring, Flared Dharma-Pillar & Rising Petal-Sparks (0.48 - 1.00)
    if erupt_u > 0.01:
        eu = _ease_out(min(1.0, erupt_u * 1.38))
        cr_rx = (182.0 if vn != "front" else 238.0) * sc * eu
        cr_ry = (45.0 if vn != "front" else 56.0) * sc * eu

        # 1. Deep multi-tiered fractured crater with golden subterranean veins
        front_fx.append(
            _perspective_crater_svg(
                target_x, target_y, cr_rx, cr_ry, sc,
                gy=gy, h=h, energy_u=eu,
                rim_color=SANDSTONE, vein_outer=GOLD_SAFFRON, vein_core=GOLD_CORE,
                n_fissures=10, fissure_reach=1.95, seed=73,
            )
        )

        # 2. Flared Organic Celestial Dharma-Pillar (replaces flat <rect> blocks!)
        pil_w = (122.0 if vn != "front" else 142.0) * sc * (0.45 + 0.65 * eu)
        pil_h = (h * 0.88) * eu
        pil_top = max(0.0, target_y - pil_h)
        pillar_layer = front_fx if vn != "front" else back_fx

        def _flared_pillar_d(w_top: float, w_mid: float, w_base: float) -> str:
            ym = _lerp(pil_top, target_y, 0.56)
            return (
                f'M{_fmt(target_x - w_base)} {_fmt(target_y + 4 * sc)} '
                f'Q{_fmt(target_x - w_mid)} {_fmt(ym)} {_fmt(target_x - w_top)} {_fmt(pil_top)} '
                f'L{_fmt(target_x + w_top)} {_fmt(pil_top)} '
                f'Q{_fmt(target_x + w_mid)} {_fmt(ym)} {_fmt(target_x + w_base)} {_fmt(target_y + 4 * sc)} Z'
            )

        # Outer radiant saffron plume
        pillar_layer.append(
            f'<path d="{_flared_pillar_d(pil_w * 1.08, pil_w * 0.78, pil_w * 1.38)}" '
            f'fill="{GOLD_SAFFRON}" opacity="{0.34 * eu:.3f}" stroke="none"/>'
        )
        # Mid sculpted solar-gold pillar
        pillar_layer.append(
            f'<path d="{_flared_pillar_d(pil_w * 0.66, pil_w * 0.46, pil_w * 0.92)}" '
            f'fill="{GOLD_LIGHT}" opacity="{0.76 * eu:.3f}" stroke="{INK_EARTH}" stroke-width="{_fmt(1.8 * sc)}"/>'
        )
        # Incandescent core shaft
        pillar_layer.append(
            f'<path d="{_flared_pillar_d(pil_w * 0.32, pil_w * 0.22, pil_w * 0.48)}" '
            f'fill="{GOLD_CORE}" opacity="{0.94 * eu:.3f}" stroke="none"/>'
        )
        # Rising helical golden energy ribbons spiraling around the pillar
        for r_idx in range(2):
            rib_pts: List[Tuple[float, float]] = []
            for st in range(12):
                tf = st / 11.0
                ry_p = _lerp(target_y - 6.0 * sc, pil_top + 18.0 * sc, tf)
                ang = tf * math.pi * 2.4 + r_idx * math.pi + erupt_u * 4.5
                rx_p = target_x + math.sin(ang) * pil_w * (0.82 - 0.16 * tf)
                rib_pts.append((rx_p, ry_p))
            rib_d = _tapered_ribbon_path(rib_pts, max_half_w=7.5 * sc)
            pillar_layer.append(f'<path d="{rib_d}" fill="{GOLD_CORE if r_idx == 0 else PETAL_GOLD}" opacity="{0.82 * eu:.3f}" stroke="none"/>')

        # 3. Radiant Solar-Gold Astra Crater Ring (with lotus petals!) & ascending Mandala Rings
        front_fx.append(_dharma_mandala_ring_svg(target_x, target_y - 4.0 * sc, cr_rx * 1.34, cr_ry * 1.24, erupt_u * 95.0, sc, 0.94 * eu, lotus_petals=True))
        front_fx.append(_dharma_mandala_ring_svg(target_x, target_y - 125.0 * sc * eu, pil_w * 0.92, 24.0 * sc, -erupt_u * 120.0, sc, 0.84 * eu))
        front_fx.append(_dharma_mandala_ring_svg(target_x, target_y - 265.0 * sc * eu, pil_w * 0.74, 19.0 * sc, erupt_u * 145.0, sc, 0.70 * eu))

        # 4. Dynamic airborne sandstone rock slabs + volumetric warm-ochre dust billows
        front_fx.append(
            _airborne_rock_slabs_svg(
                target_x, target_y, erupt_u * 0.92, sc,
                gy=gy, h=h, count=9, spread_vx=280.0, launch_vy=310.0, gravity=480.0, seed=79,
            )
        )
        for dx_m, r_m, sd in [(-148, 56, 17), (152, 60, 23), (-68, 44, 31), (74, 46, 37)]:
            front_fx.append(
                _volumetric_dust_billow_svg(
                    target_x + dx_m * sc * (0.55 + 0.65 * eu), target_y - 10.0 * sc, r_m * sc * (0.62 + 0.48 * eu),
                    base_col=OCHRE_DUST, shade_col=CLAY_MID, rim_col=IVORY_WARM,
                    op=0.82 * (1.0 - 0.28 * erupt_u), seed=sd,
                )
            )

        # 5. Rising solar-gold petal-sparks!
        front_fx.append(
            _ember_particles_svg(
                target_x, target_y, 230.0 * sc, 460.0 * sc, erupt_u, sc,
                count=26, seed=73, colors=(GOLD_CORE, PETAL_GOLD, GOLD_LIGHT, GOLD_SAFFRON), petal_mode=True,
            )
        )

    shadow_svg = (
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(gy + 4 * sc)}" rx="{_fmt(84 * sc)}" ry="{_fmt(13 * sc)}" '
        f'fill="{INK_WARM}" opacity="0.28"/>'
    )
    bow_svg = _drawn_bow_and_arrow_svg(
        bow_x, bow_y, draw_x, draw_y, aim_deg=aim_deg,
        draw_ratio=draw_u if arrow_nocked else max(0.0, 1.0 - (u - 0.32) * 5.0),
        arrow_nocked=arrow_nocked, weapon=weapon, sc=sc,
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f'<defs>{_CRAYON_FILTER_DEF}{defs_bg}</defs>'
        f'<g transform="translate({_fmt(shx)} {_fmt(shy)})">'
        f'{bg_svg}{shadow_svg}'
        f'<g filter="url(#crayon)">{"".join(back_fx)}</g>'
        f'{ch_data["svg"]}'
        f'<g filter="url(#crayon)">{bow_svg}{"".join(front_fx)}</g>'
        f'</g></svg>'
    )


# ---------------------------------------------------------------------------
# 11. MOVE 5: SUDARSHANA CHAKRA MOLTEN GROUND-CARVE & BOOMERANG RETURN
# ---------------------------------------------------------------------------


def _bezier_quad(p0: Tuple[float, float], p1: Tuple[float, float], p2: Tuple[float, float], t: float) -> Tuple[float, float]:
    mt = 1.0 - t
    return (
        mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0],
        mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1],
    )


def chakra_ground_carve_frame(
    canon: str = "vishnu",
    phase: float = 0.6,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_BG,
    halo: bool = False,
    uid: Optional[str] = None,
) -> str:
    """Vishnu / Krishna launches the spinning Sudarshana Chakra, carving a glowing molten
    furrow with scorched earth berms, heat-fractures, flying clods, and spark fountains
    before arcing smoothly back onto his raised index finger.
    """
    u = _clamp01(_safe_float(phase, 0.6))
    vn = _norm_view(view)
    if vn == "birdseye":
        return birdseye_shockwave_crater_frame(
            impact_style="chakra_ground_carve", canon=canon, phase=u,
            width=width, height=height, bg=bg, halo=halo, uid=uid,
        )
    w = max(320, int(width))
    h = max(240, int(height))
    sc = min(w / 1280.0, h / 720.0)
    u_id = _clean_uid(uid, "chakra_carve")

    gy = h * 0.825
    char_sc = 0.312 * sc if vn != "front" else 0.322 * sc
    cx = w * (0.24 if vn == "side" else (0.27 if vn == "three_quarter" else 0.50))
    base_y = gy - (1898.0 - 745.0) * char_sc

    # Sovereign poised gesture: subtle forward lean during launch/carve, calm upright catch
    lean_deg = (3.5 * math.sin(_clamp01(u / 0.72) * math.pi) if vn != "front" else 0.0)
    if vn == "side":
        prim_pose = (68.0, 144.0, "point")
        off_pose = (24.0, 82.0, "open")
    elif vn == "three_quarter":
        prim_pose = (66.0, 146.0, "point")
        off_pose = (38.0, 96.0, "open")
    else:
        prim_pose = (62.0, 148.0, "point")
        off_pose = (44.0, 118.0, "open")

    ch_data = _build_synced_character(
        canon, "vishnu", view=vn, cx=cx, base_y=base_y, scale=char_sc, uid=u_id,
        halo=halo, expression="stern" if u < 0.85 else "calm",
        prim_pose=prim_pose, off_pose=off_pose, leg_stride=16.0,
        ground_y=gy, lean_deg=lean_deg, squash_y=1.0,
    )
    tip_x, tip_y = ch_data["prim"]["tip"]
    finger_hover_x = tip_x
    finger_hover_y = max(72.0 * sc, tip_y - 18.0 * sc)

    if vn != "front":
        trench_x0 = w * 0.42
        trench_x1 = w * 0.88
        trench_y0 = gy + 18.0 * sc
        trench_y1 = gy + 34.0 * sc
    else:
        trench_x0 = w * 0.18
        trench_x1 = w * 0.82
        trench_y0 = gy + 52.0 * sc
        trench_y1 = gy + 52.0 * sc

    # 3-phase continuous trajectory: 0.00-0.22 dive, 0.22-0.66 molten ground carve, 0.66-1.00 boomerang return
    if u < 0.22:
        su = _ease_inout(u / 0.22)
        p_mid = (0.5 * (finger_hover_x + trench_x0) + 45.0 * sc, min(finger_hover_y, trench_y0) - 62.0 * sc)
        chk_x, chk_y = _bezier_quad((finger_hover_x, finger_hover_y), p_mid, (trench_x0, trench_y0 - 22.0 * sc), su)
        carve_prog = 0.0
        return_u = 0.0
        chk_r = _lerp(34.0, 48.0, su) * sc
        tilt_y = _lerp(0.88, 0.50, su)
    elif u < 0.66:
        su = _ease_inout((u - 0.22) / 0.44)
        chk_x = _lerp(trench_x0, trench_x1, su)
        chk_y = _lerp(trench_y0, trench_y1, su) - 20.0 * sc + math.sin(su * math.pi) * (-6.0 * sc)
        carve_prog = su
        return_u = 0.0
        chk_r = (50.0 if vn != "front" else 54.0) * sc
        tilt_y = 0.46 if vn != "front" else 0.54
    else:
        su = _ease_inout((u - 0.66) / 0.34)
        ctrl = (w * (0.68 if vn != "front" else 0.78), h * 0.14)
        chk_x, chk_y = _bezier_quad((trench_x1, trench_y1 - 22.0 * sc), ctrl, (finger_hover_x, finger_hover_y), su)
        carve_prog = 1.0
        return_u = su
        chk_r = _lerp(48.0, 34.0, su) * sc
        tilt_y = _lerp(0.55, 0.88, su)

    defs_bg, bg_svg = _battlefield_backdrop_svg(
        w, h, bg, u_id, gy, focus_x=chk_x, focus_y=chk_y,
        glow_color=GOLD_LIGHT, glow_strength=0.68,
    )

    back_fx: List[str] = []
    front_fx: List[str] = []

    # Glowing Molten Furrow with scorched terraced berms, branching heat cracks & flying clods
    if carve_prog > 0.01:
        cur_end_x = _lerp(trench_x0, trench_x1, carve_prog)
        cur_end_y = _lerp(trench_y0, trench_y1, carve_prog)
        trench_pts: List[Tuple[float, float]] = []
        n_t = 12
        for i in range(n_t):
            tf = i / float(n_t - 1)
            tx = _lerp(trench_x0, cur_end_x, tf)
            ty = _lerp(trench_y0, cur_end_y, tf) + math.sin(tf * math.pi) * (10.0 * sc if vn == "front" else 0.0)
            trench_pts.append((tx, ty))
        t_path = _smooth_open_path(trench_pts)

        # Raised scorched sandstone/terracotta berms flanking both sides of the molten furrow
        upper_berm = [(x, max(gy + 1.0 * sc, y - 14.0 * sc)) for (x, y) in trench_pts]
        lower_berm = [(x, min(h - 6.0 * sc, y + 14.0 * sc)) for (x, y) in trench_pts]
        front_fx.append(
            f'<path d="{_smooth_open_path(upper_berm)}" fill="none" stroke="{TERRACOTTA}" '
            f'stroke-width="{_fmt(12.0 * sc)}" stroke-linecap="round" opacity="0.72"/>'
        )
        front_fx.append(
            f'<path d="{_smooth_open_path(lower_berm)}" fill="none" stroke="{CRATER_UMBER}" '
            f'stroke-width="{_fmt(11.0 * sc)}" stroke-linecap="round" opacity="0.78"/>'
        )
        # Deep jagged molten furrow pit + glowing vermilion/amber/gold core
        front_fx.append(
            f'<path d="{t_path}" fill="none" stroke="{CRATER_PIT}" stroke-width="{_fmt(30.0 * sc)}" stroke-linecap="round"/>'
        )
        front_fx.append(
            f'<path d="{t_path}" fill="none" stroke="{VERMILION}" stroke-width="{_fmt(18.0 * sc)}" stroke-linecap="round" opacity="0.92"/>'
        )
        front_fx.append(
            f'<path d="{t_path}" fill="none" stroke="{MAGMA_GLOW}" stroke-width="{_fmt(11.0 * sc)}" stroke-linecap="round"/>'
        )
        front_fx.append(
            f'<path d="{t_path}" fill="none" stroke="{GOLD_CORE}" stroke-width="{_fmt(4.0 * sc)}" stroke-linecap="round"/>'
        )
        # Branching heat-cracks radiating off the molten furrow
        for k in range(5):
            idx = min(len(trench_pts) - 1, 2 + k * 2)
            bx0, by0 = trench_pts[idx]
            sgn = -1.0 if k % 2 == 0 else 1.0
            bx1 = bx0 + sgn * (28.0 + 18.0 * _hash01(k, 41)) * sc
            by1 = _clamp(by0 + sgn * 18.0 * sc, gy + 4.0 * sc, h - 8.0 * sc)
            front_fx.append(
                _jagged_fissure_svg(
                    [(bx0, by0), (0.5 * (bx0 + bx1), 0.5 * (by0 + by1) + 4.0 * sc), (bx1, by1)],
                    sc, base_w=4.5, rim_color=SANDSTONE, vein_outer=VERMILION, vein_core=GOLD_LIGHT,
                    glow_op=0.88, branch_seed=81 + k, gy_min=gy + 2.0 * sc, h_max=float(h),
                )
            )
        # Volumetric ochre dust wake & airborne charred rock clods
        front_fx.append(
            _volumetric_dust_billow_svg(
                cur_end_x - 36.0 * sc, cur_end_y - 14.0 * sc, 52.0 * sc * (0.65 + 0.35 * carve_prog),
                base_col=OCHRE_DUST, shade_col=CLAY_DARK, rim_col=DUST_PEACH,
                op=0.78 * (1.0 - 0.32 * return_u), seed=89,
            )
        )
        front_fx.append(
            _airborne_rock_slabs_svg(
                cur_end_x, cur_end_y, 0.32 + 0.55 * carve_prog, sc,
                gy=gy, h=h, count=7, spread_vx=215.0, launch_vy=265.0, gravity=480.0,
                seed=83, pebble_count=12, forward_bias=-0.45,
            )
        )
        front_fx.append(
            _ember_particles_svg(
                0.5 * (trench_x0 + cur_end_x), trench_y0,
                max(65.0 * sc, abs(cur_end_x - trench_x0) * 0.52),
                215.0 * sc, 0.35 + 0.55 * carve_prog, sc, count=24, seed=83,
            )
        )

    # Luminous golden-saffron motion ribbon trail behind Chakra
    trail_pts: List[Tuple[float, float]] = []
    n_trail = 16
    for i in range(n_trail):
        tu = _clamp01(u - (1.0 - i / float(n_trail - 1)) * 0.26)
        if tu < 0.22:
            su_t = _ease_inout(tu / 0.22)
            pm = (0.5 * (finger_hover_x + trench_x0) + 45.0 * sc, min(finger_hover_y, trench_y0) - 62.0 * sc)
            pt = _bezier_quad((finger_hover_x, finger_hover_y), pm, (trench_x0, trench_y0 - 22.0 * sc), su_t)
        elif tu < 0.66:
            su_t = _ease_inout((tu - 0.22) / 0.44)
            pt = (_lerp(trench_x0, trench_x1, su_t), _lerp(trench_y0, trench_y1, su_t) - 20.0 * sc)
        else:
            su_t = _ease_inout((tu - 0.66) / 0.34)
            ctrl = (w * (0.68 if vn != "front" else 0.78), h * 0.14)
            pt = _bezier_quad((trench_x1, trench_y1 - 22.0 * sc), ctrl, (finger_hover_x, finger_hover_y), su_t)
        trail_pts.append(pt)
    if len(trail_pts) >= 2:
        rib_outer = _tapered_ribbon_path(trail_pts, max_half_w=22.0 * sc)
        rib_inner = _tapered_ribbon_path(trail_pts[3:], max_half_w=9.5 * sc)
        front_fx.append(f'<path d="{rib_outer}" fill="{EMBER_ORANGE}" opacity="0.48" stroke="none"/>')
        front_fx.append(f'<path d="{rib_inner}" fill="{GOLD_LIGHT}" opacity="0.86" stroke="none"/>')

    # Rooster-tail molten spark fountain at active carving contact point
    if 0.22 <= u <= 0.68:
        for k in range(9):
            ka = math.radians(-162.0 + k * 13.0)
            slen = (56.0 + 54.0 * _hash01(k, 91)) * sc
            front_fx.append(
                f'<line x1="{_fmt(chk_x)}" y1="{_fmt(chk_y + 14 * sc)}" '
                f'x2="{_fmt(chk_x + math.cos(ka) * slen)}" y2="{_fmt(chk_y + 14 * sc + math.sin(ka) * slen)}" '
                f'stroke="{GOLD_CORE if k % 2 == 0 else VERMILION}" stroke-width="{_fmt(3.6 * sc)}" stroke-linecap="round"/>'
            )

    chakra_svg = _sudarshana_chakra_svg(
        chk_x, chk_y, radius=chk_r, rot_deg=u * 1440.0, sc=sc, tilt_y=tilt_y, glow=0.96,
    )
    front_fx.append(chakra_svg)

    if return_u >= 0.78:
        catch_op = _clamp01((return_u - 0.78) / 0.22)
        front_fx.append(_star4_svg(finger_hover_x, finger_hover_y, 72.0 * sc * catch_op, color=GOLD_CORE, op=0.92 * catch_op))
        front_fx.append(
            f'<circle cx="{_fmt(finger_hover_x)}" cy="{_fmt(finger_hover_y)}" r="{_fmt(54 * sc * catch_op)}" '
            f'fill="none" stroke="{GOLD_LIGHT}" stroke-width="{_fmt(3.6 * sc)}" opacity="{0.78 * catch_op:.3f}"/>'
        )

    shadow_svg = (
        f'<ellipse cx="{_fmt(cx)}" cy="{_fmt(gy + 4 * sc)}" rx="{_fmt(84 * sc)}" ry="{_fmt(13 * sc)}" '
        f'fill="{INK_WARM}" opacity="0.28"/>'
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f'<defs>{_CRAYON_FILTER_DEF}{defs_bg}</defs>'
        f'{bg_svg}{shadow_svg}'
        f'<g filter="url(#crayon)">{"".join(back_fx)}</g>'
        f'{ch_data["svg"]}'
        f'<g filter="url(#crayon)">{"".join(front_fx)}</g>'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# 11B. BIRD'S-EYE / TOP-DOWN OVERHEAD CRATER SHOCKWAVES, BLAST RINGS & FISSURES
# ---------------------------------------------------------------------------


def _norm_birdseye_style(style: Optional[str]) -> str:
    raw = str(style or "shiva_tandava_stomp").strip().lower().replace("-", "_").replace(" ", "_")
    if "vajra" in raw or "thunder" in raw or "indra" in raw:
        return "vajra_thunder_crater"
    if "brahmastra" in raw or "arrow" in raw or "dharma" in raw or "kodanda" in raw or "astra" in raw:
        return "brahmastra_blast"
    if "chakra" in raw or "sudarshana" in raw or "carve" in raw:
        return "chakra_ground_carve"
    if "blade" in raw or "cleave" in raw or "khadga" in raw or "parashu" in raw:
        return "blade_ground_cleave"
    return "shiva_tandava_stomp"


def _birdseye_terrain_backdrop_svg(
    w: int,
    h: int,
    bg: str,
    uid: str,
    cx: float,
    cy: float,
    *,
    glow_color: str = GOLD_LIGHT,
    glow_strength: float = 0.72,
    stormy: bool = False,
    phase_u: float = 0.6,
) -> Tuple[str, str]:
    """True top-down / nadir warm-crayon battlefield earth terrain seen from high above."""
    sc = min(w / 1280.0, h / 720.0)
    bg_c = _safe_bg(bg, PARCHMENT_BG)
    gid_earth = f"{uid}_be_earth"
    gid_heat = f"{uid}_be_heat"
    gid_vig = f"{uid}_be_vig"

    base_inner = PARCHMENT_AGED if not stormy else SANDSTONE
    base_mid = SANDSTONE if not stormy else CLAY_MID
    base_outer = CLAY_MID if not stormy else CLAY_DARK

    defs = (
        f'<radialGradient id="{gid_earth}" cx="50%" cy="50%" r="74%">'
        f'<stop offset="0%" stop-color="{base_inner}"/>'
        f'<stop offset="56%" stop-color="{base_mid}"/>'
        f'<stop offset="100%" stop-color="{base_outer}"/>'
        f'</radialGradient>'
        f'<radialGradient id="{gid_heat}" cx="{_fmt(cx / max(1, w) * 100)}%" '
        f'cy="{_fmt(cy / max(1, h) * 100)}%" r="54%">'
        f'<stop offset="0%" stop-color="{glow_color}" stop-opacity="{0.52 * glow_strength:.3f}"/>'
        f'<stop offset="42%" stop-color="{GOLD_SAFFRON}" stop-opacity="{0.22 * glow_strength:.3f}"/>'
        f'<stop offset="100%" stop-color="{bg_c}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{gid_vig}" cx="50%" cy="50%" r="72%">'
        f'<stop offset="60%" stop-color="{INK_WARM}" stop-opacity="0"/>'
        f'<stop offset="100%" stop-color="{INK_WARM}" stop-opacity="0.34"/>'
        f'</radialGradient>'
    )

    parts: List[str] = [
        f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{gid_earth})"/>',
    ]

    # Topographic battlefield contour mesas & dry sandstone terraces (seen from straight above)
    contour_specs = [
        (0.14, 0.22, 168, 96, -18, PARCHMENT_EDGE, 0.34),
        (0.86, 0.20, 182, 104, 22, PARCHMENT_EDGE, 0.32),
        (0.16, 0.80, 195, 108, 14, CLAY_DARK, 0.22),
        (0.84, 0.82, 174, 98, -20, CLAY_DARK, 0.24),
        (0.50, 0.50, 420, 290, 0, PARCHMENT_EDGE, 0.16),
    ]
    for fx, fy, rx, ry, rot, col, op in contour_specs:
        parts.append(
            f'<ellipse cx="{_fmt(w * fx)}" cy="{_fmt(h * fy)}" rx="{_fmt(rx * sc)}" ry="{_fmt(ry * sc)}" '
            f'transform="rotate({_fmt(rot)} {_fmt(w * fx)} {_fmt(h * fy)})" '
            f'fill="{col}" stroke="{INK_EARTH}" stroke-width="{_fmt(1.4 * sc)}" opacity="{op:.3f}"/>'
        )

    # Scattered top-down battlefield boulders & scrub dots with consistent directional drop shadows
    for k in range(22):
        h1 = _hash01(k, 101)
        h2 = _hash01(k, 107)
        h3 = _hash01(k, 113)
        px = _clamp(w * (0.05 + 0.90 * h1), 24.0 * sc, w - 24.0 * sc)
        py = _clamp(h * (0.06 + 0.88 * h2), 24.0 * sc, h - 24.0 * sc)
        # Keep immediate crater center clear
        if math.hypot(px - cx, py - cy) < 165.0 * sc:
            continue
        r = (5.0 + 9.0 * h3) * sc
        parts.append(
            f'<ellipse cx="{_fmt(px + 4.0 * sc)}" cy="{_fmt(py + 4.5 * sc)}" '
            f'rx="{_fmt(r * 1.05)}" ry="{_fmt(r * 0.82)}" fill="{INK_WARM}" opacity="0.22" stroke="none"/>'
        )
        col = TERRACOTTA_LIGHT if k % 3 == 0 else (SANDSTONE if k % 3 == 1 else CLAY_DARK)
        parts.append(
            f'<circle cx="{_fmt(px)}" cy="{_fmt(py)}" r="{_fmt(r)}" '
            f'fill="{col}" stroke="{INK_EARTH}" stroke-width="{_fmt(1.3 * sc)}" opacity="0.68"/>'
        )

    # Radial warm impact heat-glow & subtle speed-lines radiating from epicenter
    parts.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{gid_heat})"/>')
    n_rays = 24
    max_r = math.hypot(w, h) * 0.62
    for i in range(n_rays):
        ang = (2.0 * math.pi * i) / n_rays + 0.04 * _hash01(i, 131)
        r0 = (130.0 + 55.0 * _hash01(i, 137)) * sc
        r1 = min(max_r, r0 + (180.0 + 210.0 * _hash01(i, 139)) * sc * (0.65 + 0.35 * phase_u))
        x0 = _clamp(cx + math.cos(ang) * r0, 12.0 * sc, w - 12.0 * sc)
        y0 = _clamp(cy + math.sin(ang) * r0, 12.0 * sc, h - 12.0 * sc)
        x1 = _clamp(cx + math.cos(ang) * r1, 12.0 * sc, w - 12.0 * sc)
        y1 = _clamp(cy + math.sin(ang) * r1, 12.0 * sc, h - 12.0 * sc)
        parts.append(
            f'<line x1="{_fmt(x0)}" y1="{_fmt(y0)}" x2="{_fmt(x1)}" y2="{_fmt(y1)}" '
            f'stroke="{GOLD_LIGHT if i % 2 == 0 else IVORY_WARM}" '
            f'stroke-width="{_fmt((2.2 + 2.0 * _hash01(i, 149)) * sc)}" '
            f'stroke-linecap="round" opacity="{0.18 * glow_strength:.3f}"/>'
        )

    parts.append(f'<rect x="0" y="0" width="{w}" height="{h}" fill="url(#{gid_vig})" pointer-events="none"/>')
    return defs, "".join(parts)


def _birdseye_radial_fissures_svg(
    cx: float,
    cy: float,
    crater_r: float,
    max_reach: float,
    sc: float,
    *,
    w: int,
    h: int,
    energy_u: float = 1.0,
    n_fissures: int = 12,
    rim_color: str = SANDSTONE,
    vein_outer: str = VERMILION,
    vein_core: str = GOLD_LIGHT,
    seed: int = 29,
) -> str:
    """360-degree jagged radial subterranean glowing fissures spiderwebbing from the overhead crater."""
    if energy_u <= 0.02 or max_reach <= 4.0:
        return ""
    margin = 16.0 * sc
    parts: List[str] = ["<g>"]
    for k in range(n_fissures):
        ang = (2.0 * math.pi * k) / float(n_fissures) + (_hash01(k, seed) - 0.5) * 0.26
        ca, sa = math.cos(ang), math.sin(ang)
        perp_x, perp_y = -sa, ca
        reach = max_reach * (0.68 + 0.42 * _hash01(k, seed + 7)) * energy_u
        pts: List[Tuple[float, float]] = []
        n_steps = 6
        for st in range(n_steps):
            tf = st / float(n_steps - 1)
            rad = crater_r * 0.62 + reach * tf
            lat = 0.0 if st == 0 else (_hash01(k * 11 + st, seed + 17) - 0.5) * 34.0 * sc * (0.4 + 0.8 * tf)
            px = _clamp(cx + ca * rad + perp_x * lat, margin, w - margin)
            py = _clamp(cy + sa * rad + perp_y * lat, margin, h - margin)
            pts.append((px, py))

        # Sunlit upheaved sandstone fissure rim
        rim_poly = _tapered_crack_poly(pts, start_hw=12.5 * sc, end_hw=1.8 * sc)
        parts.append(f'<path d="{rim_poly}" fill="{rim_color}" opacity="{0.70 * energy_u:.3f}" stroke="none"/>')

        # Deep dark jagged subterranean fault chasm
        pit_poly = _tapered_crack_poly(pts, start_hw=8.2 * sc, end_hw=0.9 * sc)
        parts.append(
            f'<path d="{pit_poly}" fill="{CRATER_PIT}" stroke="{INK_WARM}" '
            f'stroke-width="{_fmt(1.7 * sc)}" stroke-linejoin="round"/>'
        )

        # Glowing molten vermilion + amber + incandescent gold core vein
        vein_d = "M" + " L".join(f"{_fmt(x)} {_fmt(y)}" for x, y in pts)
        parts.append(
            f'<path d="{vein_d}" fill="none" stroke="{vein_outer}" stroke-width="{_fmt(6.2 * sc)}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="{0.82 * energy_u:.3f}"/>'
        )
        parts.append(
            f'<path d="{vein_d}" fill="none" stroke="{vein_core}" stroke-width="{_fmt(2.9 * sc)}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="{0.94 * energy_u:.3f}"/>'
        )
        parts.append(
            f'<path d="{vein_d}" fill="none" stroke="{GOLD_CORE}" stroke-width="{_fmt(1.3 * sc)}" '
            f'stroke-linecap="round" stroke-linejoin="round" opacity="{0.86 * energy_u:.3f}"/>'
        )

        # Secondary forked tributary branches off mid-segments
        for b_i, idx in enumerate((2, 3)):
            bx0, by0 = pts[idx]
            b_ang = ang + (0.56 if (k + b_i) % 2 == 0 else -0.58)
            blen = (34.0 + 44.0 * _hash01(k * 5 + b_i, seed + 31)) * sc * energy_u
            bx1 = _clamp(bx0 + math.cos(b_ang) * blen * 0.52, margin, w - margin)
            by1 = _clamp(by0 + math.sin(b_ang) * blen * 0.52, margin, h - margin)
            bx2 = _clamp(bx0 + math.cos(b_ang + 0.22) * blen, margin, w - margin)
            by2 = _clamp(by0 + math.sin(b_ang + 0.22) * blen, margin, h - margin)
            b_poly = _tapered_crack_poly([(bx0, by0), (bx1, by1), (bx2, by2)], start_hw=4.2 * sc, end_hw=0.6 * sc)
            parts.append(f'<path d="{b_poly}" fill="{CRATER_PIT}" stroke="{INK_WARM}" stroke-width="{_fmt(1.1 * sc)}"/>')
            parts.append(
                f'<path d="M{_fmt(bx0)} {_fmt(by0)} L{_fmt(bx1)} {_fmt(by1)} L{_fmt(bx2)} {_fmt(by2)}" '
                f'fill="none" stroke="{vein_core}" stroke-width="{_fmt(1.7 * sc)}" stroke-linecap="round" opacity="{0.82 * energy_u:.3f}"/>'
            )

    parts.append("</g>")
    return "".join(parts)


def _birdseye_crater_basin_svg(
    cx: float,
    cy: float,
    crater_r: float,
    sc: float,
    *,
    w: int,
    h: int,
    energy_u: float = 1.0,
    rim_color: str = SANDSTONE,
    vein_outer: str = VERMILION,
    vein_core: str = GOLD_LIGHT,
    seed: int = 23,
) -> str:
    """Terraced top-down circular crater basin with stepped cliff walls, radial striations,
    upheaved rim-rock wedges, and incandescent subterranean core."""
    if crater_r <= 4.0 or energy_u <= 0.02:
        return ""
    margin = 14.0 * sc
    parts: List[str] = ["<g>"]
    n_rim = 28

    def _ring_pts(rad_mul: float, jit_amp: float, s_off: int) -> List[Tuple[float, float]]:
        out: List[Tuple[float, float]] = []
        for i in range(n_rim):
            ang = (2.0 * math.pi * i) / n_rim
            j = 1.0 - jit_amp * 0.5 + jit_amp * _hash01(i, seed + s_off)
            px = _clamp(cx + math.cos(ang) * crater_r * rad_mul * j, margin, w - margin)
            py = _clamp(cy + math.sin(ang) * crater_r * rad_mul * j, margin, h - margin)
            out.append((px, py))
        return out

    def _poly_d(ps: Sequence[Tuple[float, float]]) -> str:
        return "M" + " L".join(f"{_fmt(x)} {_fmt(y)}" for x, y in ps) + " Z"

    outer_pts = _ring_pts(1.24, 0.20, 0)
    terrace1_pts = _ring_pts(0.96, 0.18, 7)
    terrace2_pts = _ring_pts(0.72, 0.16, 13)
    pit_pts = _ring_pts(0.48, 0.18, 19)

    # Soft directional ground shadow offset bottom-right
    parts.append(
        f'<circle cx="{_fmt(cx + 8.0 * sc)}" cy="{_fmt(cy + 8.0 * sc)}" r="{_fmt(crater_r * 1.28)}" '
        f'fill="{INK_WARM}" opacity="0.24" stroke="none"/>'
    )
    # Outer upheaved berm lip
    parts.append(
        f'<path d="{_poly_d(outer_pts)}" fill="{CLAY_DARK}" stroke="{INK_WARM}" '
        f'stroke-width="{_fmt(2.8 * sc)}" stroke-linejoin="round"/>'
    )
    # Sunlit top-left berm rim highlight
    lit_arc = outer_pts[n_rim // 2 : n_rim - 1]
    if len(lit_arc) >= 3:
        parts.append(
            f'<path d="{_smooth_open_path(lit_arc)}" fill="none" stroke="{rim_color}" '
            f'stroke-width="{_fmt(5.0 * sc)}" stroke-linecap="round" opacity="0.80"/>'
        )
    # Stepped Terrace 1 (terracotta-earth upper cliff)
    parts.append(
        f'<path d="{_poly_d(terrace1_pts)}" fill="{EARTH_DEEP}" stroke="{INK_WARM}" '
        f'stroke-width="{_fmt(2.4 * sc)}" stroke-linejoin="round"/>'
    )
    # Stepped Terrace 2 (deep umber lower cliff)
    parts.append(
        f'<path d="{_poly_d(terrace2_pts)}" fill="{CRATER_UMBER}" stroke="{INK_WARM}" '
        f'stroke-width="{_fmt(2.2 * sc)}" stroke-linejoin="round"/>'
    )
    # Radial top-down cliff-wall depth striations connecting terraces into the abyss
    for i in range(0, n_rim, 2):
        p0, p1, p2 = terrace1_pts[i], terrace2_pts[i], pit_pts[i]
        parts.append(
            f'<line x1="{_fmt(p0[0])}" y1="{_fmt(p0[1])}" x2="{_fmt(p1[0])}" y2="{_fmt(p1[1])}" '
            f'stroke="{INK_WARM}" stroke-width="{_fmt(1.8 * sc)}" opacity="0.72"/>'
        )
        parts.append(
            f'<line x1="{_fmt(p1[0])}" y1="{_fmt(p1[1])}" x2="{_fmt(p2[0])}" y2="{_fmt(p2[1])}" '
            f'stroke="{INK_WARM}" stroke-width="{_fmt(1.5 * sc)}" opacity="0.64"/>'
        )
    # Deepest crater pit floor
    parts.append(
        f'<path d="{_poly_d(pit_pts)}" fill="{CRATER_PIT}" stroke="{INK_WARM}" '
        f'stroke-width="{_fmt(2.0 * sc)}" stroke-linejoin="round"/>'
    )

    # Pulsing subterranean molten core at crater floor
    op = _clamp01(energy_u)
    parts.append(
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(crater_r * 0.44)}" '
        f'fill="{vein_outer}" opacity="{0.74 * op:.3f}" stroke="none"/>'
    )
    parts.append(
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(crater_r * 0.30)}" '
        f'fill="{vein_core}" opacity="{0.88 * op:.3f}" stroke="none"/>'
    )
    parts.append(
        f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(crater_r * 0.16)}" '
        f'fill="{GOLD_CORE}" opacity="{0.96 * op:.3f}" stroke="none"/>'
    )

    # Upheaved faceted rim-rock wedges arrayed radially around the top-down lip
    for k in range(12):
        ka = (2.0 * math.pi * k) / 12.0 + 0.20 * _hash01(k, seed + 41)
        wx = _clamp(cx + math.cos(ka) * crater_r * 1.08, margin, w - margin)
        wy = _clamp(cy + math.sin(ka) * crater_r * 1.08, margin, h - margin)
        ww = (12.0 + 11.0 * _hash01(k, seed + 47)) * sc
        wh = (9.0 + 9.0 * _hash01(k, seed + 53)) * sc
        rot = math.degrees(ka) + 90.0
        parts.append(
            f'<g transform="translate({_fmt(wx)} {_fmt(wy)}) rotate({_fmt(rot)})">'
            f'<polygon points="{_fmt(-ww)},{_fmt(wh * 0.45)} {_fmt(-ww * 0.3)},{_fmt(-wh * 0.9)} '
            f'{_fmt(ww * 0.85)},{_fmt(-wh * 0.35)} {_fmt(ww * 0.65)},{_fmt(wh * 0.6)}" '
            f'fill="{TERRACOTTA_LIGHT if k % 2 == 0 else SANDSTONE}" stroke="{INK_WARM}" stroke-width="{_fmt(1.7 * sc)}"/>'
            f'<polygon points="{_fmt(-ww * 0.3)},{_fmt(-wh * 0.9)} {_fmt(ww * 0.85)},{_fmt(-wh * 0.35)} '
            f'{_fmt(ww * 0.65)},{_fmt(wh * 0.6)} 0,{_fmt(wh * 0.1)}" '
            f'fill="{CRATER_UMBER}" opacity="0.52" stroke="none"/>'
            f'</g>'
        )

    parts.append("</g>")
    return "".join(parts)


def _birdseye_shockwave_donuts_svg(
    cx: float,
    cy: float,
    u: float,
    sc: float,
    *,
    w: int,
    h: int,
    style: str = "shiva_tandava_stomp",
    seed: int = 37,
) -> str:
    """Concentric expanding warm-gold/vermilion shockwave donuts & style-specific overhead seals."""
    if u <= 0.02:
        return ""
    max_r = min(w, h) * 0.425
    parts: List[str] = ["<g>"]

    # 3 staggered expanding warm-gold / vermilion shockwave donuts
    donut_specs = [
        (0.00, 1.00, VERMILION, FLAME_ORANGE, GOLD_LIGHT, 20.0, 0.88),
        (0.16, 0.84, GOLD_SAFFRON, GOLD_LIGHT, GOLD_CORE, 14.5, 0.84),
        (0.32, 0.66, EMBER_ORANGE, GOLD_SAFFRON, GOLD_CORE, 10.5, 0.78),
    ]
    for delay, r_mul, outer_c, mid_c, inner_c, base_sw, base_op in donut_specs:
        ru = _clamp01((u - delay) / max(0.01, 1.0 - delay))
        if ru <= 0.02:
            continue
        rad = _clamp((52.0 * sc) + (max_r * r_mul - 52.0 * sc) * _ease_out(ru), 24.0 * sc, max_r)
        op = base_op * (1.0 - 0.42 * ru)
        sw = max(3.0 * sc, base_sw * sc * (1.0 - 0.35 * ru))

        # Soft outer energy halo donut
        parts.append(
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(rad)}" '
            f'fill="none" stroke="{outer_c}" stroke-width="{_fmt(sw * 1.95)}" opacity="{op * 0.36:.3f}"/>'
        )
        # Warm ink contour framing the shockwave wall
        parts.append(
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(rad + sw * 0.55)}" '
            f'fill="none" stroke="{INK_WARM}" stroke-width="{_fmt(2.2 * sc)}" '
            f'stroke-dasharray="{_fmt(36 * sc)} {_fmt(12 * sc)} {_fmt(14 * sc)} {_fmt(10 * sc)}" opacity="{op * 0.56:.3f}"/>'
        )
        # Main blazing vermilion/saffron donut band
        parts.append(
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(rad)}" '
            f'fill="none" stroke="{mid_c}" stroke-width="{_fmt(sw)}" opacity="{op * 0.90:.3f}"/>'
        )
        # Incandescent inner golden shock-crest
        parts.append(
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(max(8.0 * sc, rad - sw * 0.24))}" '
            f'fill="none" stroke="{inner_c}" stroke-width="{_fmt(sw * 0.38)}" opacity="{op * 0.96:.3f}"/>'
        )

    # Style-specific overhead mythological centerpiece
    eu = _ease_out(min(1.0, u * 1.25))
    if style == "shiva_tandava_stomp":
        # Damaru-crescent scalloped sacred resonance ring + top-down planted Trishula crown
        r_dam = min(max_r * 0.72, (74.0 + 175.0 * eu) * sc)
        parts.append(
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(r_dam)}" '
            f'fill="none" stroke="{VERMILION}" stroke-width="{_fmt(4.6 * sc)}" '
            f'stroke-dasharray="{_fmt(22 * sc)} {_fmt(12 * sc)}" opacity="{0.86 * eu:.3f}"/>'
        )
        for k in range(8):
            ang = math.radians(k * 45.0 + u * 55.0)
            px = cx + math.cos(ang) * r_dam
            py = cy + math.sin(ang) * r_dam
            rot = math.degrees(ang) + 90.0
            cr_s = 13.0 * sc
            parts.append(
                f'<path d="M{_fmt(-cr_s)} 0 Q0 {_fmt(-cr_s * 0.95)} {_fmt(cr_s)} 0 '
                f'Q0 {_fmt(-cr_s * 0.35)} {_fmt(-cr_s)} 0 Z" '
                f'transform="translate({_fmt(px)} {_fmt(py)}) rotate({_fmt(rot)})" '
                f'fill="{GOLD_CORE}" stroke="{INK_WARM}" stroke-width="{_fmt(1.3 * sc)}" opacity="{0.92 * eu:.3f}"/>'
            )
        # Top-down planted Trishula finial gleaming at epicenter
        t_s = 26.0 * sc
        parts.append(
            f'<g transform="translate({_fmt(cx)} {_fmt(cy)}) rotate({_fmt(-18.0 + u * 12.0)})">'
            f'<circle cx="0" cy="0" r="{_fmt(t_s * 0.42)}" fill="{GOLD_SAFFRON}" stroke="{INK_WARM}" stroke-width="{_fmt(2.0 * sc)}"/>'
            f'<path d="M{_fmt(-t_s * 1.15)} {_fmt(-t_s * 0.35)} Q{_fmt(-t_s * 0.85)} {_fmt(t_s * 0.55)} 0 {_fmt(t_s * 0.35)} '
            f'Q{_fmt(t_s * 0.85)} {_fmt(t_s * 0.55)} {_fmt(t_s * 1.15)} {_fmt(-t_s * 0.35)}" '
            f'fill="none" stroke="{GOLD_CORE}" stroke-width="{_fmt(5.5 * sc)}" stroke-linecap="round"/>'
            f'<line x1="0" y1="{_fmt(-t_s * 1.15)}" x2="0" y2="{_fmt(t_s * 0.85)}" '
            f'stroke="{GOLD_CORE}" stroke-width="{_fmt(5.2 * sc)}" stroke-linecap="round"/>'
            f'</g>'
        )

    elif style == "brahmastra_blast":
        # Concentric rotating 8- & 16-spoked solar-gold Astra Dharma-Mandala blast rings
        r1 = min(max_r * 0.82, (82.0 + 205.0 * eu) * sc)
        r2 = r1 * 0.64
        parts.append(_dharma_mandala_ring_svg(cx, cy, r1, r1, u * 72.0, sc, 0.94 * eu, lotus_petals=True))
        parts.append(_dharma_mandala_ring_svg(cx, cy, r2, r2, -u * 108.0, sc, 0.88 * eu, lotus_petals=False))
        # Incandescent overhead Brahmastra solar dome flash
        parts.append(
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(r2 * 0.52)}" '
            f'fill="{GOLD_SAFFRON}" opacity="{0.42 * eu:.3f}" stroke="none"/>'
        )
        parts.append(
            f'<circle cx="{_fmt(cx)}" cy="{_fmt(cy)}" r="{_fmt(r2 * 0.30)}" '
            f'fill="{GOLD_CORE}" opacity="{0.86 * eu:.3f}" stroke="{INK_EARTH}" stroke-width="{_fmt(1.6 * sc)}"/>'
        )
        parts.append(_star4_svg(cx, cy, 78.0 * sc * (0.7 + 0.4 * eu), color=CREAM_SOFT, op=0.92 * eu))

    elif style == "vajra_thunder_crater":
        # Radial forked warm-amber lightning bolts crackling outward across the overhead crater!
        for k in range(6):
            ang = (2.0 * math.pi * k) / 6.0 + 0.35 * _hash01(k, seed + 11) + u * 0.35
            reach = min(max_r * 0.92, (125.0 + 185.0 * eu) * sc)
            tx = _clamp(cx + math.cos(ang) * reach, 24.0 * sc, w - 24.0 * sc)
            ty = _clamp(cy + math.sin(ang) * reach, 24.0 * sc, h - 24.0 * sc)
            parts.append(
                _lightning_bolt_svg(
                    cx, cy, tx, ty, sc * 0.72,
                    seed=seed + k * 13, progress=min(1.0, eu * 1.15), branches=2, thick_scale=0.72,
                )
            )
        # Blazing golden Vajra core flash at ground zero
        parts.append(_star4_svg(cx, cy, 94.0 * sc * (0.65 + 0.45 * eu), color=GOLD_CORE, op=0.95))

    elif style == "chakra_ground_carve":
        # Dramatic overhead curved spiral molten carve trench + spinning top-down Sudarshana Chakra!
        carve_r = min(max_r * 0.68, 215.0 * sc)
        ang_start = -math.pi * 0.78
        ang_end = ang_start + math.pi * 1.52 * _clamp01(0.18 + 0.82 * u)
        trench_pts: List[Tuple[float, float]] = []
        n_arc = 22
        for i in range(n_arc):
            tf = i / float(n_arc - 1)
            a = _lerp(ang_start, ang_end, tf)
            rad = carve_r * (0.68 + 0.34 * tf)
            trench_pts.append((cx + math.cos(a) * rad, cy + math.sin(a) * rad))
        t_path = _smooth_open_path(trench_pts)
        # Scorched terracotta berms + deep molten channel
        parts.append(
            f'<path d="{t_path}" fill="none" stroke="{TERRACOTTA}" stroke-width="{_fmt(46.0 * sc)}" '
            f'stroke-linecap="round" opacity="0.72"/>'
        )
        parts.append(
            f'<path d="{t_path}" fill="none" stroke="{CRATER_PIT}" stroke-width="{_fmt(30.0 * sc)}" stroke-linecap="round"/>'
        )
        parts.append(
            f'<path d="{t_path}" fill="none" stroke="{VERMILION}" stroke-width="{_fmt(18.0 * sc)}" stroke-linecap="round" opacity="0.92"/>'
        )
        parts.append(
            f'<path d="{t_path}" fill="none" stroke="{MAGMA_GLOW}" stroke-width="{_fmt(10.5 * sc)}" stroke-linecap="round"/>'
        )
        parts.append(
            f'<path d="{t_path}" fill="none" stroke="{GOLD_CORE}" stroke-width="{_fmt(4.2 * sc)}" stroke-linecap="round"/>'
        )
        # Luminous golden motion ribbon along trailing arc
        if len(trench_pts) >= 4:
            rib_d = _tapered_ribbon_path(trench_pts[-10:], max_half_w=20.0 * sc)
            parts.append(f'<path d="{rib_d}" fill="{GOLD_LIGHT}" opacity="0.72" stroke="none"/>')
        # Spinning top-down Sudarshana Chakra at the leading carving tip (tilt_y=1.0 for true overhead!)
        hx, hy = trench_pts[-1]
        parts.append(
            _sudarshana_chakra_svg(hx, hy, radius=52.0 * sc, rot_deg=u * 1440.0, sc=sc, tilt_y=1.0, glow=0.98)
        )
        # Tangential molten spark rooster-tail
        tang_ang = ang_end - math.pi * 0.55
        for k in range(10):
            ka = tang_ang + (k - 4.5) * 0.14
            slen = (42.0 + 48.0 * _hash01(k, seed + 61)) * sc
            parts.append(
                f'<line x1="{_fmt(hx)}" y1="{_fmt(hy)}" '
                f'x2="{_fmt(_clamp(hx + math.cos(ka) * slen, 16.0 * sc, w - 16.0 * sc))}" '
                f'y2="{_fmt(_clamp(hy + math.sin(ka) * slen, 16.0 * sc, h - 16.0 * sc))}" '
                f'stroke="{GOLD_CORE if k % 2 == 0 else VERMILION}" stroke-width="{_fmt(3.4 * sc)}" stroke-linecap="round"/>'
            )

    elif style == "blade_ground_cleave":
        # Overhead earth-splitting crescent cleave furrow & blazing crescent energy arc
        cleave_len = min(w * 0.42, 460.0 * sc) * eu
        x0 = cx - cleave_len * 0.45
        y0 = cy + cleave_len * 0.18
        x1 = cx + cleave_len * 0.65
        y1 = cy - cleave_len * 0.24
        c_pts = [
            (_lerp(x0, x1, i / 7.0), _lerp(y0, y1, i / 7.0) + (_hash01(i, seed + 71) - 0.5) * 14.0 * sc)
            for i in range(8)
        ]
        c_poly = _tapered_crack_poly(c_pts, start_hw=24.0 * sc, end_hw=6.0 * sc)
        parts.append(f'<path d="{c_poly}" fill="{CRATER_PIT}" stroke="{INK_WARM}" stroke-width="{_fmt(2.8 * sc)}"/>')
        parts.append(
            f'<path d="{_smooth_open_path(c_pts)}" fill="none" stroke="{VERMILION}" stroke-width="{_fmt(14.0 * sc)}" stroke-linecap="round"/>'
        )
        parts.append(
            f'<path d="{_smooth_open_path(c_pts)}" fill="none" stroke="{GOLD_CORE}" stroke-width="{_fmt(5.5 * sc)}" stroke-linecap="round"/>'
        )
        # Sweeping top-down curved crescent wave at furrow head
        parts.append(
            f'<path d="M{_fmt(x1 - 72 * sc)} {_fmt(y1 - 92 * sc)} '
            f'Q{_fmt(x1 + 58 * sc)} {_fmt(y1 - 12 * sc)} {_fmt(x1 - 36 * sc)} {_fmt(y1 + 98 * sc)} '
            f'Q{_fmt(x1 + 14 * sc)} {_fmt(y1 - 4 * sc)} {_fmt(x1 - 72 * sc)} {_fmt(y1 - 92 * sc)} Z" '
            f'fill="{VERMILION}" stroke="{INK_WARM}" stroke-width="{_fmt(2.2 * sc)}" opacity="0.92"/>'
        )
        parts.append(
            f'<path d="M{_fmt(x1 - 48 * sc)} {_fmt(y1 - 68 * sc)} '
            f'Q{_fmt(x1 + 38 * sc)} {_fmt(y1 - 8 * sc)} {_fmt(x1 - 24 * sc)} {_fmt(y1 + 72 * sc)} '
            f'Q{_fmt(x1 + 10 * sc)} {_fmt(y1 - 4 * sc)} {_fmt(x1 - 48 * sc)} {_fmt(y1 - 68 * sc)} Z" '
            f'fill="{GOLD_CORE}" opacity="0.94" stroke="none"/>'
        )

    parts.append("</g>")
    return "".join(parts)


def _birdseye_circular_dust_ring_svg(
    cx: float,
    cy: float,
    ring_r: float,
    cloud_r: float,
    sc: float,
    *,
    w: int,
    h: int,
    base_col: str = OCHRE_DUST,
    shade_col: str = CLAY_MID,
    rim_col: str = IVORY_WARM,
    op: float = 0.84,
    count: int = 14,
    seed: int = 43,
) -> str:
    """Billowing 360-degree circular dust/ash torus rolling outward around the overhead crater."""
    if op <= 0.02 or ring_r <= 4.0 or cloud_r <= 2.0:
        return ""
    margin = 22.0 * sc
    parts: List[str] = [f'<g opacity="{_clamp01(op):.3f}">']
    for i in range(count):
        ang = (2.0 * math.pi * i) / float(count) + (_hash01(i, seed) - 0.5) * 0.22
        r_dist = ring_r * (0.90 + 0.22 * _hash01(i, seed + 5))
        px = _clamp(cx + math.cos(ang) * r_dist, margin, w - margin)
        py = _clamp(cy + math.sin(ang) * r_dist, margin, h - margin)
        cr = cloud_r * (0.76 + 0.44 * _hash01(i, seed + 11))
        # Outer shaded cloud underbelly facing away from epicenter
        ox = px + math.cos(ang) * cr * 0.22
        oy = py + math.sin(ang) * cr * 0.22
        parts.append(
            f'<circle cx="{_fmt(ox)}" cy="{_fmt(oy)}" r="{_fmt(cr * 0.96)}" '
            f'fill="{shade_col}" stroke="{INK_EARTH}" stroke-width="{_fmt(max(1.4, 2.0 * sc))}" opacity="0.82"/>'
        )
        # Main billowing cloud body
        parts.append(
            f'<circle cx="{_fmt(px)}" cy="{_fmt(py)}" r="{_fmt(cr * 0.84)}" '
            f'fill="{base_col}" stroke="{INK_EARTH}" stroke-width="{_fmt(max(1.3, 1.8 * sc))}" opacity="0.90"/>'
        )
        # Inner crater-lit sunlit crest facing toward epicenter
        ix = px - math.cos(ang) * cr * 0.26
        iy = py - math.sin(ang) * cr * 0.26
        parts.append(
            f'<circle cx="{_fmt(ix)}" cy="{_fmt(iy)}" r="{_fmt(cr * 0.48)}" '
            f'fill="{rim_col}" opacity="0.72" stroke="none"/>'
        )
        # Subtle anime swirl curl line inside billow
        sw_ang = ang + 1.15
        parts.append(
            f'<path d="M{_fmt(px - math.cos(sw_ang) * cr * 0.35)} {_fmt(py - math.sin(sw_ang) * cr * 0.35)} '
            f'Q{_fmt(px)} {_fmt(py - cr * 0.22)} {_fmt(px + math.cos(sw_ang) * cr * 0.35)} {_fmt(py + math.sin(sw_ang) * cr * 0.35)}" '
            f'fill="none" stroke="{INK_EARTH}" stroke-width="{_fmt(1.3 * sc)}" stroke-linecap="round" opacity="0.44"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _birdseye_yutapon_rock_slabs_svg(
    cx: float,
    cy: float,
    u: float,
    sc: float,
    *,
    w: int,
    h: int,
    count: int = 16,
    max_spread: float = 340.0,
    seed: int = 59,
    petal_mode: bool = False,
) -> str:
    """Outward-radiating Yutapon faceted angular rock slabs erupting 360 degrees toward the
    overhead camera — with perspective altitude zoom, offset ground drop shadows, radial speed
    streaks, and flying pebble/ember scatter."""
    if u <= 0.02:
        return ""
    margin = 20.0 * sc
    t = _clamp01(u)
    parts: List[str] = ["<g>"]
    slabs: List[Tuple[float, float, float, float, float, float, float, int]] = []

    # 1. Grounded cast drop shadows first
    for i in range(count):
        ang = (2.0 * math.pi * i) / float(count) + (_hash01(i, seed) - 0.5) * 0.32
        h1 = _hash01(i, seed + 7)
        h2 = _hash01(i, seed + 17)
        dist = (54.0 + max_spread * (0.42 + 0.62 * h1) * _ease_out(t)) * sc
        # Parabolic altitude z peaks mid-flight -> zooms slab larger toward overhead lens
        z_alt = math.sin(_clamp01(t * 1.08) * math.pi) * (0.45 + 0.65 * h2)
        px = _clamp(cx + math.cos(ang) * dist, margin, w - margin)
        py = _clamp(cy + math.sin(ang) * dist, margin, h - margin)
        base_sz = (11.0 + 14.0 * h2) * sc
        vis_sz = base_sz * (1.0 + 0.52 * z_alt)
        rot = math.degrees(ang) + t * (210.0 + 180.0 * h1) * (1.0 if i % 2 == 0 else -1.0)
        slabs.append((px, py, ang, z_alt, vis_sz, rot, dist, i))

        # Ground shadow sits closer to ground (offset along radial + light dir)
        sh_off = (6.0 + 26.0 * z_alt) * sc
        sh_x = _clamp(px + 0.55 * sh_off, margin, w - margin)
        sh_y = _clamp(py + 0.72 * sh_off, margin, h - margin)
        sh_r = base_sz * (0.95 - 0.28 * z_alt)
        parts.append(
            f'<ellipse cx="{_fmt(sh_x)}" cy="{_fmt(sh_y)}" rx="{_fmt(sh_r * 1.05)}" ry="{_fmt(sh_r * 0.76)}" '
            f'fill="{INK_WARM}" opacity="{_clamp(0.34 - 0.14 * z_alt, 0.12, 0.36):.3f}" stroke="none"/>'
        )

    # 2. Radial motion streaks + 3-plane Yutapon faceted angular rock cubes/slabs
    for px, py, ang, z_alt, sz, rot, dist, i in slabs:
        # Radial ballistic velocity streak pointing back toward epicenter
        trail_len = (24.0 + 36.0 * z_alt) * sc
        tx = _clamp(px - math.cos(ang) * trail_len, margin, w - margin)
        ty = _clamp(py - math.sin(ang) * trail_len, margin, h - margin)
        parts.append(
            f'<line x1="{_fmt(px)}" y1="{_fmt(py)}" x2="{_fmt(tx)}" y2="{_fmt(ty)}" '
            f'stroke="{DUST_PEACH}" stroke-width="{_fmt(max(1.8, sz * 0.22))}" '
            f'stroke-linecap="round" opacity="0.56"/>'
        )

        lit_col = SANDSTONE if i % 3 == 0 else (OCHRE_WARM if i % 3 == 1 else TERRACOTTA_LIGHT)
        mid_col = CLAY_DARK if i % 2 == 0 else TERRACOTTA
        shd_col = CRATER_UMBER
        p0 = (-sz * 1.04, -sz * 0.22)
        p1 = (-sz * 0.28, -sz * 0.90)
        p2 = (sz * 0.94, -sz * 0.46)
        p3 = (sz * 0.82, sz * 0.62)
        p4 = (-sz * 0.48, sz * 0.76)
        pc = (sz * 0.06, sz * 0.04)

        parts.append(
            f'<g transform="translate({_fmt(px)} {_fmt(py)}) rotate({_fmt(rot)})">'
            f'<polygon points="{_fmt(p0[0])},{_fmt(p0[1])} {_fmt(p1[0])},{_fmt(p1[1])} '
            f'{_fmt(p2[0])},{_fmt(p2[1])} {_fmt(p3[0])},{_fmt(p3[1])} {_fmt(p4[0])},{_fmt(p4[1])}" '
            f'fill="{mid_col}" stroke="{INK_WARM}" stroke-width="{_fmt(2.0 * sc)}" stroke-linejoin="round"/>'
            f'<polygon points="{_fmt(p0[0])},{_fmt(p0[1])} {_fmt(p1[0])},{_fmt(p1[1])} '
            f'{_fmt(p2[0])},{_fmt(p2[1])} {_fmt(pc[0])},{_fmt(pc[1])}" '
            f'fill="{lit_col}" opacity="0.90" stroke="none"/>'
            f'<polygon points="{_fmt(pc[0])},{_fmt(pc[1])} {_fmt(p2[0])},{_fmt(p2[1])} '
            f'{_fmt(p3[0])},{_fmt(p3[1])} {_fmt(p4[0])},{_fmt(p4[1])}" '
            f'fill="{shd_col}" opacity="0.58" stroke="none"/>'
            f'<polyline points="{_fmt(p0[0])},{_fmt(p0[1])} {_fmt(pc[0])},{_fmt(pc[1])} {_fmt(p2[0])},{_fmt(p2[1])}" '
            f'fill="none" stroke="{INK_WARM}" stroke-width="{_fmt(1.3 * sc)}" opacity="0.74"/>'
            f'</g>'
        )

    # 3. 360-degree outward-spraying embers / solar petal-sparks
    ember_cols = (GOLD_CORE, PETAL_GOLD, GOLD_LIGHT, GOLD_SAFFRON) if petal_mode else (GOLD_CORE, GOLD_LIGHT, VERMILION, EMBER_ORANGE)
    for e_i in range(28):
        ang = (2.0 * math.pi * e_i) / 28.0 + _hash01(e_i, seed + 83) * 0.45
        dist = (48.0 + (max_spread * 1.08) * (0.25 + 0.78 * _hash01(e_i, seed + 97)) * _ease_out(t)) * sc
        ex = _clamp(cx + math.cos(ang) * dist, margin, w - margin)
        ey = _clamp(cy + math.sin(ang) * dist, margin, h - margin)
        er = (3.0 + 4.8 * _hash01(e_i, seed + 109)) * sc
        col = ember_cols[e_i % len(ember_cols)]
        op = _clamp01(0.92 * (1.0 - 0.30 * t))
        if petal_mode and e_i % 2 == 0:
            rot_p = math.degrees(ang) + 90.0
            parts.append(
                f'<path d="M0 {_fmt(-er * 1.7)} Q{_fmt(er * 0.9)} 0 0 {_fmt(er * 1.7)} '
                f'Q{_fmt(-er * 0.9)} 0 0 {_fmt(-er * 1.7)} Z" '
                f'transform="translate({_fmt(ex)} {_fmt(ey)}) rotate({_fmt(rot_p)})" '
                f'fill="{col}" stroke="{INK_EARTH}" stroke-width="{_fmt(0.9 * sc)}" opacity="{op:.3f}"/>'
            )
        elif e_i % 3 == 0:
            parts.append(_star4_svg(ex, ey, er * 1.6, color=col, op=op))
        else:
            parts.append(
                f'<circle cx="{_fmt(ex)}" cy="{_fmt(ey)}" r="{_fmt(er)}" '
                f'fill="{col}" stroke="{INK_WARM}" stroke-width="{_fmt(0.8 * sc)}" opacity="{op:.3f}"/>'
            )

    parts.append("</g>")
    return "".join(parts)


def _birdseye_corner_storm_clouds_svg(w: int, h: int, sc: float, op: float, uid: str) -> str:
    """Parted high-altitude warm twilight-plum storm cloud rim framing the corners of the aerial lens."""
    if op <= 0.02:
        return ""
    parts: List[str] = [f'<g id="{uid}_be_storm" opacity="{0.86 * _clamp01(op):.3f}">']
    corners = [
        (0.06, 0.08, 175, 92, -18),
        (0.94, 0.09, 185, 96, 16),
        (0.07, 0.92, 180, 94, 18),
        (0.93, 0.91, 178, 92, -16),
    ]
    for fx, fy, rx, ry, rot in corners:
        px, py = w * fx, h * fy
        parts.append(
            f'<ellipse cx="{_fmt(px)}" cy="{_fmt(py)}" rx="{_fmt(rx * sc)}" ry="{_fmt(ry * sc)}" '
            f'transform="rotate({_fmt(rot)} {_fmt(px)} {_fmt(py)})" '
            f'fill="{STORM_MID}" stroke="{INK_INDIGO}" stroke-width="{_fmt(2.2 * sc)}" opacity="0.78"/>'
        )
        parts.append(
            f'<ellipse cx="{_fmt(px)}" cy="{_fmt(py)}" rx="{_fmt(rx * 0.68 * sc)}" ry="{_fmt(ry * 0.66 * sc)}" '
            f'transform="rotate({_fmt(rot)} {_fmt(px)} {_fmt(py)})" '
            f'fill="{STORM_DARK}" stroke="none" opacity="0.82"/>'
        )
        # Warm amber lightning under-glow along inner cloud rim facing epicenter
        gx = _lerp(px, w * 0.5, 0.16)
        gy = _lerp(py, h * 0.5, 0.16)
        parts.append(
            f'<ellipse cx="{_fmt(gx)}" cy="{_fmt(gy)}" rx="{_fmt(rx * 0.42 * sc)}" ry="{_fmt(ry * 0.28 * sc)}" '
            f'fill="{AMBER_LIGHTNING}" opacity="0.30" stroke="none"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def birdseye_shockwave_crater_frame(
    impact_style: str = "shiva_tandava_stomp",
    canon: Optional[str] = None,
    phase: float = 0.6,
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_BG,
    halo: bool = False,
    uid: Optional[str] = None,
    weapon: Optional[str] = None,
    view: str = "birdseye",
) -> str:
    """True Bird's-Eye / Top-Down Overhead Environmental Impact Frame.

    Renders earth-shattering mythological impacts seen from high above:
      - `shiva_tandava_stomp`: Damaru-crescent shockwave donuts, vibhuti-ash dust ring, planted Trishula core.
      - `vajra_thunder_crater`: Parted plum storm-eye, radial forked warm-amber lightning, thunder crater.
      - `brahmastra_blast`: Rotating solar-gold Astra Dharma-Mandala blast rings & rising petal-sparks.
      - `chakra_ground_carve`: Curved molten earth-carve trench & spinning top-down Sudarshana Chakra.
      - `blade_ground_cleave`: Overhead earth-splitting crescent cleave trench & upturned rock slabs.
    """
    del canon, halo, weapon, view  # accepted for 100% API parity with side/3/4/front callers
    u = _clamp01(_safe_float(phase, 0.6))
    w = max(320, int(_safe_float(width, 1280)))
    h = max(240, int(_safe_float(height, 720)))
    sc = min(w / 1280.0, h / 720.0)
    style = _norm_birdseye_style(impact_style)
    u_id = _clean_uid(uid, f"be_{style[:8]}")

    cx = w * 0.50
    cy = h * 0.50
    eu = _ease_out(min(1.0, max(0.08, u * 1.25)))
    stormy = (style == "vajra_thunder_crater")

    style_cfg = {
        "shiva_tandava_stomp": (GOLD_LIGHT, ASH_LIGHT, VERMILION, GOLD_LIGHT, ASH_MID, CLAY_MID, ASH_LIGHT, 12, 17, False),
        "vajra_thunder_crater": (AMBER_LIGHTNING, SANDSTONE, AMBER_LIGHTNING, GOLD_LIGHT, OCHRE_DUST, STORM_MID, IVORY_WARM, 12, 29, False),
        "brahmastra_blast": (GOLD_CORE, PETAL_GOLD, GOLD_SAFFRON, GOLD_CORE, OCHRE_DUST, CLAY_MID, CREAM_SOFT, 14, 41, True),
        "chakra_ground_carve": (MAGMA_GLOW, SANDSTONE, VERMILION, GOLD_LIGHT, OCHRE_DUST, CLAY_DARK, DUST_PEACH, 10, 53, False),
        "blade_ground_cleave": (EMBER_ORANGE, SANDSTONE, VERMILION, GOLD_LIGHT, OCHRE_DUST, CLAY_MID, IVORY_WARM, 10, 67, False),
    }
    glow_col, rim_col, vein_out, vein_core, dust_base, dust_shade, dust_rim, n_fiss, seed, petal_mode = style_cfg[style]

    shx, shy = _impact_shake(u, 0.42, 9.5 * sc, seed=seed)
    # Keep shake strictly bounded so outer canvas never exposes empty borders
    shx = _clamp(shx, -8.0 * sc, 8.0 * sc)
    shy = _clamp(shy, -6.0 * sc, 6.0 * sc)

    defs_bg, bg_svg = _birdseye_terrain_backdrop_svg(
        w, h, bg, u_id, cx, cy,
        glow_color=glow_col, glow_strength=0.45 + 0.55 * eu, stormy=stormy, phase_u=u,
    )

    crater_r = (92.0 if style != "chakra_ground_carve" else 74.0) * sc * (0.45 + 0.65 * eu)
    max_reach = min(w, h) * 0.395

    layers: List[str] = []
    # 1. Jagged 360-degree radial subterranean glowing fissures
    layers.append(
        _birdseye_radial_fissures_svg(
            cx, cy, crater_r, max_reach, sc,
            w=w, h=h, energy_u=eu, n_fissures=n_fiss,
            rim_color=rim_col, vein_outer=vein_out, vein_core=vein_core, seed=seed,
        )
    )
    # 2. Terraced top-down crater basin
    layers.append(
        _birdseye_crater_basin_svg(
            cx, cy, crater_r, sc,
            w=w, h=h, energy_u=eu,
            rim_color=rim_col, vein_outer=vein_out, vein_core=vein_core, seed=seed + 3,
        )
    )
    # 3. Billowing 360-degree circular dust / sacred-ash ring
    dust_ring_r = min(min(w, h) * 0.37, crater_r * 1.42 + 115.0 * sc * eu)
    layers.append(
        _birdseye_circular_dust_ring_svg(
            cx, cy, dust_ring_r, (36.0 + 22.0 * eu) * sc, sc,
            w=w, h=h, base_col=dust_base, shade_col=dust_shade, rim_col=dust_rim,
            op=0.84 * (1.0 - 0.24 * u), count=14, seed=seed + 11,
        )
    )
    # 4. Concentric expanding warm-gold / vermilion shockwave donuts + style centerpiece
    layers.append(
        _birdseye_shockwave_donuts_svg(
            cx, cy, u, sc, w=w, h=h, style=style, seed=seed + 19,
        )
    )
    # 5. Outward-radiating Yutapon faceted rock slabs + embers/petal-sparks
    layers.append(
        _birdseye_yutapon_rock_slabs_svg(
            cx, cy, u, sc, w=w, h=h, count=16, max_spread=min(w, h) * 0.405 / max(0.01, sc),
            seed=seed + 29, petal_mode=petal_mode,
        )
    )
    # 6. High-altitude parted storm clouds around camera corners for Vajra strikes
    if stormy:
        layers.append(_birdseye_corner_storm_clouds_svg(w, h, sc, 0.92 * eu, u_id))

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        f'viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f'<defs>{_CRAYON_FILTER_DEF}{defs_bg}</defs>'
        f'{bg_svg}'
        f'<g transform="translate({_fmt(shx)} {_fmt(shy)})" filter="url(#crayon)">{"".join(layers)}</g>'
        f'</svg>'
    )


# ---------------------------------------------------------------------------
# 12. UNIFIED DISPATCHER
# ---------------------------------------------------------------------------


def mythic_env_impact_frame(
    move: str = "shiva_tandava_stomp",
    canon: Optional[str] = None,
    phase: float = 0.6,
    view: str = "side",
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT_BG,
    halo: bool = False,
    uid: Optional[str] = None,
    weapon: Optional[str] = None,
) -> str:
    """Unified dispatcher for all 5 signature mythic environmental-impact animations."""
    key = str(move or "shiva_tandava_stomp").strip().lower().replace("-", "_")
    if "birdseye" in key or "top_down" in key or "shockwave" in key:
        return birdseye_shockwave_crater_frame(
            impact_style=key, canon=canon, weapon=weapon, phase=phase,
            width=width, height=height, bg=bg, halo=halo, uid=uid,
        )
    if "brahmastra" in key:
        if _norm_view(view) == "birdseye":
            return birdseye_shockwave_crater_frame(
                impact_style="brahmastra_blast", canon=canon or "rama", weapon=weapon or "kodanda",
                phase=phase, width=width, height=height, bg=bg, halo=halo, uid=uid,
            )
        return divine_arrow_crater_frame(
            canon=canon or "rama", weapon=weapon or "kodanda", phase=phase, view=view, width=width, height=height, bg=bg, halo=halo, uid=uid,
        )
    if "vajra" in key or "thunder" in key:
        return vajra_thunder_crater_frame(
            canon=canon or "indra", phase=phase, view=view, width=width, height=height, bg=bg, halo=halo, uid=uid,
        )
    if "blade" in key or "cleave" in key or "khadga" in key or "parashu" in key:
        return blade_ground_cleave_frame(
            canon=canon or "durga", weapon=weapon or "khadga", phase=phase, view=view, width=width, height=height, bg=bg, halo=halo, uid=uid,
        )
    if "arrow" in key or "dharma" in key or "kodanda" in key:
        return divine_arrow_crater_frame(
            canon=canon or "rama", weapon=weapon or "kodanda", phase=phase, view=view, width=width, height=height, bg=bg, halo=halo, uid=uid,
        )
    if "chakra" in key or "carve" in key or "sudarshana" in key:
        return chakra_ground_carve_frame(
            canon=canon or "vishnu", phase=phase, view=view, width=width, height=height, bg=bg, halo=halo, uid=uid,
        )
    return shiva_tandava_stomp_frame(
        canon=canon or "shiva", phase=phase, view=view, width=width, height=height, bg=bg, halo=halo, uid=uid,
    )
