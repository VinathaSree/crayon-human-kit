"""Pushpaka Vimana (Celestial Flying Palace Chariot) Animation Module.

Cinema-grade 2D/2.5D warm grainy Shin-chan crayon animation module rendering
Vishwakarma's iconic golden flying palace chariot (Pushpaka Vimana) across
``side``, ``3/4``, ``front``, ``birdseye``, and ``top_down`` camera views and six
production-grade aerial cinema perspectives (``aerial_34_hero``, ``high_angle_chase``,
``low_sky_soar``, ``front_approach``, ``birdseye``, ``top_down``).

Features real built-in kit passengers (Rama, Sita, Lakshmana, Hanuman, Ravana,
Kubera) in warm sunlit golden-hour harmony, lifelike sculpted golden Hamsa prow
with layered plumage and articulated wing-crested struts, lush billowing cumulus
cloud cushions cradling the golden keel, multi-plane distant earth/river/palace
vistas far below, volumetric golden sun-shaft glow, deeper 2.5D temple pavilion
pillars with recessed torana arch, multi-tiered mandapa/shikhara canopy with
kalasha finial, fluttering saffron/crimson pennant streamers, swaying temple
bells (*ghanta*), swaying marigold & rose garlands, billowing celestial
cloud-scroll propulsion trails, trailing warm-gold wind slipstreams, smooth
buoyant hull bobbing, subtle banking pitch tilt, and festive *pushpa-vrishti*
(shower of celestial flower petals).

Strict Palette Compliance:
- Zero pure black, zero pure white, zero neon RGB,
  0 cold cyan (175-205 deg S>0.55).
- Warm ink ``#2a1d14``, parchment ``#f4ead6``, ivory ``#faf2dc``,
  bright gold ``#f6d47a``, antique gold ``#d49a38``, temple saffron ``#e89c30``,
  vermilion ``#c84228``, lotus rose ``#d96b6b``, warm cloud ochre ``#e8d8bc``,
  warm earth ochre ``#c9a67e``, warm olive valley ``#7c8854``, warm river gold ``#d8c49a``.
"""

from __future__ import annotations

import math
import re
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

# ---------------------------------------------------------------------------
# Strict Warm Grainy Crayon Palette Constants
# ---------------------------------------------------------------------------
INK = "#2a1d14"
INK_SOFT = "#3d2b1f"
UMBER = "#5a3a22"
BRONZE = "#8a5b24"
BRONZE_DEEP = "#6e461c"

PARCHMENT = "#f4ead6"
CREAM = "#f6ebd4"
IVORY = "#faf2dc"
CLOUD_CREAM = "#f2e6cf"
CLOUD_OCHRE = "#e8d8bc"
CLOUD_SHADE = "#d4bfa0"
CLOUD_DEEP = "#bfa584"

CUMULUS_BODY = "#f4e6cc"
CUMULUS_GOLD_RIM = "#fbe4a2"
CUMULUS_BELLY = "#d8be98"
CUMULUS_SHADOW = "#bfa07a"

GOLD_SHEEN = "#fdf0be"
GOLD_HIGHLIGHT = "#fbe7a8"
GOLD_BRIGHT = "#f6d47a"
GOLD_WARM = "#eab952"
GOLD_ANTIQUE = "#d49a38"
GOLD_DEEP = "#a67122"

SAFFRON = "#e89c30"
MARIGOLD = "#efad38"
VERMILION = "#c84228"
VERMILION_DEEP = "#982d1a"
CRIMSON_VELVET = "#8c2c24"
CRIMSON_DEEP = "#6e1f19"
LOTUS_ROSE = "#d96b6b"
LOTUS_PINK = "#e89a90"
GARLAND_LEAF = "#6a8446"
GARLAND_LEAF_DARK = "#4d6432"

SUNSET_TOP = "#d88a5e"
SUNSET_MID = "#eab46c"
SUNSET_HORIZON = "#f6dfb0"
SUN_DISC = "#fbe7a8"

STORM_TOP = "#6b4838"
STORM_MID = "#a66c4c"
STORM_LOW = "#d4a478"
THUNDER_GOLD = "#f8df8c"

# Distant Multi-Plane Aerial Earth / River / Palace Vista Palette (Strictly Warm)
VISTA_HILLS_FAR = "#c9a67e"
VISTA_HILLS_MID = "#b38c60"
VISTA_HILLS_STORM = "#7e5a44"
VISTA_FOREST = "#7c8854"
VISTA_FOREST_DEEP = "#5d6c3e"
VISTA_RIVER = "#d8c49a"
VISTA_RIVER_GLINT = "#f6dfb0"
VISTA_PALACE_GOLD = "#e6b85c"
VISTA_PALACE_SHADE = "#b87e3c"
VISTA_HAZE = "#f0dec0"

# ---------------------------------------------------------------------------
# Public Mode / View / Perspective Registries & Structured Usage Notes
# ---------------------------------------------------------------------------
PUSHPAKA_MODES: Tuple[str, ...] = (
    "royal_cruise",
    "divine_takeoff",
    "battle_swoop",
    "ayodhya_return",
)

PUSHPAKA_VIEWS: Tuple[str, ...] = ("side", "3/4", "front", "birdseye", "top_down")

PUSHPAKA_PERSPECTIVES: Tuple[str, ...] = (
    "aerial_34_hero",
    "high_angle_chase",
    "low_sky_soar",
    "front_approach",
    "birdseye",
    "top_down",
)

USAGE_NOTES: Dict[str, Any] = {
    "when_to_use": (
        "Use Pushpaka Vimana for iconic Ramayana and Puranic aerial palace scenes: "
        "Lord Rama, Sita, Lakshmana, and Hanuman's triumphant return from Lanka to Ayodhya "
        "('ayodhya_return'), Kubera's celestial treasury procession ('royal_cruise'), "
        "Ravana's dramatic aerial abduction or skyward war charge ('battle_swoop'), "
        "and divine departures ascending through golden cloud-scroll rings ('divine_takeoff'). "
        "Always choose Pushpaka Vimana over individual 'celestial_flight' or animal Vahanas "
        "whenever multiple royal passengers travel together inside a grand sculpted flying "
        "palace chariot."
    ),
    "avoid_when": (
        "Avoid using Pushpaka Vimana for solo deity levitation or Hanuman's ocean leap "
        "(use 'celestial_flight.celestial_flight_frame' instead), or when a deity rides "
        "their personal sacred mount such as Garuda, Nandi, Airavata, Peacock, or Lion "
        "(use 'vahana_motion' or 'vahana_combat' instead). Also avoid for grounded chariot "
        "warfare with horses on Kurukshetra soil (use 'war_crowd_engine' or 'myth_battle')."
    ),
    "v54_upgrades": [
        "True Bird's-Eye & Top-Down Pushpaka Vimana renderer accessible via view='birdseye' "
        "(high-angle ~70 deg aerial) or view='top_down' (zenith ~88 deg overhead) as well as "
        "perspective='birdseye'/'top_down', preserving 100% backward compatibility across side, 3/4, and front.",
        "Concentric golden lotus-petal roof dome from above: scalloped octagonal kapota eave with "
        "4 upturned corner kuta finials, 16-petal alternating gold & lotus-rose roof ring, 8 radial "
        "chaitya-kudu crimson arches, 12-ribbed golden cupola, scalloped amalaka, and vermilion kalasha apex.",
        "Carved golden Hamsa prow and symmetrical 4-tier swept golden wings from above with articulated "
        "acanthus wing-struts, ruby pivot jewels, sinusoidal wing-sweep flapping, and feather-tip lag.",
        "Fluttering crimson-saffron dhwaja pennants streaming backward from the kalasha apex and rear "
        "corner finials with double-harmonic silk ripples and golden swallowtail tassels.",
        "Glowing propulsion cloud-vortex wake (expanding golden lotus-light rings + twin spiraling "
        "megha-lata cloud-scroll vortices) and a soft foreshortened cast shadow projected onto the "
        "scrolling top-down cloud sea, golden Sarayu river, and miniature Ayodhya/Lanka courtyards far below.",
    ],
    "v50_upgrades": [
        "Four production-grade aerial cinema perspectives ('aerial_34_hero', 'high_angle_chase', "
        "'low_sky_soar', 'front_approach') accessible via either the optional 'perspective=' parameter "
        "or directly via 'view=' while preserving 100% backward compatibility for 'side', '3/4', and 'front'.",
        "Lush multi-lobed billowing cumulus cloud cushions cradling the golden keel (both behind the "
        "hull and gently hugging the lower keel curve without ever obstructing passengers or balustrade).",
        "Multi-plane distant earth/river/palace vista far below with atmospheric haze, parallax-scrolling "
        "olive valleys, sunlit golden Sarayu river glints, and distant Ayodhya/Lanka temple spires.",
        "Volumetric golden sun-shaft glow slicing across the sky, richer fluttering saffron/crimson "
        "pennant streamers with silk sheen and swallowtail fringe, harmonic swaying temple bells (*ghanta*) "
        "with golden chime glints, and warmer sunlit skin/garment harmony for Rama, Sita, Lakshmana, "
        "Hanuman, and Ravana.",
        "Smooth cinematic flight motion featuring dual-harmonic buoyant hull bobbing, subtle banking "
        "pitch tilt, phase-articulated wing-crested struts, trailing warm-gold wind slipstreams, "
        "zero border clipping, and full NaN/Inf input safety.",
    ],
    "v47_upgrades": [
        "Lifelike sculpted golden Hamsa (swan) prow with anatomical S-curved neck, layered "
        "breast plumage scallops, jeweled collar, swaying beak lotus-pearl tassel, and "
        "4-tier feathered wings anchored by carved golden wing-crested struts with buoyant flapping.",
        "Deeper 2.5D multi-tier temple mandapa featuring faceted fluted pillars, recessed "
        "crimson-velvet interior with carved golden torana arch, corner kuta mini-spires, "
        "double-layered fluttering saffron/crimson pennants, and swinging temple bells (*ghanta*) "
        "across all three views (side, 3/4, front).",
        "Celestial propulsion cloud-scroll trails (*megha-lata*), multi-layered warm-gold wind "
        "slipstreams with vayu curls, harmonic banking pitch tilt, zero border clipping across "
        "all phases/modes, and seated royal simhasana passenger lock for Rama/Sita/Lakshmana/Ravana.",
    ],
    "narration_beats": [
        "Beat 1 (Reveal / Takeoff): Start with 'divine_takeoff' in 'front_approach' (or 'front') as the "
        "sculpted golden Hamsa prow rises through glowing cumulus cushions and golden sun-shafts.",
        "Beat 2 (Journey / Majesty): Cut to 'royal_cruise' in 'low_sky_soar' (or 'side') to showcase the "
        "full 2.5D mandapa canopy, fluttering saffron/crimson streamers, swaying temple bells, and "
        "sweeping cloud decks above the distant river valley.",
        "Beat 3 (Conflict / Chase): Switch to 'battle_swoop' in 'high_angle_chase' with Ravana aboard, "
        "steeper banking pitch tilt, fast-scrolling Lanka citadel vista below, and thunder-gold slipstreams.",
        "Beat 4 (Homecoming / Devotion): Conclude with 'ayodhya_return' in 'aerial_34_hero' (or '3/4') "
        "with Rama, Sita, Lakshmana, and Hanuman bathed in sunset sun-shafts above Ayodhya's distant spires "
        "and falling pushpa-vrishti.",
    ],
    "recommended_perspectives": {
        "aerial_34_hero": "Hero elevated 3/4 sky view with cumulus keel cushions, distant Ayodhya river/palace vista, and golden sun-shafts.",
        "high_angle_chase": "Dynamic high-angle chase camera looking slightly down with steeper banking pitch tilt and swift canyon/citadel parallax below.",
        "low_sky_soar": "Heroic low-angle skyward glide emphasizing towering golden sun-shafts, sweeping horizon, and full Hamsa-to-stern silhouette.",
        "front_approach": "Majestic symmetrical frontal aerial approach with wide articulated twin wings, parting cumulus cushions, and radial slipstreams.",
        "birdseye": "High-angle ~70 deg bird's-eye aerial view showcasing the concentric golden lotus roof dome, swept Hamsa wings, trailing pennants, cloud-vortex wake, and cast shadow on the cloud sea/terrain below.",
        "top_down": "True ~88 deg overhead zenith plan view emphasizing the symmetrical lotus-mandala roof dome, full swept wingspan, glowing propulsion wake, and river/palace map scrolling far below.",
    },
    "recommended_views": {
        "side": "Maps to 'low_sky_soar'; best for sweeping horizontal travel glides, full Hamsa-to-stern silhouette, cloud-scroll trails, and 3-4 passenger lineups.",
        "3/4": "Maps to 'aerial_34_hero'; best for iconic elevated homecoming shots, dramatic entrances, banking pitch tilt, and 2.5D mandapa depth.",
        "front": "Maps to 'front_approach'; best for majestic divine arrivals, symmetrical twin-wing takeoff reveals, hanging eave bells, and key-art shots.",
        "birdseye": "High-angle bird's-eye establishing shot looking down on the golden lotus dome, swept Hamsa wings, crimson-saffron pennants, propulsion vortex wake, and foreshortened cast shadow below.",
        "top_down": "Zenith overhead establishing shot ideal for epic journey montages over the Sarayu river, Lanka-to-Ayodhya flight paths, and divine takeoff vortex reveals.",
    },
    "recommended_sfx": {
        "royal_cruise": ["temple_bell_ghanta", "petal_wind_chime", "astra_charge_hum"],
        "divine_takeoff": ["shankha_conch_blow", "astra_charge_hum", "petal_wind_chime"],
        "battle_swoop": ["vajra_lightning_crack", "impact_thunder_thump", "blade_slash_whoosh"],
        "ayodhya_return": ["shankha_conch_blow", "temple_bell_ghanta", "petal_wind_chime"],
    },
}

_UID_COUNTER = 0


def _next_uid(prefix: str = "pv") -> str:
    global _UID_COUNTER
    _UID_COUNTER += 1
    return f"{prefix}{_UID_COUNTER}"


def _clean_uid(uid: Optional[str], prefix: str = "pv") -> str:
    if not uid:
        return _next_uid(prefix)
    cleaned = re.sub(r"[^A-Za-z0-9_]", "_", str(uid)).strip("_")
    return cleaned or _next_uid(prefix)


def _clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, val))


def _sanitize_float(val: Any, default: float) -> float:
    try:
        f = float(val)
        return f if math.isfinite(f) else default
    except (TypeError, ValueError):
        return default


def _norm_mode(mode: str) -> str:
    m = str(mode or "royal_cruise").strip().lower().replace("-", "_").replace(" ", "_")
    aliases = {
        "cruise": "royal_cruise",
        "glide": "royal_cruise",
        "royal": "royal_cruise",
        "takeoff": "divine_takeoff",
        "ascent": "divine_takeoff",
        "launch": "divine_takeoff",
        "swoop": "battle_swoop",
        "charge": "battle_swoop",
        "attack": "battle_swoop",
        "battle": "battle_swoop",
        "return": "ayodhya_return",
        "ayodhya": "ayodhya_return",
        "homecoming": "ayodhya_return",
        "sunset": "ayodhya_return",
    }
    m = aliases.get(m, m)
    return m if m in PUSHPAKA_MODES else "royal_cruise"


def _norm_view(view: str) -> str:
    v = str(view or "side").strip().lower().replace("'", "").replace("-", "_").replace(" ", "_")
    if v in (
        "birdseye", "bird_eye", "birds_eye", "top_down", "topdown", "overhead",
        "zenith", "aerial_top", "plan_view", "aerial_birdseye", "high_angle_birdseye",
    ):
        return "birdseye"
    if v in (
        "three_quarter", "3_4", "34", "3/4", "threequarter", "quarter",
        "aerial_34_hero", "aerial_34", "hero_34", "high_angle_chase", "chase", "high_angle",
    ):
        return "3/4"
    if v in ("front", "frontal", "forward", "front_approach", "approach"):
        return "front"
    return "side"


def _norm_perspective_and_view(view: str, perspective: Optional[str]) -> Tuple[str, str]:
    """Resolve (base_view, aerial_perspective) with 100% backward compatibility."""
    raw_p = str(perspective or "").strip().lower().replace("'", "").replace("-", "_").replace(" ", "_")
    raw_v = str(view or "side").strip().lower().replace("'", "").replace("-", "_").replace(" ", "_")
    p_aliases = {
        "aerial_34_hero": ("3/4", "aerial_34_hero"),
        "aerial_34": ("3/4", "aerial_34_hero"),
        "hero_34": ("3/4", "aerial_34_hero"),
        "high_angle_chase": ("3/4", "high_angle_chase"),
        "high_angle": ("3/4", "high_angle_chase"),
        "chase": ("3/4", "high_angle_chase"),
        "low_sky_soar": ("side", "low_sky_soar"),
        "low_sky": ("side", "low_sky_soar"),
        "soar": ("side", "low_sky_soar"),
        "front_approach": ("front", "front_approach"),
        "approach": ("front", "front_approach"),
        "birdseye": ("birdseye", "birdseye"),
        "bird_eye": ("birdseye", "birdseye"),
        "birds_eye": ("birdseye", "birdseye"),
        "overhead": ("birdseye", "birdseye"),
        "aerial_birdseye": ("birdseye", "birdseye"),
        "high_angle_birdseye": ("birdseye", "birdseye"),
        "top_down": ("birdseye", "top_down"),
        "topdown": ("birdseye", "top_down"),
        "zenith": ("birdseye", "top_down"),
        "plan_view": ("birdseye", "top_down"),
        "aerial_top": ("birdseye", "top_down"),
    }
    if raw_p in p_aliases:
        return p_aliases[raw_p]
    if raw_v in p_aliases:
        return p_aliases[raw_v]
    base_v = _norm_view(raw_v)
    if base_v == "birdseye":
        return ("birdseye", "birdseye")
    if base_v == "3/4":
        return ("3/4", "aerial_34_hero")
    if base_v == "front":
        return ("front", "front_approach")
    return ("side", "low_sky_soar")


def _norm_direction(direction: Any) -> int:
    val = _sanitize_float(direction, 1.0)
    return -1 if val < 0 else 1


_RE_PURE_WHITE = re.compile(r"(?i)" + chr(35) + r"(?:f{6}|f{3})(?![0-9a-f])")
_RE_PURE_BLACK = re.compile(r"(?i)" + chr(35) + r"(?:0{6}|0{3})(?![0-9a-f])")


def _sanitize_svg_colors(svg: str) -> str:
    """Guarantee zero pure-white or pure-black leaks from any embedded figure SVG."""
    out = _RE_PURE_WHITE.sub(IVORY, svg)
    out = _RE_PURE_BLACK.sub(INK, out)
    return out


# ---------------------------------------------------------------------------
# Passenger Resolution & Character Building (Built-in Kit Integration)
# ---------------------------------------------------------------------------
def _build_lakshmana(uid: str, view: str, facing: int, em: str, unarmed: bool) -> Any:
    """Build Lakshmana (warm golden-wheat prince of Ayodhya) using native kit Figure."""
    import crayon_human as ch
    import myth_gods as mg
    import myth_regalia as mr

    v = "three_quarter" if view == "3/4" else view
    fc = facing
    if unarmed:
        arms = None
    else:
        if v == "side":
            near_s = "L" if fc > 0 else "R"
            far_s = "R" if fc > 0 else "L"
            arms = [
                ch.Arm(far_s, 58, 92, hand="fist", hold="dhanush"),
                ch.Arm(near_s, 18, 62, hand="open"),
            ]
        else:
            arms = [
                ch.Arm("L", 32, 146, hand="fist", hold="dhanush"),
                ch.Arm("R", 24, 38, hand="open"),
            ]
    fig = ch.Figure(
        uid,
        gender="male",
        pose="stand",
        skin="tan",
        hair="short",
        hair_color="black",
        build=1.02,
        headwear=None,
        lower="dhoti",
        lower_color=VERMILION,
        trim=GOLD_BRIGHT,
        upper="thread",
        jewelry=("earrings", "armlets", "bangles", "necklace"),
        expression=em,
        view=v,
        facing=fc,
        arms=arms,
        halo=False,
    )
    hw_i = len(fig.layers.get("headwear", []))
    mr.wear(fig, "kirita_makuta")
    if v == "side":
        hm, _ = mg._side_metrics(fig)
        mg._fit_headwear(
            fig,
            sx=0.88,
            sy=1.00,
            dx=4.0,
            dy=12.0,
            px=(hm["occ_x"] + hm["fore_x"]) * 0.5,
            py=646.0,
            start_idx=hw_i,
        )
    return fig


def _build_passenger(
    name: str,
    uid: str,
    view: str,
    facing: int,
    mode: str,
) -> Optional[Any]:
    """Instantiate a real built-in kit character for Pushpaka Vimana deck."""
    cname = str(name or "rama").strip().lower().replace("-", "_").replace(" ", "_")
    char_view = "3/4" if view == "3/4" else ("front" if view == "front" else "side")
    unarmed = mode != "battle_swoop"
    em = (
        "angry"
        if (mode == "battle_swoop" or cname == "ravana")
        else ("serene" if cname in ("sita", "rama", "vishnu", "lakshmi") else "calm")
    )
    if mode == "ayodhya_return" and cname != "ravana":
        em = "happy" if cname in ("hanuman", "lakshmana") else "serene"

    try:
        if cname == "lakshmana":
            return _build_lakshmana(uid=uid, view=char_view, facing=facing, em=em, unarmed=unarmed)
        if cname == "sita":
            import myth_devi
            return myth_devi.sita(uid=uid, em=em, view=char_view, facing=facing, halo=False, unarmed=True)
        if cname == "rama":
            import myth_gods
            return myth_gods.rama(uid=uid, em=em, view=char_view, facing=facing, halo=False, unarmed=unarmed)
        if cname == "hanuman":
            import myth_gods
            return myth_gods.hanuman(uid=uid, em=em, view=char_view, facing=facing, halo=False, unarmed=unarmed)
        if cname == "ravana":
            import myth_cast
            return myth_cast.ravana(
                uid=uid,
                em="angry" if mode == "battle_swoop" else "proud",
                view=char_view,
                facing=facing,
                halo=False,
                unarmed=unarmed,
            )
        if cname == "kubera":
            import myth_kubera
            return myth_kubera.kubera(uid=uid, em="calm", view=char_view, facing=facing, halo=False)

        # Fallback: resolve any other canon from kit_registry
        import kit_registry as kr
        builder = kr.get_character(cname)
        try:
            return builder(uid=uid, em=em, view=char_view, facing=facing, halo=False, unarmed=unarmed)
        except TypeError:
            try:
                return builder(uid=uid, view=char_view, facing=facing, halo=False)
            except TypeError:
                return builder(uid=uid)
    except Exception:
        try:
            import myth_gods
            return myth_gods.rama(uid=uid, em=em, view=char_view, facing=facing, halo=False, unarmed=True)
        except Exception:
            return None


def _place_and_extract(char_obj: Any, x: float, y: float, scale: float, flip: bool = False) -> str:
    if char_obj is None:
        return ""
    place_fn = getattr(char_obj, "place", None)
    if callable(place_fn):
        try:
            place_fn(x, y, scale=scale, flip=flip)
        except TypeError:
            try:
                place_fn(x, y, scale, flip)
            except TypeError:
                place_fn(x, y, scale)
    svg_fn = getattr(char_obj, "svg", None)
    raw = str(svg_fn()) if callable(svg_fn) else str(char_obj)
    return _sanitize_svg_colors(raw)


# ---------------------------------------------------------------------------
# Procedural SVG Helpers (Crayon Filter, Gradients, Vista, Sun-Shafts, Clouds)
# ---------------------------------------------------------------------------
def _build_defs(uid: str, mode: str, bg: str) -> str:
    bg_clean = _sanitize_svg_colors(bg or PARCHMENT)
    if mode == "ayodhya_return":
        sky_stops = (
            f'<stop offset="0%" stop-color="{SUNSET_TOP}"/>'
            f'<stop offset="44%" stop-color="{SUNSET_MID}"/>'
            f'<stop offset="78%" stop-color="{SUNSET_HORIZON}"/>'
            f'<stop offset="100%" stop-color="{PARCHMENT}"/>'
        )
    elif mode == "battle_swoop":
        sky_stops = (
            f'<stop offset="0%" stop-color="{STORM_TOP}"/>'
            f'<stop offset="50%" stop-color="{STORM_MID}"/>'
            f'<stop offset="100%" stop-color="{STORM_LOW}"/>'
        )
    elif mode == "divine_takeoff":
        sky_stops = (
            f'<stop offset="0%" stop-color="{GOLD_WARM}"/>'
            f'<stop offset="40%" stop-color="{GOLD_HIGHLIGHT}"/>'
            f'<stop offset="78%" stop-color="{IVORY}"/>'
            f'<stop offset="100%" stop-color="{PARCHMENT}"/>'
        )
    else:
        sky_stops = (
            f'<stop offset="0%" stop-color="{SUNSET_MID}"/>'
            f'<stop offset="32%" stop-color="{CLOUD_OCHRE}"/>'
            f'<stop offset="68%" stop-color="{bg_clean}"/>'
            f'<stop offset="100%" stop-color="{IVORY}"/>'
        )

    return f"""
  <defs>
    <filter id="crayon" x="-6%" y="-6%" width="112%" height="112%">
      <feTurbulence type="fractalNoise" baseFrequency="0.032" numOctaves="3" seed="7" result="noise"/>
      <feDisplacementMap in="SourceGraphic" in2="noise" scale="1.6" xChannelSelector="R" yChannelSelector="G"/>
    </filter>
    <filter id="{uid}_soft" x="-15%" y="-15%" width="130%" height="130%">
      <feGaussianBlur stdDeviation="5"/>
    </filter>
    <linearGradient id="{uid}_sky" x1="0" y1="0" x2="0" y2="1">
      {sky_stops}
    </linearGradient>
    <linearGradient id="{uid}_shaft_grad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{GOLD_SHEEN}" stop-opacity="0.46"/>
      <stop offset="48%" stop-color="{GOLD_HIGHLIGHT}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{SAFFRON}" stop-opacity="0.0"/>
    </linearGradient>
    <linearGradient id="{uid}_vista_haze" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{VISTA_HAZE if mode != 'battle_swoop' else STORM_LOW}" stop-opacity="0.0"/>
      <stop offset="42%" stop-color="{VISTA_HAZE if mode != 'battle_swoop' else STORM_LOW}" stop-opacity="0.54"/>
      <stop offset="100%" stop-color="{VISTA_HAZE if mode != 'battle_swoop' else STORM_TOP}" stop-opacity="0.0"/>
    </linearGradient>
    <linearGradient id="{uid}_river_grad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{VISTA_RIVER_GLINT}"/>
      <stop offset="55%" stop-color="{VISTA_RIVER}"/>
      <stop offset="100%" stop-color="{GOLD_WARM}"/>
    </linearGradient>
    <linearGradient id="{uid}_gold_v" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{GOLD_SHEEN}"/>
      <stop offset="30%" stop-color="{GOLD_BRIGHT}"/>
      <stop offset="74%" stop-color="{GOLD_ANTIQUE}"/>
      <stop offset="100%" stop-color="{GOLD_DEEP}"/>
    </linearGradient>
    <linearGradient id="{uid}_gold_h" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{GOLD_DEEP}"/>
      <stop offset="26%" stop-color="{GOLD_BRIGHT}"/>
      <stop offset="64%" stop-color="{GOLD_HIGHLIGHT}"/>
      <stop offset="100%" stop-color="{GOLD_ANTIQUE}"/>
    </linearGradient>
    <linearGradient id="{uid}_pillar_front" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{GOLD_DEEP}"/>
      <stop offset="22%" stop-color="{GOLD_BRIGHT}"/>
      <stop offset="48%" stop-color="{GOLD_SHEEN}"/>
      <stop offset="78%" stop-color="{GOLD_ANTIQUE}"/>
      <stop offset="100%" stop-color="{BRONZE_DEEP}"/>
    </linearGradient>
    <linearGradient id="{uid}_pillar_back" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{BRONZE_DEEP}"/>
      <stop offset="45%" stop-color="{GOLD_ANTIQUE}"/>
      <stop offset="100%" stop-color="{BRONZE_DEEP}"/>
    </linearGradient>
    <linearGradient id="{uid}_interior" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{CRIMSON_DEEP}" stop-opacity="0.72"/>
      <stop offset="50%" stop-color="{UMBER}" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="{GOLD_WARM}" stop-opacity="0.22"/>
    </linearGradient>
    <radialGradient id="{uid}_pavilion_glow" cx="50%" cy="46%" r="54%">
      <stop offset="0%" stop-color="{GOLD_SHEEN}" stop-opacity="0.40"/>
      <stop offset="58%" stop-color="{GOLD_WARM}" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="{SAFFRON}" stop-opacity="0.0"/>
    </radialGradient>
    <linearGradient id="{uid}_pavilion_warmth" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{GOLD_HIGHLIGHT}" stop-opacity="0.16"/>
      <stop offset="60%" stop-color="{MARIGOLD}" stop-opacity="0.11"/>
      <stop offset="100%" stop-color="{SAFFRON}" stop-opacity="0.06"/>
    </linearGradient>
    <linearGradient id="{uid}_hull_grad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{GOLD_BRIGHT}"/>
      <stop offset="46%" stop-color="{GOLD_ANTIQUE}"/>
      <stop offset="100%" stop-color="{BRONZE}"/>
    </linearGradient>
    <linearGradient id="{uid}_lotus_petal" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{LOTUS_PINK}"/>
      <stop offset="55%" stop-color="{LOTUS_ROSE}"/>
      <stop offset="100%" stop-color="{VERMILION_DEEP}"/>
    </linearGradient>
    <linearGradient id="{uid}_velvet" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{VERMILION}"/>
      <stop offset="65%" stop-color="{CRIMSON_VELVET}"/>
      <stop offset="100%" stop-color="{CRIMSON_DEEP}"/>
    </linearGradient>
    <linearGradient id="{uid}_wing_grad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{GOLD_SHEEN}"/>
      <stop offset="38%" stop-color="{GOLD_BRIGHT}"/>
      <stop offset="78%" stop-color="{GOLD_ANTIQUE}"/>
      <stop offset="100%" stop-color="{GOLD_DEEP}"/>
    </linearGradient>
    <linearGradient id="{uid}_wing_back" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{GOLD_WARM}"/>
      <stop offset="55%" stop-color="{GOLD_ANTIQUE}"/>
      <stop offset="100%" stop-color="{BRONZE}"/>
    </linearGradient>
    <radialGradient id="{uid}_aura" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{GOLD_SHEEN}" stop-opacity="0.86"/>
      <stop offset="48%" stop-color="{GOLD_BRIGHT}" stop-opacity="0.44"/>
      <stop offset="100%" stop-color="{SAFFRON}" stop-opacity="0.0"/>
    </radialGradient>
    <radialGradient id="{uid}_sun" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{IVORY}" stop-opacity="0.96"/>
      <stop offset="42%" stop-color="{GOLD_HIGHLIGHT}" stop-opacity="0.68"/>
      <stop offset="100%" stop-color="{SAFFRON}" stop-opacity="0.0"/>
    </radialGradient>
    <linearGradient id="{uid}_cloud_grad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{IVORY}"/>
      <stop offset="48%" stop-color="{CUMULUS_BODY}"/>
      <stop offset="82%" stop-color="{CLOUD_OCHRE}"/>
      <stop offset="100%" stop-color="{CUMULUS_BELLY}"/>
    </linearGradient>
    <linearGradient id="{uid}_cloud_prop" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{GOLD_SHEEN}"/>
      <stop offset="36%" stop-color="{IVORY}"/>
      <stop offset="76%" stop-color="{CUMULUS_BODY}"/>
      <stop offset="100%" stop-color="{CUMULUS_BELLY}"/>
    </linearGradient>
    <linearGradient id="{uid}_cloud_storm" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{CLOUD_OCHRE}"/>
      <stop offset="58%" stop-color="{CLOUD_SHADE}"/>
      <stop offset="100%" stop-color="{STORM_MID}"/>
    </linearGradient>
    <filter id="{uid}_shadow_blur" x="-28%" y="-28%" width="156%" height="156%">
      <feGaussianBlur stdDeviation="5.5"/>
    </filter>
    <radialGradient id="{uid}_dome_radial" cx="42%" cy="38%" r="58%">
      <stop offset="0%" stop-color="{GOLD_SHEEN}"/>
      <stop offset="32%" stop-color="{GOLD_BRIGHT}"/>
      <stop offset="68%" stop-color="{GOLD_WARM}"/>
      <stop offset="90%" stop-color="{GOLD_ANTIQUE}"/>
      <stop offset="100%" stop-color="{GOLD_DEEP}"/>
    </radialGradient>
    <radialGradient id="{uid}_vortex_glow" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{GOLD_SHEEN}" stop-opacity="0.88"/>
      <stop offset="38%" stop-color="{GOLD_BRIGHT}" stop-opacity="0.54"/>
      <stop offset="72%" stop-color="{SAFFRON}" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="{SAFFRON}" stop-opacity="0.0"/>
    </radialGradient>
    <linearGradient id="{uid}_be_ground" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{STORM_TOP if mode == 'battle_swoop' else (SUNSET_MID if mode == 'ayodhya_return' else (GOLD_HIGHLIGHT if mode == 'divine_takeoff' else VISTA_HILLS_FAR))}"/>
      <stop offset="50%" stop-color="{STORM_MID if mode == 'battle_swoop' else (VISTA_HILLS_MID if mode == 'ayodhya_return' else (SUNSET_HORIZON if mode == 'divine_takeoff' else VISTA_FOREST))}"/>
      <stop offset="100%" stop-color="{VISTA_HILLS_STORM if mode == 'battle_swoop' else (VISTA_FOREST_DEEP if mode != 'divine_takeoff' else VISTA_HILLS_FAR)}"/>
    </linearGradient>
  </defs>"""


def _cloud_puff(cx: float, cy: float, rx: float, ry: float, fill: str, stroke: str, opacity: float = 0.92) -> str:
    """Warm hand-drawn crayon cloud bank with scalloped domes, sunlit rim, and warm belly."""
    x0 = cx - rx
    x1 = cx + rx
    d = (
        f"M {x0:.1f} {cy + ry * 0.35:.1f} "
        f"C {x0 - rx * 0.14:.1f} {cy - ry * 0.12:.1f}, {cx - rx * 0.65:.1f} {cy - ry * 0.58:.1f}, {cx - rx * 0.42:.1f} {cy - ry * 0.45:.1f} "
        f"C {cx - rx * 0.30:.1f} {cy - ry * 1.05:.1f}, {cx + rx * 0.12:.1f} {cy - ry * 1.12:.1f}, {cx + rx * 0.25:.1f} {cy - ry * 0.55:.1f} "
        f"C {cx + rx * 0.52:.1f} {cy - ry * 0.78:.1f}, {x1 + rx * 0.10:.1f} {cy - ry * 0.22:.1f}, {x1:.1f} {cy + ry * 0.35:.1f} "
        f"Q {cx:.1f} {cy + ry * 0.52:.1f} {x0:.1f} {cy + ry * 0.35:.1f} Z"
    )
    rim_d = (
        f"M {cx - rx * 0.42:.1f} {cy - ry * 0.42:.1f} "
        f"C {cx - rx * 0.28:.1f} {cy - ry * 0.96:.1f}, {cx + rx * 0.10:.1f} {cy - ry * 1.02:.1f}, {cx + rx * 0.22:.1f} {cy - ry * 0.52:.1f}"
    )
    return (
        f'<g opacity="{opacity:.2f}">'
        f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="2.2" stroke-linejoin="round"/>'
        f'<path d="{rim_d}" fill="none" stroke="{CUMULUS_GOLD_RIM}" stroke-width="2.4" stroke-linecap="round" opacity="0.72"/>'
        f"</g>"
    )


def _cumulus_cushion_bank(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    fill: str,
    stroke: str,
    rim_col: str = CUMULUS_GOLD_RIM,
    belly_col: str = CUMULUS_BELLY,
    opacity: float = 0.95,
) -> str:
    """Lush multi-lobed billowing cumulus cloud cushion with sunlit golden rim and warm shadow belly."""
    x0 = cx - rx
    x1 = cx + rx
    body_d = (
        f"M {x0:.1f} {cy + ry * 0.28:.1f} "
        f"C {x0 - rx * 0.14:.1f} {cy - ry * 0.20:.1f}, {cx - rx * 0.78:.1f} {cy - ry * 0.72:.1f}, {cx - rx * 0.52:.1f} {cy - ry * 0.52:.1f} "
        f"C {cx - rx * 0.44:.1f} {cy - ry * 1.10:.1f}, {cx - rx * 0.08:.1f} {cy - ry * 1.24:.1f}, {cx + rx * 0.04:.1f} {cy - ry * 0.78:.1f} "
        f"C {cx + rx * 0.18:.1f} {cy - ry * 1.16:.1f}, {cx + rx * 0.56:.1f} {cy - ry * 0.96:.1f}, {cx + rx * 0.58:.1f} {cy - ry * 0.44:.1f} "
        f"C {cx + rx * 0.84:.1f} {cy - ry * 0.54:.1f}, {x1 + rx * 0.12:.1f} {cy - ry * 0.10:.1f}, {x1:.1f} {cy + ry * 0.28:.1f} "
        f"C {cx + rx * 0.60:.1f} {cy + ry * 0.56:.1f}, {cx - rx * 0.60:.1f} {cy + ry * 0.56:.1f}, {x0:.1f} {cy + ry * 0.28:.1f} Z"
    )
    belly_d = (
        f"M {cx - rx * 0.86:.1f} {cy + ry * 0.18:.1f} "
        f"Q {cx - rx * 0.32:.1f} {cy + ry * 0.46:.1f} {cx:.1f} {cy + ry * 0.34:.1f} "
        f"Q {cx + rx * 0.38:.1f} {cy + ry * 0.48:.1f} {cx + rx * 0.86:.1f} {cy + ry * 0.18:.1f} "
        f"C {cx + rx * 0.58:.1f} {cy + ry * 0.52:.1f}, {cx - rx * 0.58:.1f} {cy + ry * 0.52:.1f}, {cx - rx * 0.86:.1f} {cy + ry * 0.18:.1f} Z"
    )
    rim_1 = (
        f"M {cx - rx * 0.48:.1f} {cy - ry * 0.52:.1f} "
        f"C {cx - rx * 0.38:.1f} {cy - ry * 1.00:.1f}, {cx - rx * 0.08:.1f} {cy - ry * 1.12:.1f}, {cx + rx * 0.02:.1f} {cy - ry * 0.74:.1f}"
    )
    rim_2 = (
        f"M {cx + rx * 0.12:.1f} {cy - ry * 0.78:.1f} "
        f"C {cx + rx * 0.24:.1f} {cy - ry * 1.04:.1f}, {cx + rx * 0.52:.1f} {cy - ry * 0.88:.1f}, {cx + rx * 0.54:.1f} {cy - ry * 0.44:.1f}"
    )
    inner_puff = (
        f"M {cx - rx * 0.54:.1f} {cy + ry * 0.02:.1f} "
        f"Q {cx - rx * 0.28:.1f} {cy - ry * 0.28:.1f} {cx - rx * 0.06:.1f} {cy - ry * 0.02:.1f} "
        f"M {cx + rx * 0.06:.1f} {cy + ry * 0.04:.1f} "
        f"Q {cx + rx * 0.34:.1f} {cy - ry * 0.26:.1f} {cx + rx * 0.56:.1f} {cy + ry * 0.02:.1f}"
    )
    return (
        f'<g opacity="{opacity:.2f}">'
        f'<path d="{body_d}" fill="{fill}" stroke="{stroke}" stroke-width="2.3" stroke-linejoin="round"/>'
        f'<path d="{belly_d}" fill="{belly_col}" opacity="0.58"/>'
        f'<path d="{rim_1}" fill="none" stroke="{rim_col}" stroke-width="3.2" stroke-linecap="round" opacity="0.86"/>'
        f'<path d="{rim_2}" fill="none" stroke="{rim_col}" stroke-width="2.6" stroke-linecap="round" opacity="0.82"/>'
        f'<path d="{inner_puff}" fill="none" stroke="{CUMULUS_SHADOW}" stroke-width="1.6" stroke-linecap="round" opacity="0.52"/>'
        f"</g>"
    )


def _cloud_scroll_curl(
    cx: float,
    cy: float,
    scale: float,
    flip_x: int,
    fill: str,
    rim_stroke: str,
    opacity: float = 0.88,
) -> str:
    """Traditional celestial curling cloud-scroll (*megha-lata*) motif for propulsion trails."""
    sx = flip_x * scale
    sy = scale
    return (
        f'<g transform="translate({cx:.1f} {cy:.1f}) scale({sx:.3f} {sy:.3f})" opacity="{opacity:.2f}">'
        f'<path d="M -52 10 C -56 -8, -36 -22, -16 -14 C -8 -30, 18 -32, 28 -14 '
        f'C 42 -18, 56 -6, 52 8 C 48 18, 34 22, 22 18 C 8 24, -18 24, -34 18 '
        f'C -44 20, -50 16, -52 10 Z" '
        f'fill="{fill}" stroke="{rim_stroke}" stroke-width="2.2" stroke-linejoin="round"/>'
        f'<path d="M -32 6 C -26 -6, -12 -6, -10 2 C -8 9, -18 11, -20 5 '
        f'M 8 4 C 14 -10, 32 -8, 34 2 C 36 10, 24 12, 21 6" '
        f'fill="none" stroke="{GOLD_ANTIQUE}" stroke-width="2.0" stroke-linecap="round" opacity="0.82"/>'
        f"</g>"
    )


def _distant_palace_cluster(cx: float, base_y: float, scale: float, storm: bool) -> str:
    """Distant multi-spire Ayodhya (or Lanka citadel) palace silhouette far below in aerial vista."""
    wall_col = VISTA_HILLS_STORM if storm else VISTA_PALACE_SHADE
    spire_col = GOLD_ANTIQUE if storm else VISTA_PALACE_GOLD
    stroke_col = INK_SOFT if storm else UMBER
    return (
        f'<g transform="translate({cx:.1f} {base_y:.1f}) scale({scale:.3f})" opacity="0.86">'
        # Terraced fortress/palace plinth walls
        f'<path d="M -92 0 L -86 -20 L 86 -20 L 92 0 Z" fill="{wall_col}" stroke="{stroke_col}" stroke-width="1.6"/>'
        f'<rect x="-66" y="-34" width="132" height="15" rx="2" fill="{spire_col}" stroke="{stroke_col}" stroke-width="1.4"/>'
        # Central grand temple shikhara spire
        f'<path d="M -20 -34 C -18 -56, -8 -74, 0 -82 C 8 -74, 18 -56, 20 -34 Z" '
        f'fill="{spire_col}" stroke="{stroke_col}" stroke-width="1.5"/>'
        f'<circle cx="0" cy="-85" r="3.0" fill="{GOLD_SHEEN}"/>'
        # Twin flanking mandapa domes
        f'<path d="M -54 -34 C -52 -50, -44 -60, -38 -64 C -32 -60, -24 -50, -22 -34 Z" '
        f'fill="{spire_col}" stroke="{stroke_col}" stroke-width="1.4"/>'
        f'<path d="M 22 -34 C 24 -50, 32 -60, 38 -64 C 44 -60, 52 -50, 54 -34 Z" '
        f'fill="{spire_col}" stroke="{stroke_col}" stroke-width="1.4"/>'
        # Outer watch-turret shikharas
        f'<path d="M -82 -20 L -76 -48 L -70 -20 Z M 70 -20 L 76 -48 L 82 -20 Z" '
        f'fill="{wall_col}" stroke="{stroke_col}" stroke-width="1.3"/>'
        # Tiny sunlit courtyard archways
        f'<path d="M -42 -10 C -42 -16, -34 -16, -34 -10 Z M -6 -10 C -6 -18, 6 -18, 6 -10 Z '
        f'M 34 -10 C 34 -16, 42 -16, 42 -10 Z" fill="{UMBER}" opacity="0.65"/>'
        f"</g>"
    )


def _distant_aerial_vista(
    uid: str,
    mode: str,
    perspective: str,
    phase: float,
    direction: int,
    W: float,
    H: float,
) -> str:
    """Multi-plane distant earth, winding sunlit river, olive valleys, and palace spires far below."""
    storm = mode == "battle_swoop"
    far_hill = VISTA_HILLS_STORM if storm else VISTA_HILLS_FAR
    mid_hill = STORM_TOP if storm else VISTA_HILLS_MID
    valley_col = UMBER if storm else VISTA_FOREST
    valley_deep = INK_SOFT if storm else VISTA_FOREST_DEEP
    stroke_soft = INK_SOFT if storm else UMBER

    # Horizon height adapts to aerial camera angle
    if perspective == "high_angle_chase":
        h_y = H * 0.45
        p_speed = 110.0
    elif perspective == "low_sky_soar":
        h_y = H * 0.77
        p_speed = 46.0
    elif perspective == "front_approach":
        h_y = H * 0.67
        p_speed = 32.0
    else:  # aerial_34_hero
        h_y = H * 0.62
        p_speed = 64.0

    sx_far = -direction * phase * (p_speed * 0.32) if perspective != "front_approach" else 0.0
    sx_mid = -direction * phase * (p_speed * 0.68) if perspective != "front_approach" else 0.0
    parts: List[str] = []

    # Plane 1: Far distant misty mountain ridge
    far_d = (
        f"M {-120 + sx_far:.1f} {H:.1f} L {-120 + sx_far:.1f} {h_y + 24:.1f} "
        f"Q {W * 0.14 + sx_far:.1f} {h_y - 26:.1f} {W * 0.32 + sx_far:.1f} {h_y + 12:.1f} "
        f"Q {W * 0.52 + sx_far:.1f} {h_y - 34:.1f} {W * 0.74 + sx_far:.1f} {h_y + 8:.1f} "
        f"Q {W * 0.92 + sx_far:.1f} {h_y - 22:.1f} {W + 180 + sx_far:.1f} {h_y + 18:.1f} "
        f"L {W + 180 + sx_far:.1f} {H:.1f} Z"
    )
    parts.append(f'<path d="{far_d}" fill="{far_hill}" stroke="{stroke_soft}" stroke-width="1.4" opacity="0.62"/>')

    # Plane 2: Mid foothills & warm terraced earth
    mid_y = h_y + (H - h_y) * 0.24
    mid_d = (
        f"M {-160 + sx_mid:.1f} {H:.1f} L {-160 + sx_mid:.1f} {mid_y + 14:.1f} "
        f"C {W * 0.18 + sx_mid:.1f} {mid_y - 22:.1f}, {W * 0.36 + sx_mid:.1f} {mid_y + 28:.1f}, {W * 0.55 + sx_mid:.1f} {mid_y + 4:.1f} "
        f"C {W * 0.76 + sx_mid:.1f} {mid_y - 20:.1f}, {W * 0.94 + sx_mid:.1f} {mid_y + 20:.1f}, {W + 220 + sx_mid:.1f} {mid_y + 6:.1f} "
        f"L {W + 220 + sx_mid:.1f} {H:.1f} Z"
    )
    parts.append(f'<path d="{mid_d}" fill="{mid_hill}" opacity="0.72"/>')

    # Plane 3: Warm olive-sage river valley plains
    val_y = h_y + (H - h_y) * 0.42
    val_d = (
        f"M 0 {H:.1f} L 0 {val_y + 12:.1f} "
        f"Q {W * 0.28:.1f} {val_y - 12:.1f} {W * 0.54:.1f} {val_y + 14:.1f} "
        f"Q {W * 0.80:.1f} {val_y + 32:.1f} {W:.1f} {val_y + 4:.1f} "
        f"L {W:.1f} {H:.1f} Z"
    )
    parts.append(f'<path d="{val_d}" fill="{valley_col}" opacity="0.74"/>')

    # Winding sunlit sacred Sarayu river ribbon meandering from horizon toward foreground
    if perspective == "front_approach":
        river_d = (
            f"M {W * 0.48:.1f} {mid_y + 6:.1f} "
            f"C {W * 0.44:.1f} {val_y + 18:.1f}, {W * 0.58:.1f} {H * 0.84:.1f}, {W * 0.38:.1f} {H + 8:.1f} "
            f"L {W * 0.64:.1f} {H + 8:.1f} "
            f"C {W * 0.64:.1f} {H * 0.84:.1f}, {W * 0.52:.1f} {val_y + 18:.1f}, {W * 0.52:.1f} {mid_y + 6:.1f} Z"
        )
    elif perspective == "high_angle_chase":
        river_d = (
            f"M {W * 0.72 + sx_mid * 0.5:.1f} {mid_y - 4:.1f} "
            f"C {W * 0.52 + sx_mid * 0.7:.1f} {H * 0.62:.1f}, {W * 0.68 + sx_mid * 0.8:.1f} {H * 0.76:.1f}, {W * 0.26 + sx_mid:.1f} {H + 10:.1f} "
            f"L {W * 0.48 + sx_mid:.1f} {H + 10:.1f} "
            f"C {W * 0.80 + sx_mid * 0.8:.1f} {H * 0.76:.1f}, {W * 0.62 + sx_mid * 0.7:.1f} {H * 0.62:.1f}, {W * 0.78 + sx_mid * 0.5:.1f} {mid_y - 4:.1f} Z"
        )
    else:
        river_d = (
            f"M {W * 0.68 + sx_mid * 0.45:.1f} {mid_y + 6:.1f} "
            f"C {W * 0.48 + sx_mid * 0.6:.1f} {val_y + 14:.1f}, {W * 0.62 + sx_mid * 0.7:.1f} {H * 0.86:.1f}, {W * 0.22 + sx_mid * 0.9:.1f} {H + 8:.1f} "
            f"L {W * 0.42 + sx_mid * 0.9:.1f} {H + 8:.1f} "
            f"C {W * 0.72 + sx_mid * 0.7:.1f} {H * 0.86:.1f}, {W * 0.56 + sx_mid * 0.6:.1f} {val_y + 14:.1f}, {W * 0.74 + sx_mid * 0.45:.1f} {mid_y + 6:.1f} Z"
        )
    parts.append(
        f'<path d="{river_d}" fill="url(#{uid}_river_grad)" stroke="{GOLD_ANTIQUE}" '
        f'stroke-width="1.3" opacity="{0.62 if storm else 0.84:.2f}"/>'
    )

    # Shimmering warm river glints
    for gi in range(6):
        gt = (phase * 0.8 + gi * 0.165) % 1.0
        gx = W * (0.28 + gi * 0.09) + sx_mid * 0.4
        gy = val_y + 16.0 + gt * (H - val_y - 26.0)
        gw = 14.0 + (gi % 3) * 10.0
        parts.append(
            f'<line x1="{gx:.1f}" y1="{gy:.1f}" x2="{gx + gw:.1f}" y2="{gy:.1f}" '
            f'stroke="{VISTA_RIVER_GLINT}" stroke-width="2.2" stroke-linecap="round" opacity="0.65"/>'
        )

    # Distant golden Ayodhya palace / Lanka citadel silhouette perched above the river bend
    if perspective == "low_sky_soar":
        px = W * (0.76 if direction > 0 else 0.24) + sx_far * 0.7
        parts.append(_distant_palace_cluster(px, mid_y + 10.0, 0.56 * (W / 1280.0), storm))
    elif perspective == "front_approach":
        parts.append(_distant_palace_cluster(W * 0.20, mid_y + 12.0, 0.62 * (W / 1280.0), storm))
        parts.append(_distant_palace_cluster(W * 0.80, mid_y + 12.0, 0.62 * (W / 1280.0), storm))
    elif perspective == "high_angle_chase":
        px = W * (0.78 if direction > 0 else 0.22) + sx_mid * 0.55
        parts.append(_distant_palace_cluster(px, mid_y + 22.0, 0.82 * (W / 1280.0), storm))
    else:  # aerial_34_hero
        px = W * (0.83 if direction > 0 else 0.17) + sx_far * 0.5
        parts.append(_distant_palace_cluster(px, mid_y + 10.0, 0.80 * (W / 1280.0), storm))

    # Subtle tree-grove cluster scallops along river banks
    for ti in range(7):
        tx = ((W * (0.08 + ti * 0.15) + sx_mid * 0.85) % (W + 120.0)) - 60.0
        ty = val_y + 24.0 + (ti % 3) * 18.0
        parts.append(
            f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="{26 + (ti % 3) * 9:.1f}" ry="10.0" '
            f'fill="{valley_deep}" opacity="0.45"/>'
        )

    # Warm atmospheric aerial haze band softly blending the distant earth into the sky
    parts.append(
        f'<rect x="0" y="{h_y - 36:.1f}" width="{W:.0f}" height="{(H - h_y) * 0.62 + 36:.1f}" '
        f'fill="url(#{uid}_vista_haze)"/>'
    )
    return "\n".join(parts)


def _golden_sun_shafts(
    uid: str,
    mode: str,
    perspective: str,
    phase: float,
    direction: int,
    W: float,
    H: float,
    foreground: bool = False,
) -> str:
    """Volumetric golden sun-shaft glow slicing diagonally across the warm crayon sky."""
    parts: List[str] = []
    if perspective == "front_approach":
        origin_x = W * 0.50
        origin_y = -H * 0.10
        shaft_angles = (-28.0, -14.0, 0.0, 14.0, 28.0)
        base_op = 0.28 if foreground else 0.52
    else:
        origin_x = W * (0.82 if direction > 0 else 0.18)
        origin_y = -H * 0.08
        shaft_angles = (-12.0, -24.0, -36.0, -48.0, -60.0) if direction > 0 else (12.0, 24.0, 36.0, 48.0, 60.0)
        base_op = 0.22 if foreground else 0.48

    if mode == "battle_swoop":
        base_op *= 0.52
    elif mode in ("ayodhya_return", "divine_takeoff"):
        base_op *= 1.18

    shimmer = 0.88 + 0.12 * math.sin(phase * math.tau)
    for idx, deg in enumerate(shaft_angles):
        if foreground and idx % 2 == 1:
            continue
        ang = math.radians(90.0 + deg + math.sin(phase * math.tau + idx * 0.7) * 1.2)
        half_w_top = 18.0 + (idx % 3) * 9.0
        half_w_bot = 68.0 + (idx % 3) * 26.0
        dist = H * 1.28
        dx = math.cos(ang) * dist
        dy = math.sin(ang) * dist
        nx = -math.sin(ang)
        ny = math.cos(ang)
        p1 = (origin_x - nx * half_w_top, origin_y - ny * half_w_top)
        p2 = (origin_x + nx * half_w_top, origin_y + ny * half_w_top)
        p3 = (origin_x + dx + nx * half_w_bot, origin_y + dy + ny * half_w_bot)
        p4 = (origin_x + dx - nx * half_w_bot, origin_y + dy - ny * half_w_bot)
        op = base_op * shimmer * (0.82 if idx % 2 == 0 else 0.62)
        parts.append(
            f'<polygon points="{p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f} '
            f'{p3[0]:.1f},{p3[1]:.1f} {p4[0]:.1f},{p4[1]:.1f}" '
            f'fill="url(#{uid}_shaft_grad)" opacity="{op:.2f}"/>'
        )
    return "\n".join(parts)


def _sky_and_far_clouds(
    uid: str,
    mode: str,
    perspective: str,
    phase: float,
    direction: int,
    W: float,
    H: float,
) -> str:
    parts: List[str] = [f'<rect x="0" y="0" width="{W:.0f}" height="{H:.0f}" fill="url(#{uid}_sky)"/>']

    # Warm glowing sun disc & radiant halo
    if mode == "ayodhya_return":
        sun_x = W * (0.78 if direction > 0 else 0.22)
        sun_y = H * (0.30 if perspective == "low_sky_soar" else 0.36)
        parts.append(f'<circle cx="{sun_x:.1f}" cy="{sun_y:.1f}" r="{H * 0.38:.1f}" fill="url(#{uid}_sun)"/>')
        parts.append(
            f'<circle cx="{sun_x:.1f}" cy="{sun_y:.1f}" r="{H * 0.125:.1f}" '
            f'fill="{SUN_DISC}" stroke="{GOLD_BRIGHT}" stroke-width="2.5" opacity="0.92"/>'
        )
    elif mode in ("royal_cruise", "divine_takeoff"):
        sun_x = W * (0.50 if perspective == "front_approach" else (0.80 if direction > 0 else 0.20))
        sun_y = H * (0.24 if perspective == "low_sky_soar" else 0.28)
        parts.append(f'<circle cx="{sun_x:.1f}" cy="{sun_y:.1f}" r="{H * 0.34:.1f}" fill="url(#{uid}_sun)" opacity="0.72"/>')
    elif mode == "battle_swoop":
        bolt_alpha = 0.55 + 0.35 * abs(math.sin(phase * math.tau * 2.0))
        for bx, by, sc in [(W * 0.12, H * 0.04, 1.0), (W * 0.88, H * 0.06, -0.95)]:
            d = (
                f"M {bx:.1f} {by:.1f} L {bx + 14 * sc:.1f} {by + 36:.1f} "
                f"L {bx - 8 * sc:.1f} {by + 48:.1f} L {bx + 18 * sc:.1f} {by + 96:.1f} "
                f"L {bx + 2 * sc:.1f} {by + 108:.1f} L {bx + 26 * sc:.1f} {by + 158:.1f}"
            )
            branch = f"M {bx + 18 * sc:.1f} {by + 96:.1f} L {bx + 44 * sc:.1f} {by + 124:.1f}"
            parts.append(
                f'<path d="{d}" fill="none" stroke="{SAFFRON}" stroke-width="7.5" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="{bolt_alpha * 0.35:.2f}"/>'
            )
            parts.append(
                f'<path d="{d} {branch}" fill="none" stroke="{THUNDER_GOLD}" stroke-width="3.2" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="{bolt_alpha:.2f}"/>'
            )
            parts.append(
                f'<path d="{d}" fill="none" stroke="{IVORY}" stroke-width="1.3" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="{bolt_alpha:.2f}"/>'
            )

    # Multi-plane distant earth, winding river, and palace spires far below
    parts.append(_distant_aerial_vista(uid, mode, perspective, phase, direction, W, H))

    # Volumetric golden sun-shafts slicing across sky & distant vista
    parts.append(_golden_sun_shafts(uid, mode, perspective, phase, direction, W, H, foreground=False))

    cloud_fill = f"url(#{uid}_cloud_storm)" if mode == "battle_swoop" else f"url(#{uid}_cloud_grad)"
    cloud_stroke = UMBER if mode == "battle_swoop" else CLOUD_DEEP
    rim_col = THUNDER_GOLD if mode == "battle_swoop" else CUMULUS_GOLD_RIM
    belly_col = STORM_MID if mode == "battle_swoop" else CUMULUS_BELLY
    speed = 260.0 if mode == "battle_swoop" else (140.0 if mode == "divine_takeoff" else 110.0)
    shift_x = -direction * phase * speed if perspective != "front_approach" else 0.0
    shift_y = (phase * 85.0) if mode == "divine_takeoff" else 0.0

    # High-altitude distant clouds + lush mid-sky cumulus deck
    far_clouds = [
        (0.14, 0.20, 134, 42, 0.76),
        (0.49, 0.14, 162, 46, 0.70),
        (0.85, 0.24, 148, 44, 0.78),
    ]
    for fx, fy, rx, ry, op in far_clouds:
        cx = ((fx * W + shift_x * 0.65) % (W + 320.0)) - 160.0
        cy = fy * H + (shift_y * 0.35 if mode == "divine_takeoff" else 0.0)
        parts.append(_cloud_puff(cx, cy, rx * (W / 1280.0), ry * (H / 720.0), cloud_fill, cloud_stroke, op))

    # Billowing mid-plane cumulus sea flanking the Vimana's flight corridor
    mid_y_off = -0.06 if perspective == "high_angle_chase" else (0.04 if perspective == "low_sky_soar" else 0.0)
    mid_cumulus = [
        (0.16, 0.74 + mid_y_off, 215, 62, 0.88),
        (0.54, 0.78 + mid_y_off, 240, 68, 0.86),
        (0.88, 0.72 + mid_y_off, 210, 60, 0.88),
    ]
    for fx, fy, rx, ry, op in mid_cumulus:
        cx = ((fx * W + shift_x) % (W + 420.0)) - 210.0
        cy = fy * H + (shift_y * 0.45 if mode == "divine_takeoff" else 0.0)
        parts.append(
            _cumulus_cushion_bank(
                cx, cy, rx * (W / 1280.0), ry * (H / 720.0),
                cloud_fill, cloud_stroke, rim_col=rim_col, belly_col=belly_col, opacity=op,
            )
        )

    return "\n".join(parts)


def _foreground_clouds_and_slipstreams(
    uid: str,
    mode: str,
    view: str,
    perspective: str,
    phase: float,
    direction: int,
    W: float,
    H: float,
) -> str:
    """Near parting cumulus banks, trailing warm-gold wind slipstreams, vayu curls, and sun-shaft kiss."""
    parts: List[str] = []
    cloud_fill = f"url(#{uid}_cloud_storm)" if mode == "battle_swoop" else f"url(#{uid}_cloud_grad)"
    cloud_stroke = INK_SOFT if mode == "battle_swoop" else CLOUD_DEEP
    rim_col = THUNDER_GOLD if mode == "battle_swoop" else CUMULUS_GOLD_RIM
    belly_col = STORM_MID if mode == "battle_swoop" else CUMULUS_BELLY

    # Multi-layered trailing warm-gold wind slipstreams
    n_streams = 16 if mode == "battle_swoop" else (12 if perspective == "high_angle_chase" else 10)
    outer_col = SAFFRON if mode == "battle_swoop" else GOLD_BRIGHT
    inner_col = THUNDER_GOLD if mode == "battle_swoop" else (GOLD_SHEEN if mode == "ayodhya_return" else IVORY)
    for i in range(n_streams):
        t = (phase * (2.2 if mode == "battle_swoop" else 1.3) + i * 0.157) % 1.0
        if view == "front":
            ang = math.radians(-155 + (i / max(1, n_streams - 1)) * 310)
            r0 = 152.0 + t * 245.0
            r1 = r0 + (104.0 if mode == "battle_swoop" else 68.0)
            x0 = W * 0.5 + math.cos(ang) * r0
            y0 = H * 0.52 + math.sin(ang) * r0 * 0.62
            x1 = W * 0.5 + math.cos(ang) * r1
            y1 = H * 0.52 + math.sin(ang) * r1 * 0.62
            op = 0.72 * (1.0 - t)
            parts.append(
                f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
                f'stroke="{outer_col}" stroke-width="{6.4 if mode == "battle_swoop" else 4.6:.1f}" '
                f'stroke-linecap="round" opacity="{op * 0.45:.2f}"/>'
                f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
                f'stroke="{inner_col}" stroke-width="{2.6 if mode == "battle_swoop" else 1.9:.1f}" '
                f'stroke-linecap="round" opacity="{op:.2f}"/>'
            )
        else:
            y_base = H * (0.08 + ((i * 0.16) % 0.24) if i % 2 == 0 else (0.69 + ((i * 0.14) % 0.23)))
            length = (205.0 + (i % 4) * 54.0) if (mode == "battle_swoop" or perspective == "high_angle_chase") else (130.0 + (i % 3) * 42.0)
            if direction > 0:
                x0 = W * (1.14 - t * 1.38)
                x1 = x0 + length
            else:
                x0 = W * (-0.14 + t * 1.38)
                x1 = x0 - length
            if mode == "divine_takeoff":
                dy_slope = -length * 0.22
            elif mode == "battle_swoop" or perspective == "high_angle_chase":
                dy_slope = length * 0.16
            else:
                dy_slope = -length * 0.04 if perspective == "low_sky_soar" else 0.0
            mx = (x0 + x1) * 0.5
            my = y_base + dy_slope * 0.5 + math.sin(phase * math.tau + i) * 6.5
            d_stream = f"M {x0:.1f} {y_base:.1f} Q {mx:.1f} {my:.1f} {x1:.1f} {y_base + dy_slope:.1f}"
            curl_d = ""
            if i % 3 == 0:
                cx_t = x1
                cy_t = y_base + dy_slope
                sgn = 1 if direction > 0 else -1
                curl_d = (
                    f" C {cx_t + 16 * sgn:.1f} {cy_t - 4:.1f}, {cx_t + 18 * sgn:.1f} {cy_t - 18:.1f}, "
                    f"{cx_t + 6 * sgn:.1f} {cy_t - 16:.1f}"
                )
            op_in = 0.72 if (mode == "battle_swoop" or perspective == "high_angle_chase") else 0.56
            parts.append(
                f'<path d="{d_stream}{curl_d}" fill="none" stroke="{outer_col}" '
                f'stroke-width="{6.4 if mode == "battle_swoop" else 4.5:.1f}" '
                f'stroke-linecap="round" opacity="{op_in * 0.38:.2f}"/>'
                f'<path d="{d_stream}{curl_d}" fill="none" stroke="{inner_col}" '
                f'stroke-width="{2.6 if mode == "battle_swoop" else 1.9:.1f}" '
                f'stroke-linecap="round" opacity="{op_in:.2f}"/>'
            )

    # Lush foreground parting cumulus cloud banks along bottom corners (never blocking passengers!)
    fg_speed = 320.0 if mode == "battle_swoop" else 185.0
    shift_x = -direction * phase * fg_speed if perspective != "front_approach" else 0.0
    fg_clouds = [
        (0.08, 0.95, 225, 58, 0.92),
        (0.45, 0.97, 250, 54, 0.88),
        (0.84, 0.94, 235, 60, 0.92),
    ]
    for fx, fy, rx, ry, op in fg_clouds:
        cx = ((fx * W + shift_x) % (W + 400.0)) - 200.0
        cy = fy * H
        parts.append(
            _cumulus_cushion_bank(
                cx, cy, rx * (W / 1280.0), ry * (H / 720.0),
                cloud_fill, cloud_stroke, rim_col=rim_col, belly_col=belly_col, opacity=op,
            )
        )

    # Subtle foreground volumetric golden sun-shaft kiss
    parts.append(_golden_sun_shafts(uid, mode, perspective, phase, direction, W, H, foreground=True))
    return "\n".join(parts)


def _pushpa_vrishti_petals(mode: str, phase: float, direction: int, W: float, H: float) -> str:
    """Falling celestial flower petals (*pushpa-vrishti*) in warm rose, marigold, and ivory."""
    count = 36 if mode == "ayodhya_return" else (24 if mode == "divine_takeoff" else 18)
    colors = (LOTUS_ROSE, LOTUS_PINK, MARIGOLD, SAFFRON, IVORY, GOLD_HIGHLIGHT)
    parts: List[str] = []
    for i in range(count):
        seed_x = ((i * 197 + 43) % 1000) / 1000.0
        seed_y = ((i * 313 + 71) % 1000) / 1000.0
        fall_speed = 0.55 + (i % 5) * 0.14
        drift_x = -direction * (0.28 + (i % 4) * 0.08)
        px = ((seed_x + phase * drift_x + math.sin(phase * math.tau + i * 1.1) * 0.03) % 1.08 - 0.04) * W
        py = ((seed_y + phase * fall_speed) % 1.08 - 0.04) * H
        rot = (phase * 360.0 * (0.6 if i % 2 == 0 else -0.8) + i * 47.0) % 360.0
        col = colors[i % len(colors)]
        sz = 5.5 + (i % 4) * 2.1
        parts.append(
            f'<g transform="translate({px:.1f} {py:.1f}) rotate({rot:.1f})">'
            f'<path d="M 0 {-sz:.1f} C {sz * 0.75:.1f} {-sz * 0.55:.1f}, {sz * 0.75:.1f} {sz * 0.55:.1f}, 0 {sz:.1f} '
            f'C {-sz * 0.75:.1f} {sz * 0.55:.1f}, {-sz * 0.75:.1f} {-sz * 0.55:.1f}, 0 {-sz:.1f} Z" '
            f'fill="{col}" stroke="{INK_SOFT}" stroke-width="1.0" opacity="0.88"/>'
            f"</g>"
        )
    return "\n".join(parts)


def _flutter_pennant(
    x0: float,
    y0: float,
    length: float,
    base_h: float,
    phase: float,
    color: str,
    trim_color: str,
    wave_dir: int = -1,
    freq: float = 2.0,
    amp: float = 11.0,
    emblem: bool = False,
) -> str:
    """Phase-driven animated royal silk pennant streamer (*dhwaja*) with double wave, silk sheen & gold fringe."""
    steps = 14
    top_pts: List[Tuple[float, float]] = []
    bot_pts: List[Tuple[float, float]] = []
    mid_pts: List[Tuple[float, float]] = []
    for s in range(steps + 1):
        u = s / steps
        px = x0 + wave_dir * u * length
        env = u * (0.32 + 0.68 * u)
        wy = (
            math.sin(phase * math.tau * freq - u * 5.2) * amp * env
            + math.sin(phase * math.tau * freq * 1.5 - u * 8.4) * (amp * 0.22) * env
        )
        half_h = base_h * 0.5 * (1.0 - 0.68 * u)
        top_pts.append((px, y0 + wy - half_h))
        bot_pts.append((px, y0 + wy + half_h))
        mid_pts.append((px, y0 + wy))
    tip_x = x0 + wave_dir * (length * 0.84)
    tip_y = y0 + math.sin(phase * math.tau * freq - 4.4) * amp * 0.82
    pts = top_pts + [(tip_x, tip_y)] + list(reversed(bot_pts))
    d = "M " + " L ".join(f"{px:.1f} {py:.1f}" for px, py in pts) + " Z"

    top_trim = "M " + " L ".join(
        f"{px:.1f} {py + base_h * 0.10 * (1.0 - 0.62 * (idx / steps)):.1f}"
        for idx, (px, py) in enumerate(top_pts[:-1])
    )
    bot_trim = "M " + " L ".join(
        f"{px:.1f} {py - base_h * 0.10 * (1.0 - 0.62 * (idx / steps)):.1f}"
        for idx, (px, py) in enumerate(bot_pts[:-1])
    )
    mid_d = "M " + " L ".join(f"{px:.1f} {py:.1f}" for px, py in mid_pts[:-2])

    # Trailing golden swallowtail silk tassels at the two streamer tips
    t1x, t1y = top_pts[-1]
    t2x, t2y = bot_pts[-1]
    tassel = (
        f'<path d="M {t1x:.1f} {t1y:.1f} Q {t1x + wave_dir * 10:.1f} {t1y - 4:.1f} {t1x + wave_dir * 18:.1f} {t1y - 1:.1f} '
        f'M {t2x:.1f} {t2y:.1f} Q {t2x + wave_dir * 10:.1f} {t2y + 4:.1f} {t2x + wave_dir * 18:.1f} {t2y + 2:.1f}" '
        f'fill="none" stroke="{GOLD_SHEEN}" stroke-width="2.0" stroke-linecap="round"/>'
    )

    extra = ""
    if emblem:
        ex = x0 + wave_dir * length * 0.22
        ey = y0 + math.sin(phase * math.tau * freq - 1.15) * amp * 0.12
        extra = (
            f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="{base_h * 0.23:.1f}" '
            f'fill="{GOLD_SHEEN}" stroke="{CRIMSON_VELVET}" stroke-width="1.3"/>'
        )
    return (
        f'<path d="{d}" fill="{color}" stroke="{INK}" stroke-width="2.3" stroke-linejoin="round"/>'
        f'<path d="{top_trim}" fill="none" stroke="{trim_color}" stroke-width="2.0" stroke-linecap="round"/>'
        f'<path d="{bot_trim}" fill="none" stroke="{trim_color}" stroke-width="1.8" stroke-linecap="round"/>'
        f'<path d="{mid_d}" fill="none" stroke="{trim_color}" stroke-width="1.5" stroke-dasharray="5 4" opacity="0.88"/>'
        f"{tassel}"
        f"{extra}"
    )


def _hanging_bell(x: float, y: float, phase: float, lag: float = 0.0, scale: float = 1.0) -> str:
    """Sculpted golden swaying temple bell (*ghanta*) with chain, flared dome, clapper & chime glint."""
    swing = math.sin(phase * math.tau - lag)
    ang = swing * 13.5
    glint_op = max(0.0, abs(swing) - 0.70) * 2.5
    glint = ""
    if glint_op > 0.08:
        sgn = 1 if swing >= 0 else -1
        glint = (
            f'<path d="M {sgn * 10:.1f} 19 Q {sgn * 15:.1f} 22 {sgn * 12:.1f} 26" '
            f'fill="none" stroke="{GOLD_SHEEN}" stroke-width="1.6" stroke-linecap="round" opacity="{min(0.85, glint_op):.2f}"/>'
        )
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) rotate({ang:.2f}) scale({scale * 1.08:.3f})">'
        f'<line x1="0" y1="0" x2="0" y2="9" stroke="{GOLD_ANTIQUE}" stroke-width="2.1"/>'
        f'<circle cx="0" cy="10" r="2.3" fill="{GOLD_HIGHLIGHT}" stroke="{INK}" stroke-width="1.1"/>'
        f'<path d="M -3.8 11 C -5.6 15, -7.0 19, -9.2 22.5 L 9.2 22.5 C 7.0 19, 5.6 15, 3.8 11 Z" '
        f'fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>'
        f'<path d="M -2.0 12.5 L -4.0 21.0" stroke="{GOLD_SHEEN}" stroke-width="1.5" stroke-linecap="round"/>'
        f'<ellipse cx="0" cy="22.8" rx="9.2" ry="2.4" fill="{GOLD_ANTIQUE}" stroke="{INK}" stroke-width="1.3"/>'
        f'<circle cx="0" cy="25.8" r="2.6" fill="{VERMILION}" stroke="{INK}" stroke-width="1.1"/>'
        f"{glint}"
        f"</g>"
    )


def _swaying_garland(
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    sag: float,
    phase: float,
    lag: float = 0.0,
    n_beads: int = 9,
) -> str:
    """Catenary marigold & rose garland with phase-driven pendulum swing lag."""
    sway = math.sin(phase * math.tau - lag) * 7.8
    mx = (x0 + x1) * 0.5 + sway
    my = (y0 + y1) * 0.5 + sag
    parts = [
        f'<path d="M {x0:.1f} {y0:.1f} Q {mx:.1f} {my:.1f} {x1:.1f} {y1:.1f}" '
        f'fill="none" stroke="{GARLAND_LEAF_DARK}" stroke-width="3.2" stroke-linecap="round"/>'
    ]
    for i in range(1, n_beads):
        t = i / n_beads
        mt = 1.0 - t
        bx = mt * mt * x0 + 2 * mt * t * mx + t * t * x1
        by = mt * mt * y0 + 2 * mt * t * my + t * t * y1
        if i % 3 == 0:
            col, r = LOTUS_ROSE, 6.4
        elif i % 3 == 1:
            col, r = MARIGOLD, 6.8
        else:
            col, r = SAFFRON, 5.8
        parts.append(
            f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{r:.1f}" fill="{col}" stroke="{INK}" stroke-width="1.4"/>'
        )
    tx = 0.25 * x0 + 0.5 * mx + 0.25 * x1
    ty = 0.25 * y0 + 0.5 * my + 0.25 * y1
    parts.append(
        f'<path d="M {tx:.1f} {ty + 4:.1f} L {tx + sway * 0.45:.1f} {ty + 17:.1f}" '
        f'stroke="{GOLD_BRIGHT}" stroke-width="2.1" stroke-linecap="round"/>'
        f'<circle cx="{tx + sway * 0.45:.1f}" cy="{ty + 19:.1f}" r="3.8" '
        f'fill="{VERMILION}" stroke="{INK}" stroke-width="1.3"/>'
    )
    return "\n".join(parts)


def _buoyancy_aura_rings(
    uid: str,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    mode: str,
    phase: float,
    view: str = "side",
) -> str:
    """Warm-gold lotus-light buoyancy rings + billowing back cumulus cushions & cloud-scroll trails."""
    prop_fill = f"url(#{uid}_cloud_storm)" if mode == "battle_swoop" else f"url(#{uid}_cloud_prop)"
    prop_stroke = UMBER if mode == "battle_swoop" else GOLD_ANTIQUE
    rim_col = THUNDER_GOLD if mode == "battle_swoop" else CUMULUS_GOLD_RIM
    belly_col = STORM_MID if mode == "battle_swoop" else CUMULUS_BELLY

    parts: List[str] = [
        f'<ellipse cx="{cx:.1f}" cy="{cy - 10:.1f}" rx="{rx * 1.24:.1f}" ry="{ry * 2.5:.1f}" '
        f'fill="url(#{uid}_aura)"/>'
    ]

    # Lush billowing cumulus cloud cushions cradling the golden keel from behind
    bob_c = math.sin(phase * math.tau) * 3.5
    parts.append(
        _cumulus_cushion_bank(
            cx - rx * 0.52, cy + 4.0 + bob_c, rx * 0.56, ry * 1.55,
            prop_fill, prop_stroke, rim_col=rim_col, belly_col=belly_col, opacity=0.92,
        )
    )
    parts.append(
        _cumulus_cushion_bank(
            cx + rx * 0.48, cy + 6.0 - bob_c, rx * 0.52, ry * 1.48,
            prop_fill, prop_stroke, rim_col=rim_col, belly_col=belly_col, opacity=0.92,
        )
    )

    n_rings = 4 if mode == "divine_takeoff" else 3
    for i in range(n_rings):
        t = (phase + i / n_rings) % 1.0
        scale = 0.74 + t * (0.54 if mode == "divine_takeoff" else 0.36)
        dy = t * (40.0 if mode == "divine_takeoff" else 20.0)
        op = (1.0 - t) * (0.92 if mode == "divine_takeoff" else 0.80)
        col = SAFFRON if i % 2 == 0 else GOLD_ANTIQUE
        parts.append(
            f'<ellipse cx="{cx:.1f}" cy="{cy + dy:.1f}" rx="{rx * scale:.1f}" ry="{ry * scale:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="{4.6 - t * 2.0:.1f}" '
            f'stroke-dasharray="18 10" opacity="{op:.2f}"/>'
        )

    # Billowing celestial propulsion cloud-scrolls (*megha-lata*) curling beneath & behind hull
    if view == "front":
        for side_s in (-1, 1):
            for k in range(3):
                ct = (phase * 1.15 + k * 0.33) % 1.0
                sc_x = cx + side_s * (72.0 + ct * 165.0)
                sc_y = cy + 6.0 + ct * (26.0 if mode == "divine_takeoff" else 10.0) + math.sin(ct * math.pi) * -6.0
                sc_s = (0.76 + ct * 0.36) * (1.0 - 0.25 * ct)
                op = (1.0 - ct * 0.62) * 0.92
                parts.append(_cloud_scroll_curl(sc_x, sc_y, sc_s, side_s, prop_fill, prop_stroke, op))
    else:
        n_scrolls = 5 if mode == "battle_swoop" else 4
        for k in range(n_scrolls):
            ct = (phase * (1.5 if mode == "battle_swoop" else 1.0) + k / n_scrolls) % 1.0
            sc_x = cx + 95.0 - ct * 395.0
            sc_y = cy + 6.0 + math.sin(ct * math.tau + k) * 7.0 + (ct * 24.0 if mode == "divine_takeoff" else 0.0)
            sc_s = (0.72 + math.sin(ct * math.pi) * 0.38) * (0.96 - 0.20 * ct)
            op = math.sin(ct * math.pi) * 0.94
            if op > 0.08:
                parts.append(_cloud_scroll_curl(sc_x, sc_y, sc_s, -1, prop_fill, prop_stroke, op))

    # Warm golden motes rising beneath the hull
    for i in range(14):
        mt = (phase * 1.4 + i * 0.083) % 1.0
        mx = cx + math.sin(i * 2.3 + phase * 3.0) * rx * 0.88
        my = cy + 26.0 - mt * (64.0 if mode == "divine_takeoff" else 38.0)
        mr = 2.4 + (i % 3) * 1.15
        parts.append(
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" fill="{GOLD_SHEEN}" '
            f'opacity="{(1.0 - mt) * 0.86:.2f}"/>'
        )
    return "\n".join(parts)


def _keel_cloud_cradle(
    uid: str,
    cx: float,
    keel_y: float,
    span_w: float,
    mode: str,
    phase: float,
) -> str:
    """Lush foreground billowing cumulus cloud cushions gently cradling the lower golden keel."""
    prop_fill = f"url(#{uid}_cloud_storm)" if mode == "battle_swoop" else f"url(#{uid}_cloud_prop)"
    prop_stroke = UMBER if mode == "battle_swoop" else GOLD_ANTIQUE
    rim_col = THUNDER_GOLD if mode == "battle_swoop" else CUMULUS_GOLD_RIM
    belly_col = STORM_MID if mode == "battle_swoop" else CUMULUS_BELLY
    hw = span_w * 0.5
    b1 = math.sin(phase * math.tau) * 2.8
    b2 = math.cos(phase * math.tau) * 2.8
    return "\n".join([
        _cumulus_cushion_bank(
            cx - hw * 0.58, keel_y + 10.0 + b1, hw * 0.44, 24.0,
            prop_fill, prop_stroke, rim_col=rim_col, belly_col=belly_col, opacity=0.90,
        ),
        _cumulus_cushion_bank(
            cx + hw * 0.52, keel_y + 12.0 + b2, hw * 0.42, 23.0,
            prop_fill, prop_stroke, rim_col=rim_col, belly_col=belly_col, opacity=0.90,
        ),
        _cumulus_cushion_bank(
            cx, keel_y + 18.0 - b1 * 0.7, hw * 0.54, 26.0,
            prop_fill, prop_stroke, rim_col=rim_col, belly_col=belly_col, opacity=0.94,
        ),
    ])


# ---------------------------------------------------------------------------
# Lifelike Sculpted Golden Hamsa Prow & Articulated Wing-Crested Struts
# ---------------------------------------------------------------------------
def _hamsa_wing_strut_side(
    uid: str,
    ox: float,
    oy: float,
    scale: float = 1.0,
    strut_flex: float = 0.0,
) -> str:
    """Articulated carved golden wing-crested strut with acanthus scroll & ruby pivot jewel."""
    return (
        f'<g transform="translate({ox:.1f} {oy:.1f}) rotate({strut_flex:.2f}) scale({scale:.3f})">'
        # Articulated upper feather-collar bracket
        f'<path d="M 16 -4 C 6 -22, -16 -26, -28 -14 C -18 -10, -4 -8, 12 2 Z" '
        f'fill="{GOLD_HIGHLIGHT}" stroke="{INK}" stroke-width="2.0" stroke-linejoin="round"/>'
        # Main carved acanthus-scroll golden strut housing
        f'<path d="M 20 18 C 6 26, -16 24, -28 8 C -36 -4, -26 -20, -8 -18 '
        f'C 6 -16, 16 -4, 20 18 Z" fill="url(#{uid}_gold_v)" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
        # Specular acanthus inner scroll ridge
        f'<path d="M 10 10 C -4 15, -18 8, -20 -2 C -14 -11, 0 -9, 9 2" '
        f'fill="none" stroke="{GOLD_SHEEN}" stroke-width="2.1" stroke-linecap="round"/>'
        # Articulated hinge ring & ruby-vermilion pivot jewel
        f'<circle cx="-4" cy="2" r="7.4" fill="{GOLD_ANTIQUE}" stroke="{INK}" stroke-width="1.6"/>'
        f'<circle cx="-4" cy="2" r="5.0" fill="{VERMILION}" stroke="{INK}" stroke-width="1.4"/>'
        f'<circle cx="-4" cy="2" r="2.1" fill="{GOLD_SHEEN}"/>'
        f"</g>"
    )


def _hamsa_wing_side(
    uid: str,
    ox: float,
    oy: float,
    wing_flex: float,
    scale: float = 1.0,
    back: bool = False,
    tip_lag: float = 0.0,
) -> str:
    """4-tier sculpted layered feathered golden Hamsa wing with buoyant flapping & quill lines."""
    fill_primary = f"url(#{uid}_wing_back)" if back else f"url(#{uid}_wing_grad)"
    fill_sec = GOLD_WARM if back else GOLD_BRIGHT
    fill_cov = GOLD_ANTIQUE if back else GOLD_HIGHLIGHT
    op = "0.88" if back else "1.0"
    rot = (-11.0 if back else 0.0) + wing_flex
    lag_y = tip_lag * 0.65

    return (
        f'<g transform="translate({ox:.1f} {oy:.1f}) rotate({rot:.2f}) scale({scale:.3f})" opacity="{op}">'
        f'<path d="M 0 2 C -32 -56, -118 -78, -182 {-48 + lag_y:.1f} '
        f'C -154 -34, -126 -28, -168 {-18 + lag_y * 0.85:.1f} '
        f'C -138 -6, -110 -4, -150 {8 + lag_y * 0.7:.1f} '
        f'C -118 16, -90 16, -126 {26 + lag_y * 0.55:.1f} '
        f'C -92 32, -66 28, -94 {38 + lag_y * 0.4:.1f} '
        f'C -54 38, -22 26, 0 14 Z" '
        f'fill="{fill_primary}" stroke="{INK}" stroke-width="2.9" stroke-linejoin="round"/>'
        f'<path d="M -6 0 C -30 -40, -90 -52, -134 {-28 + lag_y * 0.5:.1f} '
        f'C -110 -16, -88 -12, -118 {-2 + lag_y * 0.4:.1f} '
        f'C -92 8, -68 8, -96 {18 + lag_y * 0.3:.1f} '
        f'C -64 24, -40 20, -64 28 C -36 28, -16 18, -4 8 Z" '
        f'fill="{fill_sec}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
        f'<path d="M -4 -1 C -22 -26, -64 -32, -92 -14 C -74 -6, -62 -2, -80 6 '
        f'C -56 12, -34 12, -4 8 Z" '
        f'fill="{fill_cov}" stroke="{INK}" stroke-width="1.9" stroke-linejoin="round"/>'
        f'<path d="M -2 -2 C -16 -16, -42 -18, -56 -6 C -40 2, -20 6, -2 4 Z" '
        f'fill="{GOLD_SHEEN if not back else GOLD_WARM}" stroke="{INK}" stroke-width="1.7"/>'
        f'<path d="M -16 -16 Q -84 -42 -162 {-40 + lag_y * 0.9:.1f} '
        f'M -20 -4 Q -80 -16 -146 {-10 + lag_y * 0.75:.1f} '
        f'M -18 6 Q -72 8 -124 {14 + lag_y * 0.6:.1f} '
        f'M -14 14 Q -52 20 -94 {28 + lag_y * 0.45:.1f}" '
        f'fill="none" stroke="{UMBER}" stroke-width="1.5" stroke-linecap="round" opacity="0.72"/>'
        f'<path d="M -10 -20 C -44 -54, -112 -68, -168 {-45 + lag_y * 0.9:.1f}" '
        f'fill="none" stroke="{GOLD_SHEEN}" stroke-width="2.0" stroke-linecap="round" opacity="0.78"/>'
        f"</g>"
    )


def _hamsa_prow_side(
    uid: str,
    px: float,
    py: float,
    wing_flex: float,
    phase: float,
    tip_lag: float = 0.0,
) -> str:
    """Lifelike sculpted golden Hamsa (celestial swan) prow with layered plumage & articulated strut."""
    tassel_sway = math.sin(phase * math.tau - 0.4) * 5.8
    strut_flex = wing_flex * 0.36
    return (
        f'<g transform="translate({px:.1f} {py:.1f})">'
        f'{_hamsa_wing_side(uid, 18, 8, wing_flex * 0.78, scale=0.92, back=True, tip_lag=tip_lag * 0.8)}'
        f'<path d="M -28 42 C 16 50, 58 26, 66 -12 C 70 -36, 52 -66, 58 -92 '
        f'C 64 -116, 86 -128, 104 -120 C 118 -114, 120 -96, 108 -86 '
        f'C 96 -78, 88 -68, 88 -42 C 88 -12, 92 22, 62 56 C 36 74, -10 74, -28 56 Z" '
        f'fill="url(#{uid}_gold_v)" stroke="{INK}" stroke-width="3.1" stroke-linejoin="round"/>'
        f'<path d="M 60 -90 C 66 -62, 74 -34, 72 -4 C 70 28, 44 54, 6 60" '
        f'fill="none" stroke="{GOLD_DEEP}" stroke-width="4.2" stroke-linecap="round" opacity="0.55"/>'
        f'<path d="M 76 -116 C 64 -102, 60 -80, 68 -48 C 76 -14, 64 26, 26 48" '
        f'fill="none" stroke="{GOLD_SHEEN}" stroke-width="2.4" stroke-linecap="round" opacity="0.84"/>'
        f'<path d="M 24 12 Q 36 22 48 12 M 32 26 Q 44 36 56 26 M 18 32 Q 30 42 42 32 M 38 40 Q 48 48 58 38" '
        f'fill="none" stroke="{UMBER}" stroke-width="1.6" stroke-linecap="round" opacity="0.72"/>'
        f'<path d="M 110 -114 C 130 -112, 146 -102, 152 -92 C 138 -88, 120 -90, 106 -96 Z" '
        f'fill="{VERMILION}" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
        f'<path d="M 106 -96 C 120 -91, 134 -88, 142 -88 C 132 -84, 114 -86, 104 -90 Z" '
        f'fill="{VERMILION_DEEP}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
        f'<path d="M 114 -110 C 128 -108, 138 -102, 145 -96" fill="none" stroke="{GOLD_HIGHLIGHT}" stroke-width="1.6" stroke-linecap="round"/>'
        f'<path d="M 138 -90 Q {138 + tassel_sway * 0.6:.1f} -72 {136 + tassel_sway:.1f} -56" '
        f'stroke="{GOLD_SHEEN}" stroke-width="2.1" fill="none"/>'
        f'<circle cx="{137 + tassel_sway * 0.55:.1f}" cy="-72" r="2.6" fill="{IVORY}" stroke="{INK}" stroke-width="1.1"/>'
        f'<circle cx="{136 + tassel_sway:.1f}" cy="-54" r="5.0" fill="{LOTUS_ROSE}" stroke="{INK}" stroke-width="1.5"/>'
        f'<circle cx="{136 + tassel_sway:.1f}" cy="-54" r="2.0" fill="{GOLD_SHEEN}"/>'
        f'<path d="M 74 -116 L 80 -142 L 91 -124 L 99 -140 L 106 -118 Z" '
        f'fill="{GOLD_HIGHLIGHT}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
        f'<path d="M 74 -114 C 58 -122, 46 -118, 38 -106 C 50 -106, 62 -106, 72 -102 Z" '
        f'fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="1.9" stroke-linejoin="round"/>'
        f'<circle cx="80" cy="-144" r="3.4" fill="{VERMILION}" stroke="{INK}" stroke-width="1.3"/>'
        f'<circle cx="99" cy="-142" r="2.6" fill="{LOTUS_ROSE}" stroke="{INK}" stroke-width="1.2"/>'
        f'<path d="M 92 -107 Q 100 -113 108 -106" fill="none" stroke="{INK}" stroke-width="2.0" stroke-linecap="round"/>'
        f'<ellipse cx="100" cy="-104" rx="5.6" ry="3.8" fill="{IVORY}" stroke="{INK}" stroke-width="1.7"/>'
        f'<circle cx="101.5" cy="-104" r="2.4" fill="{INK}"/>'
        f'<circle cx="102.6" cy="-105.2" r="1.0" fill="{GOLD_SHEEN}"/>'
        f'<path d="M 55 -54 Q 72 -44 88 -50" fill="none" stroke="{VERMILION}" stroke-width="5.2" stroke-linecap="round"/>'
        f'<path d="M 55 -54 Q 72 -44 88 -50" fill="none" stroke="{GOLD_SHEEN}" stroke-width="2.0" stroke-dasharray="4 4"/>'
        f'<circle cx="72" cy="-42" r="3.2" fill="{GOLD_HIGHLIGHT}" stroke="{INK}" stroke-width="1.2"/>'
        f'<circle cx="52" cy="18" r="14.5" fill="{LOTUS_ROSE}" stroke="{INK}" stroke-width="2.2"/>'
        f'<circle cx="52" cy="18" r="9.0" fill="{MARIGOLD}" stroke="{INK}" stroke-width="1.5"/>'
        f'<circle cx="52" cy="18" r="4.2" fill="{GOLD_SHEEN}" stroke="{INK}" stroke-width="1.2"/>'
        f'{_hamsa_wing_strut_side(uid, 12, 20, scale=1.08, strut_flex=strut_flex)}'
        f'{_hamsa_wing_side(uid, 8, 22, wing_flex, scale=1.10, back=False, tip_lag=tip_lag)}'
        f"</g>"
    )


# ---------------------------------------------------------------------------
# Deeper 2.5D Multi-Tier Temple Chariot, Pillars, Torana & Bells
# ---------------------------------------------------------------------------
def _shikhara_canopy_side(uid: str, cx: float, top_y: float, span_w: float, phase: float, fast: bool) -> str:
    """Multi-tiered carved golden mandapa/shikhara canopy with kalasha, streamers & swaying bells."""
    hw = span_w * 0.5
    freq = 3.0 if fast else 1.75
    amp = 14.0 if fast else 9.0
    parts: List[str] = []

    # Royal saffron + crimson paired dhwaja pennant streamers from kalasha mast
    parts.append(
        f'<line x1="{cx:.1f}" y1="{top_y - 114:.1f}" x2="{cx:.1f}" y2="{top_y - 156:.1f}" '
        f'stroke="{GOLD_BRIGHT}" stroke-width="4.0" stroke-linecap="round"/>'
        f'<line x1="{cx:.1f}" y1="{top_y - 114:.1f}" x2="{cx:.1f}" y2="{top_y - 156:.1f}" '
        f'stroke="{INK}" stroke-width="1.6" stroke-linecap="round"/>'
    )
    parts.append(
        _flutter_pennant(
            cx, top_y - 146, 142, 28, phase, SAFFRON, GOLD_SHEEN,
            wave_dir=-1, freq=freq, amp=amp, emblem=True,
        )
    )
    parts.append(
        _flutter_pennant(
            cx, top_y - 130, 102, 16, phase + 0.16, VERMILION, GOLD_HIGHLIGHT,
            wave_dir=-1, freq=freq * 1.1, amp=amp * 0.85, emblem=False,
        )
    )
    # Fluttering crimson pennant streaming from rear eave finial
    parts.append(
        _flutter_pennant(
            cx - hw - 10, top_y - 14, 102, 22, phase + 0.22, VERMILION, GOLD_HIGHLIGHT,
            wave_dir=-1, freq=freq, amp=amp * 0.90, emblem=False,
        )
    )
    # Saffron-crimson streamer from tier-2 rear cornice
    parts.append(
        _flutter_pennant(
            cx - hw * 0.58, top_y - 54, 78, 16, phase + 0.45, CRIMSON_VELVET, GOLD_BRIGHT,
            wave_dir=-1, freq=freq * 1.05, amp=amp * 0.75, emblem=False,
        )
    )

    # Shikhara Tier 3 (upper dome with vertical golden ribs & amalaka)
    parts.append(
        f'<path d="M {cx - hw * 0.34:.1f} {top_y - 64:.1f} '
        f'C {cx - hw * 0.30:.1f} {top_y - 96:.1f}, {cx - hw * 0.14:.1f} {top_y - 106:.1f}, {cx:.1f} {top_y - 108:.1f} '
        f'C {cx + hw * 0.14:.1f} {top_y - 106:.1f}, {cx + hw * 0.30:.1f} {top_y - 96:.1f}, {cx + hw * 0.34:.1f} {top_y - 64:.1f} Z" '
        f'fill="url(#{uid}_gold_v)" stroke="{INK}" stroke-width="2.8" stroke-linejoin="round"/>'
    )
    for rx_off in (-hw * 0.16, 0.0, hw * 0.16):
        parts.append(
            f'<path d="M {cx + rx_off:.1f} {top_y - 66:.1f} Q {cx + rx_off * 0.65:.1f} {top_y - 90:.1f} {cx + rx_off * 0.25:.1f} {top_y - 105:.1f}" '
            f'fill="none" stroke="{UMBER}" stroke-width="1.5" opacity="0.60"/>'
        )
    parts.append(
        f'<ellipse cx="{cx:.1f}" cy="{top_y - 109:.1f}" rx="22" ry="7.5" fill="{GOLD_ANTIQUE}" stroke="{INK}" stroke-width="2.3"/>'
        f'<path d="M {cx - 12:.1f} {top_y - 109:.1f} L {cx - 12:.1f} {top_y - 103:.1f} '
        f'M {cx:.1f} {top_y - 109:.1f} L {cx:.1f} {top_y - 102:.1f} '
        f'M {cx + 12:.1f} {top_y - 109:.1f} L {cx + 12:.1f} {top_y - 103:.1f}" stroke="{INK}" stroke-width="1.3"/>'
        f'<path d="M {cx - 9:.1f} {top_y - 114:.1f} Q {cx - 12:.1f} {top_y - 125:.1f} {cx:.1f} {top_y - 137:.1f} '
        f'Q {cx + 12:.1f} {top_y - 125:.1f} {cx + 9:.1f} {top_y - 114:.1f} Z" '
        f'fill="{GOLD_SHEEN}" stroke="{INK}" stroke-width="2.2"/>'
        f'<circle cx="{cx:.1f}" cy="{top_y - 140:.1f}" r="4.4" fill="{VERMILION}" stroke="{INK}" stroke-width="1.5"/>'
    )

    # Shikhara Tier 2 (carved cornice with chaitya kudu arches)
    parts.append(
        f'<path d="M {cx - hw * 0.68:.1f} {top_y - 32:.1f} '
        f'C {cx - hw * 0.60:.1f} {top_y - 58:.1f}, {cx - hw * 0.44:.1f} {top_y - 68:.1f}, {cx - hw * 0.34:.1f} {top_y - 68:.1f} '
        f'L {cx + hw * 0.34:.1f} {top_y - 68:.1f} '
        f'C {cx + hw * 0.44:.1f} {top_y - 68:.1f}, {cx + hw * 0.60:.1f} {top_y - 58:.1f}, {cx + hw * 0.68:.1f} {top_y - 32:.1f} Z" '
        f'fill="url(#{uid}_gold_h)" stroke="{INK}" stroke-width="2.8" stroke-linejoin="round"/>'
    )
    for dx in (-hw * 0.38, 0.0, hw * 0.38):
        parts.append(
            f'<path d="M {cx + dx - 15:.1f} {top_y - 34:.1f} C {cx + dx - 15:.1f} {top_y - 59:.1f}, '
            f'{cx + dx + 15:.1f} {top_y - 59:.1f}, {cx + dx + 15:.1f} {top_y - 34:.1f} Z" '
            f'fill="{CRIMSON_VELVET}" stroke="{INK}" stroke-width="2.0"/>'
            f'<path d="M {cx + dx - 10:.1f} {top_y - 35:.1f} C {cx + dx - 10:.1f} {top_y - 53:.1f}, '
            f'{cx + dx + 10:.1f} {top_y - 53:.1f}, {cx + dx + 10:.1f} {top_y - 35:.1f} Z" '
            f'fill="{VERMILION}" stroke="{GOLD_HIGHLIGHT}" stroke-width="1.3"/>'
            f'<circle cx="{cx + dx:.1f}" cy="{top_y - 44:.1f}" r="4.0" fill="{GOLD_SHEEN}" stroke="{INK}" stroke-width="1.2"/>'
        )

    # Tier 1: Curved temple eave (*kapota*) with upturned corner kuta finials
    parts.append(
        f'<path d="M {cx - hw - 20:.1f} {top_y - 6:.1f} '
        f'C {cx - hw - 4:.1f} {top_y - 24:.1f}, {cx - hw * 0.78:.1f} {top_y - 34:.1f}, {cx - hw * 0.68:.1f} {top_y - 34:.1f} '
        f'L {cx + hw * 0.68:.1f} {top_y - 34:.1f} '
        f'C {cx + hw * 0.78:.1f} {top_y - 34:.1f}, {cx + hw + 4:.1f} {top_y - 24:.1f}, {cx + hw + 20:.1f} {top_y - 6:.1f} '
        f'L {cx + hw + 6:.1f} {top_y + 8:.1f} L {cx - hw - 6:.1f} {top_y + 8:.1f} Z" '
        f'fill="url(#{uid}_gold_v)" stroke="{INK}" stroke-width="3.0" stroke-linejoin="round"/>'
    )
    for ex in (cx - hw - 14, cx + hw + 14):
        parts.append(
            f'<path d="M {ex - 6:.1f} {top_y - 6:.1f} Q {ex:.1f} {top_y - 22:.1f} {ex + 6:.1f} {top_y - 6:.1f} Z" '
            f'fill="{GOLD_HIGHLIGHT}" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="{ex:.1f}" cy="{top_y - 19:.1f}" r="3.0" fill="{VERMILION}" stroke="{INK}" stroke-width="1.2"/>'
        )
    parts.append(
        f'<rect x="{cx - hw + 4:.1f}" y="{top_y + 5:.1f}" width="{span_w - 8:.1f}" height="13" rx="4" '
        f'fill="url(#{uid}_velvet)" stroke="{INK}" stroke-width="2.2"/>'
    )
    # Swinging sculpted golden temple bells (*ghanta*) along the eave + larger corner bells
    parts.append(_hanging_bell(cx - hw - 4, top_y + 8, phase, lag=0.1, scale=1.14))
    parts.append(_hanging_bell(cx + hw + 4, top_y + 8, phase, lag=0.5, scale=1.14))
    n_bells = 7
    for b in range(n_bells):
        bx = cx - hw + 28 + (b / (n_bells - 1)) * (span_w - 56)
        parts.append(_hanging_bell(bx, top_y + 15, phase, lag=0.18 * b, scale=0.84))
    return "\n".join(parts)


def _temple_pillar(uid: str, x: float, y_top: float, y_bot: float, w: float = 16.0, back: bool = False) -> str:
    """Deeper 2.5D carved golden temple mandapa pillar with fluted bevel, lotus capital & plinth."""
    fill = f"url(#{uid}_pillar_back)" if back else f"url(#{uid}_pillar_front)"
    hw = w * 0.5
    mid_y = (y_top + y_bot) * 0.5
    op = "0.84" if back else "1.0"
    cap_fill = GOLD_WARM if back else GOLD_HIGHLIGHT
    return (
        f'<g opacity="{op}">'
        f'<rect x="{x - hw:.1f}" y="{y_top:.1f}" width="{w:.1f}" height="{y_bot - y_top:.1f}" '
        f'fill="{fill}" stroke="{INK}" stroke-width="2.3"/>'
        f'<line x1="{x - hw * 0.35:.1f}" y1="{y_top + 16:.1f}" x2="{x - hw * 0.35:.1f}" y2="{y_bot - 14:.1f}" '
        f'stroke="{GOLD_SHEEN if not back else GOLD_BRIGHT}" stroke-width="1.3" opacity="0.65"/>'
        f'<line x1="{x + hw * 0.38:.1f}" y1="{y_top + 16:.1f}" x2="{x + hw * 0.38:.1f}" y2="{y_bot - 14:.1f}" '
        f'stroke="{BRONZE_DEEP}" stroke-width="1.4" opacity="0.55"/>'
        f'<path d="M {x - hw - 10:.1f} {y_top:.1f} L {x + hw + 10:.1f} {y_top:.1f} '
        f'L {x + hw + 5:.1f} {y_top + 11:.1f} L {x - hw - 5:.1f} {y_top + 11:.1f} Z" '
        f'fill="{cap_fill}" stroke="{INK}" stroke-width="2.1" stroke-linejoin="round"/>'
        f'<ellipse cx="{x:.1f}" cy="{y_top + 16:.1f}" rx="{hw + 4.5:.1f}" ry="5.5" '
        f'fill="{GOLD_ANTIQUE}" stroke="{INK}" stroke-width="1.9"/>'
        f'<ellipse cx="{x:.1f}" cy="{mid_y:.1f}" rx="{hw + 3.5:.1f}" ry="5.5" '
        f'fill="{VERMILION}" stroke="{INK}" stroke-width="1.8"/>'
        f'<ellipse cx="{x:.1f}" cy="{mid_y:.1f}" rx="{hw + 1.0:.1f}" ry="2.2" '
        f'fill="{GOLD_HIGHLIGHT}" opacity="0.85"/>'
        f'<rect x="{x - hw - 4:.1f}" y="{y_bot - 14:.1f}" width="{w + 8:.1f}" height="7" rx="2" '
        f'fill="{GOLD_WARM if not back else GOLD_ANTIQUE}" stroke="{INK}" stroke-width="1.9"/>'
        f'<rect x="{x - hw - 6:.1f}" y="{y_bot - 7:.1f}" width="{w + 12:.1f}" height="8" rx="2" '
        f'fill="{GOLD_ANTIQUE if not back else BRONZE}" stroke="{INK}" stroke-width="2.1"/>'
        f"</g>"
    )


def _mandapa_torana_arch(uid: str, x0: float, x1: float, y_top: float, arch_drop: float = 28.0) -> str:
    """Recessed 2.5D carved golden cusped temple arch (*torana*) framing passengers."""
    mid = (x0 + x1) * 0.5
    q1 = x0 + (x1 - x0) * 0.25
    q3 = x0 + (x1 - x0) * 0.75
    return (
        f'<path d="M {x0:.1f} {y_top:.1f} L {x1:.1f} {y_top:.1f} '
        f'L {x1:.1f} {y_top + arch_drop:.1f} '
        f'Q {q3 + 18:.1f} {y_top + arch_drop * 0.35:.1f} {q3:.1f} {y_top + arch_drop * 0.65:.1f} '
        f'Q {mid + 26:.1f} {y_top + 4:.1f} {mid:.1f} {y_top + arch_drop * 0.45:.1f} '
        f'Q {mid - 26:.1f} {y_top + 4:.1f} {q1:.1f} {y_top + arch_drop * 0.65:.1f} '
        f'Q {q1 - 18:.1f} {y_top + arch_drop * 0.35:.1f} {x0:.1f} {y_top + arch_drop:.1f} Z" '
        f'fill="url(#{uid}_gold_h)" stroke="{INK}" stroke-width="2.0" opacity="0.90"/>'
    )


def _lotus_hull_side(uid: str, cx: float, deck_y: float, hull_w: float, phase: float) -> str:
    """Carved lotus-petal hull + front balustrade railing + stern plume + swaying garlands."""
    hw = hull_w * 0.5
    parts: List[str] = []

    sx = cx - hw
    parts.append(
        f'<path d="M {sx + 22:.1f} {deck_y + 52:.1f} '
        f'C {sx - 44:.1f} {deck_y + 42:.1f}, {sx - 84:.1f} {deck_y - 4:.1f}, {sx - 70:.1f} {deck_y - 54:.1f} '
        f'C {sx - 60:.1f} {deck_y - 82:.1f}, {sx - 32:.1f} {deck_y - 78:.1f}, {sx - 34:.1f} {deck_y - 52:.1f} '
        f'C {sx - 36:.1f} {deck_y - 26:.1f}, {sx - 18:.1f} {deck_y + 4:.1f}, {sx + 24:.1f} {deck_y + 12:.1f} Z" '
        f'fill="url(#{uid}_gold_v)" stroke="{INK}" stroke-width="3.0" stroke-linejoin="round"/>'
    )
    parts.append(
        f'<circle cx="{sx - 54:.1f}" cy="{deck_y - 62:.1f}" r="9" fill="{LOTUS_ROSE}" stroke="{INK}" stroke-width="2.0"/>'
        f'<circle cx="{sx - 54:.1f}" cy="{deck_y - 62:.1f}" r="4" fill="{GOLD_SHEEN}"/>'
    )

    parts.append(
        f'<path d="M {cx - hw:.1f} {deck_y + 6:.1f} L {cx + hw:.1f} {deck_y + 6:.1f} '
        f'C {cx + hw - 18:.1f} {deck_y + 66:.1f}, {cx + hw * 0.58:.1f} {deck_y + 84:.1f}, {cx:.1f} {deck_y + 88:.1f} '
        f'C {cx - hw * 0.58:.1f} {deck_y + 84:.1f}, {cx - hw + 18:.1f} {deck_y + 66:.1f}, {cx - hw:.1f} {deck_y + 6:.1f} Z" '
        f'fill="url(#{uid}_hull_grad)" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
    )

    n_petals = 9
    for i in range(n_petals):
        u = (i + 0.5) / n_petals
        px = cx - hw + 28 + u * (hull_w - 56)
        py_bot = deck_y + 68 + math.sin(u * math.pi) * 16
        py_top = deck_y + 20
        pw = (hull_w - 60) / (n_petals * 1.65)
        col = f"url(#{uid}_lotus_petal)" if i % 2 == 0 else f"url(#{uid}_gold_v)"
        parts.append(
            f'<path d="M {px - pw:.1f} {py_bot:.1f} '
            f'C {px - pw * 1.15:.1f} {py_top + 14:.1f}, {px - pw * 0.45:.1f} {py_top - 4:.1f}, {px:.1f} {py_top - 6:.1f} '
            f'C {px + pw * 0.45:.1f} {py_top - 4:.1f}, {px + pw * 1.15:.1f} {py_top + 14:.1f}, {px + pw:.1f} {py_bot:.1f} Z" '
            f'fill="{col}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
        )

    parts.append(
        f'<path d="M {cx - hw * 0.78:.1f} {deck_y + 72:.1f} Q {cx:.1f} {deck_y + 96:.1f} {cx + hw * 0.78:.1f} {deck_y + 72:.1f}" '
        f'fill="none" stroke="{GOLD_SHEEN}" stroke-width="4.2" stroke-linecap="round"/>'
    )

    parts.append(
        f'<rect x="{cx - hw + 12:.1f}" y="{deck_y - 34:.1f}" width="{hull_w - 24:.1f}" height="42" rx="6" '
        f'fill="url(#{uid}_velvet)" stroke="{INK}" stroke-width="2.8"/>'
        f'<rect x="{cx - hw + 6:.1f}" y="{deck_y - 40:.1f}" width="{hull_w - 12:.1f}" height="12" rx="5" '
        f'fill="url(#{uid}_gold_h)" stroke="{INK}" stroke-width="2.6"/>'
        f'<rect x="{cx - hw + 8:.1f}" y="{deck_y + 2:.1f}" width="{hull_w - 16:.1f}" height="11" rx="4" '
        f'fill="url(#{uid}_gold_h)" stroke="{INK}" stroke-width="2.4"/>'
    )
    n_med = 8
    for i in range(n_med):
        mx = cx - hw + 36 + (i / (n_med - 1)) * (hull_w - 72)
        parts.append(
            f'<circle cx="{mx:.1f}" cy="{deck_y - 13:.1f}" r="9.5" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="2.0"/>'
            f'<circle cx="{mx:.1f}" cy="{deck_y - 13:.1f}" r="4.0" fill="{LOTUS_ROSE}" stroke="{INK}" stroke-width="1.2"/>'
        )

    parts.append(_swaying_garland(cx - hw + 18, deck_y + 8, cx - 10, deck_y + 12, 32, phase, lag=0.2, n_beads=8))
    parts.append(_swaying_garland(cx - 10, deck_y + 12, cx + hw - 18, deck_y + 8, 32, phase, lag=0.6, n_beads=8))

    return "\n".join(parts)


# ---------------------------------------------------------------------------
# View & Aerial Perspective Renderers
# ---------------------------------------------------------------------------
def _passenger_slots_side(passengers: Sequence[str], cx: float, deck_y: float) -> List[Tuple[str, float, float, float]]:
    """Compute (canon, x, y, scale) for 1..4 passengers cleanly seated inside mandapa."""
    p_list = list(passengers)[:4] or ["rama"]
    n = len(p_list)
    has_ravana = any(str(p).strip().lower() == "ravana" for p in p_list)
    base_scale = 0.150 if has_ravana else (0.174 if n <= 2 else (0.160 if n == 3 else 0.146))
    span = 0.0 if n == 1 else (122.0 if n == 2 else (212.0 if n == 3 else 266.0))
    slots: List[Tuple[str, float, float, float]] = []
    for i, name in enumerate(p_list):
        u = 0.5 if n == 1 else (i / (n - 1))
        px = cx - span * 0.5 + u * span
        cname = str(name).strip().lower()
        sc = base_scale * (0.91 if cname == "sita" else 1.0)
        if cname == "ravana":
            sc = 0.150
        py = (deck_y - 34.0) - 442.0 * sc
        slots.append((name, px, py, sc))
    return slots


def _render_side_vimana(
    uid: str,
    mode: str,
    perspective: str,
    passengers: Sequence[str],
    phase: float,
    direction: int,
    W: float,
    H: float,
) -> str:
    """Render Pushpaka Vimana in side / low_sky_soar perspective with cumulus cradle & warm harmony."""
    fast = mode == "battle_swoop"
    w_freq = 2.0 if fast else 1.0
    wing_flex = math.sin(phase * math.tau * w_freq) * (10.5 if fast else 7.2)
    tip_lag = math.sin(phase * math.tau * w_freq - 0.65) * (9.0 if fast else 5.8)

    # Dual-harmonic buoyant hull bobbing & subtle banking pitch tilt (zero border clipping)
    h_bob = math.sin(phase * math.tau) * 10.5 + math.sin(phase * math.tau * 2.0 + 0.6) * 2.6
    if mode == "divine_takeoff":
        bob_dx = (phase - 0.5) * 62.0 * direction
        bob_dy = (0.5 - phase) * 48.0 + h_bob * 0.45
        pitch = (-6.8 + math.sin(phase * math.tau) * 1.5) * direction
    elif mode == "battle_swoop":
        bob_dx = (phase - 0.5) * 56.0 * direction
        bob_dy = math.sin(phase * math.tau * 2.0) * 7.0 + (phase - 0.5) * 18.0
        pitch = (7.8 + math.cos(phase * math.tau * 2.0) * 1.6) * direction
    else:
        bob_dx = math.sin(phase * math.tau) * 14.0
        bob_dy = h_bob
        pitch = (-2.2 if perspective == "low_sky_soar" else 0.0) * direction + math.cos(phase * math.tau) * 2.6 * direction

    cx = W * 0.50 + bob_dx
    cy = H * (0.565 if perspective == "low_sky_soar" else 0.585) + bob_dy
    deck_y = 46.0
    hull_w = 428.0
    canopy_top_y = -136.0
    canopy_span = 398.0

    p_slots = _passenger_slots_side(passengers, 0.0, deck_y)
    passenger_svgs: List[str] = []
    for idx, (pname, px, py, sc) in enumerate(p_slots):
        c_obj = _build_passenger(pname, uid=f"{uid}_p{idx}", view="side", facing=1, mode=mode)
        passenger_svgs.append(_place_and_extract(c_obj, px, py, scale=sc, flip=False))

    clip_id = f"{uid}_deck_clip"
    clip_def = (
        f'<defs><clipPath id="{clip_id}">'
        f'<rect x="{-hull_w * 0.50:.1f}" y="{canopy_top_y + 12:.1f}" width="{hull_w * 1.00:.1f}" height="{deck_y - canopy_top_y - 44:.1f}"/>'
        f"</clipPath></defs>"
    )

    local_parts: List[str] = [
        clip_def,
        _buoyancy_aura_rings(uid, 8.0, deck_y + 82.0, 236.0, 28.0, mode, phase, view="side"),
        f'<rect x="{-hull_w * 0.40:.1f}" y="{canopy_top_y + 14:.1f}" width="{hull_w * 0.80:.1f}" '
        f'height="{deck_y - canopy_top_y - 44:.1f}" fill="url(#{uid}_interior)"/>',
        # Warm golden backlit glow inside mandapa for skin/garment harmony
        f'<ellipse cx="0" cy="{(canopy_top_y + deck_y) * 0.5 - 12:.1f}" rx="156" ry="74" fill="url(#{uid}_pavilion_glow)"/>',
        _temple_pillar(uid, -148.0, canopy_top_y + 14, deck_y - 32, w=13.0, back=True),
        _temple_pillar(uid, 144.0, canopy_top_y + 14, deck_y - 32, w=13.0, back=True),
        f'<path d="M -146 {deck_y - 68:.1f} Q 0 {deck_y - 82:.1f} 146 {deck_y - 68:.1f} '
        f'L 150 {deck_y - 34:.1f} L -150 {deck_y - 34:.1f} Z" '
        f'fill="{CRIMSON_VELVET}" stroke="{GOLD_BRIGHT}" stroke-width="2.6"/>',
        f'<rect x="-152" y="{deck_y - 54:.1f}" width="304" height="22" rx="10" '
        f'fill="{VERMILION_DEEP}" stroke="{INK}" stroke-width="2.1"/>',
        f'<line x1="-140" y1="{deck_y - 44:.1f}" x2="140" y2="{deck_y - 44:.1f}" stroke="{GOLD_WARM}" stroke-width="1.6" stroke-dasharray="6 5" opacity="0.78"/>',
        f'<g clip-path="url(#{clip_id})">{"".join(passenger_svgs)}'
        f'<rect x="{-hull_w * 0.46:.1f}" y="{canopy_top_y + 12:.1f}" width="{hull_w * 0.92:.1f}" '
        f'height="{deck_y - canopy_top_y - 44:.1f}" fill="url(#{uid}_pavilion_warmth)"/></g>',
        _mandapa_torana_arch(uid, -166.0, 162.0, canopy_top_y + 16, arch_drop=24.0),
        _temple_pillar(uid, -172.0, canopy_top_y + 12, deck_y - 34, w=16.0, back=False),
        _temple_pillar(uid, 166.0, canopy_top_y + 12, deck_y - 34, w=16.0, back=False),
        _swaying_garland(-166.0, canopy_top_y + 18, 0.0, canopy_top_y + 18, 16.0, phase, lag=0.1, n_beads=7),
        _swaying_garland(0.0, canopy_top_y + 18, 160.0, canopy_top_y + 18, 16.0, phase, lag=0.4, n_beads=7),
        _lotus_hull_side(uid, 0.0, deck_y, hull_w, phase),
        _hamsa_prow_side(uid, hull_w * 0.5 - 24.0, deck_y + 14.0, wing_flex, phase, tip_lag=tip_lag),
        _shikhara_canopy_side(uid, 0.0, canopy_top_y, canopy_span, phase, fast=fast),
        # Lush foreground cumulus cloud cushions gently cradling the golden keel
        _keel_cloud_cradle(uid, 6.0, deck_y + 76.0, hull_w * 0.96, mode, phase),
    ]

    base_sc = min(W / 1280.0, H / 720.0) * 0.94
    sx = direction * base_sc
    sy = base_sc
    return (
        f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({pitch:.2f}) scale({sx:.4f} {sy:.4f})">'
        + "\n".join(local_parts)
        + "</g>"
    )


def _render_three_quarter_vimana(
    uid: str,
    mode: str,
    perspective: str,
    passengers: Sequence[str],
    phase: float,
    direction: int,
    W: float,
    H: float,
) -> str:
    """Render Pushpaka Vimana in aerial_34_hero or high_angle_chase 3/4 perspective."""
    is_chase = perspective == "high_angle_chase"
    fast = mode == "battle_swoop" or is_chase
    w_freq = 2.0 if fast else 1.0
    wing_flex = math.sin(phase * math.tau * w_freq) * (11.0 if fast else 7.2)
    tip_lag = math.sin(phase * math.tau * w_freq - 0.65) * (9.5 if fast else 5.8)

    h_bob = math.sin(phase * math.tau) * 10.0 + math.sin(phase * math.tau * 2.0 + 0.5) * 2.5
    if is_chase:
        bob_dx = (phase - 0.5) * 54.0 * direction
        bob_dy = (phase - 0.5) * 18.0 + math.sin(phase * math.tau * 2.0) * 6.5
        pitch = (9.2 + math.cos(phase * math.tau * 2.0) * 1.8) * direction
    elif mode == "divine_takeoff":
        bob_dx = (phase - 0.5) * 50.0 * direction
        bob_dy = (0.5 - phase) * 46.0 + h_bob * 0.45
        pitch = (-6.5 + math.sin(phase * math.tau) * 1.4) * direction
    elif mode == "battle_swoop":
        bob_dx = (phase - 0.5) * 54.0 * direction
        bob_dy = (phase - 0.5) * 18.0 + math.sin(phase * math.tau * 2.0) * 6.5
        pitch = (7.4 + math.cos(phase * math.tau * 2.0) * 1.5) * direction
    else:
        bob_dx = math.sin(phase * math.tau) * 13.0
        bob_dy = h_bob
        pitch = math.cos(phase * math.tau) * 2.6 * direction

    cx = W * (0.48 if is_chase else 0.50) + bob_dx
    cy = H * (0.565 if is_chase else 0.585) + bob_dy
    deck_y = 50.0
    canopy_top_y = -134.0

    p_list = list(passengers)[:4] or ["rama"]
    n = len(p_list)
    has_ravana = any(str(p).strip().lower() == "ravana" for p in p_list)
    base_scale = 0.152 if has_ravana else (0.176 if n <= 2 else (0.158 if n == 3 else 0.144))
    span = 0.0 if n == 1 else (104.0 if n == 2 else (178.0 if n == 3 else 222.0))
    passenger_svgs: List[str] = []
    for idx, pname in enumerate(p_list):
        u = 0.5 if n == 1 else (idx / (n - 1))
        px = -24.0 - span * 0.5 + u * span
        cname = str(pname).strip().lower()
        sc = base_scale * (0.91 if cname == "sita" else 1.0)
        if cname == "ravana":
            sc = 0.154
        py = (deck_y - 32.0) - 440.0 * sc + (u - 0.5) * 9.0
        c_obj = _build_passenger(pname, uid=f"{uid}_34p{idx}", view="3/4", facing=1, mode=mode)
        passenger_svgs.append(_place_and_extract(c_obj, px, py, scale=sc, flip=False))

    clip_id = f"{uid}_34_clip"
    freq = 3.0 if fast else 1.75
    amp = 14.0 if fast else 9.0

    far_wing = (
        f'<g transform="translate(174 {deck_y + 22:.1f}) rotate({12.0 - wing_flex * 0.72:.2f}) scale(-0.78 0.76)" opacity="0.90">'
        f'<path d="M 0 0 C -34 -46, -112 -64, -172 {-36 + tip_lag * 0.6:.1f} '
        f'C -144 -22, -118 -16, -156 -8 C -126 4, -98 6, -134 16 '
        f'C -98 24, -68 20, -96 32 C -54 32, -22 20, 0 12 Z" '
        f'fill="url(#{uid}_wing_back)" stroke="{INK}" stroke-width="2.8" stroke-linejoin="round"/>'
        f'<path d="M -12 -4 C -36 -30, -86 -38, -124 -18 C -98 -8, -76 -4, -104 6 '
        f'C -74 14, -46 12, -10 8 Z" fill="{GOLD_WARM}" stroke="{INK}" stroke-width="1.9"/>'
        f'<path d="M -18 -12 Q -76 -30 -142 -26 M -20 0 Q -72 -8 -126 -2" '
        f'fill="none" stroke="{UMBER}" stroke-width="1.5" opacity="0.68"/>'
        f"</g>"
    )

    local_parts: List[str] = [
        f'<defs><clipPath id="{clip_id}"><rect x="-215" y="{canopy_top_y + 12:.1f}" width="420" height="{deck_y - canopy_top_y - 38:.1f}"/></clipPath></defs>',
        _buoyancy_aura_rings(uid, 4.0, deck_y + 84.0, 228.0, 32.0, mode, phase, view="3/4"),
        far_wing,
        f'<path d="M -154 {canopy_top_y + 12:.1f} L 106 {canopy_top_y + 16:.1f} '
        f'L 106 {deck_y - 26:.1f} L -154 {deck_y - 34:.1f} Z" fill="url(#{uid}_interior)"/>',
        f'<ellipse cx="-24" cy="{(canopy_top_y + deck_y) * 0.5 - 10:.1f}" rx="140" ry="70" fill="url(#{uid}_pavilion_glow)"/>',
        _temple_pillar(uid, -148.0, canopy_top_y + 10, deck_y - 32, w=12.5, back=True),
        _temple_pillar(uid, 98.0, canopy_top_y + 14, deck_y - 26, w=12.5, back=True),
        f'<path d="M -146 {deck_y - 64:.1f} Q -24 {deck_y - 74:.1f} 98 {deck_y - 56:.1f} '
        f'L 100 {deck_y - 22:.1f} L -148 {deck_y - 30:.1f} Z" '
        f'fill="{CRIMSON_VELVET}" stroke="{GOLD_BRIGHT}" stroke-width="2.4"/>',
        f'<path d="M -146 {deck_y - 46:.1f} L 98 {deck_y - 38:.1f} L 98 {deck_y - 18:.1f} L -146 {deck_y - 26:.1f} Z" '
        f'fill="{VERMILION_DEEP}" stroke="{INK}" stroke-width="2.1"/>',
        f'<g clip-path="url(#{clip_id})">{"".join(passenger_svgs)}'
        f'<rect x="-200" y="{canopy_top_y + 12:.1f}" width="380" height="{deck_y - canopy_top_y - 38:.1f}" '
        f'fill="url(#{uid}_pavilion_warmth)"/></g>',
        _mandapa_torana_arch(uid, -162.0, 126.0, canopy_top_y + 15, arch_drop=22.0),
        _temple_pillar(uid, -166.0, canopy_top_y + 14, deck_y - 28, w=16.0, back=False),
        _temple_pillar(uid, 128.0, canopy_top_y + 18, deck_y - 20, w=16.0, back=False),
        f'<path d="M -196 {deck_y + 4:.1f} L 154 {deck_y + 16:.1f} '
        f'C 172 {deck_y + 68:.1f}, 110 {deck_y + 94:.1f}, 10 {deck_y + 92:.1f} '
        f'C -104 {deck_y + 90:.1f}, -182 {deck_y + 64:.1f}, -196 {deck_y + 4:.1f} Z" '
        f'fill="url(#{uid}_hull_grad)" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>',
        "".join(
            f'<path d="M {-164 + i * 40:.1f} {deck_y + 66 + math.sin(i / 7.0 * math.pi) * 18:.1f} '
            f'C {-174 + i * 40:.1f} {deck_y + 22:.1f}, {-146 + i * 40:.1f} {deck_y + 14:.1f}, {-142 + i * 40:.1f} {deck_y + 16:.1f} '
            f'C {-132 + i * 40:.1f} {deck_y + 22:.1f}, {-124 + i * 40:.1f} {deck_y + 58:.1f}, {-126 + i * 40:.1f} {deck_y + 68 + math.sin(i / 7.0 * math.pi) * 16:.1f} Z" '
            f'fill="{"url(#" + uid + "_lotus_petal)" if i % 2 == 0 else "url(#" + uid + "_gold_v)"}" '
            f'stroke="{INK}" stroke-width="2.1"/>'
            for i in range(8)
        ),
        f'<path d="M -182 {deck_y - 34:.1f} L 146 {deck_y - 22:.1f} L 148 {deck_y + 18:.1f} L -180 {deck_y + 6:.1f} Z" '
        f'fill="url(#{uid}_velvet)" stroke="{INK}" stroke-width="2.8" stroke-linejoin="round"/>',
        f'<path d="M -188 {deck_y - 40:.1f} L 152 {deck_y - 28:.1f} L 152 {deck_y - 16:.1f} L -188 {deck_y - 28:.1f} Z" '
        f'fill="url(#{uid}_gold_h)" stroke="{INK}" stroke-width="2.6"/>',
        "".join(
            f'<circle cx="{-148 + i * 45:.1f}" cy="{deck_y - 12 + i * 1.6:.1f}" r="9.0" '
            f'fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="2.0"/>'
            f'<circle cx="{-148 + i * 45:.1f}" cy="{deck_y - 12 + i * 1.6:.1f}" r="3.8" fill="{LOTUS_ROSE}"/>'
            for i in range(7)
        ),
        _swaying_garland(-174, deck_y + 6, -12, deck_y + 14, 32, phase, lag=0.15, n_beads=7),
        _swaying_garland(-12, deck_y + 14, 144, deck_y + 20, 30, phase, lag=0.55, n_beads=7),
        _hamsa_prow_side(uid, 144.0, deck_y + 16.0, wing_flex, phase, tip_lag=tip_lag),
        _shikhara_canopy_side(uid, -18.0, canopy_top_y, 355.0, phase, fast=fast),
        _flutter_pennant(-192.0, canopy_top_y + 4, 96, 20, phase + 0.42, SAFFRON, VERMILION, wave_dir=-1, freq=freq, amp=amp),
        # Lush foreground cumulus cloud cushions gently cradling the golden keel
        _keel_cloud_cradle(uid, -12.0, deck_y + 78.0, 368.0, mode, phase),
    ]

    base_sc = min(W / 1280.0, H / 720.0) * (0.90 if is_chase else 0.92)
    sx = direction * base_sc
    sy = base_sc
    return (
        f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({pitch:.2f}) scale({sx:.4f} {sy:.4f})">'
        + "\n".join(local_parts)
        + "</g>"
    )


def _render_front_vimana(
    uid: str,
    mode: str,
    passengers: Sequence[str],
    phase: float,
    W: float,
    H: float,
) -> str:
    """Render Pushpaka Vimana in majestic symmetrical front_approach view with cumulus cradle & articulated struts."""
    fast = mode == "battle_swoop"
    w_freq = 2.0 if fast else 1.0
    wing_flex = math.sin(phase * math.tau * w_freq) * (9.5 if fast else 6.6)
    tip_lag = math.sin(phase * math.tau * w_freq - 0.6) * (8.2 if fast else 5.2)

    h_bob = math.sin(phase * math.tau) * 10.5 + math.sin(phase * math.tau * 2.0 + 0.5) * 2.4
    if mode == "divine_takeoff":
        bob_dy = (0.5 - phase) * 48.0
        scale_pulse = 0.92 + phase * 0.06
        bank_roll = math.sin(phase * math.tau) * 1.6
    elif mode == "battle_swoop":
        bob_dy = math.sin(phase * math.tau * 2.0) * 7.5
        scale_pulse = 0.93 + phase * 0.07
        bank_roll = math.sin(phase * math.tau * 2.0) * 3.2
    else:
        bob_dy = h_bob
        scale_pulse = 0.94 + math.sin(phase * math.tau) * 0.018
        bank_roll = math.sin(phase * math.tau) * 1.8

    cx = W * 0.50
    cy = H * 0.58 + bob_dy
    deck_y = 52.0
    canopy_top_y = -134.0
    freq = 3.0 if fast else 1.75
    amp = 13.0 if fast else 8.5

    p_list = list(passengers)[:4] or ["rama"]
    n = len(p_list)
    has_ravana = any(str(p).strip().lower() == "ravana" for p in p_list)
    base_scale = 0.152 if has_ravana else (0.174 if n <= 2 else (0.158 if n == 3 else 0.142))
    span = 0.0 if n == 1 else (112.0 if n == 2 else (196.0 if n == 3 else 244.0))
    passenger_svgs: List[str] = []
    for idx, pname in enumerate(p_list):
        u = 0.5 if n == 1 else (idx / (n - 1))
        px = -span * 0.5 + u * span
        cname = str(pname).strip().lower()
        sc = base_scale * (0.91 if cname == "sita" else 1.0)
        if cname == "ravana":
            sc = 0.152
        py = (deck_y - 34.0) - 442.0 * sc
        c_obj = _build_passenger(pname, uid=f"{uid}_fp{idx}", view="front", facing=1, mode=mode)
        passenger_svgs.append(_place_and_extract(c_obj, px, py, scale=sc, flip=False))

    clip_id = f"{uid}_front_clip"

    def _front_wing(side_sign: int) -> str:
        rot = side_sign * (-6.5 + wing_flex)
        strut_rot = wing_flex * 0.32
        ly = tip_lag * 0.65
        return (
            f'<g transform="translate({side_sign * 134:.1f} {deck_y + 18:.1f}) rotate({rot:.2f}) scale({-side_sign:.0f} 1)">'
            # Articulated carved golden wing-crested architectural strut
            f'<g transform="rotate({strut_rot:.2f})">'
            f'<path d="M 18 14 C 2 24, -22 22, -34 4 C -42 -8, -28 -26, -10 -22 C 6 -18, 16 -4, 18 14 Z" '
            f'fill="url(#{uid}_gold_v)" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
            f'<path d="M 8 8 C -6 14, -20 8, -22 -4" fill="none" stroke="{GOLD_SHEEN}" stroke-width="2.0" stroke-linecap="round"/>'
            f'<circle cx="-8" cy="-1" r="7.4" fill="{GOLD_ANTIQUE}" stroke="{INK}" stroke-width="1.5"/>'
            f'<circle cx="-8" cy="-1" r="5.0" fill="{VERMILION}" stroke="{INK}" stroke-width="1.4"/>'
            f'<circle cx="-8" cy="-1" r="2.2" fill="{GOLD_SHEEN}"/>'
            f"</g>"
            f'<path d="M -4 2 C -46 -78, -156 -110, -248 {-66 + ly:.1f} '
            f'C -208 -42, -172 -32, -224 {-16 + ly * 0.85:.1f} '
            f'C -180 0, -142 4, -194 {20 + ly * 0.7:.1f} '
            f'C -142 32, -102 28, -138 {44 + ly * 0.5:.1f} '
            f'C -78 44, -32 28, -4 14 Z" '
            f'fill="url(#{uid}_wing_grad)" stroke="{INK}" stroke-width="3.1" stroke-linejoin="round"/>'
            f'<path d="M -10 -2 C -44 -52, -124 -68, -182 {-34 + ly * 0.55:.1f} '
            f'C -146 -18, -118 -10, -156 {6 + ly * 0.45:.1f} '
            f'C -114 18, -76 14, -106 {28 + ly * 0.35:.1f} '
            f'C -62 30, -28 18, -8 8 Z" '
            f'fill="{GOLD_HIGHLIGHT}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
            f'<path d="M -8 -2 C -32 -32, -84 -40, -122 -18 C -94 -6, -70 2, -94 12 '
            f'C -62 18, -32 14, -8 8 Z" fill="{GOLD_SHEEN}" stroke="{INK}" stroke-width="1.8"/>'
            f'<path d="M -24 -20 Q -110 -50 -210 {-50 + ly * 0.9:.1f} '
            f'M -28 -4 Q -104 -18 -186 {-10 + ly * 0.75:.1f} '
            f'M -24 10 Q -90 14 -152 {22 + ly * 0.6:.1f}" '
            f'fill="none" stroke="{UMBER}" stroke-width="1.7" stroke-linecap="round" opacity="0.70"/>'
            f'<path d="M -14 -24 C -58 -68, -144 -94, -226 {-62 + ly * 0.9:.1f}" '
            f'fill="none" stroke="{GOLD_SHEEN}" stroke-width="2.2" stroke-linecap="round" opacity="0.78"/>'
            f"</g>"
        )

    tassel_sway = math.sin(phase * math.tau) * 4.4
    front_hamsa = (
        f'<g transform="translate(0 {deck_y + 52:.1f})">'
        f'<path d="M -46 -14 C -52 22, -26 48, 0 52 C 26 48, 52 22, 46 -14 '
        f'C 34 -30, -34 -30, -46 -14 Z" fill="url(#{uid}_gold_v)" stroke="{INK}" stroke-width="3.0"/>'
        f'<path d="M -32 0 Q -20 12 -10 2 M 10 2 Q 20 12 32 0 M -26 18 Q -14 28 0 22 Q 14 28 26 18" '
        f'fill="none" stroke="{UMBER}" stroke-width="1.6" stroke-linecap="round" opacity="0.70"/>'
        f'<circle cx="0" cy="18" r="14.5" fill="{LOTUS_ROSE}" stroke="{INK}" stroke-width="2.1"/>'
        f'<circle cx="0" cy="18" r="8.5" fill="{MARIGOLD}" stroke="{INK}" stroke-width="1.4"/>'
        f'<circle cx="0" cy="18" r="4.0" fill="{GOLD_SHEEN}" stroke="{INK}" stroke-width="1.2"/>'
        f'<path d="M -22 -14 C -26 -42, -28 -68, 0 -74 C 28 -68, 26 -42, 22 -14 Z" '
        f'fill="url(#{uid}_gold_v)" stroke="{INK}" stroke-width="2.8"/>'
        f'<path d="M -22 -52 Q -32 -56 -28 -44 M 22 -52 Q 32 -56 28 -44" '
        f'fill="{GOLD_HIGHLIGHT}" stroke="{INK}" stroke-width="1.8" stroke-linecap="round"/>'
        f'<path d="M -22 -24 Q 0 -16 22 -24" fill="none" stroke="{VERMILION}" stroke-width="4.5" stroke-linecap="round"/>'
        f'<path d="M -22 -24 Q 0 -16 22 -24" fill="none" stroke="{GOLD_SHEEN}" stroke-width="1.8" stroke-dasharray="4 4"/>'
        f'<path d="M -18 -70 L -12 -94 L 0 -78 L 12 -94 L 18 -70 Z" '
        f'fill="{GOLD_HIGHLIGHT}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
        f'<path d="M -6 -76 L 0 -98 L 6 -76 Z" fill="{GOLD_SHEEN}" stroke="{INK}" stroke-width="1.9" stroke-linejoin="round"/>'
        f'<circle cx="0" cy="-100" r="4.0" fill="{VERMILION}" stroke="{INK}" stroke-width="1.4"/>'
        f'<path d="M -17 -62 Q -11 -67 -5 -61 M 5 -61 Q 11 -67 17 -62" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round"/>'
        f'<ellipse cx="-11" cy="-57" rx="4.6" ry="3.4" fill="{IVORY}" stroke="{INK}" stroke-width="1.6"/>'
        f'<circle cx="-11" cy="-57" r="2.1" fill="{INK}"/>'
        f'<circle cx="-10" cy="-58" r="0.8" fill="{GOLD_SHEEN}"/>'
        f'<ellipse cx="11" cy="-57" rx="4.6" ry="3.4" fill="{IVORY}" stroke="{INK}" stroke-width="1.6"/>'
        f'<circle cx="11" cy="-57" r="2.1" fill="{INK}"/>'
        f'<circle cx="12" cy="-58" r="0.8" fill="{GOLD_SHEEN}"/>'
        f'<path d="M -9 -46 Q 0 -50 9 -46 L 0 -24 Z" fill="{VERMILION}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
        f'<path d="M 0 -24 Q {tassel_sway * 0.5:.1f} -14 {tassel_sway:.1f} -6" stroke="{GOLD_SHEEN}" stroke-width="1.9" fill="none"/>'
        f'<circle cx="{tassel_sway:.1f}" cy="-4" r="4.2" fill="{LOTUS_ROSE}" stroke="{INK}" stroke-width="1.4"/>'
        f"</g>"
    )

    front_bells = [
        _hanging_bell(-194, canopy_top_y + 8, phase, lag=0.1, scale=1.14),
        _hanging_bell(194, canopy_top_y + 8, phase, lag=0.1, scale=1.14),
    ]
    for b in range(7):
        bx = -156.0 + (b / 6.0) * 312.0
        front_bells.append(_hanging_bell(bx, canopy_top_y + 15, phase, lag=0.15 * abs(b - 3), scale=0.84))

    canopy_front = (
        f'<line x1="0" y1="{canopy_top_y - 114:.1f}" x2="0" y2="{canopy_top_y - 156:.1f}" '
        f'stroke="{GOLD_BRIGHT}" stroke-width="4.0" stroke-linecap="round"/>'
        + _flutter_pennant(0, canopy_top_y - 146, 122, 26, phase, SAFFRON, GOLD_SHEEN, wave_dir=-1, freq=freq, amp=amp, emblem=True)
        + _flutter_pennant(0, canopy_top_y - 146, 122, 26, phase + 0.25, SAFFRON, GOLD_SHEEN, wave_dir=1, freq=freq, amp=amp, emblem=True)
        + _flutter_pennant(-204, canopy_top_y - 12, 86, 20, phase + 0.15, VERMILION, GOLD_HIGHLIGHT, wave_dir=-1, freq=freq, amp=amp * 0.85)
        + _flutter_pennant(204, canopy_top_y - 12, 86, 20, phase + 0.35, VERMILION, GOLD_HIGHLIGHT, wave_dir=1, freq=freq, amp=amp * 0.85)
        + f'<path d="M -68 {canopy_top_y - 64:.1f} C -58 {canopy_top_y - 96:.1f}, -28 {canopy_top_y - 106:.1f}, 0 {canopy_top_y - 108:.1f} '
        f'C 28 {canopy_top_y - 106:.1f}, 58 {canopy_top_y - 96:.1f}, 68 {canopy_top_y - 64:.1f} Z" '
        f'fill="url(#{uid}_gold_v)" stroke="{INK}" stroke-width="2.8"/>'
        + f'<ellipse cx="0" cy="{canopy_top_y - 109:.1f}" rx="22" ry="7.5" fill="{GOLD_ANTIQUE}" stroke="{INK}" stroke-width="2.3"/>'
        + f'<path d="M -9 {canopy_top_y - 114:.1f} Q -12 {canopy_top_y - 125:.1f} 0 {canopy_top_y - 137:.1f} '
        f'Q 12 {canopy_top_y - 125:.1f} 9 {canopy_top_y - 114:.1f} Z" fill="{GOLD_SHEEN}" stroke="{INK}" stroke-width="2.2"/>'
        + f'<circle cx="0" cy="{canopy_top_y - 140:.1f}" r="4.4" fill="{VERMILION}" stroke="{INK}" stroke-width="1.5"/>'
        + f'<path d="M -134 {canopy_top_y - 32:.1f} C -118 {canopy_top_y - 58:.1f}, -88 {canopy_top_y - 68:.1f}, -68 {canopy_top_y - 68:.1f} '
        f'L 68 {canopy_top_y - 68:.1f} C 88 {canopy_top_y - 68:.1f}, 118 {canopy_top_y - 58:.1f}, 134 {canopy_top_y - 32:.1f} Z" '
        f'fill="url(#{uid}_gold_h)" stroke="{INK}" stroke-width="2.8"/>'
        + f'<path d="M -20 {canopy_top_y - 34:.1f} C -20 {canopy_top_y - 60:.1f}, 20 {canopy_top_y - 60:.1f}, 20 {canopy_top_y - 34:.1f} Z" '
        f'fill="{CRIMSON_VELVET}" stroke="{INK}" stroke-width="2.2"/>'
        + f'<path d="M -13 {canopy_top_y - 35:.1f} C -13 {canopy_top_y - 54:.1f}, 13 {canopy_top_y - 54:.1f}, 13 {canopy_top_y - 35:.1f} Z" '
        f'fill="{VERMILION}" stroke="{GOLD_HIGHLIGHT}" stroke-width="1.3"/>'
        + f'<circle cx="0" cy="{canopy_top_y - 45:.1f}" r="4.8" fill="{GOLD_SHEEN}" stroke="{INK}" stroke-width="1.3"/>'
        + f'<path d="M -212 {canopy_top_y - 6:.1f} C -196 {canopy_top_y - 24:.1f}, -156 {canopy_top_y - 34:.1f}, -134 {canopy_top_y - 34:.1f} '
        f'L 134 {canopy_top_y - 34:.1f} C 156 {canopy_top_y - 34:.1f}, 196 {canopy_top_y - 24:.1f}, 212 {canopy_top_y - 6:.1f} '
        f'L 198 {canopy_top_y + 8:.1f} L -198 {canopy_top_y + 8:.1f} Z" '
        f'fill="url(#{uid}_gold_v)" stroke="{INK}" stroke-width="3.0" stroke-linejoin="round"/>'
        + f'<path d="M -212 {canopy_top_y - 6:.1f} Q -206 {canopy_top_y - 22:.1f} -200 {canopy_top_y - 6:.1f} Z '
        f'M 200 {canopy_top_y - 6:.1f} Q 206 {canopy_top_y - 22:.1f} 212 {canopy_top_y - 6:.1f} Z" '
        f'fill="{GOLD_HIGHLIGHT}" stroke="{INK}" stroke-width="1.8"/>'
        + f'<rect x="-186" y="{canopy_top_y + 5:.1f}" width="372" height="13" rx="4" fill="url(#{uid}_velvet)" stroke="{INK}" stroke-width="2.2"/>'
        + "".join(front_bells)
    )

    local_parts: List[str] = [
        f'<defs><clipPath id="{clip_id}"><rect x="-195" y="{canopy_top_y + 12:.1f}" width="390" height="{deck_y - canopy_top_y - 44:.1f}"/></clipPath></defs>',
        _buoyancy_aura_rings(uid, 0.0, deck_y + 90.0, 260.0, 30.0, mode, phase, view="front"),
        _front_wing(-1),
        _front_wing(1),
        f'<rect x="-162" y="{canopy_top_y + 14:.1f}" width="324" height="{deck_y - canopy_top_y - 44:.1f}" fill="url(#{uid}_interior)"/>',
        f'<ellipse cx="0" cy="{(canopy_top_y + deck_y) * 0.5 - 12:.1f}" rx="154" ry="72" fill="url(#{uid}_pavilion_glow)"/>',
        _temple_pillar(uid, -154.0, canopy_top_y + 12, deck_y - 32, w=13.0, back=True),
        _temple_pillar(uid, 154.0, canopy_top_y + 12, deck_y - 32, w=13.0, back=True),
        f'<path d="M -148 {deck_y - 68:.1f} Q 0 {deck_y - 82:.1f} 148 {deck_y - 68:.1f} '
        f'L 152 {deck_y - 34:.1f} L -152 {deck_y - 34:.1f} Z" '
        f'fill="{CRIMSON_VELVET}" stroke="{GOLD_BRIGHT}" stroke-width="2.6"/>',
        f'<rect x="-152" y="{deck_y - 54:.1f}" width="304" height="22" rx="10" fill="{VERMILION_DEEP}" stroke="{INK}" stroke-width="2.1"/>',
        f'<g clip-path="url(#{clip_id})">{"".join(passenger_svgs)}'
        f'<rect x="-188" y="{canopy_top_y + 12:.1f}" width="376" height="{deck_y - canopy_top_y - 44:.1f}" '
        f'fill="url(#{uid}_pavilion_warmth)"/></g>',
        _mandapa_torana_arch(uid, -168.0, 168.0, canopy_top_y + 16, arch_drop=24.0),
        _temple_pillar(uid, -174.0, canopy_top_y + 12, deck_y - 34, w=16.0, back=False),
        _temple_pillar(uid, 174.0, canopy_top_y + 12, deck_y - 34, w=16.0, back=False),
        _swaying_garland(-168.0, canopy_top_y + 18, 0.0, canopy_top_y + 18, 16.0, phase, lag=0.1, n_beads=7),
        _swaying_garland(0.0, canopy_top_y + 18, 168.0, canopy_top_y + 18, 16.0, phase, lag=0.1, n_beads=7),
        f'<path d="M -204 {deck_y + 6:.1f} L 204 {deck_y + 6:.1f} '
        f'C 188 {deck_y + 70:.1f}, 116 {deck_y + 96:.1f}, 0 {deck_y + 102:.1f} '
        f'C -116 {deck_y + 96:.1f}, -188 {deck_y + 70:.1f}, -204 {deck_y + 6:.1f} Z" '
        f'fill="url(#{uid}_hull_grad)" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>',
        "".join(
            f'<path d="M {-176 + i * 44:.1f} {deck_y + 68 + math.sin((i + 0.5) / 8.0 * math.pi) * 24:.1f} '
            f'C {-186 + i * 44:.1f} {deck_y + 20:.1f}, {-158 + i * 44:.1f} {deck_y + 12:.1f}, {-154 + i * 44:.1f} {deck_y + 14:.1f} '
            f'C {-144 + i * 44:.1f} {deck_y + 20:.1f}, {-134 + i * 44:.1f} {deck_y + 62:.1f}, {-132 + i * 44:.1f} {deck_y + 72 + math.sin((i + 0.5) / 8.0 * math.pi) * 20:.1f} Z" '
            f'fill="{"url(#" + uid + "_lotus_petal)" if i % 2 == 0 else "url(#" + uid + "_gold_v)"}" '
            f'stroke="{INK}" stroke-width="2.2"/>'
            for i in range(8)
        ),
        f'<rect x="-192" y="{deck_y - 34:.1f}" width="384" height="42" rx="6" fill="url(#{uid}_velvet)" stroke="{INK}" stroke-width="2.8"/>',
        f'<rect x="-198" y="{deck_y - 40:.1f}" width="396" height="12" rx="5" fill="url(#{uid}_gold_h)" stroke="{INK}" stroke-width="2.6"/>',
        f'<rect x="-196" y="{deck_y + 2:.1f}" width="392" height="11" rx="4" fill="url(#{uid}_gold_h)" stroke="{INK}" stroke-width="2.4"/>',
        "".join(
            f'<circle cx="{-154 + i * 44:.1f}" cy="{deck_y - 13:.1f}" r="9.0" fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="2.0"/>'
            f'<circle cx="{-154 + i * 44:.1f}" cy="{deck_y - 13:.1f}" r="3.8" fill="{LOTUS_ROSE}"/>'
            for i in range(8)
        ),
        _swaying_garland(-186, deck_y + 10, -24, deck_y + 24, 32, phase, lag=0.1, n_beads=7),
        _swaying_garland(24, deck_y + 24, 186, deck_y + 10, 32, phase, lag=0.1, n_beads=7),
        front_hamsa,
        canopy_front,
        # Lush foreground cumulus cloud cushions cradling the symmetrical frontal keel
        _keel_cloud_cradle(uid, 0.0, deck_y + 84.0, 396.0, mode, phase),
    ]

    sc = min(W / 1280.0, H / 720.0) * 0.94 * scale_pulse
    return (
        f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({bank_roll:.2f}) scale({sc:.4f})">'
        + "\n".join(local_parts)
        + "</g>"
    )



# ---------------------------------------------------------------------------
# Bird's-Eye & Top-Down Overhead Pushpaka Vimana Renderer (v54.0.0)
# ---------------------------------------------------------------------------
def _birdseye_cloud_cluster(
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    fill: str,
    stroke: str,
    rim_col: str,
    shadow_col: str,
    opacity: float = 0.90,
) -> str:
    """Organic hand-painted billowing cumulus cloud bank seen from directly above."""
    parts: List[str] = [f'<g opacity="{opacity:.2f}">']
    # Soft warm shadow cast by the cloud onto the terrain far below
    parts.append(
        f'<ellipse cx="{cx - rx * 0.18:.1f}" cy="{cy + ry * 0.28:.1f}" '
        f'rx="{rx * 0.96:.1f}" ry="{ry * 0.78:.1f}" fill="{shadow_col}" opacity="0.22"/>'
    )
    # Unified scalloped organic silhouette path (no internal daisy-ring stroke clutter)
    body_d = (
        f"M {cx - rx * 0.92:.1f} {cy + ry * 0.08:.1f} "
        f"C {cx - rx * 1.04:.1f} {cy - ry * 0.36:.1f}, {cx - rx * 0.62:.1f} {cy - ry * 0.66:.1f}, {cx - rx * 0.36:.1f} {cy - ry * 0.56:.1f} "
        f"C {cx - rx * 0.24:.1f} {cy - ry * 0.96:.1f}, {cx + rx * 0.28:.1f} {cy - ry * 0.94:.1f}, {cx + rx * 0.42:.1f} {cy - ry * 0.54:.1f} "
        f"C {cx + rx * 0.76:.1f} {cy - ry * 0.62:.1f}, {cx + rx * 1.04:.1f} {cy - ry * 0.22:.1f}, {cx + rx * 0.90:.1f} {cy + ry * 0.14:.1f} "
        f"C {cx + rx * 0.96:.1f} {cy + ry * 0.54:.1f}, {cx + rx * 0.54:.1f} {cy + ry * 0.78:.1f}, {cx + rx * 0.22:.1f} {cy + ry * 0.64:.1f} "
        f"C {cx + rx * 0.04:.1f} {cy + ry * 0.88:.1f}, {cx - rx * 0.46:.1f} {cy + ry * 0.84:.1f}, {cx - rx * 0.58:.1f} {cy + ry * 0.56:.1f} "
        f"C {cx - rx * 0.88:.1f} {cy + ry * 0.62:.1f}, {cx - rx * 1.00:.1f} {cy + ry * 0.32:.1f}, {cx - rx * 0.92:.1f} {cy + ry * 0.08:.1f} Z"
    )
    parts.append(
        f'<path d="{body_d}" fill="{fill}" stroke="{stroke}" stroke-width="2.1" stroke-linejoin="round"/>'
    )
    # Soft warm-ochre shaded leeward underside crescent
    parts.append(
        f'<path d="M {cx - rx * 0.76:.1f} {cy + ry * 0.28:.1f} '
        f'Q {cx - rx * 0.18:.1f} {cy + ry * 0.72:.1f} {cx + rx * 0.42:.1f} {cy + ry * 0.48:.1f} '
        f'Q {cx + rx * 0.74:.1f} {cy + ry * 0.36:.1f} {cx + rx * 0.78:.1f} {cy + ry * 0.14:.1f}" '
        f'fill="none" stroke="{shadow_col}" stroke-width="{max(4.0, ry * 0.14):.1f}" stroke-linecap="round" opacity="0.18"/>'
    )
    # Sunlit golden-ivory cumulus cauliflower crown puffs
    hi_lobes = [
        (-0.22, -0.22, 0.38, 0.32),
        (0.24, -0.18, 0.34, 0.28),
        (-0.04, 0.08, 0.40, 0.30),
        (0.42, 0.06, 0.24, 0.20),
    ]
    for hx, hy, hrx, hry in hi_lobes:
        parts.append(
            f'<ellipse cx="{cx + hx * rx:.1f}" cy="{cy + hy * ry:.1f}" '
            f'rx="{hrx * rx:.1f}" ry="{hry * ry:.1f}" fill="{rim_col}" opacity="0.58"/>'
        )
    parts.append("</g>")
    return "\n".join(parts)


def _birdseye_palace_courtyard(cx: float, cy: float, scale: float, storm: bool) -> str:
    """Miniature Ayodhya temple-palace (or Lanka citadel) courtyard complex seen from above."""
    wall = VISTA_HILLS_STORM if storm else VISTA_PALACE_SHADE
    gold = GOLD_ANTIQUE if storm else VISTA_PALACE_GOLD
    roof = GOLD_WARM if storm else GOLD_BRIGHT
    stroke = INK_SOFT if storm else UMBER
    return (
        f'<g transform="translate({cx:.1f} {cy:.1f}) scale({scale:.3f})" opacity="0.82">'
        # Outer fortified courtyard enclosure & cast shadow
        f'<rect x="-70" y="-48" width="144" height="100" rx="6" fill="{INK_SOFT}" opacity="0.22"/>'
        f'<rect x="-74" y="-52" width="144" height="100" rx="5" fill="{wall}" stroke="{stroke}" stroke-width="2.0"/>'
        f'<rect x="-60" y="-38" width="116" height="72" rx="3" fill="{PARCHMENT if not storm else STORM_LOW}" '
        f'stroke="{gold}" stroke-width="1.6" opacity="0.88"/>'
        # Sacred courtyard lotus tank (pushkarini)
        f'<rect x="-48" y="-24" width="32" height="44" rx="3" fill="{VISTA_RIVER}" stroke="{gold}" stroke-width="1.4"/>'
        f'<circle cx="-32" cy="-2" r="5.5" fill="{LOTUS_ROSE}" opacity="0.82"/>'
        # Central golden mandapa temple roof seen from above
        f'<rect x="-4" y="-26" width="52" height="52" rx="4" fill="{gold}" stroke="{stroke}" stroke-width="1.6"/>'
        f'<rect x="6" y="-16" width="32" height="32" rx="3" fill="{roof}" stroke="{stroke}" stroke-width="1.3"/>'
        f'<circle cx="22" cy="0" r="8.5" fill="{GOLD_SHEEN}" stroke="{stroke}" stroke-width="1.2"/>'
        f'<circle cx="22" cy="0" r="3.2" fill="{VERMILION}"/>'
        # Corner watch towers
        f'<circle cx="-72" cy="-50" r="7.5" fill="{gold}" stroke="{stroke}" stroke-width="1.4"/>'
        f'<circle cx="68" cy="-50" r="7.5" fill="{gold}" stroke="{stroke}" stroke-width="1.4"/>'
        f'<circle cx="-72" cy="46" r="7.5" fill="{gold}" stroke="{stroke}" stroke-width="1.4"/>'
        f'<circle cx="68" cy="46" r="7.5" fill="{gold}" stroke="{stroke}" stroke-width="1.4"/>'
        f"</g>"
    )


def _birdseye_terrain_and_cloud_sea(
    uid: str,
    mode: str,
    perspective: str,
    phase: float,
    direction: int,
    W: float,
    H: float,
) -> str:
    """Scrolling top-down aerial terrain map, winding Sarayu river, palaces & cumulus cloud sea."""
    storm = mode == "battle_swoop"
    parts: List[str] = [f'<rect x="0" y="0" width="{W:.0f}" height="{H:.0f}" fill="url(#{uid}_be_ground)"/>']

    # Speed of ground parallax scrolling opposite to flight direction
    speed = 290.0 if storm else (120.0 if mode == "divine_takeoff" else 175.0)
    shift_x = -direction * phase * speed
    zoom_t = (1.0 - phase * 0.08) if mode == "divine_takeoff" else 1.0

    # Plane 1: Overhead patchwork olive valleys, terraced ochre plains & forested hills
    terrace_col = STORM_LOW if storm else VISTA_HILLS_FAR
    valley_col = UMBER if storm else VISTA_FOREST
    grove_col = INK_SOFT if storm else VISTA_FOREST_DEEP
    parts.append(f'<g transform="translate({W * 0.5:.1f} {H * 0.5:.1f}) scale({zoom_t:.4f}) translate({-W * 0.5:.1f} {-H * 0.5:.1f})">')

    # Soft terraced contour patches scrolling smoothly
    patch_specs = [
        (0.10, 0.18, 220, 120, terrace_col, 0.44),
        (0.46, 0.14, 260, 130, valley_col, 0.52),
        (0.84, 0.22, 230, 118, terrace_col, 0.42),
        (0.22, 0.78, 250, 135, valley_col, 0.54),
        (0.66, 0.82, 270, 132, terrace_col, 0.46),
        (0.95, 0.70, 210, 120, valley_col, 0.48),
    ]
    for fx, fy, rx, ry, col, op in patch_specs:
        px = ((fx * W + shift_x * 0.55) % (W + 460.0)) - 230.0
        py = fy * H
        parts.append(
            f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{rx * (W / 1280.0):.1f}" '
            f'ry="{ry * (H / 720.0):.1f}" fill="{col}" opacity="{op:.2f}"/>'
        )

    # Winding sunlit Sarayu river snaking across the overhead landscape
    rv_shift = ((shift_x * 0.65) % (W + 320.0))
    for copy_off in (-W - 320.0, 0.0, W + 320.0):
        rx0 = rv_shift + copy_off
        river_d = (
            f"M {rx0 - 80:.1f} {-30:.1f} "
            f"C {rx0 + W * 0.18:.1f} {H * 0.24:.1f}, {rx0 + W * 0.52:.1f} {H * 0.30:.1f}, {rx0 + W * 0.42:.1f} {H * 0.56:.1f} "
            f"C {rx0 + W * 0.34:.1f} {H * 0.78:.1f}, {rx0 + W * 0.62:.1f} {H * 0.88:.1f}, {rx0 + W * 0.82:.1f} {H + 40:.1f}"
        )
        parts.append(
            f'<path d="{river_d}" fill="none" stroke="{VISTA_HILLS_MID if not storm else STORM_TOP}" '
            f'stroke-width="{74 * (W / 1280.0):.1f}" stroke-linecap="round" opacity="0.52"/>'
        )
        parts.append(
            f'<path d="{river_d}" fill="none" stroke="url(#{uid}_river_grad)" '
            f'stroke-width="{50 * (W / 1280.0):.1f}" stroke-linecap="round" opacity="{0.66 if storm else 0.86:.2f}"/>'
        )
        parts.append(
            f'<path d="{river_d}" fill="none" stroke="{VISTA_RIVER_GLINT}" '
            f'stroke-width="{10 * (W / 1280.0):.1f}" stroke-dasharray="28 34" '
            f'stroke-linecap="round" opacity="{0.36 if storm else 0.72:.2f}"/>'
        )

    # Miniature top-down Ayodhya / Lanka palace courtyards perched near the river bend
    pal_x1 = ((W * 0.76 + shift_x * 0.65) % (W + 320.0)) - 160.0
    pal_x2 = ((W * 0.18 + shift_x * 0.65) % (W + 320.0)) - 160.0
    parts.append(_birdseye_palace_courtyard(pal_x1, H * 0.24, 0.82 * (W / 1280.0), storm))
    parts.append(_birdseye_palace_courtyard(pal_x2, H * 0.77, 0.72 * (W / 1280.0), storm))

    # Top-down tree canopy groves dotting the river banks
    for ti in range(14):
        tx = ((W * ((ti * 0.137 + 0.04) % 1.0) + shift_x * 0.70) % (W + 160.0)) - 80.0
        ty = H * (0.10 + ((ti * 0.23) % 0.82))
        tr = (14.0 + (ti % 4) * 5.5) * (W / 1280.0)
        parts.append(
            f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{tr:.1f}" fill="{grove_col}" opacity="0.52"/>'
            f'<circle cx="{tx + tr * 0.25:.1f}" cy="{ty - tr * 0.22:.1f}" r="{tr * 0.56:.1f}" '
            f'fill="{valley_col}" opacity="0.55"/>'
        )
    parts.append("</g>")

    # Warm atmospheric altitude haze veil separating terrain from cloud sea
    haze_col = STORM_MID if storm else (SUNSET_HORIZON if mode == "ayodhya_return" else VISTA_HAZE)
    parts.append(f'<rect x="0" y="0" width="{W:.0f}" height="{H:.0f}" fill="{haze_col}" opacity="{0.26 if storm else 0.22:.2f}"/>')

    # Plane 2: Drifting overhead cumulus cloud-sea banks gliding beneath the Vimana
    cloud_fill = f"url(#{uid}_cloud_storm)" if storm else f"url(#{uid}_cloud_grad)"
    cloud_stroke = INK_SOFT if storm else CLOUD_DEEP
    rim_col = THUNDER_GOLD if storm else CUMULUS_GOLD_RIM
    shadow_col = INK_SOFT if storm else UMBER

    cloud_banks = [
        (0.12, 0.16, 150, 96, 0.86),
        (0.84, 0.18, 165, 102, 0.84),
        (0.46, 0.62, 195, 118, 0.88),
        (0.16, 0.82, 170, 104, 0.86),
        (0.86, 0.80, 162, 98, 0.86),
        (0.54, 0.12, 140, 84, 0.78),
    ]
    for fx, fy, rx, ry, op in cloud_banks:
        cx = ((fx * W + shift_x * 1.05) % (W + 380.0)) - 190.0
        cy = fy * H + math.sin(phase * math.tau + fx * 6.0) * 5.0
        parts.append(
            _birdseye_cloud_cluster(
                cx, cy, rx * (W / 1280.0), ry * (H / 720.0),
                cloud_fill, cloud_stroke, rim_col, shadow_col, opacity=op,
            )
        )

    # Storm lightning arcs cracking across the cloud sea far below in battle_swoop
    if storm:
        bolt_alpha = 0.52 + 0.34 * abs(math.sin(phase * math.tau * 2.0))
        for bx, by, sc in [(W * 0.16, H * 0.18, 1.0), (W * 0.82, H * 0.72, -0.95)]:
            d_bolt = (
                f"M {bx:.1f} {by:.1f} L {bx + 26 * sc:.1f} {by + 28:.1f} "
                f"L {bx + 8 * sc:.1f} {by + 44:.1f} L {bx + 42 * sc:.1f} {by + 84:.1f} "
                f"L {bx + 24 * sc:.1f} {by + 100:.1f} L {bx + 54 * sc:.1f} {by + 132:.1f}"
            )
            parts.append(
                f'<path d="{d_bolt}" fill="none" stroke="{SAFFRON}" stroke-width="7.0" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="{bolt_alpha * 0.34:.2f}"/>'
                f'<path d="{d_bolt}" fill="none" stroke="{THUNDER_GOLD}" stroke-width="2.8" '
                f'stroke-linecap="round" stroke-linejoin="round" opacity="{bolt_alpha:.2f}"/>'
            )

    return "\n".join(parts)


def _birdseye_cast_shadow(
    uid: str,
    cx: float,
    cy: float,
    yaw: float,
    direction: int,
    base_sc: float,
    wing_flex: float,
    mode: str,
    perspective: str,
    phase: float,
) -> str:
    """Soft foreshortened Pushpaka Vimana cast shadow projected onto the cloud sea/terrain below."""
    is_top = perspective == "top_down"
    alt_factor = (0.62 - phase * 0.08) if mode == "divine_takeoff" else (0.68 if is_top else 0.64)
    off_x = -direction * (74.0 if is_top else 98.0) * base_sc
    off_y = (106.0 if is_top else 132.0) * base_sc + (phase * 24.0 if mode == "divine_takeoff" else 0.0)
    sh_sx = direction * base_sc * alt_factor
    sh_sy = base_sc * alt_factor * (0.90 if is_top else 0.80)
    sh_op = 0.42 if mode == "battle_swoop" else (0.34 if mode == "divine_takeoff" else 0.38)
    wf = wing_flex * 1.4

    # Recognizable swept-wing Hamsa + domed palace + trailing pennant silhouette
    sil = (
        # Swept port & starboard wings
        f'<path d="M 46 -74 C 12 -156, -78 -248, -172 {-252 + wf:.1f} '
        f'C -148 -196, -120 -150, -142 -118 C -106 -96, -68 -86, -24 -74 Z" fill="{INK_SOFT}"/>'
        f'<path d="M 46 74 C 12 156, -78 248, -172 {252 - wf:.1f} '
        f'C -148 196, -120 150, -142 118 C -106 96, -68 86, -24 74 Z" fill="{INK_SOFT}"/>'
        # Central temple hull + Hamsa neck/beak + stern plume
        f'<ellipse cx="-4" cy="0" rx="158" ry="110" fill="{INK_SOFT}"/>'
        f'<path d="M 122 -30 C 178 -24, 224 -12, 258 0 C 224 12, 178 24, 122 30 Z" fill="{INK_SOFT}"/>'
        f'<path d="M -140 -26 C -186 -18, -226 -10, -244 0 C -226 10, -186 18, -140 26 Z" fill="{INK_SOFT}"/>'
        # Trailing pennant shadow ribbon
        f'<path d="M -10 -12 L -215 -18 L -196 0 L -215 18 L -10 12 Z" fill="{UMBER}" opacity="0.65"/>'
    )
    return (
        f'<g transform="translate({cx + off_x:.1f} {cy + off_y:.1f}) rotate({yaw:.2f}) '
        f'scale({sh_sx:.4f} {sh_sy:.4f})" filter="url(#{uid}_shadow_blur)" opacity="{sh_op:.2f}">'
        f"{sil}"
        f"</g>"
    )


def _birdseye_propulsion_vortex_wake(
    uid: str,
    mode: str,
    phase: float,
) -> str:
    """Glowing propulsion cloud-vortex wake streaming beneath & behind the overhead Vimana."""
    storm = mode == "battle_swoop"
    prop_fill = f"url(#{uid}_cloud_storm)" if storm else f"url(#{uid}_cloud_prop)"
    prop_stroke = UMBER if storm else GOLD_ANTIQUE
    ring_col_a = THUNDER_GOLD if storm else SAFFRON
    ring_col_b = SAFFRON if storm else GOLD_BRIGHT
    parts: List[str] = []

    # Radiant warm-gold propulsion halo beneath the hull
    pulse = 1.0 + math.sin(phase * math.tau * 2.0) * 0.05
    parts.append(
        f'<ellipse cx="-26" cy="0" rx="{235 * pulse:.1f}" ry="{182 * pulse:.1f}" '
        f'fill="url(#{uid}_vortex_glow)" opacity="{0.86 if mode == "divine_takeoff" else 0.72:.2f}"/>'
    )

    # Glowing tapered propulsion wake cone streaming aft behind the stern
    wake_w = 136.0 if storm else 112.0
    parts.append(
        f'<path d="M -95 -62 C -175 -78, -265 {-wake_w:.1f}, -355 {-wake_w * 0.85:.1f} '
        f'L -340 0 L -355 {wake_w * 0.85:.1f} C -265 {wake_w:.1f}, -175 78, -95 62 Z" '
        f'fill="url(#{uid}_vortex_glow)" opacity="{0.68 if storm else 0.56:.2f}"/>'
    )

    # Concentric expanding golden lotus-light propulsion vortex rings drifting aft
    n_rings = 5 if mode == "divine_takeoff" else 4
    for i in range(n_rings):
        t = (phase * (1.4 if storm else 1.0) + i / n_rings) % 1.0
        rx = 126.0 + t * (215.0 if mode == "divine_takeoff" else 148.0)
        ry = 98.0 + t * (174.0 if mode == "divine_takeoff" else 118.0)
        rcx = -16.0 - t * (48.0 if mode == "divine_takeoff" else 185.0)
        op = (1.0 - t) * (0.94 if mode == "divine_takeoff" else 0.84)
        col = ring_col_a if i % 2 == 0 else ring_col_b
        parts.append(
            f'<ellipse cx="{rcx:.1f}" cy="0" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'fill="none" stroke="{col}" stroke-width="{6.4 - t * 2.8:.1f}" '
            f'stroke-dasharray="26 12" opacity="{op:.2f}"/>'
        )

    # Twin symmetrical spiraling propulsion cloud-scroll (*megha-lata*) wake vortices
    n_scrolls = 5 if storm else 4
    for side_s in (-1, 1):
        for k in range(n_scrolls):
            ct = (phase * (1.55 if storm else 1.05) + k / n_scrolls) % 1.0
            sx = -118.0 - ct * 245.0
            sy = side_s * (46.0 + ct * 108.0 + math.sin(ct * math.tau + k) * 16.0)
            sc = (0.72 + math.sin(ct * math.pi) * 0.46) * (1.0 - 0.16 * ct)
            op = math.sin(ct * math.pi) * 0.94
            if op > 0.08:
                parts.append(
                    f'<g transform="translate({sx:.1f} {sy:.1f}) rotate({side_s * (16.0 + ct * 28.0):.1f})">'
                    f'{_cloud_scroll_curl(0.0, 0.0, sc, -1, prop_fill, prop_stroke, op)}'
                    f"</g>"
                )

    # Central glowing propulsion wake stream & golden motes trailing behind stern
    for i in range(16):
        mt = (phase * (1.8 if storm else 1.25) + i * 0.067) % 1.0
        mx = -48.0 - mt * 285.0
        my = math.sin(i * 2.1 + mt * 7.5) * (34.0 + mt * 82.0)
        mr = (2.4 + (i % 3) * 1.4) * (1.0 - 0.35 * mt)
        col = THUNDER_GOLD if (storm and i % 2 == 0) else (GOLD_SHEEN if i % 2 == 0 else MARIGOLD)
        parts.append(
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="{mr:.1f}" fill="{col}" opacity="{(1.0 - mt) * 0.88:.2f}"/>'
        )

    # Swept wingtip vortex ribbons curving cleanly backward off both wingtips
    for side_s in (-1, 1):
        wave_y = math.sin(phase * math.tau * 2.0 + side_s) * 10.0
        d_tip = (
            f"M -112 {side_s * 224:.1f} "
            f"C -186 {side_s * 238 + wave_y:.1f}, -248 {side_s * 212 - wave_y:.1f}, -310 {side_s * 230 + wave_y * 0.6:.1f}"
        )
        parts.append(
            f'<path d="{d_tip}" fill="none" stroke="{ring_col_a}" stroke-width="5.2" '
            f'stroke-linecap="round" opacity="0.38"/>'
            f'<path d="{d_tip}" fill="none" stroke="{GOLD_SHEEN}" stroke-width="2.1" '
            f'stroke-linecap="round" opacity="0.72"/>'
        )
    return "\n".join(parts)


def _birdseye_swept_wing(
    uid: str,
    side_sign: int,
    wing_flex: float,
    tip_lag: float,
) -> str:
    """Symmetrical 4-tier swept golden Hamsa wing seen from above, anchored by carved acanthus strut."""
    # side_sign = -1 (port / upper), +1 (starboard / lower)
    rot = side_sign * (wing_flex * 0.62)
    lag = tip_lag * 0.72
    strut_rot = side_sign * (wing_flex * 0.25)

    return (
        f'<g transform="translate(46 {side_sign * 78:.1f}) rotate({rot:.2f}) scale(1 {side_sign})">'
        # Tier 1: Wide primary swept flight feathers (outer golden pinions)
        f'<path d="M 14 4 C -6 66, -74 156, -164 {184 + lag:.1f} '
        f'C -142 146, -122 126, -152 {118 + lag * 0.85:.1f} '
        f'C -126 92, -104 78, -134 {68 + lag * 0.70:.1f} '
        f'C -104 48, -82 40, -106 {28 + lag * 0.55:.1f} '
        f'C -68 20, -32 14, 14 14 Z" '
        f'fill="url(#{uid}_wing_grad)" stroke="{INK}" stroke-width="2.9" stroke-linejoin="round"/>'
        # Tier 2: Secondary mid-wing sculpted golden feathers
        f'<path d="M 10 2 C -8 48, -58 112, -124 {134 + lag * 0.55:.1f} '
        f'C -104 102, -88 86, -112 {80 + lag * 0.45:.1f} '
        f'C -88 58, -68 48, -90 {40 + lag * 0.35:.1f} '
        f'C -58 24, -26 14, 10 10 Z" '
        f'fill="{GOLD_BRIGHT}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
        # Tier 3: Upper covert feather scallops
        f'<path d="M 8 0 C -6 30, -40 72, -86 {84 + lag * 0.30:.1f} '
        f'C -68 60, -56 48, -74 44 C -48 28, -22 14, 8 8 Z" '
        f'fill="{GOLD_HIGHLIGHT}" stroke="{INK}" stroke-width="1.9" stroke-linejoin="round"/>'
        # Tier 4: Inner leading-edge golden shoulder fairing
        f'<path d="M 6 -2 C -4 18, -26 42, -52 46 C -34 28, -16 14, 6 6 Z" '
        f'fill="{GOLD_SHEEN}" stroke="{INK}" stroke-width="1.6"/>'
        # Feather quill rib strokes & leading-edge golden sheen
        f'<path d="M -6 18 Q -66 96 -146 {168 + lag * 0.90:.1f} '
        f'M -14 18 Q -68 70 -132 {114 + lag * 0.75:.1f} '
        f'M -18 16 Q -62 46 -112 {68 + lag * 0.60:.1f} '
        f'M -16 12 Q -52 26 -88 {30 + lag * 0.45:.1f}" '
        f'fill="none" stroke="{UMBER}" stroke-width="1.5" stroke-linecap="round" opacity="0.72"/>'
        f'<path d="M 6 10 C -14 64, -74 144, -152 {174 + lag * 0.90:.1f}" '
        f'fill="none" stroke="{GOLD_SHEEN}" stroke-width="2.3" stroke-linecap="round" opacity="0.82"/>'
        # Articulated carved golden acanthus wing-strut & ruby pivot jewel
        f'<g transform="translate(4 6) rotate({strut_rot:.2f})">'
        f'<path d="M 18 -10 C 24 8, 12 24, -6 22 C -22 20, -28 6, -18 -8 C -8 -18, 10 -18, 18 -10 Z" '
        f'fill="url(#{uid}_gold_v)" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>'
        f'<circle cx="-1" cy="4" r="7.2" fill="{GOLD_ANTIQUE}" stroke="{INK}" stroke-width="1.6"/>'
        f'<circle cx="-1" cy="4" r="4.6" fill="{VERMILION}" stroke="{INK}" stroke-width="1.3"/>'
        f'<circle cx="-1" cy="4" r="1.9" fill="{GOLD_SHEEN}"/>'
        f"</g>"
        f"</g>"
    )


def _birdseye_hamsa_prow(uid: str, phase: float, is_top: bool) -> str:
    """Carved golden Hamsa (celestial swan) prow extending forward (+x) seen from above."""
    tassel_sway = math.sin(phase * math.tau - 0.35) * 7.5
    neck_len = 1.0 if not is_top else 0.95
    return (
        f'<g transform="translate(126 0) scale({neck_len * 1.15:.3f} 1.16)">'
        # Broad sculpted golden Hamsa shoulders & feathered chest base
        f'<path d="M -24 -52 C 12 -48, 38 -32, 48 -18 L 48 18 C 38 32, 12 48, -24 52 Z" '
        f'fill="url(#{uid}_gold_h)" stroke="{INK}" stroke-width="2.8" stroke-linejoin="round"/>'
        # Scalloped golden breast plumage arcs seen from above
        f'<path d="M 0 -36 Q 14 -24 2 -12 M 0 36 Q 14 24 2 12 M 14 -24 Q 26 -12 14 0 Q 26 12 14 24" '
        f'fill="none" stroke="{UMBER}" stroke-width="1.6" stroke-linecap="round" opacity="0.72"/>'
        # Central lotus-rose bow chest medallion
        f'<circle cx="14" cy="0" r="12.5" fill="{LOTUS_ROSE}" stroke="{INK}" stroke-width="2.0"/>'
        f'<circle cx="14" cy="0" r="7.2" fill="{MARIGOLD}" stroke="{INK}" stroke-width="1.4"/>'
        f'<circle cx="14" cy="0" r="3.2" fill="{GOLD_SHEEN}"/>'
        # Graceful forward-extending golden Hamsa neck
        f'<path d="M 38 -18 C 66 -16, 86 -14, 102 -13 C 110 -12, 114 -6, 114 0 '
        f'C 114 6, 110 12, 102 13 C 86 14, 66 16, 38 18 Z" '
        f'fill="url(#{uid}_gold_h)" stroke="{INK}" stroke-width="2.7" stroke-linejoin="round"/>'
        # Specular golden ridge along top of neck
        f'<path d="M 42 0 L 96 0" stroke="{GOLD_SHEEN}" stroke-width="2.4" stroke-linecap="round" opacity="0.82"/>'
        # Jeweled vermilion & gold neck collar band
        f'<path d="M 56 -16 Q 62 0 56 16" fill="none" stroke="{VERMILION}" stroke-width="4.6" stroke-linecap="round"/>'
        f'<path d="M 56 -16 Q 62 0 56 16" fill="none" stroke="{GOLD_SHEEN}" stroke-width="1.8" stroke-dasharray="3 4"/>'
        # Sculpted Hamsa head from above + twin side eyes
        f'<ellipse cx="102" cy="0" rx="18" ry="14" fill="url(#{uid}_dome_radial)" stroke="{INK}" stroke-width="2.5"/>'
        f'<ellipse cx="104" cy="-9.5" rx="4.2" ry="2.6" fill="{IVORY}" stroke="{INK}" stroke-width="1.4"/>'
        f'<circle cx="105" cy="-9.5" r="1.7" fill="{INK}"/>'
        f'<ellipse cx="104" cy="9.5" rx="4.2" ry="2.6" fill="{IVORY}" stroke="{INK}" stroke-width="1.4"/>'
        f'<circle cx="105" cy="9.5" r="1.7" fill="{INK}"/>'
        # Carved 3-prong golden crown crest seen from above
        f'<path d="M 86 -8 L 94 -12 L 100 0 L 94 12 L 86 8 L 92 0 Z" '
        f'fill="{GOLD_HIGHLIGHT}" stroke="{INK}" stroke-width="1.7" stroke-linejoin="round"/>'
        f'<circle cx="95" cy="0" r="3.4" fill="{VERMILION}" stroke="{INK}" stroke-width="1.2"/>'
        # Pointed vermilion Hamsa beak extending forward
        f'<path d="M 116 -8.5 C 128 -7.5, 138 -3.5, 144 0 C 138 3.5, 128 7.5, 116 8.5 Z" '
        f'fill="{VERMILION}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
        f'<path d="M 118 0 L 138 0" stroke="{GOLD_HIGHLIGHT}" stroke-width="1.5" stroke-linecap="round"/>'
        # Swaying lotus-pearl beak tassel streaming in the slipstream
        f'<path d="M 136 2 Q {128:.1f} {12 + tassel_sway * 0.5:.1f} {116:.1f} {18 + tassel_sway:.1f}" '
        f'fill="none" stroke="{GOLD_SHEEN}" stroke-width="1.9" stroke-linecap="round"/>'
        f'<circle cx="{116:.1f}" cy="{18 + tassel_sway:.1f}" r="4.2" fill="{LOTUS_ROSE}" stroke="{INK}" stroke-width="1.3"/>'
        f'<circle cx="{116:.1f}" cy="{18 + tassel_sway:.1f}" r="1.7" fill="{GOLD_SHEEN}"/>'
        f"</g>"
    )


def _birdseye_lotus_roof_dome(uid: str, phase: float, fast: bool, is_top: bool) -> str:
    """Concentric golden lotus-petal roof dome, corner kuta finials & fluttering crimson-saffron pennants."""
    parts: List[str] = []
    # Subtle 2.5D vertical drop-offset in high-angle birdseye (~70 deg) vs pure top_down (~88 deg)
    depth_dy = 0.0 if is_top else -6.5

    # Tier 1: Outer carved golden temple eave (*kapota*) seen from above
    # Slightly darker underside eave edge in high-angle birdseye for palpable 3D height
    if not is_top:
        parts.append(
            f'<rect x="-152" y="-102" width="296" height="212" rx="52" '
            f'fill="{BRONZE_DEEP}" stroke="{INK}" stroke-width="2.6" opacity="0.88"/>'
        )
    parts.append(
        f'<rect x="-150" y="{-108 + depth_dy * 0.3:.1f}" width="292" height="216" rx="50" '
        f'fill="url(#{uid}_gold_v)" stroke="{INK}" stroke-width="3.0"/>'
    )
    # Recessed crimson-velvet eave border with golden filigree dots
    parts.append(
        f'<rect x="-134" y="{-92 + depth_dy * 0.4:.1f}" width="260" height="184" rx="42" '
        f'fill="url(#{uid}_velvet)" stroke="{INK}" stroke-width="2.2"/>'
    )
    parts.append(
        f'<rect x="-126" y="{-84 + depth_dy * 0.45:.1f}" width="244" height="168" rx="38" '
        f'fill="none" stroke="{GOLD_HIGHLIGHT}" stroke-width="1.8" stroke-dasharray="8 6" opacity="0.88"/>'
    )

    # 4 upturned golden corner *kuta* mini-spire finials seen from above
    for kx, ky in ((-134, -90), (126, -90), (-134, 90), (126, 90)):
        k_y = ky + depth_dy * 0.4
        parts.append(
            f'<circle cx="{kx:.1f}" cy="{k_y:.1f}" r="14.5" fill="url(#{uid}_dome_radial)" stroke="{INK}" stroke-width="2.1"/>'
            f'<circle cx="{kx:.1f}" cy="{k_y:.1f}" r="8.0" fill="{GOLD_HIGHLIGHT}" stroke="{INK}" stroke-width="1.4"/>'
            f'<circle cx="{kx:.1f}" cy="{k_y:.1f}" r="3.4" fill="{VERMILION}" stroke="{INK}" stroke-width="1.1"/>'
        )

    # Tier 2: Concentric 16-petal sculpted golden & lotus-rose roof ring
    dcx = -4.0
    dcy = depth_dy * 0.85
    n_outer = 16
    for i in range(n_outer):
        ang = (i / n_outer) * math.tau
        deg = math.degrees(ang)
        col = f"url(#{uid}_lotus_petal)" if i % 2 == 0 else f"url(#{uid}_gold_v)"
        vein = GOLD_SHEEN if i % 2 == 0 else UMBER
        parts.append(
            f'<g transform="translate({dcx:.1f} {dcy:.1f}) rotate({deg:.2f})">'
            f'<path d="M 48 -14 C 74 -20, 96 -12, 108 0 C 96 12, 74 20, 48 14 Z" '
            f'fill="{col}" stroke="{INK}" stroke-width="2.0" stroke-linejoin="round"/>'
            f'<line x1="56" y1="0" x2="96" y2="0" stroke="{vein}" stroke-width="1.4" stroke-linecap="round" opacity="0.72"/>'
            f"</g>"
        )

    # Tier 3: Carved mid shikhara cornice ring with 8 radial crimson *chaitya kudu* arches
    parts.append(
        f'<circle cx="{dcx:.1f}" cy="{dcy:.1f}" r="74" fill="url(#{uid}_dome_radial)" stroke="{INK}" stroke-width="2.8"/>'
    )
    for i in range(8):
        deg = i * 45.0
        parts.append(
            f'<g transform="translate({dcx:.1f} {dcy:.1f}) rotate({deg:.1f})">'
            f'<path d="M 52 -11 C 68 -13, 74 -6, 74 0 C 74 6, 68 13, 52 11 Z" '
            f'fill="{CRIMSON_VELVET}" stroke="{INK}" stroke-width="1.7"/>'
            f'<path d="M 55 -7 C 66 -8, 70 -4, 70 0 C 70 4, 66 8, 55 7 Z" '
            f'fill="{VERMILION}" stroke="{GOLD_HIGHLIGHT}" stroke-width="1.1"/>'
            f'<circle cx="62" cy="0" r="2.8" fill="{GOLD_SHEEN}"/>'
            f"</g>"
        )

    # Tier 4: Inner fluted 12-rib concentric golden lotus dome
    dome_y = dcy + depth_dy * 0.45
    parts.append(
        f'<circle cx="{dcx:.1f}" cy="{dome_y:.1f}" r="52" fill="url(#{uid}_dome_radial)" stroke="{INK}" stroke-width="2.6"/>'
    )
    for i in range(12):
        ang = (i / 12.0) * math.tau
        x1 = dcx + math.cos(ang) * 19.0
        y1 = dome_y + math.sin(ang) * 19.0
        x2 = dcx + math.cos(ang) * 51.0
        y2 = dome_y + math.sin(ang) * 51.0
        rib_col = GOLD_SHEEN if i % 2 == 0 else UMBER
        parts.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{rib_col}" stroke-width="{1.9 if i % 2 == 0 else 1.4:.1f}" opacity="0.74"/>'
        )
    # Inner 8-petal golden lotus crown surrounding the amalaka
    for i in range(8):
        deg = i * 45.0 + 22.5
        parts.append(
            f'<g transform="translate({dcx:.1f} {dome_y:.1f}) rotate({deg:.1f})">'
            f'<path d="M 16 -6 C 26 -9, 34 -5, 39 0 C 34 5, 26 9, 16 6 Z" '
            f'fill="{GOLD_HIGHLIGHT}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'
            f"</g>"
        )

    # Apex: Scalloped antique-gold *amalaka* gear ring + gleaming *kalasha* finial knob
    apex_y = dome_y + depth_dy * 0.35
    parts.append(
        f'<circle cx="{dcx:.1f}" cy="{apex_y:.1f}" r="20" fill="{GOLD_ANTIQUE}" stroke="{INK}" stroke-width="2.3"/>'
    )
    for i in range(12):
        ang = (i / 12.0) * math.tau
        ax1 = dcx + math.cos(ang) * 12.0
        ay1 = apex_y + math.sin(ang) * 12.0
        ax2 = dcx + math.cos(ang) * 19.5
        ay2 = apex_y + math.sin(ang) * 19.5
        parts.append(f'<line x1="{ax1:.1f}" y1="{ay1:.1f}" x2="{ax2:.1f}" y2="{ay2:.1f}" stroke="{INK}" stroke-width="1.3"/>')
    parts.append(
        f'<circle cx="{dcx:.1f}" cy="{apex_y:.1f}" r="11.5" fill="{GOLD_SHEEN}" stroke="{INK}" stroke-width="2.1"/>'
        f'<circle cx="{dcx:.1f}" cy="{apex_y:.1f}" r="5.0" fill="{VERMILION}" stroke="{INK}" stroke-width="1.4"/>'
        f'<circle cx="{dcx + 1.6:.1f}" cy="{apex_y - 1.6:.1f}" r="1.6" fill="{IVORY}"/>'
    )

    # Fluttering crimson-saffron royal pennants streaming backward (-x) from apex & rear finials
    freq = 3.1 if fast else 1.85
    amp = 14.5 if fast else 9.5
    # Rear corner crimson-vermilion pennants
    parts.append(
        _flutter_pennant(
            -134.0, -90.0 + depth_dy * 0.4, 126.0, 19.0, phase + 0.14,
            VERMILION, GOLD_HIGHLIGHT, wave_dir=-1, freq=freq, amp=amp * 0.88, emblem=False,
        )
    )
    parts.append(
        _flutter_pennant(
            -134.0, 90.0 + depth_dy * 0.4, 126.0, 19.0, phase + 0.48,
            CRIMSON_VELVET, GOLD_BRIGHT, wave_dir=-1, freq=freq, amp=amp * 0.88, emblem=False,
        )
    )
    # Central secondary crimson ribbon streaming from apex
    parts.append(
        _flutter_pennant(
            dcx - 4.0, apex_y + 8.0, 146.0, 15.0, phase + 0.24,
            VERMILION, GOLD_HIGHLIGHT, wave_dir=-1, freq=freq * 1.08, amp=amp * 0.82, emblem=False,
        )
    )
    # Grand royal saffron *dhwaja* streaming proudly from the central kalasha finial
    parts.append(
        _flutter_pennant(
            dcx - 4.0, apex_y, 196.0, 27.0, phase,
            SAFFRON, GOLD_SHEEN, wave_dir=-1, freq=freq, amp=amp, emblem=True,
        )
    )
    return "\n".join(parts)


def _render_birdseye_vimana(
    uid: str,
    mode: str,
    perspective: str,
    passengers: Sequence[str],
    phase: float,
    direction: int,
    W: float,
    H: float,
) -> str:
    """Render Pushpaka Vimana in True Bird's-Eye (~70 deg) or Top-Down (~88 deg) aerial view."""
    del passengers  # Roof canopy covers passengers from directly above; signature kept uniform
    is_top = perspective == "top_down"
    fast = mode == "battle_swoop"
    w_freq = 2.0 if fast else 1.0
    wing_flex = math.sin(phase * math.tau * w_freq) * (9.5 if fast else 6.2)
    tip_lag = math.sin(phase * math.tau * w_freq - 0.60) * (8.5 if fast else 5.4)

    # Buoyant aerial glide motion & subtle banking yaw/course-curve (strictly zero border clipping)
    if mode == "divine_takeoff":
        bob_dx = (phase - 0.5) * 44.0 * direction
        bob_dy = math.sin(phase * math.tau) * 8.0
        yaw = math.sin(phase * math.tau) * 3.8 * direction
        scale_pulse = 0.90 + phase * 0.08
    elif mode == "battle_swoop":
        bob_dx = (phase - 0.5) * 52.0 * direction
        bob_dy = math.sin(phase * math.tau * 2.0) * 14.0
        yaw = (7.5 + math.cos(phase * math.tau * 2.0) * 3.2) * direction
        scale_pulse = 0.94 + math.sin(phase * math.tau * 2.0) * 0.02
    else:
        bob_dx = math.sin(phase * math.tau) * 14.0
        bob_dy = math.cos(phase * math.tau) * 9.0
        yaw = math.sin(phase * math.tau) * 2.6 * direction
        scale_pulse = 0.95 + math.sin(phase * math.tau) * 0.015

    cx = W * 0.51 + bob_dx
    cy = H * (0.47 if not is_top else 0.49) + bob_dy
    base_sc = min(W / 1280.0, H / 720.0) * 0.92 * scale_pulse

    # Projected cast shadow on the cloud sea / terrain far below
    shadow_svg = _birdseye_cast_shadow(
        uid, cx, cy, yaw, direction, base_sc, wing_flex, mode, perspective, phase,
    )

    # Hull, stern plume, deck garlands, swept wings, Hamsa prow, and concentric lotus dome
    local_parts: List[str] = [
        _birdseye_propulsion_vortex_wake(uid, mode, phase),
        # Carved upturned golden stern tail-plume seen from above
        f'<path d="M -146 -32 C -188 -26, -222 -14, -238 0 C -222 14, -188 26, -146 32 Z" '
        f'fill="url(#{uid}_gold_h)" stroke="{INK}" stroke-width="2.8" stroke-linejoin="round"/>'
        f'<circle cx="-206" cy="0" r="10.5" fill="{LOTUS_ROSE}" stroke="{INK}" stroke-width="1.9"/>'
        f'<circle cx="-206" cy="0" r="4.8" fill="{GOLD_SHEEN}"/>',
        # Outer sculpted golden lotus hull rim peeking beyond the temple eave
        f'<ellipse cx="-4" cy="0" rx="166" ry="120" fill="url(#{uid}_hull_grad)" stroke="{INK}" stroke-width="3.0"/>'
        f'<ellipse cx="-4" cy="0" rx="158" ry="113" fill="none" stroke="{GOLD_SHEEN}" stroke-width="2.0" opacity="0.72"/>',
        # Port & starboard deck garland bead accents peeking outside the eave
        "".join(
            f'<circle cx="{-104 + i * 32:.1f}" cy="{s * 111:.1f}" r="5.2" '
            f'fill="{LOTUS_ROSE if i % 2 == 0 else MARIGOLD}" stroke="{INK}" stroke-width="1.3"/>'
            for s in (-1, 1)
            for i in range(7)
        ),
        # Symmetrical swept golden wings from above
        _birdseye_swept_wing(uid, -1, wing_flex, tip_lag),
        _birdseye_swept_wing(uid, 1, wing_flex, tip_lag),
        # Carved golden Hamsa prow extending forward
        _birdseye_hamsa_prow(uid, phase, is_top=is_top),
        # Multi-tiered concentric golden lotus-petal roof dome & fluttering crimson-saffron pennants
        _birdseye_lotus_roof_dome(uid, phase, fast=fast, is_top=is_top),
    ]

    sx = direction * base_sc
    sy = base_sc
    vimana_grp = (
        f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({yaw:.2f}) scale({sx:.4f} {sy:.4f})">'
        + "\n".join(local_parts)
        + "</g>"
    )
    return shadow_svg + "\n" + vimana_grp


def _birdseye_foreground_slipstreams(
    uid: str,
    mode: str,
    phase: float,
    direction: int,
    W: float,
    H: float,
) -> str:
    """High-altitude golden wind slipstreams and subtle sun-shaft kiss over the bird's-eye frame."""
    storm = mode == "battle_swoop"
    parts: List[str] = []
    n_streams = 14 if storm else 9
    outer_col = SAFFRON if storm else GOLD_BRIGHT
    inner_col = THUNDER_GOLD if storm else (GOLD_SHEEN if mode == "ayodhya_return" else IVORY)

    for i in range(n_streams):
        t = (phase * (2.2 if storm else 1.3) + i * 0.143) % 1.0
        # Distribute streams above and below the central flight corridor so the lotus dome stays crisp
        band = (0.07 + ((i * 0.08) % 0.19)) if i % 2 == 0 else (0.76 + ((i * 0.08) % 0.19))
        y_base = H * band
        length = (195.0 + (i % 4) * 48.0) if storm else (128.0 + (i % 3) * 38.0)
        if direction > 0:
            x0 = W * (1.14 - t * 1.38)
            x1 = x0 + length
        else:
            x0 = W * (-0.14 + t * 1.38)
            x1 = x0 - length
        mx = (x0 + x1) * 0.5
        my = y_base + math.sin(phase * math.tau + i) * 6.0
        op = 0.68 if storm else 0.50
        parts.append(
            f'<path d="M {x0:.1f} {y_base:.1f} Q {mx:.1f} {my:.1f} {x1:.1f} {y_base:.1f}" '
            f'fill="none" stroke="{outer_col}" stroke-width="{5.6 if storm else 4.0:.1f}" '
            f'stroke-linecap="round" opacity="{op * 0.36:.2f}"/>'
            f'<path d="M {x0:.1f} {y_base:.1f} Q {mx:.1f} {my:.1f} {x1:.1f} {y_base:.1f}" '
            f'fill="none" stroke="{inner_col}" stroke-width="{2.2 if storm else 1.7:.1f}" '
            f'stroke-linecap="round" opacity="{op:.2f}"/>'
        )

    # Subtle diagonal golden sun-shaft wash
    parts.append(_golden_sun_shafts(uid, mode, "aerial_34_hero", phase, direction, W, H, foreground=True))
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------
def pushpaka_vimana_frame(
    mode: str = "royal_cruise",
    passengers: Union[Sequence[str], str] = ("rama", "sita", "lakshmana"),
    phase: float = 0.5,
    view: str = "side",
    direction: int = 1,
    width: int = 1280,
    height: int = 720,
    bg: str = PARCHMENT,
    petals: bool = True,
    uid: Optional[str] = None,
    perspective: Optional[str] = None,
) -> str:
    """Render a complete cinema-grade SVG frame of the Pushpaka Vimana in flight.

    Parameters
    ----------
    mode : str
        One of ``"royal_cruise"``, ``"divine_takeoff"``, ``"battle_swoop"``,
        or ``"ayodhya_return"``.
    passengers : Sequence[str] | str
        1 to 4 built-in kit character names (e.g. ``("rama", "sita", "lakshmana")``,
        ``("rama", "sita", "lakshmana", "hanuman")``, ``("ravana",)``, ``("kubera",)``).
    phase : float
        Normalized animation phase in ``[0.0, 1.0]`` driving wing flex, articulated
        wing-crested struts, cumulus cloud cushions, distant aerial vista parallax,
        pennant cloth wave, swaying temple bells, garland pendulum lag, buoyancy
        rings, banking pitch tilt, and flower petals. NaN/Inf safe.
    view : str
        Camera angle: ``"side"``, ``"3/4"``, ``"front"``, ``"birdseye"``, ``"top_down"``,
        or any aerial perspective name (``"aerial_34_hero"``, ``"high_angle_chase"``,
        ``"low_sky_soar"``, ``"front_approach"``, ``"birdseye"``, ``"top_down"``).
    direction : int
        Horizontal travel direction (``1`` = right, ``-1`` = left) for side and 3/4 views.
    width, height : int
        Output SVG canvas dimensions in pixels (default 1280x720).
    bg : str
        Base parchment/background hex color (strictly warm crayon palette).
    petals : bool
        When True, renders falling *pushpa-vrishti* celestial flower petals.
    uid : Optional[str]
        Optional unique SVG ID prefix to avoid collisions when embedding multiple frames.
    perspective : Optional[str]
        Optional explicit aerial cinema perspective: ``"aerial_34_hero"``,
        ``"high_angle_chase"``, ``"low_sky_soar"``, or ``"front_approach"``.
        Defaults seamlessly from ``view`` for 100% backward compatibility.

    Returns
    -------
    str
        Complete standalone ``<svg>`` XML string ready for CairoSVG / browser rendering.
    """
    m = _norm_mode(mode)
    v, persp = _norm_perspective_and_view(view, perspective)
    d = _norm_direction(direction)
    p = _sanitize_float(phase, 0.5) % 1.0
    W = float(max(320, int(_sanitize_float(width, 1280))))
    H = float(max(180, int(_sanitize_float(height, 720))))
    frame_uid = _clean_uid(uid, prefix="pv")

    if isinstance(passengers, str):
        p_tuple: Tuple[str, ...] = (passengers,)
    else:
        try:
            p_tuple = tuple(passengers) if passengers else ("rama",)
        except TypeError:
            p_tuple = ("rama",)

    defs_svg = _build_defs(frame_uid, m, bg)
    if v == "birdseye":
        sky_svg = _birdseye_terrain_and_cloud_sea(frame_uid, m, persp, p, d, W, H)
        vimana_svg = _render_birdseye_vimana(frame_uid, m, persp, p_tuple, p, d, W, H)
        fg_svg = _birdseye_foreground_slipstreams(frame_uid, m, p, d, W, H)
    else:
        sky_svg = _sky_and_far_clouds(frame_uid, m, persp, p, d, W, H)
        if v == "front":
            vimana_svg = _render_front_vimana(frame_uid, m, p_tuple, p, W, H)
        elif v == "3/4":
            vimana_svg = _render_three_quarter_vimana(frame_uid, m, persp, p_tuple, p, d, W, H)
        else:
            vimana_svg = _render_side_vimana(frame_uid, m, persp, p_tuple, p, d, W, H)
        fg_svg = _foreground_clouds_and_slipstreams(frame_uid, m, v, persp, p, d, W, H)
    petals_svg = _pushpa_vrishti_petals(m, p, d, W, H) if petals else ""

    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W:.0f} {H:.0f}" '
        f'width="{W:.0f}" height="{H:.0f}">\n'
        f"{defs_svg}\n"
        f'<g id="{frame_uid}_scene" filter="url(#crayon)">\n'
        f"{sky_svg}\n"
        f"{vimana_svg}\n"
        f"{fg_svg}\n"
        f"{petals_svg}\n"
        f"</g>\n"
        f"</svg>"
    )
    return _sanitize_svg_colors(svg)


__all__ = [
    "PUSHPAKA_MODES",
    "PUSHPAKA_VIEWS",
    "PUSHPAKA_PERSPECTIVES",
    "USAGE_NOTES",
    "pushpaka_vimana_frame",
]
