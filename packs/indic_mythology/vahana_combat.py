"""vahana_combat.py — Vahana Combat & Divine Mount Attack Engine (kit_v12.0.0_vahana_multiarm_studio).

Studio-grade 2.5D cut-paper warm-crayon combat animation engine for Indian mythological
vahanas (divine mounts) across `side`, `three_quarter`, and `front` camera views.

Every attack smoothly interpolates across `phase` in `[0.0, 1.0]`:
  0.00..0.28  Anticipation / coil / wind-up
  0.28..0.60  Strike peak (phase=0.50 is the canonical hero action frame)
  0.48..0.80  Impact FX peak (tapered crescent smears, shock rings, merged dust clouds, shatter cracks)
  0.75..1.00  Follow-through & recovery

Supported Hero Vahanas & Attacks (`VAHANA_ATTACKS`):
  - `simha`    : `pounce_maul`, `roar_shockwave`, `bite_lunge`
  - `airavata` : `tusk_gore_charge`, `trunk_slam`, `thunder_stomp`
  - `garuda`   : `dive_talon_strike`, `wing_gale_gust`
  - `nandi`    : `horn_charge_ram`, `hoof_stomp_quake`
  - `mayura`   : `talon_flutter_kick`, `tail_fan_dazzle`
  - `ashva`    : `rear_hoof_strike`, `solar_charge_lunge` (Surya / Warrior)
  - `makara`   : `jaw_chomp_breach`, `wave_crest_lunge` (Varuna)
  - `mesha`    : `flame_horn_charge`, `ember_ram_smash` (Agni)
  - `mahisha`  : `buffalo_gore_charge`, `danda_quake_charge` (Yama)
  - `uluka`    : `talon_swoop_dive`, `lotus_wing_glide` (Lakshmi / Devi)
  - `mushika`  : `dart_bite`

Public API:
  - `VAHANA_ATTACKS`: dict[str, tuple[str, ...]]
  - `vahana_attack_svg(species, attack, phase=0.5, x=540, y=560, scale=1.0, view="side", facing=1)`
  - `vahana_attack_frame(species, attack, phase=0.5, view="side", facing=1, w=1080, h=1080, bg="#f4ead6")`
"""

from __future__ import annotations

import colorsys
import inspect
import itertools
import math
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple

try:
    from vahana_motion import MOUNT_SCALE_RULES, compute_mount_scale
except Exception:
    MOUNT_SCALE_RULES = {
        "simha": 1.22,
        "airavata": 1.58,
        "nandi": 1.28,
        "garuda": 1.34,
        "varaha": 1.26,
        "mahisha": 1.30,
        "ashva": 1.24,
        "mayura": 1.12,
        "hamsa": 1.08,
        "makara": 1.32,
        "mesha": 1.10,
        "mushika": 0.95,
    }

    def compute_mount_scale(species: str, rider_scale: float = 1.0) -> float:
        sp = str(species).strip().lower()
        return round(float(rider_scale) * MOUNT_SCALE_RULES.get(sp, 1.20), 4)

try:
    from birdseye_projection_core import (
        PitchCamera as _BEPitchCamera,
        foreshorten_factors as _be_foreshorten_factors,
        is_birdseye_view as _be_is_birdseye_view,
        pitch_for_view as _be_pitch_for_view,
        project_altitude_shadow as _be_project_altitude_shadow,
        steepness_t as _be_steepness_t,
    )
    _HAS_BIRDSEYE_CORE = True
except Exception:
    _HAS_BIRDSEYE_CORE = False
    _BEPitchCamera = None  # type: ignore[assignment]

    def _be_pitch_for_view(view: Optional[str] = None, camera_pitch_deg: Optional[float] = None, default: float = 0.0) -> float:
        if camera_pitch_deg is not None:
            try:
                v = float(camera_pitch_deg)
                if math.isfinite(v):
                    return max(0.0, min(85.0, v))
            except (TypeError, ValueError):
                pass
        key = str(view or "").strip().lower()
        if key in ("high_angle_40", "high_angle", "birdseye_40"):
            return 40.0
        if key in ("birdseye_60", "birdseye", "bird_eye", "top_down", "overhead"):
            return 60.0
        return max(0.0, min(85.0, float(default)))

    def _be_is_birdseye_view(view: Optional[str] = None, camera_pitch_deg: Optional[float] = None) -> bool:
        return _be_pitch_for_view(view=view, camera_pitch_deg=camera_pitch_deg, default=0.0) >= 25.0

    def _be_foreshorten_factors(pitch_deg: float) -> Tuple[float, float]:
        rad = math.radians(_be_pitch_for_view(camera_pitch_deg=pitch_deg, default=0.0))
        return math.cos(rad), math.sin(rad)

    def _be_steepness_t(pitch_deg: float) -> float:
        p = _be_pitch_for_view(camera_pitch_deg=pitch_deg, default=40.0)
        return max(0.0, min(1.0, (p - 40.0) / 20.0))

    def _be_project_altitude_shadow(
        cx: float, cy: float, altitude_px: float = 0.0, pitch_deg: float = 50.0,
        radius_x: float = 48.0, sun_az: float = 35.0, sun_el: float = 48.0,
    ) -> Dict[str, float]:
        cos_p, sin_p = _be_foreshorten_factors(pitch_deg)
        alt = max(0.0, float(altitude_px))
        cast_len = alt / max(0.21, math.tan(math.radians(sun_el)))
        ox = -cast_len * math.cos(math.radians(sun_az))
        oy = alt * cos_p - cast_len * math.sin(math.radians(sun_az)) * sin_p
        sc = max(0.58, min(1.15, 1.0 - 0.20 * min(1.0, alt / 260.0)))
        return {
            "sx": cx + ox, "sy": cy + oy,
            "rx": radius_x * sc, "ry": max(2.0, radius_x * sc * max(0.18, sin_p)),
            "opacity": max(0.10, min(0.46, 0.42 / (1.0 + alt / 260.0))),
            "offset_x": ox, "offset_y": oy,
        }

# ---------------------------------------------------------------------------
# 1. CANONICAL WARM CRAYON PALETTE (100% compliant: zero pure black, zero neon)
# ---------------------------------------------------------------------------
INK = "#2a1d3a"          # Primary warm indigo crayon ink
INK_DEEP = "#1f1840"     # Deep silhouette ink
INK_SHADOW = "#2b1e36"   # Soft warm-plum cast shadow
SEPIA = "#2c1d12"        # Warm sepia-umber earth crack ink
UMBER = "#5c3a22"        # Deep earth clod shadow
EARTH_MID = "#8e5e38"    # Warm terracotta-ochre earth
DUST_BASE = "#dfc494"    # Sunlit dust cloud fill
DUST_SHADE = "#b89664"   # Dust cloud base shade
DUST_RIM = "#8a663c"     # Dust cloud outline
CREAM = "#fffaf0"        # Warm paper highlight (never pure cold white)
BUTTER = "#fff6d4"       # Sunlit rim & specular highlight
GOLD = "#e0b44a"         # Temple gold
GOLD_HI = "#f7dc7a"      # Bright sunlit gold
GOLD_DK = "#9c6b1c"      # Deep burnished gold
AMBER = "#e89a2c"        # Golden-amber strike smear
FLAME = "#df6826"        # Warm sacred flame orange
CRIMSON = "#b8322c"      # Royal caparison crimson
CRIMSON_DK = "#7e1d1c"   # Deep mouth / crimson shade
MAW_DARK = "#4a141c"     # Inner roaring throat
IVORY = "#faf0d4"        # Tusks, fangs & claws
IVORY_SH = "#dfd0b0"     # Shaded far tusk / claw
PARCHMENT = "#f4ead6"    # Warm storybook parchment ground
VAJRA_BLUE = "#5c92cc"   # Harmonized thunder-cerulean
VAJRA_LIGHT = "#d4e8fa"  # Thunder lightning core
WATER_DEEP = "#2a6e54"   # Deep sea-wave base
WATER_MID = "#3c886a"    # Makara sea turquoise
WATER_FOAM = "#e4f4f2"   # Warm sea-foam highlight
EMERALD = "#367658"      # Warm peacock emerald
EMERALD_DK = "#285a46"   # Deep warm peacock emerald
SAPPHIRE = "#344f7a"     # Peacock royal indigo (warm-shifted)
INDIGO_EYE = "#1e2a5c"   # Peacock ocellus core
VERMILION = "#d64228"    # Warm sacred sindoor-vermilion spark & sari
VERMILION_HI = "#ef7638" # Bright flame-vermilion spark highlight
DURGA_SKIN = "#e8b48c"   # Warm golden-peach deity complexion
VISHNU_SKIN = "#5a7ca8"  # Warm dusky slate-cerulean (zero cold cyan)
VISHNU_SILK = "#e6a828"  # Pitambara golden silk
INDRA_SKIN = "#dea474"   # Warm celestial bronze-gold complexion
KARTIKEYA_SKIN = "#e6ae82"  # Warm radiant complexion
SHIVA_SKIN = "#c8c2cc"   # Warm vibhuti ash-lavender
SHIVA_HAIR = "#4a2e22"   # Warm matted jatamukuta umber
TIGER_GOLD = "#d88e34"   # Warm tiger-skin ochre
AGNI_SKIN = "#df6e36"    # Radiant sacred fire-saffron complexion
AGNI_ROBE = "#c83824"    # Blazing vermilion-saffron dhoti
YAMA_SKIN = "#4e6274"    # Warm slate-dusk complexion (zero cold cyan)
YAMA_ROBE = "#9e2a24"    # Deep vermilion-maroon dharma robe
VARUNA_SKIN = "#5a7c8c"  # Warm sea-slate complexion (zero cold cyan)
VARUNA_ROBE = "#346858"  # Warm sea-jade robe
SURYA_SKIN = "#e8a866"   # Warm golden-sun complexion
SURYA_ROBE = "#d46422"   # Radiant saffron-gold solar armor
LAKSHMI_SKIN = "#eab88e" # Warm lotus-peach complexion
LAKSHMI_SARI = "#c8364e" # Warm lotus-rose crimson sari
LOTUS_PINK = "#df7c8e"   # Warm lotus-petal pink
JADE_WAVE = "#3b8068"    # Warm sea-jade wave crest
JADE_FOAM = "#f0ead6"    # Warm ivory-foam wave highlight
RAM_WOOL = "#efe2c6"     # Warm sunlit ram fleece
RAM_SHADE = "#cbb48e"    # Warm shaded ram fleece
BUFFALO_HIDE = "#3a323e" # Warm charcoal-plum buffalo hide (zero pure black)
BUFFALO_HI = "#5c5060"   # Warm slate-plum buffalo highlight
OWL_CREAM = "#f2e6cf"    # Warm ivory-cream owl plumage
OWL_OCHRE = "#c4965a"    # Warm cinnamon-ochre owl wing covert
OWL_UMBER = "#6e4b30"    # Warm umber owl feather barring
CLOUD_CREAM = "#f2e6cf"       # Pushpaka sunlit cloud crest (warm cream)
CLOUD_OCHRE = "#e8d8bc"       # Pushpaka mid cloud body
CLOUD_SHADE = "#d4bfa0"       # Pushpaka cloud underside shade
CLOUD_DEEP = "#bfa584"        # Pushpaka cloud crayon outline
STORM_CLOUD_TOP = "#a89caa"   # Warm monsoon storm-cloud crest
STORM_CLOUD_MID = "#7e7488"   # Warm monsoon storm-cloud body
STORM_CLOUD_DEEP = "#564c62"  # Warm monsoon storm-cloud underside
SKY_GOLD_TOP = "#d8a86c"      # Golden-apricot high-altitude zenith
SKY_GOLD_MID = "#ecc890"      # Sunlit celestial sky mid
SKY_GOLD_LOW = "#f5e4c2"      # Warm horizon haze
SKY_STORM_TOP = "#4e526a"     # Indra monsoon storm zenith (warm indigo-slate)
SKY_STORM_MID = "#7b788e"     # Indra monsoon storm mid
SKY_STORM_LOW = "#c2b09c"     # Indra monsoon storm horizon mist
SKY_DAWN_TOP = "#d49878"      # Kartikeya saffron-rose zenith
SKY_DAWN_MID = "#ecc29c"      # Kartikeya warm dawn mid
SKY_DAWN_LOW = "#f6e4c8"      # Kartikeya sunlit horizon
SKY_SUNSET_TOP = "#b8644c"    # Durga crimson-amber warrior sky zenith
SKY_SUNSET_MID = "#dc966a"    # Durga warrior sunset mid
SKY_SUNSET_LOW = "#f0cfa2"    # Durga sunlit amber horizon
CONTRAIL_CREAM = "#f8f0dc"    # Banking contrail core (warm ivory)
CONTRAIL_GOLD = "#f0c868"     # Banking contrail golden rim
VIRABHADRA_SKIN = "#a67252"   # Warm storm-bronze Virabhadra complexion
KAVACHA_BRONZE = "#b47c32"    # Warm burnished lamellar kavacha bronze
KAVACHA_DARK = "#6e461e"      # Deep lamellar shadow bronze
BANARASI_CRIMSON = "#a61c2b"  # Rich Banarasi brocade sari crimson

_CANONICAL_RIDERS: Dict[str, str] = {
    "simha": "durga",
    "garuda": "vishnu",
    "airavata": "indra",
    "mayura": "kartikeya",
    "nandi": "shiva",
    "mesha": "agni",
    "mahisha": "yama",
    "makara": "varuna",
    "ashva": "surya",
    "uluka": "lakshmi",
}

_RIDER_ALIASES: Dict[str, str] = {
    "chandika": "durga",
    "devi": "durga",
    "mahishasuramardini": "durga",
    "ambika": "durga",
    "narayana": "vishnu",
    "hari": "vishnu",
    "krishna": "vishnu",
    "shakra": "indra",
    "devendra": "indra",
    "murugan": "kartikeya",
    "skanda": "kartikeya",
    "subrahmanya": "kartikeya",
    "shanmukha": "kartikeya",
    "mahadeva": "shiva",
    "rudra": "shiva",
    "shankara": "shiva",
    "virabhadra": "virabhadra",
    "veerabhadra": "virabhadra",
    "veerbhadra": "virabhadra",
    "pavaka": "agni",
    "vahni": "agni",
    "hutashana": "agni",
    "dharmaraja": "yama",
    "kala": "yama",
    "yamadharma": "yama",
    "jalapati": "varuna",
    "pashi": "varuna",
    "aditya": "surya",
    "ravi": "surya",
    "bhaskara": "surya",
    "warrior": "surya",
    "kshatriya": "surya",
    "shri": "lakshmi",
    "padma": "lakshmi",
    "mahalakshmi": "lakshmi",
    "kamala": "lakshmi",
}

USAGE_NOTES: Dict[str, Dict[str, Any]] = {
    "durga_simha_pounce": {
        "title": "Durga on Simha — Hand-Locked Trishula, v80 Devi Kavacha & Banarasi Sari, Saddle Lock & Clean XML (v89 Track C+D)",
        "species": "simha",
        "rider": "durga",
        "attack": "pounce_maul",
        "when_to_use": (
            "Use for climactic Devi Mahatmya battlefield charges where Goddess Durga and Simha "
            "launch a synchronized airborne pounce and Trishula lunge with claw-slash wake and ground dust burst."
        ),
        "avoid_when": (
            "Avoid for serene darshan portraits, temple sanctum dialogue, or static establishing shots "
            "where high-velocity airborne lunge arcs and impact sparks overpower calm pacing."
        ),
        "narration_beats": [
            "0.00-0.25 (Mount Crouch Anticipation): 'Simha coiled low into the dust as Maa Durga braced her Trishula.'",
            "0.25-0.65 (Explosive Pounce & Trishula Lunge): 'With a mountain-shaking roar, lion and Devi surged forward as golden steel flashed.'",
            "0.65-1.00 (Follow-Through Landing): 'Claws struck earth in a swirling dust cloud as Durga held the saddle steady.'",
        ],
        "recommended_views": ["side", "three_quarter", "front", "aerial_34", "sky_dive", "high_angle_40", "birdseye_60"],
        "recommended_sfx": [
            "0.00-0.25: Deep feline growl-inhale + saddle leather creak + distant war drum roll",
            "0.25-0.65: Thunderous lion roar + triple claw wind-slash + metallic Trishula whoosh and spark crack",
            "0.65-1.00: Heavy paw-thud ground impact + rolling terracotta dust scatter",
        ],
    },
    "vishnu_garuda_dive": {
        "title": "Vishnu on Garuda — Index-Locked Sudarshana Launch, v80 Kaustubha Kavacha & Pitambara Drape (v89 Track C+D)",
        "species": "garuda",
        "rider": "vishnu",
        "attack": "dive_talon_strike",
        "when_to_use": (
            "Use for high-altitude celestial rescues (Gajendra Moksha) and aerial battles where Lord Vishnu "
            "locks firmly astride Garuda's shoulders in a steep 3-stage banking dive with low-profile golden "
            "wing-wash slipstreams and launches the spinning Sudarshana Chakra across front, 3/4, and side views."
        ),
        "avoid_when": (
            "Avoid for grounded indoor palace scenes, tight head-and-shoulders dialogue, or slow meditative beats."
        ),
        "narration_beats": [
            "0.00-0.25 (High-Altitude Bank Anticipation): 'Garuda tucked his crimson pinions as Narayana summoned the blazing disc.'",
            "0.25-0.65 (Banking Dive & Sudarshana Launch): 'Cutting through golden slipstreams, Garuda stooped while Sudarshana spun forth like a thousand suns.'",
            "0.65-1.00 (Pull-Up Glide Follow-Through): 'Wings flared wide to catch the sky as Vishnu rode the thermal recovery.'",
        ],
        "recommended_views": ["side", "three_quarter", "front", "aerial_34", "sky_dive", "high_angle_40", "birdseye_60"],
        "recommended_sfx": [
            "0.00-0.25: Eagle wing-fold wind rush + rising celestial chakra hum",
            "0.25-0.65: High-speed dive slipstream roar + resonant Sudarshana spinning whistle + golden spark chime",
            "0.65-1.00: Broad wing-beat air boom + warm harmonic wind trail",
        ],
    },
    "indra_airavata_charge": {
        "title": "Indra on Airavata — Closed-Fist Vajra Grip, v80 Deva Royal Kavacha & Saddle Lock (v89 Track C+D)",
        "species": "airavata",
        "rider": "indra",
        "attack": "tusk_gore_charge",
        "when_to_use": (
            "Use for Devasura storm battles and royal war-elephant charges where Indra stays saddle-locked "
            "atop rearing four-tusked Airavata, unleashing a forked Vajra lightning arc and triumphant acoustic "
            "trumpet shockwaves above low-profile warm-ochre dust across front, 3/4, and side views."
        ),
        "avoid_when": (
            "Avoid for stealth ambushes, nimble acrobatic duels, or quiet devotional narration."
        ),
        "narration_beats": [
            "0.00-0.25 (Heavy Weight Shift & Load): 'Airavata planted his mighty hindquarters as storm clouds gathered around Indra.'",
            "0.25-0.65 (Rearing Trumpet & Vajra Strike): 'The four-tusked king trumpeted to the heavens while the Vajra split the air in jagged thunder.'",
            "0.65-1.00 (Seismic Landing Follow-Through): 'Ivory and hooves crashed down, fracturing the battlefield in warm sparks and dust.'",
        ],
        "recommended_views": ["side", "three_quarter", "front", "aerial_34", "sky_dive", "high_angle_40", "birdseye_60"],
        "recommended_sfx": [
            "0.00-0.25: Heavy elephant foot-shift rumble + building static thunder crackle",
            "0.25-0.65: Resonant elephant trumpet + sharp Vajra lightning crack + booming thunderclap",
            "0.65-1.00: Earth-shattering stomp thud + rattling temple bells + settling gravel",
        ],
    },
    "kartikeya_mayura_swoop": {
        "title": "Kartikeya on Mayura — Closed-Fist Vel Thrust, v80 Varman Lamellar Kavacha & Saddle Lock (v89 Track C+D)",
        "species": "mayura",
        "rider": "kartikeya",
        "attack": "talon_flutter_kick",
        "when_to_use": (
            "Use for agile Devasenapati strikes against asuras (Tarakasura, Surapadma) where Kartikeya "
            "locks into Mayura's saddle for a 3-stage swooping talon kick, shimmering fanned ocelli train, "
            "and radiant Vel spear thrust with unobstructed talons and low-profile wing-wash across front, 3/4, and side views."
        ),
        "avoid_when": (
            "Avoid for heavy seismic ground-shatter beats or dark, muted grief scenes where radiant peacock plumage clashes with the mood."
        ),
        "narration_beats": [
            "0.00-0.25 (Plumage Coil & Spear Draw): 'Mayura gathered his emerald train as Skanda drew the blazing Vel back to his shoulder.'",
            "0.25-0.65 (Swooping Vel Thrust & Tail Fan): 'Tail feathers flared into a dazzling wheel as Kartikeya drove the golden spear straight forward.'",
            "0.65-1.00 (Wing-Brake Recovery): 'Mayura swept down in a flurry of gilded feathers, rider balanced lightly in the saddle.'",
        ],
        "recommended_views": ["side", "three_quarter", "front", "aerial_34", "sky_dive", "high_angle_40", "birdseye_60"],
        "recommended_sfx": [
            "0.00-0.25: Crisp feather rustle + metallic spear-haft grip chime",
            "0.25-0.65: Rapid wing-flutter swoop + luminous Vel lance whoosh + warm gold-vermilion spark burst",
            "0.65-1.00: Peacock call echo + light talon landing + settling breeze",
        ],
    },
    "shiva_nandi_charge": {
        "title": "Shiva / Virabhadra on Nandi — Hand-Locked Trishula, v80 Kavacha/Tiger-Skin Regalia & Clean XML (v89 Track C+D)",
        "species": "nandi",
        "rider": "shiva",
        "attack": "horn_charge_ram",
        "when_to_use": (
            "Use for unstoppable Rudra/Shiva battlefield breakthroughs where sacred bull Nandi drives a "
            "thunderous horn-charge shockwave while Lord Shiva maintains an anchored seated posture with "
            "stabilizing saddle grip, leveled Trishula, and low-profile warm-ochre hoof-skid dust across front, 3/4, and side views."
        ),
        "avoid_when": (
            "Avoid for serene Kailasa meditation scenes, gentle domestic Parvati-Shiva moments, or aerial flight sequences."
        ),
        "narration_beats": [
            "0.00-0.25 (Hoof-Pawing Crouch Anticipation): 'Nandi scraped the earth and dropped his brow as Mahadeva gripped the Trishula.'",
            "0.25-0.65 (Horn-Charge Shockwave): 'With a deafening bellow, the sacred bull tore forward behind a blazing cone of kinetic force.'",
            "0.65-1.00 (Earth-Skidding Follow-Through): 'Hooves dug trenches in the dust as temple bells rang out across the field.'",
        ],
        "recommended_views": ["side", "three_quarter", "front", "high_angle_40", "birdseye_60"],
        "recommended_sfx": [
            "0.00-0.25: Bull snort + hoof scrape on dry earth + damaru drum double-tap",
            "0.25-0.65: Thundering hoof-charge gallop + horn-ram kinetic boom + warm spark crackle",
            "0.65-1.00: Dirt skid + jingling bronze neck bells + deep conch resonance",
        ],
    },
    "agni_mesha_charge": {
        "title": "Agni on Mesha — Blazing Spiral-Horn Ramming Charge & Saddle-Locked Shakti Thrust (v67 Track D)",
        "species": "mesha",
        "rider": "agni",
        "attack": "flame_horn_charge",
        "when_to_use": (
            "Use for fiery Vedic battle charges, yajna-guardian confrontations, and high-heat breakthrough beats "
            "where Lord Agni drives Mesha's spiral horns forward through a warm-saffron/vermilion flame wake and ground embers."
        ),
        "avoid_when": (
            "Avoid for underwater Varuna sequences, serene nocturnal meditation, or gentle domestic temple scenes."
        ),
        "narration_beats": [
            "0.00-0.25 (Crouch & Flame-Coil Anticipation): 'Mesha lowered his spiral horns as sacred embers crackled beneath his hooves.'",
            "0.25-0.65 (Blazing Ramming Charge & Shakti Thrust): 'In a roaring wake of saffron fire, Agni and his ram tore straight across the battlefield.'",
            "0.65-1.00 (Ember-Skid Weight Settle): 'Hooves skidded to a halt, showering warm sparks and glowing coals across the ochre earth.'",
        ],
        "recommended_views": ["side", "three_quarter", "front"],
        "recommended_sfx": [
            "0.00-0.25: Sharp hoof pawing + crackling hearth fire build-up",
            "0.25-0.65: Blazing fire-whoosh ignite + heavy horn-ram impact thump + ember spark crackle",
            "0.65-1.00: Settling cinder hiss + warm dust scatter",
        ],
    },
    "yama_mahisha_charge": {
        "title": "Yama on Mahisha — Buffalo Gore Charge, Face-Clear 12 Hz Smears & Saddle-Locked Danda Strike (v67 Track D)",
        "species": "mahisha",
        "rider": "yama",
        "attack": "buffalo_gore_charge",
        "when_to_use": (
            "Use for solemn Dharmaraja reckoning scenes, underworld guardian charges, and heavy unstoppable impact beats "
            "featuring sweeping buffalo horn gore arcs, warm-ochre dust eruptions, and Yama's Kala-Danda and Pasha noose."
        ),
        "avoid_when": (
            "Avoid for lighthearted comic interludes, fast aerial chases, or bright celebratory dance sequences."
        ),
        "narration_beats": [
            "0.00-0.25 (Heavy Stance & Danda Wind-Up): 'Mahisha planted his massive frame as Lord Yama swung the golden Kala-Danda high.'",
            "0.25-0.65 (Horn Gore Charge & Pasha Cast): 'The earth trembled under buffalo hooves as sweeping horns and the golden noose struck forward.'",
            "0.65-1.00 (Seismic Dust-Settle Follow-Through): 'Ochre dust billowed skyward as Dharmaraja held steady atop his charging mount.'",
        ],
        "recommended_views": ["side", "three_quarter", "front"],
        "recommended_sfx": [
            "0.00-0.25: Deep buffalo snort + heavy low-frequency ground rumble + brass chain rattle",
            "0.25-0.65: Thundering heavy charge + sweeping horn whoosh + thunderous impact thump",
            "0.65-1.00: Rolling earth-clod scatter + resonant temple bell toll",
        ],
    },
    "varuna_makara_lunge": {
        "title": "Varuna on Makara — Surging Warm-Jade Wave-Crest Lunge & Nagapasha Cast",
        "species": "makara",
        "rider": "varuna",
        "attack": "wave_crest_lunge",
        "when_to_use": (
            "Use for oceanic battles, coastal guardian summons, and cosmic water-realm clashes where Lord Varuna "
            "surges atop Makara on a warm-jade and ivory wave crest while casting the coiled golden Nagapasha."
        ),
        "avoid_when": (
            "Avoid for arid desert duels, fire-pit confrontations, or dry indoor palace dialogue."
        ),
        "narration_beats": [
            "0.00-0.25 (Submerged Wave-Trough Coil): 'The warm sea swelled beneath Makara as Varuna gathered the coiled Nagapasha.'",
            "0.25-0.65 (Wave-Crest Breach & Nagapasha Cast): 'Breaching in an arc of jade and ivory foam, Makara lunged as the golden serpent-noose flew.'",
            "0.65-1.00 (Foam-Settle Recovery): 'Sea spray cascaded back into the crest as Varuna steadied his mount.'",
        ],
        "recommended_views": ["side", "three_quarter", "front"],
        "recommended_sfx": [
            "0.00-0.25: Swelling ocean undertow + coiled rope-whip tension",
            "0.25-0.65: Crashing wave-crest breach + serpent-noose whip whoosh + splash burst",
            "0.65-1.00: Bubbling sea-foam settle + distant shankha conch resonance",
        ],
    },
    "surya_ashva_charge": {
        "title": "Surya / Warrior on Ashva — Rearing Stallion Charge & Solar Bow/Lance Release",
        "species": "ashva",
        "rider": "surya",
        "attack": "rear_hoof_strike",
        "when_to_use": (
            "Use for dawn-chariot vanguard charges, solar hero breakthroughs, and high-speed cavalry clashes "
            "where Surya or a solar warrior looses a golden sun-lance arrow from a rearing warhorse with hoof-strike sparks."
        ),
        "avoid_when": (
            "Avoid for stealthy nocturnal infiltration, heavy seismic elephant stomps, or static seated council shots."
        ),
        "narration_beats": [
            "0.00-0.25 (Stallion Coil & Bow Draw): 'The warhorse gathered its haunches as Surya drew the blazing solar bowstring taut.'",
            "0.25-0.65 (Rearing Hoof-Spark Strike & Solar Release): 'Hooves struck sparks from the air as a lance of sunlight streaked across the sky.'",
            "0.65-1.00 (Gallop-Settle Follow-Through): 'Ashva landed cleanly in sunlit dust while the golden cape settled.'",
        ],
        "recommended_views": ["side", "three_quarter", "front"],
        "recommended_sfx": [
            "0.00-0.25: Stallion whinny + taut bowstring creak + hoof-trot rhythm",
            "0.25-0.65: Galloping hoof-strike sparks + luminous solar arrow-lance whoosh + chime",
            "0.65-1.00: Crisp hoof landing + billowing cape wind trail",
        ],
    },
    "lakshmi_uluka_dive": {
        "title": "Lakshmi / Devi on Uluka — Silent Swooping Talon-Flare Dive & Lotus-Spark Wing-Wash",
        "species": "uluka",
        "rider": "lakshmi",
        "attack": "talon_swoop_dive",
        "when_to_use": (
            "Use for graceful aerial arrivals, twilight protective descents, and radiant Devi interventions "
            "where Goddess Lakshmi glides atop Uluka in a silent talon-flare dive trailing golden lotus-spark wing-wash."
        ),
        "avoid_when": (
            "Avoid for brutal ground-shattering brawls, muddy melee trenches, or harsh metallic clangs."
        ),
        "narration_beats": [
            "0.00-0.25 (High-Canopy Wing-Tuck Anticipation): 'Uluka folded its barred wings silently as Maa Lakshmi raised the radiant lotus.'",
            "0.25-0.65 (Silent Talon-Flare Dive & Lotus-Spark Wash): 'Gliding without a sound, the sacred owl flared its talons amid trails of golden lotus sparks.'",
            "0.65-1.00 (Feather-Brake Hover Settle): 'Broad wings cupped the warm air as petals drifted gently in their wake.'",
        ],
        "recommended_views": ["side", "three_quarter", "front", "aerial_34", "sky_dive"],
        "recommended_sfx": [
            "0.00-0.25: Soft owl feather rustle + delicate temple wind-chime swell",
            "0.25-0.65: Silky silent wing-swoop air rush + sparkling lotus chime shimmer",
            "0.65-1.00: Gentle wing-brake flutter + warm harmonic fade",
        ],
    },
    "vishnu_garuda_sky_dive": {
        "title": "Vishnu on Garuda — High-Altitude Banking Sky-Dive & Sudarshana Launch",
        "species": "garuda",
        "rider": "vishnu",
        "attack": "dive_talon_strike",
        "when_to_use": (
            "Use with view='sky_dive' or view='aerial_34' for high-altitude celestial dogfights and Gajendra Moksha "
            "descents featuring Pushpaka-style layered clouds below, plunging diagonal motion lines, twin golden banking "
            "contrails, and Sudarshana Chakra aerial shockwave rings."
        ),
        "avoid_when": (
            "Avoid for grounded palace interiors or static darshan portraits."
        ),
        "narration_beats": [
            "0.00-0.25 (High-Altitude Cloud-Top Bank): 'Above the sunlit cloud sea, Garuda banked sharply as Narayana raised the Sudarshana.'",
            "0.25-0.65 (Plunging Sky-Dive & Shockwave Launch): 'Trailing twin golden contrails, Garuda plunged as the spinning Chakra split the sky in concentric shockwaves.'",
            "0.65-1.00 (Thermal Flare-Out): 'Pinions flared wide over the layered cloud deck as Vishnu rode the pull-up smoothly.'",
        ],
        "recommended_views": ["sky_dive", "aerial_34"],
        "recommended_sfx": [
            "0.00-0.25: High-altitude wind rush + rising Sudarshana harmonic hum",
            "0.25-0.65: Steep dive slipstream roar + blazing chakra launch whoosh + sonic shockwave chime",
            "0.65-1.00: Broad pinion air-brake thump + warm cloud-wind trail",
        ],
    },
    "indra_airavata_storm_strike": {
        "title": "Indra on Airavata — High-Altitude Storm-Cloud Vajra Strike",
        "species": "airavata",
        "rider": "indra",
        "attack": "tusk_gore_charge",
        "when_to_use": (
            "Use with view='aerial_34' or view='sky_dive' for Devasura sky-battles where Airavata strides across "
            "monsoon storm clouds while Lord Indra unleashes forked Vajra thunderbolts and storm shockwave rings."
        ),
        "avoid_when": (
            "Avoid for quiet forest ashram dialogues or dry sunlit ground processions."
        ),
        "narration_beats": [
            "0.00-0.25 (Storm-Cloud Gathering): 'Airavata reared atop rolling monsoon clouds as Indra hoisted the crackling Vajra.'",
            "0.25-0.65 (Vajra Storm Strike): 'Thunderbolts forked across the storm deck as Airavata trumpeted through shockwave rings.'",
            "0.65-1.00 (Cloud-Mist Recovery): 'Storm mist billowed beneath four ivory tusks as Indra steadied the reins.'",
        ],
        "recommended_views": ["aerial_34", "sky_dive"],
        "recommended_sfx": [
            "0.00-0.25: Rolling monsoon thunder + crackling static buildup",
            "0.25-0.65: Elephant trumpet + sharp Vajra lightning crack + booming aerial thunderclap",
            "0.65-1.00: Echoing sky-rumble + billowing storm wind",
        ],
    },
    "kartikeya_mayura_aerial_swoop": {
        "title": "Kartikeya on Mayura — High-Altitude Aerial Swoop & Vel Thrust",
        "species": "mayura",
        "rider": "kartikeya",
        "attack": "talon_flutter_kick",
        "when_to_use": (
            "Use with view='sky_dive' or view='aerial_34' for fast Devasenapati aerial intercepts where Kartikeya "
            "drives the radiant Vel spear through emerald-gold shockwave rings over Pushpaka cloud scrolls."
        ),
        "avoid_when": (
            "Avoid for slow solemn temple rituals or heavy ground-shattering melee clashes."
        ),
        "narration_beats": [
            "0.00-0.25 (Cloud-Crest Wing Fold): 'Mayura folded his gilded wings high above the clouds as Skanda sighted the Vel.'",
            "0.25-0.65 (Aerial Swoop & Vel Piercing Thrust): 'Fanned plumage streamed emerald contrails as the golden Vel pierced twin sonic rings.'",
            "0.65-1.00 (Plumage Glide Recovery): 'Drifting peacock feathers trailed behind as Kartikeya banked cleanly upward.'",
        ],
        "recommended_views": ["sky_dive", "aerial_34"],
        "recommended_sfx": [
            "0.00-0.25: Crisp feather tuck + metallic Vel spear resonance",
            "0.25-0.65: High-speed aerial swoop whoosh + luminous lance shockwave chime",
            "0.65-1.00: Peacock call echo + silk sash wind flutter",
        ],
    },
    "durga_simha_high_altitude_pounce": {
        "title": "Durga on Simha — High-Altitude Cloud-Leap Pounce & Trishula Strike",
        "species": "simha",
        "rider": "durga",
        "attack": "pounce_maul",
        "when_to_use": (
            "Use with view='aerial_34' or view='sky_dive' for mythic sky-realm Devi Mahatmya clashes where Simha "
            "leaps from billowing warrior-sunset cloud banks as Maa Durga drives her Trishula through aerial shockwave rings."
        ),
        "avoid_when": (
            "Avoid for serene sanctum darshan or indoor palace scenes."
        ),
        "narration_beats": [
            "0.00-0.25 (Cloud-Bank Coil): 'Simha coiled atop a glowing sunset cloud ridge while Maa Durga levelled her Trishula.'",
            "0.25-0.65 (High-Altitude Pounce & Trishula Strike): 'Bursting through cloud-spray and crimson contrails, lion and Devi struck through golden shockwave rings.'",
            "0.65-1.00 (Airborne Landing Recovery): 'Cloud vapor swirled around golden paws as Durga held the saddle rock-steady.'",
        ],
        "recommended_views": ["aerial_34", "sky_dive"],
        "recommended_sfx": [
            "0.00-0.25: Deep lion growl + rushing high-altitude sunset gale",
            "0.25-0.65: Sky-splitting roar + claw wind-slash + metallic Trishula shockwave boom",
            "0.65-1.00: Billowing cloud-spray whoosh + warm battle-drum decay",
        ],
    },
}

VAHANA_ATTACKS: Dict[str, Tuple[str, ...]] = {
    "simha": ("pounce_maul", "roar_shockwave", "lion_roar", "bite_lunge"),
    "airavata": ("tusk_gore_charge", "trunk_slam", "thunder_stomp", "elephant_trumpet"),
    "garuda": ("dive_talon_strike", "wing_gale_gust", "hover", "hover_glide"),
    "nandi": ("horn_charge_ram", "hoof_stomp_quake"),
    "mayura": ("talon_flutter_kick", "tail_fan_dazzle"),
    "ashva": ("rear_hoof_strike", "solar_charge_lunge", "parade_gallop"),
    "makara": ("jaw_chomp_breach", "wave_crest_lunge"),
    "mushika": ("dart_bite",),
    "mesha": ("flame_horn_charge", "ember_ram_smash"),
    "mahisha": ("buffalo_gore_charge", "danda_quake_charge"),
    "uluka": ("talon_swoop_dive", "lotus_wing_glide"),
}

_SPECIES_ALIASES: Dict[str, str] = {
    "lion": "simha",
    "durga_lion": "simha",
    "elephant": "airavata",
    "eagle": "garuda",
    "bull": "nandi",
    "peacock": "mayura",
    "horse": "ashva",
    "stallion": "ashva",
    "warhorse": "ashva",
    "crocodile": "makara",
    "sea_monster": "makara",
    "mouse": "mushika",
    "rat": "mushika",
    "ram": "mesha",
    "agni_ram": "mesha",
    "buffalo": "mahisha",
    "water_buffalo": "mahisha",
    "yama_buffalo": "mahisha",
    "owl": "uluka",
    "lakshmi_owl": "uluka",
}

MAX_DUST_SCALE: float = 0.65
ON_TWOS_HZ: float = 12.0
_AERIAL_VIEWS = ("aerial_34", "sky_dive")
_BIRDSEYE_VIEWS = ("high_angle_40", "birdseye_60")
_VALID_VIEWS = ("side", "three_quarter", "front", "aerial_34", "sky_dive", "high_angle_40", "birdseye_60")
_AERIAL_CTX_VIEW: Optional[str] = None
_ACTIVE_PHASE: float = 0.5
_HEX_RE = re.compile(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")
_XML_PREAMBLE_RE = re.compile(r"<\?xml[^>]*\?>\s*", re.IGNORECASE)
_UID = itertools.count(1)


def _uid(prefix: str = "vc") -> str:
    return f"{prefix}_{next(_UID)}"


# ---------------------------------------------------------------------------
# 2. COLOR & MATH HELPERS
# ---------------------------------------------------------------------------
def _hex_rgb(hx: str) -> Tuple[int, int, int]:
    c = hx.strip().lstrip("#")
    if len(c) == 3:
        c = "".join(ch * 2 for ch in c)
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def _safe_num(val: Any, default: float = 0.0) -> float:
    try:
        v = float(val)
    except (TypeError, ValueError):
        return float(default)
    return v if math.isfinite(v) else float(default)


def _safe_scale(val: Any, default: float = 1.0) -> float:
    try:
        v = float(val)
    except (TypeError, ValueError):
        return float(default)
    return v if (math.isfinite(v) and v > 0.0) else float(default)


def _clamp01(x: float) -> float:
    try:
        v = float(x)
    except (TypeError, ValueError):
        return 0.0
    if not math.isfinite(v):
        if math.isnan(v):
            return 0.0
        return 1.0 if v > 0.0 else 0.0
    return 0.0 if v < 0.0 else (1.0 if v > 1.0 else v)


def _mix(c1: str, c2: str, t: float) -> str:
    t = _clamp01(t)
    r1, g1, b1 = _hex_rgb(c1)
    r2, g2, b2 = _hex_rgb(c2)
    r = int(round(r1 + (r2 - r1) * t))
    g = int(round(g1 + (g2 - g1) * t))
    b = int(round(b1 + (b2 - b1) * t))
    return f"#{r:02x}{g:02x}{b:02x}"


def _smoothstep(e0: float, e1: float, x: float) -> float:
    t = _clamp01((x - e0) / max(1e-6, e1 - e0))
    return t * t * (3.0 - 2.0 * t)


def _bell_pulse(p: float, center: float, half_w: float) -> float:
    d = abs(p - center)
    if d >= half_w:
        return 0.0
    return 0.5 * (1.0 + math.cos(math.pi * d / half_w))


def _smootherstep(e0: float, e1: float, x: float) -> float:
    """C2-continuous quintic easing for buttery mounted combat weight transfer."""
    t = _clamp01((x - e0) / max(1e-6, e1 - e0))
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def _phase_envelopes(phase: float) -> Tuple[float, float, float, float]:
    """Return (coil, strike, impact, recover) C2-smooth 3-stage envelopes in [0, 1].

    Calibrated v57 Track D 3-stage mounted combat kinematics:
      0.00..0.28  Anticipation / spring-loaded crouch & bank (coil peaks ~0.15)
      0.24..0.72  Explosive extension / dive / rear peak (strike peaks 1.0 at ~0.50)
      0.62..1.00  Damped follow-through & weight settle (recover rises smoothly)
    """
    p = _clamp01(phase)
    coil_raw = _bell_pulse(p, 0.15, 0.17)
    coil = coil_raw * coil_raw * (3.0 - 2.0 * coil_raw)
    strike_up = _smootherstep(0.20, 0.48, p)
    strike_dn = 1.0 - _smootherstep(0.54, 0.84, p)
    strike = _clamp01(strike_up * strike_dn)
    impact_raw = _bell_pulse(p, 0.52, 0.24)
    impact = impact_raw * impact_raw * (3.0 - 2.0 * impact_raw)
    recover = _smootherstep(0.62, 1.0, p)
    return coil, strike, impact, recover


def _landing_settle(phase: float) -> float:
    """Damped secondary follow-through cushion settle during landing phase (0.62..1.00)."""
    p = _clamp01(phase)
    b = _bell_pulse(p, 0.78, 0.18)
    primary = b * b * (3.0 - 2.0 * b)
    # Subtle damped spring micro-rebound around p=0.91 for lifelike weight recovery
    rebound = _bell_pulse(p, 0.91, 0.09)
    return _clamp01(primary - 0.14 * rebound * rebound)


def _mount_squash_stretch(phase: float, species: str = "simha") -> Tuple[float, float, float]:
    """Return (sx_ss, sy_ss, settle_rebound) for lifelike crouch-lunge-settle mount dynamics.

    Bounded tightly within [0.93, 1.08] so silhouettes feel spring-loaded without border clipping.
    """
    p = _clamp01(phase)
    coil, strike, impact, _ = _phase_envelopes(p)
    settle = _landing_settle(p)
    sp = str(species).strip().lower()
    if sp in ("garuda", "mayura", "uluka"):
        # Aerial mounts: sleek wing-tuck stretch on dive, broad flare on settle
        sx_ss = 1.0 - 0.035 * coil + 0.065 * strike + 0.025 * settle
        sy_ss = 1.0 + 0.030 * coil - 0.045 * strike - 0.030 * settle
    elif sp in ("airavata", "nandi", "mahisha"):
        # Heavy mounts: grounded crouch compression, rearing vertical surge, seismic settle squash
        sx_ss = 1.0 + 0.038 * coil - 0.030 * strike + 0.042 * settle
        sy_ss = 1.0 - 0.045 * coil + 0.048 * strike - 0.048 * settle
    else:
        # Agile quadrupeds (simha, ashva, mesha): coiled spring crouch -> explosive horizontal lunge -> paw-cushion settle
        sx_ss = 1.0 - 0.042 * coil + 0.072 * strike + 0.036 * settle
        sy_ss = 1.0 - 0.048 * coil + 0.024 * strike - 0.044 * settle
    sx_ss = max(0.92, min(1.09, sx_ss))
    sy_ss = max(0.92, min(1.09, sy_ss))
    settle_rebound = _clamp01(settle * (1.0 - 0.25 * impact))
    return sx_ss, sy_ss, settle_rebound


def _on_twos_phase(phase: Optional[float] = None, duration_s: float = 1.0, hz: float = ON_TWOS_HZ) -> Tuple[float, int]:
    """Quantize phase into 12 Hz on-twos steps for authentic hand-drawn warm-crayon smear cadence."""
    p = _clamp01(_ACTIVE_PHASE if phase is None else phase)
    steps = max(1, int(round(max(0.1, _safe_num(duration_s, 1.0)) * max(1.0, _safe_num(hz, ON_TWOS_HZ)))))
    idx = min(steps, int(math.floor(p * steps + 1e-9)))
    return idx / float(steps), idx


def _sanitize_bg_color(bg: Any, default: str = PARCHMENT) -> str:
    """Sanitize caller `bg` against XML injection, pure black, pure white, neon RGB, and cold cyan."""
    if not isinstance(bg, str):
        return default
    raw = bg.strip()
    m = _HEX_RE.match(raw)
    if not m:
        return default
    body = m.group(1).lower()
    if len(body) == 3:
        body = "".join(ch * 2 for ch in body)
    r, g, b = int(body[0:2], 16), int(body[2:4], 16), int(body[4:6], 16)
    # Reject pure/near-pure black -> map to warm indigo ink
    if r <= 8 and g <= 8 and b <= 8:
        return INK
    # Reject pure/near-pure white -> map to warm storybook parchment
    if r >= 252 and g >= 252 and b >= 252:
        return PARCHMENT
    h_n, s_n, v_n = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    h_deg = h_n * 360.0
    # Reject neon RGB (S > 0.92 and V > 0.95) or cold cyan (175..205 deg, S > 0.55)
    if (s_n > 0.92 and v_n > 0.95) or (175.0 <= h_deg <= 205.0 and s_n > 0.55):
        return default
    return f"#{body}"


def _clean_svg_xml(svg: str) -> str:
    """Strip any accidental leading XML declaration so returned SVG is clean and embeddable."""
    return _XML_PREAMBLE_RE.sub("", svg) if isinstance(svg, str) else ""


def _rider_recoil_kinematics(
    coil: float,
    strike: float,
    impact: float,
    *,
    front: bool = False,
    lean_fwd: float = 13.0,
    recoil_deg: float = 5.2,
    bob_amp: float = 4.5,
    settle: Optional[float] = None,
) -> Tuple[float, float, float, float]:
    """Compute tightened saddle-cushion lock + recoil & landing-settle counter-lean (lean_deg, brace_dx, cushion_dy, squash)."""
    c = _clamp01(coil)
    st = _clamp01(strike)
    imp = _clamp01(impact)
    stt = _landing_settle(_ACTIVE_PHASE) if settle is None else _clamp01(settle)
    squash = 3.6 * c + 3.0 * imp + 3.4 * stt
    cushion_dy = (bob_amp + 0.8) * c - 2.4 * st + 3.2 * imp + 3.6 * stt
    if front:
        lean_deg = -2.4 * c + 3.2 * st - 3.6 * imp - 1.8 * stt
        brace_dx = -2.0 * imp - 0.8 * stt
    else:
        lean_deg = -8.2 * c + (lean_fwd + 1.2) * st - recoil_deg * imp - 3.4 * stt
        brace_dx = -3.2 * c + 2.6 * st - 4.4 * imp - 1.6 * stt
    return lean_deg, brace_dx, cushion_dy, squash


def _saddle_cushion_lock(
    front: bool = False,
    primary_col: str = CRIMSON,
    trim_col: str = GOLD_HI,
    squash: float = 0.0,
) -> str:
    """Sculpted warm-crayon saddle cushion bolster, pommel brace & girth cinch locking rider firmly to mount."""
    sq = max(0.0, min(9.5, _safe_num(squash, 0.0)))
    if front:
        return (
            f'<g data-layer="saddle_cushion_lock">'
            f'<path d="M-58 {7 + sq * 0.42:.1f} Q0 {26 + sq * 0.72:.1f} 58 {7 + sq * 0.42:.1f} '
            f'Q46 {-10 + sq * 0.32:.1f} 0 {-6 + sq * 0.32:.1f} Q-46 {-10 + sq * 0.32:.1f} -58 {7 + sq * 0.42:.1f} Z" '
            f'fill="{primary_col}" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
            f'<path d="M-46 {9 + sq * 0.46:.1f} Q0 {22 + sq * 0.66:.1f} 46 {9 + sq * 0.46:.1f}" '
            f'fill="none" stroke="{trim_col}" stroke-width="4.4" stroke-linecap="round"/>'
            f'<circle cx="-38" cy="{10 + sq * 0.44:.1f}" r="4.2" fill="{GOLD_HI}" stroke="{INK}" stroke-width="2.0"/>'
            f'<circle cx="0" cy="{17 + sq * 0.58:.1f}" r="5.0" fill="{GOLD_HI}" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="38" cy="{10 + sq * 0.44:.1f}" r="4.2" fill="{GOLD_HI}" stroke="{INK}" stroke-width="2.0"/>'
            f'<ellipse cx="0" cy="{5 + sq * 0.35:.1f}" rx="40" ry="7.0" fill="{INK_SHADOW}" opacity="0.24" stroke="none"/>'
            f"</g>"
        )
    return (
        f'<g data-layer="saddle_cushion_lock">'
        f'<path d="M-46 {-6 + sq * 0.36:.1f} Q-42 {-22 + sq * 0.50:.1f} -22 {-15 + sq * 0.46:.1f} '
        f'Q2 {-18 + sq * 0.56:.1f} 28 {-14 + sq * 0.44:.1f} Q46 {-20 + sq * 0.48:.1f} 48 {-3 + sq * 0.36:.1f} '
        f'Q38 {20 + sq * 0.48:.1f} 0 {23 + sq * 0.58:.1f} Q-38 {20 + sq * 0.48:.1f} -46 {-6 + sq * 0.36:.1f} Z" '
        f'fill="{primary_col}" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
        f'<path d="M-38 {0 + sq * 0.42:.1f} Q0 {-10 + sq * 0.52:.1f} 40 {2 + sq * 0.42:.1f}" '
        f'fill="none" stroke="{trim_col}" stroke-width="4.0" stroke-linecap="round"/>'
        f'<path d="M-26 {13 + sq * 0.44:.1f} Q2 {20 + sq * 0.54:.1f} 30 {13 + sq * 0.44:.1f}" '
        f'fill="none" stroke="{GOLD}" stroke-width="4.8" stroke-linecap="round"/>'
        f'<path d="M8 {12 + sq * 0.42:.1f} L12 {38 + sq * 0.45:.1f}" fill="none" stroke="{INK}" stroke-width="6.2" stroke-linecap="round"/>'
        f'<path d="M8 {12 + sq * 0.42:.1f} L12 {38 + sq * 0.45:.1f}" fill="none" stroke="{GOLD}" stroke-width="3.2" stroke-linecap="round"/>'
        f'<circle cx="12" cy="{38 + sq * 0.45:.1f}" r="5.2" fill="{GOLD_HI}" stroke="{INK}" stroke-width="2.4"/>'
        f'<ellipse cx="0" cy="{2 + sq * 0.36:.1f}" rx="30" ry="6.0" fill="{INK_SHADOW}" opacity="0.25" stroke="none"/>'
        f"</g>"
    )


def _rot_pt(x: float, y: float, cx: float, cy: float, deg: float) -> Tuple[float, float]:
    r = math.radians(deg)
    ca, sa = math.cos(r), math.sin(r)
    dx, dy = x - cx, y - cy
    return cx + dx * ca - dy * sa, cy + dx * sa + dy * ca


# ---------------------------------------------------------------------------
# 3. 2.5D CUT-PAPER WARM CRAYON SVG PRIMITIVES
# ---------------------------------------------------------------------------
def _blob(pts: Sequence[Tuple[float, float]]) -> str:
    n = len(pts)
    m0 = ((pts[-1][0] + pts[0][0]) * 0.5, (pts[-1][1] + pts[0][1]) * 0.5)
    parts = [f"M{m0[0]:.1f} {m0[1]:.1f}"]
    for i in range(n):
        nx, ny = pts[(i + 1) % n]
        mx, my = (pts[i][0] + nx) * 0.5, (pts[i][1] + ny) * 0.5
        parts.append(f"Q{pts[i][0]:.1f} {pts[i][1]:.1f} {mx:.1f} {my:.1f}")
    return " ".join(parts) + " Z"


def _tube(pts: Sequence[Tuple[float, float]], ws: Sequence[float]) -> str:
    L, R = [], []
    n = len(pts)
    for i, ((x, y), w) in enumerate(zip(pts, ws)):
        x0, y0 = pts[max(0, i - 1)]
        x1, y1 = pts[min(n - 1, i + 1)]
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        L.append((x + nx * w, y + ny * w))
        R.append((x - nx * w, y - ny * w))

    def _side(P: Sequence[Tuple[float, float]]) -> str:
        out = []
        for i in range(1, len(P)):
            mx, my = (P[i - 1][0] + P[i][0]) * 0.5, (P[i - 1][1] + P[i][1]) * 0.5
            if i > 1:
                out.append(f"Q{P[i - 1][0]:.1f} {P[i - 1][1]:.1f} {mx:.1f} {my:.1f}")
            else:
                out.append(f"L{mx:.1f} {my:.1f}")
        out.append(f"L{P[-1][0]:.1f} {P[-1][1]:.1f}")
        return " ".join(out)

    return f"M{L[0][0]:.1f} {L[0][1]:.1f} {_side(L)} L{R[-1][0]:.1f} {R[-1][1]:.1f} {_side(R[::-1])} Z"


def _lsh(d: str, dx: float = 6.0, dy: float = 8.0, op: float = 0.22) -> str:
    return (
        f'<path d="{d}" fill="{INK_SHADOW}" stroke="none" opacity="{op:.2f}" '
        f'transform="translate({dx:.1f} {dy:.1f})"/>'
    )


def _sun_rim(d: str, col: str = BUTTER, w: float = 4.2, op: float = 0.72) -> str:
    return (
        f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w:.1f}" '
        f'stroke-linecap="round" stroke-linejoin="round" opacity="{op:.2f}"/>'
    )


def _sheet(
    shapes: Sequence[str],
    col: str,
    box: Tuple[float, float, float, float],
    shade: float = 0.26,
    light: float = 0.34,
    ol: float = 9.0,
    ink_col: str = INK,
) -> Tuple[str, str]:
    """Merged 2.5D cut-paper sheet: unified ink outline, base fill, top-left lit rim, soft vertical shade."""
    cid = _uid("cp")
    gid = _uid("cg")
    x0, y0, x1, y1 = box
    dk = _mix(col, INK_SHADOW, 0.48)
    lt = _mix(col, CREAM, 0.48)
    outl = "".join(
        f'<path d="{d}" fill="{ink_col}" stroke="{ink_col}" stroke-width="{ol:.1f}" stroke-linejoin="round"/>'
        for d in shapes
    )
    fill = "".join(f'<path d="{d}" fill="{col}" stroke="none"/>' for d in shapes)
    clip = f'<clipPath id="{cid}">' + "".join(f'<path d="{d}"/>' for d in shapes) + "</clipPath>"
    lit = "".join(
        f'<path d="{d}" fill="{lt}" opacity="{light:.2f}" transform="translate(-7 -9)"/>'
        for d in shapes
    )
    grad = (
        f'<defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{dk}" stop-opacity="0"/>'
        f'<stop offset="58%" stop-color="{dk}" stop-opacity="0"/>'
        f'<stop offset="100%" stop-color="{dk}" stop-opacity="{min(0.80, shade * 1.30):.2f}"/>'
        f"</linearGradient>{clip}</defs>"
    )
    svg = (
        f"{grad}{outl}{fill}"
        f'<g clip-path="url(#{cid})" stroke="none">{lit}'
        f'<rect x="{x0 - 20:.0f}" y="{y0 - 20:.0f}" width="{x1 - x0 + 40:.0f}" '
        f'height="{y1 - y0 + 40:.0f}" fill="url(#{gid})"/></g>'
    )
    return svg, cid


def _part(
    d: str,
    col: str,
    box: Tuple[float, float, float, float],
    shade: float = 0.26,
    light: float = 0.34,
    ol: float = 6.5,
) -> str:
    sv, _ = _sheet([d], col, box, shade=shade, light=light, ol=ol)
    return sv


def _eye(
    x: float,
    y: float,
    r: float = 9.0,
    iris: str = "#e8a21e",
    fierce: float = 0.75,
    slit: bool = False,
    brow_tilt: float = 0.0,
) -> str:
    """Expressive warm-crayon animal eye with glowing iris, dual catch-lights, and angled fierce brow."""
    ir_hi = _mix(iris, BUTTER, 0.48)
    ry = max(4.2, r * (0.86 - 0.18 * fierce))
    rx = r * 1.48
    prx = r * (0.22 if slit else 0.44)
    pry = ry * (0.86 if slit else 0.66)
    bt = brow_tilt * r * 0.55
    return (
        f'<path d="M{x - rx:.1f} {y + r * 0.08:.1f} Q{x:.1f} {y - ry * 1.38:.1f} {x + rx:.1f} {y + r * 0.08:.1f} '
        f'Q{x:.1f} {y + ry * 1.18:.1f} {x - rx:.1f} {y + r * 0.08:.1f} Z" fill="{CREAM}" stroke="{INK}" stroke-width="{max(2.6, r * 0.40):.1f}"/>'
        f'<circle cx="{x + r * 0.10:.1f}" cy="{y:.1f}" r="{min(ry * 0.94, r * 0.82):.1f}" fill="{iris}" stroke="{INK}" stroke-width="{max(1.5, r * 0.22):.1f}"/>'
        f'<path d="M{x - r * 0.3:.1f} {y + r * 0.28:.1f} A{r * 0.55:.1f} {r * 0.55:.1f} 0 0 0 {x + r * 0.55:.1f} {y + r * 0.28:.1f}" '
        f'fill="none" stroke="{ir_hi}" stroke-width="{max(1.5, r * 0.22):.1f}" opacity="0.78"/>'
        f'<ellipse cx="{x + r * 0.10:.1f}" cy="{y:.1f}" rx="{prx:.1f}" ry="{pry:.1f}" fill="{INK_DEEP}" stroke="none"/>'
        f'<circle cx="{x - r * 0.20:.1f}" cy="{y - r * 0.28:.1f}" r="{max(1.8, r * 0.24):.1f}" fill="{CREAM}" stroke="none"/>'
        f'<path d="M{x - rx * 1.12:.1f} {y - ry * 0.92 - bt:.1f} Q{x:.1f} {y - ry * 1.32:.1f} '
        f'{x + rx * 1.12:.1f} {y - ry * 0.62 + bt:.1f}" fill="none" stroke="{INK}" stroke-width="{max(3.6, r * 0.58):.1f}" stroke-linecap="round"/>'
    )


def _tassel(x: float, y: float, col: str = CRIMSON, length: float = 22.0, swing: float = 0.0) -> str:
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) rotate({swing:.1f})">'
        f'<path d="M0 0 v{length * 0.40:.1f}" stroke="{GOLD}" stroke-width="3.6" stroke-linecap="round"/>'
        f'<path d="M-5.2 {length * 0.48:.1f} Q-6.5 {length:.1f} 0 {length + 3:.1f} '
        f'Q6.5 {length:.1f} 5.2 {length * 0.48:.1f} Z" fill="{col}" stroke="{INK}" stroke-width="2.2"/>'
        f'<circle cx="0" cy="{length * 0.42:.1f}" r="4.8" fill="{GOLD}" stroke="{INK}" stroke-width="2.0"/>'
        f"</g>"
    )


def _caparison(x0: float, y0: float, x1: float, y1: float, col: str = CRIMSON, swing: float = 0.0) -> str:
    """Ornate royal Indian saddle cloth with gold border, brocade diamond, and swinging silk tassels."""
    mx, my = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    w, h = x1 - x0, y1 - y0
    d = f"M{x0:.1f} {y0:.1f} Q{mx:.1f} {y0 - 16:.1f} {x1:.1f} {y0:.1f} L{x1 + 8:.1f} {y1:.1f} Q{mx:.1f} {y1 + 18:.1f} {x0 - 8:.1f} {y1:.1f} Z"
    o = _lsh(d, 5, 8, 0.24) + _part(d, col, (x0 - 12, y0 - 20, x1 + 12, y1 + 22), shade=0.30, light=0.26, ol=6.0)
    o += f'<path d="M{x0 + 4:.1f} {y0 - 1:.1f} Q{mx:.1f} {y0 - 16:.1f} {x1 - 4:.1f} {y0 - 1:.1f}" fill="none" stroke="{GOLD}" stroke-width="8.5" stroke-linecap="round"/>'
    o += f'<path d="M{x0 - 5:.1f} {y1 - 6:.1f} Q{mx:.1f} {y1 + 12:.1f} {x1 + 5:.1f} {y1 - 6:.1f}" fill="none" stroke="{GOLD}" stroke-width="7.5" stroke-linecap="round"/>'
    if w >= 90 and h >= 55:
        rx, ry = min(24.0, w * 0.20), min(20.0, h * 0.24)
        o += (
            f'<path d="M{mx - rx:.1f} {my:.1f} L{mx:.1f} {my - ry:.1f} L{mx + rx:.1f} {my:.1f} L{mx:.1f} {my + ry:.1f} Z" '
            f'fill="{GOLD}" stroke="{INK}" stroke-width="3.0"/>'
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="4.8" fill="{BUTTER}" stroke="{INK}" stroke-width="1.8"/>'
        )
    for i in range(4):
        tx = x0 + 10 + i * (w - 20) / 3.0
        ty = y1 + 2 + 8.0 * math.sin(i / 3.0 * math.pi)
        o += _tassel(tx, ty, col, 20.0, swing=swing + (i - 1.5) * 4.0)
    return o


def _temple_bell(bx: float, by: float, sc: float = 0.9, swing: float = 0.0) -> str:
    return (
        f'<g transform="translate({bx:.1f} {by:.1f}) rotate({swing:.1f}) scale({sc:.2f})">'
        f'<path d="M0 -8 v10" stroke="{GOLD}" stroke-width="4.2"/>'
        f'<path d="M-11 12 Q0 -6 11 12 L15 24 Q0 30 -15 24 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3.6"/>'
        f'<path d="M-5 10 Q-1 1 3 10" fill="none" stroke="{BUTTER}" stroke-width="2.6" opacity="0.82"/>'
        f'<circle cx="0" cy="28" r="4.0" fill="{GOLD_DK}" stroke="{INK}" stroke-width="2.0"/></g>'
    )


def _hoof(x: float, y: float, ang: float = 0.0, col: str = "#4a3a30", w: float = 20.0, h: float = 34.0) -> str:
    hi = _mix(col, CREAM, 0.36)
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) rotate({ang:.1f})">'
        f'<path d="M{-w * 0.9:.1f} {-h:.1f} Q0 {-h - 4:.1f} {w * 0.85:.1f} {-h:.1f} '
        f'L{w * 1.15:.1f} 2 Q0 5 {-w * 1.0:.1f} 2 Z" fill="{col}" stroke="{INK}" stroke-width="5.2"/>'
        f'<path d="M{-w * 0.72:.1f} {-h + 9:.1f} Q0 {-h + 6:.1f} {w * 0.72:.1f} {-h + 9:.1f}" '
        f'fill="none" stroke="{hi}" stroke-width="3.0" opacity="0.72"/>'
        f'<path d="M{w * 0.14:.1f} {-h + 12:.1f} L{w * 0.24:.1f} 2" stroke="{INK_DEEP}" stroke-width="3.0" opacity="0.55"/></g>'
    )


def _lion_paw(x: float, y: float, ang: float, col: str, sc: float = 1.0, claws: bool = True) -> str:
    """Sculpted feline attack paw with cushioned toes and curved ivory claws."""
    pad_c = _mix(col, "#5c2a1e", 0.50)
    hi_c = _mix(col, BUTTER, 0.52)
    toes = "".join(
        f'<ellipse cx="{26 * sc:.1f}" cy="{(i - 1.5) * 13.5 * sc:.1f}" rx="{13 * sc:.1f}" ry="{8.8 * sc:.1f}" '
        f'fill="{col}" stroke="{INK}" stroke-width="4.6"/>'
        f'<ellipse cx="{25 * sc:.1f}" cy="{(i - 1.5) * 13.5 * sc - 2 * sc:.1f}" rx="{6 * sc:.1f}" ry="{3 * sc:.1f}" '
        f'fill="{hi_c}" stroke="none" opacity="0.65"/>'
        for i in range(4)
    )
    cl_s = ""
    if claws:
        cl_s = "".join(
            f'<path d="M{35 * sc:.1f} {(i - 1.5) * 13.5 * sc - 2 * sc:.1f} '
            f'q{22 * sc:.1f} {-3 * sc:.1f} {26 * sc:.1f} {10 * sc:.1f} '
            f'q{-14 * sc:.1f} {-4 * sc:.1f} {-26 * sc:.1f} {-3 * sc:.1f} Z" '
            f'fill="{IVORY}" stroke="{INK}" stroke-width="3.4"/>'
            for i in range(4)
        )
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) rotate({ang:.1f})">'
        f'<path d="M{-14 * sc:.1f} {-22 * sc:.1f} Q{26 * sc:.1f} {-28 * sc:.1f} {34 * sc:.1f} 0 '
        f'Q{26 * sc:.1f} {28 * sc:.1f} {-14 * sc:.1f} {22 * sc:.1f} Z" fill="{col}" stroke="{INK}" stroke-width="5.5"/>'
        f'<ellipse cx="{4 * sc:.1f}" cy="0" rx="{12 * sc:.1f}" ry="{14 * sc:.1f}" fill="{pad_c}" stroke="{INK}" stroke-width="2.6" opacity="0.72"/>'
        f"{toes}{cl_s}</g>"
    )


def _feather(x: float, y: float, ang_deg: float, length: float, width: float, col: str) -> str:
    """Single sculpted cut-paper wing/tail feather pointing along math angle `ang_deg`."""
    r = math.radians(ang_deg)
    dx, dy = math.cos(r), -math.sin(r)
    nx, ny = -dy, dx
    tx, ty = x + dx * length, y + dy * length
    mx, my = x + dx * length * 0.52, y + dy * length * 0.52
    c1x, c1y = mx + nx * width, my + ny * width
    c2x, c2y = mx - nx * width, my - ny * width
    hi = _mix(col, BUTTER, 0.42)
    return (
        f'<path d="M{x:.1f} {y:.1f} Q{c1x:.1f} {c1y:.1f} {tx:.1f} {ty:.1f} '
        f'Q{c2x:.1f} {c2y:.1f} {x:.1f} {y:.1f} Z" fill="{col}" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
        f'<path d="M{x + dx * length * 0.10:.1f} {y + dy * length * 0.10:.1f} L{x + dx * length * 0.86:.1f} {y + dy * length * 0.86:.1f}" '
        f'stroke="{hi}" stroke-width="2.4" stroke-linecap="round" opacity="0.68"/>'
    )


# ---------------------------------------------------------------------------
# 4. SIGNATURE WARM-CRAYON COMBAT FX PRIMITIVES (TAPERED CRESCENTS & MERGED DUST)
# ---------------------------------------------------------------------------
def _ground_shadow(cx: float, cy: float, rx: float, ry: float, lift: float = 0.0) -> str:
    if _AERIAL_CTX_VIEW in _AERIAL_VIEWS:
        return ""
    lf = _clamp01(lift)
    rxe = rx * (1.0 - 0.28 * lf)
    rye = ry * (1.0 - 0.30 * lf)
    op = max(0.08, 0.22 * (1.0 - 0.50 * lf))
    return (
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rxe:.1f}" ry="{rye:.1f}" fill="{INK_SHADOW}" opacity="{op:.3f}" stroke="none"/>'
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rxe * 0.65:.1f}" ry="{rye * 0.52:.1f}" fill="{INK_SHADOW}" opacity="{op * 0.75:.3f}" stroke="none"/>'
    )


def _dust_cloud(cx: float, cy: float, intensity: float, scale: float = 0.60, col: str = DUST_BASE) -> str:
    """Seamless merged billowy cut-paper dust cloud (strictly capped at MAX_DUST_SCALE = 0.65 so legs/hooves stay crisp)."""
    if intensity <= 0.05:
        return ""
    clamped_scale = min(MAX_DUST_SCALE, _safe_scale(scale, 0.58))
    if _AERIAL_CTX_VIEW in _AERIAL_VIEWS:
        return _aerial_cloud_spray_puff(cx, cy, intensity, scale=clamped_scale)
    s = clamped_scale * (0.72 + 0.34 * intensity)
    # Build one unified cloud silhouette from overlapping lobe paths merged via _sheet!
    lobes = [
        (-58, 6, 36, 22),
        (-22, -12, 46, 30),
        (22, -16, 44, 28),
        (60, 4, 34, 22),
        (0, 8, 56, 20),
    ]
    shapes = []
    for dx, dy, rx, ry in lobes:
        px, py = cx + dx * s, cy + dy * s
        rxs, rys = rx * s, ry * s
        shapes.append(
            f"M{px - rxs:.1f} {py:.1f} A{rxs:.1f} {rys:.1f} 0 1 0 {px + rxs:.1f} {py:.1f} "
            f"A{rxs:.1f} {rys:.1f} 0 1 0 {px - rxs:.1f} {py:.1f} Z"
        )
    cloud_svg, cid = _sheet(
        shapes,
        col,
        (cx - 115 * s, cy - 60 * s, cx + 115 * s, cy + 40 * s),
        shade=0.22,
        light=0.44,
        ol=5.5,
        ink_col=DUST_RIM,
    )
    # Soft sunlit inner curl highlights + crisp flying sand specks
    curls = (
        f'<g clip-path="url(#{cid})" fill="none" stroke="{CREAM}" stroke-linecap="round">'
        f'<path d="M{cx - 50 * s:.1f} {cy - 8 * s:.1f} Q{cx - 24 * s:.1f} {cy - 34 * s:.1f} {cx + 4 * s:.1f} {cy - 18 * s:.1f}" stroke-width="5.2" opacity="0.72"/>'
        f'<path d="M{cx + 12 * s:.1f} {cy - 22 * s:.1f} Q{cx + 38 * s:.1f} {cy - 34 * s:.1f} {cx + 58 * s:.1f} {cy - 10 * s:.1f}" stroke-width="4.4" opacity="0.68"/>'
        f"</g>"
    )
    specks = "".join(
        f'<circle cx="{cx + sx * s:.1f}" cy="{cy + sy * s:.1f}" r="{sr * s:.1f}" fill="{EARTH_MID}" stroke="none" opacity="0.72"/>'
        for sx, sy, sr in ((-86, -24, 4.2), (-44, -46, 3.6), (48, -48, 4.0), (88, -22, 3.5))
    )
    return f'<g opacity="{min(0.92, intensity):.3f}">{cloud_svg}{curls}{specks}</g>'


def _crescent_arc(
    cx: float,
    cy: float,
    r: float,
    a_start: float,
    a_end: float,
    thickness: float,
    outer_col: str,
    mid_col: str,
    core_col: str = CREAM,
) -> str:
    """True animation-style tapered crescent smear ribbon (thick leading belly, razor-sharp tips!)."""
    a0, a1 = math.radians(a_start), math.radians(a_end)
    am = (a0 + a1) * 0.5
    p0 = (cx + r * math.cos(a0), cy + r * math.sin(a0))
    p1 = (cx + r * math.cos(a1), cy + r * math.sin(a1))
    # Outer belly bows out further than inner belly, creating a crisp tapered crescent
    ro = r + thickness * 0.85
    ri = r - thickness * 0.45
    co = (cx + ro * math.cos(am), cy + ro * math.sin(am))
    ci = (cx + ri * math.cos(am), cy + ri * math.sin(am))
    d_out = f"M{p0[0]:.1f} {p0[1]:.1f} Q{co[0]:.1f} {co[1]:.1f} {p1[0]:.1f} {p1[1]:.1f} Q{ci[0]:.1f} {ci[1]:.1f} {p0[0]:.1f} {p0[1]:.1f} Z"
    # Inner bright core crescent
    co2 = (cx + (r + thickness * 0.36) * math.cos(am), cy + (r + thickness * 0.36) * math.sin(am))
    ci2 = (cx + (r - thickness * 0.08) * math.cos(am), cy + (r - thickness * 0.08) * math.sin(am))
    d_in = f"M{p0[0]:.1f} {p0[1]:.1f} Q{co2[0]:.1f} {co2[1]:.1f} {p1[0]:.1f} {p1[1]:.1f} Q{ci2[0]:.1f} {ci2[1]:.1f} {p0[0]:.1f} {p0[1]:.1f} Z"
    return (
        f'<path d="{d_out}" fill="{outer_col}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round" opacity="0.88"/>'
        f'<path d="{d_in}" fill="{mid_col}" stroke="none" opacity="0.94"/>'
        f'<path d="M{p0[0]:.1f} {p0[1]:.1f} Q{co2[0]:.1f} {co2[1]:.1f} {p1[0]:.1f} {p1[1]:.1f}" '
        f'fill="none" stroke="{core_col}" stroke-width="{max(2.2, thickness * 0.16):.1f}" stroke-linecap="round" opacity="0.95"/>'
    )


def _claw_smear_arcs(
    cx: float,
    cy: float,
    radius: float,
    a_start: float,
    a_end: float,
    intensity: float,
    count: int = 3,
    outer_col: str = FLAME,
    mid_col: str = GOLD_HI,
    core_col: str = CREAM,
    phase: Optional[float] = None,
) -> str:
    """12 Hz on-twos multi-blade tapered warm-crayon crescent slash smears with dry-brush grain."""
    if intensity <= 0.05:
        return ""
    _, step_idx = _on_twos_phase(phase)
    ang_jitter = 2.6 if (step_idx % 2 == 0) else -2.2
    dash_pat = "18 9 7 8" if (step_idx % 2 == 0) else "14 10 9 7"
    out = [f'<g data-layer="claw_smear_12hz" data-on-twos-step="{step_idx}" opacity="{min(0.95, intensity):.3f}">']
    for i in range(count):
        off = (i - (count - 1) * 0.5) * 26.0
        r = radius + off
        thick = (28.0 if i == count // 2 else 20.0) * (0.74 + 0.28 * intensity)
        a0_d = a_start + i * 3.0 + ang_jitter
        a1_d = a_end + i * 3.0 + ang_jitter
        out.append(_crescent_arc(cx, cy, r, a0_d, a1_d, thick, outer_col, mid_col, core_col))
        a0_r, a1_r = math.radians(a0_d - 4.0), math.radians(a1_d + 4.0)
        am_r = (a0_r + a1_r) * 0.5
        rg = r + thick * 0.55
        out.append(
            f'<path d="M{cx + rg * math.cos(a0_r):.1f} {cy + rg * math.sin(a0_r):.1f} '
            f'Q{cx + (rg + 12.0) * math.cos(am_r):.1f} {cy + (rg + 12.0) * math.sin(am_r):.1f} '
            f'{cx + rg * math.cos(a1_r):.1f} {cy + rg * math.sin(a1_r):.1f}" '
            f'fill="none" stroke="{BUTTER}" stroke-width="3.2" stroke-linecap="round" '
            f'stroke-dasharray="{dash_pat}" opacity="0.72"/>'
        )
    out.append("</g>")
    return "".join(out)


def _wing_gust_smear_arcs(
    cx: float,
    cy: float,
    intensity: float,
    scale: float = 0.88,
    front: bool = False,
    outer_col: str = AMBER,
    mid_col: str = GOLD_HI,
    phase: Optional[float] = None,
) -> str:
    """12 Hz on-twos warm-crayon wing-gust smear arcs routed cleanly clear of the rider's face & crown."""
    if intensity <= 0.06:
        return ""
    _, step_idx = _on_twos_phase(phase)
    s = _safe_scale(scale, 0.85)
    ang_j = 3.0 if (step_idx % 2 == 0) else -2.5
    dash_pat = "22 10 8 9" if (step_idx % 2 == 0) else "16 11 10 8"
    op = min(0.90, intensity * 0.92)
    out = [f'<g data-layer="wing_gust_smear_12hz" data-on-twos-step="{step_idx}" opacity="{op:.3f}">']
    if front:
        for sg in (-1, 1):
            a0 = (-58 + ang_j) if sg > 0 else (122 - ang_j)
            a1 = (46 + ang_j) if sg > 0 else (238 - ang_j)
            out.append(_crescent_arc(cx + sg * 158 * s, cy, 92 * s, a0, a1, 18 * s, outer_col, mid_col, BUTTER))
            out.append(
                f'<path d="M{cx + sg * 172 * s:.1f} {cy - 74 * s:.1f} '
                f'Q{cx + sg * 246 * s:.1f} {cy:.1f} {cx + sg * 168 * s:.1f} {cy + 78 * s:.1f}" '
                f'fill="none" stroke="{CREAM}" stroke-width="{3.6 * s:.1f}" stroke-linecap="round" '
                f'stroke-dasharray="{dash_pat}" opacity="0.78"/>'
            )
    else:
        for dx, dy, r, a0, a1, th in (
            (-118, -86, 98, 128, 224, 20),
            (-146, -12, 114, 136, 228, 16),
        ):
            out.append(
                _crescent_arc(
                    cx + dx * s, cy + dy * s, r * s, a0 + ang_j, a1 + ang_j, th * s, outer_col, mid_col, BUTTER
                )
            )
        out.append(
            f'<path d="M{cx - 88 * s:.1f} {cy - 128 * s:.1f} Q{cx - 196 * s:.1f} {cy - 78 * s:.1f} {cx - 248 * s:.1f} {cy - 18 * s:.1f}" '
            f'fill="none" stroke="{CREAM}" stroke-width="{4.0 * s:.1f}" stroke-linecap="round" '
            f'stroke-dasharray="{dash_pat}" opacity="0.80"/>'
        )
    out.append("</g>")
    return "".join(out)


def _acoustic_shock_rings(
    ox: float,
    oy: float,
    phase: float,
    intensity: float,
    front: bool = False,
    col: str = GOLD_HI,
    accent: str = FLAME,
) -> str:
    """Concentric warm golden-amber acoustic roar shockwave rings."""
    if intensity <= 0.05:
        return ""
    out = [f'<g fill="none" stroke-linecap="round" opacity="{min(0.95, intensity):.3f}">']
    for i in range(4):
        u = (phase * 1.4 + i * 0.25) % 1.0
        fade = math.sin(math.pi * u) * (1.0 - 0.22 * u)
        if fade <= 0.06:
            continue
        r = 58.0 + u * 215.0
        sw = max(3.4, 12.0 - 5.5 * u)
        if front:
            out.append(
                f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{r:.1f}" stroke="{INK}" stroke-width="{sw + 5:.1f}" opacity="{fade * 0.20:.3f}"/>'
                f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{r:.1f}" stroke="{accent}" stroke-width="{sw + 2.5:.1f}" opacity="{fade * 0.72:.3f}"/>'
                f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{r:.1f}" stroke="{col}" stroke-width="{sw * 0.72:.1f}" opacity="{fade * 0.94:.3f}"/>'
            )
        else:
            a0, a1 = math.radians(-48), math.radians(38)
            x0, y0 = ox + r * math.cos(a0), oy + r * math.sin(a0)
            x1, y1 = ox + r * math.cos(a1), oy + r * math.sin(a1)
            d = f"M{x0:.1f} {y0:.1f} A{r:.1f} {r:.1f} 0 0 1 {x1:.1f} {y1:.1f}"
            out.append(
                f'<path d="{d}" stroke="{INK}" stroke-width="{sw + 5:.1f}" opacity="{fade * 0.22:.3f}"/>'
                f'<path d="{d}" stroke="{accent}" stroke-width="{sw + 2.8:.1f}" opacity="{fade * 0.76:.3f}"/>'
                f'<path d="{d}" stroke="{col}" stroke-width="{sw * 0.78:.1f}" opacity="{fade * 0.95:.3f}"/>'
            )
    out.append("</g>")
    return "".join(out)


def _earth_clod_burst(cx: float, cy: float, intensity: float, scale: float = 0.62, upward: bool = True) -> str:
    """Flying terracotta/umber earth clods + golden impact spark chips (restrained by MAX_DUST_SCALE)."""
    if intensity <= 0.05:
        return ""
    scale = min(MAX_DUST_SCALE, _safe_scale(scale, 0.58))
    if _AERIAL_CTX_VIEW in _AERIAL_VIEWS:
        return _aerial_vapor_motes(cx, cy, intensity, scale=scale)
    out = [f'<g opacity="{min(0.96, intensity):.3f}">']
    specs = [
        (-74, -84, 15, 10, -28),
        (-30, -124, 19, 13, 18),
        (26, -134, 17, 11, -14),
        (76, -98, 15, 10, 34),
        (102, -48, 13, 9, -40),
        (-96, -42, 12, 9, 42),
        (48, -72, 11, 8, 22),
    ]
    for dx, dy, rx, ry, rot in specs:
        y_dir = 1.0 if upward else 0.55
        px = cx + dx * scale * (0.45 + 0.62 * intensity)
        py = cy + dy * y_dir * scale * (0.40 + 0.68 * intensity)
        rxs, rys = rx * scale, ry * scale
        d = (
            f"M{px - rxs:.1f} {py:.1f} L{px - rxs * 0.35:.1f} {py - rys:.1f} "
            f"L{px + rxs * 0.75:.1f} {py - rys * 0.65:.1f} L{px + rxs:.1f} {py + rys * 0.35:.1f} "
            f"L{px + rxs * 0.15:.1f} {py + rys:.1f} L{px - rxs * 0.70:.1f} {py + rys * 0.60:.1f} Z"
        )
        out.append(
            f'<g transform="rotate({rot} {px:.1f} {py:.1f})">'
            f'<path d="{d}" fill="{EARTH_MID}" stroke="{SEPIA}" stroke-width="3.4" stroke-linejoin="round"/>'
            f'<path d="M{px - rxs * 0.3:.1f} {py - rys * 0.5:.1f} L{px + rxs * 0.4:.1f} {py - rys * 0.3:.1f}" '
            f'stroke="{DUST_BASE}" stroke-width="2.6" stroke-linecap="round"/></g>'
        )
    out.append("</g>")
    return "".join(out)


def _shatter_cracks(cx: float, cy: float, intensity: float, scale: float = 1.0, thunder: bool = False) -> str:
    """Perspective-foreshortened earthen ground shatter cracks + shock ring + optional Vajra lightning."""
    if intensity <= 0.05:
        return ""
    if _AERIAL_CTX_VIEW in _AERIAL_VIEWS:
        return _aerial_pressure_rift(cx, cy, intensity, scale=scale, thunder=thunder)
    s = scale * (0.62 + 0.42 * intensity)
    ring_col = VAJRA_BLUE if thunder else AMBER
    core_col = VAJRA_LIGHT if thunder else BUTTER
    out = [f'<g opacity="{min(0.95, intensity):.3f}">']
    out.append(
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{165 * s:.1f}" ry="{34 * s:.1f}" '
        f'fill="none" stroke="{ring_col}" stroke-width="8.5" opacity="0.75"/>'
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{122 * s:.1f}" ry="{24 * s:.1f}" '
        f'fill="none" stroke="{core_col}" stroke-width="4.5" opacity="0.92"/>'
    )
    angles = (-168, -140, -106, -68, -32, -8, 18, 48, 146)
    for idx, deg in enumerate(angles):
        r = math.radians(deg)
        L = (94.0 + (idx % 3) * 32.0) * s
        x1 = cx + math.cos(r) * L * 0.46
        y1 = cy + math.sin(r) * L * 0.16 + (6 if idx % 2 else -5) * s
        x2 = cx + math.cos(r) * L
        y2 = cy + math.sin(r) * L * 0.24
        out.append(
            f'<path d="M{cx:.1f} {cy:.1f} L{x1:.1f} {y1:.1f} L{x2:.1f} {y2:.1f}" '
            f'fill="none" stroke="{SEPIA}" stroke-width="4.6" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    if thunder:
        for dx, h_b in ((-110, -145), (105, -155), (0, -175)):
            bx = cx + dx * s
            by = cy + h_b * s
            out.append(
                f'<path d="M{cx + dx * 0.32 * s:.1f} {cy:.1f} L{bx - 18 * s:.1f} {cy + h_b * 0.45 * s:.1f} '
                f'L{bx + 14 * s:.1f} {cy + h_b * 0.62 * s:.1f} L{bx:.1f} {by:.1f}" '
                f'fill="none" stroke="{VAJRA_BLUE}" stroke-width="9.5" stroke-linecap="round" stroke-linejoin="round" opacity="0.85"/>'
                f'<path d="M{cx + dx * 0.32 * s:.1f} {cy:.1f} L{bx - 18 * s:.1f} {cy + h_b * 0.45 * s:.1f} '
                f'L{bx + 14 * s:.1f} {cy + h_b * 0.62 * s:.1f} L{bx:.1f} {by:.1f}" '
                f'fill="none" stroke="{VAJRA_LIGHT}" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round"/>'
            )
    out.append("</g>")
    return "".join(out)


def _impact_burst(cx: float, cy: float, radius: float, intensity: float, outer: str = FLAME, inner: str = GOLD_HI) -> str:
    """Crisp cut-paper starburst at a bite, gore, or ram impact point."""
    if intensity <= 0.05:
        return ""
    r_eff = radius * (0.55 + 0.48 * intensity)
    pts_o, pts_i = [], []
    n = 10
    for i in range(n * 2):
        a = i * math.pi / n
        ro = r_eff * (1.0 if i % 2 == 0 else 0.44)
        ri = r_eff * (0.64 if i % 2 == 0 else 0.28)
        pts_o.append(f"{cx + ro * math.cos(a):.1f} {cy + ro * math.sin(a):.1f}")
        pts_i.append(f"{cx + ri * math.cos(a + 0.14):.1f} {cy + ri * math.sin(a + 0.14):.1f}")
    return (
        f'<g opacity="{min(0.96, intensity):.3f}">'
        f'<path d="M{" L".join(pts_o)} Z" fill="{outer}" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>'
        f'<path d="M{" L".join(pts_i)} Z" fill="{inner}" stroke="none"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r_eff * 0.22:.1f}" fill="{CREAM}" stroke="none"/></g>'
    )


def _wind_blades(cx: float, cy: float, intensity: float, scale: float = 1.0, col: str = GOLD_HI, accent: str = AMBER) -> str:
    """Sweeping golden wind-vortex streaks & tapered crescent gale blades."""
    if intensity <= 0.05:
        return ""
    out = [f'<g opacity="{min(0.94, intensity):.3f}">']
    for dx, dy, r, a0, a1, th in (
        (85, -75, 118, -50, 42, 22),
        (135, 12, 142, -44, 50, 28),
        (72, 86, 108, -36, 46, 20),
    ):
        out.append(_crescent_arc(cx + dx * scale, cy + dy * scale, r * scale, a0, a1, th * scale, accent, col, CREAM))
    for dy, ln in ((-145, 220), (-55, 260), (42, 235), (125, 190)):
        y = cy + dy * scale
        out.append(
            f'<path d="M{cx - 40 * scale:.1f} {y:.1f} Q{cx - (40 + ln * 0.5) * scale:.1f} {y - 12 * scale:.1f} '
            f'{cx - (40 + ln) * scale:.1f} {y + 6 * scale:.1f}" fill="none" stroke="{BUTTER}" stroke-width="5.2" stroke-linecap="round" opacity="0.80"/>'
        )
    out.append("</g>")
    return "".join(out)


def _speed_lines(cx: float, cy: float, intensity: float, front: bool = False, col: str = BUTTER) -> str:
    """Crisp folk-art tapered motion streaks."""
    if intensity <= 0.05:
        return ""
    out = [f'<g opacity="{min(0.86, intensity):.3f}" fill="none" stroke-linecap="round">']
    if front:
        for i in range(12):
            a = math.radians(i * 30 + 12)
            r0 = 225.0 + (i % 2) * 28.0
            r1 = r0 + 100.0 + (i % 3) * 22.0
            out.append(
                f'<path d="M{cx + r0 * math.cos(a):.1f} {cy + r0 * math.sin(a):.1f} '
                f'L{cx + r1 * math.cos(a):.1f} {cy + r1 * math.sin(a):.1f}" '
                f'stroke="{AMBER if i % 2 else col}" stroke-width="{5.5 if i % 2 else 3.8}"/>'
            )
    else:
        for i, (dx, dy, ln) in enumerate((
            (-180, -140, 175), (-215, -58, 215), (-195, 26, 195), (-170, 96, 155), (-145, -98, 145),
        )):
            out.append(
                f'<path d="M{cx + dx:.1f} {cy + dy:.1f} H{cx + dx - ln:.1f}" '
                f'stroke="{AMBER if i % 2 else col}" stroke-width="{5.6 if i == 1 else 4.0}"/>'
            )
    out.append("</g>")
    return "".join(out)


# ---------------------------------------------------------------------------
# 4b. CINEMA-GRADE MOUNTED COMBAT FX & SADDLE-LOCKED DIVINE RIDERS
# ---------------------------------------------------------------------------
def _warm_impact_sparks(
    cx: float,
    cy: float,
    intensity: float,
    scale: float = 1.0,
    count: int = 8,
) -> str:
    """Crisp warm-gold & vermilion starburst flash, 12 Hz on-twos tapered rays & diamond ember motes."""
    inten = _clamp01(_safe_num(intensity, 0.0))
    if inten <= 0.06:
        return ""
    cx = _safe_num(cx, 0.0)
    cy = _safe_num(cy, 0.0)
    op = min(0.98, inten)
    s = _safe_scale(scale, 1.0) * (0.68 + 0.44 * inten)
    _, step_idx = _on_twos_phase(_ACTIVE_PHASE)
    rot_jitter = (step_idx % 3) * 11.0
    n_rays = max(4, min(12, int(count)))
    out = [f'<g data-layer="warm_impact_sparks" opacity="{op:.3f}">']
    # Soft warm-vermilion outer aura ring + crisp 8-point golden inner starburst
    out.append(
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{34.0 * s:.1f}" fill="{VERMILION}" opacity="0.28" stroke="none"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{24.0 * s:.1f}" fill="{VERMILION}" stroke="{INK}" stroke-width="3.0" opacity="0.88"/>'
    )
    star_pts = []
    for k in range(16):
        a_k = math.radians(k * 22.5 + rot_jitter * 0.6)
        rk = (22.0 if k % 2 == 0 else 10.5) * s
        star_pts.append(f"{cx + rk * math.cos(a_k):.1f} {cy + rk * math.sin(a_k):.1f}")
    out.append(
        f'<path d="M{" L".join(star_pts)} Z" fill="{GOLD_HI}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{8.0 * s:.1f}" fill="{BUTTER}" stroke="none"/>'
    )
    for i in range(n_rays):
        ang = math.radians(i * (360.0 / n_rays) + 16.0 + rot_jitter)
        ca, sa = math.cos(ang), math.sin(ang)
        r0 = (19.0 + (i % 2) * 9.0) * s
        r1 = (64.0 + ((i + step_idx) % 3) * 24.0) * s
        nx, ny = -sa, ca
        w = (7.2 if i % 2 == 0 else 4.8) * s
        x0, y0 = cx + r0 * ca, cy + r0 * sa
        x1, y1 = cx + r1 * ca, cy + r1 * sa
        xm, ym = cx + (r0 + (r1 - r0) * 0.34) * ca, cy + (r0 + (r1 - r0) * 0.34) * sa
        col = VERMILION_HI if i % 2 == 0 else GOLD_HI
        out.append(
            f'<path d="M{x0:.1f} {y0:.1f} L{xm + nx * w:.1f} {ym + ny * w:.1f} '
            f'L{x1:.1f} {y1:.1f} L{xm - nx * w:.1f} {ym - ny * w:.1f} Z" '
            f'fill="{col}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
        )
        # Crisp offset secondary needle-spark between primary rays
        ang2 = ang + math.radians(180.0 / n_rays)
        c2, s2 = math.cos(ang2), math.sin(ang2)
        na, nb = 28.0 * s, (48.0 + (i % 2) * 14.0) * s
        out.append(
            f'<line x1="{cx + na * c2:.1f}" y1="{cy + na * s2:.1f}" '
            f'x2="{cx + nb * c2:.1f}" y2="{cy + nb * s2:.1f}" '
            f'stroke="{AMBER if i % 2 == 0 else VERMILION}" stroke-width="{3.0 * s:.1f}" stroke-linecap="round"/>'
        )
        # Crisp floating 4-point diamond ember just beyond tip
        ex, ey = cx + (r1 + 15.0 * s) * ca, cy + (r1 + 15.0 * s) * sa
        er = (5.8 if i % 2 == 0 else 4.2) * s
        out.append(
            f'<path d="M{ex:.1f} {ey - er:.1f} L{ex + er * 0.82:.1f} {ey:.1f} '
            f'L{ex:.1f} {ey + er:.1f} L{ex - er * 0.82:.1f} {ey:.1f} Z" '
            f'fill="{BUTTER if i % 2 else VERMILION}" stroke="{INK}" stroke-width="1.2"/>'
        )
    out.append("</g>")
    return "".join(out)


def _ground_dust_burst(cx: float, cy: float, intensity: float, scale: float = 0.60, dir_sign: float = -1.0) -> str:
    """Low-profile warm-ochre ground dust & pebble burst (strictly capped at MAX_DUST_SCALE = 0.65 so hooves/paws stay crisp)."""
    if intensity <= 0.05:
        return ""
    clamped_scale = min(MAX_DUST_SCALE, _safe_scale(scale, 0.58))
    if _AERIAL_CTX_VIEW in _AERIAL_VIEWS or _AERIAL_CTX_VIEW in _BIRDSEYE_VIEWS:
        return _aerial_cloud_spray_puff(cx, cy, intensity, scale=clamped_scale * 0.85)
    s = clamped_scale * (0.72 + 0.28 * intensity)
    op = min(0.84, intensity * 0.86)
    base_y = cy + 6.0 * s
    # Flat ground-hugging warm-ochre dust ribbon (low vertical profile so hooves & ankles stay 100% clear)
    w_main = 96.0 * s
    h_main = 16.0 * s
    d_main = (
        f"M{cx - w_main:.1f} {base_y + 4 * s:.1f} "
        f"Q{cx - w_main * 0.55:.1f} {base_y - h_main * 1.15:.1f} {cx:.1f} {base_y - h_main * 0.65:.1f} "
        f"Q{cx + w_main * 0.55:.1f} {base_y - h_main * 1.05:.1f} {cx + w_main:.1f} {base_y + 4 * s:.1f} "
        f"Q{cx:.1f} {base_y + 13 * s:.1f} {cx - w_main:.1f} {base_y + 4 * s:.1f} Z"
    )
    tx = cx + dir_sign * 74.0 * s
    ty = base_y - 2.0 * s
    d_trail = (
        f"M{tx - 54 * s:.1f} {ty + 4 * s:.1f} "
        f"Q{tx:.1f} {ty - 15 * s:.1f} {tx + 54 * s:.1f} {ty + 4 * s:.1f} "
        f"Q{tx:.1f} {ty + 10 * s:.1f} {tx - 54 * s:.1f} {ty + 4 * s:.1f} Z"
    )
    # Crisp sweeping warm-ochre ground wisps & tiny low pebbles (staying strictly below ankle height)
    wisps = (
        f'<path d="M{cx - 72 * s:.1f} {base_y - 3 * s:.1f} Q{cx - 24 * s:.1f} {base_y - 16 * s:.1f} {cx + 28 * s:.1f} {base_y - 6 * s:.1f}" '
        f'fill="none" stroke="{CREAM}" stroke-width="{3.4 * s:.1f}" stroke-linecap="round" opacity="0.72"/>'
        f'<path d="M{tx - 34 * s:.1f} {ty - 2 * s:.1f} Q{tx + dir_sign * 16 * s:.1f} {ty - 14 * s:.1f} {tx + dir_sign * 56 * s:.1f} {ty - 5 * s:.1f}" '
        f'fill="none" stroke="{DUST_RIM}" stroke-width="{2.6 * s:.1f}" stroke-linecap="round" opacity="0.62"/>'
    )
    pebbles = "".join(
        f'<ellipse cx="{cx + (px * dir_sign) * s:.1f}" cy="{base_y + py * s:.1f}" '
        f'rx="{rx * s:.1f}" ry="{ry * s:.1f}" fill="{EARTH_MID if k % 2 == 0 else DUST_SHADE}" '
        f'stroke="{SEPIA}" stroke-width="1.8" opacity="0.82"/>'
        for k, (px, py, rx, ry) in enumerate((
            (58, -10, 6.2, 3.8),
            (94, -14, 5.2, 3.2),
            (126, -7, 4.4, 2.8),
            (-64, -8, 5.0, 3.0),
            (36, 4, 4.8, 2.6),
        ))
    )
    return (
        f'<g data-layer="low_profile_dust_burst" opacity="{op:.3f}">'
        f'<path d="{d_trail}" fill="{DUST_SHADE}" stroke="{DUST_RIM}" stroke-width="3.2" stroke-linejoin="round" opacity="0.78"/>'
        f'<path d="{d_main}" fill="{DUST_BASE}" stroke="{DUST_RIM}" stroke-width="3.6" stroke-linejoin="round"/>'
        f"{wisps}{pebbles}</g>"
    )


def _wing_wash_burst(
    cx: float,
    cy: float,
    intensity: float,
    scale: float = 0.62,
    col: str = GOLD_HI,
    accent: str = DUST_BASE,
    front: bool = False,
) -> str:
    """Low-profile warm-ochre & golden aerial wing-wash ribbons (capped at MAX_DUST_SCALE = 0.65 so talons/legs stay crisp)."""
    if intensity <= 0.05:
        return ""
    clamped_scale = min(MAX_DUST_SCALE, _safe_scale(scale, 0.60))
    s = clamped_scale * (0.74 + 0.28 * intensity)
    op = min(0.86, intensity * 0.88)
    out = [f'<g data-layer="low_profile_wing_wash" opacity="{op:.3f}" fill="none" stroke-linecap="round">']
    if front:
        for sg in (-1, 1):
            out.append(
                f'<path d="M{cx + sg * 68 * s:.1f} {cy:.1f} Q{cx + sg * 142 * s:.1f} {cy + 14 * s:.1f} {cx + sg * 212 * s:.1f} {cy - 8 * s:.1f}" '
                f'stroke="{accent}" stroke-width="{7.2 * s:.1f}" opacity="0.76"/>'
                f'<path d="M{cx + sg * 82 * s:.1f} {cy + 10 * s:.1f} Q{cx + sg * 150 * s:.1f} {cy + 22 * s:.1f} {cx + sg * 204 * s:.1f} {cy + 6 * s:.1f}" '
                f'stroke="{col}" stroke-width="{4.2 * s:.1f}" opacity="0.88"/>'
            )
    else:
        for k, (x0, y0, mx, my, x1, y1, sw, c) in enumerate((
            (-165, 8, -45, 22, 95, 6, 7.6, accent),
            (-140, 18, -20, 28, 118, 14, 4.8, col),
            (-195, -4, -95, 8, 12, -2, 3.8, BUTTER),
        )):
            out.append(
                f'<path d="M{cx + x0 * s:.1f} {cy + y0 * s:.1f} '
                f'Q{cx + mx * s:.1f} {cy + my * s:.1f} {cx + x1 * s:.1f} {cy + y1 * s:.1f}" '
                f'stroke="{c}" stroke-width="{sw * s:.1f}" opacity="{0.86 - k * 0.12:.2f}"/>'
            )
    out.append("</g>")
    return "".join(out)


def _golden_slipstream(cx: float, cy: float, intensity: float, scale: float = 1.0, front: bool = False) -> str:
    """Aerodynamic golden-butter & amber slipstream ribbons for Vishnu-Garuda banking dive."""
    if intensity <= 0.05:
        return ""
    s = scale
    out = [f'<g opacity="{min(0.92, intensity):.3f}" fill="none" stroke-linecap="round">']
    if front:
        for sg in (-1, 1):
            for k, (r0, r1, y_off, col, sw) in enumerate((
                (125, 295, -95, GOLD_HI, 7.5),
                (155, 330, -20, AMBER, 6.2),
                (115, 270, 62, BUTTER, 5.4),
            )):
                out.append(
                    f'<path d="M{cx + sg * r0 * s:.1f} {cy + y_off * s:.1f} '
                    f'Q{cx + sg * (r0 + r1) * 0.52 * s:.1f} {cy + (y_off - 42) * s:.1f} '
                    f'{cx + sg * r1 * s:.1f} {cy + (y_off - 96) * s:.1f}" '
                    f'stroke="{col}" stroke-width="{sw * s:.1f}" opacity="{0.86 - k * 0.12:.2f}"/>'
                )
    else:
        ribbons = (
            (-240, -188, -50, -148, 170, -110, GOLD_HI, 8.2),
            (-285, -96, -75, -72, 130, -40, BUTTER, 6.4),
            (-265, 22, -60, 42, 145, 76, AMBER, 7.4),
            (-215, 118, -20, 128, 155, 142, GOLD_HI, 5.6),
        )
        for x0, y0, mx, my, x1, y1, col, sw in ribbons:
            out.append(
                f'<path d="M{cx + x0 * s:.1f} {cy + y0 * s:.1f} '
                f'Q{cx + mx * s:.1f} {cy + my * s:.1f} {cx + x1 * s:.1f} {cy + y1 * s:.1f}" '
                f'stroke="{INK}" stroke-width="{(sw + 3.0) * s:.1f}" opacity="0.20"/>'
                f'<path d="M{cx + x0 * s:.1f} {cy + y0 * s:.1f} '
                f'Q{cx + mx * s:.1f} {cy + my * s:.1f} {cx + x1 * s:.1f} {cy + y1 * s:.1f}" '
                f'stroke="{col}" stroke-width="{sw * s:.1f}" opacity="0.88"/>'
            )
    out.append("</g>")
    return "".join(out)


def _vajra_thunder_strike(
    ox: float,
    oy: float,
    tx: float,
    ty: float,
    intensity: float,
    scale: float = 1.0,
) -> str:
    """Forked warm-amber & sunlit-butter Vajra lightning strike arcing cleanly from Indra's Vajra."""
    if intensity <= 0.06:
        return ""
    s = _safe_scale(scale, 1.0)
    dx, dy = tx - ox, ty - oy
    mx1 = ox + dx * 0.28 + 20.0 * s
    my1 = oy + dy * 0.20 - 26.0 * s
    mx2 = ox + dx * 0.56 - 16.0 * s
    my2 = oy + dy * 0.52 + 16.0 * s
    mx3 = ox + dx * 0.80 + 16.0 * s
    my3 = oy + dy * 0.78 - 14.0 * s
    main_d = f"M{ox:.1f} {oy:.1f} L{mx1:.1f} {my1:.1f} L{mx2:.1f} {my2:.1f} L{mx3:.1f} {my3:.1f} L{tx:.1f} {ty:.1f}"
    fork1_d = f"M{mx1:.1f} {my1:.1f} L{mx1 + 42 * s:.1f} {my1 - 36 * s:.1f} L{mx1 + 76 * s:.1f} {my1 - 18 * s:.1f}"
    fork2_d = f"M{mx2:.1f} {my2:.1f} L{mx2 + 44 * s:.1f} {my2 + 34 * s:.1f} L{mx2 + 72 * s:.1f} {my2 + 22 * s:.1f}"
    fork3_d = f"M{mx3:.1f} {my3:.1f} L{mx3 + 28 * s:.1f} {my3 - 30 * s:.1f}"
    corona = (
        f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{22.0 * s:.1f}" fill="{FLAME}" opacity="0.28" stroke="none"/>'
        f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{13.5 * s:.1f}" fill="{AMBER}" opacity="0.58" stroke="none"/>'
        f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="{7.5 * s:.1f}" fill="{BUTTER}" opacity="0.92" stroke="none"/>'
    )
    return (
        f'<g data-layer="vajra_lightning_arc" opacity="{min(0.96, intensity):.3f}" fill="none" stroke-linecap="round" stroke-linejoin="round">'
        f"{corona}"
        f'<path d="{main_d}" stroke="{INK}" stroke-width="{19.0 * s:.1f}" opacity="0.22"/>'
        f'<path d="{main_d}" stroke="{FLAME}" stroke-width="{15.0 * s:.1f}" opacity="0.68"/>'
        f'<path d="{main_d}" stroke="{AMBER}" stroke-width="{10.8 * s:.1f}" opacity="0.92"/>'
        f'<path d="{main_d}" stroke="{GOLD_HI}" stroke-width="{6.8 * s:.1f}" opacity="0.96"/>'
        f'<path d="{main_d}" stroke="{BUTTER}" stroke-width="{3.4 * s:.1f}"/>'
        f'<path d="{fork1_d}" stroke="{AMBER}" stroke-width="{8.2 * s:.1f}" opacity="0.86"/>'
        f'<path d="{fork1_d}" stroke="{GOLD_HI}" stroke-width="{4.8 * s:.1f}" opacity="0.92"/>'
        f'<path d="{fork1_d}" stroke="{BUTTER}" stroke-width="{2.4 * s:.1f}"/>'
        f'<path d="{fork2_d}" stroke="{FLAME}" stroke-width="{7.0 * s:.1f}" opacity="0.78"/>'
        f'<path d="{fork2_d}" stroke="{GOLD_HI}" stroke-width="{4.0 * s:.1f}" opacity="0.90"/>'
        f'<path d="{fork2_d}" stroke="{BUTTER}" stroke-width="{2.2 * s:.1f}"/>'
        f'<path d="{fork3_d}" stroke="{AMBER}" stroke-width="{5.6 * s:.1f}" opacity="0.82"/>'
        f'<path d="{fork3_d}" stroke="{BUTTER}" stroke-width="{2.2 * s:.1f}"/>'
        f"</g>"
        + _warm_impact_sparks(tx, ty, intensity * 0.88, scale=0.66 * s, count=6)
    )


def _horn_shockwave_cone(cx: float, cy: float, intensity: float, scale: float = 1.0, front: bool = False) -> str:
    """Thunderous kinetic horn-charge shockwave cone ahead of Nandi's lowered horns."""
    if intensity <= 0.06:
        return ""
    s = scale
    out = [f'<g data-layer="horn_charge_shockwave" opacity="{min(0.95, intensity):.3f}" fill="none" stroke-linecap="round">']
    if front:
        # Unobstructed twin side-flaring shockwave brackets + outer kinetic halo so Nandi's eyes & muzzle stay 100% clear!
        for sg in (-1, 1):
            for i, (r, col, sw) in enumerate(((142, VERMILION, 10.5), (184, AMBER, 8.2), (224, GOLD_HI, 5.8))):
                a0 = math.radians(-52 if sg > 0 else 128)
                a1 = math.radians(46 if sg > 0 else 232)
                x0, y0 = cx + r * s * math.cos(a0), cy + r * s * math.sin(a0)
                x1, y1 = cx + r * s * math.cos(a1), cy + r * s * math.sin(a1)
                d = f"M{x0:.1f} {y0:.1f} A{r * s:.1f} {r * s:.1f} 0 0 1 {x1:.1f} {y1:.1f}"
                out.append(
                    f'<path d="{d}" stroke="{INK}" stroke-width="{(sw + 3.4) * s:.1f}" opacity="{0.20 - i * 0.04:.2f}"/>'
                    f'<path d="{d}" stroke="{col}" stroke-width="{sw * s:.1f}" opacity="{0.90 - i * 0.16:.2f}"/>'
                )
        out.append(
            f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{246 * s:.1f}" stroke="{BUTTER}" '
            f'stroke-width="{3.6 * s:.1f}" stroke-dasharray="28 18" opacity="0.58"/>'
        )
    else:
        # Sweeping translucent Mach-cone wedge + 4 concentric shockwave arcs + radial pressure streaks
        cone_d = (
            f"M{cx - 12 * s:.1f} {cy:.1f} "
            f"L{cx + 188 * s:.1f} {cy - 134 * s:.1f} "
            f"Q{cx + 236 * s:.1f} {cy:.1f} {cx + 188 * s:.1f} {cy + 134 * s:.1f} Z"
        )
        out.append(f'<path d="{cone_d}" fill="{GOLD_HI}" stroke="none" opacity="0.18"/>')
        for i, (r, col, sw, dx) in enumerate((
            (84, VERMILION, 13.0, 0.0),
            (122, AMBER, 10.5, 22.0),
            (162, GOLD_HI, 7.8, 44.0),
            (198, BUTTER, 4.8, 64.0),
        )):
            x_c = cx + dx * s
            a0, a1 = math.radians(-56), math.radians(56)
            x0, y0 = x_c + r * s * math.cos(a0), cy + r * s * math.sin(a0)
            x1, y1 = x_c + r * s * math.cos(a1), cy + r * s * math.sin(a1)
            d = f"M{x0:.1f} {y0:.1f} A{r * s:.1f} {r * s:.1f} 0 0 1 {x1:.1f} {y1:.1f}"
            out.append(
                f'<path d="{d}" stroke="{INK}" stroke-width="{(sw + 4.2) * s:.1f}" opacity="0.22"/>'
                f'<path d="{d}" stroke="{col}" stroke-width="{sw * s:.1f}" opacity="{0.94 - i * 0.13:.2f}"/>'
            )
        for ang_d in (-38, -16, 16, 38):
            ra = math.radians(ang_d)
            out.append(
                f'<path d="M{cx + 52 * s * math.cos(ra):.1f} {cy + 52 * s * math.sin(ra):.1f} '
                f'L{cx + 206 * s * math.cos(ra):.1f} {cy + 206 * s * math.sin(ra):.1f}" '
                f'stroke="{BUTTER}" stroke-width="{3.6 * s:.1f}" opacity="0.78"/>'
            )
    out.append("</g>")
    return "".join(out)


def _weapon_thrust_wake(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    intensity: float,
    outer_col: str = VERMILION,
    inner_col: str = GOLD_HI,
    phase: Optional[float] = None,
) -> str:
    """12 Hz on-twos tapered warm-crayon weapon-thrust smear ribbon & leading crescent arc."""
    if intensity <= 0.06:
        return ""
    _, step_idx = _on_twos_phase(phase)
    dx, dy = x1 - x0, y1 - y0
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln, dx / ln
    xm, ym = x0 + dx * 0.72, y0 + dy * 0.72
    pulse = 1.05 if (step_idx % 2 == 0) else 0.94
    w_o = 21.0 * (0.64 + 0.38 * intensity) * pulse
    w_i = 10.0 * (0.64 + 0.38 * intensity) * pulse
    dash_pat = "16 8 6 7" if (step_idx % 2 == 0) else "12 9 8 7"
    tip_arc_d = (
        f"M{xm + nx * (w_o * 1.15):.1f} {ym + ny * (w_o * 1.15):.1f} "
        f"Q{x1 + dx * 0.08:.1f} {y1 + dy * 0.08:.1f} "
        f"{xm - nx * (w_o * 1.15):.1f} {ym - ny * (w_o * 1.15):.1f}"
    )
    return (
        f'<g data-layer="weapon_thrust_smear_12hz" data-on-twos-step="{step_idx}" opacity="{min(0.95, intensity):.3f}">'
        f'<path d="M{x0:.1f} {y0:.1f} L{xm + nx * w_o:.1f} {ym + ny * w_o:.1f} L{x1:.1f} {y1:.1f} '
        f'L{xm - nx * w_o:.1f} {ym - ny * w_o:.1f} Z" fill="{outer_col}" stroke="{INK}" stroke-width="2.6" opacity="0.80"/>'
        f'<path d="M{x0 + dx * 0.16:.1f} {y0 + dy * 0.16:.1f} L{xm + nx * w_i:.1f} {ym + ny * w_i:.1f} L{x1:.1f} {y1:.1f} '
        f'L{xm - nx * w_i:.1f} {ym - ny * w_i:.1f} Z" fill="{inner_col}" stroke="none" opacity="0.94"/>'
        f'<path d="M{x0 + dx * 0.25:.1f} {y0 + dy * 0.25:.1f} L{x1:.1f} {y1:.1f}" '
        f'stroke="{BUTTER}" stroke-width="3.8" stroke-linecap="round"/>'
        f'<path d="{tip_arc_d}" fill="none" stroke="{CREAM}" stroke-width="3.2" '
        f'stroke-linecap="round" stroke-dasharray="{dash_pat}" opacity="0.86"/>'
        f"</g>"
    )


def _resolve_rider(species: str, rider: Optional[str]) -> Optional[str]:
    """Resolve rider name: 'auto' -> canonical hero deity for the 5 mounted combat vahanas."""
    if rider is None:
        return None
    r = str(rider).strip().lower()
    if r in ("", "none", "off", "false", "riderless"):
        return None
    if r in ("auto", "default", "true", "canonical"):
        return _CANONICAL_RIDERS.get(species)
    return _RIDER_ALIASES.get(r, r)


def _deity_halo(cx: float, cy: float, r: float, col: str = GOLD_HI) -> str:
    return (
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{col}" opacity="0.34" stroke="{GOLD}" stroke-width="3.2"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * 0.72:.1f}" fill="{BUTTER}" opacity="0.46" stroke="none"/>'
    )


def _deity_head_crown(
    cx: float,
    cy: float,
    skin: str,
    crown_col: str = GOLD,
    tilak_col: str = VERMILION,
    front: bool = False,
    shiva_jatas: bool = False,
    peacock_crest: bool = False,
    hair_col: str = "#382230",
) -> str:
    """Compact warm-crayon deity head with expressive eyes, tilak, and crown/jatamukuta."""
    out = [f'<g transform="translate({cx:.1f} {cy:.1f})">']
    if shiva_jatas:
        # Matted jatamukuta topknot + crescent moon
        out.append(
            f'<path d="M-26 -14 Q-32 -54 0 -64 Q32 -54 26 -14 Z" fill="{SHIVA_HAIR}" stroke="{INK}" stroke-width="4.4"/>'
            f'<path d="M-18 -46 Q0 -80 18 -46 Q0 -56 -18 -46 Z" fill="{SHIVA_HAIR}" stroke="{INK}" stroke-width="4.0"/>'
            f'<path d="M-14 -52 Q-2 -68 14 -54 Q2 -58 -14 -52 Z" fill="{CREAM}" stroke="{INK}" stroke-width="2.2"/>'
            f'<path d="M-24 -8 Q-36 16 -22 34 M24 -8 Q36 16 22 34" fill="none" stroke="{SHIVA_HAIR}" stroke-width="7.0" stroke-linecap="round"/>'
        )
    else:
        # Flowing dark-plum hair behind head + ornate golden kirita-mukuta crown
        if not front:
            out.append(
                f'<path d="M-14 -20 Q-44 -10 -46 28 Q-24 26 -12 8 Z" fill="{hair_col}" stroke="{INK}" stroke-width="4.2"/>'
            )
        else:
            out.append(
                f'<path d="M-32 -10 Q-42 22 -28 38 L28 38 Q42 22 32 -10 Z" fill="{hair_col}" stroke="{INK}" stroke-width="4.2"/>'
            )
        out.append(
            f'<path d="M-26 -18 L-22 -48 L-10 -34 L0 -66 L10 -34 L22 -48 L26 -18 Z" '
            f'fill="{crown_col}" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
            f'<path d="M-24 -18 Q0 -26 24 -18" fill="none" stroke="{BUTTER}" stroke-width="3.6"/>'
            f'<circle cx="0" cy="-34" r="4.8" fill="{VERMILION}" stroke="{INK}" stroke-width="1.8"/>'
        )
        if peacock_crest:
            out.append(
                f'<path d="M0 -64 Q-12 -86 -4 -98 Q12 -88 0 -64 Z" fill="{EMERALD}" stroke="{INK}" stroke-width="2.6"/>'
                f'<circle cx="-3" cy="-84" r="4.0" fill="{GOLD_HI}" stroke="{INK}" stroke-width="1.6"/>'
            )
    # Face silhouette
    out.append(
        f'<ellipse cx="0" cy="4" rx="{25 if front else 23}" ry="26" fill="{skin}" stroke="{INK}" stroke-width="4.6"/>'
    )
    if front:
        out.append(
            f'<circle cx="-9" cy="2" r="3.2" fill="{INK_DEEP}" stroke="none"/>'
            f'<circle cx="9" cy="2" r="3.2" fill="{INK_DEEP}" stroke="none"/>'
            f'<path d="M-15 -6 L-4 -3 M15 -6 L4 -3" stroke="{INK}" stroke-width="3.0" stroke-linecap="round"/>'
            f'<path d="M-6 15 Q0 19 6 15" fill="none" stroke="{INK}" stroke-width="2.8" stroke-linecap="round"/>'
            f'<ellipse cx="0" cy="-8" rx="3.0" ry="6.2" fill="{tilak_col}" stroke="none"/>'
        )
    else:
        out.append(
            f'<circle cx="11" cy="2" r="3.3" fill="{INK_DEEP}" stroke="none"/>'
            f'<path d="M4 -6 L17 -3" stroke="{INK}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<path d="M8 15 Q14 17 18 14" fill="none" stroke="{INK}" stroke-width="2.8" stroke-linecap="round"/>'
            f'<ellipse cx="18" cy="-7" rx="2.6" ry="5.5" fill="{tilak_col}" stroke="none"/>'
        )
    # Gold kundala earrings
    out.append(
        f'<circle cx="{-24 if front else -12}" cy="12" r="5.5" fill="{GOLD}" stroke="{INK}" stroke-width="2.2"/>'
        + (f'<circle cx="24" cy="12" r="5.5" fill="{GOLD}" stroke="{INK}" stroke-width="2.2"/>' if front else "")
    )
    out.append("</g>")
    return "".join(out)


# ---------------------------------------------------------------------------
# 4B. v89 TRACK C+D: HAND-LOCKED WEAPON GRIPS & v80 KAVACHA / BANARASI PRIMITIVES
# ---------------------------------------------------------------------------
def _grip_palm_back(
    gx: float,
    gy: float,
    skin: str,
    rot_deg: float = 0.0,
    scale: float = 1.0,
    bangle_col: str = GOLD,
) -> str:
    """Back-of-palm heel + golden kankana wrist cuff drawn BEHIND the weapon shaft at (gx, gy)."""
    sc = max(0.55, min(1.6, _safe_scale(scale, 1.0)))
    return (
        f'<g data-layer="hand_grip_back" transform="translate({gx:.1f} {gy:.1f}) rotate({rot_deg:.1f}) scale({sc:.3f})">'
        f'<rect x="-13.5" y="-6.2" width="6.2" height="12.4" rx="2.6" fill="{bangle_col}" stroke="{INK}" stroke-width="2.4"/>'
        f'<ellipse cx="0.0" cy="0.0" rx="8.8" ry="8.0" fill="{skin}" stroke="{INK}" stroke-width="3.2"/>'
        f"</g>"
    )


def _grip_fingers_wrap(
    gx: float,
    gy: float,
    skin: str,
    rot_deg: float = 0.0,
    scale: float = 1.0,
    bangle_col: str = GOLD,
) -> str:
    """Curled 3-knuckle closed fingers + opposing thumb drawn IN FRONT OF the weapon shaft at (gx, gy)."""
    sc = max(0.55, min(1.6, _safe_scale(scale, 1.0)))
    sh = _mix(skin, UMBER, 0.16)
    return (
        f'<g data-layer="hand_grip_front" transform="translate({gx:.1f} {gy:.1f}) rotate({rot_deg:.1f}) scale({sc:.3f})">'
        f'<rect x="-5.8" y="-8.2" width="11.6" height="5.2" rx="2.5" fill="{skin}" stroke="{INK}" stroke-width="2.4"/>'
        f'<rect x="-6.0" y="-2.6" width="12.2" height="5.2" rx="2.5" fill="{skin}" stroke="{INK}" stroke-width="2.4"/>'
        f'<rect x="-5.4" y="3.0" width="10.8" height="5.0" rx="2.4" fill="{sh}" stroke="{INK}" stroke-width="2.4"/>'
        f'<path d="M-8.0 -5.2 Q-2.0 -10.8 5.2 -6.8 Q2.4 -2.2 -5.8 -1.8 Z" fill="{skin}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
        f'<path d="M-11.2 -5.2 L-11.2 5.2" stroke="{BUTTER}" stroke-width="2.2" stroke-linecap="round"/>'
        f"</g>"
    )


def _chakra_index_hand(
    gx: float,
    gy: float,
    skin: str,
    rot_deg: float = 0.0,
    scale: float = 1.0,
    bangle_col: str = GOLD,
) -> str:
    """Sculpted chakra-summoning hand with curled fingers and raised index finger at (gx, gy)."""
    sc = max(0.55, min(1.6, _safe_scale(scale, 1.0)))
    return (
        f'<g data-layer="chakra_index_hand" transform="translate({gx:.1f} {gy:.1f}) rotate({rot_deg:.1f}) scale({sc:.3f})">'
        f'<rect x="-8.5" y="7.0" width="17.0" height="5.4" rx="2.4" fill="{bangle_col}" stroke="{INK}" stroke-width="2.4"/>'
        f'<ellipse cx="0.0" cy="1.5" rx="8.4" ry="7.4" fill="{skin}" stroke="{INK}" stroke-width="3.0"/>'
        f'<path d="M-2.8 -3.0 L-2.6 -18.5 Q0.0 -21.5 2.8 -18.5 L3.0 -3.0 Z" fill="{skin}" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
        f'<ellipse cx="5.2" cy="1.8" rx="4.2" ry="3.2" fill="{skin}" stroke="{INK}" stroke-width="2.2"/>'
        f'<ellipse cx="-5.4" cy="2.2" rx="4.0" ry="3.2" fill="{skin}" stroke="{INK}" stroke-width="2.2"/>'
        f"</g>"
    )


def _v80_kavacha_cuirass(
    front: bool = False,
    style: str = "deva",
    primary: str = GOLD,
    highlight: str = GOLD_HI,
    shade: str = GOLD_DK,
    accent: str = CRIMSON,
) -> str:
    """v80 authentic Indian Kavacha / Varman chest cuirass, domed skandha pauldrons & jeweled kamarbandh."""
    if style == "devi":
        # Devi Shakti golden filigree corselet + lotus-petal pauldrons + Banarasi crimson silk
        if front:
            return (
                f'<g data-layer="v80_devi_kavacha">'
                f'<path d="M-32 -30 L-38 -96 Q0 -110 38 -96 L32 -30 Z" fill="{BANARASI_CRIMSON}" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
                f'<path d="M-28 -92 Q0 -102 28 -92 L24 -44 Q0 -34 -24 -44 Z" fill="{primary}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
                f'<path d="M-22 -84 Q0 -70 22 -84 M-20 -66 Q0 -54 20 -66" fill="none" stroke="{highlight}" stroke-width="3.2" stroke-linecap="round"/>'
                f'<circle cx="0" cy="-76" r="6.2" fill="{VERMILION}" stroke="{INK}" stroke-width="2.0"/>'
                f'<circle cx="0" cy="-76" r="2.6" fill="{BUTTER}" stroke="none"/>'
                # Lotus-petal skandha pauldrons
                f'<path d="M-46 -88 Q-36 -110 -20 -96 Q-28 -78 -44 -76 Z" fill="{highlight}" stroke="{INK}" stroke-width="3.4"/>'
                f'<path d="M46 -88 Q36 -110 20 -96 Q28 -78 44 -76 Z" fill="{highlight}" stroke="{INK}" stroke-width="3.4"/>'
                # Jeweled kamarbandh waist belt
                f'<path d="M-34 -34 Q0 -26 34 -34 L32 -24 Q0 -16 -32 -24 Z" fill="{primary}" stroke="{INK}" stroke-width="3.2"/>'
                f'<circle cx="0" cy="-25" r="5.2" fill="{VERMILION}" stroke="{INK}" stroke-width="1.8"/>'
                f"</g>"
            )
        return (
            f'<g data-layer="v80_devi_kavacha">'
            f'<path d="M-24 -22 L-22 -102 Q2 -114 26 -98 L22 -22 Z" fill="{BANARASI_CRIMSON}" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
            f'<path d="M-16 -96 Q4 -104 22 -94 L18 -40 Q2 -34 -16 -42 Z" fill="{primary}" stroke="{INK}" stroke-width="3.4"/>'
            f'<path d="M-12 -82 Q4 -74 18 -80 M-12 -64 Q4 -56 18 -62" fill="none" stroke="{highlight}" stroke-width="3.0" stroke-linecap="round"/>'
            f'<path d="M-18 -94 L20 -34" stroke="{highlight}" stroke-width="5.6" stroke-linecap="round"/>'
            f'<path d="M-4 -96 Q14 -112 28 -94 Q16 -76 -2 -82 Z" fill="{highlight}" stroke="{INK}" stroke-width="3.2"/>'
            f'<path d="M-24 -32 Q2 -24 24 -32 L22 -22 Q2 -16 -22 -22 Z" fill="{primary}" stroke="{INK}" stroke-width="3.2"/>'
            f'<circle cx="10" cy="-24" r="4.6" fill="{VERMILION}" stroke="{INK}" stroke-width="1.8"/>'
            f"</g>"
        )

    if style == "vishnu":
        # Vishnu Kaustubha-gem pectoral + domed skandha pauldrons + vanamala garland
        if front:
            return (
                f'<g data-layer="v80_vishnu_kavacha">'
                f'<path d="M-32 -28 L-36 -94 Q0 -108 36 -94 L32 -28 Z" fill="{VISHNU_SKIN}" stroke="{INK}" stroke-width="4.8"/>'
                f'<path d="M-28 -94 Q0 -62 28 -94" fill="none" stroke="{highlight}" stroke-width="7.2" stroke-linecap="round"/>'
                f'<path d="M-24 -86 Q0 -42 24 -86" fill="none" stroke="{VERMILION}" stroke-width="4.4" stroke-dasharray="6 4"/>'
                f'<polygon points="0,-78 7,-70 0,-62 -7,-70" fill="{VERMILION}" stroke="{INK}" stroke-width="2.0"/>'
                f'<circle cx="0" cy="-70" r="2.5" fill="{BUTTER}" stroke="none"/>'
                f'<path d="M-44 -86 Q-34 -106 -18 -94 Q-26 -78 -42 -76 Z" fill="{primary}" stroke="{INK}" stroke-width="3.2"/>'
                f'<path d="M44 -86 Q34 -106 18 -94 Q26 -78 42 -76 Z" fill="{primary}" stroke="{INK}" stroke-width="3.2"/>'
                f'<path d="M-34 -34 Q0 -26 34 -34 L32 -24 Q0 -16 -32 -24 Z" fill="{primary}" stroke="{INK}" stroke-width="3.2"/>'
                f'<circle cx="0" cy="-25" r="4.8" fill="{highlight}" stroke="{INK}" stroke-width="1.8"/>'
                f"</g>"
            )
        return (
            f'<g data-layer="v80_vishnu_kavacha">'
            f'<path d="M-24 -22 L-22 -98 Q2 -110 26 -96 L22 -22 Z" fill="{VISHNU_SKIN}" stroke="{INK}" stroke-width="4.8"/>'
            f'<path d="M-16 -92 Q4 -56 22 -88" fill="none" stroke="{highlight}" stroke-width="6.8" stroke-linecap="round"/>'
            f'<path d="M-12 -86 Q6 -42 20 -72" fill="none" stroke="{VERMILION}" stroke-width="4.0" stroke-dasharray="6 4"/>'
            f'<polygon points="10,-72 16,-65 10,-58 4,-65" fill="{VERMILION}" stroke="{INK}" stroke-width="1.8"/>'
            f'<path d="M-2 -94 Q14 -110 28 -92 Q16 -76 0 -80 Z" fill="{primary}" stroke="{INK}" stroke-width="3.2"/>'
            f'<path d="M-24 -32 Q2 -24 24 -32 L22 -22 Q2 -16 -22 -22 Z" fill="{primary}" stroke="{INK}" stroke-width="3.2"/>'
            f"</g>"
        )

    if style == "varman":
        # Kartikeya Varman lamellar breastplate + domed gold pauldrons + channavira harness
        if front:
            return (
                f'<g data-layer="v80_varman_kavacha">'
                f'<path d="M-28 -26 L-32 -88 Q0 -100 32 -88 L28 -26 Z" fill="{KAVACHA_BRONZE}" stroke="{INK}" stroke-width="4.6"/>'
                f'<path d="M-28 -74 Q0 -66 28 -74 M-27 -58 Q0 -50 27 -58 M-26 -42 Q0 -34 26 -42" fill="none" stroke="{highlight}" stroke-width="3.4" stroke-linecap="round"/>'
                f'<path d="M-24 -86 L24 -34 M24 -86 L-24 -34" stroke="{accent}" stroke-width="4.2" stroke-linecap="round"/>'
                f'<circle cx="0" cy="-60" r="6.8" fill="{highlight}" stroke="{INK}" stroke-width="2.2"/>'
                f'<circle cx="0" cy="-60" r="2.8" fill="{VERMILION}" stroke="none"/>'
                f'<path d="M-40 -82 Q-30 -102 -16 -90 Q-22 -74 -38 -72 Z" fill="{primary}" stroke="{INK}" stroke-width="3.2"/>'
                f'<path d="M40 -82 Q30 -102 16 -90 Q22 -74 38 -72 Z" fill="{primary}" stroke="{INK}" stroke-width="3.2"/>'
                f'<path d="M-30 -32 Q0 -24 30 -32 L28 -22 Q0 -14 -28 -22 Z" fill="{primary}" stroke="{INK}" stroke-width="3.2"/>'
                f"</g>"
            )
        return (
            f'<g data-layer="v80_varman_kavacha">'
            f'<path d="M-22 -18 L-20 -92 Q2 -102 24 -90 L20 -18 Z" fill="{KAVACHA_BRONZE}" stroke="{INK}" stroke-width="4.6"/>'
            f'<path d="M-19 -76 Q2 -70 21 -76 M-18 -60 Q2 -54 20 -60 M-18 -44 Q2 -38 20 -44" fill="none" stroke="{highlight}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<path d="M-16 -84 L18 -30" stroke="{accent}" stroke-width="4.6" stroke-linecap="round"/>'
            f'<circle cx="8" cy="-62" r="5.5" fill="{highlight}" stroke="{INK}" stroke-width="2.0"/>'
            f'<path d="M-2 -88 Q12 -104 26 -88 Q14 -72 0 -76 Z" fill="{primary}" stroke="{INK}" stroke-width="3.2"/>'
            f'<path d="M-22 -28 Q2 -20 22 -28 L20 -18 Q2 -12 -20 -18 Z" fill="{primary}" stroke="{INK}" stroke-width="3.2"/>'
            f"</g>"
        )

    if style == "virabhadra":
        # Virabhadra wrathful varman_lamellar bronze-gold kavacha + spiked pauldrons + mundamala
        if front:
            return (
                f'<g data-layer="v80_virabhadra_kavacha">'
                f'<path d="M-34 -28 L-38 -96 Q0 -108 38 -96 L34 -28 Z" fill="{KAVACHA_DARK}" stroke="{INK}" stroke-width="4.8"/>'
                f'<path d="M-32 -80 Q0 -70 32 -80 M-30 -62 Q0 -52 30 -62 M-28 -44 Q0 -34 28 -44" fill="none" stroke="{primary}" stroke-width="4.0" stroke-linecap="round"/>'
                f'<path d="M-26 -90 Q0 -54 26 -90" fill="none" stroke="{CREAM}" stroke-width="5.2" stroke-dasharray="5 6"/>'
                # Spiked pauldrons
                f'<path d="M-48 -90 L-58 -108 L-36 -102 L-22 -96 Q-30 -76 -46 -76 Z" fill="{KAVACHA_BRONZE}" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>'
                f'<path d="M48 -90 L58 -108 L36 -102 L22 -96 Q30 -76 46 -76 Z" fill="{KAVACHA_BRONZE}" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>'
                f'<path d="M-34 -34 Q0 -24 34 -34 L32 -22 Q0 -14 -32 -22 Z" fill="{CRIMSON}" stroke="{INK}" stroke-width="3.4"/>'
                f'<circle cx="0" cy="-24" r="5.6" fill="{GOLD_HI}" stroke="{INK}" stroke-width="2.0"/>'
                f"</g>"
            )
        return (
            f'<g data-layer="v80_virabhadra_kavacha">'
            f'<path d="M-24 -20 L-22 -96 Q2 -108 26 -94 L22 -20 Z" fill="{KAVACHA_DARK}" stroke="{INK}" stroke-width="4.8"/>'
            f'<path d="M-20 -80 Q2 -72 22 -78 M-20 -62 Q2 -54 22 -60 M-18 -44 Q2 -36 20 -42" fill="none" stroke="{primary}" stroke-width="3.8" stroke-linecap="round"/>'
            f'<path d="M-16 -88 Q4 -58 20 -82" fill="none" stroke="{CREAM}" stroke-width="4.8" stroke-dasharray="5 6"/>'
            f'<path d="M-4 -92 L8 -114 L18 -98 L30 -92 Q18 -74 0 -78 Z" fill="{KAVACHA_BRONZE}" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>'
            f'<path d="M-24 -30 Q2 -22 24 -30 L22 -20 Q2 -14 -22 -20 Z" fill="{CRIMSON}" stroke="{INK}" stroke-width="3.4"/>'
            f"</g>"
        )

    # Default "deva" (Indra): Surya/Deva royal kavacha cuirass + layered pauldrons + channavira
    if front:
        return (
            f'<g data-layer="v80_deva_kavacha">'
            f'<path d="M-32 -26 L-36 -92 Q0 -106 36 -92 L32 -26 Z" fill="{primary}" stroke="{INK}" stroke-width="4.8"/>'
            f'<path d="M-28 -78 Q0 -66 28 -78 M-26 -58 Q0 -48 26 -58" fill="none" stroke="{highlight}" stroke-width="3.8" stroke-linecap="round"/>'
            f'<path d="M-24 -88 L24 -34 M24 -88 L-24 -34" stroke="{accent}" stroke-width="4.6" stroke-linecap="round"/>'
            f'<circle cx="0" cy="-64" r="7.5" fill="{highlight}" stroke="{INK}" stroke-width="2.4"/>'
            f'<circle cx="0" cy="-64" r="3.4" fill="{VERMILION}" stroke="none"/>'
            f'<path d="M-46 -86 Q-34 -108 -18 -94 Q-26 -76 -44 -74 Z" fill="{highlight}" stroke="{INK}" stroke-width="3.4"/>'
            f'<path d="M46 -86 Q34 -108 18 -94 Q26 -76 44 -74 Z" fill="{highlight}" stroke="{INK}" stroke-width="3.4"/>'
            f'<path d="M-34 -32 Q0 -22 34 -32 L32 -22 Q0 -12 -32 -22 Z" fill="{shade}" stroke="{INK}" stroke-width="3.2"/>'
            f'<circle cx="0" cy="-23" r="5.0" fill="{highlight}" stroke="{INK}" stroke-width="1.8"/>'
            f"</g>"
        )
    return (
        f'<g data-layer="v80_deva_kavacha">'
        f'<path d="M-24 -20 L-22 -96 Q2 -108 26 -94 L22 -20 Z" fill="{primary}" stroke="{INK}" stroke-width="4.8"/>'
        f'<path d="M-19 -80 Q2 -72 22 -78 M-18 -60 Q2 -52 21 -58" fill="none" stroke="{highlight}" stroke-width="3.6" stroke-linecap="round"/>'
        f'<path d="M-16 -88 L20 -34" stroke="{accent}" stroke-width="5.2" stroke-linecap="round"/>'
        f'<circle cx="9" cy="-66" r="6.2" fill="{highlight}" stroke="{INK}" stroke-width="2.2"/>'
        f'<path d="M-4 -92 Q14 -110 28 -92 Q16 -74 0 -78 Z" fill="{highlight}" stroke="{INK}" stroke-width="3.4"/>'
        f'<path d="M-24 -28 Q2 -20 24 -28 L22 -18 Q2 -12 -22 -18 Z" fill="{shade}" stroke="{INK}" stroke-width="3.2"/>'
        f"</g>"
    )


def _v80_banarasi_sari_drape(
    front: bool = False,
    base_col: str = BANARASI_CRIMSON,
    zari_col: str = GOLD_HI,
    border_col: str = GOLD,
) -> str:
    """v80 Banarasi brocade sari seated drape with woven banarasi_buta motifs and korvai temple border."""
    if front:
        butas = "".join(
            f'<circle cx="{bx}" cy="{by}" r="2.5" fill="{zari_col}" stroke="none"/>'
            for bx, by in ((-30, -14), (-14, -18), (0, -14), (14, -18), (30, -14), (-22, -2), (0, -1), (22, -2))
        )
        return (
            f'<g data-layer="v80_banarasi_sari">'
            f'<path d="M-48 8 Q-58 -24 -28 -34 L28 -34 Q58 -24 48 8 Q0 18 -48 8 Z" '
            f'fill="{base_col}" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
            f'{butas}'
            f'<path d="M-44 2 Q0 13 44 2" fill="none" stroke="{border_col}" stroke-width="6.4" stroke-linecap="round"/>'
            f'<path d="M-42 2 Q0 13 42 2" fill="none" stroke="{zari_col}" stroke-width="2.4" stroke-dasharray="6 5" stroke-linecap="round"/>'
            f"</g>"
        )
    butas_s = "".join(
        f'<circle cx="{bx}" cy="{by}" r="2.4" fill="{zari_col}" stroke="none"/>'
        for bx, by in ((-12, -10), (4, -8), (18, 2), (10, 18), (22, 26))
    )
    return (
        f'<g data-layer="v80_banarasi_sari">'
        f'<path d="M-22 -24 Q22 -22 36 16 L18 52 Q-2 52 -6 22 L-28 6 Z" '
        f'fill="{base_col}" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
        f'{butas_s}'
        f'<path d="M-16 -14 Q16 -8 26 24" fill="none" stroke="{zari_col}" stroke-width="3.2" stroke-linecap="round"/>'
        f'<path d="M-6 22 Q8 46 22 48" fill="none" stroke="{border_col}" stroke-width="6.2" stroke-linecap="round"/>'
        f'<path d="M22 46 Q34 52 38 42" fill="none" stroke="{zari_col}" stroke-width="5.8" stroke-linecap="round"/>'
        f'<ellipse cx="22" cy="52" rx="13" ry="6.2" fill="{GOLD}" stroke="{INK}" stroke-width="2.8"/>'
        f"</g>"
    )


def _render_rider_durga(
    sx: float,
    sy: float,
    coil: float,
    strike: float,
    impact: float,
    view: str,
) -> str:
    """Goddess Durga saddle-locked on Simha with v80 Devi Kavacha, Banarasi sari & hand-locked Trishula."""
    front = view == "front"
    lean, brace_dx, bob, squash = _rider_recoil_kinematics(
        coil, strike, impact, front=front, lean_fwd=14.0, recoil_deg=5.8, bob_amp=5.0
    )
    lunge = -22.0 * coil + 54.0 * strike
    cushion = _saddle_cushion_lock(front=front, primary_col=BANARASI_CRIMSON, trim_col=GOLD_HI, squash=squash)

    if front:
        tr_cx = 8.0
        tr_y = -62.0 - 20.0 * coil + 22.0 * strike
        tr_rot = -12.0 + 16.0 * strike
        # Exact mathematical grip points ON the rotated Trishula shaft!
        lgx, lgy = _rot_pt(tr_cx - 38.0, tr_y + 9.0, tr_cx, tr_y, tr_rot)
        rgx, rgy = _rot_pt(tr_cx + 34.0, tr_y - 8.0, tr_cx, tr_y, tr_rot)
        shaft_ang = tr_rot - 13.0

        halo = _deity_halo(0, -138, 62, GOLD_HI)
        scarf = (
            f'<path d="M-46 -88 Q-108 {-104 - 24 * strike:.1f} -132 {-44 - 16 * strike:.1f} '
            f'Q-98 {-52 - 12 * strike:.1f} -52 -64 Z" fill="{GOLD_HI}" stroke="{INK}" stroke-width="3.8"/>'
            f'<path d="M46 -88 Q108 {-104 - 24 * strike:.1f} 132 {-44 - 16 * strike:.1f} '
            f'Q98 {-52 - 12 * strike:.1f} 52 -64 Z" fill="{GOLD_HI}" stroke="{INK}" stroke-width="3.8"/>'
        )
        legs = _v80_banarasi_sari_drape(front=True, base_col=BANARASI_CRIMSON, zari_col=GOLD_HI, border_col=GOLD)
        torso = _v80_kavacha_cuirass(front=True, style="devi", primary=GOLD, highlight=GOLD_HI, shade=GOLD_DK, accent=VERMILION)
        # Rear battle arms: left index-locked chakra, right closed-fist sword hilt!
        rear_arms = (
            f'<path d="M-36 -86 Q-84 -116 -108 -144" fill="none" stroke="{INK}" stroke-width="17" stroke-linecap="round"/>'
            f'<path d="M-36 -86 Q-84 -116 -108 -144" fill="none" stroke="{DURGA_SKIN}" stroke-width="10.5" stroke-linecap="round"/>'
            + _chakra_index_hand(-108.0, -144.0, DURGA_SKIN, rot_deg=-25.0, scale=0.92)
            + f'<circle cx="-116" cy="-162" r="19" fill="{GOLD}" stroke="{INK}" stroke-width="3.6"/>'
            + f'<circle cx="-116" cy="-162" r="7.5" fill="{VERMILION}" stroke="none"/>'
            + f'<path d="M36 -86 Q84 -116 108 -144" fill="none" stroke="{INK}" stroke-width="17" stroke-linecap="round"/>'
            + f'<path d="M36 -86 Q84 -116 108 -144" fill="none" stroke="{DURGA_SKIN}" stroke-width="10.5" stroke-linecap="round"/>'
            + _grip_palm_back(108.0, -144.0, DURGA_SKIN, rot_deg=-54.0, scale=0.90)
            + f'<path d="M100 -132 L114 -152" stroke="{GOLD}" stroke-width="6.5" stroke-linecap="round"/>'
            + f'<path d="M108 -144 L144 -202 L126 -140 Z" fill="{CREAM}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
            + _grip_fingers_wrap(108.0, -144.0, DURGA_SKIN, rot_deg=-54.0, scale=0.90)
        )
        # Forward braced arms terminating EXACTLY at (lgx, lgy) and (rgx, rgy) on Trishula shaft
        lead_arms = (
            f'<path d="M-34 -78 Q-56 -52 {lgx:.1f} {lgy:.1f}" fill="none" stroke="{INK}" stroke-width="17.5" stroke-linecap="round"/>'
            f'<path d="M-34 -78 Q-56 -52 {lgx:.1f} {lgy:.1f}" fill="none" stroke="{DURGA_SKIN}" stroke-width="10.8" stroke-linecap="round"/>'
            f'<path d="M34 -78 Q62 -54 {rgx:.1f} {rgy:.1f}" fill="none" stroke="{INK}" stroke-width="17.5" stroke-linecap="round"/>'
            f'<path d="M34 -78 Q62 -54 {rgx:.1f} {rgy:.1f}" fill="none" stroke="{DURGA_SKIN}" stroke-width="10.8" stroke-linecap="round"/>'
            + _grip_palm_back(lgx, lgy, DURGA_SKIN, rot_deg=shaft_ang, scale=0.96)
            + _grip_palm_back(rgx, rgy, DURGA_SKIN, rot_deg=shaft_ang, scale=0.96)
        )
        trishula = (
            f'<g transform="translate({tr_cx:.1f} {tr_y:.1f}) rotate({tr_rot:.1f})">'
            f'<path d="M-96 24 L86 -18" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>'
            f'<path d="M-96 24 L86 -18" stroke="{GOLD}" stroke-width="6.5" stroke-linecap="round"/>'
            f'<path d="M74 -16 Q98 -44 128 -40 Q106 -22 92 -12 M74 -16 Q104 6 126 -8 Q104 -10 92 -12 '
            f'M84 -18 L142 -32 L90 -10 Z" fill="{GOLD_HI}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
            f"</g>"
            + _grip_fingers_wrap(lgx, lgy, DURGA_SKIN, rot_deg=shaft_ang, scale=0.96)
            + _grip_fingers_wrap(rgx, rgy, DURGA_SKIN, rot_deg=shaft_ang, scale=0.96)
        )
        head = _deity_head_crown(0, -134, DURGA_SKIN, GOLD, VERMILION, front=True)
        return (
            f'<g class="vahana-rider" data-rider="durga" transform="translate({sx + brace_dx:.1f} {sy + bob:.1f}) rotate({lean:.1f} 0 0)">'
            f"{halo}{scarf}{rear_arms}{cushion}{legs}{torso}{head}{lead_arms}{trishula}</g>"
        )

    # SIDE / THREE-QUARTER: firmly seated on Simha's caparison, v80 Banarasi sari & hand-locked Trishula!
    halo = _deity_halo(-4, -142, 56, GOLD_HI)
    pallu = (
        f'<path d="M-18 -96 Q{-94 - 24 * strike:.1f} {-118 - 18 * strike:.1f} {-148 - 32 * strike:.1f} {-62 - 20 * strike:.1f} '
        f'Q{-104 - 16 * strike:.1f} {-56 - 10 * strike:.1f} -22 -58 Z" '
        f'fill="{BANARASI_CRIMSON}" stroke="{INK}" stroke-width="4.4"/>'
        f'<path d="M-24 -88 Q{-96 - 22 * strike:.1f} {-106 - 14 * strike:.1f} {-140 - 28 * strike:.1f} {-64 - 18 * strike:.1f}" '
        f'fill="none" stroke="{GOLD_HI}" stroke-width="4.8" stroke-linecap="round"/>'
        f'<path d="M-34 -78 Q{-92 - 18 * strike:.1f} {-88 - 12 * strike:.1f} {-130 - 24 * strike:.1f} {-60 - 16 * strike:.1f}" '
        f'fill="none" stroke="{GOLD}" stroke-width="2.6" stroke-dasharray="6 5" stroke-linecap="round"/>'
    )
    legs = _v80_banarasi_sari_drape(front=False, base_col=BANARASI_CRIMSON, zari_col=GOLD_HI, border_col=GOLD)
    torso = _v80_kavacha_cuirass(front=False, style="devi", primary=GOLD, highlight=GOLD_HI, shade=GOLD_DK, accent=VERMILION)
    # Rear secondary arm with index-locked spinning chakra
    rear_arm = (
        f'<path d="M-14 -92 Q-56 -124 -84 -150" fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
        f'<path d="M-14 -92 Q-56 -124 -84 -150" fill="none" stroke="{DURGA_SKIN}" stroke-width="10" stroke-linecap="round"/>'
        + _chakra_index_hand(-84.0, -150.0, DURGA_SKIN, rot_deg=-24.0, scale=0.88)
        + f'<circle cx="-92" cy="-168" r="18" fill="{GOLD}" stroke="{INK}" stroke-width="3.6"/>'
        + f'<circle cx="-92" cy="-168" r="7.0" fill="{VERMILION}" stroke="none"/>'
    )
    # Lead arm lunging forward with closed fist mathematically locked onto Trishula shaft at (hx, hy)!
    hx = 74.0 + lunge
    hy = -98.0 - 10.0 * strike + 6.0 * coil
    tr_ang = -7.0 + 5.5 * strike
    rad_tr = math.radians(tr_ang)
    ca_tr, sa_tr = math.cos(rad_tr), math.sin(rad_tr)
    tip_x = hx + 168.0 * ca_tr
    tip_y = hy + 168.0 * sa_tr
    tail_x = hx - 92.0 * ca_tr
    tail_y = hy - 92.0 * sa_tr
    lead_arm = (
        f'<path d="M12 -88 Q{38 + lunge * 0.45:.1f} {-82 - 8 * strike:.1f} {hx:.1f} {hy:.1f}" '
        f'fill="none" stroke="{INK}" stroke-width="17" stroke-linecap="round"/>'
        f'<path d="M12 -88 Q{38 + lunge * 0.45:.1f} {-82 - 8 * strike:.1f} {hx:.1f} {hy:.1f}" '
        f'fill="none" stroke="{DURGA_SKIN}" stroke-width="10.5" stroke-linecap="round"/>'
        + _grip_palm_back(hx, hy, DURGA_SKIN, rot_deg=tr_ang, scale=0.98)
    )
    trishula = (
        _weapon_thrust_wake(hx + 34 * ca_tr, hy + 34 * sa_tr, tip_x + 48 * ca_tr, tip_y + 48 * sa_tr, max(impact, strike * 0.72), outer_col=VERMILION, inner_col=GOLD_HI)
        + f'<path d="M{tail_x:.1f} {tail_y:.1f} L{tip_x:.1f} {tip_y:.1f}" stroke="{INK}" stroke-width="11.5" stroke-linecap="round"/>'
        + f'<path d="M{tail_x:.1f} {tail_y:.1f} L{tip_x:.1f} {tip_y:.1f}" stroke="{GOLD}" stroke-width="6.8" stroke-linecap="round"/>'
        + f'<g transform="translate({tip_x:.1f} {tip_y:.1f}) rotate({tr_ang:.1f})">'
        + f'<path d="M-12 0 Q12 -34 42 -26 Q20 -12 8 -4 M-12 0 Q12 34 42 26 Q20 12 8 4 M-4 -6 L56 0 L-4 6 Z" '
        + f'fill="{GOLD_HI}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
        + f'<path d="M-18 4 Q-26 24 -12 34 Q-4 20 -12 6 Z" fill="{VERMILION}" stroke="{INK}" stroke-width="2.4"/>'
        + "</g>"
        + _grip_fingers_wrap(hx, hy, DURGA_SKIN, rot_deg=tr_ang, scale=0.98)
    )
    head = _deity_head_crown(6, -136, DURGA_SKIN, GOLD, VERMILION, front=False)
    return (
        f'<g class="vahana-rider" data-rider="durga" transform="translate({sx + brace_dx:.1f} {sy + bob:.1f}) rotate({lean:.1f} 0 0)">'
        f"{halo}{pallu}{rear_arm}{cushion}{legs}{torso}{head}{lead_arm}{trishula}</g>"
    )


def _render_rider_vishnu(
    sx: float,
    sy: float,
    coil: float,
    strike: float,
    impact: float,
    view: str,
) -> str:
    """Lord Vishnu saddle-locked on Garuda with v80 Kaustubha kavacha, Pitambara & index-locked Sudarshana."""
    front = view == "front"
    lean, brace_dx, bob, squash = _rider_recoil_kinematics(
        coil, strike, impact, front=front, lean_fwd=17.5, recoil_deg=6.0, bob_amp=4.5
    )
    spin = 420.0 * strike + 90.0 * coil
    cushion = _saddle_cushion_lock(front=front, primary_col=CRIMSON, trim_col=GOLD_HI, squash=squash)

    def _sudarshana(cx_d: float, cy_d: float, r_d: float) -> str:
        teeth = []
        n_t = 12
        for i in range(n_t * 2):
            a = math.radians(i * (360.0 / (n_t * 2)) + spin)
            rr = r_d * (1.0 if i % 2 == 0 else 0.66)
            teeth.append(f"{cx_d + rr * math.cos(a):.1f} {cy_d + rr * math.sin(a):.1f}")
        ring_r = r_d * 1.18
        return (
            f'<g data-layer="sudarshana_chakra">'
            f'<circle cx="{cx_d:.1f}" cy="{cy_d:.1f}" r="{r_d * 1.34:.1f}" fill="{VERMILION}" opacity="{0.28 + 0.34 * impact:.2f}" stroke="none"/>'
            f'<circle cx="{cx_d:.1f}" cy="{cy_d:.1f}" r="{ring_r:.1f}" fill="none" stroke="{GOLD_HI}" stroke-width="5.2" stroke-dasharray="16 10" opacity="{0.65 + 0.30 * strike:.2f}"/>'
            f'<path d="M{" L".join(teeth)} Z" fill="{GOLD_HI}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
            f'<circle cx="{cx_d:.1f}" cy="{cy_d:.1f}" r="{r_d * 0.48:.1f}" fill="{VERMILION}" stroke="{INK}" stroke-width="2.8"/>'
            f'<circle cx="{cx_d:.1f}" cy="{cy_d:.1f}" r="{r_d * 0.22:.1f}" fill="{BUTTER}" stroke="none"/>'
            f"</g>"
        )

    if front:
        halo = _deity_halo(0, -138, 58, GOLD_HI)
        uttariya = (
            f'<path d="M-38 -84 Q-104 -108 -132 -40 Q-90 -52 -42 -60 Z" fill="{VISHNU_SILK}" stroke="{INK}" stroke-width="3.6"/>'
            f'<path d="M38 -84 Q104 -108 132 -40 Q90 -52 42 -60 Z" fill="{VISHNU_SILK}" stroke="{INK}" stroke-width="3.6"/>'
        )
        legs = (
            f'<path d="M-50 10 Q-58 -22 -24 -32 L24 -32 Q58 -22 50 10 Q0 20 -50 10 Z" fill="{VISHNU_SILK}" stroke="{INK}" stroke-width="4.8"/>'
            f'<path d="M-42 6 Q0 14 42 6" fill="none" stroke="{GOLD_HI}" stroke-width="5.2" stroke-linecap="round"/>'
            f'<path d="M-38 2 Q0 10 38 2" fill="none" stroke="{CRIMSON}" stroke-width="2.4" stroke-dasharray="6 5"/>'
        )
        torso = _v80_kavacha_cuirass(front=True, style="vishnu", primary=GOLD, highlight=GOLD_HI, shade=GOLD_DK, accent=VERMILION)
        hx = 78.0 + 18.0 * strike
        hy = -102.0 - 12.0 * coil + 6.0 * strike
        # Sudarshana locks right on raised index fingertip during coil, then launches along golden tether on strike!
        launch_t = _smoothstep(0.28, 0.72, strike)
        ch_x = hx + 6.0 + 48.0 * launch_t
        ch_y = hy - 22.0 - 10.0 * launch_t
        arms = (
            f'<path d="M-34 -80 Q-76 -64 -92 -106" fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
            f'<path d="M-34 -80 Q-76 -64 -92 -106" fill="none" stroke="{VISHNU_SKIN}" stroke-width="10" stroke-linecap="round"/>'
            + _grip_palm_back(-92.0, -106.0, VISHNU_SKIN, rot_deg=-70.0, scale=0.92)
            + f'<ellipse cx="-95" cy="-116" rx="13.5" ry="17.5" fill="{CREAM}" stroke="{INK}" stroke-width="3.4"/>'
            + _grip_fingers_wrap(-92.0, -106.0, VISHNU_SKIN, rot_deg=-70.0, scale=0.92)
            + f'<path d="M34 -80 Q62 -92 {hx:.1f} {hy:.1f}" fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
            + f'<path d="M34 -80 Q62 -92 {hx:.1f} {hy:.1f}" fill="none" stroke="{VISHNU_SKIN}" stroke-width="10" stroke-linecap="round"/>'
            + _chakra_index_hand(hx, hy, VISHNU_SKIN, rot_deg=18.0 * launch_t, scale=0.98)
        )
        tether = (
            f'<path d="M{hx + 2:.1f} {hy - 18:.1f} L{ch_x:.1f} {ch_y:.1f}" stroke="{GOLD_HI}" stroke-width="6.4" stroke-linecap="round" opacity="{0.75 * launch_t:.2f}"/>'
            f'<path d="M{hx + 2:.1f} {hy - 18:.1f} L{ch_x:.1f} {ch_y:.1f}" stroke="{BUTTER}" stroke-width="2.8" stroke-linecap="round" opacity="{0.85 * launch_t:.2f}"/>'
            if launch_t > 0.05
            else ""
        )
        launch_arc = _weapon_thrust_wake(hx + 4, hy - 14, ch_x, ch_y, impact, outer_col=AMBER, inner_col=GOLD_HI) if impact > 0.08 else ""
        head = _deity_head_crown(0, -132, VISHNU_SKIN, GOLD, BUTTER, front=True)
        return (
            f'<g class="vahana-rider" data-rider="vishnu" transform="translate({sx + brace_dx:.1f} {sy + bob:.1f}) rotate({lean:.1f} 0 0)">'
            f"{halo}{uttariya}{cushion}{legs}{torso}{head}{arms}{tether}{launch_arc}{_sudarshana(ch_x, ch_y, 34.0 + 10.0 * strike)}</g>"
        )

    # SIDE / THREE-QUARTER: anchored on Garuda's shoulders, index-locked Sudarshana launch!
    halo = _deity_halo(-6, -138, 54, GOLD_HI)
    uttariya = (
        f'<path d="M-16 -88 Q{-102 - 36 * strike:.1f} {-116 - 16 * strike:.1f} {-166 - 34 * strike:.1f} {-66 - 14 * strike:.1f} '
        f'Q{-108 - 18 * strike:.1f} {-56 - 8 * strike:.1f} -20 -58 Z" fill="{VISHNU_SILK}" stroke="{INK}" stroke-width="4.2"/>'
        f'<path d="M-22 -82 Q{-98 - 30 * strike:.1f} {-100 - 12 * strike:.1f} {-152 - 28 * strike:.1f} {-68 - 10 * strike:.1f}" '
        f'fill="none" stroke="{BUTTER}" stroke-width="4.0" stroke-linecap="round"/>'
    )
    legs = (
        f'<path d="M-38 -10 Q4 -26 44 -4 Q32 16 -34 14 Z" fill="{CRIMSON}" stroke="{INK}" stroke-width="3.8"/>'
        f'<path d="M-34 -8 Q4 -20 40 -4" fill="none" stroke="{GOLD_HI}" stroke-width="3.6" stroke-linecap="round"/>'
        f'<path d="M-26 -24 Q18 -24 38 12 L26 54 Q6 56 -2 24 L-30 8 Z" '
        f'fill="{VISHNU_SILK}" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
        f'<path d="M-14 -12 Q14 -6 22 24" fill="none" stroke="{BUTTER}" stroke-width="3.4" stroke-linecap="round"/>'
        f'<path d="M-2 24 Q10 46 26 48" fill="none" stroke="{CRIMSON}" stroke-width="4.2" stroke-linecap="round"/>'
        f'<ellipse cx="20" cy="54" rx="14" ry="7" fill="{GOLD}" stroke="{INK}" stroke-width="3.0"/>'
    )
    torso = _v80_kavacha_cuirass(front=False, style="vishnu", primary=GOLD, highlight=GOLD_HI, shade=GOLD_DK, accent=VERMILION)
    rear_arm = (
        f'<path d="M-12 -88 Q-54 -112 -74 -138" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
        f'<path d="M-12 -88 Q-54 -112 -74 -138" fill="none" stroke="{VISHNU_SKIN}" stroke-width="9.5" stroke-linecap="round"/>'
        + _grip_palm_back(-74.0, -138.0, VISHNU_SKIN, rot_deg=-55.0, scale=0.88)
        + f'<ellipse cx="-80" cy="-146" rx="13" ry="17" fill="{CREAM}" stroke="{INK}" stroke-width="3.2"/>'
        + _grip_fingers_wrap(-74.0, -138.0, VISHNU_SKIN, rot_deg=-55.0, scale=0.88)
    )
    hx = 62.0 - 24.0 * coil + 46.0 * strike
    hy = -92.0 - 16.0 * coil + 8.0 * strike
    launch_t = _smoothstep(0.25, 0.78, strike)
    lead_arm = (
        f'<path d="M12 -86 Q{38 + 16 * strike:.1f} {-92 - 8 * strike:.1f} {hx:.1f} {hy:.1f}" '
        f'fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
        f'<path d="M12 -86 Q{38 + 16 * strike:.1f} {-92 - 8 * strike:.1f} {hx:.1f} {hy:.1f}" '
        f'fill="none" stroke="{VISHNU_SKIN}" stroke-width="10" stroke-linecap="round"/>'
        + _chakra_index_hand(hx, hy, VISHNU_SKIN, rot_deg=26.0 * launch_t, scale=0.98)
    )
    # Finger-tip locked spin during coil -> launches cleanly forward-upward on strike with golden energy tether!
    ch_x = hx + 10.0 + 148.0 * launch_t
    ch_y = hy - 22.0 - 74.0 * launch_t
    tether = (
        f'<path d="M{hx + 4:.1f} {hy - 18:.1f} L{ch_x:.1f} {ch_y:.1f}" stroke="{GOLD_HI}" stroke-width="6.8" stroke-linecap="round" opacity="{0.74 * launch_t:.2f}"/>'
        f'<path d="M{hx + 4:.1f} {hy - 18:.1f} L{ch_x:.1f} {ch_y:.1f}" stroke="{BUTTER}" stroke-width="3.0" stroke-linecap="round" opacity="{0.86 * launch_t:.2f}"/>'
        if launch_t > 0.05
        else ""
    )
    launch_arc = (
        _weapon_thrust_wake(hx + 8, hy - 14, ch_x, ch_y, max(impact, strike * 0.72), outer_col=VERMILION, inner_col=GOLD_HI)
        if (impact > 0.06 or strike > 0.12)
        else ""
    )
    head = _deity_head_crown(6, -132, VISHNU_SKIN, GOLD, BUTTER, front=False)
    return (
        f'<g class="vahana-rider" data-rider="vishnu" transform="translate({sx + brace_dx:.1f} {sy + bob:.1f}) rotate({lean:.1f} 0 0)">'
        f"{halo}{uttariya}{rear_arm}{cushion}{legs}{torso}{head}{lead_arm}{tether}{launch_arc}{_sudarshana(ch_x, ch_y, 35.0 + 9.0 * strike)}</g>"
    )


def _render_rider_indra(
    sx: float,
    sy: float,
    coil: float,
    strike: float,
    impact: float,
    view: str,
) -> str:
    """Lord Indra saddle-locked in Airavata's royal howdah with v80 Deva kavacha & closed-fist Vajra grip."""
    front = view == "front"
    lean, brace_dx, bob, squash = _rider_recoil_kinematics(
        coil, strike, impact, front=front, lean_fwd=13.0, recoil_deg=5.4, bob_amp=4.8
    )
    cushion = _saddle_cushion_lock(front=front, primary_col=CRIMSON, trim_col=GOLD_HI, squash=squash)

    def _vajra_weapon(vx: float, vy: float, rot: float) -> str:
        glow = (
            f'<circle cx="0" cy="0" r="{22.0 + 7.0 * impact:.1f}" fill="{AMBER}" opacity="{0.24 + 0.30 * impact:.2f}" stroke="none"/>'
            if impact > 0.08
            else ""
        )
        return (
            f'<g transform="translate({vx:.1f} {vy:.1f}) rotate({rot:.1f})">{glow}'
            f'<path d="M-44 0 H44" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>'
            f'<path d="M-44 0 H44" stroke="{GOLD}" stroke-width="6.5" stroke-linecap="round"/>'
            f'<path d="M22 0 Q44 -26 66 -16 Q50 -4 40 0 Q50 4 66 16 Q44 26 22 0 Z '
            f'M-22 0 Q-44 -26 -66 -16 Q-50 -4 -40 0 Q-50 4 -66 16 Q-44 26 -22 0 Z" '
            f'fill="{GOLD_HI}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="0" r="10.0" fill="{FLAME}" stroke="{INK}" stroke-width="2.6"/>'
            f'<circle cx="0" cy="0" r="5.0" fill="{BUTTER}" stroke="none"/>'
            f"</g>"
        )

    if front:
        halo = _deity_halo(0, -134, 56, GOLD_HI)
        cape = f'<path d="M-44 -86 Q-102 -68 -114 -10 Q-68 -22 -40 -42 Z M44 -86 Q102 -68 114 -10 Q68 -22 40 -42 Z" fill="{CRIMSON}" stroke="{INK}" stroke-width="3.8"/>'
        legs = (
            f'<path d="M-50 10 Q-56 -20 -24 -30 L24 -30 Q56 -20 50 10 Q0 18 -50 10 Z" fill="{CRIMSON}" stroke="{INK}" stroke-width="4.6"/>'
            f'<path d="M-40 6 Q0 14 40 6" fill="none" stroke="{GOLD_HI}" stroke-width="5.2" stroke-linecap="round"/>'
        )
        torso = _v80_kavacha_cuirass(front=True, style="deva", primary=GOLD, highlight=GOLD_HI, shade=GOLD_DK, accent=CRIMSON)
        vx = 96.0
        vy = -126.0 - 20.0 * coil + 24.0 * strike
        v_rot = -32.0 + 48.0 * strike
        arms = (
            f'<path d="M-34 -78 Q-66 -50 -48 -10" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
            f'<path d="M-34 -78 Q-66 -50 -48 -10" fill="none" stroke="{INDRA_SKIN}" stroke-width="9.5" stroke-linecap="round"/>'
            + _grip_fingers_wrap(-48.0, -10.0, INDRA_SKIN, rot_deg=15.0, scale=0.88)
            + f'<path d="M34 -78 Q74 -108 {vx:.1f} {vy:.1f}" fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
            + f'<path d="M34 -78 Q74 -108 {vx:.1f} {vy:.1f}" fill="none" stroke="{INDRA_SKIN}" stroke-width="10" stroke-linecap="round"/>'
            + _grip_palm_back(vx, vy, INDRA_SKIN, rot_deg=v_rot, scale=0.98)
        )
        head = _deity_head_crown(0, -128, INDRA_SKIN, GOLD, VERMILION, front=True)
        vajra_wake = _weapon_thrust_wake(vx + 10, vy, vx + 104, vy - 18, max(impact, strike * 0.72), outer_col=AMBER, inner_col=GOLD_HI)
        vajra_locked = _vajra_weapon(vx, vy, v_rot) + _grip_fingers_wrap(vx, vy, INDRA_SKIN, rot_deg=v_rot, scale=0.98)
        return (
            f'<g class="vahana-rider" data-rider="indra" transform="translate({sx + brace_dx:.1f} {sy + bob:.1f}) rotate({lean:.1f} 0 0)">'
            f"{halo}{cape}{cushion}{legs}{torso}{head}{arms}{vajra_wake}{vajra_locked}</g>"
        )

    # SIDE / THREE-QUARTER: anchored in Airavata's royal saddle, reins locked + Vajra locked squarely in closed fist!
    halo = _deity_halo(-4, -134, 52, GOLD_HI)
    cape = (
        f'<path d="M-16 -88 Q{-90 - 26 * strike:.1f} {-106 - 12 * strike:.1f} {-146 - 24 * strike:.1f} {-48 - 12 * strike:.1f} '
        f'Q{-94 - 12 * strike:.1f} {-46 - 6 * strike:.1f} -20 -52 Z" fill="{CRIMSON}" stroke="{INK}" stroke-width="4.2"/>'
    )
    legs = (
        f'<path d="M-44 -14 L-36 14 Q4 24 44 12 L40 -10 Q0 -2 -44 -14 Z" fill="{GOLD}" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
        f'<path d="M-38 -6 Q2 4 38 -4" fill="none" stroke="{BUTTER}" stroke-width="3.0" stroke-linecap="round"/>'
        f'<path d="M-26 -22 Q18 -20 36 14 L22 50 Q4 52 -4 18 L-30 6 Z" '
        f'fill="{CRIMSON}" stroke="{INK}" stroke-width="4.6" stroke-linejoin="round"/>'
        f'<path d="M-14 -10 Q12 -4 20 26" fill="none" stroke="{GOLD_HI}" stroke-width="3.8" stroke-linecap="round"/>'
        f'<ellipse cx="16" cy="50" rx="13" ry="6.5" fill="{GOLD}" stroke="{INK}" stroke-width="3.0"/>'
    )
    torso = _v80_kavacha_cuirass(front=False, style="deva", primary=GOLD, highlight=GOLD_HI, shade=GOLD_DK, accent=CRIMSON)
    # Stabilizing rear hand with closed fist gripping golden rein/ankusha anchored to Airavata's neck collar
    rear_arm = (
        f'<path d="M-10 -80 Q18 -48 48 -28" fill="none" stroke="{INK}" stroke-width="14" stroke-linecap="round"/>'
        f'<path d="M-10 -80 Q18 -48 48 -28" fill="none" stroke="{INDRA_SKIN}" stroke-width="8.8" stroke-linecap="round"/>'
        f'<path d="M46 -28 Q76 -22 104 -14" fill="none" stroke="{GOLD_HI}" stroke-width="4.2" stroke-linecap="round"/>'
        + _grip_fingers_wrap(48.0, -28.0, INDRA_SKIN, rot_deg=12.0, scale=0.86)
    )
    hx = 56.0 - 22.0 * coil + 48.0 * strike
    hy = -126.0 - 22.0 * coil + 18.0 * strike
    vajra_rot = -38.0 * coil + 18.0 * strike
    lead_arm = (
        f'<path d="M12 -86 Q{36 + 14 * strike:.1f} {-114 - 8 * coil:.1f} {hx:.1f} {hy:.1f}" '
        f'fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
        f'<path d="M12 -86 Q{36 + 14 * strike:.1f} {-114 - 8 * coil:.1f} {hx:.1f} {hy:.1f}" '
        f'fill="none" stroke="{INDRA_SKIN}" stroke-width="10" stroke-linecap="round"/>'
        + _grip_palm_back(hx, hy, INDRA_SKIN, rot_deg=vajra_rot, scale=0.98)
    )
    head = _deity_head_crown(6, -128, INDRA_SKIN, GOLD, VERMILION, front=False)
    vajra_wake = _weapon_thrust_wake(hx + 22, hy - 4, hx + 144, hy - 18, max(impact, strike * 0.74), outer_col=AMBER, inner_col=GOLD_HI)
    vajra_locked = _vajra_weapon(hx, hy, vajra_rot) + _grip_fingers_wrap(hx, hy, INDRA_SKIN, rot_deg=vajra_rot, scale=0.98)
    return (
        f'<g class="vahana-rider" data-rider="indra" transform="translate({sx + brace_dx:.1f} {sy + bob:.1f}) rotate({lean:.1f} 0 0)">'
        f"{halo}{cape}{rear_arm}{cushion}{legs}{torso}{head}{lead_arm}{vajra_wake}{vajra_locked}</g>"
    )


def _render_rider_kartikeya(
    sx: float,
    sy: float,
    coil: float,
    strike: float,
    impact: float,
    view: str,
) -> str:
    """Lord Kartikeya saddle-locked on Mayura with v80 Varman lamellar kavacha & closed-fist Vel thrust."""
    front = view == "front"
    lean, brace_dx, bob, squash = _rider_recoil_kinematics(
        coil, strike, impact, front=front, lean_fwd=17.0, recoil_deg=5.6, bob_amp=4.6
    )
    lunge = -26.0 * coil + 58.0 * strike
    cushion = _saddle_cushion_lock(front=front, primary_col=CRIMSON, trim_col=GOLD_HI, squash=squash)

    if front:
        halo = _deity_halo(0, -132, 54, GOLD_HI)
        sash = (
            f'<path d="M-38 -82 Q-96 -100 -120 -36 Q-80 -46 -40 -54 Z" fill="{FLAME}" stroke="{INK}" stroke-width="3.6"/>'
            f'<path d="M38 -82 Q96 -100 120 -36 Q80 -46 40 -54 Z" fill="{FLAME}" stroke="{INK}" stroke-width="3.6"/>'
        )
        legs = (
            f'<path d="M-44 8 Q-52 -20 -22 -28 L22 -28 Q52 -20 44 8 Q0 16 -44 8 Z" fill="{VERMILION}" stroke="{INK}" stroke-width="4.4"/>'
            f'<path d="M-36 4 Q0 12 36 4" fill="none" stroke="{GOLD_HI}" stroke-width="4.8" stroke-linecap="round"/>'
        )
        torso = _v80_kavacha_cuirass(front=True, style="varman", primary=GOLD, highlight=GOLD_HI, shade=GOLD_DK, accent=VERMILION)
        vx = 56.0
        vy = -68.0 - 18.0 * coil + 24.0 * strike
        v_rot = -16.0 + 22.0 * strike
        v_shaft_ang = v_rot - 17.0
        arms = (
            f'<path d="M-30 -76 Q-56 -48 -36 -14" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
            f'<path d="M-30 -76 Q-56 -48 -36 -14" fill="none" stroke="{KARTIKEYA_SKIN}" stroke-width="9.5" stroke-linecap="round"/>'
            + _grip_fingers_wrap(-36.0, -14.0, KARTIKEYA_SKIN, rot_deg=18.0, scale=0.86)
            + f'<path d="M30 -76 Q66 -84 {vx:.1f} {vy:.1f}" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
            + f'<path d="M30 -76 Q66 -84 {vx:.1f} {vy:.1f}" fill="none" stroke="{KARTIKEYA_SKIN}" stroke-width="9.5" stroke-linecap="round"/>'
            + _grip_palm_back(vx, vy, KARTIKEYA_SKIN, rot_deg=v_shaft_ang, scale=0.95)
        )
        vel = (
            f'<g transform="translate({vx:.1f} {vy:.1f}) rotate({v_rot:.1f})">'
            + (_weapon_thrust_wake(-12, 4, 134, -40, impact, outer_col=EMERALD, inner_col=GOLD_HI) if impact > 0.08 else "")
            + f'<path d="M-78 24 L82 -24" stroke="{INK}" stroke-width="10.5" stroke-linecap="round"/>'
            + f'<path d="M-78 24 L82 -24" stroke="{GOLD}" stroke-width="6.2" stroke-linecap="round"/>'
            + f'<path d="M68 -20 Q92 -42 128 -38 Q106 -10 74 -12 Z" fill="{GOLD_HI}" stroke="{INK}" stroke-width="3.6"/>'
            + f'<path d="M84 -24 L114 -32" stroke="{BUTTER}" stroke-width="3.2" stroke-linecap="round"/>'
            + "</g>"
            + _grip_fingers_wrap(vx, vy, KARTIKEYA_SKIN, rot_deg=v_shaft_ang, scale=0.95)
        )
        head = _deity_head_crown(0, -124, KARTIKEYA_SKIN, GOLD, VERMILION, front=True, peacock_crest=True)
        return (
            f'<g class="vahana-rider" data-rider="kartikeya" transform="translate({sx + brace_dx:.1f} {sy + bob:.1f}) rotate({lean:.1f} 0 0)">'
            f"{halo}{sash}{cushion}{legs}{torso}{head}{arms}{vel}</g>"
        )

    # SIDE / THREE-QUARTER: saddle-locked knee grip + stabilizing collar fist + closed-fist Vel thrust!
    halo = _deity_halo(-4, -132, 50, GOLD_HI)
    sash = (
        f'<path d="M-16 -84 Q{-94 - 26 * strike:.1f} {-106 - 14 * strike:.1f} {-146 - 26 * strike:.1f} {-52 - 14 * strike:.1f} '
        f'Q{-96 - 12 * strike:.1f} {-48 - 6 * strike:.1f} -18 -54 Z" fill="{FLAME}" stroke="{INK}" stroke-width="4.0"/>'
        f'<path d="M-22 -78 Q{-90 - 20 * strike:.1f} {-92 - 10 * strike:.1f} {-134 - 20 * strike:.1f} {-56 - 10 * strike:.1f}" '
        f'fill="none" stroke="{GOLD_HI}" stroke-width="3.6" stroke-linecap="round"/>'
    )
    legs = (
        f'<path d="M-36 -8 Q2 -20 38 -6 Q28 16 -32 14 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>'
        f'<path d="M-24 -20 Q16 -18 34 14 L20 48 Q4 50 -4 18 L-28 6 Z" '
        f'fill="{VERMILION}" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
        f'<path d="M-12 -8 Q12 -2 18 24" fill="none" stroke="{GOLD_HI}" stroke-width="3.6" stroke-linecap="round"/>'
        f'<ellipse cx="14" cy="48" rx="12" ry="6" fill="{GOLD}" stroke="{INK}" stroke-width="2.8"/>'
    )
    torso = _v80_kavacha_cuirass(front=False, style="varman", primary=GOLD, highlight=GOLD_HI, shade=GOLD_DK, accent=VERMILION)
    rear_arm = (
        f'<path d="M-8 -78 Q18 -46 44 -26" fill="none" stroke="{INK}" stroke-width="13.5" stroke-linecap="round"/>'
        f'<path d="M-8 -78 Q18 -46 44 -26" fill="none" stroke="{KARTIKEYA_SKIN}" stroke-width="8.5" stroke-linecap="round"/>'
        + _grip_fingers_wrap(44.0, -26.0, KARTIKEYA_SKIN, rot_deg=15.0, scale=0.84)
    )
    hx = 52.0 + lunge
    hy = -82.0 - 12.0 * coil + 6.0 * strike
    elbow_x = 24.0 + lunge * 0.42
    elbow_y = -66.0 - 12.0 * coil - 6.0 * strike
    vel_ang = -5.0 * coil + 8.5 * strike
    rad_v = math.radians(vel_ang)
    ca_v, sa_v = math.cos(rad_v), math.sin(rad_v)
    tip_x = hx + 156.0 * ca_v
    tip_y = hy + 156.0 * sa_v
    tail_x = hx - 92.0 * ca_v
    tail_y = hy - 92.0 * sa_v
    lead_arm = (
        f'<path d="M10 -82 Q{elbow_x:.1f} {elbow_y:.1f} {hx:.1f} {hy:.1f}" '
        f'fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
        f'<path d="M10 -82 Q{elbow_x:.1f} {elbow_y:.1f} {hx:.1f} {hy:.1f}" '
        f'fill="none" stroke="{KARTIKEYA_SKIN}" stroke-width="9.5" stroke-linecap="round"/>'
        + _grip_palm_back(hx, hy, KARTIKEYA_SKIN, rot_deg=vel_ang, scale=0.95)
    )
    vel = (
        _weapon_thrust_wake(hx + 16 * ca_v, hy + 16 * sa_v, tip_x + 48 * ca_v, tip_y + 48 * sa_v, max(impact, strike * 0.70), outer_col=EMERALD, inner_col=GOLD_HI)
        + f'<path d="M{tail_x:.1f} {tail_y:.1f} L{tip_x:.1f} {tip_y:.1f}" stroke="{INK}" stroke-width="10.5" stroke-linecap="round"/>'
        + f'<path d="M{tail_x:.1f} {tail_y:.1f} L{tip_x:.1f} {tip_y:.1f}" stroke="{GOLD}" stroke-width="6.2" stroke-linecap="round"/>'
        + f'<g transform="translate({tip_x:.1f} {tip_y:.1f}) rotate({vel_ang:.1f})">'
        + f'<path d="M-8 0 Q14 -26 58 0 Q14 26 -8 0 Z" fill="{GOLD_HI}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
        + f'<path d="M2 0 L46 0" stroke="{BUTTER}" stroke-width="3.6" stroke-linecap="round"/>'
        + f'<circle cx="10" cy="0" r="4.2" fill="{VERMILION}" stroke="none"/>'
        + "</g>"
        + _grip_fingers_wrap(hx, hy, KARTIKEYA_SKIN, rot_deg=vel_ang, scale=0.95)
    )
    head = _deity_head_crown(6, -124, KARTIKEYA_SKIN, GOLD, VERMILION, front=False, peacock_crest=True)
    return (
        f'<g class="vahana-rider" data-rider="kartikeya" transform="translate({sx + brace_dx:.1f} {sy + bob:.1f}) rotate({lean:.1f} 0 0)">'
        f"{halo}{sash}{rear_arm}{cushion}{legs}{torso}{head}{lead_arm}{vel}</g>"
    )


def _render_rider_shiva(
    sx: float,
    sy: float,
    coil: float,
    strike: float,
    impact: float,
    view: str,
) -> str:
    """Lord Shiva saddle-locked on Nandi with rudraksha/tiger-skin regalia & closed-fist Trishula."""
    front = view == "front"
    lean, brace_dx, bob, squash = _rider_recoil_kinematics(
        coil, strike, impact, front=front, lean_fwd=12.5, recoil_deg=5.4, bob_amp=4.2
    )
    lunge = -20.0 * coil + 46.0 * strike
    cushion = _saddle_cushion_lock(front=front, primary_col=CRIMSON, trim_col=GOLD_HI, squash=squash)

    if front:
        halo = _deity_halo(0, -134, 58, GOLD_HI)
        legs = (
            f'<path d="M-52 10 Q-58 -22 -24 -30 L24 -30 Q58 -22 52 10 Q0 20 -52 10 Z" fill="{TIGER_GOLD}" stroke="{INK}" stroke-width="4.8"/>'
            f'<path d="M-36 -8 L-16 -4 M16 -4 L36 -8 M-24 6 L24 6" stroke="{UMBER}" stroke-width="3.6" stroke-linecap="round"/>'
        )
        torso = (
            f'<path d="M-32 -28 L-36 -94 Q0 -106 36 -94 L32 -28 Z" fill="{SHIVA_SKIN}" stroke="{INK}" stroke-width="4.8"/>'
            f'<path d="M-24 -88 Q0 -56 24 -88" fill="none" stroke="{UMBER}" stroke-width="5.5" stroke-dasharray="5 5"/>'
            f'<path d="M-26 -72 L24 -32" stroke="{TIGER_GOLD}" stroke-width="8.5" stroke-linecap="round"/>'
            f'<path d="M-34 -34 Q0 -26 34 -34 L32 -24 Q0 -16 -32 -24 Z" fill="{KAVACHA_BRONZE}" stroke="{INK}" stroke-width="3.0"/>'
        )
        tx = 56.0
        tr_y = -66.0 - 16.0 * coil + 20.0 * strike
        tr_rot = -12.0 + 16.0 * strike
        tr_shaft_ang = tr_rot - 15.0
        arms = (
            f'<path d="M-34 -80 Q-62 -50 -42 -10" fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
            f'<path d="M-34 -80 Q-62 -50 -42 -10" fill="none" stroke="{SHIVA_SKIN}" stroke-width="10" stroke-linecap="round"/>'
            + _grip_fingers_wrap(-42.0, -10.0, SHIVA_SKIN, rot_deg=14.0, scale=0.90, bangle_col=UMBER)
            + f'<path d="M34 -80 Q68 -78 {tx:.1f} {tr_y:.1f}" fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
            + f'<path d="M34 -80 Q68 -78 {tx:.1f} {tr_y:.1f}" fill="none" stroke="{SHIVA_SKIN}" stroke-width="10" stroke-linecap="round"/>'
            + _grip_palm_back(tx, tr_y, SHIVA_SKIN, rot_deg=tr_shaft_ang, scale=0.96, bangle_col=UMBER)
        )
        trishula = (
            f'<g transform="translate({tx:.1f} {tr_y:.1f}) rotate({tr_rot:.1f})">'
            + (_weapon_thrust_wake(-10, 4, 140, -36, impact, outer_col=VERMILION, inner_col=GOLD_HI) if impact > 0.08 else "")
            + f'<path d="M-84 22 L84 -22" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>'
            + f'<path d="M-84 22 L84 -22" stroke="{GOLD}" stroke-width="6.5" stroke-linecap="round"/>'
            + f'<path d="M72 -18 Q94 -44 124 -38 Q102 -20 90 -12 M72 -18 Q100 6 122 -8 Q100 -10 90 -12 '
            + f'M82 -20 L138 -34 L88 -12 Z" fill="{GOLD_HI}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
            + "</g>"
            + _grip_fingers_wrap(tx, tr_y, SHIVA_SKIN, rot_deg=tr_shaft_ang, scale=0.96, bangle_col=UMBER)
        )
        head = _deity_head_crown(0, -128, SHIVA_SKIN, GOLD, VERMILION, front=True, shiva_jatas=True)
        return (
            f'<g class="vahana-rider" data-rider="shiva" transform="translate({sx + brace_dx:.1f} {sy + bob:.1f}) rotate({lean:.1f} 0 0)">'
            f"{halo}{cushion}{legs}{torso}{head}{arms}{trishula}</g>"
        )

    # SIDE / THREE-QUARTER: rock-solid anchored seated posture on Nandi's saddle + hand-locked Trishula!
    halo = _deity_halo(-4, -134, 54, GOLD_HI)
    legs = (
        f'<path d="M-28 -22 Q22 -22 42 14 L26 56 Q6 58 -4 20 L-32 8 Z" '
        f'fill="{TIGER_GOLD}" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
        f'<path d="M-16 -10 L14 -4 M-6 8 L22 16 M4 26 L24 32" stroke="{UMBER}" stroke-width="3.6" stroke-linecap="round"/>'
        f'<ellipse cx="20" cy="56" rx="14" ry="7" fill="{SHIVA_SKIN}" stroke="{INK}" stroke-width="3.2"/>'
        f'<path d="M10 48 Q20 54 30 48" fill="none" stroke="{GOLD}" stroke-width="4.2"/>'
    )
    torso = (
        f'<path d="M-24 -20 L-22 -96 Q2 -108 26 -94 L22 -20 Z" fill="{SHIVA_SKIN}" stroke="{INK}" stroke-width="4.8"/>'
        f'<path d="M-18 -86 L20 -32" stroke="{TIGER_GOLD}" stroke-width="8.5" stroke-linecap="round"/>'
        f'<path d="M-14 -92 Q2 -68 18 -90" fill="none" stroke="{UMBER}" stroke-width="4.8" stroke-dasharray="4 4"/>'
        f'<path d="M-24 -28 Q2 -20 24 -28 L22 -18 Q2 -12 -22 -18 Z" fill="{KAVACHA_BRONZE}" stroke="{INK}" stroke-width="3.0"/>'
    )
    rear_arm = (
        f'<path d="M-10 -82 Q24 -52 54 -22" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
        f'<path d="M-10 -82 Q24 -52 54 -22" fill="none" stroke="{SHIVA_SKIN}" stroke-width="9.5" stroke-linecap="round"/>'
        + _grip_fingers_wrap(54.0, -22.0, SHIVA_SKIN, rot_deg=24.0, scale=0.88, bangle_col=UMBER)
    )
    hx = 54.0 + lunge
    hy = -84.0 + 4.0 * strike + 6.0 * coil
    tr_ang = -1.5 + 3.0 * strike
    rad_s = math.radians(tr_ang)
    ca_s, sa_s = math.cos(rad_s), math.sin(rad_s)
    tip_x = hx + 162.0 * ca_s
    tip_y = hy + 162.0 * sa_s
    tail_x = hx - 94.0 * ca_s
    tail_y = hy - 94.0 * sa_s
    lead_arm = (
        f'<path d="M12 -84 Q{34 + lunge * 0.45:.1f} {-84 + 2 * strike:.1f} {hx:.1f} {hy:.1f}" '
        f'fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
        f'<path d="M12 -84 Q{34 + lunge * 0.45:.1f} {-84 + 2 * strike:.1f} {hx:.1f} {hy:.1f}" '
        f'fill="none" stroke="{SHIVA_SKIN}" stroke-width="10" stroke-linecap="round"/>'
        + _grip_palm_back(hx, hy, SHIVA_SKIN, rot_deg=tr_ang, scale=0.98, bangle_col=UMBER)
    )
    trishula = (
        _weapon_thrust_wake(hx + 20 * ca_s, hy + 20 * sa_s, tip_x + 42 * ca_s, tip_y + 42 * sa_s, max(impact, strike * 0.72), outer_col=VERMILION, inner_col=GOLD_HI)
        + f'<path d="M{tail_x:.1f} {tail_y:.1f} L{tip_x:.1f} {tip_y:.1f}" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>'
        + f'<path d="M{tail_x:.1f} {tail_y:.1f} L{tip_x:.1f} {tip_y:.1f}" stroke="{GOLD}" stroke-width="6.5" stroke-linecap="round"/>'
        + f'<g transform="translate({tip_x:.1f} {tip_y:.1f}) rotate({tr_ang:.1f})">'
        + f'<path d="M-12 0 Q10 -30 42 -24 Q18 -10 8 -4 M-12 0 Q10 30 42 24 Q18 10 8 4 M-4 -6 L54 0 L-4 6 Z" '
        + f'fill="{GOLD_HI}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
        + f'<path d="M-24 -8 L-16 8 L-8 -8 L-16 -2 Z" fill="{CRIMSON}" stroke="{INK}" stroke-width="2.2"/>'
        + "</g>"
        + _grip_fingers_wrap(hx, hy, SHIVA_SKIN, rot_deg=tr_ang, scale=0.98, bangle_col=UMBER)
    )
    head = _deity_head_crown(6, -128, SHIVA_SKIN, GOLD, VERMILION, front=False, shiva_jatas=True)
    return (
        f'<g class="vahana-rider" data-rider="shiva" transform="translate({sx + brace_dx:.1f} {sy + bob:.1f}) rotate({lean:.1f} 0 0)">'
        f"{halo}{rear_arm}{cushion}{legs}{torso}{head}{lead_arm}{trishula}</g>"
    )


def _render_rider_virabhadra(
    sx: float,
    sy: float,
    coil: float,
    strike: float,
    impact: float,
    view: str,
) -> str:
    """Wrathful Virabhadra saddle-locked on Nandi with v80 varman_lamellar kavacha, spiked pauldrons & blazing Trishula."""
    front = view == "front"
    lean, brace_dx, bob, squash = _rider_recoil_kinematics(
        coil, strike, impact, front=front, lean_fwd=15.0, recoil_deg=5.8, bob_amp=4.6
    )
    lunge = -22.0 * coil + 52.0 * strike
    cushion = _saddle_cushion_lock(front=front, primary_col=CRIMSON_DK, trim_col=GOLD_HI, squash=squash)

    if front:
        halo = _deity_halo(0, -134, 62, FLAME)
        legs = (
            f'<path d="M-52 10 Q-58 -22 -24 -30 L24 -30 Q58 -22 52 10 Q0 20 -52 10 Z" fill="{CRIMSON_DK}" stroke="{INK}" stroke-width="4.8"/>'
            f'<path d="M-42 6 Q0 14 42 6" fill="none" stroke="{GOLD_HI}" stroke-width="4.8" stroke-linecap="round"/>'
        )
        torso = _v80_kavacha_cuirass(front=True, style="virabhadra", primary=GOLD, highlight=GOLD_HI, shade=KAVACHA_DARK, accent=VERMILION)
        tx = 58.0
        tr_y = -66.0 - 18.0 * coil + 22.0 * strike
        tr_rot = -12.0 + 18.0 * strike
        tr_shaft_ang = tr_rot - 15.0
        arms = (
            f'<path d="M-36 -80 Q-64 -50 -44 -10" fill="none" stroke="{INK}" stroke-width="16.5" stroke-linecap="round"/>'
            f'<path d="M-36 -80 Q-64 -50 -44 -10" fill="none" stroke="{VIRABHADRA_SKIN}" stroke-width="10.2" stroke-linecap="round"/>'
            + _grip_fingers_wrap(-44.0, -10.0, VIRABHADRA_SKIN, rot_deg=14.0, scale=0.92, bangle_col=GOLD)
            + f'<path d="M36 -80 Q70 -78 {tx:.1f} {tr_y:.1f}" fill="none" stroke="{INK}" stroke-width="16.5" stroke-linecap="round"/>'
            + f'<path d="M36 -80 Q70 -78 {tx:.1f} {tr_y:.1f}" fill="none" stroke="{VIRABHADRA_SKIN}" stroke-width="10.2" stroke-linecap="round"/>'
            + _grip_palm_back(tx, tr_y, VIRABHADRA_SKIN, rot_deg=tr_shaft_ang, scale=0.98, bangle_col=GOLD)
        )
        trishula = (
            f'<g transform="translate({tx:.1f} {tr_y:.1f}) rotate({tr_rot:.1f})">'
            + _weapon_thrust_wake(-10, 4, 142, -36, max(impact, strike * 0.75), outer_col=VERMILION, inner_col=GOLD_HI)
            + f'<path d="M-84 22 L84 -22" stroke="{INK}" stroke-width="11.5" stroke-linecap="round"/>'
            + f'<path d="M-84 22 L84 -22" stroke="{KAVACHA_BRONZE}" stroke-width="6.8" stroke-linecap="round"/>'
            + f'<path d="M72 -18 Q94 -44 126 -38 Q104 -20 90 -12 M72 -18 Q100 6 124 -8 Q102 -10 90 -12 '
            + f'M82 -20 L142 -34 L88 -12 Z" fill="{FLAME}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
            + "</g>"
            + _grip_fingers_wrap(tx, tr_y, VIRABHADRA_SKIN, rot_deg=tr_shaft_ang, scale=0.98, bangle_col=GOLD)
        )
        head = _deity_head_crown(0, -128, VIRABHADRA_SKIN, GOLD, VERMILION, front=True, shiva_jatas=True)
        return (
            f'<g class="vahana-rider" data-rider="virabhadra" transform="translate({sx + brace_dx:.1f} {sy + bob:.1f}) rotate({lean:.1f} 0 0)">'
            f"{halo}{cushion}{legs}{torso}{head}{arms}{trishula}</g>"
        )

    # SIDE / THREE-QUARTER: Virabhadra in full wrathful war-plate locking blazing Trishula!
    halo = _deity_halo(-4, -134, 58, FLAME)
    legs = (
        f'<path d="M-28 -22 Q22 -22 42 14 L26 56 Q6 58 -4 20 L-32 8 Z" '
        f'fill="{CRIMSON_DK}" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
        f'<path d="M-12 -8 Q14 -2 22 24" fill="none" stroke="{GOLD_HI}" stroke-width="3.6" stroke-linecap="round"/>'
        f'<ellipse cx="20" cy="56" rx="14" ry="7" fill="{KAVACHA_BRONZE}" stroke="{INK}" stroke-width="3.2"/>'
    )
    torso = _v80_kavacha_cuirass(front=False, style="virabhadra", primary=GOLD, highlight=GOLD_HI, shade=KAVACHA_DARK, accent=VERMILION)
    rear_arm = (
        f'<path d="M-10 -82 Q24 -52 54 -22" fill="none" stroke="{INK}" stroke-width="15.5" stroke-linecap="round"/>'
        f'<path d="M-10 -82 Q24 -52 54 -22" fill="none" stroke="{VIRABHADRA_SKIN}" stroke-width="9.8" stroke-linecap="round"/>'
        + _grip_fingers_wrap(54.0, -22.0, VIRABHADRA_SKIN, rot_deg=24.0, scale=0.90, bangle_col=GOLD)
    )
    hx = 56.0 + lunge
    hy = -84.0 + 4.0 * strike + 6.0 * coil
    tr_ang = -2.0 + 3.5 * strike
    rad_v = math.radians(tr_ang)
    ca_v, sa_v = math.cos(rad_v), math.sin(rad_v)
    tip_x = hx + 166.0 * ca_v
    tip_y = hy + 166.0 * sa_v
    tail_x = hx - 94.0 * ca_v
    tail_y = hy - 94.0 * sa_v
    lead_arm = (
        f'<path d="M12 -84 Q{36 + lunge * 0.45:.1f} {-84 + 2 * strike:.1f} {hx:.1f} {hy:.1f}" '
        f'fill="none" stroke="{INK}" stroke-width="16.5" stroke-linecap="round"/>'
        f'<path d="M12 -84 Q{36 + lunge * 0.45:.1f} {-84 + 2 * strike:.1f} {hx:.1f} {hy:.1f}" '
        f'fill="none" stroke="{VIRABHADRA_SKIN}" stroke-width="10.2" stroke-linecap="round"/>'
        + _grip_palm_back(hx, hy, VIRABHADRA_SKIN, rot_deg=tr_ang, scale=1.0, bangle_col=GOLD)
    )
    trishula = (
        _weapon_thrust_wake(hx + 20 * ca_v, hy + 20 * sa_v, tip_x + 48 * ca_v, tip_y + 48 * sa_v, max(impact, strike * 0.78), outer_col=VERMILION, inner_col=GOLD_HI)
        + f'<path d="M{tail_x:.1f} {tail_y:.1f} L{tip_x:.1f} {tip_y:.1f}" stroke="{INK}" stroke-width="11.5" stroke-linecap="round"/>'
        + f'<path d="M{tail_x:.1f} {tail_y:.1f} L{tip_x:.1f} {tip_y:.1f}" stroke="{KAVACHA_BRONZE}" stroke-width="6.8" stroke-linecap="round"/>'
        + f'<g transform="translate({tip_x:.1f} {tip_y:.1f}) rotate({tr_ang:.1f})">'
        + f'<path d="M-12 0 Q10 -32 44 -26 Q20 -10 8 -4 M-12 0 Q10 32 44 26 Q20 10 8 4 M-4 -6 L58 0 L-4 6 Z" '
        + f'fill="{FLAME}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
        + f'<path d="M-24 -8 L-16 8 L-8 -8 L-16 -2 Z" fill="{GOLD_HI}" stroke="{INK}" stroke-width="2.2"/>'
        + "</g>"
        + _grip_fingers_wrap(hx, hy, VIRABHADRA_SKIN, rot_deg=tr_ang, scale=1.0, bangle_col=GOLD)
    )
    head = _deity_head_crown(6, -128, VIRABHADRA_SKIN, GOLD, VERMILION, front=False, shiva_jatas=True)
    return (
        f'<g class="vahana-rider" data-rider="virabhadra" transform="translate({sx + brace_dx:.1f} {sy + bob:.1f}) rotate({lean:.1f} 0 0)">'
        f"{halo}{rear_arm}{cushion}{legs}{torso}{head}{lead_arm}{trishula}</g>"
    )


def _flame_wake_trails(
    cx: float,
    cy: float,
    intensity: float,
    scale: float = 1.0,
    front: bool = False,
) -> str:
    """Warm-saffron & vermilion sacred flame wake ribbons for Agni on Mesha."""
    if intensity <= 0.05:
        return ""
    s = scale * (0.76 + 0.34 * intensity)
    out = [f'<g opacity="{min(0.95, intensity):.3f}">']
    if front:
        for sg in (-1, 1):
            for idx, (ox, oy, h) in enumerate(((122, -46, 138), (168, 8, 114), (92, -104, 108))):
                px, py = cx + sg * ox * s, cy + oy * s
                w = (26.0 - idx * 4.0) * s
                d = (
                    f"M{px:.1f} {py + h * 0.35 * s:.1f} "
                    f"Q{px + sg * w * 1.3:.1f} {py:.1f} {px + sg * w * 0.45:.1f} {py - h * 0.65 * s:.1f} "
                    f"Q{px - sg * w * 0.35:.1f} {py - h * 0.15 * s:.1f} {px:.1f} {py + h * 0.35 * s:.1f} Z"
                )
                out.append(
                    f'<path d="{d}" fill="{VERMILION if idx % 2 == 0 else FLAME}" stroke="{INK}" stroke-width="3.0" opacity="0.86"/>'
                    f'<path d="M{px:.1f} {py + h * 0.18 * s:.1f} Q{px + sg * w * 0.6:.1f} {py - h * 0.12 * s:.1f} {px + sg * w * 0.25:.1f} {py - h * 0.44 * s:.1f}" '
                    f'fill="none" stroke="{GOLD_HI}" stroke-width="{max(2.6, 5.2 * s):.1f}" stroke-linecap="round"/>'
                )
    else:
        ribbons = [
            (-26, -72, 235, 30, VERMILION, GOLD_HI),
            (18, -14, 268, 34, FLAME, BUTTER),
            (-10, 48, 215, 24, VERMILION_HI, GOLD_HI),
        ]
        for ox, oy, L, w, c_out, c_in in ribbons:
            x0, y0 = cx + ox * s, cy + oy * s
            x1 = x0 - L * s
            ym = y0 - 24.0 * s
            d = (
                f"M{x0:.1f} {y0:.1f} Q{(x0 + x1) * 0.52:.1f} {ym - w * s:.1f} {x1:.1f} {y0 - 8 * s:.1f} "
                f"Q{(x0 + x1) * 0.48:.1f} {ym + w * 0.65 * s:.1f} {x0:.1f} {y0 + 12 * s:.1f} Z"
            )
            out.append(
                f'<path d="{d}" fill="{c_out}" stroke="{INK}" stroke-width="3.0" opacity="0.86"/>'
                f'<path d="M{x0 - 12 * s:.1f} {y0 + 2 * s:.1f} Q{(x0 + x1) * 0.50:.1f} {ym - w * 0.25 * s:.1f} {x1 + 26 * s:.1f} {y0 - 6 * s:.1f}" '
                f'fill="none" stroke="{c_in}" stroke-width="{max(2.8, 5.5 * s):.1f}" stroke-linecap="round"/>'
            )
    out.append("</g>")
    return "".join(out)


def _ground_ember_burst(cx: float, cy: float, intensity: float, scale: float = 1.0) -> str:
    """Glowing warm-saffron & vermilion ground embers kicked up along the battlefield."""
    if intensity <= 0.05:
        return ""
    s = scale * (0.74 + 0.34 * intensity)
    out = [f'<g opacity="{min(0.95, intensity):.3f}">']
    specs = [
        (-138, -28, 7.5, VERMILION),
        (-92, -64, 6.2, GOLD_HI),
        (-44, -34, 8.2, FLAME),
        (16, -58, 6.6, BUTTER),
        (64, -26, 7.8, VERMILION_HI),
        (114, -52, 5.8, GOLD_HI),
        (-168, -56, 5.2, FLAME),
        (146, -18, 6.0, VERMILION),
    ]
    for dx, dy, r, col in specs:
        px = cx + dx * s
        py = cy + dy * s * (0.65 + 0.45 * intensity)
        out.append(
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="{r * 1.45 * s:.1f}" fill="{FLAME}" opacity="0.34" stroke="none"/>'
            f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{r * s:.1f}" ry="{r * 0.62 * s:.1f}" '
            f'fill="{col}" stroke="{INK}" stroke-width="1.8" transform="rotate(-24 {px:.1f} {py:.1f})"/>'
        )
    out.append("</g>")
    return "".join(out)


def _jade_wave_crest(cx: float, cy: float, intensity: float, scale: float = 1.0, front: bool = False) -> str:
    """Layered warm-jade & ivory-foam ocean wave crest for Varuna on Makara."""
    s = scale * (0.90 + 0.16 * intensity)
    if front:
        return (
            f'<g opacity="{0.86 + 0.12 * intensity:.2f}">'
            f'<path d="M{cx - 260 * s:.1f} {cy + 26 * s:.1f} '
            f'Q{cx - 185 * s:.1f} {cy - 48 * s:.1f} {cx - 95 * s:.1f} {cy - 12 * s:.1f} '
            f'Q{cx:.1f} {cy - 54 * s:.1f} {cx + 95 * s:.1f} {cy - 12 * s:.1f} '
            f'Q{cx + 185 * s:.1f} {cy - 48 * s:.1f} {cx + 260 * s:.1f} {cy + 26 * s:.1f} '
            f'Q{cx:.1f} {cy + 62 * s:.1f} {cx - 260 * s:.1f} {cy + 26 * s:.1f} Z" '
            f'fill="{JADE_WAVE}" stroke="{WATER_DEEP}" stroke-width="4.6"/>'
            f'<path d="M{cx - 238 * s:.1f} {cy + 12 * s:.1f} '
            f'Q{cx - 172 * s:.1f} {cy - 34 * s:.1f} {cx - 92 * s:.1f} {cy - 2 * s:.1f} '
            f'Q{cx:.1f} {cy - 38 * s:.1f} {cx + 92 * s:.1f} {cy - 2 * s:.1f} '
            f'Q{cx + 172 * s:.1f} {cy - 34 * s:.1f} {cx + 238 * s:.1f} {cy + 12 * s:.1f}" '
            f'fill="none" stroke="{JADE_FOAM}" stroke-width="8.5" stroke-linecap="round"/>'
            f"</g>"
        )
    return (
        f'<g opacity="{0.88 + 0.10 * intensity:.2f}">'
        f'<path d="M{cx - 330 * s:.1f} {cy + 24 * s:.1f} '
        f'Q{cx - 230 * s:.1f} {cy - 54 * s:.1f} {cx - 120 * s:.1f} {cy - 14 * s:.1f} '
        f'Q{cx - 18 * s:.1f} {cy - 68 * s:.1f} {cx + 92 * s:.1f} {cy - 18 * s:.1f} '
        f'Q{cx + 210 * s:.1f} {cy - 74 * s:.1f} {cx + 305 * s:.1f} {cy - 22 * s:.1f} '
        f'Q{cx + 345 * s:.1f} {cy + 2 * s:.1f} {cx + 355 * s:.1f} {cy + 26 * s:.1f} '
        f'Q{cx + 140 * s:.1f} {cy + 58 * s:.1f} {cx:.1f} {cy + 48 * s:.1f} '
        f'Q{cx - 175 * s:.1f} {cy + 56 * s:.1f} {cx - 330 * s:.1f} {cy + 24 * s:.1f} Z" '
        f'fill="{JADE_WAVE}" stroke="{WATER_DEEP}" stroke-width="4.8"/>'
        f'<path d="M{cx - 310 * s:.1f} {cy + 12 * s:.1f} '
        f'Q{cx - 218 * s:.1f} {cy - 38 * s:.1f} {cx - 116 * s:.1f} {cy - 4 * s:.1f} '
        f'Q{cx - 16 * s:.1f} {cy - 50 * s:.1f} {cx + 90 * s:.1f} {cy - 8 * s:.1f} '
        f'Q{cx + 206 * s:.1f} {cy - 56 * s:.1f} {cx + 298 * s:.1f} {cy - 10 * s:.1f}" '
        f'fill="none" stroke="{JADE_FOAM}" stroke-width="9.0" stroke-linecap="round"/>'
        f'<path d="M{cx + 230 * s:.1f} {cy - 40 * s:.1f} Q{cx + 278 * s:.1f} {cy - 86 * s:.1f} {cx + 318 * s:.1f} {cy - 56 * s:.1f} '
        f'Q{cx + 294 * s:.1f} {cy - 44 * s:.1f} {cx + 278 * s:.1f} {cy - 28 * s:.1f}" '
        f'fill="{JADE_FOAM}" stroke="{WATER_DEEP}" stroke-width="3.2"/>'
        f"</g>"
    )


def _lotus_wing_wash_trails(cx: float, cy: float, intensity: float, scale: float = 1.0, front: bool = False) -> str:
    """Golden lotus-spark wing-wash slipstream trails for Lakshmi on Uluka."""
    if intensity <= 0.05:
        return ""
    s = scale * (0.78 + 0.30 * intensity)
    out = [f'<g opacity="{min(0.95, intensity):.3f}">']
    if front:
        for sg in (-1, 1):
            d1 = f"M{cx + sg * 155 * s:.1f} {cy - 78 * s:.1f} Q{cx + sg * 245 * s:.1f} {cy - 142 * s:.1f} {cx + sg * 278 * s:.1f} {cy - 208 * s:.1f}"
            d2 = f"M{cx + sg * 138 * s:.1f} {cy - 18 * s:.1f} Q{cx + sg * 224 * s:.1f} {cy - 68 * s:.1f} {cx + sg * 258 * s:.1f} {cy - 134 * s:.1f}"
            out.append(
                f'<path d="{d1}" fill="none" stroke="{GOLD_HI}" stroke-width="7.2" stroke-linecap="round" opacity="0.86"/>'
                f'<path d="{d1}" fill="none" stroke="{BUTTER}" stroke-width="3.0" stroke-linecap="round"/>'
                f'<path d="{d2}" fill="none" stroke="{LOTUS_PINK}" stroke-width="5.2" stroke-linecap="round" opacity="0.82"/>'
            )
            for px, py, r in ((218, -124, 9.5), (256, -184, 8.0), (192, -62, 7.5)):
                x_p, y_p = cx + sg * px * s, cy + py * s
                out.append(
                    f'<path d="M{x_p:.1f} {y_p - r * s:.1f} Q{x_p + r * 0.7 * s:.1f} {y_p:.1f} {x_p:.1f} {y_p + r * s:.1f} '
                    f'Q{x_p - r * 0.7 * s:.1f} {y_p:.1f} {x_p:.1f} {y_p - r * s:.1f} Z" '
                    f'fill="{LOTUS_PINK}" stroke="{INK}" stroke-width="2.0"/>'
                    f'<circle cx="{x_p - sg * 14 * s:.1f}" cy="{y_p + 12 * s:.1f}" r="{3.6 * s:.1f}" fill="{GOLD_HI}" stroke="none"/>'
                )
    else:
        for oy, c1, w1 in ((-118, GOLD_HI, 7.8), (-62, BUTTER, 5.6), (-10, LOTUS_PINK, 5.4)):
            x0, y0 = cx - 42 * s, cy + oy * s
            x1, y1 = cx - 285 * s, cy + (oy - 72) * s
            out.append(
                f'<path d="M{x0:.1f} {y0:.1f} Q{(x0 + x1) * 0.5:.1f} {y0 - 18 * s:.1f} {x1:.1f} {y1:.1f}" '
                f'fill="none" stroke="{c1}" stroke-width="{w1:.1f}" stroke-linecap="round" opacity="0.88"/>'
            )
        for dx, dy, r in ((-112, -134, 10.5), (-186, -162, 9.0), (-242, -118, 8.5), (-154, -42, 8.0), (-228, -58, 7.2)):
            px, py = cx + dx * s, cy + dy * s
            out.append(
                f'<path d="M{px:.1f} {py - r * s:.1f} Q{px + r * 0.75 * s:.1f} {py:.1f} {px:.1f} {py + r * s:.1f} '
                f'Q{px - r * 0.75 * s:.1f} {py:.1f} {px:.1f} {py - r * s:.1f} Z" '
                f'fill="{LOTUS_PINK}" stroke="{INK}" stroke-width="2.0"/>'
                f'<circle cx="{px + 12 * s:.1f}" cy="{py - 10 * s:.1f}" r="{4.2 * s:.1f}" fill="{GOLD_HI}" stroke="none"/>'
            )
    out.append("</g>")
    return "".join(out)


def _render_rider_agni(
    sx: float,
    sy: float,
    coil: float,
    strike: float,
    impact: float,
    view: str,
) -> str:
    """Lord Agni seated on Mesha with blazing fire-halo, sacred saffron drape, and flaming Shakti spear."""
    front = view == "front"
    lean, brace_dx, bob, squash = _rider_recoil_kinematics(
        coil, strike, impact, front=front, lean_fwd=15.0, recoil_deg=5.6, bob_amp=4.6
    )
    lunge = -18.0 * coil + 48.0 * strike
    cushion = _saddle_cushion_lock(front=front, primary_col=AGNI_ROBE, trim_col=GOLD_HI, squash=squash)

    def _flame_halo(cx_h: float, cy_h: float, r_h: float) -> str:
        pts = []
        for i in range(18):
            a = math.radians(i * 20.0 - 90.0)
            rr = r_h * (1.22 if i % 2 == 0 else 0.84)
            pts.append(f"{cx_h + rr * math.cos(a):.1f} {cy_h + rr * math.sin(a):.1f}")
        return (
            f'<path d="M{" L".join(pts)} Z" fill="{FLAME}" opacity="0.46" stroke="{VERMILION}" stroke-width="3.0"/>'
            f'<circle cx="{cx_h:.1f}" cy="{cy_h:.1f}" r="{r_h * 0.72:.1f}" fill="{GOLD_HI}" opacity="0.52" stroke="none"/>'
        )

    if front:
        halo = _flame_halo(0, -134, 56)
        scarf = (
            f'<path d="M-40 -84 Q-96 -104 -118 -46 Q-82 -54 -44 -60 Z" fill="{FLAME}" stroke="{INK}" stroke-width="3.6"/>'
            f'<path d="M40 -84 Q96 -104 118 -46 Q82 -54 44 -60 Z" fill="{FLAME}" stroke="{INK}" stroke-width="3.6"/>'
        )
        legs = f'<path d="M-42 8 Q-50 -20 -22 -28 L22 -28 Q50 -20 42 8 Q0 16 -42 8 Z" fill="{AGNI_ROBE}" stroke="{INK}" stroke-width="4.6"/>'
        torso = (
            f'<path d="M-30 -26 L-34 -90 Q0 -102 34 -90 L30 -26 Z" fill="{AGNI_SKIN}" stroke="{INK}" stroke-width="4.6"/>'
            f'<path d="M-24 -86 L22 -30" stroke="{GOLD_HI}" stroke-width="6.0" stroke-linecap="round"/>'
        )
        sy_w = -68.0 - 16.0 * coil + 24.0 * strike
        arms = (
            f'<path d="M-32 -78 Q-72 -92 -82 -128" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
            f'<path d="M-32 -78 Q-72 -92 -82 -128" fill="none" stroke="{AGNI_SKIN}" stroke-width="9.5" stroke-linecap="round"/>'
            f'<path d="M-82 -134 Q-96 -166 -82 -184 Q-68 -164 -82 -134 Z" fill="{GOLD_HI}" stroke="{VERMILION}" stroke-width="3.2"/>'
            f'<path d="M32 -78 Q66 -80 56 {sy_w + 10:.1f}" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
            f'<path d="M32 -78 Q66 -80 56 {sy_w + 10:.1f}" fill="none" stroke="{AGNI_SKIN}" stroke-width="9.5" stroke-linecap="round"/>'
        )
        spear = (
            f'<g transform="translate(56 {sy_w:.1f}) rotate({-14 + 20 * strike:.1f})">'
            f'<path d="M-76 22 L86 -22" stroke="{INK}" stroke-width="10.5" stroke-linecap="round"/>'
            f'<path d="M-76 22 L86 -22" stroke="{GOLD}" stroke-width="6.0" stroke-linecap="round"/>'
            f'<path d="M72 -18 Q102 -44 134 -36 Q106 -6 76 -12 Z" fill="{VERMILION}" stroke="{INK}" stroke-width="3.4"/>'
            f'<path d="M84 -20 L118 -30" stroke="{BUTTER}" stroke-width="3.2" stroke-linecap="round"/>'
            f"</g>"
        )
        head = _deity_head_crown(0, -126, AGNI_SKIN, GOLD, BUTTER, front=True, hair_col="#6e2418")
        return (
            f'<g class="vahana-rider" data-rider="agni" transform="translate({sx + brace_dx:.1f} {sy + bob:.1f}) rotate({lean:.1f} 0 0)">'
            f"{halo}{scarf}{cushion}{legs}{torso}{head}{arms}{spear}</g>"
        )

    halo = _flame_halo(-4, -134, 52)
    scarf = (
        f'<path d="M-16 -86 Q{-86 - 26 * strike:.1f} {-106 - 14 * strike:.1f} {-144 - 28 * strike:.1f} {-54 - 16 * strike:.1f} '
        f'Q{-92 - 14 * strike:.1f} {-50 - 8 * strike:.1f} -18 -54 Z" fill="{FLAME}" stroke="{INK}" stroke-width="4.0"/>'
    )
    legs = (
        f'<path d="M-20 -20 Q18 -16 32 14 L16 42 Q0 42 -6 16 L-24 4 Z" '
        f'fill="{AGNI_ROBE}" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
    )
    torso = (
        f'<path d="M-22 -18 L-20 -92 Q2 -104 24 -90 L20 -18 Z" fill="{AGNI_SKIN}" stroke="{INK}" stroke-width="4.6"/>'
        f'<path d="M-16 -84 L18 -28" stroke="{GOLD_HI}" stroke-width="6.5" stroke-linecap="round"/>'
    )
    rear_arm = (
        f'<path d="M-12 -84 Q-48 -108 -68 -134" fill="none" stroke="{INK}" stroke-width="14.5" stroke-linecap="round"/>'
        f'<path d="M-12 -84 Q-48 -108 -68 -134" fill="none" stroke="{AGNI_SKIN}" stroke-width="9.0" stroke-linecap="round"/>'
        f'<path d="M-70 -138 Q-84 -168 -68 -188 Q-54 -166 -70 -138 Z" fill="{GOLD_HI}" stroke="{VERMILION}" stroke-width="3.0"/>'
    )
    hx = 56.0 + lunge
    hy = -78.0 + 6.0 * strike + 6.0 * coil
    lead_arm = (
        f'<path d="M12 -82 Q{34 + lunge * 0.45:.1f} {-74 + 4 * strike:.1f} {hx:.1f} {hy:.1f}" '
        f'fill="none" stroke="{INK}" stroke-width="15.5" stroke-linecap="round"/>'
        f'<path d="M12 -82 Q{34 + lunge * 0.45:.1f} {-74 + 4 * strike:.1f} {hx:.1f} {hy:.1f}" '
        f'fill="none" stroke="{AGNI_SKIN}" stroke-width="9.5" stroke-linecap="round"/>'
    )
    tip_x = hx + 152.0
    tip_y = hy + 12.0 * strike
    tail_x = hx - 88.0
    tail_y = hy - 8.0 * strike
    spear = (
        _weapon_thrust_wake(hx + 24, hy, tip_x + 42, tip_y + 2, impact, outer_col=VERMILION, inner_col=GOLD_HI)
        + f'<path d="M{tail_x:.1f} {tail_y:.1f} L{tip_x:.1f} {tip_y:.1f}" stroke="{INK}" stroke-width="10.5" stroke-linecap="round"/>'
        + f'<path d="M{tail_x:.1f} {tail_y:.1f} L{tip_x:.1f} {tip_y:.1f}" stroke="{GOLD}" stroke-width="6.0" stroke-linecap="round"/>'
        + f'<g transform="translate({tip_x:.1f} {tip_y:.1f}) rotate({5 * strike:.1f})">'
        + f'<path d="M-10 0 Q14 -24 54 0 Q14 24 -10 0 Z" fill="{VERMILION}" stroke="{INK}" stroke-width="3.4"/>'
        + f'<path d="M0 0 Q16 -10 38 0 Q16 10 0 0 Z" fill="{GOLD_HI}" stroke="none"/>'
        + "</g>"
    )
    head = _deity_head_crown(6, -126, AGNI_SKIN, GOLD, BUTTER, front=False, hair_col="#6e2418")
    return (
        f'<g class="vahana-rider" data-rider="agni" transform="translate({sx + brace_dx:.1f} {sy + bob:.1f}) rotate({lean:.1f} 0 0)">'
        f"{halo}{scarf}{rear_arm}{cushion}{legs}{torso}{head}{lead_arm}{spear}</g>"
    )


def _render_rider_yama(
    sx: float,
    sy: float,
    coil: float,
    strike: float,
    impact: float,
    view: str,
) -> str:
    """Lord Yama (Dharmaraja) astride Mahisha swinging the golden Kala-Danda and casting the Yama-Pasha noose."""
    front = view == "front"
    lean, brace_dx, bob, squash = _rider_recoil_kinematics(
        coil, strike, impact, front=front, lean_fwd=13.5, recoil_deg=5.8, bob_amp=5.0
    )
    cushion = _saddle_cushion_lock(front=front, primary_col=YAMA_ROBE, trim_col=GOLD_HI, squash=squash)

    def _danda(dx_w: float, dy_w: float, rot_w: float) -> str:
        return (
            f'<g transform="translate({dx_w:.1f} {dy_w:.1f}) rotate({rot_w:.1f})">'
            f'<path d="M-54 0 H74" stroke="{INK}" stroke-width="11.5" stroke-linecap="round"/>'
            f'<path d="M-54 0 H74" stroke="{GOLD}" stroke-width="6.8" stroke-linecap="round"/>'
            f'<circle cx="84" cy="0" r="18" fill="{GOLD_HI}" stroke="{INK}" stroke-width="3.8"/>'
            f'<circle cx="84" cy="0" r="8" fill="{VERMILION}" stroke="{INK}" stroke-width="2.2"/>'
            f'<path d="M76 -16 L84 -28 L92 -16 M76 16 L84 28 L92 16 M100 -8 L112 0 L100 8" fill="{GOLD}" stroke="{INK}" stroke-width="2.4"/>'
            f"</g>"
        )

    def _pasha_noose(px: float, py: float, ext: float) -> str:
        rx = 26.0 + 18.0 * ext
        ry = 18.0 + 12.0 * ext
        return (
            f'<g opacity="{0.82 + 0.16 * impact:.2f}">'
            f'<path d="M{px - 42:.1f} {py + 18:.1f} Q{px - 10:.1f} {py - 8:.1f} {px + 18:.1f} {py:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="8.0" stroke-linecap="round"/>'
            f'<path d="M{px - 42:.1f} {py + 18:.1f} Q{px - 10:.1f} {py - 8:.1f} {px + 18:.1f} {py:.1f}" '
            f'fill="none" stroke="{GOLD_HI}" stroke-width="4.4" stroke-linecap="round"/>'
            f'<ellipse cx="{px + 28 + 26 * ext:.1f}" cy="{py - 4:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="8.2"/>'
            f'<ellipse cx="{px + 28 + 26 * ext:.1f}" cy="{py - 4:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'fill="none" stroke="{GOLD_HI}" stroke-width="4.6"/>'
            f"</g>"
        )

    if front:
        halo = _deity_halo(0, -134, 56, AMBER)
        cape = f'<path d="M-44 -86 Q-96 -68 -108 -12 Q-66 -22 -40 -42 Z M44 -86 Q96 -68 108 -12 Q66 -22 40 -42 Z" fill="{YAMA_ROBE}" stroke="{INK}" stroke-width="3.8"/>'
        legs = f'<path d="M-46 6 Q-54 -22 -24 -30 L24 -30 Q54 -22 46 6 Q0 16 -46 6 Z" fill="{YAMA_ROBE}" stroke="{INK}" stroke-width="4.8"/>'
        torso = (
            f'<path d="M-32 -28 L-36 -94 Q0 -106 36 -94 L32 -28 Z" fill="{YAMA_SKIN}" stroke="{INK}" stroke-width="4.8"/>'
            f'<path d="M-24 -88 Q0 -52 24 -88" fill="none" stroke="{GOLD}" stroke-width="6.5"/>'
        )
        wy = -108.0 - 20.0 * coil + 32.0 * strike
        arms = (
            f'<path d="M-34 -80 Q-72 -74 -84 -54" fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
            f'<path d="M-34 -80 Q-72 -74 -84 -54" fill="none" stroke="{YAMA_SKIN}" stroke-width="10" stroke-linecap="round"/>'
            f'<path d="M34 -80 Q76 -98 86 {wy + 10:.1f}" fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
            f'<path d="M34 -80 Q76 -98 86 {wy + 10:.1f}" fill="none" stroke="{YAMA_SKIN}" stroke-width="10" stroke-linecap="round"/>'
        )
        head = _deity_head_crown(0, -128, YAMA_SKIN, GOLD, VERMILION, front=True)
        noose = _pasha_noose(-118.0 - 16.0 * strike, -56.0, strike)
        danda_wake = _weapon_thrust_wake(96, wy, 194, wy - 14, max(impact, strike * 0.70), outer_col=VERMILION, inner_col=GOLD_HI)
        return (
            f'<g class="vahana-rider" data-rider="yama" transform="translate({sx + brace_dx:.1f} {sy + bob:.1f}) rotate({lean:.1f} 0 0)">'
            f"{halo}{cape}{cushion}{legs}{torso}{head}{arms}{noose}{danda_wake}{_danda(90, wy, -36 + 56 * strike)}</g>"
        )

    halo = _deity_halo(-4, -134, 54, AMBER)
    cape = (
        f'<path d="M-16 -88 Q{-86 - 24 * strike:.1f} {-104 - 10 * strike:.1f} {-138 - 22 * strike:.1f} {-48 - 12 * strike:.1f} '
        f'Q{-92 - 12 * strike:.1f} {-46 - 6 * strike:.1f} -20 -52 Z" fill="{YAMA_ROBE}" stroke="{INK}" stroke-width="4.2"/>'
    )
    legs = (
        f'<path d="M-22 -22 Q20 -18 34 14 L18 46 Q0 46 -6 18 L-28 6 Z" '
        f'fill="{YAMA_ROBE}" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
    )
    torso = (
        f'<path d="M-24 -20 L-22 -96 Q2 -108 26 -94 L22 -20 Z" fill="{YAMA_SKIN}" stroke="{INK}" stroke-width="4.8"/>'
        f'<path d="M-16 -88 L20 -32" stroke="{GOLD}" stroke-width="6.8" stroke-linecap="round"/>'
    )
    hx = 54.0 - 20.0 * coil + 44.0 * strike
    hy = -96.0 - 22.0 * coil + 28.0 * strike
    lead_arm = (
        f'<path d="M12 -86 Q{34 + 14 * strike:.1f} {-96 - 8 * coil:.1f} {hx:.1f} {hy:.1f}" '
        f'fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
        f'<path d="M12 -86 Q{34 + 14 * strike:.1f} {-96 - 8 * coil:.1f} {hx:.1f} {hy:.1f}" '
        f'fill="none" stroke="{YAMA_SKIN}" stroke-width="10" stroke-linecap="round"/>'
    )
    head = _deity_head_crown(6, -128, YAMA_SKIN, GOLD, VERMILION, front=False)
    danda_rot = -42.0 * coil + 24.0 * strike
    noose = _pasha_noose(hx + 84.0 + 54.0 * strike, hy - 34.0 + 12.0 * strike, strike)
    danda_wake = _weapon_thrust_wake(hx + 24, hy - 4, hx + 148, hy - 14, max(impact, strike * 0.72), outer_col=VERMILION, inner_col=GOLD_HI)
    return (
        f'<g class="vahana-rider" data-rider="yama" transform="translate({sx + brace_dx:.1f} {sy + bob:.1f}) rotate({lean:.1f} 0 0)">'
        f"{halo}{cape}{cushion}{legs}{torso}{head}{lead_arm}{danda_wake}{_danda(hx + 16, hy - 4, danda_rot)}{noose}</g>"
    )


def _render_rider_varuna(
    sx: float,
    sy: float,
    coil: float,
    strike: float,
    impact: float,
    view: str,
) -> str:
    """Lord Varuna astride Makara casting the coiled golden Nagapasha serpent-noose across the wave crest."""
    front = view == "front"
    lean = -8.0 * coil + 14.0 * strike if not front else 0.0
    bob = 5.0 * coil - 5.0 * strike

    def _nagapasha(nx: float, ny: float, ext: float, is_front: bool = False) -> str:
        # Coiled golden serpent-lasso whipping forward on strike
        reach = (96.0 + 138.0 * ext) if not is_front else (46.0 + 48.0 * ext)
        cx_loop = nx + (reach if not is_front else 24.0 + 28.0 * ext)
        cy_loop = ny - (56.0 if not is_front else 18.0) + 12.0 * ext
        r_loop = 24.0 + 18.0 * ext
        rope = (
            f"M{nx:.1f} {ny:.1f} Q{nx + reach * 0.45:.1f} {ny - 42.0 * (0.4 + ext):.1f} {cx_loop - r_loop:.1f} {cy_loop:.1f}"
        )
        return (
            f'<g opacity="{0.86 + 0.12 * impact:.2f}">'
            f'<path d="{rope}" fill="none" stroke="{INK}" stroke-width="9.0" stroke-linecap="round"/>'
            f'<path d="{rope}" fill="none" stroke="{GOLD_HI}" stroke-width="5.2" stroke-linecap="round"/>'
            f'<ellipse cx="{cx_loop:.1f}" cy="{cy_loop:.1f}" rx="{r_loop * 1.18:.1f}" ry="{r_loop * 0.78:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="9.0"/>'
            f'<ellipse cx="{cx_loop:.1f}" cy="{cy_loop:.1f}" rx="{r_loop * 1.18:.1f}" ry="{r_loop * 0.78:.1f}" '
            f'fill="none" stroke="{GOLD_HI}" stroke-width="5.2"/>'
            f'<ellipse cx="{cx_loop + 4:.1f}" cy="{cy_loop + 3:.1f}" rx="{r_loop * 0.78:.1f}" ry="{r_loop * 0.48:.1f}" '
            f'fill="none" stroke="{JADE_FOAM}" stroke-width="3.2" opacity="0.88"/>'
            f'<path d="M{cx_loop + r_loop * 1.05:.1f} {cy_loop - 8:.1f} L{cx_loop + r_loop * 1.55:.1f} {cy_loop:.1f} L{cx_loop + r_loop * 1.05:.1f} {cy_loop + 8:.1f} Z" '
            f'fill="{GOLD}" stroke="{INK}" stroke-width="2.6"/>'
            f"</g>"
        )

    if front:
        halo = _deity_halo(0, -132, 54, JADE_FOAM)
        scarf = (
            f'<path d="M-38 -84 Q-96 -102 -118 -42 Q-80 -52 -42 -58 Z" fill="{JADE_FOAM}" stroke="{INK}" stroke-width="3.6"/>'
            f'<path d="M38 -84 Q96 -102 118 -42 Q80 -52 42 -58 Z" fill="{JADE_FOAM}" stroke="{INK}" stroke-width="3.6"/>'
        )
        legs = f'<path d="M-44 6 Q-52 -20 -22 -28 L22 -28 Q52 -20 44 6 Q0 14 -44 6 Z" fill="{VARUNA_ROBE}" stroke="{INK}" stroke-width="4.6"/>'
        torso = (
            f'<path d="M-30 -26 L-34 -90 Q0 -102 34 -90 L30 -26 Z" fill="{VARUNA_SKIN}" stroke="{INK}" stroke-width="4.6"/>'
            f'<path d="M-24 -86 Q0 -50 24 -86" fill="none" stroke="{JADE_FOAM}" stroke-width="6.0" stroke-dasharray="5 5"/>'
        )
        arms = (
            f'<path d="M-32 -78 Q-66 -54 -56 -22" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
            f'<path d="M-32 -78 Q-66 -54 -56 -22" fill="none" stroke="{VARUNA_SKIN}" stroke-width="9.5" stroke-linecap="round"/>'
            f'<path d="M32 -78 Q68 -88 76 -66" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
            f'<path d="M32 -78 Q68 -88 76 -66" fill="none" stroke="{VARUNA_SKIN}" stroke-width="9.5" stroke-linecap="round"/>'
        )
        head = _deity_head_crown(0, -126, VARUNA_SKIN, GOLD, JADE_FOAM, front=True)
        return (
            f'<g class="vahana-rider" data-rider="varuna" transform="translate({sx:.1f} {sy + bob:.1f})">'
            f"{halo}{scarf}{legs}{torso}{head}{arms}{_nagapasha(76, -66, strike, is_front=True)}</g>"
        )

    halo = _deity_halo(-4, -132, 52, JADE_FOAM)
    scarf = (
        f'<path d="M-16 -86 Q{-88 - 26 * strike:.1f} {-106 - 12 * strike:.1f} {-144 - 26 * strike:.1f} {-54 - 14 * strike:.1f} '
        f'Q{-92 - 14 * strike:.1f} {-48 - 6 * strike:.1f} -18 -54 Z" fill="{JADE_FOAM}" stroke="{INK}" stroke-width="4.0"/>'
    )
    legs = (
        f'<path d="M-20 -20 Q18 -16 32 14 L16 42 Q0 42 -6 16 L-24 4 Z" '
        f'fill="{VARUNA_ROBE}" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
    )
    torso = (
        f'<path d="M-22 -18 L-20 -92 Q2 -102 24 -90 L20 -18 Z" fill="{VARUNA_SKIN}" stroke="{INK}" stroke-width="4.6"/>'
        f'<path d="M-16 -84 L18 -30" stroke="{GOLD_HI}" stroke-width="6.2" stroke-linecap="round"/>'
    )
    hx = 56.0 - 18.0 * coil + 44.0 * strike
    hy = -80.0 - 14.0 * coil + 12.0 * strike
    lead_arm = (
        f'<path d="M12 -82 Q{34 + 16 * strike:.1f} {-84 - 6 * coil:.1f} {hx:.1f} {hy:.1f}" '
        f'fill="none" stroke="{INK}" stroke-width="15.5" stroke-linecap="round"/>'
        f'<path d="M12 -82 Q{34 + 16 * strike:.1f} {-84 - 6 * coil:.1f} {hx:.1f} {hy:.1f}" '
        f'fill="none" stroke="{VARUNA_SKIN}" stroke-width="9.5" stroke-linecap="round"/>'
    )
    head = _deity_head_crown(6, -126, VARUNA_SKIN, GOLD, JADE_FOAM, front=False)
    return (
        f'<g class="vahana-rider" data-rider="varuna" transform="translate({sx:.1f} {sy + bob:.1f}) rotate({lean:.1f} 0 0)">'
        f"{halo}{scarf}{legs}{torso}{head}{lead_arm}{_nagapasha(hx, hy, strike, is_front=False)}</g>"
    )


def _render_rider_surya(
    sx: float,
    sy: float,
    coil: float,
    strike: float,
    impact: float,
    view: str,
) -> str:
    """Lord Surya / Solar Warrior astride rearing Ashva loosing a blazing solar bow-lance."""
    front = view == "front"
    lean = -8.0 * coil + 14.0 * strike if not front else 0.0
    bob = 5.0 * coil - 5.0 * strike

    def _sun_halo(cx_s: float, cy_s: float, r_s: float) -> str:
        rays = []
        for i in range(12):
            a = math.radians(i * 30.0)
            x0, y0 = cx_s + r_s * 0.72 * math.cos(a), cy_s + r_s * 0.72 * math.sin(a)
            x1, y1 = cx_s + r_s * 1.24 * math.cos(a), cy_s + r_s * 1.24 * math.sin(a)
            rays.append(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="{GOLD_HI}" stroke-width="4.4" stroke-linecap="round"/>')
        return (
            f'<g opacity="0.88">{"".join(rays)}'
            f'<circle cx="{cx_s:.1f}" cy="{cy_s:.1f}" r="{r_s * 0.74:.1f}" fill="{GOLD_HI}" opacity="0.46" stroke="{AMBER}" stroke-width="3.0"/>'
            f"</g>"
        )

    if front:
        halo = _sun_halo(0, -134, 54)
        cape = f'<path d="M-40 -84 Q-94 -94 -112 -34 Q-76 -44 -42 -54 Z M40 -84 Q94 -94 112 -34 Q76 -44 42 -54 Z" fill="{SURYA_ROBE}" stroke="{INK}" stroke-width="3.6"/>'
        legs = f'<path d="M-42 8 Q-48 -20 -22 -28 L22 -28 Q48 -20 42 8 Q0 16 -42 8 Z" fill="{CRIMSON}" stroke="{INK}" stroke-width="4.6"/>'
        torso = (
            f'<path d="M-30 -26 L-34 -90 Q0 -102 34 -90 L30 -26 Z" fill="{GOLD}" stroke="{INK}" stroke-width="4.6"/>'
            f'<circle cx="0" cy="-64" r="12" fill="{VERMILION}" stroke="{INK}" stroke-width="2.6"/>'
        )
        arms = (
            f'<path d="M-32 -78 Q-70 -72 -78 -82" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
            f'<path d="M-32 -78 Q-70 -72 -78 -82" fill="none" stroke="{SURYA_SKIN}" stroke-width="9.5" stroke-linecap="round"/>'
            f'<path d="M32 -78 Q68 -74 78 -82" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
            f'<path d="M32 -78 Q68 -74 78 -82" fill="none" stroke="{SURYA_SKIN}" stroke-width="9.5" stroke-linecap="round"/>'
        )
        bow = (
            f'<path d="M62 -148 Q112 -82 62 -16" fill="none" stroke="{INK}" stroke-width="10.5" stroke-linecap="round"/>'
            f'<path d="M62 -148 Q112 -82 62 -16" fill="none" stroke="{GOLD_HI}" stroke-width="5.8" stroke-linecap="round"/>'
            f'<line x1="62" y1="-148" x2="62" y2="-16" stroke="{BUTTER}" stroke-width="2.6"/>'
            f'<path d="M44 -82 L{136 + 38 * strike:.1f} -82" stroke="{GOLD_HI}" stroke-width="6.5" stroke-linecap="round"/>'
            f'<path d="M{126 + 38 * strike:.1f} -92 L{158 + 38 * strike:.1f} -82 L{126 + 38 * strike:.1f} -72 Z" fill="{BUTTER}" stroke="{VERMILION}" stroke-width="2.6"/>'
        )
        head = _deity_head_crown(0, -126, SURYA_SKIN, GOLD_HI, VERMILION, front=True)
        return (
            f'<g class="vahana-rider" data-rider="surya" transform="translate({sx:.1f} {sy + bob:.1f})">'
            f"{halo}{cape}{legs}{torso}{head}{arms}{bow}</g>"
        )

    halo = _sun_halo(-4, -134, 52)
    cape = (
        f'<path d="M-16 -86 Q{-90 - 28 * strike:.1f} {-108 - 14 * strike:.1f} {-150 - 30 * strike:.1f} {-52 - 16 * strike:.1f} '
        f'Q{-94 - 14 * strike:.1f} {-48 - 6 * strike:.1f} -18 -54 Z" fill="{SURYA_ROBE}" stroke="{INK}" stroke-width="4.0"/>'
    )
    legs = (
        f'<path d="M-20 -20 Q18 -16 32 14 L16 42 Q0 42 -6 16 L-24 4 Z" '
        f'fill="{CRIMSON}" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
    )
    torso = (
        f'<path d="M-22 -18 L-20 -92 Q2 -102 24 -90 L20 -18 Z" fill="{GOLD}" stroke="{INK}" stroke-width="4.6"/>'
        f'<path d="M-16 -84 L18 -30" stroke="{VERMILION}" stroke-width="6.5" stroke-linecap="round"/>'
    )
    bow_x = 68.0 + 18.0 * strike
    bow_y = -84.0 - 6.0 * strike
    draw_x = 24.0 - 26.0 * coil + 18.0 * strike
    arms = (
        f'<path d="M12 -82 L{bow_x:.1f} {bow_y:.1f}" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
        f'<path d="M12 -82 L{bow_x:.1f} {bow_y:.1f}" fill="none" stroke="{SURYA_SKIN}" stroke-width="9.5" stroke-linecap="round"/>'
        f'<path d="M-6 -80 L{draw_x:.1f} {bow_y + 4:.1f}" fill="none" stroke="{INK}" stroke-width="14" stroke-linecap="round"/>'
        f'<path d="M-6 -80 L{draw_x:.1f} {bow_y + 4:.1f}" fill="none" stroke="{SURYA_SKIN}" stroke-width="8.8" stroke-linecap="round"/>'
    )
    arr_tip = bow_x + 86.0 + 148.0 * strike
    bow_svg = (
        f'<path d="M{bow_x - 14:.1f} {bow_y - 68:.1f} Q{bow_x + 36:.1f} {bow_y:.1f} {bow_x - 14:.1f} {bow_y + 68:.1f}" '
        f'fill="none" stroke="{INK}" stroke-width="10.5" stroke-linecap="round"/>'
        f'<path d="M{bow_x - 14:.1f} {bow_y - 68:.1f} Q{bow_x + 36:.1f} {bow_y:.1f} {bow_x - 14:.1f} {bow_y + 68:.1f}" '
        f'fill="none" stroke="{GOLD_HI}" stroke-width="5.8" stroke-linecap="round"/>'
        f'<path d="M{bow_x - 14:.1f} {bow_y - 68:.1f} L{draw_x:.1f} {bow_y + 2:.1f} L{bow_x - 14:.1f} {bow_y + 68:.1f}" '
        f'fill="none" stroke="{BUTTER}" stroke-width="2.8" stroke-linejoin="round"/>'
        + _weapon_thrust_wake(bow_x + 20, bow_y, arr_tip + 36, bow_y - 4, impact, outer_col=AMBER, inner_col=BUTTER)
        + f'<path d="M{draw_x + 6:.1f} {bow_y + 2:.1f} L{arr_tip:.1f} {bow_y - 4:.1f}" stroke="{INK}" stroke-width="9.0" stroke-linecap="round"/>'
        + f'<path d="M{draw_x + 6:.1f} {bow_y + 2:.1f} L{arr_tip:.1f} {bow_y - 4:.1f}" stroke="{GOLD_HI}" stroke-width="5.2" stroke-linecap="round"/>'
        + f'<path d="M{arr_tip - 16:.1f} {bow_y - 16:.1f} L{arr_tip + 22:.1f} {bow_y - 4:.1f} L{arr_tip - 16:.1f} {bow_y + 8:.1f} Z" '
        + f'fill="{BUTTER}" stroke="{VERMILION}" stroke-width="2.8"/>'
    )
    head = _deity_head_crown(6, -126, SURYA_SKIN, GOLD_HI, VERMILION, front=False)
    return (
        f'<g class="vahana-rider" data-rider="surya" transform="translate({sx:.1f} {sy + bob:.1f}) rotate({lean:.1f} 0 0)">'
        f"{halo}{cape}{legs}{torso}{head}{arms}{bow_svg}</g>"
    )


def _render_rider_lakshmi(
    sx: float,
    sy: float,
    coil: float,
    strike: float,
    impact: float,
    view: str,
) -> str:
    """Goddess Lakshmi / Devi gracefully braced atop Uluka sweeping golden lotus-spark energy forward."""
    front = view == "front"
    lean = -6.0 * coil + 12.0 * strike if not front else 0.0
    bob = 4.0 * coil - 5.0 * strike

    def _lotus_bloom(lx: float, ly: float, sc_l: float = 1.0) -> str:
        return (
            f'<g transform="translate({lx:.1f} {ly:.1f}) scale({sc_l:.2f})">'
            f'<path d="M0 -20 Q12 -6 0 12 Q-12 -6 0 -20 Z" fill="{LOTUS_PINK}" stroke="{INK}" stroke-width="2.6"/>'
            f'<path d="M-16 -12 Q-4 -2 0 12 Q-18 6 -16 -12 Z M16 -12 Q4 -2 0 12 Q18 6 16 -12 Z" fill="{LOTUS_PINK}" stroke="{INK}" stroke-width="2.4"/>'
            f'<circle cx="0" cy="-2" r="5.2" fill="{GOLD_HI}" stroke="none"/>'
            f"</g>"
        )

    if front:
        halo = _deity_halo(0, -132, 56, GOLD_HI)
        pallu = (
            f'<path d="M-40 -82 Q-98 -96 -118 -38 Q-80 -48 -42 -56 Z" fill="{GOLD_HI}" stroke="{INK}" stroke-width="3.6"/>'
            f'<path d="M40 -82 Q98 -96 118 -38 Q80 -48 42 -56 Z" fill="{GOLD_HI}" stroke="{INK}" stroke-width="3.6"/>'
        )
        legs = f'<path d="M-44 6 Q-50 -20 -22 -28 L22 -28 Q50 -20 44 6 Q0 14 -44 6 Z" fill="{LAKSHMI_SARI}" stroke="{INK}" stroke-width="4.6"/>'
        torso = (
            f'<path d="M-30 -26 L-34 -90 Q0 -102 34 -90 L30 -26 Z" fill="{LAKSHMI_SARI}" stroke="{INK}" stroke-width="4.6"/>'
            f'<path d="M-24 -86 Q0 -52 24 -86" fill="none" stroke="{GOLD_HI}" stroke-width="6.0"/>'
        )
        arms = (
            f'<path d="M-32 -78 Q-72 -88 -84 -116" fill="none" stroke="{INK}" stroke-width="14.5" stroke-linecap="round"/>'
            f'<path d="M-32 -78 Q-72 -88 -84 -116" fill="none" stroke="{LAKSHMI_SKIN}" stroke-width="9.0" stroke-linecap="round"/>'
            f'<path d="M32 -78 Q72 -88 84 -116" fill="none" stroke="{INK}" stroke-width="14.5" stroke-linecap="round"/>'
            f'<path d="M32 -78 Q72 -88 84 -116" fill="none" stroke="{LAKSHMI_SKIN}" stroke-width="9.0" stroke-linecap="round"/>'
        )
        lotuses = _lotus_bloom(-86, -126, 0.95) + _lotus_bloom(86, -126, 0.95)
        head = _deity_head_crown(0, -126, LAKSHMI_SKIN, GOLD_HI, VERMILION, front=True)
        return (
            f'<g class="vahana-rider" data-rider="lakshmi" transform="translate({sx:.1f} {sy + bob:.1f})">'
            f"{halo}{pallu}{legs}{torso}{head}{arms}{lotuses}</g>"
        )

    halo = _deity_halo(-4, -132, 52, GOLD_HI)
    pallu = (
        f'<path d="M-16 -86 Q{-90 - 26 * strike:.1f} {-104 - 12 * strike:.1f} {-146 - 26 * strike:.1f} {-52 - 14 * strike:.1f} '
        f'Q{-92 - 14 * strike:.1f} {-48 - 6 * strike:.1f} -18 -54 Z" fill="{LAKSHMI_SARI}" stroke="{INK}" stroke-width="4.0"/>'
        f'<path d="M-22 -80 Q{-88 - 22 * strike:.1f} {-96 - 10 * strike:.1f} {-138 - 22 * strike:.1f} {-54 - 12 * strike:.1f}" '
        f'fill="none" stroke="{GOLD_HI}" stroke-width="4.4" stroke-linecap="round"/>'
    )
    legs = (
        f'<path d="M-20 -20 Q18 -16 32 14 L16 42 Q0 42 -6 16 L-24 4 Z" '
        f'fill="{LAKSHMI_SARI}" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
    )
    torso = (
        f'<path d="M-22 -18 L-20 -92 Q2 -102 24 -90 L20 -18 Z" fill="{LAKSHMI_SARI}" stroke="{INK}" stroke-width="4.6"/>'
        f'<path d="M-16 -84 L18 -30" stroke="{GOLD_HI}" stroke-width="6.5" stroke-linecap="round"/>'
    )
    rear_arm = (
        f'<path d="M-10 -84 Q-46 -104 -66 -126" fill="none" stroke="{INK}" stroke-width="14" stroke-linecap="round"/>'
        f'<path d="M-10 -84 Q-46 -104 -66 -126" fill="none" stroke="{LAKSHMI_SKIN}" stroke-width="8.8" stroke-linecap="round"/>'
        + _lotus_bloom(-70, -136, 0.92)
    )
    hx = 56.0 - 16.0 * coil + 42.0 * strike
    hy = -82.0 - 12.0 * coil + 10.0 * strike
    lead_arm = (
        f'<path d="M12 -82 Q{34 + 14 * strike:.1f} {-84 - 6 * coil:.1f} {hx:.1f} {hy:.1f}" '
        f'fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
        f'<path d="M12 -82 Q{34 + 14 * strike:.1f} {-84 - 6 * coil:.1f} {hx:.1f} {hy:.1f}" '
        f'fill="none" stroke="{LAKSHMI_SKIN}" stroke-width="9.2" stroke-linecap="round"/>'
    )
    lotus_arc = (
        _weapon_thrust_wake(hx + 10, hy, hx + 115 + 48 * strike, hy + 16, impact, outer_col=LOTUS_PINK, inner_col=GOLD_HI)
        + _lotus_bloom(hx + 16, hy - 12, 1.05)
    )
    head = _deity_head_crown(6, -126, LAKSHMI_SKIN, GOLD_HI, VERMILION, front=False)
    return (
        f'<g class="vahana-rider" data-rider="lakshmi" transform="translate({sx:.1f} {sy + bob:.1f}) rotate({lean:.1f} 0 0)">'
        f"{halo}{pallu}{rear_arm}{legs}{torso}{head}{lead_arm}{lotus_arc}</g>"
    )


def _render_mounted_rider(
    rider_key: Optional[str],
    sx: float,
    sy: float,
    coil: float,
    strike: float,
    impact: float,
    view: str,
) -> str:
    if not rider_key:
        return ""
    if rider_key == "durga":
        return _render_rider_durga(sx, sy, coil, strike, impact, view)
    if rider_key == "vishnu":
        return _render_rider_vishnu(sx, sy, coil, strike, impact, view)
    if rider_key == "indra":
        return _render_rider_indra(sx, sy, coil, strike, impact, view)
    if rider_key == "kartikeya":
        return _render_rider_kartikeya(sx, sy, coil, strike, impact, view)
    if rider_key == "shiva":
        return _render_rider_shiva(sx, sy, coil, strike, impact, view)
    if rider_key == "virabhadra":
        return _render_rider_virabhadra(sx, sy, coil, strike, impact, view)
    if rider_key == "agni":
        return _render_rider_agni(sx, sy, coil, strike, impact, view)
    if rider_key == "yama":
        return _render_rider_yama(sx, sy, coil, strike, impact, view)
    if rider_key == "varuna":
        return _render_rider_varuna(sx, sy, coil, strike, impact, view)
    if rider_key == "surya":
        return _render_rider_surya(sx, sy, coil, strike, impact, view)
    if rider_key == "lakshmi":
        return _render_rider_lakshmi(sx, sy, coil, strike, impact, view)
    return ""


# ---------------------------------------------------------------------------
# 5. SIMHA (DURGA/CHANDIKA'S LION) — pounce_maul, roar_shockwave, bite_lunge
# ---------------------------------------------------------------------------
def _simha_head_and_mane(
    cx: float,
    cy: float,
    sc: float = 1.0,
    jaw_open: float = 0.7,
    mane_flare: float = 1.12,
    turn_x: float = 0.0,
) -> str:
    """Fierce roaring Simha head with lush scalloped layered mane & chest ruff (never spiky!)."""
    col = "#d9a05a"
    cream = "#f2dcae"
    m_hi = "#d47c2a"
    m_lo = "#964d1c"
    m_dk = "#663112"
    m_sun = "#f7cf78"
    dk = _mix(col, SEPIA, 0.34)
    jo = _clamp01(jaw_open)
    j_drop = 48.0 * jo

    # Lush broad scalloped outer mane crown (overlapping flame-teardrop locks!)
    n_out = 14
    ruff_outer = []
    for i in range(n_out):
        a = math.radians(i * (360.0 / n_out) - 90.0)
        r_in = 64.0
        r_out = (122.0 + (10.0 if i % 2 == 0 else -2.0)) * mane_flare
        da = 0.34
        p1 = (r_in * math.cos(a - da), r_in * math.sin(a - da))
        p2 = (r_in * math.cos(a + da), r_in * math.sin(a + da))
        c1 = (r_out * 0.94 * math.cos(a - da * 0.65), r_out * 0.94 * math.sin(a - da * 0.65))
        c2 = (r_out * 0.94 * math.cos(a + da * 0.65), r_out * 0.94 * math.sin(a + da * 0.65))
        tip = (r_out * math.cos(a), r_out * math.sin(a))
        ruff_outer.append(
            f'<path d="M{p1[0]:.1f} {p1[1]:.1f} Q{c1[0]:.1f} {c1[1]:.1f} {tip[0]:.1f} {tip[1]:.1f} '
            f'Q{c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f} Z" '
            f'fill="{m_dk if i % 2 == 0 else m_lo}" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
        )
    # Lush mid mane layer in warm fiery ochre
    n_mid = 12
    ruff_mid = []
    for i in range(n_mid):
        a = math.radians(i * (360.0 / n_mid) - 75.0)
        r_in = 50.0
        r_out = (98.0 + (6.0 if i % 2 == 0 else -2.0)) * mane_flare
        da = 0.38
        p1 = (r_in * math.cos(a - da), r_in * math.sin(a - da))
        p2 = (r_in * math.cos(a + da), r_in * math.sin(a + da))
        tip = (r_out * math.cos(a), r_out * math.sin(a))
        c1 = (r_out * 0.92 * math.cos(a - da * 0.5), r_out * 0.92 * math.sin(a - da * 0.5))
        c2 = (r_out * 0.92 * math.cos(a + da * 0.5), r_out * 0.92 * math.sin(a + da * 0.5))
        ruff_mid.append(
            f'<path d="M{p1[0]:.1f} {p1[1]:.1f} Q{c1[0]:.1f} {c1[1]:.1f} {tip[0]:.1f} {tip[1]:.1f} '
            f'Q{c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f} Z" '
            f'fill="{m_hi}" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
        )
    # Sunlit inner mane rim strokes
    mane_locks = "".join(
        f'<path d="M{66 * math.cos(math.radians(a)):.1f} {66 * math.sin(math.radians(a)):.1f} '
        f'Q{86 * mane_flare * math.cos(math.radians(a - 6)):.1f} {86 * mane_flare * math.sin(math.radians(a - 6)):.1f} '
        f'{102 * mane_flare * math.cos(math.radians(a)):.1f} {102 * mane_flare * math.sin(math.radians(a)):.1f}" '
        f'fill="none" stroke="{m_sun}" stroke-width="3.6" stroke-linecap="round" opacity="0.78"/>'
        for a in range(-150, 30, 28)
    )

    tx = turn_x * 16.0
    face_d = (
        f"M{-64 + tx * 0.2:.1f} -48 Q{tx * 0.3:.1f} -106 {64 + tx * 0.2:.1f} -48 "
        f"Q{78 + tx * 0.4:.1f} {16 + j_drop * 0.3:.1f} {54 + tx * 0.3:.1f} {64 + j_drop * 0.85:.1f} "
        f"Q{tx * 0.3:.1f} {96 + j_drop:.1f} {-54 + tx * 0.3:.1f} {64 + j_drop * 0.85:.1f} "
        f"Q{-78 + tx * 0.4:.1f} {16 + j_drop * 0.3:.1f} {-64 + tx * 0.2:.1f} -48 Z"
    )
    ears = (
        f'<circle cx="{-54 + tx * 0.15:.1f}" cy="-72" r="21" fill="{col}" stroke="{INK}" stroke-width="6"/>'
        f'<circle cx="{-54 + tx * 0.15:.1f}" cy="-70" r="10" fill="#c98b6c" stroke="none"/>'
        f'<circle cx="{54 + tx * 0.15:.1f}" cy="-72" r="21" fill="{col}" stroke="{INK}" stroke-width="6"/>'
        f'<circle cx="{54 + tx * 0.15:.1f}" cy="-70" r="10" fill="#c98b6c" stroke="none"/>'
    )
    face = _lsh(face_d, 4, 6, 0.22) + _part(face_d, col, (-84, -112, 92, 160), shade=0.24, light=0.34, ol=7.5)
    eyes = (
        _eye(-28 + tx * 0.55, -14, 9.6, iris="#f2b830", fierce=0.88, slit=True, brow_tilt=0.85)
        + _eye(28 + tx * 0.55, -14, 9.6, iris="#f2b830", fierce=0.88, slit=True, brow_tilt=-0.85)
    )
    muzzle = (
        f'<path d="M{-42 + tx * 0.7:.1f} 18 Q{-18 + tx * 0.7:.1f} 0 {tx * 0.7:.1f} 20 '
        f'Q{18 + tx * 0.7:.1f} 0 {42 + tx * 0.7:.1f} 18 Q{54 + tx * 0.7:.1f} 42 {tx * 0.7:.1f} 48 '
        f'Q{-54 + tx * 0.7:.1f} 42 {-42 + tx * 0.7:.1f} 18 Z" fill="{cream}" stroke="{INK}" stroke-width="6.5"/>'
        f'<path d="M{-19 + tx * 0.7:.1f} 4 H{19 + tx * 0.7:.1f} L{9 + tx * 0.7:.1f} 24 Q{tx * 0.7:.1f} 31 {-9 + tx * 0.7:.1f} 24 Z" '
        f'fill="#a8423a" stroke="{INK}" stroke-width="5"/>'
    )
    if jo < 0.12:
        maw = (
            f'<path d="M{-30 + tx * 0.7:.1f} 44 Q{tx * 0.7:.1f} 62 {30 + tx * 0.7:.1f} 44 '
            f'Q{tx * 0.7:.1f} 52 {-30 + tx * 0.7:.1f} 44 Z" fill="{CRIMSON_DK}" stroke="{INK}" stroke-width="4.5"/>'
        )
    else:
        mb = 56.0 + j_drop * 0.92
        maw = (
            f'<path d="M{-38 + tx * 0.7:.1f} 40 Q{tx * 0.7:.1f} 32 {38 + tx * 0.7:.1f} 40 '
            f'Q{46 + tx * 0.7:.1f} {48 + j_drop * 0.45:.1f} {34 + tx * 0.7:.1f} {mb:.1f} '
            f'Q{tx * 0.7:.1f} {mb + 16:.1f} {-34 + tx * 0.7:.1f} {mb:.1f} '
            f'Q{-46 + tx * 0.7:.1f} {48 + j_drop * 0.45:.1f} {-38 + tx * 0.7:.1f} 40 Z" '
            f'fill="{MAW_DARK}" stroke="{INK}" stroke-width="5.8"/>'
            f'<path d="M{-22 + tx * 0.7:.1f} {mb - 6:.1f} Q{tx * 0.7:.1f} {mb - 26 - 10 * jo:.1f} {22 + tx * 0.7:.1f} {mb - 6:.1f} '
            f'Q{tx * 0.7:.1f} {mb + 8:.1f} {-22 + tx * 0.7:.1f} {mb - 6:.1f} Z" fill="#d95862" stroke="{INK}" stroke-width="3.2"/>'
            f'<path d="M{-32 + tx * 0.7:.1f} 40 L{-23 + tx * 0.7:.1f} {66 + 10 * jo:.1f} L{-14 + tx * 0.7:.1f} 42 Z '
            f'M{32 + tx * 0.7:.1f} 40 L{23 + tx * 0.7:.1f} {66 + 10 * jo:.1f} L{14 + tx * 0.7:.1f} 42 Z" '
            f'fill="{IVORY}" stroke="{INK}" stroke-width="3.6"/>'
            f'<path d="M{-26 + tx * 0.7:.1f} {mb:.1f} L{-18 + tx * 0.7:.1f} {mb - 22 - 8 * jo:.1f} L{-10 + tx * 0.7:.1f} {mb:.1f} Z '
            f'M{26 + tx * 0.7:.1f} {mb:.1f} L{18 + tx * 0.7:.1f} {mb - 22 - 8 * jo:.1f} L{10 + tx * 0.7:.1f} {mb:.1f} Z" '
            f'fill="{IVORY}" stroke="{INK}" stroke-width="3.4"/>'
        )
    whiskers = (
        f'<path d="M{-56 + tx * 0.6:.1f} 26 H{-30 + tx * 0.6:.1f} M{-54 + tx * 0.6:.1f} 38 H{-28 + tx * 0.6:.1f} '
        f'M{56 + tx * 0.6:.1f} 26 H{30 + tx * 0.6:.1f} M{54 + tx * 0.6:.1f} 38 H{28 + tx * 0.6:.1f}" '
        f'stroke="{dk}" stroke-width="3.2" opacity="0.62" stroke-linecap="round"/>'
    )
    return (
        f'<g transform="translate({cx:.1f} {cy:.1f}) scale({sc:.3f})">'
        f'<circle cx="4" cy="8" r="{114 * mane_flare:.1f}" fill="{INK_SHADOW}" opacity="0.20" stroke="none"/>'
        f'{"".join(ruff_outer)}{"".join(ruff_mid)}{ears}{face}{eyes}{muzzle}{maw}{whiskers}{mane_locks}</g>'
    )



# ---------------------------------------------------------------------------
# 2b. OPT-IN ANIME FX ADAPTER (lazy-imports anime_fx_engine when anime_fx=True)
# ---------------------------------------------------------------------------
_GROUND_IMPACT_ATTACKS = frozenset({
    "pounce_maul",
    "bite_lunge",
    "tusk_gore_charge",
    "trunk_slam",
    "thunder_stomp",
    "horn_charge_ram",
    "hoof_stomp_quake",
    "rear_hoof_strike",
    "solar_charge_lunge",
    "jaw_chomp_breach",
    "wave_crest_lunge",
    "dart_bite",
    "talon_flutter_kick",
    "flame_horn_charge",
    "ember_ram_smash",
    "buffalo_gore_charge",
    "danda_quake_charge",
})

_AERIAL_CHARGE_ATTACKS = frozenset({
    "dive_talon_strike",
    "wing_gale_gust",
    "pounce_maul",
    "bite_lunge",
    "tusk_gore_charge",
    "horn_charge_ram",
    "talon_flutter_kick",
    "rear_hoof_strike",
    "solar_charge_lunge",
    "wave_crest_lunge",
    "dart_bite",
    "flame_horn_charge",
    "buffalo_gore_charge",
    "talon_swoop_dive",
    "lotus_wing_glide",
})

_VAHANA_AURA_STYLE: Dict[str, str] = {
    "simha": "raudra_crimson",
    "airavata": "vishwaroopa_gold",
    "garuda": "vishwaroopa_gold",
    "nandi": "tapas_saffron",
    "mayura": "vishwaroopa_gold",
    "ashva": "vishwaroopa_gold",
    "makara": "tapas_saffron",
    "mushika": "tapas_saffron",
    "mesha": "raudra_crimson",
    "mahisha": "raudra_crimson",
    "uluka": "vishwaroopa_gold",
}

_VAHANA_CLASH_TONE: Dict[str, str] = {
    "simha": "shakti_crimson",
    "airavata": "vajra_amber",
    "garuda": "gold_vermilion",
    "nandi": "vajra_amber",
    "mayura": "gold_vermilion",
    "ashva": "gold_vermilion",
    "makara": "twilight_indigo",
    "mushika": "gold_vermilion",
    "mesha": "gold_vermilion",
    "mahisha": "vajra_amber",
    "uluka": "gold_vermilion",
}

_VAHANA_SPEED_TONE: Dict[str, str] = {
    "simha": "crimson",
    "airavata": "gold",
    "garuda": "gold",
    "nandi": "ink",
    "mayura": "gold",
    "ashva": "gold",
    "makara": "ink",
    "mushika": "ink",
    "mesha": "crimson",
    "mahisha": "ink",
    "uluka": "gold",
}


def _import_anime_fx_engine() -> Optional[Any]:
    """Lazy-import anime_fx_engine without hard-failing if unavailable."""
    try:
        import anime_fx_engine as _afe
        return _afe
    except Exception:
        return None


def _call_anime_fx(afe: Any, fn_name: str, **kwargs: Any) -> str:
    """Invoke an anime_fx_engine visual helper safely with signature filtering."""
    fn = getattr(afe, fn_name, None)
    if not callable(fn):
        return ""
    try:
        sig = inspect.signature(fn)
        has_var_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in sig.parameters.values())
        call_kw = dict(kwargs) if has_var_kw else {k: v for k, v in kwargs.items() if k in sig.parameters}
        out = fn(**call_kw)
        return out if isinstance(out, str) else ""
    except Exception:
        return ""


def _vahana_debris_tone(attack: str) -> str:
    if attack in ("thunder_stomp", "hoof_stomp_quake", "danda_quake_charge"):
        return "basalt"
    if attack in ("pounce_maul", "horn_charge_ram", "tusk_gore_charge", "flame_horn_charge", "buffalo_gore_charge"):
        return "terracotta"
    if attack in ("dart_bite", "rear_hoof_strike", "solar_charge_lunge", "talon_flutter_kick"):
        return "dust"
    return "sandstone"


def _vahana_impact_anchors(species: str, attack: str, view: str) -> Tuple[Tuple[float, float], Tuple[float, float]]:
    """Return local (ground_xy, strike_xy) anchor coordinates for anime FX."""
    if view == "front":
        ground_xy = (0.0, 198.0 if species != "mushika" else 182.0)
        strike_map = {
            "simha": (0.0, 18.0),
            "airavata": (0.0, 24.0),
            "garuda": (0.0, 48.0),
            "nandi": (0.0, -24.0),
            "mayura": (0.0, 44.0),
            "ashva": (0.0, 32.0),
            "makara": (0.0, 28.0),
            "mushika": (0.0, 56.0),
            "mesha": (0.0, -18.0),
            "mahisha": (0.0, -12.0),
            "uluka": (0.0, 42.0),
        }
        return ground_xy, strike_map.get(species, (0.0, 20.0))

    # Side / three_quarter coordinates (pre-facing-mirror local space)
    if species == "airavata" and attack == "trunk_slam":
        ground_xy = (365.0, 194.0)
        strike_xy = (365.0, 148.0)
    elif species == "airavata" and attack == "thunder_stomp":
        ground_xy = (152.0, 196.0)
        strike_xy = (152.0, 152.0)
    elif species == "airavata":
        ground_xy = (195.0, 198.0)
        strike_xy = (355.0, -20.0)
    elif species == "simha":
        ground_xy = (170.0, 200.0)
        strike_xy = (320.0, -28.0)
    elif species == "garuda":
        ground_xy = (80.0, 196.0)
        strike_xy = (230.0, 72.0)
    elif species == "nandi":
        ground_xy = (145.0, 196.0)
        strike_xy = (360.0, -96.0) if attack == "horn_charge_ram" else (145.0, 154.0)
    elif species == "mayura":
        ground_xy = (90.0, 198.0)
        strike_xy = (235.0, 55.0)
    elif species == "ashva":
        ground_xy = (140.0, 200.0)
        strike_xy = (265.0, -45.0)
    elif species == "makara":
        ground_xy = (130.0, 188.0)
        strike_xy = (310.0, 10.0)
    elif species == "mesha":
        ground_xy = (135.0, 198.0)
        strike_xy = (320.0, -72.0)
    elif species == "mahisha":
        ground_xy = (150.0, 198.0)
        strike_xy = (350.0, -84.0)
    elif species == "uluka":
        ground_xy = (85.0, 194.0)
        strike_xy = (225.0, 62.0)
    else:  # mushika
        ground_xy = (120.0, 184.0)
        strike_xy = (288.0, 26.0)
    return ground_xy, strike_xy


def _vahana_local_anime_fx(
    species: str,
    attack: str,
    phase: float,
    view: str,
    facing: int,
    *,
    include_radial: bool = True,
) -> Tuple[str, str]:
    """Return `(bg_fx_svg, fg_fx_svg)` in mount-local coordinates when `anime_fx=True`."""
    afe = _import_anime_fx_engine()
    if afe is None:
        return "", ""

    p = _clamp01(phase)
    _, strike, impact, _ = _phase_envelopes(p)
    ground_xy, strike_xy = _vahana_impact_anchors(species, attack, view)
    bg_parts: List[str] = []
    fg_parts: List[str] = []

    # 1. Rising aura flame ribbons at climax (suppressed on aerial divers like garuda/mayura/uluka so talons stay airy & clean)
    if (
        (view not in _AERIAL_VIEWS)
        and (_AERIAL_CTX_VIEW not in _AERIAL_VIEWS)
        and (species not in ("garuda", "mayura", "uluka"))
        and ((0.32 <= p <= 0.76) or impact > 0.22)
    ):
        size_k = 1.08 if species == "airavata" else (0.82 if species == "mushika" else 0.96)
        aura_svg = _call_anime_fx(
            afe,
            "aura_flame_ribbons",
            cx=0.0,
            cy=32.0,
            t=p,
            height=320.0 * size_k,
            width=300.0 * size_k,
            style=_VAHANA_AURA_STYLE.get(species, "tapas_saffron"),
            uid=_uid("vh_aur"),
        )
        if aura_svg:
            bg_parts.append(f'<g data-layer="vahana_anime_aura" opacity="0.58" stroke="none" stroke-width="0">{aura_svg}</g>')

    # 2. Low-profile ground shockwave debris on pounce / charge / stomp / slam impact (flattened & seated at ground plane so hooves stay clear)
    if (view not in _AERIAL_VIEWS) and (_AERIAL_CTX_VIEW not in _AERIAL_VIEWS) and attack in _GROUND_IMPACT_ATTACKS and (impact > 0.15 or (0.36 <= p <= 0.80)):
        shk_scale = 0.88 if species == "airavata" else (0.68 if species == "mushika" else 0.78)
        gx, gy = ground_xy[0], ground_xy[1] + 10.0
        shk_svg = _call_anime_fx(
            afe,
            "ground_shockwave_debris",
            cx=gx,
            cy=gy,
            t=p,
            scale=shk_scale,
            tone=_vahana_debris_tone(attack),
            uid=_uid("vh_shk"),
        )
        if shk_svg:
            bg_parts.append(
                f'<g data-layer="vahana_anime_shockwave" opacity="0.72" '
                f'transform="translate({gx:.1f} {gy:.1f}) scale(1.05 0.52) translate({-gx:.1f} {-gy:.1f})" '
                f'stroke="none" stroke-width="0">{shk_svg}</g>'
            )

    # 3. Weapon/strike clash sparks at climax contact point
    if (0.38 <= p <= 0.72) or impact > 0.35:
        sp_scale = 1.12 if species in ("simha", "airavata", "nandi") else (0.85 if species == "mushika" else 0.96)
        clash_svg = _call_anime_fx(
            afe,
            "weapon_clash_sparks",
            cx=strike_xy[0],
            cy=strike_xy[1],
            t=p,
            scale=sp_scale,
            tone=_VAHANA_CLASH_TONE.get(species, "gold_vermilion"),
            uid=_uid("vh_cls"),
        )
        if clash_svg:
            fg_parts.append(f'<g data-layer="vahana_anime_sparks" stroke="none" stroke-width="0">{clash_svg}</g>')

    # 4. Local radial speed lines on aerial swoop / charge (suppressed in aerial_34/sky_dive in favor of plunging diagonal lines)
    if include_radial and (view not in _AERIAL_VIEWS) and (_AERIAL_CTX_VIEW not in _AERIAL_VIEWS) and attack in _AERIAL_CHARGE_ATTACKS and (0.28 <= p <= 0.76):
        spd_intensity = max(0.55, min(0.95, 0.55 + 0.40 * max(strike, impact)))
        spd_svg = _call_anime_fx(
            afe,
            "speed_lines_radial",
            w=1080,
            h=1080,
            cx=540.0,
            cy=540.0,
            t=p,
            intensity=spd_intensity,
            tone=_VAHANA_SPEED_TONE.get(species, "ink"),
            caption_safe_y=0.92,
            uid=_uid("vh_spd"),
        )
        if spd_svg:
            fg_parts.append(
                f'<g data-layer="vahana_anime_speed_lines" transform="translate(-540 -540)" stroke="none" stroke-width="0">{spd_svg}</g>'
            )

    return "".join(bg_parts), "".join(fg_parts)


def _render_simha(
    attack: str,
    phase: float,
    view: str,
    facing: int,
    anime_fx: bool = False,
    rider: Optional[str] = "auto",
) -> str:
    body_svg = _render_simha_core(attack, phase, view, facing, rider=rider)
    if not anime_fx:
        return body_svg
    bg_afx, fg_afx = _vahana_local_anime_fx('simha', attack, phase, view, facing, include_radial=True)
    return f'{bg_afx}{body_svg}{fg_afx}'


def _render_simha_core(
    attack: str,
    phase: float,
    view: str,
    facing: int,
    rider: Optional[str] = "auto",
) -> str:
    coil, strike, impact, recover = _phase_envelopes(phase)
    settle = _landing_settle(phase)
    rider_key = _resolve_rider("simha", rider)
    col = "#d9a05a"
    dk = _mix(col, INK_SHADOW, 0.30)
    mane_lo = "#964d1c"

    if view == "front":
        if attack == "pounce_maul":
            persp = 0.88 + 0.26 * strike - 0.10 * coil
            dy = 44.0 * coil - 58.0 * strike
            jaw = 0.25 * coil + 0.92 * strike
            mane_fl = 1.04 + 0.18 * strike
            paw_spread = 148.0 + 42.0 * strike - 38.0 * coil
            paw_y = 86.0 - 34.0 * strike + 28.0 * coil
            paw_sc = 1.16 + 0.38 * strike
        elif attack == "roar_shockwave":
            persp = 0.98 + 0.10 * strike
            dy = 20.0 * coil - 18.0 * strike
            jaw = 0.15 + 0.85 * strike
            mane_fl = 1.06 + 0.26 * strike
            paw_spread = 115.0 + 18.0 * strike
            paw_y = 148.0
            paw_sc = 1.10
        else:  # bite_lunge
            persp = 0.90 + 0.30 * strike - 0.08 * coil
            dy = 36.0 * coil - 34.0 * strike
            jaw = 0.30 + 0.70 * strike
            mane_fl = 1.04 + 0.18 * strike
            paw_spread = 132.0 + 24.0 * strike
            paw_y = 115.0 - 25.0 * strike
            paw_sc = 1.18 + 0.20 * strike

        gsh = _ground_shadow(0, 198, 200, 26, lift=0.72 * strike if attack == "pounce_maul" else 0.15)
        tail_x = 138.0 * facing
        tail = (
            f'<path d="M{64 * facing:.1f} -18 Q{152 * facing:.1f} -92 {tail_x + 32 * facing:.1f} -172" '
            f'fill="none" stroke="{INK}" stroke-width="26" stroke-linecap="round"/>'
            f'<path d="M{64 * facing:.1f} -18 Q{152 * facing:.1f} -92 {tail_x + 32 * facing:.1f} -172" '
            f'fill="none" stroke="{col}" stroke-width="17" stroke-linecap="round"/>'
            + _part(
                f"M{tail_x + 22 * facing:.1f} -168 Q{tail_x + 64 * facing:.1f} -202 {tail_x + 30 * facing:.1f} -240 "
                f"Q{tail_x - 6 * facing:.1f} -204 {tail_x + 14 * facing:.1f} -168 Z",
                mane_lo,
                (-260, -255, 260, -160),
            )
        )
        haunches = _part(
            "M-126 28 Q-152 108 -114 156 L-56 156 Q-46 80 -62 28 Z "
            "M126 28 Q152 108 114 156 L56 156 Q46 80 62 28 Z",
            dk,
            (-165, 20, 165, 170),
            shade=0.28,
            light=0.14,
        )
        chest_d = _blob([(-118, -32), (-86, -104), (0, -118), (86, -104), (118, -32), (96, 68), (0, 96), (-96, 68)])
        chest = _part(chest_d, col, (-125, -125, 125, 105), shade=0.24, light=0.38)
        saddle_top = _part("M-86 -108 Q0 -148 86 -108 Q52 -78 -52 -78 Z", CRIMSON, (-95, -155, 95, -70), ol=5.5)
        collar = (
            f'<path d="M-76 28 Q0 82 76 28" fill="none" stroke="{INK}" stroke-width="15"/>'
            f'<path d="M-76 28 Q0 82 76 28" fill="none" stroke="{GOLD}" stroke-width="9"/>'
            + _temple_bell(0, 60, sc=0.95, swing=12.0 * facing * strike)
        )
        # Muscular forelegs sweeping forward-downward toward camera!
        l_arm = _part(_tube([(-86, -8), (-124, 34), (-paw_spread, paw_y)], [38, 30, 25]), col, (-260, -30, 0, 200))
        r_arm = _part(_tube([(86, -8), (124, 34), (paw_spread, paw_y)], [38, 30, 25]), col, (0, -30, 260, 200))
        # Diagonal raking claw angle pointing DOWNWARD-FORWARD!
        l_paw = _lion_paw(-paw_spread, paw_y, 114 + 14 * strike, col, sc=paw_sc, claws=True)
        r_paw = _lion_paw(paw_spread, paw_y, 66 - 14 * strike, col, sc=paw_sc, claws=True)
        head = _simha_head_and_mane(0, -52, sc=1.08 + 0.12 * strike, jaw_open=jaw, mane_flare=mane_fl)

        bg_dust = ""
        fx = ""
        dy += 22.0 * settle
        rider_svg = _render_mounted_rider(rider_key, 0.0, -142.0, coil, strike, impact, view)
        if attack == "pounce_maul":
            fx += _speed_lines(0, -10, impact * 0.88, front=True)
            fx += _claw_smear_arcs(-136, 62, 128, 112, 208, impact, count=3, outer_col=VERMILION, mid_col=GOLD_HI, phase=phase)
            fx += _claw_smear_arcs(136, 62, 128, -28, 68, impact, count=3, outer_col=VERMILION, mid_col=GOLD_HI, phase=phase)
            fx += _warm_impact_sparks(0, 42, impact, scale=1.02, count=8)
            bg_dust = _ground_dust_burst(0, 194, max(impact * 0.90, settle * 0.95), scale=0.62, dir_sign=1.0)
        elif attack == "roar_shockwave":
            fx += _acoustic_shock_rings(0, 6, phase, impact, front=True)
            bg_dust = _ground_dust_burst(0, 194, max(impact * 0.65, settle * 0.65), scale=0.58, dir_sign=1.0)
        else:
            fx += _speed_lines(0, -20, impact * 0.92, front=True)
            fx += _impact_burst(0, 18, 120, impact, outer=VERMILION, inner=GOLD_HI)
            fx += _warm_impact_sparks(0, 26, impact * 0.90, scale=0.95)

        return (
            f"{gsh}{bg_dust}"
            f'<g transform="translate(0 {dy:.1f}) scale({persp * _mount_squash_stretch(phase, "simha")[0]:.3f} {persp * _mount_squash_stretch(phase, "simha")[1]:.3f})">'
            f"{tail}{haunches}{saddle_top}{rider_svg}{chest}{collar}{l_arm}{r_arm}{head}{l_paw}{r_paw}</g>{fx}"
        )

    # SIDE & THREE-QUARTER VIEWS
    is_3q = view == "three_quarter"
    sx_view = 0.88 if is_3q else 1.0
    if attack == "pounce_maul":
        # Coiled crouch -> explosive diagonal airborne leap -> twin raking forepaws far forward!
        dy = 42.0 * coil - 76.0 * strike
        dx = -44.0 * coil + 36.0 * strike
        pitch = 16.0 * coil - 17.0 * strike
        jaw = 0.25 * coil + 0.88 * strike
        mane_fl = 1.04 + 0.18 * strike
        lift = 0.84 * strike
        nh_foot = (-202 - 78 * strike, 186 - 58 * strike)
        fh_foot = (-136 - 62 * strike, 186 - 44 * strike)
        nf_foot = (146 + 188 * strike - 35 * coil, 186 - 134 * strike + 12 * coil)
        ff_foot = (98 + 162 * strike - 24 * coil, 186 - 98 * strike + 8 * coil)
        claw_open = strike > 0.22
    elif attack == "roar_shockwave":
        dy = 18.0 * coil - 26.0 * strike
        dx = -12.0 * coil + 14.0 * strike
        pitch = 6.0 * coil - 14.0 * strike
        jaw = 0.15 + 0.85 * strike
        mane_fl = 1.06 + 0.26 * strike
        lift = 0.15 * strike
        nh_foot = (-182, 188)
        fh_foot = (-122, 188)
        nf_foot = (132 + 22 * strike, 188)
        ff_foot = (82 + 14 * strike, 188)
        claw_open = False
    else:  # bite_lunge
        dy = 30.0 * coil - 32.0 * strike
        dx = -48.0 * coil + 82.0 * strike
        pitch = 12.0 * coil + 8.0 * strike
        jaw = 0.20 + 0.80 * strike
        mane_fl = 1.04 + 0.18 * strike
        lift = 0.45 * strike
        nh_foot = (-186 - 35 * strike, 188)
        fh_foot = (-128 - 25 * strike, 188)
        nf_foot = (142 + 95 * strike, 188 - 84 * strike)
        ff_foot = (92 + 68 * strike, 188 - 52 * strike)
        claw_open = strike > 0.35

    gsh = _ground_shadow(dx * 0.4, 202, 235, 22, lift=lift)

    def _leg_shape(hx: float, hy: float, fx: float, fy: float, is_hind: bool) -> str:
        mx = (hx + fx) * 0.5 + (-28 if is_hind else 18)
        my = (hy + fy) * 0.5 + (14 if is_hind else 26)
        return _tube([(hx, hy), (mx, my), (fx, fy - 12)], [42 if is_hind else 36, 26, 19])

    fh_d = _leg_shape(-118, -8, fh_foot[0], fh_foot[1], True)
    ff_d = _leg_shape(84, 6, ff_foot[0], ff_foot[1], False)
    nh_d = _leg_shape(-164, -8, nh_foot[0], nh_foot[1], True)
    nf_d = _leg_shape(122, 8, nf_foot[0], nf_foot[1], False)

    far_legs, _ = _sheet([fh_d, ff_d], dk, (-320, -60, 380, 220), shade=0.20, light=0.14)
    if claw_open:
        far_legs += _lion_paw(ff_foot[0], ff_foot[1] - 4, 10 + 18 * strike, dk, sc=0.94, claws=True)
    else:
        far_legs += _lion_paw(ff_foot[0] + 6, ff_foot[1] - 10, 4, dk, sc=0.82, claws=False)

    tw = 36.0 * math.sin(phase * math.pi * 2.0)
    tail_d = f"M-206 -28 C-288 -54 -316 {-124 + tw:.1f} -266 {-176 + tw * 0.8:.1f}"
    tail = (
        f'<path d="{tail_d}" fill="none" stroke="{INK}" stroke-width="28" stroke-linecap="round"/>'
        f'<path d="{tail_d}" fill="none" stroke="{col}" stroke-width="19" stroke-linecap="round"/>'
        + _part(
            f"M-268 {-170 + tw * 0.8:.1f} Q-304 {-212 + tw * 0.8:.1f} -268 {-264 + tw * 0.8:.1f} "
            f"Q-232 {-216 + tw * 0.8:.1f} -248 {-172 + tw * 0.8:.1f} Z",
            mane_lo,
            (-312, -274, -222, -158),
        )
    )

    torso = _blob([
        (-214, -22), (-198, -88), (-118, -112), (-10, -102), (96, -118),
        (178, -96), (206, -34), (192, 42), (124, 62), (24, 34), (-92, 42), (-188, 34),
    ])
    body_svg, bcid = _sheet([torso, nh_d, nf_d], col, (-320, -140, 400, 220), shade=0.24, light=0.36)
    body_det = (
        f'<g clip-path="url(#{bcid})" fill="none">'
        f'<path d="M-140 24 Q20 44 168 38 L210 72 H-220 Z" fill="#f5e2ba" opacity="0.48" stroke="none"/>'
        + _sun_rim("M-182 -86 Q-30 -108 156 -96", BUTTER, 4.4, 0.76)
        + "</g>"
    )
    if claw_open:
        near_paw = _lion_paw(nf_foot[0], nf_foot[1] - 4, 8 + 20 * strike, col, sc=1.08, claws=True)
    else:
        near_paw = _lion_paw(nf_foot[0] + 10, nf_foot[1] - 12, 4, col, sc=0.86, claws=False)
    hind_paw = _lion_paw(nh_foot[0] + 4, nh_foot[1] - 8, 28 if lift > 0.3 else 0, col, sc=0.86, claws=False)

    saddle = _caparison(-92, -108, 66, 2, CRIMSON, swing=16.0 * strike)
    collar = (
        f'<path d="M98 -102 Q138 -36 116 32" fill="none" stroke="{INK}" stroke-width="14"/>'
        f'<path d="M98 -102 Q138 -36 116 32" fill="none" stroke="{GOLD}" stroke-width="8.5"/>'
        + _temple_bell(116, 28, sc=0.84, swing=22.0 * strike)
    )
    head = _simha_head_and_mane(
        186 + 14 * strike,
        -76 - 16 * strike,
        sc=0.92,
        jaw_open=jaw,
        mane_flare=mane_fl,
        turn_x=0.75 if not is_3q else 0.45,
    )

    dy += 20.0 * settle
    pitch += 6.0 * settle
    rider_svg = _render_mounted_rider(rider_key, -12.0, -104.0, coil, strike, impact, view)

    bg_dust = ""
    fx = ""
    if attack == "pounce_maul":
        fx += _speed_lines(-35, -35, impact * 0.86, front=False)
        fx += _claw_smear_arcs(278, 6, 152, -48, 52, impact, count=3, outer_col=VERMILION, mid_col=GOLD_HI, phase=phase)
        fx += _warm_impact_sparks(348, -32, impact, scale=1.02, count=8)
        bg_dust = _ground_dust_burst(-170, 198, max(impact * 0.95, settle * 0.92), scale=0.62, dir_sign=-1.0)
        if settle > 0.12:
            bg_dust += _dust_cloud(140, 198, settle * 0.88, scale=0.60)
    elif attack == "roar_shockwave":
        fx += _acoustic_shock_rings(264, -46, phase, impact, front=False)
        bg_dust = _ground_dust_burst(-10, 198, max(impact * 0.65, settle * 0.60), scale=0.58, dir_sign=-1.0)
    else:
        fx += _speed_lines(-35, -30, impact * 0.90, front=False)
        fx += _impact_burst(326, -34, 92, impact, outer=VERMILION, inner=GOLD_HI)
        fx += _warm_impact_sparks(338, -42, impact * 0.92, scale=0.95)
        bg_dust = _ground_dust_burst(-155, 198, max(impact * 0.82, settle * 0.78), scale=0.60, dir_sign=-1.0)

    return (
        f"{gsh}{bg_dust}"
        f'<g transform="scale({sx_view * _mount_squash_stretch(phase, "simha")[0]:.3f} {_mount_squash_stretch(phase, "simha")[1]:.3f}) translate({dx:.1f} {dy:.1f}) rotate({pitch:.1f} 0 -10)">'
        f"{far_legs}{tail}{body_svg}{body_det}{hind_paw}{saddle}{collar}{head}{near_paw}{rider_svg}</g>{fx}"
    )


# ---------------------------------------------------------------------------
# 6. AIRAVATA (INDRA'S 4-TUSKED WHITE ELEPHANT) — tusk_gore_charge, trunk_slam, thunder_stomp
# ---------------------------------------------------------------------------
def _render_airavata(
    attack: str,
    phase: float,
    view: str,
    facing: int,
    anime_fx: bool = False,
    rider: Optional[str] = "auto",
) -> str:
    body_svg = _render_airavata_core(attack, phase, view, facing, rider=rider)
    if not anime_fx:
        return body_svg
    bg_afx, fg_afx = _vahana_local_anime_fx('airavata', attack, phase, view, facing, include_radial=True)
    return f'{bg_afx}{body_svg}{fg_afx}'


def _render_airavata_core(
    attack: str,
    phase: float,
    view: str,
    facing: int,
    rider: Optional[str] = "auto",
) -> str:
    coil, strike, impact, recover = _phase_envelopes(phase)
    settle = _landing_settle(phase)
    rider_key = _resolve_rider("airavata", rider)
    wh = "#eeeaf2"
    far_c = _mix(wh, "#3a2e68", 0.30)
    pink = "#e4b6c4"

    if view == "front":
        persp = 0.92 + 0.15 * strike - 0.06 * coil
        dy = 20.0 * coil - 26.0 * strike
        ear_fl = 1.0 + 0.16 * strike
        gsh = _ground_shadow(0, 206, 215, 28, lift=0.25 * strike)

        l_ear = _part(
            f"M-78 -110 C{-175 * ear_fl:.1f} -175 {-225 * ear_fl:.1f} -75 {-202 * ear_fl:.1f} 18 "
            f"C{-178 * ear_fl:.1f} 82 {-108 * ear_fl:.1f} 66 {-74:.1f} 16 Z",
            _mix(wh, "#7a6aa0", 0.10),
            (-245, -185, -65, 95),
        )
        r_ear = _part(
            f"M78 -110 C{175 * ear_fl:.1f} -175 {225 * ear_fl:.1f} -75 {202 * ear_fl:.1f} 18 "
            f"C{178 * ear_fl:.1f} 82 {108 * ear_fl:.1f} 66 {74:.1f} 16 Z",
            _mix(wh, "#7a6aa0", 0.10),
            (65, -185, 245, 95),
        )
        ear_in = (
            f'<ellipse cx="{-142 * ear_fl:.1f}" cy="-32" rx="{36 * ear_fl:.1f}" ry="52" fill="{pink}" stroke="none" opacity="0.72"/>'
            f'<ellipse cx="{142 * ear_fl:.1f}" cy="-32" rx="{36 * ear_fl:.1f}" ry="52" fill="{pink}" stroke="none" opacity="0.72"/>'
        )
        fl_lift = -58.0 * coil if attack == "thunder_stomp" else (-18.0 * strike if attack == "tusk_gore_charge" else 0.0)
        body_d = _blob([(-145, -75), (-110, -162), (0, -180), (110, -162), (145, -75), (138, 65), (0, 96), (-138, 65)])
        l_leg = _tube([(-98, 22), (-106, 112), (-104, 184 + fl_lift)], [44, 38, 34])
        r_leg = _tube([(98, 22), (106, 112), (104, 184 + fl_lift * 0.7)], [44, 38, 34])
        body, _ = _sheet([body_d, l_leg, r_leg], wh, (-165, -195, 165, 210), shade=0.22, light=0.40)
        anklets = (
            f'<path d="M-136 {156 + fl_lift:.1f} Q-104 {170 + fl_lift:.1f} -72 {156 + fl_lift:.1f}" fill="none" stroke="{GOLD}" stroke-width="9" stroke-linecap="round"/>'
            f'<path d="M72 {156 + fl_lift * 0.7:.1f} Q104 {170 + fl_lift * 0.7:.1f} 136 {156 + fl_lift * 0.7:.1f}" fill="none" stroke="{GOLD}" stroke-width="9" stroke-linecap="round"/>'
        )
        head_d = _blob([(-96, -86), (-76, -162), (0, -178), (76, -162), (96, -86), (72, 12), (0, 34), (-72, 12)])
        head = _part(head_d, wh, (-104, -185, 104, 42), shade=0.20, light=0.44)
        frontlet = (
            _part("M-64 -148 Q0 -184 64 -148 L48 -78 Q0 -44 -48 -78 Z", GOLD, (-70, -190, 70, -40), ol=5.5)
            + f'<circle cx="0" cy="-120" r="14" fill="{CRIMSON}" stroke="{INK}" stroke-width="3.2"/>'
            + f'<circle cx="0" cy="-120" r="5" fill="{BUTTER}" stroke="none"/>'
        )
        eyes = (
            _eye(-52, -74, 9.5, iris="#5a3822", fierce=0.82, brow_tilt=0.6)
            + _eye(52, -74, 9.5, iris="#5a3822", fierce=0.82, brow_tilt=-0.6)
        )
        # ALL 4 IVORY TUSKS sweeping outward & upward!
        t_up = -34.0 * strike if attack == "tusk_gore_charge" else -12.0 * strike
        tusks = (
            f'<path d="M-54 -14 C-118 4 -168 {46 + t_up:.1f} -186 {-26 + t_up:.1f} C-146 {8 + t_up:.1f} -102 -8 -52 -32 Z" fill="{IVORY}" stroke="{INK}" stroke-width="5.5"/>'
            f'<path d="M54 -14 C118 4 168 {46 + t_up:.1f} 186 {-26 + t_up:.1f} C146 {8 + t_up:.1f} 102 -8 52 -32 Z" fill="{IVORY}" stroke="{INK}" stroke-width="5.5"/>'
            f'<path d="M-44 6 C-92 30 -132 {74 + t_up:.1f} -146 {18 + t_up:.1f} C-116 {42 + t_up:.1f} -82 22 -42 -8 Z" fill="{IVORY_SH}" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M44 6 C92 30 132 {74 + t_up:.1f} 146 {18 + t_up:.1f} C116 {42 + t_up:.1f} 82 22 42 -8 Z" fill="{IVORY_SH}" stroke="{INK}" stroke-width="5"/>'
        )
        # Clean, graceful raised S-curve trunk (never self-colliding!)
        if attack == "trunk_slam":
            tr_pts = [(0, -18), (6 * facing, 44 - 110 * coil), (14 * facing, 114 - 200 * coil), (8 * facing, 182 - 260 * coil)]
        elif attack == "elephant_trumpet":
            tr_pts = [(0, -18), (12 * facing, -64 - 40 * strike), (32 * facing, -124 - 58 * strike), (18 * facing, -172 - 46 * strike), (-10 * facing, -162 - 36 * strike)]
        else:
            tr_pts = [(0, -18), (0, 38), (22 * facing, 94 - 36 * strike), (58 * facing, 112 - 78 * strike), (48 * facing, 74 - 102 * strike)]
        trunk = _part(_tube(tr_pts, [36, 27, 21, 16, 11]), wh, (-120, -220, 120, 220), shade=0.22, light=0.42)
        t_rings = (
            f'<path d="M-24 22 Q0 32 24 22" fill="none" stroke="{GOLD}" stroke-width="7" stroke-linecap="round"/>'
            f'<path d="M-18 56 Q4 66 24 54" fill="none" stroke="{GOLD}" stroke-width="6.5" stroke-linecap="round"/>'
        )

        dy += 18.0 * settle
        rider_svg = _render_mounted_rider(rider_key, 0.0, -172.0, coil, strike, impact, view)
        bg_dust = ""
        fx = ""
        if attack == "tusk_gore_charge":
            bg_dust = _ground_dust_burst(0, 206, max(impact * 0.85, settle * 0.95), scale=0.62, dir_sign=1.0)
            fx += _claw_smear_arcs(-136, -12, 118, 135, 225, impact, count=2, outer_col=VERMILION, mid_col=GOLD_HI, phase=phase)
            fx += _claw_smear_arcs(136, -12, 118, -45, 45, impact, count=2, outer_col=VERMILION, mid_col=GOLD_HI, phase=phase)
            fx += _vajra_thunder_strike(108, -298, 246, -142, max(impact, strike * 0.78), scale=0.92)
            fx += _acoustic_shock_rings(32 * facing, -158 - 35 * strike, phase, impact * 0.82, front=True, col=GOLD_HI, accent=AMBER)
        elif attack == "trunk_slam":
            bg_dust = _ground_dust_burst(10 * facing, 204, max(impact, settle * 0.90), scale=0.62, dir_sign=1.0)
            fx += _shatter_cracks(10 * facing, 204, impact, scale=0.92, thunder=True)
        elif attack == "elephant_trumpet":
            fx += _acoustic_shock_rings(14 * facing, -178 - 40 * strike, phase, impact, front=True, col=GOLD_HI, accent=AMBER)
            fx += _vajra_thunder_strike(102, -298, 244, -142, max(impact, strike * 0.80), scale=0.92)
        else:
            bg_dust = _ground_dust_burst(0, 204, max(impact * 0.90, settle * 0.95), scale=0.62, dir_sign=1.0)
            fx += _shatter_cracks(0, 204, impact, scale=0.98, thunder=True)
            fx += _vajra_thunder_strike(102, -298, 212, 125, max(impact, strike * 0.76), scale=0.90)

        return (
            f"{gsh}{bg_dust}"
            f'<g transform="translate(0 {dy:.1f}) scale({persp:.3f})">'
            f"{l_ear}{r_ear}{ear_in}{body}{anklets}{rider_svg}{head}{frontlet}{eyes}{tusks}{trunk}{t_rings}</g>{fx}"
        )

    # SIDE & THREE-QUARTER VIEWS
    sx_view = 0.88 if view == "three_quarter" else 1.0
    if attack in ("tusk_gore_charge", "elephant_trumpet"):
        # Heavy hindquarter crouch -> commanding rearing trumpet lift -> seismic landing settle
        dx = -38.0 * coil + 44.0 * strike
        dy = 24.0 * coil - 38.0 * strike
        pitch = 9.0 * coil - 20.0 * strike
        head_rot = 16.0 * coil - 30.0 * strike
        fl_lift = -84.0 * strike
        # Triumphantly raised S-curved trumpet trunk high above all 4 upward-sweeping tusks!
        trunk_pts = [
            (288, -112),
            (346, -152 - 26 * strike),
            (384, -214 - 38 * strike),
            (358, -276 - 30 * strike),
            (310, -272 - 24 * strike),
        ]
    elif attack == "trunk_slam":
        dx = -20.0 * coil + 12.0 * strike
        dy = -26.0 * coil + 8.0 * strike
        pitch = -9.0 * coil + 6.0 * strike
        head_rot = -16.0 * coil + 10.0 * strike
        fl_lift = -44.0 * coil
        t_slam = _smoothstep(0.18, 0.50, phase)
        high_pts = [(286, -112), (318, -196), (288, -266), (226, -288), (192, -254)]
        # Slams cleanly IN FRONT of tusks down to ground y=178!
        slam_pts = [(288, -96), (364, -36), (412, 48), (424, 134), (388, 174)]
        trunk_pts = [
            (hp[0] + (sp[0] - hp[0]) * t_slam, hp[1] + (sp[1] - hp[1]) * t_slam)
            for hp, sp in zip(high_pts, slam_pts)
        ]
    else:  # thunder_stomp
        dx = -12.0 * coil + 10.0 * strike
        dy = -42.0 * coil + 14.0 * strike
        pitch = -18.0 * coil + 6.0 * strike
        head_rot = -12.0 * coil + 6.0 * strike
        fl_lift = -95.0 * coil
        trunk_pts = [
            (288, -112),
            (348, -146 - 25 * coil),
            (384, -200 - 35 * coil),
            (360, -256 - 25 * coil),
            (318, -248 - 18 * coil),
        ]

    gsh = _ground_shadow(dx * 0.4, 204, 255, 24, lift=0.28 * coil if attack == "thunder_stomp" else 0.14 * strike)

    fh_d = _tube([(-112, 16), (-124, 108), (-122, 188)], [42, 34, 30])
    ff_d = _tube([(68, 12), (76, 104 + fl_lift * 0.6), (82, 188 + fl_lift * 0.7)], [40, 32, 28])
    nh_d = _tube([(-176, 14), (-186, 108), (-184, 188)], [46, 38, 34])
    nf_d = _tube([(132, 10), (144, 102 + fl_lift * 0.8), (150, 188 + fl_lift)], [44, 36, 32])

    far_legs, _ = _sheet([fh_d, ff_d], far_c, (-260, -20, 220, 210), shade=0.20, light=0.14)
    tail = (
        f'<path d="M-228 -48 C-266 -4 -268 48 -248 92" fill="none" stroke="{INK}" stroke-width="18" stroke-linecap="round"/>'
        f'<path d="M-228 -48 C-266 -4 -268 48 -248 92" fill="none" stroke="{wh}" stroke-width="10" stroke-linecap="round"/>'
        + _part("M-248 86 Q-274 114 -254 148 Q-232 122 -238 86 Z", "#4a3a54", (-280, 80, -225, 155))
    )
    torso_d = (
        "M-230 -44 C-234 -148 -154 -198 -64 -200 L108 -200 C196 -194 236 -136 240 -48 "
        "C236 32 204 72 154 78 L-154 78 C-208 70 -228 18 -230 -44 Z"
    )
    body, _ = _sheet([torso_d, nh_d, nf_d], wh, (-250, -210, 260, 210), shade=0.22, light=0.40)
    anklets = (
        f'<path d="M-212 162 Q-184 174 -156 162" fill="none" stroke="{GOLD}" stroke-width="8.5" stroke-linecap="round"/>'
        f'<path d="M122 {162 + fl_lift:.1f} Q150 {174 + fl_lift:.1f} 178 {162 + fl_lift:.1f}" fill="none" stroke="{GOLD}" stroke-width="8.5" stroke-linecap="round"/>'
    )
    saddle = _caparison(-96, -196, 102, -52, CRIMSON, swing=18.0 * strike)

    # Articulated Head + UPWARD-SWEEPING 4 Ivory Tusks + Trunk + Flapping Ear
    head_d = "M138 -116 C134 -196 212 -242 282 -210 C328 -186 346 -132 338 -78 C326 -24 274 -2 226 -28 C186 -48 154 -72 138 -116 Z"
    trunk_d = _tube(trunk_pts, [40, 32, 25, 19, 12])
    # Upward-curving majestic 4-tusk silhouette!
    tusk_far_inner = (
        f'<path d="M294 -58 C356 -48 416 -72 442 -128 C404 -90 350 -76 292 -80 Z" fill="{IVORY_SH}" stroke="{INK}" stroke-width="5"/>'
        f'<path d="M288 -34 C340 -24 388 -42 414 -88 C378 -58 334 -46 286 -54 Z" fill="#d4c6a8" stroke="{INK}" stroke-width="4.8"/>'
    )
    tusk_far = f'<g transform="translate(26 -14)">{tusk_far_inner}</g>' if view == "three_quarter" else tusk_far_inner
    head_trunk, _ = _sheet([head_d, trunk_d], wh, (110, -310, 460, 210), shade=0.20, light=0.42)
    tusk_near = (
        f'<path d="M276 -52 C344 -38 412 -64 446 -126 C402 -80 342 -66 272 -76 Z" fill="{IVORY}" stroke="{INK}" stroke-width="5.5"/>'
        f'<path d="M272 -26 C326 -14 380 -32 408 -78 C368 -46 322 -36 268 -48 Z" fill="#f2e6c8" stroke="{INK}" stroke-width="5.2"/>'
        f'<path d="M278 -76 Q270 -54 274 -34" fill="none" stroke="{GOLD}" stroke-width="8"/>'
    )
    # Trunk gold rings
    tr_rings = ""
    for i in (1, 2):
        px, py = trunk_pts[i]
        dx_t = trunk_pts[i + 1][0] - trunk_pts[i - 1][0]
        dy_t = trunk_pts[i + 1][1] - trunk_pts[i - 1][1]
        ln = math.hypot(dx_t, dy_t) or 1.0
        nx, ny = -dy_t / ln, dx_t / ln
        wh_r = 26.0 if i == 1 else 20.0
        tr_rings += f'<path d="M{px - nx * wh_r:.1f} {py - ny * wh_r:.1f} L{px + nx * wh_r:.1f} {py + ny * wh_r:.1f}" stroke="{GOLD}" stroke-width="7.5" stroke-linecap="round"/>'

    ear_rot = -14.0 * coil + 24.0 * strike
    ear = (
        f'<g transform="translate(206 -116) rotate({ear_rot:.1f}) translate(-206 116)">'
        + _part("M208 -154 C156 -234 78 -196 72 -110 C70 -38 122 0 176 -26 C204 -44 212 -88 208 -154 Z", _mix(wh, "#7a6aa0", 0.12), (66, -240, 220, 10))
        + f'<ellipse cx="148" cy="-102" rx="34" ry="48" fill="{pink}" stroke="none" opacity="0.72"/></g>'
    )
    frontlet = (
        _part("M206 -196 C248 -234 316 -218 336 -150 C342 -112 340 -76 332 -52 C318 -72 302 -110 272 -128 C242 -144 202 -162 206 -196 Z", GOLD, (196, -240, 346, -46), ol=5.2)
        + f'<circle cx="276" cy="-180" r="12" fill="{CRIMSON}" stroke="{INK}" stroke-width="2.8"/>'
    )
    hd_grp = (
        f'<g transform="rotate({head_rot:.1f} 200 -100)">'
        f'{tusk_far}{head_trunk}{tr_rings}{tusk_near}{ear}{frontlet}{_eye(280, -122, 9.8, iris="#4a3020", fierce=0.84, brow_tilt=-0.5)}</g>'
    )

    dy += 18.0 * settle
    pitch += 5.0 * settle
    rider_svg = _render_mounted_rider(rider_key, 2.0, -186.0, coil, strike, impact, view)

    bg_dust = ""
    fx = ""
    if attack in ("tusk_gore_charge", "elephant_trumpet"):
        bg_dust = _ground_dust_burst(-168, 206, max(impact * 0.85, settle * 0.95), scale=0.62, dir_sign=-1.0)
        if settle > 0.12:
            bg_dust += _shatter_cracks(150, 206, settle * 0.82, scale=0.84, thunder=True)
        fx += _claw_smear_arcs(342, -88, 134, -74, 22, impact, count=2, outer_col=AMBER, mid_col=GOLD_HI, phase=phase)
        # Warm golden acoustic trumpet shock rings radiating cleanly from the curled raised trunk tip
        fx += _acoustic_shock_rings(356, -292, phase, max(impact * 0.92, strike * 0.72), front=False, col=GOLD_HI, accent=AMBER)
        # Forked warm-amber Vajra strike arcs cleanly OVER Airavata's raised trunk into the upper-forward strike zone!
        fx += _vajra_thunder_strike(98, -366, 424, -304, max(impact, strike * 0.84), scale=0.92)
        fx += _warm_impact_sparks(394, -108, max(impact * 0.90, strike * 0.72), scale=0.84, count=7)
    elif attack == "trunk_slam":
        bg_dust = _ground_dust_burst(378, 204, max(impact, settle * 0.85), scale=0.62, dir_sign=1.0)
        bg_dust += _shatter_cracks(382, 204, impact, scale=0.90, thunder=True)
        fx += _claw_smear_arcs(275, -10, 185, -88, 36, impact * 0.82, count=2, outer_col=AMBER, mid_col=GOLD_HI, phase=phase)
        fx += _vajra_thunder_strike(116, -328, 388, 154, max(impact, strike * 0.74), scale=0.90)
    else:
        bg_dust = _ground_dust_burst(148, 204, max(impact * 0.90, settle * 0.95), scale=0.62, dir_sign=-1.0)
        bg_dust += _shatter_cracks(152, 204, max(impact, settle * 0.90), scale=0.96, thunder=True)
        fx += _vajra_thunder_strike(116, -328, 344, 152, max(impact, strike * 0.74), scale=0.92)

    return (
        f"{gsh}{bg_dust}"
        f'<g transform="scale({sx_view * _mount_squash_stretch(phase, "airavata")[0]:.3f} {_mount_squash_stretch(phase, "airavata")[1]:.3f}) translate({dx:.1f} {dy:.1f}) rotate({pitch:.1f} 0 -30)">'
        f"{far_legs}{tail}{body}{anklets}{saddle}{rider_svg}{hd_grp}</g>{fx}"
    )


# ---------------------------------------------------------------------------
# 7. GARUDA (VISHNU'S DIVINE EAGLE) — dive_talon_strike, wing_gale_gust
# ---------------------------------------------------------------------------
def _garuda_wing_side(
    ox: float,
    oy: float,
    elev: float,
    spread: float,
    far: bool = False,
    tip_lag: float = 0.0,
) -> str:
    """Dramatic soaring/flaring side-view eagle wing sweeping high UP & BACK with aerodynamic wing-tip lag."""
    c_pri = "#8e2418" if far else "#b82e1c"
    c_sec = "#b63c20" if far else "#df5228"
    c_cov = "#c6881c" if far else "#ebb028"
    sc = 0.88 if far else 1.0
    # At elev=+1 (flared high): wrist sweeps UP-BACK (-105, -185); at elev=-1 (downstroke): sweeps DOWN-FORWARD (+40, +135)
    wx = (-85.0 - 35.0 * spread) * sc if elev >= 0 else (35.0 * (-elev) - 40.0) * sc
    wy = (-175.0 * elev) * sc
    lead_ang = 112.0 + 28.0 * elev if elev >= 0 else 86.0 - 150.0 * (-elev)
    out = []
    for i in range(7):
        frac = i / 6.0
        px = wx * (0.96 - 0.36 * frac)
        py = wy * (0.96 - 0.28 * frac)
        # Outer primaries flex with secondary aerodynamic tip lag
        lag_deg = tip_lag * (1.0 - frac * 0.65)
        ang = lead_ang + i * 10.5 * spread + lag_deg
        out.append(_feather(px, py, ang, (225 - i * 14) * sc, (23 - i * 0.6) * sc, c_pri))
    for i in range(5):
        frac = (i + 0.35) / 5.35
        px = wx * (1.0 - frac)
        py = wy * (1.0 - frac)
        ang = lead_ang + (i + 1.2) * 10.0 * spread
        out.append(_feather(px, py, ang, (160 - i * 10) * sc, 20 * sc, c_sec))
    arm_d = _tube([(0, 0), (wx * 0.50, wy * 0.48 - 18), (wx, wy)], [34 * sc, 28 * sc, 18 * sc])
    out.append(_part(arm_d, c_cov, (-290, -290, 220, 220), shade=0.22, light=0.38))
    return f'<g transform="translate({ox:.1f} {oy:.1f})">{"".join(out)}</g>'


def _garuda_wing_front(ox: float, oy: float, side_sign: int, elev: float, spread: float) -> str:
    """Majestic broad arched front-view eagle wing calibrated (~10% tighter span) so outer primary wingtips stay cleanly inside frame borders."""
    s = float(side_sign)  # -1 left, +1 right
    span_k = 0.89
    wx = s * (235.0 + 55.0 * spread) * span_k
    wy = (-115.0 * elev - 35.0) * 0.94
    mx = s * 125.0 * span_k
    my = wy * 0.72 - 40.0
    out = []
    # 7 sweeping primary feathers fanning out from outer wing!
    for i in range(7):
        frac = i / 6.0
        px = mx + (wx - mx) * (0.35 + 0.65 * (1.0 - frac * 0.65))
        py = my + (wy - my) * (0.35 + 0.65 * (1.0 - frac * 0.65))
        ang = (176.0 - i * 14.0 if s < 0 else 4.0 + i * 14.0) + (-s * 16.0 * elev)
        out.append(_feather(px, py, ang, (165.0 - i * 12.0) * span_k, (24.0 - i * 0.8) * 0.94, "#b82e1c"))
    # 5 warm flame-orange secondaries along inner span
    for i in range(5):
        frac = i / 4.0
        px = s * (52.0 + frac * 102.0)
        py = -18.0 + my * frac * 0.7
        ang = (218.0 + i * 7.0 if s < 0 else -38.0 - i * 7.0)
        out.append(_feather(px, py, ang, (130.0 - i * 8.0) * span_k, 21.0, "#df5228"))
    # Broad golden arched wing-arm coverts
    arm_d = _tube([(0, 0), (mx, my), (wx, wy)], [36, 30, 17])
    out.append(_part(arm_d, "#ebb028", (-330, -250, 330, 155), shade=0.22, light=0.40))
    return f'<g transform="translate({ox:.1f} {oy:.1f})">{"".join(out)}</g>'


def _render_garuda(
    attack: str,
    phase: float,
    view: str,
    facing: int,
    anime_fx: bool = False,
    rider: Optional[str] = "auto",
) -> str:
    body_svg = _render_garuda_core(attack, phase, view, facing, rider=rider)
    if not anime_fx:
        return body_svg
    bg_afx, fg_afx = _vahana_local_anime_fx('garuda', attack, phase, view, facing, include_radial=True)
    return f'{bg_afx}{body_svg}{fg_afx}'


def _render_garuda_core(
    attack: str,
    phase: float,
    view: str,
    facing: int,
    rider: Optional[str] = "auto",
) -> str:
    coil, strike, impact, recover = _phase_envelopes(phase)
    settle = _landing_settle(phase)
    rider_key = _resolve_rider("garuda", rider)
    gold = "#ebb028"
    white = "#f9f3e2"
    beak_c = "#df4a26"

    if view == "front":
        persp = 0.84 + 0.18 * strike - 0.08 * coil
        dy = -45.0 * coil + 24.0 * strike
        w_elev = 0.72 * coil - 0.22 * strike if attack == "wing_gale_gust" else 0.88 * strike - 0.20 * coil
        w_spr = 0.64 + 0.36 * strike
        l_wing = _garuda_wing_front(-52, -42, -1, w_elev, w_spr)
        r_wing = _garuda_wing_front(52, -42, 1, w_elev, w_spr)
        body = _part(_blob([(-76, -54), (-58, -118), (0, -132), (58, -118), (76, -54), (58, 48), (0, 78), (-58, 48)]), gold, (-85, -140, 85, 85))
        neck = _part(_blob([(-42, -96), (0, -148), (42, -96), (34, -46), (-34, -46)]), white, (-50, -155, 50, -40))
        crown = _part("M-38 -150 L-32 -198 L-14 -168 L0 -212 L14 -168 L32 -198 L38 -150 Z", GOLD, (-46, -218, 46, -145), ol=4.8)
        eyes = (
            _eye(-22, -114, 8.8, iris="#e8a21e", fierce=0.92, brow_tilt=0.8)
            + _eye(22, -114, 8.8, iris="#e8a21e", fierce=0.92, brow_tilt=-0.8)
        )
        beak = _part("M-18 -102 Q0 -122 18 -102 L0 -54 Z", beak_c, (-24, -126, 24, -48), ol=4.8)
        t_y = 92.0 + 34.0 * strike
        t_sc = 1.05 + 0.32 * strike
        talons = ""
        for sx in (-1, 1):
            tx = sx * (66 + 22 * strike)
            talons += (
                f'<g transform="translate({tx:.1f} {t_y:.1f}) scale({t_sc:.2f})">'
                + _part(_blob([(-22, -32), (22, -32), (26, 12), (-26, 12)]), gold, (-30, -38, 30, 18), ol=4.8)
                + "".join(
                    f'<path d="M{(i - 1) * 16:.1f} 8 q{4 * (i - 1):.1f} 24 {2 * (i - 1):.1f} 38 q{-10:.1f} -14 {-4 * (i - 1):.1f} -36 Z" '
                    f'fill="{IVORY}" stroke="{INK}" stroke-width="3.6"/>'
                    for i in range(3)
                )
                + "</g>"
            )
        dy += 14.0 * settle
        bank_deg = -10.0 * coil + 13.0 * strike * facing - 5.0 * settle * facing
        rider_svg = _render_mounted_rider(rider_key, 0.0, -124.0, coil, strike, impact, view)
        bg_wash = _wing_wash_burst(0, 190, max(impact * 0.85, strike * 0.72), scale=0.62, col=GOLD_HI, accent=DUST_BASE, front=True)
        bg_wash += _wing_gust_smear_arcs(0, -24, max(impact * 0.92, strike * 0.78), scale=0.90, front=True, outer_col=AMBER, mid_col=GOLD_HI, phase=phase)
        fx = _golden_slipstream(0, -14, max(impact * 0.94, strike * 0.76), scale=1.00, front=True)
        fx += _speed_lines(0, 0, impact * 0.82, front=True)
        if attack == "dive_talon_strike":
            fx += _claw_smear_arcs(-82, 114, 104, 118, 215, impact, count=3, outer_col=VERMILION, mid_col=GOLD_HI, phase=phase)
            fx += _claw_smear_arcs(82, 114, 104, -35, 62, impact, count=3, outer_col=VERMILION, mid_col=GOLD_HI, phase=phase)
            fx += _warm_impact_sparks(142, -198, max(impact, strike * 0.72), scale=0.92, count=8)
        else:
            fx += _acoustic_shock_rings(0, 10, phase, impact, front=True, col=BUTTER, accent=AMBER)
        return (
            f"{bg_wash}"
            f'<g transform="translate(0 {dy:.1f}) rotate({bank_deg:.1f}) scale({persp * _mount_squash_stretch(phase, "garuda")[0]:.3f} {persp * _mount_squash_stretch(phase, "garuda")[1]:.3f})">'
            f"{l_wing}{r_wing}{rider_svg}{body}{neck}{crown}{eyes}{beak}{talons}</g>{fx}"
        )

    # SIDE & THREE-QUARTER VIEWS
    sx_view = 0.88 if view == "three_quarter" else 1.0
    if attack == "dive_talon_strike":
        # Steep 3-stage banking dive: high-altitude bank-tuck -> steep forward stoop -> thermal pull-up settle
        dx = -46.0 * coil + 38.0 * strike
        dy = -76.0 * coil - 18.0 * strike
        pitch = -18.0 * coil + 24.0 * strike
        w_elev = -0.18 * coil + 1.02 * strike
        w_spr = 0.56 + 0.62 * strike
        talon_reach = 118.0 * strike
    else:  # wing_gale_gust
        dx = -24.0 * coil + 20.0 * strike
        dy = -26.0 * strike
        pitch = -12.0 * coil + 6.0 * strike
        w_elev = 0.88 * coil - 0.78 * strike
        w_spr = 0.82 + 0.42 * strike
        talon_reach = 28.0 * strike

    lag_c, lag_s, _, _ = _phase_envelopes(_clamp01(phase - 0.08))
    w_elev_lag = (-0.18 * lag_c + 1.02 * lag_s) if attack == "dive_talon_strike" else (0.88 * lag_c - 0.78 * lag_s)
    tip_lag = (w_elev_lag - w_elev) * 26.0
    far_w = _garuda_wing_side(24, -64, w_elev, w_spr, far=True, tip_lag=tip_lag * 0.85)
    near_w = _garuda_wing_side(4, -46, w_elev, w_spr, far=False, tip_lag=tip_lag)
    tail = "".join(
        _feather(-138, 18, 184.0 + (i - 2) * 11.5 * (0.85 + 0.35 * strike), 192 - abs(i - 2) * 12, 20, ["#a6281a", "#df5228", gold][i % 3])
        for i in range(5)
    )
    body = _part(_blob([(-166, 8), (-118, -56), (-14, -104), (92, -96), (154, -36), (146, 36), (62, 74), (-78, 66)]), gold, (-175, -112, 165, 82))
    neck = _part(_blob([(68, -86), (112, -148), (176, -182), (206, -158), (186, -98), (146, -42), (88, -42)]), white, (60, -190, 215, -35))
    collar = f'<path d="M84 -54 Q124 -32 162 -58" fill="none" stroke="{INK}" stroke-width="14"/><path d="M84 -54 Q124 -32 162 -58" fill="none" stroke="{GOLD}" stroke-width="8.5"/>'

    head_d = "M128 -148 Q132 -208 192 -214 Q236 -210 244 -176 Q236 -148 202 -138 Q166 -124 128 -148 Z"
    beak_u = _part("M226 -196 Q294 -194 290 -126 Q278 -108 264 -124 Q272 -152 238 -158 Z", beak_c, (224, -200, 298, -106), ol=5.0)
    beak_l = _part("M232 -158 Q268 -152 270 -128 Q250 -134 232 -146 Z", "#f09e48", (230, -162, 274, -124), ol=4.5)
    crown = _part("M150 -208 L156 -250 L176 -222 L194 -264 L212 -220 L230 -248 L236 -206 Z", GOLD, (144, -270, 242, -200), ol=4.8)
    hd = _part(head_d, white, (122, -220, 250, -120)) + beak_u + beak_l + crown + _eye(198, -176, 9.6, iris="#e8a21e", fierce=0.92, brow_tilt=-0.6)

    # Boldly extended raking golden talons!
    def _talon_leg(ox: float, oy: float, reach: float, c_leg: str) -> str:
        pts = [(ox, oy), (ox + reach * 0.55 + 16, oy + 52), (ox + reach + 34, oy + 104)]
        leg_svg = _part(_tube(pts, [28, 17, 13]), c_leg, (ox - 40, oy - 20, ox + reach + 70, oy + 135), ol=5.2)
        tx, ty = pts[-1]
        claws = "".join(
            f'<path d="M{tx + dx:.1f} {ty + dy:.1f} q{28 * d:.1f} 2 {32 * d:.1f} 18 q{-16 * d:.1f} -8 {-28 * d:.1f} -9 Z" '
            f'fill="{IVORY}" stroke="{INK}" stroke-width="3.6"/>'
            for dx, dy, d in ((10, -6, 1), (8, 6, 1), (-4, 10, 1), (-16, 4, -1))
        )
        return leg_svg + claws

    t_far = _talon_leg(72, 34, talon_reach * 0.85, "#c89226")
    t_near = _talon_leg(34, 42, talon_reach, gold)

    dy += 14.0 * settle
    pitch = (-16.0 * coil + 22.0 * strike - 12.0 * settle) if attack == "dive_talon_strike" else pitch
    rider_svg = _render_mounted_rider(rider_key, -12.0, -86.0, coil, strike, impact, view)

    slip_bg = _golden_slipstream(-24, -46, max(impact * 0.92, strike * 0.80), scale=0.96, front=False)
    wash_bg = _wing_wash_burst(-30, 198, max(impact * 0.74, strike * 0.58, settle * 0.72), scale=0.62, col=GOLD_HI, accent=DUST_BASE, front=False)
    wash_bg += _wing_gust_smear_arcs(-18, -36, max(impact * 0.94, strike * 0.82), scale=0.92, front=False, outer_col=AMBER, mid_col=GOLD_HI, phase=phase)
    fx = ""
    if attack == "dive_talon_strike":
        fx += _wind_blades(-48, -52, impact * 0.78, scale=0.82)
        fx += _claw_smear_arcs(196, 118, 104, -36, 58, impact, count=2, outer_col=VERMILION, mid_col=GOLD_HI, phase=phase)
        fx += _warm_impact_sparks(334, -182, max(impact * 0.82, strike * 0.65), scale=0.62, count=6)
    else:
        fx += _wind_blades(88, -18, impact, scale=1.02)
        fx += _warm_impact_sparks(280, -128, impact * 0.78, scale=0.66, count=6)

    return (
        f"{slip_bg}{wash_bg}"
        f'<g transform="scale({sx_view * _mount_squash_stretch(phase, "garuda")[0]:.3f} {_mount_squash_stretch(phase, "garuda")[1]:.3f}) translate({dx:.1f} {dy:.1f}) rotate({pitch:.1f} 0 -20)">'
        f"{far_w}{t_far}{tail}{body}{t_near}{neck}{collar}{hd}{near_w}{rider_svg}</g>{fx}"
    )


# ---------------------------------------------------------------------------
# 8. NANDI (SHIVA'S SACRED BULL) — horn_charge_ram, hoof_stomp_quake
# ---------------------------------------------------------------------------
def _render_nandi(
    attack: str,
    phase: float,
    view: str,
    facing: int,
    anime_fx: bool = False,
    rider: Optional[str] = "auto",
) -> str:
    body_svg = _render_nandi_core(attack, phase, view, facing, rider=rider)
    if not anime_fx:
        return body_svg
    bg_afx, fg_afx = _vahana_local_anime_fx('nandi', attack, phase, view, facing, include_radial=True)
    return f'{bg_afx}{body_svg}{fg_afx}'


def _render_nandi_core(
    attack: str,
    phase: float,
    view: str,
    facing: int,
    rider: Optional[str] = "auto",
) -> str:
    coil, strike, impact, recover = _phase_envelopes(phase)
    settle = _landing_settle(phase)
    rider_key = _resolve_rider("nandi", rider)
    wh = "#aeb4c6"
    dk = _mix(wh, INK_SHADOW, 0.28)
    hoof_c = "#4a3a30"
    horn_c = "#6e5e54"

    if view == "front":
        persp = 0.90 + 0.20 * strike - 0.06 * coil
        dy = 22.0 * coil - 18.0 * strike
        gsh = _ground_shadow(0, 204, 195, 24, lift=0.22 * coil)
        fl_lift = -66.0 * coil if attack == "hoof_stomp_quake" else -16.0 * strike
        hump = _part(_blob([(-68, -120), (-42, -196), (0, -210), (42, -196), (68, -120)]), wh, (-76, -216, 76, -112))
        chest = _part(_blob([(-112, -88), (0, -128), (112, -88), (118, 38), (0, 82), (-118, 38)]), wh, (-126, -136, 126, 90))
        l_leg = _part(_tube([(-78, 22), (-86, 108), (-84, 178 + fl_lift)], [30, 22, 16]), wh, (-120, 12, -45, 200))
        r_leg = _part(_tube([(78, 22), (86, 108), (84, 178 + fl_lift * 0.75)], [30, 22, 16]), wh, (45, 12, 120, 200))
        hooves = _hoof(-84, 192 + fl_lift, 0, hoof_c, 18, 30) + _hoof(84, 192 + fl_lift * 0.75, 0, hoof_c, 18, 30)
        head_y = 26.0 * strike if attack == "horn_charge_ram" else -14.0 * coil
        horns = (
            f'<path d="M-52 {-98 + head_y:.1f} Q-148 {-118 + head_y:.1f} -162 {-194 + head_y:.1f} Q-122 {-146 + head_y:.1f} -48 {-124 + head_y:.1f} Z" fill="{horn_c}" stroke="{INK}" stroke-width="6"/>'
            f'<path d="M52 {-98 + head_y:.1f} Q148 {-118 + head_y:.1f} 162 {-194 + head_y:.1f} Q122 {-146 + head_y:.1f} 48 {-124 + head_y:.1f} Z" fill="{horn_c}" stroke="{INK}" stroke-width="6"/>'
        )
        head = _part(_blob([(-66, -102 + head_y), (0, -128 + head_y), (66, -102 + head_y), (52, 8 + head_y), (0, 38 + head_y), (-52, 8 + head_y)]), wh, (-74, -135 + head_y, 74, 46 + head_y))
        snout = f'<ellipse cx="0" cy="{16 + head_y:.1f}" rx="34" ry="22" fill="#debcb0" stroke="{INK}" stroke-width="5.2"/><circle cx="-12" cy="{14 + head_y:.1f}" r="4.5" fill="{INK}"/><circle cx="12" cy="{14 + head_y:.1f}" r="4.5" fill="{INK}"/>'
        frontlet = _part(f"M0 {-118 + head_y:.1f} L22 {-88 + head_y:.1f} L0 {-56 + head_y:.1f} L-22 {-88 + head_y:.1f} Z", GOLD, (-28, -124 + head_y, 28, -50 + head_y), ol=4.2)
        eyes = (
            _eye(-34, -56 + head_y, 9.0, iris="#4a2a14", fierce=0.88, brow_tilt=0.7)
            + _eye(34, -56 + head_y, 9.0, iris="#4a2a14", fierce=0.88, brow_tilt=-0.7)
        )
        bells = _temple_bell(-42, 62, 0.82, -14 * strike) + _temple_bell(0, 74, 0.96, 8 * strike) + _temple_bell(42, 62, 0.82, 14 * strike)

        dy += 18.0 * settle
        rider_svg = _render_mounted_rider(rider_key, 0.0, -146.0, coil, strike, impact, view)
        bg_dust = ""
        fx = ""
        if attack == "horn_charge_ram":
            bg_dust = (
                _ground_dust_burst(-84, 206, max(impact * 0.88, settle * 0.92), scale=0.58, dir_sign=-1.0)
                + _ground_dust_burst(84, 206, max(impact * 0.88, settle * 0.92), scale=0.58, dir_sign=1.0)
            )
            fx += _speed_lines(0, -24, impact * 0.78, front=True)
            fx += _horn_shockwave_cone(0, -44 + head_y, max(impact, strike * 0.80), scale=0.98, front=True)
            fx += _claw_smear_arcs(-144, -92 + head_y, 76, 132, 222, impact, count=2, outer_col=VERMILION, mid_col=GOLD_HI, phase=phase)
            fx += _claw_smear_arcs(144, -92 + head_y, 76, -42, 48, impact, count=2, outer_col=VERMILION, mid_col=GOLD_HI, phase=phase)
            fx += _warm_impact_sparks(-154, -184 + head_y, impact * 0.82, scale=0.52, count=5)
            fx += _warm_impact_sparks(154, -184 + head_y, impact * 0.82, scale=0.52, count=5)
        else:
            bg_dust = _ground_dust_burst(0, 204, max(impact * 0.88, settle * 0.92), scale=0.64, dir_sign=1.0)
            bg_dust += _shatter_cracks(0, 204, max(impact, settle * 0.85), scale=0.96, thunder=False)

        return (
            f"{gsh}{bg_dust}"
            f'<g transform="translate(0 {dy:.1f}) scale({persp:.3f})">'
            f"{hump}{rider_svg}{chest}{l_leg}{r_leg}{hooves}{bells}{horns}{head}{frontlet}{snout}{eyes}</g>{fx}"
        )

    # SIDE & THREE-QUARTER VIEWS
    sx_view = 0.88 if view == "three_quarter" else 1.0
    if attack == "horn_charge_ram":
        dx = -36.0 * coil + 44.0 * strike
        dy = 16.0 * coil - 14.0 * strike
        pitch = 8.0 * coil + 6.0 * strike
        head_rot = 22.0 * coil + 24.0 * strike
        nf_pos = (134 + 62 * strike, 188 - 32 * strike)
        ff_pos = (68 + 46 * strike, 188 - 22 * strike)
        nh_pos = (-168 - 38 * strike, 188)
        fh_pos = (-98 - 26 * strike, 188)
    else:  # hoof_stomp_quake
        dx = -16.0 * coil + 10.0 * strike
        dy = -48.0 * coil + 14.0 * strike
        pitch = -22.0 * coil + 7.0 * strike
        head_rot = -16.0 * coil + 14.0 * strike
        nf_pos = (132 - 20 * coil + 24 * strike, 188 - 115 * coil)
        ff_pos = (68 - 14 * coil + 14 * strike, 188 - 90 * coil)
        nh_pos = (-166, 188)
        fh_pos = (-100, 188)

    gsh = _ground_shadow(dx * 0.4, 204, 225, 22, lift=0.35 * coil if attack == "hoof_stomp_quake" else 0.14 * strike)

    fh_d = _tube([(-92, -16), (-118, 86), (fh_pos[0], fh_pos[1] - 30)], [36, 20, 14])
    ff_d = _tube([(62, -12), (76, 84 + (ff_pos[1] - 188) * 0.5), (ff_pos[0], ff_pos[1] - 30)], [32, 19, 14])
    nh_d = _tube([(-152, -20), (-182, 86), (nh_pos[0], nh_pos[1] - 30)], [42, 22, 15])
    nf_d = _tube([(122, -16), (138, 84 + (nf_pos[1] - 188) * 0.5), (nf_pos[0], nf_pos[1] - 30)], [36, 20, 15])

    far_legs, _ = _sheet([fh_d, ff_d], dk, (-240, -40, 240, 210), shade=0.16, light=0.12)
    far_hooves = _hoof(fh_pos[0], fh_pos[1], 0, hoof_c, 16, 32) + _hoof(ff_pos[0], ff_pos[1], -18 * coil if attack == "hoof_stomp_quake" else 16 * strike, hoof_c, 16, 32)

    tail = (
        f'<path d="M-202 -40 Q-264 -16 -248 68" fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
        f'<path d="M-202 -40 Q-264 -16 -248 68" fill="none" stroke="{wh}" stroke-width="9" stroke-linecap="round"/>'
        + _part("M-248 62 Q-268 92 -246 122 Q-226 94 -236 62 Z", hoof_c, (-274, 56, -220, 128))
    )
    torso = _blob([(-208, -22), (-196, -86), (-124, -106), (-20, -104), (58, -142), (126, -130), (192, -88), (206, -24), (192, 42), (118, 66), (-12, 48), (-148, 56), (-204, 24)])
    hump = _blob([(-14, -98), (18, -172), (76, -176), (108, -124), (74, -98)])
    body, _ = _sheet([torso, hump, nh_d, nf_d], wh, (-240, -185, 250, 210), shade=0.22, light=0.38)
    near_hooves = _hoof(nh_pos[0], nh_pos[1], 0, hoof_c, 17, 34) + _hoof(nf_pos[0], nf_pos[1], -22 * coil if attack == "hoof_stomp_quake" else 18 * strike, hoof_c, 17, 34)
    saddle = _caparison(-84, -106, 76, 12, CRIMSON, swing=18.0 * strike)
    bells = _temple_bell(164, 22, 0.86, 22 * strike) + _temple_bell(132, 34, 0.78, 18 * strike)

    # Noble charging bull head with forward-sweeping curved horns (face stays 100% clear of starburst!)
    hd_d = _blob([(172, -96), (222, -118), (274, -102), (304, -46), (308, 12), (282, 42), (238, 38), (198, 16), (176, -30)])
    horn_far = f'<path d="M238 -108 Q254 -172 308 -178 Q284 -138 266 -104 Z" fill="#4c403a" stroke="{INK}" stroke-width="5.5"/>'
    horn_near = f'<path d="M208 -106 Q204 -180 278 -196 Q248 -144 248 -108 Z" fill="{horn_c}" stroke="{INK}" stroke-width="6.5"/>'
    snout = f'<ellipse cx="290" cy="12" rx="22" ry="16" fill="#debcb0" stroke="{INK}" stroke-width="5"/><circle cx="284" cy="12" r="3.8" fill="{INK}"/><circle cx="298" cy="12" r="3.8" fill="{INK}"/>'
    frontlet = _part("M242 -96 L266 -68 L242 -38 L218 -68 Z", GOLD, (212, -102, 272, -32), ol=4.2)
    hd_grp = (
        f'<g transform="rotate({head_rot:.1f} 195 -40)">'
        f'{horn_far}{_part(hd_d, wh, (166, -126, 316, 48))}{horn_near}{frontlet}{snout}{_eye(268, -42, 9.6, iris="#4a2a14", fierce=0.88, brow_tilt=-0.6)}</g>'
    )

    dy += 18.0 * settle
    pitch += 5.0 * settle
    rider_svg = _render_mounted_rider(rider_key, -10.0, -102.0, coil, strike, impact, view)

    bg_dust = ""
    fx = ""
    if attack == "horn_charge_ram":
        bg_dust = _ground_dust_burst(-174, 206, max(impact * 0.90, settle * 0.95), scale=0.62, dir_sign=-1.0)
        fx += _speed_lines(-35, -30, impact * 0.80, front=False)
        fx += _horn_shockwave_cone(316, -94, max(impact, strike * 0.80), scale=0.94, front=False)
        fx += _claw_smear_arcs(298, -96, 116, -54, 30, impact, count=2, outer_col=VERMILION, mid_col=GOLD_HI, phase=phase)
        fx += _warm_impact_sparks(404, -104, max(impact * 0.86, strike * 0.68), scale=0.68, count=6)
    else:
        bg_dust = _ground_dust_burst(142, 204, max(impact * 0.90, settle * 0.95), scale=0.64, dir_sign=-1.0)
        bg_dust += _shatter_cracks(145, 204, max(impact, settle * 0.85), scale=0.96, thunder=False)
        fx += _warm_impact_sparks(152, 162, impact * 0.82, scale=0.64, count=6)

    return (
        f"{gsh}{bg_dust}"
        f'<g transform="scale({sx_view * _mount_squash_stretch(phase, "nandi")[0]:.3f} {_mount_squash_stretch(phase, "nandi")[1]:.3f}) translate({dx:.1f} {dy:.1f}) rotate({pitch:.1f} 0 -20)">'
        f"{far_legs}{far_hooves}{tail}{body}{near_hooves}{saddle}{bells}{hd_grp}{rider_svg}</g>{fx}"
    )


# ---------------------------------------------------------------------------
# 9. MAYURA (KARTIKEYA'S PEACOCK) — talon_flutter_kick, tail_fan_dazzle
# ---------------------------------------------------------------------------
def _peacock_ocellus(x: float, y: float, rot: float = 0.0, sc: float = 0.56, shimmer: float = 0.0) -> str:
    sh = _clamp01(shimmer)
    glint = ""
    if sh > 0.06:
        glint = (
            f'<ellipse rx="32" ry="42" fill="none" stroke="{GOLD_HI}" stroke-width="{2.6 + 2.4 * sh:.1f}" opacity="{0.45 + 0.48 * sh:.2f}"/>'
            f'<path d="M-12 -22 L0 -36 L12 -22 L0 -12 Z" fill="{BUTTER}" opacity="{0.55 + 0.42 * sh:.2f}" stroke="none"/>'
        )
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f}) scale({sc:.2f})">'
        f'<ellipse rx="36" ry="48" fill="{EMERALD}" stroke="{INK}" stroke-width="5"/>'
        f'<ellipse rx="24" ry="34" fill="{GOLD_HI if sh > 0.45 else GOLD}" stroke="{INK}" stroke-width="3"/>'
        f'<ellipse cy="2" rx="18" ry="26" fill="{SAPPHIRE}" stroke="{INK}" stroke-width="2.6"/>'
        f'<ellipse cy="0" rx="10" ry="14" fill="{INDIGO_EYE}" stroke="none"/>'
        f'<circle cx="-4" cy="-6" r="{4.2 + 1.8 * sh:.1f}" fill="{BUTTER}" stroke="none"/>'
        f"{glint}</g>"
    )


def _render_mayura(
    attack: str,
    phase: float,
    view: str,
    facing: int,
    anime_fx: bool = False,
    rider: Optional[str] = "auto",
) -> str:
    body_svg = _render_mayura_core(attack, phase, view, facing, rider=rider)
    if not anime_fx:
        return body_svg
    bg_afx, fg_afx = _vahana_local_anime_fx('mayura', attack, phase, view, facing, include_radial=True)
    return f'{bg_afx}{body_svg}{fg_afx}'


def _render_mayura_core(
    attack: str,
    phase: float,
    view: str,
    facing: int,
    rider: Optional[str] = "auto",
) -> str:
    coil, strike, impact, recover = _phase_envelopes(phase)
    settle = _landing_settle(phase)
    rider_key = _resolve_rider("mayura", rider)
    bl = SAPPHIRE
    bl_hi = "#486898"

    if view == "front":
        persp = 0.92 + 0.14 * strike
        dy = 16.0 * coil - 26.0 * strike
        fan_sc = 0.86 + 0.28 * strike if attack == "tail_fan_dazzle" else 0.74 + 0.16 * strike
        # Lush emerald-gold semicircular fan backdrop behind the ocelli (no empty lollipop gaps!)
        r_fan = 235.0 * fan_sc
        fan_bg = (
            f'<path d="M{-r_fan:.1f} 18 A{r_fan:.1f} {r_fan:.1f} 0 0 1 {r_fan:.1f} 18 Q0 -34 {-r_fan:.1f} 18 Z" '
            f'fill="{EMERALD_DK}" stroke="{INK}" stroke-width="5.5" opacity="0.88"/>'
            f'<path d="M{-r_fan * 0.82:.1f} 10 A{r_fan * 0.82:.1f} {r_fan * 0.82:.1f} 0 0 1 {r_fan * 0.82:.1f} 10 Q0 -26 {-r_fan * 0.82:.1f} 10 Z" '
            f'fill="{EMERALD}" stroke="none" opacity="0.72"/>'
        )
        fan = [fan_bg]
        n_f = 11
        for i in range(n_f):
            wave = math.sin(phase * math.pi * 2.0 + i * 0.65)
            ang = math.radians(-168 + i * (156.0 / (n_f - 1)) + wave * 2.2 * strike)
            L = (224.0 + (16.0 if i % 2 == 0 else -8.0) + 6.0 * wave * strike) * fan_sc
            ex, ey = L * math.cos(ang), -12.0 + L * math.sin(ang)
            oc_shimmer = max(0.0, strike * (0.55 + 0.45 * math.sin(phase * math.pi * 3.0 + i * 0.85)))
            fan.append(
                f'<path d="M0 -12 L{ex:.1f} {ey:.1f}" stroke="{GOLD_HI if oc_shimmer > 0.45 else GOLD}" stroke-width="3.6" stroke-linecap="round" opacity="0.78"/>'
                + _peacock_ocellus(ex, ey, rot=math.degrees(ang) + 90.0, sc=0.52 * fan_sc, shimmer=oc_shimmer)
            )
        w_el = 0.45 + 0.55 * strike
        _, lag_s_m, _, _ = _phase_envelopes(_clamp01(phase - 0.08))
        tip_lag_f = (lag_s_m - strike) * 24.0
        l_w = (
            _feather(-46, -26, 152 + 18 * w_el + tip_lag_f, 162, 26, "#344c72")
            + _feather(-44, -16, 168 + 14 * w_el + tip_lag_f * 0.7, 146, 24, EMERALD)
            + _feather(-40, -6, 184 + 8 * w_el, 124, 20, GOLD)
        )
        r_w = (
            _feather(46, -26, 28 - 18 * w_el - tip_lag_f, 162, 26, "#344c72")
            + _feather(44, -16, 12 - 14 * w_el - tip_lag_f * 0.7, 146, 24, EMERALD)
            + _feather(40, -6, -4 - 8 * w_el, 124, 20, GOLD)
        )
        body = _part(_blob([(-58, -16), (-46, -78), (0, -96), (46, -78), (58, -16), (42, 64), (0, 84), (-42, 64)]), bl, (-66, -104, 66, 92))
        neck = _part(_blob([(-22, -74), (0, -158), (22, -74), (16, -34), (-16, -34)]), bl_hi, (-28, -164, 28, -28))
        crest = "".join(
            f'<path d="M{(i - 2) * 8} -154 L{(i - 2) * 14} -196" stroke="{INK}" stroke-width="4.2"/>'
            f'<circle cx="{(i - 2) * 14}" cy="-198" r="6.5" fill="{EMERALD}" stroke="{INK}" stroke-width="2.5"/>'
            for i in range(5)
        )
        beak = _part("M-12 -128 L12 -128 L0 -100 Z", GOLD_HI, (-18, -134, 18, -94), ol=4.0)
        eyes = _eye(-16, -134, 6.4, iris="#e8a21e", fierce=0.85, brow_tilt=0.6) + _eye(16, -134, 6.4, iris="#e8a21e", fierce=0.85, brow_tilt=-0.6)
        ky = 104.0 - 24.0 * strike
        talons = (
            f'<path d="M-26 68 L-52 {ky:.1f} M-52 {ky:.1f} l-16 24 M-52 {ky:.1f} l4 28 M-52 {ky:.1f} l18 20" fill="none" stroke="{GOLD}" stroke-width="9.5" stroke-linecap="round"/>'
            f'<path d="M26 68 L52 {ky:.1f} M52 {ky:.1f} l16 24 M52 {ky:.1f} l-4 28 M52 {ky:.1f} l-18 20" fill="none" stroke="{GOLD}" stroke-width="9.5" stroke-linecap="round"/>'
        )
        dy += 14.0 * settle
        rider_svg = _render_mounted_rider(rider_key, 0.0, -96.0, coil, strike, impact, view)
        bg_wash = _wing_wash_burst(0, 198, max(impact * 0.78, settle * 0.84), scale=0.62, col=GOLD_HI, accent=DUST_BASE, front=True)
        bg_wash += _wing_gust_smear_arcs(0, -24, max(impact * 0.88, strike * 0.74), scale=0.84, front=True, outer_col=EMERALD, mid_col=GOLD_HI, phase=phase)
        fx = ""
        if attack == "tail_fan_dazzle":
            fx += _acoustic_shock_rings(0, -30, phase, impact, front=True, col=GOLD_HI, accent=EMERALD)
            fx += _warm_impact_sparks(96, -124, impact * 0.90, scale=0.88, count=6)
        else:
            fx += _claw_smear_arcs(0, 124, 104, 22, 158, impact, count=3, outer_col=EMERALD, mid_col=GOLD_HI, phase=phase)
            fx += _warm_impact_sparks(118, -108, max(impact, strike * 0.72), scale=0.92, count=8)
        return f'{bg_wash}<g transform="translate(0 {dy:.1f}) scale({persp:.3f})">{"".join(fan)}{l_w}{r_w}{rider_svg}{body}{neck}{crest}{beak}{eyes}{talons}</g>{fx}'

    # SIDE & THREE-QUARTER VIEWS
    sx_view = 0.88 if view == "three_quarter" else 1.0
    if attack == "talon_flutter_kick":
        dx = -28.0 * coil + 38.0 * strike
        dy = 12.0 * coil - 56.0 * strike
        pitch = 10.0 * coil - 16.0 * strike
        fan_spread = 0.72 + 0.34 * strike
        kick_reach = 112.0 * strike
    else:  # tail_fan_dazzle
        dx = -20.0 * coil + 32.0 * strike
        dy = -32.0 * strike
        pitch = -8.0 * coil + 12.0 * strike
        fan_spread = 1.05 + 0.60 * strike
        kick_reach = 56.0 * strike

    gsh = _ground_shadow(dx * 0.3, 202, 180, 18, lift=0.55 * strike)

    # Lush fanned emerald-gold tail plumage sweeping cleanly UP & BACK (zero ground-shadow collision!)
    r_f_bg = 198.0 * (0.84 + 0.20 * fan_spread)
    train = [
        f'<path d="M-96 -14 L{-96 - r_f_bg * 0.76:.1f} {-14 - r_f_bg * 0.86:.1f} '
        f'A{r_f_bg:.1f} {r_f_bg:.1f} 0 0 0 {-96 - r_f_bg * 0.94:.1f} {-14 + r_f_bg * 0.44:.1f} Z" '
        f'fill="{EMERALD_DK}" stroke="{INK}" stroke-width="4.8" opacity="0.86"/>',
        f'<path d="M-96 -14 L{-96 - r_f_bg * 0.64:.1f} {-14 - r_f_bg * 0.72:.1f} '
        f'A{r_f_bg * 0.84:.1f} {r_f_bg * 0.84:.1f} 0 0 0 {-96 - r_f_bg * 0.80:.1f} {-14 + r_f_bg * 0.36:.1f} Z" '
        f'fill="{EMERALD}" stroke="none" opacity="0.74"/>',
    ]
    for i in range(9):
        wave = math.sin(phase * math.pi * 2.0 + i * 0.72)
        # Centered at 160 deg so plumes fan gracefully high and wide without dipping onto the ground shadow
        ang_deg = 160.0 + (i - 4) * 11.4 * fan_spread + wave * 2.4 * strike
        L = 224.0 + (22.0 if i % 2 == 0 else -10.0) + 6.0 * wave * strike
        ang = math.radians(ang_deg)
        ex, ey = -100.0 + L * math.cos(ang), -14.0 - L * math.sin(ang)
        oc_shimmer = max(0.0, strike * (0.55 + 0.45 * math.sin(phase * math.pi * 3.0 + i * 0.90)))
        train.append(
            _feather(-100.0, -14.0, ang_deg, L * 0.90, 17.5, EMERALD if i % 2 == 0 else EMERALD_DK)
            + f'<path d="M-100 -14 Q{(-100 + ex) * 0.5:.1f} {(-14 + ey) * 0.5 - 12:.1f} {ex:.1f} {ey:.1f}" '
            + f'fill="none" stroke="{BUTTER if oc_shimmer > 0.55 else GOLD_HI}" stroke-width="{2.6 + 1.2 * oc_shimmer:.1f}" stroke-dasharray="6 8" stroke-linecap="round"/>'
            + _peacock_ocellus(ex, ey, rot=-90 - (i - 4) * 11.4, sc=0.46 + 0.08 * strike, shimmer=oc_shimmer)
        )

    # Sculpted high-arched swooping peacock wings with secondary wing-tip lag!
    _, lag_s_m, _, _ = _phase_envelopes(_clamp01(phase - 0.09))
    w_ang = 122.0 - 26.0 * strike
    w_ang_lag = 122.0 - 26.0 * lag_s_m
    tip_lag_m = (w_ang_lag - w_ang) * 1.45
    far_w = "".join(
        _feather(-4, -58, w_ang + i * 11.5 + tip_lag_m * (1.0 - i / 6.5), 214 - i * 11, 24, "#2c4168")
        for i in range(6)
    )
    near_w = (
        "".join(
            _feather(-14, -38, w_ang - 12 + i * 11.5 + tip_lag_m * (1.0 - i / 6.5), 226 - i * 11, 25, "#344f7a" if i % 2 == 0 else EMERALD)
            for i in range(6)
        )
        + _part(_tube([(-14, -38), (-56, -98 - 22 * strike), (-98, -148 - 32 * strike)], [24, 18, 12]), GOLD, (-130, -210, 10, -20), ol=4.2)
    )

    body_d = _blob([(-144, 6), (-118, -56), (-42, -82), (48, -80), (112, -46), (116, 18), (58, 62), (-46, 68), (-124, 42)])
    neck_d = _blob([(66, -54), (104, -112), (132, -162), (168, -196), (192, -182), (168, -132), (146, -82), (124, -36)])
    head_d = _blob([(152, -188), (178, -214), (212, -206), (242, -182), (244, -170), (214, -162), (176, -166)])
    body, _ = _sheet([body_d, neck_d, head_d], bl, (-152, -220, 252, 76), shade=0.22, light=0.42)
    crest = "".join(
        f'<path d="M{176 + i * 6} -204 Q{170 + i * 10} {-228 - i * 3} {162 + i * 14} {-246 - i * 4}" fill="none" stroke="{INK}" stroke-width="4.5"/>'
        f'<ellipse cx="{162 + i * 14}" cy="{-248 - i * 4}" rx="6.5" ry="8.5" fill="{EMERALD}" stroke="{INK}" stroke-width="2.6"/>'
        for i in range(5)
    )
    beak = _part("M232 -184 L276 -170 L232 -162 Z", GOLD_HI, (228, -188, 282, -158), ol=4.5)
    eye_s = _eye(202, -184, 7.2, iris="#e8a21e", fierce=0.88, brow_tilt=-0.5)

    # Sculpted twin feathered thighs + golden spurred raking talons!
    def _peacock_leg(ox: float, oy: float, reach: float, col_leg: str) -> str:
        pts = [(ox, oy), (ox + reach * 0.45 + 18, oy + 52), (ox + reach + 32, oy + 92)]
        l_svg = _part(_tube(pts, [20, 11, 9]), col_leg, (ox - 20, oy - 20, ox + reach + 60, oy + 120), ol=4.5)
        tx, ty = pts[-1]
        claws = "".join(
            f'<path d="M{tx:.1f} {ty:.1f} q{22 + i * 4:.1f} {-10 + i * 11:.1f} {30 + i * 4:.1f} {4 + i * 11:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="8.5" stroke-linecap="round"/>'
            f'<path d="M{tx:.1f} {ty:.1f} q{22 + i * 4:.1f} {-10 + i * 11:.1f} {30 + i * 4:.1f} {4 + i * 11:.1f}" '
            f'fill="none" stroke="{IVORY}" stroke-width="4.2" stroke-linecap="round"/>'
            for i in range(3)
        )
        return l_svg + claws

    # Staggered swooping talon kick: near spurred leg drives boldly forward while far leg braces!
    leg_far = _peacock_leg(34, 42, kick_reach * 0.62, GOLD_DK)
    leg_near = _peacock_leg(10, 46, kick_reach * 1.18, GOLD)

    dy += 16.0 * settle
    pitch += 5.0 * settle
    saddle_m = _caparison(-64, -76, 46, -12, CRIMSON, swing=16.0 * strike)
    rider_svg = _render_mounted_rider(rider_key, -10.0, -76.0, coil, strike, impact, view)

    bg_dust = ""
    fx = ""
    if attack == "talon_flutter_kick":
        bg_dust = (
            _ground_dust_burst(-128, 206, max(impact * 0.64, settle * 0.82), scale=0.58, dir_sign=-1.0)
            + _wing_wash_burst(-35, 196, max(impact * 0.70, strike * 0.56), scale=0.62, col=GOLD_HI, accent=DUST_BASE, front=False)
            + _wing_gust_smear_arcs(-12, -26, max(impact * 0.88, strike * 0.76), scale=0.84, front=False, outer_col=EMERALD, mid_col=GOLD_HI, phase=phase)
        )
        fx += _claw_smear_arcs(184, 96, 106, -44, 52, max(impact, strike * 0.72), count=3, outer_col=EMERALD, mid_col=GOLD_HI, phase=phase)
        fx += _wind_blades(-64, -44, impact * 0.68, scale=0.80, col=BUTTER, accent=EMERALD)
        fx += _warm_impact_sparks(326, -104, max(impact * 0.84, strike * 0.68), scale=0.68, count=6)
    else:
        bg_dust = _wing_wash_burst(-35, 198, max(impact * 0.66, strike * 0.52), scale=0.64, col=GOLD_HI, accent=DUST_BASE, front=False)
        fx += _acoustic_shock_rings(-120, -45, phase, impact, front=True, col=GOLD_HI, accent=EMERALD)
        fx += _claw_smear_arcs(155, -80, 118, -45, 45, impact * 0.85, count=2, outer_col=GOLD, mid_col=BUTTER)
        fx += _warm_impact_sparks(296, -110, impact * 0.84, scale=0.66, count=6)

    return (
        f"{gsh}{bg_dust}"
        f'<g transform="scale({sx_view * _mount_squash_stretch(phase, "mayura")[0]:.3f} {_mount_squash_stretch(phase, "mayura")[1]:.3f}) translate({dx:.1f} {dy:.1f}) rotate({pitch:.1f} 0 -10)">'
        f'{"".join(train)}{far_w}{leg_far}{body}{saddle_m}{crest}{beak}{eye_s}{leg_near}{near_w}{rider_svg}</g>{fx}'
    )


# ---------------------------------------------------------------------------
# 10. ASHVA (SURYA / WARRIOR'S WARHORSE) — rear_hoof_strike, solar_charge_lunge
# ---------------------------------------------------------------------------
def _render_ashva(
    attack: str,
    phase: float,
    view: str,
    facing: int,
    anime_fx: bool = False,
    rider: Optional[str] = "auto",
) -> str:
    body_svg = _render_ashva_core(attack, phase, view, facing, rider=rider)
    if not anime_fx:
        return body_svg
    bg_afx, fg_afx = _vahana_local_anime_fx("ashva", attack, phase, view, facing, include_radial=True)
    return f"{bg_afx}{body_svg}{fg_afx}"


def _render_ashva_core(
    attack: str,
    phase: float,
    view: str,
    facing: int,
    rider: Optional[str] = "auto",
) -> str:
    coil, strike, impact, _ = _phase_envelopes(phase)
    settle = _landing_settle(phase)
    rider_key = _resolve_rider("ashva", rider)
    col = "#c98a4a"
    dk = _mix(col, INK_SHADOW, 0.30)
    mane = "#4a2a18"
    hoof_c = "#2a1d3a"

    if view == "front":
        persp = 0.90 + 0.16 * strike
        dy = -34.0 * strike + 16.0 * coil + 14.0 * settle
        gsh = _ground_shadow(0, 204, 175, 22, lift=0.45 * strike)
        mane_hi = _mix(mane, BUTTER, 0.36)
        hind_legs = (
            _part(_tube([(-64, 42), (-98, 118), (-88, 184)], [26, 17, 13]), dk, (-120, 32, -46, 200))
            + _part(_tube([(64, 42), (98, 118), (88, 184)], [26, 17, 13]), dk, (46, 32, 120, 200))
            + _hoof(-88, 194, 0, hoof_c, 15, 22)
            + _hoof(88, 194, 0, hoof_c, 15, 22)
        )
        mane_bg = (
            _part("M-32 -214 Q-86 -178 -78 -98 Q-54 -118 -34 -112 Z", mane, (-92, -220, -28, -92))
            + _part("M32 -214 Q86 -178 78 -98 Q54 -118 34 -112 Z", mane, (28, -220, 92, -92))
            + f'<path d="M-42 -194 Q-68 -160 -64 -114 M42 -194 Q68 -160 64 -114" fill="none" stroke="{mane_hi}" stroke-width="3.2" opacity="0.72"/>'
        )
        saddle_edge = (
            f'<path d="M-74 -102 Q0 -144 74 -102 L82 -68 Q0 -88 -82 -68 Z" fill="{CRIMSON}" stroke="{INK}" stroke-width="5"/>'
            f'<path d="M-68 -98 Q0 -136 68 -98" fill="none" stroke="{GOLD}" stroke-width="7.5"/>'
        )
        chest = _part(_blob([(-82, -46), (-64, -118), (0, -134), (64, -118), (82, -46), (68, 72), (0, 96), (-68, 72)]), col, (-90, -142, 90, 104))
        neck = _part(_blob([(-36, -108), (-28, -216), (0, -234), (28, -216), (36, -108)]), col, (-44, -240, 44, -100))
        ears = (
            _part("M-28 -222 L-46 -272 L-10 -234 Z", col, (-52, -278, -6, -218), ol=4.4)
            + _part("M28 -222 L46 -272 L10 -234 Z", col, (6, -278, 52, -218), ol=4.4)
            + f'<path d="M-28 -228 L-38 -258 L-18 -236 Z M28 -228 L38 -258 L18 -236 Z" fill="#e6b0a0" stroke="none" opacity="0.76"/>'
        )
        plume = _part("M-18 -230 Q0 -286 18 -230 Q0 -248 -18 -230 Z", CRIMSON, (-24, -292, 24, -224), ol=4.2)
        head = _part(_blob([(-34, -218), (0, -238), (34, -218), (24, -136), (0, -118), (-24, -136)]), col, (-42, -244, 42, -112))
        eyes = _eye(-20, -190, 7.2, iris="#3a2214", fierce=0.88, brow_tilt=0.6) + _eye(20, -190, 7.2, iris="#3a2214", fierce=0.88, brow_tilt=-0.6)
        hy = 18.0 + 78.0 * strike - 46.0 * coil
        l_arm = _part(_tube([(-58, -32), (-98, 12), (-106, hy)], [24, 17, 13]), col, (-145, -45, -40, 180))
        r_arm = _part(_tube([(58, -32), (98, 12), (106, hy - 18)], [24, 17, 13]), col, (40, -45, 145, 180))
        hooves = _hoof(-106, hy + 14, 16, hoof_c, 16, 26) + _hoof(106, hy - 4, -16, hoof_c, 16, 26)
        rider_svg = _render_mounted_rider(rider_key, 0.0, -124.0, coil, strike, impact, view)
        fx = _claw_smear_arcs(-96, hy, 95, 132, 228, impact, count=2, outer_col=AMBER, mid_col=BUTTER)
        fx += _claw_smear_arcs(96, hy - 14, 95, -48, 48, impact, count=2, outer_col=AMBER, mid_col=BUTTER)
        fx += _warm_impact_sparks(-112, hy + 10, impact * 0.92, scale=0.84, count=6)
        fx += _warm_impact_sparks(112, hy - 8, impact * 0.92, scale=0.84, count=6)
        fx += _ground_dust_burst(0, 196, max(impact * 0.85, settle * 0.90), scale=0.64, dir_sign=1.0)
        return f'{gsh}<g transform="translate(0 {dy:.1f}) scale({persp:.3f})">{hind_legs}{rider_svg}{saddle_edge}{mane_bg}{chest}{neck}{ears}{plume}{head}{eyes}{l_arm}{r_arm}{hooves}</g>{fx}'

    # SIDE & THREE-QUARTER VIEWS: high-speed rearing stallion charge with hoof-strike sparks & Surya solar bow-lance!
    sx_view = 0.88 if view == "three_quarter" else 1.0
    rear = _bell_pulse(phase, 0.42, 0.36)
    dx = -28.0 * coil + 42.0 * strike
    dy = 12.0 * coil - 10.0 * strike + 14.0 * settle
    pitch = -28.0 * rear - 10.0 * strike + 5.0 * settle
    gsh = _ground_shadow(-82 + dx * 0.4, 204, 196, 22, lift=0.34 * rear)

    fh_d = _tube([(-92, 18), (-126, 98), (-104, 176)], [28, 17, 12])
    nh_d = _tube([(-132, 14), (-168, 98), (-142, 176)], [32, 18, 13])
    hind_far = _part(fh_d, dk, (-180, 0, -60, 200)) + _hoof(-104, 194, 0, hoof_c, 15, 24)
    hind_near = _part(nh_d, col, (-200, 0, -90, 200)) + _hoof(-142, 194, 0, hoof_c, 16, 25)

    ff_tip = (190 + 54 * strike, -14 + 54 * strike - 42 * rear)
    nf_tip = (218 + 64 * strike, -44 + 66 * strike - 48 * rear)
    ff_d = _tube([(86, -18), (146, 18 - 36 * rear), ff_tip], [24, 15, 11])
    nf_d = _tube([(104, -12), (172, 12 - 42 * rear), nf_tip], [26, 16, 12])

    far_arm = _part(ff_d, dk, (50, -140, 300, 120)) + _hoof(ff_tip[0], ff_tip[1] + 12, 34, hoof_c, 14, 24)
    tail = _part("M-136 -26 Q-224 -84 -276 -36 Q-226 -42 -184 -16 Q-252 -8 -278 46 Q-212 18 -144 4 Z", mane, (-286, -92, -130, 54))
    torso = _blob([(-144, -22), (-132, -74), (-52, -82), (48, -76), (126, -68), (138, -6), (118, 52), (42, 64), (-78, 56), (-138, 32)])
    neck = _blob([(74, -66), (126, -126), (146, -208), (208, -190), (194, -104), (132, -12)])
    head = _blob([(142, -210), (180, -246), (232, -216), (280, -162), (284, -126), (258, -114), (220, -136), (168, -168)])
    upper, _ = _sheet([torso, neck, head, nf_d], col, (-180, -255, 310, 120), shade=0.22, light=0.36)
    near_arm_h = _hoof(nf_tip[0], nf_tip[1] + 12, 42, hoof_c, 15, 25)
    mane_s = _part("M146 -210 Q86 -184 62 -106 Q102 -130 124 -116 Q116 -74 136 -38 Q146 -108 168 -148 Z", mane, (54, -218, 176, -30))
    plume = _part("M180 -234 Q162 -286 188 -304 Q206 -276 202 -240 Z", CRIMSON, (156, -310, 210, -230), ol=4.2)
    bridle = f'<path d="M168 -206 Q204 -194 236 -202 M212 -206 Q234 -168 262 -138" fill="none" stroke="{GOLD}" stroke-width="6.5"/>'
    saddle = _caparison(-56, -78, 58, 18, CRIMSON, swing=22.0 * strike)
    eye_s = _eye(216, -186, 8.0, iris="#3a2214", fierce=0.88, brow_tilt=-0.5)
    # Rider nested cleanly inside the rearing upper-body group so Surya locks onto the saddle!
    rider_svg = _render_mounted_rider(rider_key, -4.0, -76.0, coil, strike, impact, view)

    fx = _speed_lines(-40, -56, impact * 0.85, front=False, col=GOLD_HI)
    fx += _claw_smear_arcs(214, -78, 142, -52, 48, impact, count=2, outer_col=FLAME, mid_col=GOLD_HI)
    fx += _warm_impact_sparks(252 + 38 * strike, -112, impact, scale=0.98, count=8)
    fx += _ground_dust_burst(-126, 198, max(impact * 0.88, settle * 0.94), scale=0.64, dir_sign=-1.0)
    return (
        f"{gsh}"
        f'<g transform="scale({sx_view:.3f} 1) translate({dx:.1f} {dy:.1f})">'
        f"{hind_far}"
        f'<g transform="rotate({pitch:.1f} -118 16)">'
        f"{far_arm}{tail}{upper}{near_arm_h}{mane_s}{plume}{bridle}{saddle}{rider_svg}{eye_s}</g>"
        f"{hind_near}</g>{fx}"
    )


# ---------------------------------------------------------------------------
# 11. MAKARA (VARUNA'S AQUATIC MOUNT) — jaw_chomp_breach, wave_crest_lunge
# ---------------------------------------------------------------------------
def _render_makara(
    attack: str,
    phase: float,
    view: str,
    facing: int,
    anime_fx: bool = False,
    rider: Optional[str] = "auto",
) -> str:
    body_svg = _render_makara_core(attack, phase, view, facing, rider=rider)
    if not anime_fx:
        return body_svg
    bg_afx, fg_afx = _vahana_local_anime_fx("makara", attack, phase, view, facing, include_radial=True)
    return f"{bg_afx}{body_svg}{fg_afx}"


def _render_makara_core(
    attack: str,
    phase: float,
    view: str,
    facing: int,
    rider: Optional[str] = "auto",
) -> str:
    coil, strike, impact, _ = _phase_envelopes(phase)
    settle = _landing_settle(phase)
    rider_key = _resolve_rider("makara", rider)
    c1 = "#308260"
    c2 = "#ecd690"
    gd = "#eba624"
    dk = _mix(c1, INK_SHADOW, 0.32)

    if view == "front":
        persp = 0.88 + 0.20 * strike
        dy = 56.0 * coil - 48.0 * strike + 16.0 * settle
        jaw_o = 0.92 * _bell_pulse(phase, 0.42, 0.30)
        tail_peek = (
            _part("M48 -144 C102 -214 156 -252 132 -294 C98 -264 68 -222 34 -168 Z", gd, (26, -300, 162, -138), ol=4.8)
            + _part("M16 -160 C38 -232 82 -276 48 -304 C20 -272 8 -226 -4 -168 Z", "#f4c048", (-10, -310, 88, -154), ol=4.4)
        )
        torso_d = _blob([(-144, -46), (-118, -148), (0, -184), (118, -148), (144, -46), (126, 78), (0, 108), (-126, 78)])
        lf_d = _tube([(-112, -8), (-166, 52), (-184, 114)], [34, 24, 18])
        rf_d = _tube([(112, -8), (166, 52), (184, 114)], [34, 24, 18])
        torso_back, tcid = _sheet([torso_d, lf_d, rf_d], dk, (-204, -194, 204, 134), shade=0.22, light=0.24)
        scales_back = (
            f'<g clip-path="url(#{tcid})">'
            + "".join(
                f'<path d="M{-112 + i * 38} {-132 + r * 34} q18 14 36 0" fill="none" stroke="{c2}" stroke-width="3.2" opacity="0.52"/>'
                for i in range(6) for r in range(3)
            )
            + "</g>"
        )
        web_claws = "".join(
            f'<path d="M{sg * 176:.0f} 108 l{sg * 20:.0f} -4 M{sg * 180:.0f} 116 l{sg * 20:.0f} 8 M{sg * 170:.0f} 122 l{sg * 14:.0f} 14" '
            f'stroke="{IVORY}" stroke-width="5.2" stroke-linecap="round"/>'
            for sg in (-1, 1)
        )
        head = _part(_blob([(-118, -68), (-82, -142), (0, -158), (82, -142), (118, -68), (94, 8), (-94, 8)]), c1, (-126, -166, 126, 16))
        snout = _part(_tube([(0, -118), (0, -182), (24 * facing, -234), (0, -254)], [30, 22, 16, 10]), c1, (-50, -266, 50, -108))
        fins = (
            _part("M-112 -98 Q-192 -142 -184 -48 Q-144 -56 -112 -64 Z", gd, (-198, -148, -106, -40), ol=5.0)
            + _part("M112 -98 Q192 -142 184 -48 Q144 -56 112 -64 Z", gd, (106, -148, 198, -40), ol=5.0)
        )
        j_drop = 86.0 * jaw_o
        maw = (
            f'<path d="M-92 -12 Q0 -24 92 -12 Q102 {36 + j_drop * 0.6:.1f} 82 {66 + j_drop:.1f} '
            f'Q0 {96 + j_drop:.1f} -82 {66 + j_drop:.1f} Q-102 {36 + j_drop * 0.6:.1f} -92 -12 Z" '
            f'fill="{MAW_DARK}" stroke="{INK}" stroke-width="6"/>'
            + "".join(f'<path d="M{-68 + i * 26} -12 l8 22 l8 -22" fill="{IVORY}" stroke="{INK}" stroke-width="3"/>' for i in range(6))
            + "".join(f'<path d="M{-56 + i * 26} {66 + j_drop:.1f} l8 -22 l8 22" fill="{IVORY}" stroke="{INK}" stroke-width="3"/>' for i in range(5))
        )
        eyes = _eye(-58, -86, 10.5, iris="#d8c030", fierce=0.92, slit=True, brow_tilt=0.7) + _eye(58, -86, 10.5, iris="#d8c030", fierce=0.92, slit=True, brow_tilt=-0.7)
        rider_svg = _render_mounted_rider(rider_key, 0.0, -168.0, coil, strike, impact, view)
        water = _jade_wave_crest(0, 146, max(impact, 0.35), scale=1.06, front=True)
        fx = _impact_burst(0, 28, 105, impact, outer=JADE_WAVE, inner=JADE_FOAM)
        return f'<g transform="translate(0 {dy:.1f}) scale({persp:.3f})">{tail_peek}{torso_back}{scales_back}{web_claws}{rider_svg}{fins}{maw}{head}{snout}{eyes}</g>{water}{fx}'

    # SIDE & THREE-QUARTER BREACH: surging warm-jade/ivory wave-crest lunge with Varuna casting coiled Nagapasha!
    sx_view = 0.88 if view == "three_quarter" else 1.0
    dx = -34.0 * coil + 44.0 * strike
    dy = 56.0 * coil - 50.0 * strike + 18.0 * settle
    pitch = 14.0 * coil - 22.0 * strike + 6.0 * settle
    jaw_deg = 36.0 * _bell_pulse(phase, 0.44, 0.28) + 8.0 * strike

    tail_d = _tube([(-118, 42), (-196, 54), (-262, 12), (-290, -52), (-262, -112), (-220, -124)], [52, 40, 30, 22, 16, 10])
    fin_tail = (
        _part("M-282 -96 C-338 -134 -348 -196 -306 -216 C-282 -182 -276 -148 -254 -116 Z", gd, (-354, -222, -248, -90))
        + _part("M-244 -132 C-250 -192 -200 -224 -170 -202 C-194 -166 -198 -138 -202 -114 Z", "#f4c048", (-256, -230, -164, -108))
    )
    dorsal = "".join(
        _part(f"M{-114 + i * 44} -58 Q{-106 + i * 44} {-116 - 10 * math.sin(i)} {-128 + i * 44} {-138 - 10 * math.sin(i)} Q{-82 + i * 44} {-108} {-70 + i * 44} -58 Z", gd, (-140 + i * 44, -152, -60 + i * 44, -48), ol=4.8)
        for i in range(5)
    )
    f_leg = _tube([(104, 34), (144, 88), (186, 114)], [30, 20, 14])
    h_leg = _tube([(-62, 42), (-92, 96), (-64, 126)], [28, 19, 13])
    body_d = _blob([(-158, 36), (-122, -36), (-46, -64), (58, -66), (146, -54), (176, 4), (142, 68), (44, 86), (-74, 78), (-142, 58)])
    body, bcid = _sheet([body_d, tail_d, f_leg, h_leg], c1, (-310, -140, 220, 145), shade=0.22, light=0.36)
    belly = f'<g clip-path="url(#{bcid})"><path d="M-112 48 Q20 78 144 46 L140 88 H-120 Z" fill="{c2}" opacity="0.92" stroke="none"/></g>'
    claws_m = (
        f'<path d="M186 112 l18 -4 M186 116 l18 8 M182 120 l12 14" stroke="{IVORY}" stroke-width="5.2" stroke-linecap="round"/>'
    )

    head_u_d = _blob([(132, -62), (196, -98), (278, -100), (344, -70), (358, -32), (356, -4), (242, -2), (142, -8)])
    snout_d = _tube([(318, -64), (374, -92), (414, -138), (408, -188), (378, -208)], [36, 26, 20, 14, 9])
    head_u, _ = _sheet([head_u_d, snout_d], c1, (124, -220, 430, 8), shade=0.22, light=0.38)
    crest = _part("M188 -94 Q162 -162 214 -176 Q220 -132 248 -100 Z", gd, (156, -182, 254, -90))
    jaw_l, _ = _sheet([_blob([(174, 6), (232, 46), (318, 42), (362, 10), (362, -6), (254, 6)])], _mix(c1, CREAM, 0.12), (168, -12, 370, 56), shade=0.20, light=0.28)
    upper_teeth = "".join(f'<path d="M{204 + 26 * i} -2 l8 20 l8 -20" fill="{IVORY}" stroke="{INK}" stroke-width="2.8"/>' for i in range(6))
    lower_teeth = "".join(f'<path d="M{212 + 25 * i} 24 l7 -20 l7 20" fill="{IVORY}" stroke="{INK}" stroke-width="2.8"/>' for i in range(5))
    jx, jy = _rot_pt(352, 8, 180, 0, jaw_deg)
    maw_in = f'<path d="M176 -4 L354 -4 Q{(354 + jx) * 0.5 - 20:.1f} {(-4 + jy) * 0.5:.1f} {jx:.1f} {jy:.1f} L180 18 Z" fill="{MAW_DARK}" stroke="{INK}" stroke-width="5"/>'
    lower_jaw = f'<g transform="rotate({jaw_deg:.1f} 180 0)">{jaw_l}{lower_teeth}</g>'
    tusk = f'<path d="M298 -6 Q272 34 300 66 Q304 38 318 16 Z" fill="{IVORY}" stroke="{INK}" stroke-width="4.8"/>'
    eye_s = _eye(266, -54, 10.2, iris="#d8c030", fierce=0.92, slit=True, brow_tilt=-0.6)
    saddle = _caparison(-56, -68, 72, 12, "#244c8e", swing=16.0 * strike)
    rider_svg = _render_mounted_rider(rider_key, 4.0, -68.0, coil, strike, impact, view)

    wave_bg = _jade_wave_crest(20, 168, max(impact, 0.35), scale=1.08, front=False)
    splash = ""
    if impact > 0.08:
        for k in range(8):
            a = math.radians(-155 + k * 22)
            dist = 52.0 + impact * 125.0 + (k % 2) * 24.0
            sx_sp, sy_sp = 265 + dist * math.cos(a), 72 + dist * math.sin(a)
            splash += (
                f'<ellipse cx="{sx_sp:.1f}" cy="{sy_sp:.1f}" rx="12" ry="7.5" fill="{JADE_FOAM}" stroke="{JADE_WAVE}" stroke-width="2.6" '
                f'transform="rotate({math.degrees(a):.0f} {sx_sp:.1f} {sy_sp:.1f})" opacity="{impact:.2f}"/>'
            )
    fx = _claw_smear_arcs(275, -18, 128, -36, 48, impact * 0.90, count=2, outer_col=JADE_WAVE, mid_col=JADE_FOAM) + splash

    return (
        f'<g transform="scale({sx_view:.3f} 1) translate({dx:.1f} {dy:.1f}) rotate({pitch:.1f} 0 20)">'
        f"{fin_tail}{dorsal}{body}{belly}{claws_m}{saddle}{maw_in}{upper_teeth}{lower_jaw}{head_u}{tusk}{crest}{eye_s}{rider_svg}</g>{wave_bg}{fx}"
    )


# ---------------------------------------------------------------------------
# 12. MUSHIKA (GANESHA'S DIVINE MOUSE) — dart_bite
# ---------------------------------------------------------------------------
def _render_mushika(attack: str, phase: float, view: str, facing: int, anime_fx: bool = False, rider: Optional[str] = "auto") -> str:
    body_svg = _render_mushika_core(attack, phase, view, facing)
    if not anime_fx:
        return body_svg
    bg_afx, fg_afx = _vahana_local_anime_fx('mushika', attack, phase, view, facing, include_radial=True)
    return f'{bg_afx}{body_svg}{fg_afx}'


def _render_mushika_core(attack: str, phase: float, view: str, facing: int) -> str:
    coil, strike, impact, _ = _phase_envelopes(phase)
    coat = "#9e969e"
    dk = _mix(coat, INK_SHADOW, 0.30)
    pink = "#e6b0bc"

    if view == "front":
        persp = 0.86 + 0.28 * strike - 0.08 * coil
        dy = 36.0 * coil - 24.0 * strike
        gsh = _ground_shadow(0, 178, 145, 20, lift=0.45 * strike)
        tail_peek = (
            f'<path d="M78 96 C142 86 178 24 152 -24" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
            f'<path d="M78 96 C142 86 178 24 152 -24" fill="none" stroke="{pink}" stroke-width="8.5" stroke-linecap="round"/>'
        )
        hind_feet = (
            f'<ellipse cx="-74" cy="146" rx="28" ry="14" fill="{pink}" stroke="{INK}" stroke-width="4.6"/>'
            f'<ellipse cx="74" cy="146" rx="28" ry="14" fill="{pink}" stroke="{INK}" stroke-width="4.6"/>'
            f'<path d="M-86 144 l-6 10 M-74 146 v12 M-62 144 l6 10 M62 144 l-6 10 M74 146 v12 M86 144 l6 10" stroke="{INK}" stroke-width="3.0" stroke-linecap="round"/>'
        )
        ears = (
            _part("M-52 -86 C-118 -148 -164 -82 -128 -26 C-102 8 -62 -10 -46 -46 Z", coat, (-168, -154, -40, 14))
            + _part("M52 -86 C118 -148 164 -82 128 -26 C102 8 62 -10 46 -46 Z", coat, (40, -154, 168, 14))
            + f'<ellipse cx="-96" cy="-68" rx="28" ry="34" fill="{pink}" stroke="none" opacity="0.78"/>'
            + f'<ellipse cx="96" cy="-68" rx="28" ry="34" fill="{pink}" stroke="none" opacity="0.78"/>'
        )
        body = _part(_blob([(-96, 12), (-78, -68), (0, -96), (78, -68), (96, 12), (84, 118), (0, 144), (-84, 118)]), coat, (-104, -104, 104, 152))
        forepaws = (
            f'<ellipse cx="-42" cy="94" rx="20" ry="13" fill="{pink}" stroke="{INK}" stroke-width="4.2"/>'
            f'<ellipse cx="42" cy="94" rx="20" ry="13" fill="{pink}" stroke="{INK}" stroke-width="4.2"/>'
            f'<path d="M-50 96 l-4 10 M-42 98 v10 M-34 96 l4 10 M34 96 l-4 10 M42 98 v10 M50 96 l4 10" stroke="{INK}" stroke-width="2.8" stroke-linecap="round"/>'
        )
        head = _part(_blob([(-68, -62), (0, -102), (68, -62), (56, 22), (0, 56), (-56, 22)]), coat, (-76, -108, 76, 62))
        nose = f'<ellipse cx="0" cy="24" rx="14" ry="10" fill="{pink}" stroke="{INK}" stroke-width="4.2"/>'
        incisors = f'<path d="M-12 42 L-6 74 L0 44 L6 74 L12 42 Z" fill="{IVORY}" stroke="{INK}" stroke-width="3.6"/>'
        whiskers = (
            f'<path d="M-38 14 L-96 2 M-40 24 L-98 24 M-36 34 L-90 46 '
            f'M38 14 L96 2 M40 24 L98 24 M36 34 L90 46" '
            f'stroke="{INK}" stroke-width="3.0" stroke-linecap="round" opacity="0.72"/>'
        )
        eyes = _eye(-28, -28, 8.4, iris="#3a2214", fierce=0.84, brow_tilt=0.6) + _eye(28, -28, 8.4, iris="#3a2214", fierce=0.84, brow_tilt=-0.6)
        fx = _speed_lines(0, 0, impact * 0.92, front=True) + _impact_burst(0, 58, 88, impact, outer=AMBER, inner=GOLD_HI)
        return f'{gsh}<g transform="translate(0 {dy:.1f}) scale({persp:.3f})">{tail_peek}{hind_feet}{ears}{body}{forepaws}{head}{nose}{incisors}{whiskers}{eyes}</g>{fx}'

    sx_view = 0.88 if view == "three_quarter" else 1.0
    dx = -68.0 * coil + 82.0 * strike
    dy = 28.0 * coil - 32.0 * strike
    pitch = 10.0 * coil - 8.0 * strike
    gsh = _ground_shadow(dx * 0.4, 186, 175, 18, lift=0.58 * strike)

    tail = (
        f'<path d="M-136 42 C-222 24 -274 -34 -338 -8" fill="none" stroke="{INK}" stroke-width="17" stroke-linecap="round"/>'
        f'<path d="M-136 42 C-222 24 -274 -34 -338 -8" fill="none" stroke="{pink}" stroke-width="10" stroke-linecap="round"/>'
    )
    body = _part(_blob([(-144, 34), (-128, -46), (-42, -88), (58, -74), (124, -18), (118, 66), (48, 92), (-68, 92), (-132, 74)]), coat, (-152, -96, 134, 100))
    saddle = _caparison(-56, -82, 48, 12, CRIMSON, swing=20.0 * strike)
    ear_far = _part("M98 -78 C96 -142 152 -148 164 -92 C156 -64 122 -58 98 -78 Z", dk, (92, -152, 170, -54))
    head = _part(_blob([(88, -56), (144, -84), (222, -48), (264, 4), (242, 34), (168, 42), (102, 26)]), coat, (82, -90, 272, 48))
    ear_near = (
        _part("M64 -68 C48 -144 114 -156 134 -96 C126 -60 88 -46 64 -68 Z", coat, (42, -162, 140, -44))
        + f'<ellipse cx="94" cy="-98" rx="22" ry="28" fill="{pink}" stroke="none" opacity="0.78"/>'
    )
    nose = f'<circle cx="262" cy="4" r="11" fill="{pink}" stroke="{INK}" stroke-width="4.2"/>'
    incisors = f'<path d="M222 28 L244 62 L236 22 Z" fill="{IVORY}" stroke="{INK}" stroke-width="3.6"/>'
    paws = (
        f'<path d="M-86 78 Q-128 118 -148 148 M92 66 Q142 94 176 82" fill="none" stroke="{INK}" stroke-width="20" stroke-linecap="round"/>'
        f'<path d="M-86 78 Q-128 118 -148 148 M92 66 Q142 94 176 82" fill="none" stroke="{pink}" stroke-width="11" stroke-linecap="round"/>'
    )
    eye_s = _eye(174, -36, 8.4, iris="#3a2214", fierce=0.86, brow_tilt=-0.5)
    whiskers = f'<path d="M236 16 L282 2 M234 24 L280 24 M230 32 L272 44" stroke="{INK}" stroke-width="3.0" stroke-linecap="round" opacity="0.68"/>'

    fx = _speed_lines(-55, -10, impact * 0.92, front=False)
    fx += _impact_burst(292, 26, 76, impact, outer=AMBER, inner=GOLD_HI)
    fx += _dust_cloud(-120, 178, impact * 0.80, scale=0.60)
    return (
        f"{gsh}"
        f'<g transform="scale({sx_view:.3f} 1) translate({dx:.1f} {dy:.1f}) rotate({pitch:.1f} 0 10)">'
        f"{tail}{ear_far}{body}{saddle}{paws}{head}{ear_near}{nose}{incisors}{eye_s}{whiskers}</g>{fx}"
    )


# ---------------------------------------------------------------------------
# 12B. MESHA (AGNI'S SACRED RAM) — flame_horn_charge, ember_ram_smash
# ---------------------------------------------------------------------------
def _render_mesha(
    attack: str,
    phase: float,
    view: str,
    facing: int,
    anime_fx: bool = False,
    rider: Optional[str] = "auto",
) -> str:
    body_svg = _render_mesha_core(attack, phase, view, facing, rider=rider)
    if not anime_fx:
        return body_svg
    bg_afx, fg_afx = _vahana_local_anime_fx("mesha", attack, phase, view, facing, include_radial=True)
    return f"{bg_afx}{body_svg}{fg_afx}"


def _render_mesha_core(
    attack: str,
    phase: float,
    view: str,
    facing: int,
    rider: Optional[str] = "auto",
) -> str:
    coil, strike, impact, _ = _phase_envelopes(phase)
    settle = _landing_settle(phase)
    rider_key = _resolve_rider("mesha", rider)
    wool = RAM_WOOL
    dk = RAM_SHADE
    horn_c = "#b87e34"
    horn_dk = "#744818"
    hoof_c = "#422c24"

    if view == "front":
        persp = 0.88 + 0.22 * strike - 0.08 * coil
        dy = 22.0 * coil - 14.0 * strike + 14.0 * settle
        gsh = _ground_shadow(0, 202, 195, 24, lift=0.22 * strike)
        chest = _part(_blob([(-98, -28), (-82, -108), (0, -126), (82, -108), (98, -28), (82, 74), (0, 96), (-82, 74)]), wool, (-108, -134, 108, 104))
        l_leg = _part(_tube([(-62, 54), (-82, 128), (-78, 186)], [28, 18, 14]), dk, (-110, 44, -44, 198))
        r_leg = _part(_tube([(62, 54), (82, 128), (78, 186)], [28, 18, 14]), dk, (44, 44, 110, 198))
        hooves = _hoof(-78, 196, 0, hoof_c, 15, 24) + _hoof(78, 196, 0, hoof_c, 15, 24)
        # Massive curling ridged spiral horns framing both sides of the ram head!
        spiral_horns = (
            f'<path d="M-24 -116 C-88 -164 -162 -118 -148 -42 C-138 12 -86 14 -72 -26 C-64 -48 -84 -68 -104 -54" '
            f'fill="none" stroke="{INK}" stroke-width="30" stroke-linecap="round"/>'
            f'<path d="M-24 -116 C-88 -164 -162 -118 -148 -42 C-138 12 -86 14 -72 -26 C-64 -48 -84 -68 -104 -54" '
            f'fill="none" stroke="{horn_c}" stroke-width="20" stroke-linecap="round"/>'
            f'<path d="M24 -116 C88 -164 162 -118 148 -42 C138 12 86 14 72 -26 C64 -48 84 -68 104 -54" '
            f'fill="none" stroke="{INK}" stroke-width="30" stroke-linecap="round"/>'
            f'<path d="M24 -116 C88 -164 162 -118 148 -42 C138 12 86 14 72 -26 C64 -48 84 -68 104 -54" '
            f'fill="none" stroke="{horn_c}" stroke-width="20" stroke-linecap="round"/>'
            f'<path d="M-92 -128 L-84 -104 M-136 -86 L-114 -80 M92 -128 L84 -104 M136 -86 L114 -80" '
            f'stroke="{horn_dk}" stroke-width="4.2" stroke-linecap="round"/>'
        )
        head = _part(_blob([(-54, -92), (0, -124), (54, -92), (44, -8), (0, 26), (-44, -8)]), wool, (-62, -132, 62, 34))
        muzzle = f'<ellipse cx="0" cy="4" rx="26" ry="18" fill="#d8b89a" stroke="{INK}" stroke-width="4.2"/><path d="M-10 4 Q0 12 10 4" fill="none" stroke="{INK}" stroke-width="3.2"/>'
        eyes = _eye(-26, -54, 8.2, iris="#df6826", fierce=0.90, brow_tilt=0.7) + _eye(26, -54, 8.2, iris="#df6826", fierce=0.90, brow_tilt=-0.7)
        rider_svg = _render_mounted_rider(rider_key, 0.0, -118.0, coil, strike, impact, view)
        bg_dust = _ground_dust_burst(0, 198, max(impact * 0.82, settle * 0.90), scale=0.60, dir_sign=1.0)
        fx = _flame_wake_trails(0, -18, impact, scale=1.00, front=True)
        fx += _claw_smear_arcs(-132, -52, 82, 132, 224, impact, count=2, outer_col=VERMILION, mid_col=GOLD_HI, phase=phase)
        fx += _claw_smear_arcs(132, -52, 82, -44, 48, impact, count=2, outer_col=VERMILION, mid_col=GOLD_HI, phase=phase)
        fx += _ground_ember_burst(0, 194, max(impact, settle * 0.85), scale=0.92)
        return f'{gsh}{bg_dust}<g transform="translate(0 {dy:.1f}) scale({persp:.3f})">{rider_svg}{chest}{l_leg}{r_leg}{hooves}{spiral_horns}{head}{muzzle}{eyes}</g>{fx}'

    # SIDE & THREE-QUARTER: blazing spiral-horn ramming charge with saffron/vermilion flame wake & ground embers!
    sx_view = 0.88 if view == "three_quarter" else 1.0
    dx = -38.0 * coil + 52.0 * strike
    dy = 16.0 * coil - 14.0 * strike + 16.0 * settle
    pitch = 10.0 * coil + 8.0 * strike + 4.0 * settle
    head_rot = 20.0 * coil + 22.0 * strike
    gsh = _ground_shadow(dx * 0.4, 202, 204, 22, lift=0.22 * strike)

    nf_pos = (118 + 54 * strike, 188 - 34 * strike)
    ff_pos = (58 + 42 * strike, 188 - 22 * strike)
    nh_pos = (-152 - 34 * strike, 188)
    fh_pos = (-92 - 22 * strike, 188)

    fh_d = _tube([(-88, 0), (-112, 92), (fh_pos[0], fh_pos[1] - 24)], [30, 18, 12])
    ff_d = _tube([(58, 0), (74, 88 + (ff_pos[1] - 188) * 0.4), (ff_pos[0], ff_pos[1] - 24)], [26, 16, 12])
    nh_d = _tube([(-142, -4), (-168, 92), (nh_pos[0], nh_pos[1] - 24)], [34, 19, 13])
    nf_d = _tube([(108, -4), (128, 86 + (nf_pos[1] - 188) * 0.4), (nf_pos[0], nf_pos[1] - 24)], [30, 18, 13])

    far_legs, _ = _sheet([fh_d, ff_d], dk, (-220, -20, 220, 204), shade=0.18, light=0.14)
    far_hooves = _hoof(fh_pos[0], fh_pos[1], 0, hoof_c, 14, 26) + _hoof(ff_pos[0], ff_pos[1], 16 * strike, hoof_c, 14, 26)

    # Scalloped fleecy ram torso + tufted tail
    tail = _part("M-182 -14 Q-224 -26 -232 10 Q-204 24 -176 8 Z", wool, (-240, -32, -170, 30), ol=4.8)
    torso = _blob([(-184, -12), (-170, -76), (-106, -98), (-24, -100), (54, -96), (134, -84), (176, -34), (168, 32), (104, 62), (-16, 56), (-130, 56), (-182, 26)])
    fleece_ruff = _blob([(92, -88), (144, -112), (186, -78), (182, -14), (136, 22), (88, -8)])
    body, _ = _sheet([torso, fleece_ruff, nh_d, nf_d], wool, (-210, -120, 210, 204), shade=0.22, light=0.40)
    near_hooves = _hoof(nh_pos[0], nh_pos[1], 0, hoof_c, 15, 28) + _hoof(nf_pos[0], nf_pos[1], 18 * strike, hoof_c, 15, 28)
    saddle = _caparison(-76, -98, 66, 14, AGNI_ROBE, swing=20.0 * strike)

    # Charging ram head with iconic large ridged spiral horns!
    hd_d = _blob([(154, -84), (206, -110), (264, -94), (294, -44), (290, 4), (258, 28), (212, 24), (168, -14)])
    horn_far = (
        f'<path d="M214 -102 C236 -166 296 -162 292 -106 C288 -74 252 -64 238 -86" '
        f'fill="none" stroke="{INK}" stroke-width="24" stroke-linecap="round"/>'
        f'<path d="M214 -102 C236 -166 296 -162 292 -106 C288 -74 252 -64 238 -86" '
        f'fill="none" stroke="{horn_dk}" stroke-width="15" stroke-linecap="round"/>'
    )
    horn_near = (
        f'<path d="M196 -98 C162 -176 254 -198 286 -136 C306 -94 268 -48 228 -64 C202 -74 206 -108 232 -108" '
        f'fill="none" stroke="{INK}" stroke-width="28" stroke-linecap="round"/>'
        f'<path d="M196 -98 C162 -176 254 -198 286 -136 C306 -94 268 -48 228 -64 C202 -74 206 -108 232 -108" '
        f'fill="none" stroke="{horn_c}" stroke-width="18" stroke-linecap="round"/>'
        f'<path d="M210 -158 L216 -138 M254 -162 L248 -142 M278 -124 L260 -118" stroke="{horn_dk}" stroke-width="4.0" stroke-linecap="round"/>'
    )
    muzzle = f'<ellipse cx="282" cy="-6" rx="18" ry="13" fill="#d8b89a" stroke="{INK}" stroke-width="4.4"/><circle cx="284" cy="-8" r="3.4" fill="{INK}"/>'
    hd_grp = (
        f'<g transform="rotate({head_rot:.1f} 178 -42)">'
        f'{horn_far}{_part(hd_d, wool, (148, -118, 302, 36))}{horn_near}{muzzle}{_eye(244, -46, 8.8, iris="#df6826", fierce=0.90, brow_tilt=-0.6)}</g>'
    )
    rider_svg = _render_mounted_rider(rider_key, -8.0, -96.0, coil, strike, impact, view)

    bg_flame = _flame_wake_trails(-48, -46, impact, scale=1.12, front=False)
    bg_dust = _ground_dust_burst(-156, 198, max(impact * 0.86, settle * 0.92), scale=0.62, dir_sign=-1.0)
    fx = _claw_smear_arcs(272, -68, 120, -52, 42, impact, count=2, outer_col=VERMILION, mid_col=GOLD_HI, phase=phase)
    fx += _warm_impact_sparks(346, -68, impact, scale=0.96, count=8)
    fx += _ground_ember_burst(-42, 194, max(impact, settle * 0.88), scale=0.96)
    return (
        f"{gsh}{bg_dust}{bg_flame}"
        f'<g transform="scale({sx_view:.3f} 1) translate({dx:.1f} {dy:.1f}) rotate({pitch:.1f} 0 -16)">'
        f"{far_legs}{far_hooves}{tail}{body}{near_hooves}{saddle}{hd_grp}{rider_svg}</g>{fx}"
    )


# ---------------------------------------------------------------------------
# 12C. MAHISHA (YAMA'S SACRED WATER BUFFALO) — buffalo_gore_charge, danda_quake_charge
# ---------------------------------------------------------------------------
def _render_mahisha(
    attack: str,
    phase: float,
    view: str,
    facing: int,
    anime_fx: bool = False,
    rider: Optional[str] = "auto",
) -> str:
    body_svg = _render_mahisha_core(attack, phase, view, facing, rider=rider)
    if not anime_fx:
        return body_svg
    bg_afx, fg_afx = _vahana_local_anime_fx("mahisha", attack, phase, view, facing, include_radial=True)
    return f"{bg_afx}{body_svg}{fg_afx}"


def _render_mahisha_core(
    attack: str,
    phase: float,
    view: str,
    facing: int,
    rider: Optional[str] = "auto",
) -> str:
    coil, strike, impact, _ = _phase_envelopes(phase)
    settle = _landing_settle(phase)
    rider_key = _resolve_rider("mahisha", rider)
    hide = BUFFALO_HIDE
    dk = _mix(hide, INK_SHADOW, 0.34)
    horn_c = "#584a54"
    hoof_c = "#281e2c"

    if view == "front":
        persp = 0.88 + 0.22 * strike - 0.08 * coil
        dy = 22.0 * coil - 12.0 * strike + 16.0 * settle
        gsh = _ground_shadow(0, 204, 224, 26, lift=0.14 * strike)
        shoulders = _part(_blob([(-124, -22), (-106, -124), (0, -148), (106, -124), (124, -22), (104, 86), (0, 108), (-104, 86)]), hide, (-134, -156, 134, 116))
        l_leg = _part(_tube([(-74, 58), (-94, 130), (-88, 186)], [34, 22, 16]), dk, (-124, 48, -50, 200))
        r_leg = _part(_tube([(74, 58), (94, 130), (88, 186)], [34, 22, 16]), dk, (50, 48, 124, 200))
        hooves = _hoof(-88, 196, 0, hoof_c, 18, 28) + _hoof(88, 196, 0, hoof_c, 18, 28)
        bells = _temple_bell(-52, 74, 0.86, -18 * strike) + _temple_bell(52, 74, 0.86, 18 * strike)
        # Wide sweeping ribbed crescent water-buffalo horns!
        horns = (
            f'<path d="M-42 -84 C-138 -96 -212 -148 -196 -214 C-166 -156 -116 -124 -44 -112 Z" fill="{horn_c}" stroke="{INK}" stroke-width="6.2" stroke-linejoin="round"/>'
            f'<path d="M42 -84 C138 -96 212 -148 196 -214 C166 -156 116 -124 44 -112 Z" fill="{horn_c}" stroke="{INK}" stroke-width="6.2" stroke-linejoin="round"/>'
            f'<path d="M-86 -108 L-82 -88 M-126 -126 L-116 -108 M86 -108 L82 -88 M126 -126 L116 -108" stroke="{BUFFALO_HI}" stroke-width="3.6" stroke-linecap="round"/>'
        )
        head = _part(_blob([(-68, -94), (0, -124), (68, -94), (54, 12), (0, 42), (-54, 12)]), hide, (-78, -132, 78, 50))
        snout = (
            f'<ellipse cx="0" cy="20" rx="38" ry="22" fill="#685864" stroke="{INK}" stroke-width="5.2"/>'
            f'<circle cx="-14" cy="18" r="5.0" fill="{INK_DEEP}"/><circle cx="14" cy="18" r="5.0" fill="{INK_DEEP}"/>'
            f'<circle cx="0" cy="34" r="10" fill="none" stroke="{GOLD}" stroke-width="4.6"/>'
        )
        eyes = _eye(-34, -44, 9.0, iris="#d87a24", fierce=0.92, brow_tilt=0.8) + _eye(34, -44, 9.0, iris="#d87a24", fierce=0.92, brow_tilt=-0.8)
        rider_svg = _render_mounted_rider(rider_key, 0.0, -138.0, coil, strike, impact, view)
        bg_dust = _ground_dust_burst(0, 198, max(impact * 0.92, settle * 0.95), scale=0.62, dir_sign=1.0)
        bg_dust += _shatter_cracks(0, 198, max(impact, settle * 0.88), scale=0.64, thunder=False)
        fx = _claw_smear_arcs(-146, -64, 92, 128, 224, impact, count=2, outer_col=VERMILION, mid_col=AMBER, core_col=BUTTER, phase=phase)
        fx += _claw_smear_arcs(146, -64, 92, -44, 52, impact, count=2, outer_col=VERMILION, mid_col=AMBER, core_col=BUTTER, phase=phase)
        fx += _earth_clod_burst(0, 190, max(impact * 0.88, settle * 0.82), scale=0.62, upward=True)
        return f'{gsh}{bg_dust}<g transform="translate(0 {dy:.1f}) scale({persp:.3f})">{rider_svg}{shoulders}{l_leg}{r_leg}{hooves}{bells}{horns}{head}{snout}{eyes}</g>{fx}'

    # SIDE & THREE-QUARTER: heavy earth-shaking buffalo charge with sweeping horn gore arc & warm-ochre dust eruption!
    sx_view = 0.88 if view == "three_quarter" else 1.0
    dx = -36.0 * coil + 48.0 * strike
    dy = 18.0 * coil - 12.0 * strike + 18.0 * settle
    pitch = 9.0 * coil + 7.0 * strike + 5.0 * settle
    head_rot = 22.0 * coil + 24.0 * strike
    gsh = _ground_shadow(dx * 0.4, 204, 232, 24, lift=0.14 * strike)

    nf_pos = (132 + 56 * strike, 188 - 28 * strike)
    ff_pos = (68 + 42 * strike, 188 - 20 * strike)
    nh_pos = (-168 - 34 * strike, 188)
    fh_pos = (-100 - 24 * strike, 188)

    fh_d = _tube([(-94, -14), (-120, 86), (fh_pos[0], fh_pos[1] - 28)], [38, 22, 15])
    ff_d = _tube([(64, -10), (78, 84 + (ff_pos[1] - 188) * 0.45), (ff_pos[0], ff_pos[1] - 28)], [34, 20, 15])
    nh_d = _tube([(-154, -18), (-184, 86), (nh_pos[0], nh_pos[1] - 28)], [44, 24, 16])
    nf_d = _tube([(122, -14), (138, 84 + (nf_pos[1] - 188) * 0.45), (nf_pos[0], nf_pos[1] - 28)], [38, 22, 16])

    far_legs, _ = _sheet([fh_d, ff_d], dk, (-240, -40, 240, 210), shade=0.18, light=0.12)
    far_hooves = _hoof(fh_pos[0], fh_pos[1], 0, hoof_c, 17, 32) + _hoof(ff_pos[0], ff_pos[1], 16 * strike, hoof_c, 17, 32)

    tail = (
        f'<path d="M-204 -34 Q-266 -10 -250 74" fill="none" stroke="{INK}" stroke-width="17" stroke-linecap="round"/>'
        f'<path d="M-204 -34 Q-266 -10 -250 74" fill="none" stroke="{hide}" stroke-width="10" stroke-linecap="round"/>'
        + _part("M-250 68 Q-270 98 -248 128 Q-228 100 -238 68 Z", hoof_c, (-276, 62, -222, 134))
    )
    torso = _blob([(-210, -20), (-198, -88), (-124, -108), (-18, -108), (64, -138), (136, -126), (196, -84), (210, -18), (194, 48), (118, 72), (-14, 54), (-150, 60), (-206, 28)])
    body, _ = _sheet([torso, nh_d, nf_d], hide, (-240, -160, 250, 210), shade=0.22, light=0.30)
    near_hooves = _hoof(nh_pos[0], nh_pos[1], 0, hoof_c, 18, 34) + _hoof(nf_pos[0], nf_pos[1], 18 * strike, hoof_c, 18, 34)
    saddle = _caparison(-84, -108, 76, 14, YAMA_ROBE, swing=18.0 * strike)
    bells = _temple_bell(164, 26, 0.88, 22 * strike) + _temple_bell(130, 38, 0.80, 18 * strike)

    # Massive buffalo head with sweeping backward-then-forward crescent horns & gold nose-ring!
    hd_d = _blob([(172, -92), (224, -114), (278, -96), (308, -40), (308, 16), (278, 44), (234, 38), (194, 14), (174, -30)])
    horn_far = f'<path d="M236 -104 C202 -176 266 -208 326 -178 C288 -164 264 -138 262 -100 Z" fill="#463a44" stroke="{INK}" stroke-width="5.6"/>'
    horn_near = (
        f'<path d="M204 -102 C146 -178 228 -226 312 -192 C264 -172 246 -140 246 -102 Z" fill="{horn_c}" stroke="{INK}" stroke-width="6.6"/>'
        f'<path d="M196 -156 L216 -148 M234 -184 L244 -166 M274 -192 L274 -174" stroke="{BUFFALO_HI}" stroke-width="3.8" stroke-linecap="round"/>'
    )
    snout = (
        f'<ellipse cx="290" cy="14" rx="24" ry="18" fill="#685864" stroke="{INK}" stroke-width="5"/>'
        f'<circle cx="284" cy="14" r="4.0" fill="{INK_DEEP}"/><circle cx="298" cy="14" r="4.0" fill="{INK_DEEP}"/>'
        f'<circle cx="292" cy="30" r="9.5" fill="none" stroke="{GOLD}" stroke-width="4.4"/>'
    )
    hd_grp = (
        f'<g transform="rotate({head_rot:.1f} 195 -40)">'
        f'{horn_far}{_part(hd_d, hide, (166, -124, 316, 52))}{horn_near}{snout}{_eye(264, -40, 9.6, iris="#d87a24", fierce=0.92, brow_tilt=-0.7)}</g>'
    )
    rider_svg = _render_mounted_rider(rider_key, -10.0, -106.0, coil, strike, impact, view)

    bg_dust = _ground_dust_burst(-152, 198, max(impact * 0.94, settle * 0.96), scale=0.62, dir_sign=-1.0)
    bg_dust += _shatter_cracks(132, 198, max(impact, settle * 0.88), scale=0.92, thunder=False)
    fx = _speed_lines(-35, -30, impact * 0.85, front=False, col=DUST_BASE)
    fx += _claw_smear_arcs(282, -92, 132, -58, 36, impact, count=3, outer_col=VERMILION, mid_col=AMBER, core_col=BUTTER, phase=phase)
    fx += _warm_impact_sparks(386, -92, impact, scale=0.98, count=8)
    fx += _earth_clod_burst(118, 192, max(impact * 0.90, settle * 0.84), scale=0.62, upward=True)
    return (
        f"{gsh}{bg_dust}"
        f'<g transform="scale({sx_view:.3f} 1) translate({dx:.1f} {dy:.1f}) rotate({pitch:.1f} 0 -20)">'
        f"{far_legs}{far_hooves}{tail}{body}{near_hooves}{saddle}{rider_svg}{bells}{hd_grp}</g>{fx}"
    )


# ---------------------------------------------------------------------------
# 12D. ULUKA (LAKSHMI / DEVI'S SACRED OWL) — talon_swoop_dive, lotus_wing_glide
# ---------------------------------------------------------------------------
def _uluka_wing_side(ox: float, oy: float, elev: float, spread: float, far: bool = False) -> str:
    """Broad silent barred owl wing with layered ochre coverts & cream-tipped primaries."""
    c_cov = OWL_UMBER if far else OWL_OCHRE
    c_pri = _mix(OWL_OCHRE, INK_SHADOW, 0.25) if far else OWL_CREAM
    base_ang = 124.0 + elev * 38.0
    out = []
    for i in range(6):
        ang = base_ang + (i - 2.0) * (11.5 * spread)
        length = (242.0 - i * 16.0) * (0.90 + 0.14 * spread)
        out.append(_feather(ox, oy, ang, length, 26.0 - i * 1.4, c_pri if i % 2 == 0 else c_cov))
    for i in range(4):
        ang = base_ang - 6.0 + i * (13.0 * spread)
        out.append(_feather(ox, oy, ang, 148.0 - i * 12.0, 22.0, c_cov))
    return "".join(out)


def _uluka_wing_front(ox: float, oy: float, side_sign: int, elev: float, spread: float) -> str:
    """Symmetrical broad swooping owl wing in front view."""
    out = []
    for i in range(6):
        base = 24.0 + elev * 24.0 - i * (10.5 * spread)
        ang = base if side_sign > 0 else (180.0 - base)
        length = (232.0 - i * 16.0) * (0.88 + 0.16 * spread)
        out.append(_feather(ox, oy, ang, length, 25.0 - i * 1.2, OWL_CREAM if i % 2 == 0 else OWL_OCHRE))
    for i in range(4):
        base = 18.0 + elev * 20.0 - i * (11.0 * spread)
        ang = base if side_sign > 0 else (180.0 - base)
        out.append(_feather(ox, oy, ang, 142.0 - i * 10.0, 21.0, OWL_UMBER))
    return "".join(out)


def _render_uluka(
    attack: str,
    phase: float,
    view: str,
    facing: int,
    anime_fx: bool = False,
    rider: Optional[str] = "auto",
) -> str:
    body_svg = _render_uluka_core(attack, phase, view, facing, rider=rider)
    if not anime_fx:
        return body_svg
    bg_afx, fg_afx = _vahana_local_anime_fx("uluka", attack, phase, view, facing, include_radial=True)
    return f"{bg_afx}{body_svg}{fg_afx}"


def _render_uluka_core(
    attack: str,
    phase: float,
    view: str,
    facing: int,
    rider: Optional[str] = "auto",
) -> str:
    coil, strike, impact, _ = _phase_envelopes(phase)
    settle = _landing_settle(phase)
    rider_key = _resolve_rider("uluka", rider)

    if view == "front":
        persp = 0.88 + 0.22 * strike - 0.08 * coil
        dy = -44.0 * coil + 28.0 * strike - 14.0 * settle
        elev = 0.65 * coil - 0.30 * strike + 0.25 * settle
        spread = 0.86 + 0.26 * strike
        lw = _uluka_wing_front(-56, -34, -1, elev, spread)
        rw = _uluka_wing_front(56, -34, 1, elev, spread)
        torso = _part(_blob([(-68, -28), (-54, -92), (0, -108), (54, -92), (68, -28), (54, 62), (0, 88), (-54, 62)]), OWL_CREAM, (-78, -116, 78, 96))
        belly_bars = "".join(
            f'<path d="M{-38 + (r % 2) * 8} {-18 + r * 22} Q0 {-10 + r * 22} {38 - (r % 2) * 8} {-18 + r * 22}" '
            f'fill="none" stroke="{OWL_OCHRE}" stroke-width="4.2" stroke-linecap="round" opacity="0.72"/>'
            for r in range(4)
        )
        # Iconic tufted owl head + heart-shaped warm-cream facial disc!
        tufts = (
            _part("M-32 -144 L-64 -188 L-14 -154 Z", OWL_UMBER, (-70, -194, -8, -140), ol=4.2)
            + _part("M32 -144 L64 -188 L14 -154 Z", OWL_UMBER, (8, -194, 70, -140), ol=4.2)
        )
        head = _part(_blob([(-62, -106), (-48, -158), (0, -168), (48, -158), (62, -106), (44, -56), (0, -44), (-44, -56)]), OWL_OCHRE, (-70, -176, 70, -38))
        face_disc = (
            f'<path d="M0 -144 C-46 -158 -60 -98 -32 -70 C-16 -54 0 -58 0 -58 C0 -58 16 -54 32 -70 C60 -98 46 -158 0 -144 Z" '
            f'fill="{OWL_CREAM}" stroke="{OWL_UMBER}" stroke-width="3.8"/>'
        )
        beak = _part("M-11 -96 L11 -96 L0 -68 Z", GOLD_HI, (-16, -102, 16, -62), ol=3.6)
        eyes = _eye(-24, -108, 10.2, iris="#e89a2c", fierce=0.82, brow_tilt=0.5) + _eye(24, -108, 10.2, iris="#e89a2c", fierce=0.82, brow_tilt=-0.5)
        ty = 112.0 + 30.0 * strike - 24.0 * coil
        talons = (
            f'<path d="M-28 66 L-56 {ty:.1f} M-56 {ty:.1f} l-22 26 M-56 {ty:.1f} l2 30 M-56 {ty:.1f} l22 22" fill="none" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>'
            f'<path d="M-28 66 L-56 {ty:.1f} M-56 {ty:.1f} l-22 26 M-56 {ty:.1f} l2 30 M-56 {ty:.1f} l22 22" fill="none" stroke="{GOLD_HI}" stroke-width="6.8" stroke-linecap="round"/>'
            f'<path d="M28 66 L56 {ty:.1f} M56 {ty:.1f} l22 26 M56 {ty:.1f} l-2 30 M56 {ty:.1f} l-22 22" fill="none" stroke="{INK}" stroke-width="12" stroke-linecap="round"/>'
            f'<path d="M28 66 L56 {ty:.1f} M56 {ty:.1f} l22 26 M56 {ty:.1f} l-2 30 M56 {ty:.1f} l-22 22" fill="none" stroke="{GOLD_HI}" stroke-width="6.8" stroke-linecap="round"/>'
        )
        rider_svg = _render_mounted_rider(rider_key, 0.0, -106.0, coil, strike, impact, view)
        fx = _lotus_wing_wash_trails(0, 10, max(impact, 0.28), scale=1.02, front=True)
        fx += _claw_smear_arcs(0, ty + 6, 118, 22, 158, impact, count=3, outer_col=GOLD, mid_col=LOTUS_PINK, core_col=BUTTER)
        fx += _warm_impact_sparks(0, ty + 28, impact * 0.90, scale=0.92, count=6)
        return f'<g transform="translate(0 {dy:.1f}) scale({persp:.3f})">{lw}{rw}{rider_svg}{torso}{belly_bars}{tufts}{head}{face_disc}{beak}{eyes}{talons}</g>{fx}'

    # SIDE & THREE-QUARTER: silent swooping talon-flare dive with golden lotus-spark wing-wash trails!
    sx_view = 0.88 if view == "three_quarter" else 1.0
    dx = -44.0 * coil + 54.0 * strike
    dy = -48.0 * coil + 24.0 * strike - 16.0 * settle
    pitch = -14.0 * coil + 24.0 * strike - 10.0 * settle
    elev = 0.62 * coil - 0.22 * strike + 0.28 * settle
    spread = 0.86 + 0.24 * strike
    gsh = _ground_shadow(dx * 0.3, 206, 156, 16, lift=0.76)

    far_w = _uluka_wing_side(8, -56, elev + 0.16, spread * 0.92, far=True)
    tail_f = "".join(
        _feather(-114, 18, 198 + (i - 1.5) * 10.0, 128, 20, OWL_OCHRE if i % 2 == 0 else OWL_UMBER)
        for i in range(4)
    )
    body_d = _blob([(-132, 14), (-106, -54), (-26, -78), (62, -74), (124, -40), (126, 22), (62, 66), (-44, 68), (-118, 44)])
    body, _ = _sheet([body_d], OWL_CREAM, (-142, -88, 136, 76), shade=0.20, light=0.38)
    chest_bars = "".join(
        f'<path d="M{-56 + i * 32} {-6 + (i % 2) * 14} q14 10 28 0" fill="none" stroke="{OWL_OCHRE}" stroke-width="4.2" stroke-linecap="round" opacity="0.72"/>'
        for i in range(4)
    )
    saddle = _caparison(-62, -76, 52, -8, LAKSHMI_SARI, swing=18.0 * strike)

    # Swooping owl head with ear tufts & heart facial disc!
    tuft = _part("M116 -128 L86 -172 L144 -138 Z", OWL_UMBER, (80, -178, 150, -124), ol=4.2)
    head_d = _blob([(88, -74), (114, -138), (176, -142), (218, -104), (214, -46), (168, -24), (104, -30)])
    head_svg = _part(head_d, OWL_OCHRE, (82, -148, 226, -18))
    face_d = f'<ellipse cx="168" cy="-84" rx="40" ry="44" fill="{OWL_CREAM}" stroke="{OWL_UMBER}" stroke-width="3.6"/>'
    beak = _part("M204 -86 L242 -70 L202 -60 Z", GOLD_HI, (198, -92, 248, -54), ol=4.0)
    eye_s = _eye(178, -94, 10.2, iris="#e89a2c", fierce=0.84, brow_tilt=-0.5)

    # Flared sweeping golden talons thrust forward in dive!
    reach = 48.0 + 78.0 * strike
    def _owl_leg(ox: float, oy: float, r_ext: float, col_l: str) -> str:
        pts = [(ox, oy), (ox + r_ext * 0.45 + 16, oy + 46), (ox + r_ext + 28, oy + 84)]
        l_svg = _part(_tube(pts, [22, 13, 10]), col_l, (ox - 20, oy - 20, ox + r_ext + 58, oy + 114), ol=4.4)
        tx, ty = pts[-1]
        claws = "".join(
            f'<path d="M{tx:.1f} {ty:.1f} q{22 + i * 4:.1f} {-12 + i * 12:.1f} {32 + i * 4:.1f} {4 + i * 12:.1f}" '
            f'fill="none" stroke="{INK}" stroke-width="9.0" stroke-linecap="round"/>'
            f'<path d="M{tx:.1f} {ty:.1f} q{22 + i * 4:.1f} {-12 + i * 12:.1f} {32 + i * 4:.1f} {4 + i * 12:.1f}" '
            f'fill="none" stroke="{IVORY}" stroke-width="4.4" stroke-linecap="round"/>'
            for i in range(3)
        )
        return l_svg + claws

    leg_far = _owl_leg(38, 44, reach * 0.80, GOLD_DK)
    leg_near = _owl_leg(10, 48, reach, GOLD)
    near_w = _uluka_wing_side(-10, -34, elev, spread, far=False)
    rider_svg = _render_mounted_rider(rider_key, -8.0, -76.0, coil, strike, impact, view)

    fx = _lotus_wing_wash_trails(40, -18, max(impact, 0.28), scale=1.04, front=False)
    fx += _claw_smear_arcs(172, 108, 118, -40, 56, impact, count=3, outer_col=GOLD, mid_col=LOTUS_PINK, core_col=BUTTER)
    fx += _warm_impact_sparks(254, 96, impact * 0.92, scale=0.92, count=7)
    return (
        f"{gsh}"
        f'<g transform="scale({sx_view:.3f} 1) translate({dx:.1f} {dy:.1f}) rotate({pitch:.1f} 0 -10)">'
        f"{tail_f}{far_w}{leg_far}{body}{chest_bars}{saddle}{tuft}{head_svg}{face_d}{beak}{eye_s}{leg_near}{near_w}{rider_svg}</g>{fx}"
    )


# ---------------------------------------------------------------------------
# 13. PUBLIC API: vahana_attack_svg() & vahana_attack_frame()
# ---------------------------------------------------------------------------
_BUILDERS = {
    "simha": _render_simha,
    "airavata": _render_airavata,
    "garuda": _render_garuda,
    "nandi": _render_nandi,
    "mayura": _render_mayura,
    "ashva": _render_ashva,
    "makara": _render_makara,
    "mushika": _render_mushika,
    "mesha": _render_mesha,
    "mahisha": _render_mahisha,
    "uluka": _render_uluka,
}



# ---------------------------------------------------------------------------
# 9. CINEMA-GRADE HIGH-ALTITUDE MOUNTED COMBAT (`aerial_34`, `sky_dive`)
#    Pushpaka-style layered clouds, plunging diagonal motion lines,
#    banking contrails, and tilted 3D aerial shockwave rings.
# ---------------------------------------------------------------------------
def _pushpaka_cloud_puff(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    fill: str = CLOUD_CREAM,
    stroke: str = CLOUD_DEEP,
    opacity: float = 0.92,
    rim_col: str = BUTTER,
) -> str:
    """Warm hand-drawn Pushpaka-style scalloped cloud bank with flat warm underside."""
    cx = _safe_num(cx, 0.0)
    cy = _safe_num(cy, 0.0)
    rx = _safe_scale(rx, 80.0)
    ry = _safe_scale(ry, 32.0)
    op = _clamp01(opacity)
    x0, x1 = cx - rx, cx + rx
    d = (
        f"M {x0:.1f} {cy + ry * 0.34:.1f} "
        f"C {x0 - rx * 0.14:.1f} {cy - ry * 0.14:.1f}, {cx - rx * 0.66:.1f} {cy - ry * 0.60:.1f}, {cx - rx * 0.42:.1f} {cy - ry * 0.46:.1f} "
        f"C {cx - rx * 0.28:.1f} {cy - ry * 1.08:.1f}, {cx + rx * 0.14:.1f} {cy - ry * 1.14:.1f}, {cx + rx * 0.26:.1f} {cy - ry * 0.56:.1f} "
        f"C {cx + rx * 0.54:.1f} {cy - ry * 0.78:.1f}, {x1 + rx * 0.10:.1f} {cy - ry * 0.20:.1f}, {x1:.1f} {cy + ry * 0.34:.1f} "
        f"Q {cx:.1f} {cy + ry * 0.52:.1f} {x0:.1f} {cy + ry * 0.34:.1f} Z"
    )
    rim_d = (
        f"M {cx - rx * 0.36:.1f} {cy - ry * 0.56:.1f} "
        f"C {cx - rx * 0.20:.1f} {cy - ry * 0.96:.1f}, {cx + rx * 0.12:.1f} {cy - ry * 0.98:.1f}, {cx + rx * 0.24:.1f} {cy - ry * 0.56:.1f}"
    )
    return (
        f'<g opacity="{op:.2f}">'
        f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="2.4" stroke-linejoin="round"/>'
        f'<path d="{rim_d}" fill="none" stroke="{rim_col}" stroke-width="2.2" stroke-linecap="round" opacity="0.62"/>'
        f"</g>"
    )


def _pushpaka_cloud_scroll(
    cx: float,
    cy: float,
    scale: float = 1.0,
    flip_x: int = 1,
    fill: str = CLOUD_CREAM,
    stroke: str = CLOUD_DEEP,
    opacity: float = 0.88,
) -> str:
    """Traditional celestial curling cloud-scroll (megha-lata) motif for Pushpaka sky decks."""
    cx = _safe_num(cx, 0.0)
    cy = _safe_num(cy, 0.0)
    sc = _safe_scale(scale, 1.0)
    sx = (-1.0 if flip_x < 0 else 1.0) * sc
    op = _clamp01(opacity)
    return (
        f'<g transform="translate({cx:.1f} {cy:.1f}) scale({sx:.3f} {sc:.3f})" opacity="{op:.2f}">'
        f'<path d="M -52 10 C -56 -8, -36 -22, -16 -14 C -8 -30, 18 -32, 28 -14 '
        f'C 42 -18, 56 -6, 52 8 C 48 18, 34 22, 22 18 C 8 24, -18 24, -34 18 '
        f'C -44 20, -50 16, -52 10 Z" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="2.4" stroke-linejoin="round"/>'
        f'<path d="M -32 6 C -26 -6, -12 -6, -10 2 C -8 9, -18 11, -20 5 '
        f'M 8 4 C 14 -10, 32 -8, 34 2 C 36 10, 24 12, 21 6" '
        f'fill="none" stroke="{GOLD}" stroke-width="2.1" stroke-linecap="round" opacity="0.78"/>'
        f"</g>"
    )


def _aerial_cloud_spray_puff(cx: float, cy: float, intensity: float, scale: float = 0.62) -> str:
    """Pushpaka-style cloud-spray burst replacing brown dirt dust during high-altitude strikes (capped at MAX_DUST_SCALE)."""
    it = _clamp01(intensity)
    if it <= 0.05:
        return ""
    s = min(MAX_DUST_SCALE, _safe_scale(scale, 0.60)) * (0.72 + 0.34 * it)
    cx = _safe_num(cx, 0.0)
    cy = _safe_num(cy, 0.0)
    return (
        f'<g data-layer="aerial_cloud_spray" opacity="{min(0.92, it * 0.95):.2f}">'
        + _pushpaka_cloud_puff(cx - 26 * s, cy + 6 * s, 58 * s, 26 * s, fill=CLOUD_OCHRE, stroke=CLOUD_DEEP, opacity=0.84)
        + _pushpaka_cloud_puff(cx + 22 * s, cy - 4 * s, 68 * s, 30 * s, fill=CLOUD_CREAM, stroke=CLOUD_DEEP, opacity=0.90)
        + _pushpaka_cloud_scroll(cx - 56 * s, cy - 12 * s, scale=0.58 * s, flip_x=-1, fill=CLOUD_CREAM, stroke=CLOUD_DEEP, opacity=0.80)
        + _pushpaka_cloud_scroll(cx + 62 * s, cy - 8 * s, scale=0.52 * s, flip_x=1, fill=CLOUD_OCHRE, stroke=CLOUD_DEEP, opacity=0.76)
        + "</g>"
    )


def _aerial_vapor_motes(cx: float, cy: float, intensity: float, scale: float = 1.0) -> str:
    """Warm golden-cream cloud wisps & sky-sparks replacing earth clods in high-altitude combat."""
    it = _clamp01(intensity)
    if it <= 0.05:
        return ""
    s = _safe_scale(scale, 1.0)
    cx = _safe_num(cx, 0.0)
    cy = _safe_num(cy, 0.0)
    out = [f'<g data-layer="aerial_vapor_motes" opacity="{min(0.94, it):.2f}" stroke="none">']
    specs = [
        (-78, -62, 16, 7, -24, CONTRAIL_CREAM),
        (-34, -96, 20, 8, -14, BUTTER),
        (28, -104, 18, 7, 16, GOLD_HI),
        (76, -68, 16, 6, 28, CONTRAIL_CREAM),
        (98, -28, 14, 6, -18, BUTTER),
        (-92, -24, 14, 6, 22, CLOUD_CREAM),
    ]
    for dx, dy, rx, ry, rot, col in specs:
        px = cx + dx * s * (0.48 + 0.56 * it)
        py = cy + dy * s * (0.44 + 0.62 * it)
        out.append(
            f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{rx * s:.1f}" ry="{ry * s:.1f}" '
            f'fill="{col}" transform="rotate({rot} {px:.1f} {py:.1f})" opacity="0.86"/>'
        )
    out.append("</g>")
    return "".join(out)


def _aerial_pressure_rift(cx: float, cy: float, intensity: float, scale: float = 1.0, thunder: bool = False) -> str:
    """Aerial atmospheric pressure-rift & storm-lightning fracture replacing ground shatter cracks."""
    it = _clamp01(intensity)
    if it <= 0.05:
        return ""
    s = _safe_scale(scale, 1.0) * (0.68 + 0.36 * it)
    cx = _safe_num(cx, 0.0)
    cy = _safe_num(cy, 0.0)
    ring_col = VAJRA_BLUE if thunder else AMBER
    core_col = VAJRA_LIGHT if thunder else BUTTER
    out = [f'<g data-layer="aerial_pressure_rift" opacity="{min(0.94, it):.2f}">']
    out.append(
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{142 * s:.1f}" ry="{36 * s:.1f}" '
        f'fill="none" stroke="{ring_col}" stroke-width="6.5" opacity="0.72"/>'
        f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{102 * s:.1f}" ry="{24 * s:.1f}" '
        f'fill="none" stroke="{core_col}" stroke-width="3.6" opacity="0.90"/>'
    )
    if thunder:
        for sgn in (-1, 1):
            bx = cx + sgn * 36 * s
            d = (
                f"M {bx:.1f} {cy - 18 * s:.1f} L {bx + sgn * 34 * s:.1f} {cy + 4 * s:.1f} "
                f"L {bx + sgn * 18 * s:.1f} {cy + 14 * s:.1f} L {bx + sgn * 62 * s:.1f} {cy + 36 * s:.1f}"
            )
            out.append(
                f'<path d="{d}" fill="none" stroke="{VAJRA_BLUE}" stroke-width="6.2" stroke-linecap="round" stroke-linejoin="round" opacity="0.65"/>'
                f'<path d="{d}" fill="none" stroke="{GOLD_HI}" stroke-width="3.0" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="{d}" fill="none" stroke="{BUTTER}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>'
            )
    out.append("</g>")
    return "".join(out)


def _aerial_sky_palette(species: str) -> Tuple[str, str, str, str, str, str, str]:
    """Return (sky_top, sky_mid, sky_low, cloud_top, cloud_mid, cloud_stroke, ray_col) — 100% warm crayon."""
    if species == "airavata":
        return (SKY_STORM_TOP, SKY_STORM_MID, SKY_STORM_LOW, STORM_CLOUD_TOP, STORM_CLOUD_MID, STORM_CLOUD_DEEP, GOLD_HI)
    if species == "mayura":
        return (SKY_DAWN_TOP, SKY_DAWN_MID, SKY_DAWN_LOW, CLOUD_CREAM, CLOUD_OCHRE, CLOUD_DEEP, GOLD_HI)
    if species == "simha":
        return (SKY_SUNSET_TOP, SKY_SUNSET_MID, SKY_SUNSET_LOW, CLOUD_CREAM, CLOUD_OCHRE, UMBER, GOLD_HI)
    return (SKY_GOLD_TOP, SKY_GOLD_MID, SKY_GOLD_LOW, CLOUD_CREAM, CLOUD_OCHRE, CLOUD_DEEP, BUTTER)


def _aerial_sky_and_clouds_bg(
    uid: str,
    species: str,
    view: str,
    phase: float,
    facing: int,
    w: float,
    h: float,
) -> str:
    """Full-frame warm-crayon high-altitude sky gradient + multi-layer Pushpaka clouds below."""
    p = _clamp01(phase)
    f_sign = -1 if _safe_num(facing, 1.0) < 0 else 1
    w = _safe_scale(w, 1080.0)
    h = _safe_scale(h, 1080.0)
    sky_top, sky_mid, sky_low, c_top, c_mid, c_stroke, ray_col = _aerial_sky_palette(species)
    is_dive = view == "sky_dive"
    is_storm = species == "airavata"

    parts: List[str] = [
        f"<defs>"
        f'<linearGradient id="{uid}_asky" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{sky_top}"/>'
        f'<stop offset="54%" stop-color="{sky_mid}"/>'
        f'<stop offset="100%" stop-color="{sky_low}"/>'
        f"</linearGradient>"
        f'<linearGradient id="{uid}_acld_far" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{c_top}"/>'
        f'<stop offset="100%" stop-color="{c_mid}"/>'
        f"</linearGradient>"
        f'<linearGradient id="{uid}_acld_mid" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0%" stop-color="{CLOUD_CREAM if not is_storm else STORM_CLOUD_TOP}"/>'
        f'<stop offset="68%" stop-color="{CLOUD_OCHRE if not is_storm else STORM_CLOUD_MID}"/>'
        f'<stop offset="100%" stop-color="{CLOUD_SHADE if not is_storm else STORM_CLOUD_DEEP}"/>'
        f"</linearGradient>"
        f"</defs>",
        f'<rect x="0" y="0" width="{w:.0f}" height="{h:.0f}" fill="url(#{uid}_asky)"/>',
    ]

    # Sunburst / celestial god-rays or monsoon storm lightning in upper sky
    if is_storm:
        bolt_op = 0.56 + 0.34 * abs(math.sin(p * math.tau * 1.5))
        for bx_f, by_f, sgn in ((0.14, 0.03, 1.0), (0.86, 0.05, -1.0)):
            bx, by = w * bx_f, h * by_f
            d = (
                f"M {bx:.1f} {by:.1f} L {bx + 18 * sgn:.1f} {by + h * 0.09:.1f} "
                f"L {bx - 6 * sgn:.1f} {by + h * 0.13:.1f} L {bx + 24 * sgn:.1f} {by + h * 0.25:.1f} "
                f"L {bx + 4 * sgn:.1f} {by + h * 0.29:.1f} L {bx + 32 * sgn:.1f} {by + h * 0.41:.1f}"
            )
            br = f"M {bx + 24 * sgn:.1f} {by + h * 0.25:.1f} L {bx + 54 * sgn:.1f} {by + h * 0.33:.1f}"
            parts.append(
                f'<path d="{d}" fill="none" stroke="{VAJRA_BLUE}" stroke-width="7.2" stroke-linecap="round" stroke-linejoin="round" opacity="{bolt_op * 0.42:.2f}"/>'
                f'<path d="{d} {br}" fill="none" stroke="{GOLD_HI}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" opacity="{bolt_op:.2f}"/>'
                f'<path d="{d}" fill="none" stroke="{BUTTER}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round" opacity="{bolt_op:.2f}"/>'
            )
    else:
        sun_x = w * (0.80 if f_sign > 0 else 0.20)
        sun_y = h * 0.18
        parts.append(f'<circle cx="{sun_x:.1f}" cy="{sun_y:.1f}" r="{min(w, h) * 0.16:.1f}" fill="{ray_col}" opacity="0.24"/>')
        parts.append(f'<circle cx="{sun_x:.1f}" cy="{sun_y:.1f}" r="{min(w, h) * 0.085:.1f}" fill="{BUTTER}" opacity="0.42"/>')
        for i in range(6):
            ang = math.radians((125 if f_sign > 0 else 15) + i * 16.0 + math.sin(p * math.tau) * 2.5)
            x2 = sun_x + math.cos(ang) * w * 0.72
            y2 = sun_y + math.sin(ang) * h * 0.72
            parts.append(
                f'<line x1="{sun_x:.1f}" y1="{sun_y:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                f'stroke="{ray_col}" stroke-width="{max(8.0, min(w, h) * 0.022):.1f}" stroke-linecap="round" opacity="0.14"/>'
            )

    # Parallax shift across phase
    shift_x = -f_sign * p * (w * (0.20 if is_dive else 0.14))
    shift_y = -p * (h * 0.06) if is_dive else 0.0
    sc_x = w / 640.0
    sc_y = h / 360.0

    # Layer 1: Distant high-altitude Pushpaka cloud sea horizon
    horizon_y = h * (0.74 if is_dive else 0.70) + shift_y * 0.45
    parts.append(
        f'<rect x="0" y="{horizon_y:.1f}" width="{w:.0f}" height="{h - horizon_y + 20:.0f}" '
        f'fill="url(#{uid}_acld_far)" opacity="0.72"/>'
    )
    far_banks = [
        (0.08, 0.74, 118, 34, 0.80),
        (0.32, 0.71, 142, 38, 0.76),
        (0.58, 0.73, 134, 36, 0.82),
        (0.86, 0.70, 148, 40, 0.78),
        (1.08, 0.75, 122, 34, 0.76),
    ]
    for fx, fy, rx, ry, op in far_banks:
        cx = ((fx * w + shift_x * 0.55) % (w + 220.0 * sc_x)) - 110.0 * sc_x
        cy = fy * h + shift_y * 0.45
        parts.append(
            _pushpaka_cloud_puff(
                cx, cy, rx * sc_x, ry * sc_y,
                fill=f"url(#{uid}_acld_far)", stroke=c_stroke, opacity=op,
                rim_col=GOLD_HI if species == "simha" else BUTTER,
            )
        )

    # Layer 2: Mid-altitude sculpted Pushpaka cloud banks & curling megha-lata scrolls below mount
    mid_banks = [
        (0.14, 0.84, 152, 42, 0.92),
        (0.46, 0.87, 174, 46, 0.94),
        (0.80, 0.83, 162, 44, 0.92),
        (1.06, 0.88, 148, 40, 0.88),
    ]
    for fx, fy, rx, ry, op in mid_banks:
        cx = ((fx * w + shift_x * 0.95) % (w + 260.0 * sc_x)) - 130.0 * sc_x
        cy = fy * h + shift_y * 0.72
        parts.append(
            _pushpaka_cloud_puff(
                cx, cy, rx * sc_x, ry * sc_y,
                fill=f"url(#{uid}_acld_mid)", stroke=c_stroke, opacity=op,
                rim_col=GOLD_HI if species in ("simha", "airavata") else BUTTER,
            )
        )

    # Traditional Pushpaka megha-lata cloud scrolls drifting along the mid-cloud ridge
    scroll_specs = [
        (0.22, 0.80, 0.78, -f_sign, 0.86),
        (0.74, 0.78, 0.72, f_sign, 0.84),
    ]
    for fx, fy, sc_s, fl, op in scroll_specs:
        cx = ((fx * w + shift_x * 1.10) % (w + 180.0 * sc_x)) - 90.0 * sc_x
        cy = fy * h + shift_y * 0.80
        parts.append(
            _pushpaka_cloud_scroll(
                cx, cy, scale=sc_s * min(sc_x, sc_y), flip_x=fl,
                fill=CLOUD_CREAM if not is_storm else STORM_CLOUD_TOP,
                stroke=c_stroke, opacity=op,
            )
        )

    return f'<g data-layer="aerial_sky_and_clouds_bg">{"".join(parts)}</g>'


def _aerial_clouds_fg(
    uid: str,
    species: str,
    view: str,
    phase: float,
    facing: int,
    w: float,
    h: float,
) -> str:
    """Foreground sweeping Pushpaka cloud wisps at bottom corners for high-altitude parallax depth."""
    p = _clamp01(phase)
    f_sign = -1 if _safe_num(facing, 1.0) < 0 else 1
    w = _safe_scale(w, 1080.0)
    h = _safe_scale(h, 1080.0)
    is_storm = species == "airavata"
    c_fill = STORM_CLOUD_TOP if is_storm else CLOUD_CREAM
    c_stroke = STORM_CLOUD_DEEP if is_storm else CLOUD_DEEP
    sc_x, sc_y = w / 640.0, h / 360.0
    shift_x = -f_sign * p * (w * 0.34)
    fg_specs = [
        (0.08, 0.96, 138, 36, 0.78),
        (0.92, 0.95, 146, 38, 0.76),
    ]
    parts = []
    for fx, fy, rx, ry, op in fg_specs:
        cx = ((fx * w + shift_x) % (w + 260.0 * sc_x)) - 130.0 * sc_x
        parts.append(
            _pushpaka_cloud_puff(
                cx, fy * h, rx * sc_x, ry * sc_y,
                fill=c_fill, stroke=c_stroke, opacity=op,
                rim_col=BUTTER,
            )
        )
    return f'<g data-layer="aerial_clouds_fg">{"".join(parts)}</g>'


def _plunging_diagonal_motion_lines(
    species: str,
    view: str,
    phase: float,
    facing: int,
    w: float,
    h: float,
) -> str:
    """Tapered warm-crayon plunging diagonal motion streaks framing high-altitude dogfight velocity."""
    p = _clamp01(phase)
    _, strike, impact, _ = _phase_envelopes(p)
    f_sign = -1 if _safe_num(facing, 1.0) < 0 else 1
    w = _safe_scale(w, 1080.0)
    h = _safe_scale(h, 1080.0)
    is_dive = view == "sky_dive"
    slope_deg = 31.0 if is_dive else 16.0
    ang = math.radians(slope_deg if f_sign > 0 else (180.0 - slope_deg))
    dx, dy = math.cos(ang), math.sin(ang)

    if species == "airavata":
        outer_col, inner_col = VAJRA_BLUE, BUTTER
    elif species == "mayura":
        outer_col, inner_col = EMERALD, GOLD_HI
    elif species == "simha":
        outer_col, inner_col = VERMILION, GOLD_HI
    else:
        outer_col, inner_col = AMBER, BUTTER

    n_lines = 16 if is_dive else 12
    vis_boost = 0.52 + 0.42 * max(strike, impact)
    parts: List[str] = [f'<g data-layer="plunging_diagonal_motion_lines" stroke-linecap="round">']
    for i in range(n_lines):
        # Place streaks in upper and lower diagonal bands so center hero stays crisp
        band = i % 2
        t = (p * (1.85 if is_dive else 1.25) + i * 0.137) % 1.0
        base_x = w * (0.04 + ((i * 0.19) % 0.92))
        base_y = h * (0.06 + ((i * 0.083) % 0.24) if band == 0 else (0.58 + ((i * 0.071) % 0.26)))
        length = min(w, h) * ((0.22 + (i % 4) * 0.07) if is_dive else (0.16 + (i % 3) * 0.06))
        travel = (t - 0.5) * min(w, h) * 0.34
        x0 = base_x + dx * travel
        y0 = base_y + dy * travel
        x1 = x0 + dx * length
        y1 = y0 + dy * length
        op = vis_boost * (0.36 + 0.44 * math.sin(t * math.pi))
        sw_out = max(2.2, min(w, h) * (0.011 if is_dive else 0.0085))
        sw_in = max(1.1, sw_out * 0.44)
        parts.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="{outer_col}" stroke-width="{sw_out:.1f}" opacity="{op * 0.48:.2f}"/>'
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="{inner_col}" stroke-width="{sw_in:.1f}" opacity="{op:.2f}"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _banking_contrails(species: str, view: str, phase: float) -> str:
    """Aerodynamic mount-local banking contrails trailing from wingtips/shoulders/tail with curling eddies."""
    p = _clamp01(phase)
    _, strike, impact, _ = _phase_envelopes(p)
    is_dive = view == "sky_dive"
    wave = math.sin(p * math.tau * 1.5) * 16.0
    op = 0.74 + 0.24 * max(strike, impact)

    if species == "garuda":
        ribbons = [
            (-84.0, -152.0, -455.0, -285.0 + wave, CONTRAIL_GOLD, CONTRAIL_CREAM, 18.0),
            (-112.0, -46.0, -472.0, -136.0 - wave * 0.8, AMBER, BUTTER, 15.0),
            (-98.0, 52.0, -412.0, -6.0 + wave * 0.6, GOLD_HI, CONTRAIL_CREAM, 11.0),
        ]
    elif species == "airavata":
        ribbons = [
            (-104.0, -112.0, -448.0, -196.0 + wave, VAJRA_BLUE, CONTRAIL_CREAM, 18.0),
            (-122.0, 14.0, -464.0, -42.0 - wave * 0.8, STORM_CLOUD_TOP, BUTTER, 15.0),
            (-94.0, 118.0, -402.0, 74.0 + wave * 0.5, VAJRA_LIGHT, CLOUD_CREAM, 12.0),
        ]
    elif species == "mayura":
        ribbons = [
            (-102.0, -108.0, -442.0, -214.0 + wave, EMERALD, GOLD_HI, 17.0),
            (-124.0, -16.0, -462.0, -96.0 - wave * 0.7, GOLD_HI, CONTRAIL_CREAM, 14.5),
            (-112.0, 72.0, -412.0, 18.0 + wave * 0.6, EMERALD, BUTTER, 11.5),
        ]
    elif species == "simha":
        ribbons = [
            (-102.0, -122.0, -448.0, -212.0 + wave, VERMILION_HI, GOLD_HI, 18.0),
            (-122.0, -14.0, -464.0, -84.0 - wave * 0.8, AMBER, CONTRAIL_CREAM, 15.0),
            (-100.0, 86.0, -406.0, 38.0 + wave * 0.5, CLOUD_OCHRE, BUTTER, 12.0),
        ]
    else:
        ribbons = [
            (-94.0, -98.0, -424.0, -176.0 + wave, CONTRAIL_GOLD, CONTRAIL_CREAM, 16.0),
            (-112.0, 14.0, -442.0, -44.0 - wave * 0.7, AMBER, BUTTER, 13.5),
        ]

    parts: List[str] = [f'<g data-layer="banking_contrails" fill="none" stroke-linecap="round" opacity="{op:.2f}">']
    dive_lift = -56.0 if is_dive else -16.0
    for x0, y0, x1, y1, outer_c, inner_c, sw in ribbons:
        y1_adj = y1 + dive_lift
        mx = (x0 + x1) * 0.50
        my = (y0 + y1_adj) * 0.50 - 26.0
        d = f"M {x0:.1f} {y0:.1f} Q {mx:.1f} {my:.1f} {x1:.1f} {y1_adj:.1f}"
        curl = (
            f" C {x1 - 28:.1f} {y1_adj - 10:.1f}, {x1 - 30:.1f} {y1_adj - 36:.1f}, "
            f"{x1 - 6:.1f} {y1_adj - 34:.1f}"
        )
        parts.append(
            f'<path d="{d}{curl}" stroke="{outer_c}" stroke-width="{sw:.1f}" opacity="0.56"/>'
            f'<path d="{d}" stroke="{inner_c}" stroke-width="{sw * 0.48:.1f}" opacity="0.94"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _aerial_shockwave_rings(
    species: str,
    view: str,
    phase: float,
    strike: float,
    impact: float,
) -> str:
    """Tilted 3D-perspective aerial Mach / astric shockwave rings + signature mid-air weapon FX."""
    p = _clamp01(phase)
    st = _clamp01(strike)
    im = _clamp01(impact)
    pwr = max(0.36, max(st, im))
    is_dive = view == "sky_dive"

    if species == "garuda":
        cx, cy = 232.0 + 38.0 * st, -48.0 + 18.0 * st
        tilt = 22.0 if is_dive else 12.0
        outer_c, mid_c, core_c = VERMILION, GOLD_HI, BUTTER
    elif species == "airavata":
        cx, cy = 202.0 + 30.0 * st, -96.0 + 22.0 * st
        tilt = 18.0 if is_dive else 8.0
        outer_c, mid_c, core_c = VAJRA_BLUE, GOLD_HI, BUTTER
    elif species == "mayura":
        cx, cy = 228.0 + 42.0 * st, -78.0 + 12.0 * st
        tilt = 16.0 if is_dive else 8.0
        outer_c, mid_c, core_c = EMERALD, GOLD_HI, BUTTER
    elif species == "simha":
        cx, cy = 216.0 + 36.0 * st, -44.0 + 18.0 * st
        tilt = 20.0 if is_dive else 10.0
        outer_c, mid_c, core_c = VERMILION, AMBER, BUTTER
    else:
        cx, cy = 198.0 + 30.0 * st, -56.0 + 14.0 * st
        tilt = 16.0 if is_dive else 10.0
        outer_c, mid_c, core_c = AMBER, GOLD_HI, BUTTER

    parts: List[str] = [f'<g data-layer="aerial_shockwave_rings" opacity="{min(0.96, 0.52 + 0.46 * pwr):.2f}">']
    for idx, (rx_b, ry_b, offset_x, sw_o, sw_i) in enumerate((
        (46.0, 158.0, 0.0, 11.5, 5.0),
        (32.0, 114.0, -56.0, 8.5, 3.8),
    )):
        exp = 0.76 + 0.42 * pwr + idx * 0.06
        rx = rx_b * exp
        ry = ry_b * exp
        rcx = cx + offset_x
        parts.append(
            f'<g transform="translate({rcx:.1f} {cy:.1f}) rotate({tilt:.1f})">'
            f'<ellipse cx="0" cy="0" rx="{rx:.1f}" ry="{ry:.1f}" fill="none" '
            f'stroke="{outer_c}" stroke-width="{sw_o:.1f}" stroke-dasharray="{ry * 1.45:.1f} 18 {ry * 0.92:.1f} 14" opacity="0.68"/>'
            f'<ellipse cx="0" cy="0" rx="{rx * 0.88:.1f}" ry="{ry * 0.88:.1f}" fill="none" '
            f'stroke="{mid_c}" stroke-width="{sw_i * 1.35:.1f}" opacity="0.92"/>'
            f'<ellipse cx="0" cy="0" rx="{rx * 0.78:.1f}" ry="{ry * 0.78:.1f}" fill="none" '
            f'stroke="{core_c}" stroke-width="{sw_i * 0.78:.1f}" opacity="0.95"/>'
            f"</g>"
        )

    if species == "airavata":
        for k, (dx_b, dy_b) in enumerate(((152.0, 210.0), (204.0, 142.0))):
            x0, y0 = cx - 48.0, cy - 42.0
            xm1, ym1 = x0 + dx_b * 0.34, y0 + dy_b * 0.44
            xm2, ym2 = x0 + dx_b * 0.58 - 22.0, y0 + dy_b * 0.62
            x1, y1 = x0 + dx_b, y0 + dy_b
            bolt = f"M {x0:.1f} {y0:.1f} L {xm1:.1f} {ym1:.1f} L {xm2:.1f} {ym2:.1f} L {x1:.1f} {y1:.1f}"
            parts.append(
                f'<path d="{bolt}" fill="none" stroke="{VAJRA_BLUE}" stroke-width="{10.5 - k * 2.0:.1f}" stroke-linecap="round" stroke-linejoin="round" opacity="0.68"/>'
                f'<path d="{bolt}" fill="none" stroke="{GOLD_HI}" stroke-width="{4.8 - k * 0.9:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<path d="{bolt}" fill="none" stroke="{BUTTER}" stroke-width="2.0" stroke-linecap="round" stroke-linejoin="round"/>'
            )
    elif species == "mayura":
        for fx_m, fy_m, rot_m in ((-188.0, -62.0, -24.0), (-252.0, 24.0, 18.0), (-158.0, 96.0, -12.0)):
            parts.append(
                f'<g transform="translate({fx_m - 24.0 * p:.1f} {fy_m + 10.0 * math.sin(p * math.tau):.1f}) rotate({rot_m:.1f})">'
                f'<ellipse cx="0" cy="0" rx="20" ry="9" fill="{EMERALD}" stroke="{INK}" stroke-width="2.4"/>'
                f'<ellipse cx="4" cy="0" rx="9" ry="4.6" fill="{GOLD_HI}" stroke="none"/>'
                f'<circle cx="6" cy="0" r="2.8" fill="{INDIGO_EYE}" stroke="none"/>'
                f"</g>"
            )
    elif species == "garuda":
        for sx_m, sy_m, r_m in ((118.0, -92.0, 9.5), (162.0, -38.0, 8.0), (190.0, -112.0, 6.8)):
            parts.append(
                f'<circle cx="{sx_m + 26.0 * st:.1f}" cy="{sy_m:.1f}" r="{r_m:.1f}" fill="{VERMILION_HI}" opacity="0.86"/>'
                f'<circle cx="{sx_m + 26.0 * st:.1f}" cy="{sy_m:.1f}" r="{r_m * 0.48:.1f}" fill="{BUTTER}" opacity="0.96"/>'
            )
    elif species == "simha":
        parts.append(_aerial_cloud_spray_puff(-118.0, 152.0, 0.64 + 0.34 * pwr, scale=0.98))

    parts.append("</g>")
    return "".join(parts)


def _aerial_mount_kinematics(species: str, view: str, phase: float) -> Tuple[float, float, float]:
    """Return (tx, ty, bank_deg) for unified mount+rider rigid aerial transform (saddle-locked)."""
    p = _clamp01(phase)
    coil, strike, _, recover = _phase_envelopes(p)
    if view == "sky_dive":
        base_pitch = {"garuda": 19.0, "mayura": 15.0, "simha": 14.0, "airavata": 10.0}.get(species, 14.0)
        bank_deg = -6.0 * coil + base_pitch * strike - 4.0 * recover
        tx = -18.0 * coil + 24.0 * strike + 8.0 * recover
        ty = -26.0 * coil + 18.0 * strike - 12.0 * recover
        return tx, ty, bank_deg
    # aerial_34 banking high-altitude combat
    base_bank = {"garuda": 11.0, "mayura": 9.5, "simha": 8.5, "airavata": 6.0}.get(species, 8.5)
    bank_deg = -4.5 * coil + base_bank * strike - 2.5 * recover
    tx = -12.0 * coil + 16.0 * strike + 5.0 * recover
    ty = -14.0 * coil + 6.0 * strike - 8.0 * recover
    return tx, ty, bank_deg


def _aerial_local_cloud_bank(species: str, phase: float) -> str:
    """Compact mount-local Pushpaka cloud bank for standalone `vahana_attack_svg` aerial fragments."""
    p = _clamp01(phase)
    is_storm = species == "airavata"
    c_top = STORM_CLOUD_TOP if is_storm else CLOUD_CREAM
    c_mid = STORM_CLOUD_MID if is_storm else CLOUD_OCHRE
    c_stroke = STORM_CLOUD_DEEP if is_storm else CLOUD_DEEP
    dx = -p * 42.0
    return (
        f'<g data-layer="aerial_local_clouds">'
        + _pushpaka_cloud_puff(-140.0 + dx, 224.0, 138.0, 40.0, fill=c_mid, stroke=c_stroke, opacity=0.82)
        + _pushpaka_cloud_puff(96.0 + dx * 0.8, 232.0, 156.0, 44.0, fill=c_top, stroke=c_stroke, opacity=0.88)
        + _pushpaka_cloud_scroll(-216.0 + dx * 1.1, 198.0, scale=0.72, flip_x=-1, fill=c_top, stroke=c_stroke, opacity=0.80)
        + "</g>"
    )


def _resolve_species(species: str) -> str:
    key = str(species).strip().lower()
    key = _SPECIES_ALIASES.get(key, key)
    if key not in VAHANA_ATTACKS:
        raise ValueError(f"Unsupported vahana species {species!r}. Expected one of {tuple(VAHANA_ATTACKS)}")
    return key


_ATTACK_ALIASES = {
    ("airavata", "trunk_smash"): "trunk_slam",
    ("airavata", "tusk_charge"): "tusk_gore_charge",
    ("garuda", "dive_talons"): "dive_talon_strike",
    ("garuda", "wing_gust"): "wing_gale_gust",
    ("nandi", "horn_charge"): "horn_charge_ram",
    ("nandi", "hoof_stomp"): "hoof_stomp_quake",
    ("mayura", "wing_fan_strike"): "tail_fan_dazzle",
    ("mayura", "talon_kick"): "talon_flutter_kick",
    ("makara", "tail_whip"): "jaw_chomp_breach",
    ("makara", "jaw_chomp"): "jaw_chomp_breach",
    ("simha", "pounce"): "pounce_maul",
    ("simha", "roar"): "roar_shockwave",
    ("simha", "lion_roar"): "roar_shockwave",
    ("airavata", "trumpet"): "elephant_trumpet",
    ("airavata", "trumpet_salute"): "elephant_trumpet",
    ("garuda", "hover"): "wing_gale_gust",
    ("garuda", "hover_glide"): "wing_gale_gust",
    ("ashva", "parade_gallop"): "rear_hoof_strike",
    ("ashva", "solar_charge"): "solar_charge_lunge",
    ("ashva", "stallion_charge"): "solar_charge_lunge",
    ("makara", "wave_lunge"): "wave_crest_lunge",
    ("makara", "nagapasha_lunge"): "wave_crest_lunge",
    ("mesha", "ram_charge"): "flame_horn_charge",
    ("mesha", "horn_charge"): "flame_horn_charge",
    ("mahisha", "gore_charge"): "buffalo_gore_charge",
    ("mahisha", "horn_gore"): "buffalo_gore_charge",
    ("uluka", "swoop_dive"): "talon_swoop_dive",
    ("uluka", "talon_dive"): "talon_swoop_dive",
}


def _resolve_attack(species_key: str, attack: str) -> str:
    atk = str(attack).strip().lower()
    atk = _ATTACK_ALIASES.get((species_key, atk), atk)
    allowed = VAHANA_ATTACKS[species_key]
    if atk not in allowed:
        raise ValueError(f"Unsupported attack {attack!r} for {species_key!r}. Expected one of {allowed}")
    return atk


def _birdseye_pitch_for_view(view: str) -> float:
    """Resolve camera pitch in degrees via birdseye_projection_core (40 deg or 60 deg)."""
    return _be_pitch_for_view(view=view, default=40.0)


def _birdseye_mount_altitude(species: str, phase: float) -> float:
    """Compute physically grounded altitude (px) for 40/60 bird's-eye shadow & projection."""
    p = _clamp01(phase)
    coil, strike, _, _ = _phase_envelopes(p)
    settle = _landing_settle(p)
    sp = str(species).strip().lower()
    if sp in ("garuda", "mayura", "uluka"):
        return max(48.0, 148.0 + 36.0 * coil - 42.0 * strike + 18.0 * settle)
    if sp in ("simha", "ashva", "makara"):
        return max(12.0, 26.0 - 12.0 * coil + 88.0 * strike - 14.0 * settle)
    return max(8.0, 14.0 - 6.0 * coil + 40.0 * strike - 8.0 * settle)


def _birdseye_altitude_shadow(species: str, view: str, phase: float, facing: int = 1) -> str:
    """Render a pitch-accurate directional ground shadow via birdseye_projection_core.project_altitude_shadow."""
    pitch_deg = _birdseye_pitch_for_view(view)
    alt_px = _birdseye_mount_altitude(species, phase)
    sh = _be_project_altitude_shadow(
        cx=0.0,
        cy=156.0,
        altitude_px=alt_px,
        pitch_deg=pitch_deg,
        radius_x=185.0,
        sun_az=35.0 if facing >= 0 else 145.0,
        sun_el=48.0,
    )
    sx, sy = _safe_num(sh.get("sx"), 0.0), _safe_num(sh.get("sy"), 168.0)
    rx = max(24.0, min(260.0, _safe_num(sh.get("rx"), 140.0)))
    ry = max(14.0, min(220.0, _safe_num(sh.get("ry"), 88.0)))
    op = max(0.09, min(0.26, _safe_num(sh.get("opacity"), 0.20) * 0.68))
    # Keep shadow safely within local frame bounds
    sx = max(-220.0, min(220.0, sx))
    sy = max(90.0, min(230.0, sy))
    return (
        f'<g data-layer="birdseye_altitude_shadow" data-pitch="{pitch_deg:.0f}">'
        f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="{rx * 1.14:.1f}" ry="{ry * 1.14:.1f}" '
        f'fill="{INK_SHADOW}" opacity="{op * 0.48:.3f}" stroke="none"/>'
        f'<ellipse cx="{sx:.1f}" cy="{sy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
        f'fill="{INK_SHADOW}" opacity="{op:.3f}" stroke="none"/>'
        f"</g>"
    )


def _birdseye_ground_impact_rings(
    species: str,
    view: str,
    phase: float,
    strike: float,
    impact: float,
    settle: float,
) -> str:
    """Pitch-projected overhead shockwave rings & warm impact sparks via birdseye_projection_core."""
    pitch_deg = _birdseye_pitch_for_view(view)
    _, sin_p = _be_foreshorten_factors(pitch_deg)
    t_st = _be_steepness_t(pitch_deg)
    pwr = max(strike * 0.78, impact, settle * 0.65)
    if pwr <= 0.06:
        return ""
    cy_ring = 136.0 - 24.0 * t_st
    rx_base = 172.0 + 74.0 * pwr
    if _BEPitchCamera is not None:
        cam = _BEPitchCamera(pitch_deg=pitch_deg, cx=0.0, cy=cy_ring, scale=1.0)
        rx1, ry1 = cam.ellipse_radii(rx_base, rx_base, z3=0.0)
        rx2, ry2 = cam.ellipse_radii(rx_base * 0.72, rx_base * 0.72, z3=0.0)
    else:
        rx1, ry1 = rx_base, rx_base * sin_p
        rx2, ry2 = rx_base * 0.72, rx_base * 0.72 * sin_p
    ring_col = VERMILION_HI if species in ("simha", "mesha", "mahisha") else (GOLD_HI if species in ("garuda", "airavata", "ashva") else EMERALD)
    op = min(0.86, 0.24 + 0.62 * pwr)
    return (
        f'<g data-layer="birdseye_ground_rings" data-pitch="{pitch_deg:.0f}" opacity="{op:.3f}">'
        f'<ellipse cx="0.0" cy="{cy_ring:.1f}" rx="{rx1:.1f}" ry="{ry1:.1f}" '
        f'fill="none" stroke="{ring_col}" stroke-width="5.2" stroke-dasharray="28 14" opacity="0.72"/>'
        f'<ellipse cx="0.0" cy="{cy_ring:.1f}" rx="{rx2:.1f}" ry="{ry2:.1f}" '
        f'fill="none" stroke="{BUTTER}" stroke-width="3.6" stroke-dasharray="18 12" opacity="0.88"/>'
        f"</g>"
    )


def _birdseye_stage_backdrop(
    uid: str,
    species: str,
    view: str,
    phase: float,
    facing: int,
    w: float,
    h: float,
) -> str:
    """40 deg high-angle / 60 deg bird's-eye backdrop projected via birdseye_projection_core.PitchCamera."""
    pitch_deg = _birdseye_pitch_for_view(view)
    t_st = _be_steepness_t(pitch_deg)
    _, sin_p = _be_foreshorten_factors(pitch_deg)
    if _BEPitchCamera is not None:
        cam = _BEPitchCamera(pitch_deg=pitch_deg, width=int(w), height=int(h), facing=facing, cx=w * 0.5, cy=h * 0.56, scale=min(w, h) / 1080.0)
        hor_y = cam.horizon_y
    else:
        hor_y = h * (0.40 - (pitch_deg - 40.0) * 0.009)
        cam = None

    sky_top, sky_mid, sky_low, c_top, c_mid, c_shade, c_stroke = _aerial_sky_palette(species)
    is_aerial_sp = species in ("garuda", "mayura", "uluka")
    g_top = CLOUD_OCHRE if is_aerial_sp else PARCHMENT
    g_mid = CLOUD_SHADE if is_aerial_sp else "#e6d2ad"
    g_low = CLOUD_DEEP if is_aerial_sp else "#cfa978"
    dx_shift = -_clamp01(phase) * 56.0 * (1 if facing >= 0 else -1)

    parts = [
        f'<g data-layer="birdseye_stage_backdrop" data-pitch="{pitch_deg:.0f}">',
        f'<defs>'
        f'<linearGradient id="{uid}_bsky" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{sky_top}"/>'
        f'<stop offset="65%" stop-color="{sky_mid}"/>'
        f'<stop offset="100%" stop-color="{sky_low}"/>'
        f"</linearGradient>"
        f'<linearGradient id="{uid}_bgnd" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{g_top}"/>'
        f'<stop offset="55%" stop-color="{g_mid}"/>'
        f'<stop offset="100%" stop-color="{g_low}"/>'
        f"</linearGradient>"
        f"</defs>",
        f'<rect width="{w:.1f}" height="{max(1.0, hor_y + 12.0):.1f}" fill="url(#{uid}_bsky)"/>',
        f'<rect x="0" y="{hor_y:.1f}" width="{w:.1f}" height="{max(1.0, h - hor_y):.1f}" fill="url(#{uid}_bgnd)"/>',
        f'<line x1="0" y1="{hor_y:.1f}" x2="{w:.1f}" y2="{hor_y:.1f}" stroke="{c_stroke}" stroke-width="2.4" opacity="0.55"/>',
    ]
    # Perspective depth contours projected via PitchCamera (clearly distinguishing 40 deg vs 60 deg)
    for row in range(1, 5):
        frac = (row / 5.0) ** (1.35 - 0.30 * t_st)
        ry_line = hor_y + (h - hor_y) * frac
        op_line = 0.22 + 0.14 * frac
        parts.append(
            f'<path d="M0 {ry_line:.1f} Q{w * 0.5:.1f} {ry_line + 14.0 * sin_p:.1f} {w:.1f} {ry_line:.1f}" '
            f'fill="none" stroke="{DUST_RIM}" stroke-width="{1.6 + frac * 1.4:.1f}" opacity="{op_line:.2f}"/>'
        )
    # Converging overhead perspective guide rays on terrain/cloud deck
    vp_x = w * (0.50 - 0.06 * facing)
    vp_y = hor_y - h * (0.06 + 0.08 * (1.0 - t_st))
    for k in (-3, -2, -1, 0, 1, 2, 3):
        bx = w * 0.5 + k * w * 0.24 + dx_shift * 0.4
        parts.append(
            f'<line x1="{vp_x + k * 24.0:.1f}" y1="{hor_y:.1f}" x2="{bx:.1f}" y2="{h:.1f}" '
            f'stroke="{DUST_RIM}" stroke-width="1.4" stroke-dasharray="14 10" opacity="0.22"/>'
        )
    if is_aerial_sp:
        # Layered sunlit Pushpaka cloud cushions below aerial mount in 40/60 overhead view
        parts.append(_pushpaka_cloud_puff(w * 0.20 + dx_shift * 0.35, hor_y + (h - hor_y) * 0.28, w * 0.20, h * 0.09, fill=c_top, stroke=c_stroke, opacity=0.76))
        parts.append(_pushpaka_cloud_puff(w * 0.80 + dx_shift * 0.45, hor_y + (h - hor_y) * 0.36, w * 0.22, h * 0.10, fill=c_mid, stroke=c_stroke, opacity=0.72))
        parts.append(_pushpaka_cloud_puff(w * 0.50 + dx_shift * 0.60, hor_y + (h - hor_y) * 0.78, w * 0.28, h * 0.11, fill=c_top, stroke=c_stroke, opacity=0.80))
    else:
        # Overhead warm terracotta arena ring showing 40/60 camera pitch foreshortening cleanly
        ar_rx = w * 0.38
        ar_ry = ar_rx * sin_p * 0.52
        parts.append(
            f'<ellipse cx="{w * 0.50:.1f}" cy="{h * 0.62:.1f}" rx="{ar_rx:.1f}" ry="{ar_ry:.1f}" '
            f'fill="{DUST_BASE}" opacity="0.34" stroke="{DUST_RIM}" stroke-width="2.2" stroke-dasharray="18 12"/>'
        )
    parts.append("</g>")
    return "".join(parts)


def _resolve_view(view: str) -> str:
    v_raw = str(view).strip().lower().replace("-", "_").replace(" ", "_")
    if v_raw in ("3/4", "3_4", "three_quarter", "3q"):
        return "three_quarter"
    if v_raw in ("aerial", "aerial_3/4", "aerial_34", "aerial34", "aerial_three_quarter"):
        return "aerial_34"
    if v_raw in ("skydive", "sky_dive", "dive", "plunge"):
        return "sky_dive"
    if v_raw in ("high_angle_40", "high_angle", "birdseye_40", "40deg", "40"):
        return "high_angle_40"
    if v_raw in ("birdseye_60", "birdseye", "bird_eye", "top_down", "overhead", "60deg", "60"):
        return "birdseye_60"
    if v_raw not in _VALID_VIEWS:
        raise ValueError(f"Unsupported view {view!r}. Expected one of {_VALID_VIEWS}")
    return v_raw


def vahana_attack_svg(
    species: str,
    attack: str,
    phase: float = 0.5,
    x: float = 540,
    y: float = 560,
    scale: Optional[float] = 1.0,
    view: str = "side",
    facing: int = 1,
    rider_scale: Optional[float] = None,
    anime_fx: bool = False,
    rider: Optional[str] = "auto",
    *,
    _include_radial: bool = True,
    _in_frame: bool = False,
) -> str:
    """Return a valid SVG `<g>` fragment for a hero Vahana combat attack frame.

    Args:
        species: Canonical species name in `VAHANA_ATTACKS` (or common alias).
        attack: Attack name from `VAHANA_ATTACKS[species]`.
        phase: Normalized animation phase in `[0.0, 1.0]` (0.5 is strike peak).
        x, y: World anchor position (center of combat composition).
        scale: Uniform scale multiplier.
        view: Camera angle: `"side"`, `"three_quarter"`, or `"front"`.
        facing: `1` (right-facing / right-bias) or `-1` (left-facing / mirrored).
        rider_scale: Optional rider scale to derive canonical mount scale.
        anime_fx: Opt-in dramatic anime FX (ground shockwave debris, rising aura
            flame ribbons, clash sparks, and aerial/charge radial speed lines).
    """
    sp = _resolve_species(species)
    atk = _resolve_attack(sp, attack)
    vw = _resolve_view(view)
    p = _clamp01(phase)
    x = _safe_num(x, 540.0)
    y = _safe_num(y, 560.0)
    f_sign = -1 if _safe_num(facing, 1.0) < 0 else 1
    if rider_scale is not None and scale is None:
        sc = _safe_scale(compute_mount_scale(sp, _safe_scale(rider_scale, 1.0)), 1.0)
    else:
        sc = _safe_scale(1.0 if scale is None else scale, 1.0)

    global _AERIAL_CTX_VIEW, _ACTIVE_PHASE
    is_aerial = vw in _AERIAL_VIEWS
    is_birdseye = vw in _BIRDSEYE_VIEWS
    core_view = "three_quarter" if (is_aerial or is_birdseye) else vw
    prev_ctx = _AERIAL_CTX_VIEW
    prev_phase = _ACTIVE_PHASE
    try:
        _AERIAL_CTX_VIEW = vw if (is_aerial or is_birdseye) else None
        _ACTIVE_PHASE = p
        if is_birdseye:
            import myth_vahana as _mv
            coil, strike, impact, _ = _phase_envelopes(p)
            settle = _landing_settle(p)
            pitch_deg = _birdseye_pitch_for_view(vw)
            t_st = _be_steepness_t(pitch_deg)
            be_shadow = _birdseye_altitude_shadow(sp, vw, p, facing=f_sign)
            be_rings = _birdseye_ground_impact_rings(sp, vw, p, strike, impact, settle)
            bank_be = (-4.0 * coil + (8.5 + 4.5 * t_st) * strike - 3.0 * settle)
            ty_be = -12.0 * t_st - 14.0 * strike + 8.0 * settle
            tx_be = -8.0 * coil + 14.0 * strike
            rider_key = _resolve_rider(sp, rider)
            vh_key = _mv._MOUNT_ALIASES.get(sp, sp)
            if vh_key not in _mv.OVERHEAD_VAHANA_SPECS:
                vh_key = "lion"
            ov_svg, ov_seat = _mv.render_overhead_vahana(
                vh_key,
                view=vw,
                camera_pitch_deg=pitch_deg,
                phase=p,
                bank_deg=bank_be,
                pose=atk,
                saddle=(rider_key is not None),
            )
            _ov_sy = float(ov_seat[1]) if ov_seat is not None else -215.0
            _ov_sx = float(ov_seat[0]) if ov_seat is not None else 0.0
            ov_body = f'<g data-layer="overhead_vahana_dorsal" transform="translate(0.0 {-_ov_sy:.1f})">{ov_svg}</g>'
            ov_rider = ""
            if rider_key is not None:
                _r_sy = 0.72 * (0.90 - 0.14 * t_st)
                _r_sx = 0.72
                raw_r = _render_mounted_rider(rider_key, 0.0, 0.0, coil, strike, impact, "three_quarter")
                if raw_r:
                    ov_rider = f'<g data-layer="overhead_mounted_rider" transform="translate({_ov_sx:.1f} 0.0) scale({_r_sx:.3f} {_r_sy:.3f})">{raw_r}</g>'
            if anime_fx:
                bg_afx, fg_afx = _vahana_local_anime_fx(sp, atk, p, core_view, f_sign, include_radial=_include_radial)
                ov_assembled = f"{bg_afx}{ov_body}{ov_rider}{fg_afx}"
            else:
                ov_assembled = f"{ov_body}{ov_rider}"
            contrails = _banking_contrails(sp, "aerial_34", p) if sp in ("garuda", "mayura", "uluka") else ""
            inner = (
                f"{be_shadow}{be_rings}"
                f'<g data-layer="birdseye_mounted_assembly" data-pitch="{pitch_deg:.0f}" '
                f'transform="translate({tx_be:.1f} {ty_be:.1f}) rotate({bank_be * 0.35:.1f})">'
                f"{contrails}{ov_assembled}</g>"
            )
        else:
            if anime_fx and not _include_radial:
                body_core = _BUILDERS[sp](atk, p, core_view, f_sign, anime_fx=False, rider=rider)
                bg_afx, fg_afx = _vahana_local_anime_fx(sp, atk, p, core_view, f_sign, include_radial=False)
                inner = f"{bg_afx}{body_core}{fg_afx}"
            else:
                inner = _BUILDERS[sp](atk, p, core_view, f_sign, anime_fx=anime_fx, rider=rider)
            if is_aerial:
                _, strike, impact, _ = _phase_envelopes(p)
                tx_a, ty_a, bank_deg = _aerial_mount_kinematics(sp, vw, p)
                contrails = _banking_contrails(sp, vw, p)
                shockwaves = _aerial_shockwave_rings(sp, vw, p, strike, impact)
                local_clouds = "" if _in_frame else _aerial_local_cloud_bank(sp, p)
                inner = (
                    f"{local_clouds}"
                    f'<g data-layer="aerial_mounted_assembly" transform="translate({tx_a:.1f} {ty_a:.1f}) rotate({bank_deg:.1f})">'
                    f"{contrails}{inner}{shockwaves}</g>"
                )
    finally:
        _AERIAL_CTX_VIEW = prev_ctx
        _ACTIVE_PHASE = prev_phase
    sx = sc if vw == "front" else (sc * f_sign)
    return _clean_svg_xml(
        f'<g class="vahana-combat" data-species="{sp}" data-attack="{atk}" data-view="{vw}" '
        f'transform="translate({float(x):.1f} {float(y):.1f}) scale({sx:.4f} {sc:.4f})" '
        f'stroke="{INK}" stroke-width="6.5" stroke-linecap="round" stroke-linejoin="round">'
        f"{inner}</g>"
    )


def vahana_attack_frame(
    species: str,
    attack: str,
    phase: float = 0.5,
    view: str = "side",
    facing: int = 1,
    w: int = 1080,
    h: int = 1080,
    bg: str = PARCHMENT,
    anime_fx: bool = False,
    rider: Optional[str] = "auto",
) -> str:
    """Return a complete standalone SVG document showcasing a Vahana combat attack frame."""
    w = max(16, int(round(_safe_scale(w, 1080.0))))
    h = max(16, int(round(_safe_scale(h, 1080.0))))
    bg = _sanitize_bg_color(bg, PARCHMENT)
    fid = _uid("vhc_cr")
    vgid = _uid("vhc_bg")
    sp_res = _resolve_species(species)
    vw_res = _resolve_view(view)
    is_aerial = vw_res in _AERIAL_VIEWS
    is_birdseye = vw_res in _BIRDSEYE_VIEWS
    has_rider = _resolve_rider(sp_res, rider) is not None
    f_sign = -1 if _safe_num(facing, 1.0) < 0 else 1
    if is_aerial:
        # High-altitude composition: hero mount+rider centered in sky above Pushpaka cloud deck with zero border clipping
        cx = w * (0.48 if f_sign > 0 else 0.52)
        cy = h * (0.50 if has_rider else 0.46)
        auto_scale = (min(w, h) / 1080.0) * (0.76 if has_rider else 0.88)
    elif is_birdseye:
        # 40/60 overhead composition: balanced center with projected shadow & rings and zero border clipping
        cx = w * 0.50
        cy = h * (0.54 if has_rider else 0.49)
        auto_scale = (min(w, h) / 1080.0) * (0.76 if has_rider else 0.86)
    else:
        # Slightly lower vertical anchor & balanced scale when mounted rider is active so crown/weapons never clip top border
        cx = w * 0.50
        cy = h * (0.61 if has_rider else 0.53)
        auto_scale = (min(w, h) / 1080.0) * (0.86 if has_rider else 1.0)
    body = vahana_attack_svg(
        species,
        attack,
        phase=phase,
        x=cx,
        y=cy,
        scale=auto_scale,
        view=vw_res,
        facing=facing,
        anime_fx=anime_fx,
        rider=rider,
        _include_radial=False,
        _in_frame=True,
    )
    frame_speed_svg = ""
    if anime_fx:
        sp = _resolve_species(species)
        atk = _resolve_attack(sp, attack)
        p = _clamp01(phase)
        if atk in _AERIAL_CHARGE_ATTACKS and (0.28 <= p <= 0.76):
            afe = _import_anime_fx_engine()
            if afe is not None:
                _, strike, impact, _ = _phase_envelopes(p)
                spd_intensity = max(0.55, min(0.95, 0.55 + 0.40 * max(strike, impact)))
                spd_raw = _call_anime_fx(
                    afe,
                    "speed_lines_radial",
                    w=w,
                    h=h,
                    cx=cx,
                    cy=cy,
                    t=p,
                    intensity=spd_intensity,
                    tone=_VAHANA_SPEED_TONE.get(sp, "ink"),
                    caption_safe_y=0.92,
                    uid=_uid("vhc_spd"),
                )
                if spd_raw:
                    frame_speed_svg = f'<g data-layer="vahana_frame_speed_lines">{spd_raw}</g>'

    if is_aerial:
        p_cl = _clamp01(phase)
        auid = _uid("vhc_air")
        sky_bg = _aerial_sky_and_clouds_bg(auid, sp_res, vw_res, p_cl, f_sign, float(w), float(h))
        diag_lines = _plunging_diagonal_motion_lines(sp_res, vw_res, p_cl, f_sign, float(w), float(h))
        fg_clouds = _aerial_clouds_fg(auid, sp_res, vw_res, p_cl, f_sign, float(w), float(h))
        return _clean_svg_xml(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f"<defs>"
            f'<filter id="{fid}" x="-12%" y="-12%" width="124%" height="124%">'
            f'<feTurbulence type="fractalNoise" baseFrequency="0.032" numOctaves="2" seed="7" result="noise"/>'
            f'<feDisplacementMap in="SourceGraphic" in2="noise" scale="1.6" xChannelSelector="R" yChannelSelector="G"/>'
            f"</filter>"
            f"</defs>"
            f"{sky_bg}"
            f"{diag_lines}"
            f'<g filter="url(#{fid})">{body}</g>'
            f"{fg_clouds}"
            f"</svg>"
        )

    if is_birdseye:
        p_cl = _clamp01(phase)
        buid = _uid("vhc_be")
        be_bg = _birdseye_stage_backdrop(buid, sp_res, vw_res, p_cl, f_sign, float(w), float(h))
        return _clean_svg_xml(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f"<defs>"
            f'<filter id="{fid}" x="-12%" y="-12%" width="124%" height="124%">'
            f'<feTurbulence type="fractalNoise" baseFrequency="0.032" numOctaves="2" seed="7" result="noise"/>'
            f'<feDisplacementMap in="SourceGraphic" in2="noise" scale="1.6" xChannelSelector="R" yChannelSelector="G"/>'
            f"</filter>"
            f"</defs>"
            f"{be_bg}"
            f'<g filter="url(#{fid})">{body}</g>'
            f"{frame_speed_svg}"
            f"</svg>"
        )

    bg_edge = _mix(bg, "#c8a878", 0.34)
    ground_y = cy + 206.0 * auto_scale
    return _clean_svg_xml(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f"<defs>"
        f'<radialGradient id="{vgid}" cx="50%" cy="44%" r="65%">'
        f'<stop offset="0%" stop-color="{bg}"/>'
        f'<stop offset="100%" stop-color="{bg_edge}"/>'
        f"</radialGradient>"
        f'<filter id="{fid}" x="-12%" y="-12%" width="124%" height="124%">'
        f'<feTurbulence type="fractalNoise" baseFrequency="0.032" numOctaves="2" seed="7" result="noise"/>'
        f'<feDisplacementMap in="SourceGraphic" in2="noise" scale="1.6" xChannelSelector="R" yChannelSelector="G"/>'
        f"</filter>"
        f"</defs>"
        f'<rect width="{w}" height="{h}" fill="url(#{vgid})"/>'
        f'<ellipse cx="{cx:.1f}" cy="{ground_y:.1f}" rx="{w * 0.42:.1f}" ry="{h * 0.045:.1f}" fill="#d8c096" opacity="0.45"/>'
        f'<g filter="url(#{fid})">{body}</g>'
        f"{frame_speed_svg}"
        f"</svg>"
    )
