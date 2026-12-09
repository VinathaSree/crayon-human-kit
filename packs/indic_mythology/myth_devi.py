"""myth_devi.py: Devi Mahatmya episode elements (Raktabija): Chandika (Durga), Kali/Chamunda, Raktabija, plus their weapons.
Built on the Figure engine like myth_gods.py. python3 myth_devi.py <outdir> -> devi_elements.svg"""
import sys, os, math, itertools
_SATI_UID_SEQ = itertools.count(1)
import crayon_human as ch
from crayon_human import Figure, Arm, scene, halo, PROPS, GOLD, GOLD_D, RED, limb_poly, _q
from myth_gods import mix

INK = "#2a1d3a"
# ---------------------------------------------------------------- weapons (origin = grip, up = -y)
# Museum-grade warm-crayon sculpted weapons: dual-tone bevels, watered Damascus steel, lotus hilts, damascene gold inlays, gem collars & warm-ivory (#f7e9c6) rim highlights
_IVORY = "#f7e9c6"
_STEEL_L = "#d6dce8"
_STEEL_M = "#a4aec2"
_STEEL_D = "#6c768e"
_STEEL_K = "#4e5870"
_GOLD_L = "#f5d882"
_CRIM = "#c0392b"
_CRIM_D = "#8a221c"
_TEAK = "#7a4a2a"
_TEAK_D = "#56321a"
_TEAK_L = "#b88248"

def khadga(f):    # Kali/Durga/Chamunda curved Chandrahasa sword: Damascus leaf-tip blade, dual bevel, lotus crossguard, ruby pommel
    return (
        # Sweeping forged Damascus steel blade with shaded bevel half, watered ripples, diagonal glint & honed warm-ivory edge
        f'<path d="M-13 -48 Q-34 -154 -8 -258 Q10 -308 46 -328 Q32 -276 36 -212 Q42 -122 15 -48 Z" fill="{_STEEL_L}" stroke-width="7.5"/>'
        f'<path d="M1 -52 Q-10 -150 10 -256 Q22 -294 42 -322 Q30 -272 34 -212 Q39 -124 13 -52 Z" fill="{_STEEL_D}" opacity=".42" stroke="none"/>'
        f'<path d="M-10 -96 Q10 -106 28 -92 M-14 -146 Q8 -158 30 -144 M-10 -198 Q12 -210 30 -196 M-2 -248 Q16 -260 32 -250" fill="none" stroke="{_STEEL_K}" stroke-width="2.6" opacity=".42"/>'
        f'<path d="M-21 -194 L33 -226 L34 -204 L-19 -172 Z" fill="{_IVORY}" opacity=".52" stroke="none"/>'
        f'<path d="M-1 -62 Q-14 -152 8 -254 Q18 -286 34 -308" fill="none" stroke="{_STEEL_K}" stroke-width="5"/>'
        f'<path d="M-9 -64 Q-25 -154 -4 -248 Q6 -284 26 -310" fill="none" stroke="{_IVORY}" stroke-width="4.8" opacity=".92" stroke-linecap="round"/>'
        # Damascene gold forte inlay at blade base
        f'<path d="M-11 -52 Q0 -76 12 -52 Q4 -62 -4 -62 Z" fill="{GOLD}" stroke="{INK}" stroke-width="3"/>'
        # Sculpted lotus-petal gold crossguard with ruby cabochon
        f'<path d="M-54 -40 Q-34 -72 0 -54 Q34 -72 54 -40 Q34 -24 0 -36 Q-34 -24 -54 -40 Z" fill="{GOLD}" stroke-width="7"/>'
        f'<path d="M-40 -44 Q-20 -60 0 -50 Q20 -60 40 -44" fill="none" stroke="{_IVORY}" stroke-width="4" opacity=".88"/>'
        f'<circle cx="0" cy="-44" r="8" fill="{RED}" stroke="{INK}" stroke-width="3.5"/><circle cx="-2.5" cy="-46.5" r="2.5" fill="{_IVORY}" stroke="none"/>'
        # Crimson-wrapped grip with chased gold rings
        f'<rect x="-11" y="-36" width="22" height="66" rx="7" fill="{_CRIM_D}" stroke-width="6"/>'
        f'<path d="M-11 -24 h22 M-11 -8 h22 M-11 8 h22 M-11 22 h22" stroke="{GOLD}" stroke-width="4.5"/>'
        f'<path d="M-6 -32 V24" stroke="{_CRIM}" stroke-width="3.5" opacity=".7"/>'
        # Sculpted lotus gold pommel with ruby cabochon
        f'<path d="M-26 42 Q-20 18 0 28 Q20 18 26 42 Q12 60 0 50 Q-12 60 -26 42 Z" fill="{GOLD}" stroke-width="6"/>'
        f'<path d="M-16 38 Q0 28 16 38" fill="none" stroke="{_IVORY}" stroke-width="3.5" opacity=".85"/>'
        f'<circle cy="40" r="7" fill="{RED}" stroke-width="3"/><circle cx="-2" cy="38" r="2" fill="{_IVORY}" stroke="none"/>'
    )

def dhanush_d(f):   # Royal Indian double-recurve bow (Kodanda/Sharnga): horn-and-gold recurve limbs, damascene inlays, lotus tips, ruby grip, taut string & broadhead arrow
    bow = (
        # Sculpted double-recurve horn & teak limbs (dark ink outline -> dark body -> warm belly -> damascene gold bands -> warm-ivory rim)
        f'<path d="M0 -224 Q46 -196 98 -164 Q138 -134 114 -78 Q138 -22 98 8 Q46 40 0 68" fill="none" stroke-width="28" stroke-linecap="round"/>'
        f'<path d="M0 -224 Q46 -196 98 -164 Q138 -134 114 -78 Q138 -22 98 8 Q46 40 0 68" fill="none" stroke="{_TEAK}" stroke-width="18" stroke-linecap="round"/>'
        f'<path d="M4 -216 Q48 -188 94 -158 Q128 -132 108 -78 Q128 -24 94 2 Q48 32 4 60" fill="none" stroke="{_TEAK_L}" stroke-width="6.5" opacity=".85" stroke-linecap="round"/>'
        f'<path d="M10 -208 Q50 -182 88 -154 Q118 -130 100 -78 Q118 -26 88 -2 Q50 26 10 52" fill="none" stroke="{_IVORY}" stroke-width="2.8" opacity=".75" stroke-linecap="round"/>'
        # Chased gold damascene bands along both recurve limbs
        f'<path d="M50 -192 L62 -176 M84 -168 L98 -154 M98 -2 L84 12 M62 20 L50 36" stroke="{GOLD}" stroke-width="7.5" stroke-linecap="round"/>'
        f'<path d="M52 -190 L61 -178 M86 -166 L96 -156 M96 0 L86 10 M61 22 L52 34" stroke="{_IVORY}" stroke-width="2.5" opacity=".85"/>'
        # Taut warm-ivory bowstring
        f'<path d="M0 -224 L0 68" stroke="#f3ead2" stroke-width="4.5"/>'
        # Sculpted lotus-bud gold limb tips (siyahs) with ruby gems
        f'<path d="M-12 -224 Q0 -254 12 -224 Q0 -212 -12 -224 Z" fill="{GOLD}" stroke-width="5.5"/><circle cy="-226" r="5" fill="{RED}" stroke-width="2.5"/>'
        f'<path d="M-12 68 Q0 98 12 68 Q0 56 -12 68 Z" fill="{GOLD}" stroke-width="5.5"/><circle cy="70" r="5" fill="{RED}" stroke-width="2.5"/>'
        # Chased lotus-collared gold grip block (seated at dx=65, dy=-78)
        f'<rect x="92" y="-108" width="34" height="60" rx="10" fill="{GOLD}" stroke-width="6.5"/>'
        f'<path d="M92 -94 h34 M92 -78 h34 M92 -62 h34" stroke="{GOLD_D}" stroke-width="4"/>'
        f'<path d="M98 -102 V-54" stroke="{_IVORY}" stroke-width="3.5" opacity=".82"/>'
        f'<circle cx="109" cy="-78" r="7" fill="{RED}" stroke="{INK}" stroke-width="3"/><circle cx="107" cy="-80" r="2.2" fill="{_IVORY}" stroke="none"/>'
    )
    arrow = (
        f'<path d="M0 -80 L-150 -80" stroke="{_TEAK}" stroke-width="7.5"/>'
        f'<path d="M-4 -82 L-144 -82" stroke="{_IVORY}" stroke-width="2.2" opacity=".75"/>'
        f'<path d="M-150 -80 l-28 -14 l6 14 l-6 14 Z" fill="{_STEEL_L}" stroke-width="5.5"/>'
        f'<path d="M-150 -80 l-24 -10 l4 10 Z" fill="{_IVORY}" opacity=".75" stroke="none"/>'
        f'<rect x="-152" y="-86" width="10" height="12" rx="2" fill="{GOLD}" stroke-width="3"/>'
        f'<path d="M-16 -80 l-18 -13 h-14 l12 13 l-12 13 h14 Z" fill="{_CRIM}" stroke-width="4"/>'
        f'<path d="M-36 -80 l-16 -11 h-12 l10 11 l-10 11 h12 Z" fill="{GOLD}" stroke-width="3.5"/>'
    )
    return bow + arrow

def dhanush(f):   # Unified royal recurve bow (same museum-grade Kodanda geometry & grip as dhanush_d)
    return dhanush_d(f)

def ghanta_d(f):    # Sculpted temple bronze-gold bell with shaded bevel, ruby girdle, lotus rim & Nandi-trishula finial
    return (
        f'<path d="M-62 24 Q-62 -72 0 -96 Q62 -72 62 24 Z" fill="{GOLD}" stroke-width="8"/>'
        f'<path d="M6 -92 Q54 -66 56 20 H10 Q28 -32 6 -92 Z" fill="{GOLD_D}" opacity=".45" stroke="none"/>'
        f'<path d="M-48 12 Q-48 -56 -8 -82" fill="none" stroke="{_IVORY}" stroke-width="7.5" opacity=".88" stroke-linecap="round"/>'
        f'<path d="M-54 -14 H54 M-58 6 H58" stroke="{GOLD_D}" stroke-width="5.5"/>'
        + "".join(f'<circle cx="{x}" cy="-28" r="5.5" fill="{RED}" stroke="{INK}" stroke-width="2.5"/><circle cx="{x - 1.5}" cy="-29.5" r="1.8" fill="{_IVORY}" stroke="none"/>' for x in (-34, -17, 0, 17, 34))
        + f'<path d="M-68 24 H68" stroke="{GOLD_D}" stroke-width="10" stroke-linecap="round"/>'
        + "".join(f'<path d="M{x - 9} 28 Q{x} 46 {x + 9} 28 Z" fill="{GOLD}" stroke-width="4"/>' for x in range(-54, 60, 18))
        + f'<path d="M0 -96 V-178" stroke-width="15"/><path d="M0 -96 V-178" stroke="{GOLD}" stroke-width="9"/>'
        + f'<path d="M-6 -114 h12 M-6 -132 h12 M-6 -150 h12" stroke="{GOLD_D}" stroke-width="4.5"/>'
        + f'<path d="M-24 -176 H24 Q16 -208 0 -208 Q-16 -208 -24 -176 Z" fill="{GOLD}" stroke-width="6"/>'
        + f'<path d="M-12 -196 Q0 -216 12 -196 M0 -208 V-224" fill="none" stroke="{GOLD}" stroke-width="5" stroke-linecap="round"/>'
        + f'<circle cy="-190" r="6" fill="{RED}" stroke-width="2.5"/><circle cx="-2" cy="-192" r="2" fill="{_IVORY}" stroke="none"/>'
        + f'<path d="M0 32 V54" stroke-width="5.5"/><circle cy="60" r="10" fill="{_TEAK}" stroke-width="4.5"/><circle cx="-3" cy="57" r="3" fill="{_IVORY}" opacity=".75" stroke="none"/>'
    )

def ghanta(f):    # Unified sculpted temple bell
    return ghanta_d(f)

def mudgara(f):   # (drawn 1.6x) Heavy faceted dark-steel mace with dual-bevel shading, gold-collared spikes & warm-ivory edge glints
    sp = "".join(
        f'<g transform="translate(0 -170) rotate({a} 0 0) translate(0 -52)">'
        f'<path d="M-12 0 L0 -32 L12 0 Z" fill="{_STEEL_D}" stroke-width="5"/>'
        f'<path d="M-8 -2 L0 -28 L0 -2 Z" fill="{_STEEL_L}" opacity=".7" stroke="none"/>'
        f'<rect x="-11" y="-5" width="22" height="7" rx="2" fill="{GOLD}" stroke-width="2.5"/></g>'
        for a in range(0, 360, 45)
    )
    return '<g transform="scale(1.6)">' + (
        f'<rect x="-9" y="-130" width="18" height="196" rx="5" fill="{_TEAK}" stroke-width="7"/>'
        f'<path d="M-4 -124 V58" stroke="{_TEAK_L}" stroke-width="4" opacity=".78"/>'
        f'<path d="M-10 -26 h20 M-10 18 h20 M-10 52 h20" stroke="{GOLD}" stroke-width="7"/>'
        f'<path d="M-54 -170 L-36 -226 L36 -226 L54 -170 L36 -114 L-36 -114 Z" fill="{_STEEL_D}" stroke-width="8"/>'
        f'<path d="M0 -224 L34 -224 L50 -170 L34 -116 L0 -116 Z" fill="{_STEEL_K}" opacity=".45" stroke="none"/>'
        f'<path d="M-32 -220 L-48 -170 L-32 -120" fill="none" stroke="{_IVORY}" stroke-width="6" opacity=".82" stroke-linecap="round"/>'
        f'<path d="M-34 -224 L34 -116 M34 -224 L-34 -116" stroke="{_STEEL_K}" stroke-width="4.5" opacity=".65"/>'
        f'<circle cy="-170" r="14" fill="{GOLD}" stroke-width="4.5"/><circle cy="-170" r="6" fill="{RED}" stroke-width="2.5"/>'
        + sp
        + f'<circle cy="70" r="12" fill="{GOLD}" stroke-width="5"/>'
    ) + '</g>'

def kapala(f):    # Sculpted ivory skull cup: warm curvature shading, chased ruby-and-pearl gold rim, deep garnet nectar & gold lotus base
    return (
        f'<path d="M-58 -22 Q-66 -98 0 -106 Q66 -98 58 -22 Q44 16 0 18 Q-44 16 -58 -22 Z" fill="#efe6cf" stroke-width="8"/>'
        f'<path d="M12 -100 Q58 -86 52 -22 Q40 10 4 14 Q34 -12 36 -56 Q34 -84 12 -100 Z" fill="#cbbd9c" opacity=".65" stroke="none"/>'
        f'<path d="M-44 -30 Q-48 -80 -8 -94" fill="none" stroke="{_IVORY}" stroke-width="7.5" opacity=".88" stroke-linecap="round"/>'
        f'<ellipse cy="-72" rx="54" ry="16" fill="{GOLD}" stroke-width="7"/>'
        f'<ellipse cy="-70" rx="43" ry="10.5" fill="#7e1218" stroke-width="4"/>'
        f'<ellipse cx="-14" cy="-73" rx="17" ry="3.8" fill="#d9565a" opacity=".85" stroke="none"/>'
        + "".join(f'<circle cx="{x}" cy="-76" r="5.2" fill="{RED}" stroke="{INK}" stroke-width="2.8"/><circle cx="{x - 1.5}" cy="-77.5" r="1.6" fill="{_IVORY}" stroke="none"/>' for x in (-40, -20, 0, 20, 40))
        + f'<path d="M-16 -2 l5 18 M0 2 l0 18 M16 -2 l-5 18" stroke="#b0a280" stroke-width="4.5"/>'
        + f'<path d="M-24 14 Q0 28 24 14 Q14 26 0 28 Q-14 26 -24 14 Z" fill="{GOLD}" stroke-width="4.5"/>'
        + f'<path d="M44 -66 q6 20 -2 40 q-2 8 -6 2" fill="#a82424" stroke-width="3"/>'
    )

def rakshasa_head(f):  # severed demon head held by the topknot: bronze-red skin, closed eyes, tusks, matted hair, blood
    return ('<path d="M0 -8 V-54" stroke="#261b28" stroke-width="10"/><path d="M-12 -46 Q0 -70 12 -46 Z" fill="#261b28" stroke-width="5"/>'
            '<path d="M-46 22 Q-56 -34 0 -48 Q56 -34 46 22 Q32 76 0 82 Q-32 76 -46 22 Z" fill="#b0603c" stroke-width="8"/>'
            '<path d="M-44 4 Q-38 -40 0 -46 Q38 -40 44 4 Q30 -16 0 -18 Q-30 -16 -44 4 Z" fill="#261b28" stroke-width="5"/><path d="M-36 -2 Q-30 -34 -10 -42" fill="none" stroke="#5a5470" stroke-width="5" opacity=".7"/>'
            f'<path d="M-30 20 q10 -9 20 0 M10 20 q10 -9 20 0" fill="none" stroke-width="6"/><path d="M-6 34 l-3 14 q3 5 6 0 Z M6 34 l3 14 q-3 5 -6 0 Z" fill="{_IVORY}" stroke-width="3"/>'
            '<path d="M-22 54 q22 12 44 0" fill="none" stroke-width="6"/><path d="M-24 40 q-14 -6 -22 4 M24 40 q14 -6 22 4" fill="none" stroke="#261b28" stroke-width="7"/>'
            '<path d="M-10 80 q-3 16 1 28 M8 78 q3 14 -1 24" fill="none" stroke="#a82424" stroke-width="8"/><circle cx="-9" cy="112" r="5" fill="#a82424" stroke="none"/>')

def khatvanga(f):  # Ornate skull-topped tantric staff: chased gold lotus collar, shaded ivory cranium, crimson-gold streamers & honed steel trident finial
    return (
        f'<rect x="-7.5" y="-258" width="15" height="346" rx="5" fill="{_TEAK_D}" stroke-width="7"/>'
        f'<path d="M-3 -248 V78" stroke="{_TEAK_L}" stroke-width="3.8" opacity=".78"/>'
        + "".join(f'<path d="M-9 {y} h18" stroke="{GOLD}" stroke-width="7"/><path d="M-6 {y - 2} h12" stroke="{_IVORY}" stroke-width="2" opacity=".7"/>' for y in (-220, -140, -60, 20))
        + f'<path d="M-7 -238 Q-50 -212 -30 -154 M7 -238 Q52 -208 36 -148" fill="none" stroke="{_CRIM}" stroke-width="8" stroke-linecap="round"/>'
        + f'<path d="M-9 -234 Q-44 -212 -28 -164 M9 -234 Q46 -208 34 -158" fill="none" stroke="{GOLD}" stroke-width="2.6" stroke-linecap="round"/>'
        + f'<path d="M-24 -256 Q-18 -272 0 -264 Q18 -272 24 -256 L18 -240 H-18 Z" fill="{GOLD}" stroke-width="6"/>'
        + f'<circle cy="-252" r="5.5" fill="{RED}" stroke-width="2.5"/>'
        + f'<path d="M-30 -268 Q-36 -322 0 -332 Q36 -322 30 -268 Q18 -252 0 -252 Q-18 -252 -30 -268 Z" fill="#efe6cf" stroke-width="7"/>'
        + f'<path d="M8 -328 Q30 -314 26 -268 Q16 -256 2 -254 Q18 -276 16 -306 Z" fill="#cbbd9c" opacity=".6" stroke="none"/>'
        + f'<path d="M-21 -278 Q-23 -312 -4 -322" fill="none" stroke="{_IVORY}" stroke-width="5.2" opacity=".86" stroke-linecap="round"/>'
        + f'<ellipse cx="-11" cy="-294" rx="6.5" ry="7.5" fill="{INK}" stroke="none"/><ellipse cx="11" cy="-294" rx="6.5" ry="7.5" fill="{INK}" stroke="none"/>'
        + f'<path d="M-3 -279 L0 -286 L3 -279 Z" fill="{INK}" stroke="none"/><path d="M-12 -264 h24 M-6 -268 v8 M0 -268 v8 M6 -268 v8" stroke="{INK}" stroke-width="3"/>'
        + f'<path d="M-24 -340 Q-22 -318 0 -326 Q22 -318 24 -340" fill="none" stroke="{GOLD}" stroke-width="7" stroke-linecap="round"/>'
        + f'<path d="M0 -326 L-5 -352 L0 -378 L5 -352 Z M-20 -336 L-26 -362 L-14 -344 Z M20 -336 L26 -362 L14 -344 Z" fill="{_STEEL_L}" stroke-width="4.5"/>'
        + f'<path d="M-8 88 L0 116 L8 88 Z" fill="{GOLD}" stroke-width="5"/>'
    )

def pasha(f):     # Yama/Kali braided war noose: multi-strand hemp twist, chased gold ruby clasp, forged iron ring & flared tassel
    loop = "M0 -30 Q-96 -40 -92 -128 Q-86 -216 0 -214 Q90 -212 92 -128 Q94 -50 20 -38"
    twist = lambda d, w, c, da: f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-dasharray="{da}" stroke-linecap="butt"/>'
    return ('<g transform="translate(0 20) scale(.8)">' + _pasha_body(loop, twist, GOLD) + '</g>')
def _pasha_body(loop, twist, GOLD):
    return (f'<path d="{loop}" fill="none" stroke-width="28"/><path d="{loop}" fill="none" stroke="#8a4a2a" stroke-width="18"/>'
            + twist(loop, 18, "#c98a4a", "6 11") + twist(loop, 6, _IVORY, "4 13")
            + f'<path d="M20 -38 Q60 -20 40 30 Q30 70 52 110" fill="none" stroke-width="22"/><path d="M20 -38 Q60 -20 40 30 Q30 70 52 110" fill="none" stroke="#8a4a2a" stroke-width="14"/>'
            + twist("M20 -38 Q60 -20 40 30 Q30 70 52 110", 14, "#c98a4a", "5 9")
            + '<path d="M42 108 l-10 28 M52 112 l0 32 M62 108 l10 28" stroke="#8a4a2a" stroke-width="6.5" stroke-linecap="round"/>'
            + f'<rect x="-24" y="-54" width="48" height="32" rx="10" fill="{GOLD}" stroke-width="7"/>'
            + f'<path d="M-16 -48 H12" stroke="{_IVORY}" stroke-width="4.5" opacity=".85"/>'
            + f'<circle cy="-38" r="6" fill="{RED}" stroke-width="2.5"/>'
            + f'<circle cy="-64" r="14" fill="none" stroke="{_STEEL_M}" stroke-width="8"/><path d="M-10 -70 A12 12 0 0 1 8 -72" fill="none" stroke="{_IVORY}" stroke-width="3.2" opacity=".85"/>')
PROPS.update(pasha=pasha)
PROPS.update(khadga=khadga, dhanush=dhanush, ghanta=ghanta, mudgara=mudgara, kapala=kapala, rakshasa_head=rakshasa_head, khatvanga=khatvanga)


# ---------------------------------------------------------------- detailed museum-grade deity weapons (dual-bevel steel, lotus collars, damascene gold, warm-ivory rims)
def trishula_d(f):   # Museum-grade Pinaka/Shiva/Durga trident: wrapped teak shaft, chased gold ferrules, lotus ruby collar, dual-bevel Damascus steel prongs & crimson-gold tassel
    def _prong(dx, h, w):
        top = -300 - h
        mid = -300 - h * 0.58
        return (
            f'<path d="M{dx - w} -300 Q{dx - w - 9} {mid:.0f} {dx} {top} Q{dx + w + 9} {mid:.0f} {dx + w} -300 Z" fill="{_STEEL_L}" stroke-width="7.2"/>'
            f'<path d="M{dx} -302 V{top + 4} Q{dx + w + 7} {mid:.0f} {dx + w - 2} -302 Z" fill="{_STEEL_D}" opacity=".42" stroke="none"/>'
            f'<path d="M{dx} -310 V{top + 22}" stroke="{_STEEL_K}" stroke-width="4.6"/>'
            f'<path d="M{dx - w + 4} -312 Q{dx - w - 1} {mid:.0f} {dx - 2} {top + 18}" fill="none" stroke="{_IVORY}" stroke-width="4.4" opacity=".92" stroke-linecap="round"/>'
            f'<path d="M{dx - w + 3} {-300 - h * 0.35:.0f} Q{dx} {-300 - h * 0.42:.0f} {dx + w - 3} {-300 - h * 0.35:.0f}" fill="none" stroke="{_STEEL_K}" stroke-width="2.4" opacity=".45"/>'
        )
    return (
        # Sculpted teak shaft with warm woodgrain sheen & chased gold ferrule rings
        f'<rect x="-8.5" y="-300" width="17" height="422" rx="5" fill="{_TEAK}" stroke-width="7"/>'
        f'<path d="M-3.5 -290 V112" stroke="{_TEAK_L}" stroke-width="4.2" opacity=".82"/>'
        + "".join(f'<rect x="-11" y="{y - 5}" width="22" height="10" rx="3" fill="{GOLD}" stroke-width="4"/><path d="M-7 {y - 2} H7" stroke="{_IVORY}" stroke-width="2" opacity=".75"/>' for y in (-160, -40, 20, 82))
        # Curved damascene gold-inlaid outer yoke
        + f'<path d="M-66 -318 Q-66 -246 0 -246 Q66 -246 66 -318" fill="none" stroke-width="18" stroke-linecap="round"/>'
        + f'<path d="M-66 -318 Q-66 -246 0 -246 Q66 -246 66 -318" fill="none" stroke="{GOLD}" stroke-width="10" stroke-linecap="round"/>'
        + f'<path d="M-60 -312 Q-56 -254 0 -254 Q56 -254 60 -312" fill="none" stroke="{_IVORY}" stroke-width="3" opacity=".82"/>'
        # Three sculpted Damascus leaf-shaped prongs
        + _prong(-66, 156, 15) + _prong(66, 156, 15) + _prong(0, 220, 19)
        # Sculpted lotus-petal gold collar with ruby cabochon
        + f'<path d="M-28 -296 Q-18 -314 0 -304 Q18 -314 28 -296 L22 -260 Q0 -250 -22 -260 Z" fill="{GOLD}" stroke-width="6"/>'
        + f'<path d="M-18 -294 Q0 -286 18 -294" fill="none" stroke="{_IVORY}" stroke-width="3.2" opacity=".85"/>'
        + f'<circle cy="-280" r="8.5" fill="{RED}" stroke-width="3.5"/><circle cx="-2.5" cy="-282.5" r="2.6" fill="{_IVORY}" stroke="none"/>'
        # Knotted crimson-and-gold silk tassel
        + f'<path d="M12 -252 Q44 -222 22 -166 M12 -252 Q56 -228 44 -176" fill="none" stroke="{_CRIM}" stroke-width="8" stroke-linecap="round"/>'
        + f'<path d="M14 -248 Q42 -220 24 -174 M14 -248 Q52 -226 42 -182" fill="none" stroke="{GOLD}" stroke-width="2.5" stroke-linecap="round"/>'
        + f'<circle cx="22" cy="-164" r="7.5" fill="{GOLD}" stroke-width="3.5"/><circle cx="44" cy="-174" r="7.5" fill="{GOLD}" stroke-width="3.5"/>'
        # Faceted gold butt-spike
        + f'<path d="M-10 120 L0 154 L10 120 Z" fill="{GOLD}" stroke-width="5.5"/><path d="M0 122 V148" stroke="{_IVORY}" stroke-width="2.5" opacity=".8"/>'
    )

def chakra_d(f):    # Museum-grade Sudarshana Chakra: 24 alternating honed-steel & golden flame blades, beaded gold rim, 12 lotus spokes, ruby cabochon nave
    teeth = "".join(
        f'<path d="M-9 -78 L0 -110 L9 -78 Z" transform="rotate({i * 15})" fill="{_STEEL_L if i % 2 == 0 else _GOLD_L}" stroke-width="4"/>'
        f'<path d="M0 -78 L0 -106 L7 -78 Z" transform="rotate({i * 15})" fill="{_STEEL_D if i % 2 == 0 else GOLD_D}" opacity=".42" stroke="none"/>'
        for i in range(24)
    )
    spokes = "".join(
        f'<path d="M0 0 L0 -58" transform="rotate({i * 30})" stroke="{GOLD_D}" stroke-width="5"/>'
        f'<path d="M-5 -20 L0 -58 L5 -20 Z" transform="rotate({i * 30})" fill="{GOLD}" stroke-width="3"/>'
        f'<path d="M-2 -24 L0 -52 L0 -24 Z" transform="rotate({i * 30})" fill="{_IVORY}" opacity=".75" stroke="none"/>'
        for i in range(12)
    )
    beads = "".join(
        f'<circle cx="{63 * math.cos(math.radians(a)):.1f}" cy="{63 * math.sin(math.radians(a)):.1f}" r="3.2" fill="{_IVORY}" stroke="{GOLD_D}" stroke-width="1.5"/>'
        for a in range(0, 360, 30)
    )
    return (
        f'<g transform="translate(0 -92)">{teeth}'
        f'<circle r="82" fill="{_STEEL_M}" stroke-width="7"/>'
        f'<circle r="72" fill="{GOLD}" stroke-width="6"/>'
        f'<circle r="56" fill="#f7e2a4" stroke-width="5"/>{spokes}{beads}'
        f'<circle r="24" fill="{GOLD}" stroke-width="6"/><circle r="17" fill="{GOLD_D}" opacity=".45" stroke="none"/>'
        f'<circle r="12" fill="{RED}" stroke-width="4"/><circle cx="-4" cy="-4" r="3.8" fill="{_IVORY}" opacity=".9" stroke="none"/>'
        f'<path d="M-64 -34 A74 74 0 0 1 -12 -72" fill="none" stroke="{_IVORY}" stroke-width="7" opacity=".85" stroke-linecap="round"/>'
        f'<path d="M22 68 A74 74 0 0 1 66 28" fill="none" stroke="{_IVORY}" stroke-width="4.5" opacity=".65" stroke-linecap="round"/></g>'
    )

def shankha_d(f):   # Museum-grade Panchajanya sacred conch: sculpted ivory spiral, golden growth ribs, shaded coral lip, ruby-set gold mouthpiece & crimson tassel
    ribs = "".join(
        f'<path d="M{-10 + i * 12} {-40 - i * 4} Q{-6 + i * 12} {-90 - i * 6} {10 + i * 12} {-132 - i * 6}" fill="none" stroke="#c8b088" stroke-width="4.2" opacity=".85"/>'
        for i in range(5)
    )
    return (
        f'<g transform="translate(0 -20)">'
        f'<path d="M-52 -10 Q-72 -82 -10 -134 Q42 -174 72 -122 Q88 -70 52 -10 Q20 32 -52 -10 Z" fill="#f5ecd8" stroke-width="8"/>'
        f'<path d="M22 -148 Q64 -128 76 -76 Q68 -24 40 4 Q20 20 -6 18 Q36 -16 46 -70 Q46 -116 22 -148 Z" fill="#d4c2a0" opacity=".55" stroke="none"/>'
        f'<path d="M-42 -20 Q-56 -82 -4 -124 Q32 -152 58 -120" fill="none" stroke="{_IVORY}" stroke-width="7.5" opacity=".92" stroke-linecap="round"/>'
        + ribs
        + f'<path d="M-52 -10 Q-72 22 -40 36 Q-8 42 22 24 Q-20 10 -52 -10 Z" fill="#e59d94" stroke-width="7"/>'
        + f'<path d="M-44 8 Q-24 28 10 22" fill="none" stroke="#b8645e" stroke-width="5.5"/>'
        + f'<path d="M60 -138 Q86 -164 72 -188 L50 -178 Q60 -158 44 -146 Z" fill="{GOLD}" stroke-width="6"/>'
        + f'<circle cx="64" cy="-164" r="5" fill="{RED}" stroke-width="2.5"/><circle cx="62.5" cy="-165.5" r="1.6" fill="{_IVORY}" stroke="none"/>'
        + f'<path d="M72 -186 Q82 -216 98 -228" fill="none" stroke="{_CRIM}" stroke-width="7.5" stroke-linecap="round"/>'
        + f'<circle cx="99" cy="-229" r="7.5" fill="{GOLD}" stroke-width="3.5"/></g>'
    )

def padma_d(f):     # Museum-grade sculpted sacred lotus: 3 tiers of pointed veined petals, warm-ivory rim glints, jeweled golden stamen crown & leafy stem
    def _tier(n, w, h, col, rot0):
        out = []
        for i in range(n):
            ang = rot0 + i * 360.0 / n
            out.append(
                f'<g transform="rotate({ang:.0f} 0 0)">'
                f'<path d="M0 -8 Q{-w} {-h * 0.45:.0f} 0 {-h} Q{w} {-h * 0.45:.0f} 0 -8 Z" fill="{col}" stroke-width="5"/>'
                f'<path d="M0 -14 V{-h * 0.78:.0f}" stroke="#c96e90" stroke-width="2.6" opacity=".65"/>'
                f'<path d="M{-w * 0.42:.0f} {-h * 0.48:.0f} Q{-w * 0.2:.0f} {-h * 0.72:.0f} -2 {-h * 0.88:.0f}" fill="none" stroke="{_IVORY}" stroke-width="2.8" opacity=".78"/>'
                f'</g>'
            )
        return "".join(out)
    return (
        f'<path d="M0 62 Q8 0 0 -20" fill="none" stroke-width="14"/><path d="M0 62 Q8 0 0 -20" fill="none" stroke="#5c8e42" stroke-width="8.5"/>'
        f'<path d="M4 30 Q52 8 72 40 Q34 54 4 30 Z" fill="#73a454" stroke-width="6"/><path d="M8 30 Q40 26 64 38" fill="none" stroke="#3f6a2a" stroke-width="3.2"/>'
        f'<g transform="translate(0 -58)">'
        + _tier(8, 24, 102, "#e894b2", 22)
        + _tier(6, 21, 88, "#f3b6cc", 0)
        + _tier(5, 17, 68, "#f9d6e2", 36)
        + f'<circle r="18" fill="{GOLD}" stroke-width="5.5"/><circle r="11" fill="#f5d882" stroke="none"/>'
        + "".join(f'<circle cx="{15 * math.cos(a):.1f}" cy="{15 * math.sin(a):.1f}" r="3.6" fill="#c47e1c" stroke="{INK}" stroke-width="1.5"/>' for a in [i * math.pi * 2 / 8 for i in range(8)])
        + '</g>'
    )

PROPS.update(trishula_d=trishula_d, chakra_d=chakra_d, shankha_d=shankha_d, padma_d=padma_d, dhanush_d=dhanush_d, ghanta_d=ghanta_d)
import crayon_human as _ch
_ch.GRIP.update(ghanta_d=dict(dy=-130),                                    # held by the handle (the bell stop), bell hangs below the fist
                ghanta=dict(dy=-130),
                chakra_d=dict(style="point", scale=.95, dy=0, tip=96),       # sudarshana balanced on the raised index finger
                dhanush_d=dict(dx=0, dy=0, mirror=True),                     # bow riser is centered at (0,0) in weapon_archery
                dhanush=dict(dx=0, dy=0, mirror=True),
                dhanush_bare=dict(dx=0, dy=0, mirror=True),
                bana=dict(scale=.62, dy=-20, mirror=True))

# ---------------------------------------------------------------- the beings
CHANDIKA_SK = dict(base="#f2c98e", mid="#f7d6a2", light="#fff0cf", shade="#d49a5a", edge="#dba466")
KALI_SK = dict(base="#34406c", mid="#3d4a7a", light="#5c6c9c", shade="#212a4c", edge="#27315a")
RAKTA_SK = dict(base="#b0603c", mid="#bd6c46", light="#d08a60", shade="#7e3e24", edge="#8a4629")

def _arm_pairs(weapons):
    """weapons: list of (hold, upper, fore, dy) per arm, alternating L/R"""
    return [Arm("L" if i % 2 == 0 else "R", u, fo, hand="fist" if h else "open", hold=h, dy=dy) for i, (h, u, fo, dy) in enumerate(weapons)]

def _norm_view(view):
    _raw = str(view or "front").strip().lower().replace("-", "_").replace(" ", "_")
    if _raw in ("high_angle_40", "40", "40deg", "high_angle", "high40"):
        return "high_angle_40"
    if _raw in ("birdseye_60", "birdseye", "60", "60deg", "overhead", "top_down", "topdown"):
        return "birdseye_60"
    if not view:
        return "front"
    vn = str(view).strip().lower().replace("-", "_").replace("/", "_")
    if vn in ("3_4", "34", "three_quarter", "threequarter", "3_4_left", "3_4_right", "three_quarter_left", "three_quarter_right", "tq_left", "tq_right"):
        return "three_quarter"
    if vn in ("side", "profile", "side_left", "side_right", "profile_left", "profile_right"):
        return "side"
    return "front"

def _resolve_view_facing(view, facing):
    v = _norm_view(view)
    if facing is None:
        vn = str(view or "").strip().lower().replace("-", "_").replace("/", "_")
        fc = -1 if vn.endswith("_left") else 1
    else:
        fc = -1 if int(facing) < 0 else 1
    return v, fc


# ---------------------------------------------------------------- front_pose & arm/leg override engine
def _clone_arm(a, **updates):
    """Clone a crayon_human.Arm with optional field updates."""
    side = updates.pop("side", "L" if a.sd < 0 else "R")
    kw = dict(
        upper=a.upper, fore=a.fore, ul=a.ul, fl=a.fl,
        hand=a.hand, hold=a.hold, hold_angle=a.hold_angle,
        dy=a.dy, hold_dy=a.hold_dy, hold_dx=a.hold_dx, back=a.back,
    )
    kw.update(updates)
    return Arm(side, **kw)

def _spec_item_to_arm(idx, item):
    """Convert either an Arm instance or a myth_shakti tuple spec into an Arm."""
    if isinstance(item, Arm):
        return _clone_arm(item)
    h, u, fo, dy = item[:4]
    hand = item[4] if len(item) > 4 else ("fist" if h else "open")
    kw = dict(item[5]) if len(item) > 5 else {}
    side = kw.pop("side", "L" if idx % 2 == 0 else "R")
    return Arm(side, u, fo, hand=hand, hold=h, dy=dy, **kw)

def _arm_to_shakti_spec(a):
    """Convert a crayon_human.Arm into myth_shakti's (hold, u, fo, dy, hand, kw) tuple."""
    kw = dict(ul=a.ul, fl=a.fl, hold_angle=a.hold_angle, hold_dy=a.hold_dy, hold_dx=a.hold_dx, back=a.back)
    return (a.hold, a.upper, a.fore, a.dy, a.hand, kw)

def _apply_dict_override(arm, ov):
    """Apply a dict or Arm override to an existing Arm while preserving held weapon unless overridden."""
    if isinstance(ov, Arm):
        upd = dict(upper=ov.upper, fore=ov.fore, ul=ov.ul, fl=ov.fl, dy=ov.dy)
        if ov.hold is not None:
            upd.update(hold=ov.hold, hand=ov.hand, hold_angle=ov.hold_angle, hold_dx=ov.hold_dx, hold_dy=ov.hold_dy)
        elif arm.hold is None:
            upd["hand"] = ov.hand
        return _clone_arm(arm, **upd)
    if isinstance(ov, dict):
        allowed = ("upper", "fore", "ul", "fl", "hand", "hold", "hold_angle", "dy", "hold_dy", "hold_dx", "back")
        upd = {k: ov[k] for k in allowed if k in ov}
        return _clone_arm(arm, **upd)
    return _clone_arm(arm)

def _transfer_pose_arms(base_arms, override, primary_indices=(0, 1), replace_arms=False, secondary_boost=1.0, tilt=0.0):
    """Merge Arm list, tuple spec list, or dict overrides onto base_arms without dropping weapons.

    - If override is None: returns cloned base_arms.
    - If override is a dict: keys may be 'L'/'R' (mapped to primary_indices) or integer indices.
    - If override is a list/tuple:
        * If replace_arms=True: returns converted override arms verbatim.
        * If all items are tuple specs (not Arm): returns converted tuple specs verbatim (legacy shakti compatibility).
        * If items are Arm objects:
            - If len(override) == len(base_arms) and any(a.hold is not None for a in override):
              caller explicitly constructed weapon-bearing arms (e.g. raktabija_variants) -> use them directly.
            - Otherwise transfer kinematics (upper, fore, ul, fl, dy, hold_angle dynamics) onto
              primary_indices (preserving canon held weapons) and add subtle dynamic secondary
              motion to extra multi-arms!
    """
    out = [_clone_arm(a) for a in base_arms]
    if override is None:
        return out

    if isinstance(override, dict):
        pL, pR = primary_indices
        for k, v in override.items():
            if k in ("L", "l", "left") and 0 <= pL < len(out):
                out[pL] = _apply_dict_override(out[pL], v)
            elif k in ("R", "r", "right") and 0 <= pR < len(out):
                out[pR] = _apply_dict_override(out[pR], v)
            elif isinstance(k, int) and 0 <= k < len(out):
                out[k] = _apply_dict_override(out[k], v)
        return out

    seq = list(override)
    if not seq:
        return out

    has_arm_objs = any(isinstance(x, Arm) for x in seq)
    if replace_arms or (not has_arm_objs):
        return [_spec_item_to_arm(i, x) for i, x in enumerate(seq)]

    pose_arms = [_spec_item_to_arm(i, x) for i, x in enumerate(seq)]
    # If caller passed a full matching arm set with explicit weapons (e.g., raktabija_variants), keep it verbatim
    if len(pose_arms) == len(out) and any(a.hold is not None for a in pose_arms):
        return pose_arms

    # Map pose arms by side (L / R)
    pose_by_side = {}
    for pa in pose_arms:
        side_k = "L" if pa.sd < 0 else "R"
        pose_by_side.setdefault(side_k, []).append(pa)

    pL, pR = primary_indices
    # Transfer kinematics to primary combat arms while preserving held weapons
    for side_k, target_idx in (("L", pL), ("R", pR)):
        if side_k in pose_by_side and 0 <= target_idx < len(out):
            pa = pose_by_side[side_k][0]
            ca = out[target_idx]
            # Compute dynamic weapon tilt from forearm swing so weapons track strikes naturally
            u_new, f_new, ul_new, fl_new = pa.upper, pa.fore, pa.ul, pa.fl
            d_fore = (f_new - ca.fore) * 0.28
            new_hold_angle = ca.hold_angle + max(-32.0, min(32.0, d_fore * (-1 if ca.sd < 0 else 1)))
            # Prevent long held weapons from colliding with the character's own face/chest on tight inward fist folds
            _long_weapons = {"trishula_d", "khadga", "vel", "bhala", "pattisha", "maha_khadga", "khatvanga", "gada", "dhanush_bare", "dhanush_d"}
            eff_hold = pa.hold if pa.hold is not None else ca.hold
            if eff_hold in _long_weapons and len(out) > 2:
                if u_new < 12.0 and f_new < -105.0:
                    # Foreshortened inward thrust -> heroic forward-outward slash clear of face
                    u_new, f_new = 56.0, 114.0
                    ul_new, fl_new = max(172.0, ul_new), max(164.0, fl_new)
                    new_hold_angle = (36.0 if ca.sd > 0 else -36.0)
                elif f_new < -25.0:
                    # Cross-body fold with long polearm -> dynamic angled forward lunge thrust
                    u_new = max(u_new, 58.0)
                    f_new = 18.0
                    new_hold_angle = (-30.0 if ca.sd < 0 else 30.0)
            upd = dict(
                upper=round(u_new, 2),
                fore=round(f_new, 2),
                ul=round(ul_new, 2),
                fl=round(fl_new, 2),
                dy=pa.dy,
                hold_angle=round(new_hold_angle, 2) if ca.hold else pa.hold_angle,
            )
            if pa.hold is not None:
                upd.update(hold=pa.hold, hand=pa.hand, hold_dx=pa.hold_dx, hold_dy=pa.hold_dy)
            elif ca.hold is None:
                upd["hand"] = pa.hand
            out[target_idx] = _clone_arm(ca, **upd)

    # If extra arms exist (multi-armed goddesses), add dynamic secondary follow-through motion
    if len(out) > 2 and secondary_boost > 0:
        # Measure primary swing magnitude for sympathetic mandorla motion
        swing_l = (out[pL].upper - base_arms[pL].upper) if 0 <= pL < len(out) else 0.0
        swing_r = (out[pR].upper - base_arms[pR].upper) if 0 <= pR < len(out) else 0.0
        for idx, ca in enumerate(out):
            if idx in (pL, pR):
                continue
            sw = swing_l if ca.sd < 0 else swing_r
            # Subtle outward/upward dynamic flare + torso-tilt counterbalance
            du = max(-18.0, min(18.0, sw * 0.14 + (tilt or 0.0) * (0.9 if ca.sd > 0 else -0.9))) * secondary_boost
            df = max(-22.0, min(22.0, sw * 0.16)) * secondary_boost
            out[idx] = _clone_arm(
                ca,
                upper=round(ca.upper + du, 2),
                fore=round(ca.fore + df, 2),
                hold_angle=round(ca.hold_angle + (du * 0.35 if ca.hold else 0.0), 2),
            )
    return out

def _extract_front_pose(front_pose, front_pose_phase, o, view):
    """Fetch front_pose_engine kinematics when front_pose is provided, merging non-arm params into o."""
    if not front_pose:
        return None
    import front_pose_engine as fpe
    params = fpe.front_pose_params(front_pose, front_pose_phase)
    pose_arms = params.get("arms")
    # Merge kinematic / facial / sway parameters without clobbering explicit user kwargs
    for k in ("legs", "tilt", "head_tilt", "head_nod_dy", "brow_dy", "gaze", "lid",
              "hair_sway", "cloth_sway", "pallu_sway", "neck_sway", "jewel_sway", "stance"):
        if k in params and params[k] is not None:
            o.setdefault(k, params[k])
    return pose_arms




_POSE_DICT_BODY_KEYS = (
    "legs", "leg_overrides", "tilt", "head_tilt", "head_nod_dy", "brow_dy",
    "gaze", "lid", "blink", "mouth", "mouth_open", "mouth_width",
    "hair_sway", "cloth_sway", "pallu_sway", "neck_sway", "jewel_sway",
    "stance", "pose", "fx", "eye_pop", "braid_sway", "arm_overrides",
)

def _apply_universal_pose_args(o, em, view, facing, pose_dict=None, viseme=None, blink=None):
    """Unpack universal pose_dict, viseme, and blink cleanly without ever raising TypeError on extra keys.
    Returns (pose_dict_arms, em, view, facing)."""
    pd_arms = None
    if isinstance(pose_dict, dict):
        o.setdefault("pose_dict", pose_dict)
        if "arms" in pose_dict and pose_dict["arms"] is not None:
            pd_arms = pose_dict["arms"]
        if "arm_overrides" in pose_dict and pose_dict["arm_overrides"] is not None:
            o.setdefault("arm_overrides", pose_dict["arm_overrides"])
        if "view" in pose_dict and pose_dict["view"] is not None and view == "front":
            view = _norm_view(pose_dict["view"])
        if "facing" in pose_dict and pose_dict["facing"] is not None and facing == 1:
            facing = 1 if int(pose_dict["facing"]) >= 0 else -1
        for k in _POSE_DICT_BODY_KEYS:
            if k in pose_dict and pose_dict[k] is not None:
                if k == "legs" and isinstance(o.get("legs"), dict) and isinstance(pose_dict[k], dict):
                    merged = dict(pose_dict[k])
                    merged.update(o["legs"])
                    o["legs"] = merged
                else:
                    o.setdefault(k, pose_dict[k])
        pd_em = pose_dict.get("expression") or pose_dict.get("em")
        if pd_em and em == "calm":
            em = pd_em
        pd_vis = pose_dict.get("viseme")
        if pd_vis and viseme is None:
            viseme = pd_vis
        if "blink" in pose_dict and pose_dict["blink"] is not None and blink is None:
            blink = pose_dict["blink"]

    if viseme is not None:
        v_str = str(viseme).strip().lower()
        if v_str:
            o["mouth"] = v_str
    if blink is not None:
        o["blink"] = max(0.0, min(1.0, float(blink)))
    return pd_arms, em, view, facing


def _match_weapon_token(hold_name, token):
    """Match weapon hide specifier against an Arm.hold name (exact, prefix, or canonical substring)."""
    if not hold_name:
        return False
    h = str(hold_name).strip().lower()
    t = str(token).strip().lower().replace("-", "_").replace(" ", "_")
    if not t:
        return False
    if h == t or h.startswith(t + "_") or t in h:
        return True
    aliases = {
        "trident": "trishula",
        "sword": "khadga",
        "discus": "chakra",
        "bow": "dhanush",
        "arrow": "bana",
        "conch": "shankha",
        "bell": "ghanta",
        "lotus": "padma",
        "mace": "mudgara",
    }
    canon = aliases.get(t)
    return bool(canon and (h == canon or h.startswith(canon + "_") or canon in h))


def _is_all_hide_devi(val):
    return val is True or (isinstance(val, str) and val.strip().lower() in ("all", "both"))


def _resolve_unarmed_hide_devi(unarmed, hide_hand_weapon, pose_dict, o):
    extra_unarmed = bool(o.pop("unarmed", False)) if isinstance(o, dict) else False
    pd_unarmed = bool(pose_dict.get("unarmed")) if isinstance(pose_dict, dict) else False
    if bool(unarmed) or extra_unarmed or pd_unarmed:
        return True
    if hide_hand_weapon is not None and hide_hand_weapon is not False:
        return hide_hand_weapon
    if isinstance(pose_dict, dict) and pose_dict.get("hide_hand_weapon"):
        return pose_dict["hide_hand_weapon"]
    return False


def _apply_hide_hand_weapon(arms, hide_hand_weapon):
    """Hide weapon(s) on matching Arm(s) cleanly (preserving explicitly posed unarmed fists while opening released weapon fists).
    Supports: None/False, True/'all'/'both', str weapon name or 'L'/'R', int index, or list/tuple/set."""
    if not hide_hand_weapon:
        return [_clone_arm(a) for a in arms]
    out = [_clone_arm(a) for a in arms]
    if _is_all_hide_devi(hide_hand_weapon):
        return [
            _clone_arm(
                a,
                hold=None,
                hand=("open" if a.hold is not None and a.hand == "fist" else a.hand),
                hold_angle=0.0,
                hold_dx=0.0,
                hold_dy=0.0,
            )
            for a in out
        ]

    tokens = list(hide_hand_weapon) if isinstance(hide_hand_weapon, (list, tuple, set)) else [hide_hand_weapon]
    for tok in tokens:
        if isinstance(tok, int):
            if 0 <= tok < len(out):
                a = out[tok]
                out[tok] = _clone_arm(
                    a, hold=None,
                    hand=("open" if a.hold is not None and a.hand == "fist" else a.hand),
                    hold_angle=0.0, hold_dx=0.0, hold_dy=0.0,
                )
        elif isinstance(tok, str):
            ts = tok.strip().lower()
            if ts in ("l", "left"):
                for i, a in enumerate(out):
                    if a.sd < 0 and a.hold is not None:
                        out[i] = _clone_arm(a, hold=None, hand=("open" if a.hand == "fist" else a.hand), hold_angle=0.0, hold_dx=0.0, hold_dy=0.0)
                        break
            elif ts in ("r", "right"):
                for i, a in enumerate(out):
                    if a.sd > 0 and a.hold is not None:
                        out[i] = _clone_arm(a, hold=None, hand=("open" if a.hand == "fist" else a.hand), hold_angle=0.0, hold_dx=0.0, hold_dy=0.0)
                        break
            else:
                for i, a in enumerate(out):
                    if _match_weapon_token(a.hold, ts):
                        out[i] = _clone_arm(a, hold=None, hand=("open" if a.hand == "fist" else a.hand), hold_angle=0.0, hold_dx=0.0, hold_dy=0.0)
    return out


# ---------------------------------------------------------------- All-Weapon Multi-Arm Combat Engine (v12.0.0)
# Warm storybook crayon palettes ONLY (zero pure-black, zero neon)
_COMBAT_GOLD = "#f2c14e"
_COMBAT_SAFFRON = "#e69b28"
_COMBAT_CREAM = "#fff3c0"
_COMBAT_CRIMSON = "#c8242e"
_COMBAT_VERMILION = "#d84a32"
_COMBAT_CORAL = "#e8736b"
_COMBAT_PLUM = "#6a3d7a"
_COMBAT_ROSE = "#f2a6c0"
_COMBAT_IVORY = "#f6efe0"

COMBAT_COMBOS = (
    "all_weapons_barrage",
    "divine_whirlwind_slash",
    "astra_full_unleash",
    "raudra_final_strike",
)

# Weapon-specific strike arc kinematics & crayon trail signatures
_WEAPON_COMBAT_PROFILES = {
    "trishula_d": dict(
        arc="thrust", du_base=22.0, du_amp=18.0, df_base=12.0, df_amp=22.0,
        dh_base=-12.0, dh_amp=18.0, reach=1.08, tip_len=320.0,
        colors=(_COMBAT_SAFFRON, _COMBAT_GOLD, _COMBAT_CREAM),
    ),
    "khadga": dict(
        arc="slash", du_base=26.0, du_amp=22.0, df_base=18.0, df_amp=26.0,
        dh_base=18.0, dh_amp=24.0, reach=1.07, tip_len=265.0,
        colors=(_COMBAT_CRIMSON, _COMBAT_VERMILION, _COMBAT_CREAM),
    ),
    "chakra_d": dict(
        arc="whirl", du_base=10.0, du_amp=14.0, df_base=10.0, df_amp=16.0,
        dh_base=0.0, dh_amp=120.0, reach=1.05, tip_len=148.0,
        colors=(_COMBAT_SAFFRON, _COMBAT_GOLD, _COMBAT_CREAM),
    ),
    "dhanush_bare": dict(
        arc="draw", du_base=10.0, du_amp=14.0, df_base=10.0, df_amp=16.0,
        dh_base=-6.0, dh_amp=12.0, reach=1.05, tip_len=175.0,
        colors=(_COMBAT_VERMILION, _COMBAT_GOLD, _COMBAT_CREAM),
    ),
    "dhanush_d": dict(
        arc="draw", du_base=10.0, du_amp=14.0, df_base=10.0, df_amp=16.0,
        dh_base=-6.0, dh_amp=12.0, reach=1.05, tip_len=175.0,
        colors=(_COMBAT_VERMILION, _COMBAT_GOLD, _COMBAT_CREAM),
    ),
    "bana": dict(
        arc="thrust", du_base=8.0, du_amp=12.0, df_base=-4.0, df_amp=10.0,
        dh_base=10.0, dh_amp=16.0, reach=1.06, tip_len=135.0,
        colors=(_COMBAT_VERMILION, _COMBAT_SAFFRON, _COMBAT_CREAM),
    ),
    "ghanta_d": dict(
        arc="sonic", du_base=-4.0, du_amp=14.0, df_base=24.0, df_amp=22.0,
        dh_base=14.0, dh_amp=22.0, reach=1.03, tip_len=110.0,
        colors=(_COMBAT_SAFFRON, _COMBAT_GOLD, _COMBAT_IVORY),
    ),
    "ghanta": dict(
        arc="sonic", du_base=-4.0, du_amp=14.0, df_base=24.0, df_amp=22.0,
        dh_base=14.0, dh_amp=22.0, reach=1.03, tip_len=110.0,
        colors=(_COMBAT_SAFFRON, _COMBAT_GOLD, _COMBAT_IVORY),
    ),
    "shankha_d": dict(
        arc="sonic", du_base=-6.0, du_amp=14.0, df_base=20.0, df_amp=20.0,
        dh_base=-10.0, dh_amp=16.0, reach=1.03, tip_len=135.0,
        colors=(_COMBAT_GOLD, _COMBAT_IVORY, _COMBAT_CREAM),
    ),
    "padma_d": dict(
        arc="radiant", du_base=8.0, du_amp=12.0, df_base=-6.0, df_amp=10.0,
        dh_base=-8.0, dh_amp=14.0, reach=1.04, tip_len=125.0,
        colors=(_COMBAT_ROSE, _COMBAT_GOLD, _COMBAT_CREAM),
    ),
    "kapala": dict(
        arc="scoop", du_base=14.0, du_amp=16.0, df_base=2.0, df_amp=14.0,
        dh_base=-4.0, dh_amp=10.0, reach=1.05, tip_len=92.0,
        colors=(_COMBAT_CRIMSON, _COMBAT_CORAL, _COMBAT_CREAM),
    ),
    "rakshasa_head": dict(
        arc="whirl", du_base=26.0, du_amp=18.0, df_base=-12.0, df_amp=14.0,
        dh_base=-8.0, dh_amp=14.0, reach=1.04, tip_len=96.0,
        colors=(_COMBAT_PLUM, _COMBAT_CRIMSON, _COMBAT_CORAL),
    ),
    "khatvanga": dict(
        arc="slam", du_base=24.0, du_amp=18.0, df_base=-16.0, df_amp=16.0,
        dh_base=14.0, dh_amp=18.0, reach=1.07, tip_len=295.0,
        colors=(_COMBAT_PLUM, _COMBAT_CRIMSON, _COMBAT_GOLD),
    ),
}

_DEFAULT_WEAPON_PROFILE = dict(
    arc="slash", du_base=14.0, du_amp=18.0, df_base=12.0, df_amp=20.0,
    dh_base=12.0, dh_amp=18.0, reach=1.05, tip_len=165.0,
    colors=(_COMBAT_SAFFRON, _COMBAT_GOLD, _COMBAT_CREAM),
)


def _apply_arm_swings(arms, arm_swings):
    """Apply director manual per-arm swing overrides {arm_index: delta_angle_deg} (or tuple (du, df[, dh]))."""
    if not arm_swings:
        return [_clone_arm(a) for a in arms]
    out = [_clone_arm(a) for a in arms]
    for k, delta in arm_swings.items():
        if not isinstance(k, int) or not (0 <= k < len(out)):
            continue
        a = out[k]
        if isinstance(delta, (tuple, list)):
            du = float(delta[0]) if len(delta) > 0 else 0.0
            df = float(delta[1]) if len(delta) > 1 else du * 0.85
            dh = float(delta[2]) if len(delta) > 2 else du * 0.45 * (1.0 if a.sd > 0 else -1.0)
        elif isinstance(delta, dict):
            du = float(delta.get("upper", delta.get("du", 0.0)))
            df = float(delta.get("fore", delta.get("df", du * 0.85)))
            dh = float(delta.get("hold_angle", delta.get("dh", du * 0.45 * (1.0 if a.sd > 0 else -1.0))))
        else:
            du = float(delta)
            df = du * 0.85
            dh = du * 0.45 * (1.0 if a.sd > 0 else -1.0)
        u_new = max(-35.0, min(172.0, a.upper + du))
        f_new = max(-75.0, min(172.0, a.fore + df))
        h_new = a.hold_angle + (dh if a.hold else 0.0)
        out[k] = _clone_arm(a, upper=round(u_new, 2), fore=round(f_new, 2), hold_angle=round(h_new, 2))
    return out


def _fallback_all_weapon_combat(arms, combat_combo, combat_phase, view, facing, deity, o):
    """Self-contained all-weapon multi-arm combat choreographer for 4/8/10-armed goddesses.
    Animates EVERY held weapon along its own weapon-specific strike arc with staggered wave timing,
    warrior leg stance, dynamic torso/hair/cloth energy, and view-calibrated spacing."""
    combo = str(combat_combo or "all_weapons_barrage").strip().lower()
    phase = max(0.0, min(1.0, float(combat_phase)))
    n = len(arms)
    out = []

    is_kali = (deity == "kali")

    # Combo-level motion profiles (calibrated to keep sari draped cleanly on Chandika and fierce lunge on Kali)
    if combo == "divine_whirlwind_slash":
        stagger = 0.11
        energy = 1.18
        swirl = 1.0
        tilt_def = (5.0 if is_kali else 3.6) * math.sin(math.pi * (0.25 + 0.5 * phase))
        head_tilt_def = -2.5 if view == "front" else 2.2
        hair_sway_def = 6.5 + 3.0 * math.sin(phase * math.pi)
        cloth_sway_def = 3.2 + 1.4 * math.sin(phase * math.pi)
        legs_front = (
            {"L": {"thigh": 26, "shin": 8, "lift": 0.0}, "R": {"thigh": 28, "shin": 6, "lift": 0.18}}
            if is_kali else
            {"L": {"thigh": 13, "shin": 4, "lift": 0.0}, "R": {"thigh": 14, "shin": 4, "lift": 0.0}}
        )
        legs_side = (
            {"L": {"thigh": 24, "shin": 8, "lift": 0.0}, "R": {"thigh": -20, "shin": -26, "lift": 0.15}}
            if is_kali else
            {"L": {"thigh": 13, "shin": 4, "lift": 0.0}, "R": {"thigh": -10, "shin": -14, "lift": 0.05}}
        )
    elif combo == "astra_full_unleash":
        stagger = 0.09
        energy = 1.12
        swirl = 0.35
        tilt_def = (3.5 if is_kali else 2.4) * math.sin(math.pi * phase)
        head_tilt_def = -1.8
        hair_sway_def = 5.5 + 2.5 * math.sin(phase * math.pi)
        cloth_sway_def = 2.6 + 1.2 * math.sin(phase * math.pi)
        legs_front = (
            {"L": {"thigh": 24, "shin": 6, "lift": 0.0}, "R": {"thigh": 24, "shin": 6, "lift": 0.0}}
            if is_kali else
            {"L": {"thigh": 12, "shin": 3, "lift": 0.0}, "R": {"thigh": 12, "shin": 3, "lift": 0.0}}
        )
        legs_side = (
            {"L": {"thigh": 20, "shin": 6, "lift": 0.0}, "R": {"thigh": -18, "shin": -22, "lift": 0.10}}
            if is_kali else
            {"L": {"thigh": 12, "shin": 4, "lift": 0.0}, "R": {"thigh": -9, "shin": -12, "lift": 0.04}}
        )
    elif combo == "raudra_final_strike":
        stagger = 0.15
        energy = 1.25
        swirl = 0.65
        tilt_def = 6.0 if is_kali else 4.2
        head_tilt_def = 3.2
        hair_sway_def = 7.5 + 3.5 * math.sin(phase * math.pi)
        cloth_sway_def = 3.8 + 1.5 * math.sin(phase * math.pi)
        legs_front = (
            {"L": {"thigh": 28, "shin": 7, "lift": 0.0}, "R": {"thigh": 32, "shin": -8, "lift": 0.25}}
            if is_kali else
            {"L": {"thigh": 14, "shin": 4, "lift": 0.0}, "R": {"thigh": 15, "shin": 4, "lift": 0.0}}
        )
        legs_side = (
            {"L": {"thigh": 26, "shin": 8, "lift": 0.0}, "R": {"thigh": -22, "shin": -28, "lift": 0.18}}
            if is_kali else
            {"L": {"thigh": 14, "shin": 4, "lift": 0.0}, "R": {"thigh": -11, "shin": -15, "lift": 0.06}}
        )
    else:  # "all_weapons_barrage" (default)
        stagger = 0.14
        energy = 1.15
        swirl = 0.45
        tilt_def = (4.8 if is_kali else 3.2) * math.sin(math.pi * (0.2 + 0.6 * phase))
        head_tilt_def = 2.0
        hair_sway_def = 5.5 + 2.5 * math.sin(phase * math.pi)
        cloth_sway_def = 2.8 + 1.2 * math.sin(phase * math.pi)
        legs_front = (
            {"L": {"thigh": 24, "shin": 6, "lift": 0.0}, "R": {"thigh": 26, "shin": 7, "lift": 0.0}}
            if is_kali else
            {"L": {"thigh": 12, "shin": 4, "lift": 0.0}, "R": {"thigh": 13, "shin": 4, "lift": 0.0}}
        )
        legs_side = (
            {"L": {"thigh": 22, "shin": 6, "lift": 0.0}, "R": {"thigh": -18, "shin": -24, "lift": 0.12}}
            if is_kali else
            {"L": {"thigh": 12, "shin": 4, "lift": 0.0}, "R": {"thigh": -10, "shin": -13, "lift": 0.05}}
        )

    # Inject dynamic warrior stance & secondary motion without clobbering explicit user kwargs
    o.setdefault("legs", legs_side if view == "side" else legs_front)
    o.setdefault("tilt", round(tilt_def, 2))
    o.setdefault("head_tilt", round(head_tilt_def, 2))
    o.setdefault("hair_sway", round(hair_sway_def, 2))
    o.setdefault("cloth_sway", round(cloth_sway_def, 2))
    o.setdefault("pallu_sway", round(cloth_sway_def * 1.15, 2))
    o.setdefault("brow_dy", 5.0 if combo == "raudra_final_strike" else 3.0)

    for idx, a in enumerate(arms):
        prof = _WEAPON_COMBAT_PROFILES.get(a.hold, _DEFAULT_WEAPON_PROFILE)
        # Staggered wave phase per arm so every weapon strikes in a kinetic cascade
        local_p = (phase + idx * stagger) % 1.0
        wave = math.sin(math.pi * local_p)
        osc = math.sin(2.0 * math.pi * local_p)
        sd_sign = 1.0 if a.sd > 0 else -1.0

        du = (prof["du_base"] * 0.65 + prof["du_amp"] * (0.45 + 0.55 * wave)) * energy
        df = (prof["df_base"] * 0.65 + prof["df_amp"] * (0.35 + 0.65 * wave)) * energy
        dh = (prof["dh_base"] + prof["dh_amp"] * (0.4 + 0.6 * osc)) * energy

        # Combo-specific choreography refinements
        if combo == "divine_whirlwind_slash":
            tier = idx // 2
            du += (10.0 + 4.0 * tier) * swirl * (0.6 + 0.4 * osc)
            df += (14.0 * sd_sign * math.cos(2.0 * math.pi * local_p)) * swirl
            dh += (20.0 * sd_sign) * (0.5 + 0.5 * wave)
        elif combo == "astra_full_unleash":
            tier = idx // 2
            du += (8.0 + 5.0 * tier) * (0.5 + 0.5 * wave)
            df += (10.0 + 3.0 * tier) * wave
            dh += (12.0 * sd_sign) * wave
        elif combo == "raudra_final_strike":
            if a.hold == "khadga":
                du += 34.0 * (0.55 + 0.45 * wave)
                df += 56.0 * (0.55 + 0.45 * wave)
                dh += (-18.0 if a.sd < 0 else 24.0) * (0.6 + 0.4 * wave)
            elif a.hold == "trishula_d":
                du += 24.0 * (0.55 + 0.45 * wave)
                df += 26.0 * (0.55 + 0.45 * wave)
                dh += (-22.0 if a.sd < 0 else 22.0) * (0.6 + 0.4 * wave)
            elif a.hold == "khatvanga":
                du += 22.0 * (0.55 + 0.45 * wave)
                df -= 10.0 * (0.4 + 0.6 * wave)
                dh += 16.0 * (0.5 + 0.5 * wave)
            elif a.hold == "kapala":
                du += 14.0 * (0.45 + 0.55 * wave)
                df += 6.0 * wave
            elif a.hold == "rakshasa_head":
                du += 24.0 * (0.5 + 0.5 * wave)
                df -= 10.0 * (0.4 + 0.6 * wave)
            else:
                du += 12.0 * wave
                df += 16.0 * wave

        u_new = a.upper + du
        f_new = a.fore + df
        h_new = a.hold_angle + (dh if a.hold else 0.0)

        # Clean 4-tier radial fan separation for 8/10-arm goddesses (zero weapon tangles across front, 3/4, side)
        if n >= 6:
            tier = idx // 2
            if tier == 0:  # shankha_d / ghanta_d: clean lower-outward sonic swing
                u_new = max(42.0, min(68.0, u_new))
                f_new = max(16.0, min(48.0, f_new))
            elif tier == 1:  # trishula_d / khadga: heroic mid-wide primary strike
                u_new = max(80.0, min(108.0, u_new))
                f_new = max(96.0, min(126.0, f_new))
            elif tier == 2:  # chakra_d / dhanush_bare: crisp upper-mid launch / aim
                u_new = max(112.0, min(134.0, u_new))
                f_new = max(126.0, min(148.0, f_new))
            else:  # padma_d / bana: crowning high-outward flourish (never folding over head!)
                u_new = max(136.0, min(154.0, u_new))
                f_new = max(150.0, min(166.0, f_new))
            if view == "side":
                # Extra vertical fan separation in profile so front & rear weapon tiers never overlap
                side_tier_u = (-8.0, 4.0, 4.0, 2.0)[min(3, tier)]
                side_tier_f = (-10.0, 4.0, 2.0, 0.0)[min(3, tier)]
                u_new += side_tier_u
                f_new += side_tier_f
        else:
            # 4-arm Kali / 2-arm goddess clean anatomical envelopes
            u_new = max(24.0, min(142.0, u_new))
            f_new = max(10.0, min(162.0, f_new))

        # Weapon-specific readability guards so every sacred prop is 100% crisp & never crosses the face
        if a.hold == "kapala":
            # Keep open palm cradling the blood skull-cup clearly visible
            u_new = max(38.0, min(64.0, u_new))
            f_new = max(78.0, min(108.0, f_new))
            h_new = max(-14.0, min(14.0, h_new))
        elif a.hold == "rakshasa_head":
            # Frame severed demon head clearly outside hair silhouette
            u_new = max(102.0, min(126.0, u_new))
            f_new = max(138.0, min(158.0, f_new))
            h_new = max(-22.0, min(22.0, h_new))
        elif a.hold == "khatvanga":
            # Brandish skull-topped staff heroically upward-outward (NEVER horizontally across forehead!)
            u_new = max(100.0, min(124.0, u_new))
            f_new = max(130.0, min(152.0, f_new))
            h_new = max(18.0, min(42.0, h_new))
        elif a.hold == "khadga" and is_kali:
            # Kali's curved sword raised high-outward for dramatic downward/outward cleave
            u_new = max(84.0, min(114.0, u_new))
            f_new = max(112.0, min(136.0, f_new))
            h_new = max(-34.0, min(-8.0, h_new)) if a.sd < 0 else max(8.0, min(34.0, h_new))

        reach_mul = 1.0 + (prof["reach"] - 1.0) * (0.4 + 0.6 * wave)
        out.append(_clone_arm(
            a,
            upper=round(u_new, 2),
            fore=round(f_new, 2),
            ul=round(a.ul * reach_mul, 2),
            fl=round(a.fl * reach_mul, 2),
            hold_angle=round(h_new, 2),
        ))
    return out


def _delegate_multi_arm_combat(arms, combat_combo, combat_phase, arm_swings, view, facing, deity, o, sw=None, hide_hand_weapon=None, side_combat_fan=False):
    """Delegate to multi_arm_combat.apply_all_weapon_combat(...) with exact shoulder width & FK tip FX.
    Returns (resolved_arms, external_fx_dict_or_None)."""
    resolved = [_clone_arm(a) for a in arms]
    ext_fx = None
    swings_applied = False

    if sw is None:
        sw = 113.4 if deity == "kali" else (192.4 if deity == "raktabija" else 126.0)

    if combat_combo is not None:
        delegated = False
        try:
            import multi_arm_combat as _mac
            fn = getattr(_mac, "apply_all_weapon_combat", None)
            if callable(fn):
                import inspect
                sig = inspect.signature(fn)
                params = sig.parameters
                kw = {}
                for cname, val in (
                    ("base_arms", resolved),
                    ("arms", resolved),
                    ("combo", combat_combo),
                    ("combat_combo", combat_combo),
                    ("phase", combat_phase),
                    ("combat_phase", combat_phase),
                    ("view", view),
                    ("facing", facing),
                    ("sw", float(sw)),
                    ("deity", deity),
                    ("arm_swings", arm_swings),
                    ("side_combat_fan", bool(side_combat_fan)),
                ):
                    if cname in params:
                        kw[cname] = val
                res = fn(**kw)
                if isinstance(res, dict):
                    if res.get("arms"):
                        resolved = [_spec_item_to_arm(i, x) for i, x in enumerate(res["arms"])]
                        delegated = True
                    for k in ("legs", "tilt", "head_tilt", "hair_sway", "cloth_sway", "pallu_sway", "brow_dy", "gaze", "stance"):
                        if k in res and res[k] is not None:
                            o.setdefault(k, res[k])
                    if any(res.get(k) for k in ("fx_svg", "trails_svg", "back_fx_svg")):
                        ext_fx = {
                            "top": res.get("fx_svg") or res.get("trails_svg") or "",
                            "back": res.get("back_fx_svg") or "",
                        }
                    if "arm_swings" in kw and arm_swings is not None:
                        swings_applied = True
                elif isinstance(res, (list, tuple)) and res:
                    if isinstance(res[0], (list, tuple)) and res[0] and isinstance(res[0][0], Arm):
                        resolved = [_clone_arm(a) for a in res[0]]
                        delegated = True
                        if len(res) > 1 and isinstance(res[1], (list, tuple)):
                            fx_back_l, fx_top_l = [], []
                            for idx_f, frag in enumerate(res[1]):
                                if not frag:
                                    continue
                                if idx_f < len(resolved) and getattr(resolved[idx_f], "back", False):
                                    fx_back_l.append(str(frag))
                                else:
                                    fx_top_l.append(str(frag))
                            ext_fx = {"back": "".join(fx_back_l), "top": "".join(fx_top_l)}
                        elif len(res) > 1 and isinstance(res[1], dict):
                            for k, v_val in res[1].items():
                                if k in ("fx_svg", "trails_svg", "back_fx_svg"):
                                    ext_fx = ext_fx or {"top": "", "back": ""}
                                    ext_fx["back" if k == "back_fx_svg" else "top"] += str(v_val or "")
                                else:
                                    o.setdefault(k, v_val)
                    elif isinstance(res[0], Arm):
                        resolved = [_clone_arm(a) for a in res]
                        delegated = True

                if delegated:
                    combo_map = getattr(_mac, "MULTI_ARM_COMBOS", {})
                    c_key = str(combat_combo).strip().lower().replace("-", "_").replace(" ", "_")
                    c_spec = combo_map.get(c_key, {})
                    u = max(0.0, min(1.0, float(combat_phase)))
                    tilt_amp = float(c_spec.get("tilt_amp", 3.6))
                    head_amp = float(c_spec.get("head_tilt_amp", -2.2))
                    o.setdefault("tilt", round(tilt_amp * math.sin(math.pi * (u * 0.85 + 0.12)) * (1 if facing >= 0 else -1), 2))
                    o.setdefault("head_tilt", round(head_amp * (0.6 + 0.4 * math.sin(math.pi * u)) * (1 if facing >= 0 else -1), 2))
                    o.setdefault("hair_sway", round(5.5 + 2.5 * math.sin(math.pi * u), 2))
                    o.setdefault("cloth_sway", round(2.8 + 1.2 * math.sin(math.pi * u), 2))
                    o.setdefault("pallu_sway", round(3.4 + 1.5 * math.sin(math.pi * u), 2))
                    o.setdefault("brow_dy", 4.5 if c_key == "raudra_final_strike" else 3.0)
                    if deity == "kali":
                        legs_def = ({"L": {"thigh": 22, "shin": 6, "lift": 0.0}, "R": {"thigh": -18, "shin": -24, "lift": 0.12}}
                                    if view == "side" else {"L": {"thigh": 24, "shin": 6, "lift": 0.0}, "R": {"thigh": 26, "shin": 7, "lift": 0.0}})
                    elif deity == "raktabija":
                        legs_def = ({"L": {"thigh": 20, "shin": 6, "lift": 0.0}, "R": {"thigh": -16, "shin": -18, "lift": 0.08}}
                                    if view == "side" else {"L": {"thigh": 20, "shin": 5, "lift": 0.0}, "R": {"thigh": 22, "shin": 5, "lift": 0.0}})
                    else:
                        legs_def = ({"L": {"thigh": 12, "shin": 4, "lift": 0.0}, "R": {"thigh": -10, "shin": -13, "lift": 0.05}}
                                    if view == "side" else {"L": {"thigh": 12, "shin": 4, "lift": 0.0}, "R": {"thigh": 13, "shin": 4, "lift": 0.0}})
                    o.setdefault("legs", legs_def)
        except Exception:
            delegated = False

        if not delegated:
            resolved = _fallback_all_weapon_combat(resolved, combat_combo, combat_phase, view, facing, deity, o)

    if arm_swings is not None and not swings_applied:
        resolved = _apply_arm_swings(resolved, arm_swings)

    return resolved, ext_fx


def _compute_arm_world_points(F, a):
    """Compute exact (S, E, W) world coordinates of Arm `a` matching crayon_human.Figure._arms / _arms_tq / _arms_side."""
    v = getattr(F, "view", "front")
    fd = getattr(F, "facing", 1)
    if v == "side":
        bm = F._body_metrics_side()
        is_far = (a.sd == fd) or a.back
        sx = 540.0 + (fd * (14.0 + 14.0 * bm["db"]) if is_far else -fd * (14.0 + 12.0 * bm["db"]))
        sy = 982.0 + a.dy
        u_ang = (a.sd * a.upper) * fd
        f_ang = max(u_ang + 6.0, (a.sd * a.fore) * fd)
        ex = sx + fd * a.ul * math.sin(math.radians(u_ang))
        ey = sy + a.ul * math.cos(math.radians(u_ang))
        wx = ex + fd * a.fl * math.sin(math.radians(f_ang))
        wy = ey + a.fl * math.cos(math.radians(f_ang))
        return (sx, sy), (ex, ey), (wx, wy)
    if v == "three_quarter":
        is_far = (a.sd == fd) or a.back
        sw_a = (F.sw * (0.72 if is_far else 0.94)) - 6.0
        return a.joints(sw_a)
    sw_f = F.sw - 8 if F.sw != 148 else 140
    return a.joints(sw_f)


def _crayon_swoosh_arc(p0, p1, p2, width, col_outer, col_mid, col_core, opacity=0.84):
    """Build a tapered, glowing storybook-crayon curved motion ribbon from p0 -> p1 -> p2."""
    steps = 12
    pts = [_q(p0, p1, p2, i / steps) for i in range(steps + 1)]
    left_pts, right_pts = [], []
    for i, (x, y) in enumerate(pts):
        t = i / steps
        if i == 0:
            dx, dy = pts[1][0] - x, pts[1][1] - y
        elif i == steps:
            dx, dy = x - pts[i - 1][0], y - pts[i - 1][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        hw = width * math.sin(math.pi * (t ** 0.72)) * (0.32 + 0.68 * t)
        left_pts.append((x + nx * hw, y + ny * hw))
        right_pts.append((x - nx * hw, y - ny * hw))
    poly = left_pts + list(reversed(right_pts))
    d_outer = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in poly) + " Z"
    d_center = f"M{p0[0]:.1f} {p0[1]:.1f} Q{p1[0]:.1f} {p1[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    q_off = (p1[0] + (p2[1] - p0[1]) * 0.045, p1[1] - (p2[0] - p0[0]) * 0.045)
    d_brush = f"M{p0[0]:.1f} {p0[1]:.1f} Q{q_off[0]:.1f} {q_off[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}"
    return (
        f'<path d="{d_outer}" fill="{col_outer}" opacity="{opacity * 0.46:.2f}" stroke="none"/>'
        f'<path d="{d_center}" fill="none" stroke="{col_mid}" stroke-width="{width * 0.56:.1f}" opacity="{opacity * 0.88:.2f}" stroke-linecap="round"/>'
        f'<path d="{d_brush}" fill="none" stroke="{col_mid}" stroke-width="{max(2.5, width * 0.24):.1f}" opacity="{opacity * 0.65:.2f}" stroke-dasharray="20 9 8 9" stroke-linecap="round"/>'
        f'<path d="{d_center}" fill="none" stroke="{col_core}" stroke-width="{max(2.6, width * 0.25):.1f}" opacity="{min(0.96, opacity * 0.96):.2f}" stroke-linecap="round"/>'
    )


def _render_all_weapon_trails(F, resolved_arms, base_arms, combat_combo, combat_phase, deity="chandika"):
    """Render glowing storybook-crayon motion trails anchored to EVERY active weapon tip in F's view.
    Uses `top` and `back` layers (both inside Figure's UP tilt group) so every trail stays 100% locked
    to its weapon tip under any torso tilt or head_tilt."""
    if not combat_combo:
        return
    combo = str(combat_combo).strip().lower()
    phase = max(0.0, min(1.0, float(combat_phase)))
    fx_top = []
    fx_back = []

    # Combo-level ambient energy ring / cyclone ribbon behind the goddess
    if combo == "divine_whirlwind_slash":
        # Rich golden-vermilion whirlwind cyclone ribbons encircling the multi-arm fan
        fx_back.append(
            f'<path d="M100 1240 Q20 840 300 500 Q540 310 820 490 Q1060 770 970 1230" '
            f'fill="none" stroke="{_COMBAT_SAFFRON}" stroke-width="34" opacity="0.28" stroke-linecap="round"/>'
            f'<path d="M126 1215 Q62 840 320 530 Q540 360 795 520 Q1015 780 940 1200" '
            f'fill="none" stroke="{_COMBAT_VERMILION}" stroke-width="14" opacity="0.52" stroke-dasharray="52 18 18 14" stroke-linecap="round"/>'
            f'<path d="M150 1190 Q98 845 340 560 Q540 405 775 550 Q980 795 912 1180" '
            f'fill="none" stroke="{_COMBAT_GOLD}" stroke-width="10" opacity="0.72" stroke-dasharray="38 14" stroke-linecap="round"/>'
            f'<path d="M170 1170 Q122 850 355 585 Q540 440 760 575 Q955 805 892 1165" '
            f'fill="none" stroke="{_COMBAT_CREAM}" stroke-width="4.5" opacity="0.82" stroke-dasharray="26 20" stroke-linecap="round"/>'
        )
    elif combo == "astra_full_unleash":
        rays = []
        for k in range(16):
            ang = math.radians(k * 22.5 + phase * 18.0)
            r0, r1 = 220.0, 540.0 + 48.0 * (k % 2)
            x0, y0 = 540.0 + r0 * math.cos(ang), 1000.0 + r0 * math.sin(ang)
            x1, y1 = 540.0 + r1 * math.cos(ang), 1000.0 + r1 * math.sin(ang)
            rays.append(f'<path d="M{x0:.1f} {y0:.1f} L{x1:.1f} {y1:.1f}" stroke="{_COMBAT_GOLD}" stroke-width="{8 if k % 2 == 0 else 4.5}" opacity="0.38" stroke-linecap="round"/>')
        fx_back.append("".join(rays))
    elif combo == "raudra_final_strike":
        # Ground impact shockwave rings placed on `legs` layer (un-tilted ground plane!)
        c_ring = _COMBAT_CRIMSON if deity == "kali" else _COMBAT_VERMILION
        ground_fx = (
            f'<ellipse cx="540" cy="1860" rx="345" ry="42" fill="none" stroke="{c_ring}" stroke-width="13" opacity="0.46" stroke-dasharray="44 16"/>'
            f'<ellipse cx="540" cy="1860" rx="260" ry="30" fill="none" stroke="{_COMBAT_GOLD}" stroke-width="7" opacity="0.68" stroke-dasharray="28 14"/>'
            f'<ellipse cx="540" cy="1860" rx="180" ry="18" fill="none" stroke="{_COMBAT_CREAM}" stroke-width="4" opacity="0.72"/>'
        )
        F.layers["legs"].insert(0, ground_fx)

    # Per-arm weapon-specific glowing crayon motion trails
    for idx, a in enumerate(resolved_arms):
        if not a.hold:
            continue
        prof = _WEAPON_COMBAT_PROFILES.get(a.hold, _DEFAULT_WEAPON_PROFILE)
        S, E, W = _compute_arm_world_points(F, a)
        rad = math.radians(a.hold_angle)
        # Account for GRIP offsets on chakra_d / ghanta_d / dhanush_bare
        tip_len = prof["tip_len"] * (0.82 if a.back else 0.94)
        wx = W[0] + a.hold_dx
        wy = W[1] + a.hold_dy
        if a.hold == "ghanta_d":
            # Bell hangs below the grip fist
            tip = (wx - 50.0 * math.sin(rad), wy + 95.0 * math.cos(rad))
        else:
            tip = (wx + tip_len * math.sin(rad), wy - tip_len * math.cos(rad))

        arc_span = math.radians(48.0 if combo in ("divine_whirlwind_slash", "raudra_final_strike") else 38.0)
        # Natural sweep direction: upward-outward strike trailing cleanly behind the moving weapon
        sweep_dir = -1.0 if a.sd < 0 else 1.0
        if combo == "divine_whirlwind_slash":
            # Coordinated clockwise cyclone sweep on both sides
            sweep_dir = 1.0 if a.sd > 0 else 1.0
        elif prof["arc"] == "thrust":
            sweep_dir = -0.52 if a.sd < 0 else 0.52

        px, py = (S[0] * 0.40 + E[0] * 0.60), (S[1] * 0.40 + E[1] * 0.60)
        vx, vy = tip[0] - px, tip[1] - py
        r_tip = max(95.0, math.hypot(vx, vy))
        ang_tip = math.atan2(vy, vx)

        ang_start = ang_tip - sweep_dir * arc_span
        ang_mid = ang_tip - sweep_dir * (arc_span * 0.48)
        r_start = r_tip * 0.92
        r_mid = r_tip * 1.05

        p0 = (px + r_start * math.cos(ang_start), py + r_start * math.sin(ang_start))
        p1 = (px + r_mid * math.cos(ang_mid), py + r_mid * math.sin(ang_mid))
        p2 = tip

        c_out, c_mid, c_core = prof["colors"]
        if deity == "kali" and a.hold in ("khadga", "khatvanga"):
            c_out, c_mid, c_core = _COMBAT_CRIMSON, _COMBAT_CORAL, _COMBAT_CREAM

        w_trail = 26.0 if (a.hold in ("trishula_d", "khadga", "khatvanga") or combo == "raudra_final_strike") else 16.0
        if a.back:
            w_trail *= 0.82
        op = 0.88 if not a.back else 0.72

        trail = _crayon_swoosh_arc(p0, p1, p2, w_trail, c_out, c_mid, c_core, opacity=op)

        # Double slash accent for Kali / Raudra primary blades
        if combo == "raudra_final_strike" and a.hold in ("khadga", "trishula_d", "khatvanga"):
            p0_b = (px + r_start * 0.80 * math.cos(ang_start), py + r_start * 0.80 * math.sin(ang_start))
            p1_b = (px + r_mid * 0.88 * math.cos(ang_mid), py + r_mid * 0.88 * math.sin(ang_mid))
            p2_b = (wx + tip_len * 0.76 * math.sin(rad), wy - tip_len * 0.76 * math.cos(rad))
            trail += _crayon_swoosh_arc(p0_b, p1_b, p2_b, w_trail * 0.52, _COMBAT_GOLD, _COMBAT_SAFFRON, _COMBAT_CREAM, opacity=0.78)

        # Weapon-specific extra flourishes
        if prof["arc"] == "whirl" and a.hold == "chakra_d":
            trail += (
                f'<circle cx="{tip[0]:.1f}" cy="{tip[1]:.1f}" r="62" fill="none" stroke="{_COMBAT_GOLD}" stroke-width="6.5" opacity="0.68" stroke-dasharray="24 12"/>'
                f'<circle cx="{tip[0]:.1f}" cy="{tip[1]:.1f}" r="44" fill="none" stroke="{_COMBAT_CREAM}" stroke-width="3.8" opacity="0.82" stroke-dasharray="16 10"/>'
            )
        elif prof["arc"] == "sonic":
            out_dx = (1.0 if a.sd > 0 else -1.0) * 18.0
            trail += (
                f'<path d="M{tip[0] + out_dx * 0.6:.1f} {tip[1] - 28:.1f} Q{tip[0] + out_dx * 2.2:.1f} {tip[1]:.1f} {tip[0] + out_dx * 0.6:.1f} {tip[1] + 28:.1f}" '
                f'fill="none" stroke="{c_mid}" stroke-width="6" opacity="0.76" stroke-linecap="round"/>'
                f'<path d="M{tip[0] + out_dx * 1.5:.1f} {tip[1] - 44:.1f} Q{tip[0] + out_dx * 3.4:.1f} {tip[1]:.1f} {tip[0] + out_dx * 1.5:.1f} {tip[1] + 44:.1f}" '
                f'fill="none" stroke="{c_core}" stroke-width="4" opacity="0.68" stroke-linecap="round"/>'
            )
        elif prof["arc"] == "thrust" and a.hold in ("trishula_d", "bana"):
            tx, ty = tip
            ux, uy = math.sin(rad), -math.cos(rad)
            trail += (
                f'<path d="M{tx - ux * 16:.1f} {ty - uy * 16:.1f} L{tx + ux * 46:.1f} {ty + uy * 46:.1f}" '
                f'stroke="{c_core}" stroke-width="6.5" opacity="0.90" stroke-linecap="round"/>'
                f'<circle cx="{tx + ux * 18:.1f}" cy="{ty + uy * 18:.1f}" r="8.5" fill="{c_core}" opacity="0.88" stroke="none"/>'
            )

        # Warm glowing crayon spark motes trailing off the swoosh
        for s_i, st in enumerate((0.32, 0.68, 0.94)):
            mx, my = _q(p0, p1, p2, st)
            ox = (13.0 if s_i % 2 == 0 else -11.0) * (1.0 if a.sd > 0 else -1.0)
            oy = -10.0 + s_i * 7.0
            r_sp = 6.0 - s_i * 1.2
            trail += f'<circle cx="{mx + ox:.1f}" cy="{my + oy:.1f}" r="{r_sp:.1f}" fill="{c_core}" opacity="{0.86 - s_i * 0.14:.2f}" stroke="none"/>'

        if a.back:
            fx_back.append(trail)
        else:
            fx_top.append(trail)

    if fx_back:
        F.add("back", "".join(fx_back))
    if fx_top:
        F.add("top", "".join(fx_top))


# ---------------------------------------------------------------- Chandika / Durga side & 3/4 canon fixes
def _chandika_crown_view(F, gold=GOLD, gem1=RED, gem2="#2f8f6a"):
    """Replace oversized regalia mukuta in three_quarter and side views with a canon-proportioned
    golden kirita mukuta seated cleanly on Chandika's cranium (matching front-view head-to-crown ratio)."""
    v = getattr(F, "view", "front")
    if v == "front":
        return
    gd = gold
    gl = "#fff3c0"
    dk = mix(gd, "#4a2c08", .46)
    g2 = mix(gd, "#fff6d0", .14)

    gem_ink = "#2a1d3a"
    sapphire = "#3b6ea5"
    if v == "three_quarter":
        # 3/4 skull: x ~ 438..648, brow hairline y ~ 616..640, facing +x (centerline x ~ 554)
        # Crown height raised +32px to match front kirita mukuta silhouette
        s = (
            # Subtle crown drop shadow onto hairline
            f'<path d="M446 626 Q550 582 642 622 L640 644 Q550 606 448 646 Z" fill="#2a1d3a" opacity=".18" stroke="none"/>'
            # Tier 1 conical body (proportioned to 3/4 skull width)
            f'<path d="M460 608 L630 604 L606 488 Q552 466 484 490 Z" fill="{gd}" stroke-width="7"/>'
            f'<path d="M472 596 L490 498 M516 598 L522 482 M560 598 L564 480 M602 594 L594 496" fill="none" stroke="{dk}" stroke-width="3.2" opacity=".62"/>'
            f'<path d="M478 594 L494 500 M554 594 L558 484" fill="none" stroke="{gl}" stroke-width="2.6" opacity=".76"/>'
            # Tier 2 upper cone
            f'<path d="M490 488 L600 486 L580 396 Q548 380 510 398 Z" fill="{g2}" stroke-width="6.5"/>'
            f'<path d="M514 478 L522 404 M556 478 L556 394 M580 474 L572 404" fill="none" stroke="{dk}" stroke-width="2.8" opacity=".6"/>'
            # Lotus rim bands
            f'<path d="M482 490 Q550 506 608 488" fill="none" stroke="{gl}" stroke-width="5.5" opacity=".86"/>'
            f'<path d="M508 398 Q548 410 582 396" fill="none" stroke="{gl}" stroke-width="4.5" opacity=".82"/>'
            # Kalasha-bud finial (+32px height match)
            f'<path d="M546 338 L564 396 L528 396 Z" fill="{gd}" stroke-width="6"/>'
            f'<circle cx="546" cy="332" r="9" fill="{gem1}" stroke="{gem_ink}" stroke-width="3.5"/>'
            # Two-tier soft warm-plum brow-cast shadow cleanly underneath the circlet on forehead/hairline
            f'<path d="M442 634 Q550 584 644 628 L642 652 Q550 608 444 656 Z" fill="#2a1d3a" opacity=".14" stroke="none"/>'
            f'<path d="M444 634 Q550 584 644 628 L642 643 Q550 598 445 646 Z" fill="#2a1d3a" opacity=".22" stroke="none"/>'
            # Carved tier-2 kudu filigree behind sapphire
            f'<path d="M534 456 Q532 426 554 420 Q574 426 572 454 Q554 460 534 456 Z" fill="{g2}" stroke="{dk}" stroke-width="2.6" opacity=".88"/>'
            # Jewelled circlet band seated snugly on 3/4 forehead
            f'<path d="M444 636 Q550 584 644 630 L638 596 Q550 554 452 600 Z" fill="{gd}" stroke-width="7"/>'
            f'<path d="M452 612 Q550 568 636 608" fill="none" stroke="{gl}" stroke-width="4" opacity=".88"/>'
            # Central kudu arch & kundan gems with warm-ivory catchlights shifted to 3/4 centerline (x~558)
            f'<path d="M532 554 Q530 516 558 508 Q584 516 580 552 Q558 560 532 554 Z" fill="{g2}" stroke="{dk}" stroke-width="3.5"/>'
            f'<circle cx="558" cy="536" r="9.5" fill="{gem2}" stroke="{gem_ink}" stroke-width="3.5"/>'
            f'<circle cx="555.4" cy="533.2" r="2.6" fill="{gl}" stroke="none"/>'
            f'<circle cx="554" cy="442" r="7.8" fill="{sapphire}" stroke="{gem_ink}" stroke-width="3.2"/>'
            f'<circle cx="551.8" cy="439.8" r="2.2" fill="{gl}" stroke="none"/>'
            f'<circle cx="558" cy="602" r="9" fill="{gem1}" stroke="{gem_ink}" stroke-width="3.2"/>'
            f'<circle cx="555.4" cy="599.2" r="2.5" fill="{gl}" stroke="none"/>'
            f'<circle cx="496" cy="610" r="6.5" fill="{gem2}" stroke="{gem_ink}" stroke-width="2.8"/>'
            f'<circle cx="494.2" cy="608.0" r="1.8" fill="{gl}" stroke="none"/>'
            f'<circle cx="612" cy="606" r="6" fill="{gem2}" stroke="{gem_ink}" stroke-width="2.8"/>'
            f'<circle cx="610.3" cy="604.2" r="1.7" fill="{gl}" stroke="none"/>'
            # Scalloped golden lotus-petal base filigree & warm-ivory pearl swags
            + "".join(
                f'<path d="M{px - 10} {py} Q{px} {py - 16} {px + 10} {py} Z" fill="{g2}" stroke="{dk}" stroke-width="2.2"/>'
                for px, py in ((472, 614), (500, 600), (528, 592), (558, 588), (586, 592), (612, 600))
            )
            + f'<path d="M454 632 Q498 646 558 620 Q604 640 636 628" fill="none" stroke="#faf0dc" stroke-width="2.6" stroke-dasharray="3 6" stroke-linecap="round" opacity=".90"/>'
            + f'<path d="M468 602 Q550 562 624 598" fill="none" stroke="{gl}" stroke-width="2.4" opacity=".80" stroke-linecap="round"/>'
            # Golden temple karna-patra side clasp
            + f'<ellipse cx="448" cy="634" rx="7.8" ry="11.5" fill="{gd}" stroke="{gem_ink}" stroke-width="2.6"/>'
            + f'<circle cx="448" cy="634" r="3.5" fill="{gem1}" stroke="{gem_ink}" stroke-width="1.3"/>'
            + f'<circle cx="446.5" cy="631.8" r="1.3" fill="{gl}" stroke="none"/>'
        )
        F.layers["headwear"] = [F._mirror(f'<g transform="translate(0 7)">{s}</g>')]
        return

    if v == "side":
        # Side skull exact metrics: occ_x=420, fore_x=627, top_y=598 -> crown base x=436..614 (width 178px, seated cleanly!)
        hm = F._head_metrics_side()
        ox, fx, ty = hm["occ_x"], hm["fore_x"], hm["top_y"] + 8.0
        x0 = ox + 16.0    # ~436
        x1 = fx - 12.0    # ~615
        cx = (x0 + x1) * 0.5  # ~525.5
        s = (
            # Tier 1 conical body seated cleanly over cranium (+14px lift)
            f'<path d="M{x0 + 10:.1f} {ty + 14:.1f} L{x1 - 8:.1f} {ty + 8:.1f} L{x1 - 30:.1f} {ty - 106:.1f} Q{cx:.1f} {ty - 126:.1f} {x0 + 32:.1f} {ty - 102:.1f} Z" fill="{gd}" stroke-width="7"/>'
            f'<path d="M{x0 + 34:.1f} {ty + 4:.1f} L{x0 + 48:.1f} {ty - 94:.1f} M{cx - 6:.1f} {ty + 4:.1f} L{cx - 4:.1f} {ty - 110:.1f} M{x1 - 36:.1f} {ty + 2:.1f} L{x1 - 46:.1f} {ty - 96:.1f}" fill="none" stroke="{dk}" stroke-width="3" opacity=".6"/>'
            f'<path d="M{cx + 22:.1f} {ty + 2:.1f} L{cx + 12:.1f} {ty - 100:.1f}" fill="none" stroke="{gl}" stroke-width="3" opacity=".78"/>'
            # Tier 2 upper cone (+26px lift)
            f'<path d="M{x0 + 38:.1f} {ty - 104:.1f} L{x1 - 36:.1f} {ty - 108:.1f} L{x1 - 52:.1f} {ty - 192:.1f} Q{cx - 2:.1f} {ty - 208:.1f} {x0 + 54:.1f} {ty - 190:.1f} Z" fill="{g2}" stroke-width="6.5"/>'
            f'<path d="M{cx - 12:.1f} {ty - 110:.1f} L{cx - 10:.1f} {ty - 188:.1f} M{cx + 18:.1f} {ty - 110:.1f} L{cx + 12:.1f} {ty - 186:.1f}" fill="none" stroke="{dk}" stroke-width="2.6" opacity=".58"/>'
            # Rim highlights
            f'<path d="M{x0 + 30:.1f} {ty - 102:.1f} Q{cx:.1f} {ty - 90:.1f} {x1 - 28:.1f} {ty - 106:.1f}" fill="none" stroke="{gl}" stroke-width="4.5" opacity=".84"/>'
            f'<path d="M{x0 + 52:.1f} {ty - 190:.1f} Q{cx:.1f} {ty - 180:.1f} {x1 - 50:.1f} {ty - 192:.1f}" fill="none" stroke="{gl}" stroke-width="4" opacity=".82"/>'
            # Kalasha finial (+32px height match)
            f'<path d="M{cx:.1f} {ty - 248:.1f} L{cx + 16:.1f} {ty - 192:.1f} L{cx - 16:.1f} {ty - 192:.1f} Z" fill="{gd}" stroke-width="6"/>'
            f'<circle cx="{cx:.1f}" cy="{ty - 254:.1f}" r="8.5" fill="{gem1}" stroke="{gem_ink}" stroke-width="3.2"/>'
            # Two-tier soft warm-plum brow-cast shadow cleanly underneath the side circlet onto forehead/hairline
            f'<path d="M{x0 - 2:.1f} {ty + 35:.1f} Q{cx + 8:.1f} {ty + 15:.1f} {x1 + 1:.1f} {ty + 29:.1f} L{x1 - 1:.1f} {ty + 49:.1f} Q{cx + 8:.1f} {ty + 35:.1f} {x0:.1f} {ty + 54:.1f} Z" fill="#2a1d3a" opacity=".13" stroke="none"/>'
            f'<path d="M{x0 - 2:.1f} {ty + 35:.1f} Q{cx + 8:.1f} {ty + 15:.1f} {x1 + 1:.1f} {ty + 29:.1f} L{x1 - 1:.1f} {ty + 42:.1f} Q{cx + 8:.1f} {ty + 28:.1f} {x0:.1f} {ty + 47:.1f} Z" fill="#2a1d3a" opacity=".22" stroke="none"/>'
            # Snug jewelled circlet hugging brow & occiput (never jutting past forehead!)
            f'<path d="M{x0:.1f} {ty + 36:.1f} Q{cx + 8:.1f} {ty + 14:.1f} {x1:.1f} {ty + 28:.1f} L{x1 - 4:.1f} {ty - 2:.1f} Q{cx + 6:.1f} {ty - 16:.1f} {x0 + 4:.1f} {ty + 6:.1f} Z" fill="{gd}" stroke-width="7"/>'
            f'<path d="M{x0 + 6:.1f} {ty + 20:.1f} Q{cx + 8:.1f} {ty + 2:.1f} {x1 - 6:.1f} {ty + 14:.1f}" fill="none" stroke="{gl}" stroke-width="3.8" opacity=".88"/>'
            # Profile gems with warm-ivory catchlights
            f'<circle cx="{x1 - 14:.1f}" cy="{ty + 14:.1f}" r="7.5" fill="{gem1}" stroke="{gem_ink}" stroke-width="2.8"/>'
            f'<circle cx="{x1 - 16.0:.1f}" cy="{ty + 11.8:.1f}" r="2.1" fill="{gl}" stroke="none"/>'
            f'<circle cx="{cx + 12:.1f}" cy="{ty + 12:.1f}" r="7" fill="{gem2}" stroke="{gem_ink}" stroke-width="2.8"/>'
            f'<circle cx="{cx + 10.2:.1f}" cy="{ty + 10.0:.1f}" r="1.9" fill="{gl}" stroke="none"/>'
            f'<circle cx="{x0 + 30:.1f}" cy="{ty + 20:.1f}" r="6" fill="{gem1}" stroke="{gem_ink}" stroke-width="2.5"/>'
            f'<circle cx="{x0 + 28.4:.1f}" cy="{ty + 18.2:.1f}" r="1.6" fill="{gl}" stroke="none"/>'
            f'<circle cx="{cx + 28:.1f}" cy="{ty - 52:.1f}" r="7.5" fill="{gem2}" stroke="{gem_ink}" stroke-width="3"/>'
            f'<circle cx="{cx + 26.0:.1f}" cy="{ty - 54.2:.1f}" r="2.1" fill="{gl}" stroke="none"/>'
            f'<circle cx="{cx + 18:.1f}" cy="{ty - 148:.1f}" r="6.5" fill="{sapphire}" stroke="{gem_ink}" stroke-width="2.8"/>'
            f'<circle cx="{cx + 16.2:.1f}" cy="{ty - 150.0:.1f}" r="1.9" fill="{gl}" stroke="none"/>'
            # Scalloped golden lotus-petal base filigree & pearl swag in side profile
            + "".join(
                f'<path d="M{px - 9:.1f} {py:.1f} Q{px:.1f} {py - 14:.1f} {px + 9:.1f} {py:.1f} Z" fill="{g2}" stroke="{dk}" stroke-width="2.0"/>'
                for px, py in ((x0 + 26, ty + 14), (cx - 24, ty + 6), (cx + 8, ty + 2), (x1 - 32, ty + 8))
            )
            + f'<path d="M{x0 + 8:.1f} {ty + 30:.1f} Q{cx + 6:.1f} {ty + 38:.1f} {x1 - 8:.1f} {ty + 24:.1f}" fill="none" stroke="#faf0dc" stroke-width="2.4" stroke-dasharray="3 6" stroke-linecap="round" opacity=".90"/>'
            # Temple side-clasp
            + f'<ellipse cx="{cx - 18:.1f}" cy="{ty + 24:.1f}" rx="6.8" ry="10.0" fill="{gd}" stroke="{gem_ink}" stroke-width="2.4"/>'
            + f'<circle cx="{cx - 18:.1f}" cy="{ty + 24:.1f}" r="3.1" fill="{gem1}" stroke="{gem_ink}" stroke-width="1.2"/>'
            + f'<circle cx="{cx - 19.2:.1f}" cy="{ty + 22.0:.1f}" r="1.2" fill="{gl}" stroke="none"/>'
        )
        F.layers["headwear"] = [F._mirror(f'<g transform="translate(0 7)">{s}</g>')]

# ---------------------------------------------------------------- Devi 2.5D Sari/Blouse Drape, Rim-Light & Arm-Fan Studio (v28.0.0)
_AUTO_BLOUSE_PAIRS = {
    "#c0392b": "#e8a21e",
    "#c4283e": "#e8a21e",
    "#227a56": "#b82c2c",
    "#f4efe4": "#e8c468",
    "#d97a26": "#b82c2c",
    "#e0b030": "#3a5f8f",
    "#a8322a": "#d4562a",
    "#c4407a": "#e8a21e",
    "#c43868": "#227a56",
}


def _apply_auto_blouse_pairing(spec, o):
    """Preserve auto-blouse pairing when caller overrides lower_color/sari without explicit upper_color/blouse,
    and fold sari/blouse kwargs into spec cleanly so devi_base never raises duplicate kwarg errors."""
    spec = dict(spec)
    sari_ov = o.pop("lower_color", None) or o.pop("sari", None)
    blouse_ov = o.pop("upper_color", None) or o.pop("blouse", None)
    if sari_ov:
        spec["sari"] = sari_ov
        spec["pallu"] = sari_ov
        if not blouse_ov:
            paired = _AUTO_BLOUSE_PAIRS.get(str(sari_ov).strip().lower())
            if paired:
                spec["blouse"] = paired
    if blouse_ov:
        spec["blouse"] = blouse_ov
    return spec


def _refine_devi_arm_fan(resolved, deity, view, has_custom=False):
    """Ensure crisp, non-overlapping multi-arm fan spacing across front, 3/4, and side views
    for default/canon Devi stances while leaving explicit pose/combat overrides untouched."""
    if has_custom or not resolved:
        return resolved
    out = [_clone_arm(a) for a in resolved]
    n = len(out)

    if deity in ("chandika", "durga") and n == 8:
        if view == "side":
            # Clean 4-tier profile fan: separate top-left lotus (idx 6) from upper-mid chakra (idx 4)
            # and keep front-right weapons cleanly tiered without crowding the chest or crown.
            side_adj = [
                (0, -8, -12),   # L0 shankha_d: clear lower-back sweep
                (1, -10, -14),  # R0 ghanta_d: clear lower-front hang
                (2, 4, 8),      # L1 trishula_d: heroic mid-back extension
                (3, 6, 10),     # R1 khadga: heroic mid-front ready
                (4, -6, -6),    # L2 chakra_d: mid-upper back, cleanly below lotus
                (5, 6, 6),      # R2 dhanush_bare: crisp upper-front draw
                (6, 10, 12),    # L3 padma_d: crowning upper-back lift clear of chakra
                (7, 6, 6),      # R3 bana: crowning upper-front lift
            ]
            for idx, du, df in side_adj:
                out[idx] = _clone_arm(
                    out[idx],
                    upper=round(out[idx].upper + du, 2),
                    fore=round(out[idx].fore + df, 2),
                )
        elif view == "three_quarter":
            # Subtle 3/4 depth fan so far-side weapons clear the crown & near-side weapons stay balanced
            tq_adj = [(4, -2, -2), (6, 4, 4), (7, 3, 3)]
            for idx, du, df in tq_adj:
                out[idx] = _clone_arm(
                    out[idx],
                    upper=round(out[idx].upper + du, 2),
                    fore=round(out[idx].fore + df, 2),
                )
    elif deity == "saraswati" and n == 4:
        if view == "side":
            # Lift rear-left akshamala arm cleanly above/behind the veena neck in profile
            out[2] = _clone_arm(out[2], upper=round(out[2].upper + 24.0, 2), fore=round(out[2].fore + 16.0, 2), dy=-16)
            out[3] = _clone_arm(out[3], upper=round(out[3].upper + 6.0, 2), fore=round(out[3].fore + 4.0, 2), dy=-14)
        elif view == "three_quarter":
            out[2] = _clone_arm(out[2], upper=round(out[2].upper + 4.0, 2), fore=round(out[2].fore + 4.0, 2))
    elif deity == "lakshmi" and n == 4:
        if view == "side":
            # Frame both upper lotuses symmetrically around the halo in profile
            out[2] = _clone_arm(out[2], upper=round(out[2].upper + 16.0, 2), fore=round(out[2].fore + 14.0, 2), dy=-14)
            out[3] = _clone_arm(out[3], upper=round(out[3].upper + 4.0, 2), fore=round(out[3].fore + 4.0, 2), dy=-14)
    return out


def _add_devi_arm_regalia_view(F, spec):
    """Restore ornate gold keyura armlets, forearm kada, stacked red/gold kankana wrist bangles,
    and jewelled wrist cuffs on ALL arms in 3/4 and side views for regal Devis (lakshmi, saraswati,
    parvati, durga/chandika, sita). Matches front-view regal_arms with view-calibrated depth & scale."""
    v = getattr(F, "view", "front")
    if v not in ("three_quarter", "side"):
        return
    if "regal_arms" not in getattr(F, "jewelry", ()):
        return
    fd = F.facing
    bm = F._body_metrics_side()
    is_kid, b_eff = bm["is_kid"], bm["b_eff"]
    prof = (F.legs or {}).get("profile", 0)
    is_def_stand = (not prof and len(F.arms) == 2 and all(a.upper == 9 and a.fore == 5 and not a.hold for a in F.arms))
    gem_col = spec.get("gem", "#2f8f6a")
    has_sleeve = bool(getattr(F, "sleeve", 0))
    t_keyura = (0.71 if v == "side" else 0.69) if has_sleeve else 0.48

    for a in F.arms:
        is_far = (a.sd == fd) or a.back
        lay = "arms_back" if is_far else "arms"
        if v == "side":
            ul = a.ul * ((.78 if F.age == "infant" else .84) if is_kid else 1.0)
            fl = a.fl * ((.78 if F.age == "infant" else .84) if is_kid else 1.0)
            sx = 540 + (fd * (14 + 14 * bm["db"]) if is_far else -fd * (14 + 12 * bm["db"]))
            sy = 982 + a.dy
            if is_kid:
                sy = 905 + (sy - 905) * 0.88
            if is_def_stand:
                u_ang = 12.0 if is_far else -7.0
                f_ang = 26.0 if is_far else 11.0
            elif prof:
                u_ang = (a.sd * a.upper) * fd
                f_ang = u_ang + (22.0 if u_ang > 4.0 else 12.0)
            else:
                u_ang = (a.sd * a.upper) * fd
                raw_f = (a.sd * a.fore) * fd
                if (a.sd * fd) < 0 and a.fore > a.upper:
                    f_ang = min(u_ang - 6.0, raw_f)
                else:
                    f_ang = max(u_ang + 6.0, raw_f)
            ex = sx + fd * ul * math.sin(math.radians(u_ang))
            ey = sy + ul * math.cos(math.radians(u_ang))
            wx = ex + fd * fl * math.sin(math.radians(f_ang))
            wy = ey + fl * math.cos(math.radians(f_ang))
            S, E, W = (sx, sy), (ex, ey), (wx, wy)
            cU = ((sx + ex) * .5 - fd * 10, (sy + ey) * .5)
            cF = ((ex + wx) * .5 - fd * 8, (ey + wy) * .5)
            w_sc = (0.42 + 0.58 * b_eff) * (.90 if F.gender == "female" else 1.0)
            sc_a = w_sc * (0.86 if is_far else 0.94)
        else:
            sw_a = (F.sw * (0.72 if is_far else 0.94)) - (10 if is_kid else 6)
            _ul0, _fl0 = a.ul, a.fl
            if is_kid:
                _af = .78 if F.age == "infant" else .84
                a.ul, a.fl = _ul0 * _af, _fl0 * _af
            S, E, W = a.joints(sw_a)
            a.ul, a.fl = _ul0, _fl0
            if is_kid:
                _dy_k = (905 + (S[1] - 905) * 0.88) - S[1]
                S, E, W = (S[0], S[1] + _dy_k), (E[0], E[1] + _dy_k), (W[0], W[1] + _dy_k)
            sd = a.sd
            cU = ((S[0] + E[0]) * .5 + sd * 12, (S[1] + E[1]) * .5)
            cF = ((E[0] + W[0]) * .5 + sd * 8, (E[1] + W[1]) * .5)
            w_sc = (0.40 + 0.60 * b_eff) * (.94 if is_far else 1.0)
            sc_a = w_sc * (0.88 if is_far else 0.95)

        aU = math.degrees(math.atan2(E[1] - S[1], E[0] - S[0])) + 90
        aF = math.degrees(math.atan2(W[1] - E[1], W[0] - E[0])) + 90

        # 1) Ornate gold keyura armlet with pearl bead drops & ruby/emerald kundan gems
        ux, uy = _q(S, cU, E, t_keyura)
        keyura = (
            f'<g transform="translate({ux:.1f} {uy:.1f}) rotate({aU:.1f}) scale({sc_a:.2f})">'
            f'<path d="M-44 -14 Q0 -27 44 -14 L40 16 Q0 28 -40 16 Z" fill="{GOLD}" stroke-width="5.5"/>'
            f'<path d="M-36 -9 Q0 -19 36 -9" fill="none" stroke="#fff3c0" stroke-width="3.8" opacity=".88"/>'
            f'<path d="M-26 17 l5 12 l5 -12 M-8 21 l5 12 l5 -12 M8 21 l5 12 l5 -12 M22 17 l5 12 l5 -12" fill="{GOLD}" stroke-width="3.4"/>'
            f'<circle cx="-21" cy="30" r="2.6" fill="#faf0dc" stroke="{INK}" stroke-width="1.3"/>'
            f'<circle cx="-3" cy="34" r="2.8" fill="#faf0dc" stroke="{INK}" stroke-width="1.3"/>'
            f'<circle cx="13" cy="34" r="2.8" fill="#faf0dc" stroke="{INK}" stroke-width="1.3"/>'
            f'<circle cx="27" cy="30" r="2.6" fill="#faf0dc" stroke="{INK}" stroke-width="1.3"/>'
            f'<path d="M-6 -18 L0 -31 L6 -18 Z" fill="{RED}" stroke-width="3.6"/>'
            f'<circle cy="0" r="8.2" fill="{RED}" stroke-width="3.6"/>'
            f'<circle cx="-2.2" cy="-2.2" r="2.2" fill="#fff3c0" stroke="none"/>'
            f'<circle cx="-22" cy="0" r="4.6" fill="{gem_col}" stroke-width="2.6"/>'
            f'<circle cx="22" cy="0" r="4.6" fill="{gem_col}" stroke-width="2.6"/></g>'
        )

        # 2) Gold forearm kada with warm highlight & ruby center
        kx, ky = _q(E, cF, W, 0.30)
        kada = (
            f'<g transform="translate({kx:.1f} {ky:.1f}) rotate({aF:.1f}) scale({sc_a:.2f})">'
            f'<ellipse rx="32" ry="9.5" fill="{GOLD}" stroke-width="4.6"/>'
            f'<path d="M-22 -3 Q0 -7 22 -3" fill="none" stroke="#fff3c0" stroke-width="2.4" opacity=".84" stroke-linecap="round"/>'
            f'<circle r="4.6" fill="{RED}" stroke-width="2.6"/>'
            f'<circle cx="-1.4" cy="-1.4" r="1.4" fill="#fff3c0" stroke="none"/></g>'
        )

        # 3) Stacked gold & crimson kankana wrist bangles with 2.5D specular luster
        bangles = ""
        for tb, col_b in ((0.60, GOLD), (0.68, "#c0392b"), (0.76, GOLD), (0.84, "#c0392b")):
            bx_, by_ = _q(E, cF, W, tb)
            hl_b = "#fff3c0" if col_b == GOLD else "#f4a498"
            bangles += (
                f'<g transform="translate({bx_:.1f} {by_:.1f}) rotate({aF:.1f}) scale({sc_a:.2f})">'
                f'<ellipse rx="26" ry="7.6" fill="{col_b}" stroke-width="3.6"/>'
                f'<path d="M-16 -2.2 Q0 -5.2 16 -2.2" fill="none" stroke="{hl_b}" stroke-width="1.9" opacity=".82" stroke-linecap="round"/></g>'
            )

        # 4) Delicate wrist-clasp pearl & sacred alta palm-center mudra bindu on open blessing hands
        mudra_fx = ""
        wx_m, wy_m = _q(E, cF, W, 0.90)
        mudra_fx += (
            f'<g transform="translate({wx_m:.1f} {wy_m:.1f}) rotate({aF:.1f}) scale({sc_a:.2f})">'
            f'<circle cx="0" cy="0" r="4.2" fill="#faf0dc" stroke="{GOLD_D}" stroke-width="1.8"/></g>'
        )
        if a.hand == "open" and not a.hold:
            # Subtle vermilion alta lotus bindu centered on open blessing palm
            ux_d = (W[0] - E[0])
            uy_d = (W[1] - E[1])
            d_len = math.hypot(ux_d, uy_d) or 1.0
            px_m = W[0] + (ux_d / d_len) * (16.0 * sc_a)
            py_m = W[1] + (uy_d / d_len) * (16.0 * sc_a)
            mudra_fx += (
                f'<circle cx="{px_m:.1f}" cy="{py_m:.1f}" r="{5.5 * sc_a:.1f}" fill="#c83232" opacity=".68" stroke="none"/>'
                f'<circle cx="{px_m:.1f}" cy="{py_m:.1f}" r="{2.3 * sc_a:.1f}" fill="#fff3c0" opacity=".82" stroke="none"/>'
            )
        F.add(lay, keyura + kada + bangles + mudra_fx)



# ---------------------------------------------------------------- v44.0.0 Major Devis 2.5D Anatomy, Crown & Jewelry Studio
def _devi_jhumka_svg(cx, cy, scale=1.0, gold=GOLD, gem=RED, pearl="#faf0dc", ink=INK, style="jhumka"):
    """Ornate golden jhumka or chandbali earring (lotus stud + fluted bell dome or crescent filigree + pearl fringe)."""
    gd_dk = mix(gold, "#4a2c08", 0.42)
    gl = "#fff3c0"
    if style == "chandbali":
        return (
            f'<g transform="translate({cx:.1f} {cy:.1f}) scale({scale:.2f})">'
            f'<circle cx="0" cy="0" r="8.2" fill="{gold}" stroke="{ink}" stroke-width="2.8"/>'
            f'<circle cx="0" cy="0" r="3.8" fill="{gem}" stroke="{ink}" stroke-width="1.5"/>'
            f'<circle cx="-2.0" cy="-2.0" r="1.4" fill="{gl}" stroke="none"/>'
            f'<path d="M0 8.2 V13" stroke="{gd_dk}" stroke-width="3.0" stroke-linecap="round"/>'
            # Crescent chandbali filigree frame
            f'<path d="M-13 18 A15 15 0 1 0 13 18 A11 11 0 1 1 -13 18 Z" fill="{gold}" stroke="{ink}" stroke-width="2.8" stroke-linejoin="round"/>'
            f'<path d="M-10 22 A11 11 0 0 0 10 22" fill="none" stroke="{gl}" stroke-width="2.0" opacity=".84" stroke-linecap="round"/>'
            f'<circle cx="0" cy="23" r="4.6" fill="{gem}" stroke="{ink}" stroke-width="1.6"/>'
            f'<circle cx="-1.3" cy="21.7" r="1.4" fill="{gl}" stroke="none"/>'
            f'<circle cx="-11" cy="35" r="2.6" fill="{pearl}" stroke="{ink}" stroke-width="1.3"/>'
            f'<circle cx="-5.5" cy="38.5" r="2.8" fill="{pearl}" stroke="{ink}" stroke-width="1.3"/>'
            f'<circle cx="0" cy="40" r="3.1" fill="{pearl}" stroke="{ink}" stroke-width="1.3"/>'
            f'<circle cx="5.5" cy="38.5" r="2.8" fill="{pearl}" stroke="{ink}" stroke-width="1.3"/>'
            f'<circle cx="11" cy="35" r="2.6" fill="{pearl}" stroke="{ink}" stroke-width="1.3"/>'
            f'</g>'
        )
    return (
        f'<g transform="translate({cx:.1f} {cy:.1f}) scale({scale:.2f})">'
        # Top lotus floral stud on earlobe
        f'<circle cx="0" cy="0" r="8.8" fill="{gold}" stroke="{ink}" stroke-width="3.0"/>'
        f'<circle cx="0" cy="0" r="4.2" fill="{gem}" stroke="{ink}" stroke-width="1.6"/>'
        f'<circle cx="-2.2" cy="-2.2" r="1.5" fill="{gl}" stroke="none"/>'
        # Connecting gold bead link
        f'<path d="M0 8.8 V14.5" stroke="{gd_dk}" stroke-width="3.2" stroke-linecap="round"/>'
        f'<circle cx="0" cy="11.8" r="2.6" fill="{gold}" stroke="{ink}" stroke-width="1.3"/>'
        # Fluted bell dome (jhumka) with chasing ribs & ruby enamel rim
        f'<path d="M-14.5 32.5 Q-12.5 14 0 13 Q12.5 14 14.5 32.5 Q0 38 -14.5 32.5 Z" fill="{gold}" stroke="{ink}" stroke-width="3.0" stroke-linejoin="round"/>'
        f'<path d="M-9.5 29.5 Q-7 17 -1 15 M2 15 Q8 18 9.5 29.5 M0 15 V31" fill="none" stroke="{gd_dk}" stroke-width="1.7" opacity=".68"/>'
        f'<path d="M-7.5 25 Q-4.2 17 0 16" fill="none" stroke="{gl}" stroke-width="2.2" opacity=".86" stroke-linecap="round"/>'
        f'<path d="M-13.5 31.5 Q0 36.5 13.5 31.5" fill="none" stroke="{gem}" stroke-width="2.8" stroke-linecap="round"/>'
        # Hanging warm-ivory pearl droplet fringe
        f'<circle cx="-11.5" cy="38.5" r="2.8" fill="{pearl}" stroke="{ink}" stroke-width="1.4"/>'
        f'<circle cx="-5.8" cy="41.2" r="3.0" fill="{pearl}" stroke="{ink}" stroke-width="1.4"/>'
        f'<circle cx="0" cy="42.4" r="3.3" fill="{pearl}" stroke="{ink}" stroke-width="1.4"/>'
        f'<circle cx="5.8" cy="41.2" r="3.0" fill="{pearl}" stroke="{ink}" stroke-width="1.4"/>'
        f'<circle cx="11.5" cy="38.5" r="2.8" fill="{pearl}" stroke="{ink}" stroke-width="1.4"/>'
        f'</g>'
    )


def _strip_builtin_earrings_view(F):
    """Remove duplicate built-in crayon_human/myth_shakti earring fragments from head_fx in 3/4 & side views
    while preserving side-view ear skin contours (which reference _skin))."""
    v = getattr(F, "view", "front")
    if v not in ("three_quarter", "side"):
        return
    hfx = F.layers.get("head_fx")
    if not hfx:
        return
    kept = []
    for frag in hfx:
        if "_skin)" in frag:
            kept.append(frag)
            continue
        is_earring = (
            'r="12.5"' in frag
            or 'r="14"' in frag
            or 'r="16"' in frag
            or 'r="18"' in frag
            or "translate(424" in frag
            or "translate(426" in frag
            or "translate(428" in frag
            or "translate(496" in frag
            or "translate(498" in frag
            or "translate(500" in frag
            or 'cy="788"' in frag
            or 'cy="790"' in frag
            or 'cy="792"' in frag
            or 'cy="794"' in frag
            or 'cy="796"' in frag
            or 'cy="798"' in frag
            or 'cy="800"' in frag
            or 'cy="802"' in frag
        )
        if not is_earring:
            kept.append(frag)
    F.layers["head_fx"] = kept


def _flush_karanda_mukuta_seating(F, gold=GOLD, gem1=RED, gem2="#2f8f6a"):
    """Seat karanda_makuta flush onto the cranium hairline in 3/4 and side views with a snug
    jewelled mukuta-patta circlet band, scalloped lotus-petal rim, pearl swag, and hairline shadow."""
    v = getattr(F, "view", "front")
    if v not in ("three_quarter", "side"):
        return
    hw = F.layers.get("headwear")
    if not hw:
        return
    gd = gold
    gl = "#fff3c0"
    dk = mix(gd, "#4a2c08", 0.46)
    g2 = mix(gd, "#fff6d0", 0.14)
    pearl = "#faf0dc"

    if v == "three_quarter":
        # Shift karanda_makuta 12px down so its built-in base seats directly on the 3/4 cranium hairline,
        # cast a two-tier warm-plum brow shadow cleanly onto the forehead, and wrap a seamless 20px flush mukuta-patta circlet
        shifted = [f'<g transform="translate(0 12)">{frag}</g>' for frag in hw]
        circlet = (
            # Two-tier soft brow-cast shadow cleanly underneath the circlet rim
            f'<path d="M446 632 Q550 584 642 628 L640 652 Q550 608 448 654 Z" fill="#2a1d3a" opacity=".13" stroke="none"/>'
            f'<path d="M446 632 Q550 584 642 628 L640 643 Q550 598 448 645 Z" fill="#2a1d3a" opacity=".23" stroke="none"/>'
            # Seamless 20px golden mukuta-patta circlet band hiding any base-rim step
            f'<path d="M446 634 Q550 586 642 628 L637 608 Q550 568 451 612 Z" fill="{gd}" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
            f'<path d="M452 620 Q550 577 634 615" fill="none" stroke="{gl}" stroke-width="3.0" opacity=".90" stroke-linecap="round"/>'
            f'<path d="M450 629 Q550 585 638 624" fill="none" stroke="{dk}" stroke-width="1.8" opacity=".55" stroke-linecap="round"/>'
            + "".join(
                f'<path d="M{px - 7.5} {py} Q{px} {py - 10} {px + 7.5} {py} Z" fill="{g2}" stroke="{dk}" stroke-width="1.7"/>'
                for px, py in ((476, 617), (506, 605), (534, 599), (562, 597), (590, 601), (616, 610))
            )
            + f'<circle cx="560" cy="605" r="7.0" fill="{gem1}" stroke="{INK}" stroke-width="2.2"/>'
            + f'<circle cx="557.8" cy="602.6" r="2.1" fill="{gl}" stroke="none"/>'
            + f'<circle cx="504" cy="613" r="5.2" fill="{gem2}" stroke="{INK}" stroke-width="1.9"/>'
            + f'<circle cx="502.5" cy="611.2" r="1.5" fill="{gl}" stroke="none"/>'
            + f'<circle cx="610" cy="612" r="5.0" fill="{gem2}" stroke="{INK}" stroke-width="1.9"/>'
            + f'<circle cx="608.6" cy="610.3" r="1.4" fill="{gl}" stroke="none"/>'
            + f'<ellipse cx="448" cy="628" rx="6.8" ry="9.8" fill="{gd}" stroke="{INK}" stroke-width="2.2"/>'
            + f'<circle cx="448" cy="628" r="2.9" fill="{gem1}" stroke="{INK}" stroke-width="1.2"/>'
            + f'<circle cx="446.8" cy="626.4" r="1.1" fill="{gl}" stroke="none"/>'
            + f'<path d="M458 631 Q506 641 560 622 Q604 636 632 626" fill="none" stroke="{pearl}" stroke-width="2.3" stroke-dasharray="2.5 5.5" stroke-linecap="round" opacity=".90"/>'
        )
        shifted.append(F._mirror(circlet))
        F.layers["headwear"] = shifted
        return

    if v == "side":
        hm = F._head_metrics_side()
        ox, fx, ty = hm["occ_x"], hm["fore_x"], hm["top_y"] + 15.0
        x0 = ox + 17.0
        x1 = fx - 13.0
        cx = (x0 + x1) * 0.5
        shifted = [f'<g transform="translate(0 14)">{frag}</g>' for frag in hw]
        circlet_s = (
            # Two-tier soft warm-plum brow-cast shadow cleanly underneath the side circlet
            f'<path d="M{x0 - 1:.1f} {ty + 30:.1f} Q{cx + 8:.1f} {ty + 12:.1f} {x1:.1f} {ty + 24:.1f} L{x1 - 2:.1f} {ty + 44:.1f} Q{cx + 8:.1f} {ty + 32:.1f} {x0:.1f} {ty + 48:.1f} Z" fill="#2a1d3a" opacity=".13" stroke="none"/>'
            f'<path d="M{x0 - 1:.1f} {ty + 30:.1f} Q{cx + 8:.1f} {ty + 12:.1f} {x1:.1f} {ty + 24:.1f} L{x1 - 2:.1f} {ty + 36:.1f} Q{cx + 8:.1f} {ty + 24:.1f} {x0:.1f} {ty + 41:.1f} Z" fill="#2a1d3a" opacity=".23" stroke="none"/>'
            # Seamless 19px flush side circlet band hiding base-rim step
            f'<path d="M{x0:.1f} {ty + 30:.1f} Q{cx + 8:.1f} {ty + 12:.1f} {x1:.1f} {ty + 24:.1f} L{x1 - 3:.1f} {ty + 6:.1f} Q{cx + 7:.1f} {ty - 5:.1f} {x0 + 3:.1f} {ty + 11:.1f} Z" fill="{gd}" stroke="{INK}" stroke-width="4.6" stroke-linejoin="round"/>'
            f'<path d="M{x0 + 6:.1f} {ty + 19:.1f} Q{cx + 8:.1f} {ty + 4:.1f} {x1 - 6:.1f} {ty + 15:.1f}" fill="none" stroke="{gl}" stroke-width="2.8" opacity=".90" stroke-linecap="round"/>'
            f'<path d="M{x0 + 5:.1f} {ty + 27:.1f} Q{cx + 8:.1f} {ty + 12:.1f} {x1 - 5:.1f} {ty + 22:.1f}" fill="none" stroke="{dk}" stroke-width="1.6" opacity=".52" stroke-linecap="round"/>'
            + "".join(
                f'<path d="M{px - 7:.1f} {py:.1f} Q{px:.1f} {py - 9.5:.1f} {px + 7:.1f} {py:.1f} Z" fill="{g2}" stroke="{dk}" stroke-width="1.6"/>'
                for px, py in ((x0 + 26, ty + 14), (cx - 18, ty + 7), (cx + 16, ty + 5), (x1 - 26, ty + 11))
            )
            + f'<circle cx="{x1 - 14:.1f}" cy="{ty + 15:.1f}" r="6.0" fill="{gem1}" stroke="{INK}" stroke-width="2.0"/>'
            + f'<circle cx="{x1 - 15.6:.1f}" cy="{ty + 13.2:.1f}" r="1.8" fill="{gl}" stroke="none"/>'
            + f'<circle cx="{cx + 12:.1f}" cy="{ty + 12:.1f}" r="5.4" fill="{gem2}" stroke="{INK}" stroke-width="1.9"/>'
            + f'<circle cx="{cx + 10.6:.1f}" cy="{ty + 10.4:.1f}" r="1.5" fill="{gl}" stroke="none"/>'
            + f'<circle cx="{x0 + 30:.1f}" cy="{ty + 18:.1f}" r="4.8" fill="{gem1}" stroke="{INK}" stroke-width="1.8"/>'
            + f'<circle cx="{x0 + 28.8:.1f}" cy="{ty + 16.6:.1f}" r="1.4" fill="{gl}" stroke="none"/>'
            + f'<ellipse cx="{cx - 18:.1f}" cy="{ty + 22:.1f}" rx="6.0" ry="8.8" fill="{gd}" stroke="{INK}" stroke-width="2.0"/>'
            + f'<circle cx="{cx - 18:.1f}" cy="{ty + 22:.1f}" r="2.6" fill="{gem1}" stroke="{INK}" stroke-width="1.1"/>'
            + f'<circle cx="{cx - 19.0:.1f}" cy="{ty + 20.6:.1f}" r="1.0" fill="{gl}" stroke="none"/>'
            + f'<path d="M{x0 + 8:.1f} {ty + 27:.1f} Q{cx + 6:.1f} {ty + 34:.1f} {x1 - 8:.1f} {ty + 21:.1f}" fill="none" stroke="{pearl}" stroke-width="2.1" stroke-dasharray="2.5 5.5" stroke-linecap="round" opacity=".88"/>'
        )
        shifted.append(F._mirror(circlet_s))
        F.layers["headwear"] = shifted


def _devi_lotus_eyes_view(F, deity="chandika"):
    """Expressive lotus-petal eyes with curved kohl upper lid, curled upper eyelashes,
    and warm-ivory dual catchlights across 3/4 and side views (skipped when blinking/closed)."""
    v = getattr(F, "view", "front")
    if v not in ("three_quarter", "side"):
        return
    blink = float(getattr(F, "blink", 0.0) or 0.0)
    lid = float(getattr(F, "lid", 0.0) or 0.0)
    if blink >= 0.45 or lid >= 0.65:
        return
    kohl = "#231732"
    gl_main = "#fff6e0"
    gl_sub = "#fff0cf"
    crease = "#a46a46" if deity != "kali" else "#141a38"

    if v == "three_quarter":
        eyes_tq = (
            # Near (left) sculpted lotus eye hugging exact 3/4 sclera (cx=523.5, cy=752, rx=26.5, ry=11.5; iris cx=527.5, cy=754.2):
            # sleek calligraphic kohl upper-lash rim, 3 curled upturned outer lashes, soft eyelid crease & twin warm-ivory catchlights
            f'<path d="M491.5 748.5 Q499.0 745.5 505.5 742.2 Q524.0 737.6 549.2 747.8 Q550.8 749.6 548.8 750.6 Q524.0 742.2 504.5 747.4 Q496.5 750.8 491.5 748.5 Z" fill="{kohl}" stroke="none"/>'
            f'<path d="M497.0 746.5 Q490.0 742.2 485.5 737.2 M501.5 744.2 Q495.5 739.6 492.5 735.8 M506.5 742.4 Q502.2 738.5 500.2 735.6" fill="none" stroke="{kohl}" stroke-width="2.0" stroke-linecap="round"/>'
            f'<path d="M499.5 736.2 Q524.0 730.8 547.0 739.2" fill="none" stroke="{crease}" stroke-width="1.7" opacity=".54" stroke-linecap="round"/>'
            f'<path d="M501.0 761.0 Q524.0 766.0 546.0 760.0" fill="none" stroke="{kohl}" stroke-width="1.7" opacity=".48" stroke-linecap="round"/>'
            f'<circle cx="524.2" cy="750.4" r="3.2" fill="{gl_main}" stroke="none"/>'
            f'<circle cx="530.8" cy="757.2" r="1.7" fill="{gl_sub}" opacity=".94" stroke="none"/>'
            # Far (right) sculpted lotus eye hugging exact 3/4 sclera (cx=608, cy=752, rx=20.7, ry=11.5; iris cx=612, cy=754.2):
            f'<path d="M587.2 748.4 Q604.5 738.2 622.2 742.8 Q628.8 745.8 634.2 744.6 Q629.5 749.8 622.0 747.8 Q605.0 742.8 588.2 750.4 Z" fill="{kohl}" stroke="none"/>'
            f'<path d="M624.5 745.2 Q630.8 741.0 635.0 736.8 M620.5 743.2 Q625.5 739.2 628.5 736.0" fill="none" stroke="{kohl}" stroke-width="1.8" stroke-linecap="round"/>'
            f'<path d="M590.0 737.2 Q608.0 731.8 625.0 738.8" fill="none" stroke="{crease}" stroke-width="1.6" opacity=".50" stroke-linecap="round"/>'
            f'<path d="M592.0 760.6 Q608.0 765.2 623.0 759.6" fill="none" stroke="{kohl}" stroke-width="1.6" opacity=".46" stroke-linecap="round"/>'
            f'<circle cx="609.2" cy="750.4" r="2.8" fill="{gl_main}" stroke="none"/>'
            f'<circle cx="614.4" cy="757.0" r="1.5" fill="{gl_sub}" opacity=".92" stroke="none"/>'
        )
        F.add("face", F._mirror(eyes_tq))
        return

    if v == "side":
        hm = F._head_metrics_side()
        ex, ey = hm["eye_x"], hm["eye_y"]
        eyes_s = (
            # Profile sculpted lotus eye hugging EXACT side sclera quadratic (M ex-19.6 ey+1.5 Q ex-1.0 ey-14.4 ex+15.1 ey-6.3):
            # zero floating lid gap, delicate curled upturned outer lashes, soft eyelid crease & twin warm-ivory iris catchlights
            f'<path d="M{ex - 23.2:.1f} {ey + 1.4:.1f} Q{ex - 1.0:.1f} {ey - 16.6:.1f} {ex + 16.4:.1f} {ey - 6.6:.1f} Q{ex + 15.6:.1f} {ey - 4.4:.1f} {ex + 14.4:.1f} {ey - 5.0:.1f} Q{ex - 1.0:.1f} {ey - 12.0:.1f} {ex - 19.6:.1f} {ey + 2.0:.1f} Z" fill="{kohl}" stroke="none"/>'
            f'<path d="M{ex - 19.2:.1f} {ey + 0.8:.1f} Q{ex - 25.0:.1f} {ey - 2.6:.1f} {ex - 27.8:.1f} {ey - 6.8:.1f} M{ex - 15.6:.1f} {ey - 2.4:.1f} Q{ex - 20.8:.1f} {ey - 6.2:.1f} {ex - 23.0:.1f} {ey - 10.0:.1f}" fill="none" stroke="{kohl}" stroke-width="2.0" stroke-linecap="round"/>'
            f'<path d="M{ex - 16.5:.1f} {ey - 9.2:.1f} Q{ex - 0.5:.1f} {ey - 19.8:.1f} {ex + 15.2:.1f} {ey - 11.4:.1f}" fill="none" stroke="{crease}" stroke-width="1.7" opacity=".52" stroke-linecap="round"/>'
            f'<path d="M{ex - 15.8:.1f} {ey + 5.2:.1f} Q{ex - 1.0:.1f} {ey + 10.8:.1f} {ex + 12.6:.1f} {ey + 6.8:.1f}" fill="none" stroke="{kohl}" stroke-width="1.7" opacity=".48" stroke-linecap="round"/>'
            f'<circle cx="{ex + 9.4:.1f}" cy="{ey - 1.2:.1f}" r="2.8" fill="{gl_main}" stroke="none"/>'
            f'<circle cx="{ex + 12.2:.1f}" cy="{ey + 3.8:.1f}" r="1.5" fill="{gl_sub}" opacity=".92" stroke="none"/>'
        )
        F.add("face", F._mirror(eyes_s))


def _devi_floral_garland_view(F, spec):
    """Lush contour-hugging floral/lotus garland (pushpa-mala) draped cleanly below the necklaces
    in 3/4 and side views using each Devi's canon garland palette."""
    v = getattr(F, "view", "front")
    if v not in ("three_quarter", "side"):
        return
    gar = spec.get("garland")
    if not gar or len(gar) < 2:
        return
    c1, c2 = gar[0], gar[1]
    stem = "#386b42"
    gl = "#fff3c0"
    gold = spec.get("trim", GOLD)

    def _bloom(x, y, col, r=7.5, lotus=False):
        if lotus:
            return (
                f'<g transform="translate({x:.1f} {y:.1f})">'
                f'<path d="M{-r * 1.6:.1f} 1 Q{-r * 1.1:.1f} {-r * 0.8:.1f} {-r * 0.5:.1f} 1 Q{-r * 1.1:.1f} {r * 0.9:.1f} {-r * 1.6:.1f} 1 Z" fill="{stem}" stroke="{INK}" stroke-width="1.5"/>'
                f'<path d="M{r * 1.6:.1f} 1 Q{r * 1.1:.1f} {-r * 0.8:.1f} {r * 0.5:.1f} 1 Q{r * 1.1:.1f} {r * 0.9:.1f} {r * 1.6:.1f} 1 Z" fill="{stem}" stroke="{INK}" stroke-width="1.5"/>'
                f'<path d="M{-r * 1.45:.1f} 0 Q{-r * 0.75:.1f} {-r * 1.35:.1f} 0 {-r * 0.45:.1f} Q{r * 0.75:.1f} {-r * 1.35:.1f} {r * 1.45:.1f} 0 Q{r * 0.65:.1f} {r * 1.25:.1f} 0 {r * 0.75:.1f} Q{-r * 0.65:.1f} {r * 1.25:.1f} {-r * 1.45:.1f} 0 Z" fill="{col}" stroke="{INK}" stroke-width="2.0"/>'
                f'<path d="M0 {-r * 1.2:.1f} Q{r * 0.55:.1f} {-r * 0.3:.1f} 0 {r * 0.5:.1f} Q{-r * 0.55:.1f} {-r * 0.3:.1f} 0 {-r * 1.2:.1f} Z" fill="{mix(col, gl, 0.35)}" stroke="{INK}" stroke-width="1.4"/>'
                f'<circle r="{r * 0.42:.1f}" fill="{gold}" stroke="{INK}" stroke-width="1.4"/>'
                f'<circle cx="-1.5" cy="-1.5" r="1.4" fill="{gl}" stroke="none"/></g>'
            )
        return (
            f'<g transform="translate({x:.1f} {y:.1f})">'
            f'<path d="M{-r * 1.1:.1f} 0 Q{-r * 0.6:.1f} {-r * 1.05:.1f} 0 {-r * 0.45:.1f} Q{r * 0.6:.1f} {-r * 1.05:.1f} {r * 1.1:.1f} 0 Q{r * 0.6:.1f} {r * 1.05:.1f} 0 {r * 0.45:.1f} Q{-r * 0.6:.1f} {r * 1.05:.1f} {-r * 1.1:.1f} 0 Z" fill="{col}" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle r="{r * 0.38:.1f}" fill="{gold}" stroke="{INK}" stroke-width="1.2"/>'
            f'<circle cx="-1.4" cy="-1.4" r="{r * 0.26:.1f}" fill="{gl}" opacity=".88" stroke="none"/></g>'
        )

    if v == "three_quarter":
        pts_l = [_q((494, 934), (506, 1138), (558, 1166), t / 6) for t in range(7)]
        pts_r = [_q((558, 1166), (604, 1138), (602, 938), t / 6) for t in range(1, 7)]
        pts = pts_l + pts_r
        cord = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        blooms = "".join(
            _bloom(x, y, c1 if i % 2 == 0 else c2, r=(9.5 if i == 6 else 7.2), lotus=(i == 6))
            for i, (x, y) in enumerate(pts[1:-1], start=1)
        )
        F.add("front", F._mirror(
            f'<path d="{cord}" fill="none" stroke="{stem}" stroke-width="6.5" stroke-linecap="round" opacity=".88"/>'
            f'{blooms}'
        ))
        return

    if v == "side":
        bm = F._body_metrics_side()
        nk_b, cx_f = bm["nk_b"], bm["chest_x"]
        # Curve gracefully slightly below the lamba haram pendant (y=1072) so necklace & pushpa-mala never collide
        pts = [_q((nk_b + 22, 934), (cx_f - 32, 1068), (cx_f - 12, 1188), t / 8) for t in range(9)]
        cord = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        blooms = "".join(
            _bloom(x, y, c1 if i % 2 == 0 else c2, r=(9.2 if i == 8 else 6.9), lotus=(i == 8))
            for i, (x, y) in enumerate(pts[1:], start=1)
        )
        F.add("front", F._mirror(
            f'<path d="{cord}" fill="none" stroke="{stem}" stroke-width="5.8" stroke-linecap="round" opacity=".88"/>'
            f'{blooms}'
        ))


def _add_devi_nupura_anklets_view(F, spec, deity="chandika"):
    """Ornate golden nupura anklets with pearl ghungroo bells & ruby clasp rendered cleanly
    right at the ankle/instep junction in 3/4 and side views (when standing in default stance)."""
    v = getattr(F, "view", "front")
    if v not in ("three_quarter", "side"):
        return
    if getattr(F, "pose", "stand") == "seat":
        return
    legs_d = getattr(F, "legs", None) or {}
    if isinstance(legs_d, dict) and legs_d:
        max_th = max(abs(float(legs_d.get(s, {}).get("thigh", 0))) for s in ("L", "R") if isinstance(legs_d.get(s), dict)) if any(isinstance(legs_d.get(s), dict) for s in ("L", "R")) else 0.0
        if max_th > 14.0:
            return
    gold = spec.get("trim", GOLD)
    gl = "#fff3c0"
    pearl = "#faf0dc"
    gem1 = RED
    is_kali = (deity == "kali")
    ay = 1856.0 if is_kali else 1868.0
    target_layer = "legs" if is_kali else "lower2"

    def _anklet_band(cx, cy, rx=22.0, scale=1.0):
        return (
            f'<g transform="translate({cx:.1f} {cy:.1f}) scale({scale:.2f})">'
            f'<path d="M{-rx:.1f} -4 Q0 8 {rx:.1f} -4 L{rx + 2:.1f} 5 Q0 17 {-rx - 2:.1f} 5 Z" fill="{gold}" stroke="{INK}" stroke-width="3.0" stroke-linejoin="round"/>'
            f'<path d="M{-rx + 3:.1f} -1 Q0 10 {rx - 3:.1f} -1" fill="none" stroke="{gl}" stroke-width="1.8" opacity=".86" stroke-linecap="round"/>'
            f'<circle cx="0" cy="6" r="3.6" fill="{gem1}" stroke="{INK}" stroke-width="1.4"/>'
            f'<circle cx="-13" cy="9" r="2.6" fill="{pearl}" stroke="{INK}" stroke-width="1.2"/>'
            f'<circle cx="-6" cy="11.5" r="2.7" fill="{pearl}" stroke="{INK}" stroke-width="1.2"/>'
            f'<circle cx="6" cy="11.5" r="2.7" fill="{pearl}" stroke="{INK}" stroke-width="1.2"/>'
            f'<circle cx="13" cy="9" r="2.6" fill="{pearl}" stroke="{INK}" stroke-width="1.2"/></g>'
        )

    if v == "three_quarter":
        ank = _anklet_band(499.0, ay, rx=21.0, scale=(1.00 if is_kali else 0.96)) + _anklet_band(601.5, ay, rx=19.5, scale=(0.96 if is_kali else 0.92))
        F.add(target_layer, F._mirror(ank))
    elif v == "side":
        ank = _anklet_band(561.0, ay, rx=18.5, scale=(0.94 if is_kali else 0.88)) + _anklet_band(521.0, ay, rx=20.5, scale=(0.98 if is_kali else 0.94))
        F.add(target_layer, F._mirror(ank))


def _devi_bindi_and_tikka_svg(F, deity="chandika", gold=GOLD, gem=RED):
    """Forehead bindi, delicate maang tikka chain & pendant, and Durga/Chandika sacred third eye
    aligned cleanly to facial centerlines across front, 3/4, and side views (stripping any duplicate
    myth_shakti forehead mark in 3/4 & side)."""
    v = getattr(F, "view", "front")
    gl = "#fff3c0"
    pearl = "#faf0dc"
    is_durga = deity in ("chandika", "durga")
    bindi_col = "#d44638" if deity == "saraswati" else "#c8242e"

    # Strip any prior offset forehead mark from myth_shakti._mark_view in 3/4 & side (guarantee zero double-bindi)
    if v in ("three_quarter", "side") and F.layers.get("face"):
        cleaned_face = []
        for idx_f, frag in enumerate(F.layers["face"]):
            if idx_f >= 1 and (
                "translate(569 696)" in frag
                or "translate(566 696)" in frag
                or 'cy="696.0"' in frag
                or 'cy="696"' in frag
                or ('cx="618.5"' in frag and '696' in frag)
                or ('cx="620.0"' in frag and '696' in frag)
            ):
                continue
            cleaned_face.append(frag)
        F.layers["face"] = cleaned_face

    if v == "front":
        cx = 540.0
        tikka = (
            f'<path d="M{cx:.1f} 624 V650" stroke="{gold}" stroke-width="3.0" stroke-linecap="round"/>'
            f'<circle cx="{cx:.1f}" cy="638" r="2.4" fill="{pearl}" stroke="{INK}" stroke-width="1.2"/>'
            f'<path d="M{cx:.1f} 648 Q{cx + 9:.1f} 658 {cx:.1f} 668 Q{cx - 9:.1f} 658 {cx:.1f} 648 Z" fill="{gold}" stroke="{INK}" stroke-width="2.4"/>'
            f'<circle cx="{cx:.1f}" cy="658" r="3.8" fill="{gem}" stroke="{INK}" stroke-width="1.4"/>'
            f'<circle cx="{cx:.1f}" cy="670" r="2.5" fill="{pearl}" stroke="{INK}" stroke-width="1.2"/>'
        )
        if is_durga:
            mark = (
                f'<path d="M{cx - 7.5:.1f} 696 Q{cx:.1f} 672 {cx + 7.5:.1f} 696 Q{cx:.1f} 718 {cx - 7.5:.1f} 696 Z" fill="#fff4e0" stroke="#7a121a" stroke-width="2.8"/>'
                f'<ellipse cx="{cx:.1f}" cy="696" rx="3.4" ry="7.2" fill="#c8242e" stroke="none"/>'
                f'<circle cx="{cx - 1:.1f}" cy="693" r="1.8" fill="{gl}" stroke="none"/>'
                f'<path d="M{cx - 10:.1f} 714 Q{cx:.1f} 722 {cx + 10:.1f} 714" fill="none" stroke="{gold}" stroke-width="2.2" opacity=".88" stroke-linecap="round"/>'
            )
        else:
            mark = (
                f'<path d="M{cx:.1f} 686 Q{cx + 7:.1f} 700 {cx:.1f} 712 Q{cx - 7:.1f} 700 {cx:.1f} 686 Z" fill="{bindi_col}" stroke="#6a1820" stroke-width="2.0"/>'
                f'<circle cx="{cx - 1.4:.1f}" cy="698" r="1.6" fill="{gl}" opacity=".85" stroke="none"/>'
                f'<path d="M{cx - 9:.1f} 712 Q{cx:.1f} 720 {cx + 9:.1f} 712" fill="none" stroke="{gold}" stroke-width="2.2" opacity=".88" stroke-linecap="round"/>'
            )
        F.add("face", tikka + mark)
        return

    if v == "three_quarter":
        cx = 566.0
        tikka = (
            f'<g transform="translate({cx:.1f} 662) scale(0.90 1) translate({-cx:.1f} -662)">'
            # Delicate sheesh-phool hairline chain sweeps seated cleanly below crown circlet
            f'<path d="M{cx - 44:.1f} 648 Q{cx - 20:.1f} 643 {cx:.1f} 641 Q{cx + 20:.1f} 643 {cx + 40:.1f} 649" fill="none" stroke="{gold}" stroke-width="2.1" opacity=".86" stroke-linecap="round"/>'
            f'<path d="M{cx:.1f} 636 V654" stroke="{gold}" stroke-width="3.0" stroke-linecap="round"/>'
            f'<circle cx="{cx:.1f}" cy="645" r="2.2" fill="{pearl}" stroke="{INK}" stroke-width="1.1"/>'
            f'<path d="M{cx:.1f} 652 Q{cx + 9.5:.1f} 662 {cx:.1f} 672 Q{cx - 9.5:.1f} 662 {cx:.1f} 652 Z" fill="{gold}" stroke="{INK}" stroke-width="2.4"/>'
            f'<circle cx="{cx:.1f}" cy="662" r="4.0" fill="{gem}" stroke="{INK}" stroke-width="1.4"/>'
            f'<circle cx="{cx - 1.1:.1f}" cy="660.5" r="1.3" fill="{gl}" stroke="none"/>'
            f'<circle cx="{cx:.1f}" cy="674.5" r="2.5" fill="{pearl}" stroke="{INK}" stroke-width="1.2"/></g>'
        )
        if is_durga:
            mark = (
                f'<g transform="translate({cx:.1f} 700) scale(0.88 1) translate({-cx:.1f} -700)">'
                f'<path d="M{cx - 9.5:.1f} 700 Q{cx:.1f} 672 {cx + 9.5:.1f} 700 Q{cx:.1f} 724 {cx - 9.5:.1f} 700 Z" fill="none" stroke="{gold}" stroke-width="2.2" opacity=".78"/>'
                f'<path d="M{cx - 7.5:.1f} 700 Q{cx:.1f} 676 {cx + 7.5:.1f} 700 Q{cx:.1f} 722 {cx - 7.5:.1f} 700 Z" fill="#fff4e0" stroke="#7a121a" stroke-width="2.8"/>'
                f'<ellipse cx="{cx:.1f}" cy="700" rx="3.5" ry="7.2" fill="#c8242e" stroke="none"/>'
                f'<circle cx="{cx - 1.1:.1f}" cy="696.8" r="1.8" fill="{gl}" stroke="none"/>'
                f'<path d="M{cx - 9.5:.1f} 720 Q{cx:.1f} 727 {cx + 9.5:.1f} 720" fill="none" stroke="{gold}" stroke-width="2.2" opacity=".90" stroke-linecap="round"/></g>'
            )
        else:
            mark = (
                f'<g transform="translate({cx:.1f} 703) scale(0.88 1) translate({-cx:.1f} -703)">'
                f'<path d="M{cx:.1f} 689 Q{cx + 7.2:.1f} 703 {cx:.1f} 716 Q{cx - 7.2:.1f} 703 {cx:.1f} 689 Z" fill="{bindi_col}" stroke="#6a1820" stroke-width="2.1"/>'
                f'<circle cx="{cx - 1.3:.1f}" cy="701" r="1.7" fill="{gl}" opacity=".90" stroke="none"/>'
                f'<path d="M{cx - 9:.1f} 717 Q{cx:.1f} 724 {cx + 9:.1f} 717" fill="none" stroke="{gold}" stroke-width="2.2" opacity=".90" stroke-linecap="round"/></g>'
            )
        F.add("face", F._mirror(tikka + mark))
        return

    if v == "side":
        hm = F._head_metrics_side()
        # Seat maang-tikka & bindi/third-eye flush onto the sloping profile forehead skin plane (never jutting past outline)
        fx_t = hm["brow_x"] - 15.5
        fx_m = hm["brow_x"] - 14.5
        # Perspective-wrapped sheesh-phool hairline chain tucking cleanly under crown circlet toward temple
        sheesh_s = (
            f'<path d="M{fx_t - 2:.1f} 642 Q{fx_t - 26:.1f} 644 {fx_t - 54:.1f} 653" fill="none" stroke="{gold}" stroke-width="2.1" opacity=".88" stroke-linecap="round"/>'
            f'<path d="M{fx_t - 4:.1f} 644 Q{fx_t - 26:.1f} 646 {fx_t - 50:.1f} 654" fill="none" stroke="{pearl}" stroke-width="2.0" stroke-dasharray="2 6" stroke-linecap="round" opacity=".88"/>'
        )
        tikka = (
            sheesh_s
            + f'<g transform="translate({fx_t:.1f} 660) scale(0.55 1) translate({-fx_t:.1f} -660)">'
            f'<path d="M{fx_t:.1f} 638 V652" stroke="{gold}" stroke-width="3.0" stroke-linecap="round"/>'
            f'<circle cx="{fx_t:.1f}" cy="645" r="2.1" fill="{pearl}" stroke="{INK}" stroke-width="1.0"/>'
            f'<path d="M{fx_t:.1f} 650 Q{fx_t + 9.2:.1f} 660 {fx_t:.1f} 670 Q{fx_t - 9.2:.1f} 660 {fx_t:.1f} 650 Z" fill="{gold}" stroke="{INK}" stroke-width="2.5"/>'
            f'<circle cx="{fx_t:.1f}" cy="660" r="3.9" fill="{gem}" stroke="{INK}" stroke-width="1.4"/>'
            f'<circle cx="{fx_t - 1.0:.1f}" cy="658.5" r="1.3" fill="{gl}" stroke="none"/>'
            f'<circle cx="{fx_t:.1f}" cy="672.5" r="2.3" fill="{pearl}" stroke="{INK}" stroke-width="1.2"/></g>'
        )
        if is_durga:
            mark = (
                f'<g transform="translate({fx_m:.1f} 700) scale(0.56 1) translate({-fx_m:.1f} -700)">'
                f'<path d="M{fx_m - 9.5:.1f} 700 Q{fx_m:.1f} 674 {fx_m + 9.5:.1f} 700 Q{fx_m:.1f} 724 {fx_m - 9.5:.1f} 700 Z" fill="none" stroke="{gold}" stroke-width="2.1" opacity=".80"/>'
                f'<path d="M{fx_m - 7.5:.1f} 700 Q{fx_m:.1f} 678 {fx_m + 7.5:.1f} 700 Q{fx_m:.1f} 722 {fx_m - 7.5:.1f} 700 Z" fill="#fff4e0" stroke="#7a121a" stroke-width="2.8"/>'
                f'<ellipse cx="{fx_m:.1f}" cy="700" rx="3.4" ry="7.0" fill="#c8242e" stroke="none"/>'
                f'<circle cx="{fx_m - 0.8:.1f}" cy="696.8" r="1.7" fill="{gl}" stroke="none"/>'
                f'<path d="M{fx_m - 8.2:.1f} 720 Q{fx_m:.1f} 726 {fx_m + 8.2:.1f} 720" fill="none" stroke="{gold}" stroke-width="2.0" opacity=".88" stroke-linecap="round"/></g>'
            )
        else:
            mark = (
                f'<g transform="translate({fx_m:.1f} 702) scale(0.58 1) translate({-fx_m:.1f} -702)">'
                f'<path d="M{fx_m:.1f} 689 Q{fx_m + 7.0:.1f} 702 {fx_m:.1f} 715 Q{fx_m - 7.0:.1f} 702 {fx_m:.1f} 689 Z" fill="{bindi_col}" stroke="#6a1820" stroke-width="2.2"/>'
                f'<circle cx="{fx_m - 1.1:.1f}" cy="700" r="1.7" fill="{gl}" opacity=".92" stroke="none"/>'
                f'<path d="M{fx_m - 7.8:.1f} 716 Q{fx_m:.1f} 722 {fx_m + 7.8:.1f} 716" fill="none" stroke="{gold}" stroke-width="2.1" opacity=".90" stroke-linecap="round"/></g>'
            )
        F.add("face", F._mirror(tikka + mark))


def _devi_regalia_and_anatomy_v44(F, spec, deity="chandika"):
    """v44.0.0 Major Devis studio pass:
    1) Neck-to-shoulder taper, clavicle modeling & multi-arm shoulder socket depth
    2) Fitted blouse sweetheart neckline piping
    3) Ornate waist kamarbandh with lotus medallion & hanging festoon swags
    4) 3-tier layered royal necklaces (kanthi choker + pearl ratnaharam + lamba haram pendant)
    5) Bell-shaped golden jhumka earrings with pearl drops
    6) Forehead bindi, maang tikka & Durga third-eye alignment
    7) Lustrous hair/braid flow with jasmine gajra accents & temple-border sari hem
    8) Front-view open-palm alta mudra & wrist-clasp accents
    All zero-ID-collision, warm grainy Shin-chan crayon palette only."""
    v = getattr(F, "view", "front")
    seated = getattr(F, "pose", "stand") == "seat"
    gold = spec.get("trim", GOLD)
    gd_dk = mix(gold, "#4a2c08", 0.44)
    gl = "#fff3c0"
    zari_warm = "#f6d472"
    pearl = "#faf0dc"
    gem1 = RED
    gem2 = spec.get("gem", "#2f8f6a")
    blouse_col = spec.get("blouse", "#e8a21e")
    blouse_sh = mix(blouse_col, "#261830", 0.38)
    hair_col = spec.get("hair") or "#221916"
    hair_hi = mix(hair_col, "#9e88a8", 0.34)
    n_arms = len(getattr(F, "arms", ()))

    # 1) Forehead bindi, maang tikka & Durga third-eye alignment
    _devi_bindi_and_tikka_svg(F, deity=deity, gold=gold, gem=gem1)

    if v == "front":
        neck_taper = (
            f'<path d="M494 872 Q492 912 462 928 M586 872 Q588 912 618 928" fill="none" stroke="#c88c52" stroke-width="3.6" opacity=".46" stroke-linecap="round"/>'
            f'<path d="M472 932 Q506 942 534 938 M608 932 Q574 942 546 938" fill="none" stroke="#c88c52" stroke-width="2.8" opacity=".42" stroke-linecap="round"/>'
            f'<path d="M476 929 Q506 937 530 935 M604 929 Q574 937 550 935" fill="none" stroke="#fff0cf" stroke-width="2.4" opacity=".52" stroke-linecap="round"/>'
        )
        F.add("neck", neck_taper)

        if n_arms >= 4:
            sock_multi = (
                f'<path d="M402 952 Q388 986 394 1030 M678 952 Q692 986 686 1030" fill="none" stroke="#4a2c38" stroke-width="5.2" opacity=".32" stroke-linecap="round"/>'
                f'<path d="M396 960 Q390 988 398 1022 M684 960 Q690 988 682 1022" fill="none" stroke="{gl}" stroke-width="2.4" opacity=".48" stroke-linecap="round"/>'
            )
            F.add("arms_back", sock_multi)

        neckline = (
            f'<path d="M462 938 Q502 990 540 996 Q578 990 618 938" fill="none" stroke="{blouse_sh}" stroke-width="7.2" opacity=".58" stroke-linecap="round"/>'
            f'<path d="M464 938 Q502 988 540 994 Q578 988 616 938" fill="none" stroke="{zari_warm}" stroke-width="4.4" opacity=".92" stroke-linecap="round"/>'
            f'<path d="M468 938 Q502 985 540 991 Q578 985 612 938" fill="none" stroke="{gl}" stroke-width="1.8" opacity=".84" stroke-linecap="round"/>'
            f'<circle cx="540" cy="995" r="3.4" fill="{gem1}" stroke="{INK}" stroke-width="1.4"/>'
        )
        F.add("upper", neckline)

        kamar = (
            f'<path d="M398 1254 Q540 1292 682 1254 L685 1278 Q540 1316 395 1278 Z" fill="{gold}" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
            f'<path d="M404 1262 Q540 1298 676 1262" fill="none" stroke="{gl}" stroke-width="3.2" opacity=".86" stroke-linecap="round"/>'
            f'<path d="M402 1274 Q540 1310 678 1274" fill="none" stroke="{gd_dk}" stroke-width="2.4" opacity=".68" stroke-linecap="round"/>'
            f'<ellipse cx="540" cy="1286" rx="18" ry="13" fill="{gold}" stroke="{INK}" stroke-width="3.4"/>'
            f'<circle cx="540" cy="1286" r="7.5" fill="{gem1}" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="538" cy="1283.5" r="2.2" fill="{gl}" stroke="none"/>'
            + "".join(
                f'<circle cx="{gx}" cy="{gy}" r="4.8" fill="{gc}" stroke="{INK}" stroke-width="1.8"/>'
                for gx, gy, gc in ((442, 1274, gem2), (488, 1283, gem1), (592, 1283, gem1), (638, 1274, gem2))
            )
            + f'<path d="M416 1282 Q454 1316 492 1296 Q516 1318 540 1300 Q564 1318 588 1296 Q626 1316 664 1282" fill="none" stroke="{gold}" stroke-width="3.2" stroke-linecap="round"/>'
            + "".join(
                f'<circle cx="{fx}" cy="{fy}" r="3.0" fill="{pearl}" stroke="{INK}" stroke-width="1.3"/>'
                for fx, fy in ((454, 1306), (516, 1312), (540, 1305), (564, 1312), (626, 1306))
            )
        )
        F.add("lower2", kamar)

        if not seated:
            legs_d = getattr(F, "legs", None) or {}
            max_th = max(abs(float(legs_d.get(s, {}).get("thigh", 0))) for s in ("L", "R")) if isinstance(legs_d, dict) else 0.0
            if max_th <= 14.0:
                temple = "".join(
                    f'<path d="M{tx - 11} 1812 L{tx} 1796 L{tx + 11} 1812 Z" fill="{zari_warm}" stroke="{gd_dk}" stroke-width="1.6" opacity=".88"/>'
                    for tx in range(392, 700, 26)
                )
                F.add("lower2", temple)

        necklaces = (
            f'<path d="M494 920 Q540 946 586 920 L589 934 Q540 960 491 934 Z" fill="{gold}" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>'
            f'<path d="M497 925 Q540 949 583 925" fill="none" stroke="{gl}" stroke-width="2.0" opacity=".84"/>'
            f'<circle cx="540" cy="942" r="5.0" fill="{gem1}" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="516" cy="936" r="3.6" fill="{gem2}" stroke="{INK}" stroke-width="1.5"/>'
            f'<circle cx="564" cy="936" r="3.6" fill="{gem2}" stroke="{INK}" stroke-width="1.5"/>'
            f'<path d="M484 934 Q540 996 596 934" fill="none" stroke="{gold}" stroke-width="4.2" stroke-linecap="round"/>'
            f'<path d="M486 936 Q540 998 594 936" fill="none" stroke="{pearl}" stroke-width="3.6" stroke-dasharray="2 9" stroke-linecap="round"/>'
            f'<path d="M482 942 Q498 1044 540 1072 Q582 1044 598 942" fill="none" stroke="{gd_dk}" stroke-width="5.2" opacity=".72" stroke-linecap="round"/>'
            f'<path d="M482 942 Q498 1044 540 1072 Q582 1044 598 942" fill="none" stroke="{gold}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<path d="M540 1064 Q552 1078 540 1094 Q528 1078 540 1064 Z" fill="{gold}" stroke="{INK}" stroke-width="2.6"/>'
            f'<circle cx="540" cy="1078" r="5.2" fill="{gem1}" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="540" cy="1096" r="2.8" fill="{pearl}" stroke="{INK}" stroke-width="1.3"/>'
        )
        F.add("front", necklaces)

        jhumkas = (
            _devi_jhumka_svg(418, 790, scale=0.92, gold=gold, gem=gem1, pearl=pearl)
            + _devi_jhumka_svg(662, 790, scale=0.92, gold=gold, gem=gem1, pearl=pearl)
        )
        F.add("ears", jhumkas)

        hair_sheen = (
            f'<path d="M446 668 Q484 624 532 624 M634 668 Q596 624 548 624" fill="none" stroke="{hair_hi}" stroke-width="4.2" opacity=".56" stroke-linecap="round"/>'
        )
        braid_flow = (
            f'<path d="M424 850 Q402 960 410 1076 Q424 1068 434 1040 M656 850 Q678 960 670 1076 Q656 1068 646 1040" fill="none" stroke="{hair_hi}" stroke-width="3.2" opacity=".46" stroke-linecap="round"/>'
            + "".join(
                f'<circle cx="{jx}" cy="{jy}" r="4.6" fill="{pearl}" stroke="{INK}" stroke-width="1.4"/>'
                for jx, jy in ((422, 728), (414, 742), (658, 728), (666, 742))
            )
        )
        F.add("hair", hair_sheen)
        F.add("backhair", braid_flow)

        for a in getattr(F, "arms", ()):
            if a.hand == "open" and not a.hold:
                S, E, W = a.joints(F.sw)
                ux_d, uy_d = (W[0] - E[0]), (W[1] - E[1])
                d_len = math.hypot(ux_d, uy_d) or 1.0
                px_m = W[0] + (ux_d / d_len) * 16.0
                py_m = W[1] + (uy_d / d_len) * 16.0
                lay = "arms_back" if a.back else "hands"
                F.add(lay,
                      f'<circle cx="{px_m:.1f}" cy="{py_m:.1f}" r="5.6" fill="#c83232" opacity=".68" stroke="none"/>'
                      f'<circle cx="{px_m:.1f}" cy="{py_m:.1f}" r="2.4" fill="{gl}" opacity=".84" stroke="none"/>')
        return

    if v == "three_quarter":
        neck_tq = (
            f'<path d="M494 872 Q490 912 462 930 M578 872 Q586 908 608 924" fill="none" stroke="#c88c52" stroke-width="3.4" opacity=".44" stroke-linecap="round"/>'
            f'<path d="M484 934 Q524 942 558 938 M572 936 Q594 936 610 928" fill="none" stroke="#c88c52" stroke-width="2.6" opacity=".40" stroke-linecap="round"/>'
            f'<path d="M488 930 Q524 937 554 934" fill="none" stroke="#fff0cf" stroke-width="2.2" opacity=".50" stroke-linecap="round"/>'
        )
        F.add("neck", F._mirror(neck_tq))

        if n_arms >= 4:
            sock_tq = (
                f'<path d="M438 952 Q426 988 432 1030 M632 954 Q644 986 638 1024" fill="none" stroke="#4a2c38" stroke-width="4.8" opacity=".32" stroke-linecap="round"/>'
                f'<path d="M432 960 Q428 986 436 1020" fill="none" stroke="{gl}" stroke-width="2.2" opacity=".46" stroke-linecap="round"/>'
            )
            F.add("arms_back", F._mirror(sock_tq))

        neck_bl_tq = (
            f'<path d="M488 936 Q532 996 568 998 Q596 992 612 938" fill="none" stroke="{blouse_sh}" stroke-width="7.0" opacity=".58" stroke-linecap="round"/>'
            f'<path d="M490 936 Q532 994 568 996 Q596 990 610 938" fill="none" stroke="{zari_warm}" stroke-width="4.4" opacity=".94" stroke-linecap="round"/>'
            f'<path d="M494 936 Q532 991 568 993 Q594 988 606 938" fill="none" stroke="{gl}" stroke-width="1.8" opacity=".86" stroke-linecap="round"/>'
            f'<path d="M500 946 Q534 994 568 996 Q594 990 606 948" fill="none" stroke="{pearl}" stroke-width="2.1" stroke-dasharray="2 7" opacity=".84" stroke-linecap="round"/>'
            f'<circle cx="566" cy="996" r="3.5" fill="{gem1}" stroke="{INK}" stroke-width="1.4"/>'
            f'<circle cx="565" cy="995" r="1.2" fill="{gl}" stroke="none"/>'
        )
        F.add("upper", F._mirror(neck_bl_tq))

        kamar_tq = (
            f'<path d="M432 1256 Q550 1292 646 1254 L648 1278 Q550 1314 428 1278 Z" fill="{gold}" stroke="{INK}" stroke-width="5.0" stroke-linejoin="round"/>'
            f'<path d="M438 1264 Q550 1298 640 1262" fill="none" stroke="{gl}" stroke-width="3.0" opacity=".85" stroke-linecap="round"/>'
            f'<ellipse cx="556" cy="1286" rx="16" ry="12" fill="{gold}" stroke="{INK}" stroke-width="3.2"/>'
            f'<circle cx="556" cy="1286" r="6.8" fill="{gem1}" stroke="{INK}" stroke-width="2.0"/>'
            f'<circle cx="554" cy="1283.5" r="2.0" fill="{gl}" stroke="none"/>'
            + "".join(
                f'<circle cx="{gx}" cy="{gy}" r="4.4" fill="{gc}" stroke="{INK}" stroke-width="1.7"/>'
                for gx, gy, gc in ((472, 1276, gem2), (514, 1284, gem1), (598, 1282, gem1), (628, 1272, gem2))
            )
            + f'<path d="M446 1282 Q486 1314 522 1296 Q544 1316 566 1300 Q592 1314 634 1280" fill="none" stroke="{gold}" stroke-width="3.0" stroke-linecap="round"/>'
            + "".join(
                f'<circle cx="{fx}" cy="{fy}" r="2.8" fill="{pearl}" stroke="{INK}" stroke-width="1.2"/>'
                for fx, fy in ((486, 1305), (544, 1310), (596, 1304))
            )
        )
        F.add("lower2", F._mirror(kamar_tq))

        if not seated:
            temple_tq = "".join(
                f'<path d="M{tx - 10} 1824 L{tx} 1808 L{tx + 10} 1824 Z" fill="{zari_warm}" stroke="{gd_dk}" stroke-width="1.5" opacity=".86"/>'
                for tx in range(424, 666, 26)
            )
            F.add("lower2", F._mirror(temple_tq))

        necklaces_tq = (
            f'<path d="M494 920 Q546 946 588 920 L590 934 Q546 958 492 934 Z" fill="{gold}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
            f'<path d="M498 925 Q546 948 584 925" fill="none" stroke="{gl}" stroke-width="1.9" opacity=".82"/>'
            f'<circle cx="552" cy="942" r="4.6" fill="{gem1}" stroke="{INK}" stroke-width="1.7"/>'
            f'<circle cx="526" cy="937" r="3.4" fill="{gem2}" stroke="{INK}" stroke-width="1.4"/>'
            f'<circle cx="574" cy="935" r="3.4" fill="{gem2}" stroke="{INK}" stroke-width="1.4"/>'
            f'<path d="M492 936 Q550 994 596 936" fill="none" stroke="{gold}" stroke-width="3.8" stroke-linecap="round"/>'
            f'<path d="M494 938 Q550 996 594 938" fill="none" stroke="{pearl}" stroke-width="3.2" stroke-dasharray="2 8" stroke-linecap="round"/>'
            f'<path d="M494 942 Q514 1040 558 1068 Q590 1042 598 944" fill="none" stroke="{gd_dk}" stroke-width="4.8" opacity=".70" stroke-linecap="round"/>'
            f'<path d="M494 942 Q514 1040 558 1068 Q590 1042 598 944" fill="none" stroke="{gold}" stroke-width="3.0" stroke-linecap="round"/>'
            f'<path d="M558 1060 Q569 1074 558 1089 Q547 1074 558 1060 Z" fill="{gold}" stroke="{INK}" stroke-width="2.4"/>'
            f'<circle cx="558" cy="1074" r="4.8" fill="{gem1}" stroke="{INK}" stroke-width="1.7"/>'
            f'<circle cx="558" cy="1091" r="2.6" fill="{pearl}" stroke="{INK}" stroke-width="1.2"/>'
        )
        # Strip duplicate built-in choker/sparse garland in 3/4 before placing clean 3-tier necklaces + lush garland
        if F.layers.get("front"):
            F.layers["front"] = [
                fr for fr in F.layers["front"]
                if 'M500 914 Q556 954' not in fr and 'stroke-width="18"' not in fr and 'stroke="#2f6e44"' not in fr
            ]
        F.add("front", F._mirror(necklaces_tq))
        _devi_floral_garland_view(F, spec)
        _strip_builtin_earrings_view(F)
        _ear_st = "chandbali" if deity in ("lakshmi", "parvati") else "jhumka"
        F.add("head_fx", F._mirror(_devi_jhumka_svg(429.5, 789.5, scale=0.92, gold=gold, gem=gem1, pearl=pearl, style=_ear_st)))
        _devi_lotus_eyes_view(F, deity=deity)
        if deity not in ("chandika", "durga"):
            _flush_karanda_mukuta_seating(F, gold=gold, gem1=gem1, gem2=gem2)
        _add_devi_nupura_anklets_view(F, spec, deity=deity)
        F.add("hair", F._mirror(f'<path d="M454 666 Q498 626 558 624" fill="none" stroke="{hair_hi}" stroke-width="4.0" opacity=".54" stroke-linecap="round"/>'))
        F.add("backhair", F._mirror(
            f'<path d="M430 852 Q408 966 420 1094 Q434 1084 442 1052" fill="none" stroke="{hair_hi}" stroke-width="3.2" opacity=".46" stroke-linecap="round"/>'
            f'<circle cx="426" cy="726" r="4.5" fill="{pearl}" stroke="{INK}" stroke-width="1.4"/>'
            f'<circle cx="418" cy="740" r="4.4" fill="{pearl}" stroke="{INK}" stroke-width="1.4"/>'
        ))
        return

    if v == "side":
        bm = F._body_metrics_side()
        hm = F._head_metrics_side()
        bx_sh, cx_f, wx_f = bm["bx_sh"], bm["chest_x"], bm["waist_x"]
        hx_b, hx_f = bm["bx_hip"], bm["hip_x"]
        nk_b, nk_f = bm["nk_b"], bm["nk_f"]
        sh_cx = (bx_sh + cx_f) * 0.5 - 6.0

        neck_s = (
            f'<path d="M{nk_b - 6:.1f} 866 Q{nk_b - 10:.1f} 912 {bx_sh + 6:.1f} 938" fill="none" stroke="#c88c52" stroke-width="3.4" opacity=".44" stroke-linecap="round"/>'
            f'<path d="M{nk_f - 4:.1f} 888 Q{nk_f + 10:.1f} 920 {cx_f - 36:.1f} 938" fill="none" stroke="#fff0cf" stroke-width="2.4" opacity=".50" stroke-linecap="round"/>'
        )
        F.add("neck", F._mirror(neck_s))

        if n_arms >= 4:
            sock_s = (
                f'<path d="M{sh_cx - 28:.1f} 956 Q{sh_cx - 34:.1f} 992 {sh_cx - 22:.1f} 1028" fill="none" stroke="#4a2c38" stroke-width="4.6" opacity=".32" stroke-linecap="round"/>'
            )
            F.add("arms_back", F._mirror(sock_s))

        neck_bl_s = (
            f'<path d="M{sh_cx + 6:.1f} 936 Q{cx_f - 24:.1f} 984 {cx_f - 4:.1f} 990" fill="none" stroke="{blouse_sh}" stroke-width="6.6" opacity=".56" stroke-linecap="round"/>'
            f'<path d="M{sh_cx + 8:.1f} 936 Q{cx_f - 24:.1f} 982 {cx_f - 4:.1f} 988" fill="none" stroke="{zari_warm}" stroke-width="4.2" opacity=".94" stroke-linecap="round"/>'
            f'<path d="M{sh_cx + 10:.1f} 936 Q{cx_f - 22:.1f} 980 {cx_f - 6:.1f} 986" fill="none" stroke="{gl}" stroke-width="1.7" opacity=".86" stroke-linecap="round"/>'
            f'<path d="M{sh_cx + 12:.1f} 944 Q{cx_f - 22:.1f} 982 {cx_f - 6:.1f} 988" fill="none" stroke="{pearl}" stroke-width="2.0" stroke-dasharray="2 6.5" opacity=".84" stroke-linecap="round"/>'
            f'<circle cx="{cx_f - 10:.1f}" cy="986" r="3.2" fill="{gem1}" stroke="{INK}" stroke-width="1.3"/>'
        )
        F.add("upper", F._mirror(neck_bl_s))

        xl_k, xr_k = bm["bx_lum"] - 2.0, wx_f + 8.0
        xm_k = (xl_k + xr_k) * 0.5
        kamar_s = (
            f'<path d="M{xl_k:.1f} 1254 Q{xm_k:.1f} 1274 {xr_k:.1f} 1254 L{xr_k + 2:.1f} 1277 Q{xm_k:.1f} 1296 {xl_k - 2:.1f} 1277 Z" fill="{gold}" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
            f'<path d="M{xl_k + 4:.1f} 1262 Q{xm_k:.1f} 1280 {xr_k - 4:.1f} 1262" fill="none" stroke="{gl}" stroke-width="2.8" opacity=".88" stroke-linecap="round"/>'
            f'<path d="M{xl_k + 4:.1f} 1273 Q{xm_k:.1f} 1290 {xr_k - 4:.1f} 1273" fill="none" stroke="{gd_dk}" stroke-width="2.0" opacity=".66" stroke-linecap="round"/>'
            # Sculpted lotus clasp at front waist hip + kundan gems with warm-ivory catchlights
            f'<ellipse cx="{xr_k - 14:.1f}" cy="1269" rx="11.5" ry="9.5" fill="{gold}" stroke="{INK}" stroke-width="2.8"/>'
            f'<circle cx="{xr_k - 14:.1f}" cy="1269" r="5.6" fill="{gem1}" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="{xr_k - 15.5:.1f}" cy="1267.2" r="1.7" fill="{gl}" stroke="none"/>'
            f'<circle cx="{xm_k:.1f}" cy="1273" r="4.8" fill="{gem2}" stroke="{INK}" stroke-width="1.7"/>'
            f'<circle cx="{xm_k - 1.3:.1f}" cy="1271.5" r="1.4" fill="{gl}" stroke="none"/>'
            f'<circle cx="{xl_k + 16:.1f}" cy="1268" r="4.3" fill="{gem1}" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="{xl_k + 14.8:.1f}" cy="1266.6" r="1.3" fill="{gl}" stroke="none"/>'
            # Double pearl-and-gold festoon swags hanging gracefully below waist
            f'<path d="M{xl_k + 6:.1f} 1280 Q{xm_k - 14:.1f} 1308 {xm_k + 4:.1f} 1290 Q{xr_k - 16:.1f} 1310 {xr_k - 2:.1f} 1280" fill="none" stroke="{gold}" stroke-width="3.0" stroke-linecap="round"/>'
            f'<circle cx="{xm_k - 14:.1f}" cy="1300" r="2.8" fill="{pearl}" stroke="{INK}" stroke-width="1.2"/>'
            f'<circle cx="{xm_k + 4:.1f}" cy="1294" r="2.4" fill="{pearl}" stroke="{INK}" stroke-width="1.1"/>'
            f'<circle cx="{xr_k - 15:.1f}" cy="1301" r="2.9" fill="{pearl}" stroke="{INK}" stroke-width="1.2"/>'
        )
        F.add("lower2", F._mirror(kamar_s))

        if not seated:
            n_tri = max(5, int((hx_f - hx_b) / 24))
            step_x = (hx_f - hx_b) / max(1, n_tri)
            temple_s = "".join(
                f'<path d="M{hx_b + 8 + i * step_x - 9:.1f} 1816 L{hx_b + 8 + i * step_x:.1f} 1801 L{hx_b + 8 + i * step_x + 9:.1f} 1816 Z" fill="{zari_warm}" stroke="{gd_dk}" stroke-width="1.5" opacity=".86"/>'
                for i in range(n_tri)
            )
            F.add("lower2", F._mirror(temple_s))

        necklaces_s = (
            f'<path d="M{nk_b + 10:.1f} 918 Q{(nk_b + nk_f) * 0.5 + 8:.1f} 938 {nk_f + 12:.1f} 922 L{nk_f + 14:.1f} 934 Q{(nk_b + nk_f) * 0.5 + 8:.1f} 950 {nk_b + 8:.1f} 932 Z" fill="{gold}" stroke="{INK}" stroke-width="3.0" stroke-linejoin="round"/>'
            f'<path d="M{nk_b + 12:.1f} 923 Q{(nk_b + nk_f) * 0.5 + 8:.1f} 941 {nk_f + 10:.1f} 926" fill="none" stroke="{gl}" stroke-width="1.8" opacity=".84"/>'
            f'<circle cx="{nk_f + 2:.1f}" cy="931" r="4.3" fill="{gem1}" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="{nk_f + 0.8:.1f}" cy="929.7" r="1.3" fill="{gl}" stroke="none"/>'
            f'<circle cx="{(nk_b + nk_f) * 0.5 + 4:.1f}" cy="935" r="3.5" fill="{gem2}" stroke="{INK}" stroke-width="1.4"/>'
            f'<circle cx="{(nk_b + nk_f) * 0.5 + 2.9:.1f}" cy="933.8" r="1.1" fill="{gl}" stroke="none"/>'
            f'<path d="M{nk_b + 16:.1f} 932 Q{cx_f - 40:.1f} 984 {cx_f - 10:.1f} 972" fill="none" stroke="{gold}" stroke-width="3.6" stroke-linecap="round"/>'
            f'<path d="M{nk_b + 18:.1f} 934 Q{cx_f - 40:.1f} 986 {cx_f - 10:.1f} 974" fill="none" stroke="{pearl}" stroke-width="3.0" stroke-dasharray="2 8" stroke-linecap="round"/>'
            f'<path d="M{nk_b + 20:.1f} 934 Q{cx_f - 28:.1f} 1020 {cx_f - 14:.1f} 1064" fill="none" stroke="{gd_dk}" stroke-width="4.4" opacity=".68" stroke-linecap="round"/>'
            f'<path d="M{nk_b + 20:.1f} 934 Q{cx_f - 28:.1f} 1020 {cx_f - 14:.1f} 1064" fill="none" stroke="{gold}" stroke-width="2.8" stroke-linecap="round"/>'
            f'<path d="M{cx_f - 14:.1f} 1056 Q{cx_f - 5:.1f} 1068 {cx_f - 14:.1f} 1081 Q{cx_f - 23:.1f} 1068 {cx_f - 14:.1f} 1056 Z" fill="{gold}" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="{cx_f - 14:.1f}" cy="1068" r="4.2" fill="{gem1}" stroke="{INK}" stroke-width="1.5"/>'
            f'<circle cx="{cx_f - 15.2:.1f}" cy="1066.6" r="1.3" fill="{gl}" stroke="none"/>'
            f'<circle cx="{cx_f - 14:.1f}" cy="1084" r="2.5" fill="{pearl}" stroke="{INK}" stroke-width="1.1"/>'
        )
        # Strip duplicate built-in thick chain, duplicate choker & sparse side garland before placing clean 3-tier necklaces + lush garland
        if F.layers.get("front"):
            F.layers["front"] = [
                fr for fr in F.layers["front"]
                if 'stroke-width="18"' not in fr and 'M492.0 916 Q540.0 942' not in fr and 'stroke="#2f6e44"' not in fr
            ]
        F.add("front", F._mirror(necklaces_s))
        _devi_floral_garland_view(F, spec)
        _strip_builtin_earrings_view(F)
        _ear_st_s = "chandbali" if deity in ("lakshmi", "parvati") else "jhumka"
        F.add("head_fx", F._mirror(_devi_jhumka_svg(hm["ear_x"] - 4.0, hm["ear_y"] + 27.5, scale=0.88, gold=gold, gem=gem1, pearl=pearl, style=_ear_st_s)))
        _devi_lotus_eyes_view(F, deity=deity)
        if deity not in ("chandika", "durga"):
            _flush_karanda_mukuta_seating(F, gold=gold, gem1=gem1, gem2=gem2)
        _add_devi_nupura_anklets_view(F, spec, deity=deity)
        F.add("hair", F._mirror(f'<path d="M{hm["occ_x"] + 24:.1f} 668 Q{hm["occ_x"] + 78:.1f} 620 {hm["fore_x"] - 44:.1f} 626" fill="none" stroke="{hair_hi}" stroke-width="3.8" opacity=".52" stroke-linecap="round"/>'))
        F.add("backhair", F._mirror(
            f'<path d="M{hm["occ_x"] + 16:.1f} 826 Q{hm["occ_x"] - 6:.1f} 960 {hm["occ_x"] + 14:.1f} 1126" fill="none" stroke="{hair_hi}" stroke-width="3.2" opacity=".46" stroke-linecap="round"/>'
            f'<circle cx="{hm["ear_x"] - 22:.1f}" cy="738" r="4.5" fill="{pearl}" stroke="{INK}" stroke-width="1.4"/>'
            f'<circle cx="{hm["ear_x"] - 28:.1f}" cy="752" r="4.4" fill="{pearl}" stroke="{INK}" stroke-width="1.4"/>'
            f'<circle cx="{hm["ear_x"] - 26:.1f}" cy="766" r="4.2" fill="{pearl}" stroke="{INK}" stroke-width="1.4"/>'
        ))


def _solve_devi_arm_root(F, arm, v, fd):
    """Return exact solved arm root (sx, sy, is_far) matching crayon_human.Figure across front/3/4/side."""
    sw = float(getattr(F, "sw", 126.0))
    is_anime = bool(getattr(F, "_is_anime", False))
    bt_droop = float(getattr(F, "_bt_droop", 0.0) or 0.0)
    if v == "side":
        bm = F._body_metrics_side()
        is_far = (arm.sd == fd) or bool(arm.back)
        u_ang = (arm.sd * arm.upper) * fd
        abs_u = abs(u_ang)
        clav_dy = -18.0 * min(1.0, (abs_u - 75.0) / 90.0) if abs_u > 75.0 else 0.0
        clav_sx = fd * max(-14.0, min(16.0, math.sin(math.radians(u_ang)) * 14.0))
        if getattr(F, "_bt_active", False) and not bm.get("is_kid", False):
            sh_cx = (bm["bx_sh"] + bm["chest_x"]) * 0.5 - 6.0
            sx = sh_cx + (fd * 14.0 if is_far else -fd * 14.0) + clav_sx
        else:
            sx = 540.0 + (fd * (14.0 + 14.0 * bm["db"]) if is_far else -fd * (14.0 + 12.0 * bm["db"])) + clav_sx
        sy = 982.0 + arm.dy + bt_droop + clav_dy
        return sx, sy, is_far
    if v == "three_quarter":
        is_far = (arm.sd == fd) or bool(arm.back)
        if is_anime:
            abs_u = abs(arm.upper)
            clav_dy = -16.0 * min(1.0, (abs_u - 75.0) / 90.0) if abs_u > 75.0 else 0.0
            protract_x = fd * max(-8.0, min(10.0, math.sin(math.radians(arm.upper)) * (8.0 if is_far else 5.0)))
            sx = (540.0 + fd * 0.68 * sw if is_far else 540.0 - fd * 0.56 * sw) + protract_x
            sy = float(getattr(F, "_pm", {}).get("shoulder_joint_y", 982.0)) + arm.dy + clav_dy + bt_droop
            return sx, sy, is_far
        sw_a = (sw * (0.72 if is_far else 0.94)) - 6.0
        S, _, _ = arm.joints(sw_a)
        return float(S[0]), float(S[1]) + bt_droop, is_far
    # front view
    is_far = bool(arm.back)
    if is_anime:
        abs_u = abs(arm.upper)
        clav_dy = -16.0 * min(1.0, (abs_u - 75.0) / 90.0) if abs_u > 75.0 else 0.0
        clav_dx = -arm.sd * 8.0 * min(1.0, (abs_u - 105.0) / 70.0) if abs_u > 105.0 else 0.0
        sx = 540.0 + arm.sd * (sw - 8.0) + clav_dx
        sy = float(getattr(F, "_pm", {}).get("shoulder_joint_y", 982.0)) + arm.dy + clav_dy + bt_droop
        return sx, sy, is_far
    sw_a = sw - 8.0 if sw != 148.0 else 140.0
    S, _, _ = arm.joints(sw_a)
    return float(S[0]), float(S[1]) + bt_droop, is_far


def _apply_devi_arms_back_darkening(F, blouse_col=None, darken_amt=0.16):
    """Apply 12-18% pure-vector value darkening to F.layers['arms_back'] without SVG filters."""
    back_chunks = F.layers.get("arms_back")
    if not back_chunks:
        return
    sk = getattr(F, "sk", None) or {}
    uid = getattr(F, "uid", "dv")
    sid = getattr(F, "sid", f"{uid}_skin")
    dark_gid = f"{uid}_skin_back_g4"
    if not any(dark_gid in d for d in getattr(F, "defs", [])):
        b_col = mix(sk.get("base", "#f2c98e"), "#1a1024", darken_amt)
        l_col = mix(sk.get("light", "#fff0cf"), "#1a1024", darken_amt)
        s_col = mix(sk.get("shade", "#d49a5a"), "#1a1024", darken_amt)
        F.defs.append(
            f'<linearGradient id="{dark_gid}" x1="0" y1="0" x2="1" y2="1">'
            f'<stop offset="0%" stop-color="{l_col}"/>'
            f'<stop offset="52%" stop-color="{b_col}"/>'
            f'<stop offset="100%" stop-color="{s_col}"/>'
            f'</linearGradient>'
        )
    old_ref = f"url(#{sid})"
    new_ref = f"url(#{dark_gid})"
    updated = [c.replace(old_ref, new_ref) for c in back_chunks]
    if blouse_col:
        dark_bl = mix(blouse_col, "#1a1024", darken_amt)
        updated = [c.replace(f'fill="{blouse_col}"', f'fill="{dark_bl}"') for c in updated]
    F.layers["arms_back"] = updated


def _render_devi_multiarm_scapular_sockets(F, blouse_col=None, zari_col="#f6d472"):
    """Render per-arm curved scapular deltoid/blouse socket cups centered on each arm's solved root (within <= 3 px)
    with 16% value darkening on arms_back arms (Durga/Kali 4/8/10-arm)."""
    arms = getattr(F, "arms", None) or []
    if len(arms) < 4:
        return
    v = _norm_view(getattr(F, "view", "front"))
    fd = 1 if int(getattr(F, "facing", 1) or 1) >= 0 else -1
    sk = getattr(F, "sk", None) or {}
    base_col = blouse_col or sk.get("base", "#f2c98e")
    shade_col = mix(base_col, "#241428", 0.34)
    back_fill = mix(base_col, "#1a1024", 0.16)
    back_shade = mix(base_col, "#1a1024", 0.44)
    rim_hi = "#fff3c0"

    _apply_devi_arms_back_darkening(F, blouse_col=blouse_col, darken_amt=0.16)

    fg_cups = []
    bg_cups = []
    for idx, arm in enumerate(arms):
        sx, sy, is_far = _solve_devi_arm_root(F, arm, v, fd)
        sd = -1 if arm.sd < 0 else 1
        rx, ry = (19.0, 22.0) if not is_far else (17.5, 20.5)
        cup_fill = back_fill if is_far else base_col
        cup_sh = back_shade if is_far else shade_col
        cup_d = (
            f"M{sx - sd * rx * 0.70:.1f} {sy - ry * 0.84:.1f} "
            f"Q{sx + sd * rx * 0.86:.1f} {sy - ry * 0.62:.1f} {sx + sd * rx * 0.94:.1f} {sy + ry * 0.12:.1f} "
            f"Q{sx + sd * rx * 0.62:.1f} {sy + ry * 0.90:.1f} {sx - sd * rx * 0.56:.1f} {sy + ry * 0.76:.1f} "
            f"Q{sx - sd * rx * 0.90:.1f} {sy:.1f} {sx - sd * rx * 0.70:.1f} {sy - ry * 0.84:.1f} Z"
        )
        crease_arc = (
            f"M{sx - sd * rx * 0.46:.1f} {sy + ry * 0.54:.1f} "
            f"Q{sx + sd * rx * 0.18:.1f} {sy + ry * 0.82:.1f} {sx + sd * rx * 0.66:.1f} {sy + ry * 0.34:.1f}"
        )
        zari_cuff = (
            f"M{sx + sd * rx * 0.52:.1f} {sy - ry * 0.58:.1f} "
            f"Q{sx + sd * rx * 0.88:.1f} {sy:.1f} {sx + sd * rx * 0.50:.1f} {sy + ry * 0.62:.1f}"
        )
        lay_tag = "arms_back" if is_far else "arms"
        dark_attr = ' data-back-darken="0.16"' if is_far else ""
        cup_svg = (
            f'<g data-arm-socket="true" data-arm-idx="{idx}" data-arm-layer="{lay_tag}" '
            f'data-root-x="{sx:.1f}" data-root-y="{sy:.1f}"{dark_attr}>'
            f'<path d="{cup_d}" fill="{cup_fill}" stroke="{INK}" stroke-width="3.0" stroke-linejoin="round"/>'
            f'<path d="{crease_arc}" fill="none" stroke="{cup_sh}" stroke-width="3.4" opacity="{0.58 if is_far else 0.44:.2f}" stroke-linecap="round"/>'
            + (
                f'<path d="{cup_d}" fill="#1a1024" opacity="0.15" stroke="none"/>'
                if is_far else
                f'<path d="{zari_cuff}" fill="none" stroke="{zari_col}" stroke-width="2.8" opacity="0.86" stroke-linecap="round"/>'
                f'<path d="{zari_cuff}" fill="none" stroke="{rim_hi}" stroke-width="1.2" opacity="0.78" stroke-linecap="round"/>'
            )
            + f'</g>'
        )
        if is_far:
            bg_cups.append(cup_svg)
        else:
            fg_cups.append(cup_svg)

    if bg_cups:
        F.add("arms_back", "".join(bg_cups))
    if fg_cups:
        F.add("upper" if blouse_col else "torso_fx", "".join(fg_cups))


def _render_devi_wind_pallu_and_crown_cel(F, spec, deity="chandika"):
    """Add 2-part S-curve wind-reactive trailing Devi pallu ribbon (cloth_sway / solve_cloth_chain)
    with 2-tone cel shading + gold zari hem border, plus metallic cel specular pass on Devi crown."""
    import myth_regalia as _mr
    v = _norm_view(getattr(F, "view", "front"))
    fc = 1 if int(getattr(F, "facing", 1) or 1) >= 0 else -1
    pallu_col = spec.get("pallu", "#c0392b")
    border_col = spec.get("border_col", "#d49b2a")
    pal = spec.get("pallu_side", "L")
    c_sw = float(getattr(F, "cloth_sway", 0.0) or 0.0)
    p_sw = float(getattr(F, "pallu_sway", 0.0) or 0.0)
    eff_sw = c_sw if abs(c_sw) > 1e-3 else p_sw
    sh_under = mix(pallu_col, "#241428", 0.44)

    # 1) Contoured shoulder-wrapping pallu underside cel shadow (opacity=0.32) in upper + wind-reactive trailing ribbon in back
    if v == "front":
        sx = 418.0 if pal != "R" else 662.0
        base_cx = -32.0 if pal != "R" else 32.0
        F.add("upper", f'<path d="M{sx - 18:.1f} 956 Q{sx:.1f} 982 {sx + 24:.1f} 964 L{sx + 18:.1f} 992 Q{sx - 4:.1f} 1004 {sx - 20:.1f} 982 Z" fill="{sh_under}" opacity="0.32" stroke="none"/>')
        trail = _mr.render_wind_drape_ribbon(
            (sx, 976.0), length=440.0, width_top=50.0, width_bot=64.0,
            sway=eff_sw, base_curve_x=base_cx, color=pallu_col, accent=border_col, zari_col=GOLD,
            facing=fc, stroke_w=5.2, opacity=0.95, tassels=True, material="silk_sari_pallu",
        )
        F.add("back", trail)
    elif v == "three_quarter":
        sx = 446.0 if pal != "R" else 618.0
        base_cx = -34.0 if pal != "R" else 28.0
        F.add("upper", F._mirror(f'<path d="M{sx - 14:.1f} 954 Q{sx + 4:.1f} 980 {sx + 24:.1f} 962 L{sx + 18:.1f} 988 Q{sx:.1f} 1000 {sx - 16:.1f} 978 Z" fill="{sh_under}" opacity="0.32" stroke="none"/>'))
        trail = _mr.render_wind_drape_ribbon(
            (sx, 976.0), length=445.0, width_top=48.0, width_bot=62.0,
            sway=(-eff_sw if fc < 0 else eff_sw), base_curve_x=base_cx,
            color=pallu_col, accent=border_col, zari_col=GOLD,
            facing=1, stroke_w=5.2, opacity=0.95, tassels=True, material="silk_sari_pallu",
        )
        F.add("back", F._mirror(trail))
    else:
        bm = F._body_metrics_side()
        sx = bm["bx_sh"] + 26.0
        F.add("upper", F._mirror(f'<path d="M{sx - 10:.1f} 954 Q{sx + 8:.1f} 978 {sx + 26:.1f} 964 L{sx + 20:.1f} 988 Q{sx + 4:.1f} 998 {sx - 12:.1f} 978 Z" fill="{sh_under}" opacity="0.32" stroke="none"/>'))
        trail = _mr.render_wind_drape_ribbon(
            (sx, 976.0), length=440.0, width_top=44.0, width_bot=58.0,
            sway=(-eff_sw if fc < 0 else eff_sw), base_curve_x=-36.0,
            color=pallu_col, accent=border_col, zari_col=GOLD,
            facing=1, stroke_w=5.0, opacity=0.95, tassels=True, material="silk_sari_pallu",
        )
        F.add("back", F._mirror(trail))

    # 2) Metallic cel specular pass on Devi crown (headwear layer)
    if F.layers.get("headwear"):
        cid = f"{F.uid}_dv_mcel_{next(_SATI_UID_SEQ)}"
        gold_c = spec.get("trim", GOLD)
        gold_sh = mix(gold_c, "#4a2808", 0.56)
        if v == "front":
            F.add("headwear", _mr.render_metallic_cel_pass(
                "M464 624 Q486 508 540 420 Q594 508 616 624 Q540 602 464 624 Z",
                cid, gold_hi="#fff4c4", gold_sh=gold_sh, bbox=(464.0, 420.0, 616.0, 624.0)
            ))
        elif v == "three_quarter":
            F.add("headwear", F._mirror(_mr.render_metallic_cel_pass(
                "M476 624 Q498 514 548 432 Q592 514 610 622 Q548 602 476 624 Z",
                cid, gold_hi="#fff4c4", gold_sh=gold_sh, bbox=(476.0, 432.0, 610.0, 624.0)
            )))
        else:
            hm = F._head_metrics_side()
            cx_h = (hm["occ_x"] + hm["fore_x"]) * 0.5
            ty = hm["top_y"]
            F.add("headwear", F._mirror(_mr.render_metallic_cel_pass(
                f"M{cx_h - 54:.1f} {ty + 30:.1f} Q{cx_h - 32:.1f} {ty - 64:.1f} {cx_h:.1f} {ty - 140:.1f} Q{cx_h + 32:.1f} {ty - 64:.1f} {cx_h + 54:.1f} {ty + 28:.1f} Z",
                cid, gold_hi="#fff4c4", gold_sh=gold_sh, bbox=(cx_h - 54.0, ty - 140.0, cx_h + 54.0, ty + 30.0)
            )))


def _enhance_kali_anatomy_and_regalia(F):
    """v44.0.0 Kali 2.5D anatomy & regalia studio pass across front, 3/4, and side views:
    refined clavicle/trapezius taper, warm crimson-gold rim-lighting on dark indigo skin,
    4-arm shoulder socket depth, ornate gold-crimson jhumka ear ornaments, golden kanthi choker
    harmonized above the mundamala, and sacred trinetra glow ring."""
    _render_devi_multiarm_scapular_sockets(F, blouse_col=None, zari_col="#f2c14e")
    v = getattr(F, "view", "front")
    gold = GOLD
    rim_k = "#f2a27c"
    rim_hi = "#ffd8a0"
    pearl = "#faf0dc"
    sk_sh = KALI_SK["shade"]
    sk_lt = KALI_SK["light"]

    if v == "front":
        F.add("neck",
              f'<path d="M494 872 Q492 912 462 930 M586 872 Q588 912 618 930" fill="none" stroke="{sk_sh}" stroke-width="3.8" opacity=".55" stroke-linecap="round"/>'
              f'<path d="M472 934 Q506 942 534 938 M608 934 Q574 942 546 938" fill="none" stroke="{sk_lt}" stroke-width="2.6" opacity=".55" stroke-linecap="round"/>')
        F.add("arms_back",
              f'<path d="M400 956 Q388 990 394 1030 M680 956 Q692 990 686 1030" fill="none" stroke="#121734" stroke-width="5.2" opacity=".46" stroke-linecap="round"/>'
              f'<path d="M396 962 Q390 990 398 1022 M684 962 Q690 990 682 1022" fill="none" stroke="{rim_k}" stroke-width="2.4" opacity=".48" stroke-linecap="round"/>')
        F.add("ears",
              _devi_jhumka_svg(418, 790, scale=0.88, gold=gold, gem=RED, pearl=pearl)
              + _devi_jhumka_svg(662, 790, scale=0.88, gold=gold, gem=RED, pearl=pearl))
        F.add("front",
              f'<path d="M494 918 Q540 942 586 918 L588 930 Q540 954 492 930 Z" fill="{gold}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
              f'<circle cx="540" cy="939" r="4.6" fill="{RED}" stroke="{INK}" stroke-width="1.6"/>')
        F.add("face",
              f'<path d="M528 692 Q540 656 552 692 Q540 726 528 692 Z" fill="none" stroke="{rim_hi}" stroke-width="2.4" opacity=".62"/>')
        return

    if v == "three_quarter":
        F.add("neck", F._mirror(
            f'<path d="M494 872 Q490 912 464 932" fill="none" stroke="{sk_sh}" stroke-width="3.6" opacity=".52" stroke-linecap="round"/>'
            f'<path d="M484 934 Q524 942 558 938" fill="none" stroke="{sk_lt}" stroke-width="2.4" opacity=".52" stroke-linecap="round"/>'
        ))
        F.add("arms_back", F._mirror(
            f'<path d="M438 954 Q426 990 432 1030 M632 954 Q644 986 638 1024" fill="none" stroke="#121734" stroke-width="4.8" opacity=".46" stroke-linecap="round"/>'
            f'<path d="M434 960 Q428 988 436 1020" fill="none" stroke="{rim_k}" stroke-width="2.4" opacity=".48" stroke-linecap="round"/>'
        ))
        _strip_builtin_earrings_view(F)
        F.add("head_fx", F._mirror(_devi_jhumka_svg(429.5, 789.5, scale=0.88, gold=gold, gem=RED, pearl=pearl)))
        _add_devi_nupura_anklets_view(F, dict(trim=gold), deity="kali")
        F.add("front", F._mirror(
            f'<path d="M496 918 Q546 942 588 918 L590 930 Q546 952 494 930 Z" fill="{gold}" stroke="{INK}" stroke-width="3.0" stroke-linejoin="round"/>'
            f'<circle cx="552" cy="939" r="4.2" fill="{RED}" stroke="{INK}" stroke-width="1.5"/>'
        ))
        F.add("face", F._mirror(
            f'<g transform="translate(566 692) scale(0.84 1) translate(-540 -692)">'
            f'<path d="M528 692 Q540 656 552 692 Q540 726 528 692 Z" fill="none" stroke="{rim_hi}" stroke-width="2.2" opacity=".60"/></g>'
        ))
        return

    if v == "side":
        bm = F._body_metrics_side()
        hm = F._head_metrics_side()
        nk_b, nk_f, bx_sh, cx_f = bm["nk_b"], bm["nk_f"], bm["bx_sh"], bm["chest_x"]
        sh_cx = (bx_sh + cx_f) * 0.5 - 6.0
        F.add("neck", F._mirror(
            f'<path d="M{nk_b - 6:.1f} 866 Q{nk_b - 10:.1f} 912 {bx_sh + 6:.1f} 938" fill="none" stroke="{sk_sh}" stroke-width="3.6" opacity=".52" stroke-linecap="round"/>'
            f'<path d="M{nk_f - 4:.1f} 888 Q{nk_f + 10:.1f} 920 {cx_f - 36:.1f} 938" fill="none" stroke="{rim_k}" stroke-width="2.4" opacity=".48" stroke-linecap="round"/>'
        ))
        F.add("arms_back", F._mirror(
            f'<path d="M{sh_cx - 28:.1f} 956 Q{sh_cx - 34:.1f} 992 {sh_cx - 22:.1f} 1028" fill="none" stroke="#121734" stroke-width="4.6" opacity=".44" stroke-linecap="round"/>'
        ))
        _strip_builtin_earrings_view(F)
        F.add("head_fx", F._mirror(
            _devi_jhumka_svg(hm["ear_x"] - 4.0, hm["ear_y"] + 27.5, scale=0.84, gold=gold, gem=RED, pearl=pearl)
        ))
        _add_devi_nupura_anklets_view(F, dict(trim=gold), deity="kali")
        F.add("front", F._mirror(
            f'<path d="M{nk_b + 10:.1f} 916 Q{(nk_b + nk_f) * 0.5 + 8:.1f} 936 {nk_f + 12:.1f} 920 L{nk_f + 14:.1f} 930 Q{(nk_b + nk_f) * 0.5 + 8:.1f} 946 {nk_b + 8:.1f} 928 Z" fill="{gold}" stroke="{INK}" stroke-width="2.8" stroke-linejoin="round"/>'
            f'<circle cx="{nk_f + 2:.1f}" cy="929" r="3.8" fill="{RED}" stroke="{INK}" stroke-width="1.4"/>'
        ))


def _enhance_devi_drape_and_anatomy(F, spec, deity="chandika"):
    """Add 2.5D sari pallu fold depth, warm-gold zari border luster, crisp blouse-to-armpit/shoulder
    socket alignment, and subtle warm halo/shoulder rim-light across front, 3/4, and side views.
    Uses zero extra SVG IDs so multi-figure scenes never suffer ID collisions."""
    v = getattr(F, "view", "front")
    seated = getattr(F, "pose", "stand") == "seat"
    pallu_col = spec.get("pallu", "#c0392b")
    blouse_col = spec.get("blouse", "#e8a21e")
    border_col = spec.get("border_col", "#d49b2a")
    sari_col = spec.get("sari", pallu_col)
    pal = spec.get("pallu_side", "L")

    zari_hi = "#fff3c0"
    zari_warm = "#f6d472"
    rim_warm = "#fff2c6"
    is_ivory_sari = str(pallu_col).lower() in ("#f4efe4", "#f7efe0", "#faf0dc", "#f5ecd8", "#faf2dc", "#f4ead2")
    pallu_sh = "#bfa882" if is_ivory_sari else mix(pallu_col, "#241634", 0.36)
    pallu_hi = "#fff9e8" if is_ivory_sari else mix(pallu_col, "#fff2d4", 0.28)
    blouse_sh = mix(blouse_col, "#261830", 0.34)
    blouse_hi = mix(blouse_col, "#fff3d0", 0.28)
    sari_sh = "#bfa882" if is_ivory_sari else mix(sari_col, "#241634", 0.30)
    n_arms_d = len(getattr(F, "arms", ()))

    if v == "front":
        # 1) Crisp blouse-to-armpit / shoulder socket contours + warm-gold zari sleeve cuff bands
        sockets = (
            # Soft under-armpit occlusion shadows & tailored armscye seam lines
            f'<path d="M408 962 Q420 1006 410 1054" fill="none" stroke="{blouse_sh}" stroke-width="5.2" opacity=".52" stroke-linecap="round"/>'
            f'<path d="M672 962 Q660 1006 670 1054" fill="none" stroke="{blouse_sh}" stroke-width="5.2" opacity=".52" stroke-linecap="round"/>'
            f'<path d="M412 1044 Q428 1058 446 1054 M668 1044 Q652 1058 634 1054" fill="none" stroke="{blouse_sh}" stroke-width="3.6" opacity=".44" stroke-linecap="round"/>'
            # Subtle warm blouse bust-contour highlight & lower bodice depth fold
            f'<path d="M454 1084 Q540 1108 626 1084" fill="none" stroke="{blouse_sh}" stroke-width="4.2" opacity=".34" stroke-linecap="round"/>'
            f'<path d="M474 942 Q540 996 606 942" fill="none" stroke="{blouse_hi}" stroke-width="3.2" opacity=".46" stroke-linecap="round"/>'
        )
        # 2) 2.5D sari pallu cast shadow onto blouse + internal silk drape creases + zari sheen
        if pal == "L":
            pallu_depth = (
                # Soft cast shadow below diagonal pallu sash on the blouse
                f'<path d="M402 958 L636 1268 L650 1262 L416 952 Z" fill="{blouse_sh}" opacity=".26" stroke="none"/>'
                # Internal 2.5D silk fold ridges & warm silk highlight running along the diagonal drape
                f'<path d="M428 946 Q518 1068 656 1244" fill="none" stroke="{pallu_sh}" stroke-width="4.4" opacity=".46" stroke-linecap="round"/>'
                f'<path d="M450 938 Q544 1060 674 1230" fill="none" stroke="{pallu_hi}" stroke-width="3.2" opacity=".52" stroke-linecap="round"/>'
                # Warm-gold zari luster shimmer along primary diagonal border
                f'<path d="M408 952 L638 1256" fill="none" stroke="{zari_warm}" stroke-width="4.2" opacity=".62" stroke-dasharray="18 10" stroke-linecap="round"/>'
                f'<path d="M411 950 L641 1254" fill="none" stroke="{zari_hi}" stroke-width="2.0" opacity=".78" stroke-linecap="round"/>'
                # Vertical left-side pallu fall silk crease & zari edge highlight
                f'<path d="M424 1030 Q416 1160 422 1326" fill="none" stroke="{pallu_sh}" stroke-width="3.6" opacity=".40" stroke-linecap="round"/>'
                f'<path d="M442 1038 Q436 1160 442 1324" fill="none" stroke="{pallu_hi}" stroke-width="2.6" opacity=".46" stroke-linecap="round"/>'
            )
        elif pal == "R":
            pallu_depth = (
                f'<path d="M678 958 L444 1268 L430 1262 L664 952 Z" fill="{blouse_sh}" opacity=".26" stroke="none"/>'
                f'<path d="M652 946 Q562 1068 424 1244" fill="none" stroke="{pallu_sh}" stroke-width="4.4" opacity=".46" stroke-linecap="round"/>'
                f'<path d="M630 938 Q536 1060 406 1230" fill="none" stroke="{pallu_hi}" stroke-width="3.2" opacity=".52" stroke-linecap="round"/>'
                f'<path d="M672 952 L442 1256" fill="none" stroke="{zari_hi}" stroke-width="2.2" opacity=".76" stroke-linecap="round"/>'
            )
        else:
            pallu_depth = (
                f'<path d="M430 948 Q520 1068 654 1242" fill="none" stroke="{pallu_sh}" stroke-width="4.0" opacity=".42" stroke-linecap="round"/>'
                f'<path d="M452 940 Q542 1058 672 1228" fill="none" stroke="{pallu_hi}" stroke-width="2.8" opacity=".48" stroke-linecap="round"/>'
            )
        # 3) Subtle warm halo / shoulder rim-light hugging upper shoulder caps & crown of blouse
        rim_light = (
            f'<path d="M412 942 Q442 924 472 928" fill="none" stroke="{rim_warm}" stroke-width="4.2" opacity=".58" stroke-linecap="round"/>'
            f'<path d="M608 928 Q638 924 668 942" fill="none" stroke="{rim_warm}" stroke-width="4.2" opacity=".58" stroke-linecap="round"/>'
            f'<path d="M398 966 Q400 946 418 938 M682 966 Q680 946 662 938" fill="none" stroke="{zari_warm}" stroke-width="3.0" opacity=".50" stroke-linecap="round"/>'
        )
        F.add("upper", sockets + pallu_depth + rim_light)

        # 4) Skirt 2.5D vertical silk pleat depth & warm-gold zari hem luster (when standing & not wide-flared)
        if not seated:
            legs_d = getattr(F, "legs", None) or {}
            max_th = max(abs(float(legs_d.get(s, {}).get("thigh", 0))) for s in ("L", "R")) if isinstance(legs_d, dict) else 0.0
            if max_th <= 14.0:
                skirt_depth = (
                    # Soft hip-to-hem silk drape shadow curves flanking the central fan pleats
                    f'<path d="M442 1296 Q430 1550 416 1802 M638 1296 Q650 1550 664 1802" fill="none" stroke="{sari_sh}" stroke-width="4.2" opacity=".32" stroke-linecap="round"/>'
                    f'<path d="M510 1304 L496 1802 M570 1304 L584 1802" fill="none" stroke="{pallu_hi}" stroke-width="2.4" opacity=".36" stroke-linecap="round"/>'
                    # Warm-gold zari hem shimmer & delicate woven glint dots
                    f'<path d="M376 1828 H704" fill="none" stroke="{zari_hi}" stroke-width="2.6" opacity=".68" stroke-dasharray="22 14" stroke-linecap="round"/>'
                    + "".join(
                        f'<circle cx="{394 + i * 36}" cy="1838" r="2.6" fill="{zari_hi}" opacity=".72" stroke="none"/>'
                        for i in range(9)
                    )
                )
                F.add("lower2", skirt_depth)
        _render_devi_wind_pallu_and_crown_cel(F, spec, deity=deity)
        _render_devi_multiarm_scapular_sockets(F, blouse_col=blouse_col, zari_col=zari_warm)
        _v80_upgrade_devi_regalia(F, spec, deity=deity)
        _devi_regalia_and_anatomy_v44(F, spec, deity=deity)
        return

    if v == "three_quarter":
        # 1) Crisp 3/4 blouse-to-armpit / shoulder socket alignment + tailored zari sleeve cuffs
        #    (for 4+/8-arm Devis, keep shoulder-cap zari trim snug to the armscye so it never floats across multi-arms)
        cuff_tq = (
            (
                f'<path d="M421 1015 Q444 1027 463 1012" fill="none" stroke="{blouse_sh}" stroke-width="7.4" opacity=".76" stroke-linecap="round"/>'
                f'<path d="M422 1015 Q444 1026 462 1012" fill="none" stroke="{zari_warm}" stroke-width="5.0" opacity=".94" stroke-linecap="round"/>'
                f'<path d="M426 1013 Q444 1022 458 1011" fill="none" stroke="{zari_hi}" stroke-width="2.0" opacity=".88" stroke-linecap="round"/>'
                f'<circle cx="434" cy="1019" r="2.2" fill="{RED}" stroke="none"/>'
                f'<circle cx="444" cy="1021" r="2.5" fill="{zari_hi}" stroke="{blouse_sh}" stroke-width="1.1"/>'
                f'<circle cx="453" cy="1017" r="2.2" fill="{RED}" stroke="none"/>'
                f'<path d="M617 1010 Q632 1019 645 1008" fill="none" stroke="{blouse_sh}" stroke-width="6.0" opacity=".68" stroke-linecap="round"/>'
                f'<path d="M618 1010 Q632 1018 644 1008" fill="none" stroke="{zari_warm}" stroke-width="4.0" opacity=".88" stroke-linecap="round"/>'
                f'<path d="M621 1009 Q632 1015 641 1007" fill="none" stroke="{zari_hi}" stroke-width="1.6" opacity=".82" stroke-linecap="round"/>'
            ) if n_arms_d <= 2 else (
                f'<path d="M438 960 Q450 986 446 1014" fill="none" stroke="{blouse_sh}" stroke-width="6.2" opacity=".66" stroke-linecap="round"/>'
                f'<path d="M439 960 Q451 986 447 1013" fill="none" stroke="{zari_warm}" stroke-width="4.0" opacity=".92" stroke-linecap="round"/>'
                f'<path d="M441 964 Q451 986 447 1010" fill="none" stroke="{zari_hi}" stroke-width="1.6" opacity=".84" stroke-linecap="round"/>'
                f'<path d="M630 962 Q620 986 624 1010" fill="none" stroke="{blouse_sh}" stroke-width="5.2" opacity=".58" stroke-linecap="round"/>'
                f'<path d="M629 962 Q619 986 623 1009" fill="none" stroke="{zari_warm}" stroke-width="3.4" opacity=".86" stroke-linecap="round"/>'
            )
        )
        sockets_tq = (
            f'<path d="M448 956 Q462 1002 454 1052" fill="none" stroke="{blouse_sh}" stroke-width="5.0" opacity=".52" stroke-linecap="round"/>'
            f'<path d="M626 958 Q616 1000 622 1044" fill="none" stroke="{blouse_sh}" stroke-width="4.4" opacity=".46" stroke-linecap="round"/>'
            f'<path d="M454 1044 Q470 1056 488 1050" fill="none" stroke="{blouse_sh}" stroke-width="3.4" opacity=".42" stroke-linecap="round"/>'
            f'{cuff_tq}'
        )
        # 2) 2.5D sari pallu cast shadow + curved bust-following silk fold creases + rich double zari border & brocade dots
        # (Aligned cleanly over myth_shakti._style_sari's 3/4 diagonal sash — zero duplicate sash!)
        zari_dk_tq = mix(border_col, "#261830", 0.28)
        def _c3_tq(p0, p1, p2, p3, t):
            u = 1.0 - t
            return (
                u * u * u * p0[0] + 3.0 * u * u * t * p1[0] + 3.0 * u * t * t * p2[0] + t * t * t * p3[0],
                u * u * u * p0[1] + 3.0 * u * u * t * p1[1] + 3.0 * u * t * t * p2[1] + t * t * t * p3[1],
            )
        if pal == "R":
            _r_beads = "".join(
                f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="2.3" fill="{zari_hi}" stroke="{zari_dk_tq}" stroke-width="0.9" opacity=".88"/>'
                for bx, by in (_c3_tq((588.0, 932.0), (538.0, 1034.0), (486.0, 1136.0), (430.0, 1244.0), t) for t in (0.16, 0.34, 0.52, 0.70, 0.86))
            )
            pallu_tq = (
                f'<path d="M582 930 C532 1032 480 1134 424 1242 L434 1246 C490 1138 542 1036 592 934 Z" fill="{blouse_sh}" opacity=".26" stroke="none"/>'
                f'<path d="M604 934 C554 1036 502 1138 446 1244" fill="none" stroke="{pallu_sh}" stroke-width="4.2" opacity=".48" stroke-linecap="round"/>'
                f'<path d="M620 940 C570 1042 518 1144 462 1248" fill="none" stroke="{pallu_hi}" stroke-width="2.8" opacity=".54" stroke-linecap="round"/>'
                f'<path d="M588 932 C538 1034 486 1136 430 1244" fill="none" stroke="{zari_dk_tq}" stroke-width="6.6" opacity=".80" stroke-linecap="round"/>'
                f'<path d="M588 932 C538 1034 486 1136 430 1244" fill="none" stroke="{zari_warm}" stroke-width="4.0" opacity=".92" stroke-linecap="round"/>'
                f'<path d="M588 932 C538 1034 486 1136 430 1244" fill="none" stroke="{zari_hi}" stroke-width="1.8" opacity=".86" stroke-dasharray="15 8" stroke-linecap="round"/>'
                f'{_r_beads}'
                f'<circle cx="604" cy="942" r="6.8" fill="{zari_warm}" stroke="{INK}" stroke-width="2.1"/>'
                f'<circle cx="604" cy="942" r="3.2" fill="{RED}" stroke="{INK}" stroke-width="1.2"/>'
                f'<circle cx="602.8" cy="940.6" r="1.1" fill="{zari_hi}" stroke="none"/>'
            )
        else:
            _l_beads = "".join(
                f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="2.4" fill="{zari_hi}" stroke="{zari_dk_tq}" stroke-width="0.95" opacity=".90"/>'
                for bx, by in (_c3_tq((449.0, 945.0), (505.0, 1047.0), (561.0, 1149.0), (619.0, 1259.0), t) for t in (0.15, 0.31, 0.47, 0.63, 0.79, 0.92))
            )
            pallu_tq = (
                f'<path d="M442 950 C498 1052 554 1154 612 1266 L622 1260 C564 1148 508 1046 452 944 Z" fill="{blouse_sh}" opacity=".28" stroke="none"/>'
                f'<path d="M466 939 C520 1037 574 1139 630 1247" fill="none" stroke="{pallu_sh}" stroke-width="4.4" opacity=".52" stroke-linecap="round"/>'
                f'<path d="M478 936 C530 1033 584 1134 638 1242" fill="none" stroke="{pallu_hi}" stroke-width="2.8" opacity=".58" stroke-linecap="round"/>'
                f'<path d="M489 933 C539 1029 593 1130 645 1236" fill="none" stroke="{pallu_sh}" stroke-width="3.6" opacity=".46" stroke-linecap="round"/>'
                # Double-edged woven golden zari border trim + brocade beadwork along diagonal pallu sash
                f'<path d="M449 945 C505 1047 561 1149 619 1259" fill="none" stroke="{zari_dk_tq}" stroke-width="7.0" opacity=".84" stroke-linecap="round"/>'
                f'<path d="M449 945 C505 1047 561 1149 619 1259" fill="none" stroke="{zari_warm}" stroke-width="4.4" opacity=".94" stroke-linecap="round"/>'
                f'<path d="M450 944 C506 1046 562 1148 620 1258" fill="none" stroke="{zari_hi}" stroke-width="1.9" opacity=".88" stroke-dasharray="16 8" stroke-linecap="round"/>'
                f'<path d="M500 929 C550 1025 604 1126 654 1230" fill="none" stroke="{zari_dk_tq}" stroke-width="5.2" opacity=".68" stroke-linecap="round"/>'
                f'<path d="M500 929 C550 1025 604 1126 654 1230" fill="none" stroke="{zari_warm}" stroke-width="3.4" opacity=".90" stroke-linecap="round"/>'
                f'<path d="M500 929 C550 1025 604 1126 654 1230" fill="none" stroke="{zari_hi}" stroke-width="1.6" opacity=".84" stroke-dasharray="14 8" stroke-linecap="round"/>'
                f'{_l_beads}'
                # Vertical hanging pallu fall 2.5D silk crease & zari hem border
                f'<path d="M474 1012 Q458 1146 474 1326" fill="none" stroke="{pallu_sh}" stroke-width="3.8" opacity=".48" stroke-linecap="round"/>'
                f'<path d="M484 1006 Q468 1144 484 1328" fill="none" stroke="{pallu_hi}" stroke-width="2.5" opacity=".52" stroke-linecap="round"/>'
                f'<path d="M442 1326 L496 1336" fill="none" stroke="{zari_dk_tq}" stroke-width="6.6" opacity=".78" stroke-linecap="round"/>'
                f'<path d="M442 1326 L496 1336" fill="none" stroke="{zari_warm}" stroke-width="4.4" opacity=".92" stroke-linecap="round"/>'
                f'<path d="M444 1325 L494 1335" fill="none" stroke="{zari_hi}" stroke-width="1.9" opacity=".88" stroke-linecap="round"/>'
                # Golden lotus pallu shoulder-pin brooch & woven zari pallu tassels
                f'<circle cx="472" cy="942" r="7.4" fill="{zari_warm}" stroke="{INK}" stroke-width="2.2"/>'
                f'<circle cx="472" cy="942" r="3.5" fill="{RED}" stroke="{INK}" stroke-width="1.2"/>'
                f'<circle cx="470.8" cy="940.6" r="1.2" fill="{zari_hi}" stroke="none"/>'
                f'<circle cx="472" cy="951.8" r="2.2" fill="#faf0dc" stroke="{INK}" stroke-width="1.0"/>'
                + "".join(
                    f'<path d="M{tx} {ty} l-1 11" stroke="{zari_warm}" stroke-width="2.2" stroke-linecap="round"/>'
                    f'<circle cx="{tx - 1}" cy="{ty + 12}" r="1.9" fill="#faf0dc" stroke="{INK}" stroke-width="0.9"/>'
                    for tx, ty in ((448, 1328), (462, 1331), (476, 1333), (490, 1336))
                )
            )
        # 3) Subtle warm halo / shoulder rim-light on 3/4 silhouette
        rim_tq = (
            f'<path d="M444 934 Q478 916 512 918" fill="none" stroke="{rim_warm}" stroke-width="4.0" opacity=".58" stroke-linecap="round"/>'
            f'<path d="M598 918 Q624 922 642 940" fill="none" stroke="{rim_warm}" stroke-width="3.4" opacity=".50" stroke-linecap="round"/>'
            f'<path d="M492 988 Q472 1130 490 1330" fill="none" stroke="{zari_hi}" stroke-width="1.8" opacity=".52" stroke-linecap="round"/>'
        )
        F.add("upper", F._mirror(sockets_tq + pallu_tq + rim_tq))

        # 4) 3/4 skirt silk pleat depth & warm-gold zari hem luster
        if not seated:
            skirt_tq = (
                f'<path d="M466 1290 Q456 1550 448 1806 M588 1290 Q602 1550 612 1806" fill="none" stroke="{sari_sh}" stroke-width="3.8" opacity=".30" stroke-linecap="round"/>'
                f'<path d="M524 1296 Q526 1550 528 1812" fill="none" stroke="{pallu_hi}" stroke-width="2.6" opacity=".34" stroke-linecap="round"/>'
                f'<path d="M412 1834 Q540 1854 668 1834" fill="none" stroke="{zari_hi}" stroke-width="2.4" opacity=".70" stroke-dasharray="20 12" stroke-linecap="round"/>'
            )
            F.add("lower2", F._mirror(skirt_tq))
        _render_devi_wind_pallu_and_crown_cel(F, spec, deity=deity)
        _render_devi_multiarm_scapular_sockets(F, blouse_col=blouse_col, zari_col=zari_warm)
        _v80_upgrade_devi_regalia(F, spec, deity=deity)
        _add_devi_arm_regalia_view(F, spec)
        _devi_regalia_and_anatomy_v44(F, spec, deity=deity)
        return

    if v == "side":
        bm = F._body_metrics_side()
        bx_sh = bm["bx_sh"]
        cx_f = bm["chest_x"]
        wx_f = bm["waist_x"]
        hx_b = bm["bx_hip"]
        hx_f = bm["hip_x"]
        sh_x1, sh_x2 = bx_sh + 34.0, bx_sh + 78.0
        ch_x1, ch_x2 = cx_f - 56.0, cx_f - 8.0
        ws_x1, ws_x2 = wx_f - 42.0, wx_f + 6.0

        # 1) Crisp profile blouse-to-armpit / shoulder socket contour + ornate warm-gold zari sleeve cuff & bodice hem trim
        sh_cx = (bx_sh + cx_f) * 0.5 - 6.0
        zari_dk = mix(border_col, "#261830", 0.28)
        px0 = bx_sh + 28.0
        sockets_s = (
            f'<path d="M{sh_cx - 26:.1f} 962 Q{sh_cx - 10:.1f} 1018 {sh_cx + 22:.1f} 1028" fill="none" stroke="{blouse_sh}" stroke-width="4.8" opacity=".50" stroke-linecap="round"/>'
            f'<path d="M{sh_cx + 16:.1f} 958 Q{sh_cx + 30:.1f} 996 {sh_cx + 20:.1f} 1030" fill="none" stroke="{blouse_sh}" stroke-width="4.0" opacity=".44" stroke-linecap="round"/>'
            # Ornate zari sleeve cuff band seated snugly on upper sleeve hem (clear of keyura armlet below)
            f'<path d="M{sh_cx - 24:.1f} 1005 Q{sh_cx + 2:.1f} 1018 {sh_cx + 25:.1f} 1003" fill="none" stroke="{zari_dk}" stroke-width="7.6" opacity=".88" stroke-linecap="round"/>'
            f'<path d="M{sh_cx - 23:.1f} 1004 Q{sh_cx + 2:.1f} 1017 {sh_cx + 24:.1f} 1002" fill="none" stroke="{zari_warm}" stroke-width="5.0" opacity=".94" stroke-linecap="round"/>'
            f'<path d="M{sh_cx - 19:.1f} 1002 Q{sh_cx + 2:.1f} 1013 {sh_cx + 20:.1f} 1001" fill="none" stroke="{zari_hi}" stroke-width="2.0" opacity=".88" stroke-linecap="round"/>'
            f'<circle cx="{sh_cx - 11:.1f}" cy="1008" r="2.5" fill="{RED}" stroke="none"/>'
            f'<circle cx="{sh_cx + 2:.1f}" cy="1011" r="2.7" fill="{zari_hi}" stroke="{zari_dk}" stroke-width="1.2"/>'
            f'<circle cx="{sh_cx + 14:.1f}" cy="1007" r="2.5" fill="{RED}" stroke="none"/>'
            # Subtle warm-gold blouse lower hem piping above the kamarbandh
            f'<path d="M{bm["bx_lum"] + 6:.1f} 1228 Q{(bm["bx_lum"] + wx_f) * 0.5:.1f} 1244 {wx_f + 2:.1f} 1230" fill="none" stroke="{zari_warm}" stroke-width="4.2" opacity=".84" stroke-linecap="round"/>'
            f'<path d="M{bm["bx_lum"] + 10:.1f} 1226 Q{(bm["bx_lum"] + wx_f) * 0.5:.1f} 1241 {wx_f - 2:.1f} 1228" fill="none" stroke="{zari_hi}" stroke-width="1.8" opacity=".80" stroke-linecap="round"/>'
        )
        # 2) 2.5D side pallu cast shadow + pleated S-contour silk folds + crisp double warm-gold zari border trim
        # (Aligned cleanly over myth_shakti._style_sari's side sash & back pallu — zero duplicate sash!)
        sh_m, ch_m, ws_m = (sh_x1 + sh_x2) * 0.5, (ch_x1 + ch_x2) * 0.5, (ws_x1 + ws_x2) * 0.5
        def _c3(p0, p1, p2, p3, t):
            u = 1.0 - t
            return (
                u * u * u * p0[0] + 3.0 * u * u * t * p1[0] + 3.0 * u * t * t * p2[0] + t * t * t * p3[0],
                u * u * u * p0[1] + 3.0 * u * u * t * p1[1] + 3.0 * u * t * t * p2[1] + t * t * t * p3[1],
            )
        _e1_p = ((sh_x1 + 1.0, 931.0), (ch_x1 + 13.0, 1028.0), (ch_x1 + 11.0, 1134.0), (ws_x1 + 1.0, 1245.0))
        zari_beads_s = "".join(
            f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="2.5" fill="{zari_hi}" stroke="{zari_dk}" stroke-width="1.0" opacity=".88"/>'
            for bx, by in (_c3(*_e1_p, t) for t in (0.14, 0.30, 0.46, 0.62, 0.78, 0.92))
        )
        pallu_s = (
            # Cast shadow beneath trailing edge of diagonal pallu sash
            f'<path d="M{sh_x1 - 5:.1f} 934 C{ch_x1 + 5:.1f} 1032 {ch_x1 + 3:.1f} 1138 {ws_x1 - 6:.1f} 1250 L{ws_x1 + 5:.1f} 1246 C{ch_x1 + 14:.1f} 1134 {ch_x1 + 16:.1f} 1028 {sh_x1 + 4:.1f} 930 Z" fill="{blouse_sh}" opacity=".30" stroke="none"/>'
            # Pleated S-contour silk fold ridges & deep valleys running from shoulder across bust to waist
            f'<path d="M{sh_m - 12:.1f} 934 C{ch_m - 2:.1f} 1030 {ch_m - 4:.1f} 1134 {ws_m - 12:.1f} 1244" fill="none" stroke="{pallu_sh}" stroke-width="4.2" opacity=".54" stroke-linecap="round"/>'
            f'<path d="M{sh_m - 5:.1f} 933 C{ch_m + 5:.1f} 1028 {ch_m + 3:.1f} 1132 {ws_m - 5:.1f} 1242" fill="none" stroke="{pallu_hi}" stroke-width="2.8" opacity=".58" stroke-linecap="round"/>'
            f'<path d="M{sh_m + 4:.1f} 931 C{ch_m + 14:.1f} 1026 {ch_m + 10:.1f} 1130 {ws_m + 4:.1f} 1240" fill="none" stroke="{pallu_sh}" stroke-width="3.6" opacity=".48" stroke-linecap="round"/>'
            f'<path d="M{sh_m + 11:.1f} 929 C{ch_m + 20:.1f} 1024 {ch_m + 16:.1f} 1128 {ws_m + 10:.1f} 1238" fill="none" stroke="{pallu_hi}" stroke-width="2.6" opacity=".54" stroke-linecap="round"/>'
            # Crisp double-edged warm-gold zari border trim along trailing & leading edges of diagonal pallu sash
            f'<path d="M{sh_x1 + 1:.1f} 931 C{ch_x1 + 13:.1f} 1028 {ch_x1 + 11:.1f} 1134 {ws_x1 + 1:.1f} 1245" fill="none" stroke="{zari_dk}" stroke-width="7.2" opacity=".82" stroke-linecap="round"/>'
            f'<path d="M{sh_x1 + 1:.1f} 931 C{ch_x1 + 13:.1f} 1028 {ch_x1 + 11:.1f} 1134 {ws_x1 + 1:.1f} 1245" fill="none" stroke="{zari_warm}" stroke-width="4.4" opacity=".92" stroke-linecap="round"/>'
            f'<path d="M{sh_x1 + 2:.1f} 931 C{ch_x1 + 14:.1f} 1028 {ch_x1 + 12:.1f} 1134 {ws_x1 + 2:.1f} 1244" fill="none" stroke="{zari_hi}" stroke-width="1.9" opacity=".88" stroke-dasharray="16 8" stroke-linecap="round"/>'
            f'<path d="M{sh_x2 - 1:.1f} 925 C{ch_x2 + 11:.1f} 1020 {ch_x2 + 3:.1f} 1126 {ws_x2 - 1:.1f} 1238" fill="none" stroke="{zari_warm}" stroke-width="3.8" opacity=".88" stroke-linecap="round"/>'
            f'<path d="M{sh_x2 - 1:.1f} 925 C{ch_x2 + 11:.1f} 1020 {ch_x2 + 3:.1f} 1126 {ws_x2 - 1:.1f} 1238" fill="none" stroke="{zari_hi}" stroke-width="1.7" opacity=".82" stroke-dasharray="14 8" stroke-linecap="round"/>'
            f'{zari_beads_s}'
            # Pleated vertical fold contours & warm-gold zari trim on the hanging back pallu drape
            f'<path d="M{px0 + 18:.1f} 948 C{px0 + 4:.1f} 1052 {px0 - 2:.1f} 1166 {px0 - 18:.1f} 1286" fill="none" stroke="{pallu_sh}" stroke-width="3.8" opacity=".48" stroke-linecap="round"/>'
            f'<path d="M{px0 + 26:.1f} 946 C{px0 + 12:.1f} 1050 {px0 + 6:.1f} 1164 {px0 - 10:.1f} 1288" fill="none" stroke="{pallu_hi}" stroke-width="2.5" opacity=".52" stroke-linecap="round"/>'
            f'<path d="M{px0 + 4:.1f} 954 C{px0 - 10:.1f} 1056 {px0 - 18:.1f} 1168 {px0 - 34:.1f} 1282" fill="none" stroke="{pallu_sh}" stroke-width="3.4" opacity=".42" stroke-linecap="round"/>'
            f'<path d="M{px0 - 50:.1f} 1278 L{px0 + 2:.1f} 1290" fill="none" stroke="{zari_warm}" stroke-width="4.4" opacity=".90" stroke-linecap="round"/>'
            f'<path d="M{px0 - 48:.1f} 1277 L{px0 + 0:.1f} 1289" fill="none" stroke="{zari_hi}" stroke-width="1.9" opacity=".86" stroke-linecap="round"/>'
            # Golden lotus pallu shoulder-pin brooch & woven zari back-pallu tassels
            f'<circle cx="{sh_m:.1f}" cy="935" r="6.8" fill="{zari_warm}" stroke="{INK}" stroke-width="2.1"/>'
            f'<circle cx="{sh_m:.1f}" cy="935" r="3.2" fill="{RED}" stroke="{INK}" stroke-width="1.2"/>'
            f'<circle cx="{sh_m - 1.1:.1f}" cy="933.7" r="1.1" fill="{zari_hi}" stroke="none"/>'
            f'<circle cx="{sh_m:.1f}" cy="944" r="2.0" fill="#faf0dc" stroke="{INK}" stroke-width="0.9"/>'
            + "".join(
                f'<path d="M{px0 - 44 + i * 14:.1f} {1280 + i * 3:.1f} l-2 10" stroke="{zari_warm}" stroke-width="2.1" stroke-linecap="round"/>'
                f'<circle cx="{px0 - 46 + i * 14:.1f}" cy="{1291 + i * 3:.1f}" r="1.7" fill="#faf0dc" stroke="{INK}" stroke-width="0.8"/>'
                for i in range(4)
            )
        )
        # 3) Subtle warm halo / shoulder rim-light along side shoulder crest & back pallu ridge
        rim_s = (
            f'<path d="M{bx_sh + 16:.1f} 934 Q{(bx_sh + cx_f) * 0.5:.1f} 916 {cx_f - 28:.1f} 926" fill="none" stroke="{rim_warm}" stroke-width="3.8" opacity=".58" stroke-linecap="round"/>'
            f'<path d="M{bx_sh + 12:.1f} 944 Q{bx_sh + 4:.1f} 1080 {bx_sh - 8:.1f} 1266" fill="none" stroke="{rim_warm}" stroke-width="2.6" opacity=".42" stroke-linecap="round"/>'
        )
        F.add("upper", F._mirror(sockets_s + pallu_s + rim_s))

        # 4) Side skirt 2.5D silk drape fold & warm-gold zari hem luster
        if not seated:
            mid_x = (hx_b + hx_f) * 0.5
            skirt_s = (
                f'<path d="M{hx_b + 38:.1f} 1296 Q{hx_b + 24:.1f} 1550 {hx_b + 12:.1f} 1796" fill="none" stroke="{sari_sh}" stroke-width="3.8" opacity=".32" stroke-linecap="round"/>'
                f'<path d="M{mid_x + 12:.1f} 1296 Q{mid_x + 18:.1f} 1550 {mid_x + 22:.1f} 1802" fill="none" stroke="{pallu_hi}" stroke-width="2.4" opacity=".36" stroke-linecap="round"/>'
                f'<path d="M{hx_b - 4:.1f} 1824 Q{mid_x:.1f} 1842 {hx_f + 12:.1f} 1824" fill="none" stroke="{zari_hi}" stroke-width="2.2" opacity=".72" stroke-dasharray="16 10" stroke-linecap="round"/>'
            )
            F.add("lower2", F._mirror(skirt_s))
        _render_devi_wind_pallu_and_crown_cel(F, spec, deity=deity)
        _render_devi_multiarm_scapular_sockets(F, blouse_col=blouse_col, zari_col=zari_warm)
        _v80_upgrade_devi_regalia(F, spec, deity=deity)
        _add_devi_arm_regalia_view(F, spec)
        _devi_regalia_and_anatomy_v44(F, spec, deity=deity)


# ---------------------------------------------------------------- v80.0.0 Authentic Indian Temple Saris & Shakti War Regalia Studio
def _v80_skirt_ok(F):
    if getattr(F, "pose", "stand") == "seat":
        return False
    if getattr(F, "view", "front") == "front":
        legs_d = getattr(F, "legs", None) or {}
        if isinstance(legs_d, dict):
            max_th = max(abs(float(legs_d.get(s, {}).get("thigh", 0))) for s in ("L", "R"))
            if max_th > 14.0:
                return False
    return True


def _v80_temple_border_hem(F, border_col, zari_col, zari_hi, zari_dk, accent_col, gem_col=RED, tall=False):
    """Draw woven gopuram temple-spire korvai zari hem border + golden-edged central fan pleats across front, 3/4, and side."""
    if not _v80_skirt_ok(F):
        return ""
    v = getattr(F, "view", "front")
    h_band = 68 if tall else 54
    spire_h = 26 if tall else 20

    if v == "front":
        y_bot = 1854
        y_top = y_bot - h_band
        band = (
            f'<path d="M369 {y_top} H711 L713 {y_bot} H367 Z" fill="{border_col}" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
            f'<path d="M372 {y_top + 10} H708" fill="none" stroke="{zari_col}" stroke-width="5.2" opacity=".92"/>'
            f'<path d="M372 {y_bot - 14} H708" fill="none" stroke="{zari_col}" stroke-width="5.6" opacity=".94"/>'
            f'<path d="M374 {y_top + 9} H706 M374 {y_bot - 15} H706" fill="none" stroke="{zari_hi}" stroke-width="1.8" opacity=".86"/>'
        )
        spires = []
        step = 26
        for x in range(376, 696, step):
            xm = x + step * 0.5
            spires.append(
                f'<path d="M{x} {y_top + 2} L{xm:.1f} {y_top - spire_h} L{x + step} {y_top + 2} Z" '
                f'fill="{zari_col}" stroke="{zari_dk}" stroke-width="2.0" stroke-linejoin="round"/>'
                f'<path d="M{x + 5} {y_top} L{xm:.1f} {y_top - spire_h + 7} L{x + step - 5} {y_top} Z" '
                f'fill="{zari_hi}" opacity=".52" stroke="none"/>'
                f'<circle cx="{xm:.1f}" cy="{y_top - spire_h - 4}" r="2.2" fill="{zari_hi}" stroke="{zari_dk}" stroke-width="0.9"/>'
            )
        ym = (y_top + y_bot) * 0.5 + 1
        lattice = []
        for x in range(384, 700, 28):
            lattice.append(
                f'<path d="M{x} {ym - 9:.1f} L{x + 8} {ym:.1f} L{x} {ym + 9:.1f} L{x - 8} {ym:.1f} Z" '
                f'fill="{accent_col}" stroke="{zari_dk}" stroke-width="1.5" opacity=".92"/>'
                f'<circle cx="{x}" cy="{ym:.1f}" r="2.2" fill="{gem_col if (x // 28) % 2 == 0 else zari_hi}" stroke="none"/>'
            )
        fan_zari = (
            f'<path d="M498 1298 L478 {y_top - 4} M582 1298 L602 {y_top - 4}" fill="none" stroke="{zari_dk}" stroke-width="6.2" opacity=".78" stroke-linecap="round"/>'
            f'<path d="M498 1298 L478 {y_top - 4} M582 1298 L602 {y_top - 4}" fill="none" stroke="{zari_col}" stroke-width="3.6" opacity=".94" stroke-linecap="round"/>'
            f'<path d="M499 1298 L479 {y_top - 4} M581 1298 L601 {y_top - 4}" fill="none" stroke="{zari_hi}" stroke-width="1.5" opacity=".82" stroke-dasharray="16 9" stroke-linecap="round"/>'
            f'<path d="M524 1306 L516 {y_top - 4} M540 1308 V{y_top - 4} M556 1306 L564 {y_top - 4}" fill="none" stroke="{zari_hi}" stroke-width="1.6" opacity=".46" stroke-linecap="round"/>'
        )
        return band + "".join(spires) + "".join(lattice) + fan_zari

    if v == "three_quarter":
        y_side = 1834
        y_mid = 1854
        y_t_side = y_side - h_band + 6
        y_t_mid = y_mid - h_band + 6
        band = (
            f'<path d="M402 {y_t_side} Q540 {y_t_mid} 676 {y_t_side} L678 {y_side} Q540 {y_mid} 400 {y_side} Z" '
            f'fill="{border_col}" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>'
            f'<path d="M405 {y_t_side + 10} Q540 {y_t_mid + 10} 673 {y_t_side + 10}" fill="none" stroke="{zari_col}" stroke-width="4.8" opacity=".92"/>'
            f'<path d="M404 {y_side - 12} Q540 {y_mid - 12} 674 {y_side - 12}" fill="none" stroke="{zari_col}" stroke-width="5.2" opacity=".94"/>'
            f'<path d="M407 {y_t_side + 9} Q540 {y_t_mid + 9} 671 {y_t_side + 9}" fill="none" stroke="{zari_hi}" stroke-width="1.7" opacity=".84"/>'
        )
        spires = []
        n_sp = 10
        for i in range(n_sp):
            t0 = (i + 0.08) / n_sp
            t1 = (i + 0.92) / n_sp
            tm = (t0 + t1) * 0.5
            x0, y0 = _q((404, y_t_side + 2), (540, y_t_mid + 2), (674, y_t_side + 2), t0)
            xm, ym = _q((404, y_t_side + 2), (540, y_t_mid + 2), (674, y_t_side + 2), tm)
            x1, y1 = _q((404, y_t_side + 2), (540, y_t_mid + 2), (674, y_t_side + 2), t1)
            spires.append(
                f'<path d="M{x0:.1f} {y0:.1f} L{xm:.1f} {ym - spire_h:.1f} L{x1:.1f} {y1:.1f} Z" '
                f'fill="{zari_col}" stroke="{zari_dk}" stroke-width="1.9" stroke-linejoin="round"/>'
                f'<circle cx="{xm:.1f}" cy="{ym - spire_h - 3.5:.1f}" r="2.0" fill="{zari_hi}" stroke="{zari_dk}" stroke-width="0.8"/>'
            )
        lattice = []
        for i in range(9):
            tm = (i + 0.5) / 9.0
            xm, ym = _q((406, (y_t_side + y_side) * 0.5), (540, (y_t_mid + y_mid) * 0.5), (672, (y_t_side + y_side) * 0.5), tm)
            lattice.append(
                f'<path d="M{xm:.1f} {ym - 8:.1f} L{xm + 7:.1f} {ym:.1f} L{xm:.1f} {ym + 8:.1f} L{xm - 7:.1f} {ym:.1f} Z" '
                f'fill="{accent_col}" stroke="{zari_dk}" stroke-width="1.4" opacity=".92"/>'
                f'<circle cx="{xm:.1f}" cy="{ym:.1f}" r="2.0" fill="{gem_col if i % 2 == 0 else zari_hi}" stroke="none"/>'
            )
        fan_zari = (
            f'<path d="M516 1294 L498 {y_t_mid - 6} M588 1294 L606 {y_t_mid - 6}" fill="none" stroke="{zari_dk}" stroke-width="5.6" opacity=".76" stroke-linecap="round"/>'
            f'<path d="M516 1294 L498 {y_t_mid - 6} M588 1294 L606 {y_t_mid - 6}" fill="none" stroke="{zari_col}" stroke-width="3.2" opacity=".92" stroke-linecap="round"/>'
            f'<path d="M552 1300 V{y_t_mid - 4}" fill="none" stroke="{zari_hi}" stroke-width="1.5" opacity=".46" stroke-linecap="round"/>'
        )
        return F._mirror(band + "".join(spires) + "".join(lattice) + fan_zari)

    if v == "side":
        bm = F._body_metrics_side()
        xl_w = (bm["bx_lum"] + bm["bx_hip"]) * 0.5 - 4.0
        xr0 = max(bm["hip_x"], bm["waist_x"]) + 3.0
        xl1 = xl_w - 36.0
        xr1 = xr0 + 34.0
        mx = (xl1 + xr1) * 0.5
        eL, eR, hemC = 1828.0, 1828.0, 1848.0
        y_tL, y_tR, y_tC = eL - h_band + 8, eR - h_band + 8, hemC - h_band + 8
        band = (
            f'<path d="M{xl1 + 3:.1f} {y_tL:.1f} Q{mx:.1f} {y_tC:.1f} {xr1 - 3:.1f} {y_tR:.1f} '
            f'L{xr1 - 1:.1f} {eR:.1f} Q{mx:.1f} {hemC:.1f} {xl1 + 1:.1f} {eL:.1f} Z" '
            f'fill="{border_col}" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>'
            f'<path d="M{xl1 + 5:.1f} {y_tL + 9:.1f} Q{mx:.1f} {y_tC + 9:.1f} {xr1 - 5:.1f} {y_tR + 9:.1f}" fill="none" stroke="{zari_col}" stroke-width="4.4" opacity=".92"/>'
            f'<path d="M{xl1 + 4:.1f} {eL - 10:.1f} Q{mx:.1f} {hemC - 10:.1f} {xr1 - 4:.1f} {eR - 10:.1f}" fill="none" stroke="{zari_col}" stroke-width="4.8" opacity=".94"/>'
            f'<path d="M{xl1 + 6:.1f} {y_tL + 8:.1f} Q{mx:.1f} {y_tC + 8:.1f} {xr1 - 6:.1f} {y_tR + 8:.1f}" fill="none" stroke="{zari_hi}" stroke-width="1.6" opacity=".84"/>'
        )
        spires = []
        n_sp = 6
        for i in range(n_sp):
            t0 = (i + 0.08) / n_sp
            t1 = (i + 0.92) / n_sp
            tm = (t0 + t1) * 0.5
            x0, y0 = _q((xl1 + 5, y_tL + 2), (mx, y_tC + 2), (xr1 - 5, y_tR + 2), t0)
            xm, ym = _q((xl1 + 5, y_tL + 2), (mx, y_tC + 2), (xr1 - 5, y_tR + 2), tm)
            x1, y1 = _q((xl1 + 5, y_tL + 2), (mx, y_tC + 2), (xr1 - 5, y_tR + 2), t1)
            spires.append(
                f'<path d="M{x0:.1f} {y0:.1f} L{xm:.1f} {ym - spire_h + 2:.1f} L{x1:.1f} {y1:.1f} Z" '
                f'fill="{zari_col}" stroke="{zari_dk}" stroke-width="1.8" stroke-linejoin="round"/>'
                f'<circle cx="{xm:.1f}" cy="{ym - spire_h - 1:.1f}" r="1.9" fill="{zari_hi}" stroke="{zari_dk}" stroke-width="0.8"/>'
            )
        lattice = []
        for i in range(5):
            tm = (i + 0.5) / 5.0
            xm, ym = _q((xl1 + 8, (y_tL + eL) * 0.5), (mx, (y_tC + hemC) * 0.5), (xr1 - 8, (y_tR + eR) * 0.5), tm)
            lattice.append(
                f'<path d="M{xm:.1f} {ym - 7:.1f} L{xm + 6:.1f} {ym:.1f} L{xm:.1f} {ym + 7:.1f} L{xm - 6:.1f} {ym:.1f} Z" '
                f'fill="{accent_col}" stroke="{zari_dk}" stroke-width="1.3" opacity=".92"/>'
                f'<circle cx="{xm:.1f}" cy="{ym:.1f}" r="1.8" fill="{gem_col if i % 2 == 0 else zari_hi}" stroke="none"/>'
            )
        px_c = (xl_w + xr0) * 0.5 + 8.0
        fan_zari = (
            f'<path d="M{px_c - 18:.1f} 1292 L{px_c - 26:.1f} {y_tC - 6:.1f} M{px_c + 24:.1f} 1292 L{px_c + 34:.1f} {y_tC - 6:.1f}" '
            f'fill="none" stroke="{zari_dk}" stroke-width="5.2" opacity=".76" stroke-linecap="round"/>'
            f'<path d="M{px_c - 18:.1f} 1292 L{px_c - 26:.1f} {y_tC - 6:.1f} M{px_c + 24:.1f} 1292 L{px_c + 34:.1f} {y_tC - 6:.1f}" '
            f'fill="none" stroke="{zari_col}" stroke-width="3.0" opacity=".92" stroke-linecap="round"/>'
        )
        return F._mirror(band + "".join(spires) + "".join(lattice) + fan_zari)
    return ""


def _v80_butta_motif(x, y, col, hi, dk, style="lotus", sc=1.0):
    """Single woven Banarasi/Kanchipuram silk butta motif (lotus-bud, floral diamond, or fine gold star)."""
    if style == "lotus":
        return (
            f'<g transform="translate({x:.1f} {y:.1f}) scale({sc:.2f})">'
            f'<path d="M0 -11 Q-5 -4 0 5 Q5 -4 0 -11 Z" fill="{col}" stroke="{dk}" stroke-width="1.1"/>'
            f'<path d="M-2 -2 Q-10 -6 -9 3 Q-4 7 0 5 Z" fill="{col}" stroke="{dk}" stroke-width="1.0"/>'
            f'<path d="M2 -2 Q10 -6 9 3 Q4 7 0 5 Z" fill="{col}" stroke="{dk}" stroke-width="1.0"/>'
            f'<circle cx="0" cy="-2" r="2.1" fill="{hi}" stroke="none"/>'
            f'<path d="M-4 7 Q0 9.5 4 7" fill="none" stroke="{dk}" stroke-width="1.2" stroke-linecap="round"/></g>'
        )
    if style == "star":
        return (
            f'<g transform="translate({x:.1f} {y:.1f}) scale({sc:.2f})">'
            f'<path d="M0 -8 L2.4 -2.4 L8 0 L2.4 2.4 L0 8 L-2.4 2.4 L-8 0 L-2.4 -2.4 Z" fill="{col}" stroke="{dk}" stroke-width="0.9"/>'
            f'<circle r="1.8" fill="{hi}" stroke="none"/></g>'
        )
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) scale({sc:.2f})">'
        f'<path d="M0 -10 L7.5 0 L0 10 L-7.5 0 Z" fill="{col}" stroke="{dk}" stroke-width="1.1"/>'
        f'<circle r="2.8" fill="{hi}" stroke="{dk}" stroke-width="0.7"/>'
        f'<circle cx="0" cy="-12.5" r="1.5" fill="{col}" stroke="none"/>'
        f'<circle cx="0" cy="12.5" r="1.5" fill="{col}" stroke="none"/></g>'
    )


def _v80_skirt_buttas(F, col, hi, dk, style="lotus"):
    """Scatter woven silk buttas cleanly inside the skirt panels across front, 3/4, and side."""
    if not _v80_skirt_ok(F):
        return ""
    v = getattr(F, "view", "front")
    out = []
    if v == "front":
        rows = (1358, 1456, 1556, 1656, 1732)
        for r_i, y in enumerate(rows):
            xs = (422, 468, 540, 612, 658) if r_i % 2 == 0 else (404, 452, 514, 566, 628, 676)
            for x in xs:
                out.append(_v80_butta_motif(x, y, col, hi, dk, style=style, sc=0.92))
        return "".join(out)
    if v == "three_quarter":
        rows = (1358, 1456, 1556, 1656, 1732)
        for r_i, y in enumerate(rows):
            xs = (446, 496, 552, 608, 646) if r_i % 2 == 0 else (432, 478, 530, 578, 628)
            for x in xs:
                out.append(_v80_butta_motif(x, y, col, hi, dk, style=style, sc=0.88))
        return F._mirror("".join(out))
    if v == "side":
        bm = F._body_metrics_side()
        xl_w = (bm["bx_lum"] + bm["bx_hip"]) * 0.5 - 4.0
        xr0 = max(bm["hip_x"], bm["waist_x"]) + 3.0
        xc = (xl_w + xr0) * 0.5
        rows = (1360, 1460, 1560, 1660, 1736)
        for r_i, y in enumerate(rows):
            xs = (xc - 46, xc + 4, xc + 50) if r_i % 2 == 0 else (xc - 24, xc + 28)
            for x in xs:
                out.append(_v80_butta_motif(x, y, col, hi, dk, style=style, sc=0.84))
        return F._mirror("".join(out))
    return ""


def _v80_upgrade_durga_war_regalia(F, spec):
    """v80.0.0 Durga: ornate golden Devi Shakti filigree breastplate/corselet over blouse,
    lotus-petal golden shoulder guards, rich zari temple-border hem & pleated fan, and
    flowing embroidered Banarasi pallu across front, 3/4, and side."""
    v = getattr(F, "view", "front")
    gold = "#e8b434"
    gold_l = "#f5d882"
    gold_hi = "#fff3c0"
    gold_dk = "#9c6614"
    crim = "#c0392b"
    crim_dk = "#7e1c1a"
    ruby = "#c8242e"
    pearl = "#faf2dc"

    hem_svg = _v80_temple_border_hem(F, "#d49b2a", gold_l, gold_hi, gold_dk, crim, gem_col=ruby, tall=True)
    buttas_svg = _v80_skirt_buttas(F, gold_l, gold_hi, gold_dk, style="banarasi")
    if hem_svg or buttas_svg:
        F.add("lower2", buttas_svg + hem_svg)

    if v == "front":
        def _sh_guard(sg):
            cx = 540 + sg * 118
            return (
                f'<g transform="translate({cx} 958) scale({sg} 1)">'
                f'<path d="M-38 -18 Q-12 -36 16 -24 Q34 -12 36 12 Q18 22 0 18 Q-24 14 -38 -18 Z" fill="{gold}" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
                f'<path d="M-28 -12 Q-6 -26 14 -16 Q26 -6 26 8 Q10 14 -6 10 Q-20 4 -28 -12 Z" fill="{gold_l}" stroke="{gold_dk}" stroke-width="2.0"/>'
                f'<path d="M-34 8 Q-16 26 2 18 Q18 28 32 14 Q20 34 0 28 Q-20 32 -34 8 Z" fill="{gold}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
                f'<path d="M-22 -16 Q-4 -24 14 -16" fill="none" stroke="{gold_hi}" stroke-width="3.0" opacity=".88" stroke-linecap="round"/>'
                f'<ellipse cx="2" cy="-2" rx="6.5" ry="9" fill="{ruby}" stroke="{INK}" stroke-width="2.2"/>'
                f'<circle cx="0" cy="-5" r="2.1" fill="{gold_hi}" stroke="none"/></g>'
            )
        corselet = (
            f'<path d="M448 1018 Q494 988 540 1022 Q586 988 632 1018 Q624 1044 592 1046 Q560 1048 540 1034 Q520 1048 488 1046 Q456 1044 448 1018 Z" '
            f'fill="{gold}" fill-opacity=".86" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
            f'<path d="M460 1020 Q496 998 536 1026 M620 1020 Q584 998 544 1026" fill="none" stroke="{gold_hi}" stroke-width="2.6" opacity=".88" stroke-linecap="round"/>'
            f'<path d="M540 1012 L558 1036 L552 1068 L540 1080 L528 1068 L522 1036 Z" fill="{gold}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
            f'<path d="M540 1020 L551 1038 L546 1062 L540 1070 L534 1062 L529 1038 Z" fill="{gold_l}" stroke="{gold_dk}" stroke-width="1.6"/>'
            f'<circle cx="540" cy="1044" r="7.5" fill="{ruby}" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="538" cy="1041.5" r="2.2" fill="{gold_hi}" stroke="none"/>'
            f'<path d="M454 1144 Q540 1174 626 1144 L622 1164 Q540 1192 458 1164 Z" fill="{gold}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
            f'<path d="M462 1152 Q540 1180 618 1152" fill="none" stroke="{gold_hi}" stroke-width="2.4" opacity=".86" stroke-linecap="round"/>'
            + "".join(
                f'<path d="M{x - 6} {1166 + int(16 * math.sin((i + 0.5) / 5 * math.pi))} L{x} {1180 + int(16 * math.sin((i + 0.5) / 5 * math.pi))} L{x + 6} {1166 + int(16 * math.sin((i + 0.5) / 5 * math.pi))} Z" '
                f'fill="{gold_l}" stroke="{gold_dk}" stroke-width="1.6"/>'
                for i, x in enumerate((476, 508, 540, 572, 604))
            )
        )
        pallu_tail = (
            f'<path d="M402 1244 L452 1244 Q456 1364 446 1468 Q418 1482 388 1466 Q392 1358 402 1244 Z" fill="{crim}" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/>'
            f'<path d="M412 1254 Q408 1356 404 1458 M434 1254 Q436 1356 432 1458" fill="none" stroke="{crim_dk}" stroke-width="3.0" opacity=".48"/>'
            f'<path d="M402 1248 Q394 1356 390 1464 M450 1248 Q452 1356 444 1464" fill="none" stroke="{gold}" stroke-width="5.2" stroke-linecap="round"/>'
            f'<path d="M402 1248 Q394 1356 390 1464 M450 1248 Q452 1356 444 1464" fill="none" stroke="{gold_hi}" stroke-width="1.7" opacity=".85"/>'
            f'<path d="M391 1410 H447 L445 1466 Q418 1478 389 1464 Z" fill="{gold}" stroke="{INK}" stroke-width="3.4"/>'
            f'<path d="M394 1422 H444 M393 1454 H443" stroke="{crim}" stroke-width="3.2"/>'
            f'<path d="M398 1438 L408 1428 L418 1438 L428 1428 L438 1438 L428 1448 L418 1438 L408 1448 Z" fill="{gold_hi}" stroke="{gold_dk}" stroke-width="1.4"/>'
            + _v80_butta_motif(422, 1308, gold_l, gold_hi, gold_dk, style="banarasi", sc=0.78)
            + _v80_butta_motif(420, 1368, gold_l, gold_hi, gold_dk, style="banarasi", sc=0.78)
            + "".join(
                f'<path d="M{396 + i * 11} 1468 v16" stroke="{gold}" stroke-width="2.4" stroke-linecap="round"/>'
                f'<circle cx="{396 + i * 11}" cy="1486" r="2.3" fill="{pearl}" stroke="{gold_dk}" stroke-width="1.0"/>'
                for i in range(5)
            )
        )
        sash_emb = "".join(
            _v80_butta_motif(436 + i * 44, 984 + i * 56, gold_l, gold_hi, gold_dk, style="banarasi", sc=0.76)
            for i in range(5)
        )
        F.add("lower2", pallu_tail)
        F.add("upper", corselet + _sh_guard(-1) + _sh_guard(1) + sash_emb)
        return

    if v == "three_quarter":
        sh_near = (
            f'<g transform="translate(458 954)">'
            f'<path d="M-32 -14 Q-8 -34 22 -22 Q36 -10 34 14 Q16 24 -4 18 Q-24 12 -32 -14 Z" fill="{gold}" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>'
            f'<path d="M-24 -8 Q-4 -24 16 -14 Q26 -4 24 10 Q8 16 -8 10 Z" fill="{gold_l}" stroke="{gold_dk}" stroke-width="1.8"/>'
            f'<path d="M-28 10 Q-10 28 8 20 Q24 28 32 14 Q18 34 0 28 Q-18 30 -28 10 Z" fill="{gold}" stroke="{INK}" stroke-width="3.0" stroke-linejoin="round"/>'
            f'<path d="M-18 -14 Q0 -22 16 -14" fill="none" stroke="{gold_hi}" stroke-width="2.6" opacity=".88" stroke-linecap="round"/>'
            f'<ellipse cx="4" cy="0" rx="6" ry="8.5" fill="{ruby}" stroke="{INK}" stroke-width="2.0"/>'
            f'<circle cx="2" cy="-3" r="1.9" fill="{gold_hi}" stroke="none"/></g>'
        )
        sh_far = (
            f'<g transform="translate(626 954)">'
            f'<path d="M-22 -16 Q0 -30 22 -14 Q28 4 16 18 Q0 22 -18 14 Z" fill="{gold}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
            f'<path d="M-14 -10 Q0 -20 14 -8 Q18 4 10 12 Q-2 14 -12 8 Z" fill="{gold_l}" stroke="{gold_dk}" stroke-width="1.6"/>'
            f'<ellipse cx="4" cy="0" rx="4.5" ry="6.5" fill="{ruby}" stroke="{INK}" stroke-width="1.8"/></g>'
        )
        corselet_tq = (
            f'<path d="M472 1016 Q514 990 556 1018 Q592 992 624 1014 Q618 1040 592 1042 Q568 1044 556 1032 Q536 1044 506 1042 Q478 1040 472 1016 Z" '
            f'fill="{gold}" fill-opacity=".86" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>'
            f'<path d="M482 1018 Q516 998 552 1022 M614 1016 Q586 998 560 1022" fill="none" stroke="{gold_hi}" stroke-width="2.4" opacity=".86" stroke-linecap="round"/>'
            f'<path d="M556 1010 L572 1034 L566 1064 L556 1076 L544 1064 L540 1034 Z" fill="{gold}" stroke="{INK}" stroke-width="3.0" stroke-linejoin="round"/>'
            f'<circle cx="556" cy="1042" r="7.0" fill="{ruby}" stroke="{INK}" stroke-width="2.0"/>'
            f'<circle cx="554.5" cy="1040" r="2.0" fill="{gold_hi}" stroke="none"/>'
            f'<path d="M474 1142 Q556 1170 624 1138 L620 1158 Q556 1188 478 1160 Z" fill="{gold}" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>'
            f'<path d="M482 1150 Q556 1176 616 1146" fill="none" stroke="{gold_hi}" stroke-width="2.2" opacity=".86" stroke-linecap="round"/>'
        )
        pallu_tail_tq = (
            f'<path d="M444 1266 L494 1274 Q498 1362 490 1446 Q464 1460 436 1442 Q440 1354 444 1266 Z" fill="{crim}" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
            f'<path d="M446 1270 Q442 1356 438 1440 M492 1276 Q494 1360 488 1444" fill="none" stroke="{gold}" stroke-width="4.8" stroke-linecap="round"/>'
            f'<path d="M439 1394 L491 1402 L489 1446 Q464 1456 437 1440 Z" fill="{gold}" stroke="{INK}" stroke-width="3.2"/>'
            f'<path d="M442 1406 L488 1414 M441 1434 L487 1440" stroke="{crim}" stroke-width="2.8"/>'
            + _v80_butta_motif(466, 1344, gold_l, gold_hi, gold_dk, style="banarasi", sc=0.74)
            + "".join(
                f'<path d="M{444 + i * 11} {1444 + i * 1.5:.1f} v15" stroke="{gold}" stroke-width="2.2" stroke-linecap="round"/>'
                f'<circle cx="{444 + i * 11}" cy="{1461 + i * 1.5:.1f}" r="2.1" fill="{pearl}" stroke="{gold_dk}" stroke-width="0.9"/>'
                for i in range(5)
            )
        )
        sash_emb_tq = "".join(
            _v80_butta_motif(476 + i * 38, 982 + i * 56, gold_l, gold_hi, gold_dk, style="banarasi", sc=0.72)
            for i in range(5)
        )
        F.add("lower2", F._mirror(pallu_tail_tq))
        F.add("upper", F._mirror(corselet_tq + sh_near + sh_far + sash_emb_tq))
        return

    if v == "side":
        bm = F._body_metrics_side()
        bx_sh, cx_f, wx_f = bm["bx_sh"], bm["chest_x"], bm["waist_x"]
        sh_cx = (bx_sh + cx_f) * 0.5 - 6.0
        px0 = bx_sh + 28.0
        sh_s = (
            f'<g transform="translate({sh_cx:.1f} 956)">'
            f'<path d="M-32 -14 Q0 -34 32 -14 Q36 8 24 20 Q0 26 -24 18 Q-36 6 -32 -14 Z" fill="{gold}" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>'
            f'<path d="M-24 -8 Q0 -24 24 -8 Q26 6 16 14 Q0 18 -16 12 Z" fill="{gold_l}" stroke="{gold_dk}" stroke-width="1.8"/>'
            f'<path d="M-26 12 Q-8 28 8 20 Q20 26 28 12 Q14 32 0 28 Q-16 30 -26 12 Z" fill="{gold}" stroke="{INK}" stroke-width="2.8"/>'
            f'<path d="M-18 -14 Q0 -22 18 -14" fill="none" stroke="{gold_hi}" stroke-width="2.5" opacity=".88" stroke-linecap="round"/>'
            f'<ellipse cx="2" cy="0" rx="5.5" ry="8" fill="{ruby}" stroke="{INK}" stroke-width="1.9"/>'
            f'<circle cx="0" cy="-3" r="1.8" fill="{gold_hi}" stroke="none"/></g>'
        )
        corselet_s = (
            f'<path d="M{bm["bx_mid"] + 16:.1f} 1014 Q{cx_f - 28:.1f} 992 {cx_f - 2:.1f} 1018 '
            f'Q{cx_f + 4:.1f} 1044 {cx_f - 10:.1f} 1054 Q{cx_f - 36:.1f} 1052 {bm["bx_mid"] + 14:.1f} 1040 Z" '
            f'fill="{gold}" fill-opacity=".86" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
            f'<path d="M{bm["bx_mid"] + 22:.1f} 1018 Q{cx_f - 26:.1f} 1002 {cx_f - 8:.1f} 1022" fill="none" stroke="{gold_hi}" stroke-width="2.2" opacity=".86" stroke-linecap="round"/>'
            f'<circle cx="{cx_f - 18:.1f}" cy="1034" r="6.2" fill="{ruby}" stroke="{INK}" stroke-width="1.9"/>'
            f'<circle cx="{cx_f - 19.5:.1f}" cy="1032" r="1.8" fill="{gold_hi}" stroke="none"/>'
            f'<path d="M{bm["bx_lum"] + 10:.1f} 1142 Q{(bm["bx_lum"] + wx_f) * 0.5:.1f} 1164 {wx_f + 2:.1f} 1144 '
            f'L{wx_f:.1f} 1162 Q{(bm["bx_lum"] + wx_f) * 0.5:.1f} 1180 {bm["bx_lum"] + 8:.1f} 1158 Z" '
            f'fill="{gold}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
            f'<path d="M{bm["bx_lum"] + 14:.1f} 1149 Q{(bm["bx_lum"] + wx_f) * 0.5:.1f} 1170 {wx_f - 2:.1f} 1151" fill="none" stroke="{gold_hi}" stroke-width="2.0" opacity=".84"/>'
        )
        pallu_tail_s = (
            f'<path d="M{px0 - 44:.1f} 1270 L{px0 + 4:.1f} 1282 Q{px0 - 4:.1f} 1348 {px0 - 14:.1f} 1408 '
            f'Q{px0 - 40:.1f} 1416 {px0 - 64:.1f} 1396 Q{px0 - 54:.1f} 1334 {px0 - 44:.1f} 1270 Z" '
            f'fill="{crim}" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>'
            f'<path d="M{px0 - 56:.1f} 1346 L{px0 - 8:.1f} 1358 L{px0 - 14:.1f} 1406 Q{px0 - 40:.1f} 1414 {px0 - 63:.1f} 1394 Z" '
            f'fill="{gold}" stroke="{INK}" stroke-width="3.0"/>'
            f'<path d="M{px0 - 54:.1f} 1360 L{px0 - 10:.1f} 1372 M{px0 - 58:.1f} 1384 L{px0 - 13:.1f} 1396" stroke="{crim}" stroke-width="2.6"/>'
            + "".join(
                f'<path d="M{px0 - 56 + i * 11:.1f} {1400 + i * 2.5:.1f} l-2 14" stroke="{gold}" stroke-width="2.2" stroke-linecap="round"/>'
                f'<circle cx="{px0 - 58 + i * 11:.1f}" cy="{1416 + i * 2.5:.1f}" r="2.0" fill="{pearl}" stroke="{gold_dk}" stroke-width="0.9"/>'
                for i in range(5)
            )
        )
        F.add("lower2", F._mirror(pallu_tail_s))
        F.add("upper", F._mirror(corselet_s + sh_s))


def _v80_upgrade_lakshmi_kanchipuram(F, spec):
    """v80.0.0 Lakshmi: lush Kanchipuram korvai lotus-pink & antique-gold temple-border silk sari,
    woven lotus-bud buttas, jeweled kamarbandh (Oddiyanam), and pleated pallu across front, 3/4, and side."""
    v = getattr(F, "view", "front")
    pink = spec.get("sari", "#c84b74")
    pink_dk = mix(pink, "#261228", 0.34)
    gold = "#d89e2a"
    gold_l = "#f2c85c"
    gold_hi = "#fff3c0"
    gold_dk = "#8f6012"
    emr = "#2f8f6a"
    ruby = "#b8293d"
    pearl = "#faf2dc"

    hem_svg = _v80_temple_border_hem(F, gold, gold_l, gold_hi, gold_dk, pink, gem_col=emr, tall=True)
    buttas_svg = _v80_skirt_buttas(F, gold_l, gold_hi, gold_dk, style="lotus")
    if hem_svg or buttas_svg:
        F.add("lower2", buttas_svg + hem_svg)

    if v == "front":
        kb = (
            f'<path d="M404 1236 Q540 1286 676 1236 L674 1278 Q540 1328 406 1278 Z" fill="{gold}" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
            f'<path d="M412 1246 Q540 1292 668 1246" fill="none" stroke="{gold_hi}" stroke-width="3.2" opacity=".88" stroke-linecap="round"/>'
            f'<path d="M414 1272 Q540 1318 666 1272" fill="none" stroke="{gold_dk}" stroke-width="2.4" opacity=".78"/>'
            f'<path d="M422 1280 Q478 1332 540 1304 Q602 1332 658 1280" fill="none" stroke="{gold}" stroke-width="4.0"/>'
            f'<path d="M446 1286 Q492 1344 540 1316 Q588 1344 634 1286" fill="none" stroke="{gold_l}" stroke-width="2.6" opacity=".88"/>'
            + "".join(
                f'<circle cx="{434 + i * 35}" cy="{1266 + int(22 * math.sin((i + 0.5) / 7 * math.pi))}" r="6.2" '
                f'fill="{ruby if i % 2 == 0 else emr}" stroke="{INK}" stroke-width="2.2"/>'
                f'<circle cx="{434 + i * 35}" cy="{1298 + int(24 * math.sin((i + 0.5) / 7 * math.pi))}" r="3.4" '
                f'fill="{pearl}" stroke="{gold_dk}" stroke-width="1.3"/>'
                for i in range(7)
            )
            + f'<path d="M540 1258 Q562 1266 560 1288 Q540 1304 520 1288 Q518 1266 540 1258 Z" fill="{gold_l}" stroke="{INK}" stroke-width="3.2"/>'
            + f'<circle cx="540" cy="1280" r="8.5" fill="{emr}" stroke="{INK}" stroke-width="2.2"/>'
            + f'<circle cx="538" cy="1278" r="2.5" fill="{gold_hi}" stroke="none"/>'
        )
        pallu_pl = (
            f'<path d="M420 946 L650 1244 M436 940 L664 1234 M452 936 L674 1222" fill="none" stroke="{pink_dk}" stroke-width="2.4" opacity=".52" stroke-linecap="round"/>'
            f'<path d="M428 943 L657 1239 M444 938 L669 1228" fill="none" stroke="{gold_hi}" stroke-width="1.5" opacity=".46" stroke-linecap="round"/>'
            + "".join(
                _v80_butta_motif(442 + i * 44, 982 + i * 56, gold_l, gold_hi, gold_dk, style="lotus", sc=0.78)
                for i in range(5)
            )
            + f'<path d="M404 1242 L454 1242 L448 1438 Q424 1450 398 1436 Z" fill="{pink}" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
            + f'<path d="M414 1248 L408 1432 M428 1248 L424 1434 M442 1248 L438 1432" fill="none" stroke="{pink_dk}" stroke-width="2.4" opacity=".50"/>'
            + f'<path d="M401 1384 H450 L448 1438 Q424 1448 399 1436 Z" fill="{gold}" stroke="{INK}" stroke-width="3.2"/>'
            + f'<path d="M403 1396 H448 M402 1424 H447" stroke="{pink_dk}" stroke-width="2.6"/>'
            + _v80_butta_motif(425, 1316, gold_l, gold_hi, gold_dk, style="lotus", sc=0.76)
            + "".join(
                f'<path d="M{404 + i * 10} 1440 v14" stroke="{gold}" stroke-width="2.2" stroke-linecap="round"/>'
                f'<circle cx="{404 + i * 10}" cy="1456" r="2.2" fill="{pearl}" stroke="{gold_dk}" stroke-width="0.9"/>'
                for i in range(5)
            )
        )
        cuffs = (
            f'<path d="M388 1030 Q410 1044 434 1032 M646 1032 Q670 1044 692 1030" fill="none" stroke="{pink_dk}" stroke-width="7.0" stroke-linecap="round"/>'
            f'<path d="M389 1030 Q410 1043 433 1032 M647 1032 Q670 1043 691 1030" fill="none" stroke="{gold_l}" stroke-width="4.2" stroke-linecap="round"/>'
            f'<path d="M393 1028 Q410 1039 429 1030 M651 1030 Q670 1039 687 1028" fill="none" stroke="{gold_hi}" stroke-width="1.6" opacity=".88" stroke-linecap="round"/>'
        )
        F.add("lower2", kb)
        F.add("upper", pallu_pl + cuffs)
        return

    if v == "three_quarter":
        kb_tq = (
            f'<path d="M412 1244 Q556 1288 658 1242 L658 1280 Q556 1326 414 1280 Z" fill="{gold}" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
            f'<path d="M420 1254 Q556 1296 650 1252" fill="none" stroke="{gold_hi}" stroke-width="3.0" opacity=".88"/>'
            f'<path d="M426 1284 Q492 1330 556 1304 Q608 1328 650 1280" fill="none" stroke="{gold}" stroke-width="3.8"/>'
            f'<path d="M556 1262 Q574 1270 572 1290 Q556 1304 540 1290 Q538 1270 556 1262 Z" fill="{gold_l}" stroke="{INK}" stroke-width="2.8"/>'
            f'<circle cx="556" cy="1282" r="7.5" fill="{emr}" stroke="{INK}" stroke-width="2.0"/>'
            f'<circle cx="554.5" cy="1280" r="2.2" fill="{gold_hi}" stroke="none"/>'
        )
        pallu_tq = (
            f'<path d="M458 942 C512 1042 566 1144 624 1252 M474 937 C526 1035 580 1137 636 1244 M490 932 C540 1028 594 1130 648 1236" '
            f'fill="none" stroke="{pink_dk}" stroke-width="2.4" opacity=".52" stroke-linecap="round"/>'
            + "".join(
                _v80_butta_motif(476 + i * 38, 984 + i * 55, gold_l, gold_hi, gold_dk, style="lotus", sc=0.72)
                for i in range(5)
            )
            + f'<path d="M446 1268 L494 1276 L488 1422 Q466 1434 440 1420 Z" fill="{pink}" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>'
            + f'<path d="M456 1274 L452 1416 M470 1276 L466 1418 M482 1278 L478 1416" fill="none" stroke="{pink_dk}" stroke-width="2.2" opacity=".48"/>'
            + f'<path d="M442 1372 L490 1380 L488 1422 Q466 1432 440 1418 Z" fill="{gold}" stroke="{INK}" stroke-width="3.0"/>'
            + f'<path d="M444 1384 L488 1392 M443 1410 L487 1416" stroke="{pink_dk}" stroke-width="2.4"/>'
            + "".join(
                f'<path d="M{446 + i * 10} {1422 + i * 1.5:.1f} v14" stroke="{gold}" stroke-width="2.0" stroke-linecap="round"/>'
                f'<circle cx="{446 + i * 10}" cy="{1438 + i * 1.5:.1f}" r="2.0" fill="{pearl}" stroke="{gold_dk}" stroke-width="0.9"/>'
                for i in range(5)
            )
        )
        F.add("lower2", F._mirror(kb_tq))
        F.add("upper", F._mirror(pallu_tq))
        return

    if v == "side":
        bm = F._body_metrics_side()
        xl_w = (bm["bx_lum"] + bm["bx_hip"]) * 0.5 - 4.0
        xr0 = max(bm["hip_x"], bm["waist_x"]) + 3.0
        xc = (xl_w + xr0) * 0.5
        px0 = bm["bx_sh"] + 28.0
        kb_s = (
            f'<path d="M{xl_w:.1f} 1236 Q{xc:.1f} 1260 {xr0 + 2:.1f} 1238 L{xr0 + 3:.1f} 1276 Q{xc:.1f} 1298 {xl_w - 4:.1f} 1274 Z" fill="{gold}" stroke="{INK}" stroke-width="4.6" stroke-linejoin="round"/>'
            f'<path d="M{xl_w + 4:.1f} 1246 Q{xc:.1f} 1268 {xr0 - 2:.1f} 1248" fill="none" stroke="{gold_hi}" stroke-width="2.8" opacity=".88"/>'
            f'<path d="M{xl_w + 6:.1f} 1276 Q{(xl_w + xc) * 0.5:.1f} 1316 {xc:.1f} 1288 Q{(xc + xr0) * 0.5:.1f} 1318 {xr0:.1f} 1278" fill="none" stroke="{gold}" stroke-width="3.6"/>'
            f'<circle cx="{xr0 - 12:.1f}" cy="1258" r="11" fill="{gold_l}" stroke="{INK}" stroke-width="2.8"/>'
            f'<circle cx="{xr0 - 12:.1f}" cy="1258" r="6" fill="{emr}" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="{xr0 - 13.5:.1f}" cy="1256" r="1.9" fill="{gold_hi}" stroke="none"/>'
        )
        pallu_s = (
            f'<path d="M{px0 - 44:.1f} 1270 L{px0 + 4:.1f} 1282 L{px0 - 10:.1f} 1390 Q{px0 - 36:.1f} 1398 {px0 - 60:.1f} 1380 Z" fill="{pink}" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>'
            f'<path d="M{px0 - 32:.1f} 1276 L{px0 - 44:.1f} 1378 M{px0 - 16:.1f} 1280 L{px0 - 26:.1f} 1384" fill="none" stroke="{pink_dk}" stroke-width="2.2" opacity=".48"/>'
            f'<path d="M{px0 - 54:.1f} 1338 L{px0 - 4:.1f} 1350 L{px0 - 10:.1f} 1390 Q{px0 - 36:.1f} 1398 {px0 - 60:.1f} 1380 Z" fill="{gold}" stroke="{INK}" stroke-width="2.8"/>'
            f'<path d="M{px0 - 52:.1f} 1350 L{px0 - 6:.1f} 1362" stroke="{pink_dk}" stroke-width="2.4"/>'
            + "".join(
                f'<path d="M{px0 - 52 + i * 11:.1f} {1384 + i * 2.4:.1f} l-2 13" stroke="{gold}" stroke-width="2.0" stroke-linecap="round"/>'
                f'<circle cx="{px0 - 54 + i * 11:.1f}" cy="{1399 + i * 2.4:.1f}" r="1.9" fill="{pearl}" stroke="{gold_dk}" stroke-width="0.8"/>'
                for i in range(5)
            )
        )
        F.add("lower2", F._mirror(kb_s))
        F.add("upper", F._mirror(pallu_s))


def _v80_upgrade_saraswati_ivory_silk(F, spec):
    """v80.0.0 Saraswati: serene warm-ivory (#faf2dc/#f4ead2, zero pure white #ffffff) &
    antique-gold temple-border silk sari, fine gold zari weave, and graceful pallu drape across all 3 views."""
    v = getattr(F, "view", "front")
    ivory_l = "#faf2dc"
    ivory_sh = "#d4c29e"
    gold = "#c9942a"
    gold_l = "#e6b94c"
    gold_hi = "#fff3c0"
    gold_dk = "#8a5e14"
    saph = "#4a76b0"

    hem_svg = _v80_temple_border_hem(F, gold, gold_l, gold_hi, gold_dk, ivory_l, gem_col=saph, tall=False)
    buttas_svg = _v80_skirt_buttas(F, gold_l, gold_hi, gold_dk, style="star")

    weave_svg = ""
    if _v80_skirt_ok(F):
        if v == "front":
            weave_svg = (
                f'<path d="M500 1296 Q540 1326 580 1296 L600 1796 Q540 1814 480 1796 Z" fill="{ivory_l}" opacity=".56" stroke="none"/>'
                + "".join(
                    f'<path d="M{x} 1304 L{x + (x - 540) * 0.12:.1f} 1794" fill="none" stroke="{gold_l}" stroke-width="1.4" opacity=".48" stroke-dasharray="14 10"/>'
                    for x in (418, 456, 514, 540, 566, 624, 662)
                )
            )
        elif v == "three_quarter":
            weave_svg = F._mirror(
                f'<path d="M518 1292 Q552 1320 586 1292 L604 1790 Q552 1810 500 1790 Z" fill="{ivory_l}" opacity=".54" stroke="none"/>'
                + "".join(
                    f'<path d="M{x} 1300 L{x + (x - 548) * 0.10:.1f} 1788" fill="none" stroke="{gold_l}" stroke-width="1.3" opacity=".46" stroke-dasharray="14 10"/>'
                    for x in (446, 488, 534, 556, 580, 622)
                )
            )
        elif v == "side":
            bm = F._body_metrics_side()
            xl_w = (bm["bx_lum"] + bm["bx_hip"]) * 0.5 - 4.0
            xr0 = max(bm["hip_x"], bm["waist_x"]) + 3.0
            xc = (xl_w + xr0) * 0.5
            weave_svg = F._mirror(
                f'<path d="M{xc - 14:.1f} 1290 L{xc + 24:.1f} 1290 L{xc + 34:.1f} 1786 L{xc - 24:.1f} 1786 Z" fill="{ivory_l}" opacity=".52" stroke="none"/>'
                + "".join(
                    f'<path d="M{xc + dx:.1f} 1300 L{xc + dx * 1.12:.1f} 1784" fill="none" stroke="{gold_l}" stroke-width="1.3" opacity=".46" stroke-dasharray="12 10"/>'
                    for dx in (-38, -12, 14, 38)
                )
            )
    if weave_svg or buttas_svg or hem_svg:
        F.add("lower2", weave_svg + buttas_svg + hem_svg)

    if v == "front":
        pallu_sw = (
            f'<path d="M418 948 L648 1246 M436 940 L664 1234" fill="none" stroke="{ivory_sh}" stroke-width="2.2" opacity=".52" stroke-linecap="round"/>'
            f'<path d="M408 952 L638 1256" fill="none" stroke="{gold}" stroke-width="6.2" opacity=".88" stroke-linecap="round"/>'
            f'<path d="M409 951 L639 1255" fill="none" stroke="{gold_hi}" stroke-width="1.9" opacity=".86" stroke-dasharray="12 8" stroke-linecap="round"/>'
            f'<circle cx="440" cy="948" r="7.5" fill="{gold_l}" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="440" cy="948" r="3.8" fill="{saph}" stroke="{INK}" stroke-width="1.3"/>'
            f'<circle cx="438.8" cy="946.5" r="1.2" fill="{gold_hi}" stroke="none"/>'
            + "".join(
                _v80_butta_motif(442 + i * 44, 984 + i * 55, gold_l, gold_hi, gold_dk, style="star", sc=0.76)
                for i in range(5)
            )
            + f'<path d="M404 1244 L452 1244 Q454 1344 446 1434 Q424 1446 400 1432 Q400 1338 404 1244 Z" fill="{ivory_l}" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>'
            + f'<path d="M416 1250 L412 1428 M430 1250 L428 1430 M442 1250 L438 1428" fill="none" stroke="{ivory_sh}" stroke-width="2.2" opacity=".52"/>'
            + f'<path d="M402 1384 H448 L446 1434 Q424 1444 400 1432 Z" fill="{gold_l}" stroke="{INK}" stroke-width="3.0"/>'
            + f'<path d="M404 1396 H446 M403 1422 H445" stroke="{gold_dk}" stroke-width="2.2"/>'
            + "".join(
                f'<path d="M{406 + i * 9.5:.1f} 1436 v13" stroke="{gold}" stroke-width="2.0" stroke-linecap="round"/>'
                f'<circle cx="{406 + i * 9.5:.1f}" cy="1451" r="2.0" fill="{ivory_l}" stroke="{gold_dk}" stroke-width="0.9"/>'
                for i in range(5)
            )
            + f'<path d="M390 1030 Q410 1044 432 1032 M648 1032 Q670 1044 690 1030" fill="none" stroke="{gold_dk}" stroke-width="6.5" stroke-linecap="round"/>'
            + f'<path d="M391 1030 Q410 1043 431 1032 M649 1032 Q670 1043 689 1030" fill="none" stroke="{gold_l}" stroke-width="3.8" stroke-linecap="round"/>'
            + f'<path d="M394 1028 Q410 1039 428 1030 M652 1030 Q670 1039 686 1028" fill="none" stroke="{gold_hi}" stroke-width="1.5" opacity=".88" stroke-linecap="round"/>'
        )
        F.add("upper", pallu_sw)
        return

    if v == "three_quarter":
        pallu_tq = (
            f'<circle cx="472" cy="942" r="7.4" fill="{gold_l}" stroke="{INK}" stroke-width="2.1"/>'
            f'<circle cx="472" cy="942" r="3.6" fill="{saph}" stroke="{INK}" stroke-width="1.2"/>'
            + "".join(
                _v80_butta_motif(476 + i * 38, 984 + i * 55, gold_l, gold_hi, gold_dk, style="star", sc=0.70)
                for i in range(5)
            )
            + f'<path d="M446 1268 L492 1276 L486 1416 Q464 1428 442 1414 Z" fill="{ivory_l}" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>'
            + f'<path d="M458 1274 L454 1410 M472 1276 L468 1412" fill="none" stroke="{ivory_sh}" stroke-width="2.2" opacity=".52"/>'
            + f'<path d="M444 1370 L488 1378 L486 1416 Q464 1426 442 1414 Z" fill="{gold_l}" stroke="{INK}" stroke-width="2.8"/>'
            + f'<path d="M446 1382 L486 1390 M445 1406 L485 1412" stroke="{gold_dk}" stroke-width="2.0"/>'
            + "".join(
                f'<path d="M{448 + i * 9.5:.1f} {1418 + i * 1.4:.1f} v13" stroke="{gold}" stroke-width="1.9" stroke-linecap="round"/>'
                f'<circle cx="{448 + i * 9.5:.1f}" cy="{1433 + i * 1.4:.1f}" r="1.9" fill="{ivory_l}" stroke="{gold_dk}" stroke-width="0.8"/>'
                for i in range(5)
            )
        )
        F.add("upper", F._mirror(pallu_tq))
        return

    if v == "side":
        bm = F._body_metrics_side()
        px0 = bm["bx_sh"] + 28.0
        sh_m = (bm["bx_sh"] + 34.0 + bm["bx_sh"] + 78.0) * 0.5
        pallu_s = (
            f'<circle cx="{sh_m:.1f}" cy="935" r="6.8" fill="{gold_l}" stroke="{INK}" stroke-width="2.0"/>'
            f'<circle cx="{sh_m:.1f}" cy="935" r="3.4" fill="{saph}" stroke="{INK}" stroke-width="1.2"/>'
            f'<path d="M{px0 - 44:.1f} 1270 L{px0 + 4:.1f} 1282 L{px0 - 10:.1f} 1384 Q{px0 - 34:.1f} 1392 {px0 - 58:.1f} 1374 Z" fill="{ivory_l}" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
            f'<path d="M{px0 - 30:.1f} 1276 L{px0 - 42:.1f} 1372 M{px0 - 14:.1f} 1280 L{px0 - 24:.1f} 1378" fill="none" stroke="{ivory_sh}" stroke-width="2.0" opacity=".52"/>'
            f'<path d="M{px0 - 52:.1f} 1336 L{px0 - 4:.1f} 1348 L{px0 - 10:.1f} 1384 Q{px0 - 34:.1f} 1392 {px0 - 58:.1f} 1374 Z" fill="{gold_l}" stroke="{INK}" stroke-width="2.6"/>'
            + "".join(
                f'<path d="M{px0 - 50 + i * 10.5:.1f} {1378 + i * 2.2:.1f} l-2 12" stroke="{gold}" stroke-width="1.9" stroke-linecap="round"/>'
                f'<circle cx="{px0 - 52 + i * 10.5:.1f}" cy="{1392 + i * 2.2:.1f}" r="1.8" fill="{ivory_l}" stroke="{gold_dk}" stroke-width="0.8"/>'
                for i in range(5)
            )
        )
        F.add("upper", F._mirror(pallu_s))


def _v80_upgrade_parvati_emerald_sari(F, spec):
    """v80.0.0 Parvati: emerald-gold ceremonial silk sari with richer zari weave,
    temple-border hem, ornate crimson-gold blouse cuffs, and ceremonial pallu across all 3 views."""
    v = getattr(F, "view", "front")
    emr = spec.get("sari", "#227a56")
    emr_dk = mix(emr, "#182422", 0.38)
    crim = spec.get("blouse", "#b82c2c")
    gold = "#e8b838"
    gold_l = "#f5d882"
    gold_hi = "#fff3c0"
    gold_dk = "#8f6012"
    pearl = "#faf2dc"

    hem_svg = _v80_temple_border_hem(F, crim, gold, gold_hi, gold_dk, gold_l, gem_col=emr, tall=True)
    buttas_svg = _v80_skirt_buttas(F, gold_l, gold_hi, gold_dk, style="banarasi")
    if hem_svg or buttas_svg:
        F.add("lower2", buttas_svg + hem_svg)

    if v == "front":
        cuffs_bl = (
            f'<path d="M388 1028 Q410 1044 434 1030 M646 1030 Q670 1044 692 1028" fill="none" stroke="{INK}" stroke-width="11.5" stroke-linecap="round"/>'
            f'<path d="M388 1028 Q410 1044 434 1030 M646 1030 Q670 1044 692 1028" fill="none" stroke="{gold}" stroke-width="8.0" stroke-linecap="round"/>'
            f'<path d="M391 1026 Q410 1040 431 1028 M649 1028 Q670 1040 689 1026" fill="none" stroke="{gold_hi}" stroke-width="2.2" opacity=".88" stroke-linecap="round"/>'
            f'<circle cx="410" cy="1036" r="3.4" fill="{emr}" stroke="{INK}" stroke-width="1.3"/>'
            f'<circle cx="399" cy="1032" r="2.2" fill="{pearl}" stroke="none"/>'
            f'<circle cx="421" cy="1033" r="2.2" fill="{pearl}" stroke="none"/>'
            f'<circle cx="670" cy="1036" r="3.4" fill="{emr}" stroke="{INK}" stroke-width="1.3"/>'
            f'<circle cx="659" cy="1033" r="2.2" fill="{pearl}" stroke="none"/>'
            f'<circle cx="681" cy="1032" r="2.2" fill="{pearl}" stroke="none"/>'
            f'<path d="M454 1152 Q540 1178 626 1152" fill="none" stroke="{gold_dk}" stroke-width="6.0" stroke-linecap="round"/>'
            f'<path d="M456 1152 Q540 1177 624 1152" fill="none" stroke="{gold_l}" stroke-width="3.6" stroke-linecap="round"/>'
            f'<path d="M460 1150 Q540 1174 620 1150" fill="none" stroke="{gold_hi}" stroke-width="1.5" opacity=".82" stroke-dasharray="14 8"/>'
        )
        pallu_pv = (
            "".join(
                _v80_butta_motif(442 + i * 44, 984 + i * 55, gold_l, gold_hi, gold_dk, style="banarasi", sc=0.76)
                for i in range(5)
            )
            + f'<path d="M404 1244 L452 1244 L446 1434 Q424 1446 400 1432 Z" fill="{emr}" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
            + f'<path d="M416 1250 L412 1428 M432 1250 L430 1428" fill="none" stroke="{emr_dk}" stroke-width="2.4" opacity=".48"/>'
            + f'<path d="M402 1384 H448 L446 1434 Q424 1444 400 1432 Z" fill="{gold}" stroke="{INK}" stroke-width="3.2"/>'
            + f'<path d="M404 1396 H446 M403 1422 H445" stroke="{crim}" stroke-width="2.8"/>'
            + _v80_butta_motif(425, 1316, gold_l, gold_hi, gold_dk, style="banarasi", sc=0.74)
            + "".join(
                f'<path d="M{406 + i * 9.5:.1f} 1436 v13" stroke="{gold}" stroke-width="2.1" stroke-linecap="round"/>'
                f'<circle cx="{406 + i * 9.5:.1f}" cy="1451" r="2.1" fill="{pearl}" stroke="{gold_dk}" stroke-width="0.9"/>'
                for i in range(5)
            )
        )
        F.add("upper", cuffs_bl + pallu_pv)
        return

    if v == "three_quarter":
        cuffs_tq = (
            f'<path d="M419 1015 Q444 1029 465 1012" fill="none" stroke="{INK}" stroke-width="10.5" stroke-linecap="round"/>'
            f'<path d="M420 1015 Q444 1028 464 1012" fill="none" stroke="{gold}" stroke-width="7.2" stroke-linecap="round"/>'
            f'<path d="M424 1013 Q444 1024 460 1011" fill="none" stroke="{gold_hi}" stroke-width="2.0" opacity=".88" stroke-linecap="round"/>'
            f'<circle cx="444" cy="1021" r="3.2" fill="{emr}" stroke="{INK}" stroke-width="1.2"/>'
            f'<path d="M615 1010 Q632 1020 647 1008" fill="none" stroke="{INK}" stroke-width="8.5" stroke-linecap="round"/>'
            f'<path d="M616 1010 Q632 1019 646 1008" fill="none" stroke="{gold}" stroke-width="5.6" stroke-linecap="round"/>'
            f'<path d="M474 1152 Q556 1176 622 1148" fill="none" stroke="{gold_l}" stroke-width="3.6" opacity=".88" stroke-linecap="round"/>'
        )
        pallu_tq = (
            "".join(
                _v80_butta_motif(476 + i * 38, 984 + i * 55, gold_l, gold_hi, gold_dk, style="banarasi", sc=0.72)
                for i in range(5)
            )
            + f'<path d="M446 1268 L492 1276 L486 1418 Q464 1430 442 1416 Z" fill="{emr}" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>'
            + f'<path d="M444 1370 L488 1378 L486 1418 Q464 1428 442 1416 Z" fill="{gold}" stroke="{INK}" stroke-width="3.0"/>'
            + f'<path d="M446 1382 L486 1390 M445 1406 L485 1412" stroke="{crim}" stroke-width="2.6"/>'
            + "".join(
                f'<path d="M{448 + i * 9.5:.1f} {1420 + i * 1.4:.1f} v13" stroke="{gold}" stroke-width="2.0" stroke-linecap="round"/>'
                f'<circle cx="{448 + i * 9.5:.1f}" cy="{1435 + i * 1.4:.1f}" r="2.0" fill="{pearl}" stroke="{gold_dk}" stroke-width="0.9"/>'
                for i in range(5)
            )
        )
        F.add("upper", F._mirror(cuffs_tq + pallu_tq))
        return

    if v == "side":
        bm = F._body_metrics_side()
        sh_cx = (bm["bx_sh"] + bm["chest_x"]) * 0.5 - 6.0
        px0 = bm["bx_sh"] + 28.0
        cuffs_s = (
            f'<path d="M{sh_cx - 25:.1f} 1005 Q{sh_cx + 2:.1f} 1020 {sh_cx + 26:.1f} 1003" fill="none" stroke="{INK}" stroke-width="10.5" stroke-linecap="round"/>'
            f'<path d="M{sh_cx - 24:.1f} 1005 Q{sh_cx + 2:.1f} 1019 {sh_cx + 25:.1f} 1003" fill="none" stroke="{gold}" stroke-width="7.0" stroke-linecap="round"/>'
            f'<path d="M{sh_cx - 20:.1f} 1003 Q{sh_cx + 2:.1f} 1015 {sh_cx + 21:.1f} 1001" fill="none" stroke="{gold_hi}" stroke-width="2.0" opacity=".88" stroke-linecap="round"/>'
            f'<circle cx="{sh_cx + 2:.1f}" cy="1012" r="3.2" fill="{emr}" stroke="{INK}" stroke-width="1.2"/>'
        )
        pallu_s = (
            f'<path d="M{px0 - 44:.1f} 1270 L{px0 + 4:.1f} 1282 L{px0 - 10:.1f} 1386 Q{px0 - 34:.1f} 1394 {px0 - 58:.1f} 1376 Z" fill="{emr}" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>'
            f'<path d="M{px0 - 52:.1f} 1338 L{px0 - 4:.1f} 1350 L{px0 - 10:.1f} 1386 Q{px0 - 34:.1f} 1394 {px0 - 58:.1f} 1376 Z" fill="{gold}" stroke="{INK}" stroke-width="2.8"/>'
            f'<path d="M{px0 - 50:.1f} 1350 L{px0 - 6:.1f} 1362" stroke="{crim}" stroke-width="2.4"/>'
            + "".join(
                f'<path d="M{px0 - 50 + i * 10.5:.1f} {1380 + i * 2.2:.1f} l-2 12" stroke="{gold}" stroke-width="1.9" stroke-linecap="round"/>'
                f'<circle cx="{px0 - 52 + i * 10.5:.1f}" cy="{1394 + i * 2.2:.1f}" r="1.9" fill="{pearl}" stroke="{gold_dk}" stroke-width="0.8"/>'
                for i in range(5)
            )
        )
        F.add("upper", F._mirror(cuffs_s + pallu_s))




def _v80_upgrade_sati_banarasi(F, spec):
    """Sati (Dakshayani / Adi Shakti): royal crimson-vermilion & antique-gold Banarasi/Kanchipuram zari sari,
    ornate kamarbandh, fitted blouse zari cuffs, pleated pallu, kumkum tilak, and karanda-mukuta jasmine-lotus gajra
    across front, 3/4, and side views (both standing and padmasana seated)."""
    v = getattr(F, "view", "front")
    seated = getattr(F, "pose", "stand") == "seat"
    crim = spec.get("sari", "#c62b2b")
    crim_dk = mix(crim, "#241222", 0.36)
    gold = "#d49b2a"
    gold_l = "#f5d882"
    gold_hi = "#fff3c0"
    gold_dk = "#8f6012"
    emr = "#2f8f6a"
    ruby = "#b8293d"
    kumkum = "#c8242e"
    pearl = "#faf2dc"
    jas = "#faf0dc"
    lotus_c = "#e85d68"

    hem_svg = _v80_temple_border_hem(F, gold, gold_l, gold_hi, gold_dk, crim, gem_col=emr, tall=True)
    buttas_svg = _v80_skirt_buttas(F, gold_l, gold_hi, gold_dk, style="banarasi")
    if hem_svg or buttas_svg:
        F.add("lower2", buttas_svg + hem_svg)

    def _gajra_bloom(gx, gy, col, r=5.4):
        return (
            f'<g transform="translate({gx:.1f} {gy:.1f})">'
            f'<path d="M{-r * 1.15:.1f} 0 Q{-r * 0.6:.1f} {-r * 1.05:.1f} 0 {-r * 0.42:.1f} '
            f'Q{r * 0.6:.1f} {-r * 1.05:.1f} {r * 1.15:.1f} 0 Q{r * 0.6:.1f} {r * 1.05:.1f} 0 {r * 0.42:.1f} '
            f'Q{-r * 0.6:.1f} {r * 1.05:.1f} {-r * 1.15:.1f} 0 Z" fill="{col}" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle r="{r * 0.36:.1f}" fill="{gold_l}" stroke="{INK}" stroke-width="1.0"/>'
            f'<circle cx="-1.1" cy="-1.1" r="{r * 0.22:.1f}" fill="{gold_hi}" stroke="none"/></g>'
        )

    if v == "front":
        kb = (
            f'<path d="M404 1236 Q540 1286 676 1236 L674 1278 Q540 1328 406 1278 Z" fill="{gold}" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
            f'<path d="M412 1246 Q540 1292 668 1246" fill="none" stroke="{gold_hi}" stroke-width="3.2" opacity=".88" stroke-linecap="round"/>'
            f'<path d="M414 1272 Q540 1318 666 1272" fill="none" stroke="{gold_dk}" stroke-width="2.4" opacity=".78"/>'
            f'<path d="M422 1280 Q478 1332 540 1304 Q602 1332 658 1280" fill="none" stroke="{gold}" stroke-width="4.0"/>'
            f'<path d="M446 1286 Q492 1344 540 1316 Q588 1344 634 1286" fill="none" stroke="{gold_l}" stroke-width="2.6" opacity=".88"/>'
            + "".join(
                f'<circle cx="{434 + i * 35}" cy="{1266 + int(22 * math.sin((i + 0.5) / 7 * math.pi))}" r="6.2" '
                f'fill="{ruby if i % 2 == 0 else emr}" stroke="{INK}" stroke-width="2.2"/>'
                f'<circle cx="{434 + i * 35}" cy="{1298 + int(24 * math.sin((i + 0.5) / 7 * math.pi))}" r="3.4" '
                f'fill="{pearl}" stroke="{gold_dk}" stroke-width="1.3"/>'
                for i in range(7)
            )
            + f'<path d="M540 1258 Q562 1266 560 1288 Q540 1304 520 1288 Q518 1266 540 1258 Z" fill="{gold_l}" stroke="{INK}" stroke-width="3.2"/>'
            + f'<circle cx="540" cy="1280" r="8.5" fill="{ruby}" stroke="{INK}" stroke-width="2.2"/>'
            + f'<circle cx="538" cy="1278" r="2.5" fill="{gold_hi}" stroke="none"/>'
        )
        p_bot = 1366 if seated else 1438
        p_zari = 1326 if seated else 1384
        pallu_st = (
            f'<path d="M420 946 L650 1244 M436 940 L664 1234 M452 936 L674 1222" fill="none" stroke="{crim_dk}" stroke-width="2.4" opacity=".52" stroke-linecap="round"/>'
            f'<path d="M428 943 L657 1239 M444 938 L669 1228" fill="none" stroke="{gold_hi}" stroke-width="1.5" opacity=".46" stroke-linecap="round"/>'
            + "".join(
                _v80_butta_motif(442 + i * 44, 982 + i * 56, gold_l, gold_hi, gold_dk, style="banarasi", sc=0.78)
                for i in range(5)
            )
            + f'<path d="M404 1242 L454 1242 L448 {p_bot} Q424 {p_bot + 12} 398 {p_bot - 2} Z" fill="{crim}" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
            + f'<path d="M414 1248 L408 {p_bot - 6} M428 1248 L424 {p_bot - 4} M442 1248 L438 {p_bot - 6}" fill="none" stroke="{crim_dk}" stroke-width="2.4" opacity=".50"/>'
            + f'<path d="M401 {p_zari} H450 L448 {p_bot} Q424 {p_bot + 10} 399 {p_bot - 2} Z" fill="{gold}" stroke="{INK}" stroke-width="3.2"/>'
            + f'<path d="M403 {p_zari + 12} H448 M402 {p_bot - 14} H447" stroke="{crim_dk}" stroke-width="2.6"/>'
            + _v80_butta_motif(425, 1296 if seated else 1316, gold_l, gold_hi, gold_dk, style="banarasi", sc=0.72)
            + "".join(
                f'<path d="M{404 + i * 10} {p_bot + 2} v13" stroke="{gold}" stroke-width="2.2" stroke-linecap="round"/>'
                f'<circle cx="{404 + i * 10}" cy="{p_bot + 17}" r="2.2" fill="{pearl}" stroke="{gold_dk}" stroke-width="0.9"/>'
                for i in range(5)
            )
        )
        cuffs = (
            f'<path d="M388 1030 Q410 1044 434 1032 M646 1032 Q670 1044 692 1030" fill="none" stroke="{INK}" stroke-width="11.0" stroke-linecap="round"/>'
            f'<path d="M389 1030 Q410 1043 433 1032 M647 1032 Q670 1043 691 1030" fill="none" stroke="{gold}" stroke-width="7.6" stroke-linecap="round"/>'
            f'<path d="M393 1028 Q410 1039 429 1030 M651 1030 Q670 1039 687 1028" fill="none" stroke="{gold_hi}" stroke-width="2.0" opacity=".88" stroke-linecap="round"/>'
            f'<circle cx="410" cy="1038" r="3.2" fill="{emr}" stroke="{INK}" stroke-width="1.2"/>'
            f'<circle cx="670" cy="1038" r="3.2" fill="{emr}" stroke="{INK}" stroke-width="1.2"/>'
        )
        gajra = "".join(
            _gajra_bloom(450 + i * 22.5, 622 - int(8 * math.sin(i / 8 * math.pi)), jas if i % 2 == 0 else lotus_c, r=(6.8 if i == 4 else 5.4))
            for i in range(9)
        )
        kumkum_f = (
            f'<path d="M540 604 Q545 616 540 628 Q535 616 540 604 Z" fill="{kumkum}" stroke="#6a1820" stroke-width="1.6"/>'
            f'<circle cx="539" cy="614" r="1.3" fill="{gold_hi}" opacity=".85" stroke="none"/>'
        )
        F.add("lower2", kb)
        F.add("upper", pallu_st + cuffs)
        F.add("headwear", gajra)
        F.add("face", kumkum_f)
        return

    if v == "three_quarter":
        kb_tq = (
            f'<path d="M412 1244 Q556 1288 658 1242 L658 1280 Q556 1326 414 1280 Z" fill="{gold}" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
            f'<path d="M420 1254 Q556 1296 650 1252" fill="none" stroke="{gold_hi}" stroke-width="3.0" opacity=".88"/>'
            f'<path d="M426 1284 Q492 1330 556 1304 Q608 1328 650 1280" fill="none" stroke="{gold}" stroke-width="3.8"/>'
            f'<path d="M556 1262 Q574 1270 572 1290 Q556 1304 540 1290 Q538 1270 556 1262 Z" fill="{gold_l}" stroke="{INK}" stroke-width="2.8"/>'
            f'<circle cx="556" cy="1282" r="7.5" fill="{ruby}" stroke="{INK}" stroke-width="2.0"/>'
            f'<circle cx="554.5" cy="1280" r="2.2" fill="{gold_hi}" stroke="none"/>'
        )
        p_bot_tq = 1368 if seated else 1422
        p_zari_tq = 1332 if seated else 1372
        pallu_tq = (
            f'<path d="M458 942 C512 1042 566 1144 624 1252 M474 937 C526 1035 580 1137 636 1244 M490 932 C540 1028 594 1130 648 1236" '
            f'fill="none" stroke="{crim_dk}" stroke-width="2.4" opacity=".52" stroke-linecap="round"/>'
            + "".join(
                _v80_butta_motif(476 + i * 38, 984 + i * 55, gold_l, gold_hi, gold_dk, style="banarasi", sc=0.72)
                for i in range(5)
            )
            + f'<path d="M446 1268 L494 1276 L488 {p_bot_tq} Q466 {p_bot_tq + 12} 440 {p_bot_tq - 2} Z" fill="{crim}" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>'
            + f'<path d="M456 1274 L452 {p_bot_tq - 6} M470 1276 L466 {p_bot_tq - 4} M482 1278 L478 {p_bot_tq - 6}" fill="none" stroke="{crim_dk}" stroke-width="2.2" opacity=".48"/>'
            + f'<path d="M442 {p_zari_tq} L490 {p_zari_tq + 8} L488 {p_bot_tq} Q466 {p_bot_tq + 10} 440 {p_bot_tq - 4} Z" fill="{gold}" stroke="{INK}" stroke-width="3.0"/>'
            + f'<path d="M444 {p_zari_tq + 12} L488 {p_zari_tq + 20} M443 {p_bot_tq - 12} L487 {p_bot_tq - 6}" stroke="{crim_dk}" stroke-width="2.4"/>'
            + "".join(
                f'<path d="M{446 + i * 10} {p_bot_tq + i * 1.5:.1f} v13" stroke="{gold}" stroke-width="2.0" stroke-linecap="round"/>'
                f'<circle cx="{446 + i * 10}" cy="{p_bot_tq + 15 + i * 1.5:.1f}" r="2.0" fill="{pearl}" stroke="{gold_dk}" stroke-width="0.9"/>'
                for i in range(5)
            )
        )
        gajra_tq = "".join(
            _gajra_bloom(458 + i * 21, 622 - int(16 * math.sin(i / 8 * math.pi)), jas if i % 2 == 0 else lotus_c, r=(5.6 if i == 5 else 4.4))
            for i in range(9)
        )
        kumkum_tq = (
            f'<path d="M566 616 Q571 627 566 638 Q561 627 566 616 Z" fill="{kumkum}" stroke="#6a1820" stroke-width="1.6"/>'
            f'<circle cx="565" cy="625" r="1.2" fill="{gold_hi}" opacity=".85" stroke="none"/>'
        )
        F.add("lower2", F._mirror(kb_tq))
        F.add("upper", F._mirror(pallu_tq))
        F.add("headwear", F._mirror(gajra_tq))
        F.add("face", F._mirror(kumkum_tq))
        return

    if v == "side":
        bm = F._body_metrics_side()
        hm = F._head_metrics_side()
        xl_w = (bm["bx_lum"] + bm["bx_hip"]) * 0.5 - 4.0
        xr0 = max(bm["hip_x"], bm["waist_x"]) + 3.0
        xc = (xl_w + xr0) * 0.5
        px0 = bm["bx_sh"] + 28.0
        kb_s = (
            f'<path d="M{xl_w:.1f} 1236 Q{xc:.1f} 1260 {xr0 + 2:.1f} 1238 L{xr0 + 3:.1f} 1276 Q{xc:.1f} 1298 {xl_w - 4:.1f} 1274 Z" fill="{gold}" stroke="{INK}" stroke-width="4.6" stroke-linejoin="round"/>'
            f'<path d="M{xl_w + 4:.1f} 1246 Q{xc:.1f} 1268 {xr0 - 2:.1f} 1248" fill="none" stroke="{gold_hi}" stroke-width="2.8" opacity=".88"/>'
            f'<path d="M{xl_w + 6:.1f} 1276 Q{(xl_w + xc) * 0.5:.1f} 1316 {xc:.1f} 1288 Q{(xc + xr0) * 0.5:.1f} 1318 {xr0:.1f} 1278" fill="none" stroke="{gold}" stroke-width="3.6"/>'
            f'<circle cx="{xr0 - 12:.1f}" cy="1258" r="11" fill="{gold_l}" stroke="{INK}" stroke-width="2.8"/>'
            f'<circle cx="{xr0 - 12:.1f}" cy="1258" r="6" fill="{ruby}" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="{xr0 - 13.5:.1f}" cy="1256" r="1.9" fill="{gold_hi}" stroke="none"/>'
        )
        p_bot_s = 1362 if seated else 1390
        p_zari_s = 1322 if seated else 1338
        pallu_s = (
            f'<path d="M{px0 - 44:.1f} 1270 L{px0 + 4:.1f} 1282 L{px0 - 10:.1f} {p_bot_s} Q{px0 - 36:.1f} {p_bot_s + 8} {px0 - 60:.1f} {p_bot_s - 10} Z" fill="{crim}" stroke="{INK}" stroke-width="3.8" stroke-linejoin="round"/>'
            f'<path d="M{px0 - 32:.1f} 1276 L{px0 - 44:.1f} {p_bot_s - 12} M{px0 - 16:.1f} 1280 L{px0 - 26:.1f} {p_bot_s - 6}" fill="none" stroke="{crim_dk}" stroke-width="2.2" opacity=".48"/>'
            f'<path d="M{px0 - 54:.1f} {p_zari_s} L{px0 - 4:.1f} {p_zari_s + 12} L{px0 - 10:.1f} {p_bot_s} Q{px0 - 36:.1f} {p_bot_s + 8} {px0 - 60:.1f} {p_bot_s - 10} Z" fill="{gold}" stroke="{INK}" stroke-width="2.8"/>'
            f'<path d="M{px0 - 52:.1f} {p_zari_s + 12} L{px0 - 6:.1f} {p_zari_s + 24}" stroke="{crim_dk}" stroke-width="2.4"/>'
            + "".join(
                f'<path d="M{px0 - 52 + i * 11:.1f} {p_bot_s - 6 + i * 2.4:.1f} l-2 12" stroke="{gold}" stroke-width="2.0" stroke-linecap="round"/>'
                f'<circle cx="{px0 - 54 + i * 11:.1f}" cy="{p_bot_s + 8 + i * 2.4:.1f}" r="1.9" fill="{pearl}" stroke="{gold_dk}" stroke-width="0.8"/>'
                for i in range(5)
            )
        )
        ox, fx, ty = hm["occ_x"] + 22.0, hm["fore_x"] - 16.0, hm["top_y"] + 26.0
        gajra_s = "".join(
            _gajra_bloom(ox + (fx - ox) * (i / 5.0), ty + 14.0 - 11.0 * math.sin(i / 5.0 * math.pi), jas if i % 2 == 0 else lotus_c, r=4.6)
            for i in range(6)
        )
        fx_t = hm["brow_x"] - 15.5
        kumkum_s = (
            f'<path d="M{fx_t - 1:.1f} 618 Q{fx_t + 3:.1f} 628 {fx_t:.1f} 638 Q{fx_t - 4:.1f} 628 {fx_t - 1:.1f} 618 Z" fill="{kumkum}" stroke="#6a1820" stroke-width="1.5"/>'
        )
        F.add("lower2", F._mirror(kb_s))
        F.add("upper", F._mirror(pallu_s))
        F.add("headwear", F._mirror(gajra_s))
        F.add("face", F._mirror(kumkum_s))


def _v80_upgrade_devi_regalia(F, spec, deity="chandika"):
    """Dispatch v80.0.0 authentic Indian temple sari & Shakti war regalia upgrades."""
    d = str(deity or "").strip().lower()
    if d in ("chandika", "durga"):
        _v80_upgrade_durga_war_regalia(F, spec)
    elif d == "lakshmi":
        _v80_upgrade_lakshmi_kanchipuram(F, spec)
    elif d == "saraswati":
        _v80_upgrade_saraswati_ivory_silk(F, spec)
    elif d == "parvati":
        _v80_upgrade_parvati_emerald_sari(F, spec)
    elif d == "sati":
        _v80_upgrade_sati_banarasi(F, spec)


def _v80_upgrade_kali_martial_regalia(F):
    """v80.0.0 Kali: sharpen traditional crimson-gold martial waist-drape/tiger-skin contrast
    and vivid blood-red hibiscus + mundamala ceremonial garland contrast across front, 3/4, and side."""
    v = getattr(F, "view", "front")
    crim = "#b8202a"
    crim_l = "#d8343e"
    gold = "#e8b434"
    gold_l = "#f5d882"
    gold_hi = "#fff3c0"
    ochre_hi = "#f4c86c"
    stripe_dk = "#26140c"
    sk_ink = "#241418"

    def _hibiscus(hx, hy, r=9.5):
        return (
            f'<g transform="translate({hx:.1f} {hy:.1f})">'
            f'<path d="M{-r * 1.15:.1f} 0 Q{-r * 0.65:.1f} {-r * 1.2:.1f} 0 {-r * 0.42:.1f} '
            f'Q{r * 0.65:.1f} {-r * 1.2:.1f} {r * 1.15:.1f} 0 Q{r * 0.65:.1f} {r * 1.15:.1f} 0 {r * 0.42:.1f} '
            f'Q{-r * 0.65:.1f} {r * 1.15:.1f} {-r * 1.15:.1f} 0 Z" fill="{crim_l}" stroke="{sk_ink}" stroke-width="2.0"/>'
            f'<path d="M{-r * 0.6:.1f} {-r * 0.3:.1f} Q0 {-r * 0.7:.1f} {r * 0.6:.1f} {-r * 0.3:.1f}" fill="none" stroke="#f49a92" stroke-width="1.6" opacity=".75"/>'
            f'<circle r="{r * 0.36:.1f}" fill="{gold_l}" stroke="{sk_ink}" stroke-width="1.2"/>'
            f'<circle cx="-1" cy="-1" r="1.2" fill="{gold_hi}" stroke="none"/></g>'
        )

    if v == "front":
        bod_sharp = (
            f'<path d="M404 960 Q420 930 470 944 Q540 970 610 944 Q660 930 676 960" fill="none" stroke="{gold}" stroke-width="5.2" stroke-linecap="round"/>'
            f'<path d="M408 958 Q422 932 470 946 Q540 972 610 946 Q658 932 672 958" fill="none" stroke="{gold_hi}" stroke-width="1.8" opacity=".85" stroke-linecap="round"/>'
            f'<path d="M412 978 Q442 992 436 1044 M668 978 Q638 992 644 1044" fill="none" stroke="{ochre_hi}" stroke-width="3.6" opacity=".68" stroke-linecap="round"/>'
            f'<path d="M454 976 q12 24 -2 48 M626 976 q-12 24 2 48 M540 982 q6 22 -4 44" fill="none" stroke="{stripe_dk}" stroke-width="4.4" opacity=".88" stroke-linecap="round"/>'
        )
        waist_drape = (
            f'<path d="M386 1272 L426 1284 Q420 1396 402 1538 Q382 1546 368 1528 Q376 1396 386 1272 Z" fill="{crim}" stroke="{INK}" stroke-width="4.6" stroke-linejoin="round"/>'
            f'<path d="M388 1278 Q378 1398 372 1526 M422 1288 Q414 1398 400 1534" fill="none" stroke="{gold}" stroke-width="4.6" stroke-linecap="round"/>'
            f'<path d="M370 1492 L404 1498 L402 1536 Q382 1544 368 1528 Z" fill="{gold}" stroke="{INK}" stroke-width="3.0"/>'
            f'<path d="M694 1272 L654 1284 Q660 1396 678 1538 Q698 1546 712 1528 Q704 1396 694 1272 Z" fill="{crim}" stroke="{INK}" stroke-width="4.6" stroke-linejoin="round"/>'
            f'<path d="M692 1278 Q702 1398 708 1526 M658 1288 Q666 1398 680 1534" fill="none" stroke="{gold}" stroke-width="4.6" stroke-linecap="round"/>'
            f'<path d="M676 1498 L710 1492 L712 1528 Q698 1544 678 1536 Z" fill="{gold}" stroke="{INK}" stroke-width="3.0"/>'
            f'<path d="M386 1236 Q540 1290 694 1236" fill="none" stroke="{gold}" stroke-width="5.6" stroke-linecap="round"/>'
            f'<path d="M388 1235 Q540 1288 692 1235" fill="none" stroke="{gold_hi}" stroke-width="1.8" opacity=".88"/>'
            f'<path d="M390 1282 Q540 1334 690 1282" fill="none" stroke="{gold}" stroke-width="5.2" stroke-linecap="round"/>'
            f'<path d="M392 1281 Q540 1332 688 1281" fill="none" stroke="{gold_hi}" stroke-width="1.6" opacity=".84"/>'
            f'<circle cx="540" cy="1282" r="11" fill="{gold}" stroke="{INK}" stroke-width="3.0"/>'
            f'<circle cx="540" cy="1282" r="5.5" fill="{crim_l}" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="538" cy="1280" r="1.8" fill="{gold_hi}" stroke="none"/>'
            f'<path d="M432 1324 Q444 1378 436 1432 M648 1324 Q636 1378 644 1432" fill="none" stroke="{ochre_hi}" stroke-width="3.8" opacity=".64" stroke-linecap="round"/>'
            f'<path d="M482 1334 q14 32 -4 68 M540 1344 q-10 34 4 66 M598 1334 q-14 32 4 68" fill="none" stroke="{stripe_dk}" stroke-width="5.2" opacity=".88" stroke-linecap="round"/>'
        )
        pts = [_q((470, 896), (480, 1130), (540, 1130), t / 10) for t in range(11)] + [_q((540, 1130), (600, 1130), (610, 896), t / 10) for t in range(1, 11)]
        garland_fx = (
            "".join(_hibiscus(x, y + 3, r=9.8) for x, y in pts[2::2][:-1])
            + "".join(
                f'<circle cx="{x:.1f}" cy="{y + 18:.1f}" r="3.6" fill="{gold_l}" stroke="{sk_ink}" stroke-width="1.4"/>'
                for x, y in pts[3::4]
            )
        )
        F.add("upper", bod_sharp)
        F.add("lower2", waist_drape)
        F.add("front", garland_fx)
        return

    if v == "three_quarter":
        bm = F._body_metrics_side()
        xl_w = (bm["bx_lum"] + bm["bx_hip"]) * 0.5 - 4.0
        xr0 = max(bm["hip_x"], bm["waist_x"]) + 6.0
        bod_tq = (
            f'<path d="M{bm["bx_sh"] + 12:.0f} 954 Q{(bm["bx_sh"] + bm["chest_x"]) * 0.5:.0f} 934 {bm["chest_x"] - 8:.0f} 964" fill="none" stroke="{gold}" stroke-width="4.6" stroke-linecap="round"/>'
            f'<path d="M{bm["bx_sh"] + 16:.0f} 952 Q{(bm["bx_sh"] + bm["chest_x"]) * 0.5:.0f} 934 {bm["chest_x"] - 12:.0f} 962" fill="none" stroke="{gold_hi}" stroke-width="1.6" opacity=".86"/>'
        )
        drape_tq = (
            f'<path d="M{xl_w - 4:.0f} 1272 L{xl_w + 30:.0f} 1284 Q{xl_w + 22:.0f} 1396 {xl_w + 6:.0f} 1528 Q{xl_w - 14:.0f} 1534 {xl_w - 24:.0f} 1516 Q{xl_w - 14:.0f} 1396 {xl_w - 4:.0f} 1272 Z" fill="{crim}" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
            f'<path d="M{xl_w - 2:.0f} 1278 Q{xl_w - 12:.0f} 1396 {xl_w - 20:.0f} 1514 M{xl_w + 26:.0f} 1288 Q{xl_w + 18:.0f} 1396 {xl_w + 4:.0f} 1524" fill="none" stroke="{gold}" stroke-width="4.2" stroke-linecap="round"/>'
            f'<path d="M{xl_w - 22:.0f} 1484 L{xl_w + 8:.0f} 1490 L{xl_w + 6:.0f} 1526 Q{xl_w - 14:.0f} 1532 {xl_w - 24:.0f} 1516 Z" fill="{gold}" stroke="{INK}" stroke-width="2.8"/>'
            f'<path d="M{xr0 + 2:.0f} 1272 L{xr0 - 26:.0f} 1284 Q{xr0 - 18:.0f} 1392 {xr0 - 4:.0f} 1516 Q{xr0 + 14:.0f} 1522 {xr0 + 22:.0f} 1506 Q{xr0 + 14:.0f} 1392 {xr0 + 2:.0f} 1272 Z" fill="{crim}" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>'
            f'<path d="M{xr0:.0f} 1278 Q{xr0 + 10:.0f} 1392 {xr0 + 18:.0f} 1504" fill="none" stroke="{gold}" stroke-width="3.8" stroke-linecap="round"/>'
            f'<path d="M{xl_w - 2:.0f} 1236 Q{(xl_w + xr0) * 0.5:.0f} 1264 {xr0 + 2:.0f} 1238" fill="none" stroke="{gold}" stroke-width="4.8" stroke-linecap="round"/>'
            f'<path d="M{xl_w - 2:.0f} 1274 Q{(xl_w + xr0) * 0.5:.0f} 1300 {xr0:.0f} 1276" fill="none" stroke="{gold}" stroke-width="4.6" stroke-linecap="round"/>'
            f'<circle cx="{(xl_w + xr0) * 0.5 + 12:.0f}" cy="1272" r="9.5" fill="{gold}" stroke="{INK}" stroke-width="2.6"/>'
            f'<circle cx="{(xl_w + xr0) * 0.5 + 12:.0f}" cy="1272" r="4.8" fill="{crim_l}" stroke="{INK}" stroke-width="1.4"/>'
        )
        pts_l = [_q((486, 904), (492, 1140), (558, 1152), t / 8) for t in range(9)]
        pts_r = [_q((558, 1152), (620, 1140), (608, 908), t / 8) for t in range(1, 9)]
        pts_u = pts_l + pts_r
        garland_tq = "".join(_hibiscus(x, y + 2, r=9.2) for x, y in pts_u[2::2][:-1]) + "".join(
            f'<circle cx="{x:.1f}" cy="{y + 15:.1f}" r="3.2" fill="{gold_l}" stroke="{sk_ink}" stroke-width="1.2"/>'
            for x, y in pts_u[3::4]
        )
        F.add("upper", F._mirror(bod_tq))
        F.add("lower2", F._mirror(drape_tq))
        F.add("front", F._mirror(garland_tq))
        return

    if v == "side":
        bm = F._body_metrics_side()
        xl_w = (bm["bx_lum"] + bm["bx_hip"]) * 0.5 - 4.0
        xr0 = max(bm["hip_x"], bm["waist_x"]) + 6.0
        cx_f = bm["chest_x"]
        nk_b = bm["nk_b"]
        bod_s = (
            f'<path d="M{bm["bx_sh"] + 12:.0f} 954 Q{(bm["bx_sh"] + cx_f) * 0.5:.0f} 934 {cx_f - 8:.0f} 964" fill="none" stroke="{gold}" stroke-width="4.4" stroke-linecap="round"/>'
            f'<path d="M{bm["bx_sh"] + 16:.0f} 952 Q{(bm["bx_sh"] + cx_f) * 0.5:.0f} 934 {cx_f - 12:.0f} 962" fill="none" stroke="{gold_hi}" stroke-width="1.5" opacity=".84"/>'
        )
        drape_s = (
            f'<path d="M{(xl_w + xr0) * 0.5 - 16:.0f} 1278 L{(xl_w + xr0) * 0.5 + 16:.0f} 1280 '
            f'Q{(xl_w + xr0) * 0.5 + 12:.0f} 1396 {(xl_w + xr0) * 0.5 + 2:.0f} 1524 '
            f'Q{(xl_w + xr0) * 0.5 - 14:.0f} 1532 {(xl_w + xr0) * 0.5 - 28:.0f} 1516 '
            f'Q{(xl_w + xr0) * 0.5 - 22:.0f} 1396 {(xl_w + xr0) * 0.5 - 16:.0f} 1278 Z" '
            f'fill="{crim}" stroke="{INK}" stroke-width="4.0" stroke-linejoin="round"/>'
            f'<path d="M{(xl_w + xr0) * 0.5 - 14:.0f} 1284 Q{(xl_w + xr0) * 0.5 - 20:.0f} 1396 {(xl_w + xr0) * 0.5 - 24:.0f} 1514 '
            f'M{(xl_w + xr0) * 0.5 + 14:.0f} 1286 Q{(xl_w + xr0) * 0.5 + 10:.0f} 1396 {(xl_w + xr0) * 0.5:.0f} 1520" '
            f'fill="none" stroke="{gold}" stroke-width="4.0" stroke-linecap="round"/>'
            f'<path d="M{(xl_w + xr0) * 0.5 - 26:.0f} 1484 L{(xl_w + xr0) * 0.5 + 4:.0f} 1488 L{(xl_w + xr0) * 0.5 + 2:.0f} 1522 Q{(xl_w + xr0) * 0.5 - 14:.0f} 1530 {(xl_w + xr0) * 0.5 - 28:.0f} 1516 Z" fill="{gold}" stroke="{INK}" stroke-width="2.6"/>'
            f'<path d="M{xl_w - 2:.0f} 1236 Q{(xl_w + xr0) * 0.5:.0f} 1264 {xr0 + 2:.0f} 1238" fill="none" stroke="{gold}" stroke-width="4.6" stroke-linecap="round"/>'
            f'<path d="M{xl_w - 2:.0f} 1274 Q{(xl_w + xr0) * 0.5:.0f} 1300 {xr0:.0f} 1276" fill="none" stroke="{gold}" stroke-width="4.4" stroke-linecap="round"/>'
            f'<circle cx="{xr0 - 10:.0f}" cy="1258" r="9.0" fill="{gold}" stroke="{INK}" stroke-width="2.5"/>'
            f'<circle cx="{xr0 - 10:.0f}" cy="1258" r="4.5" fill="{crim_l}" stroke="{INK}" stroke-width="1.3"/>'
        )
        pts_main = [_q((nk_b + 28, 922), (cx_f - 26, 1038), (cx_f - 16, 1154), t / 10) for t in range(11)]
        garland_s = "".join(_hibiscus(x, y + 2, r=8.8) for x, y in pts_main[1::2][:4]) + "".join(
            f'<circle cx="{x:.1f}" cy="{y + 14:.1f}" r="3.0" fill="{gold_l}" stroke="{sk_ink}" stroke-width="1.1"/>'
            for x, y in pts_main[2::4]
        )
        F.add("upper", F._mirror(bod_s))
        F.add("lower2", F._mirror(drape_s))
        F.add("front", F._mirror(garland_s))


def _chandika_sari_view(F, pallu_col="#c0392b", border_col="#d49b2a", accent="#f2c14e"):
    """Backward-compatible wrapper delegating to the v28.0.0 2.5D Devi drape & anatomy enhancer."""
    _enhance_devi_drape_and_anatomy(
        F,
        dict(pallu=pallu_col, sari=pallu_col, blouse="#e8a21e", border_col=border_col, accent=accent, pallu_side="L"),
        deity="chandika",
    )


def chandika(uid="cd", em="calm", arms=None, view="front", facing=None, front_pose=None, front_pose_phase=0.5, arm_overrides=None, replace_arms=False, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, side_combat_fan=None, unarmed=False, halo=True, aura=None, **o):
    """Chandika / Durga: built by the shared goddess builder in myth_shakti.py (SPECS['chandika']),
    with high-amplitude all-weapon multi-arm combat combos, exact FK weapon-tip FX, universal pose_dict,
    hide_hand_weapon, blink, viseme, manual arm_swings, front_pose_engine / Arm-list / dict override
    support, and canon-proportioned side & 3/4 view crown + pallu."""
    import myth_shakti as sh
    o = dict(o)
    v, facing = _resolve_view_facing(view, facing)
    hide_hand_weapon = _resolve_unarmed_hide_devi(unarmed, hide_hand_weapon, pose_dict, o)
    pd_arms, em, v, facing = _apply_universal_pose_args(o, em, v, facing, pose_dict=pose_dict, viseme=viseme, blink=blink)
    if arm_overrides is None and "arm_overrides" in o:
        arm_overrides = o.pop("arm_overrides")
    stance = o.pop("stance", "stand")      # "stand" (canon) | "battle": leaning forward, weapons raised, trident angled out front
    base_spec_arms = sh.ARMS8_BATTLE if (stance == "battle" and arms is None and front_pose is None and pose_dict is None and combat_combo is None) else sh.SPECS["chandika"]["arms"]
    if stance == "battle" and arms is None and front_pose is None and pose_dict is None and combat_combo is None:
        o.setdefault("tilt", 5); o.setdefault("head_tilt", 3)

    base_arms = [_spec_item_to_arm(i, x) for i, x in enumerate(base_spec_arms)]
    p_idx = (2, 3) if len(base_arms) >= 4 else (0, 1)

    pose_arms = _extract_front_pose(front_pose, front_pose_phase, o, v)
    tilt_val = o.get("tilt", 0.0) or 0.0
    resolved = base_arms
    if pose_arms is not None:
        resolved = _transfer_pose_arms(resolved, pose_arms, primary_indices=p_idx, replace_arms=False, secondary_boost=1.0, tilt=tilt_val)
    if pd_arms is not None:
        resolved = _transfer_pose_arms(resolved, pd_arms, primary_indices=p_idx, replace_arms=False, secondary_boost=0.85, tilt=tilt_val)
    if arms is not None:
        resolved = _transfer_pose_arms(resolved, arms, primary_indices=p_idx, replace_arms=replace_arms, secondary_boost=0.85, tilt=tilt_val)
    if arm_overrides is not None:
        resolved = _transfer_pose_arms(resolved, arm_overrides, primary_indices=p_idx, replace_arms=False, secondary_boost=0.5, tilt=tilt_val)
    if hide_hand_weapon:
        resolved = _apply_hide_hand_weapon(resolved, hide_hand_weapon)

    is_side_combat = (v == "side") and (combat_combo is not None or front_pose is not None or stance == "battle")
    use_side_fan = bool(is_side_combat) if side_combat_fan is None else bool(side_combat_fan)
    sw_est = 126.0 * float(o.get("build", sh.SPECS["chandika"].get("build", 1.0)))

    ext_fx = None
    if combat_combo is not None or arm_swings is not None:
        resolved, ext_fx = _delegate_multi_arm_combat(
            resolved, combat_combo, combat_phase, arm_swings, v, facing, "chandika", o,
            sw=sw_est, hide_hand_weapon=hide_hand_weapon, side_combat_fan=use_side_fan,
        )
        if hide_hand_weapon:
            resolved = _apply_hide_hand_weapon(resolved, hide_hand_weapon)
    elif v == "side" and use_side_fan:
        try:
            import multi_arm_combat as _mac
            fan_fn = getattr(_mac, "apply_side_combat_fan", None)
            if callable(fan_fn):
                resolved = fan_fn(resolved, facing=facing, phase=front_pose_phase if front_pose is not None else combat_phase, sw=sw_est)
                if hide_hand_weapon:
                    resolved = _apply_hide_hand_weapon(resolved, hide_hand_weapon)
        except Exception:
            pass

    has_custom_arms = any(x is not None for x in (arms, front_pose, pose_dict, arm_overrides, combat_combo, arm_swings)) or use_side_fan
    resolved = _refine_devi_arm_fan(resolved, "chandika", v, has_custom=has_custom_arms)

    if _is_all_hide_devi(hide_hand_weapon):
        o["hide_hand_weapon"] = "all"
    o.pop("unarmed", None)
    spec_arms = [_arm_to_shakti_spec(a) for a in resolved]
    spec = _apply_auto_blouse_pairing(dict(sh.SPECS["chandika"], arms=spec_arms), o)
    F = sh.devi_base(uid, spec, em=em, view=v, facing=facing, halo=halo, aura=aura, **o)
    if v != "front":
        _chandika_crown_view(F, gold=spec.get("trim", GOLD), gem1=RED, gem2=spec.get("gem", "#2f8f6a"))
    elif o.get("legs"):
        # Wide front-combat leg stance flares the sari skirt dynamically; strip static straight-stand hem & central pleat box
        legs_d = o["legs"]
        max_th = max(abs(float(legs_d.get(s, {}).get("thigh", 0))) for s in ("L", "R")) if isinstance(legs_d, dict) else 0.0
        if max_th > 14.0:
            F.layers["lower2"] = [
                frag.replace("L714 1866 L366 1866 Z", "L714 1742 L366 1742 Z")
                for frag in F.layers["lower2"]
                if 'M368 1806 H712' not in frag and 'M368 1814 H712' not in frag and 'M500 1290 Q540 1330 580 1290' not in frag
            ]
    _enhance_devi_drape_and_anatomy(F, spec, deity="chandika")
    if ext_fx:
        if ext_fx.get("back"):
            F.add("back", ext_fx["back"])
        if ext_fx.get("top"):
            F.add("top", ext_fx["top"])
    elif combat_combo is not None:
        _render_all_weapon_trails(F, resolved, base_arms, combat_combo, combat_phase, deity="chandika")
    return F

def durga(uid="dg", em="calm", arms=None, view="front", facing=None, front_pose=None, front_pose_phase=0.5, arm_overrides=None, replace_arms=False, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, side_combat_fan=None, unarmed=False, halo=True, aura=None, **o):
    """Durga: multi-view wrapper for Chandika/Durga with full all-weapon multi-arm combat, side_combat_fan, pose_dict, hide_hand_weapon, unarmed, blink, viseme, arm_swings & front_pose support."""
    return chandika(uid=uid, em=em, arms=arms, view=view, facing=facing,
                    front_pose=front_pose, front_pose_phase=front_pose_phase,
                    arm_overrides=arm_overrides, replace_arms=replace_arms,
                    combat_combo=combat_combo, combat_phase=combat_phase,
                    arm_swings=arm_swings, pose_dict=pose_dict,
                    hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme,
                    side_combat_fan=side_combat_fan, unarmed=unarmed, halo=halo, aura=aura, **o)

def parvati(uid="pv", em="serene", arms=None, view="front", facing=None, front_pose=None, front_pose_phase=0.5, arm_overrides=None, replace_arms=False, pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    """Parvati (Uma / Gauri): multi-view goddess builder delegating to myth_shakti.parvati."""
    import myth_shakti as sh
    o = dict(o)
    v, facing = _resolve_view_facing(view, facing)
    hide_hand_weapon = _resolve_unarmed_hide_devi(unarmed, hide_hand_weapon, pose_dict, o)
    pd_arms, em, v, facing = _apply_universal_pose_args(o, em, v, facing, pose_dict=pose_dict, viseme=viseme, blink=blink)
    if arm_overrides is None and "arm_overrides" in o:
        arm_overrides = o.pop("arm_overrides")
    base_arms = [_spec_item_to_arm(i, x) for i, x in enumerate(sh.SPECS["parvati"]["arms"])]
    pose_arms = _extract_front_pose(front_pose, front_pose_phase, o, v)
    resolved = base_arms
    if pose_arms is not None:
        resolved = _transfer_pose_arms(resolved, pose_arms, primary_indices=(0, 1), replace_arms=False, tilt=o.get("tilt", 0.0) or 0.0)
    if pd_arms is not None:
        resolved = _transfer_pose_arms(resolved, pd_arms, primary_indices=(0, 1), replace_arms=False, tilt=o.get("tilt", 0.0) or 0.0)
    if arms is not None:
        resolved = _transfer_pose_arms(resolved, arms, primary_indices=(0, 1), replace_arms=replace_arms, tilt=o.get("tilt", 0.0) or 0.0)
    if arm_overrides is not None:
        resolved = _transfer_pose_arms(resolved, arm_overrides, primary_indices=(0, 1), replace_arms=False, tilt=o.get("tilt", 0.0) or 0.0)
    if hide_hand_weapon:
        resolved = _apply_hide_hand_weapon(resolved, hide_hand_weapon)
    if _is_all_hide_devi(hide_hand_weapon):
        o["hide_hand_weapon"] = "all"
    o.pop("unarmed", None)
    has_custom = any(x is not None for x in (pose_arms, pd_arms, arms, arm_overrides))
    resolved = _refine_devi_arm_fan(resolved, "parvati", v, has_custom=has_custom)
    spec = _apply_auto_blouse_pairing(dict(sh.SPECS["parvati"]), o)
    spec_arms = [_arm_to_shakti_spec(a) for a in resolved] if (has_custom or bool(hide_hand_weapon)) else None
    if spec.get("sari") != sh.SPECS["parvati"].get("sari") or spec.get("blouse") != sh.SPECS["parvati"].get("blouse"):
        if spec_arms is not None:
            spec["arms"] = spec_arms
        F = sh.devi_base(uid, spec, em=em, view=v, facing=facing, halo=halo, aura=aura, **o)
    else:
        F = sh.parvati(uid=uid, em=em, arms=spec_arms, view=v, facing=facing, halo=halo, aura=aura, **o)
    _enhance_devi_drape_and_anatomy(F, spec, deity="parvati")
    return F

def lakshmi(uid="lk", em="serene", arms=None, view="front", facing=None, front_pose=None, front_pose_phase=0.5, arm_overrides=None, replace_arms=False, pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    """Lakshmi (Mahalakshmi): multi-view goddess builder delegating to myth_shakti.lakshmi with v28.0.0 2.5D drape, zari luster & multi-arm fan alignment."""
    import myth_shakti as sh
    o = dict(o)
    v, facing = _resolve_view_facing(view, facing)
    hide_hand_weapon = _resolve_unarmed_hide_devi(unarmed, hide_hand_weapon, pose_dict, o)
    pd_arms, em, v, facing = _apply_universal_pose_args(o, em, v, facing, pose_dict=pose_dict, viseme=viseme, blink=blink)
    if arm_overrides is None and "arm_overrides" in o:
        arm_overrides = o.pop("arm_overrides")
    base_arms = [_spec_item_to_arm(i, x) for i, x in enumerate(sh.SPECS["lakshmi"]["arms"])]
    pose_arms = _extract_front_pose(front_pose, front_pose_phase, o, v)
    resolved = base_arms
    if pose_arms is not None:
        resolved = _transfer_pose_arms(resolved, pose_arms, primary_indices=(0, 1), replace_arms=False, tilt=o.get("tilt", 0.0) or 0.0)
    if pd_arms is not None:
        resolved = _transfer_pose_arms(resolved, pd_arms, primary_indices=(0, 1), replace_arms=False, tilt=o.get("tilt", 0.0) or 0.0)
    if arms is not None:
        resolved = _transfer_pose_arms(resolved, arms, primary_indices=(0, 1), replace_arms=replace_arms, tilt=o.get("tilt", 0.0) or 0.0)
    if arm_overrides is not None:
        resolved = _transfer_pose_arms(resolved, arm_overrides, primary_indices=(0, 1), replace_arms=False, tilt=o.get("tilt", 0.0) or 0.0)
    if hide_hand_weapon:
        resolved = _apply_hide_hand_weapon(resolved, hide_hand_weapon)
    if _is_all_hide_devi(hide_hand_weapon):
        o["hide_hand_weapon"] = "all"
    o.pop("unarmed", None)
    has_custom = any(x is not None for x in (pose_arms, pd_arms, arms, arm_overrides))
    resolved = _refine_devi_arm_fan(resolved, "lakshmi", v, has_custom=has_custom)
    _lk_base = dict(sh.SPECS["lakshmi"])
    if not o.get("sari") and not o.get("sari_color"):
        _lk_base.update(sari="#c84b74", pallu="#c84b74", border_col="#c99224", accent="#f2c85c")
    if not o.get("blouse") and not o.get("blouse_color"):
        _lk_base["blouse"] = "#dfa22c"
    spec = _apply_auto_blouse_pairing(_lk_base, o)
    spec_arms = [_arm_to_shakti_spec(a) for a in resolved] if (has_custom or bool(hide_hand_weapon) or v == "side") else None
    if spec.get("sari") != sh.SPECS["lakshmi"].get("sari") or spec.get("blouse") != sh.SPECS["lakshmi"].get("blouse"):
        if spec_arms is not None:
            spec["arms"] = spec_arms
        F = sh.devi_base(uid, spec, em=em, view=v, facing=facing, halo=halo, aura=aura, **o)
    else:
        F = sh.lakshmi(uid=uid, em=em, arms=spec_arms, view=v, facing=facing, halo=halo, aura=aura, **o)
    _enhance_devi_drape_and_anatomy(F, spec, deity="lakshmi")
    return F

def saraswati(uid="sw", em="serene", arms=None, view="front", facing=None, front_pose=None, front_pose_phase=0.5, arm_overrides=None, replace_arms=False, pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    """Saraswati: multi-view goddess builder delegating to myth_shakti.saraswati with v28.0.0 2.5D drape, zari luster & multi-arm fan alignment."""
    import myth_shakti as sh
    o = dict(o)
    v, facing = _resolve_view_facing(view, facing)
    hide_hand_weapon = _resolve_unarmed_hide_devi(unarmed, hide_hand_weapon, pose_dict, o)
    pd_arms, em, v, facing = _apply_universal_pose_args(o, em, v, facing, pose_dict=pose_dict, viseme=viseme, blink=blink)
    if arm_overrides is None and "arm_overrides" in o:
        arm_overrides = o.pop("arm_overrides")
    base_arms = [_spec_item_to_arm(i, x) for i, x in enumerate(sh.SPECS["saraswati"]["arms"])]
    pose_arms = _extract_front_pose(front_pose, front_pose_phase, o, v)
    resolved = base_arms
    if pose_arms is not None:
        resolved = _transfer_pose_arms(resolved, pose_arms, primary_indices=(0, 1), replace_arms=False, tilt=o.get("tilt", 0.0) or 0.0)
    if pd_arms is not None:
        resolved = _transfer_pose_arms(resolved, pd_arms, primary_indices=(0, 1), replace_arms=False, tilt=o.get("tilt", 0.0) or 0.0)
    if arms is not None:
        resolved = _transfer_pose_arms(resolved, arms, primary_indices=(0, 1), replace_arms=replace_arms, tilt=o.get("tilt", 0.0) or 0.0)
    if arm_overrides is not None:
        resolved = _transfer_pose_arms(resolved, arm_overrides, primary_indices=(0, 1), replace_arms=False, tilt=o.get("tilt", 0.0) or 0.0)
    if hide_hand_weapon:
        resolved = _apply_hide_hand_weapon(resolved, hide_hand_weapon)
    if _is_all_hide_devi(hide_hand_weapon):
        o["hide_hand_weapon"] = "all"
    o.pop("unarmed", None)
    has_custom = any(x is not None for x in (pose_arms, pd_arms, arms, arm_overrides))
    resolved = _refine_devi_arm_fan(resolved, "saraswati", v, has_custom=has_custom)
    _sw_base = dict(sh.SPECS["saraswati"])
    if not o.get("sari") and not o.get("sari_color"):
        _sw_base.update(sari="#f4ead2", pallu="#faf2dc", border_col="#c9942a", accent="#e6b94c")
    if not o.get("blouse") and not o.get("blouse_color"):
        _sw_base["blouse"] = "#ebd082"
    spec = _apply_auto_blouse_pairing(_sw_base, o)
    spec_arms = [_arm_to_shakti_spec(a) for a in resolved] if (has_custom or bool(hide_hand_weapon) or v in ("side", "three_quarter")) else None
    if spec.get("sari") != sh.SPECS["saraswati"].get("sari") or spec.get("blouse") != sh.SPECS["saraswati"].get("blouse"):
        if spec_arms is not None:
            spec["arms"] = spec_arms
        F = sh.devi_base(uid, spec, em=em, view=v, facing=facing, halo=halo, aura=aura, **o)
    else:
        F = sh.saraswati(uid=uid, em=em, arms=spec_arms, view=v, facing=facing, halo=halo, aura=aura, **o)
    _enhance_devi_drape_and_anatomy(F, spec, deity="saraswati")
    return F

def sita(uid="st", em="serene", arms=None, view="front", facing=None, front_pose=None, front_pose_phase=0.5, arm_overrides=None, replace_arms=False, pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    """Sita (Janaki / Vaidehi): graceful saffron-gold Mithila silk sari, crimson auto-paired blouse, lotus & blessing posture, full multi-view & v28.0.0 2.5D drape."""
    import myth_shakti as sh
    o = dict(o)
    v, facing = _resolve_view_facing(view, facing)
    hide_hand_weapon = _resolve_unarmed_hide_devi(unarmed, hide_hand_weapon, pose_dict, o)
    pd_arms, em, v, facing = _apply_universal_pose_args(o, em, v, facing, pose_dict=pose_dict, viseme=viseme, blink=blink)
    if arm_overrides is None and "arm_overrides" in o:
        arm_overrides = o.pop("arm_overrides")
    sita_base_spec = dict(
        skin="#f4cca0",
        sari="#d97a26",
        pallu="#d97a26",
        blouse="#b82c2c",
        crown="#f2c14e",
        crown_style="karanda_makuta",
        hair="#221916",
        hairstyle="long",
        face="oval",
        eyes="almond",
        nose="classic",
        persona="lakshmi",
        gem="#2f8f6a",
        garland=("#fff3d6", "#e8a21e"),
        pallu_side="L",
        pattern="buttas",
        accent="#f6d878",
        border="wide",
        border_col="#c88e22",
        arms=[("padma_d", 26, 96, 0, "fist", dict(hold_angle=-10)), (None, 24, 34, 0, "open", {})],
    )
    base_arms = [_spec_item_to_arm(i, x) for i, x in enumerate(sita_base_spec["arms"])]
    pose_arms = _extract_front_pose(front_pose, front_pose_phase, o, v)
    resolved = base_arms
    if pose_arms is not None:
        resolved = _transfer_pose_arms(resolved, pose_arms, primary_indices=(0, 1), replace_arms=False, tilt=o.get("tilt", 0.0) or 0.0)
    if pd_arms is not None:
        resolved = _transfer_pose_arms(resolved, pd_arms, primary_indices=(0, 1), replace_arms=False, tilt=o.get("tilt", 0.0) or 0.0)
    if arms is not None:
        resolved = _transfer_pose_arms(resolved, arms, primary_indices=(0, 1), replace_arms=replace_arms, tilt=o.get("tilt", 0.0) or 0.0)
    if arm_overrides is not None:
        resolved = _transfer_pose_arms(resolved, arm_overrides, primary_indices=(0, 1), replace_arms=False, tilt=o.get("tilt", 0.0) or 0.0)
    if hide_hand_weapon:
        resolved = _apply_hide_hand_weapon(resolved, hide_hand_weapon)
    if _is_all_hide_devi(hide_hand_weapon):
        o["hide_hand_weapon"] = "all"
    o.pop("unarmed", None)
    spec = _apply_auto_blouse_pairing(dict(sita_base_spec, arms=[_arm_to_shakti_spec(a) for a in resolved]), o)
    F = sh.devi_base(uid, spec, em=em, view=v, facing=facing, halo=halo, aura=aura, **o)
    _enhance_devi_drape_and_anatomy(F, spec, deity="sita")
    return F


def radha(uid="rd", em="serene", arms=None, view="front", facing=None, front_pose=None, front_pose_phase=0.5, arm_overrides=None, replace_arms=False, pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    """Radha (Radharani / Vrindavaneshwari): lush rose-magenta Vrindavan silk sari, emerald-green auto-paired blouse,
    floral jasmine gajra & golden karanda mukuta, holding a fragrant lotus & graceful blessing mudra across front, 3/4, and side views."""
    import myth_shakti as sh
    o = dict(o)
    v, facing = _resolve_view_facing(view, facing)
    hide_hand_weapon = _resolve_unarmed_hide_devi(unarmed, hide_hand_weapon, pose_dict, o)
    pd_arms, em, v, facing = _apply_universal_pose_args(o, em, v, facing, pose_dict=pose_dict, viseme=viseme, blink=blink)
    if arm_overrides is None and "arm_overrides" in o:
        arm_overrides = o.pop("arm_overrides")
    radha_base_spec = dict(
        skin="#f5cfa4",
        sari="#c43868",
        pallu="#c43868",
        blouse="#227a56",
        crown="#f2c14e",
        crown_style="karanda_makuta",
        hair="#221916",
        hairstyle="long",
        face="oval",
        eyes="almond",
        nose="classic",
        persona="lakshmi",
        gem="#2f8f6a",
        garland=("#faf0dc", "#f2a6c0"),
        pallu_side="L",
        pattern="buttas",
        accent="#f6d878",
        border="wide",
        border_col="#d49b2a",
        arms=[("padma_d", 26, 98, 0, "fist", dict(hold_angle=-10)), (None, 24, 34, 0, "open", {})],
    )
    base_arms = [_spec_item_to_arm(i, x) for i, x in enumerate(radha_base_spec["arms"])]
    pose_arms = _extract_front_pose(front_pose, front_pose_phase, o, v)
    resolved = base_arms
    if pose_arms is not None:
        resolved = _transfer_pose_arms(resolved, pose_arms, primary_indices=(0, 1), replace_arms=False, tilt=o.get("tilt", 0.0) or 0.0)
    if pd_arms is not None:
        resolved = _transfer_pose_arms(resolved, pd_arms, primary_indices=(0, 1), replace_arms=False, tilt=o.get("tilt", 0.0) or 0.0)
    if arms is not None:
        resolved = _transfer_pose_arms(resolved, arms, primary_indices=(0, 1), replace_arms=replace_arms, tilt=o.get("tilt", 0.0) or 0.0)
    if arm_overrides is not None:
        resolved = _transfer_pose_arms(resolved, arm_overrides, primary_indices=(0, 1), replace_arms=False, tilt=o.get("tilt", 0.0) or 0.0)
    if hide_hand_weapon:
        resolved = _apply_hide_hand_weapon(resolved, hide_hand_weapon)
    if _is_all_hide_devi(hide_hand_weapon):
        o["hide_hand_weapon"] = "all"
    o.pop("unarmed", None)
    spec = _apply_auto_blouse_pairing(dict(radha_base_spec, arms=[_arm_to_shakti_spec(a) for a in resolved]), o)
    F = sh.devi_base(uid, spec, em=em, view=v, facing=facing, halo=halo, aura=aura, **o)
    _enhance_devi_drape_and_anatomy(F, spec, deity="radha")
    return F


def ganga(uid="gn", em="serene", arms=None, view="front", facing=None, front_pose=None, front_pose_phase=0.5, arm_overrides=None, replace_arms=False, pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    """Ganga (Bhagirathi / Jahnvi): serene pearl-ivory silk sari with golden zari borders, warm river-jade auto-paired blouse,
    karanda mukuta, lotus & sacred kalasha, jasmine-lotus garland, full front/3/4/side regalia fidelity."""
    import myth_shakti as sh
    o = dict(o)
    v, facing = _resolve_view_facing(view, facing)
    hide_hand_weapon = _resolve_unarmed_hide_devi(unarmed, hide_hand_weapon, pose_dict, o)
    pd_arms, em, v, facing = _apply_universal_pose_args(o, em, v, facing, pose_dict=pose_dict, viseme=viseme, blink=blink)
    if arm_overrides is None and "arm_overrides" in o:
        arm_overrides = o.pop("arm_overrides")
    ganga_base_spec = dict(
        skin="#f6d5ac",
        sari="#f4efe4",
        pallu="#f4efe4",
        blouse="#2e7a62",
        crown="#f2c14e",
        crown_style="karanda_makuta",
        hair="#221916",
        hairstyle="long",
        face="oval",
        eyes="almond",
        nose="classic",
        persona="lakshmi",
        gem="#2e7a62",
        garland=("#faf0dc", "#f2a6c0"),
        pallu_side="L",
        pattern="buttas",
        accent="#f6d878",
        border="wide",
        border_col="#d49b2a",
        arms=[
            ("kalasha", 26, 94, 0, "fist", dict(hold_angle=-8)),
            (None, 24, 34, 0, "open", {}),
            ("padma_d", 68, 142, -12, "fist", dict(hold_angle=-12, back=True)),
            ("padma_d", 68, 142, -12, "fist", dict(hold_angle=12, back=True)),
        ],
    )
    base_arms = [_spec_item_to_arm(i, x) for i, x in enumerate(ganga_base_spec["arms"])]
    pose_arms = _extract_front_pose(front_pose, front_pose_phase, o, v)
    resolved = base_arms
    if pose_arms is not None:
        resolved = _transfer_pose_arms(resolved, pose_arms, primary_indices=(0, 1), replace_arms=False, tilt=o.get("tilt", 0.0) or 0.0)
    if pd_arms is not None:
        resolved = _transfer_pose_arms(resolved, pd_arms, primary_indices=(0, 1), replace_arms=False, tilt=o.get("tilt", 0.0) or 0.0)
    if arms is not None:
        resolved = _transfer_pose_arms(resolved, arms, primary_indices=(0, 1), replace_arms=replace_arms, tilt=o.get("tilt", 0.0) or 0.0)
    if arm_overrides is not None:
        resolved = _transfer_pose_arms(resolved, arm_overrides, primary_indices=(0, 1), replace_arms=False, tilt=o.get("tilt", 0.0) or 0.0)
    if hide_hand_weapon:
        resolved = _apply_hide_hand_weapon(resolved, hide_hand_weapon)
    if _is_all_hide_devi(hide_hand_weapon):
        o["hide_hand_weapon"] = "all"
    o.pop("unarmed", None)
    has_custom = any(x is not None for x in (pose_arms, pd_arms, arms, arm_overrides))
    resolved = _refine_devi_arm_fan(resolved, "lakshmi", v, has_custom=has_custom)
    spec = _apply_auto_blouse_pairing(dict(ganga_base_spec, arms=[_arm_to_shakti_spec(a) for a in resolved]), o)
    F = sh.devi_base(uid, spec, em=em, view=v, facing=facing, halo=halo, aura=aura, **o)
    _enhance_devi_drape_and_anatomy(F, spec, deity="ganga")
    return F



def sati(uid=None, em="determined", arms=None, view="front", facing=None, pose="stand", halo=True, front_pose=None, front_pose_phase=0.5, arm_overrides=None, replace_arms=False, pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, unarmed=False, aura=None, **o):
    """Sati (Dakshayani / Adi Shakti incarnation): daughter of Daksha & consort of Shiva.
    Royal crimson-vermilion & antique-gold Banarasi/Kanchipuram zari sari, fitted blouse, ornate kamarbandh,
    layered gold necklaces, jhumka earrings, sacred bindi + kumkum, karanda-mukuta with jasmine/lotus garland.
    Supports determined, angry/wrathful, sad/karuna, serene, and dhyana (closed-eye meditation),
    plus stand and padmasana seated poses across front, 3/4, and side views."""
    import myth_shakti as sh
    if uid is None or not str(uid).strip():
        uid = f"sat_{next(_SATI_UID_SEQ)}"
    o = dict(o)
    v, facing = _resolve_view_facing(view, facing)
    hide_hand_weapon = _resolve_unarmed_hide_devi(unarmed, hide_hand_weapon, pose_dict, o)
    pd_arms, em, v, facing = _apply_universal_pose_args(o, em, v, facing, pose_dict=pose_dict, viseme=viseme, blink=blink)
    if arm_overrides is None and "arm_overrides" in o:
        arm_overrides = o.pop("arm_overrides")

    em_raw = str(em or "determined").strip().lower().replace("-", "_").replace(" ", "_")
    _em_map = {
        "determined": "stern",
        "veera": "stern",
        "resolved": "stern",
        "focused": "stern",
        "wrathful": "fierce",
        "fierce": "fierce",
        "raudra": "fierce",
        "fierce_raudra": "fierce",
        "angry": "angry",
        "furious": "angry",
        "rage": "angry",
        "karuna": "sad",
        "sad": "sad",
        "sorrowful": "sad",
        "grief": "sad",
        "dhyana": "meditative",
        "meditative": "meditative",
        "meditation": "meditative",
        "serene": "serene",
        "peaceful": "serene",
        "shanta": "serene",
    }
    em_resolved = _em_map.get(em_raw, em_raw)
    if em_raw in ("dhyana", "meditative", "meditation") and "blink" not in o:
        o["blink"] = 1.0

    pose_eff = o.pop("pose", pose)
    pose_norm = str(pose_eff or "stand").strip().lower().replace("-", "_").replace(" ", "_")
    is_seated = pose_norm in ("padmasana", "sukhasana", "seat", "seated", "lotus")
    o["pose"] = pose_eff

    default_arms = (
        [(None, 18, -48, 0, "dhyana", {}), (None, 18, -48, 0, "dhyana", {})]
        if is_seated
        else [("padma_d", 26, 98, 0, "fist", dict(hold_angle=-10)), (None, 24, 34, 0, "open", {})]
    )
    sati_base_spec = dict(
        skin="#f5cfa4",
        sari="#c62b2b",
        pallu="#c62b2b",
        blouse="#8c1c24",
        crown="#f2c14e",
        crown_style="karanda_makuta",
        hair="#221916",
        hairstyle="long",
        face="oval",
        eyes="almond",
        nose="classic",
        persona="lakshmi",
        gem="#2f8f6a",
        garland=("#faf0dc", "#e85d68"),
        pallu_side="L",
        pattern="buttas",
        accent="#f5d882",
        border="wide",
        border_col="#d49b2a",
        arms=default_arms,
    )
    base_arms = [_spec_item_to_arm(i, x) for i, x in enumerate(sati_base_spec["arms"])]
    pose_arms = _extract_front_pose(front_pose, front_pose_phase, o, v)
    resolved = base_arms
    if pose_arms is not None:
        resolved = _transfer_pose_arms(resolved, pose_arms, primary_indices=(0, 1), replace_arms=False, tilt=o.get("tilt", 0.0) or 0.0)
    if pd_arms is not None:
        resolved = _transfer_pose_arms(resolved, pd_arms, primary_indices=(0, 1), replace_arms=False, tilt=o.get("tilt", 0.0) or 0.0)
    if arms is not None:
        resolved = _transfer_pose_arms(resolved, arms, primary_indices=(0, 1), replace_arms=replace_arms, tilt=o.get("tilt", 0.0) or 0.0)
    if arm_overrides is not None:
        resolved = _transfer_pose_arms(resolved, arm_overrides, primary_indices=(0, 1), replace_arms=False, tilt=o.get("tilt", 0.0) or 0.0)
    if hide_hand_weapon:
        resolved = _apply_hide_hand_weapon(resolved, hide_hand_weapon)
    if _is_all_hide_devi(hide_hand_weapon):
        o["hide_hand_weapon"] = "all"
    o.pop("unarmed", None)
    spec = _apply_auto_blouse_pairing(dict(sati_base_spec, arms=[_arm_to_shakti_spec(a) for a in resolved]), o)
    F = sh.devi_base(uid, spec, em=em_resolved, view=v, facing=facing, halo=halo, aura=aura, **o)
    _enhance_devi_drape_and_anatomy(F, spec, deity="sati")
    return F

def _kali_expr(em):
    """Kali's own fierce expressions: heavy lowered brows, open mouth (tongue drawn separately), NO red anger squiggle"""
    import crayon_human as ch
    ch.EXPR.setdefault("kali_angry", dict(brow=("M446 704 Q488 704 532 748", "M548 748 Q592 704 634 704"), mouth="ah", eye=11))
    ch.EXPR.setdefault("kali_calm", dict(brow=("M452 716 Q490 700 528 724", "M552 724 Q590 700 628 716"), mouth="soft", eye=12, lid=.18))
    return {"angry": "kali_angry", "calm": "kali_calm"}.get(em, em)
def _kali_face(F):
    """sunken, red-rimmed eyes, sacred crimson third eye, and hollowed cheeks (replacing the shared pink blush) on the shared face layer"""
    import re
    f0 = F.layers["face"][0]
    hollow = '<path d="M432 790 Q470 806 492 860 Q446 850 432 790 Z M648 790 Q610 806 588 860 Q634 850 648 790 Z" fill="#121734" opacity=".46" stroke="none"/>'
    f0 = re.sub(r'<ellipse cx="462" cy="810"[^>]*blush[^>]*/>\s*<ellipse cx="618" cy="810"[^>]*blush[^>]*/>', hollow, f0, count=1)
    f0 = f0.replace('<circle cx="460" cy="810" r="28" fill="#ff8c8c" opacity=".45" stroke="none"/><circle cx="620" cy="810" r="28" fill="#ff8c8c" opacity=".45" stroke="none"/>', hollow)
    rim = "".join(f'<ellipse cx="{cx}" cy="752" rx="31" ry="20" fill="none" stroke="#141a38" stroke-width="10" opacity=".42"/><ellipse cx="{cx}" cy="752" rx="29" ry="18" fill="none" stroke="#d82834" stroke-width="3.8" opacity=".92"/>'
                   f'<path d="M{cx - 26} 770 Q{cx} 786 {cx + 26} 770" fill="none" stroke="#141a38" stroke-width="7" opacity=".42"/>' for cx in (492, 588))
    trinetra = '<path d="M532 692 Q540 662 548 692 Q540 720 532 692 Z" fill="#fff4e0" stroke="#7a121a" stroke-width="3.5"/><ellipse cx="540" cy="692" rx="4" ry="9" fill="#d8202c" stroke="none"/><circle cx="539" cy="688" r="2" fill="#ffd8a0" stroke="none"/>'
    F.layers["face"][0] = f0 + rim + trinetra
def _kali_face_view(F):
    """View-aligned Kali face for 3/4 and side views: stripped pink blush & default mouth/teeth blocks,
    hollowed cheeks, crimson eye-rims, sculpted upper-lash rims + iris-centered twin warm-ivory catchlights,
    fierce lowered brows, warm specular trinetra, crimson-plum lip rims, curved ivory fangs, and expressive curving crimson tongue."""
    import re
    v = F.view
    if F.layers.get("face"):
        f0 = F.layers["face"][0]
        f0 = re.sub(r'<ellipse[^>]*blush[^>]*/>', '', f0)
        # Strip default crayon_human 3/4 mouth & side teeth block so Kali's sculpted fangs/tongue sit cleanly with zero ghost mouth
        f0 = re.sub(r'<path d="M502 858[^>]*fill="#6e1622"[^>]*/>\s*<path d="M507 871[^>]*/>', '', f0)
        f0 = re.sub(r'<path d="M627 868[^>]*fill="#fffaf0"[^>]*/>\s*<path d="M626 878[^>]*/>', '', f0)
        F.layers["face"][0] = f0
    if v == "three_quarter":
        hollow = '<path d="M476 792 Q504 810 518 854 Q484 844 476 792 Z" fill="#121734" opacity=".46" stroke="none"/>'
        # Tight sclera-hugging crimson eye-rims (matching exact 3/4 sclera ry=9.6 with zero floating red oval gap)
        eye_rims = (
            '<ellipse cx="524.9" cy="752" rx="28.0" ry="11.8" fill="none" stroke="#141a38" stroke-width="6.5" opacity=".46"/>'
            '<ellipse cx="524.9" cy="752" rx="26.8" ry="10.4" fill="none" stroke="#d82834" stroke-width="3.2" opacity=".94"/>'
            '<ellipse cx="608.0" cy="752" rx="22.0" ry="11.6" fill="none" stroke="#141a38" stroke-width="6.0" opacity=".46"/>'
            '<ellipse cx="608.0" cy="752" rx="21.0" ry="10.2" fill="none" stroke="#d82834" stroke-width="3.0" opacity=".94"/>'
        )
        brows = (
            '<path d="M484 714 Q522 712 558 746 L554 755 Q520 726 482 726 Z" fill="#121734" opacity=".28" stroke="none"/>'
            '<path d="M484 712 Q522 710 558 744 L554 751 Q520 722 482 722 Z" fill="#0f0c18" stroke="#0f0c18" stroke-width="2"/>'
            '<path d="M582 744 Q608 712 634 712 L636 721 Q610 722 586 751 Z" fill="#0f0c18" stroke="#0f0c18" stroke-width="2"/>'
        )
        trinetra = (
            '<g transform="translate(566 692) scale(0.84 1) translate(-540 -692)">'
            '<path d="M529 692 Q540 658 551 692 Q540 724 529 692 Z" fill="none" stroke="#ffd8a0" stroke-width="2.2" opacity=".68"/>'
            '<path d="M532 692 Q540 662 548 692 Q540 720 532 692 Z" fill="#fff4e0" stroke="#7a121a" stroke-width="3.2"/>'
            '<ellipse cx="540" cy="692" rx="3.8" ry="8.5" fill="#d8202c" stroke="none"/>'
            '<circle cx="539" cy="688" r="2.1" fill="#ffd8a0" stroke="none"/></g>'
        )
        # Hug Kali 3/4 sclera (cx=524.9, cy=752, rx=26.5, ry=9.6; iris cx=528.9, cy=753.0 & cx=612.0, cy=753.0)
        lashes = (
            '<path d="M491.5 749.0 Q500.0 746.0 506.0 743.2 Q525.0 739.6 550.5 748.2 Q525.0 743.6 505.0 748.2 Q496.5 751.2 491.5 749.0 Z" fill="#180e24" stroke="none"/>'
            '<path d="M497.0 746.8 Q490.5 742.5 486.5 738.0" fill="none" stroke="#180e24" stroke-width="2.0" stroke-linecap="round"/>'
            '<path d="M587.0 748.6 Q604.5 739.6 623.0 744.0 Q629.0 746.4 634.5 745.0 Q629.5 750.0 622.0 748.4 Q605.0 744.0 588.0 750.4 Z" fill="#180e24" stroke="none"/>'
            '<circle cx="525.8" cy="750.0" r="3.1" fill="#fff6e0" stroke="none"/>'
            '<circle cx="531.6" cy="756.2" r="1.6" fill="#fff0cf" opacity=".92" stroke="none"/>'
            '<circle cx="609.4" cy="750.0" r="2.7" fill="#fff6e0" stroke="none"/>'
            '<circle cx="614.2" cy="756.0" r="1.4" fill="#fff0cf" opacity=".90" stroke="none"/>'
        )
        # Sculpted snarling crimson-plum lips -> dark oral cavity -> sinuous curving crimson tongue -> dramatic curved ivory fangs!
        oral_bg = (
            '<path d="M532 868 Q550 854 570 860 Q589 854 606 868 Q601 904 570 912 Q538 904 532 868 Z" fill="#7a182c" stroke="#2a1220" stroke-width="3.6" stroke-linejoin="round"/>'
            '<path d="M538 870 Q554 862 570 865 Q586 862 600 870 Q595 899 570 906 Q543 899 538 870 Z" fill="#180a16" stroke="#2a1220" stroke-width="3.2"/>'
            '<path d="M536 866 Q552 857 570 861 Q588 857 603 866" fill="none" stroke="#c83848" stroke-width="2.4" opacity=".82" stroke-linecap="round"/>'
        )
        tongue = (
            '<path d="M551 881 Q544 928 564 962 Q574 972 582 958 Q597 928 589 879 Q570 890 551 881 Z" fill="#c8242e" stroke="#2a1220" stroke-width="4.4" stroke-linejoin="round"/>'
            '<path d="M570 887 Q571 924 572 956" fill="none" stroke="#7e1218" stroke-width="3.2" opacity=".82" stroke-linecap="round"/>'
            '<path d="M558 893 Q556 924 567 948" fill="none" stroke="#f2887a" stroke-width="3.0" opacity=".88" stroke-linecap="round"/>'
            '<path d="M562 900 Q561 916 565 930" fill="none" stroke="#ffd8c4" stroke-width="1.5" opacity=".76" stroke-linecap="round"/>'
        )
        fangs = (
            '<path d="M540 869 Q544 892 552 905 Q558 890 561 869 Z M598 869 Q594 892 586 905 Q580 890 577 869 Z" fill="#fff6e0" stroke="#2a1220" stroke-width="3.0" stroke-linejoin="round"/>'
            '<path d="M544 872 Q547 886 552 897 M594 872 Q591 886 586 897" fill="none" stroke="#fffaf0" stroke-width="1.9" opacity=".92" stroke-linecap="round"/>'
            '<path d="M544 899 Q549 886 554 882 Q557 889 558 900 Z M594 899 Q589 886 584 882 Q581 889 580 900 Z" fill="#faf0dc" stroke="#2a1220" stroke-width="2.2" stroke-linejoin="round"/>'
        )
        F.add("face", F._mirror(hollow + eye_rims + lashes + brows + trinetra + oral_bg + tongue + fangs))
    elif v == "side":
        hm = F._head_metrics_side()
        fx = hm["brow_x"] - 14.0
        mx = hm["jaw_x"] + 2.0
        ex, ey = hm["eye_x"], hm["eye_y"]
        hollow = f'<path d="M{ex - 30:.1f} 790 Q{ex - 6:.1f} 808 {ex + 4:.1f} 848 Q{ex - 26:.1f} 838 {ex - 30:.1f} 790 Z" fill="#121734" opacity=".46" stroke="none"/>'
        # Contour-hugging profile crimson eye-rim matching exact Kali side sclera (never jutting onto nose bridge!)
        eye_rim = (
            f'<path d="M{ex - 21.5:.1f} {ey + 1.5:.1f} Q{ex - 1.0:.1f} {ey - 13.8:.1f} {ex + 16.0:.1f} {ey - 5.6:.1f} Q{ex + 18.8:.1f} {ey + 0.8:.1f} {ex + 12.6:.1f} {ey + 6.8:.1f} Q{ex - 2.5:.1f} {ey + 10.6:.1f} {ex - 21.5:.1f} {ey + 1.5:.1f} Z" fill="none" stroke="#141a38" stroke-width="6.2" opacity=".48" stroke-linejoin="round"/>'
            f'<path d="M{ex - 20.5:.1f} {ey + 1.5:.1f} Q{ex - 1.0:.1f} {ey - 12.8:.1f} {ex + 15.4:.1f} {ey - 5.2:.1f} Q{ex + 18.0:.1f} {ey + 0.8:.1f} {ex + 12.0:.1f} {ey + 6.4:.1f} Q{ex - 2.5:.1f} {ey + 9.8:.1f} {ex - 20.5:.1f} {ey + 1.5:.1f} Z" fill="none" stroke="#d82834" stroke-width="3.0" opacity=".94" stroke-linejoin="round"/>'
        )
        brow = (
            f'<path d="M{ex - 28:.1f} 716 Q{ex + 2:.1f} 718 {hm["brow_x"] + 2:.1f} 738 '
            f'L{hm["brow_x"] - 2:.1f} 747 Q{ex:.1f} 730 {ex - 30:.1f} 727 Z" fill="#121734" opacity=".28" stroke="none"/>'
            f'<path d="M{ex - 28:.1f} 714 Q{ex + 2:.1f} 716 {hm["brow_x"] + 2:.1f} 736 '
            f'L{hm["brow_x"] - 2:.1f} 743 Q{ex:.1f} 726 {ex - 30:.1f} 723 Z" fill="#0f0c18" stroke="#0f0c18" stroke-width="2"/>'
        )
        trinetra = (
            f'<g transform="translate({fx:.1f} 692) scale(0.54 1) translate(-540 -692)">'
            '<path d="M529 692 Q540 658 551 692 Q540 724 529 692 Z" fill="none" stroke="#ffd8a0" stroke-width="2.4" opacity=".72"/>'
            '<path d="M532 692 Q540 662 548 692 Q540 720 532 692 Z" fill="#fff4e0" stroke="#7a121a" stroke-width="3.2"/>'
            '<ellipse cx="540" cy="692" rx="3.8" ry="8.5" fill="#d8202c" stroke="none"/>'
            '<circle cx="539" cy="688" r="2.1" fill="#ffd8a0" stroke="none"/></g>'
        )
        # Hug exact Kali side sclera quadratic (M ex-19.6 ey+1.5 Q ex-1.0 ey-12.0 ex+15.1 ey-5.3)
        lash_s = (
            f'<path d="M{ex - 23.0:.1f} {ey + 1.4:.1f} Q{ex - 1.0:.1f} {ey - 14.2:.1f} {ex + 16.2:.1f} {ey - 5.6:.1f} Q{ex + 15.2:.1f} {ey - 3.8:.1f} {ex + 14.2:.1f} {ey - 4.4:.1f} Q{ex - 1.0:.1f} {ey - 10.2:.1f} {ex - 19.6:.1f} {ey + 1.8:.1f} Z" fill="#180e24" stroke="none"/>'
            f'<path d="M{ex - 19.0:.1f} {ey + 0.8:.1f} Q{ex - 24.5:.1f} {ey - 2.4:.1f} {ex - 27.2:.1f} {ey - 6.2:.1f}" fill="none" stroke="#180e24" stroke-width="2.0" stroke-linecap="round"/>'
            f'<circle cx="{ex + 9.6:.1f}" cy="{ey - 1.2:.1f}" r="2.8" fill="#fff6e0" stroke="none"/>'
            f'<circle cx="{ex + 12.2:.1f}" cy="{ey + 3.6:.1f}" r="1.4" fill="#fff0cf" opacity=".92" stroke="none"/>'
        )
        # Sculpted profile snarling crimson-plum lips -> curved oral cavity -> dynamic curving crimson tongue -> fierce curved ivory fangs!
        oral_bg = (
            f'<path d="M{mx - 33:.1f} 864 Q{mx - 12:.1f} 850 {mx + 7:.1f} 862 Q{mx + 5:.1f} 888 {mx - 4:.1f} 898 Q{mx - 22:.1f} 900 {mx - 34:.1f} 882 Z" fill="#7a182c" stroke="#2a1220" stroke-width="3.6" stroke-linejoin="round"/>'
            f'<path d="M{mx - 29:.1f} 866 Q{mx - 10:.1f} 856 {mx + 4:.1f} 865 Q{mx + 1:.1f} 886 {mx - 6:.1f} 893 Q{mx - 22:.1f} 894 {mx - 30:.1f} 880 Z" fill="#180a16" stroke="#2a1220" stroke-width="3.0"/>'
            f'<path d="M{mx - 30:.1f} 862 Q{mx - 10:.1f} 852 {mx + 5:.1f} 860" fill="none" stroke="#c83848" stroke-width="2.3" opacity=".82" stroke-linecap="round"/>'
        )
        tongue = (
            f'<path d="M{mx - 16:.1f} 874 Q{mx + 14:.1f} 876 {mx + 26:.1f} 908 Q{mx + 28:.1f} 934 {mx + 13:.1f} 942 Q{mx - 2:.1f} 930 {mx - 16:.1f} 887 Z" fill="#c8242e" stroke="#2a1220" stroke-width="4.2" stroke-linejoin="round"/>'
            f'<path d="M{mx - 4:.1f} 881 Q{mx + 14:.1f} 896 {mx + 16:.1f} 930" fill="none" stroke="#7e1218" stroke-width="2.8" opacity=".80" stroke-linecap="round"/>'
            f'<path d="M{mx + 3:.1f} 880 Q{mx + 18:.1f} 894 {mx + 19:.1f} 920" fill="none" stroke="#f2887a" stroke-width="2.7" opacity=".88" stroke-linecap="round"/>'
            f'<path d="M{mx + 7:.1f} 886 Q{mx + 16:.1f} 896 {mx + 17:.1f} 910" fill="none" stroke="#ffd8c4" stroke-width="1.4" opacity=".76" stroke-linecap="round"/>'
        )
        fangs = (
            f'<path d="M{mx - 14:.1f} 862 Q{mx - 8:.1f} 886 {mx - 1:.1f} 898 Q{mx + 3.5:.1f} 884 {mx + 2.5:.1f} 864 Z" fill="#fff6e0" stroke="#2a1220" stroke-width="2.8" stroke-linejoin="round"/>'
            f'<path d="M{mx - 9:.1f} 865 Q{mx - 5.5:.1f} 880 {mx - 2.0:.1f} 891" fill="none" stroke="#fffaf0" stroke-width="1.7" opacity=".92" stroke-linecap="round"/>'
            f'<path d="M{mx - 26:.1f} 864 Q{mx - 21:.1f} 880 {mx - 17:.1f} 889 Q{mx - 13.5:.1f} 879 {mx - 14:.1f} 863 Z" fill="#fff6e0" stroke="#2a1220" stroke-width="2.5" stroke-linejoin="round"/>'
            f'<path d="M{mx - 22:.1f} 893 Q{mx - 17:.1f} 881 {mx - 15:.1f} 877 Q{mx - 12:.1f} 884 {mx - 11:.1f} 893 Z" fill="#faf0dc" stroke="#2a1220" stroke-width="2.1" stroke-linejoin="round"/>'
        )
        F.add("face", F._mirror(hollow + eye_rim + lash_s + brow + trinetra + oral_bg + tongue + fangs))

def kali(uid="kl", em="angry", arms=None, view="front", facing=None, front_pose=None, front_pose_phase=0.5, arm_overrides=None, replace_arms=False, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, side_combat_fan=None, unarmed=False, halo=True, aura=None, **o):
    """Kali / Chamunda: dark blue-black, gaunt, wild flowing hair, tiger-hide bodice and skirt, skull-girdle, long skull necklace, lolling red tongue, four arms.
    Supports all-weapon multi-arm combat_combo, manual arm_swings, pose_dict, hide_hand_weapon, blink, viseme, front_pose, and arm_overrides."""
    o = dict(o)
    v, facing = _resolve_view_facing(view, facing)
    hide_hand_weapon = _resolve_unarmed_hide_devi(unarmed, hide_hand_weapon, pose_dict, o)
    pd_arms, em, v, facing = _apply_universal_pose_args(o, em, v, facing, pose_dict=pose_dict, viseme=viseme, blink=blink)
    if arm_overrides is None and "arm_overrides" in o:
        arm_overrides = o.pop("arm_overrides")
    show_halo = (halo if aura is None else aura)
    stance = o.get("stance", "stand")
    canon_arms = [Arm("L", 30, 18, hand="fist", hold="khadga", hold_angle=-16),
                  Arm("R", 32, 92, hand="open", hold="kapala", hold_dx=40, hold_dy=-10),
                  Arm("L", 74, 162, hand="fist", hold="rakshasa_head", dy=-14, back=True),
                  Arm("R", 74, 162, hand="fist", hold="khatvanga", dy=-14, hold_angle=8, back=True)]
    pose_arms = _extract_front_pose(front_pose, front_pose_phase, o, v)
    tilt_val = o.get("tilt", 0.0) or 0.0
    resolved = canon_arms
    if pose_arms is not None:
        resolved = _transfer_pose_arms(resolved, pose_arms, primary_indices=(0, 1), replace_arms=False, secondary_boost=1.0, tilt=tilt_val)
    if pd_arms is not None:
        resolved = _transfer_pose_arms(resolved, pd_arms, primary_indices=(0, 1), replace_arms=False, secondary_boost=0.85, tilt=tilt_val)
    if arms is not None:
        resolved = _transfer_pose_arms(resolved, arms, primary_indices=(0, 1), replace_arms=replace_arms, secondary_boost=0.85, tilt=tilt_val)
    if arm_overrides is not None:
        resolved = _transfer_pose_arms(resolved, arm_overrides, primary_indices=(0, 1), replace_arms=False, secondary_boost=0.5, tilt=tilt_val)
    if hide_hand_weapon:
        resolved = _apply_hide_hand_weapon(resolved, hide_hand_weapon)

    is_side_combat = (v == "side") and (combat_combo is not None or front_pose is not None or stance == "battle")
    use_side_fan = bool(is_side_combat) if side_combat_fan is None else bool(side_combat_fan)
    ext_fx = None
    if combat_combo is not None or arm_swings is not None:
        resolved, ext_fx = _delegate_multi_arm_combat(
            resolved, combat_combo, combat_phase, arm_swings, v, facing, "kali", o,
            sw=113.4, hide_hand_weapon=hide_hand_weapon, side_combat_fan=use_side_fan,
        )
        if hide_hand_weapon:
            resolved = _apply_hide_hand_weapon(resolved, hide_hand_weapon)
    elif v == "side" and use_side_fan:
        try:
            import multi_arm_combat as _mac
            fan_fn = getattr(_mac, "apply_side_combat_fan", None)
            if callable(fan_fn):
                resolved = fan_fn(resolved, facing=facing, phase=front_pose_phase if front_pose is not None else combat_phase, sw=113.4)
                if hide_hand_weapon:
                    resolved = _apply_hide_hand_weapon(resolved, hide_hand_weapon)
        except Exception:
            pass

    if _is_all_hide_devi(hide_hand_weapon):
        o["hide_hand_weapon"] = "all"
    o.pop("unarmed", None)
    _expr_ov = o.pop("expression", None)
    _kali_eff_expr = _expr_ov if _expr_ov is not None else (_kali_expr(em) if v == "front" else _noanger(em))
    F = Figure(uid, gender="female", pose=o.pop("pose", "stand"), skin=KALI_SK, hair="long", hair_color="#0f0c18", lower="none", build=.9, face="long",
               jewelry=("earrings", "regal_arms"), expression=_kali_eff_expr, arms=resolved, view=v, facing=facing, **o)
    import myth_shakti as _sh
    _sh._shade_back_arms(F)
    if v == "front":
        _kali_face(F)
    else:
        _kali_face_view(F)
    if show_halo:
        _sh.aura(F, "flame", "#3a0e24", "#9e1c28", "#1d0a1a")
    if v != "front":
        # Multi-view (3/4 & side) Kali: wild flowing hair tendrils, clipped organic tiger-hide bodice/skirt,
        # rich curved U-shaped/draped mundamala skull garland, and ornate gold keyura armlets & bangles.
        import random
        bm = F._body_metrics_side()
        xl_w = (bm["bx_lum"] + bm["bx_hip"]) * 0.5 - 4.0
        xr0 = max(bm["hip_x"], bm["waist_x"]) + 6.0
        cx_f = bm["chest_x"]
        nk_b, nk_f = bm["nk_b"], bm["nk_f"]
        v_tag = "tq" if v == "three_quarter" else "sd"

        # 1. Wild flowing hair strands: organic cascading silhouette + 5 dynamic dark S-curve tendrils
        wild_s = (
            '<path d="M468 626 Q388 730 356 930 Q332 1100 358 1268 Q410 1236 462 1252 Q462 1060 482 878 Q496 736 468 626 Z" fill="#0f0c18" stroke-width="7"/>'
        )
        if v == "three_quarter":
            tendrils = [
                # (x0, y0, x1, y1, x2, y2, x3, y3, x4, y4, w)
                (442, 650, 294, 804, 248, 1006, 206, 1196, 232, 1344, 26),
                (454, 666, 330, 842, 286, 1054, 252, 1252, 282, 1408, 30),
                (468, 682, 368, 886, 334, 1100, 310, 1296, 340, 1442, 28),
                (484, 704, 412, 910, 388, 1112, 372, 1292, 402, 1412, 24),
                # Far-side windswept temple lock peeking behind right shoulder in 3/4 view
                (594, 654, 662, 826, 680, 1028, 702, 1218, 676, 1356, 22),
            ]
        else:
            tendrils = [
                (432, 636, 272, 772, 228, 950, 194, 1116, 218, 1244, 22),
                (444, 652, 298, 814, 256, 1018, 220, 1210, 248, 1360, 28),
                (456, 668, 334, 854, 294, 1066, 266, 1266, 296, 1418, 30),
                (470, 686, 374, 892, 342, 1106, 320, 1304, 348, 1442, 26),
                (486, 708, 416, 916, 392, 1118, 378, 1296, 406, 1408, 22),
            ]
        for ti, (x0, y0, x1, y1, x2, y2, x3, y3, x4, y4, w0) in enumerate(tendrils):
            sg_t = 1 if x4 > x0 else -1
            d_t = (
                f"M{x0} {y0} Q{x1} {y1} {x2} {y2} Q{x3} {y3} {x4} {y4} "
                f"Q{x3 - sg_t * w0 * 1.15:.0f} {y3 - 20} {x2 - sg_t * w0 * 1.35:.0f} {y2 - 14} "
                f"Q{x1 - sg_t * w0 * 1.2:.0f} {y1 + 22} {x0 - sg_t * 22} {y0 + 34} Z"
            )
            hl_t = (
                f"M{x0 - sg_t * 6} {y0 + 18} Q{x1 - sg_t * 10} {y1 + 10} {x2 - sg_t * 10} {y2} "
                f"Q{x3 - sg_t * 12} {y3 - 8} {x4 - sg_t * 8} {y4 - 36}"
            )
            wild_s += (
                f'<path d="{d_t}" fill="#0f0c18" stroke-width="5.8"/>'
                f'<path d="{hl_t}" fill="none" stroke="#4c4e82" stroke-width="3.6" opacity=".68" stroke-linecap="round"/>'
            )
        F.add("backhair", F._mirror(wild_s))

        # 2. Clipped organic tiger-hide bodice & lower skirt with rich dark tiger stripes
        tg, tgd, tgl, bk = "#d9902e", "#b8701c", "#efb458", "#2a180a"

        def _hide_view(path_d, x0, y0, x1, y1, seed, suffix, density=2100):
            r = random.Random(seed)
            cid = f"{F.uid}_hide_{v_tag}_{suffix}_{seed}"
            st = ""
            n_st = max(7, int((x1 - x0) * (y1 - y0) / density))
            for _ in range(n_st):
                sx_i = r.uniform(x0, x1)
                sy_i = r.uniform(y0, y1)
                L = r.uniform(28, 58)
                sg = r.choice((-1, 1))
                st += (
                    f'<path d="M{sx_i:.0f} {sy_i:.0f} '
                    f'q{sg * 13} {L * 0.5:.0f} {sg * -2} {L:.0f} '
                    f'q{sg * -8} {-L * 0.5:.0f} {sg * 2 - 2} {-L:.0f} Z" '
                    f'fill="{bk}" opacity=".86"/>'
                )
            return (
                f'<clipPath id="{cid}"><path d="{path_d}"/></clipPath>'
                f'<path d="{path_d}" fill="{tg}" stroke-width="7"/>'
                f'<g clip-path="url(#{cid})" stroke="none">'
                f'<path d="{path_d}" fill="{tgl}" opacity=".34" transform="translate(-8 -10)"/>'
                f'<rect x="{x0:.0f}" y="{y1 - 46:.0f}" width="{x1 - x0:.0f}" height="56" fill="{tgd}" opacity=".48"/>'
                f'{st}</g>'
                f'<path d="{path_d}" fill="none" stroke-width="7"/>'
            )

        _bx_r = bm["waist_x"] + 4.0
        _bx_l = bm["bx_lum"] - 6.0
        _bw = _bx_r - _bx_l
        bod_s = (
            f"M{bm['bx_sh'] + 10:.0f} 954 Q{(bm['bx_sh'] + cx_f) * 0.5:.0f} 934 {cx_f - 6:.0f} 964 "
            f"Q{cx_f + 10:.0f} 1020 {_bx_r:.0f} 1072 "
            f"L{_bx_l + _bw * 0.84:.0f} 1090 L{_bx_l + _bw * 0.68:.0f} 1066 "
            f"L{_bx_l + _bw * 0.50:.0f} 1092 L{_bx_l + _bw * 0.32:.0f} 1066 "
            f"L{_bx_l + _bw * 0.16:.0f} 1088 L{_bx_l:.0f} 1072 "
            f"Q{bm['bx_mid'] - 8:.0f} 1016 {bm['bx_sh'] + 10:.0f} 954 Z"
        )
        bod_accents = (
            f'<path d="M{bm["bx_sh"] + 16:.0f} 954 Q{(bm["bx_sh"] + cx_f) * 0.5:.0f} 938 {cx_f - 10:.0f} 962" fill="none" stroke="{tgl}" stroke-width="5.5" opacity=".82" stroke-linecap="round"/>'
            f'<path d="M{bm["bx_sh"] + 10:.0f} 956 Q{bm["bx_mid"] + 2:.0f} 1008 {bm["bx_mid"] + 18:.0f} 1044" fill="none" stroke="#181f3e" stroke-width="4.5" opacity=".48" stroke-linecap="round"/>'
            f'<path d="M{bm["bx_sh"] + 12:.0f} 944 Q{(bm["bx_sh"] + cx_f) * 0.5:.0f} 926 {cx_f - 14:.0f} 944" fill="none" stroke="#f2a27c" stroke-width="3.6" opacity=".52" stroke-linecap="round"/>'
        )
        F.add("upper", F._mirror(_hide_view(bod_s, bm["bx_mid"] - 4, 938, cx_f + 10, 1080, 11, "bod", density=1900) + bod_accents))

        w_sk = xr0 - xl_w
        sk_s = (
            f"M{xl_w:.0f} 1266 Q{(xl_w + xr0) * 0.5:.0f} 1294 {xr0:.0f} 1266 "
            f"Q{xr0 + 28:.0f} 1380 {xr0 + 18:.0f} 1474 "
            f"L{xl_w + w_sk * 0.84:.0f} 1450 L{xl_w + w_sk * 0.66:.0f} 1492 "
            f"L{xl_w + w_sk * 0.48:.0f} 1456 L{xl_w + w_sk * 0.28:.0f} 1496 "
            f"L{xl_w + w_sk * 0.10:.0f} 1454 L{xl_w - 14:.0f} 1476 "
            f"Q{bm['bx_hip'] - 24:.0f} 1370 {xl_w:.0f} 1266 Z"
        )
        tail_s = (
            f'<path d="M{xl_w - 8:.0f} 1330 Q{xl_w - 58:.0f} 1404 {xl_w - 30:.0f} 1514 '
            f'Q{xl_w - 18:.0f} 1532 {xl_w - 10:.0f} 1512 Q{xl_w - 28:.0f} 1420 {xl_w - 2:.0f} 1368 Z" fill="{tg}" stroke-width="6.5"/>'
            f'<path d="M{xl_w - 26:.0f} 1474 q-8 -7 -12 5 M{xl_w - 20:.0f} 1434 q-10 -6 -14 5" stroke="{bk}" stroke-width="5.5" fill="none" stroke-linecap="round"/>'
        )
        skull_ink = "#2e1f18"
        skull_fill = "#f4e8ce"
        gird_s = (
            f'<path d="M{xl_w - 2:.0f} 1236 Q{(xl_w + xr0) * 0.5:.0f} 1264 {xr0 + 2:.0f} 1238 '
            f'L{xr0:.0f} 1276 Q{(xl_w + xr0) * 0.5:.0f} 1300 {xl_w - 2:.0f} 1274 Z" fill="#9c2a24" stroke-width="6.5"/>'
            f'<path d="M{xl_w + 2:.0f} 1242 Q{(xl_w + xr0) * 0.5:.0f} 1268 {xr0 - 2:.0f} 1244" fill="none" stroke="{GOLD}" stroke-width="3.0" opacity=".86" stroke-linecap="round"/>'
            f'<path d="M{xl_w + 2:.0f} 1270 Q{(xl_w + xr0) * 0.5:.0f} 1294 {xr0 - 2:.0f} 1272" fill="none" stroke="{GOLD}" stroke-width="2.6" opacity=".82" stroke-linecap="round"/>'
            + "".join(
                f'<g transform="translate({xl_w + 18 + i * ((xr0 - xl_w - 30) / 4):.0f} {1260 + 8 * math.sin(i * 0.8):.0f})">'
                f'<ellipse rx="11.5" ry="12.5" fill="{skull_fill}" stroke="{skull_ink}" stroke-width="3.5"/>'
                f'<path d="M-7 -5 Q-6 -10 0 -11" fill="none" stroke="#faf0dc" stroke-width="2.2" opacity=".78" stroke-linecap="round"/>'
                f'<circle cx="-4" cy="-2" r="2.6" fill="{skull_ink}" stroke="none"/>'
                f'<circle cx="4" cy="-2" r="2.6" fill="{skull_ink}" stroke="none"/>'
                f'<path d="M-2 5 L0 2.5 L2 5 Z" fill="{skull_ink}" stroke="none"/>'
                f'<circle cx="0" cy="17" r="3.2" fill="{GOLD}" stroke="{skull_ink}" stroke-width="1.5"/></g>'
                for i in range(5)
            )
        )
        F.add("lower2", F._mirror(_hide_view(sk_s, xl_w - 22, 1266, xr0 + 26, 1500, 22, "sk", density=1950) + tail_s + gird_s))

        # 3. Rich curved U-shaped/draped mundamala skull garland
        def _kali_skull_v(x, y, r=16):
            return (
                f'<g transform="translate({x:.0f} {y:.0f})">'
                f'<ellipse rx="{r}" ry="{r + 2}" fill="{skull_fill}" stroke="{skull_ink}" stroke-width="4.2"/>'
                f'<path d="M{-r + 4} {-r * 0.45:.0f} Q{-r + 2} {-r * 0.92:.0f} 0 {-r - 0.5:.0f}" fill="none" stroke="#faf0dc" stroke-width="3.2" opacity=".75" stroke-linecap="round"/>'
                f'<ellipse cx="{-r * 0.36:.1f}" cy="-2" rx="{r * 0.23:.1f}" ry="{r * 0.28:.1f}" fill="{skull_ink}" stroke="none"/>'
                f'<ellipse cx="{r * 0.36:.1f}" cy="-2" rx="{r * 0.23:.1f}" ry="{r * 0.28:.1f}" fill="{skull_ink}" stroke="none"/>'
                f'<path d="M-2.8 6.5 L0 2.8 L2.8 6.5 Z" fill="{skull_ink}" stroke="none"/>'
                f'<path d="M{-r * 0.42:.1f} {r * 0.74:.1f} v4.5 M{-r * 0.14:.1f} {r * 0.80:.1f} v5 M{r * 0.14:.1f} {r * 0.80:.1f} v5 M{r * 0.42:.1f} {r * 0.74:.1f} v4.5" stroke="{skull_ink}" stroke-width="2.6" stroke-linecap="round"/></g>'
            )

        if v == "three_quarter":
            # Full curved U-drape looping from left neck across the chest/upper midriff and up to right neck
            pts_l = [_q((486, 904), (492, 1140), (558, 1152), t / 8) for t in range(9)]
            pts_r = [_q((558, 1152), (620, 1140), (608, 908), t / 8) for t in range(1, 9)]
            pts_u = pts_l + pts_r
            cord_u = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts_u)
            skull_pts = pts_u[1::2]
            skulls_u = "".join(
                _kali_skull_v(x, y + 5, 18 if i in (3, 4) else (16 if i in (2, 5) else 14))
                for i, (x, y) in enumerate(skull_pts)
            )
            hib_u = "".join(
                f'<g transform="translate({x:.0f} {y + 2:.0f})">'
                f'<path d="M-8.5 0 Q-4 -8 0 -3 Q4 -8 8.5 0 Q4 8 0 3 Q-4 8 -8.5 0 Z" fill="#c8242e" stroke="{skull_ink}" stroke-width="1.8"/>'
                f'<circle r="2.6" fill="{GOLD}" stroke="{skull_ink}" stroke-width="1.2"/></g>'
                for x, y in pts_u[2::2][:-1]
            )
            F.add("front", F._mirror(
                f'<path d="{cord_u}" fill="none" stroke="#5a2418" stroke-width="8.5" stroke-linecap="round"/>'
                f'<path d="{cord_u}" fill="none" stroke="#c0392b" stroke-width="3.6" stroke-linecap="round"/>'
                f'{hib_u}{skulls_u}'
            ))
        else:
            # Clean side-profile mundamala drape hugging the chest contour (no protruding air loop or overlapping skulls)
            pts_main = [_q((nk_b + 28, 922), (cx_f - 26, 1038), (cx_f - 16, 1154), t / 10) for t in range(11)]
            pts_far = [_q((cx_f - 16, 1154), (cx_f + 2, 1046), (nk_f + 2, 926), t / 8) for t in range(1, 9)]
            cord_m = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts_main)
            cord_f = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts_far)
            def _kali_hibiscus(hx, hy, r=7.5):
                return (
                    f'<g transform="translate({hx:.0f} {hy:.0f})">'
                    f'<path d="M{-r * 1.2:.1f} 0 Q{-r * 0.6:.1f} {-r * 1.15:.1f} 0 {-r * 0.4:.1f} Q{r * 0.6:.1f} {-r * 1.15:.1f} {r * 1.2:.1f} 0 Q{r * 0.6:.1f} {r * 1.1:.1f} 0 {r * 0.4:.1f} Q{-r * 0.6:.1f} {r * 1.1:.1f} {-r * 1.2:.1f} 0 Z" fill="#c8242e" stroke="{skull_ink}" stroke-width="1.8"/>'
                    f'<circle r="{r * 0.36:.1f}" fill="{GOLD}" stroke="{skull_ink}" stroke-width="1.2"/></g>'
                )
            sk_main = "".join(
                _kali_skull_v(x, y + 4, 17 if idx == 4 else (15 if idx >= 2 else 14))
                for idx, (x, y) in enumerate(pts_main[2::2])
            )
            hib_main = "".join(
                _kali_hibiscus(x, y + 2, 7.2)
                for x, y in pts_main[1::2][:4]
            )
            F.add("front", F._mirror(
                f'<path d="{cord_f}" fill="none" stroke="#5a2418" stroke-width="6.5" opacity=".72" stroke-linecap="round"/>'
                f'<path d="{cord_f}" fill="none" stroke="#c0392b" stroke-width="2.6" opacity=".72" stroke-linecap="round"/>'
                f'<path d="{cord_m}" fill="none" stroke="#5a2418" stroke-width="8" stroke-linecap="round"/>'
                f'<path d="{cord_m}" fill="none" stroke="#c0392b" stroke-width="3.4" stroke-linecap="round"/>'
                f'{hib_main}{sk_main}'
            ))

        # 4. Ornate gold keyura armlets, forearm kada, and stacked bangles on all 4 arms in 3/4 & side views
        fd = F.facing
        is_kid, b_eff = bm["is_kid"], bm["b_eff"]
        prof = (F.legs or {}).get("profile", 0)
        is_def_stand = (not prof and len(F.arms) == 2 and all(a.upper == 9 and a.fore == 5 and not a.hold for a in F.arms))
        for a in F.arms:
            is_far = (a.sd == fd) or a.back
            lay = "arms_back" if is_far else "arms"
            if v == "side":
                ul = a.ul * ((.78 if F.age == "infant" else .84) if is_kid else 1.0)
                fl = a.fl * ((.78 if F.age == "infant" else .84) if is_kid else 1.0)
                sx = 540 + (fd * (14 + 14 * bm["db"]) if is_far else -fd * (14 + 12 * bm["db"]))
                sy = 982 + a.dy
                if is_kid:
                    sy = 905 + (sy - 905) * 0.88
                if is_def_stand:
                    u_ang = 12.0 if is_far else -7.0
                    f_ang = 26.0 if is_far else 11.0
                elif prof:
                    u_ang = (a.sd * a.upper) * fd
                    f_ang = u_ang + (22.0 if u_ang > 4.0 else 12.0)
                else:
                    u_ang = (a.sd * a.upper) * fd
                    raw_f = (a.sd * a.fore) * fd
                    if (a.sd * fd) < 0 and a.fore > a.upper:
                        f_ang = min(u_ang - 6.0, raw_f)
                    else:
                        f_ang = max(u_ang + 6.0, raw_f)
                ex = sx + fd * ul * math.sin(math.radians(u_ang))
                ey = sy + ul * math.cos(math.radians(u_ang))
                wx = ex + fd * fl * math.sin(math.radians(f_ang))
                wy = ey + fl * math.cos(math.radians(f_ang))
                S, E, W = (sx, sy), (ex, ey), (wx, wy)
                cU = ((sx + ex) * .5 - fd * 10, (sy + ey) * .5)
                cF = ((ex + wx) * .5 - fd * 8, (ey + wy) * .5)
                sc_a = (0.42 + 0.58 * b_eff) * 0.86 * (0.90 if is_far else 1.0)
            else:
                sw_a = (F.sw * (0.72 if is_far else 0.94)) - (10 if is_kid else 6)
                _ul0, _fl0 = a.ul, a.fl
                if is_kid:
                    _af = .78 if F.age == "infant" else .84
                    a.ul, a.fl = _ul0 * _af, _fl0 * _af
                S, E, W = a.joints(sw_a)
                a.ul, a.fl = _ul0, _fl0
                if is_kid:
                    _dy_k = (905 + (S[1] - 905) * 0.88) - S[1]
                    S, E, W = (S[0], S[1] + _dy_k), (E[0], E[1] + _dy_k), (W[0], W[1] + _dy_k)
                sd = a.sd
                cU = ((S[0] + E[0]) * .5 + sd * 12, (S[1] + E[1]) * .5)
                cF = ((E[0] + W[0]) * .5 + sd * 8, (E[1] + W[1]) * .5)
                sc_a = (0.40 + 0.60 * b_eff) * (0.88 if is_far else 0.96)

            aU = math.degrees(math.atan2(E[1] - S[1], E[0] - S[0])) + 90
            aF = math.degrees(math.atan2(W[1] - E[1], W[0] - E[0])) + 90
            ux, uy = _q(S, cU, E, 0.44)
            keyura = (
                f'<g transform="translate({ux:.0f} {uy:.0f}) rotate({aU:.0f}) scale({sc_a:.2f})">'
                f'<path d="M-44 -15 Q0 -28 44 -15 L40 16 Q0 28 -40 16 Z" fill="{GOLD}" stroke-width="5.5"/>'
                f'<path d="M-36 -9 Q0 -20 36 -9" fill="none" stroke="#f7e6b2" stroke-width="3.8" opacity=".82"/>'
                f'<path d="M-26 17 l5 12 l5 -12 M-8 21 l5 12 l5 -12 M8 21 l5 12 l5 -12 M22 17 l5 12 l5 -12" fill="{GOLD}" stroke-width="3.6"/>'
                f'<path d="M-6 -18 L0 -31 L6 -18 Z" fill="{RED}" stroke-width="3.8"/>'
                f'<circle cy="0" r="8.2" fill="{RED}" stroke-width="3.8"/>'
                f'<circle cx="-23" cy="0" r="4.6" fill="#2f8f6a" stroke-width="2.8"/>'
                f'<circle cx="23" cy="0" r="4.6" fill="#2f8f6a" stroke-width="2.8"/></g>'
            )
            kx, ky = _q(E, cF, W, 0.28)
            kada = (
                f'<g transform="translate({kx:.0f} {ky:.0f}) rotate({aF:.0f}) scale({sc_a:.2f})">'
                f'<ellipse rx="31" ry="9.5" fill="{GOLD}" stroke-width="4.8"/>'
                f'<circle r="4.6" fill="{RED}" stroke-width="2.8"/></g>'
            )
            bangles = ""
            for tb, col_b in ((0.56, GOLD), (0.64, "#c0392b"), (0.72, GOLD), (0.79, "#c0392b")):
                bx_, by_ = _q(E, cF, W, tb)
                bangles += (
                    f'<g transform="translate({bx_:.0f} {by_:.0f}) rotate({aF:.0f}) scale({sc_a:.2f})">'
                    f'<ellipse rx="25" ry="7.5" fill="{col_b}" stroke-width="3.8"/></g>'
                )
            F.add(lay, keyura + kada + bangles)

        # 5. View-calibrated emaciated ribcage arcs on the bare midriff (3/4 & side)
        sk_k = KALI_SK
        rb_v = ""
        if v == "three_quarter":
            for i in range(5):
                y = 1094 + i * 27
                w_l = 96 - i * 5
                w_r = 62 - i * 4
                rb_v += (
                    f'<path d="M550 {y} Q{550 - w_l * 0.52:.0f} {y + 18 - i * 2} {550 - w_l:.0f} {y - 6}" fill="none" stroke="#10163a" stroke-width="{9 - i}" opacity=".94" stroke-linecap="round"/>'
                    f'<path d="M548 {y - 6} Q{550 - w_l * 0.52:.0f} {y + 11 - i * 2} {550 - w_l + 8:.0f} {y - 12}" fill="none" stroke="#8a9cd0" stroke-width="4.6" opacity=".88" stroke-linecap="round"/>'
                    f'<path d="M562 {y} Q{562 + w_r * 0.52:.0f} {y + 16 - i * 2} {562 + w_r:.0f} {y - 6}" fill="none" stroke="#10163a" stroke-width="{8.5 - i}" opacity=".90" stroke-linecap="round"/>'
                    f'<path d="M564 {y - 6} Q{562 + w_r * 0.52:.0f} {y + 10 - i * 2} {562 + w_r - 6:.0f} {y - 11}" fill="none" stroke="#8a9cd0" stroke-width="4.2" opacity=".84" stroke-linecap="round"/>'
                )
            rb_v += (
                f'<path d="M556 1086 V1208" stroke="{sk_k["shade"]}" stroke-width="6.5" opacity=".68"/>'
                f'<ellipse cx="556" cy="1222" rx="48" ry="22" fill="{sk_k["shade"]}" opacity=".48" stroke="none"/>'
                f'<circle cx="556" cy="1226" r="4.5" fill="{sk_k["shade"]}" stroke="none"/>'
            )
        else:
            for i in range(5):
                y = 1094 + i * 27
                x0 = bm["bx_mid"] + 16.0 + i * 3.0
                x1 = bm["waist_x"] - 6.0 - i * 2.0
                xm = (x0 + x1) * 0.5 + 8.0
                rb_v += (
                    f'<path d="M{x0:.1f} {y - 4} Q{xm:.1f} {y + 16 - i * 2} {x1:.1f} {y - 2}" fill="none" stroke="#10163a" stroke-width="{9 - i}" opacity=".92" stroke-linecap="round"/>'
                    f'<path d="M{x0 + 4:.1f} {y - 10} Q{xm:.1f} {y + 10 - i * 2} {x1 - 4:.1f} {y - 8}" fill="none" stroke="#8a9cd0" stroke-width="4.4" opacity=".85" stroke-linecap="round"/>'
                )
            rb_v += f'<ellipse cx="{bm["waist_x"] - 24:.1f}" cy="1218" rx="28" ry="20" fill="{sk_k["shade"]}" opacity=".45" stroke="none"/>'
        F.layers["upper"].insert(0, F._mirror(rb_v))

        if ext_fx:
            if ext_fx.get("back"):
                F.add("back", ext_fx["back"])
            if ext_fx.get("top"):
                F.add("top", ext_fx["top"])
        elif combat_combo is not None:
            _render_all_weapon_trails(F, resolved, canon_arms, combat_combo, combat_phase, deity="kali")
        _v80_upgrade_kali_martial_regalia(F)
        _enhance_kali_anatomy_and_regalia(F)
        return F
    # ---- wild untamed flowing hair: organic cascading midnight waves curving naturally from crown/temples (no boxy top corners)
    wild = (f'<path d="M430 676 Q388 790 364 960 Q340 1120 356 1280 Q440 1240 540 1254 Q640 1240 724 1280 Q740 1120 716 960 Q692 790 650 676 Q614 584 540 578 Q466 584 430 676 Z" fill="#0f0c18" stroke-width="7"/>')
    for sg in (-1, 1):
        # three layered flowing S-curve locks streaming outward and downward from the temples/ears
        locks_spec = [
            (618, 128, 760, 210, 960, 174, 1180, 250, 1340, 214, 34),
            (648, 136, 810, 256, 1020, 230, 1230, 304, 1410, 268, 28),
            (690, 140, 860, 280, 1070, 272, 1270, 336, 1445, 312, 22),
        ]
        for y0, x0, y1, x1, y2, x2, y3, x3, y4, x4, w0 in locks_spec:
            d = (f"M{540 + sg * (x0 - 26)} {y0} "
                 f"Q{540 + sg * x1} {y1} {540 + sg * x2} {y2} "
                 f"Q{540 + sg * x3} {y3} {540 + sg * x4} {y4} "
                 f"Q{540 + sg * (x3 - w0 * 1.4):.0f} {y3 - 26} {540 + sg * (x2 - w0 * 1.8):.0f} {y2 - 18} "
                 f"Q{540 + sg * (x1 - w0 * 1.6):.0f} {y1 + 24} {540 + sg * (x0 - 52)} {y0 + 36} Z")
            hl = f"M{540 + sg * (x0 - 16)} {y0 + 18} Q{540 + sg * (x1 - 16)} {y1 + 8} {540 + sg * (x2 - 14)} {y2} Q{540 + sg * (x3 - 18)} {y3 - 10} {540 + sg * (x4 - 14)} {y4 - 40}"
            wild += f'<path d="{d}" fill="#0f0c18" stroke-width="6"/><path d="{hl}" fill="none" stroke="#4c4e82" stroke-width="4" opacity=".68" stroke-linecap="round"/>'
    F.add("backhair", wild)
    # ---- tiger hide
    tg, tgd, tgl, bk = "#d9902e", "#b8701c", "#efb458", "#2a180a"
    def hide(path, x0, y0, x1, y1, seed):
        import random
        r = random.Random(seed); cid = f"{F.uid}_hide{seed}"; st = ""
        for _ in range(int((x1 - x0) * (y1 - y0) / 2600)):
            x = r.uniform(x0, x1); y = r.uniform(y0, y1); L = r.uniform(30, 64); sg = r.choice((-1, 1))
            st += f'<path d="M{x:.0f} {y:.0f} q{sg * 14} {L / 2:.0f} {sg * -2} {L:.0f} q{sg * -8} {-L / 2:.0f} {sg * 2 - 2} {-L:.0f} Z" fill="{bk}" opacity=".85"/>'
        return (f'<clipPath id="{cid}"><path d="{path}"/></clipPath><path d="{path}" fill="{tg}" stroke-width="8"/>'
                f'<g clip-path="url(#{cid})" stroke="none"><path d="{path}" fill="{tgl}" opacity=".35" transform="translate(-10 -12)"/><rect x="{x0}" y="{y1 - 50}" width="{x1 - x0}" height="60" fill="{tgd}" opacity=".5"/>{st}</g>')
    bod = "M404 960 Q420 930 470 944 Q540 970 610 944 Q660 930 676 960 L690 1066 L650 1088 L612 1062 L576 1094 L540 1064 L504 1094 L468 1062 L430 1088 L390 1066 Z"
    F.add("upper", hide(bod, 380, 930, 700, 1100, 1)
          + f'<path d="M404 960 Q420 930 470 944 Q540 970 610 944 Q660 930 676 960" fill="none" stroke="{tgl}" stroke-width="8"/>'
          + f'<path d="M406 964 Q418 1006 408 1050 M674 964 Q662 1006 672 1050" fill="none" stroke="#1a2144" stroke-width="4.8" opacity=".46" stroke-linecap="round"/>'
          + f'<path d="M414 944 Q444 928 474 938 M606 938 Q636 928 666 944" fill="none" stroke="#f2a27c" stroke-width="3.6" opacity=".52" stroke-linecap="round"/>')
    girdle = (f'<path d="M386 1236 Q540 1290 694 1236 L690 1282 Q540 1334 390 1282 Z" fill="#9c2a24" stroke-width="7"/>'
              + "".join(f'<g transform="translate({410 + i * 40} {1262 + 14 * math.sin(i * .78):.0f})"><ellipse rx="13" ry="14" fill="#efe6cf" stroke-width="4"/><circle cx="-5" cy="-2" r="3" fill="{INK}" stroke="none"/><circle cx="5" cy="-2" r="3" fill="{INK}" stroke="none"/></g>' for i in range(8)))
    skirt = "M388 1268 Q540 1320 692 1268 Q724 1380 716 1470 L698 1448 L680 1500 L650 1456 L620 1510 L590 1462 L560 1516 L530 1464 L500 1510 L470 1458 L440 1500 L412 1450 L388 1480 Q364 1380 388 1268 Z"
    tail = f'<path d="M700 1330 Q760 1400 730 1520 Q716 1540 706 1520 Q724 1420 690 1370 Z" fill="{tg}" stroke-width="7"/><path d="M716 1480 q10 -8 14 6 M708 1440 q12 -6 16 6" stroke="{bk}" stroke-width="6" fill="none"/>'
    F.add("lower2", hide(skirt, 372, 1268, 720, 1520, 2) + tail + girdle)
    # ---- long skull necklace (mundamala): loops the neck and hangs down the chest
    pts = [_q((470, 896), (480, 1130), (540, 1130), t / 10) for t in range(11)] + [_q((540, 1130), (600, 1130), (610, 896), t / 10) for t in range(1, 11)]
    cord = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
    skulls = ""
    for i, (x, y) in enumerate(pts[1::2]):
        r = 21 if i in (4, 5) else 18
        skulls += (f'<g transform="translate({x:.0f} {y + 6:.0f})"><ellipse rx="{r}" ry="{r + 2}" fill="#efe6cf" stroke-width="5"/><path d="M{-r + 4} {-r / 2:.0f} Q{-r + 2} {-r:.0f} 0 {-r - 1:.0f}" fill="none" stroke="#fffaf0" stroke-width="4" opacity=".7"/>'
                   f'<ellipse cx="{-r * .38:.0f}" cy="-2" rx="{r * .25:.0f}" ry="{r * .3:.0f}" fill="{INK}" stroke="none"/><ellipse cx="{r * .38:.0f}" cy="-2" rx="{r * .25:.0f}" ry="{r * .3:.0f}" fill="{INK}" stroke="none"/>'
                   f'<path d="M-3 7 L0 3 L3 7 Z" fill="{INK}" stroke="none"/><path d="M{-r * .45:.0f} {r * .8:.0f} v5 M{-r * .15:.0f} {r * .85:.0f} v6 M{r * .15:.0f} {r * .85:.0f} v6 M{r * .45:.0f} {r * .8:.0f} v5" stroke="{INK}" stroke-width="3"/></g>')
    F.add("front", f'<path d="{cord}" fill="none" stroke="#5a2418" stroke-width="9"/><path d="{cord}" fill="none" stroke="#c0392b" stroke-width="4"/>{skulls}')
    F.add("face", '<g transform="translate(0 15)"><path d="M520 868 l7 22 l7 -22 Z M560 868 l-7 22 l-7 -22 Z" fill="#fffaf0" stroke-width="3.5"/>'
          '<path d="M520 874 Q512 922 540 956 Q568 922 560 874 Q540 886 520 874 Z" fill="#c8242e" stroke-width="6"/><path d="M540 880 V946" stroke="#7e1218" stroke-width="4" opacity=".7"/>'
          '<path d="M526 886 Q522 920 534 940" fill="none" stroke="#ff8c80" stroke-width="4" opacity=".8"/><path d="M552 930 q6 14 -2 24" fill="none" stroke="#a82424" stroke-width="3.5" opacity=".7"/></g>')
    # emaciated ribcage (bare midriff between the hide bodice and the girdle): arcs with a light edge, hollow belly
    sk = KALI_SK; rb = ""
    for i in range(5):
        y = 1096 + i * 28; w = 112 - i * 5
        for sg in (-1, 1):
            rb += (f'<path d="M{540 + sg * 8} {y} Q{540 + sg * (w * .5):.0f} {y + 20 - i * 2} {540 + sg * w} {y - 6}" fill="none" stroke="#10163a" stroke-width="{10 - i}" opacity=".95" stroke-linecap="round"/>'
                   f'<path d="M{540 + sg * 10} {y - 7} Q{540 + sg * (w * .5):.0f} {y + 12 - i * 2} {540 + sg * (w - 8)} {y - 13}" fill="none" stroke="#8a9cd0" stroke-width="5" opacity=".9" stroke-linecap="round"/>')
    rb += (f'<path d="M540 1086 V1210" stroke="{sk["shade"]}" stroke-width="7" opacity=".7"/><ellipse cx="540" cy="1224" rx="58" ry="26" fill="{sk["shade"]}" opacity=".5" stroke="none"/><circle cx="540" cy="1228" r="5" fill="{sk["shade"]}" stroke="none"/>')
    F.layers["upper"].insert(0, rb)
    if ext_fx:
        if ext_fx.get("back"):
            F.add("back", ext_fx["back"])
        if ext_fx.get("top"):
            F.add("top", ext_fx["top"])
    elif combat_combo is not None:
        _render_all_weapon_trails(F, resolved, canon_arms, combat_combo, combat_phase, deity="kali")
    _v80_upgrade_kali_martial_regalia(F)
    _enhance_kali_anatomy_and_regalia(F)
    return F


def _noanger(em):
    """'angry' without the red anger-squiggle fx (it read as a stray red scribble on helmets)"""
    import crayon_human as ch
    if em == "angry":
        ch.EXPR.setdefault("asura_angry", {k: v for k, v in ch.EXPR["angry"].items() if k != "fx"}); return "asura_angry"
    return em

def _helm(style, bz, bd, bl, ir, rivets):
    """asura headgear (layer 'headwear', head coordinates: crown of head y~600, face x 422..658). Colours use the Raktabija armour hexes so myth_asura._recolor re-tints them."""
    CR, CRL = "#a8322a", "#e8736b"
    cheek = (f'<path d="M436 646 L422 752 Q442 778 456 748 L456 646 Z M644 646 L658 752 Q638 778 624 748 L624 646 Z" fill="{bz}" stroke-width="7"/>')
    dome = (f'<path d="M436 650 Q430 500 540 476 Q650 500 644 650 Q600 596 540 596 Q480 596 436 650 Z" fill="{bz}" stroke-width="8"/>'
            f'<path d="M444 628 Q540 566 636 628" fill="none" stroke="{bl}" stroke-width="8" opacity=".85"/><path d="M450 600 Q540 540 630 600 L636 626 Q540 568 444 626 Z" fill="{bd}" stroke-width="5"/>'
            f'<path d="M540 476 V598" stroke="{bd}" stroke-width="7"/>')
    nasal = f'<path d="M533 600 H547 V690 H533 Z" fill="{bd}" stroke-width="4"/>'
    if style == "crest":
        return (dome + f'<path d="M540 476 L528 400 Q592 416 572 508 Z" fill="{CR}" stroke-width="7"/><path d="M544 420 Q566 436 560 490" fill="none" stroke="{CRL}" stroke-width="5" opacity=".7"/>'
                + cheek + nasal + rivets([(540, 560), (480, 590), (600, 590), (448, 690), (632, 690)], 4))
    if style == "horned":      # Nishumbha: heavy bull-horn helm, short thick horns, plain plume
        horn = lambda sg: (f'<path d="M{540 + sg * 96} 560 Q{540 + sg * 190} 560 {540 + sg * 196} 468 Q{540 + sg * 198} 430 {540 + sg * 174} 400 Q{540 + sg * 168} 450 {540 + sg * 130} 480 Q{540 + sg * 96} 500 {540 + sg * 70} 520 Z" fill="{ir}" stroke-width="8"/>'
                           f'<path d="M{540 + sg * 112} 548 Q{540 + sg * 180} 540 {540 + sg * 184} 470 M{540 + sg * 130} 536 Q{540 + sg * 170} 520 {540 + sg * 176} 486" fill="none" stroke="{bl}" stroke-width="5" opacity=".7"/>'
                           f'<path d="M{540 + sg * 120} 560 q{sg * 16} -6 {sg * 22} -20 M{540 + sg * 134} 540 q{sg * 14} -4 {sg * 20} -18" fill="none" stroke="{bd}" stroke-width="5"/>')
        return (horn(-1) + horn(1) + dome + f'<path d="M520 482 Q540 440 560 482 Z" fill="{CR}" stroke-width="6"/>' + cheek + nasal + rivets([(480, 590), (600, 590), (448, 690), (632, 690)], 4))
    if style == "swept":       # Chanda: tall swept-back curved horns, high flaring plume, light cheek guards
        horn = lambda sg: (f'<path d="M{540 + sg * 92} 552 Q{540 + sg * 150} 520 {540 + sg * 150} 440 Q{540 + sg * 148} 360 {540 + sg * 188} 316 Q{540 + sg * 196} 386 {540 + sg * 186} 450 Q{540 + sg * 176} 540 {540 + sg * 112} 590 Z" fill="{ir}" stroke-width="8"/>'
                           f'<path d="M{540 + sg * 118} 540 Q{540 + sg * 164} 500 {540 + sg * 166} 430 Q{540 + sg * 168} 380 {540 + sg * 182} 340" fill="none" stroke="{bl}" stroke-width="5" opacity=".75"/>')
        plume = f'<path d="M540 480 Q500 400 560 330 Q548 400 590 440 Q600 470 568 500 Z" fill="{CR}" stroke-width="7"/><path d="M548 400 Q560 380 566 350" fill="none" stroke="{CRL}" stroke-width="5" opacity=".7"/>'
        thin = (f'<path d="M440 650 L436 730 Q454 744 470 724 L470 650 Z M640 650 L644 730 Q626 744 610 724 L610 650 Z" fill="{bz}" stroke-width="7"/>')
        return horn(-1) + horn(1) + dome + plume + thin + nasal + rivets([(540, 560), (480, 590), (600, 590)], 4)
    if style == "crown":       # Shumbha: tall golden royal crown of flame-leaf points on a jewelled circlet, plumes at the temples
        pts = "M436 636 L440 548 L474 586 L492 498 L518 566 L540 440 L562 566 L588 498 L606 586 L640 548 L644 636"
        pl = lambda sg: f'<path d="M{540 + sg * 110} 560 Q{540 + sg * 190} 520 {540 + sg * 176} 420 Q{540 + sg * 150} 480 {540 + sg * 104} 520 Z" fill="{CR}" stroke-width="7"/><path d="M{540 + sg * 120} 540 Q{540 + sg * 168} 500 {540 + sg * 168} 440" fill="none" stroke="{CRL}" stroke-width="5" opacity=".75"/>'
        return (pl(-1) + pl(1) + f'<path d="{pts} Q540 600 436 636 Z" fill="{bz}" stroke-width="8"/>'
                f'<path d="M452 612 L452 560 M490 596 L504 520 M540 590 V470 M590 596 L576 520 M628 612 L628 560" stroke="{bl}" stroke-width="6" opacity=".8" fill="none"/>'
                f'<path d="M434 650 Q540 596 646 650 L646 682 Q540 630 434 682 Z" fill="{bz}" stroke-width="8"/><path d="M440 660 Q540 606 640 660" fill="none" stroke="{bl}" stroke-width="5" opacity=".85"/>'
                f'<path d="M540 618 L552 642 L540 666 L528 642 Z" fill="#c0392b" stroke-width="5"/><circle cx="540" cy="520" r="11" fill="#5a2a8a" stroke-width="4"/>'
                + rivets([(470, 656), (500, 640), (580, 640), (610, 656)], 4) + f'<path d="M436 680 L430 740 Q448 754 462 730 L462 682 Z M644 680 L650 740 Q632 754 618 730 L618 682 Z" fill="{bz}" stroke-width="6"/>')
    if style == "skull":       # Munda: close skull-cap (his name = shaven head) with an ivory skull plate, studs, topknot bun
        return (f'<ellipse cx="540" cy="506" rx="34" ry="30" fill="#1c1418" stroke-width="7"/><path d="M516 486 Q540 470 564 486" fill="none" stroke="{ir}" stroke-width="5" opacity=".8"/><path d="M510 516 Q540 534 570 516" fill="none" stroke="{bl}" stroke-width="7"/>'
                f'<path d="M436 664 Q424 540 540 516 Q656 540 644 664 Q600 618 540 618 Q480 618 436 664 Z" fill="{bz}" stroke-width="8"/>'
                f'<path d="M448 636 Q540 576 632 636" fill="none" stroke="{bl}" stroke-width="7" opacity=".85"/><path d="M540 520 V620 M492 540 Q482 590 470 636 M588 540 Q598 590 610 636" fill="none" stroke="{bd}" stroke-width="6" opacity=".8"/>'
                f'<path d="M514 612 Q512 580 540 576 Q568 580 566 612 Q556 628 540 628 Q524 628 514 612 Z" fill="#efe6cf" stroke-width="6"/><circle cx="530" cy="598" r="6" fill="#2a1d3a" stroke="none"/><circle cx="550" cy="598" r="6" fill="#2a1d3a" stroke="none"/>'
                + rivets([(466, 600), (614, 600), (452, 650), (628, 650)], 4) + f'<path d="M438 664 L434 724 Q448 738 462 716 L462 664 Z M642 664 L646 724 Q632 738 618 716 L618 664 Z" fill="{bz}" stroke-width="6"/>')
    if style == "hooded":      # Dhumralochana: smoke-grey cloth hood and shoulder cowl, a tail of cloth blowing back
        fold = lambda sg: f'<path d="M{540 + sg * 88} 560 Q{540 + sg * 110} 640 {540 + sg * 96} 700 M{540 + sg * 60} 520 Q{540 + sg * 70} 600 {540 + sg * 62} 640" fill="none" stroke="{bd}" stroke-width="5" opacity=".7"/>'
        return (f'<path d="M600 520 Q690 470 700 400 Q640 430 590 470 Z" fill="{bz}" stroke-width="7"/>'
                f'<path d="M426 740 Q392 640 436 560 Q480 480 540 476 Q600 480 644 560 Q688 640 654 740 Q650 780 626 800 Q640 700 618 664 Q586 630 540 630 Q494 630 462 664 Q440 700 454 800 Q430 780 426 740 Z" fill="{bz}" stroke-width="8"/>'
                f'<path d="M458 656 Q540 604 622 656" fill="none" stroke="{bl}" stroke-width="7" opacity=".8"/>' + fold(-1) + fold(1)
                + f'<path d="M444 700 Q436 780 452 840 M636 700 Q644 780 628 840" fill="none" stroke="{bd}" stroke-width="5" opacity=".65"/>')
    if style == "cone":        # soldier: conical iron helm with spike, rim band, nasal bar and short cheek flaps
        return (f'<path d="M444 640 Q450 520 540 440 Q630 520 636 640 Q590 604 540 604 Q490 604 444 640 Z" fill="{bz}" stroke-width="8"/>'
                f'<path d="M448 626 Q540 576 632 626" fill="none" stroke="{bl}" stroke-width="7" opacity=".85"/><path d="M450 620 Q540 566 630 620 L634 644 Q540 592 446 644 Z" fill="{bd}" stroke-width="5"/>'
                f'<path d="M540 444 V604 M500 500 Q484 560 470 620 M580 500 Q596 560 610 620" fill="none" stroke="{bd}" stroke-width="5" opacity=".7"/><path d="M534 450 L540 404 L546 450 Z" fill="{ir}" stroke-width="5"/>'
                f'<path d="M446 650 L440 724 Q456 736 470 716 L470 650 Z M634 650 L640 724 Q624 736 610 716 L610 650 Z" fill="{bz}" stroke-width="6"/>' + nasal + rivets([(510, 560), (570, 560), (452, 690)], 4))
    if style == "cap":         # soldier: round iron cap with a rolled brim and a mail aventail over the neck
        side = lambda sg: (f'<path d="M{540 + sg * 112} 690 L{540 + sg * 118} 800 Q{540 + sg * 140} 830 {540 + sg * 160} 790 L{540 + sg * 164} 690 Z" fill="{bd}" stroke-width="7"/>'
                           + "".join(f'<circle cx="{540 + sg * (126 + 9 * (i % 3))}" cy="{706 + (i // 3) * 20}" r="3.8" fill="{ir}" stroke="none"/>' for i in range(15)))
        return (side(-1) + side(1)
                + f'<path d="M438 650 Q432 530 540 510 Q648 530 642 650 Q596 606 540 606 Q484 606 438 650 Z" fill="{bz}" stroke-width="8"/>'
                f'<path d="M434 646 Q540 590 646 646 L648 668 Q540 612 432 668 Z" fill="{bl}" stroke-width="6"/><path d="M450 600 Q540 540 630 600" fill="none" stroke="{bd}" stroke-width="5" opacity=".7"/>'
                + rivets([(492, 560), (588, 560), (540, 540), (448, 658), (632, 658)], 4) + nasal)
    return dome + cheek + nasal


def _raktabija_helm_view(F, style, bz, bd, bl, ir, rivets, view):
    """Anatomically contoured bronze war-helmet for Raktabija in three_quarter and side views (NEVER a generic golden Deva mukuta)."""
    CR, CRL = "#a8322a", "#e8736b"
    if style != "crest":
        raw = _helm(style, bz, bd, bl, ir, lambda pts, r=4.4: rivets(pts, r))
        if view == "side":
            return f'<g transform="translate(524 0) scale(.88 1) translate(-540 0)">{raw}</g>'
        return f'<g transform="translate(550 0) scale(.94 1) translate(-540 0)">{raw}</g>'

    if view == "three_quarter":
        # 3/4 crested bronze war-helmet: sculpted dome shifted toward facing side (+x), sweeping crimson plume,
        # 3/4 nasal bar along nose bridge (x~568), full near cheek-guard & foreshortened far cheek-guard
        plume = (
            f'<path d="M548 486 Q522 414 484 410 Q556 396 592 468 Q584 494 568 506 Z" fill="{CR}" stroke-width="7"/>'
            f'<path d="M510 426 Q556 426 578 474" fill="none" stroke="{CRL}" stroke-width="4.8" opacity=".78" stroke-linecap="round"/>'
        )
        dome = (
            f'<path d="M438 648 Q436 502 548 478 Q648 500 644 642 Q606 596 562 596 Q492 596 438 648 Z" fill="{bz}" stroke-width="7.8"/>'
            f'<path d="M446 626 Q552 566 638 622" fill="none" stroke="{bl}" stroke-width="7.5" opacity=".86"/>'
            f'<path d="M452 600 Q552 542 632 598 L638 622 Q552 568 446 624 Z" fill="{bd}" stroke-width="5"/>'
            f'<path d="M562 480 V598" stroke="{bd}" stroke-width="6.5"/>'
        )
        cheek_near = f'<path d="M438 646 L426 750 Q446 776 462 746 L464 644 Z" fill="{bz}" stroke-width="7"/>'
        cheek_far = f'<path d="M636 642 L648 738 Q634 758 622 734 L622 642 Z" fill="{bd}" stroke-width="6"/>'
        nasal = f'<path d="M558 596 H572 V684 H558 Z" fill="{bd}" stroke-width="4"/>'
        return plume + dome + cheek_near + cheek_far + nasal + rivets([(562, 560), (492, 590), (614, 588), (446, 692), (634, 686)], 4.2)

    # Side view: contoured profile bronze war-helmet seated on exact side cranium (occ_x=420, fore_x=627, top_y=598)
    hm = F._head_metrics_side()
    ox, fx, ty = hm["occ_x"], hm["fore_x"], hm["top_y"] + 5.0
    cx = (ox + fx) * 0.5
    # Dramatic swept crimson horsehair war-crest arching from forehead ridge back over the occiput
    plume = (
        f'<path d="M{cx + 58:.1f} {ty - 88:.1f} Q{cx - 6:.1f} {ty - 148:.1f} {ox - 24:.1f} {ty - 52:.1f} '
        f'Q{ox - 42:.1f} {ty + 22:.1f} {ox - 16:.1f} {ty + 78:.1f} Q{ox + 12:.1f} {ty + 26:.1f} {ox + 10:.1f} {ty - 24:.1f} '
        f'Q{cx - 18:.1f} {ty - 92:.1f} {cx + 42:.1f} {ty - 70:.1f} Z" fill="{CR}" stroke-width="7"/>'
        f'<path d="M{cx + 34:.1f} {ty - 94:.1f} Q{cx - 14:.1f} {ty - 118:.1f} {ox - 14:.1f} {ty - 32:.1f} Q{ox - 22:.1f} {ty + 18:.1f} {ox - 10:.1f} {ty + 54:.1f}" '
        f'fill="none" stroke="{CRL}" stroke-width="4.5" opacity=".76" stroke-linecap="round"/>'
    )
    # Bronze crest holder ridge + contoured dome wrapping occiput to brow
    dome = (
        f'<path d="M{ox - 6:.1f} {ty + 106:.1f} Q{ox - 14:.1f} {ty - 4:.1f} {cx + 6:.1f} {ty - 84:.1f} '
        f'Q{fx - 8:.1f} {ty - 64:.1f} {fx + 6:.1f} {ty + 62:.1f} '
        f'Q{fx - 34:.1f} {ty + 48:.1f} {cx + 12:.1f} {ty + 52:.1f} '
        f'Q{ox + 44:.1f} {ty + 60:.1f} {ox - 6:.1f} {ty + 106:.1f} Z" fill="{bz}" stroke-width="7.5"/>'
        # Brow band + bright gold bevel highlight
        f'<path d="M{ox - 2:.1f} {ty + 86:.1f} Q{cx + 10:.1f} {ty + 22:.1f} {fx + 4:.1f} {ty + 42:.1f} '
        f'L{fx + 6:.1f} {ty + 66:.1f} Q{cx + 10:.1f} {ty + 46:.1f} {ox - 6:.1f} {ty + 106:.1f} Z" fill="{bd}" stroke-width="5"/>'
        f'<path d="M{ox + 10:.1f} {ty + 78:.1f} Q{cx + 12:.1f} {ty + 24:.1f} {fx - 2:.1f} {ty + 44:.1f}" fill="none" stroke="{bl}" stroke-width="6.5" opacity=".86"/>'
        # Decorative crest comb ridge on dome
        f'<path d="M{cx + 4:.1f} {ty - 84:.1f} Q{cx + 38:.1f} {ty - 32:.1f} {cx + 50:.1f} {ty + 36:.1f}" fill="none" stroke="{bd}" stroke-width="5.5" opacity=".78"/>'
    )
    # Profile nasal guard projecting down front of brow & hinged side cheek-plate framing the ear/jaw
    nasal = f'<path d="M{fx - 4:.1f} {ty + 56:.1f} L{fx + 10:.1f} {ty + 58:.1f} L{fx + 8:.1f} {ty + 126:.1f} L{fx - 6:.1f} {ty + 122:.1f} Z" fill="{bd}" stroke-width="4.2"/>'
    cheek = (
        f'<path d="M{hm["ear_x"] - 14:.1f} {ty + 66:.1f} L{hm["ear_x"] + 34:.1f} {ty + 60:.1f} '
        f'L{hm["ear_x"] + 46:.1f} {ty + 172:.1f} Q{hm["ear_x"] + 18:.1f} {ty + 196:.1f} {hm["ear_x"] - 10:.1f} {ty + 170:.1f} Z" fill="{bz}" stroke-width="6.5"/>'
        f'<path d="M{hm["ear_x"] + 22:.1f} {ty + 74:.1f} L{hm["ear_x"] + 32:.1f} {ty + 162:.1f}" fill="none" stroke="{bl}" stroke-width="3.5" opacity=".75"/>'
    )
    rv = rivets([
        (ox + 28, ty + 68), (cx - 10, ty + 48), (cx + 42, ty + 44), (fx - 14, ty + 52),
        (hm["ear_x"] + 12, ty + 114), (hm["ear_x"] + 18, ty + 150),
    ], 4.0)
    return plume + dome + cheek + nasal + rv


def _raktabija_armor_view(F, helm, bz, bd, bl, ir, wf, view):
    """Full contoured bronze ribbed cuirass, spiked shoulder pauldrons, crimson/ruby chest medallion,
    gorget, hanging tasset war-skirt, crested bronze war-helmet, and bold heroic handlebar moustache
    for Raktabija in three_quarter and side views."""
    CR, CRL = "#a8322a", "#e8736b"
    rivets = lambda pts, r=4.5: "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{bl}" stroke-width="2.8"/>' for x, y in pts)

    if view == "side":
        bm = F._body_metrics_side()
        hm = F._head_metrics_side()
        bx_sh, bx_mid, bx_lum, bx_hip = bm["bx_sh"], bm["bx_mid"], bm["bx_lum"], bm["bx_hip"]
        cx_f, wx_f, hx_f = bm["chest_x"], bm["waist_x"], bm["hip_x"]
        nk_b, nk_f = bm["nk_b"], bm["nk_f"]

        # Hanging tasset war-skirt & riveted bronze belt fitted to side waist
        x_lo = bx_hip - 6.0
        x_hi = max(wx_f, hx_f) + 6.0
        n_tas = 4
        step = (x_hi - x_lo - 10.0) / n_tas
        tas = "".join(
            f'<path d="M{x_lo + 6 + i * step:.1f} 1262 L{x_lo + 4 + (i + 1) * step - 4:.1f} 1262 '
            f'L{x_lo + (i + 1) * step - 8:.1f} 1370 Q{x_lo + 2 + (i + 0.5) * step:.1f} 1388 {x_lo + 10 + i * step:.1f} 1370 Z" fill="{bz}" stroke-width="5.8"/>'
            f'<path d="M{x_lo + 16 + i * step:.1f} 1272 V1358" stroke="{bl}" stroke-width="3.6" opacity=".72"/>'
            for i in range(n_tas)
        )
        belt = (
            f'<path d="M{x_lo:.1f} 1246 H{x_hi:.1f} V1284 H{x_lo:.1f} Z" fill="{bd}" stroke-width="6.8"/>'
            + rivets([(x_lo + 20 + i * ((x_hi - x_lo - 40) / 3), 1265) for i in range(4)], 4.2)
        )
        F.add("lower2", F._mirror(tas + belt))

        # Full contoured bronze ribbed lamellar cuirass hugging exact side torso anatomy
        plate = (
            f"M{bx_sh - 2:.1f} 926 Q{(bx_sh + cx_f) * 0.5:.1f} 958 {cx_f - 28:.1f} 936 "
            f"C{cx_f + 10:.1f} 976 {cx_f + 12:.1f} 1040 {cx_f - 6:.1f} 1084 "
            f"C{wx_f + 6:.1f} 1134 {wx_f + 2:.1f} 1192 {x_hi - 2:.1f} 1258 "
            f"Q{(x_lo + x_hi) * 0.5:.1f} 1280 {x_lo + 2:.1f} 1258 "
            f"C{bx_hip + 2:.1f} 1208 {bx_lum + 4:.1f} 1168 {bx_lum:.1f} 1138 "
            f"C{bx_mid - 4:.1f} 1054 {bx_mid - 2:.1f} 980 {bx_sh - 2:.1f} 926 Z"
        )
        pectoral = (
            f"M{bx_sh:.1f} 934 Q{(bx_sh + cx_f) * 0.5:.1f} 964 {cx_f - 26:.1f} 942 "
            f"L{cx_f + 4:.1f} 1004 Q{(bx_sh + cx_f) * 0.5:.1f} 1036 {bx_mid + 6:.1f} 1004 Z"
        )
        lames = "".join(
            f'<path d="M{bx_mid + 24 + (6 if k == 1 else 0):.1f} {1072 + 39 * k} Q{(bx_mid + cx_f) * 0.5 + 8:.1f} {1096 + 39 * k} {cx_f - 14 - 4 * k:.1f} {1072 + 39 * k}" fill="none" stroke="{bd}" stroke-width="7.2"/>'
            f'<path d="M{bx_mid + 30 + (6 if k == 1 else 0):.1f} {1064 + 39 * k} Q{(bx_mid + cx_f) * 0.5 + 8:.1f} {1088 + 39 * k} {cx_f - 20 - 4 * k:.1f} {1064 + 39 * k}" fill="none" stroke="{bl}" stroke-width="3.6" opacity=".82"/>'
            for k in range(4)
        )
        medallion = (
            f'<ellipse cx="{cx_f - 18:.1f}" cy="1024" rx="16" ry="22" fill="{CR}" stroke-width="6"/>'
            f'<ellipse cx="{cx_f - 16:.1f}" cy="1022" rx="7" ry="10" fill="{CRL}" stroke-width="2.5"/>'
        )
        cuirass = (
            f'<path d="{plate}" fill="{bz}" stroke-width="7.5"/>'
            f'<path d="{pectoral}" fill="#d49a48" stroke-width="5.5"/>'
            f'{lames}'
            f'<path d="M{bx_sh + 8:.1f} 958 Q{(bx_sh + cx_f) * 0.5 + 4:.1f} 988 {cx_f - 18:.1f} 966" fill="none" stroke="{bl}" stroke-width="6.5" opacity=".86"/>'
            f'{medallion}'
            + rivets([
                (bx_sh + 18 + i * 32, 982 + 8 * math.sin(i * .7)) for i in range(5)
            ] + [(bx_mid + 28, 1112), (cx_f - 26, 1112), (bx_lum - 4, 1192), (wx_f - 8, 1192)], 4.2)
        )
        F.add("upper", F._mirror(cuirass))

        # Bronze gorget wrapping side neck
        gorget = (
            f'<path d="M{nk_b - 10:.1f} 902 Q{(nk_b + nk_f) * 0.5 + 4:.1f} 934 {nk_f + 16:.1f} 904 '
            f'L{nk_f + 22:.1f} 942 Q{(nk_b + nk_f) * 0.5 + 4:.1f} 976 {nk_b - 18:.1f} 938 Z" fill="{bz}" stroke-width="6.5"/>'
            f'<path d="M{nk_b - 4:.1f} 912 Q{(nk_b + nk_f) * 0.5 + 4:.1f} 942 {nk_f + 12:.1f} 914" fill="none" stroke="{bl}" stroke-width="4.5" opacity=".82"/>'
        )
        F.add("neck", F._mirror(gorget))

        # Layered spiked bronze shoulder pauldron on visible near shoulder
        paul = (
            f'<path d="M466 958 Q478 894 552 914 L578 1016 Q508 1034 466 958 Z" fill="{bz}" stroke-width="7.5"/>'
            f'<path d="M470 986 Q504 938 566 942" fill="none" stroke="{bd}" stroke-width="6.5"/>'
            f'<path d="M486 918 L452 860 L518 906 Z" fill="{ir}" stroke-width="5.8"/>'
            f'<path d="M480 948 Q510 922 550 928" fill="none" stroke="{bl}" stroke-width="5.5" opacity=".82"/>'
        )
        F.add("arms", F._mirror(paul))

        # Bold heroic curled handlebar moustache accent in profile (thickened to match front/3/4 volume)
        mx = hm["jaw_x"] - 2.0
        stache = (
            f'<path d="M{mx + 12:.1f} 836 Q{mx - 10:.1f} 834 {mx - 38:.1f} 854 Q{mx - 62:.1f} 866 {mx - 74:.1f} 838 '
            f'Q{mx - 62:.1f} 828 {mx - 56:.1f} 836 Q{mx - 50:.1f} 842 {mx - 34:.1f} 830 Q{mx - 10:.1f} 810 {mx + 16:.1f} 818 Z" fill="#1c1418" stroke-width="4.5" stroke-linejoin="round"/>'
            f'<path d="M{mx + 8:.1f} 826 Q{mx - 16:.1f} 824 {mx - 48:.1f} 842" fill="none" stroke="#5a4a52" stroke-width="3.2" opacity=".62" stroke-linecap="round"/>'
        )
        F.add("face", F._mirror(stache))

        # Contoured side crested bronze war-helmet
        F.add("headwear", F._mirror(_raktabija_helm_view(F, helm, bz, bd, bl, ir, rivets, "side")))
        return

    # three_quarter view
    tas = "".join(
        f'<path d="M{414 + i * 46} 1262 L{456 + i * 46} 1262 L{452 + i * 46} 1372 Q{435 + i * 46} 1390 {418 + i * 46} 1372 Z" fill="{bz}" stroke-width="5.8"/>'
        f'<path d="M{424 + i * 46} 1272 V1360" stroke="{bl}" stroke-width="3.8" opacity=".72"/>'
        for i in range(5)
    )
    belt = f'<path d="M404 1248 H656 V1286 H404 Z" fill="{bd}" stroke-width="6.8"/>' + rivets([(428 + i * 48, 1267) for i in range(5)], 4.4)
    F.add("lower2", F._mirror(tas + belt))

    # Full 3/4 bronze lamellar cuirass with shifted central ridge & crimson/ruby chest medallion
    plate = "M410 932 Q546 986 646 934 L672 1090 Q658 1248 544 1264 Q414 1248 396 1090 Z"
    lames = "".join(
        f'<path d="M{412 + 4 * k} {1070 + 39 * k} Q554 {1098 + 39 * k} {658 - 4 * k} {1070 + 39 * k}" fill="none" stroke="{bd}" stroke-width="7.5"/>'
        f'<path d="M{420 + 4 * k} {1062 + 39 * k} Q554 {1090 + 39 * k} {650 - 4 * k} {1062 + 39 * k}" fill="none" stroke="{bl}" stroke-width="3.8" opacity=".82"/>'
        for k in range(4)
    )
    cuirass = (
        f'<path d="{plate}" fill="{bz}" stroke-width="7.8"/>'
        f'<path d="M412 938 Q546 992 646 940 L656 1002 Q546 1056 408 1002 Z" fill="#d49a48" stroke-width="5.8"/>'
        f'{lames}'
        f'<path d="M560 994 V1262" stroke="{bd}" stroke-width="7.5"/>'
        f'<path d="M424 960 Q548 1008 640 962" fill="none" stroke="{bl}" stroke-width="7.5" opacity=".86"/>'
        f'<circle cx="560" cy="1030" r="22" fill="{CR}" stroke-width="6.5"/><circle cx="562" cy="1029" r="10" fill="{CRL}" stroke-width="2.8"/>'
        + rivets([(436 + i * 38, 984 + 12 * math.sin(i * .6)) for i in range(6)] + [(408, 1100), (658, 1100), (414, 1180), (650, 1180)], 4.4)
    )
    F.add("upper", F._mirror(cuirass))

    # Bronze gorget
    gorget = (
        f'<path d="M480 900 Q544 938 600 902 L610 940 Q544 982 470 940 Z" fill="{bz}" stroke-width="6.8"/>'
        f'<path d="M484 912 Q544 948 596 914" fill="none" stroke="{bl}" stroke-width="4.8" opacity=".82"/>'
    )
    F.add("neck", F._mirror(gorget))

    # Spiked bronze shoulder pauldrons (full near L + foreshortened far R)
    paul_l = (
        f'<path d="M332 960 Q316 892 426 914 L444 1018 Q356 1028 332 960 Z" fill="{bz}" stroke-width="7.8"/>'
        f'<path d="M332 988 Q314 930 398 936" fill="none" stroke="{bd}" stroke-width="6.8"/>'
        f'<path d="M350 920 L316 862 L384 908 Z" fill="{ir}" stroke-width="5.8"/>'
        f'<path d="M340 950 Q332 920 378 926" fill="none" stroke="{bl}" stroke-width="5.8" opacity=".82"/>'
    )
    paul_r = (
        f'<path d="M718 962 Q730 898 638 916 L622 1014 Q696 1024 718 962 Z" fill="{bz}" stroke-width="7.2"/>'
        f'<path d="M704 922 L734 866 L674 910 Z" fill="{ir}" stroke-width="5.5"/>'
        f'<path d="M708 952 Q714 926 674 932" fill="none" stroke="{bl}" stroke-width="4.8" opacity=".78"/>'
    )
    F.add("arms", F._mirror(paul_l + paul_r))

    # Contoured 3/4 crested bronze war-helmet
    F.add("headwear", F._mirror(_raktabija_helm_view(F, helm, bz, bd, bl, ir, rivets, "three_quarter")))


def raktabija(uid="rb", em="calm", arms=None, view="front", facing=None, front_pose=None, front_pose_phase=0.5, arm_overrides=None, replace_arms=False, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=False, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    """Raktabija: huge, bronze-red skin, bronze breastplate with shoulder guards and a crested helm, iron mace; unblinking calm smile.
    Supports pose_dict, front_pose_engine stances, combat_combo, arm_swings, hide_hand_weapon, blink, viseme,
    Arm-list / dict arm_overrides, and full bronze cuirass + crested helm in three_quarter & side views."""
    o = dict(o)
    v, facing = _resolve_view_facing(view, facing)
    hide_hand_weapon = _resolve_unarmed_hide_devi(unarmed, hide_hand_weapon, pose_dict, o)
    pd_arms, em, v, facing = _apply_universal_pose_args(o, em, v, facing, pose_dict=pose_dict, viseme=viseme, blink=blink)
    if arm_overrides is None and "arm_overrides" in o:
        arm_overrides = o.pop("arm_overrides")
    wf = o.pop("wf", 1.0); helm = o.pop("helm", "crest")
    build_val = o.pop("build", 1.3)
    canon_arms = [Arm("L", 34, -30, hand="fist"), Arm("R", 36, 46, hand="fist", hold="mudgara", hold_dy=-6, hold_angle=14)]

    pose_arms = _extract_front_pose(front_pose, front_pose_phase, o, v)
    tilt_val = o.get("tilt", 0.0) or 0.0
    resolved = canon_arms
    if arms is not None:
        resolved = _transfer_pose_arms(resolved, arms, primary_indices=(0, 1), replace_arms=replace_arms, tilt=tilt_val)
    if pose_arms is not None:
        resolved = _transfer_pose_arms(resolved, pose_arms, primary_indices=(0, 1), replace_arms=False, tilt=tilt_val)
    if pd_arms is not None:
        resolved = _transfer_pose_arms(resolved, pd_arms, primary_indices=(0, 1), replace_arms=False, tilt=tilt_val)
    if arm_overrides is not None:
        resolved = _transfer_pose_arms(resolved, arm_overrides, primary_indices=(0, 1), replace_arms=False, tilt=tilt_val)
    if hide_hand_weapon:
        resolved = _apply_hide_hand_weapon(resolved, hide_hand_weapon)

    ext_fx = None
    if combat_combo is not None or arm_swings is not None:
        resolved, ext_fx = _delegate_multi_arm_combat(
            resolved, combat_combo, combat_phase, arm_swings, v, facing, "raktabija", o, sw=148.0 * float(build_val), hide_hand_weapon=hide_hand_weapon
        )
        if hide_hand_weapon:
            resolved = _apply_hide_hand_weapon(resolved, hide_hand_weapon)

    if _is_all_hide_devi(hide_hand_weapon):
        o["hide_hand_weapon"] = "all"
    o.pop("unarmed", None)
    _expr_ov = o.pop("expression", None)
    _rb_eff_expr = _expr_ov if _expr_ov is not None else _noanger(em)
    F = Figure(uid, gender="male", pose=o.pop("pose", "stand"), skin=RAKTA_SK, hair=o.pop("hair", "short"), hair_color=o.pop("hair_color", "#1c1418"),
               beard=o.pop("beard", "handlebar"), face=o.pop("face", "square"), build=build_val,
               nose_style=o.pop("nose_style", "classic"), eye_style=o.pop("eye_style", "almond"), headwear=None,
               lower="dhoti", lower_color=o.pop("lower_color", "#3a2a3a"), upper="bare", jewelry=("earrings", "armlets", "bangles"),
               expression=_rb_eff_expr, arms=resolved, view=v, facing=facing, **o)
    bz, bd, bl, ir = "#b9823c", "#7e5420", "#e3b868", "#4a4f60"
    if v != "front":
        _raktabija_armor_view(F, helm, bz, bd, bl, ir, wf, v)
        if ext_fx:
            if ext_fx.get("back"):
                F.add("back", ext_fx["back"])
            if ext_fx.get("top"):
                F.add("top", ext_fx["top"])
        return F

    _add = F.add
    def add(layer, svg):        # armour width factor: scales only the armour pieces (not the body) about the centre line
        _add(layer, svg if abs(wf - 1) < .005 else f'<g transform="translate(540 0) scale({wf:.3f} 1) translate(-540 0)">{svg}</g>')
    class _A:   # route the armour F.add calls through the width wrapper (headwear stays unscaled)
        def add(self, layer, svg): (_add if layer == "headwear" else add)(layer, svg)
    F_ = F; F = _A()
    def rivets(pts, r=5): return "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{bl}" stroke-width="3"/>' for x, y in pts)
    # tasset skirt: overlapping armoured strips hanging from the belt, over the dark dhoti
    tas = "".join(f'<path d="M{410 + i * 44} 1262 L{452 + i * 44} 1262 L{448 + i * 44} 1372 Q{430 + i * 44} 1390 {414 + i * 44} 1372 Z" fill="{bz}" stroke-width="6"/>'
                  f'<path d="M{420 + i * 44} 1272 V1360" stroke="{bl}" stroke-width="4" opacity=".7"/>' for i in range(6))
    F.add("lower2", tas + f'<path d="M398 1250 H682 V1286 H398 Z" fill="{bd}" stroke-width="7"/>' + rivets([(420 + i * 50, 1268) for i in range(6)]))
    # lamellar breastplate: curved plate on top, horizontal lames below, central ridge, gem boss, riveted edges
    plate = "M420 930 Q540 990 660 930 L690 1090 Q676 1250 540 1264 Q404 1250 390 1090 Z"
    lames = "".join(f'<path d="M{408 + 4 * k} {1070 + 40 * k} Q540 {1100 + 40 * k} {672 - 4 * k} {1070 + 40 * k}" fill="none" stroke="{bd}" stroke-width="8"/>'
                    f'<path d="M{416 + 4 * k} {1062 + 40 * k} Q540 {1092 + 40 * k} {664 - 4 * k} {1062 + 40 * k}" fill="none" stroke="{bl}" stroke-width="4" opacity=".8"/>' for k in range(4))
    F.add("upper", f'<path d="{plate}" fill="{bz}" stroke-width="8"/><path d="M420 936 Q540 996 660 936 L670 1000 Q540 1060 410 1000 Z" fill="#d49a48" stroke-width="6"/>'
          f'{lames}<path d="M540 996 V1262" stroke="{bd}" stroke-width="8"/><path d="M430 960 Q540 1010 650 960" fill="none" stroke="{bl}" stroke-width="8" opacity=".85"/>'
          f'<circle cx="540" cy="1030" r="24" fill="#a8322a" stroke-width="7"/><circle cx="540" cy="1030" r="11" fill="#e8736b" stroke-width="3"/>'
          + rivets([(440 + i * 40, 984 + 14 * math.sin(i * .6)) for i in range(6)] + [(402, 1100), (678, 1100), (410, 1180), (670, 1180)]))
    # layered pauldrons with spikes, plus gorget
    paul = lambda sg: (f'<path d="M{540 + sg * 214} 960 Q{540 + sg * 232} 890 {540 + sg * 120} 912 L{540 + sg * 100} 1020 Q{540 + sg * 190} 1030 {540 + sg * 214} 960 Z" fill="{bz}" stroke-width="8"/>'
                       f'<path d="M{540 + sg * 214} 990 Q{540 + sg * 234} 930 {540 + sg * 150} 936" fill="none" stroke="{bd}" stroke-width="7"/>'
                       f'<path d="M{540 + sg * 196} 920 L{540 + sg * 232} 862 L{540 + sg * 164} 906 Z" fill="{ir}" stroke-width="6"/>'
                       f'<path d="M{540 + sg * 206} 950 Q{540 + sg * 214} 920 {540 + sg * 170} 926" fill="none" stroke="{bl}" stroke-width="6" opacity=".8"/>')
    F.add("arms", paul(-1) + paul(1))
    F.add("neck", f'<path d="M476 900 Q540 940 604 900 L616 940 Q540 984 464 940 Z" fill="{bz}" stroke-width="7"/><path d="M480 912 Q540 950 600 912" fill="none" stroke="{bl}" stroke-width="5" opacity=".8"/>')
    # helm: style chosen per figure (crest = Raktabija's canon helm)
    F.add("headwear", _helm(helm, bz, bd, bl, ir, rivets))
    if ext_fx:
        if ext_fx.get("back"):
            F_.add("back", ext_fx["back"])
        if ext_fx.get("top"):
            F_.add("top", ext_fx["top"])
    return F_

def element_sheet(out, name="devi_elements.svg"):
    figs = []
    for i, (fn, x) in enumerate(((chandika, 200), (kali, 560), (raktabija, 900))):
        f = fn(uid=f"e{i}"); f.place(x, 690 - 1153 * .30, .30); figs.append(f)
    svg = scene(figs, bg='<rect width="1100" height="760" fill="#ead9b8"/>', w=1100, h=760)
    open(os.path.join(out, name), "w").write(svg)

if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True); element_sheet(sys.argv[1])

def kali_pose(kind="stride", uid="kl", em="angry", view="front", facing=1, **o):
    """Kali leg poses (joint-angle legs): stride (wide battle stance) or dance (one foot lifted)"""
    _poses = dict(stride={"L": {"thigh": 28, "shin": 6, "lift": 0}, "R": {"thigh": 28, "shin": 6, "lift": 0}},
                  dance={"L": {"thigh": 12, "shin": 4, "lift": 0}, "R": {"thigh": 36, "shin": -16, "lift": 1.0}})
    L = _poses.get(kind, _poses["stride"])
    o.setdefault("legs", L)
    return kali(uid, em, view=view, facing=facing, **o)


# ---------------------------------------------------------------- Raktabija clone masters (round 5): n distinct figures for the horde
def raktabija_variants(n=6, seed=7, em="angry", uid="rv", view="front", facing=1, front_pose=None, front_pose_phase=0.5, **o):
    """n distinct Raktabija clones for horde instancing: same bronze-red skin (they are all him) but different helms, weapons, poses, builds, beards.
    The first six are fixed designs, extras are drawn from the same parts with `seed`. Supports view, facing, front_pose, and overrides."""
    import random
    import myth_asura  # registers bhala, dhal, pattisha, maha props
    A = lambda side, u, f, **k: Arm(side, u, f, **k)
    weapons = [
        ("mace",        lambda: [A("L", 34, -30, hand="fist"), A("R", 30, 30, hand="fist", hold="mudgara", hold_dy=-6, hold_angle=-8)]),
        ("sword+shield", lambda: [A("L", 34, 10, hand="fist", hold="dhal", hold_dy=-4), A("R", 30, 30, hand="fist", hold="khadga", hold_dy=-6, hold_angle=-6)]),
        ("spear",       lambda: [A("L", 34, -30, hand="fist"), A("R", 30, 30, hand="fist", hold="bhala", hold_dy=-6)]),
        ("raised sword", lambda: [A("L", 30, -20, hand="fist"), A("R", 84, 130, hand="fist", hold="khadga", hold_dy=-6, hold_angle=44)]),
        ("glaive",      lambda: [A("L", 40, 90, hand="fist"), A("R", 36, 70, hand="fist", hold="pattisha", hold_dy=-6, hold_angle=10)]),
        ("twin swords", lambda: [A("L", 70, 120, hand="fist", hold="khadga", hold_angle=-40), A("R", 70, 120, hand="fist", hold="khadga", hold_angle=40)]),
        ("mace raised", lambda: [A("L", 28, -20, hand="fist"), A("R", 88, 140, hand="fist", hold="mudgara", hold_angle=36)]),
        ("shield+spear", lambda: [A("L", 36, 12, hand="fist", hold="dhal", hold_dy=-4), A("R", 80, 128, hand="fist", hold="bhala", hold_angle=40)]),
    ]
    fixed = [("crest", 0, dict(beard="handlebar", face="square")), ("horned", 1, dict(beard="goatee", face="round")), ("cone", 2, dict(beard="moustache", face="oval")),
             ("skull", 3, dict(beard="full", face="square")), ("swept", 4, dict(beard="french", face="heart")), ("cap", 5, dict(beard=None, face="oval")),
             ("crest", 6, dict(beard="full", face="round")), ("horned", 7, dict(beard="handlebar", face="oval"))]
    r = random.Random(seed); helms = ["crest", "horned", "swept", "skull", "cone", "cap"]; beards = ["handlebar", "goatee", "moustache", "full", "french", None]; faces = ["square", "round", "oval", "heart"]
    out = []
    for i in range(n):
        if i < len(fixed): helm, wi, kw = fixed[i]
        else: helm, wi, kw = r.choice(helms), r.randrange(len(weapons)), dict(beard=r.choice(beards), face=r.choice(faces))
        build = 1.22 + .06 * ((i * 5) % 6)
        call_kw = dict(kw)
        call_kw.update(o)
        f = raktabija(f"{uid}{i}", em, arms=weapons[wi][1](), helm=helm, wf=min(1.12, build / 1.35), build=build,
                      nose_style=r.choice(["classic", "broad", "button"]) if i >= 3 else "classic",
                      view=view, facing=facing, front_pose=front_pose, front_pose_phase=front_pose_phase, **call_kw)
        f.variant = f"{helm}/{weapons[wi][0]}"; out.append(f)
    return out

def render(svg_path, png_path, width=1600):
    """Render an SVG file to PNG via cairosvg (no headless browser required)."""
    import cairosvg
    cairosvg.svg2png(url=svg_path, write_to=png_path, output_width=width)
    return png_path


USAGE_NOTES = """myth_devi.py (v44.0.0 — Major Devis Character Engine):
- Full 3-view (front, 3/4, side) parity for all 7 Major Devis:
  durga / chandika (8-arm), lakshmi (4-arm), saraswati (4-arm),
  parvati (2-arm), kali (4-arm), radha (2-arm), sita (2-arm), plus raktabija.
- v44.0.0 Visual & Anatomy Upgrades:
  1. Graceful 2.5D neck-to-shoulder taper, clavicle modeling, warm-gold rim lighting,
     and crisp 4-arm / 8-arm shoulder socket occlusion across front, 3/4, and side views.
  2. Exact FK side-view arm regalia alignment (zero floating bangles on raised rear arms)
     plus delicate open-palm alta mudra bindu & wrist-clasp pearl accents.
  3. Rich sari pallu folds, double-piped golden zari borders, temple-border hem motifs,
     fitted sweetheart blouse necklines, ornate waist kamarbandh with lotus medallion &
     hanging festoons, 3-tier layered royal necklaces (kanthi + ratnaharam + lamba haram),
     bell-shaped golden jhumka earrings, forehead bindi/maang tikka/third-eye alignment,
     and lustrous hair/braid flow with jasmine gajra blossoms.
  4. 100% backward-compatible API and strict Shin-chan warm-crayon palette compliance
     (0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan).
"""
