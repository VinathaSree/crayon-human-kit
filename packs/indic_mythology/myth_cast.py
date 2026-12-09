"""myth_cast.py (v68.0.0 Track C): Epic Heroes, Heroines, Sages & Mythic Cast — Full Front / 3/4 / Side Facial & Sacred Regalia Parity.
Includes Ravana (ten heads via MultiHead + 10-arm multi-arm combat), Vamana, King Bali, Draupadi, Sita,
Arjuna, Bhima, Karna, Yudhishthira, Valmiki, Vyasa, Narada, and Vishwamitra + MultiHead / halo_svg helpers.
v68.0.0 Track C upgrade: sculpted upper-lash rims & twin warm-ivory eye catchlights, perspective-wrapped forehead
tilak/bindi/tripundra, flush two-tier warm-plum brow-cast crown & jata shadows, single earlobe-anchored ornate
kundala/jhumka/surya-kundala earrings (zero duplicate earrings), Karna's gleaming kavacha-kundala, layered
warm-ivory/silver sage beards & coiled jata topknots, fitted blouse necklines & zari sleeve cuffs + diagonal
sari pallu drapes, layered dhoti pleats, 3-strand yajnopavita, ornate kamarbandh sashes, dynamic arm-aligned
curved keyura armlets & triple kankana bangles, seated nupura anklets, and monotonic auto-UID scoping on uid=None.
usage: python3 myth_cast.py <outdir>   -> elements.svg"""
import sys, os, math
import crayon_human as ch
from crayon_human import Figure, Arm, scene, GOLD, GOLD_D, RED
import sets

_CAST_UID_SEQ = [0]


def _auto_cast_uid(prefix: str = "cst") -> str:
    """Monotonic auto-UID generator ensuring zero duplicate SVG IDs when uid=None."""
    _CAST_UID_SEQ[0] += 1
    return f"{prefix}_{_CAST_UID_SEQ[0]}"


def _resolve_uid(uid, prefix: str = "cst") -> str:
    """Return explicit uid if provided, else allocate a unique monotonic UID."""
    if uid is None or (isinstance(uid, str) and not uid.strip()):
        return _auto_cast_uid(prefix)
    return str(uid)


def _nonfront_jewelry_cast(v, front_j):
    """Strip base crayon_human earrings/armlets/bangles in 3/4 and side views so single earlobe-anchored
    kundalas/jhumkas, dynamic arm-aligned curved keyura armlets, and stacked triple kankana bangles
    render cleanly with zero duplicate earrings or overlap."""
    if _norm_view(v) == "front":
        return front_j
    return tuple(j for j in front_j if j not in ("earrings", "armlets", "bangles"))


USAGE_NOTES = {
    "module": "myth_cast.py",
    "version": "68.0.0",
    "title": "Epic Heroes, Heroines, Sages & Mythic Cast Engine (v68.0.0 Track C Parity)",
    "views": ("front", "three_quarter", "side"),
    "palette_policy": "Warm grainy Shin-chan crayon palette (0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan 175-205 deg S>0.55).",
    "auto_uid_scoping": "All builders and halo_svg accept uid=None and allocate monotonic unique SVG IDs automatically (zero duplicate IDs across multi-figure scenes).",
    "track_c_parity": [
        "Sculpted upper-lash rims, warm upper-lid crease, warm amber iris depth, and twin warm-ivory eye catchlights (#fffaf0 / #ffe9b3) across 3/4 and side views (auto-skips closed/blinking eyes).",
        "Perspective-wrapped forehead tilak, teardrop bindi + maang-tikka, and 3-line vibhuti tripundra + vermilion bindu.",
        "Flush two-tier warm-plum (#3a2418) brow-cast shadows underneath crowns, diadems, pattas, mukutas, and jata topknots.",
        "Single earlobe-anchored Makara-Kundala, Jhumka, and Karna's gleaming Solar Surya-Kundala earrings (zero duplicate earrings).",
        "Karna's gleaming contoured golden Kavacha chest armor with sculpted pectoral bevels, sunburst Surya medallion, and lamellar waist plates.",
        "Layered warm-ivory/silver/bronze-silver sage beards, sculpted mustaches, and 3-tier coiled jata topknots (Valmiki, Vyasa, Narada, Vishwamitra).",
        "Fitted blouse necklines, zari-trimmed cap sleeves, graceful diagonal sari pallu drapes, ornate kamarbandh sashes with mekhala festoons, layered dhoti pleats, 3-strand yajnopavita, dynamic arm-aligned curved keyura armlets, triple stacked kankana bangles, and seated nupura anklets.",
    ],
    "builders": {
        "heroines": ("draupadi", "sita"),
        "epic_warriors": ("arjuna", "bhima", "karna", "yudhishthira"),
        "great_sages": ("valmiki", "vyasa", "narada", "vishwamitra"),
        "mythic_cast": ("ravana", "vamana", "bali"),
    },
}

_BODY_LAYERS = ("back", "arms_back", "legs", "lower", "torso", "torso_fx", "lower2",
                "upper", "arms", "hands", "front", "top")


def _mr():
    import myth_regalia as mr
    return mr


def _cast_gem(x, y, r=7.2, col="#c0392b", rim="#e3b857"):
    return (f'<circle cx="{x}" cy="{y}" r="{r + 2.4:.1f}" fill="{rim}" stroke="#2a1d3a" stroke-width="2.4"/>'
            f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="{col}" stroke="#2a1d3a" stroke-width="2.1"/>'
            f'<circle cx="{x - r * 0.32:.1f}" cy="{y - r * 0.32:.1f}" r="{max(1.8, r * 0.32):.1f}" fill="#f7e9c6" stroke="none"/>')


def _cast_tassel(x, y, col="#b82c24", n=5, ln=46):
    s = "".join(
        f'<path d="M{x} {y} Q{x + (i - (n - 1) / 2) * 13:.1f} {y + ln * .52:.1f} {x + (i - (n - 1) / 2) * 9:.1f} {y + ln:.1f}" fill="none" stroke="{col}" stroke-width="4.2" stroke-linecap="round"/>'
        for i in range(n)
    )
    s += (f'<path d="M{x - 8} {y + 10} Q{x} {y - 2} {x + 8} {y + 10} Q{x} {y + 14} {x - 8} {y + 10} Z" fill="#e3b857" stroke="#2a1d3a" stroke-width="2.6"/>'
          f'<circle cx="{x}" cy="{y}" r="5.5" fill="#e3b857" stroke="#2a1d3a" stroke-width="2.6"/>'
          f'<circle cx="{x - 1.8}" cy="{y - 1.8}" r="1.9" fill="#f7e9c6" stroke="none"/>')
    return s


def gandiva_bow(f):
    """Arjuna's legendary Gandiva recurve bow: heroic-scale gilded-ivory double-recurve limbs, 108-knot gold grip, lotus collars, emerald/ruby gems, makara horn nocks & taut ivory bowstring."""
    return (
        '<line x1="72" y1="-266" x2="72" y2="266" stroke="#2a1d3a" stroke-width="7.5" opacity=".75"/>'
        '<line x1="72" y1="-266" x2="72" y2="266" stroke="#f7e9c6" stroke-width="3.8"/>'
        '<path d="M-12 -52 C-42 -118 -34 -186 24 -232 C46 -250 62 -260 78 -276 C66 -244 48 -216 26 -196 C-12 -162 -10 -106 14 -52 Z" fill="#e8c05c" stroke="#2a1d3a" stroke-width="6.5"/>'
        '<path d="M-12 52 C-42 118 -34 186 24 232 C46 250 62 260 78 276 C66 244 48 216 26 196 C-12 162 -10 106 14 52 Z" fill="#e8c05c" stroke="#2a1d3a" stroke-width="6.5"/>'
        '<path d="M2 -52 C-16 -112 -10 -168 28 -206 C46 -224 60 -240 72 -262 C58 -238 42 -214 24 -198 C-8 -164 -8 -108 12 -52 Z" fill="#a87620" opacity=".52" stroke="none"/>'
        '<path d="M2 52 C-16 112 -10 168 28 206 C46 224 60 240 72 262 C58 238 42 214 24 198 C-8 164 -8 108 12 52 Z" fill="#a87620" opacity=".52" stroke="none"/>'
        '<path d="M-8 -62 C-34 -120 -26 -180 26 -224 C44 -240 58 -252 68 -264" fill="none" stroke="#f7e9c6" stroke-width="3.8" opacity=".94"/>'
        '<path d="M-8 62 C-34 120 -26 180 26 224 C44 240 58 252 68 264" fill="none" stroke="#f7e9c6" stroke-width="3.8" opacity=".94"/>'
        '<path d="M-24 -116 L-4 -108 M-14 -176 L8 -162 M-24 116 L-4 108 M-14 176 L8 162" stroke="#8a5a14" stroke-width="5.5" stroke-linecap="round"/>'
        '<path d="M-24 -116 L-4 -108 M-14 -176 L8 -162 M-24 116 L-4 108 M-14 176 L8 162" stroke="#f7e9c6" stroke-width="2" stroke-linecap="round" opacity=".88"/>'
        '<circle cx="72" cy="-268" r="9.5" fill="#e8c05c" stroke="#2a1d3a" stroke-width="4"/>'
        '<circle cx="72" cy="268" r="9.5" fill="#e8c05c" stroke="#2a1d3a" stroke-width="4"/>'
        '<rect x="-14" y="-54" width="28" height="108" rx="7" fill="#6a2024" stroke="#2a1d3a" stroke-width="6"/>'
        + "".join(f'<path d="M-13 {y} L13 {y + 14} M13 {y} L-13 {y + 14}" stroke="#e8c05c" stroke-width="3.6"/>' for y in (-42, -20, 2, 24))
        + '<path d="M-20 -52 Q0 -72 20 -52 Q0 -42 -20 -52 Z M-20 52 Q0 72 20 52 Q0 42 -20 52 Z" fill="#e8c05c" stroke="#2a1d3a" stroke-width="4.5"/>'
        + _cast_gem(0, -52, 6.2, "#2f8f6a")
        + _cast_gem(0, 52, 6.2, "#2f8f6a")
        + _cast_gem(0, 0, 7.2, "#c0392b")
    )


def divya_bana(f):
    """Arjuna's celestial golden-shafted arrow (Divya Bana): beveled Damascus leaf arrowhead, ruby collar, gold-banded shaft & crimson-ivory fletching."""
    return (
        '<rect x="-5.5" y="-220" width="11" height="356" rx="4" fill="#c99638" stroke="#2a1d3a" stroke-width="5.2"/>'
        '<path d="M-2 -212 V128" stroke="#f7e9c6" stroke-width="2.6" opacity=".88"/>'
        '<path d="M0 -316 L-24 -216 L0 -232 L24 -216 Z" fill="#d4dceb" stroke="#2a1d3a" stroke-width="5.5"/>'
        '<path d="M0 -312 L0 -232 L21 -218 Z" fill="#78829e" opacity=".46" stroke="none"/>'
        '<path d="M-15 -224 L-2 -302" stroke="#f7e9c6" stroke-width="3.2" opacity=".95"/>'
        + _cast_gem(0, -216, 6.2, "#c0392b")
        + '<path d="M-5 86 L-30 132 L-22 162 L-5 138 Z M5 86 L30 132 L22 162 L5 138 Z" fill="#c0392b" stroke="#2a1d3a" stroke-width="4.5"/>'
        + '<path d="M-5 104 L-20 134 L-16 150 L-5 134 Z M5 104 L20 134 L16 150 L5 134 Z" fill="#f7e9c6" stroke="none" opacity=".88"/>'
        + '<circle cx="0" cy="142" r="6.5" fill="#e8c05c" stroke="#2a1d3a" stroke-width="3.2"/>'
    )


def vijaya_bow(f):
    """Karna's legendary Vishwakarma solar bow (Vijaya): heroic-scale crimson-and-burnished-gold recurve limbs, sun-disc ruby medallion at grip, flame tip finials & taut golden bowstring."""
    return (
        '<line x1="74" y1="-272" x2="74" y2="272" stroke="#2a1d3a" stroke-width="7.5" opacity=".75"/>'
        '<line x1="74" y1="-272" x2="74" y2="272" stroke="#f5d88c" stroke-width="3.8"/>'
        '<path d="M-14 -54 C-46 -122 -36 -192 26 -238 C48 -254 64 -264 82 -282 C68 -248 50 -220 28 -200 C-12 -164 -10 -108 16 -54 Z" fill="#b82e24" stroke="#2a1d3a" stroke-width="6.5"/>'
        '<path d="M-14 54 C-46 122 -36 192 26 238 C48 254 64 264 82 282 C68 248 50 220 28 200 C-12 164 -10 108 16 54 Z" fill="#b82e24" stroke="#2a1d3a" stroke-width="6.5"/>'
        '<path d="M-8 -60 C-36 -122 -28 -184 28 -228 C48 -244 62 -256 74 -270" fill="none" stroke="#e8c05c" stroke-width="8.5" stroke-linecap="round"/>'
        '<path d="M-8 60 C-36 122 -28 184 28 228 C48 244 62 256 74 270" fill="none" stroke="#e8c05c" stroke-width="8.5" stroke-linecap="round"/>'
        '<path d="M-10 -64 C-38 -124 -30 -184 26 -228" fill="none" stroke="#f7e9c6" stroke-width="3.2" opacity=".92"/>'
        '<path d="M-10 64 C-38 124 -30 184 26 228" fill="none" stroke="#f7e9c6" stroke-width="3.2" opacity=".92"/>'
        '<path d="M64 -270 Q76 -294 94 -282 Q82 -268 74 -262 Z M64 270 Q76 294 94 282 Q82 268 74 262 Z" fill="#e8c05c" stroke="#2a1d3a" stroke-width="4.2"/>'
        '<rect x="-15" y="-56" width="30" height="112" rx="7" fill="#e8c05c" stroke="#2a1d3a" stroke-width="6"/>'
        + "".join(f'<path d="M-14 {y} H14" stroke="#8a5216" stroke-width="4"/>' for y in (-38, -18, 18, 38))
        + '<circle cx="0" cy="0" r="20" fill="#e8c05c" stroke="#2a1d3a" stroke-width="4.8"/>'
        + _cast_gem(0, 0, 10.5, "#c0392b")
        + _cast_gem(0, -56, 6.0, "#e8602a")
        + _cast_gem(0, 56, 6.0, "#e8602a")
    )


def vasavi_shakti(f):
    """Karna's Indra-gifted Vasavi Shakti: gleaming celestial dart-spear with winged golden lotus guard, beveled Damascus flame-blade, ruby heart & saffron-gold tassel."""
    return (
        '<ellipse cx="0" cy="-326" rx="46" ry="96" fill="#f5d276" opacity=".22" stroke="none"/>'
        '<rect x="-8" y="-232" width="16" height="366" rx="5" fill="#7a241c" stroke="#2a1d3a" stroke-width="6.2"/>'
        '<path d="M-2.5 -224 V126" stroke="#c86842" stroke-width="3.2" opacity=".78"/>'
        + "".join(
            f'<rect x="-12" y="{y}" width="24" height="12" rx="3" fill="#e8c05c" stroke="#2a1d3a" stroke-width="3.6"/>'
            f'<path d="M-9 {y + 3.5} H9" stroke="#f7e9c6" stroke-width="2" opacity=".88"/>'
            for y in (-196, -86, 26, 114)
        )
        + '<path d="M-22 -232 Q-30 -318 0 -428 Q30 -318 22 -232 Z" fill="#e8c86a" stroke="#2a1d3a" stroke-width="6.5"/>'
        + '<path d="M0 -234 V-422 Q26 -318 19 -234 Z" fill="#a87420" opacity=".46" stroke="none"/>'
        + '<path d="M-11 -246 Q-14 -318 -1 -412" fill="none" stroke="#f7e9c6" stroke-width="4.2" opacity=".95"/>'
        + '<path d="M0 -244 V-408" stroke="#6e4a12" stroke-width="3.8"/>'
        + '<path d="M-16 -228 Q-58 -248 -52 -292 Q-30 -266 -12 -260 Z M16 -228 Q58 -248 52 -292 Q30 -266 12 -260 Z" fill="#e8c05c" stroke="#2a1d3a" stroke-width="5"/>'
        + '<path d="M-28 -226 Q-22 -252 0 -252 Q22 -252 28 -226 Q0 -216 -28 -226 Z" fill="#e8c05c" stroke="#2a1d3a" stroke-width="5"/>'
        + _cast_gem(0, -236, 8.2, "#c0392b")
        + _cast_tassel(0, -190, "#e86824", 5, 48)
        + '<path d="M-9 134 L0 172 L9 134 Z" fill="#e8c05c" stroke="#2a1d3a" stroke-width="4.6"/>'
    )


def bhima_gada(f):
    """Bhima's monumental royal heavy Gada: fluted bronze-and-gold melon-ribbed sphere, lotus-petal neck collar, ruby/emerald belt, spire finial, diamond-wrapped haft & bell pommel."""
    return (
        '<path d="M-15 -148 L15 -148 L11 142 L-11 142 Z" fill="#5e2a18" stroke="#2a1d3a" stroke-width="6.8"/>'
        + "".join(f'<path d="M-12 {y} L12 {y + 16} M12 {y} L-12 {y + 16}" stroke="#e8c05c" stroke-width="3.6" opacity=".9"/>' for y in (-118, -82, -46, -10, 26, 62, 98))
        + "".join(
            f'<rect x="-21" y="{y - 8}" width="42" height="16" rx="4" fill="#e8c05c" stroke="#2a1d3a" stroke-width="4.2"/>'
            f'<path d="M-16 {y - 3.5} H16" stroke="#f7e9c6" stroke-width="2.4" opacity=".9"/>'
            for y in (-136, -34, 68, 134)
        )
        + '<path d="M0 -366 Q-94 -330 -94 -258 Q-94 -180 -34 -144 L34 -144 Q94 -180 94 -258 Q94 -330 0 -366 Z" fill="#e0ae42" stroke="#2a1d3a" stroke-width="8"/>'
        + '<path d="M0 -364 Q90 -328 90 -258 Q90 -182 32 -146 L0 -146 Z" fill="#9e6c18" opacity=".46" stroke="none"/>'
        + "".join(f'<path d="M0 -362 Q{dx} -258 {dx * .42:.0f} -148" fill="none" stroke="#885814" stroke-width="5" opacity=".86"/>' for dx in (-80, -44, 44, 80))
        + "".join(f'<path d="M-2 -354 Q{dx} -258 {dx * .44:.0f} -156" fill="none" stroke="#f7e9c6" stroke-width="3.8" opacity=".9"/>' for dx in (-72, -36))
        + '<path d="M0 -362 V-148" stroke="#885814" stroke-width="4.8" opacity=".84"/>'
        + '<path d="M-90 -258 Q0 -226 90 -258" fill="none" stroke="#885814" stroke-width="8"/>'
        + '<path d="M-86 -264 Q0 -234 86 -264" fill="none" stroke="#f7e9c6" stroke-width="3.2" opacity=".88"/>'
        + "".join(f'<path d="M{xx - 11} -146 Q{xx} -170 {xx + 11} -146 Z" fill="#f2d68a" stroke="#2a1d3a" stroke-width="2.8"/>' for xx in (-24, -8, 8, 24))
        + _cast_gem(0, -254, 14.0, "#c0392b")
        + _cast_gem(-48, -248, 8.5, "#2f8f6a")
        + _cast_gem(48, -248, 8.5, "#2f8f6a")
        + '<path d="M-16 -364 L0 -424 L16 -364 Z" fill="#e8c05c" stroke="#2a1d3a" stroke-width="5.5"/>'
        + '<path d="M-6 -368 L-1 -414" stroke="#f7e9c6" stroke-width="3" opacity=".92"/>'
        + _cast_gem(0, -426, 6.8, "#4a7ec4")
        + '<path d="M-34 144 Q0 184 34 144 Z" fill="#e8c05c" stroke="#2a1d3a" stroke-width="5.8"/>'
        + _cast_tassel(0, -142, "#c0392b", 5, 48)
    )


def yudhishthira_shakti(f):
    """Dharmaraja Yudhishthira's royal spear: gold-banded sandalwood haft, lotus-petal socket with emerald/ruby, beveled Damascus leaf-blade, gold wing-lugs & saffron-crimson tassel."""
    return (
        '<rect x="-8" y="-330" width="16" height="476" rx="4" fill="#7a4c28" stroke="#2a1d3a" stroke-width="6.5"/>'
        '<path d="M-2.5 -320 V136" stroke="#c89258" stroke-width="3.2" opacity=".8"/>'
        + "".join(
            f'<rect x="-11" y="{y}" width="22" height="12" rx="3" fill="#e8c05c" stroke="#2a1d3a" stroke-width="3.6"/>'
            f'<path d="M-8 {y + 3.5} H8" stroke="#f7e9c6" stroke-width="2" opacity=".88"/>'
            for y in (-290, -160, -20, 114)
        )
        + '<path d="M-24 -330 Q-30 -408 0 -504 Q30 -408 24 -330 Z" fill="#d4dceb" stroke="#2a1d3a" stroke-width="6.8"/>'
        + '<path d="M0 -332 V-498 Q26 -408 20 -332 Z" fill="#78829e" opacity=".42" stroke="none"/>'
        + '<path d="M-18 -376 L18 -394 M-14 -418 L14 -432 M-10 -454 L10 -464" stroke="#8a96b4" stroke-width="2.4" opacity=".52"/>'
        + '<path d="M0 -490 V-338" stroke="#4f5a76" stroke-width="4.2"/>'
        + '<path d="M-14 -346 Q-17 -408 -2 -488" fill="none" stroke="#f7e9c6" stroke-width="4.2" opacity=".95"/>'
        + '<path d="M-14 -326 Q-50 -342 -46 -380 Q-28 -360 -12 -356 Z M14 -326 Q50 -342 46 -380 Q28 -360 12 -356 Z" fill="#e8c05c" stroke="#2a1d3a" stroke-width="4.8"/>'
        + '<path d="M-26 -324 Q-22 -348 0 -348 Q22 -348 26 -324 Q0 -314 -26 -324 Z" fill="#e8c05c" stroke="#2a1d3a" stroke-width="5"/>'
        + _cast_gem(0, -334, 7.2, "#2f8f6a")
        + _cast_tassel(0, -304, "#c0392b", 5, 54)
        + '<path d="M-9 146 L0 184 L9 146 Z" fill="#e8c05c" stroke="#2a1d3a" stroke-width="4.6"/>'
    )


def _ensure_weapons():
    """Ensure all sacred & royal war props (chandrahasa, maha_khadga, gandiva_bow, vijaya_bow, vasavi_shakti, bhima_gada, yudhishthira_shakti, parashu, trishula_d, nagapasha, maha_dhal, bhala, chakra_d) are registered."""
    _mr()
    ch.PROPS.update(
        gandiva_bow=gandiva_bow,
        divya_bana=divya_bana,
        vijaya_bow=vijaya_bow,
        vasavi_shakti=vasavi_shakti,
        bhima_gada=bhima_gada,
        yudhishthira_shakti=yudhishthira_shakti,
    )
    try:
        import myth_asura  # noqa: F401
        import myth_shakti  # noqa: F401
    except Exception:
        pass


def _norm_view(view):
    _raw = str(view or "front").strip().lower().replace("-", "_").replace(" ", "_")
    if _raw in ("high_angle_40", "40", "40deg", "high_angle", "high40"):
        return "high_angle_40"
    if _raw in ("birdseye_60", "birdseye", "60", "60deg", "overhead", "top_down", "topdown"):
        return "birdseye_60"
    v = (view or "front").lower().replace("-", "_").replace("/", "_")
    if v in ("3_4", "34", "three_quarter", "threequarter", "3_4_left", "3_4_right", "three_quarter_left", "three_quarter_right", "tq_left", "tq_right"):
        return "three_quarter"
    if v in ("side", "profile", "side_left", "side_right", "profile_left", "profile_right"):
        return "side"
    return "front"


def _norm_facing(facing):
    return -1 if (facing is not None and facing < 0) else 1


def _resolve_view_facing(view, facing=None):
    v = _norm_view(view)
    if facing is None:
        vn = str(view or "").strip().lower().replace("-", "_").replace("/", "_").replace(" ", "_")
        if vn.endswith("_left") or vn in ("left", "profile_left"):
            return v, -1
        return v, 1
    return v, _norm_facing(facing)


def _mirror_for(F, svg_str):
    return f'<g transform="translate(1080 0) scale(-1 1)">{svg_str}</g>' if getattr(F, "facing", 1) < 0 else svg_str


def _side_metrics(F):
    if hasattr(F, "_head_metrics_side") and hasattr(F, "_body_metrics_side"):
        return F._head_metrics_side(), F._body_metrics_side()
    hm = dict(occ_x=420, top_y=598, fore_x=627, brow_x=630, glab_x=621, jaw_x=628, nose_x=660, nose_y=795, eye_x=602, eye_y=748, ear_x=500, ear_y=764)
    bm = dict(bx_sh=468, bx_mid=446, bx_lum=486, bx_hip=450, chest_x=630, waist_x=594, hip_x=602, nk_b=482, nk_f=556)
    return hm, bm


def _mix_hex(a, b, t):
    a, b = a.lstrip("#"), b.lstrip("#")
    A = [int(a[i:i + 2], 16) for i in (0, 2, 4)]
    B = [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(A[i] + (B[i] - A[i]) * t))) for i in range(3))


def _is_all_hide_cast(val):
    return val is True or (isinstance(val, str) and val.strip().lower() in ("all", "both"))


def _resolve_unarmed_hide_cast(unarmed, hide_hand_weapon, pose_dict, kw):
    extra_unarmed = bool(kw.pop("unarmed", False)) if isinstance(kw, dict) else False
    pd_unarmed = bool(pose_dict.get("unarmed")) if isinstance(pose_dict, dict) else False
    if bool(unarmed) or extra_unarmed or pd_unarmed:
        return True
    if hide_hand_weapon is not None and hide_hand_weapon is not False:
        return hide_hand_weapon
    if isinstance(pose_dict, dict) and pose_dict.get("hide_hand_weapon"):
        return pose_dict["hide_hand_weapon"]
    return False


def _clone_arm_cast(a, **upd):
    return Arm(
        side=upd.get("side", ("L" if getattr(a, "sd", -1) < 0 else "R")),
        upper=upd.get("upper", a.upper),
        fore=upd.get("fore", a.fore),
        ul=upd.get("ul", a.ul),
        fl=upd.get("fl", a.fl),
        hand=upd.get("hand", a.hand),
        hold=upd.get("hold", a.hold) if "hold" in upd else a.hold,
        hold_angle=upd.get("hold_angle", a.hold_angle),
        dy=upd.get("dy", a.dy),
        hold_dy=upd.get("hold_dy", a.hold_dy),
        hold_dx=upd.get("hold_dx", a.hold_dx),
        back=upd.get("back", a.back),
    )


def _strip_all_weapons_cast(arms):
    if not arms:
        return arms
    return [
        _clone_arm_cast(
            a,
            hold=None,
            hand=("open" if getattr(a, "hold", None) is not None and getattr(a, "hand", None) == "fist" else getattr(a, "hand", "open")),
            hold_angle=0.0,
            hold_dx=0.0,
            hold_dy=0.0,
        )
        for a in arms
    ]


def _apply_hook_and_combat(
    fig_kw,
    pose_dict=None, front_pose=None, front_pose_phase=0.5,
    combat_combo=None, combat_phase=0.5, arm_swings=None,
    hide_hand_weapon=False, blink=None, viseme=None,
    view="front", facing=None, unarmed=False,
):
    """Apply multi_arm_combat (if requested) and universal canon_pose_hook cleanly without double-application."""
    fig_kw = dict(fig_kw)
    eff_hide = _resolve_unarmed_hide_cast(unarmed, hide_hand_weapon, pose_dict, fig_kw)
    all_hide = _is_all_hide_cast(eff_hide)
    if all_hide and fig_kw.get("arms"):
        fig_kw["arms"] = _strip_all_weapons_cast(fig_kw["arms"])

    combat_fx = []
    if combat_combo is not None:
        _ensure_weapons()
        try:
            import multi_arm_combat as _mac
            sw = 148.0 * float(fig_kw.get("build", 1.0) or 1.0)
            new_arms, fx_list = _mac.apply_all_weapon_combat(
                fig_kw.get("arms") or [],
                combo=combat_combo,
                phase=0.5 if combat_phase is None else float(combat_phase),
                view=view,
                facing=facing,
                sw=sw,
            )
            if new_arms:
                fig_kw["arms"] = _strip_all_weapons_cast(new_arms) if all_hide else new_arms
            combat_fx = [] if all_hide else (fx_list or [])
        except Exception:
            pass

    cph_hide = "all" if all_hide else (eff_hide or None)
    hook_active = any(
        x is not None
        for x in (pose_dict, front_pose, arm_swings, cph_hide, blink, viseme)
    )
    if hook_active:
        import canon_pose_hook as _cph
        fig_kw = _cph.apply_pose_dict_to_figure_kwargs(
            fig_kw,
            pose_dict=pose_dict,
            front_pose=front_pose,
            front_pose_phase=front_pose_phase,
            arm_swings=arm_swings,
            hide_hand_weapon=cph_hide,
            blink=blink,
            viseme=viseme,
            view=view,
            facing=facing,
        )
        fig_kw.pop("pose_dict", None)
        fig_kw.pop("front_pose", None)
        fig_kw.pop("arm_swings", None)
        fig_kw.pop("hide_hand_weapon", None)
        # Preserve active viseme (already stripped by canon_pose_hook if rest/none/"")
    if all_hide and fig_kw.get("arms"):
        fig_kw["arms"] = _strip_all_weapons_cast(fig_kw["arms"])
    fig_kw.pop("unarmed", None)
    fig_kw.pop("phase", None)
    fig_kw.pop("clip_u", None)
    return fig_kw, combat_fx


def _ravana_multi_arms(view="front"):
    """Ravana's 10-arm (5 left + 5 right) royal Lanka war-rig for multi-arm combat across front/3/4/side views.
    Upper tiers extend wide enough to frame Ravana's 10-head royal arc without occluding faces or crowns."""
    _ensure_weapons()
    v = _norm_view(view)
    if v == "side":
        # Wide forward/rear silhouette clearance so main head & crown remain 100% unobstructed
        left_spec = [
            ("maha_dhal",    36,   38,   18,  20, False, 200, 198),
            ("vijaya_bow",   64,   82,    8, -14, False, 212, 208),
            ("parashu",      92,  112,   -2, -26, True,  228, 224),
            ("nagapasha",   112,  132,  -12, -18, True,  238, 232),
            ("bhala",       128,  146,  -20, -24, True,  244, 236),
        ]
        right_spec = [
            ("bhima_gada",   38,   42,   18, -18, False, 202, 200),
            ("chandrahasa",  66,   86,    8,  16, False, 218, 214),
            ("divya_bana",   90,  108,   -2,  22, True,  232, 228),
            ("trishula_d",  108,  126,  -12,  18, True,  242, 236),
            ("chakra_d",     78,   94,   28,  12, True,  236, 230),
        ]
    else:
        # Wide 5-tier mandorla framing Ravana's 10-head arc cleanly with zero weapon-over-head overlap
        left_spec = [
            ("maha_dhal",    32,   34,   16,  18, False, 200, 198),
            ("vijaya_bow",   60,   78,    6, -12, False, 214, 210),
            ("parashu",      86,  106,   -2, -28, True,  230, 226),
            ("nagapasha",   106,  126,  -10, -16, True,  244, 238),
            ("bhala",       122,  142,  -18, -22, True,  252, 244),
        ]
        right_spec = [
            ("bhima_gada",   32,   36,   16, -18, False, 200, 198),
            ("chandrahasa",  62,   82,    6,  16, False, 216, 212),
            ("divya_bana",   88,  108,   -2,  24, True,  232, 228),
            ("trishula_d",  108,  128,  -10,  18, True,  244, 238),
            ("chakra_d",    124,  144,  -18,  12, True,  252, 244),
        ]
    out = []
    for k in range(5):
        lp, lu, lf, ldy, lha, lb, lul, lfl = left_spec[k]
        rp, ru, rf, rdy, rha, rb, rul, rfl = right_spec[k]
        out.append(Arm("L", lu, lf, ul=lul, fl=lfl, hand="fist", hold=lp, hold_angle=lha, dy=ldy, back=lb))
        out.append(Arm("R", ru, rf, ul=rul, fl=rfl, hand="fist", hold=rp, hold_angle=rha, dy=rdy, back=rb))
    return out


def halo_svg(x, y, r, col="#ffd27a", uid=None):
    """Luminous divine prabhamandala: soft radial bloom, subtle solar rays, scalloped lotus aura ring, and radiant core."""
    uid = _resolve_uid(uid, "hl")
    core = _mix_hex(col, "#fff8ec", 0.65)
    mid = _mix_hex(col, "#ff9e2c", 0.35)
    rim = _mix_hex(col, "#d97818", 0.55)
    rays = []
    for i in range(16):
        ang = i * 22.5
        r_in = r * 0.30
        r_out = r * (0.94 if i % 2 == 0 else 0.76)
        w = r * (0.045 if i % 2 == 0 else 0.030)
        op = 0.24 if i % 2 == 0 else 0.14
        rays.append(
            f'<polygon points="{x - w:.1f},{y - r_in:.1f} {x:.1f},{y - r_out:.1f} {x + w:.1f},{y - r_in:.1f}" '
            f'transform="rotate({ang:.1f} {x:.1f} {y:.1f})" fill="{core}" opacity="{op:.2f}"/>'
        )
    r_ring = r * 0.62
    petals = []
    for i in range(16):
        ang = i * 22.5
        px, py = x, y - r_ring
        rx, ry = r * 0.075, r * 0.125
        petals.append(
            f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" '
            f'transform="rotate({ang:.1f} {x:.1f} {y:.1f})" fill="{col}" opacity="0.28" '
            f'stroke="{rim}" stroke-width="{max(1.2, r * 0.012):.1f}" stroke-opacity="0.38"/>'
        )
    return (
        f'<defs>'
        f'<radialGradient id="{uid}o" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="{core}" stop-opacity="0.92"/>'
        f'<stop offset="32%" stop-color="{col}" stop-opacity="0.72"/>'
        f'<stop offset="65%" stop-color="{mid}" stop-opacity="0.28"/>'
        f'<stop offset="100%" stop-color="{mid}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'<radialGradient id="{uid}c" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0%" stop-color="#fff8ec" stop-opacity="0.88"/>'
        f'<stop offset="45%" stop-color="{core}" stop-opacity="0.55"/>'
        f'<stop offset="100%" stop-color="{col}" stop-opacity="0"/>'
        f'</radialGradient>'
        f'</defs>'
        f'<g stroke="none">'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 1.12:.1f}" fill="url(#{uid}o)"/>'
        f'{"".join(rays)}'
        f'{"".join(petals)}'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 0.56:.1f}" fill="none" stroke="{rim}" stroke-width="{max(1.5, r * 0.016):.1f}" opacity="0.45"/>'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 0.50:.1f}" fill="none" stroke="{core}" stroke-width="{max(1.0, r * 0.010):.1f}" opacity="0.65" stroke-dasharray="{r * 0.05:.1f} {r * 0.035:.1f}"/>'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 0.48:.1f}" fill="url(#{uid}c)"/>'
        f'</g>'
    )


class MultiHead:
    """Main figure plus extra heads fanned out behind it (front, three_quarter, and side view aware).
    Each extra head strips body/shoulder layers, clips cleanly at the neck base,
    and adds depth-tiered shading and soft cast shadows for natural 3D layering."""

    def __init__(s, main, extras, make, halo=True, aura=None):
        s.main, s.extras, s.make = main, extras, make
        s.px, s.py, s.ps = 540, 745, 1.0
        s.pf = False
        s.halo = bool(halo if aura is None else aura)
        s.view = _norm_view(getattr(main, "view", "front"))
        s.facing = _norm_facing(getattr(main, "facing", 1))

    def place(s, x, y, sc=1.0, flip=False, *, scale=None):
        try:
            if not math.isfinite(float(x)):
                x = 0.0
        except (TypeError, ValueError):
            x = 0.0
        try:
            if not math.isfinite(float(y)):
                y = 0.0
        except (TypeError, ValueError):
            y = 0.0
        raw_sc = scale if scale is not None else sc
        try:
            eff = float(raw_sc)
            if not math.isfinite(eff):
                eff = 1.0
        except (TypeError, ValueError):
            eff = 1.0
        s.main.place(x, y, eff, flip)
        s.px, s.py, s.ps, s.pf = x, y, eff, flip
        return s

    def get_world_sockets(s) -> dict:
        return s.main.get_world_sockets()

    def with_fx(s, fx_specs, *, t=0.5, theme="auto", w=1080, h=1400):
        specs = [fx_specs] if isinstance(fx_specs, (str, dict)) else list(fx_specs or [])
        if not specs:
            return s.svg()
        try:
            import universal_fx_binder as _ufb
            return _ufb.attach_fx_stack(
                s.svg(), specs, t=t,
                x=float(getattr(s, "px", 540.0)), y=float(getattr(s, "py", 460.0)),
                scale=float(getattr(s, "ps", 0.9)),
                view=getattr(s, "view", "front"), facing=getattr(s, "facing", 1),
                entity_kind="multihead", theme=theme, w=w, h=h,
            )
        except Exception:
            return s.svg()

    def svg(s):
        m = s.main
        m_uid = getattr(m, "uid", "mh")
        uid_base = _auto_cast_uid(f"{m_uid}_mh")
        flip_sign = -1 if s.pf else 1
        v = _norm_view(getattr(m, "view", s.view))
        fc = _norm_facing(getattr(m, "facing", s.facing))

        # Perspective compression and rear-offset for 3/4 and side profiles
        if v == "side":
            dx_scale = 0.68
            rear_shift = -42.0 * fc
        elif v == "three_quarter":
            dx_scale = 0.82
            rear_shift = -18.0 * fc
        else:
            dx_scale = 1.0
            rear_shift = 0.0

        ordered = sorted(
            enumerate(s.extras),
            key=lambda item: (round(item[1][1] / 35.0), item[1][2], -abs(item[1][0])),
        )
        scales = [e[2] for e in s.extras] or [1.0]
        min_f, max_f = min(scales), max(scales)
        dys = [e[1] for e in s.extras] or [0.0]
        min_dy, max_dy = min(dys), max(dys)

        defs = [
            f'<radialGradient id="{uid_base}_sh" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#1a0e2e" stop-opacity="0.48"/>'
            f'<stop offset="55%" stop-color="#1a0e2e" stop-opacity="0.24"/>'
            f'<stop offset="100%" stop-color="#1a0e2e" stop-opacity="0"/>'
            f'</radialGradient>',
            f'<radialGradient id="{uid_base}_fc" cx="50%" cy="50%" r="50%">'
            f'<stop offset="0%" stop-color="#1e1036" stop-opacity="0.85"/>'
            f'<stop offset="68%" stop-color="#1e1036" stop-opacity="0.55"/>'
            f'<stop offset="100%" stop-color="#1e1036" stop-opacity="0"/>'
            f'</radialGradient>',
            f'<linearGradient id="{uid_base}_nk" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="#1a0e2e" stop-opacity="0"/>'
            f'<stop offset="50%" stop-color="#1a0e2e" stop-opacity="0.34"/>'
            f'<stop offset="100%" stop-color="#1a0e2e" stop-opacity="0.68"/>'
            f'</linearGradient>',
        ]

        out = ""
        for rank, (i, (dx, dy, f, em, tilt)) in enumerate(ordered):
            fig = s.make(f"{m_uid}h{i}", em, tilt * flip_sign)
            if hasattr(fig, "layers"):
                for k in _BODY_LAYERS:
                    if k in fig.layers:
                        fig.layers[k].clear()

            adj_dx = dx * dx_scale + rear_shift
            adj_dy = dy + (22.0 if dx * fc > 0 else (-18.0 if dx * fc < 0 else -14.0)) if v == "side" else dy
            sx = s.px + adj_dx * s.ps * flip_sign
            sy = s.py + adj_dy * s.ps
            sc = s.ps * f
            fig.place(sx, sy, sc, s.pf)

            f_norm = 1.0 - ((f - min_f) / (max_f - min_f)) if max_f > min_f else 0.35
            dy_norm = (max_dy - dy) / (max_dy - min_dy) if max_dy > min_dy else 0.35
            depth = min(1.0, max(0.0, 0.55 * f_norm + 0.45 * dy_norm))

            if hasattr(fig, "add"):
                if v == "side":
                    hm, bm = _side_metrics(fig)
                    nk_cx = (bm["nk_b"] + bm["nk_f"]) * 0.5
                    fc_cx = (hm["occ_x"] + hm["fore_x"]) * 0.5
                    fig.add("neck", _mirror_for(fig,
                        f'<ellipse cx="{nk_cx:.0f}" cy="918" rx="60" ry="36" fill="url(#{uid_base}_nk)" stroke="none"/>'))
                    shade_op = 0.08 + 0.22 * depth
                    fig.add("head_fx", _mirror_for(fig,
                        f'<ellipse cx="{fc_cx:.0f}" cy="744" rx="112" ry="136" fill="url(#{uid_base}_fc)" opacity="{shade_op:.2f}" stroke="none"/>'))
                elif v == "three_quarter":
                    fig.add("neck", _mirror_for(fig,
                        f'<ellipse cx="546" cy="918" rx="68" ry="38" fill="url(#{uid_base}_nk)" stroke="none"/>'))
                    shade_op = 0.08 + 0.22 * depth
                    fig.add("head_fx", _mirror_for(fig,
                        f'<ellipse cx="548" cy="744" rx="114" ry="138" fill="url(#{uid_base}_fc)" opacity="{shade_op:.2f}" stroke="none"/>'))
                else:
                    fig.add("neck",
                        f'<ellipse cx="540" cy="918" rx="74" ry="38" fill="url(#{uid_base}_nk)" stroke="none"/>')
                    shade_op = 0.08 + 0.22 * depth
                    fig.add("head_fx",
                        f'<ellipse cx="540" cy="744" rx="116" ry="138" fill="url(#{uid_base}_fc)" opacity="{shade_op:.2f}" stroke="none"/>')

            cid = f"{uid_base}_{i}"
            clip_x = sx - 220 * sc
            clip_y = sy - 520 * sc
            clip_w = 440 * sc
            clip_bottom = sy + 170 * sc
            clip_path = (
                f'M{clip_x:.1f} {clip_y:.1f} H{clip_x + clip_w:.1f} '
                f'V{clip_bottom - 24 * sc:.1f} '
                f'Q{sx:.1f} {clip_bottom + 22 * sc:.1f} {clip_x:.1f} {clip_bottom - 24 * sc:.1f} Z'
            )
            defs.append(f'<clipPath id="{cid}"><path d="{clip_path}"/></clipPath>')

            sh_rx = 136 * sc
            sh_ry = 190 * sc
            sh_dx = (10 if dx * fc < 0 else (-10 if dx * fc > 0 else 0)) * sc * flip_sign
            out += (
                f'<ellipse cx="{sx + sh_dx:.1f}" cy="{sy - 18 * sc:.1f}" rx="{sh_rx:.1f}" ry="{sh_ry:.1f}" '
                f'fill="url(#{uid_base}_sh)" opacity="{0.56 - 0.18 * depth:.2f}"/>'
                f'<g clip-path="url(#{cid})">{fig.svg()}</g>'
            )

        front_shadow = (
            f'<ellipse cx="{s.px:.1f}" cy="{s.py - 32 * s.ps:.1f}" '
            f'rx="{172 * s.ps:.1f}" ry="{260 * s.ps:.1f}" '
            f'fill="url(#{uid_base}_sh)" opacity="0.74"/>'
        )
        return f'<defs>{"".join(defs)}</defs>{out}{front_shadow}{m.svg()}'


class HaloMulti(MultiHead):
    """MultiHead with a toggleable luminous divine prabhamandala halo behind all heads."""

    def __init__(s, main, extras, make, halo=True, aura=None, halo_col="#ffd98a", halo_r=390.0):
        super().__init__(main, extras, make, halo=halo, aura=aura)
        s.halo_col = halo_col
        s.halo_r = halo_r

    def svg(s):
        if not s.halo:
            return super().svg()
        m_uid = getattr(s.main, "uid", "hm")
        return halo_svg(s.px, s.py - 12 * s.ps, s.halo_r * s.ps, col=s.halo_col, uid=_auto_cast_uid(f"{m_uid}_hm")) + super().svg()


def _ravana_kw(em="angry", view="front", facing=None, **o):
    v, fc = _resolve_view_facing(view, facing)
    kw = dict(
        gender="male", pose="stand", skin="dark", hair="baldhead", face="square",
        beard="handlebar", build=1.22, upper="bare", lower="dhoti", lower_color="#8e2a2a",
        headwear=None,
        jewelry=("earrings", "armlets", "bangles", "necklace"),
        expression=em, view=v, facing=fc,
    )
    kw.update(o)
    return kw


def _decorate_ravana(fig, is_main=True):
    """Add royal Lanka king iconography: unified kirita_makuta crown across all 3 views, Shaivite forehead tripundra & royal multi-strand chest hara."""
    v = _norm_view(getattr(fig, "view", "front"))
    _mr().wear(fig, "kirita_makuta")
    if v != "front":
        _mr().wear(fig, "tripundra", col="#e8e2d8", bindu=RED, belly=False)
    else:
        fig.add("face",
                '<g stroke="#e8e2d8" stroke-width="6.5" fill="none" opacity="0.82">'
                '<path d="M498 638 Q540 645 582 638"/>'
                '<path d="M495 651 Q540 658 585 651"/>'
                '<path d="M498 664 Q540 671 582 664"/></g>'
                f'<circle cx="540" cy="654" r="6" fill="{RED}" stroke="#2a1f45" stroke-width="2.5"/>')

    if is_main:
        if v == "three_quarter":
            fig.add("front", _mirror_for(fig,
                f'<path d="M462 952 Q562 1094 636 952" fill="none" stroke="#2a1f45" stroke-width="17"/>'
                f'<path d="M462 952 Q562 1094 636 952" fill="none" stroke="{GOLD}" stroke-width="9.5"/>'
                f'<path d="M468 960 Q562 1086 630 960" fill="none" stroke="#fff0b8" stroke-width="2.8" stroke-dasharray="4 14" opacity="0.85"/>'
                f'<polygon points="562,1038 580,1060 562,1084 544,1060" fill="{GOLD}" stroke="#2a1f45" stroke-width="4.5"/>'
                f'<polygon points="562,1046 573,1060 562,1074 551,1060" fill="#1e8a5c" stroke="#2a1f45" stroke-width="2.8"/>'
                f'<circle cx="562" cy="1060" r="4.5" fill="#8ab894" stroke="none"/>'
                f'<path d="M460 1236 Q558 1276 632 1234" fill="none" stroke="{GOLD}" stroke-width="6.5" opacity="0.9"/>'
                f'<circle cx="560" cy="1248" r="13" fill="{GOLD}" stroke="#2a1f45" stroke-width="4"/>'
                f'<circle cx="560" cy="1248" r="6" fill="{RED}" stroke="none"/>'))
        elif v == "side":
            _, bm = _side_metrics(fig)
            nk_b, cx, wx = bm["nk_b"], bm["chest_x"], bm["waist_x"]
            bx_l = bm["bx_lum"]
            fig.add("front", _mirror_for(fig,
                f'<path d="M{nk_b + 8:.0f} 950 Q{cx - 10:.0f} 1054 {cx + 4:.0f} 1068" fill="none" stroke="#2a1f45" stroke-width="15"/>'
                f'<path d="M{nk_b + 8:.0f} 950 Q{cx - 10:.0f} 1054 {cx + 4:.0f} 1068" fill="none" stroke="{GOLD}" stroke-width="8.5"/>'
                f'<path d="M{nk_b + 12:.0f} 956 Q{cx - 8:.0f} 1050 {cx + 2:.0f} 1064" fill="none" stroke="#fff0b8" stroke-width="2.6" stroke-dasharray="4 12" opacity="0.85"/>'
                f'<polygon points="{cx + 4:.0f},1048 {cx + 16:.0f},1068 {cx + 4:.0f},1088 {cx - 8:.0f},1068" fill="{GOLD}" stroke="#2a1f45" stroke-width="4"/>'
                f'<polygon points="{cx + 4:.0f},1055 {cx + 11:.0f},1068 {cx + 4:.0f},1081 {cx - 3:.0f},1068" fill="#1e8a5c" stroke="#2a1f45" stroke-width="2.4"/>'
                f'<circle cx="{cx + 4:.0f}" cy="1068" r="3.4" fill="#8ab894" stroke="none"/>'
                f'<path d="M{bx_l:.0f} 1236 Q{(bx_l + wx) * 0.55:.0f} 1262 {wx + 4:.0f} 1238" fill="none" stroke="{GOLD}" stroke-width="6.5" opacity="0.9"/>'
                f'<circle cx="{wx + 2:.0f}" cy="1242" r="11" fill="{GOLD}" stroke="#2a1f45" stroke-width="3.8"/>'
                f'<circle cx="{wx + 2:.0f}" cy="1242" r="5" fill="{RED}" stroke="none"/>'))
        else:
            fig.add("front",
                    f'<path d="M432 952 Q540 1098 648 952" fill="none" stroke="#2a1f45" stroke-width="18"/>'
                    f'<path d="M432 952 Q540 1098 648 952" fill="none" stroke="{GOLD}" stroke-width="10"/>'
                    f'<path d="M438 960 Q540 1090 642 960" fill="none" stroke="#fff0b8" stroke-width="3" stroke-dasharray="4 14" opacity="0.85"/>'
                    f'<polygon points="540,1040 560,1062 540,1088 520,1062" fill="{GOLD}" stroke="#2a1f45" stroke-width="5"/>'
                    f'<polygon points="540,1048 552,1062 540,1078 528,1062" fill="#1e8a5c" stroke="#2a1f45" stroke-width="3"/>'
                    f'<circle cx="540" cy="1062" r="5" fill="#8ab894" stroke="none"/>'
                    f'<path d="M440 1236 Q540 1278 640 1236" fill="none" stroke="{GOLD}" stroke-width="7" opacity="0.9"/>'
                    f'<circle cx="540" cy="1248" r="14" fill="{GOLD}" stroke="#2a1f45" stroke-width="4.5"/>'
                    f'<circle cx="540" cy="1248" r="6.5" fill="{RED}" stroke="none"/>')


def ravana(
    uid=None, em="angry", arms=None, heads_em=None, view="front", facing=None,
    pose_dict=None, front_pose=None, front_pose_phase=0.5,
    combat_combo=None, combat_phase=0.5, arm_swings=None,
    hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
    halo=True, aura=None, **o,
):
    uid = _resolve_uid(uid, "rav")
    v, fc = _resolve_view_facing(view, facing)
    kw = dict(o)
    kw.pop("halo", None)
    kw.pop("aura", None)
    show_halo = bool(halo if aura is None else aura)

    # Multi-arm war rig when combat_combo is active
    if arms is not None:
        base_arms = arms
    elif combat_combo is not None:
        base_arms = _ravana_multi_arms(view=v)
    elif v == "side":
        base_arms = [Arm("L", -16, -42, hand="fist"), Arm("R", 44, 96, hand="open")]
    elif v == "three_quarter":
        base_arms = [Arm("L", 36, -52, hand="fist"), Arm("R", 52, 92, hand="open")]
    else:
        base_arms = [Arm("L", 40, -60, hand="fist"), Arm("R", 75, -88, hand="open")]

    # Grounded heroic war-stance when combat_combo is active and caller did not override legs
    if combat_combo is not None and "legs" not in kw and front_pose is None and not (
        isinstance(pose_dict, dict) and any(k in pose_dict for k in ("legs", "l_leg", "r_leg", "l_hip", "r_hip"))
    ):
        ph = max(0.0, min(1.0, float(0.5 if combat_phase is None else combat_phase)))
        sw = math.sin(ph * math.pi)
        if v == "side":
            kw["legs"] = {
                "L": {"thigh": round(-16.0 - 4.0 * sw, 1), "shin": 10.0, "lift": 0.0},
                "R": {"thigh": round(20.0 + 4.0 * sw, 1), "shin": -6.0, "lift": 0.0},
            }
        else:
            kw["legs"] = {
                "L": {"thigh": round(14.0 + 4.0 * sw, 1), "shin": 2.0, "lift": 0.0},
                "R": {"thigh": round(14.0 + 4.0 * sw, 1), "shin": 2.0, "lift": 0.0},
            }

    fig_kw = _ravana_kw(em, view=v, facing=fc, arms=base_arms, **kw)
    fig_kw, combat_fx = _apply_hook_and_combat(
        fig_kw,
        pose_dict=pose_dict,
        front_pose=front_pose,
        front_pose_phase=front_pose_phase,
        combat_combo=combat_combo,
        combat_phase=combat_phase,
        arm_swings=arm_swings,
        hide_hand_weapon=hide_hand_weapon,
        blink=blink,
        viseme=viseme,
        view=v,
        facing=fc,
        unarmed=unarmed,
    )

    main = Figure(uid, **fig_kw)
    main.halo = show_halo
    if pose_dict is not None:
        main.pose_dict = pose_dict
    if hide_hand_weapon is not None:
        main.hide_hand_weapon = hide_hand_weapon
    if viseme is not None:
        main.viseme = viseme
    if arm_swings is not None:
        main.arm_swings = arm_swings

    _decorate_ravana(main, is_main=True)
    if combat_fx:
        main.add("fx", "".join(combat_fx))

    # Harmonious 10-head royal arc: all 10 faces clearly legible and balanced
    fan = [
        (0, -328, .54, "angry", 0),
        (-202, -280, .56, "laugh", -7),
        (202, -280, .56, "smug", 7),
        (-320, -172, .58, "stern", -10),
        (320, -172, .58, "angry", 10),
        (-392, -36, .60, "smug", -12),
        (392, -36, .60, "laugh", 12),
        (-182, -100, .68, "angry", -6),
        (182, -100, .68, "stern", 6),
    ]
    if heads_em:
        fan = [(a, b, c, heads_em, e) for a, b, c, d, e in fan]

    _rav_eyes = kw.get("eyes", fig_kw.get("eyes"))
    _rav_expr_kw = kw.get("expression")
    _rav_eff_expr = str(fig_kw.get("expression", em) or "").strip().lower()
    _rav_force_expr = _rav_expr_kw if _rav_expr_kw is not None else (
        fig_kw.get("expression") if _rav_eff_expr in ("meditative", "dhyana", "sleep", "sleeping", "closed") else None
    )

    def make(u, em_, tilt):
        head_extra = {"blink": blink} if blink is not None else {}
        if _rav_eyes is not None:
            head_extra["eyes"] = _rav_eyes
        if _rav_force_expr is not None and not heads_em:
            head_extra["expression"] = _rav_force_expr
        f = Figure(u, **_ravana_kw(em_, view=v, facing=fc, head_tilt=tilt, arms=[Arm("L", 10, 5), Arm("R", 10, 5)], **head_extra))
        _decorate_ravana(f, is_main=False)
        return f

    return MultiHead(main, fan, make, halo=show_halo)


def vamana(
    uid=None, em="calm", hold=True, arms=None, legs=None, view="front", facing=None,
    pose_dict=None, front_pose=None, front_pose_phase=0.5,
    combat_combo=None, combat_phase=0.5, arm_swings=None,
    hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
    halo=True, aura=None, **o,
):
    uid = _resolve_uid(uid, "vam")
    v, fc = _resolve_view_facing(view, facing)
    jew = ("mala", "tilak", "armlets") if v == "front" else ("mala", "armlets")
    kw = dict(o)
    kw.pop("halo", None)
    kw.pop("aura", None)
    show_halo = bool(halo if aura is None else aura)
    pose_val = kw.pop("pose", "stand")
    expr_val = kw.pop("expression", em)
    if arms:
        base_arms = arms
    elif hold:
        if v == "side":
            base_arms = [Arm("L", -8, -14), Arm("R", 38, 108, hand="fist", hold="gada")]
        elif v == "three_quarter":
            base_arms = [Arm("L", 8, 5), Arm("R", 34, 96, hand="fist", hold="gada")]
        else:
            base_arms = [Arm("L", 8, 5), Arm("R", 14, -70, hand="fist", hold="gada")]
    else:
        base_arms = [Arm("L", 8, 5), Arm("R", 8, 5)]
    fig_kw = dict(
        gender="male", age="child", pose=pose_val, skin="fair", hair="topknot", face="child",
        upper="bare", lower="dhoti", lower_color="#f08a24", jewelry=jew,
        expression=expr_val, legs=legs, view=v, facing=fc, arms=base_arms,
    )
    fig_kw.update(kw)
    fig_kw, combat_fx = _apply_hook_and_combat(
        fig_kw,
        pose_dict=pose_dict,
        front_pose=front_pose,
        front_pose_phase=front_pose_phase,
        combat_combo=combat_combo,
        combat_phase=combat_phase,
        arm_swings=arm_swings,
        hide_hand_weapon=hide_hand_weapon,
        blink=blink,
        viseme=viseme,
        view=v,
        facing=fc,
        unarmed=unarmed,
    )
    V = Figure(uid, **fig_kw)
    V.halo = show_halo
    if pose_dict is not None:
        V.pose_dict = pose_dict
    if hide_hand_weapon is not None:
        V.hide_hand_weapon = hide_hand_weapon
    if viseme is not None:
        V.viseme = viseme
    if arm_swings is not None:
        V.arm_swings = arm_swings

    if v != "front":
        _mr().wear(V, "tilak")
    # Sacred brahmachari yajnopavita (3-strand thread) + subtle golden mekhala waist-cord accent behind hands
    if v == "three_quarter":
        V.add("torso_fx", _mirror_for(V,
              '<g fill="none" stroke-linecap="round">'
              '<path d="M468 960 Q542 1084 618 1218" stroke="#2a1f45" stroke-width="13" opacity="0.85"/>'
              '<path d="M468 960 Q542 1084 618 1218" stroke="#fbf6e6" stroke-width="7.5"/>'
              '<path d="M473 956 Q547 1080 623 1214" stroke="#e8cfa0" stroke-width="2.8" opacity="0.85"/>'
              f'<path d="M462 1236 Q556 1248 626 1234" stroke="{GOLD}" stroke-width="5.5" opacity="0.88"/>'
              '</g>'))
    elif v == "side":
        _, bm = _side_metrics(V)
        sh_x, wx, bx_l = bm["bx_sh"] + 28, bm["waist_x"], bm["bx_lum"]
        V.add("torso_fx", _mirror_for(V,
              '<g fill="none" stroke-linecap="round">'
              f'<path d="M{sh_x:.0f} 964 Q{wx - 12:.0f} 1094 {wx - 4:.0f} 1222" stroke="#2a1f45" stroke-width="12" opacity="0.85"/>'
              f'<path d="M{sh_x:.0f} 964 Q{wx - 12:.0f} 1094 {wx - 4:.0f} 1222" stroke="#fbf6e6" stroke-width="7"/>'
              f'<path d="M{sh_x + 4:.0f} 960 Q{wx - 8:.0f} 1090 {wx:.0f} 1218" stroke="#e8cfa0" stroke-width="2.8" opacity="0.85"/>'
              f'<path d="M{bx_l:.0f} 1236 Q{(bx_l + wx) * 0.5:.0f} 1248 {wx + 2:.0f} 1236" stroke="{GOLD}" stroke-width="5.5" opacity="0.88"/>'
              '</g>'))
    else:
        V.add("torso_fx",
              '<g fill="none" stroke-linecap="round">'
              '<path d="M444 960 Q522 1085 628 1220" stroke="#2a1f45" stroke-width="14" opacity="0.85"/>'
              '<path d="M444 960 Q522 1085 628 1220" stroke="#fbf6e6" stroke-width="8"/>'
              '<path d="M449 956 Q527 1081 633 1216" stroke="#e8cfa0" stroke-width="3" opacity="0.85"/>'
              f'<path d="M438 1236 Q540 1248 642 1236" stroke="{GOLD}" stroke-width="6" opacity="0.88"/>'
              '</g>')
    if combat_fx:
        V.add("fx", "".join(combat_fx))
    return V


def bali(
    uid=None, em="calm", view="front", facing=None,
    pose_dict=None, front_pose=None, front_pose_phase=0.5,
    combat_combo=None, combat_phase=0.5, arm_swings=None,
    hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
    halo=True, aura=None, **o,
):
    uid = _resolve_uid(uid, "bal")
    v, fc = _resolve_view_facing(view, facing)
    kw = dict(o)
    kw.pop("halo", None)
    kw.pop("aura", None)
    show_halo = bool(halo if aura is None else aura)
    pose_val = kw.pop("pose", "seat")
    expr_val = kw.pop("expression", em)
    base_arms = kw.pop("arms", None) or [Arm("L", 14, -105, hand="namaste"), Arm("R", 14, -105, hand="namaste")]
    fig_kw = dict(
        gender="male", pose=pose_val, skin="brown", hair="baldhead", face="round", beard="chinstrap",
        build=1.12, upper="bare", lower="dhoti", lower_color="#356e5c",
        headwear=None,
        jewelry=("earrings", "armlets", "bangles", "necklace"),
        expression=expr_val, view=v, facing=fc, arms=base_arms,
    )
    fig_kw.update(kw)
    fig_kw, combat_fx = _apply_hook_and_combat(
        fig_kw,
        pose_dict=pose_dict,
        front_pose=front_pose,
        front_pose_phase=front_pose_phase,
        combat_combo=combat_combo,
        combat_phase=combat_phase,
        arm_swings=arm_swings,
        hide_hand_weapon=hide_hand_weapon,
        blink=blink,
        viseme=viseme,
        view=v,
        facing=fc,
        unarmed=unarmed,
    )
    B = Figure(uid, **fig_kw)
    B.halo = show_halo
    if pose_dict is not None:
        B.pose_dict = pose_dict
    if hide_hand_weapon is not None:
        B.hide_hand_weapon = hide_hand_weapon
    if viseme is not None:
        B.viseme = viseme
    if arm_swings is not None:
        B.arm_swings = arm_swings

    _mr().wear(B, "kirita_makuta")

    # Graceful royal silk uttariya drape + grounded royal lotus seat cushion
    if v == "three_quarter":
        B.add("back", _mirror_for(B,
              f'<path d="M406 964 Q356 1110 374 1345 L426 1345 Q418 1135 452 985 Z" fill="#a82c2c" stroke="#2a1f45" stroke-width="6.5"/>'
              f'<path d="M410 976 Q368 1116 382 1338" fill="none" stroke="{GOLD}" stroke-width="7"/>'
              f'<path d="M652 964 Q698 1110 682 1345 L636 1345 Q644 1135 616 985 Z" fill="#a82c2c" stroke="#2a1f45" stroke-width="6.5"/>'
              f'<path d="M648 976 Q686 1116 672 1338" fill="none" stroke="{GOLD}" stroke-width="7"/>'
              f'<ellipse cx="544" cy="1548" rx="215" ry="38" fill="#1a1030" opacity="0.24" stroke="none"/>'
              f'<path d="M350 1495 Q544 1465 738 1495 L754 1538 Q544 1574 334 1538 Z" fill="#7c2329" stroke="#2a1f45" stroke-width="7"/>'
              f'<path d="M342 1518 Q544 1554 746 1518" fill="none" stroke="{GOLD}" stroke-width="8"/>'))
        B.add("face", _mirror_for(B,
              f'<path d="M568 626 Q558 652 568 678 Q578 652 568 626 Z" fill="{GOLD}" stroke="#2a1f45" stroke-width="3.2"/>'
              f'<circle cx="568" cy="656" r="4.5" fill="{RED}" stroke="none"/>'))
        B.add("torso_fx", _mirror_for(B,
              f'<path d="M468 965 Q560 1070 632 965" fill="none" stroke="#2a1f45" stroke-width="15"/>'
              f'<path d="M468 965 Q560 1070 632 965" fill="none" stroke="{GOLD}" stroke-width="8.5"/>'
              f'<circle cx="560" cy="1028" r="11" fill="{GOLD}" stroke="#2a1f45" stroke-width="3.8"/>'
              f'<circle cx="560" cy="1028" r="5" fill="#1f8a70" stroke="none"/>'))
    elif v == "side":
        hm, bm = _side_metrics(B)
        bx, cx = hm["brow_x"], bm["chest_x"]
        nk_b, bx_sh = bm["nk_b"], bm["bx_sh"]
        B.add("back", _mirror_for(B,
              f'<path d="M{bx_sh:.0f} 968 Q{bx_sh - 52:.0f} 1120 {bx_sh - 34:.0f} 1350 L{bx_sh + 16:.0f} 1345 Q{bx_sh + 4:.0f} 1135 {bx_sh + 36:.0f} 988 Z" fill="#a82c2c" stroke="#2a1f45" stroke-width="6.5"/>'
              f'<path d="M{bx_sh + 2:.0f} 980 Q{bx_sh - 38:.0f} 1120 {bx_sh - 22:.0f} 1340" fill="none" stroke="{GOLD}" stroke-width="7"/>'
              f'<ellipse cx="540" cy="1548" rx="190" ry="36" fill="#1a1030" opacity="0.24" stroke="none"/>'
              f'<path d="M372 1495 Q540 1468 708 1495 L722 1538 Q540 1572 358 1538 Z" fill="#7c2329" stroke="#2a1f45" stroke-width="7"/>'
              f'<path d="M366 1518 Q540 1552 714 1518" fill="none" stroke="{GOLD}" stroke-width="8"/>'))
        tx = hm["glab_x"] - 4
        B.add("face", _mirror_for(B,
              f'<path d="M{tx:.0f} 642 Q{tx - 6:.0f} 664 {tx:.0f} 686 Q{tx + 4:.0f} 664 {tx:.0f} 642 Z" fill="{GOLD}" stroke="#2a1f45" stroke-width="3"/>'
              f'<circle cx="{tx:.0f}" cy="666" r="3.8" fill="{RED}" stroke="none"/>'))
        B.add("torso_fx", _mirror_for(B,
              f'<path d="M{nk_b + 14:.0f} 956 Q{cx - 24:.0f} 1120 {cx - 6:.0f} 1318 L{cx - 52:.0f} 1324 Q{bx_sh + 16:.0f} 1132 {bx_sh + 34:.0f} 976 Z" fill="#a82c2c" stroke="#2a1f45" stroke-width="6"/>'
              f'<path d="M{nk_b + 16:.0f} 968 Q{cx - 28:.0f} 1122 {cx - 14:.0f} 1312" fill="none" stroke="{GOLD}" stroke-width="6.5"/>'
              f'<path d="M{nk_b + 10:.0f} 960 Q{cx - 10:.0f} 1034 {cx + 2:.0f} 1038" fill="none" stroke="#2a1f45" stroke-width="14"/>'
              f'<path d="M{nk_b + 10:.0f} 960 Q{cx - 10:.0f} 1034 {cx + 2:.0f} 1038" fill="none" stroke="{GOLD}" stroke-width="8"/>'
              f'<circle cx="{cx + 2:.0f}" cy="1038" r="10" fill="{GOLD}" stroke="#2a1f45" stroke-width="3.5"/>'
              f'<circle cx="{cx + 2:.0f}" cy="1038" r="4.5" fill="#1f8a70" stroke="none"/>'))
    else:
        B.add("back",
              f'<path d="M386 962 Q328 1110 348 1345 L404 1345 Q396 1135 436 985 Z" fill="#a82c2c" stroke="#2a1f45" stroke-width="7"/>'
              f'<path d="M390 976 Q342 1116 358 1338" fill="none" stroke="{GOLD}" stroke-width="7.5"/>'
              f'<path d="M694 962 Q752 1110 732 1345 L676 1345 Q684 1135 644 985 Z" fill="#a82c2c" stroke="#2a1f45" stroke-width="7"/>'
              f'<path d="M690 976 Q738 1116 722 1338" fill="none" stroke="{GOLD}" stroke-width="7.5"/>'
              f'<ellipse cx="540" cy="1548" rx="225" ry="38" fill="#1a1030" opacity="0.24" stroke="none"/>'
              f'<path d="M335 1495 Q540 1465 745 1495 L762 1538 Q540 1574 318 1538 Z" fill="#7c2329" stroke="#2a1f45" stroke-width="7"/>'
              f'<path d="M326 1518 Q540 1554 754 1518" fill="none" stroke="{GOLD}" stroke-width="8"/>')
        B.add("face",
              f'<path d="M540 622 Q528 650 540 678 Q552 650 540 622 Z" fill="{GOLD}" stroke="#2a1f45" stroke-width="3.5"/>'
              f'<circle cx="540" cy="654" r="5" fill="{RED}" stroke="none"/>')
        B.add("torso_fx",
              f'<path d="M442 965 Q540 1072 638 965" fill="none" stroke="#2a1f45" stroke-width="16"/>'
              f'<path d="M442 965 Q540 1072 638 965" fill="none" stroke="{GOLD}" stroke-width="9"/>'
              f'<circle cx="540" cy="1028" r="12" fill="{GOLD}" stroke="#2a1f45" stroke-width="4"/>'
              f'<circle cx="540" cy="1028" r="5.5" fill="#1f8a70" stroke="none"/>')
    if combat_fx:
        B.add("fx", "".join(combat_fx))
    return B


class Raw:
    def __init__(s, t): s.t = t
    def svg(s): return s.t


def element_sheet(out, name="elements.svg"):
    gate = sets.SETS["sutala_gate"](1280, 720)
    hall = sets.SETS["sutala_hall"](1280, 720)
    sky = sets.SETS["lanka_sky"](1280, 720)
    R = ravana().place(300, 345, .42)
    V = vamana().place(690, 830 - 1153 * .50, .50)
    B = bali().place(1020, 835 - (1590 - 745) * .40, .40)
    bg = '<rect width="1280" height="1200" fill="#efe0bd"/>' + halo_svg(690, 560, 230, uid="hlv")
    pan = ""
    for i, (nm, st) in enumerate((("Sutala Loka: gates (12 doors)", gate), ("Bali's hall", hall), ("Lanka sky (the launch)", sky))):
        x = i * 427
        pan += (f'<g transform="translate({x} 890) scale(.333)"><clipPath id="pn{i}"><rect width="1280" height="720"/></clipPath><g clip-path="url(#pn{i})">{st["bg"]}{st["fg"]}</g></g>'
                f'<text x="{x + 213}" y="1150" font-family="DejaVu Sans" font-size="18" font-weight="700" text-anchor="middle" fill="#3a2418">{nm}</text>')
    labels = [(300, 40, 24, "Ravana (ten heads)"), (690, 40, 24, "Vamana (with gada)"), (1020, 40, 24, "King Bali (seated)")]
    svg = scene([R, V, B], bg=bg + pan, w=1280, h=1200, labels=labels)
    open(os.path.join(out, name), "w").write(svg)



# =============================================================================
# EPIC HEROES, HEROINES & GREAT SAGES (v68.0.0 Track C: Full Front / 3/4 / Side Parity)
# Warm grainy Shin-chan crayon palette: 0 pure black, 0 pure white, 0 neon/cyan
# =============================================================================

_INK = "#2a1f45"
_INK_SOFT = "#3d2b38"
_BROW_SH = "#3a2418"
_IVORY = "#fbf4e4"
_IVORY_HI = "#fffaf0"
_IVORY_WARM = "#ffe9b3"
_IVORY_D = "#e6d8be"
_SILVER_WARM = "#d6c8b0"
_SILVER_SH = "#b6a68e"
_GOLD_HI = "#f7dc84"
_GOLD_FIL = "#fff6dc"
_GOLD_MID = "#e8b84b"
_GOLD_DEEP = "#b87f1e"
_AMBER_IRIS = "#c88a48"
_CRIMSON = "#b4282e"
_VERMILION = "#c83828"
_EMERALD = "#2a7c58"
_SAPPHIRE = "#2c5482"
_RUDRAKSHA = "#8a4422"
_RUDRAKSHA_D = "#6c3218"
_RUDRAKSHA_HI = "#c87a46"


def _apply_cast_figure(
    uid, fig_kw, *,
    uid_prefix="cst",
    pose_dict=None, front_pose=None, front_pose_phase=0.5,
    combat_combo=None, combat_phase=0.5, arm_swings=None,
    hide_hand_weapon=False, blink=None, viseme=None,
    view="front", facing=None, unarmed=False, halo=False, aura=None,
    halo_col="#ffd98a", halo_r=285.0,
):
    """Build a Figure with monotonic auto-UID scoping, universal pose/combat hooks, and optional toggleable halo."""
    uid = _resolve_uid(uid, uid_prefix)
    show_halo = bool(halo if aura is None else aura)
    fig_kw, combat_fx = _apply_hook_and_combat(
        fig_kw,
        pose_dict=pose_dict,
        front_pose=front_pose,
        front_pose_phase=front_pose_phase,
        combat_combo=combat_combo,
        combat_phase=combat_phase,
        arm_swings=arm_swings,
        hide_hand_weapon=hide_hand_weapon,
        blink=blink,
        viseme=viseme,
        view=view,
        facing=facing,
        unarmed=unarmed,
    )
    F = Figure(uid, **fig_kw)
    F.halo = show_halo
    if pose_dict is not None:
        F.pose_dict = pose_dict
    if hide_hand_weapon is not None:
        F.hide_hand_weapon = hide_hand_weapon
    if viseme is not None:
        F.viseme = viseme
    if arm_swings is not None:
        F.arm_swings = arm_swings
    if show_halo:
        F.add("back", halo_svg(540, 745, halo_r, col=halo_col, uid=f"{uid}_hl"))
    if combat_fx:
        F.add("fx", "".join(combat_fx))
    return F


# -----------------------------------------------------------------------------
# 0. SHARED v68.0.0 TRACK C FACIAL, EARRING, ARMLET/BANGLE & ANKLET PARITY HELPERS
# -----------------------------------------------------------------------------

def _cast_eyes_side_tq(F, *, winged=False, iris_col=_AMBER_IRIS):
    """v68.0 Track C: Sculpted upper-lash rims, warm upper-lid crease, warm amber iris depth,
    and twin warm-ivory eye catchlights for 3/4 and side views (auto-skips closed/blinking eyes)."""
    if getattr(F, "_is_anime", False):
        return
    v = _norm_view(getattr(F, "view", "front"))
    if v == "front":
        return
    if float(getattr(F, "lid", 0.0) or 0.0) >= 0.70:
        return
    face_txt = "".join(F.layers.get("face", []))
    if ("#fffdf6" not in face_txt) and ("#fffaf0" not in face_txt):
        return

    sk = getattr(F, "sk", None) or {}
    sk_shade = sk.get("shade", "#a8643a")
    gaze = getattr(F, "gaze", (0.0, 0.0)) or (0.0, 0.0)
    gx_o = float(gaze[0]) if len(gaze) > 0 else 0.0
    gy_o = float(gaze[1]) if len(gaze) > 1 else 0.0

    if v == "three_quarter":
        face_key = getattr(F, "face", "oval")
        _hw = ch.FACES.get(face_key, ch.FACES["oval"])[0]
        _ex_far = min(608, 540 + _hw - 30)
        _ex_near = max(512, 540 - _hw * 0.14)
        epop = float(getattr(F, "eye_pop", 1.0) or 1.0)
        eh = float(getattr(F, "eh", 16.0) or 16.0)
        eye_style = getattr(F, "eye_style", "almond")
        parts = []
        for idx_e, (cx, x_sc) in enumerate(((_ex_near, 1.0), (_ex_far, 0.76 if _hw < 104 else 0.78))):
            rx_u = 25.0 * epop * x_sc * (1.06 if eye_style == "almond" else (0.94 if eye_style == "round" else 1.0))
            ry_u = eh * (0.96 if eye_style == "almond" else (1.16 if eye_style == "round" else 0.84))
            ey = 750.0
            px_ = cx + 4.0 + max(-rx_u * 0.35, min(rx_u * 0.35, gx_o * 0.6))
            py_ = ey + 0.5 + max(-ry_u * 0.25, min(ry_u * 0.25, gy_o * 0.4))
            wing_dx = (-9.5 if winged else -7.2) if idx_e == 0 else (7.0 if winged else 5.2)
            wing_dy = -4.6 if winged else -3.6
            xL, xR = cx - rx_u, cx + rx_u
            if idx_e == 0:
                lash_d = (
                    f"M{xL + wing_dx:.1f} {ey + 0.5 + wing_dy:.1f} "
                    f"Q{xL + 2.0:.1f} {ey - ry_u * 0.85:.1f} {cx:.1f} {ey - ry_u * 1.08:.1f} "
                    f"Q{xR - 2.0:.1f} {ey - ry_u * 0.80:.1f} {xR + 1.5:.1f} {ey + 0.5:.1f}"
                )
            else:
                lash_d = (
                    f"M{xL - 1.0:.1f} {ey + 0.5:.1f} "
                    f"Q{xL + 2.0:.1f} {ey - ry_u * 0.82:.1f} {cx:.1f} {ey - ry_u * 1.06:.1f} "
                    f"Q{xR - 1.5:.1f} {ey - ry_u * 0.84:.1f} {xR + wing_dx:.1f} {ey + 0.5 + wing_dy:.1f}"
                )
            crease_d = (
                f"M{xL + 3.0:.1f} {ey - ry_u * 0.92 - 4.5:.1f} "
                f"Q{cx:.1f} {ey - ry_u * 1.32 - 5.5:.1f} {xR - 3.0:.1f} {ey - ry_u * 0.88 - 4.5:.1f}"
            )
            lw = (6.6 if winged else 6.0) if idx_e == 0 else (5.6 if winged else 5.2)
            lower_kajal = (
                f'<path d="M{xL + 4.0:.1f} {ey + ry_u * 0.68:.1f} Q{cx:.1f} {ey + ry_u * 0.92:.1f} {xR - 4.0:.1f} {ey + ry_u * 0.66:.1f}" '
                f'fill="none" stroke="{_INK}" stroke-width="2.2" opacity="0.62" stroke-linecap="round"/>'
            ) if winged else ""
            parts.append(
                f'<path d="{crease_d}" fill="none" stroke="{sk_shade}" stroke-width="2.4" opacity="0.46" stroke-linecap="round"/>'
                f'<path d="{lash_d}" fill="none" stroke="{_INK}" stroke-width="{lw:.1f}" stroke-linecap="round"/>'
                f'{lower_kajal}'
                f'<path d="M{px_ - 5.2 * x_sc:.1f} {py_ + 3.4:.1f} Q{px_:.1f} {py_ + 6.4:.1f} {px_ + 5.2 * x_sc:.1f} {py_ + 3.4:.1f}" '
                f'fill="none" stroke="{iris_col}" stroke-width="2.3" opacity="0.62" stroke-linecap="round"/>'
                f'<circle cx="{px_ - 3.8 * x_sc:.1f}" cy="{py_ - 3.6:.1f}" r="{3.1 * x_sc:.2f}" fill="{_IVORY_HI}" stroke="none"/>'
                f'<circle cx="{px_ + 3.2 * x_sc:.1f}" cy="{py_ + 3.0:.1f}" r="{1.55 * x_sc:.2f}" fill="{_IVORY_WARM}" opacity="0.92" stroke="none"/>'
            )
        F.add("face", _mirror_for(F, f'<g>{"".join(parts)}</g>'))
    else:
        hm, _ = _side_metrics(F)
        ex = float(hm.get("eye_x", 602.0))
        ey = float(hm.get("eye_y", 748.0))
        epop = float(getattr(F, "eye_pop", 1.0) or 1.0)
        eh = float(getattr(F, "eh", 16.0) or 16.0)
        eye_style = getattr(F, "eye_style", "almond")
        rx_back = 18.0 * epop * (1.06 if eye_style == "almond" else 1.0)
        rx_front = 15.5 * epop * (1.04 if eye_style == "almond" else 1.0)
        ry_s = eh * (0.94 if eye_style == "almond" else (1.14 if eye_style == "round" else 0.80))
        x_back = ex - rx_back
        x_ufront = ex + rx_front
        y_ufront = ey - ry_s * 0.56
        irx = min(4.6 * epop, rx_front * 0.36)
        ix = x_ufront - irx * 0.62 + max(-2.0, min(1.5, gx_o * 0.25))
        iy = ey + 0.6 + max(-3.5, min(3.5, gy_o * 0.45))
        wing_ext = 11.5 if winged else 9.0
        lower_kajal = (
            f'<path d="M{x_back + 2.0:.1f} {ey + ry_s * 0.56:.1f} Q{ex:.1f} {ey + ry_s * 0.86:.1f} {x_ufront - 1.5:.1f} {ey + ry_s * 0.46:.1f}" '
            f'fill="none" stroke="{_INK}" stroke-width="2.4" opacity="0.65" stroke-linecap="round"/>'
        ) if winged else ""
        F.add("face", _mirror_for(F,
            f'<g>'
            f'<path d="M{x_back - 2.0:.1f} {ey - ry_s * 0.84 - 4.0:.1f} Q{ex - 1.0:.1f} {ey - ry_s * 1.48 - 4.5:.1f} {x_ufront + 2.5:.1f} {y_ufront - 5.2:.1f}" '
            f'fill="none" stroke="{sk_shade}" stroke-width="2.3" opacity="0.46" stroke-linecap="round"/>'
            f'<path d="M{x_back - 4.5:.1f} {ey - 0.8:.1f} Q{ex - 1.0:.1f} {ey - ry_s * 1.38:.1f} {x_ufront + 4.8:.1f} {y_ufront - 2.0:.1f}" '
            f'fill="none" stroke="{_INK}" stroke-width="{7.0 if winged else 6.6:.1f}" stroke-linecap="round"/>'
            f'<path d="M{x_back - 1.5:.1f} {ey + 0.6:.1f} Q{x_back - 6.8:.1f} {ey - 2.6:.1f} {x_back - wing_ext:.1f} {ey - 5.6:.1f}" '
            f'fill="none" stroke="{_INK}" stroke-width="{3.2 if winged else 2.8:.1f}" stroke-linecap="round"/>'
            f'<path d="M{x_ufront + 2.0:.1f} {y_ufront - 1.2:.1f} q5.5 -2.6 8.2 -5.2" '
            f'fill="none" stroke="{_INK}" stroke-width="2.8" stroke-linecap="round"/>'
            f'{lower_kajal}'
            f'<ellipse cx="{ix - 0.3:.1f}" cy="{iy + 3.4:.1f}" rx="{irx * 0.56:.1f}" ry="2.4" fill="{iris_col}" opacity="0.68" stroke="none"/>'
            f'<circle cx="{ix + 1.4:.1f}" cy="{iy - 3.6:.1f}" r="2.9" fill="{_IVORY_HI}" stroke="none"/>'
            f'<circle cx="{ix - 1.5:.1f}" cy="{iy + 3.3:.1f}" r="1.45" fill="{_IVORY_WARM}" opacity="0.92" stroke="none"/>'
            f'</g>'))


def _brow_cast_shadow_svg(F, y_off=0.0):
    """Two-tier flush warm-plum brow-cast shadow cleanly underneath crowns, diadems, pattas, and jata hairlines in 3/4 and side views."""
    v = _norm_view(getattr(F, "view", "front"))
    if v == "three_quarter":
        return (
            f'<g stroke-linecap="round">'
            f'<path d="M446 {630.0 + y_off:.1f} Q546 {604.0 + y_off:.1f} 638 {628.0 + y_off:.1f}" fill="none" stroke="{_BROW_SH}" stroke-width="10.2" opacity="0.20"/>'
            f'<path d="M454 {626.0 + y_off:.1f} Q546 {602.0 + y_off:.1f} 632 {624.0 + y_off:.1f}" fill="none" stroke="{_BROW_SH}" stroke-width="5.8" opacity="0.34"/>'
            f'</g>'
        )
    if v == "side":
        hm, _ = _side_metrics(F)
        cx_h = (hm["occ_x"] + hm["fore_x"]) * 0.5
        gx, ty = hm["glab_x"], hm["top_y"]
        return (
            f'<g stroke-linecap="round">'
            f'<path d="M{cx_h - 74:.1f} {ty + 30.0 + y_off:.1f} Q{cx_h + 10:.1f} {ty + 8.0 + y_off:.1f} {gx + 2:.1f} {ty + 32.0 + y_off:.1f}" fill="none" stroke="{_BROW_SH}" stroke-width="10.0" opacity="0.20"/>'
            f'<path d="M{cx_h - 68:.1f} {ty + 26.0 + y_off:.1f} Q{cx_h + 10:.1f} {ty + 5.0 + y_off:.1f} {gx - 2:.1f} {ty + 28.0 + y_off:.1f}" fill="none" stroke="{_BROW_SH}" stroke-width="5.6" opacity="0.34"/>'
            f'</g>'
        )
    return ""


def _earlobe_anchor_side_tq(F):
    """Return exact single visible earlobe (x, y) anchor for 3/4 or side view (far ear occluded — zero duplicate earrings)."""
    v = _norm_view(getattr(F, "view", "front"))
    if v == "side":
        hm, _ = _side_metrics(F)
        return float(hm.get("ear_x", 500.0)) - 2.0, float(hm.get("ear_y", 764.0)) + 30.0
    _hw = ch.FACES.get(getattr(F, "face", "oval"), ch.FACES["oval"])[0]
    return 540.0 - _hw - 8.0, 792.0


def _makara_kundala_svg(x, y, gd=_GOLD_MID, gem_col=_CRIMSON, scale=1.0):
    """Single earlobe-anchored ornate Indian Makara-Kundala golden earring (stud + gem + curled scroll + pearl finial)."""
    s = float(scale)
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.3f} {s:.3f})">'
        f'<circle cx="0" cy="0" r="10.8" fill="{gd}" stroke="{_INK}" stroke-width="3.2"/>'
        f'<circle cx="0" cy="0" r="7.8" fill="none" stroke="{_GOLD_FIL}" stroke-width="1.4" stroke-dasharray="1 4" opacity="0.86"/>'
        f'<circle cx="0" cy="0" r="4.8" fill="{gem_col}" stroke="{_INK}" stroke-width="1.2"/>'
        f'<circle cx="-1.7" cy="-1.7" r="1.7" fill="{_IVORY_HI}" stroke="none"/>'
        f'<path d="M-4 8.5 C-14.5 13.5 -13.5 28 -2 32 C8.5 35 14.5 25 8 17.5 C4 13.5 -1 15.5 1 20.5" '
        f'fill="none" stroke="{_INK}" stroke-width="8.8" stroke-linecap="round"/>'
        f'<path d="M-4 8.5 C-14.5 13.5 -13.5 28 -2 32 C8.5 35 14.5 25 8 17.5 C4 13.5 -1 15.5 1 20.5" '
        f'fill="none" stroke="{gd}" stroke-width="4.8" stroke-linecap="round"/>'
        f'<path d="M-5 10.5 C-10.5 15.5 -9.5 25 -2 29" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.0" opacity="0.90" stroke-linecap="round"/>'
        f'<path d="M8 17.5 Q15.5 12.5 16.5 20.5 Q11.5 24.5 8 21.5 Z" fill="{gd}" stroke="{_INK}" stroke-width="2.0"/>'
        f'<circle cx="-1" cy="37" r="4.6" fill="{_IVORY_HI}" stroke="{_INK}" stroke-width="1.8"/>'
        f'<circle cx="-2.3" cy="35.6" r="1.5" fill="{_IVORY_WARM}" stroke="none"/>'
        f'</g>'
    )


def _jhumka_earring_svg(x, y, gd=_GOLD_MID, bindi_col=_CRIMSON, scale=1.0):
    """Single earlobe-anchored ornate gold & pearl Jhumka bell earring for Draupadi and Sita."""
    s = float(scale)
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.3f} {s:.3f})">'
        f'<circle cx="0" cy="0" r="9.6" fill="{gd}" stroke="{_INK}" stroke-width="3.0"/>'
        f'<circle cx="0" cy="0" r="4.4" fill="{bindi_col}" stroke="none"/>'
        f'<circle cx="-1.6" cy="-1.6" r="1.6" fill="{_IVORY_HI}" stroke="none"/>'
        f'<path d="M-11.5 15 Q0 4 11.5 15 L16 35 Q0 43 -16 35 Z" fill="{gd}" stroke="{_INK}" stroke-width="3.2"/>'
        f'<path d="M-13 33 Q0 39 13 33" fill="none" stroke="{_GOLD_HI}" stroke-width="2.8" stroke-linecap="round"/>'
        f'<path d="M-9 22 Q0 26 9 22" fill="none" stroke="{_GOLD_FIL}" stroke-width="1.8" stroke-dasharray="1 4" stroke-linecap="round"/>'
        f'<circle cx="-12.5" cy="41" r="3.2" fill="{_IVORY_HI}" stroke="{_INK}" stroke-width="1.5"/>'
        f'<circle cx="-4.2" cy="44" r="3.4" fill="{_IVORY_HI}" stroke="{_INK}" stroke-width="1.5"/>'
        f'<circle cx="4.2" cy="44" r="3.4" fill="{_IVORY_HI}" stroke="{_INK}" stroke-width="1.5"/>'
        f'<circle cx="12.5" cy="41" r="3.2" fill="{_IVORY_HI}" stroke="{_INK}" stroke-width="1.5"/>'
        f'</g>'
    )


def _surya_kundala_svg(x, y, scale=1.0):
    """Karna's unmistakable gleaming Solar Surya-Kundala earring with 12-ray sunburst anchored cleanly on the earlobe."""
    s = float(scale)
    rays = "".join(
        f'<line x1="{12.2 * math.cos(a):.1f}" y1="{15.0 + 12.2 * math.sin(a):.1f}" '
        f'x2="{(21.2 if i % 2 == 0 else 17.8) * math.cos(a):.1f}" '
        f'y2="{15.0 + (21.2 if i % 2 == 0 else 17.8) * math.sin(a):.1f}" '
        f'stroke="{_GOLD_FIL if i % 2 == 0 else _GOLD_HI}" stroke-width="{2.5 if i % 2 == 0 else 1.9}" stroke-linecap="round"/>'
        for i, a in enumerate(i * math.pi / 6.0 for i in range(12))
    )
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.3f} {s:.3f})">'
        # Ear-clasp stud gripping earlobe
        f'<circle cx="0" cy="-2" r="8.4" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="2.8"/>'
        f'<circle cx="0" cy="-2" r="3.6" fill="{_GOLD_FIL}" stroke="none"/>'
        # Gleaming solar Surya-disc pendant with bronze-gold rim & 12 sunburst rays
        f'<circle cx="0" cy="15" r="20.5" fill="#9e6528" stroke="{_INK}" stroke-width="3.8"/>'
        f'<circle cx="0" cy="15" r="18.2" fill="{_GOLD_MID}" stroke="none"/>'
        f'{rays}'
        f'<circle cx="0" cy="15" r="12.2" fill="{_GOLD_HI}" stroke="{_GOLD_DEEP}" stroke-width="2.3"/>'
        f'<circle cx="0" cy="15" r="5.8" fill="{_VERMILION}" stroke="{_INK}" stroke-width="1.6"/>'
        f'<circle cx="-2.4" cy="12.4" r="2.3" fill="{_IVORY_HI}" stroke="none"/>'
        f'<circle cx="0" cy="39.5" r="4.8" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="1.8"/>'
        f'<circle cx="-1.3" cy="38.2" r="1.5" fill="{_IVORY_HI}" stroke="none"/>'
        f'</g>'
    )


def _cast_arm_regalia_bands(F, *, gd=_GOLD_MID, gem_col=_EMERALD, style="gold", heroine=False):
    """Dynamic arm-aligned curved Keyura armlets & triple stacked Kankana wrist bangles for 3/4 and side views (zero overlap/clipping)."""
    v = _norm_view(getattr(F, "view", "front"))
    if v == "front":
        return
    arms = getattr(F, "arms", None) or []
    if not arms:
        return
    fd = 1 if getattr(F, "facing", 1) >= 0 else -1
    sw = getattr(F, "sw", 148.0)
    bg_bands, fg_bands = [], []
    for arm in arms:
        try:
            if v == "side":
                bm = F._body_metrics_side()
                is_far = (arm.sd == fd) or arm.back
                sx = 540.0 + (fd * (14.0 + 14.0 * bm["db"]) if is_far else -fd * (14.0 + 12.0 * bm["db"]))
                sy = 982.0 + arm.dy
                u_ang = (arm.sd * arm.upper) * fd
                raw_f = (arm.sd * arm.fore) * fd
                if (arm.sd * fd) < 0 and arm.fore > arm.upper:
                    f_ang = min(u_ang - 6.0, raw_f)
                else:
                    f_ang = max(u_ang + 6.0, raw_f)
                ex = sx + fd * arm.ul * math.sin(math.radians(u_ang))
                ey = sy + arm.ul * math.cos(math.radians(u_ang))
                wx = ex + fd * arm.fl * math.sin(math.radians(f_ang))
                wy = ey + arm.fl * math.cos(math.radians(f_ang))
            else:
                is_far = (arm.sd == fd) or arm.back
                if getattr(F, "_is_anime", False) and hasattr(F, "arm_joints_for_view"):
                    S_pt, E_pt, W_pt = F.arm_joints_for_view(arm)
                else:
                    sw_a = (sw * (0.72 if is_far else 0.94)) - 6.0
                    S_pt, E_pt, W_pt = arm.joints(sw_a)
                sx, sy, ex, ey, wx, wy = S_pt[0], S_pt[1], E_pt[0], E_pt[1], W_pt[0], W_pt[1]

            ux, uy = ex - sx, ey - sy
            ul = math.hypot(ux, uy) or 1.0
            nx, ny = -uy / ul, ux / ul
            t_arm = 0.54 if heroine else 0.44
            ax, ay = sx + ux * t_arm, sy + uy * t_arm
            aw = (18.5 if not is_far else 16.0) if heroine else (22.0 if not is_far else 19.0)
            a1x, a1y = ax - nx * aw, ay - ny * aw
            a2x, a2y = ax + nx * aw, ay + ny * aw
            amx, amy = ax + (ux / ul) * 4.8, ay + (uy / ul) * 4.8
            cx, cy = ax - (ux / ul) * 8.6, ay - (uy / ul) * 8.6

            if style == "rudraksha":
                keyura = (
                    f'<path d="M{a1x:.1f} {a1y:.1f} Q{amx:.1f} {amy:.1f} {a2x:.1f} {a2y:.1f}" fill="none" stroke="{_INK}" stroke-width="12.5" stroke-dasharray="1 10" stroke-linecap="round"/>'
                    f'<path d="M{a1x:.1f} {a1y:.1f} Q{amx:.1f} {amy:.1f} {a2x:.1f} {a2y:.1f}" fill="none" stroke="{_RUDRAKSHA}" stroke-width="8.4" stroke-dasharray="1 10" stroke-linecap="round"/>'
                    f'<path d="M{a1x:.1f} {a1y:.1f} Q{amx:.1f} {amy:.1f} {a2x:.1f} {a2y:.1f}" fill="none" stroke="{_RUDRAKSHA_HI}" stroke-width="3.2" stroke-dasharray="1 10" stroke-linecap="round"/>'
                )
            else:
                keyura = (
                    f'<path d="M{a1x:.1f} {a1y:.1f} Q{amx:.1f} {amy:.1f} {a2x:.1f} {a2y:.1f}" fill="none" stroke="{_INK}" stroke-width="{13.8 if heroine else 15.2:.1f}" stroke-linecap="round"/>'
                    f'<path d="M{a1x:.1f} {a1y:.1f} Q{amx:.1f} {amy:.1f} {a2x:.1f} {a2y:.1f}" fill="none" stroke="{gd}" stroke-width="{8.2 if heroine else 9.2:.1f}" stroke-linecap="round"/>'
                    f'<path d="M{a1x:.1f} {a1y:.1f} Q{amx:.1f} {amy:.1f} {a2x:.1f} {a2y:.1f}" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.4" stroke-dasharray="2 7" stroke-linecap="round"/>'
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{6.4 if heroine else 7.2:.1f}" fill="{gd}" stroke="{_INK}" stroke-width="2.3"/>'
                    f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{3.0 if heroine else 3.3:.1f}" fill="{gem_col}" stroke="none"/>'
                    f'<circle cx="{cx - 1.2:.1f}" cy="{cy - 1.2:.1f}" r="1.2" fill="{_IVORY_HI}" stroke="none"/>'
                )

            fx, fy = wx - ex, wy - ey
            fl = math.hypot(fx, fy) or 1.0
            fnx, fny = -fy / fl, fx / fl
            bw_b = (15.5 if not is_far else 13.5) if heroine else (17.0 if not is_far else 15.0)
            bangles = []
            if style == "rudraksha":
                for bt in (0.82, 0.89):
                    bx, by = ex + fx * bt, ey + fy * bt
                    b1x, b1y = bx - fnx * bw_b, by - fny * bw_b
                    b2x, b2y = bx + fnx * bw_b, by + fny * bw_b
                    bmx, bmy = bx + (fx / fl) * 3.0, by + (fy / fl) * 3.0
                    bangles.append(
                        f'<path d="M{b1x:.1f} {b1y:.1f} Q{bmx:.1f} {bmy:.1f} {b2x:.1f} {b2y:.1f}" fill="none" stroke="{_INK}" stroke-width="10.2" stroke-dasharray="1 9" stroke-linecap="round"/>'
                        f'<path d="M{b1x:.1f} {b1y:.1f} Q{bmx:.1f} {bmy:.1f} {b2x:.1f} {b2y:.1f}" fill="none" stroke="{_RUDRAKSHA}" stroke-width="6.8" stroke-dasharray="1 9" stroke-linecap="round"/>'
                        f'<path d="M{b1x:.1f} {b1y:.1f} Q{bmx:.1f} {bmy:.1f} {b2x:.1f} {b2y:.1f}" fill="none" stroke="{_RUDRAKSHA_HI}" stroke-width="2.6" stroke-dasharray="1 9" stroke-linecap="round"/>'
                    )
            else:
                for idx_b, bt in enumerate((0.79, 0.85, 0.91)):
                    bx, by = ex + fx * bt, ey + fy * bt
                    b1x, b1y = bx - fnx * bw_b, by - fny * bw_b
                    b2x, b2y = bx + fnx * bw_b, by + fny * bw_b
                    bmx, bmy = bx + (fx / fl) * 3.5, by + (fy / fl) * 3.5
                    sw_in = 9.0 if idx_b == 1 else 8.2
                    sw_g = 5.0 if idx_b == 1 else 4.4
                    bangles.append(
                        f'<path d="M{b1x:.1f} {b1y:.1f} Q{bmx:.1f} {bmy:.1f} {b2x:.1f} {b2y:.1f}" fill="none" stroke="{_INK}" stroke-width="{sw_in:.1f}" stroke-linecap="round"/>'
                        f'<path d="M{b1x:.1f} {b1y:.1f} Q{bmx:.1f} {bmy:.1f} {b2x:.1f} {b2y:.1f}" fill="none" stroke="{gd}" stroke-width="{sw_g:.1f}" stroke-linecap="round"/>'
                        f'<path d="M{b1x:.1f} {b1y:.1f} Q{bmx:.1f} {bmy:.1f} {b2x:.1f} {b2y:.1f}" fill="none" stroke="{_GOLD_FIL}" stroke-width="1.8" opacity="0.82" stroke-linecap="round"/>'
                    )
            seg = keyura + "".join(bangles)
            if is_far:
                bg_bands.append(seg)
            else:
                fg_bands.append(seg)
        except Exception:
            continue

    if bg_bands:
        F.add("arms_back", "".join(bg_bands))
    if fg_bands:
        F.add("arms", "".join(fg_bands))


def _cast_nupura_anklets(F, *, gd=_GOLD_MID, gem_col=_EMERALD):
    """Seated ornate Nupura anklets with gem cabochon & ghungroo bells cleanly on ankles across front, 3/4, and side."""
    if getattr(F, "pose", "stand") == "seat":
        return
    v = _norm_view(getattr(F, "view", "front"))
    dk = _mix_hex(gd, "#4a2c10", 0.45)

    def _anklet(cx, cy, rx=19.5, sc=1.0):
        return (
            f'<g transform="translate({cx:.1f} {cy:.1f}) scale({sc:.2f})">'
            f'<path d="M{-rx:.1f} -4 Q0 10 {rx:.1f} -4 L{rx:.1f} 8 Q0 22 {-rx:.1f} 8 Z" fill="{gd}" stroke="{_INK}" stroke-width="4.0"/>'
            f'<path d="M{-rx + 3:.1f} 0 Q0 12 {rx - 3:.1f} 0" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.3" opacity="0.88"/>'
            f'<circle cx="0" cy="8" r="5.0" fill="{gem_col}" stroke="{_INK}" stroke-width="2.1"/>'
            f'<circle cx="-1.5" cy="6.5" r="1.6" fill="{_IVORY_HI}" stroke="none"/>'
            f'<circle cx="{-rx * 0.55:.1f}" cy="11" r="2.9" fill="{_IVORY_HI}" stroke="{dk}" stroke-width="1.4"/>'
            f'<circle cx="{rx * 0.55:.1f}" cy="11" r="2.9" fill="{_IVORY_HI}" stroke="{dk}" stroke-width="1.4"/>'
            f'</g>'
        )

    if v == "side":
        F.add("legs", _mirror_for(F, _anklet(560.0, 1820.0, 18.0, 0.94) + _anklet(520.0, 1820.0, 19.0, 1.0)))
    elif v == "three_quarter":
        F.add("legs", _mirror_for(F, _anklet(596.0, 1820.0, 18.5, 0.96) + _anklet(498.0, 1820.0, 19.5, 1.0)))
    else:
        F.add("legs", _anklet(468.0, 1846.0, 20.0, 1.0) + _anklet(612.0, 1846.0, 20.0, 1.0))


def _yajnopavita_3strand_svg(x1, y1, cx, cy, x2, y2, w_ink=13.0):
    """True 3-strand curved sacred Yajnopavita thread with delicate brahma-granthi shoulder knot."""
    return (
        f'<g fill="none" stroke-linecap="round">'
        f'<path d="M{x1:.1f} {y1:.1f} Q{cx:.1f} {cy:.1f} {x2:.1f} {y2:.1f}" stroke="{_INK}" stroke-width="{w_ink:.1f}" opacity="0.84"/>'
        f'<path d="M{x1 - 2.6:.1f} {y1 + 2.2:.1f} Q{cx - 2.6:.1f} {cy + 2.2:.1f} {x2 - 2.6:.1f} {y2 + 2.2:.1f}" stroke="{_IVORY_D}" stroke-width="3.2"/>'
        f'<path d="M{x1:.1f} {y1:.1f} Q{cx:.1f} {cy:.1f} {x2:.1f} {y2:.1f}" stroke="{_IVORY}" stroke-width="3.6"/>'
        f'<path d="M{x1 + 3.0:.1f} {y1 - 2.4:.1f} Q{cx + 3.0:.1f} {cy - 2.4:.1f} {x2 + 3.0:.1f} {y2 - 2.4:.1f}" stroke="{_GOLD_FIL}" stroke-width="2.6" opacity="0.92"/>'
        f'<circle cx="{x1 + (cx - x1) * 0.24:.1f}" cy="{y1 + (cy - y1) * 0.24:.1f}" r="4.8" fill="{_IVORY}" stroke="{_INK}" stroke-width="2.2"/>'
        f'</g>'
    )


# -----------------------------------------------------------------------------
# 1. FEMALE HEROINE SIDE & 3/4 PARITY DECORATORS (Draupadi, Sita)
# -----------------------------------------------------------------------------

def _heroine_face_and_jewels(F, *, bindi_col=_CRIMSON, gem_col=_EMERALD, tiara_style="diadem"):
    """Sculpted winged lashes & twin catchlights, perspective-wrapped forehead bindi & maang-tikka,
    flush brow-cast crown shadow, single earlobe-anchored jhumka earring, and royal tiara in front, 3/4, and side."""
    v = _norm_view(getattr(F, "view", "front"))
    _cast_eyes_side_tq(F, winged=True, iris_col=_AMBER_IRIS)
    if v == "three_quarter":
        _hw = ch.FACES.get(getattr(F, "face", "oval"), ch.FACES["oval"])[0]
        bx = 540.0 + _hw * 0.27
        face_svg = (
            # Perspective-wrapped forehead teardrop bindi + warm ivory catchlight
            f'<path d="M{bx:.1f} 674 Q{bx - 7.5:.1f} 690 {bx:.1f} 704 Q{bx + 6.5:.1f} 690 {bx:.1f} 674 Z" fill="{bindi_col}" stroke="{_INK}" stroke-width="2.3"/>'
            f'<circle cx="{bx - 1.6:.1f}" cy="690" r="2.2" fill="{_IVORY_HI}" stroke="none"/>'
            # Maang tikka pearl-gold chain & pendant seated at hairline
            f'<path d="M{bx - 2:.1f} 614 Q{bx - 1:.1f} 634 {bx:.1f} 652" fill="none" stroke="{_GOLD_MID}" stroke-width="4.0" stroke-linecap="round"/>'
            f'<path d="M{bx - 2:.1f} 616 L{bx:.1f} 648" fill="none" stroke="{_IVORY_HI}" stroke-width="2.0" stroke-dasharray="1 6" stroke-linecap="round"/>'
            f'<circle cx="{bx:.1f}" cy="658" r="8.4" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="2.8"/>'
            f'<circle cx="{bx:.1f}" cy="658" r="4.0" fill="{gem_col}" stroke="none"/>'
            f'<circle cx="{bx - 1.8:.1f}" cy="656" r="1.8" fill="{_IVORY_HI}" stroke="none"/>'
        )
        ex, ey = _earlobe_anchor_side_tq(F)
        ear_svg = _jhumka_earring_svg(ex, ey, gd=_GOLD_MID, bindi_col=bindi_col, scale=1.0)
        _js_raw = getattr(F, "jewel_sway", 0.0)
        _js_v = float(_js_raw[0] if isinstance(_js_raw, tuple) else (_js_raw or 0.0))
        if abs(_js_v) > 0.01:
            _j_ang = -_js_v if _norm_facing(getattr(F, "facing", 1)) < 0 else _js_v
            ear_svg = f'<g transform="rotate({_j_ang:.2f} {ex:.1f} {ey:.1f})">{ear_svg}</g>' 
        bsh = _brow_cast_shadow_svg(F, y_off=-2.0)
        if tiara_style == "karanda":
            crown_svg = bsh + (
                f'<path d="M446 626 Q544 596 638 624 L628 594 Q544 574 456 594 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.5"/>'
                f'<path d="M482 592 Q546 544 606 592 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.5"/>'
                f'<path d="M510 562 Q546 516 582 562 Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="4"/>'
                f'<path d="M460 618 Q544 594 628 616" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.8" stroke-dasharray="2 9" stroke-linecap="round"/>'
                f'<circle cx="546" cy="518" r="9" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3"/>'
                f'<circle cx="546" cy="596" r="10" fill="{gem_col}" stroke="{_INK}" stroke-width="2.8"/>'
                f'<circle cx="544" cy="593" r="3.0" fill="{_IVORY_HI}" stroke="none"/>'
                f'<circle cx="502" cy="604" r="6.5" fill="{bindi_col}" stroke="{_INK}" stroke-width="2.2"/>'
                f'<circle cx="590" cy="604" r="6.5" fill="{bindi_col}" stroke="{_INK}" stroke-width="2.2"/>'
            )
        else:
            crown_svg = bsh + (
                f'<path d="M444 628 Q548 594 640 626 L632 598 Q548 566 454 598 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.5"/>'
                f'<path d="M512 586 Q550 536 588 586 Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="4"/>'
                f'<circle cx="550" cy="586" r="11" fill="{bindi_col}" stroke="{_INK}" stroke-width="3"/>'
                f'<circle cx="548" cy="583" r="3.5" fill="{_IVORY_HI}" stroke="none"/>'
                f'<circle cx="496" cy="602" r="7" fill="{gem_col}" stroke="{_INK}" stroke-width="2.4"/>'
                f'<circle cx="602" cy="602" r="7" fill="{gem_col}" stroke="{_INK}" stroke-width="2.4"/>'
                f'<path d="M454 622 Q548 596 632 620" fill="none" stroke="{_GOLD_FIL}" stroke-width="3.2" stroke-dasharray="2 10" stroke-linecap="round"/>'
            )
        F.add("face", _mirror_for(F, face_svg))
        F.add("head_fx", _mirror_for(F, ear_svg))
        F.add("headwear", _mirror_for(F, crown_svg))
    elif v == "side":
        hm, _ = _side_metrics(F)
        gx, ty = hm["glab_x"], hm["top_y"]
        face_svg = (
            # Perspective-wrapped profile forehead bindi cleanly on glabella contour
            f'<path d="M{gx - 1:.1f} 678 Q{gx - 7.5:.1f} 691 {gx - 1:.1f} 704 Q{gx + 3.2:.1f} 691 {gx - 1:.1f} 678 Z" '
            f'fill="{bindi_col}" stroke="{_INK}" stroke-width="2.1"/>'
            f'<circle cx="{gx - 2.6:.1f}" cy="689" r="1.8" fill="{_IVORY_HI}" stroke="none"/>'
            # Profile maang tikka resting at hairline
            f'<path d="M{gx - 12:.0f} 632 L{gx - 4:.0f} 658" stroke="{_GOLD_MID}" stroke-width="3.8"/>'
            f'<circle cx="{gx - 3:.0f}" cy="662" r="7" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="2.5"/>'
            f'<circle cx="{gx - 3:.0f}" cy="662" r="3.2" fill="{gem_col}" stroke="none"/>'
            f'<circle cx="{gx - 4.4:.1f}" cy="660.5" r="1.4" fill="{_IVORY_HI}" stroke="none"/>'
        )
        ex, ey = _earlobe_anchor_side_tq(F)
        ear_svg = _jhumka_earring_svg(ex, ey, gd=_GOLD_MID, bindi_col=bindi_col, scale=0.96)
        _js_raw = getattr(F, "jewel_sway", 0.0)
        _js_v = float(_js_raw[0] if isinstance(_js_raw, tuple) else (_js_raw or 0.0))
        if abs(_js_v) > 0.01:
            _j_ang = -_js_v if _norm_facing(getattr(F, "facing", 1)) < 0 else _js_v
            ear_svg = f'<g transform="rotate({_j_ang:.2f} {ex:.1f} {ey:.1f})">{ear_svg}</g>' 
        cx_h = (hm["occ_x"] + hm["fore_x"]) * 0.5
        bsh = _brow_cast_shadow_svg(F, y_off=-2.0)
        if tiara_style == "karanda":
            crown_svg = bsh + (
                f'<path d="M{cx_h - 68:.0f} {ty + 22:.0f} Q{cx_h + 18:.0f} {ty - 4:.0f} {gx - 2:.0f} {ty + 26:.0f} '
                f'L{gx - 12:.0f} {ty - 4:.0f} Q{cx_h + 10:.0f} {ty - 24:.0f} {cx_h - 56:.0f} {ty - 2:.0f} Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.2"/>'
                f'<path d="M{cx_h - 38:.0f} {ty - 2:.0f} Q{cx_h + 14:.0f} {ty - 58:.0f} {cx_h + 62:.0f} {ty - 2:.0f} Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.2"/>'
                f'<path d="M{cx_h - 16:.0f} {ty - 32:.0f} Q{cx_h + 14:.0f} {ty - 78:.0f} {cx_h + 44:.0f} {ty - 32:.0f} Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="3.8"/>'
                f'<path d="M{cx_h - 54:.0f} {ty + 18:.0f} Q{cx_h + 14:.0f} {ty - 4:.0f} {gx - 8:.0f} {ty + 18:.0f}" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.8" stroke-dasharray="2 9" stroke-linecap="round"/>'
                f'<circle cx="{cx_h + 14:.0f}" cy="{ty - 78:.0f}" r="8" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="2.8"/>'
                f'<circle cx="{cx_h + 26:.0f}" cy="{ty + 4:.0f}" r="8.5" fill="{gem_col}" stroke="{_INK}" stroke-width="2.6"/>'
                f'<circle cx="{cx_h + 24:.0f}" cy="{ty + 2:.0f}" r="2.6" fill="{_IVORY_HI}" stroke="none"/>'
            )
        else:
            crown_svg = bsh + (
                f'<path d="M{cx_h - 66:.0f} {ty + 26:.0f} Q{cx_h + 20:.0f} {ty - 2:.0f} {gx - 2:.0f} {ty + 28:.0f} '
                f'L{gx - 10:.0f} {ty + 2:.0f} Q{cx_h + 16:.0f} {ty - 24:.0f} {cx_h - 54:.0f} {ty + 2:.0f} Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.2"/>'
                f'<path d="M{cx_h + 2:.0f} {ty - 4:.0f} Q{cx_h + 36:.0f} {ty - 52:.0f} {gx - 14:.0f} {ty + 4:.0f} Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="3.8"/>'
                f'<circle cx="{cx_h + 34:.0f}" cy="{ty - 4:.0f}" r="9" fill="{bindi_col}" stroke="{_INK}" stroke-width="2.6"/>'
                f'<circle cx="{cx_h + 32:.0f}" cy="{ty - 6:.0f}" r="2.6" fill="{_IVORY_HI}" stroke="none"/>'
                f'<circle cx="{cx_h - 12:.0f}" cy="{ty + 8:.0f}" r="6.5" fill="{gem_col}" stroke="{_INK}" stroke-width="2.2"/>'
                f'<path d="M{cx_h - 54:.0f} {ty + 22:.0f} Q{cx_h + 16:.0f} {ty:.0f} {gx - 8:.0f} {ty + 22:.0f}" fill="none" stroke="{_GOLD_FIL}" stroke-width="3" stroke-dasharray="2 10" stroke-linecap="round"/>'
            )
        F.add("face", _mirror_for(F, face_svg))
        F.add("head_fx", _mirror_for(F, ear_svg))
        F.add("headwear", _mirror_for(F, crown_svg))
    else:
        face_svg = (
            f'<g fill="none" stroke="{_INK}" stroke-linecap="round">'
            f'<path d="M466 746 Q492 732 518 746" stroke-width="5.2"/>'
            f'<path d="M459 742 L469 746" stroke-width="4.2"/>'
            f'<path d="M562 746 Q588 732 614 746" stroke-width="5.2"/>'
            f'<path d="M611 746 L621 742" stroke-width="4.2"/>'
            f'</g>'
            f'<path d="M540 674 Q531 690 540 704 Q549 690 540 674 Z" fill="{bindi_col}" stroke="{_INK}" stroke-width="2.5"/>'
            f'<circle cx="538" cy="691" r="2.3" fill="{_IVORY_HI}" stroke="none"/>'
            f'<path d="M540 612 L540 652" stroke="{_GOLD_MID}" stroke-width="4.2"/>'
            f'<circle cx="540" cy="658" r="9" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="2.8"/>'
            f'<circle cx="540" cy="658" r="4.2" fill="{gem_col}" stroke="none"/>'
        )
        _js_raw = getattr(F, "jewel_sway", 0.0)
        _jL, _jR = _js_raw if isinstance(_js_raw, tuple) else (float(_js_raw or 0.0), float(_js_raw or 0.0) * 0.88)
        ear_svg = "".join(
            (f'<g transform="rotate({ang:.2f} {ex} 790)">{_jhumka_earring_svg(ex, 790, gd=_GOLD_MID, bindi_col=bindi_col, scale=1.0)}</g>'
             if abs(ang) > 0.01 else _jhumka_earring_svg(ex, 790, gd=_GOLD_MID, bindi_col=bindi_col, scale=1.0))
            for ex, ang in ((416, _jL), (664, _jR))
        )
        if tiara_style == "karanda":
            crown_svg = (
                f'<path d="M438 626 Q540 594 642 626 L632 596 Q540 572 448 596 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.5"/>'
                f'<path d="M476 592 Q540 540 604 592 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.5"/>'
                f'<path d="M506 560 Q540 512 574 560 Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="4"/>'
                f'<circle cx="540" cy="514" r="9.5" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3"/>'
                f'<circle cx="540" cy="596" r="10.5" fill="{gem_col}" stroke="{_INK}" stroke-width="2.8"/>'
            )
        else:
            crown_svg = (
                f'<path d="M436 628 Q540 592 644 628 L636 598 Q540 564 444 598 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.5"/>'
                f'<path d="M504 584 Q540 532 576 584 Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="4"/>'
                f'<circle cx="540" cy="586" r="11.5" fill="{bindi_col}" stroke="{_INK}" stroke-width="3"/>'
                f'<circle cx="484" cy="602" r="7" fill="{gem_col}" stroke="{_INK}" stroke-width="2.4"/>'
                f'<circle cx="596" cy="602" r="7" fill="{gem_col}" stroke="{_INK}" stroke-width="2.4"/>'
            )
        F.add("face", face_svg)
        F.add("ears", ear_svg)
        F.add("headwear", crown_svg)


def _temple_border_svg(x1, y1, x2, y2, *, spire_h=11.0, step=16.0, fill=_GOLD_MID, stroke=_INK, stroke_w=1.8, up=True):
    """Authentic Indian korvai temple-spire (gopuram / rekku) zari border teeth along a segment."""
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy)
    if dist < 4.0:
        return ""
    n = max(2, int(round(dist / max(step, 4.0))))
    ux, uy = dx / dist, dy / dist
    # Normal pointing up/inward or down/outward
    nx, ny = (-uy, ux) if not up else (uy, -ux)
    if up and ny > 0:
        nx, ny = -nx, -ny
    elif (not up) and ny < 0:
        nx, ny = -nx, -ny
    pts = [f"{x1:.1f},{y1:.1f}"]
    for i in range(n):
        t_mid = (i + 0.5) / n
        t_end = (i + 1.0) / n
        mx = x1 + dx * t_mid + nx * spire_h
        my = y1 + dy * t_mid + ny * spire_h
        ex = x1 + dx * t_end
        ey = y1 + dy * t_end
        pts.append(f"{mx:.1f},{my:.1f}")
        pts.append(f"{ex:.1f},{ey:.1f}")
    return (
        f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{stroke}" '
        f'stroke-width="{stroke_w:.1f}" stroke-linejoin="round"/>'
    )


def _zari_buti_svg(pts, *, fill=_GOLD_HI, r=3.6):
    """Woven Banarasi / Kanchipuram gold zari diamond buti motifs."""
    out = []
    for x, y in pts:
        out.append(
            f'<polygon points="{x:.1f},{y - r:.1f} {x + r * 0.78:.1f},{y:.1f} '
            f'{x:.1f},{y + r:.1f} {x - r * 0.78:.1f},{y:.1f}" fill="{fill}" opacity="0.86" stroke="none"/>'
        )
    return "".join(out)


def _heroine_sari_drape_and_ornaments(F, *, sari_col, blouse_col, zari_col=_GOLD_MID, gem_col=_EMERALD):
    """v80.0.0: Richer Banarasi / Kanchipuram korvai temple-border silk saris, crisp zari pallu pleats,
    fitted embroidered blouses, ornate multi-tier kamarbandh waistbelts with mekhala festoons,
    dynamic keyura armlets, triple kankana bangles, and seated nupura anklets across front, 3/4, and side."""
    v = _norm_view(getattr(F, "view", "front"))
    sari_dark = _mix_hex(sari_col, "#2c141c", 0.30)
    sari_hi = _mix_hex(sari_col, _IVORY, 0.24)
    korvai_col = _mix_hex(blouse_col, "#36121a", 0.22)
    blouse_d = _mix_hex(blouse_col, "#241218", 0.28)
    _cast_arm_regalia_bands(F, gd=zari_col, gem_col=gem_col, style="gold", heroine=True)
    _cast_nupura_anklets(F, gd=zari_col, gem_col=gem_col)

    _fc_c = _norm_facing(getattr(F, "facing", 1))
    _p_sw = float(getattr(F, "pallu_sway", 0.0) or 0.0)
    _eff_psw = -_p_sw if _fc_c < 0 else _p_sw
    _n_sw = float(getattr(F, "neck_sway", 0.0) or 0.0)
    _eff_nsw = -_n_sw if _fc_c < 0 else _n_sw

    if v == "three_quarter":
        # Rear cascading Banarasi/Kanchipuram sari pallu tail driven by F.pallu_sway via build_flowing_ribbon_svg
        F.add("back", _mirror_for(F, ch.build_flowing_ribbon_svg(
            (450.0, 980.0), length=442.0, width_top=44.0, width_bot=66.0,
            sway_deg=_eff_psw * 0.78, base_curve_x=-30.0, fill=sari_col,
            border_col=zari_col, zari_col=_GOLD_FIL, hi_col=sari_hi,
            shade_col=sari_dark, stroke_col=_INK, stroke_width=5.8,
            opacity=0.96, tassels=True, korvai_col=korvai_col,
        )))
        # Fitted embroidered blouse neckline, zari-brocade cap sleeves, and crisp multi-pleated zari pallu
        F.add("upper", _mirror_for(F,
            f'<path d="M492 946 Q552 998 604 946" fill="none" stroke="{_INK}" stroke-width="9.4"/>'
            f'<path d="M492 946 Q552 998 604 946" fill="none" stroke="{zari_col}" stroke-width="5.4"/>'
            f'<path d="M496 951 Q552 994 600 951" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.1" stroke-dasharray="2 6"/>'
            # Fitted embroidered cap sleeves at shoulders with double zari cuffs & woven gold buti
            f'<path d="M430 958 Q462 942 482 966 L466 1036 Q436 1046 414 1026 Z" fill="{blouse_col}" stroke="{_INK}" stroke-width="5.2"/>'
            + _zari_buti_svg([(446, 984), (458, 1002), (434, 1004)], fill=_GOLD_HI, r=3.4)
            + f'<path d="M416 1020 Q442 1034 466 1025" fill="none" stroke="{_INK}" stroke-width="10.2"/>'
            f'<path d="M416 1020 Q442 1034 466 1025" fill="none" stroke="{zari_col}" stroke-width="6.8"/>'
            f'<path d="M419 1014 Q442 1026 464 1019" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.2" stroke-dasharray="2 5"/>'
            f'<path d="M604 958 Q628 946 650 968 L660 1028 Q638 1040 616 1028 Z" fill="{blouse_d}" stroke="{_INK}" stroke-width="4.8"/>'
            + _zari_buti_svg([(632, 988), (644, 1004)], fill=_GOLD_HI, r=3.0)
            + f'<path d="M618 1022 Q638 1032 658 1020" fill="none" stroke="{zari_col}" stroke-width="6.4"/>'
            # Embroidered blouse waist hem border
            f'<path d="M466 1118 Q552 1144 624 1118" fill="none" stroke="{_INK}" stroke-width="8.2"/>'
            f'<path d="M466 1118 Q552 1144 624 1118" fill="none" stroke="{zari_col}" stroke-width="5.2"/>'
            f'<path d="M470 1115 Q552 1139 620 1115" fill="none" stroke="{_GOLD_FIL}" stroke-width="1.9" stroke-dasharray="2 7"/>'
            # Crisp multi-pleated Banarasi/Kanchipuram diagonal sari pallu with double zari borders
            f'<path d="M626 1236 C590 1164 532 1068 486 954 L430 966 C456 1084 508 1178 562 1244 Z" '
            f'fill="{sari_col}" stroke="{_INK}" stroke-width="5.8"/>'
            f'<path d="M620 1234 C584 1162 528 1068 482 958" fill="none" stroke="{korvai_col}" stroke-width="12.0"/>'
            f'<path d="M620 1234 C584 1162 528 1068 482 958" fill="none" stroke="{zari_col}" stroke-width="7.4"/>'
            f'<path d="M615 1233 C580 1162 524 1068 478 960" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.1" stroke-dasharray="3 6"/>'
            f'<path d="M437 970 C463 1084 513 1176 567 1240" fill="none" stroke="{korvai_col}" stroke-width="11.0"/>'
            f'<path d="M437 970 C463 1084 513 1176 567 1240" fill="none" stroke="{zari_col}" stroke-width="6.8"/>'
            # Crisp parallel pallu pleat folds + gold highlight ridges
            f'<path d="M602 1236 C568 1166 516 1076 472 962" fill="none" stroke="{sari_dark}" stroke-width="3.2" opacity="0.78"/>'
            f'<path d="M588 1238 C554 1170 502 1080 460 966" fill="none" stroke="{sari_hi}" stroke-width="2.6" opacity="0.70"/>'
            f'<path d="M576 1240 C542 1174 492 1084 449 969" fill="none" stroke="{sari_dark}" stroke-width="3.0" opacity="0.76"/>'
            + _zari_buti_svg([(492, 1028), (524, 1094), (558, 1160)], fill=_GOLD_HI, r=3.5)
            # Royal choker & pearl-gold kanthi necklace (driven by F.neck_sway)
            + (f'<g transform="rotate({_eff_nsw:.2f} 552 942)">' if abs(_eff_nsw) > 0.01 else '<g>')
            + f'<path d="M498 942 Q552 974 600 942" fill="none" stroke="{_INK}" stroke-width="9.5"/>'
            f'<path d="M498 942 Q552 974 600 942" fill="none" stroke="{_GOLD_MID}" stroke-width="6.0"/>'
            f'<path d="M502 946 Q552 976 596 946" fill="none" stroke="{_IVORY_HI}" stroke-width="2.2" stroke-dasharray="1 7" stroke-linecap="round"/>'
            f'<circle cx="552" cy="962" r="7.8" fill="{gem_col}" stroke="{_INK}" stroke-width="2.4"/>'
            f'<circle cx="550" cy="960" r="2.2" fill="{_IVORY_HI}" stroke="none"/></g>'))
        # Ornate multi-tier waist kamarbandh with mekhala pearl festoons + korvai temple-border lower sari pleats
        F.add("lower2", _mirror_for(F,
            # Korvai contrasting lower hem band + temple-spire zari motif across skirt & pleats
            f'<path d="M438 1742 Q548 1762 646 1740 L642 1796 Q548 1814 442 1796 Z" fill="{korvai_col}" stroke="{_INK}" stroke-width="3.8"/>'
            + _temple_border_svg(440, 1742, 644, 1740, spire_h=15.0, step=15.0, fill=zari_col, stroke=_INK, stroke_w=1.8, up=True)
            + f'<path d="M442 1780 Q548 1798 642 1778" fill="none" stroke="{zari_col}" stroke-width="6.8"/>'
            f'<path d="M444 1772 Q548 1790 640 1770" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.2" stroke-dasharray="3 6"/>'
            # Graceful crisp central sari pleats + woven gold buti
            f'<path d="M518 1254 L504 1764 M534 1256 L526 1768 M550 1256 L548 1770 M566 1254 L570 1766 M582 1252 L590 1762" '
            f'fill="none" stroke="{sari_dark}" stroke-width="3.4" opacity="0.62"/>'
            f'<path d="M526 1256 L516 1762 M558 1255 L560 1764" fill="none" stroke="{sari_hi}" stroke-width="2.2" opacity="0.46"/>'
            + _zari_buti_svg([(482, 1380), (604, 1390), (476, 1510), (608, 1520), (484, 1630), (600, 1636)], fill=_GOLD_HI, r=3.8)
            # Multi-tier sculpted kamarbandh (oddiyanam) waistbelt with scalloped mekhala festoons
            + f'<path d="M454 1230 Q550 1258 634 1228" fill="none" stroke="{_INK}" stroke-width="19"/>'
            f'<path d="M454 1230 Q550 1258 634 1228" fill="none" stroke="{_GOLD_DEEP}" stroke-width="12.5"/>'
            f'<path d="M458 1230 Q550 1256 630 1228" fill="none" stroke="{zari_col}" stroke-width="8.2"/>'
            f'<path d="M462 1228 Q550 1252 626 1226" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.4" stroke-dasharray="2 7" stroke-linecap="round"/>'
            f'<path d="M466 1242 Q508 1276 548 1254 Q590 1276 626 1240" fill="none" stroke="{_INK}" stroke-width="5.2" stroke-dasharray="3 6" stroke-linecap="round"/>'
            f'<path d="M466 1242 Q508 1276 548 1254 Q590 1276 626 1240" fill="none" stroke="{_GOLD_FIL}" stroke-width="3.0" stroke-dasharray="3 6" stroke-linecap="round"/>'
            f'<circle cx="550" cy="1246" r="13.5" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3.5"/>'
            f'<circle cx="550" cy="1246" r="6.2" fill="{gem_col}" stroke="none"/>'
            f'<circle cx="548" cy="1244" r="2.2" fill="{_IVORY_HI}" stroke="none"/>'))
    elif v == "side":
        _, bm = _side_metrics(F)
        bx_sh, bx_lum, cx, wx, nk_b, nk_f = bm["bx_sh"], bm["bx_lum"], bm["chest_x"], bm["waist_x"], bm["nk_b"], bm["nk_f"]
        # Rear cascading sari pallu tail driven by F.pallu_sway via build_flowing_ribbon_svg
        F.add("back", _mirror_for(F, ch.build_flowing_ribbon_svg(
            (bx_sh + 24.0, 976.0), length=446.0, width_top=38.0, width_bot=58.0,
            sway_deg=_eff_psw * 0.78, base_curve_x=-36.0, fill=sari_col,
            border_col=zari_col, zari_col=_GOLD_FIL, hi_col=sari_hi,
            shade_col=sari_dark, stroke_col=_INK, stroke_width=5.8,
            opacity=0.96, tassels=True, korvai_col=korvai_col,
        )))
        # Fitted profile embroidered blouse neckline, zari sleeve cuff, and crisp pleated diagonal sari pallu
        F.add("upper", _mirror_for(F,
            f'<path d="M{nk_b + 8:.0f} 948 Q{nk_f - 4:.0f} 984 {cx - 6:.0f} 964" fill="none" stroke="{_INK}" stroke-width="8.8"/>'
            f'<path d="M{nk_b + 8:.0f} 948 Q{nk_f - 4:.0f} 984 {cx - 6:.0f} 964" fill="none" stroke="{zari_col}" stroke-width="5.2"/>'
            # Fitted zari-trimmed embroidered cap sleeve on profile shoulder
            f'<path d="M{bx_sh + 14:.0f} 958 Q{bx_sh + 48:.0f} 942 {bx_sh + 76:.0f} 968 L{bx_sh + 68:.0f} 1036 Q{bx_sh + 36:.0f} 1046 {bx_sh + 8:.0f} 1028 Z" '
            f'fill="{blouse_col}" stroke="{_INK}" stroke-width="5"/>'
            + _zari_buti_svg([(bx_sh + 36, 988), (bx_sh + 52, 1004)], fill=_GOLD_HI, r=3.2)
            + f'<path d="M{bx_sh + 10:.0f} 1024 Q{bx_sh + 38:.0f} 1038 {bx_sh + 68:.0f} 1026" fill="none" stroke="{_INK}" stroke-width="9.8"/>'
            f'<path d="M{bx_sh + 10:.0f} 1024 Q{bx_sh + 38:.0f} 1038 {bx_sh + 68:.0f} 1026" fill="none" stroke="{zari_col}" stroke-width="6.4"/>'
            f'<path d="M{bx_sh + 12:.0f} 1018 Q{bx_sh + 38:.0f} 1030 {bx_sh + 66:.0f} 1020" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.0" stroke-dasharray="2 5"/>'
            # Blouse hem border
            f'<path d="M{bx_lum - 4:.0f} 1122 Q{(bx_lum + wx) * 0.52:.0f} 1138 {wx + 12:.0f} 1120" fill="none" stroke="{zari_col}" stroke-width="5.8"/>'
            # Crisp pleated diagonal sari pallu sweeping from front waist over shoulder
            f'<path d="M{wx + 14:.0f} 1236 C{cx + 2:.0f} 1164 {cx - 24:.0f} 1066 {nk_b + 26:.0f} 954 '
            f'L{bx_sh + 8:.0f} 968 C{bx_sh + 18:.0f} 1084 {bx_lum + 26:.0f} 1178 {bx_lum + 42:.0f} 1240 Z" '
            f'fill="{sari_col}" stroke="{_INK}" stroke-width="5.5"/>'
            f'<path d="M{wx + 8:.0f} 1234 C{cx - 4:.0f} 1164 {cx - 28:.0f} 1068 {nk_b + 22:.0f} 958" fill="none" stroke="{korvai_col}" stroke-width="11.2"/>'
            f'<path d="M{wx + 8:.0f} 1234 C{cx - 4:.0f} 1164 {cx - 28:.0f} 1068 {nk_b + 22:.0f} 958" fill="none" stroke="{zari_col}" stroke-width="7.0"/>'
            f'<path d="M{bx_sh + 14:.0f} 972 C{bx_sh + 24:.0f} 1086 {bx_lum + 30:.0f} 1178 {bx_lum + 46:.0f} 1238" fill="none" stroke="{zari_col}" stroke-width="6.8"/>'
            f'<path d="M{wx + 3:.0f} 1233 C{cx - 8:.0f} 1164 {cx - 32:.0f} 1068 {nk_b + 18:.0f} 960" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.0" stroke-dasharray="3 6"/>'
            f'<path d="M{wx - 8:.0f} 1236 C{cx - 20:.0f} 1168 {cx - 42:.0f} 1072 {bx_sh + 34:.0f} 964" fill="none" stroke="{sari_dark}" stroke-width="3.0" opacity="0.76"/>'
            f'<path d="M{wx - 20:.0f} 1238 C{cx - 30:.0f} 1170 {cx - 50:.0f} 1074 {bx_sh + 24:.0f} 968" fill="none" stroke="{sari_hi}" stroke-width="2.4" opacity="0.65"/>'
            + _zari_buti_svg([(cx - 16, 1082), (wx - 6, 1164)], fill=_GOLD_HI, r=3.2)
            + f'<path d="M{nk_b + 10:.0f} 944 Q{nk_f + 4:.0f} 974 {cx - 4:.0f} 960" fill="none" stroke="{_GOLD_MID}" stroke-width="5.8"/>'))
        # Profile korvai temple-border lower sari hem + sculpted kamarbandh with mekhala festoon
        F.add("lower2", _mirror_for(F,
            f'<path d="M{bx_lum - 20:.0f} 1742 Q{(bx_lum + wx) * 0.52:.0f} 1756 {wx + 24:.0f} 1742 L{wx + 22:.0f} 1794 Q{(bx_lum + wx) * 0.52:.0f} 1806 {bx_lum - 18:.0f} 1794 Z" '
            f'fill="{korvai_col}" stroke="{_INK}" stroke-width="3.6"/>'
            + _temple_border_svg(bx_lum - 18, 1742, wx + 22, 1742, spire_h=13.5, step=14.0, fill=zari_col, stroke=_INK, stroke_w=1.6, up=True)
            + f'<path d="M{bx_lum - 18:.0f} 1778 Q{(bx_lum + wx) * 0.52:.0f} 1790 {wx + 22:.0f} 1778" fill="none" stroke="{zari_col}" stroke-width="6.4"/>'
            f'<path d="M{bx_lum - 16:.0f} 1770 Q{(bx_lum + wx) * 0.52:.0f} 1782 {wx + 20:.0f} 1770" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.0" stroke-dasharray="3 6"/>'
            f'<path d="M{wx - 10:.0f} 1254 L{wx - 14:.0f} 1758 M{wx + 4:.0f} 1254 L{wx + 6:.0f} 1756" fill="none" stroke="{sari_dark}" stroke-width="3.0" opacity="0.60"/>'
            + _zari_buti_svg([((bx_lum + wx) * 0.48, 1390), ((bx_lum + wx) * 0.50, 1520), ((bx_lum + wx) * 0.50, 1640)], fill=_GOLD_HI, r=3.4)
            + f'<path d="M{bx_lum - 8:.0f} 1232 Q{(bx_lum + wx) * 0.52:.0f} 1252 {wx + 16:.0f} 1232" fill="none" stroke="{_INK}" stroke-width="17.5"/>'
            f'<path d="M{bx_lum - 8:.0f} 1232 Q{(bx_lum + wx) * 0.52:.0f} 1252 {wx + 16:.0f} 1232" fill="none" stroke="{_GOLD_DEEP}" stroke-width="11.5"/>'
            f'<path d="M{bx_lum - 6:.0f} 1232 Q{(bx_lum + wx) * 0.52:.0f} 1250 {wx + 14:.0f} 1232" fill="none" stroke="{zari_col}" stroke-width="7.8"/>'
            f'<path d="M{bx_lum + 2:.0f} 1242 Q{(bx_lum + wx) * 0.52:.0f} 1270 {wx + 10:.0f} 1242" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.8" stroke-dasharray="3 6" stroke-linecap="round"/>'
            f'<circle cx="{wx + 4:.0f}" cy="1238" r="11.5" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3.2"/>'
            f'<circle cx="{wx + 4:.0f}" cy="1238" r="5.2" fill="{gem_col}" stroke="none"/>'
            f'<circle cx="{wx + 2:.0f}" cy="1236" r="2.0" fill="{_IVORY_HI}" stroke="none"/>'))
    else:
        # Front view: full parity Banarasi/Kanchipuram korvai temple-border sari, crisp pleated pallu, embroidered blouse & mekhala kamarbandh
        F.add("back",
            f'<path d="M408 972 Q350 1142 366 1424 L434 1410 Q420 1165 452 988 Z" fill="{sari_col}" stroke="{_INK}" stroke-width="5.8"/>'
            f'<path d="M366 1368 L432 1356 L434 1410 L366 1424 Z" fill="{korvai_col}" stroke="{_INK}" stroke-width="3.6"/>'
            + _temple_border_svg(368, 1368, 430, 1356, spire_h=11.0, step=12.0, fill=zari_col, stroke=_INK, stroke_w=1.6, up=True)
            + f'<path d="M412 982 Q364 1146 378 1414" fill="none" stroke="{zari_col}" stroke-width="8.8"/>'
            f'<path d="M422 986 Q378 1148 392 1410" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.4" stroke-dasharray="4 7"/>'
            f'<path d="M374 1424 L370 1446 M392 1420 L390 1442 M410 1416 L410 1438 M426 1412 L428 1434" '
            f'fill="none" stroke="{zari_col}" stroke-width="3.2" stroke-linecap="round"/>')
        F.add("upper",
            f'<path d="M474 946 Q540 998 606 946" fill="none" stroke="{_INK}" stroke-width="9.4"/>'
            f'<path d="M474 946 Q540 998 606 946" fill="none" stroke="{zari_col}" stroke-width="5.4"/>'
            f'<path d="M478 951 Q540 994 602 951" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.1" stroke-dasharray="2 6"/>'
            # Fitted embroidered cap sleeves with double zari cuffs & woven gold buti
            f'<path d="M402 962 Q434 942 456 968 L442 1036 Q414 1046 390 1026 Z" fill="{blouse_col}" stroke="{_INK}" stroke-width="5.2"/>'
            + _zari_buti_svg([(420, 984), (432, 1002), (408, 1004)], fill=_GOLD_HI, r=3.3)
            + f'<path d="M392 1020 Q418 1034 442 1024" fill="none" stroke="{_INK}" stroke-width="9.8"/>'
            f'<path d="M392 1020 Q418 1034 442 1024" fill="none" stroke="{zari_col}" stroke-width="6.6"/>'
            f'<path d="M394 1014 Q418 1026 440 1018" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.0" stroke-dasharray="2 5"/>'
            f'<path d="M678 962 Q646 942 624 968 L638 1036 Q666 1046 690 1026 Z" fill="{blouse_col}" stroke="{_INK}" stroke-width="5.2"/>'
            + _zari_buti_svg([(660, 984), (648, 1002), (672, 1004)], fill=_GOLD_HI, r=3.3)
            + f'<path d="M638 1024 Q662 1034 688 1020" fill="none" stroke="{_INK}" stroke-width="9.8"/>'
            f'<path d="M638 1024 Q662 1034 688 1020" fill="none" stroke="{zari_col}" stroke-width="6.6"/>'
            f'<path d="M640 1018 Q662 1026 686 1014" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.0" stroke-dasharray="2 5"/>'
            # Embroidered blouse waist hem border
            f'<path d="M454 1118 Q540 1144 626 1118" fill="none" stroke="{_INK}" stroke-width="8.2"/>'
            f'<path d="M454 1118 Q540 1144 626 1118" fill="none" stroke="{zari_col}" stroke-width="5.2"/>'
            f'<path d="M458 1115 Q540 1139 622 1115" fill="none" stroke="{_GOLD_FIL}" stroke-width="1.9" stroke-dasharray="2 7"/>'
            # Crisp multi-pleated diagonal sari pallu with korvai double zari border & gold buti
            f'<path d="M636 1236 C596 1164 528 1068 474 954 L416 966 C446 1084 502 1178 564 1244 Z" fill="{sari_col}" stroke="{_INK}" stroke-width="5.8"/>'
            f'<path d="M630 1234 C590 1162 524 1068 470 958" fill="none" stroke="{korvai_col}" stroke-width="12.0"/>'
            f'<path d="M630 1234 C590 1162 524 1068 470 958" fill="none" stroke="{zari_col}" stroke-width="7.4"/>'
            f'<path d="M625 1233 C586 1162 520 1068 466 960" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.1" stroke-dasharray="3 6"/>'
            f'<path d="M423 970 C453 1084 507 1176 567 1240" fill="none" stroke="{korvai_col}" stroke-width="11.0"/>'
            f'<path d="M423 970 C453 1084 507 1176 567 1240" fill="none" stroke="{zari_col}" stroke-width="6.8"/>'
            f'<path d="M610 1236 C572 1166 510 1076 458 962" fill="none" stroke="{sari_dark}" stroke-width="3.2" opacity="0.78"/>'
            f'<path d="M594 1238 C556 1170 496 1080 446 966" fill="none" stroke="{sari_hi}" stroke-width="2.6" opacity="0.70"/>'
            f'<path d="M580 1240 C542 1174 484 1084 434 969" fill="none" stroke="{sari_dark}" stroke-width="3.0" opacity="0.76"/>'
            + _zari_buti_svg([(482, 1028), (520, 1094), (562, 1160)], fill=_GOLD_HI, r=3.6)
            + f'<path d="M484 942 Q540 976 596 942" fill="none" stroke="{_INK}" stroke-width="9.5"/>'
            f'<path d="M484 942 Q540 976 596 942" fill="none" stroke="{_GOLD_MID}" stroke-width="6.2"/>'
            f'<path d="M488 946 Q540 978 592 946" fill="none" stroke="{_IVORY_HI}" stroke-width="2.2" stroke-dasharray="1 7" stroke-linecap="round"/>'
            f'<circle cx="540" cy="962" r="8" fill="{gem_col}" stroke="{_INK}" stroke-width="2.4"/>'
            f'<circle cx="538" cy="960" r="2.2" fill="{_IVORY_HI}" stroke="none"/>')
        F.add("lower2",
            # Korvai contrasting lower hem band + temple-spire zari border
            f'<path d="M424 1742 Q540 1762 656 1742 L652 1796 Q540 1814 428 1796 Z" fill="{korvai_col}" stroke="{_INK}" stroke-width="3.8"/>'
            + _temple_border_svg(426, 1742, 654, 1742, spire_h=15.0, step=15.0, fill=zari_col, stroke=_INK, stroke_w=1.8, up=True)
            + f'<path d="M428 1780 Q540 1798 652 1780" fill="none" stroke="{zari_col}" stroke-width="6.8"/>'
            f'<path d="M430 1772 Q540 1790 650 1772" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.2" stroke-dasharray="3 6"/>'
            # Crisp central sari pleats + woven gold buti
            f'<path d="M506 1254 L496 1764 M524 1256 L518 1768 M540 1256 L540 1770 M556 1256 L562 1768 M574 1254 L584 1764" '
            f'fill="none" stroke="{sari_dark}" stroke-width="3.4" opacity="0.62"/>'
            f'<path d="M515 1256 L507 1762 M565 1256 L573 1762" fill="none" stroke="{sari_hi}" stroke-width="2.2" opacity="0.46"/>'
            + _zari_buti_svg([(468, 1380), (612, 1380), (464, 1510), (616, 1510), (470, 1630), (610, 1630)], fill=_GOLD_HI, r=3.8)
            # Multi-tier sculpted kamarbandh waistbelt with mekhala festoon chains
            + f'<path d="M438 1230 Q540 1258 642 1230" fill="none" stroke="{_INK}" stroke-width="19"/>'
            f'<path d="M438 1230 Q540 1258 642 1230" fill="none" stroke="{_GOLD_DEEP}" stroke-width="12.5"/>'
            f'<path d="M442 1230 Q540 1256 638 1230" fill="none" stroke="{zari_col}" stroke-width="8.2"/>'
            f'<path d="M446 1228 Q540 1252 634 1228" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.4" stroke-dasharray="2 7" stroke-linecap="round"/>'
            f'<path d="M450 1242 Q495 1276 540 1254 Q585 1276 630 1242" fill="none" stroke="{_INK}" stroke-width="5.2" stroke-dasharray="3 6" stroke-linecap="round"/>'
            f'<path d="M450 1242 Q495 1276 540 1254 Q585 1276 630 1242" fill="none" stroke="{_GOLD_FIL}" stroke-width="3.0" stroke-dasharray="3 6" stroke-linecap="round"/>'
            f'<circle cx="540" cy="1246" r="13.5" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3.5"/>'
            f'<circle cx="540" cy="1246" r="6.2" fill="{gem_col}" stroke="none"/>'
            f'<circle cx="538" cy="1244" r="2.2" fill="{_IVORY_HI}" stroke="none"/>')


# -----------------------------------------------------------------------------
# 2. EPIC KSHATRIYA WARRIOR SIDE & 3/4 PARITY DECORATORS (Arjuna, Bhima, Karna, Yudhishthira)
# -----------------------------------------------------------------------------

def _warrior_crown_and_headband(F, *, style="arjuna_kirita", gem_col=_EMERALD, accent_col=_CRIMSON):
    """Distinct warrior crowns/headbands with flush two-tier brow-cast shadows & filigree accents across front, 3/4, and side."""
    v = _norm_view(getattr(F, "view", "front"))
    if v == "three_quarter":
        bsh = _brow_cast_shadow_svg(F, y_off=(4.0 if style == "bhima_patta" else 0.0))
        if style == "karna_surya":
            svg = bsh + (
                f'<path d="M438 624 Q548 594 644 624 L636 592 Q548 564 446 592 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.8"/>'
                f'<path d="M472 588 L494 494 Q548 468 602 494 L618 588 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.8"/>'
                f'<path d="M498 494 Q548 438 598 494 Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="4.4"/>'
                f'<path d="M450 616 Q548 588 634 616" fill="none" stroke="{_GOLD_FIL}" stroke-width="3.0" stroke-dasharray="2 9" stroke-linecap="round"/>'
                f'<circle cx="552" cy="542" r="24" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="3.4"/>'
                f'<circle cx="552" cy="542" r="13" fill="{_VERMILION}" stroke="{_INK}" stroke-width="2.6"/>'
                f'<circle cx="550" cy="539" r="4.5" fill="{_IVORY_HI}" stroke="none"/>'
                f'<circle cx="548" cy="442" r="10" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3"/>'
                f'<circle cx="494" cy="602" r="7.5" fill="{accent_col}" stroke="{_INK}" stroke-width="2.4"/>'
                f'<circle cx="604" cy="602" r="7.5" fill="{accent_col}" stroke="{_INK}" stroke-width="2.4"/>'
            )
        elif style == "bhima_patta":
            svg = bsh + (
                f'<path d="M434 636 Q548 606 648 634 L644 602 Q548 576 440 604 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="5"/>'
                f'<path d="M446 628 Q548 600 638 626" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.8" stroke-dasharray="2 9" stroke-linecap="round"/>'
                f'<path d="M518 594 Q554 540 590 594 Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="4.2"/>'
                f'<polygon points="554,562 572,592 554,622 536,592" fill="{accent_col}" stroke="{_INK}" stroke-width="3.2"/>'
                f'<circle cx="554" cy="592" r="5" fill="{_GOLD_HI}" stroke="none"/>'
                f'<circle cx="552" cy="589" r="2.2" fill="{_IVORY_HI}" stroke="none"/>'
                f'<circle cx="484" cy="612" r="8" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="2.6"/>'
                f'<circle cx="614" cy="610" r="7.5" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="2.6"/>'
            )
        elif style == "yudhishthira_mukuta":
            svg = bsh + (
                f'<path d="M440 626 Q548 594 644 624 L636 592 Q548 566 448 594 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.8"/>'
                f'<path d="M474 590 L492 518 Q548 494 602 518 L616 590 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.5"/>'
                f'<path d="M502 518 L518 468 Q548 452 578 468 L592 518 Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="4.2"/>'
                f'<circle cx="548" cy="452" r="9.5" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3"/>'
                f'<circle cx="550" cy="554" r="11" fill="{gem_col}" stroke="{_INK}" stroke-width="2.8"/>'
                f'<circle cx="548" cy="551" r="3.2" fill="{_IVORY_HI}" stroke="none"/>'
                f'<path d="M452 618 Q548 592 634 616" fill="none" stroke="{_GOLD_FIL}" stroke-width="3.4" stroke-dasharray="2 10" stroke-linecap="round"/>'
            )
        else:  # arjuna_kirita
            svg = bsh + (
                f'<path d="M438 632 Q548 602 646 630 L640 598 Q548 570 444 600 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.8"/>'
                f'<path d="M450 624 Q548 596 636 622" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.8" stroke-dasharray="2 9" stroke-linecap="round"/>'
                f'<path d="M478 594 Q514 552 552 522 Q588 552 616 594 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.5"/>'
                f'<path d="M524 554 Q552 496 580 554 Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="4"/>'
                f'<polygon points="552,566 568,592 552,618 536,592" fill="{gem_col}" stroke="{_INK}" stroke-width="3"/>'
                f'<circle cx="550" cy="588" r="3.5" fill="{_IVORY_HI}" stroke="none"/>'
                f'<circle cx="490" cy="606" r="7" fill="{accent_col}" stroke="{_INK}" stroke-width="2.4"/>'
                f'<circle cx="606" cy="606" r="7" fill="{accent_col}" stroke="{_INK}" stroke-width="2.4"/>'
            )
        F.add("headwear", _mirror_for(F, svg))
    elif v == "side":
        hm, _ = _side_metrics(F)
        cx_h = (hm["occ_x"] + hm["fore_x"]) * 0.5
        gx, ty = hm["glab_x"], hm["top_y"]
        bsh = _brow_cast_shadow_svg(F, y_off=(5.0 if style == "bhima_patta" else 1.0))
        if style == "karna_surya":
            svg = bsh + (
                f'<path d="M{cx_h - 82:.0f} {ty + 28:.0f} Q{cx_h + 12:.0f} {ty + 2:.0f} {gx + 2:.0f} {ty + 30:.0f} '
                f'L{gx - 6:.0f} {ty - 2:.0f} Q{cx_h + 10:.0f} {ty - 24:.0f} {cx_h - 72:.0f} {ty + 2:.0f} Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.6"/>'
                f'<path d="M{cx_h - 70:.0f} {ty + 22:.0f} Q{cx_h + 12:.0f} {ty - 2:.0f} {gx - 6:.0f} {ty + 22:.0f}" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.8" stroke-dasharray="2 9" stroke-linecap="round"/>'
                f'<path d="M{cx_h - 56:.0f} {ty - 2:.0f} L{cx_h - 34:.0f} {ty - 94:.0f} Q{cx_h + 10:.0f} {ty - 118:.0f} {cx_h + 56:.0f} {ty - 92:.0f} '
                f'L{cx_h + 74:.0f} {ty - 2:.0f} Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.6"/>'
                f'<path d="M{cx_h - 30:.0f} {ty - 94:.0f} Q{cx_h + 12:.0f} {ty - 150:.0f} {cx_h + 52:.0f} {ty - 92:.0f} Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="4.2"/>'
                f'<circle cx="{cx_h + 12:.0f}" cy="{ty - 152:.0f}" r="9.5" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3"/>'
                f'<circle cx="{cx_h + 26:.0f}" cy="{ty - 46:.0f}" r="20" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="3.2"/>'
                f'<circle cx="{cx_h + 26:.0f}" cy="{ty - 46:.0f}" r="11" fill="{_VERMILION}" stroke="{_INK}" stroke-width="2.4"/>'
                f'<circle cx="{cx_h + 24:.0f}" cy="{ty - 49:.0f}" r="3.8" fill="{_IVORY_HI}" stroke="none"/>'
                f'<circle cx="{gx - 18:.0f}" cy="{ty + 12:.0f}" r="7" fill="{accent_col}" stroke="{_INK}" stroke-width="2.4"/>'
            )
        elif style == "bhima_patta":
            svg = bsh + (
                f'<path d="M{cx_h - 84:.0f} {ty + 36:.0f} Q{cx_h + 12:.0f} {ty + 10:.0f} {gx + 4:.0f} {ty + 38:.0f} '
                f'L{gx - 2:.0f} {ty + 6:.0f} Q{cx_h + 12:.0f} {ty - 18:.0f} {cx_h - 76:.0f} {ty + 10:.0f} Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.8"/>'
                f'<path d="M{cx_h - 72:.0f} {ty + 28:.0f} Q{cx_h + 12:.0f} {ty + 6:.0f} {gx - 4:.0f} {ty + 30:.0f}" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.6" stroke-dasharray="2 9" stroke-linecap="round"/>'
                f'<path d="M{cx_h + 8:.0f} {ty - 2:.0f} Q{cx_h + 44:.0f} {ty - 52:.0f} {gx - 8:.0f} {ty + 6:.0f} Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="4"/>'
                f'<polygon points="{gx - 12:.0f},{ty - 6:.0f} {gx + 2:.0f},{ty + 18:.0f} {gx - 12:.0f},{ty + 42:.0f} {gx - 26:.0f},{ty + 18:.0f}" fill="{accent_col}" stroke="{_INK}" stroke-width="3"/>'
                f'<circle cx="{cx_h - 24:.0f}" cy="{ty + 18:.0f}" r="8" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="2.4"/>'
            )
        elif style == "yudhishthira_mukuta":
            svg = bsh + (
                f'<path d="M{cx_h - 80:.0f} {ty + 28:.0f} Q{cx_h + 12:.0f} {ty + 2:.0f} {gx + 2:.0f} {ty + 30:.0f} '
                f'L{gx - 6:.0f} {ty - 2:.0f} Q{cx_h + 10:.0f} {ty - 24:.0f} {cx_h - 70:.0f} {ty + 2:.0f} Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.6"/>'
                f'<path d="M{cx_h - 68:.0f} {ty + 22:.0f} Q{cx_h + 10:.0f} {ty - 2:.0f} {gx - 6:.0f} {ty + 22:.0f}" fill="none" stroke="{_GOLD_FIL}" stroke-width="3.0" stroke-dasharray="2 9" stroke-linecap="round"/>'
                f'<path d="M{cx_h - 52:.0f} {ty - 2:.0f} L{cx_h - 36:.0f} {ty - 76:.0f} Q{cx_h + 10:.0f} {ty - 98:.0f} {cx_h + 56:.0f} {ty - 74:.0f} '
                f'L{cx_h + 72:.0f} {ty - 2:.0f} Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.4"/>'
                f'<path d="M{cx_h - 28:.0f} {ty - 76:.0f} Q{cx_h + 10:.0f} {ty - 130:.0f} {cx_h + 48:.0f} {ty - 74:.0f} Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="4"/>'
                f'<circle cx="{cx_h + 10:.0f}" cy="{ty - 132:.0f}" r="9" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="2.8"/>'
                f'<circle cx="{cx_h + 24:.0f}" cy="{ty - 36:.0f}" r="10" fill="{gem_col}" stroke="{_INK}" stroke-width="2.6"/>'
                f'<circle cx="{cx_h + 22:.0f}" cy="{ty - 38:.0f}" r="3.0" fill="{_IVORY_HI}" stroke="none"/>'
            )
        else:  # arjuna_kirita
            svg = bsh + (
                f'<path d="M{cx_h - 84:.0f} {ty + 34:.0f} Q{cx_h + 12:.0f} {ty + 6:.0f} {gx + 4:.0f} {ty + 36:.0f} '
                f'L{gx - 4:.0f} {ty + 2:.0f} Q{cx_h + 12:.0f} {ty - 22:.0f} {cx_h - 74:.0f} {ty + 6:.0f} Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.6"/>'
                f'<path d="M{cx_h - 72:.0f} {ty + 26:.0f} Q{cx_h + 12:.0f} {ty + 2:.0f} {gx - 4:.0f} {ty + 28:.0f}" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.6" stroke-dasharray="2 9" stroke-linecap="round"/>'
                f'<path d="M{cx_h - 54:.0f} {ty + 2:.0f} L{cx_h - 32:.0f} {ty - 74:.0f} Q{cx_h + 16:.0f} {ty - 102:.0f} {cx_h + 62:.0f} {ty - 66:.0f} L{gx - 8:.0f} {ty + 4:.0f} Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.4"/>'
                f'<path d="M{cx_h - 22:.0f} {ty - 72:.0f} Q{cx_h + 16:.0f} {ty - 134:.0f} {cx_h + 52:.0f} {ty - 66:.0f} Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="4"/>'
                f'<circle cx="{cx_h + 16:.0f}" cy="{ty - 134:.0f}" r="8.5" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="2.8"/>'
                f'<polygon points="{gx - 14:.0f},{ty - 10:.0f} {gx:.0f},{ty + 16:.0f} {gx - 14:.0f},{ty + 40:.0f} {gx - 28:.0f},{ty + 16:.0f}" fill="{gem_col}" stroke="{_INK}" stroke-width="2.8"/>'
                f'<circle cx="{gx - 16:.0f}" cy="{ty + 12:.0f}" r="3.2" fill="{_IVORY_HI}" stroke="none"/>'
                f'<circle cx="{cx_h - 26:.0f}" cy="{ty + 14:.0f}" r="7.5" fill="{accent_col}" stroke="{_INK}" stroke-width="2.4"/>'
            )
        F.add("headwear", _mirror_for(F, svg))
    else:
        if style == "karna_surya":
            svg = (
                f'<path d="M430 624 Q540 592 650 624 L642 592 Q540 562 438 592 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.8"/>'
                f'<path d="M466 588 L488 492 Q540 466 592 492 L614 588 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.8"/>'
                f'<path d="M492 492 Q540 436 588 492 Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="4.4"/>'
                f'<circle cx="540" cy="540" r="24" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="3.4"/>'
                f'<circle cx="540" cy="540" r="13" fill="{_VERMILION}" stroke="{_INK}" stroke-width="2.6"/>'
                f'<circle cx="540" cy="438" r="10" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3"/>'
            )
        elif style == "bhima_patta":
            svg = (
                f'<path d="M426 636 Q540 604 654 636 L648 602 Q540 574 432 602 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="5"/>'
                f'<path d="M506 592 Q540 536 574 592 Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="4.2"/>'
                f'<polygon points="540,562 558,592 540,622 522,592" fill="{accent_col}" stroke="{_INK}" stroke-width="3.2"/>'
            )
        elif style == "yudhishthira_mukuta":
            svg = (
                f'<path d="M432 626 Q540 594 648 626 L640 592 Q540 564 440 592 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.8"/>'
                f'<path d="M468 590 L486 516 Q540 492 594 516 L612 590 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.5"/>'
                f'<path d="M496 516 L512 466 Q540 450 568 466 L584 516 Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="4.2"/>'
                f'<circle cx="540" cy="450" r="9.5" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3"/>'
                f'<circle cx="540" cy="552" r="11" fill="{gem_col}" stroke="{_INK}" stroke-width="2.8"/>'
            )
        else:
            svg = (
                f'<path d="M430 632 Q540 600 650 632 L644 598 Q540 568 436 598 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.8"/>'
                f'<path d="M472 594 Q508 550 540 518 Q572 550 608 594 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.5"/>'
                f'<path d="M512 552 Q540 494 568 552 Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="4"/>'
                f'<polygon points="540,564 556,592 540,618 524,592" fill="{gem_col}" stroke="{_INK}" stroke-width="3"/>'
            )
        F.add("headwear", svg)


def _warrior_vambraces_svg(F, *, gd=_GOLD_MID, bronze="#9e6528", gem_col=_EMERALD):
    """v80.0.0: Dynamic arm-aligned gilded forearm vambraces (prakoshtha-kavacha) across front, 3/4, and side."""
    v = _norm_view(getattr(F, "view", "front"))
    arms = getattr(F, "arms", None) or []
    if not arms:
        return
    fd = 1 if getattr(F, "facing", 1) >= 0 else -1
    sw = getattr(F, "sw", 148.0)
    bg_v, fg_v = [], []
    for arm in arms:
        try:
            if v == "side":
                bm = F._body_metrics_side()
                is_far = (arm.sd == fd) or arm.back
                sx = 540.0 + (fd * (14.0 + 14.0 * bm["db"]) if is_far else -fd * (14.0 + 12.0 * bm["db"]))
                sy = 982.0 + arm.dy
                u_ang = (arm.sd * arm.upper) * fd
                raw_f = (arm.sd * arm.fore) * fd
                if (arm.sd * fd) < 0 and arm.fore > arm.upper:
                    f_ang = min(u_ang - 6.0, raw_f)
                else:
                    f_ang = max(u_ang + 6.0, raw_f)
                ex = sx + fd * arm.ul * math.sin(math.radians(u_ang))
                ey = sy + arm.ul * math.cos(math.radians(u_ang))
                wx = ex + fd * arm.fl * math.sin(math.radians(f_ang))
                wy = ey + arm.fl * math.cos(math.radians(f_ang))
            elif v == "three_quarter":
                is_far = (arm.sd == fd) or arm.back
                sw_a = (sw * (0.72 if is_far else 0.94)) - 6.0
                S_pt, E_pt, W_pt = arm.joints(sw_a)
                ex, ey, wx, wy = E_pt[0], E_pt[1], W_pt[0], W_pt[1]
            else:
                is_far = bool(arm.back)
                S_pt, E_pt, W_pt = arm.joints(sw - 6.0)
                ex, ey, wx, wy = E_pt[0], E_pt[1], W_pt[0], W_pt[1]

            fx, fy = wx - ex, wy - ey
            fl = math.hypot(fx, fy) or 1.0
            ux, uy = fx / fl, fy / fl
            nx, ny = -uy, ux
            # Vambrace sleeve spans t=0.22 to t=0.80 along forearm
            p0x, p0y = ex + fx * 0.22, ey + fy * 0.22
            p1x, p1y = ex + fx * 0.80, ey + fy * 0.80
            w0 = 20.5 if not is_far else 17.5
            w1 = 16.5 if not is_far else 14.0
            c1x, c1y = p0x - nx * w0, p0y - ny * w0
            c2x, c2y = p0x + nx * w0, p0y + ny * w0
            c3x, c3y = p1x + nx * w1, p1y + ny * w1
            c4x, c4y = p1x - nx * w1, p1y - ny * w1
            mx, my = (p0x + p1x) * 0.5, (p0y + p1y) * 0.5
            seg = (
                f'<polygon points="{c1x:.1f},{c1y:.1f} {c2x:.1f},{c2y:.1f} {c3x:.1f},{c3y:.1f} {c4x:.1f},{c4y:.1f}" '
                f'fill="{bronze}" stroke="{_INK}" stroke-width="3.6" stroke-linejoin="round"/>'
                f'<line x1="{p0x:.1f}" y1="{p0y:.1f}" x2="{p1x:.1f}" y2="{p1y:.1f}" '
                f'stroke="{gd}" stroke-width="6.5" stroke-linecap="round"/>'
                f'<line x1="{p0x + ux * 6:.1f}" y1="{p0y + uy * 6:.1f}" x2="{p1x - ux * 6:.1f}" y2="{p1y - uy * 6:.1f}" '
                f'stroke="{_GOLD_FIL}" stroke-width="2.2" stroke-linecap="round"/>'
                f'<line x1="{c1x:.1f}" y1="{c1y:.1f}" x2="{c2x:.1f}" y2="{c2y:.1f}" stroke="{gd}" stroke-width="4.2" stroke-linecap="round"/>'
                f'<line x1="{c4x:.1f}" y1="{c4y:.1f}" x2="{c3x:.1f}" y2="{c3y:.1f}" stroke="{gd}" stroke-width="4.2" stroke-linecap="round"/>'
                f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="4.6" fill="{gem_col}" stroke="{_INK}" stroke-width="1.6"/>'
                f'<circle cx="{mx - 1.2:.1f}" cy="{my - 1.2:.1f}" r="1.4" fill="{_IVORY_HI}" stroke="none"/>'
            )
            if is_far:
                bg_v.append(seg)
            else:
                fg_v.append(seg)
        except Exception:
            continue
    if bg_v:
        F.add("arms_back", "".join(bg_v))
    if fg_v:
        F.add("arms", "".join(fg_v))


def _solar_rays_svg(cx, cy, r_in, r_long, r_short, n=12, rx_scale=1.0):
    """Radiating embossed solar-disc rays for Karna's Surya Divya Kavacha."""
    parts = []
    for i in range(n):
        a = i * (2.0 * math.pi / n)
        r2 = r_long if (i % 2 == 0) else r_short
        x1 = cx + r_in * math.cos(a) * rx_scale
        y1 = cy + r_in * math.sin(a)
        x2 = cx + r2 * math.cos(a) * rx_scale
        y2 = cy + r2 * math.sin(a)
        sw = 3.4 if (i % 2 == 0) else 2.4
        parts.append(
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{_INK}" stroke-width="{sw + 2.4:.1f}" stroke-linecap="round" opacity="0.72"/>'
            f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
            f'stroke="{_GOLD_FIL if i % 2 == 0 else _GOLD_HI}" stroke-width="{sw:.1f}" stroke-linecap="round"/>'
        )
    return "".join(parts)


def _karna_kavacha_and_kundala(F):
    """v80.0.0: Karna's radiant golden Surya Divya Kavacha (embossed solar-disc chestplate with radiating sun-rays,
    layered bronze-gold shoulder pauldrons, collar gorget & scalloped waist-lames) & matching solar Surya-Kundalas across front, 3/4, and side."""
    v = _norm_view(getattr(F, "view", "front"))
    bronze = "#9e6528"
    bronze_d = "#7c4b1c"
    if v == "three_quarter":
        ex, ey = _earlobe_anchor_side_tq(F)
        F.add("head_fx", _mirror_for(F, _surya_kundala_svg(ex, ey, scale=1.02)))
        rays_tq = _solar_rays_svg(556, 1034, 24, 52, 40, n=12, rx_scale=0.96)
        F.add("torso_fx", _mirror_for(F,
            # Main Surya Divya Kavacha cuirass with bronze-gold depth & upper golden dome sheen
            f'<path d="M444 956 Q554 932 642 958 L628 1228 Q548 1254 464 1228 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="5.8"/>'
            f'<path d="M454 966 Q554 944 632 968 L624 1096 Q552 1122 468 1096 Z" fill="{_GOLD_HI}" opacity="0.72" stroke="none"/>'
            f'<path d="M466 1126 Q550 1146 626 1124 L622 1224 Q548 1246 468 1224 Z" fill="{bronze}" opacity="0.34" stroke="none"/>'
            # Collar gorget (kantha-kavacha) with filigree rivets
            f'<path d="M480 950 Q552 982 612 952" fill="none" stroke="{_INK}" stroke-width="11.5" stroke-linecap="round"/>'
            f'<path d="M480 950 Q552 982 612 952" fill="none" stroke="{bronze}" stroke-width="7.2" stroke-linecap="round"/>'
            f'<path d="M484 952 Q552 982 608 954" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.6" stroke-dasharray="2 9" stroke-linecap="round"/>'
            # Sculpted pectoral armor ridges & riveted abdominal lamellae
            f'<path d="M464 1086 Q512 1114 554 1086 Q594 1114 626 1084" fill="none" stroke="{_INK}" stroke-width="4.4"/>'
            f'<path d="M468 1138 Q550 1158 624 1136 M470 1182 Q550 1200 622 1180" fill="none" stroke="{bronze_d}" stroke-width="4.4"/>'
            f'<path d="M474 1132 Q550 1150 618 1130 M476 1176 Q550 1192 616 1174" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.2" opacity="0.80"/>'
            f'<path d="M482 1158 Q550 1174 612 1156" fill="none" stroke="{_GOLD_HI}" stroke-width="3.2" stroke-dasharray="1 18" stroke-linecap="round"/>'
            # Layered 2-tier bronze-gold shoulder pauldrons with solar boss studs
            f'<path d="M416 962 Q454 928 498 956 L480 1026 Q440 1038 408 1012 Z" fill="{bronze}" stroke="{_INK}" stroke-width="4.8"/>'
            f'<path d="M424 962 Q456 938 490 958 L478 998 Q444 1008 416 992 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3.8"/>'
            f'<path d="M428 968 Q456 952 484 966" fill="none" stroke="{_GOLD_FIL}" stroke-width="3.0" stroke-linecap="round"/>'
            f'<circle cx="452" cy="980" r="7.5" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="2.2"/>'
            f'<circle cx="452" cy="980" r="3.4" fill="{_VERMILION}" stroke="none"/>'
            f'<path d="M602 956 Q636 934 668 960 L672 1014 Q642 1030 610 1018 Z" fill="{bronze_d}" stroke="{_INK}" stroke-width="4.6"/>'
            f'<path d="M608 958 Q636 942 662 962 L664 992 Q638 1002 614 994 Z" fill="{_GOLD_DEEP}" stroke="{_INK}" stroke-width="3.4"/>'
            # Central embossed Surya solar-disc with 12 radiating sun-rays
            f'{rays_tq}'
            f'<circle cx="556" cy="1034" r="32" fill="{bronze}" stroke="{_INK}" stroke-width="4.2"/>'
            f'<circle cx="556" cy="1034" r="27" fill="{_GOLD_HI}" stroke="{_GOLD_DEEP}" stroke-width="2.6"/>'
            f'<circle cx="556" cy="1034" r="17" fill="{_VERMILION}" stroke="{_INK}" stroke-width="2.8"/>'
            f'<circle cx="556" cy="1034" r="8.2" fill="{_GOLD_HI}" stroke="none"/>'
            f'<circle cx="552" cy="1029" r="3.4" fill="{_IVORY_HI}" stroke="none"/>'))
    elif v == "side":
        hm, bm = _side_metrics(F)
        bx_sh, bx_lum, cx, wx = bm["bx_sh"], bm["bx_lum"], bm["chest_x"], bm["waist_x"]
        ex, ey = _earlobe_anchor_side_tq(F)
        F.add("head_fx", _mirror_for(F, _surya_kundala_svg(ex, ey, scale=1.0)))
        rays_s = _solar_rays_svg(cx - 4, 1036, 18, 42, 32, n=12, rx_scale=0.62)
        F.add("torso_fx", _mirror_for(F,
            f'<path d="M{bx_sh + 6:.0f} 956 Q{(bx_sh + cx) * 0.52:.0f} 934 {cx + 4:.0f} 964 '
            f'Q{cx + 14:.0f} 1054 {wx + 10:.0f} 1228 L{bx_lum - 4:.0f} 1228 Q{bx_sh - 6:.0f} 1094 {bx_sh + 6:.0f} 956 Z" '
            f'fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="5.6"/>'
            f'<path d="M{bx_sh + 22:.0f} 964 Q{cx - 4:.0f} 958 {cx + 2:.0f} 1086 L{bx_sh + 22:.0f} 1098 Z" fill="{_GOLD_HI}" opacity="0.68" stroke="none"/>'
            f'<path d="M{bx_sh + 14:.0f} 954 Q{(bx_sh + cx) * 0.55:.0f} 976 {cx + 2:.0f} 966" fill="none" stroke="{bronze}" stroke-width="7.2"/>'
            f'<path d="M{bx_sh + 16:.0f} 956 Q{(bx_sh + cx) * 0.55:.0f} 976 {cx:.0f} 966" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.4" stroke-dasharray="2 8"/>'
            f'<path d="M{bx_sh + 6:.0f} 1096 Q{(bx_sh + cx) * 0.54:.0f} 1118 {cx + 4:.0f} 1094" fill="none" stroke="{_INK}" stroke-width="4.2"/>'
            f'<path d="M{bx_lum + 2:.0f} 1144 Q{(bx_lum + wx) * 0.54:.0f} 1160 {wx + 8:.0f} 1142 '
            f'M{bx_lum:.0f} 1188 Q{(bx_lum + wx) * 0.54:.0f} 1202 {wx + 6:.0f} 1186" fill="none" stroke="{bronze_d}" stroke-width="4.2"/>'
            f'<path d="M{bx_lum + 6:.0f} 1138 Q{(bx_lum + wx) * 0.54:.0f} 1152 {wx + 4:.0f} 1136" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.2" opacity="0.78"/>'
            # Embossed solar medallion with radiating sun-rays on chest front
            f'{rays_s}'
            f'<ellipse cx="{cx - 4:.0f}" cy="1036" rx="17" ry="27" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="3.8"/>'
            f'<ellipse cx="{cx - 2:.0f}" cy="1036" rx="9.5" ry="15.5" fill="{_VERMILION}" stroke="{_INK}" stroke-width="2.4"/>'
            f'<circle cx="{cx - 1:.0f}" cy="1032" r="3.2" fill="{_IVORY_HI}" stroke="none"/>'))
        # Layered 2-tier bronze-gold profile shoulder pauldron placed cleanly on arms layer
        F.add("arms", _mirror_for(F,
            f'<path d="M{bx_sh + 2:.0f} 956 Q{bx_sh + 44:.0f} 928 {bx_sh + 86:.0f} 964 L{bx_sh + 76:.0f} 1030 Q{bx_sh + 36:.0f} 1044 {bx_sh - 6:.0f} 1018 Z" '
            f'fill="{bronze}" stroke="{_INK}" stroke-width="4.8"/>'
            f'<path d="M{bx_sh + 8:.0f} 956 Q{bx_sh + 44:.0f} 936 {bx_sh + 78:.0f} 964 L{bx_sh + 70:.0f} 1002 Q{bx_sh + 38:.0f} 1012 {bx_sh + 2:.0f} 996 Z" '
            f'fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3.6"/>'
            f'<path d="M{bx_sh + 12:.0f} 1006 Q{bx_sh + 40:.0f} 1016 {bx_sh + 68:.0f} 1008" fill="none" stroke="{_GOLD_FIL}" stroke-width="3.0"/>'
            f'<circle cx="{bx_sh + 42:.0f}" cy="980" r="7.2" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="2.2"/>'
            f'<circle cx="{bx_sh + 42:.0f}" cy="980" r="3.2" fill="{_VERMILION}" stroke="none"/>'))
    else:
        F.add("ears", "".join(
            _surya_kundala_svg(ex, 788, scale=0.96)
            for ex in (414, 666)
        ))
        rays_f = _solar_rays_svg(540, 1034, 25, 56, 43, n=12, rx_scale=1.0)
        F.add("torso_fx",
            f'<path d="M426 956 Q540 930 654 956 L636 1228 Q540 1254 444 1228 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="5.8"/>'
            f'<path d="M438 966 Q540 944 642 966 L630 1096 Q540 1122 450 1096 Z" fill="{_GOLD_HI}" opacity="0.72" stroke="none"/>'
            f'<path d="M450 1126 Q540 1146 630 1126 L626 1224 Q540 1246 454 1224 Z" fill="{bronze}" opacity="0.34" stroke="none"/>'
            # Collar gorget with filigree
            f'<path d="M472 948 Q540 982 608 948" fill="none" stroke="{_INK}" stroke-width="11.5" stroke-linecap="round"/>'
            f'<path d="M472 948 Q540 982 608 948" fill="none" stroke="{bronze}" stroke-width="7.2" stroke-linecap="round"/>'
            f'<path d="M476 950 Q540 982 604 950" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.6" stroke-dasharray="2 9" stroke-linecap="round"/>'
            # Pectoral ridges & riveted abdominal lamellae
            f'<path d="M448 1086 Q496 1114 540 1086 Q584 1114 632 1086" fill="none" stroke="{_INK}" stroke-width="4.4"/>'
            f'<path d="M454 1138 Q540 1158 626 1138 M456 1182 Q540 1200 624 1182" fill="none" stroke="{bronze_d}" stroke-width="4.4"/>'
            f'<path d="M460 1132 Q540 1150 620 1132 M462 1176 Q540 1192 618 1176" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.2" opacity="0.80"/>'
            f'<path d="M470 1158 Q540 1174 610 1158" fill="none" stroke="{_GOLD_HI}" stroke-width="3.2" stroke-dasharray="1 18" stroke-linecap="round"/>'
            # Central embossed solar-disc with 12 radiating sun-rays
            f'{rays_f}'
            f'<circle cx="540" cy="1034" r="34" fill="{bronze}" stroke="{_INK}" stroke-width="4.2"/>'
            f'<circle cx="540" cy="1034" r="28" fill="{_GOLD_HI}" stroke="{_GOLD_DEEP}" stroke-width="2.6"/>'
            f'<circle cx="540" cy="1034" r="18" fill="{_VERMILION}" stroke="{_INK}" stroke-width="2.8"/>'
            f'<circle cx="540" cy="1034" r="8.5" fill="{_GOLD_HI}" stroke="none"/>'
            f'<circle cx="536" cy="1029" r="3.5" fill="{_IVORY_HI}" stroke="none"/>')
        # Layered 2-tier bronze-gold shoulder pauldrons placed cleanly on arms layer
        F.add("arms",
            f'<path d="M390 962 Q430 928 476 956 L458 1026 Q416 1038 384 1012 Z" fill="{bronze}" stroke="{_INK}" stroke-width="4.8"/>'
            f'<path d="M398 962 Q432 938 468 958 L456 998 Q420 1008 392 992 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3.8"/>'
            f'<path d="M402 968 Q432 952 462 966" fill="none" stroke="{_GOLD_FIL}" stroke-width="3.0" stroke-linecap="round"/>'
            f'<circle cx="430" cy="980" r="7.5" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="2.2"/>'
            f'<circle cx="430" cy="980" r="3.4" fill="{_VERMILION}" stroke="none"/>'
            f'<path d="M690 962 Q650 928 604 956 L622 1026 Q664 1038 696 1012 Z" fill="{bronze}" stroke="{_INK}" stroke-width="4.8"/>'
            f'<path d="M682 962 Q648 938 612 958 L624 998 Q660 1008 688 992 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3.8"/>'
            f'<path d="M678 968 Q648 952 618 966" fill="none" stroke="{_GOLD_FIL}" stroke-width="3.0" stroke-linecap="round"/>'
            f'<circle cx="650" cy="980" r="7.5" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="2.2"/>'
            f'<circle cx="650" cy="980" r="3.4" fill="{_VERMILION}" stroke="none"/>')


def _arjuna_varman_armour(F):
    """v80.0.0: Arjuna's gilded Mahabharata Varman lamellar chest-guard, channavira criss-cross warrior straps
    with central emerald jewel medallion, shoulder caps, and forearm vambraces across front, 3/4, and side."""
    v = _norm_view(getattr(F, "view", "front"))
    bronze = "#9e6528"
    indigo_pl = "#244266"
    _warrior_vambraces_svg(F, gd=_GOLD_MID, bronze=bronze, gem_col=_EMERALD)

    def _lamellar_row(x1, x2, y, n=6, h=22.0):
        w = (x2 - x1) / n
        pts = []
        for i in range(n):
            lx = x1 + i * w
            mx = lx + w * 0.5
            rx = lx + w
            pts.append(
                f'<path d="M{lx:.1f} {y:.1f} L{rx:.1f} {y:.1f} L{rx - 1.5:.1f} {y + h * 0.72:.1f} '
                f'Q{mx:.1f} {y + h:.1f} {lx + 1.5:.1f} {y + h * 0.72:.1f} Z" '
                f'fill="{_GOLD_MID if i % 2 == 0 else bronze}" stroke="{_INK}" stroke-width="2.4"/>'
                f'<circle cx="{mx:.1f}" cy="{y + h * 0.36:.1f}" r="1.9" fill="{_GOLD_FIL}" stroke="none"/>'
            )
        return "".join(pts)

    if v == "three_quarter":
        F.add("torso_fx", _mirror_for(F,
            # Gilded Varman lamellar chest-guard cuirass backing
            f'<path d="M454 964 Q550 944 632 966 L622 1218 Q548 1240 468 1218 Z" fill="{indigo_pl}" stroke="{_INK}" stroke-width="5.2" opacity="0.92"/>'
            f'<path d="M460 968 Q550 950 626 970 L620 1034 Q550 1054 466 1034 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.2"/>'
            f'<path d="M466 976 Q550 960 620 978" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.6" stroke-linecap="round"/>'
            # 3 overlapping gilded lamellar scale rows across torso
            + _lamellar_row(468, 622, 1038, n=6, h=30.0)
            + _lamellar_row(470, 620, 1094, n=6, h=30.0)
            + _lamellar_row(472, 618, 1150, n=6, h=28.0)
            # Articulated gilded shoulder guards
            + f'<path d="M424 960 Q456 936 492 958 L478 1006 Q444 1014 418 996 Z" fill="{bronze}" stroke="{_INK}" stroke-width="4.4"/>'
            f'<path d="M430 964 Q456 948 484 964" fill="none" stroke="{_GOLD_HI}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<path d="M604 958 Q634 940 660 962 L662 1002 Q636 1012 610 1004 Z" fill="{bronze}" stroke="{_INK}" stroke-width="4.2"/>'
            # Channavira criss-cross gilded warrior straps + central emerald jewel medallion
            f'<path d="M464 954 L496 948 Q558 1084 624 1222 L594 1228 Q528 1090 464 954 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.4"/>'
            f'<path d="M618 954 L588 948 Q536 1084 470 1222 L500 1228 Q562 1090 618 954 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.4"/>'
            f'<path d="M476 958 Q542 1088 608 1222 M604 958 Q544 1088 486 1222" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.4" stroke-dasharray="3 7"/>'
            f'<circle cx="548" cy="1076" r="24" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3.8"/>'
            f'<circle cx="548" cy="1076" r="18" fill="{_GOLD_HI}" stroke="{_GOLD_DEEP}" stroke-width="2.2"/>'
            f'<polygon points="548,1060 561,1076 548,1092 535,1076" fill="{_EMERALD}" stroke="{_INK}" stroke-width="2.4"/>'
            f'<circle cx="545" cy="1072" r="3.0" fill="{_IVORY_HI}" stroke="none"/>'))
    elif v == "side":
        _, bm = _side_metrics(F)
        bx_sh, bx_lum, cx, wx = bm["bx_sh"], bm["bx_lum"], bm["chest_x"], bm["waist_x"]
        F.add("torso_fx", _mirror_for(F,
            f'<path d="M{bx_sh + 10:.0f} 962 Q{(bx_sh + cx) * 0.52:.0f} 944 {cx + 2:.0f} 968 '
            f'Q{cx + 10:.0f} 1054 {wx + 8:.0f} 1220 L{bx_lum - 2:.0f} 1220 Q{bx_sh - 2:.0f} 1092 {bx_sh + 10:.0f} 962 Z" '
            f'fill="{indigo_pl}" stroke="{_INK}" stroke-width="5.0" opacity="0.92"/>'
            f'<path d="M{bx_sh + 12:.0f} 966 Q{(bx_sh + cx) * 0.52:.0f} 950 {cx + 2:.0f} 970 L{cx + 4:.0f} 1034 Q{(bx_sh + cx) * 0.52:.0f} 1046 {bx_sh + 6:.0f} 1034 Z" '
            f'fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.0"/>'
            + _lamellar_row(bx_sh + 6, cx + 6, 1038, n=4, h=28.0)
            + _lamellar_row(bx_lum + 2, wx + 8, 1094, n=4, h=28.0)
            + _lamellar_row(bx_lum + 2, wx + 6, 1150, n=4, h=26.0)
            # Channavira crossed straps & chest jewel medallion in profile
            + f'<path d="M{bx_sh + 18:.0f} 958 L{bx_sh + 44:.0f} 960 Q{cx - 8:.0f} 1086 {wx + 8:.0f} 1220 L{wx - 18:.0f} 1222 Q{bx_sh + 18:.0f} 1090 {bx_sh + 18:.0f} 958 Z" '
            f'fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.0"/>'
            f'<path d="M{cx - 10:.0f} 964 L{cx + 6:.0f} 970 Q{bx_sh + 44:.0f} 1090 {bx_lum + 14:.0f} 1220 L{bx_lum - 4:.0f} 1218 Q{bx_sh + 24:.0f} 1090 {cx - 10:.0f} 964 Z" '
            f'fill="{_GOLD_DEEP}" stroke="{_INK}" stroke-width="3.8"/>'
            f'<ellipse cx="{cx - 4:.0f}" cy="1076" rx="14" ry="20" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="3.4"/>'
            f'<ellipse cx="{cx - 2:.0f}" cy="1076" rx="7.5" ry="12" fill="{_EMERALD}" stroke="{_INK}" stroke-width="2.0"/>'
            f'<circle cx="{cx - 2:.0f}" cy="1072" r="2.6" fill="{_IVORY_HI}" stroke="none"/>'))
        F.add("arms", _mirror_for(F,
            f'<path d="M{bx_sh + 6:.0f} 956 Q{bx_sh + 42:.0f} 934 {bx_sh + 78:.0f} 964 L{bx_sh + 68:.0f} 1012 Q{bx_sh + 36:.0f} 1022 {bx_sh:.0f} 1004 Z" '
            f'fill="{bronze}" stroke="{_INK}" stroke-width="4.4"/>'
            f'<path d="M{bx_sh + 14:.0f} 966 Q{bx_sh + 42:.0f} 952 {bx_sh + 68:.0f} 968" fill="none" stroke="{_GOLD_HI}" stroke-width="3.0"/>'))
    else:
        F.add("torso_fx",
            f'<path d="M438 962 Q540 942 642 962 L630 1218 Q540 1242 450 1218 Z" fill="{indigo_pl}" stroke="{_INK}" stroke-width="5.2" opacity="0.92"/>'
            f'<path d="M446 966 Q540 948 634 966 L626 1034 Q540 1054 454 1034 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.2"/>'
            f'<path d="M454 976 Q540 960 626 976" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.6" stroke-linecap="round"/>'
            + _lamellar_row(454, 626, 1038, n=7, h=30.0)
            + _lamellar_row(456, 624, 1094, n=7, h=30.0)
            + _lamellar_row(458, 622, 1150, n=7, h=28.0)
            # Channavira X-straps + central emerald jewel medallion
            + f'<path d="M448 954 L482 948 Q548 1084 624 1222 L592 1228 Q522 1090 448 954 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.4"/>'
            f'<path d="M632 954 L598 948 Q532 1084 456 1222 L488 1228 Q558 1090 632 954 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.4"/>'
            f'<path d="M462 958 Q534 1088 608 1222 M618 958 Q546 1088 472 1222" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.4" stroke-dasharray="3 7"/>'
            f'<circle cx="540" cy="1076" r="25" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3.8"/>'
            f'<circle cx="540" cy="1076" r="19" fill="{_GOLD_HI}" stroke="{_GOLD_DEEP}" stroke-width="2.2"/>'
            f'<polygon points="540,1059 554,1076 540,1093 526,1076" fill="{_EMERALD}" stroke="{_INK}" stroke-width="2.4"/>'
            f'<circle cx="537" cy="1072" r="3.2" fill="{_IVORY_HI}" stroke="none"/>')
        F.add("arms",
            f'<path d="M398 960 Q432 936 470 958 L456 1006 Q420 1014 392 996 Z" fill="{bronze}" stroke="{_INK}" stroke-width="4.4"/>'
            f'<path d="M404 964 Q432 948 462 964" fill="none" stroke="{_GOLD_HI}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<path d="M682 960 Q648 936 610 958 L624 1006 Q660 1014 688 996 Z" fill="{bronze}" stroke="{_INK}" stroke-width="4.4"/>'
            f'<path d="M676 964 Q648 948 618 964" fill="none" stroke="{_GOLD_HI}" stroke-width="3.2" stroke-linecap="round"/>')


def _lion_pauldron_emblem(cx, cy, sc=1.0):
    """Stylized embossed golden lion (simha) emblem for Bhima's bronze-gold pauldrons."""
    s = float(sc)
    mane = "".join(
        f'<line x1="{10 * math.cos(a):.1f}" y1="{10 * math.sin(a):.1f}" '
        f'x2="{16.5 * math.cos(a):.1f}" y2="{16.5 * math.sin(a):.1f}" '
        f'stroke="{_GOLD_FIL}" stroke-width="2.2" stroke-linecap="round"/>'
        for a in (i * math.pi / 4.0 for i in range(8))
    )
    return (
        f'<g transform="translate({cx:.1f} {cy:.1f}) scale({s:.2f})">'
        f'<circle cx="0" cy="0" r="16.5" fill="{_GOLD_DEEP}" stroke="{_INK}" stroke-width="2.4"/>'
        f'{mane}'
        f'<circle cx="0" cy="0" r="10.5" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="2.0"/>'
        f'<circle cx="-3.6" cy="-2.2" r="1.7" fill="{_INK}" stroke="none"/>'
        f'<circle cx="3.6" cy="-2.2" r="1.7" fill="{_INK}" stroke="none"/>'
        f'<polygon points="-3,1.5 3,1.5 0,5.2" fill="{_CRIMSON}" stroke="none"/>'
        f'<path d="M-4 6.8 Q0 9.4 4 6.8" fill="none" stroke="{_INK}" stroke-width="1.6" stroke-linecap="round"/>'
        f'</g>'
    )


def _bhima_charma_armour(F):
    """v80.0.0: Bhima's broad bronze-gold Charma warrior chest-straps, lion-embossed pauldrons,
    and heavy studded kamarbandh war-belt across front, 3/4, and side."""
    v = _norm_view(getattr(F, "view", "front"))
    charma = "#8a5220"
    bronze = "#a46a2a"
    if v == "three_quarter":
        F.add("torso_fx", _mirror_for(F,
            # Broad riveted bronze-gold Charma crossed warrior chest-straps
            f'<path d="M446 952 L500 946 Q568 1084 638 1224 L588 1234 Q518 1094 446 952 Z" fill="{charma}" stroke="{_INK}" stroke-width="5.2"/>'
            f'<path d="M630 952 L582 946 Q526 1084 462 1224 L510 1234 Q572 1094 630 952 Z" fill="{charma}" stroke="{_INK}" stroke-width="5.2"/>'
            f'<path d="M456 956 Q524 1092 598 1228 M492 952 Q560 1088 630 1222" fill="none" stroke="{_GOLD_MID}" stroke-width="5.5"/>'
            f'<path d="M620 956 Q558 1092 496 1228 M588 952 Q530 1088 470 1222" fill="none" stroke="{_GOLD_MID}" stroke-width="5.5"/>'
            f'<path d="M474 960 Q542 1092 612 1222" fill="none" stroke="{_GOLD_HI}" stroke-width="4.4" stroke-dasharray="1 24" stroke-linecap="round"/>'
            # Central heavy bronze-gold lion/war clasp
            f'<circle cx="550" cy="1084" r="27" fill="{bronze}" stroke="{_INK}" stroke-width="4.2"/>'
            f'<circle cx="550" cy="1084" r="19" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="2.6"/>'
            f'<circle cx="550" cy="1084" r="9" fill="{_CRIMSON}" stroke="{_INK}" stroke-width="2.2"/>'
            f'<circle cx="547" cy="1081" r="3.0" fill="{_IVORY_HI}" stroke="none"/>'
            # Lion-embossed bronze-gold pauldrons with crimson fringe
            f'<path d="M404 960 Q448 922 498 956 L482 1034 Q436 1046 396 1018 Z" fill="{bronze}" stroke="{_INK}" stroke-width="5.2"/>'
            f'<path d="M402 1014 Q440 1038 480 1028" fill="none" stroke="{_CRIMSON}" stroke-width="7.0"/>'
            f'<path d="M406 1006 Q442 1028 478 1020" fill="none" stroke="{_GOLD_MID}" stroke-width="4.5"/>'
            + _lion_pauldron_emblem(448, 984, sc=1.02)
            + f'<path d="M604 956 Q642 928 680 960 L684 1022 Q648 1038 612 1024 Z" fill="{charma}" stroke="{_INK}" stroke-width="4.8"/>'
            + _lion_pauldron_emblem(646, 986, sc=0.82)))
    elif v == "side":
        _, bm = _side_metrics(F)
        bx_sh, bx_lum, cx, wx = bm["bx_sh"], bm["bx_lum"], bm["chest_x"], bm["waist_x"]
        F.add("torso_fx", _mirror_for(F,
            # Profile Charma crossed straps
            f'<path d="M{bx_sh + 14:.0f} 956 L{bx_sh + 58:.0f} 960 Q{cx - 2:.0f} 1090 {wx + 12:.0f} 1226 L{wx - 30:.0f} 1230 Q{bx_sh + 24:.0f} 1096 {bx_sh + 14:.0f} 956 Z" '
            f'fill="{charma}" stroke="{_INK}" stroke-width="5.0"/>'
            f'<path d="M{bx_sh + 24:.0f} 962 Q{cx - 12:.0f} 1092 {wx - 18:.0f} 1226 M{bx_sh + 52:.0f} 964 Q{cx + 2:.0f} 1092 {wx + 4:.0f} 1224" '
            f'fill="none" stroke="{_GOLD_MID}" stroke-width="5.2"/>'
            f'<path d="M{bx_sh + 38:.0f} 966 Q{cx - 4:.0f} 1092 {wx - 6:.0f} 1224" fill="none" stroke="{_GOLD_HI}" stroke-width="4.0" stroke-dasharray="1 24" stroke-linecap="round"/>'
))
        F.add("arms", _mirror_for(F,
            f'<path d="M{bx_sh - 4:.0f} 956 Q{bx_sh + 42:.0f} 922 {bx_sh + 90:.0f} 962 L{bx_sh + 80:.0f} 1036 Q{bx_sh + 36:.0f} 1050 {bx_sh - 10:.0f} 1022 Z" '
            f'fill="{bronze}" stroke="{_INK}" stroke-width="5.0"/>'
            f'<path d="M{bx_sh - 4:.0f} 1020 Q{bx_sh + 38:.0f} 1040 {bx_sh + 78:.0f} 1028" fill="none" stroke="{_CRIMSON}" stroke-width="6.8"/>'
            f'<path d="M{bx_sh:.0f} 1012 Q{bx_sh + 38:.0f} 1030 {bx_sh + 76:.0f} 1020" fill="none" stroke="{_GOLD_MID}" stroke-width="4.2"/>'
            + _lion_pauldron_emblem(bx_sh + 42, 986, sc=1.02)))
    else:
        F.add("torso_fx",
            f'<path d="M428 952 L486 946 Q558 1084 636 1224 L582 1234 Q508 1094 428 952 Z" fill="{charma}" stroke="{_INK}" stroke-width="5.2"/>'
            f'<path d="M652 952 L594 946 Q522 1084 444 1224 L498 1234 Q572 1094 652 952 Z" fill="{charma}" stroke="{_INK}" stroke-width="5.2"/>'
            f'<path d="M438 956 Q514 1092 592 1228 M478 952 Q552 1088 628 1222" fill="none" stroke="{_GOLD_MID}" stroke-width="5.5"/>'
            f'<path d="M642 956 Q566 1092 488 1228 M602 952 Q528 1088 452 1222" fill="none" stroke="{_GOLD_MID}" stroke-width="5.5"/>'
            f'<path d="M458 960 Q534 1092 610 1222 M622 960 Q546 1092 470 1222" fill="none" stroke="{_GOLD_HI}" stroke-width="4.4" stroke-dasharray="1 24" stroke-linecap="round"/>'
            f'<circle cx="540" cy="1084" r="28" fill="{bronze}" stroke="{_INK}" stroke-width="4.2"/>'
            f'<circle cx="540" cy="1084" r="20" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="2.6"/>'
            f'<circle cx="540" cy="1084" r="9.5" fill="{_CRIMSON}" stroke="{_INK}" stroke-width="2.2"/>'
            f'<circle cx="537" cy="1081" r="3.2" fill="{_IVORY_HI}" stroke="none"/>'
)
        F.add("arms",
            f'<path d="M376 960 Q422 922 476 956 L458 1034 Q410 1046 370 1018 Z" fill="{bronze}" stroke="{_INK}" stroke-width="5.2"/>'
            f'<path d="M374 1014 Q414 1038 456 1028" fill="none" stroke="{_CRIMSON}" stroke-width="7.0"/>'
            f'<path d="M378 1006 Q416 1028 454 1020" fill="none" stroke="{_GOLD_MID}" stroke-width="4.5"/>'
            + _lion_pauldron_emblem(422, 984, sc=1.04)
            + f'<path d="M704 960 Q658 922 604 956 L622 1034 Q670 1046 710 1018 Z" fill="{bronze}" stroke="{_INK}" stroke-width="5.2"/>'
            f'<path d="M706 1014 Q666 1038 624 1028" fill="none" stroke="{_CRIMSON}" stroke-width="7.0"/>'
            f'<path d="M702 1006 Q664 1028 626 1020" fill="none" stroke="{_GOLD_MID}" stroke-width="4.5"/>'
            + _lion_pauldron_emblem(658, 984, sc=1.04))


def _yudhishthira_angarkha_and_uttariya(F):
    """v80.0.0: Yudhishthira's royal ivory-gold angarkha tunic & sovereign crimson-gold uttariya
    with korvai temple-border zari trim across front, 3/4, and side."""
    v = _norm_view(getattr(F, "view", "front"))
    ivory_silk = "#f2e8d2"
    ivory_sh = "#dfd0b0"
    utt_col = "#9c282e"
    utt_d = "#741c22"
    if v == "three_quarter":
        F.add("torso_fx", _mirror_for(F,
            # Tailored ivory-gold royal angarkha tunic with diagonal overlapping lapel
            f'<path d="M446 958 Q550 936 636 960 L626 1236 Q548 1258 464 1236 Z" fill="{ivory_silk}" stroke="{_INK}" stroke-width="5.2"/>'
            f'<path d="M562 962 L632 966 L622 1232 L548 1244 Z" fill="{ivory_sh}" opacity="0.45" stroke="none"/>'
            # Angarkha mandarin collar & overlapping diagonal chest lapel with gold zari piping
            f'<path d="M484 952 Q550 982 606 952" fill="none" stroke="{_INK}" stroke-width="10.0"/>'
            f'<path d="M484 952 Q550 982 606 952" fill="none" stroke="{_GOLD_MID}" stroke-width="6.2"/>'
            f'<path d="M510 968 Q568 1044 610 1138 L616 1230" fill="none" stroke="{_INK}" stroke-width="8.4"/>'
            f'<path d="M510 968 Q568 1044 610 1138 L616 1230" fill="none" stroke="{_GOLD_MID}" stroke-width="5.0"/>'
            f'<path d="M512 970 Q568 1044 608 1138" fill="none" stroke="{_GOLD_FIL}" stroke-width="1.9" stroke-dasharray="2 7"/>'
            # Angarkha side tie-tassels at right rib
            f'<circle cx="606" cy="1116" r="5.0" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="1.8"/>'
            f'<path d="M606 1121 L612 1146 M606 1121 L598 1144" stroke="{utt_col}" stroke-width="3.0" stroke-linecap="round"/>'
            # Angarkha short silk sleeves with gold zari cuff bands
            f'<path d="M424 960 Q456 944 480 966 L466 1036 Q436 1044 414 1026 Z" fill="{ivory_silk}" stroke="{_INK}" stroke-width="4.8"/>'
            f'<path d="M416 1020 Q442 1032 466 1024" fill="none" stroke="{_GOLD_MID}" stroke-width="7.2"/>'
            f'<path d="M606 960 Q632 948 654 968 L660 1026 Q638 1036 614 1026 Z" fill="{ivory_sh}" stroke="{_INK}" stroke-width="4.6"/>'
            f'<path d="M616 1020 Q638 1030 658 1020" fill="none" stroke="{_GOLD_MID}" stroke-width="6.4"/>'
            + _zari_buti_svg([(518, 1046), (558, 1084), (506, 1142), (556, 1172)], fill=_GOLD_MID, r=3.8)
            # Sovereign crimson-gold uttariya draped over left shoulder with temple-border zari trim
            + f'<path d="M440 962 L496 952 Q524 1094 536 1244 L468 1244 Q452 1104 440 962 Z" fill="{utt_col}" stroke="{_INK}" stroke-width="5.0"/>'
            + _temple_border_svg(492, 960, 530, 1236, spire_h=9.0, step=16.0, fill=_GOLD_MID, stroke=_INK, stroke_w=1.5, up=False)
            + f'<path d="M446 968 Q458 1104 474 1238" fill="none" stroke="{_GOLD_MID}" stroke-width="6.8"/>'
            f'<path d="M450 970 Q462 1104 478 1236" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.0" stroke-dasharray="3 7"/>'))
    elif v == "side":
        _, bm = _side_metrics(F)
        bx_sh, bx_lum, cx, wx, nk_b = bm["bx_sh"], bm["bx_lum"], bm["chest_x"], bm["waist_x"], bm["nk_b"]
        F.add("torso_fx", _mirror_for(F,
            f'<path d="M{bx_sh + 6:.0f} 958 Q{(bx_sh + cx) * 0.52:.0f} 938 {cx + 4:.0f} 966 '
            f'Q{cx + 12:.0f} 1056 {wx + 10:.0f} 1234 L{bx_lum - 4:.0f} 1234 Q{bx_sh - 4:.0f} 1096 {bx_sh + 6:.0f} 958 Z" '
            f'fill="{ivory_silk}" stroke="{_INK}" stroke-width="5.0"/>'
            f'<path d="M{nk_b + 8:.0f} 952 Q{cx - 10:.0f} 978 {cx + 2:.0f} 966" fill="none" stroke="{_GOLD_MID}" stroke-width="6.2"/>'
            f'<path d="M{cx - 4:.0f} 972 Q{cx + 4:.0f} 1096 {wx + 4:.0f} 1230" fill="none" stroke="{_GOLD_MID}" stroke-width="5.0"/>'
            # Profile sleeve with gold zari cuff
            f'<path d="M{bx_sh + 10:.0f} 958 Q{bx_sh + 44:.0f} 944 {bx_sh + 74:.0f} 968 L{bx_sh + 66:.0f} 1034 Q{bx_sh + 36:.0f} 1044 {bx_sh + 6:.0f} 1026 Z" '
            f'fill="{ivory_silk}" stroke="{_INK}" stroke-width="4.6"/>'
            f'<path d="M{bx_sh + 8:.0f} 1022 Q{bx_sh + 38:.0f} 1034 {bx_sh + 66:.0f} 1024" fill="none" stroke="{_GOLD_MID}" stroke-width="6.8"/>'
            + _zari_buti_svg([((bx_sh + cx) * 0.56, 1066), ((bx_lum + wx) * 0.56, 1152)], fill=_GOLD_MID, r=3.5)
            # Sovereign crimson-gold uttariya with temple-border zari trim
            + f'<path d="M{bx_sh + 10:.0f} 962 Q{bx_sh + 48:.0f} 948 {bx_sh + 66:.0f} 974 L{bx_lum + 38:.0f} 1296 L{bx_lum - 14:.0f} 1290 Z" '
            f'fill="{utt_col}" stroke="{_INK}" stroke-width="5.0"/>'
            + _temple_border_svg(bx_sh + 58, 978, bx_lum + 32, 1288, spire_h=8.5, step=16.0, fill=_GOLD_MID, stroke=_INK, stroke_w=1.4, up=False)
            + f'<path d="M{bx_sh + 16:.0f} 970 L{bx_lum - 6:.0f} 1284" fill="none" stroke="{_GOLD_MID}" stroke-width="6.2"/>'))
    else:
        F.add("torso_fx",
            f'<path d="M432 958 Q540 936 648 958 L634 1236 Q540 1258 446 1236 Z" fill="{ivory_silk}" stroke="{_INK}" stroke-width="5.2"/>'
            f'<path d="M548 962 L642 964 L630 1232 L540 1244 Z" fill="{ivory_sh}" opacity="0.38" stroke="none"/>'
            f'<path d="M474 950 Q540 984 606 950" fill="none" stroke="{_INK}" stroke-width="10.0"/>'
            f'<path d="M474 950 Q540 984 606 950" fill="none" stroke="{_GOLD_MID}" stroke-width="6.2"/>'
            f'<path d="M500 966 Q564 1044 612 1138 L618 1230" fill="none" stroke="{_INK}" stroke-width="8.4"/>'
            f'<path d="M500 966 Q564 1044 612 1138 L618 1230" fill="none" stroke="{_GOLD_MID}" stroke-width="5.0"/>'
            f'<path d="M502 968 Q564 1044 610 1138" fill="none" stroke="{_GOLD_FIL}" stroke-width="1.9" stroke-dasharray="2 7"/>'
            f'<circle cx="608" cy="1116" r="5.2" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="1.8"/>'
            f'<path d="M608 1121 L614 1146 M608 1121 L600 1144" stroke="{utt_col}" stroke-width="3.0" stroke-linecap="round"/>'
            # Twin ivory-gold sleeves
            f'<path d="M400 962 Q432 944 456 968 L442 1036 Q414 1044 390 1024 Z" fill="{ivory_silk}" stroke="{_INK}" stroke-width="4.8"/>'
            f'<path d="M392 1020 Q418 1032 442 1024" fill="none" stroke="{_GOLD_MID}" stroke-width="7.0"/>'
            f'<path d="M680 962 Q648 944 624 968 L638 1036 Q666 1044 690 1024 Z" fill="{ivory_silk}" stroke="{_INK}" stroke-width="4.8"/>'
            f'<path d="M638 1024 Q662 1032 688 1020" fill="none" stroke="{_GOLD_MID}" stroke-width="7.0"/>'
            + _zari_buti_svg([(510, 1048), (558, 1084), (496, 1146), (556, 1174)], fill=_GOLD_MID, r=3.8)
            # Sovereign crimson-gold uttariya draped over left shoulder with temple-border zari trim
            + f'<path d="M424 962 L482 952 Q512 1094 524 1244 L454 1244 Q438 1104 424 962 Z" fill="{utt_col}" stroke="{_INK}" stroke-width="5.0"/>'
            + _temple_border_svg(478, 960, 518, 1236, spire_h=9.0, step=16.0, fill=_GOLD_MID, stroke=_INK, stroke_w=1.5, up=False)
            + f'<path d="M430 968 Q444 1104 460 1238" fill="none" stroke="{_GOLD_MID}" stroke-width="6.8"/>'
            f'<path d="M434 970 Q448 1104 464 1236" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.0" stroke-dasharray="3 7"/>')


def _warrior_regalia_and_drape(
    F, *, dhoti_col, uttariya_col, zari_col=_GOLD_MID, gem_col=_EMERALD,
    has_sash=False, sash_col=_CRIMSON, has_quiver=False, tilak_col=_VERMILION,
    add_kundala=True, dhoti_style="standard", belt_style="standard",
):
    """v80.0.0: Sculpted eyes & catchlights, single earlobe-anchored Makara-Kundala, perspective-wrapped tilak,
    3-strand curved yajnopavita, billowing uttariya scarf, authentic kachcha/battle/royal dhoti pleats with temple-border zari,
    ornate kamarbandh / heavy war-belt, dynamic arm-aligned keyura armlets & triple kankana bangles, and seated nupura anklets."""
    v = _norm_view(getattr(F, "view", "front"))
    dhoti_d = _mix_hex(dhoti_col, "#221628", 0.32)
    dhoti_hi = _mix_hex(dhoti_col, _IVORY, 0.22)
    utt_d = _mix_hex(uttariya_col, "#2a1618", 0.25)
    bronze = "#9e6528"

    _cast_eyes_side_tq(F, winged=False, iris_col=_AMBER_IRIS)
    _cast_arm_regalia_bands(F, gd=zari_col, gem_col=gem_col, style="gold", heroine=False)
    _cast_nupura_anklets(F, gd=zari_col, gem_col=gem_col)

    if v in ("three_quarter", "side") and add_kundala:
        ex, ey = _earlobe_anchor_side_tq(F)
        F.add("head_fx", _mirror_for(F, _makara_kundala_svg(ex, ey, gd=zari_col, gem_col=gem_col, scale=(1.0 if v == "three_quarter" else 0.96))))

    def _belt_and_dhoti_svg(view_mode, bm=None):
        if view_mode == "three_quarter":
            parts = []
            # Lower dhoti kachcha / battle-layered / royal-temple pleats
            if dhoti_style in ("kachcha", "battle_layered"):
                # Diagonal warrior kachcha hip tuck & dynamic side wrap
                parts.append(
                    f'<path d="M460 1244 Q552 1304 632 1248 L620 1360 Q548 1396 472 1356 Z" fill="{dhoti_hi}" opacity="0.46" stroke="{_INK}" stroke-width="3.2"/>'
                    f'<path d="M466 1344 Q548 1384 620 1346" fill="none" stroke="{zari_col}" stroke-width="6.5"/>'
                    f'<path d="M468 1337 Q548 1376 618 1339" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.0" stroke-dasharray="3 6"/>'
                )
            parts.append(
                f'<path d="M514 1252 L498 1632 Q548 1656 596 1630 L582 1252 Z" fill="{dhoti_col}" stroke="{_INK}" stroke-width="4.6"/>'
                f'<path d="M528 1256 L518 1634 M548 1258 L548 1638 M568 1254 L574 1632" fill="none" stroke="{dhoti_d}" stroke-width="3.6" opacity="0.74"/>'
                f'<path d="M538 1258 L534 1632 M558 1256 L562 1630" fill="none" stroke="{dhoti_hi}" stroke-width="2.2" opacity="0.52"/>'
                + _temple_border_svg(500, 1612, 594, 1610, spire_h=12.0, step=13.0, fill=zari_col, stroke=_INK, stroke_w=1.6, up=True)
                + f'<path d="M500 1620 Q548 1642 594 1618" fill="none" stroke="{zari_col}" stroke-width="7.8"/>'
                f'<path d="M502 1612 Q548 1634 592 1611" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.0" stroke-dasharray="3 6"/>'
            )
            # Kamarbandh / Heavy war-belt
            if belt_style == "bhima_war":
                parts.append(
                    f'<path d="M452 1228 Q550 1258 638 1226 L634 1264 Q550 1292 456 1264 Z" fill="{bronze}" stroke="{_INK}" stroke-width="4.6"/>'
                    f'<path d="M458 1244 Q550 1272 632 1242" fill="none" stroke="{_GOLD_MID}" stroke-width="8.5"/>'
                    f'<path d="M466 1244 Q550 1270 626 1242" fill="none" stroke="{_GOLD_FIL}" stroke-width="3.6" stroke-dasharray="1 18" stroke-linecap="round"/>'
                    # Hanging bronze-gold war tassets
                    f'<path d="M472 1268 L510 1276 L502 1326 Q486 1336 470 1322 Z" fill="{bronze}" stroke="{_INK}" stroke-width="3.2"/>'
                    f'<path d="M590 1274 L626 1266 L622 1318 Q606 1328 592 1320 Z" fill="{bronze}" stroke="{_INK}" stroke-width="3.2"/>'
                    f'<rect x="530" y="1232" width="40" height="36" rx="8" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3.6"/>'
                    f'<circle cx="550" cy="1250" r="9.5" fill="{_CRIMSON}" stroke="{_INK}" stroke-width="2.2"/>'
                    f'<circle cx="548" cy="1247" r="2.8" fill="{_IVORY_HI}" stroke="none"/>'
                )
            else:
                parts.append(
                    f'<path d="M454 1232 Q550 1260 636 1230" fill="none" stroke="{_INK}" stroke-width="19"/>'
                    f'<path d="M454 1232 Q550 1260 636 1230" fill="none" stroke="{bronze if belt_style != "standard" else _GOLD_DEEP}" stroke-width="12.5"/>'
                    f'<path d="M458 1232 Q550 1258 632 1230" fill="none" stroke="{zari_col}" stroke-width="8.0"/>'
                    f'<path d="M466 1242 Q508 1272 550 1254 Q592 1272 626 1240" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.8" stroke-dasharray="3 6" stroke-linecap="round"/>'
                    f'<circle cx="552" cy="1248" r="14" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3.6"/>'
                    f'<circle cx="552" cy="1248" r="6.5" fill="{gem_col}" stroke="none"/>'
                    f'<circle cx="550" cy="1246" r="2.2" fill="{_IVORY_HI}" stroke="none"/>'
                )
            return "".join(parts)
        elif view_mode == "side":
            bx_lum, wx = bm["bx_lum"], bm["waist_x"]
            parts = []
            if dhoti_style in ("kachcha", "battle_layered"):
                parts.append(
                    f'<path d="M{bx_lum - 4:.0f} 1244 Q{(bx_lum + wx) * 0.52:.0f} 1288 {wx + 12:.0f} 1246 L{wx + 8:.0f} 1354 Q{(bx_lum + wx) * 0.52:.0f} 1378 {bx_lum - 2:.0f} 1348 Z" '
                    f'fill="{dhoti_hi}" opacity="0.44" stroke="{_INK}" stroke-width="3.0"/>'
                    f'<path d="M{bx_lum - 2:.0f} 1340 Q{(bx_lum + wx) * 0.52:.0f} 1368 {wx + 8:.0f} 1344" fill="none" stroke="{zari_col}" stroke-width="6.0"/>'
                )
            parts.append(
                f'<path d="M{wx - 24:.0f} 1246 L{wx - 36:.0f} 1624 Q{wx - 6:.0f} 1644 {wx + 26:.0f} 1622 L{wx + 12:.0f} 1246 Z" fill="{dhoti_col}" stroke="{_INK}" stroke-width="4.4"/>'
                f'<path d="M{wx - 12:.0f} 1252 L{wx - 18:.0f} 1626 M{wx + 2:.0f} 1252 L{wx + 6:.0f} 1624" fill="none" stroke="{dhoti_d}" stroke-width="3.4" opacity="0.72"/>'
                + _temple_border_svg(wx - 34, 1606, wx + 24, 1606, spire_h=10.5, step=12.0, fill=zari_col, stroke=_INK, stroke_w=1.5, up=True)
                + f'<path d="M{wx - 34:.0f} 1614 Q{wx - 6:.0f} 1632 {wx + 24:.0f} 1614" fill="none" stroke="{zari_col}" stroke-width="7.2"/>'
                f'<path d="M{wx - 32:.0f} 1606 Q{wx - 6:.0f} 1624 {wx + 22:.0f} 1606" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.0" stroke-dasharray="3 6"/>'
            )
            if belt_style == "bhima_war":
                parts.append(
                    f'<path d="M{bx_lum - 8:.0f} 1228 Q{(bx_lum + wx) * 0.52:.0f} 1250 {wx + 14:.0f} 1228 L{wx + 12:.0f} 1262 Q{(bx_lum + wx) * 0.52:.0f} 1282 {bx_lum - 6:.0f} 1260 Z" '
                    f'fill="{bronze}" stroke="{_INK}" stroke-width="4.4"/>'
                    f'<path d="M{bx_lum - 4:.0f} 1244 Q{(bx_lum + wx) * 0.52:.0f} 1264 {wx + 10:.0f} 1244" fill="none" stroke="{_GOLD_MID}" stroke-width="7.8"/>'
                    f'<path d="M{bx_lum + 8:.0f} 1266 L{bx_lum + 42:.0f} 1272 L{bx_lum + 38:.0f} 1322 Q{bx_lum + 22:.0f} 1332 {bx_lum + 8:.0f} 1318 Z" fill="{bronze}" stroke="{_INK}" stroke-width="3.0"/>'
                    f'<circle cx="{wx + 4:.0f}" cy="1244" r="12" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3.4"/>'
                    f'<circle cx="{wx + 4:.0f}" cy="1244" r="5.6" fill="{_CRIMSON}" stroke="none"/>'
                )
            else:
                parts.append(
                    f'<path d="M{bx_lum - 8:.0f} 1232 Q{(bx_lum + wx) * 0.52:.0f} 1252 {wx + 14:.0f} 1232" fill="none" stroke="{_INK}" stroke-width="17.5"/>'
                    f'<path d="M{bx_lum - 8:.0f} 1232 Q{(bx_lum + wx) * 0.52:.0f} 1252 {wx + 14:.0f} 1232" fill="none" stroke="{bronze if belt_style != "standard" else _GOLD_DEEP}" stroke-width="11.5"/>'
                    f'<path d="M{bx_lum - 6:.0f} 1232 Q{(bx_lum + wx) * 0.52:.0f} 1250 {wx + 12:.0f} 1232" fill="none" stroke="{zari_col}" stroke-width="7.8"/>'
                    f'<path d="M{bx_lum:.0f} 1242 Q{(bx_lum + wx) * 0.52:.0f} 1266 {wx + 8:.0f} 1240" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.6" stroke-dasharray="3 6" stroke-linecap="round"/>'
                    f'<circle cx="{wx + 4:.0f}" cy="1238" r="12" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3.4"/>'
                    f'<circle cx="{wx + 4:.0f}" cy="1238" r="5.4" fill="{gem_col}" stroke="none"/>'
                    f'<circle cx="{wx + 2:.0f}" cy="1236" r="2.0" fill="{_IVORY_HI}" stroke="none"/>'
                )
            return "".join(parts)
        else:
            parts = []
            if dhoti_style in ("kachcha", "battle_layered"):
                parts.append(
                    f'<path d="M442 1244 Q540 1308 638 1244 L626 1358 Q540 1398 454 1358 Z" fill="{dhoti_hi}" opacity="0.46" stroke="{_INK}" stroke-width="3.2"/>'
                    f'<path d="M454 1346 Q540 1386 626 1346" fill="none" stroke="{zari_col}" stroke-width="6.5"/>'
                    f'<path d="M456 1339 Q540 1378 624 1339" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.0" stroke-dasharray="3 6"/>'
                )
            parts.append(
                f'<path d="M502 1252 L488 1632 Q540 1656 592 1632 L578 1252 Z" fill="{dhoti_col}" stroke="{_INK}" stroke-width="4.6"/>'
                f'<path d="M518 1256 L512 1634 M540 1258 L540 1638 M562 1256 L568 1634" fill="none" stroke="{dhoti_d}" stroke-width="3.6" opacity="0.74"/>'
                f'<path d="M529 1258 L526 1632 M551 1258 L554 1632" fill="none" stroke="{dhoti_hi}" stroke-width="2.2" opacity="0.52"/>'
                + _temple_border_svg(490, 1612, 590, 1612, spire_h=12.0, step=13.0, fill=zari_col, stroke=_INK, stroke_w=1.6, up=True)
                + f'<path d="M490 1620 Q540 1642 590 1620" fill="none" stroke="{zari_col}" stroke-width="7.8"/>'
                f'<path d="M492 1612 Q540 1634 588 1612" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.0" stroke-dasharray="3 6"/>'
            )
            if belt_style == "bhima_war":
                parts.append(
                    f'<path d="M434 1228 Q540 1258 646 1228 L642 1264 Q540 1292 438 1264 Z" fill="{bronze}" stroke="{_INK}" stroke-width="4.6"/>'
                    f'<path d="M440 1244 Q540 1272 640 1244" fill="none" stroke="{_GOLD_MID}" stroke-width="8.5"/>'
                    f'<path d="M448 1244 Q540 1270 632 1244" fill="none" stroke="{_GOLD_FIL}" stroke-width="3.6" stroke-dasharray="1 18" stroke-linecap="round"/>'
                    f'<path d="M454 1268 L494 1276 L486 1326 Q470 1336 452 1322 Z" fill="{bronze}" stroke="{_INK}" stroke-width="3.2"/>'
                    f'<path d="M586 1276 L626 1268 L628 1322 Q610 1336 594 1326 Z" fill="{bronze}" stroke="{_INK}" stroke-width="3.2"/>'
                    f'<rect x="520" y="1232" width="40" height="36" rx="8" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3.6"/>'
                    f'<circle cx="540" cy="1250" r="9.5" fill="{_CRIMSON}" stroke="{_INK}" stroke-width="2.2"/>'
                    f'<circle cx="538" cy="1247" r="2.8" fill="{_IVORY_HI}" stroke="none"/>'
                )
            else:
                parts.append(
                    f'<path d="M436 1232 Q540 1260 644 1232" fill="none" stroke="{_INK}" stroke-width="19"/>'
                    f'<path d="M436 1232 Q540 1260 644 1232" fill="none" stroke="{bronze if belt_style != "standard" else _GOLD_DEEP}" stroke-width="12.5"/>'
                    f'<path d="M440 1232 Q540 1258 640 1232" fill="none" stroke="{zari_col}" stroke-width="8.0"/>'
                    f'<path d="M448 1242 Q494 1272 540 1254 Q586 1272 632 1242" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.8" stroke-dasharray="3 6" stroke-linecap="round"/>'
                    f'<circle cx="540" cy="1248" r="14" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3.6"/>'
                    f'<circle cx="540" cy="1248" r="6.5" fill="{gem_col}" stroke="none"/>'
                    f'<circle cx="538" cy="1246" r="2.2" fill="{_IVORY_HI}" stroke="none"/>'
                )
            return "".join(parts)

    if v == "three_quarter":
        _hw = ch.FACES.get(getattr(F, "face", "oval"), ch.FACES["oval"])[0]
        tx = 540.0 + _hw * 0.27
        back_parts = [
            f'<path d="M412 968 Q354 1128 372 1388 L430 1378 Q416 1152 456 986 Z" fill="{uttariya_col}" stroke="{_INK}" stroke-width="6"/>',
            f'<path d="M418 980 Q368 1134 384 1378" fill="none" stroke="{zari_col}" stroke-width="7.5"/>',
            f'<path d="M642 968 Q696 1126 678 1372 L626 1364 Q636 1152 608 986 Z" fill="{utt_d}" stroke="{_INK}" stroke-width="5.6"/>',
            f'<path d="M636 980 Q682 1132 666 1364" fill="none" stroke="{zari_col}" stroke-width="7"/>',
        ]
        if has_quiver:
            back_parts.insert(0,
                f'<g>'
                f'<path d="M414 878 L466 862 L494 1094 L444 1106 Z" fill="{_GOLD_DEEP}" stroke="{_INK}" stroke-width="4.8"/>'
                f'<path d="M420 886 L460 874" stroke="{_GOLD_HI}" stroke-width="6"/>'
                f'<line x1="428" y1="872" x2="414" y2="812" stroke="#8a5a32" stroke-width="4.2"/>'
                f'<polygon points="414,812 402,832 422,828" fill="{_IVORY}" stroke="{_INK}" stroke-width="2"/>'
                f'<line x1="444" y1="868" x2="438" y2="804" stroke="#8a5a32" stroke-width="4.2"/>'
                f'<polygon points="438,804 426,824 448,824" fill="{_VERMILION}" stroke="{_INK}" stroke-width="2"/>'
                f'<line x1="458" y1="864" x2="462" y2="808" stroke="#8a5a32" stroke-width="4.2"/>'
                f'<polygon points="462,808 450,828 470,828" fill="{_IVORY}" stroke="{_INK}" stroke-width="2"/>'
                f'</g>')
        F.add("back", _mirror_for(F, "".join(back_parts)))
        F.add("face", _mirror_for(F,
            f'<path d="M{tx:.1f} 654 Q{tx - 8.5:.1f} 680 {tx:.1f} 706 Q{tx + 7.5:.1f} 680 {tx:.1f} 654 Z" fill="{_IVORY}" stroke="{_INK}" stroke-width="2.2"/>'
            f'<path d="M{tx:.1f} 660 Q{tx - 5.2:.1f} 681 {tx:.1f} 700 Q{tx + 4.8:.1f} 681 {tx:.1f} 660 Z" fill="{tilak_col}" stroke="none"/>'
            f'<circle cx="{tx:.1f}" cy="686" r="2.6" fill="{_GOLD_HI}" stroke="none"/>'))
        _yaj_tq_w = (
            _yajnopavita_3strand_svg(614, 958, 536, 1084, 458, 1224, w_ink=13.5)
            if getattr(F, "facing", 1) < 0 else
            _yajnopavita_3strand_svg(466, 958, 544, 1084, 622, 1224, w_ink=13.5)
        )
        tfx = [_yaj_tq_w]
        if has_sash:
            tfx.append(
                f'<path d="M452 954 L506 948 Q568 1088 634 1224 L584 1236 Q518 1102 452 954 Z" fill="{sash_col}" stroke="{_INK}" stroke-width="5.2"/>'
                f'<path d="M462 958 Q526 1094 594 1230" fill="none" stroke="{zari_col}" stroke-width="6.5"/>'
                f'<path d="M498 954 Q560 1088 626 1222" fill="none" stroke="{zari_col}" stroke-width="6.5"/>'
            )
        F.add("torso_fx", _mirror_for(F, "".join(tfx)))
        F.add("lower2", _mirror_for(F, _belt_and_dhoti_svg("three_quarter")))
    elif v == "side":
        hm, bm = _side_metrics(F)
        gx = hm["glab_x"]
        bx_sh, bx_lum, cx, wx, nk_b = bm["bx_sh"], bm["bx_lum"], bm["chest_x"], bm["waist_x"], bm["nk_b"]
        back_parts = [
            f'<path d="M{bx_sh - 4:.0f} 964 Q{bx_sh - 86:.0f} 1140 {bx_sh - 56:.0f} 1408 L{bx_sh + 6:.0f} 1396 Q{bx_sh - 8:.0f} 1156 {bx_sh + 32:.0f} 984 Z" '
            f'fill="{uttariya_col}" stroke="{_INK}" stroke-width="5.8"/>',
            f'<path d="M{bx_sh - 2:.0f} 978 Q{bx_sh - 68:.0f} 1144 {bx_sh - 40:.0f} 1398" fill="none" stroke="{zari_col}" stroke-width="7.8"/>',
        ]
        if has_quiver:
            back_parts.insert(0,
                f'<g>'
                f'<path d="M{bx_sh - 78:.0f} 884 L{bx_sh - 24:.0f} 868 L{bx_sh + 8:.0f} 1104 L{bx_sh - 44:.0f} 1118 Z" fill="{_GOLD_DEEP}" stroke="{_INK}" stroke-width="4.8"/>'
                f'<path d="M{bx_sh - 72:.0f} 894 L{bx_sh - 28:.0f} 880" stroke="{_GOLD_HI}" stroke-width="6.5"/>'
                f'<line x1="{bx_sh - 66:.0f}" y1="878" x2="{bx_sh - 94:.0f}" y2="804" stroke="#8a5a32" stroke-width="4.4"/>'
                f'<polygon points="{bx_sh - 94:.0f},804 {bx_sh - 108:.0f},828 {bx_sh - 80:.0f},822" fill="{_IVORY}" stroke="{_INK}" stroke-width="2.2"/>'
                f'<line x1="{bx_sh - 48:.0f}" y1="874" x2="{bx_sh - 68:.0f}" y2="796" stroke="#8a5a32" stroke-width="4.4"/>'
                f'<polygon points="{bx_sh - 68:.0f},796 {bx_sh - 82:.0f},820 {bx_sh - 56:.0f},818" fill="{_VERMILION}" stroke="{_INK}" stroke-width="2.2"/>'
                f'<line x1="{bx_sh - 32:.0f}" y1="870" x2="{bx_sh - 42:.0f}" y2="804" stroke="#8a5a32" stroke-width="4.4"/>'
                f'<polygon points="{bx_sh - 42:.0f},804 {bx_sh - 56:.0f},826 {bx_sh - 32:.0f},826" fill="{_IVORY}" stroke="{_INK}" stroke-width="2.2"/>'
                f'</g>')
        F.add("back", _mirror_for(F, "".join(back_parts)))
        F.add("face", _mirror_for(F,
            f'<path d="M{gx - 2:.1f} 660 Q{gx - 8.5:.1f} 683 {gx - 2:.1f} 705 Q{gx + 2.5:.1f} 683 {gx - 2:.1f} 660 Z" fill="{_IVORY}" stroke="{_INK}" stroke-width="2.0"/>'
            f'<path d="M{gx - 2:.1f} 665 Q{gx - 5.8:.1f} 683 {gx - 2:.1f} 700 Q{gx + 1.2:.1f} 683 {gx - 2:.1f} 665 Z" fill="{tilak_col}" stroke="none"/>'
            f'<circle cx="{gx - 2.4:.1f}" cy="686" r="2.2" fill="{_GOLD_HI}" stroke="none"/>'))
        _yaj_s_w = (
            _yajnopavita_3strand_svg(bm["nk_f"] + 4, 958, (bx_lum + cx) * 0.50, 1086, bx_lum + 22, 1226, w_ink=12.5)
            if getattr(F, "facing", 1) < 0 else
            _yajnopavita_3strand_svg(nk_b + 16, 958, cx - 10, 1086, wx + 2, 1226, w_ink=12.5)
        )
        tfx = [
            _yaj_s_w,
            f'<path d="M{bx_sh + 12:.0f} 964 Q{bx_sh + 46:.0f} 950 {bx_sh + 64:.0f} 976 L{bx_lum + 34:.0f} 1290 L{bx_lum - 12:.0f} 1286 Z" '
            f'fill="{uttariya_col}" stroke="{_INK}" stroke-width="5.2"/>',
            f'<path d="M{bx_sh + 52:.0f} 976 L{bx_lum + 22:.0f} 1284" fill="none" stroke="{zari_col}" stroke-width="6.5"/>',
        ]
        if has_sash:
            tfx.append(
                f'<path d="M{nk_b + 12:.0f} 954 L{nk_b + 58:.0f} 962 Q{cx - 4:.0f} 1092 {wx + 12:.0f} 1226 L{wx - 34:.0f} 1232 Q{bx_sh + 30:.0f} 1098 {nk_b + 12:.0f} 954 Z" '
                f'fill="{sash_col}" stroke="{_INK}" stroke-width="5"/>'
                f'<path d="M{nk_b + 22:.0f} 960 Q{cx - 18:.0f} 1096 {wx - 22:.0f} 1228" fill="none" stroke="{zari_col}" stroke-width="6"/>'
            )
        F.add("torso_fx", _mirror_for(F, "".join(tfx)))
        F.add("lower2", _mirror_for(F, _belt_and_dhoti_svg("side", bm)))
    else:
        back_parts = [
            f'<path d="M392 966 Q334 1126 352 1388 L412 1378 Q398 1152 440 986 Z" fill="{uttariya_col}" stroke="{_INK}" stroke-width="6"/>',
            f'<path d="M398 980 Q348 1134 364 1378" fill="none" stroke="{zari_col}" stroke-width="7.5"/>',
            f'<path d="M688 966 Q746 1126 728 1388 L668 1378 Q682 1152 640 986 Z" fill="{uttariya_col}" stroke="{_INK}" stroke-width="6"/>',
            f'<path d="M682 980 Q732 1134 716 1378" fill="none" stroke="{zari_col}" stroke-width="7.5"/>',
        ]
        if has_quiver:
            back_parts.insert(0,
                f'<g>'
                f'<path d="M618 876 L672 890 L646 1110 L594 1098 Z" fill="{_GOLD_DEEP}" stroke="{_INK}" stroke-width="4.8"/>'
                f'<line x1="636" y1="876" x2="646" y2="812" stroke="#8a5a32" stroke-width="4.2"/>'
                f'<polygon points="646,812 634,832 656,832" fill="{_IVORY}" stroke="{_INK}" stroke-width="2"/>'
                f'<line x1="654" y1="882" x2="672" y2="820" stroke="#8a5a32" stroke-width="4.2"/>'
                f'<polygon points="672,820 658,840 680,842" fill="{_VERMILION}" stroke="{_INK}" stroke-width="2"/>'
                f'</g>')
        F.add("back", "".join(back_parts))
        F.add("face",
            f'<path d="M540 654 Q532 680 540 704 Q548 680 540 654 Z" fill="{tilak_col}" stroke="{_INK}" stroke-width="2.5"/>'
            f'<circle cx="540" cy="686" r="3" fill="{_GOLD_HI}" stroke="none"/>')
        tfx = [_yajnopavita_3strand_svg(446, 958, 526, 1084, 628, 1224, w_ink=13.5)]
        if has_sash:
            tfx.append(
                f'<path d="M432 954 L490 948 Q556 1088 634 1224 L580 1236 Q506 1102 432 954 Z" fill="{sash_col}" stroke="{_INK}" stroke-width="5.2"/>'
                f'<path d="M444 958 Q514 1094 590 1230" fill="none" stroke="{zari_col}" stroke-width="6.5"/>'
                f'<path d="M482 954 Q548 1088 624 1222" fill="none" stroke="{zari_col}" stroke-width="6.5"/>'
            )
        F.add("torso_fx", "".join(tfx))
        F.add("lower2", _belt_and_dhoti_svg("front"))


# -----------------------------------------------------------------------------
# 3. GREAT SAGES SIDE & 3/4 PARITY DECORATORS (Valmiki, Vyasa, Narada, Vishwamitra)
# -----------------------------------------------------------------------------

def _sage_jata_and_beard(F, *, hair_tone="ivory", has_beard=True, mark="tripundra"):
    """Sculpted eyes & twin catchlights, flush brow-cast jata shadow, 3-tier coiled jata topknot,
    layered warm-ivory/silver beard & mustache, and perspective-wrapped tripundra/tilak in front, 3/4, and side."""
    v = _norm_view(getattr(F, "view", "front"))
    _cast_eyes_side_tq(F, winged=False, iris_col=_AMBER_IRIS)
    if hair_tone == "dark":
        h_base, h_mid, h_hi, h_sh = "#342622", "#4a3832", "#685248", "#221818"
    elif hair_tone == "bronze_silver":
        h_base, h_mid, h_hi, h_sh = "#c8baa4", "#dfd4be", "#f2ead8", "#8e7e6a"
    else:  # warm ivory-silver
        h_base, h_mid, h_hi, h_sh = "#e6dcc8", "#f2ead8", "#fbf6e8", "#b8aa92"

    if v == "three_quarter":
        bsh = _brow_cast_shadow_svg(F, y_off=-8.0)
        jata_svg = bsh + (
            f'<g>'
            # Back matted hair locks framing neck
            f'<path d="M424 726 Q396 818 410 924 Q436 930 452 904 Q444 826 446 742 Z" fill="{h_sh}" stroke="{_INK}" stroke-width="4.8"/>'
            f'<path d="M418 764 Q408 836 418 908 M432 768 Q426 836 434 902" fill="none" stroke="{h_hi}" stroke-width="2.6" opacity="0.78"/>'
            # Sculpted 3-tier coiled jata topknot
            f'<ellipse cx="536" cy="566" rx="74" ry="44" fill="{h_base}" stroke="{_INK}" stroke-width="5.2"/>'
            f'<ellipse cx="538" cy="526" rx="56" ry="36" fill="{h_mid}" stroke="{_INK}" stroke-width="4.8"/>'
            f'<ellipse cx="540" cy="492" rx="34" ry="24" fill="{h_hi}" stroke="{_INK}" stroke-width="4.2"/>'
            # Coiled strand curves & warm-ivory sheen
            f'<path d="M474 568 Q536 544 598 566 M492 528 Q538 508 584 528 M514 494 Q540 480 566 494" '
            f'fill="none" stroke="{h_sh}" stroke-width="3.6" stroke-linecap="round"/>'
            f'<path d="M488 552 Q536 534 582 550 M504 514 Q538 500 572 514" fill="none" stroke="{h_hi}" stroke-width="2.2" opacity="0.76" stroke-linecap="round"/>'
            # Rudraksha hair-band cord around jata base
            f'<path d="M468 586 Q538 570 604 586" fill="none" stroke="{_RUDRAKSHA_D}" stroke-width="9.5" stroke-dasharray="1 13" stroke-linecap="round"/>'
            f'<path d="M468 586 Q538 570 604 586" fill="none" stroke="{_RUDRAKSHA_HI}" stroke-width="4.2" stroke-dasharray="1 13" stroke-linecap="round"/>'
            f'</g>'
        )
        F.add("headwear", _mirror_for(F, jata_svg))
        # Perspective-wrapped forehead tripundra or Vaishnava tilak
        _hw = ch.FACES.get(getattr(F, "face", "oval"), ch.FACES["oval"])[0]
        tx = 540.0 + _hw * 0.27
        if mark == "tilak":
            mk_svg = (
                f'<path d="M{tx - 7.5:.1f} 652 L{tx - 7.5:.1f} 694 Q{tx:.1f} 706 {tx + 7.0:.1f} 694 L{tx + 7.0:.1f} 652" fill="none" stroke="{_IVORY_HI}" stroke-width="6.2" stroke-linecap="round"/>'
                f'<path d="M{tx:.1f} 662 L{tx:.1f} 696" fill="none" stroke="{_VERMILION}" stroke-width="4.0" stroke-linecap="round"/>'
            )
        else:
            mk_svg = (
                f'<g stroke="{_IVORY_HI}" stroke-width="5.0" fill="none" stroke-linecap="round" opacity="0.94">'
                f'<path d="M{tx - 44:.1f} 662 Q{tx:.1f} 669 {tx + 36:.1f} 660"/>'
                f'<path d="M{tx - 46:.1f} 674 Q{tx:.1f} 681 {tx + 38:.1f} 672"/>'
                f'<path d="M{tx - 42:.1f} 686 Q{tx:.1f} 693 {tx + 34:.1f} 684"/>'
                f'</g>'
                f'<circle cx="{tx:.1f}" cy="676" r="5.4" fill="{_VERMILION}" stroke="{_INK}" stroke-width="2.0"/>'
                f'<circle cx="{tx - 1.4:.1f}" cy="674.5" r="1.6" fill="{_IVORY_HI}" stroke="none"/>'
            )
        if has_beard:
            beard_svg = (
                f'<g>'
                # Outer flowing sage beard body
                f'<path d="M466 812 C464 894 494 982 564 1022 C616 982 638 902 636 812 '
                f'Q604 848 568 852 Q518 852 466 812 Z" fill="{h_base}" stroke="{_INK}" stroke-width="5"/>'
                # Mid warm-ivory/silver sculpted tier
                f'<path d="M486 840 C492 904 520 966 564 1000 C602 966 620 908 622 840 '
                f'Q592 864 566 866 Q528 866 486 840 Z" fill="{h_mid}" stroke="none"/>'
                # Luminous inner central lock highlight
                f'<path d="M518 860 C526 912 544 958 564 984 C584 958 596 912 598 860 Q566 876 518 860 Z" fill="{h_hi}" opacity="0.72" stroke="none"/>'
                # Delicate tiered strand lines
                f'<path d="M506 864 Q522 928 544 982 M546 868 Q554 934 564 996 M586 864 Q584 926 576 980" '
                f'fill="none" stroke="{h_sh}" stroke-width="3.2" stroke-linecap="round" opacity="0.78"/>'
                # Sculpted flowing mustache over upper lip
                f'<path d="M522 830 Q548 812 572 820 Q598 812 616 832 Q594 842 572 834 Q546 844 522 830 Z" '
                f'fill="{h_hi}" stroke="{_INK}" stroke-width="3.4"/>'
                f'<path d="M532 828 Q552 820 570 825 Q588 820 606 828" fill="none" stroke="{h_sh}" stroke-width="1.8" opacity="0.65"/>'
                f'</g>'
            )
            mk_svg += beard_svg
        F.add("face", _mirror_for(F, mk_svg))
    elif v == "side":
        hm, _ = _side_metrics(F)
        cx_h = (hm["occ_x"] + hm["fore_x"]) * 0.5
        gx, ty, jx, nx, ny = hm["glab_x"], hm["top_y"], hm["jaw_x"], hm["nose_x"], hm["nose_y"]
        erx, ery = hm["ear_x"], hm["ear_y"]
        bsh = _brow_cast_shadow_svg(F, y_off=-8.0)
        jata_svg = bsh + (
            f'<g>'
            f'<path d="M{hm["occ_x"] + 8:.0f} 718 Q{hm["occ_x"] - 26:.0f} 822 {hm["occ_x"] - 6:.0f} 934 '
            f'Q{hm["occ_x"] + 28:.0f} 938 {hm["occ_x"] + 46:.0f} 908 Q{hm["occ_x"] + 34:.0f} 820 {hm["occ_x"] + 40:.0f} 732 Z" '
            f'fill="{h_sh}" stroke="{_INK}" stroke-width="4.8"/>'
            f'<path d="M{hm["occ_x"]:.0f} 768 Q{hm["occ_x"] - 10:.0f} 842 {hm["occ_x"] + 4:.0f} 916 M{hm["occ_x"] + 14:.0f} 772 Q{hm["occ_x"] + 8:.0f} 842 {hm["occ_x"] + 18:.0f} 910" '
            f'fill="none" stroke="{h_hi}" stroke-width="2.6" opacity="0.78"/>'
            # Sculpted 3-tier coiled jata topknot perched cleanly on crown
            f'<ellipse cx="{cx_h - 14:.0f}" cy="{ty - 24:.0f}" rx="72" ry="42" fill="{h_base}" stroke="{_INK}" stroke-width="5"/>'
            f'<ellipse cx="{cx_h - 18:.0f}" cy="{ty - 64:.0f}" rx="54" ry="34" fill="{h_mid}" stroke="{_INK}" stroke-width="4.6"/>'
            f'<ellipse cx="{cx_h - 20:.0f}" cy="{ty - 96:.0f}" rx="32" ry="22" fill="{h_hi}" stroke="{_INK}" stroke-width="4"/>'
            f'<path d="M{cx_h - 74:.0f} {ty - 22:.0f} Q{cx_h - 14:.0f} {ty - 44:.0f} {cx_h + 44:.0f} {ty - 22:.0f} '
            f'M{cx_h - 60:.0f} {ty - 62:.0f} Q{cx_h - 16:.0f} {ty - 80:.0f} {cx_h + 26:.0f} {ty - 62:.0f}" '
            f'fill="none" stroke="{h_sh}" stroke-width="3.4" stroke-linecap="round"/>'
            f'<path d="M{cx_h - 58:.0f} {ty - 36:.0f} Q{cx_h - 14:.0f} {ty - 52:.0f} {cx_h + 28:.0f} {ty - 36:.0f}" fill="none" stroke="{h_hi}" stroke-width="2.2" opacity="0.76" stroke-linecap="round"/>'
            f'<path d="M{cx_h - 78:.0f} {ty - 4:.0f} Q{cx_h - 14:.0f} {ty - 20:.0f} {cx_h + 46:.0f} {ty - 4:.0f}" '
            f'fill="none" stroke="{_RUDRAKSHA_D}" stroke-width="9" stroke-dasharray="1 13" stroke-linecap="round"/>'
            f'<path d="M{cx_h - 78:.0f} {ty - 4:.0f} Q{cx_h - 14:.0f} {ty - 20:.0f} {cx_h + 46:.0f} {ty - 4:.0f}" '
            f'fill="none" stroke="{_RUDRAKSHA_HI}" stroke-width="4" stroke-dasharray="1 13" stroke-linecap="round"/>'
            f'</g>'
        )
        F.add("headwear", _mirror_for(F, jata_svg))
        if mark == "tilak":
            mk_svg = (
                f'<path d="M{gx - 5:.0f} 656 L{gx - 5:.0f} 696 Q{gx - 1:.0f} 704 {gx + 2:.0f} 696 L{gx + 2:.0f} 656" '
                f'fill="none" stroke="{_IVORY_HI}" stroke-width="5" stroke-linecap="round"/>'
                f'<path d="M{gx - 2:.0f} 664 L{gx - 2:.0f} 696" fill="none" stroke="{_VERMILION}" stroke-width="3.4" stroke-linecap="round"/>'
            )
        else:
            mk_svg = (
                f'<g stroke="{_IVORY_HI}" stroke-width="4.6" fill="none" stroke-linecap="round" opacity="0.94">'
                f'<path d="M{gx - 34:.0f} 668 Q{gx - 14:.0f} 672 {gx + 2:.0f} 668"/>'
                f'<path d="M{gx - 36:.0f} 679 Q{gx - 14:.0f} 683 {gx + 3:.0f} 679"/>'
                f'<path d="M{gx - 32:.0f} 690 Q{gx - 14:.0f} 694 {gx + 1:.0f} 690"/>'
                f'</g>'
                f'<circle cx="{gx - 4:.0f}" cy="680" r="4.8" fill="{_VERMILION}" stroke="{_INK}" stroke-width="1.8"/>'
                f'<circle cx="{gx - 5.2:.1f}" cy="678.6" r="1.4" fill="{_IVORY_HI}" stroke="none"/>'
            )
        if has_beard:
            beard_svg = (
                f'<g>'
                f'<path d="M{erx + 24:.0f} {ery + 24:.0f} Q{erx + 42:.0f} 892 {jx - 32:.0f} 1006 '
                f'Q{jx + 16:.0f} 988 {jx + 28:.0f} 916 Q{jx + 22:.0f} 864 {jx + 8:.0f} 834 '
                f'Q{jx - 26:.0f} 846 {erx + 24:.0f} {ery + 24:.0f} Z" fill="{h_base}" stroke="{_INK}" stroke-width="4.8"/>'
                f'<path d="M{erx + 44:.0f} 836 Q{jx - 22:.0f} 912 {jx - 20:.0f} 986 Q{jx + 10:.0f} 962 {jx + 16:.0f} 902 Q{jx + 8:.0f} 864 {jx - 4:.0f} 844 Z" '
                f'fill="{h_mid}" stroke="none"/>'
                f'<path d="M{erx + 62:.0f} 852 Q{jx - 14:.0f} 912 {jx - 10:.0f} 966 Q{jx + 6:.0f} 944 {jx + 8:.0f} 896 Z" fill="{h_hi}" opacity="0.72" stroke="none"/>'
                f'<path d="M{erx + 56:.0f} 846 Q{jx - 26:.0f} 912 {jx - 22:.0f} 976 M{jx - 14:.0f} 852 Q{jx:.0f} 914 {jx - 2:.0f} 970" '
                f'fill="none" stroke="{h_sh}" stroke-width="3" stroke-linecap="round" opacity="0.78"/>'
                f'<path d="M{jx - 28:.0f} {ny + 36:.0f} Q{jx - 2:.0f} {ny + 18:.0f} {nx - 6:.0f} {ny + 32:.0f} '
                f'Q{jx - 4:.0f} {ny + 44:.0f} {jx - 28:.0f} {ny + 36:.0f} Z" fill="{h_hi}" stroke="{_INK}" stroke-width="3.2"/>'
                f'</g>'
            )
            mk_svg += beard_svg
        F.add("face", _mirror_for(F, mk_svg))
    else:
        jata_svg = (
            f'<g>'
            f'<ellipse cx="540" cy="566" rx="76" ry="44" fill="{h_base}" stroke="{_INK}" stroke-width="5.2"/>'
            f'<ellipse cx="540" cy="526" rx="58" ry="36" fill="{h_mid}" stroke="{_INK}" stroke-width="4.8"/>'
            f'<ellipse cx="540" cy="492" rx="34" ry="24" fill="{h_hi}" stroke="{_INK}" stroke-width="4.2"/>'
            f'<path d="M476 568 Q540 544 604 568 M492 528 Q540 508 588 528" fill="none" stroke="{h_sh}" stroke-width="3.6" stroke-linecap="round"/>'
            f'<path d="M470 586 Q540 570 610 586" fill="none" stroke="{_RUDRAKSHA_D}" stroke-width="9.5" stroke-dasharray="1 13" stroke-linecap="round"/>'
            f'<path d="M470 586 Q540 570 610 586" fill="none" stroke="{_RUDRAKSHA_HI}" stroke-width="4.2" stroke-dasharray="1 13" stroke-linecap="round"/>'
            f'</g>'
        )
        F.add("headwear", jata_svg)
        if mark == "tilak":
            mk_svg = (
                f'<path d="M530 652 L530 694 Q540 706 550 694 L550 652" fill="none" stroke="{_IVORY_HI}" stroke-width="6.5" stroke-linecap="round"/>'
                f'<path d="M540 662 L540 696" fill="none" stroke="{_VERMILION}" stroke-width="4.2" stroke-linecap="round"/>'
            )
        else:
            mk_svg = (
                f'<g stroke="{_IVORY_HI}" stroke-width="5.2" fill="none" stroke-linecap="round" opacity="0.92">'
                f'<path d="M498 662 Q540 668 582 662"/><path d="M495 674 Q540 680 585 674"/><path d="M498 686 Q540 692 582 686"/>'
                f'</g><circle cx="540" cy="676" r="5.8" fill="{_VERMILION}" stroke="{_INK}" stroke-width="2"/>'
            )
        if has_beard:
            mk_svg += (
                f'<g>'
                f'<path d="M448 812 C448 896 482 980 540 1020 C598 980 632 896 632 812 Q586 852 540 854 Q494 852 448 812 Z" '
                f'fill="{h_base}" stroke="{_INK}" stroke-width="5"/>'
                f'<path d="M474 844 C480 906 508 964 540 996 C572 964 600 906 606 844 Q572 866 540 868 Q508 866 474 844 Z" fill="{h_mid}" stroke="none"/>'
                f'<path d="M500 868 Q514 932 526 980 M540 870 L540 996 M580 868 Q566 932 554 980" fill="none" stroke="{h_sh}" stroke-width="3.2" stroke-linecap="round" opacity="0.78"/>'
                f'<path d="M494 830 Q518 812 540 822 Q562 812 586 830 Q562 842 540 834 Q518 842 494 830 Z" fill="{h_hi}" stroke="{_INK}" stroke-width="3.4"/>'
                f'</g>'
            )
        F.add("face", mk_svg)


def _krishnajina_spots_svg(pts):
    """Soft warm-cream spotted chital flecks on a sacred krishnajina deerskin shoulder sash."""
    return "".join(
        f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="#f7ebd0" opacity="0.94" stroke="none"/>'
        for x, y, rx, ry in pts
    )


def _sage_valkala_and_ornaments(F, *, valkala_col="#c9742c", trim_col="#8c4a1c", uttariya_col=None, royal_sage=False):
    """v80.0.0: Textured valkala bark-cloth dhotis (fibrous bark grain, organic cross-weave & braided munja cord)
    and sacred spotted krishnajina deerskin shoulder sashes across front, 3/4, and side (plus rudraksha malas & 3-strand yajnopavita)."""
    v = _norm_view(getattr(F, "view", "front"))
    valk_d = _mix_hex(valkala_col, "#381c10", 0.34)
    valk_hi = _mix_hex(valkala_col, _IVORY, 0.24)
    pelt_col = "#b67634"
    pelt_sh = "#9c642c"
    pelt_edge = "#6e421c"
    drape_col = uttariya_col or pelt_col

    if royal_sage:
        _cast_arm_regalia_bands(F, gd=_GOLD_MID, gem_col=_VERMILION, style="gold", heroine=False)
        _cast_nupura_anklets(F, gd=_GOLD_MID, gem_col=_VERMILION)
        if v in ("three_quarter", "side"):
            ex, ey = _earlobe_anchor_side_tq(F)
            F.add("head_fx", _mirror_for(F, _makara_kundala_svg(ex, ey, gd=_GOLD_MID, gem_col=_VERMILION, scale=0.92)))
    else:
        _cast_arm_regalia_bands(F, gd=trim_col, gem_col=_VERMILION, style="rudraksha", heroine=False)

    if v == "three_quarter":
        # Rear tapered krishnajina deerskin tail / drape behind left shoulder
        F.add("back", _mirror_for(F,
            f'<path d="M424 972 Q374 1118 390 1352 Q418 1366 446 1338 Q434 1146 462 988 Z" fill="{pelt_col}" stroke="{_INK}" stroke-width="5.4"/>'
            f'<path d="M430 984 Q388 1126 402 1344" fill="none" stroke="{pelt_edge}" stroke-width="5.2" stroke-dasharray="10 6"/>'
            + _krishnajina_spots_svg([(412, 1084, 5.2, 3.6), (424, 1146, 4.6, 3.2), (406, 1214, 5.4, 3.8), (422, 1280, 4.5, 3.0)])))
        _yaj_tq_sg = (
            _yajnopavita_3strand_svg(612, 958, 536, 1084, 460, 1222, w_ink=13.0)
            if getattr(F, "facing", 1) < 0 else
            _yajnopavita_3strand_svg(468, 958, 544, 1084, 620, 1222, w_ink=13.0)
        )
        F.add("torso_fx", _mirror_for(F,
            _yaj_tq_sg +
            # Sacred spotted krishnajina deerskin shoulder sash draped from left shoulder across chest
            f'<path d="M434 960 Q468 946 502 952 Q546 1086 588 1232 Q552 1244 514 1234 Q470 1102 434 960 Z" '
            f'fill="{pelt_col}" stroke="{_INK}" stroke-width="5.2" opacity="0.96"/>'
            f'<path d="M442 968 Q478 1102 522 1230" fill="none" stroke="{pelt_sh}" stroke-width="7.0" opacity="0.55"/>'
            f'<path d="M494 958 Q536 1088 578 1228" fill="none" stroke="{_GOLD_MID if royal_sage else pelt_edge}" stroke-width="5.2"/>'
            + _krishnajina_spots_svg([
                (466, 994, 5.2, 3.6), (484, 1026, 4.4, 3.0), (474, 1062, 5.6, 3.8),
                (504, 1096, 4.8, 3.4), (522, 1134, 5.4, 3.8), (508, 1172, 4.4, 3.0),
                (546, 1188, 5.2, 3.6), (558, 1216, 4.2, 2.8),
            ])
            # Double-strand rudraksha mala over sash
            + f'<path d="M482 952 Q554 1118 614 954" fill="none" stroke="{_INK}" stroke-width="14.5" stroke-dasharray="1 16" stroke-linecap="round"/>'
            f'<path d="M482 952 Q554 1118 614 954" fill="none" stroke="{_RUDRAKSHA}" stroke-width="10" stroke-dasharray="1 16" stroke-linecap="round"/>'
            f'<path d="M482 952 Q554 1118 614 954" fill="none" stroke="{_RUDRAKSHA_HI}" stroke-width="4" stroke-dasharray="1 16" stroke-linecap="round"/>'
            f'<path d="M494 948 Q554 1068 604 950" fill="none" stroke="{_RUDRAKSHA_D}" stroke-width="8.5" stroke-dasharray="1 14" stroke-linecap="round"/>'))
        # Textured valkala bark-cloth dhoti with fibrous grain, cross-weave & braided munja waist cord
        F.add("lower2", _mirror_for(F,
            # Fibrous bark-cloth vertical striations & organic cross-weave across full lower wrap
            f'<path d="M474 1266 L466 1604 M492 1262 L486 1608 M602 1260 L606 1602 M618 1264 L622 1598" '
            f'fill="none" stroke="{valk_d}" stroke-width="2.2" stroke-dasharray="18 8 10 6" opacity="0.58"/>'
            f'<path d="M468 1348 Q548 1364 624 1344 M466 1468 Q548 1484 624 1464 M468 1564 Q548 1580 622 1560" '
            f'fill="none" stroke="{valk_hi}" stroke-width="2.0" stroke-dasharray="12 10" opacity="0.52"/>'
            # Central textured valkala pleated panel
            f'<path d="M514 1250 L500 1622 Q548 1644 592 1620 L580 1250 Z" fill="{valkala_col}" stroke="{_INK}" stroke-width="4.4"/>'
            f'<path d="M528 1256 L520 1624 M548 1258 L546 1628 M568 1254 L574 1622" fill="none" stroke="{valk_d}" stroke-width="3.2" opacity="0.72"/>'
            f'<path d="M538 1268 L534 1618 M558 1266 L562 1616" fill="none" stroke="{valk_d}" stroke-width="1.8" stroke-dasharray="14 7" opacity="0.56"/>'
            f'<path d="M504 1606 Q548 1626 590 1606" fill="none" stroke="{trim_col}" stroke-width="6.4"/>'
            f'<path d="M506 1598 Q548 1616 588 1598" fill="none" stroke="{valk_hi}" stroke-width="2.4" stroke-dasharray="8 6" opacity="0.78"/>'
            # Braided munja/hemp waist cord with knotted hanging tie ends
            f'<path d="M456 1234 Q550 1256 632 1232" fill="none" stroke="{_INK}" stroke-width="15.5"/>'
            f'<path d="M456 1234 Q550 1256 632 1232" fill="none" stroke="{trim_col}" stroke-width="9.2"/>'
            f'<path d="M460 1234 Q550 1255 628 1232" fill="none" stroke="{valk_hi}" stroke-width="3.0" stroke-dasharray="5 6" stroke-linecap="round"/>'
            f'<circle cx="548" cy="1246" r="7.5" fill="{trim_col}" stroke="{_INK}" stroke-width="2.4"/>'
            f'<path d="M544 1252 Q536 1296 528 1334 M552 1252 Q560 1298 566 1332" fill="none" stroke="{trim_col}" stroke-width="4.4" stroke-linecap="round"/>'))
    elif v == "side":
        _, bm = _side_metrics(F)
        bx_sh, bx_lum, cx, wx, nk_b = bm["bx_sh"], bm["bx_lum"], bm["chest_x"], bm["waist_x"], bm["nk_b"]
        F.add("back", _mirror_for(F,
            f'<path d="M{bx_sh + 4:.0f} 968 Q{bx_sh - 54:.0f} 1122 {bx_sh - 34:.0f} 1358 Q{bx_sh - 8:.0f} 1372 {bx_sh + 20:.0f} 1346 Q{bx_sh + 4:.0f} 1146 {bx_sh + 36:.0f} 984 Z" '
            f'fill="{pelt_col}" stroke="{_INK}" stroke-width="5.4"/>'
            f'<path d="M{bx_sh + 8:.0f} 980 Q{bx_sh - 38:.0f} 1126 {bx_sh - 20:.0f} 1348" fill="none" stroke="{pelt_edge}" stroke-width="4.8" stroke-dasharray="10 6"/>'
            + _krishnajina_spots_svg([(bx_sh - 12, 1110, 4.8, 3.4), (bx_sh - 18, 1210, 5.2, 3.6), (bx_sh - 10, 1296, 4.4, 3.0)])))
        _yaj_s_sg = (
            _yajnopavita_3strand_svg(bm["nk_f"] + 4, 958, (bx_lum + cx) * 0.50, 1086, bx_lum + 22, 1226, w_ink=12.0)
            if getattr(F, "facing", 1) < 0 else
            _yajnopavita_3strand_svg(nk_b + 14, 958, cx - 10, 1086, wx + 2, 1226, w_ink=12.0)
        )
        F.add("torso_fx", _mirror_for(F,
            _yaj_s_sg +
            # Profile sacred spotted krishnajina deerskin shoulder sash
            f'<path d="M{bx_sh + 8:.0f} 962 L{bx_sh + 68:.0f} 964 Q{cx - 18:.0f} 1098 {wx - 8:.0f} 1236 L{bx_lum + 4:.0f} 1236 Q{bx_sh + 12:.0f} 1102 {bx_sh + 8:.0f} 962 Z" '
            f'fill="{pelt_col}" stroke="{_INK}" stroke-width="5.0" opacity="0.96"/>'
            f'<path d="M{bx_sh + 60:.0f} 968 Q{cx - 24:.0f} 1098 {wx - 14:.0f} 1232" fill="none" stroke="{_GOLD_MID if royal_sage else pelt_edge}" stroke-width="4.8"/>'
            + _krishnajina_spots_svg([
                (bx_sh + 36, 1006, 4.8, 3.4), (bx_sh + 46, 1068, 5.2, 3.6),
                (bx_sh + 30, 1130, 4.6, 3.2), (bx_lum + 42, 1188, 5.0, 3.4),
            ])
            # Profile rudraksha mala
            + f'<path d="M{nk_b + 10:.0f} 952 Q{cx - 4:.0f} 1074 {cx + 6:.0f} 1104" fill="none" stroke="{_INK}" stroke-width="13.5" stroke-dasharray="1 15" stroke-linecap="round"/>'
            f'<path d="M{nk_b + 10:.0f} 952 Q{cx - 4:.0f} 1074 {cx + 6:.0f} 1104" fill="none" stroke="{_RUDRAKSHA}" stroke-width="9" stroke-dasharray="1 15" stroke-linecap="round"/>'
            f'<path d="M{nk_b + 10:.0f} 952 Q{cx - 4:.0f} 1074 {cx + 6:.0f} 1104" fill="none" stroke="{_RUDRAKSHA_HI}" stroke-width="3.6" stroke-dasharray="1 15" stroke-linecap="round"/>'))
        F.add("lower2", _mirror_for(F,
            # Fibrous valkala bark-cloth striations on profile dhoti
            f'<path d="M{bx_lum + 6:.0f} 1268 L{bx_lum + 2:.0f} 1600 M{(bx_lum + wx) * 0.50:.0f} 1266 L{(bx_lum + wx) * 0.48:.0f} 1604" '
            f'fill="none" stroke="{valk_d}" stroke-width="2.2" stroke-dasharray="16 8" opacity="0.58"/>'
            f'<path d="M{bx_lum - 2:.0f} 1384 Q{(bx_lum + wx) * 0.52:.0f} 1396 {wx + 10:.0f} 1384 M{bx_lum - 2:.0f} 1510 Q{(bx_lum + wx) * 0.52:.0f} 1522 {wx + 10:.0f} 1510" '
            f'fill="none" stroke="{valk_hi}" stroke-width="1.9" stroke-dasharray="10 9" opacity="0.52"/>'
            f'<path d="M{wx - 24:.0f} 1246 L{wx - 34:.0f} 1618 Q{wx - 4:.0f} 1638 {wx + 24:.0f} 1616 L{wx + 10:.0f} 1246 Z" fill="{valkala_col}" stroke="{_INK}" stroke-width="4.2"/>'
            f'<path d="M{wx - 10:.0f} 1252 L{wx - 16:.0f} 1620 M{wx + 2:.0f} 1252 L{wx + 6:.0f} 1618" fill="none" stroke="{valk_d}" stroke-width="3.0" opacity="0.72"/>'
            f'<path d="M{wx - 32:.0f} 1604 Q{wx - 4:.0f} 1622 {wx + 22:.0f} 1604" fill="none" stroke="{trim_col}" stroke-width="5.8"/>'
            # Braided munja waist cord
            f'<path d="M{bx_lum - 6:.0f} 1234 Q{(bx_lum + wx) * 0.52:.0f} 1252 {wx + 12:.0f} 1234" fill="none" stroke="{_INK}" stroke-width="14.5"/>'
            f'<path d="M{bx_lum - 6:.0f} 1234 Q{(bx_lum + wx) * 0.52:.0f} 1252 {wx + 12:.0f} 1234" fill="none" stroke="{trim_col}" stroke-width="8.4"/>'
            f'<path d="M{bx_lum - 2:.0f} 1234 Q{(bx_lum + wx) * 0.52:.0f} 1250 {wx + 8:.0f} 1234" fill="none" stroke="{valk_hi}" stroke-width="2.6" stroke-dasharray="5 6" stroke-linecap="round"/>'
            f'<circle cx="{wx + 4:.0f}" cy="1238" r="6.8" fill="{trim_col}" stroke="{_INK}" stroke-width="2.2"/>'
            f'<path d="M{wx + 4:.0f} 1244 Q{wx + 8:.0f} 1288 {wx + 4:.0f} 1326" fill="none" stroke="{trim_col}" stroke-width="4.0" stroke-linecap="round"/>'))
    else:
        # Front view: sacred spotted krishnajina deerskin shoulder sash + textured valkala bark-cloth dhoti
        F.add("back",
            f'<path d="M404 972 Q350 1118 366 1352 Q396 1366 426 1338 Q414 1146 446 988 Z" fill="{pelt_col}" stroke="{_INK}" stroke-width="5.4"/>'
            f'<path d="M410 984 Q366 1126 380 1344" fill="none" stroke="{pelt_edge}" stroke-width="5.0" stroke-dasharray="10 6"/>'
            + _krishnajina_spots_svg([(392, 1084, 5.2, 3.6), (404, 1152, 4.6, 3.2), (386, 1220, 5.4, 3.8), (402, 1284, 4.4, 3.0)]))
        F.add("torso_fx",
            _yajnopavita_3strand_svg(446, 958, 526, 1084, 626, 1222, w_ink=13.5) +
            f'<path d="M420 960 Q456 946 492 952 Q542 1086 588 1232 Q550 1244 510 1234 Q462 1102 420 960 Z" '
            f'fill="{pelt_col}" stroke="{_INK}" stroke-width="5.2" opacity="0.96"/>'
            f'<path d="M428 968 Q470 1102 518 1230" fill="none" stroke="{pelt_sh}" stroke-width="7.0" opacity="0.55"/>'
            f'<path d="M484 958 Q532 1088 578 1228" fill="none" stroke="{_GOLD_MID if royal_sage else pelt_edge}" stroke-width="5.2"/>'
            + _krishnajina_spots_svg([
                (454, 994, 5.2, 3.6), (474, 1026, 4.4, 3.0), (464, 1062, 5.6, 3.8),
                (496, 1096, 4.8, 3.4), (518, 1134, 5.4, 3.8), (504, 1172, 4.4, 3.0),
                (544, 1188, 5.2, 3.6), (558, 1216, 4.2, 2.8),
            ])
            + f'<path d="M462 952 Q540 1122 618 952" fill="none" stroke="{_INK}" stroke-width="14.5" stroke-dasharray="1 16" stroke-linecap="round"/>'
            f'<path d="M462 952 Q540 1122 618 952" fill="none" stroke="{_RUDRAKSHA}" stroke-width="10" stroke-dasharray="1 16" stroke-linecap="round"/>'
            f'<path d="M462 952 Q540 1122 618 952" fill="none" stroke="{_RUDRAKSHA_HI}" stroke-width="4" stroke-dasharray="1 16" stroke-linecap="round"/>'
            f'<path d="M478 948 Q540 1068 602 948" fill="none" stroke="{_RUDRAKSHA_D}" stroke-width="8.5" stroke-dasharray="1 14" stroke-linecap="round"/>')
        F.add("lower2",
            f'<path d="M458 1266 L450 1604 M478 1262 L472 1608 M602 1262 L608 1608 M622 1266 L630 1604" '
            f'fill="none" stroke="{valk_d}" stroke-width="2.2" stroke-dasharray="18 8 10 6" opacity="0.58"/>'
            f'<path d="M454 1348 Q540 1364 626 1348 M452 1468 Q540 1484 628 1468 M454 1564 Q540 1580 626 1564" '
            f'fill="none" stroke="{valk_hi}" stroke-width="2.0" stroke-dasharray="12 10" opacity="0.52"/>'
            f'<path d="M502 1250 L490 1622 Q540 1644 590 1622 L578 1250 Z" fill="{valkala_col}" stroke="{_INK}" stroke-width="4.4"/>'
            f'<path d="M518 1256 L512 1624 M540 1258 L540 1628 M562 1256 L568 1624" fill="none" stroke="{valk_d}" stroke-width="3.2" opacity="0.72"/>'
            f'<path d="M529 1268 L526 1618 M551 1268 L554 1618" fill="none" stroke="{valk_d}" stroke-width="1.8" stroke-dasharray="14 7" opacity="0.56"/>'
            f'<path d="M492 1606 Q540 1626 588 1606" fill="none" stroke="{trim_col}" stroke-width="6.4"/>'
            f'<path d="M494 1598 Q540 1616 586 1598" fill="none" stroke="{valk_hi}" stroke-width="2.4" stroke-dasharray="8 6" opacity="0.78"/>'
            f'<path d="M438 1234 Q540 1256 642 1234" fill="none" stroke="{_INK}" stroke-width="15.5"/>'
            f'<path d="M438 1234 Q540 1256 642 1234" fill="none" stroke="{trim_col}" stroke-width="9.2"/>'
            f'<path d="M442 1234 Q540 1255 638 1234" fill="none" stroke="{valk_hi}" stroke-width="3.0" stroke-dasharray="5 6" stroke-linecap="round"/>'
            f'<circle cx="540" cy="1246" r="7.5" fill="{trim_col}" stroke="{_INK}" stroke-width="2.4"/>'
            f'<path d="M536 1252 Q528 1296 520 1334 M544 1252 Q552 1298 560 1334" fill="none" stroke="{trim_col}" stroke-width="4.4" stroke-linecap="round"/>')


# -----------------------------------------------------------------------------
# 4. EPIC CAST BUILDERS (Full Front / 3/4 / Side Parity + Monotonic Auto-UID)
# -----------------------------------------------------------------------------

def draupadi(
    uid=None, em="calm", arms=None, view="front", facing=None,
    pose_dict=None, front_pose=None, front_pose_phase=0.5,
    combat_combo=None, combat_phase=0.5, arm_swings=None,
    hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
    halo=False, aura=None, **o,
):
    """Panchali Draupadi: royal crimson-burgundy silk sari with golden zari pallu drape,
    fitted maroon blouse, pearl-gold diadem, forehead bindi, single earlobe-anchored jhumka, kamarbandh, keyura, kankana & nupura."""
    v, fc = _resolve_view_facing(view, facing)
    kw = dict(o)
    kw.pop("halo", None)
    kw.pop("aura", None)
    pose_val = kw.pop("pose", "stand")
    expr_val = kw.pop("expression", em)
    if arms is not None:
        base_arms = arms
    elif v == "side":
        base_arms = [Arm("L", -10, -20, hand="open"), Arm("R", 26, 56, hand="open")]
    elif v == "three_quarter":
        base_arms = [Arm("L", 16, 26, hand="open"), Arm("R", 22, 42, hand="open")]
    else:
        base_arms = [Arm("L", 16, 24, hand="open"), Arm("R", 18, 32, hand="open")]
    fig_kw = dict(
        gender="female", pose=pose_val, skin="tan", hair="long", hair_color="black",
        face="oval", build=0.96, upper="blouse", upper_color="#6e1a2a",
        lower="sari", lower_color="#9c222e", trim=_GOLD_MID, headwear=None,
        jewelry=_nonfront_jewelry_cast(v, ("bangles", "necklace")),
        expression=expr_val, view=v, facing=fc, arms=base_arms,
    )
    fig_kw.update(kw)
    F = _apply_cast_figure(
        uid, fig_kw, uid_prefix="drp",
        pose_dict=pose_dict, front_pose=front_pose, front_pose_phase=front_pose_phase,
        combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
        hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme,
        view=v, facing=fc, unarmed=unarmed, halo=halo, aura=aura, halo_col="#ffd89c",
    )
    _heroine_face_and_jewels(F, bindi_col=_CRIMSON, gem_col=_EMERALD, tiara_style="diadem")
    _heroine_sari_drape_and_ornaments(F, sari_col="#9c222e", blouse_col="#6e1a2a", zari_col=_GOLD_MID, gem_col=_EMERALD)
    return F


def sita(
    uid=None, em="serene", arms=None, view="front", facing=None,
    pose_dict=None, front_pose=None, front_pose_phase=0.5,
    combat_combo=None, combat_phase=0.5, arm_swings=None,
    hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
    halo=False, aura=None, **o,
):
    """Janaki Sita: radiant Mithila princess in saffron-gold silk sari, crimson zari-trimmed blouse,
    karanda tiara, forehead bindi, single earlobe-anchored jhumka, kamarbandh, keyura, kankana, nupura & sacred lotus."""
    _ensure_weapons()
    v, fc = _resolve_view_facing(view, facing)
    kw = dict(o)
    kw.pop("halo", None)
    kw.pop("aura", None)
    pose_val = kw.pop("pose", "stand")
    expr_val = kw.pop("expression", em)
    if arms is not None:
        base_arms = arms
    elif v == "side":
        base_arms = [Arm("L", -8, -18, hand="open"), Arm("R", 32, 82, hand="fist", hold="padma_d")]
    elif v == "three_quarter":
        base_arms = [Arm("L", 18, 30, hand="open"), Arm("R", 26, 78, hand="fist", hold="padma_d")]
    else:
        base_arms = [Arm("L", 16, 26, hand="open"), Arm("R", 24, 84, hand="fist", hold="padma_d")]
    fig_kw = dict(
        gender="female", pose=pose_val, skin="fair", hair="long", hair_color="black",
        face="oval", build=0.95, upper="blouse", upper_color="#a8282c",
        lower="sari", lower_color="#d97a26", trim=_GOLD_MID, headwear=None,
        jewelry=_nonfront_jewelry_cast(v, ("bangles", "necklace")),
        expression=expr_val, view=v, facing=fc, arms=base_arms,
    )
    fig_kw.update(kw)
    F = _apply_cast_figure(
        uid, fig_kw, uid_prefix="sit",
        pose_dict=pose_dict, front_pose=front_pose, front_pose_phase=front_pose_phase,
        combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
        hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme,
        view=v, facing=fc, unarmed=unarmed, halo=halo, aura=aura, halo_col="#ffe4a4",
    )
    _heroine_face_and_jewels(F, bindi_col=_CRIMSON, gem_col=_EMERALD, tiara_style="karanda")
    _heroine_sari_drape_and_ornaments(F, sari_col="#d97a26", blouse_col="#a8282c", zari_col=_GOLD_MID, gem_col=_EMERALD)
    return F


def arjuna(
    uid=None, em="calm", arms=None, view="front", facing=None,
    pose_dict=None, front_pose=None, front_pose_phase=0.5,
    combat_combo=None, combat_phase=0.5, arm_swings=None,
    hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
    halo=False, aura=None, **o,
):
    """Partha Arjuna: master Pandava archer with Kshatriya warrior kirita diadem, royal indigo dhoti,
    layered pleats, 3-strand yajnopavita, billowing saffron-gold uttariya, back quiver, keyura/kankana/nupura & Gandiva bow."""
    _ensure_weapons()
    v, fc = _resolve_view_facing(view, facing)
    kw = dict(o)
    kw.pop("halo", None)
    kw.pop("aura", None)
    pose_val = kw.pop("pose", "stand")
    expr_val = kw.pop("expression", em)
    if arms is not None:
        base_arms = arms
    elif v == "side":
        base_arms = [Arm("L", -14, -24, hand="fist", hold="divya_bana"), Arm("R", 40, 92, hand="fist", hold="gandiva_bow")]
    elif v == "three_quarter":
        base_arms = [Arm("L", 24, 48, hand="fist", hold="gandiva_bow"), Arm("R", 26, 62, hand="fist", hold="divya_bana")]
    else:
        base_arms = [Arm("L", 24, 52, hand="fist", hold="gandiva_bow"), Arm("R", 24, 56, hand="fist", hold="divya_bana")]
    fig_kw = dict(
        gender="male", pose=pose_val, skin="brown", hair="long", hair_color="black",
        face="oval", build=1.08, upper="bare", lower="dhoti", lower_color="#2c527a",
        trim=_GOLD_MID, headwear=None,
        jewelry=_nonfront_jewelry_cast(v, ("earrings", "armlets", "bangles", "necklace")),
        expression=expr_val, view=v, facing=fc, arms=base_arms,
    )
    fig_kw.update(kw)
    F = _apply_cast_figure(
        uid, fig_kw, uid_prefix="arj",
        pose_dict=pose_dict, front_pose=front_pose, front_pose_phase=front_pose_phase,
        combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
        hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme,
        view=v, facing=fc, unarmed=unarmed, halo=halo, aura=aura, halo_col="#ffe09e",
    )
    _warrior_crown_and_headband(F, style="arjuna_kirita", gem_col=_EMERALD, accent_col=_CRIMSON)
    _warrior_regalia_and_drape(
        F, dhoti_col="#2c527a", uttariya_col="#d98228", zari_col=_GOLD_MID,
        gem_col=_EMERALD, has_sash=False, has_quiver=True, tilak_col=_VERMILION, add_kundala=True,
        dhoti_style="battle_layered", belt_style="royal_war",
    )
    _arjuna_varman_armour(F)
    return F


def bhima(
    uid=None, em="stern", arms=None, view="front", facing=None,
    pose_dict=None, front_pose=None, front_pose_phase=0.5,
    combat_combo=None, combat_phase=0.5, arm_swings=None,
    hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
    halo=False, aura=None, **o,
):
    """Vrikodara Bhima: broad-shouldered Pandava colossus with golden warrior patta headband,
    diagonal royal crimson-gold sash, dynamic keyura armlets, 3-strand yajnopavita, layered dhoti pleats & heavy gada."""
    _ensure_weapons()
    v, fc = _resolve_view_facing(view, facing)
    kw = dict(o)
    kw.pop("halo", None)
    kw.pop("aura", None)
    pose_val = kw.pop("pose", "stand")
    expr_val = kw.pop("expression", em)
    if arms is not None:
        base_arms = arms
    elif v == "side":
        base_arms = [Arm("L", -16, -28, hand="fist"), Arm("R", 42, 98, hand="fist", hold="bhima_gada")]
    elif v == "three_quarter":
        base_arms = [Arm("L", 28, -42, hand="fist"), Arm("R", 34, 88, hand="fist", hold="bhima_gada")]
    else:
        base_arms = [Arm("L", 28, -46, hand="fist"), Arm("R", 26, -72, hand="fist", hold="bhima_gada")]
    fig_kw = dict(
        gender="male", pose=pose_val, skin="tan", hair="long", hair_color="black",
        face="square", build=1.24, upper="bare", lower="dhoti", lower_color="#b83a24",
        trim=_GOLD_MID, headwear=None,
        jewelry=_nonfront_jewelry_cast(v, ("earrings", "armlets", "bangles", "necklace")),
        expression=expr_val, view=v, facing=fc, arms=base_arms,
    )
    fig_kw.update(kw)
    F = _apply_cast_figure(
        uid, fig_kw, uid_prefix="bhm",
        pose_dict=pose_dict, front_pose=front_pose, front_pose_phase=front_pose_phase,
        combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
        hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme,
        view=v, facing=fc, unarmed=unarmed, halo=halo, aura=aura, halo_col="#ffd28a",
    )
    _warrior_crown_and_headband(F, style="bhima_patta", gem_col=_EMERALD, accent_col=_CRIMSON)
    _warrior_regalia_and_drape(
        F, dhoti_col="#c64422", uttariya_col="#d8922c", zari_col=_GOLD_MID,
        gem_col=_CRIMSON, has_sash=False, has_quiver=False, tilak_col=_VERMILION, add_kundala=True,
        dhoti_style="kachcha", belt_style="bhima_war",
    )
    _bhima_charma_armour(F)
    return F


def karna(
    uid=None, em="stern", arms=None, view="front", facing=None,
    pose_dict=None, front_pose=None, front_pose_phase=0.5,
    combat_combo=None, combat_phase=0.5, arm_swings=None,
    hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
    halo=False, aura=None, **o,
):
    """Suryaputra Karna: radiant Anga king with solar warrior kirita crown, gleaming golden Kavacha chest armor,
    single earlobe-anchored Solar Surya-Kundala, crimson dhoti with layered pleats, 3-strand yajnopavita & Vijaya bow."""
    _ensure_weapons()
    v, fc = _resolve_view_facing(view, facing)
    kw = dict(o)
    kw.pop("halo", None)
    kw.pop("aura", None)
    pose_val = kw.pop("pose", "stand")
    expr_val = kw.pop("expression", em)
    if arms is not None:
        base_arms = arms
    elif v == "side":
        base_arms = [Arm("L", -14, -24, hand="fist", hold="vasavi_shakti"), Arm("R", 40, 92, hand="fist", hold="vijaya_bow")]
    elif v == "three_quarter":
        base_arms = [Arm("L", 24, 48, hand="fist", hold="vijaya_bow"), Arm("R", 26, 62, hand="fist", hold="vasavi_shakti")]
    else:
        base_arms = [Arm("L", 24, 52, hand="fist", hold="vijaya_bow"), Arm("R", 26, 56, hand="fist", hold="vasavi_shakti")]
    fig_kw = dict(
        gender="male", pose=pose_val, skin="tan", hair="long", hair_color="black",
        face="square", build=1.12, upper="bare", lower="dhoti", lower_color="#b82e24",
        trim=_GOLD_MID, headwear=None,
        jewelry=_nonfront_jewelry_cast(v, ("armlets", "bangles", "necklace")),
        expression=expr_val, view=v, facing=fc, arms=base_arms,
    )
    fig_kw.update(kw)
    F = _apply_cast_figure(
        uid, fig_kw, uid_prefix="krn",
        pose_dict=pose_dict, front_pose=front_pose, front_pose_phase=front_pose_phase,
        combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
        hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme,
        view=v, facing=fc, unarmed=unarmed, halo=halo, aura=aura, halo_col="#ffdc8c",
    )
    _warrior_crown_and_headband(F, style="karna_surya", gem_col=_VERMILION, accent_col=_CRIMSON)
    _warrior_regalia_and_drape(
        F, dhoti_col="#b82e24", uttariya_col="#9c2428", zari_col=_GOLD_MID,
        gem_col=_VERMILION, has_sash=False, has_quiver=True, tilak_col=_VERMILION, add_kundala=False,
        dhoti_style="kachcha", belt_style="solar_war",
    )
    _karna_kavacha_and_kundala(F)
    return F


def yudhishthira(
    uid=None, em="calm", arms=None, view="front", facing=None,
    pose_dict=None, front_pose=None, front_pose_phase=0.5,
    combat_combo=None, combat_phase=0.5, arm_swings=None,
    hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
    halo=False, aura=None, **o,
):
    """Dharmaraja Yudhishthira: noble eldest Pandava with stepped gold-and-pearl mukuta,
    warm ivory-gold royal dhoti with layered pleats, 3-strand yajnopavita, crimson-gold uttariya & royal spear."""
    _ensure_weapons()
    v, fc = _resolve_view_facing(view, facing)
    kw = dict(o)
    kw.pop("halo", None)
    kw.pop("aura", None)
    pose_val = kw.pop("pose", "stand")
    expr_val = kw.pop("expression", em)
    if arms is not None:
        base_arms = arms
    elif v == "side":
        base_arms = [Arm("L", -10, -20, hand="open"), Arm("R", 36, 88, hand="fist", hold="yudhishthira_shakti")]
    elif v == "three_quarter":
        base_arms = [Arm("L", 18, 30, hand="open"), Arm("R", 30, 82, hand="fist", hold="yudhishthira_shakti")]
    else:
        base_arms = [Arm("L", 18, 28, hand="open"), Arm("R", 26, 86, hand="fist", hold="yudhishthira_shakti")]
    fig_kw = dict(
        gender="male", pose=pose_val, skin="fair", hair="long", hair_color="black",
        face="oval", build=1.04, upper="bare", lower="dhoti", lower_color="#e8dcc0",
        trim=_GOLD_MID, headwear=None,
        jewelry=_nonfront_jewelry_cast(v, ("earrings", "armlets", "bangles", "necklace")),
        expression=expr_val, view=v, facing=fc, arms=base_arms,
    )
    fig_kw.update(kw)
    F = _apply_cast_figure(
        uid, fig_kw, uid_prefix="ydh",
        pose_dict=pose_dict, front_pose=front_pose, front_pose_phase=front_pose_phase,
        combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
        hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme,
        view=v, facing=fc, unarmed=unarmed, halo=halo, aura=aura, halo_col="#ffe8ae",
    )
    _warrior_crown_and_headband(F, style="yudhishthira_mukuta", gem_col=_EMERALD, accent_col=_CRIMSON)
    _warrior_regalia_and_drape(
        F, dhoti_col="#e8dcc0", uttariya_col="#9c282e", zari_col=_GOLD_MID,
        gem_col=_EMERALD, has_sash=False, has_quiver=False, tilak_col=_VERMILION, add_kundala=True,
        dhoti_style="standard", belt_style="standard",
    )
    _yudhishthira_angarkha_and_uttariya(F)
    return F


def valmiki(
    uid=None, em="calm", arms=None, view="front", facing=None,
    pose_dict=None, front_pose=None, front_pose_phase=0.5,
    combat_combo=None, combat_phase=0.5, arm_swings=None,
    hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
    halo=False, aura=None, **o,
):
    """Adikavi Maharishi Valmiki: sculpted warm-ivory jata topknot, layered flowing silver-ivory beard & mustache,
    perspective-wrapped tripundra, double rudraksha mala, 3-strand yajnopavita, ochre valkala dhoti & palm-leaf manuscript."""
    _ensure_weapons()
    v, fc = _resolve_view_facing(view, facing)
    kw = dict(o)
    kw.pop("halo", None)
    kw.pop("aura", None)
    pose_val = kw.pop("pose", "stand")
    expr_val = kw.pop("expression", em)
    if arms is not None:
        base_arms = arms
    elif v == "side":
        base_arms = [Arm("L", -8, -18, hand="open"), Arm("R", 32, 76, hand="fist", hold="palm_manuscript")]
    elif v == "three_quarter":
        base_arms = [Arm("L", 18, 32, hand="fist", hold="palm_manuscript"), Arm("R", 24, 52, hand="open")]
    else:
        base_arms = [Arm("L", 18, 34, hand="fist", hold="palm_manuscript"), Arm("R", 22, 48, hand="open")]
    fig_kw = dict(
        gender="male", pose=pose_val, skin="tan", hair="topknot", hair_color="grey",
        beard=None, face="oval", build=0.96, upper="bare", lower="dhoti", lower_color="#d4843a",
        trim="#94501c", headwear=None, jewelry=(), expression=expr_val, view=v, facing=fc, arms=base_arms,
    )
    fig_kw.update(kw)
    F = _apply_cast_figure(
        uid, fig_kw, uid_prefix="vlm",
        pose_dict=pose_dict, front_pose=front_pose, front_pose_phase=front_pose_phase,
        combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
        hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme,
        view=v, facing=fc, unarmed=unarmed, halo=halo, aura=aura, halo_col="#ffe4a8",
    )
    _sage_jata_and_beard(F, hair_tone="ivory", has_beard=True, mark="tripundra")
    _sage_valkala_and_ornaments(F, valkala_col="#d4843a", trim_col="#8c4a1c", royal_sage=False)
    return F


def vyasa(
    uid=None, em="calm", arms=None, view="front", facing=None,
    pose_dict=None, front_pose=None, front_pose_phase=0.5,
    combat_combo=None, combat_phase=0.5, arm_swings=None,
    hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
    halo=False, aura=None, **o,
):
    """Krishna Dvaipayana Veda Vyasa: deep bronze skin, sculpted silver-bronze jata topknot,
    layered flowing beard & mustache, perspective-wrapped tripundra, rudraksha mala, 3-strand yajnopavita & pustaka."""
    _ensure_weapons()
    v, fc = _resolve_view_facing(view, facing)
    kw = dict(o)
    kw.pop("halo", None)
    kw.pop("aura", None)
    pose_val = kw.pop("pose", "stand")
    expr_val = kw.pop("expression", em)
    if arms is not None:
        base_arms = arms
    elif v == "side":
        base_arms = [Arm("L", -8, -18, hand="open"), Arm("R", 32, 76, hand="fist", hold="pustaka")]
    elif v == "three_quarter":
        base_arms = [Arm("L", 18, 32, hand="fist", hold="pustaka"), Arm("R", 24, 52, hand="open")]
    else:
        base_arms = [Arm("L", 18, 34, hand="fist", hold="pustaka"), Arm("R", 22, 48, hand="open")]
    fig_kw = dict(
        gender="male", pose=pose_val, skin="brown", hair="topknot", hair_color="grey",
        beard=None, face="oval", build=1.02, upper="bare", lower="dhoti", lower_color="#c66e2c",
        trim="#844218", headwear=None, jewelry=(), expression=expr_val, view=v, facing=fc, arms=base_arms,
    )
    fig_kw.update(kw)
    F = _apply_cast_figure(
        uid, fig_kw, uid_prefix="vys",
        pose_dict=pose_dict, front_pose=front_pose, front_pose_phase=front_pose_phase,
        combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
        hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme,
        view=v, facing=fc, unarmed=unarmed, halo=halo, aura=aura, halo_col="#ffdca0",
    )
    _sage_jata_and_beard(F, hair_tone="bronze_silver", has_beard=True, mark="tripundra")
    _sage_valkala_and_ornaments(F, valkala_col="#c66e2c", trim_col="#7c3c16", royal_sage=False)
    return F


def narada(
    uid=None, em="joy", arms=None, view="front", facing=None,
    pose_dict=None, front_pose=None, front_pose_phase=0.5,
    combat_combo=None, combat_phase=0.5, arm_swings=None,
    hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
    halo=False, aura=None, **o,
):
    """Devarshi Narada: youthful radiant sage with sculpted dark shikha/jata topknot, Vaishnava tilak,
    single earlobe-anchored kundala, rudraksha mala, 3-strand yajnopavita, keyura/kankana/nupura, ivory-saffron dhoti & Mahati veena."""
    _ensure_weapons()
    v, fc = _resolve_view_facing(view, facing)
    kw = dict(o)
    kw.pop("halo", None)
    kw.pop("aura", None)
    pose_val = kw.pop("pose", "stand")
    expr_val = kw.pop("expression", em)
    if arms is not None:
        base_arms = arms
    elif v == "side":
        base_arms = [Arm("L", -8, -16, hand="open"), Arm("R", 34, 80, hand="fist", hold="veena")]
    elif v == "three_quarter":
        base_arms = [Arm("L", 22, -48, hand="fist", hold="veena"), Arm("R", 22, 46, hand="open")]
    else:
        base_arms = [Arm("L", 22, -48, hand="fist", hold="veena"), Arm("R", 22, 46, hand="open")]
    fig_kw = dict(
        gender="male", pose=pose_val, skin="fair", hair="topknot", hair_color="black",
        beard=None, face="oval", build=0.96, upper="bare", lower="dhoti", lower_color="#f0e6d0",
        trim="#d9942a", headwear=None,
        jewelry=_nonfront_jewelry_cast(v, ("earrings", "armlets", "bangles")),
        expression=expr_val, view=v, facing=fc, arms=base_arms,
    )
    fig_kw.update(kw)
    F = _apply_cast_figure(
        uid, fig_kw, uid_prefix="nrd",
        pose_dict=pose_dict, front_pose=front_pose, front_pose_phase=front_pose_phase,
        combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
        hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme,
        view=v, facing=fc, unarmed=unarmed, halo=halo, aura=aura, halo_col="#ffe49c",
    )
    _sage_jata_and_beard(F, hair_tone="dark", has_beard=False, mark="tilak")
    _sage_valkala_and_ornaments(F, valkala_col="#f0e6d0", trim_col="#c87e22", uttariya_col="#e6a638", royal_sage=True)
    return F


def vishwamitra(
    uid=None, em="stern", arms=None, view="front", facing=None,
    pose_dict=None, front_pose=None, front_pose_phase=0.5,
    combat_combo=None, combat_phase=0.5, arm_swings=None,
    hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
    halo=False, aura=None, **o,
):
    """Brahmarishi Vishwamitra: commanding royal-turned-sage with sculpted warm-silver jata topknot,
    layered flowing beard & mustache, perspective-wrapped tripundra, rudraksha mala, 3-strand yajnopavita, valkala & danda staff."""
    _ensure_weapons()
    v, fc = _resolve_view_facing(view, facing)
    kw = dict(o)
    kw.pop("halo", None)
    kw.pop("aura", None)
    pose_val = kw.pop("pose", "stand")
    expr_val = kw.pop("expression", em)
    if arms is not None:
        base_arms = arms
    elif v == "side":
        base_arms = [Arm("L", -10, -20, hand="fist", hold="kamandalu"), Arm("R", 36, 86, hand="fist", hold="danda")]
    elif v == "three_quarter":
        base_arms = [Arm("L", 20, 38, hand="fist", hold="kamandalu"), Arm("R", 28, 78, hand="fist", hold="danda")]
    else:
        base_arms = [Arm("L", 20, 38, hand="fist", hold="kamandalu"), Arm("R", 26, 82, hand="fist", hold="danda")]
    fig_kw = dict(
        gender="male", pose=pose_val, skin="tan", hair="topknot", hair_color="grey",
        beard=None, face="square", build=1.06, upper="bare", lower="dhoti", lower_color="#cc6a24",
        trim="#863e16", headwear=None, jewelry=(), expression=expr_val, view=v, facing=fc, arms=base_arms,
    )
    fig_kw.update(kw)
    F = _apply_cast_figure(
        uid, fig_kw, uid_prefix="vsm",
        pose_dict=pose_dict, front_pose=front_pose, front_pose_phase=front_pose_phase,
        combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
        hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme,
        view=v, facing=fc, unarmed=unarmed, halo=halo, aura=aura, halo_col="#ffcf86",
    )
    _sage_jata_and_beard(F, hair_tone="ivory", has_beard=True, mark="tripundra")
    _sage_valkala_and_ornaments(F, valkala_col="#cc6a24", trim_col="#823c14", royal_sage=False)
    return F



# -----------------------------------------------------------------------------
# 4. PRAJAPATI DAKSHA & GOAT-HEADED DAKSHA (v87.0.0 Front / 3/4 / Side Parity)
# -----------------------------------------------------------------------------

_DAKSHA_EM_MAP = {
    "haughty": "smug",
    "angry": "angry",
    "determined": "stern",
    "shocked": "shocked",
    "calm": "calm",
}

_DAKSHA_GOAT_EM_MAP = {
    "humble": "devotional",
    "tearful": "weeping",
    "sad": "sad",
    "calm": "calm",
    "shocked": "shocked",
    "determined": "stern",
    "angry": "angry",
}


def _daksha_mukuta_and_beard(F, em_raw="haughty"):
    """Royal Prajapati Daksha: multi-tiered golden kirita-mukuta with jewel cabochons & kalasha finial,
    flush two-tier warm-plum brow-cast shadow in 3/4 & side, sculpted dark-umber beard & curled
    handlebar mustache, and haughty/angry/determined/shocked/calm brow accents across front, 3/4, side."""
    v = _norm_view(getattr(F, "view", "front"))
    b_base, b_mid, b_hi, b_sh = "#442b1d", "#5c3c2a", "#75503a", "#2d1b12"
    em_k = (em_raw or "haughty").strip().lower()

    if v == "three_quarter":
        bsh = _brow_cast_shadow_svg(F, y_off=-1.0)
        crown_svg = bsh + (
            f'<g>'
            # Base golden patta band with filigree pearls
            f'<path d="M438 628 Q548 594 644 624 L636 588 Q548 558 446 590 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.8"/>'
            f'<path d="M448 618 Q548 588 634 616" fill="none" stroke="{_GOLD_FIL}" stroke-width="3.2" stroke-dasharray="2 9" stroke-linecap="round"/>'
            # Tier 1 & Tier 2 conical Prajapati mukuta
            f'<path d="M468 586 L488 510 Q548 486 604 510 L618 586 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.6"/>'
            f'<path d="M494 510 L512 454 Q548 436 584 454 L598 510 Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="4.2"/>'
            f'<path d="M518 454 Q548 408 578 454 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3.8"/>'
            # Kalasha finial
            f'<circle cx="548" cy="402" r="9.5" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="3.0"/>'
            f'<path d="M548 392 L548 378" stroke="{_INK}" stroke-width="3.4" stroke-linecap="round"/>'
            # Tier ribs & jewel cabochons
            f'<path d="M488 512 Q548 490 604 512 M512 456 Q548 440 584 456" fill="none" stroke="{_GOLD_DEEP}" stroke-width="3.4"/>'
            f'<polygon points="550,552 564,578 550,604 536,578" fill="{_CRIMSON}" stroke="{_INK}" stroke-width="2.8"/>'
            f'<circle cx="548" cy="574" r="3.2" fill="{_IVORY_HI}" stroke="none"/>'
            f'<circle cx="548" cy="482" r="8.5" fill="{_EMERALD}" stroke="{_INK}" stroke-width="2.4"/>'
            f'<circle cx="546" cy="479" r="2.4" fill="{_IVORY_HI}" stroke="none"/>'
            f'<circle cx="492" cy="600" r="6.8" fill="{_CRIMSON}" stroke="{_INK}" stroke-width="2.2"/>'
            f'<circle cx="604" cy="598" r="6.8" fill="{_CRIMSON}" stroke="{_INK}" stroke-width="2.2"/>'
            f'</g>'
        )
        F.add("headwear", _mirror_for(F, crown_svg))

        # Sculpted Prajapati royal beard & curled handlebar mustache (3/4)
        beard_svg = (
            f'<g>'
            f'<path d="M466 804 C466 868 498 920 564 934 C612 918 638 866 636 804 '
            f'Q614 844 574 848 Q522 848 466 804 Z" fill="{b_base}" stroke="{_INK}" stroke-width="4.6"/>'
            f'<path d="M486 832 C492 878 522 908 564 918 C598 906 618 874 620 832 '
            f'Q592 854 570 856 Q532 856 486 832 Z" fill="{b_mid}" stroke="none"/>'
            f'<path d="M518 852 Q542 894 564 904 Q584 892 596 854" fill="none" stroke="{b_hi}" stroke-width="2.8" opacity="0.65"/>'
            f'<path d="M510 856 L518 906 M548 860 L552 916 M584 858 L580 906" fill="none" stroke="{b_sh}" stroke-width="2.6" stroke-linecap="round" opacity="0.72"/>'
            # Curled handlebar mustache
            f'<path d="M516 822 Q536 806 572 818 Q604 804 624 818 Q634 808 628 796 '
            f'Q618 806 604 810 Q584 824 570 822 Q546 826 528 814 Q510 806 504 794 '
            f'Q498 808 516 822 Z" fill="{b_mid}" stroke="{_INK}" stroke-width="3.2" stroke-linejoin="round"/>'
            f'<path d="M526 814 Q550 818 570 818 Q592 818 614 812" fill="none" stroke="{b_hi}" stroke-width="1.8" opacity="0.7"/>'
            f'</g>'
        )
        if em_k == "haughty":
            beard_svg += (
                f'<path d="M506 716 Q526 704 544 714" fill="none" stroke="{_INK}" stroke-width="5.2" stroke-linecap="round"/>'
                f'<path d="M582 712 Q600 700 618 712" fill="none" stroke="{_INK}" stroke-width="4.6" stroke-linecap="round"/>'
            )
        elif em_k == "determined":
            beard_svg += (
                f'<path d="M506 720 L544 726 M582 726 L616 718" fill="none" stroke="{_INK}" stroke-width="5.4" stroke-linecap="round"/>'
            )
        F.add("face", _mirror_for(F, beard_svg))

    elif v == "side":
        hm, _ = _side_metrics(F)
        cx_h = (hm["occ_x"] + hm["fore_x"]) * 0.5
        gx, ty, jx, nx, ny = hm["glab_x"], hm["top_y"], hm["jaw_x"], hm["nose_x"], hm["nose_y"]
        erx, ery = hm["ear_x"], hm["ear_y"]
        bsh = _brow_cast_shadow_svg(F, y_off=0.0)
        crown_svg = bsh + (
            f'<g>'
            f'<path d="M{cx_h - 82:.0f} {ty + 28:.0f} Q{cx_h + 12:.0f} {ty + 2:.0f} {gx + 2:.0f} {ty + 30:.0f} '
            f'L{gx - 6:.0f} {ty - 4:.0f} Q{cx_h + 10:.0f} {ty - 26:.0f} {cx_h - 72:.0f} {ty + 2:.0f} Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.6"/>'
            f'<path d="M{cx_h - 70:.0f} {ty + 22:.0f} Q{cx_h + 12:.0f} {ty - 2:.0f} {gx - 6:.0f} {ty + 22:.0f}" fill="none" stroke="{_GOLD_FIL}" stroke-width="2.8" stroke-dasharray="2 9" stroke-linecap="round"/>'
            f'<path d="M{cx_h - 54:.0f} {ty - 2:.0f} L{cx_h - 36:.0f} {ty - 76:.0f} Q{cx_h + 12:.0f} {ty - 98:.0f} {cx_h + 58:.0f} {ty - 74:.0f} L{cx_h + 72:.0f} {ty - 2:.0f} Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.4"/>'
            f'<path d="M{cx_h - 32:.0f} {ty - 76:.0f} L{cx_h - 14:.0f} {ty - 130:.0f} Q{cx_h + 12:.0f} {ty - 146:.0f} {cx_h + 38:.0f} {ty - 130:.0f} L{cx_h + 54:.0f} {ty - 74:.0f} Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="4.0"/>'
            f'<path d="M{cx_h - 10:.0f} {ty - 130:.0f} Q{cx_h + 12:.0f} {ty - 170:.0f} {cx_h + 34:.0f} {ty - 130:.0f} Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3.6"/>'
            f'<circle cx="{cx_h + 12:.0f}" cy="{ty - 176:.0f}" r="8.8" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="2.8"/>'
            f'<path d="M{cx_h + 12:.0f} {ty - 185:.0f} L{cx_h + 12:.0f} {ty - 196:.0f}" stroke="{_INK}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<polygon points="{gx - 26:.0f},{ty - 6:.0f} {gx - 15:.0f},{ty + 14:.0f} {gx - 26:.0f},{ty + 34:.0f} {gx - 37:.0f},{ty + 14:.0f}" fill="{_CRIMSON}" stroke="{_INK}" stroke-width="2.6"/>'
            f'<circle cx="{cx_h + 22:.0f}" cy="{ty - 40:.0f}" r="8.5" fill="{_EMERALD}" stroke="{_INK}" stroke-width="2.4"/>'
            f'</g>'
        )
        F.add("headwear", _mirror_for(F, crown_svg))

        beard_svg = (
            f'<g>'
            f'<path d="M{erx + 22:.0f} {ery + 22:.0f} Q{erx + 48:.0f} 890 {jx - 10:.0f} 922 '
            f'Q{jx + 20:.0f} 912 {jx + 22:.0f} 866 Q{jx + 14:.0f} 838 {jx + 4:.0f} 826 '
            f'Q{jx - 26:.0f} 838 {erx + 22:.0f} {ery + 22:.0f} Z" fill="{b_base}" stroke="{_INK}" stroke-width="4.4"/>'
            f'<path d="M{erx + 44:.0f} 834 Q{jx - 12:.0f} 894 {jx - 4:.0f} 908 Q{jx + 12:.0f} 896 {jx + 14:.0f} 862 Z" fill="{b_mid}" stroke="none"/>'
            f'<path d="M{jx - 26:.0f} {ny + 34:.0f} Q{jx - 2:.0f} {ny + 18:.0f} {nx - 6:.0f} {ny + 30:.0f} '
            f'Q{nx + 6:.0f} {ny + 22:.0f} {nx + 2:.0f} {ny + 12:.0f} Q{nx - 6:.0f} {ny + 26:.0f} {jx - 26:.0f} {ny + 34:.0f} Z" '
            f'fill="{b_mid}" stroke="{_INK}" stroke-width="3.0" stroke-linejoin="round"/>'
            f'</g>'
        )
        if em_k == "haughty":
            beard_svg += f'<path d="M{hm["eye_x"] - 14:.0f} 714 Q{hm["eye_x"] + 6:.0f} 702 {hm["eye_x"] + 22:.0f} 714" fill="none" stroke="{_INK}" stroke-width="4.8" stroke-linecap="round"/>'
        elif em_k == "determined":
            beard_svg += f'<path d="M{hm["eye_x"] - 14:.0f} 718 L{hm["eye_x"] + 20:.0f} 724" fill="none" stroke="{_INK}" stroke-width="5.2" stroke-linecap="round"/>'
        F.add("face", _mirror_for(F, beard_svg))

    else:
        crown_svg = (
            f'<g>'
            f'<path d="M430 626 Q540 592 650 626 L642 588 Q540 558 438 588 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.8"/>'
            f'<path d="M442 618 Q540 588 638 618" fill="none" stroke="{_GOLD_FIL}" stroke-width="3.2" stroke-dasharray="2 10" stroke-linecap="round"/>'
            f'<path d="M462 586 L482 510 Q540 486 598 510 L618 586 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.6"/>'
            f'<path d="M488 510 L506 452 Q540 434 574 452 L592 510 Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="4.2"/>'
            f'<path d="M512 452 Q540 406 568 452 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="3.8"/>'
            f'<circle cx="540" cy="400" r="9.5" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="3.0"/>'
            f'<path d="M540 390 L540 376" stroke="{_INK}" stroke-width="3.4" stroke-linecap="round"/>'
            f'<path d="M482 512 Q540 490 598 512 M506 454 Q540 438 574 454" fill="none" stroke="{_GOLD_DEEP}" stroke-width="3.4"/>'
            f'<polygon points="540,550 554,578 540,606 526,578" fill="{_CRIMSON}" stroke="{_INK}" stroke-width="2.8"/>'
            f'<circle cx="538" cy="574" r="3.2" fill="{_IVORY_HI}" stroke="none"/>'
            f'<circle cx="540" cy="480" r="8.5" fill="{_EMERALD}" stroke="{_INK}" stroke-width="2.4"/>'
            f'<circle cx="538" cy="477" r="2.4" fill="{_IVORY_HI}" stroke="none"/>'
            f'<circle cx="482" cy="598" r="6.8" fill="{_CRIMSON}" stroke="{_INK}" stroke-width="2.2"/>'
            f'<circle cx="598" cy="598" r="6.8" fill="{_CRIMSON}" stroke="{_INK}" stroke-width="2.2"/>'
            f'</g>'
        )
        F.add("headwear", crown_svg)

        beard_svg = (
            f'<g>'
            f'<path d="M446 804 C446 868 482 918 540 934 C598 918 634 868 634 804 '
            f'Q592 846 540 848 Q488 846 446 804 Z" fill="{b_base}" stroke="{_INK}" stroke-width="4.6"/>'
            f'<path d="M472 834 C480 878 508 908 540 918 C572 908 600 878 608 834 '
            f'Q574 856 540 858 Q506 856 472 834 Z" fill="{b_mid}" stroke="none"/>'
            f'<path d="M496 856 L504 906 M540 860 L540 918 M584 856 L576 906" fill="none" stroke="{b_sh}" stroke-width="2.6" stroke-linecap="round" opacity="0.72"/>'
            # Curled handlebar mustache
            f'<path d="M484 818 Q514 804 540 818 Q566 804 596 818 Q610 806 606 792 '
            f'Q596 804 584 808 Q562 822 540 822 Q518 822 496 808 Q484 804 474 792 '
            f'Q470 806 484 818 Z" fill="{b_mid}" stroke="{_INK}" stroke-width="3.2" stroke-linejoin="round"/>'
            f'<path d="M494 814 Q518 818 540 818 Q562 818 586 814" fill="none" stroke="{b_hi}" stroke-width="1.8" opacity="0.7"/>'
            f'</g>'
        )
        if em_k == "haughty":
            beard_svg += (
                f'<path d="M474 714 Q498 700 520 712" fill="none" stroke="{_INK}" stroke-width="5.2" stroke-linecap="round"/>'
                f'<path d="M560 712 Q582 700 606 714" fill="none" stroke="{_INK}" stroke-width="5.2" stroke-linecap="round"/>'
            )
        elif em_k == "determined":
            beard_svg += (
                f'<path d="M474 718 L520 726 M560 726 L606 718" fill="none" stroke="{_INK}" stroke-width="5.4" stroke-linecap="round"/>'
            )
        F.add("face", beard_svg)


def daksha(
    uid=None, em="haughty", arms=None, view="front", facing=None,
    pose_dict=None, front_pose=None, front_pose_phase=0.5,
    combat_combo=None, combat_phase=0.5, arm_swings=None,
    hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
    halo=False, aura=None, **o,
):
    """Prajapati Daksha: proud ritual-king with multi-tiered golden kirita-mukuta, sculpted dark-umber
    beard & handlebar mustache, perspective-wrapped crimson tilak, gold Makara-Kundala earrings,
    3-strand yajnopavita, crimson-gold silk pitambara dhoti & uttariya across front, 3/4, and side."""
    _ensure_weapons()
    v, fc = _resolve_view_facing(view, facing)
    kw = dict(o)
    kw.pop("halo", None)
    kw.pop("aura", None)
    pose_val = kw.pop("pose", "stand")
    raw_em = kw.pop("expression", em)
    base_em = _DAKSHA_EM_MAP.get((raw_em or "haughty").strip().lower(), raw_em)
    default_tilt = 5 if (raw_em or "haughty").strip().lower() == "haughty" else 0
    head_tilt = kw.pop("head_tilt", default_tilt)
    if arms is not None:
        base_arms = arms
    elif v == "side":
        base_arms = [Arm("L", -10, -20, hand="open"), Arm("R", 34, 76, hand="open")]
    elif v == "three_quarter":
        base_arms = [Arm("L", 16, 12, hand="open"), Arm("R", 36, 70, hand="open")]
    else:
        base_arms = [Arm("L", 16, 10, hand="open"), Arm("R", 38, 70, hand="open")]
    fig_kw = dict(
        gender="male", pose=pose_val, skin="tan", hair="baldhead", hair_color="#442b1d",
        beard=None, face="oval", build=1.08, upper="bare", lower="dhoti", lower_color="#b5322a",
        trim=_GOLD_MID, headwear=None,
        jewelry=_nonfront_jewelry_cast(v, ("earrings", "armlets", "bangles", "necklace")),
        expression=base_em, head_tilt=head_tilt, view=v, facing=fc, arms=base_arms,
    )
    fig_kw.update(kw)
    F = _apply_cast_figure(
        uid, fig_kw, uid_prefix="dks",
        pose_dict=pose_dict, front_pose=front_pose, front_pose_phase=front_pose_phase,
        combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
        hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme,
        view=v, facing=fc, unarmed=unarmed, halo=halo, aura=aura, halo_col="#ffcf7e",
    )
    _warrior_regalia_and_drape(
        F, dhoti_col="#b5322a", uttariya_col="#9c2424", zari_col=_GOLD_MID,
        gem_col=_CRIMSON, has_sash=True, sash_col="#7c1d22", has_quiver=False,
        tilak_col=_VERMILION, add_kundala=True, dhoti_style="standard", belt_style="standard",
    )
    _daksha_mukuta_and_beard(F, em_raw=raw_em)
    return F


def _daksha_goat_head_svg(F, em_raw="humble"):
    """Sculpted goat-headed Prajapati Daksha head across front, 3/4, and side:
    warm-ivory/parchment muzzle & drooping ears, ridged curved golden-brown ram/goat horns,
    vertical crimson tilak, expressive humble/tearful eyes, and royal golden mukuta seated between horns."""
    v = _norm_view(getattr(F, "view", "front"))
    em_k = (em_raw or "humble").strip().lower()
    is_tearful = em_k in ("humble", "tearful", "cry", "weeping", "sad")

    g_base = "#f2e5cd"
    g_mid = "#e6d4b4"
    g_hi = "#fbf3e2"
    g_sh = "#c4aa82"
    ear_in = "#e2b8a4"
    muzzle = "#d9b89c"
    nostril = "#6e4438"
    horn_base = "#c8964c"
    horn_hi = "#e2b66c"
    horn_sh = "#8c5e24"
    horn_ridge = "#7c501e"
    tear_col = "#dce6ec"

    def _goat_crown(cx, cy, sc=1.0):
        return (
            f'<g transform="translate({cx:.1f} {cy:.1f}) scale({sc:.3f})">'
            f'<path d="M-46 18 Q0 4 46 18 L42 -4 Q0 -16 -42 -4 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.2"/>'
            f'<path d="M-34 -4 L-24 -52 Q0 -64 24 -52 L34 -4 Z" fill="{_GOLD_MID}" stroke="{_INK}" stroke-width="4.0"/>'
            f'<path d="M-20 -52 L-10 -86 Q0 -96 10 -86 L20 -52 Z" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="3.8"/>'
            f'<circle cx="0" cy="-94" r="7.5" fill="{_GOLD_HI}" stroke="{_INK}" stroke-width="2.6"/>'
            f'<path d="M0 -102 L0 -112" stroke="{_INK}" stroke-width="2.8" stroke-linecap="round"/>'
            f'<polygon points="0,-34 10,-16 0,2 -10,-16" fill="{_CRIMSON}" stroke="{_INK}" stroke-width="2.4"/>'
            f'<circle cx="-1.5" cy="-19" r="2.4" fill="{_IVORY_HI}" stroke="none"/>'
            f'<circle cx="0" cy="-68" r="5.5" fill="{_EMERALD}" stroke="{_INK}" stroke-width="2.0"/>'
            f'</g>'
        )

    def _goat_eye(ex, ey, rx, ry, look_dir=1.0):
        iris_x = ex + look_dir * 1.5
        iris_y = ey + (1.5 if is_tearful else 0.0)
        brow = (
            f'<path d="M{ex - rx * 1.05:.1f} {ey - ry * 0.95:.1f} Q{ex:.1f} {ey - ry * 1.55:.1f} {ex + rx * 1.05:.1f} {ey - ry * 1.35:.1f}" '
            f'fill="none" stroke="{_INK}" stroke-width="4.0" stroke-linecap="round"/>'
            if is_tearful else
            f'<path d="M{ex - rx:.1f} {ey - ry * 1.25:.1f} Q{ex:.1f} {ey - ry * 1.6:.1f} {ex + rx:.1f} {ey - ry * 1.25:.1f}" '
            f'fill="none" stroke="{_INK}" stroke-width="4.0" stroke-linecap="round"/>'
        )
        tears = (
            f'<path d="M{ex - rx * 0.45:.1f} {ey + ry * 0.85:.1f} Q{ex - rx * 0.65:.1f} {ey + ry * 1.55:.1f} {ex - rx * 0.35:.1f} {ey + ry * 1.75:.1f} '
            f'Q{ex - rx * 0.1:.1f} {ey + ry * 1.45:.1f} {ex - rx * 0.45:.1f} {ey + ry * 0.85:.1f} Z" fill="{tear_col}" stroke="{_INK}" stroke-width="1.6"/>'
            f'<circle cx="{ex + rx * 0.35:.1f}" cy="{ey + ry * 0.78:.1f}" r="3.2" fill="{tear_col}" stroke="none"/>'
            if is_tearful else ""
        )
        return (
            f'<g>'
            f'<ellipse cx="{ex:.1f}" cy="{ey:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{_IVORY_HI}" stroke="{_INK}" stroke-width="3.6"/>'
            f'<circle cx="{iris_x:.1f}" cy="{iris_y:.1f}" r="{min(rx, ry) * 0.66:.1f}" fill="#8c5428" stroke="{_INK}" stroke-width="2.0"/>'
            f'<ellipse cx="{iris_x:.1f}" cy="{iris_y:.1f}" rx="{min(rx, ry) * 0.44:.1f}" ry="{min(rx, ry) * 0.24:.1f}" fill="{_INK}" stroke="none"/>'
            f'<circle cx="{iris_x - 3.0:.1f}" cy="{iris_y - 3.2:.1f}" r="3.0" fill="{_IVORY_HI}" stroke="none"/>'
            f'<circle cx="{iris_x + 2.6:.1f}" cy="{iris_y + 2.4:.1f}" r="1.5" fill="{_IVORY_WARM}" stroke="none"/>'
            f'{brow}{tears}'
            f'</g>'
        )

    if v == "three_quarter":
        # Horns (behind crown & ears)
        horns = (
            f'<g>'
            f'<path d="M506 616 C452 544 374 520 356 588 C348 622 364 646 382 636 '
            f'C388 594 438 564 494 636 Z" fill="{horn_base}" stroke="{_INK}" stroke-width="4.6"/>'
            f'<path d="M488 608 C444 554 388 542 368 590" fill="none" stroke="{horn_hi}" stroke-width="5.2" stroke-linecap="round"/>'
            f'<path d="M472 588 Q462 604 468 620 M446 566 Q436 582 442 598 M418 552 Q408 568 416 584 M390 554 Q382 568 390 582" '
            f'fill="none" stroke="{horn_ridge}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<path d="M586 612 C628 538 696 518 712 584 C718 616 702 640 688 628 '
            f'C684 588 644 562 598 632 Z" fill="{horn_sh}" stroke="{_INK}" stroke-width="4.4"/>'
            f'<path d="M604 604 C638 554 684 544 700 588" fill="none" stroke="{horn_base}" stroke-width="4.8" stroke-linecap="round"/>'
            f'<path d="M618 584 Q626 600 620 614 M642 564 Q650 578 644 594 M668 552 Q676 566 668 582" '
            f'fill="none" stroke="{horn_ridge}" stroke-width="3.0" stroke-linecap="round"/>'
            f'</g>'
        )
        # Drooping goat ears
        ears = (
            f'<g>'
            f'<path d="M466 690 C410 704 384 764 410 804 C432 806 462 764 476 720 Z" fill="{g_base}" stroke="{_INK}" stroke-width="4.4"/>'
            f'<path d="M454 710 C422 722 406 758 418 784 C434 780 450 748 462 722 Z" fill="{ear_in}" stroke="none"/>'
            f'<path d="M626 688 C674 700 692 752 670 790 C652 790 630 752 618 714 Z" fill="{g_sh}" stroke="{_INK}" stroke-width="4.2"/>'
            f'</g>'
        )
        # Sculpted goat head & muzzle (3/4)
        head = (
            f'<g>'
            f'<path d="M470 660 C464 608 506 588 554 590 C602 592 634 620 632 672 '
            f'C634 726 644 780 626 836 C612 872 586 894 558 892 '
            f'C524 890 494 854 480 800 C468 754 468 704 470 660 Z" fill="{g_base}" stroke="{_INK}" stroke-width="5.0"/>'
            f'<path d="M484 676 Q544 652 612 674 Q602 746 576 806 Q532 766 484 676 Z" fill="{g_hi}" opacity="0.58" stroke="none"/>'
            # Muzzle & nostrils
            f'<path d="M524 812 Q568 796 616 814 Q620 864 568 886 Q522 868 524 812 Z" fill="{muzzle}" opacity="0.72" stroke="{_INK}" stroke-width="3.0"/>'
            f'<ellipse cx="556" cy="834" rx="5.2" ry="7.8" transform="rotate(-18 556 834)" fill="{nostril}" stroke="none"/>'
            f'<ellipse cx="592" cy="834" rx="4.6" ry="7.4" transform="rotate(18 592 834)" fill="{nostril}" stroke="none"/>'
            f'<path d="M542 862 Q570 874 598 860" fill="none" stroke="{_INK}" stroke-width="3.2" stroke-linecap="round"/>'
            # Small chin goatee
            f'<path d="M542 886 Q562 924 576 888 Q560 894 542 886 Z" fill="{g_mid}" stroke="{_INK}" stroke-width="3.2"/>'
            # Vertical crimson tilak
            f'<path d="M566 632 L566 684" fill="none" stroke="{_IVORY_HI}" stroke-width="9.5" stroke-linecap="round"/>'
            f'<path d="M566 634 L566 682" fill="none" stroke="{_CRIMSON}" stroke-width="5.2" stroke-linecap="round"/>'
            f'<circle cx="566" cy="662" r="2.5" fill="{_GOLD_HI}" stroke="none"/>'
            + _goat_eye(522, 728, 17, 13, look_dir=1.0)
            + _goat_eye(602, 726, 14, 12.5, look_dir=0.8)
            + f'</g>'
        )
        F.add("back", _mirror_for(F, horns))
        F.add("head", _mirror_for(F, head))
        F.add("head_fx", _mirror_for(F, ears))
        F.add("headwear", _mirror_for(F, _goat_crown(550, 594, sc=0.92)))

    elif v == "side":
        hm, _ = _side_metrics(F)
        cx_h = (hm["occ_x"] + hm["fore_x"]) * 0.5
        # Side horns curving back
        horns = (
            f'<g>'
            f'<path d="M{cx_h - 8:.0f} 612 C{cx_h - 46:.0f} 528 {cx_h - 134:.0f} 526 {cx_h - 146:.0f} 596 '
            f'C{cx_h - 150:.0f} 628 {cx_h - 128:.0f} 646 {cx_h - 114:.0f} 632 '
            f'C{cx_h - 114:.0f} 592 {cx_h - 68:.0f} 566 {cx_h - 22:.0f} 630 Z" fill="{horn_sh}" stroke="{_INK}" stroke-width="4.4"/>'
            f'<path d="M{cx_h + 10:.0f} 616 C{cx_h - 32:.0f} 522 {cx_h - 124:.0f} 516 {cx_h - 136:.0f} 590 '
            f'C{cx_h - 142:.0f} 624 {cx_h - 118:.0f} 644 {cx_h - 104:.0f} 630 '
            f'C{cx_h - 104:.0f} 586 {cx_h - 54:.0f} 558 {cx_h - 4:.0f} 632 Z" fill="{horn_base}" stroke="{_INK}" stroke-width="4.8"/>'
            f'<path d="M{cx_h - 6:.0f} 608 C{cx_h - 40:.0f} 544 {cx_h - 104:.0f} 540 {cx_h - 122:.0f} 590" fill="none" stroke="{horn_hi}" stroke-width="5.2" stroke-linecap="round"/>'
            f'<path d="M{cx_h - 24:.0f} 584 Q{cx_h - 34:.0f} 602 {cx_h - 28:.0f} 618 M{cx_h - 52:.0f} 560 Q{cx_h - 62:.0f} 578 {cx_h - 56:.0f} 594 M{cx_h - 82:.0f} 550 Q{cx_h - 90:.0f} 566 {cx_h - 84:.0f} 582" '
            f'fill="none" stroke="{horn_ridge}" stroke-width="3.2" stroke-linecap="round"/>'
            f'</g>'
        )
        # Side drooping ear
        ears = (
            f'<g>'
            f'<path d="M{cx_h - 26:.0f} 686 C{cx_h - 76:.0f} 706 {cx_h - 92:.0f} 770 {cx_h - 64:.0f} 808 '
            f'C{cx_h - 42:.0f} 806 {cx_h - 16:.0f} 762 {cx_h - 12:.0f} 718 Z" fill="{g_base}" stroke="{_INK}" stroke-width="4.4"/>'
            f'<path d="M{cx_h - 34:.0f} 708 C{cx_h - 62:.0f} 724 {cx_h - 72:.0f} 762 {cx_h - 56:.0f} 786 '
            f'C{cx_h - 40:.0f} 778 {cx_h - 24:.0f} 746 {cx_h - 20:.0f} 720 Z" fill="{ear_in}" stroke="none"/>'
            f'</g>'
        )
        # Side goat profile head & extended muzzle
        head = (
            f'<g>'
            f'<path d="M{cx_h - 54:.0f} 664 C{cx_h - 50:.0f} 608 {cx_h - 4:.0f} 588 {cx_h + 44:.0f} 602 '
            f'C{cx_h + 78:.0f} 614 {cx_h + 98:.0f} 662 {cx_h + 114:.0f} 728 '
            f'C{cx_h + 128:.0f} 782 {cx_h + 152:.0f} 812 {cx_h + 148:.0f} 846 '
            f'C{cx_h + 144:.0f} 878 {cx_h + 108:.0f} 892 {cx_h + 56:.0f} 884 '
            f'C{cx_h + 12:.0f} 878 {cx_h - 34:.0f} 844 {cx_h - 48:.0f} 784 '
            f'C{cx_h - 58:.0f} 740 {cx_h - 58:.0f} 700 {cx_h - 54:.0f} 664 Z" fill="{g_base}" stroke="{_INK}" stroke-width="5.0"/>'
            f'<path d="M{cx_h + 84:.0f} 814 Q{cx_h + 118:.0f} 802 {cx_h + 146:.0f} 822 '
            f'Q{cx_h + 146:.0f} 864 {cx_h + 112:.0f} 880 Q{cx_h + 84:.0f} 866 {cx_h + 84:.0f} 814 Z" fill="{muzzle}" opacity="0.72" stroke="{_INK}" stroke-width="2.8"/>'
            f'<ellipse cx="{cx_h + 132:.0f}" cy="832" rx="5.2" ry="7.8" transform="rotate(-22 {cx_h + 132:.0f} 832)" fill="{nostril}" stroke="none"/>'
            f'<path d="M{cx_h + 104:.0f} 864 Q{cx_h + 126:.0f} 870 {cx_h + 140:.0f} 858" fill="none" stroke="{_INK}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<path d="M{cx_h + 88:.0f} 882 Q{cx_h + 106:.0f} 918 {cx_h + 120:.0f} 882 Z" fill="{g_mid}" stroke="{_INK}" stroke-width="3.2"/>'
            # Vertical crimson tilak along forehead ridge
            f'<path d="M{cx_h + 84:.0f} 642 L{cx_h + 90:.0f} 686" fill="none" stroke="{_IVORY_HI}" stroke-width="7.8" stroke-linecap="round"/>'
            f'<path d="M{cx_h + 84:.0f} 644 L{cx_h + 90:.0f} 684" fill="none" stroke="{_CRIMSON}" stroke-width="4.4" stroke-linecap="round"/>'
            + _goat_eye(cx_h + 52, 728, 16, 13, look_dir=1.0)
            + f'</g>'
        )
        F.add("back", _mirror_for(F, horns + ears))
        F.add("head", _mirror_for(F, head))
        F.add("headwear", _mirror_for(F, _goat_crown(cx_h + 6, 598, sc=0.90)))

    else:
        # Front view: symmetrical curved ridged ram/goat horns + drooping ears + sculpted goat muzzle
        horns = (
            f'<g>'
            f'<path d="M494 614 C446 534 362 514 342 584 C334 618 350 644 370 634 '
            f'C376 592 428 562 482 634 Z" fill="{horn_base}" stroke="{_INK}" stroke-width="4.8"/>'
            f'<path d="M476 606 C436 552 376 540 356 588" fill="none" stroke="{horn_hi}" stroke-width="5.2" stroke-linecap="round"/>'
            f'<path d="M460 586 Q450 602 456 618 M434 564 Q424 580 430 596 M404 550 Q396 566 404 582 M376 552 Q368 566 376 580" '
            f'fill="none" stroke="{horn_ridge}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<path d="M586 614 C634 534 718 514 738 584 C746 618 730 644 710 634 '
            f'C704 592 652 562 598 634 Z" fill="{horn_base}" stroke="{_INK}" stroke-width="4.8"/>'
            f'<path d="M604 606 C644 552 704 540 724 588" fill="none" stroke="{horn_hi}" stroke-width="5.2" stroke-linecap="round"/>'
            f'<path d="M620 586 Q630 602 624 618 M646 564 Q656 580 650 596 M676 550 Q684 566 676 582 M704 552 Q712 566 704 580" '
            f'fill="none" stroke="{horn_ridge}" stroke-width="3.2" stroke-linecap="round"/>'
            f'</g>'
        )
        ears = (
            f'<g>'
            f'<path d="M462 688 C402 702 374 762 402 802 C424 804 456 762 472 718 Z" fill="{g_base}" stroke="{_INK}" stroke-width="4.6"/>'
            f'<path d="M450 708 C416 720 398 756 410 782 C428 778 446 746 458 720 Z" fill="{ear_in}" stroke="none"/>'
            f'<path d="M618 688 C678 702 706 762 678 802 C656 804 624 762 608 718 Z" fill="{g_base}" stroke="{_INK}" stroke-width="4.6"/>'
            f'<path d="M630 708 C664 720 682 756 670 782 C652 778 634 746 622 720 Z" fill="{ear_in}" stroke="none"/>'
            f'</g>'
        )
        head = (
            f'<g>'
            f'<path d="M460 660 C456 606 496 588 540 588 C584 588 624 606 620 660 '
            f'C620 718 614 780 596 836 C584 872 564 892 540 892 '
            f'C516 892 496 872 484 836 C466 780 460 718 460 660 Z" fill="{g_base}" stroke="{_INK}" stroke-width="5.0"/>'
            f'<path d="M482 676 Q540 652 598 676 Q586 748 540 808 Q494 748 482 676 Z" fill="{g_hi}" opacity="0.58" stroke="none"/>'
            # Muzzle & nostrils
            f'<path d="M494 812 Q540 794 586 812 Q588 866 540 886 Q492 866 494 812 Z" fill="{muzzle}" opacity="0.72" stroke="{_INK}" stroke-width="3.0"/>'
            f'<ellipse cx="520" cy="834" rx="5.2" ry="7.8" transform="rotate(-18 520 834)" fill="{nostril}" stroke="none"/>'
            f'<ellipse cx="560" cy="834" rx="5.2" ry="7.8" transform="rotate(18 560 834)" fill="{nostril}" stroke="none"/>'
            f'<path d="M514 862 Q540 874 566 862" fill="none" stroke="{_INK}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<path d="M522 886 Q540 924 558 886 Q540 894 522 886 Z" fill="{g_mid}" stroke="{_INK}" stroke-width="3.2"/>'
            # Vertical crimson tilak
            f'<path d="M540 632 L540 684" fill="none" stroke="{_IVORY_HI}" stroke-width="9.5" stroke-linecap="round"/>'
            f'<path d="M540 634 L540 682" fill="none" stroke="{_CRIMSON}" stroke-width="5.2" stroke-linecap="round"/>'
            f'<circle cx="540" cy="662" r="2.5" fill="{_GOLD_HI}" stroke="none"/>'
            + _goat_eye(496, 728, 17, 13.5, look_dir=0.4)
            + _goat_eye(584, 728, 17, 13.5, look_dir=-0.4)
            + f'</g>'
        )
        F.add("back", horns + ears)
        F.add("head", head)
        F.add("headwear", _goat_crown(540, 594, sc=0.94))


def daksha_goat(
    uid=None, em="humble", view="front", facing=None, pose="stand",
    arms=None, pose_dict=None, front_pose=None, front_pose_phase=0.5,
    combat_combo=None, combat_phase=0.5, arm_swings=None,
    hide_hand_weapon=False, blink=None, viseme=None, unarmed=False,
    halo=False, aura=None, **o,
):
    """Goat-headed Prajapati Daksha: warm-ivory/parchment sculpted goat muzzle & ears,
    ridged curved golden-brown ram/goat horns, vertical crimson tilak, expressive humble/tearful
    eyes, royal golden mukuta seated cleanly between the horns, anjali namaste or bowed posture,
    and matching crimson-gold Prajapati robes across front, 3/4, and side."""
    _ensure_weapons()
    v, fc = _resolve_view_facing(view, facing)
    kw = dict(o)
    kw.pop("halo", None)
    kw.pop("aura", None)
    pose_in = (pose or "stand").strip().lower()
    is_bow = pose_in in ("bow", "humble_bow", "namaste_bow")
    pose_val = "stand" if pose_in in ("namaste", "bow", "humble_bow", "namaste_bow") else pose
    raw_em = kw.pop("expression", em)
    base_em = _DAKSHA_GOAT_EM_MAP.get((raw_em or "humble").strip().lower(), raw_em)
    head_tilt = kw.pop("head_tilt", -10 if is_bow else -3)
    if arms is not None:
        base_arms = arms
    elif v == "side":
        base_arms = [Arm("L", 22, -95, hand="namaste"), Arm("R", 26, -95, hand="open")]
    else:
        base_arms = [Arm("L", 14, -105, hand="namaste"), Arm("R", 14, -105, hand="namaste")]
    fig_kw = dict(
        gender="male", pose=pose_val, skin="tan", hair="baldhead", hair_color="#442b1d",
        beard=None, face="oval", build=1.06, upper="bare", lower="dhoti", lower_color="#b5322a",
        trim=_GOLD_MID, headwear=None,
        jewelry=_nonfront_jewelry_cast(v, ("armlets", "bangles", "necklace")),
        expression=base_em, head_tilt=head_tilt, view=v, facing=fc, arms=base_arms,
    )
    fig_kw.update(kw)
    F = _apply_cast_figure(
        uid, fig_kw, uid_prefix="dkg",
        pose_dict=pose_dict, front_pose=front_pose, front_pose_phase=front_pose_phase,
        combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
        hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme,
        view=v, facing=fc, unarmed=unarmed, halo=halo, aura=aura, halo_col="#ffdf9e",
    )
    # Suppress human head/ears/hair/face before adding Prajapati robes and sculpted goat head
    for lyr in ("ears", "head", "head_fx", "hair", "face"):
        F.layers[lyr] = []
    _warrior_regalia_and_drape(
        F, dhoti_col="#b5322a", uttariya_col="#9c2424", zari_col=_GOLD_MID,
        gem_col=_CRIMSON, has_sash=True, sash_col="#7c1d22", has_quiver=False,
        tilak_col=_VERMILION, add_kundala=False, dhoti_style="standard", belt_style="standard",
    )
    # Clear human-forehead tilak added by _warrior_regalia_and_drape so goat tilak is clean
    F.layers["face"] = []
    _daksha_goat_head_svg(F, em_raw=raw_em)
    return F

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    element_sheet(out)
