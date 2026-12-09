"""myth_shakti.py: the Matrikas / shaktis of Devi Mahatmya ch.8 (Brahmani, Maheshvari, Kaumari, Vaishnavi, Varahi, Narasimhi, Aindri) AND Chandika, all from ONE
builder: devi_base(uid, spec). To restyle every goddess (blouse, pallu, belt, hem, crown, jewellery, arm layout) edit devi_base once; to change one goddess edit her SPEC.
python3 myth_shakti.py <outdir> -> shakti_elements.svg"""
import sys, os, math
import crayon_human as ch
from crayon_human import Figure, Arm, scene, halo, PROPS, GOLD, GOLD_D, RED, limb_poly, _q
from myth_gods import mix
import myth_devi as md
INK = md.INK

# ---------------------------------------------------------------- emblem props (origin = grip, up = -y). Sources: Devi Mahatmya 8.11-8.20, Matrika iconography (Pallava / Chalukya / Chola sculpture, Kangra paintings)
# Museum-grade warm-crayon sculpted weapons & sacred emblems: dual-bevel steel, fluted gold, lotus collars, damascene inlays & warm-ivory (#f7e9c6) rim highlights
_IVORY = "#f7e9c6"
_STEEL_L = "#d6dce8"
_STEEL_M = "#a4aec2"
_STEEL_D = "#6c768e"
_STEEL_K = "#4e5870"
_GOLD_L = "#f5d882"
_CRIM = "#c0392b"
_TEAK = "#7a4a2a"
_TEAK_D = "#56321a"
_TEAK_L = "#b88248"

def akshamala(f):    # Sculpted rudraksha rosary on crimson silk cord with gold spacers, chased lotus clasp & flowing tassel
    beads = "".join(
        f'<circle cx="{58 * math.sin(a):.1f}" cy="{-70 + 58 * math.cos(a):.1f}" r="11.5" fill="#7a4622" stroke-width="5"/>'
        f'<circle cx="{58 * math.sin(a) - 3:.1f}" cy="{-73 + 58 * math.cos(a):.1f}" r="3.6" fill="#d4a068" stroke="none"/>'
        f'<circle cx="{58 * math.sin(a + math.pi / 14):.1f}" cy="{-70 + 58 * math.cos(a + math.pi / 14):.1f}" r="3.2" fill="{GOLD}" stroke="{INK}" stroke-width="1.5"/>'
        for a in [i * math.pi * 2 / 14 for i in range(14)]
    )
    return (
        f'<circle cy="-70" r="58" fill="none" stroke="{_CRIM}" stroke-width="5.5"/>{beads}'
        f'<path d="M0 -12 V10" stroke="{GOLD}" stroke-width="8.5"/>'
        f'<path d="M-11 10 Q0 46 11 10 Z" fill="{_CRIM}" stroke-width="4.5"/>'
        f'<path d="M-3 14 Q0 36 3 14" fill="none" stroke="{GOLD}" stroke-width="2.4"/>'
        f'<circle cy="8" r="8" fill="{GOLD}" stroke-width="3.5"/><circle cy="8" r="3.5" fill="{RED}" stroke="none"/>'
    )

def kamandalu(f):    # Sculpted hammered-copper sacred water pot with chased gold garlands, curved spout & lotus lid finial
    return (
        f'<path d="M-54 -30 Q-64 -98 -22 -114 L-14 -152 H14 L22 -114 Q64 -98 54 -30 Q40 14 0 16 Q-40 14 -54 -30 Z" fill="#c98444" stroke-width="8"/>'
        f'<path d="M10 -112 Q52 -92 48 -30 Q36 8 4 12 Q28 -14 30 -60 Q28 -90 10 -112 Z" fill="#8e5222" opacity=".52" stroke="none"/>'
        f'<path d="M-40 -40 Q-44 -86 -16 -102" fill="none" stroke="{_IVORY}" stroke-width="7" opacity=".82" stroke-linecap="round"/>'
        f'<path d="M-52 -62 Q0 -42 52 -62 M-46 -22 Q0 -2 46 -22" fill="none" stroke="{GOLD}" stroke-width="8"/>'
        f'<path d="M-46 -64 Q0 -46 46 -64" fill="none" stroke="{_IVORY}" stroke-width="2.5" opacity=".75"/>'
        f'<path d="M-18 -152 H18" stroke="{GOLD}" stroke-width="9.5" stroke-linecap="round"/>'
        f'<path d="M-12 -158 Q0 -178 12 -158 Z" fill="{GOLD}" stroke-width="4.5"/><circle cy="-164" r="4.5" fill="{RED}" stroke-width="2"/>'
        f'<path d="M40 -78 Q84 -88 94 -132 q-16 8 -40 24 Z" fill="#c98444" stroke-width="6"/>'
        f'<path d="M52 -90 Q74 -100 84 -120" fill="none" stroke="{_IVORY}" stroke-width="3" opacity=".75"/>'
    )

def damaru(f):       # Museum-grade Shiva/Maheshvari cosmic hourglass drum: sculpted bronze-teak cones, crisscrossed V-lacing, ruby gold waist collar & twin striker beads
    return (
        f'<path d="M-52 -154 Q-58 -110 -11 -78 L-11 -62 Q-58 -30 -52 14 H52 Q58 -30 11 -62 L11 -78 Q58 -110 52 -154 Z" fill="#c88642" stroke-width="8"/>'
        f'<path d="M6 -150 H48 Q52 -110 9 -78 L9 -62 Q52 -30 48 10 H6 Q24 -30 6 -62 L6 -78 Q24 -110 6 -150 Z" fill="#8a5222" opacity=".48" stroke="none"/>'
        f'<ellipse cy="-154" rx="52" ry="13" fill="#f3e4c2" stroke-width="6"/><ellipse cy="14" rx="52" ry="13" fill="#f3e4c2" stroke-width="6"/>'
        f'<path d="M-44 -146 L-12 -74 M-22 -144 L-4 -74 M22 -144 L4 -74 M44 -146 L12 -74 M-44 6 L-12 -66 M-22 4 L-4 -66 M22 4 L4 -66 M44 6 L12 -66" stroke="{_IVORY}" stroke-width="3.6" opacity=".88"/>'
        f'<path d="M-38 -134 Q-20 -106 -8 -78 M-38 -6 Q-20 -34 -8 -62" fill="none" stroke="{_CRIM}" stroke-width="3.5" opacity=".82"/>'
        # Chased gold lotus waist band set with ruby
        f'<rect x="-17" y="-84" width="34" height="28" rx="7" fill="{GOLD}" stroke-width="6"/>'
        f'<path d="M-12 -78 H12 M-12 -62 H12" stroke="{GOLD_D}" stroke-width="3.5"/>'
        f'<circle cy="-70" r="6.5" fill="{RED}" stroke-width="2.8"/><circle cx="-2" cy="-72" r="2" fill="{_IVORY}" stroke="none"/>'
        # Twin crimson striker cords & carved wooden beads
        f'<path d="M17 -70 Q74 -58 68 -16 M-17 -70 Q-72 -82 -66 -120" fill="none" stroke="{_CRIM}" stroke-width="6" stroke-linecap="round"/>'
        f'<circle cx="68" cy="-12" r="9.5" fill="{_TEAK}" stroke-width="4.5"/><circle cx="65" cy="-15" r="2.8" fill="{_IVORY}" opacity=".75" stroke="none"/>'
        f'<circle cx="-66" cy="-124" r="9.5" fill="{_TEAK}" stroke-width="4.5"/><circle cx="-69" cy="-127" r="2.8" fill="{_IVORY}" opacity=".75" stroke="none"/>'
    )

def vel(f):          # Museum-grade Kartikeya/Kaumari Shakti Vel: gold-banded teak shaft, jeweled lotus collar, dual-bevel Damascus leaf spearhead, crimson-gold pennant & butt-spike
    return (
        f'<rect x="-7.5" y="-332" width="15" height="446" rx="5" fill="{_TEAK}" stroke-width="7"/>'
        f'<path d="M-3 -322 V104" stroke="{_TEAK_L}" stroke-width="4" opacity=".82"/>'
        + "".join(f'<rect x="-10" y="{y - 4}" width="20" height="9" rx="3" fill="{GOLD}" stroke-width="3.8"/>' for y in (-210, -80, 30, 90))
        # Tall leaf-shaped forged Damascus steel Vel blade with shaded bevel half, watered ripples & honed warm-ivory rim
        + f'<path d="M-32 -332 Q-38 -406 0 -480 Q38 -406 32 -332 Z" fill="{_STEEL_L}" stroke-width="8"/>'
        + f'<path d="M0 -334 V-474 Q34 -406 28 -334 Z" fill="{_STEEL_D}" opacity=".42" stroke="none"/>'
        + f'<path d="M-24 -372 Q0 -386 24 -372 M-20 -408 Q0 -420 20 -408 M-12 -440 Q0 -448 12 -440" fill="none" stroke="{_STEEL_K}" stroke-width="2.6" opacity=".42"/>'
        + f'<path d="M-26 -388 L26 -414 L24 -396 L-26 -370 Z" fill="{_IVORY}" opacity=".52" stroke="none"/>'
        + f'<path d="M0 -338 V-466" stroke="{_STEEL_K}" stroke-width="5.2"/>'
        + f'<path d="M-23 -344 Q-27 -404 -3 -462" fill="none" stroke="{_IVORY}" stroke-width="4.8" opacity=".92" stroke-linecap="round"/>'
        # Sculpted lotus-petal gold collar with ruby cabochon
        + f'<path d="M-24 -344 Q-14 -360 0 -350 Q14 -360 24 -344 L18 -318 H-18 Z" fill="{GOLD}" stroke-width="6"/>'
        + f'<circle cy="-334" r="7.5" fill="{RED}" stroke-width="3"/><circle cx="-2.2" cy="-336.2" r="2.3" fill="{_IVORY}" stroke="none"/>'
        # Flowing crimson-and-gold victory pennant
        + f'<path d="M8 -302 Q54 -316 84 -290 Q54 -274 38 -258 Q42 -280 8 -278 Z" fill="{_CRIM}" stroke-width="5.5"/>'
        + f'<path d="M12 -294 Q48 -304 72 -290 Q48 -280 28 -274" fill="none" stroke="{GOLD}" stroke-width="3.2"/>'
        # Faceted gold butt-spike
        + f'<path d="M-10 116 L0 150 L10 116 Z" fill="{GOLD}" stroke-width="5.5"/><path d="M0 118 V144" stroke="{_IVORY}" stroke-width="2.4" opacity=".8"/>'
    )

def gada(f):         # Museum-grade fluted golden Kaumodaki mace: embossed melon ribs, dual shade + warm-ivory specular ridges, ruby-set belt, lotus collar & finial
    return (
        f'<path d="M-10 -144 L-7 116 H7 L10 -144 Z" fill="{GOLD}" stroke-width="7"/>'
        f'<path d="M-4 -136 V108" stroke="{_IVORY}" stroke-width="3.6" opacity=".82"/>'
        + "".join(f'<rect x="-14" y="{y - 5}" width="28" height="10" rx="3" fill="{GOLD_D}" stroke-width="4"/>' for y in (-70, 10, 88))
        # Lotus-petal neck collar
        + f'<path d="M-24 -140 Q-14 -160 0 -150 Q14 -160 24 -140 L16 -124 H-16 Z" fill="{GOLD}" stroke-width="5.5"/>'
        # Sculpted fluted golden melon head
        + f'<path d="M0 -322 Q-64 -294 -62 -224 Q-60 -164 -18 -140 L18 -140 Q60 -164 62 -224 Q64 -294 0 -322 Z" fill="{GOLD}" stroke-width="8"/>'
        + f'<path d="M4 -318 Q56 -288 56 -224 Q54 -168 16 -144 H4 Q30 -184 30 -224 Q30 -276 4 -318 Z" fill="{GOLD_D}" opacity=".42" stroke="none"/>'
        + "".join(f'<path d="M0 -318 Q{x} -226 {x * .35:.0f} -144" fill="none" stroke="{GOLD_D}" stroke-width="4.5" opacity=".85"/>' for x in (-52, -26, 26, 52))
        + "".join(f'<path d="M-2 -310 Q{x} -226 {x * .38:.0f} -150" fill="none" stroke="{_IVORY}" stroke-width="3.6" opacity=".88"/>' for x in (-46, -20))
        + f'<path d="M0 -318 V-144" stroke="{GOLD_D}" stroke-width="4.5" opacity=".82"/>'
        # Chased ruby-set equatorial belt
        + f'<path d="M-58 -226 Q0 -202 58 -226" fill="none" stroke="{GOLD_D}" stroke-width="9"/>'
        + f'<path d="M-54 -231 Q0 -208 54 -231" fill="none" stroke="{_IVORY}" stroke-width="2.8" opacity=".85"/>'
        + "".join(f'<circle cx="{x}" cy="{y}" r="5.2" fill="{RED}" stroke="{INK}" stroke-width="2.5"/>' for x, y in ((-36, -220), (0, -214), (36, -220)))
        # Lotus crown finial & gold pommel
        + f'<path d="M-16 -320 Q0 -356 16 -320 Z" fill="{GOLD}" stroke-width="5.5"/><circle cy="-334" r="8" fill="{RED}" stroke-width="3.5"/><circle cx="-2.4" cy="-336.4" r="2.4" fill="{_IVORY}" stroke="none"/>'
        + f'<circle cy="122" r="13" fill="{GOLD}" stroke-width="5.5"/><circle cy="122" r="5" fill="{RED}" stroke-width="2.2"/>'
    )

def hala(f):         # Museum-grade Varahi war plough: chased gold-banded teak shaft, sweeping dual-bevel Damascus steel share & ruby mounting collar
    return (
        f'<rect x="-8.5" y="-264" width="17" height="386" rx="5" fill="{_TEAK}" stroke-width="7"/>'
        f'<path d="M-3.5 -254 V112" stroke="{_TEAK_L}" stroke-width="4" opacity=".8"/>'
        + "".join(f'<rect x="-11" y="{y - 4}" width="22" height="9" rx="3" fill="{GOLD}" stroke-width="3.8"/>' for y in (-90, 10, 96))
        + f'<path d="M-6 -264 Q-96 -274 -102 -190 Q-106 -146 -60 -116 L-50 -146 Q-74 -176 -62 -208 Q-40 -228 -6 -228 Z" fill="{_STEEL_M}" stroke-width="8"/>'
        + f'<path d="M-10 -246 Q-78 -254 -84 -192 Q-86 -160 -58 -134 L-52 -146 Q-74 -176 -62 -208 Q-40 -228 -10 -228 Z" fill="{_STEEL_K}" opacity=".45" stroke="none"/>'
        + f'<path d="M-88 -220 Q-94 -168 -66 -136" fill="none" stroke="{_IVORY}" stroke-width="5.2" opacity=".9" stroke-linecap="round"/>'
        + f'<path d="M-18 -200 Q0 -212 18 -200 L15 -174 H-15 Z" fill="{GOLD}" stroke-width="5.5"/><circle cy="-188" r="6" fill="{RED}" stroke-width="2.5"/>'
        + f'<path d="M-9 122 L0 152 L9 122 Z" fill="{GOLD}" stroke-width="5"/>'
    )

def musala(f):       # Museum-grade Varahi heavy war pestle/club: tapered teak body, massive faceted steel cap with gold-riveted collar & warm-ivory bevels
    return (
        f'<path d="M-16 -252 Q-28 -140 -12 114 H12 Q28 -140 16 -252 Z" fill="{_TEAK}" stroke-width="8"/>'
        f'<path d="M4 -248 Q20 -140 8 110 H-2 Q10 -140 0 -248 Z" fill="{_TEAK_D}" opacity=".45" stroke="none"/>'
        f'<path d="M-9 -242 Q-16 -120 -5 102" fill="none" stroke="{_TEAK_L}" stroke-width="5.5" opacity=".82"/>'
        f'<path d="M-26 -252 H26 L30 -306 Q0 -326 -30 -306 Z" fill="{_STEEL_D}" stroke-width="8"/>'
        f'<path d="M0 -322 Q26 -306 24 -254 H0 Z" fill="{_STEEL_K}" opacity=".46" stroke="none"/>'
        f'<path d="M-22 -294 Q0 -282 22 -294" fill="none" stroke="{_IVORY}" stroke-width="5" opacity=".88"/>'
        f'<rect x="-26" y="-260" width="52" height="14" rx="4" fill="{GOLD}" stroke-width="5"/>'
        + "".join(f'<circle cx="{x}" cy="-276" r="5.5" fill="{GOLD}" stroke="{INK}" stroke-width="2.8"/>' for x in (-15, 0, 15))
        + f'<rect x="-16" y="56" width="32" height="24" rx="5" fill="{GOLD}" stroke-width="6"/><circle cy="68" r="5" fill="{RED}" stroke-width="2.2"/>'
        + f'<circle cy="120" r="12" fill="{GOLD}" stroke-width="5"/>'
    )

def vajra(f):        # Museum-grade Indrani/Indra Vajra thunderbolt: sculpted lotus-petalled central ruby grip, twin 4-prong golden-steel crowns & honed diamond tips
    def _crown(sy):
        out = []
        for dx in (-1, 1):
            out.append(
                f'<path d="M{dx * 14} {sy * 18} Q{dx * 62} {sy * 72} {dx * 18} {sy * 132} Q{dx * 38} {sy * 72} {dx * 8} {sy * 24} Z" fill="{GOLD}" stroke-width="6"/>'
                f'<path d="M{dx * 16} {sy * 28} Q{dx * 50} {sy * 72} {dx * 22} {sy * 120}" fill="none" stroke="{_IVORY}" stroke-width="3.4" opacity=".88" stroke-linecap="round"/>'
            )
        return "".join(out)
    return (
        f'<g transform="translate(0 -130)">{_crown(-1)}{_crown(1)}'
        f'<path d="M-9 -122 L0 -168 L9 -122 L9 -20 H-9 Z M-9 122 L0 168 L9 122 L9 20 H-9 Z" fill="{_GOLD_L}" stroke-width="7"/>'
        f'<path d="M0 -164 L7 -122 L7 -22 H0 Z M0 164 L7 122 L7 22 H0 Z" fill="{GOLD_D}" opacity=".4" stroke="none"/>'
        f'<path d="M-3 -146 V-28 M-3 146 V28" stroke="{_IVORY}" stroke-width="3.2" opacity=".88"/>'
        # Lotus-petalled central grip collar with ruby cabochon
        f'<ellipse rx="28" ry="24" fill="{GOLD}" stroke-width="7"/>'
        f'<path d="M-24 -6 Q0 -14 24 -6 M-24 6 Q0 14 24 6" fill="none" stroke="{GOLD_D}" stroke-width="4.5"/>'
        f'<circle r="9.5" fill="{RED}" stroke-width="3.5"/><circle cx="-2.8" cy="-2.8" r="2.8" fill="{_IVORY}" stroke="none"/></g>'
        f'<rect x="-7" y="40" width="14" height="72" rx="4" fill="{_TEAK}" stroke-width="6"/>'
        f'<path d="M-7 56 H7 M-7 92 H7" stroke="{GOLD}" stroke-width="5"/><circle cy="116" r="10" fill="{GOLD}" stroke-width="4.5"/>'
    )

def pustaka(f):      # Sculpted Vedic palm-leaf manuscript between carved teak-and-gold boards with crimson silk tie & ruby clasp
    return (
        f'<rect x="-72" y="-62" width="144" height="46" rx="6" fill="{_TEAK}" stroke-width="7"/>'
        + "".join(f'<path d="M-64 {-52 + i * 8} H64" stroke="#f3e4b8" stroke-width="5"/>' for i in range(4))
        + f'<rect x="-72" y="-76" width="144" height="19" rx="6" fill="#a86e2e" stroke-width="7"/>'
        + f'<path d="M-54 -67 H54" stroke="{GOLD}" stroke-width="4.5"/><path d="M-48 -70 H48" stroke="{_IVORY}" stroke-width="2" opacity=".75"/>'
        + f'<path d="M-22 -76 V-16 M22 -76 V-16" stroke="{_CRIM}" stroke-width="5.5"/>'
        + f'<circle cx="0" cy="-45" r="8.5" fill="{GOLD}" stroke-width="3.5"/><circle cx="0" cy="-45" r="3.8" fill="{RED}" stroke="none"/>'
    )

def nagapasha(f):    # Sculpted serpent noose: scaled emerald-sage coiled naga with raised hood, golden crown-crest & ruby eyes
    body = "M-60 -20 Q-90 -90 -30 -120 Q40 -140 70 -80 Q86 -30 40 -10"
    return (
        f'<path d="{body}" fill="none" stroke-width="27"/><path d="{body}" fill="none" stroke="#587e58" stroke-width="18"/>'
        f'<path d="{body}" fill="none" stroke="#a6c69e" stroke-width="4.5" stroke-dasharray="7 9"/>'
        f'<path d="M30 -10 Q78 -4 72 -48 Q88 -62 78 -78 Q56 -72 52 -50 Q40 -34 30 -26 Z" fill="#587e58" stroke-width="6"/>'
        f'<path d="M62 -76 Q68 -88 74 -76 Z" fill="{GOLD}" stroke-width="3"/>'
        f'<circle cx="66" cy="-62" r="4.2" fill="{RED}" stroke="{INK}" stroke-width="1.5"/><path d="M78 -72 l16 -10" stroke="{_CRIM}" stroke-width="3.2"/>'
    )

def ankusha(f):      # Museum-grade Indrani/Ganesha elephant goad: carved ivory-and-gold shaft, ruby lotus collar, dual-bevel Damascus crescent hook & straight goad-spike
    return (
        f'<rect x="-8.5" y="-172" width="17" height="288" rx="5" fill="#efe6cf" stroke-width="7"/>'
        f'<path d="M-3.5 -162 V106" stroke="{_IVORY}" stroke-width="3.8" opacity=".88"/>'
        + "".join(f'<rect x="-11" y="{y - 5}" width="22" height="10" rx="3" fill="{GOLD}" stroke-width="4"/>' for y in (-122, -40, 42))
        # Sweeping dual-bevel forged Damascus hook + opposing straight spike
        + f'<path d="M0 -172 Q-10 -238 44 -248 Q76 -242 68 -204 Q52 -224 30 -216 Q10 -202 8 -172 Z" fill="{_STEEL_L}" stroke-width="7"/>'
        + f'<path d="M4 -174 Q12 -204 32 -218 Q54 -226 66 -208 Q68 -234 42 -242 Q12 -236 4 -174 Z" fill="{_STEEL_D}" opacity=".42" stroke="none"/>'
        + f'<path d="M2 -232 Q36 -244 60 -224" fill="none" stroke="{_IVORY}" stroke-width="4" opacity=".9" stroke-linecap="round"/>'
        + f'<path d="M0 -202 Q-38 -214 -46 -184 Q-22 -190 -4 -176 Z" fill="{_STEEL_L}" stroke-width="6"/>'
        + f'<path d="M-4 -198 Q-26 -204 -38 -188" fill="none" stroke="{_IVORY}" stroke-width="3" opacity=".85"/>'
        # Vertical goad spear tip
        + f'<path d="M-8 -182 L0 -254 L8 -182 Z" fill="{_STEEL_L}" stroke-width="5.5"/><path d="M0 -184 V-248 L6 -184 Z" fill="{_STEEL_D}" opacity=".4" stroke="none"/>'
        # Ruby-set lotus collar & gold pommel
        + f'<path d="M-18 -168 Q0 -184 18 -168 L14 -150 H-14 Z" fill="{GOLD}" stroke-width="5.5"/>'
        + f'<circle cy="-164" r="7.5" fill="{RED}" stroke-width="3"/><circle cx="-2.2" cy="-166.2" r="2.2" fill="{_IVORY}" stroke="none"/>'
        + f'<path d="M-9 116 L0 144 L9 116 Z" fill="{GOLD}" stroke-width="5"/>'
    )

def kukkuta(f):      # Museum-grade Kartikeya/Kaumari rooster standard: gold-banded pole, lotus finial, gold-trimmed vermilion war banner & sculpted rooster crest
    return (
        f'<rect x="-6.5" y="-304" width="13" height="408" rx="4" fill="{_TEAK}" stroke-width="6.5"/>'
        f'<path d="M-2.5 -294 V94" stroke="{_TEAK_L}" stroke-width="3.2" opacity=".8"/>'
        + "".join(f'<rect x="-9" y="{y - 4}" width="18" height="8" rx="2" fill="{GOLD}" stroke-width="3.5"/>' for y in (-170, -40, 60))
        + f'<path d="M-12 -304 Q0 -336 12 -304 Z" fill="{GOLD}" stroke-width="5"/><circle cy="-314" r="5" fill="{RED}" stroke-width="2"/>'
        + f'<path d="M6 -292 H116 L100 -250 L116 -208 H6 Z" fill="#d44e28" stroke-width="7"/>'
        + f'<path d="M12 -284 H104 L91 -250 L104 -216 H12 Z" fill="none" stroke="{GOLD}" stroke-width="3.6"/>'
        + f'<path d="M30 -226 Q30 -262 52 -266 Q56 -278 68 -274 L78 -268 L66 -262 Q70 -240 52 -226 Z" fill="{_IVORY}" stroke-width="4"/>'
        + f'<path d="M30 -240 Q16 -262 22 -282 Q38 -262 42 -250 Z" fill="{_CRIM}" stroke-width="4"/>'
        + f'<path d="M60 -276 q4 -10 10 -6" fill="none" stroke="{_CRIM}" stroke-width="5"/><circle cx="64" cy="-268" r="2.4" fill="{INK}" stroke="none"/>'
        + f'<path d="M-9 102 L0 132 L9 102 Z" fill="{GOLD}" stroke-width="5"/>'
    )

def kalasha(f):      # Museum-grade golden nectar pot: shaded gold belly, jeweled garland, lush mango leaves & shaded coconut
    return (
        f'<path d="M-52 -30 Q-62 -98 -26 -114 H26 Q62 -98 52 -30 Q40 14 0 16 Q-40 14 -52 -30 Z" fill="{GOLD}" stroke-width="8"/>'
        f'<path d="M8 -112 H24 Q54 -94 46 -30 Q36 8 4 12 Q28 -14 28 -60 Q26 -90 8 -112 Z" fill="{GOLD_D}" opacity=".42" stroke="none"/>'
        f'<path d="M-38 -40 Q-42 -84 -18 -102" fill="none" stroke="{_IVORY}" stroke-width="7.5" opacity=".88" stroke-linecap="round"/>'
        f'<path d="M-54 -58 Q0 -40 54 -58" fill="none" stroke="{_CRIM}" stroke-width="8"/>'
        + "".join(f'<circle cx="{x}" cy="{-50 + 8 * math.sin(x / 14):.1f}" r="5.2" fill="#3a8a5e" stroke="{INK}" stroke-width="2.5"/>' for x in range(-40, 44, 20))
        + f'<path d="M-26 -114 Q-52 -152 -20 -174 Q-18 -142 -10 -122 Z M26 -114 Q52 -152 20 -174 Q18 -142 10 -122 Z M0 -120 Q-9 -162 0 -184 Q9 -162 0 -120 Z" fill="#3a8a5e" stroke-width="5"/>'
        + f'<circle cy="-134" r="21" fill="{_TEAK}" stroke-width="6"/><circle cx="-6" cy="-140" r="4.5" fill="{_TEAK_L}" stroke="none"/>'
    )

def padma_bud(f):    # Sculpted closed lotus bud with shaded outer sepals & warm-ivory petal highlight
    return (
        f'<path d="M0 62 Q-8 -20 0 -70" fill="none" stroke="#3a8a5e" stroke-width="10"/>'
        f'<path d="M0 -70 Q-32 -102 0 -164 Q32 -102 0 -70 Z" fill="#e894b2" stroke-width="6"/>'
        f'<path d="M0 -76 Q-13 -112 0 -154" fill="none" stroke="{_IVORY}" stroke-width="4.5" opacity=".85"/>'
        f'<path d="M0 -70 Q-48 -94 -24 -142 Q-16 -104 0 -86 Z M0 -70 Q48 -94 24 -142 Q16 -104 0 -86 Z" fill="#d47292" stroke-width="5"/>'
        f'<path d="M-4 -40 Q-42 -40 -52 -6 Q-20 -10 -4 -26 Z" fill="#3a8a5e" stroke-width="5"/>'
    )

def dhanush_bare(f):   # Kaumari/Durga/Rama/Kartikeya bare royal recurve bow (arrow held separately in opposing hand)
    return md.dhanush_d(f).split('<path d="M0 -80 L-150 -80"')[0]

def bana(f):           # Museum-grade celestial arrow: gold-banded cedar shaft, dual-bevel barbed Damascus broadhead, chased ferrule & crimson-gold fletching
    return (
        f'<rect x="-4.5" y="-304" width="9" height="426" rx="3" fill="{_TEAK}" stroke-width="5.5"/>'
        f'<path d="M-1.5 -296 V112" stroke="{_TEAK_L}" stroke-width="2.5" opacity=".8"/>'
        # Dual-bevel barbed Damascus broadhead
        f'<path d="M-12 -300 L0 -374 L12 -300 L5 -314 H-5 Z" fill="{_STEEL_L}" stroke-width="6"/>'
        f'<path d="M0 -370 L10 -302 L4 -314 H0 Z" fill="{_STEEL_D}" opacity=".42" stroke="none"/>'
        f'<path d="M-7 -310 L-1 -362" stroke="{_IVORY}" stroke-width="3" opacity=".9" stroke-linecap="round"/>'
        f'<path d="M-11 -302 l-14 -16 M11 -302 l14 -16" stroke-width="6" stroke-linecap="round"/>'
        # Chased gold ferrule collar
        f'<rect x="-8" y="-298" width="16" height="18" rx="3" fill="{GOLD}" stroke-width="4.5"/><circle cy="-289" r="3.5" fill="{RED}" stroke="none"/>'
        # Layered crimson & gold feathered fletching
        + "".join(f'<path d="M0 {y} q-20 -10 -24 -36 q18 6 24 19 q6 -13 24 -19 q-4 26 -24 36 Z" fill="{c}" stroke-width="4"/>' for y, c in ((100, _CRIM), (72, GOLD), (48, _IVORY)))
        + f'<rect x="-7" y="108" width="14" height="16" rx="3" fill="{GOLD}" stroke-width="4"/>'
    )

PROPS.update(dhanush_bare=dhanush_bare, bana=bana)
PROPS.update(pustaka=pustaka, nagapasha=nagapasha, ankusha=ankusha, kukkuta=kukkuta, kalasha=kalasha, padma_bud=padma_bud)
PROPS.update(akshamala=akshamala, kamandalu=kamandalu, damaru=damaru, vel=vel, gada=gada, hala=hala, musala=musala, vajra=vajra)

# ---------------------------------------------------------------- animal heads (Varahi = boar, Narasimhi = lion): drawn over the face on "headwear"
def boar_head(skin, dk):
    lt, sh = mix(skin, "#fff7e2", .3), mix(skin, "#221638", .3); pk, pks = "#cf9a96", "#a4706e"
    return (# ears: outer shell, inner pink, bristle tuft
            f'<path d="M444 648 L424 566 Q462 570 494 612 Z M636 648 L656 566 Q618 570 586 612 Z" fill="{skin}" stroke-width="7"/><path d="M448 636 L436 590 Q460 596 480 618 Z M632 636 L644 590 Q620 596 600 618 Z" fill="{pk}" stroke="none"/>'
            # head: shadow sheet, body sheet, light cheek sheet
            f'<path d="M452 656 Q540 566 636 656 Q668 746 622 812 Q544 866 468 812 Q420 746 452 656 Z" fill="{sh}" stroke-width="9" transform="translate(5 7)"/>'
            f'<path d="M448 650 Q540 560 632 650 Q660 740 616 806 Q540 860 464 806 Q420 740 448 650 Z" fill="{skin}" stroke-width="9"/>'
            f'<path d="M458 660 Q482 612 530 600 Q490 640 484 700 Q470 740 480 780 Q446 740 458 660 Z" fill="{lt}" stroke="none" opacity=".75"/>'
            f'<path d="M624 700 Q640 750 610 800 Q588 820 560 828 Q606 790 612 740 Z" fill="{sh}" stroke="none" opacity=".6"/>'
            # bristle crest: two rows of stiff spikes
            f'<path d="M476 604 L482 548 L500 598 L512 536 L528 596 L540 528 L552 596 L568 536 L580 598 L598 548 L604 604 Q540 572 476 604 Z" fill="{dk}" stroke-width="6"/><path d="M490 596 L496 562 M520 590 L526 552 M552 590 L556 552 M584 596 L590 562" stroke="#5a5470" stroke-width="4" opacity=".8"/>'
            # brow ridge, wrinkles, angry eyes with sclera, iris, highlight
            f'<path d="M462 676 Q496 650 530 684 L526 698 Q496 678 468 696 Z M618 676 Q584 650 550 684 L554 698 Q584 678 612 696 Z" fill="{sh}" stroke-width="6"/>'
            f'<ellipse cx="497" cy="708" rx="15" ry="9" fill="#fff3d8" stroke-width="5"/><ellipse cx="583" cy="708" rx="15" ry="9" fill="#fff3d8" stroke-width="5"/>'
            f'<circle cx="499" cy="709" r="6.5" fill="#7a2418" stroke="none"/><circle cx="581" cy="709" r="6.5" fill="#7a2418" stroke="none"/><circle cx="497" cy="707" r="2" fill="#fff4d6" stroke="none"/><circle cx="579" cy="707" r="2" fill="#fff4d6" stroke="none"/>'
            f'<path d="M520 690 Q540 700 560 690 M526 702 Q540 712 554 702" fill="none" stroke="{sh}" stroke-width="5" opacity=".8"/>'
            # tusks sweeping up past the snout
            f'<path d="M474 800 Q448 778 452 726 Q470 756 494 774 Z M606 800 Q632 778 628 726 Q610 756 586 774 Z" fill="#f4ecd6" stroke-width="6"/><path d="M468 786 Q454 764 456 738" fill="none" stroke="#fff4d6" stroke-width="3" opacity=".8"/>'
            # long snout: shadow side, body, top light, nostril disc, nostrils, mouth line
            f'<path d="M486 728 Q540 706 594 728 Q620 784 566 812 Q540 820 514 812 Q460 784 486 728 Z" fill="{pks}" stroke-width="8" transform="translate(4 5)"/>'
            f'<path d="M484 724 Q540 702 596 724 Q618 780 564 808 Q540 816 516 808 Q462 780 484 724 Z" fill="{pk}" stroke-width="8"/>'
            f'<path d="M498 734 Q540 718 582 734" fill="none" stroke="#f0cccc" stroke-width="7" opacity=".85"/>'
            f'<ellipse cx="540" cy="772" rx="34" ry="22" fill="{pks}" stroke-width="6"/><ellipse cx="524" cy="772" rx="8" ry="11" fill="{INK}" stroke="none"/><ellipse cx="556" cy="772" rx="8" ry="11" fill="{INK}" stroke="none"/>'
            f'<path d="M500 798 Q540 814 580 798" fill="none" stroke-width="6"/><path d="M500 740 q-8 12 -4 24 M580 740 q8 12 4 24" fill="none" stroke="{pks}" stroke-width="4"/>')

def lion_mane(c1, c2, view="front"):
    cx = 518 if view == "side" else (548 if view == "three_quarter" else 540)
    cy = 724 if view == "side" else 720
    out = ""
    for ring, (r, col, n) in enumerate(((190, c2, 16), (160, c1, 14))):
        for i in range(n):
            a = i * 2 * math.pi / n + ring * .2
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            out += f'<path d="M{cx + 90 * math.cos(a - .22):.0f} {cy + 90 * math.sin(a - .22):.0f} Q{x + 18 * math.cos(a - 1.2):.0f} {y + 18 * math.sin(a - 1.2):.0f} {x:.0f} {y:.0f} Q{x + 18 * math.cos(a + 1.2):.0f} {y + 18 * math.sin(a + 1.2):.0f} {cx + 90 * math.cos(a + .22):.0f} {cy + 90 * math.sin(a + .22):.0f} Z" fill="{col}" stroke-width="6"/>'
    return out
def lion_head(skin, cream):
    lt, sh = mix(skin, "#fff7e2", .3), mix(skin, "#2c1d12", .3); dk = mix(skin, "#2c1d12", .18)
    return (# ears with inner
            f'<circle cx="462" cy="606" r="26" fill="{skin}" stroke-width="7"/><circle cx="618" cy="606" r="26" fill="{skin}" stroke-width="7"/><circle cx="462" cy="608" r="12" fill="#c98b6c" stroke="none"/><circle cx="618" cy="608" r="12" fill="#c98b6c" stroke="none"/>'
            f'<path d="M456 656 Q544 568 632 656 Q658 746 616 810 Q544 862 470 810 Q426 746 456 656 Z" fill="{sh}" stroke-width="9" transform="translate(5 7)"/>'
            f'<path d="M452 650 Q540 566 628 650 Q652 740 612 806 Q540 856 468 806 Q428 740 452 650 Z" fill="{skin}" stroke-width="9"/>'
            f'<path d="M462 664 Q484 618 528 604 Q494 646 490 700 Q478 740 488 776 Q452 740 462 664 Z" fill="{lt}" stroke="none" opacity=".7"/>'
            # forehead furrows and heavy brow
            f'<path d="M512 598 Q540 588 568 598 M520 612 Q540 604 560 612 M530 626 Q540 620 550 626" fill="none" stroke="{dk}" stroke-width="5"/>'
            f'<path d="M458 690 Q494 660 530 696 L526 710 Q494 688 462 708 Z M622 690 Q586 660 550 696 L554 710 Q586 688 618 708 Z" fill="{dk}" stroke-width="6"/>'
            f'<ellipse cx="496" cy="718" rx="16" ry="10" fill="#ffe27a" stroke-width="5"/><ellipse cx="584" cy="718" rx="16" ry="10" fill="#ffe27a" stroke-width="5"/>'
            f'<ellipse cx="497" cy="718" rx="4.5" ry="9" fill="{INK}" stroke="none"/><ellipse cx="583" cy="718" rx="4.5" ry="9" fill="{INK}" stroke="none"/><circle cx="494" cy="714" r="2" fill="#fff4d6" stroke="none"/><circle cx="580" cy="714" r="2" fill="#fff4d6" stroke="none"/>'
            # nose bridge, two whisker pads, nose leather, open mouth with fangs and tongue
            f'<path d="M524 700 L520 746 M556 700 L560 746" fill="none" stroke="{dk}" stroke-width="4" opacity=".7"/>'
            f'<path d="M484 752 Q512 730 540 756 Q568 730 596 752 Q614 800 540 826 Q466 800 484 752 Z" fill="{cream}" stroke-width="8"/><path d="M494 760 Q512 744 536 762" fill="none" stroke="#fff4d6" stroke-width="5" opacity=".8"/>'
            f'<path d="M516 736 H564 L552 762 Q540 770 528 762 Z" fill="#a8423a" stroke-width="6"/><path d="M524 742 H540" stroke="#d98080" stroke-width="4" opacity=".8"/>'
            f'<path d="M496 788 Q540 842 584 788 Q540 806 496 788 Z" fill="#7e1218" stroke-width="6"/><path d="M522 808 Q540 826 558 808 Q540 820 522 808 Z" fill="#d9565a" stroke="none"/>'
            f'<path d="M502 790 l8 24 l8 -22 M578 790 l-8 24 l-8 -22" fill="#fff4d6" stroke-width="4"/>'
            + "".join(f'<circle cx="{x}" cy="{y}" r="2.6" fill="{dk}" stroke="none"/>' for x, y in ((498, 770), (508, 778), (498, 782), (582, 770), (572, 778), (582, 782)))
            + f'<path d="M472 768 H500 M474 782 H502 M608 768 H580 M606 782 H578" stroke="{INK}" stroke-width="3.5" opacity=".55"/>')

def boar_head_side(skin, dk):
    """True side-profile boar head (facing +1 right, mirrored via F._mirror) covering human side skull completely."""
    lt, sh = mix(skin, "#fff7e2", .28), mix(skin, "#221638", .32)
    pk, pks, pkl = "#cf9a96", "#a4706e", "#f0cccc"
    return (
        # stiff curved bristle crest along back & crown of skull
        f'<path d="M422 766 L396 742 L418 712 L394 684 L424 654 L406 616 L444 596 L438 552 L480 572 L494 532 L528 566 L552 544 L564 584 Q492 590 450 644 Q428 696 436 774 Z" fill="{dk}" stroke-width="6.5" stroke-linejoin="round"/>'
        f'<path d="M418 680 L446 668 M430 622 L462 618 M468 576 L496 584 M510 562 L526 582" stroke="#5a5470" stroke-width="4" opacity=".82"/>'
        # far ear peeking slightly behind crown
        f'<path d="M512 616 L544 552 Q568 572 560 618 Z" fill="{sh}" stroke-width="6.5"/>'
        # main side cranium, cheek, and lower jaw (covers occ_x=420..jaw_x=632, y=582..904 completely)
        f'<path d="M424 720 Q416 612 512 586 Q604 584 646 666 Q658 740 648 824 Q634 888 566 902 Q486 904 454 854 Q426 802 424 720 Z" fill="{sh}" stroke-width="9" transform="translate(5 6)"/>'
        f'<path d="M420 716 Q412 608 508 582 Q600 580 642 662 Q654 736 644 820 Q630 884 562 898 Q482 900 450 850 Q422 798 420 716 Z" fill="{skin}" stroke-width="9"/>'
        # sunlit upper cheek & temple plane + core shadow along jaw
        f'<path d="M446 680 Q474 612 556 602 Q518 648 510 710 Q494 764 514 812 Q458 784 446 680 Z" fill="{lt}" stroke="none" opacity=".68"/>'
        f'<path d="M454 832 Q512 886 588 874 Q626 854 634 812 Q600 858 532 862 Q486 860 454 832 Z" fill="{sh}" stroke="none" opacity=".58"/>'
        # near upright pointed boar ear with pink inner shell
        f'<path d="M456 644 L434 554 Q482 558 514 616 Q492 642 456 644 Z" fill="{skin}" stroke-width="7.5" stroke-linejoin="round"/>'
        f'<path d="M462 632 L448 578 Q478 584 498 618 Z" fill="{pk}" stroke="none"/>'
        # projecting tapering side boar snout
        f'<path d="M582 700 Q644 706 696 734 Q712 764 696 798 Q646 822 574 816 Q560 760 582 700 Z" fill="{pks}" stroke-width="8" transform="translate(4 5)"/>'
        f'<path d="M580 696 Q642 702 694 730 Q708 760 694 794 Q644 818 572 812 Q558 756 580 696 Z" fill="{pk}" stroke-width="8"/>'
        f'<path d="M594 712 Q644 718 682 738" fill="none" stroke="{pkl}" stroke-width="6.5" opacity=".84" stroke-linecap="round"/>'
        # nostril disc & dark nostril
        f'<ellipse cx="690" cy="762" rx="18" ry="30" fill="{pks}" stroke-width="6.5"/>'
        f'<ellipse cx="694" cy="758" rx="6.5" ry="11" fill="{INK}" stroke="none"/>'
        # fierce furrowed brow, dark upper lash rim & crimson side eye with dual warm-ivory glints
        f'<path d="M532 676 Q574 652 618 688 L610 704 Q574 682 536 700 Z" fill="{sh}" stroke-width="6"/>'
        f'<ellipse cx="576" cy="708" rx="17.5" ry="10.2" fill="#fff3d8" stroke="#2b1e1a" stroke-width="5.2"/>'
        f'<path d="M558 706 Q576 694 594 705" fill="none" stroke="#231917" stroke-width="4.5" stroke-linecap="round"/>'
        f'<circle cx="582" cy="709" r="6.8" fill="#8e2018" stroke="none"/>'
        f'<circle cx="583.5" cy="709.5" r="3.0" fill="#231917" stroke="none"/>'
        f'<circle cx="579.5" cy="705.5" r="2.6" fill="#fff6dc" stroke="none"/>'
        f'<circle cx="585.5" cy="712.0" r="1.3" fill="#fff6dc" opacity=".88" stroke="none"/>'
        # snout wrinkle folds, fierce mouth line & subtle far-tusk peek
        f'<path d="M602 726 q8 11 4 24 M622 732 q8 11 4 22 M642 740 q7 9 3 18" fill="none" stroke="{pks}" stroke-width="4.2" opacity=".86" stroke-linecap="round"/>'
        f'<path d="M552 824 Q608 846 662 812" fill="none" stroke="#2b1e1a" stroke-width="6.8" stroke-linecap="round"/>'
        f'<path d="M652 818 Q684 804 694 768 Q676 786 658 798 Z" fill="#e6dcc2" stroke="#2b1e1a" stroke-width="5.2" stroke-linejoin="round"/>'
        # bold curved ivory near tusk sweeping upward from lower jaw
        f'<path d="M594 838 Q656 824 676 756 Q648 788 610 806 Z" fill="#f6eed8" stroke="#2b1e1a" stroke-width="6.5" stroke-linejoin="round"/>'
        f'<path d="M610 824 Q648 806 666 770" fill="none" stroke="#fff6dc" stroke-width="3.6" opacity=".92" stroke-linecap="round"/>'
    )


def boar_head_tq(skin, dk):
    """3/4-profile boar head (facing +1 right, mirrored via F._mirror) aligned to 3/4 skull."""
    lt, sh = mix(skin, "#fff7e2", .28), mix(skin, "#221638", .32)
    pk, pks, pkl = "#cf9a96", "#a4706e", "#f0cccc"
    return (
        f'<path d="M446 654 L424 568 Q466 574 500 618 Z M626 646 L646 572 Q612 576 588 616 Z" fill="{skin}" stroke-width="7"/>'
        f'<path d="M450 640 L438 592 Q462 598 484 622 Z M622 634 L636 592 Q614 598 598 620 Z" fill="{pk}" stroke="none"/>'
        f'<path d="M446 660 Q544 566 640 656 Q674 748 634 820 Q558 878 474 822 Q418 750 446 660 Z" fill="{sh}" stroke-width="9" transform="translate(5 7)"/>'
        f'<path d="M442 654 Q540 560 636 650 Q668 742 628 814 Q554 872 470 816 Q414 744 442 654 Z" fill="{skin}" stroke-width="9"/>'
        f'<path d="M452 666 Q478 616 530 604 Q492 646 486 706 Q472 746 484 786 Q444 746 452 666 Z" fill="{lt}" stroke="none" opacity=".72"/>'
        f'<path d="M466 606 L472 548 L494 598 L508 536 L528 594 L544 528 L558 594 L576 540 L590 598 L608 556 L612 606 Q540 572 466 606 Z" fill="{dk}" stroke-width="6"/>'
        f'<path d="M472 678 Q508 652 544 686 L538 700 Q508 680 478 698 Z M630 678 Q602 654 574 686 L578 700 Q602 680 624 696 Z" fill="{sh}" stroke-width="6"/>'
        f'<ellipse cx="512" cy="708" rx="15.5" ry="9.5" fill="#fff3d8" stroke="#2b1e1a" stroke-width="5"/><ellipse cx="598" cy="708" rx="13.5" ry="9.0" fill="#fff3d8" stroke="#2b1e1a" stroke-width="5"/>'
        f'<path d="M496 706 Q512 695 528 706 M584 706 Q598 696 612 706" fill="none" stroke="#231917" stroke-width="4.0" stroke-linecap="round"/>'
        f'<circle cx="515" cy="709" r="6.5" fill="#8e2018" stroke="none"/><circle cx="600" cy="709" r="6.0" fill="#8e2018" stroke="none"/>'
        f'<circle cx="516" cy="709.5" r="2.8" fill="#231917" stroke="none"/><circle cx="601" cy="709.5" r="2.5" fill="#231917" stroke="none"/>'
        f'<circle cx="512.5" cy="706" r="2.5" fill="#fff6dc" stroke="none"/><circle cx="598" cy="706" r="2.2" fill="#fff6dc" stroke="none"/>'
        # bold sweeping ivory tusks (near left + far right) with warm-ivory highlights
        f'<path d="M496 808 Q464 784 470 724 Q492 758 518 778 Z M628 800 Q662 778 658 720 Q638 754 610 774 Z" fill="#f6eed8" stroke="#2b1e1a" stroke-width="6.2" stroke-linejoin="round"/>'
        f'<path d="M490 794 Q472 770 474 738 M634 786 Q652 764 652 734" fill="none" stroke="#fff6dc" stroke-width="3.0" opacity=".90" stroke-linecap="round"/>'
        # 3/4 projecting snout
        f'<path d="M512 726 Q574 704 628 728 Q658 782 602 814 Q572 824 542 814 Q490 786 512 726 Z" fill="{pks}" stroke-width="8" transform="translate(4 5)"/>'
        f'<path d="M510 722 Q572 700 626 724 Q654 778 600 810 Q570 820 540 810 Q488 782 510 722 Z" fill="{pk}" stroke-width="8"/>'
        f'<path d="M524 734 Q572 718 614 734" fill="none" stroke="{pkl}" stroke-width="6.5" opacity=".84"/>'
        f'<ellipse cx="582" cy="770" rx="34" ry="23" fill="{pks}" stroke-width="6"/>'
        f'<ellipse cx="566" cy="770" rx="7.5" ry="11" fill="{INK}" stroke="none"/><ellipse cx="598" cy="770" rx="7.5" ry="11" fill="{INK}" stroke="none"/>'
        f'<path d="M522 802 Q568 820 612 800" fill="none" stroke-width="6"/>'
    )


def lion_head_side(skin, cream):
    """True side-profile fierce lioness head (facing +1 right, mirrored via F._mirror) for Narasimhi."""
    lt, sh = mix(skin, "#fff7e2", .28), mix(skin, "#2c1d12", .32)
    dk = mix(skin, "#2c1d12", .20)
    return (
        # rounded lion ear
        f'<circle cx="484" cy="604" r="28" fill="{skin}" stroke-width="7"/><circle cx="486" cy="606" r="13" fill="#c98b6c" stroke="none"/>'
        # main side head covering human skull completely
        f'<path d="M424 716 Q420 606 520 584 Q612 586 648 666 Q664 744 646 826 Q624 890 554 900 Q474 900 444 846 Q420 790 424 716 Z" fill="{sh}" stroke-width="9" transform="translate(5 6)"/>'
        f'<path d="M420 712 Q416 602 516 580 Q608 582 644 662 Q660 740 642 822 Q620 886 550 896 Q470 896 440 842 Q416 786 420 712 Z" fill="{skin}" stroke-width="9"/>'
        f'<path d="M444 676 Q472 612 548 600 Q512 644 506 704 Q492 752 508 796 Q456 768 444 676 Z" fill="{lt}" stroke="none" opacity=".68"/>'
        # fierce brow & amber eye
        f'<path d="M532 686 Q574 660 618 696 L610 712 Q574 690 538 708 Z" fill="{dk}" stroke-width="6"/>'
        f'<ellipse cx="578" cy="718" rx="17" ry="10.5" fill="#ffe27a" stroke-width="5"/>'
        f'<ellipse cx="584" cy="718" rx="4.5" ry="9" fill="{INK}" stroke="none"/><circle cx="581" cy="714" r="2.2" fill="#fff4d6" stroke="none"/>'
        # projecting cream lion muzzle, nose leather, roaring mouth & fangs
        f'<path d="M582 730 Q646 720 676 756 Q682 794 648 814 Q606 822 574 794 Z" fill="{cream}" stroke-width="7.5"/>'
        f'<path d="M650 734 L678 746 L666 770 Q652 772 646 756 Z" fill="#a8423a" stroke-width="5.5"/>'
        f'<path d="M576 798 Q628 846 668 806 Q632 822 576 798 Z" fill="#7e1218" stroke-width="6"/>'
        f'<path d="M618 804 l8 24 l9 -20 M646 802 l6 20 l8 -18" fill="#fff4d6" stroke-width="3.8"/>'
        f'<path d="M598 768 H632 M600 780 H634" stroke="{INK}" stroke-width="3.2" opacity=".55"/>'
    )


def lion_head_tq(skin, cream):
    """3/4-profile lioness head (facing +1 right, mirrored via F._mirror) for Narasimhi."""
    return f'<g transform="translate(556 720) scale(0.96 1.0) translate(-540 -720)">{lion_head(skin, cream)}</g>'



# ---------------------------------------------------------------- face personas (round 1): each shakti gets her own brows, lips, eye make-up, blush and forehead mark
import re as _re
_NUM = _re.compile(r"-?\d+(?:\.\d+)?")
PERSONA = dict(
    chandika=dict(brow=dict(dy=-4, inner=-1, outer=-3, arch=-5, th=10.5, taper=.42), lip=dict(col="#c8323c", w=21, tu=6.5, tl=8.5, cup=5.5, sm=1.6), eyeshadow="#d89078", wing=15, lowlash=True, blush=("#f29688", 24, .34), mark="bindi_chandika", lid=.08, nose="slender",
                  calm_sm=1.6),
    brahmani=dict(brow=dict(dy=-8, inner=-2, outer=2, arch=-4, th=9, taper=.55), lip=dict(col="#c98a80", w=19, tu=5, tl=7, cup=5, sm=1.2), eyeshadow="#c8b8e0", wing=0, lowlash=False, blush=("#f0b8a0", 20, .3), mark="dot_gold", lid=.2, nose="slender",
                  calm_sm=1.2, tint="#fff4d0"),
    maheshvari=dict(brow=dict(dy=2, inner=3, outer=-1, arch=6, th=12, taper=.35), lip=dict(col="#7a3a6a", w=22, tu=6, tl=8, cup=3, sm=-.6), eyeshadow="#8a70b0", wing=14, lowlash=False, blush=("#c8a8d0", 18, .25), mark="third_eye", lid=.12, nose="strong",
                    calm_sm=-.6),
    kaumari=dict(brow=dict(dy=-6, inner=0, outer=-4, arch=-2, th=9, taper=.6), lip=dict(col="#e0605a", w=17, tu=7, tl=9, cup=7, sm=3.2), eyeshadow="#e8a070", wing=0, lowlash=True, blush=("#ff8c78", 34, .55), mark="bindi_red",
                 calm_sm=3.2),
    vaishnavi=dict(brow=dict(dy=-2, inner=-1, outer=3, arch=0, th=10, taper=.5), lip=dict(col="#c8506a", w=20, tu=6, tl=8, cup=5, sm=2.2), eyeshadow="#7ea8d8", wing=10, lowlash=False, blush=("#e090a8", 24, .35), mark="urdhva", nose="soft",
                   calm_sm=2.2),
    aindri=dict(brow=dict(dy=-4, inner=3, outer=-9, arch=-8, th=12, taper=.3), lip=dict(col="#b8204a", w=23, tu=8, tl=11, cup=5, sm=.8), eyeshadow="#e8c050", wing=26, lowlash=True, blush=("#f0a090", 26, .4), mark="bindi_gold",
                calm_sm=.8),
    parvati=dict(brow=dict(dy=-4, inner=-1, outer=-2, arch=-4, th=9.8, taper=.48), lip=dict(col="#c8484c", w=19, tu=6, tl=8, cup=5.5, sm=2.4), eyeshadow="#c89a78", wing=10, lowlash=True, blush=("#f2a08c", 24, .34), mark="bindi_red", lid=.14, nose="slender",
                 calm_sm=2.4),
    lakshmi=dict(brow=dict(dy=-5, inner=-1, outer=-2, arch=-5, th=10.0, taper=.45), lip=dict(col="#c83244", w=20, tu=6.5, tl=8.5, cup=6.0, sm=2.6), eyeshadow="#e0a878", wing=13, lowlash=True, blush=("#f49c8c", 25, .36), mark="bindi_chandika", lid=.12, nose="slender",
                 calm_sm=2.6),
    saraswati=dict(brow=dict(dy=-6, inner=-2, outer=1, arch=-4, th=9.2, taper=.52), lip=dict(col="#c97a78", w=19, tu=5.5, tl=7.5, cup=5.0, sm=1.8), eyeshadow="#c8c0d8", wing=6, lowlash=False, blush=("#f0b8a8", 20, .28), mark="dot_gold", lid=.18, nose="slender",
                   calm_sm=1.8),
    chamunda=dict(brow=dict(dy=2, inner=4, outer=-4, arch=7, th=12.5, taper=.30), lip=dict(col="#9a1e2e", w=22, tu=6.5, tl=9.0, cup=4.0, sm=-1.2), eyeshadow="#6a3a58", wing=18, lowlash=True, blush=("#a85266", 20, .26), mark="third_eye", lid=.04, nose="strong",
                  calm_sm=-1.2),
)
def _fmt(a): return " ".join(f"{v:.0f}" for v in a)
def _persona_brow(base, P, sgn):
    """base 'M x y Q cx cy x2 y2' brow path; returns same-form numbers moved by persona (dy raise, inner/outer end dy, arch)"""
    x, y, cx, cy, x2, y2 = [float(v) for v in _NUM.findall(base)]
    b = P["brow"]
    if sgn < 0:  # left brow: starts outer, ends inner
        y += b["outer"]; y2 += b["inner"]
    else:
        y += b["inner"]; y2 += b["outer"]
    return x, y + b["dy"], cx, cy + b["dy"] + b["arch"], x2, y2 + b["dy"]
def _brow_shape(x, y, cx, cy, x2, y2, th, taper, sgn):
    """tapered filled brow along a quadratic: thick toward the inner end, thin at the tail"""
    n = 12; L = []; R = []
    for i in range(n + 1):
        t = i / n; px, py = _q((x, y), (cx, cy), (x2, y2), t)
        tx, ty = _q((x, y), (cx, cy), (x2, y2), min(1, t + .04)); ux, uy = _q((x, y), (cx, cy), (x2, y2), max(0, t - .04))
        dx, dy = tx - ux, ty - uy; m = math.hypot(dx, dy) or 1; nx, ny = -dy / m, dx / m
        inner_t = t if sgn < 0 else 1 - t           # 0 outer ... 1 inner
        w = th * (taper + (1 - taper) * math.sin(min(1, inner_t * 1.15 + .12) * math.pi * .5)) * .5
        L.append((px + nx * w, py + ny * w)); R.append((px - nx * w, py - ny * w))
    pts = L + R[::-1]
    return "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in pts) + " Z"
def _lips(P, dyc, em):
    l = P["lip"]; w, tu, tl, cup, sm = l["w"], l["tu"], l["tl"], l["cup"], l["sm"]
    if em in ("stern", "fierce"): sm -= 2.5
    if em == "smile": sm += 3
    c = max(5, w * .28)
    up = (f"M{-w} {-sm:.1f} Q{-w * .5:.1f} {-tu - sm * .3:.1f} {-c} {-tu * 1.05 - 1:.1f} Q0 {-tu * .55 + sm * .5:.1f} {c} {-tu * 1.05 - 1:.1f} Q{w * .5:.1f} {-tu - sm * .3:.1f} {w} {-sm:.1f} "
          f"Q0 {sm * 1.5:.1f} {-w} {-sm:.1f} Z")
    lo = (f"M{-w} {-sm:.1f} Q0 {sm * 1.5:.1f} {w} {-sm:.1f} Q{w * .55:.1f} {sm * .9 + tl * 1.5:.1f} 0 {sm * .9 + tl * 1.6:.1f} Q{-w * .55:.1f} {sm * .9 + tl * 1.5:.1f} {-w} {-sm:.1f} Z")
    col = l["col"]; dk = mix(col, "#221638", .3); lt = mix(col, "#fff7e2", .5)
    return (f'<g transform="translate(540 {868 + dyc:.0f})"><path d="{lo}" fill="{col}" stroke="{dk}" stroke-width="4.5"/><path d="{up}" fill="{mix(col, "#221638", .12)}" stroke="{dk}" stroke-width="4.5"/>'
            f'<path d="M{-w * .3:.1f} {sm * .9 + tl * .9:.1f} Q0 {sm * .9 + tl * 1.2:.1f} {w * .3:.1f} {sm * .9 + tl * .9:.1f}" fill="none" stroke="{lt}" stroke-width="3.5" opacity=".75" stroke-linecap="round"/></g>')
def _eyes_overlay(P, eh, sk):
    out = ""
    for cx, sg in ((492, -1), (588, 1)):
        y0 = 752 - eh + 1
        out += (f'<path d="M{cx - 29} {y0 + 2:.0f} Q{cx} {y0 - 30:.0f} {cx + 29} {y0 + 2:.0f} Q{cx} {y0 - 12:.0f} {cx - 29} {y0 + 2:.0f} Z" fill="{P["eyeshadow"]}" opacity=".5" stroke="none"/>')
        if P["wing"]:
            ox = cx + sg * 27; out += f'<path d="M{ox} {y0 + 2:.0f} Q{ox + sg * P["wing"] * .5:.0f} {y0 - 4:.0f} {ox + sg * (P["wing"] + 6)} {y0 - P["wing"] * .5 - 4:.0f} Q{ox + sg * P["wing"] * .6:.0f} {y0 + 4:.0f} {ox - sg * 4} {y0 + 9:.0f} Z" fill="#1a1020" stroke="none"/>'
        if P["lowlash"]:
            out += "".join(f'<path d="M{cx + sg * (14 + i * 7)} {752 + eh - 1:.0f} l{sg * 3} 6" stroke="#1a1020" stroke-width="3.5" fill="none"/>' for i in range(3))
    return out
def _mark(kind, hc="#2b2220"):
    y = 697
    if kind == "dot_gold": return f'<circle cx="540" cy="{y}" r="6" fill="#e8c050" stroke-width="3"/>'
    if kind == "bindi_red": return f'<circle cx="540" cy="{y}" r="7.5" fill="#c0262c" stroke-width="3"/><circle cx="538" cy="{y - 2}" r="2.2" fill="#ff9a90" stroke="none"/>'
    if kind == "bindi_chandika": return (f'<path d="M540 {y - 13} Q547 {y - 2} 540 {y + 11} Q533 {y - 2} 540 {y - 13} Z" fill="#c81e28" stroke="#6e1018" stroke-width="2.5"/>'
                                          f'<circle cx="540" cy="{y + 1}" r="3.4" fill="#ffcf66" stroke="none"/><path d="M524 {y + 6} Q540 {y + 18} 556 {y + 6}" fill="none" stroke="#f2c14e" stroke-width="3.2" stroke-linecap="round"/>')
    if kind == "bindi_gold": return f'<path d="M540 {y - 11} L548 {y} L540 {y + 11} L532 {y} Z" fill="#f2c14e" stroke-width="3.5"/><circle cx="540" cy="{y}" r="3" fill="#c0262c" stroke="none"/>'
    if kind == "urdhva": return f'<path d="M526 {y - 14} V{y + 6} Q540 {y + 16} 554 {y + 6} V{y - 14}" fill="none" stroke="#f6f0e0" stroke-width="6"/><path d="M540 {y - 12} V{y + 8}" stroke="#c0262c" stroke-width="5"/>'
    if kind == "third_eye": return (f'<path d="M533 {y - 14} Q540 {y + 20} 547 {y - 14} Q540 {y - 20} 533 {y - 14} Z" fill="#fffdf6" stroke-width="3.5" transform="rotate(0)"/><ellipse cx="540" cy="{y - 4}" rx="3.2" ry="7" fill="#c0262c" stroke="none"/>'
                                    '<path d="M508 684 H572 M508 694 H572 M512 704 H568" stroke="#e8e4f0" stroke-width="3.5" opacity=".85" stroke-linecap="round"/>' )
    return ""

def _norm_view(view):
    """Normalize view aliases to canonical 'front' | 'three_quarter' | 'side'."""
    if not view:
        return "front"
    vn = str(view).strip().lower().replace("-", "_").replace("/", "_")
    if vn in ("3_4", "34", "three_quarter", "threequarter", "3_4_left", "3_4_right", "three_quarter_left", "three_quarter_right", "tq_left", "tq_right"):
        return "three_quarter"
    if vn in ("side", "profile", "side_left", "side_right", "profile_left", "profile_right"):
        return "side"
    return "front"

def _mark_view(F, kind):
    """Perspective-wrapped forehead bindi / tilak / third_eye hugging the 3/4 and side brow plane cleanly (mirrored via F._mirror)."""
    if not kind or F.view == "front":
        return
    if F.view == "three_quarter":
        m = _mark(kind)
        if not m:
            return
        # 3/4 forehead midline shifted toward facing side (+x) with realistic horizontal foreshortening
        if kind == "third_eye":
            svg = (
                '<path d="M530 683 Q566 689 596 681 M528 693 Q566 699 598 691 M532 703 Q566 709 594 701" '
                'fill="none" stroke="#efe9f4" stroke-width="3.6" opacity=".92" stroke-linecap="round"/>'
                '<path d="M566 680 Q573 696 566 711 Q559 696 566 680 Z" fill="#faf2dc" stroke="#2b1e1a" stroke-width="3.0"/>'
                '<ellipse cx="566.5" cy="696" rx="3.0" ry="6.8" fill="#c0262c" stroke="none"/>'
                '<circle cx="565.5" cy="693" r="1.5" fill="#faf2dc" stroke="none"/>'
            )
        else:
            svg = (
                f'<g transform="translate(567 696) scale(0.84 1.0) translate(-540 -697)" opacity=".20">{m}</g>'
                f'<g transform="translate(566 694) scale(0.84 1.0) translate(-540 -697)">{m}</g>'
            )
        F.add("face", F._mirror(svg))
    elif F.view == "side":
        hm = F._head_metrics_side()
        fx = hm["brow_x"] - 4.8
        y = 696.0
        if kind == "third_eye":
            # Perspective-wrapped ash tripundra sweeping gently back toward temple + foreshortened vertical almond third eye at brow edge
            svg = (
                f'<path d="M{fx - 34:.1f} {y - 12:.1f} Q{fx - 14:.1f} {y - 15:.1f} {fx + 2:.1f} {y - 11:.1f} '
                f'M{fx - 36:.1f} {y - 2:.1f} Q{fx - 14:.1f} {y - 5:.1f} {fx + 3:.1f} {y - 1:.1f} '
                f'M{fx - 32:.1f} {y + 8:.1f} Q{fx - 12:.1f} {y + 5:.1f} {fx + 2:.1f} {y + 8:.1f}" '
                f'fill="none" stroke="#efe9f4" stroke-width="3.6" opacity=".92" stroke-linecap="round"/>'
                f'<path d="M{fx - 1.5:.1f} {y - 14:.1f} Q{fx + 3.8:.1f} {y + 1:.1f} {fx - 1.5:.1f} {y + 15:.1f} '
                f'Q{fx - 6.8:.1f} {y + 1:.1f} {fx - 1.5:.1f} {y - 14:.1f} Z" fill="#faf2dc" stroke="#2b1e1a" stroke-width="2.8"/>'
                f'<ellipse cx="{fx - 0.8:.1f}" cy="{y + 0.5:.1f}" rx="2.2" ry="6.5" fill="#c0262c" stroke="none"/>'
                f'<circle cx="{fx - 1.4:.1f}" cy="{y - 2.4:.1f}" r="1.4" fill="#faf2dc" stroke="none"/>'
            )
        elif kind == "urdhva":
            # Horizontally foreshortened Vaishnava urdhva-pundra hugging curved profile forehead
            svg = (
                f'<path d="M{fx - 8.5:.1f} {y - 15:.1f} V{y + 6:.1f} Q{fx - 2.5:.1f} {y + 13:.1f} {fx + 2.5:.1f} {y + 6:.1f} V{y - 15:.1f}" '
                f'fill="none" stroke="#f6f0e0" stroke-width="4.6" stroke-linecap="round"/>'
                f'<path d="M{fx - 2.5:.1f} {y - 12:.1f} V{y + 8:.1f}" stroke="#c0262c" stroke-width="3.8" stroke-linecap="round"/>'
            )
        elif kind == "bindi_chandika":
            svg = (
                f'<path d="M{fx - 1.0:.1f} {y - 13:.1f} Q{fx + 3.5:.1f} {y - 1:.1f} {fx - 1.0:.1f} {y + 11:.1f} '
                f'Q{fx - 5.8:.1f} {y - 1:.1f} {fx - 1.0:.1f} {y - 13:.1f} Z" fill="#c81e28" stroke="#6e1018" stroke-width="2.3"/>'
                f'<ellipse cx="{fx - 0.8:.1f}" cy="{y + 1:.1f}" rx="2.2" ry="3.0" fill="#ffcf66" stroke="none"/>'
                f'<path d="M{fx - 10:.1f} {y + 7:.1f} Q{fx - 2:.1f} {y + 15:.1f} {fx + 4:.1f} {y + 8:.1f}" '
                f'fill="none" stroke="#f2c14e" stroke-width="2.6" stroke-linecap="round"/>'
            )
        elif kind == "bindi_gold":
            svg = (
                f'<path d="M{fx - 1.0:.1f} {y - 11:.1f} L{fx + 3.4:.1f} {y:.1f} L{fx - 1.0:.1f} {y + 11:.1f} L{fx - 5.4:.1f} {y:.1f} Z" '
                f'fill="#f2c14e" stroke="#2b1e1a" stroke-width="2.6"/>'
                f'<ellipse cx="{fx - 1.0:.1f}" cy="{y:.1f}" rx="2.0" ry="2.8" fill="#c0262c" stroke="none"/>'
            )
        elif kind == "dot_gold":
            svg = (
                f'<ellipse cx="{fx - 1.0:.1f}" cy="{y:.1f}" rx="3.8" ry="6.2" fill="#e8c050" stroke="#2b1e1a" stroke-width="2.5"/>'
                f'<circle cx="{fx - 1.8:.1f}" cy="{y - 2:.1f}" r="1.5" fill="#faf2dc" stroke="none"/>'
            )
        else:
            svg = (
                f'<ellipse cx="{fx - 1.0:.1f}" cy="{y:.1f}" rx="4.2" ry="7.4" fill="#c0262c" stroke="#2b1e1a" stroke-width="2.6"/>'
                f'<ellipse cx="{fx - 2.0:.1f}" cy="{y - 2.2:.1f}" rx="1.4" ry="2.4" fill="#f49c8c" stroke="none"/>'
            )
        F.add("face", F._mirror(svg))

_NOSE_OLD = {"classic": [
                 r'<path d="M540 76[56] Q532 8(?:08|10) 51[89] 82[34] Q540 8(?:38|40) 56[12] 82[34]"[^>]*/>',
                 r'<path d="M55[36] 77[24] Q56[14] 80[46] 5(?:59|62) 82[02]"[^>]*/>',
                 r'<path d="M535 776 Q531 802 527 816"[^>]*/>',
                 r'<ellipse cx="539" cy="821" rx="8" ry="4\.5"[^>]*/>',
                 r'<circle cx="52[89]" cy="826"[^>]*/><circle cx="55[12]" cy="826"[^>]*/>',
             ],
             "aquiline": [r'<path d="M540 760 Q522 794 520 822 Q540 842 560 824"[^>]*/>', r'<path d="M554 770 Q562 806 560 822"[^>]*/>']}
def _nose(kind, sh_col, hi_col):
    """persona noses replacing the engine's: slender (fine bridge, small tip), strong (straight bridge, firm tip), soft (short, gently curved)"""
    if kind == "slender":
        return (f'<path d="M541 770 Q538 804 530 818 Q540 830 553 818" fill="none" stroke-width="5.5"/><path d="M552 778 Q558 806 553 818" fill="none" stroke="{sh_col}" stroke-width="6" opacity=".65"/>'
                f'<path d="M530 822 q-6 -2 -8 -8 M553 822 q6 -2 8 -8" fill="none" stroke-width="4"/><ellipse cx="541" cy="808" rx="3" ry="10" fill="{hi_col}" opacity=".6" stroke="none"/>')
    if kind == "strong":
        return (f'<path d="M538 762 Q538 800 522 820 Q540 840 560 822 Q552 812 546 806" fill="none" stroke-width="7.5"/><path d="M552 770 Q564 806 560 822" fill="none" stroke="{sh_col}" stroke-width="9" opacity=".7"/>'
                f'<circle cx="530" cy="826" r="3.4" fill="#2a1f45" stroke="none"/><circle cx="552" cy="826" r="3.4" fill="#2a1f45" stroke="none"/><ellipse cx="536" cy="800" rx="3" ry="14" fill="{hi_col}" opacity=".55" stroke="none"/>')
    if kind == "soft":
        return (f'<path d="M543 782 Q552 806 538 820 Q546 832 558 822" fill="none" stroke-width="6"/><path d="M552 786 Q560 808 556 820" fill="none" stroke="{sh_col}" stroke-width="7" opacity=".6"/>'
                f'<ellipse cx="540" cy="816" rx="12" ry="7" fill="{hi_col}" opacity=".5" stroke="none"/><circle cx="536" cy="826" r="2.6" fill="#2a1f45" stroke="none"/><circle cx="552" cy="826" r="2.6" fill="#2a1f45" stroke="none"/>')
    return ""
def _persona_register(pn, em):
    """register EXPR['p_<name>_<em>'] with persona-moved brows (the shapes themselves are redrawn by persona_face())"""
    import crayon_human as ch
    key = f"p_{pn}_{em}"
    if key in ch.EXPR: return key
    base = ch.EXPR.get(em, ch.EXPR["calm"]); P = PERSONA[pn]; e = dict(base)
    if em in ("calm", "smile", "stern", "fierce", "serene"): e["mouth"] = "soft"
    if P.get("lid") and em in ("calm", "serene"): e["lid"] = P["lid"]; e["gaze"] = (0, 2)
    ch.EXPR[key] = e; return key
def _extra_exprs():
    import crayon_human as ch
    ch.EXPR.setdefault("fierce", dict(brow=("M450 704 Q490 706 530 742", "M550 742 Q590 706 630 704"), mouth="stern", eye=11))
    ch.EXPR.setdefault("serene", dict(brow=None, mouth="smile", eye=12, lid=.2, gaze=(0, 2)))
_extra_exprs()
def persona_face(F, pn, em, dyc):
    """post-process the finished face layer: replace the shared brows / blush / soft mouth with the persona's own, add eye make-up and a forehead mark"""
    import crayon_human as ch
    P = PERSONA[pn]; e = ch.EXPR.get(getattr(F, "expr", None) or getattr(F, "expression", em), ch.EXPR.get(em, ch.EXPR["calm"])); brow = e["brow"] or ("M456 726 Q490 700 526 722", "M554 722 Q590 700 624 726")
    hc = F.hc if hasattr(F, "hc") else "#2b2220"
    face = F.layers["face"]; i = max((j for j, t in enumerate(face) if "<path transform" in t), default=len(face) - 1)
    s = face[i]
    new = ""
    for k, sg in ((0, -1), (1, 1)):
        a = _persona_brow(brow[k], P, sg)
        new += f'<path d="{_brow_shape(*a, P["brow"]["th"], P["brow"]["taper"], sg)}" fill="{hc}" stroke="{hc}" stroke-width="2" transform="translate(0 {F.brow_dy})"/>'
    s, nsub = _re.subn(r'<path transform="translate\(0 [-\d.]+\)" d="[^"]*" fill="none" stroke="[^"]*" stroke-width="9"/>', lambda m: new, s, count=1)
    if not nsub:
        s = _re.sub(r'<path transform="translate\(0 [-\d.]+\)" d="[^"]*" fill="[^"]*" stroke="none"/>', lambda m: new, s, count=1)
    bl = P["blush"]
    bl_svg = f'<ellipse cx="462" cy="812" rx="{bl[1] * 1.15:.0f}" ry="{bl[1] * .8:.0f}" fill="{bl[0]}" opacity="{bl[2]}" stroke="none"/><ellipse cx="618" cy="812" rx="{bl[1] * 1.15:.0f}" ry="{bl[1] * .8:.0f}" fill="{bl[0]}" opacity="{bl[2]}" stroke="none"/>'
    s = _re.sub(r'<ellipse cx="462" cy="810"[^>]*blush[^>]*/>\s*<ellipse cx="618" cy="810"[^>]*blush[^>]*/>', bl_svg, s, count=1)
    s = s.replace('<circle cx="460" cy="810" r="28" fill="#ff8c8c" opacity=".45" stroke="none"/><circle cx="620" cy="810" r="28" fill="#ff8c8c" opacity=".45" stroke="none"/>', bl_svg)
    if e["mouth"] == "soft" and "M518 868 Q540 874 562 868" in s:
        s = s.replace('<path d="M518 868 Q540 874 562 868" fill="none" stroke-width="7"/>', _lips(P, 0, em).replace(f"translate(540 {868}", "translate(540 868"))
        # the mouth group is already shifted by dyc: lips drawn inside it need no extra offset
    if P.get("nose") and F.nose_style in _NOSE_OLD:
        for rx_ in _NOSE_OLD[F.nose_style]: s = _re.sub(rx_, "", s, count=1)
        s += _nose(P["nose"], F.sk["shade"], F.sk["light"])
    s += "" if (e.get("eyes", "open") != "open" or float(getattr(F, "blink", 0.0) or 0.0) >= 0.5) else _eyes_overlay(P, e["eye"], F.sk)
    if pn == "chamunda" and float(getattr(F, "mouth_open", 0.0) or 0.0) < 0.25:
        # Fierce warm-ivory fangs emerging cleanly over Chamunda's lower lip
        s += (
            '<g transform="translate(540 868)">'
            '<path d="M-16 0 Q0 6 16 0 Q0 10 -16 0 Z" fill="#5e121a" stroke="none"/>'
            '<path d="M-15 1 L-11 16 L-6 2 Z M15 1 L11 16 L6 2 Z" fill="#fff4d6" stroke="#2b1e1a" stroke-width="2.4" stroke-linejoin="round"/>'
            '<path d="M-12 4 L-11 12 M12 4 L11 12" fill="none" stroke="#fff8e8" stroke-width="1.4" opacity=".9" stroke-linecap="round"/>'
            '</g>'
        )
    s += _mark(P["mark"])
    face[i] = s

def persona_face_tq(F, pn, em):
    """Apply persona lip fill, sculpted nose/lips, expressive upper lashes & warm-ivory glints, blush, and forehead mark in 3/4 view."""
    P = PERSONA[pn]
    face = F.layers["face"]
    col = P["lip"]["col"]
    up_col = mix(col, "#221638", .14)
    dk_lip = mix(col, "#221638", .34)
    lt_lip = mix(col, "#fff7e2", .52)
    if face:
        s = face[0]
        bl = P["blush"]
        bl_svg = (
            f'<ellipse cx="496" cy="810" rx="{bl[1] * 1.15:.1f}" ry="{bl[1] * 0.82:.1f}" fill="{bl[0]}" opacity="{bl[2]}" stroke="none"/>'
            f'<ellipse cx="620" cy="808" rx="{bl[1] * 0.82:.1f}" ry="{bl[1] * 0.66:.1f}" fill="{bl[0]}" opacity="{bl[2]}" stroke="none"/>'
        )
        s = _re.sub(
            r'<ellipse cx="496" cy="810"[^>]*blush[^>]*/>\s*<ellipse cx="620" cy="808"[^>]*blush[^>]*/>',
            bl_svg,
            s,
            count=1,
        )
        s = s.replace('fill="#b13444"', f'fill="{up_col}"').replace('fill="#d84054"', f'fill="{col}"')
        face[0] = s
    ov = ""
    # Sculpted 3/4 nose bridge highlight, subtle nostril curve & golden nose-stud gem
    sh_c = F.sk["shade"]
    hi_c = F.sk["light"]
    ov += (
        f'<path d="M574 776 Q580 800 584 816" fill="none" stroke="{hi_c}" stroke-width="4.2" opacity=".58" stroke-linecap="round"/>'
        f'<path d="M565 822 Q574 830 585 824" fill="none" stroke="{sh_c}" stroke-width="3.6" opacity=".68" stroke-linecap="round"/>'
        f'<circle cx="567.5" cy="820.5" r="3.4" fill="{GOLD}" stroke="#2b1e1a" stroke-width="1.6"/>'
        f'<circle cx="566.7" cy="819.7" r="1.2" fill="#fff6dc" stroke="none"/>'
    )
    # Sculpted 3/4 lips when mouth is closed/relaxed (preserves open visemes / shouts)
    if float(getattr(F, "mouth_open", 0.0) or 0.0) < 0.14 and getattr(F, "mouth", None) not in ("ah", "oh", "o", "ee", "roar", "gasp", "grit", "shout", "open"):
        l = P["lip"]
        sm = l["sm"] + (2.4 if em == "smile" else (-2.0 if em in ("stern", "fierce") else 0.0))
        ov += (
            f'<g transform="translate(570 868)">'
            f'<path d="M-19 {-sm * 0.7:.1f} Q0 {sm * 1.1:.1f} 17 {-sm * 0.6:.1f} Q8 {sm * 0.6 + 11.5:.1f} -1 {sm * 0.6 + 12.2:.1f} Q-10 {sm * 0.6 + 11.0:.1f} -19 {-sm * 0.7:.1f} Z" fill="{col}" stroke="{dk_lip}" stroke-width="3.2"/>'
            f'<path d="M-19 {-sm * 0.7:.1f} Q-9 {-7.2 - sm * 0.2:.1f} -4 {-7.8:.1f} Q0 {-4.2 + sm * 0.3:.1f} 5 {-7.6:.1f} Q11 {-6.5 - sm * 0.2:.1f} 17 {-sm * 0.6:.1f} Q0 {sm * 1.1:.1f} -19 {-sm * 0.7:.1f} Z" fill="{up_col}" stroke="{dk_lip}" stroke-width="3.2"/>'
            f'<path d="M-7 {sm * 0.6 + 6.4:.1f} Q0 {sm * 0.6 + 8.2:.1f} 6 {sm * 0.6 + 6.2:.1f}" fill="none" stroke="{lt_lip}" stroke-width="2.8" opacity=".82" stroke-linecap="round"/>'
            + (
                f'<path d="M-15 {-sm * 0.5 + 1.5:.1f} Q0 {sm * 0.9 + 5.5:.1f} 13 {-sm * 0.4 + 1.5:.1f} Q0 {sm * 0.9 + 1.0:.1f} -15 {-sm * 0.5 + 1.5:.1f} Z" fill="#5a1018" stroke="none"/>'
                f'<path d="M-14 {-sm * 0.4 + 1.0:.1f} L-10.5 {sm * 0.6 + 15.5:.1f} L-5.2 {-sm * 0.2 + 2.5:.1f} Z '
                f'M13.5 {-sm * 0.3 + 1.0:.1f} L10.2 {sm * 0.6 + 14.5:.1f} L5.5 {-sm * 0.2 + 2.5:.1f} Z" '
                f'fill="#fff4d6" stroke="#2b1e1a" stroke-width="2.4" stroke-linejoin="round"/>'
                f'<path d="M-11.2 {-sm * 0.2 + 4.5:.1f} L-10.3 {sm * 0.6 + 12.0:.1f} M10.8 {-sm * 0.2 + 4.5:.1f} L10.0 {sm * 0.6 + 11.2:.1f}" '
                f'fill="none" stroke="#fff8e8" stroke-width="1.3" opacity=".92" stroke-linecap="round"/>'
                if pn == "chamunda" else ""
            )
            + f'</g>'
        )
    # Expressive 3/4 eyes: sculpted almond sclera bevel, eyeshadow, tapered kajal lash arch, curled outer flicks, lower lashes & dual warm-ivory glints
    if float(getattr(F, "blink", 0.0) or 0.0) < 0.5:
        for cx, rx, sg in ((525.0, 26.5, -1), (608.0, 21.0, 1)):
            y0 = 741.0
            ov += (
                # Warm eyeshadow wash & subtle upper-lid fold crease
                f'<path d="M{cx - rx - 2:.1f} {y0 + 3:.1f} Q{cx:.1f} {y0 - 22:.1f} {cx + rx + 2:.1f} {y0 + 3:.1f} '
                f'Q{cx:.1f} {y0 - 8:.1f} {cx - rx - 2:.1f} {y0 + 3:.1f} Z" fill="{P["eyeshadow"]}" opacity=".48" stroke="none"/>'
                f'<path d="M{cx - rx * 0.84:.1f} {y0 - 5:.1f} Q{cx:.1f} {y0 - 17:.1f} {cx + rx * 0.84:.1f} {y0 - 5:.1f}" '
                f'fill="none" stroke="{sh_c}" stroke-width="2.4" opacity=".62" stroke-linecap="round"/>'
                # Bold tapered kajal upper-lash sweep with curled outer lash tips
                f'<path d="M{cx - rx - 2.5:.1f} {y0 + 5.5:.1f} Q{cx:.1f} {y0 - 12.5:.1f} {cx + rx + 2.5:.1f} {y0 + 5.5:.1f} '
                f'Q{cx:.1f} {y0 - 4.0:.1f} {cx - rx - 2.5:.1f} {y0 + 5.5:.1f} Z" fill="#231917" stroke="none"/>'
                f'<path d="M{cx + sg * (rx - 2):.1f} {y0 + 2:.1f} Q{cx + sg * (rx + 7):.1f} {y0 - 4:.1f} {cx + sg * (rx + 10):.1f} {y0 - 10:.1f}" '
                f'fill="none" stroke="#231917" stroke-width="2.8" stroke-linecap="round"/>'
                # Crisp delicate lower-eyelid rim
                f'<path d="M{cx - rx * 0.72:.1f} 762.5 Q{cx:.1f} 767.5 {cx + rx * 0.72:.1f} 762.5" '
                f'fill="none" stroke="#231917" stroke-width="2.2" opacity=".76" stroke-linecap="round"/>'
            )
            if P["wing"]:
                w = P["wing"] * (1.02 if sg < 0 else 0.78)
                ox = cx + sg * (rx - 1.0)
                ov += (
                    f'<path d="M{ox:.1f} {y0 + 3:.1f} Q{ox + sg * w * 0.5:.1f} {y0 - 3.5:.1f} {ox + sg * (w + 5.0):.1f} {y0 - w * 0.48 - 3.5:.1f} '
                    f'Q{ox + sg * w * 0.55:.1f} {y0 + 4.5:.1f} {ox - sg * 3.5:.1f} {y0 + 8.5:.1f} Z" fill="#231917" stroke="none"/>'
                )
            if P["lowlash"]:
                ov += "".join(
                    f'<path d="M{cx + sg * (rx * 0.40 + j * 5.5):.1f} 762.5 l{sg * 2.8:.1f} 5.4" stroke="#231917" stroke-width="2.8" fill="none" stroke-linecap="round"/>'
                    for j in range(3)
                )
            # Dual warm-ivory specular eye glints + subtle lower iris bounce-light
            gx = cx + (2.5 if sg < 0 else 1.5)
            ov += (
                f'<circle cx="{gx - 4.5:.1f}" cy="747.0" r="{3.9 if sg < 0 else 3.2:.1f}" fill="#faf2dc" stroke="none"/>'
                f'<circle cx="{gx + 4.2:.1f}" cy="755.5" r="{2.0 if sg < 0 else 1.6:.1f}" fill="#f5e6c4" opacity=".92" stroke="none"/>'
            )
    if ov:
        F.add("face", F._mirror(ov))
    _mark_view(F, P["mark"])

def persona_face_side(F, pn, em):
    """Apply persona sculpted nose/lips, expressive side eye with upper lashes & warm-ivory glints, blush, and forehead mark in side view."""
    P = PERSONA[pn]
    hm = F._head_metrics_side()
    face = F.layers["face"]
    col = P["lip"]["col"]
    up_col = mix(col, "#221638", .14)
    dk_lip = mix(col, "#221638", .34)
    lt_lip = mix(col, "#fff7e2", .52)
    if face:
        s = face[0]
        bl = P["blush"]
        def _rep_blush(m):
            cx_m = _re.search(r'cx="([^"]+)"', m.group(0))
            cy_m = _re.search(r'cy="([^"]+)"', m.group(0))
            bx = cx_m.group(1) if cx_m else f'{hm["eye_x"] - 18:.1f}'
            by = cy_m.group(1) if cy_m else "802"
            return f'<ellipse cx="{bx}" cy="{by}" rx="{bl[1] * 1.15:.1f}" ry="{bl[1] * 0.80:.1f}" fill="{bl[0]}" opacity="{bl[2]}" stroke="none"/>'
        s = _re.sub(r'<ellipse[^>]*blush[^>]*/>', _rep_blush, s, count=1)
        s = s.replace('fill="#ab2f41"', f'fill="{up_col}"').replace('fill="#d63b52"', f'fill="{col}"')
        face[0] = s
    ov = ""
    sh_c = F.sk["shade"]
    hi_c = F.sk["light"]
    nx, ny = hm["nose_x"], hm["nose_y"]
    # Sculpted side-profile nose: warm-light slope highlight, curved nostril wing (ala), and golden nose-stud gem
    ov += (
        f'<path d="M{hm["glab_x"] + 2:.1f} {hm["eye_y"] + 4:.1f} Q{nx - 14:.1f} {ny - 18:.1f} {nx - 5:.1f} {ny - 2:.1f}" '
        f'fill="none" stroke="{hi_c}" stroke-width="3.6" opacity=".62" stroke-linecap="round"/>'
        f'<path d="M{nx - 24:.1f} {ny + 7:.1f} Q{nx - 16:.1f} {ny + 14:.1f} {nx - 9:.1f} {ny + 8:.1f}" '
        f'fill="none" stroke="{sh_c}" stroke-width="3.4" opacity=".76" stroke-linecap="round"/>'
        f'<path d="M{nx - 22:.1f} {ny + 1:.1f} Q{nx - 27:.1f} {ny + 6:.1f} {nx - 22:.1f} {ny + 10:.1f}" '
        f'fill="none" stroke="{sh_c}" stroke-width="2.6" opacity=".64" stroke-linecap="round"/>'
        f'<circle cx="{nx - 20.5:.1f}" cy="{ny + 5.0:.1f}" r="3.4" fill="{GOLD}" stroke="#2b1e1a" stroke-width="1.6"/>'
        f'<circle cx="{nx - 21.3:.1f}" cy="{ny + 4.2:.1f}" r="1.2" fill="#fff6dc" stroke="none"/>'
    )
    # Sculpted side-profile lips anchored to _side_mouth_geom when closed/relaxed
    if float(getattr(F, "mouth_open", 0.0) or 0.0) < 0.14 and getattr(F, "mouth", None) not in ("ah", "oh", "o", "ee", "roar", "gasp", "grit", "shout", "open"):
        mg = F._side_mouth_geom(hm)
        xu, yu = mg["x_up"], mg["y_up"]
        xb = mg["x_back"]
        sm = P["lip"]["sm"] + (2.0 if em == "smile" else (-1.8 if em in ("stern", "fierce") else 0.0))
        yb = yu + 1.5 - sm * 0.45
        ov += (
            f'<path d="M{xb:.1f} {yb:.1f} Q{(xb + xu) * 0.5 + 3:.1f} {yu - 9.0:.1f} {xu + 2.5:.1f} {yu - 1.0:.1f} '
            f'Q{(xb + xu) * 0.5 + 2:.1f} {yu + 2.5:.1f} {xb:.1f} {yb:.1f} Z" fill="{up_col}" stroke="{dk_lip}" stroke-width="2.8" stroke-linejoin="round"/>'
            f'<path d="M{xb:.1f} {yb:.1f} Q{(xb + xu) * 0.5 + 2:.1f} {yu + 2.5:.1f} {xu + 1.5:.1f} {yu + 1.5:.1f} '
            f'Q{xu - 2.0:.1f} {yu + 12.0:.1f} {xb + 3.0:.1f} {yb + 6.5:.1f} Z" fill="{col}" stroke="{dk_lip}" stroke-width="2.8" stroke-linejoin="round"/>'
            f'<path d="M{xb + 7:.1f} {yu + 6.5:.1f} Q{xu - 5:.1f} {yu + 7.8:.1f} {xu - 2:.1f} {yu + 5.2:.1f}" '
            f'fill="none" stroke="{lt_lip}" stroke-width="2.5" opacity=".82" stroke-linecap="round"/>'
            f'<path d="M{xb:.1f} {yb:.1f} Q{(xb + xu) * 0.5 + 2:.1f} {yu + 2.2:.1f} {xu + 1.0:.1f} {yu + 0.6:.1f}" '
            f'fill="none" stroke="{dk_lip}" stroke-width="2.2" stroke-linecap="round"/>'
            + (
                f'<path d="M{xb + 3.0:.1f} {yb + 0.8:.1f} Q{(xb + xu) * 0.5 + 2.0:.1f} {yu + 5.8:.1f} {xu + 1.2:.1f} {yu + 1.2:.1f} '
                f'Q{(xb + xu) * 0.5 + 2.0:.1f} {yu + 1.4:.1f} {xb + 3.0:.1f} {yb + 0.8:.1f} Z" fill="#5a1018" stroke="none"/>'
                f'<path d="M{xu - 9.5:.1f} {yu + 1.2:.1f} L{xu - 4.8:.1f} {yu + 15.8:.1f} L{xu - 1.2:.1f} {yu + 1.4:.1f} Z" '
                f'fill="#fff4d6" stroke="#2b1e1a" stroke-width="2.4" stroke-linejoin="round"/>'
                f'<path d="M{xu - 6.8:.1f} {yu + 4.2:.1f} L{xu - 4.9:.1f} {yu + 12.2:.1f}" fill="none" stroke="#fff8e8" stroke-width="1.3" opacity=".92" stroke-linecap="round"/>'
                f'<path d="M{xu - 1.0:.1f} {yu + 1.0:.1f} L{xu + 2.2:.1f} {yu + 11.2:.1f} L{xu + 3.6:.1f} {yu + 1.2:.1f} Z" '
                f'fill="#f2e6c8" stroke="#2b1e1a" stroke-width="2.0" stroke-linejoin="round"/>'
                if pn == "chamunda" else ""
            )
        )
    # Expressive side-profile eye: crisp almond sclera, persona iris depth, sculpted kajal lash sweep, curled lashes, eyelid crease & dual warm-ivory glints
    if float(getattr(F, "blink", 0.0) or 0.0) < 0.5:
        ex, ey = hm["eye_x"], hm["eye_y"]
        iris_col = "#6e1c28" if pn == "chamunda" else ("#3a2848" if pn == "maheshvari" else "#38241e")
        ov += (
            # Warm eyeshadow wash & upper eyelid crease fold
            f'<path d="M{ex - 22:.1f} {ey + 2:.1f} Q{ex:.1f} {ey - 23:.1f} {ex + 19:.1f} {ey - 4:.1f} '
            f'Q{ex:.1f} {ey - 10:.1f} {ex - 22:.1f} {ey + 2:.1f} Z" fill="{P["eyeshadow"]}" opacity=".48" stroke="none"/>'
            f'<path d="M{ex - 18:.1f} {ey - 7:.1f} Q{ex:.1f} {ey - 19:.1f} {ex + 16:.1f} {ey - 9:.1f}" '
            f'fill="none" stroke="{sh_c}" stroke-width="2.4" opacity=".64" stroke-linecap="round"/>'
            # Crisp almond warm-ivory sclera + subtle upper-lid shadow
            f'<path d="M{ex - 18:.1f} {ey + 1.5:.1f} Q{ex:.1f} {ey - 11.5:.1f} {ex + 17.5:.1f} {ey - 1.0:.1f} '
            f'Q{ex + 2:.1f} {ey + 11.5:.1f} {ex - 18:.1f} {ey + 1.5:.1f} Z" fill="#faf2dc" stroke="#231917" stroke-width="2.2"/>'
            f'<path d="M{ex - 16:.1f} {ey + 0.5:.1f} Q{ex:.1f} {ey - 10.5:.1f} {ex + 16.5:.1f} {ey - 1.5:.1f} '
            f'Q{ex:.1f} {ey - 5.5:.1f} {ex - 16:.1f} {ey + 0.5:.1f} Z" fill="#d8cab4" stroke="none" opacity=".55"/>'
            # Sculpted side iris + pupil + dual warm-ivory catchlights
            f'<ellipse cx="{ex + 6.8:.1f}" cy="{ey + 0.5:.1f}" rx="5.6" ry="8.4" fill="{iris_col}" stroke="#231917" stroke-width="1.8"/>'
            f'<ellipse cx="{ex + 7.4:.1f}" cy="{ey + 0.5:.1f}" rx="2.5" ry="4.2" fill="#231917" stroke="none"/>'
            f'<circle cx="{ex + 8.4:.1f}" cy="{ey - 2.6:.1f}" r="3.0" fill="#faf2dc" stroke="none"/>'
            f'<circle cx="{ex + 4.8:.1f}" cy="{ey + 3.6:.1f}" r="1.6" fill="#f5e6c4" opacity=".92" stroke="none"/>'
            # Bold tapered kajal upper-lash arch + curled outer lashes + crisp lower liner
            f'<path d="M{ex - 23:.1f} {ey + 2.0:.1f} Q{ex - 1:.1f} {ey - 14.5:.1f} {ex + 19.5:.1f} {ey - 3.0:.1f} '
            f'Q{ex - 1:.1f} {ey - 7.8:.1f} {ex - 23:.1f} {ey + 2.0:.1f} Z" fill="#231917" stroke="none"/>'
            f'<path d="M{ex - 19:.1f} {ey + 1.0:.1f} Q{ex - 26:.1f} {ey - 4.0:.1f} {ex - 29:.1f} {ey - 9.5:.1f} '
            f'M{ex - 14:.1f} {ey - 3.5:.1f} Q{ex - 20:.1f} {ey - 9.5:.1f} {ex - 22:.1f} {ey - 14.0:.1f}" '
            f'fill="none" stroke="#231917" stroke-width="2.6" stroke-linecap="round"/>'
            f'<path d="M{ex - 14:.1f} {ey + 8.5:.1f} Q{ex + 2:.1f} {ey + 12.2:.1f} {ex + 16:.1f} {ey + 7.5:.1f}" '
            f'fill="none" stroke="#231917" stroke-width="2.2" opacity=".78" stroke-linecap="round"/>'
        )
        if P["wing"]:
            w = P["wing"] * 0.96
            ox = ex - 19.5
            ov += (
                f'<path d="M{ox:.1f} {ey + 1.5:.1f} Q{ox - w * 0.5:.1f} {ey - 3.5:.1f} {ox - (w + 5.0):.1f} {ey - w * 0.46 - 3.5:.1f} '
                f'Q{ox - w * 0.55:.1f} {ey + 4.0:.1f} {ox + 3.0:.1f} {ey + 7.0:.1f} Z" fill="#231917" stroke="none"/>'
            )
        if P["lowlash"]:
            ov += "".join(
                f'<path d="M{ex - 14 + j * 6.5:.1f} {ey + 9.5:.1f} l-2.6 5.2" stroke="#231917" stroke-width="2.6" fill="none" stroke-linecap="round"/>'
                for j in range(3)
            )
    if ov:
        F.add("face", F._mirror(ov))
    _mark_view(F, P["mark"])

# ---------------------------------------------------------------- one body builder for every goddess
# ---------------------------------------------------------------- one body builder for every goddess
def mkskin(base):
    return dict(base=base, mid=mix(base, "#fff7e2", .22), light=mix(base, "#fff7e2", .5), shade=mix(base, "#221638", .22), edge=mix(base, "#221638", .12))

def _copy_arm(a, **updates):
    """Return a cloned crayon_human.Arm with optional field updates."""
    return Arm(
        side=updates.get("side", "L" if a.sd < 0 else "R"),
        upper=updates.get("upper", a.upper),
        fore=updates.get("fore", a.fore),
        ul=updates.get("ul", a.ul),
        fl=updates.get("fl", a.fl),
        hand=updates.get("hand", a.hand),
        hold=updates.get("hold", a.hold),
        hold_angle=updates.get("hold_angle", a.hold_angle),
        dy=updates.get("dy", a.dy),
        hold_dy=updates.get("hold_dy", a.hold_dy),
        hold_dx=updates.get("hold_dx", a.hold_dx),
        back=updates.get("back", a.back),
    )

def _to_arm(item, default_side="L"):
    """Normalize either a crayon_human.Arm instance or a legacy tuple spec into an Arm."""
    if isinstance(item, Arm):
        return _copy_arm(item)
    h, u, fo, dy = item[:4]
    hand = item[4] if len(item) > 4 else ("fist" if h else "open")
    kw = item[5] if len(item) > 5 else {}
    return Arm(default_side, u, fo, hand=hand, hold=h, dy=dy, **kw)

def _arms(spec):
    """Convert a list of legacy arm tuples and/or Arm instances into List[Arm]."""
    out = []
    for i, e in enumerate(spec):
        out.append(_to_arm(e, "L" if i % 2 == 0 else "R"))
    return out

def _combat_hold_angle(side, prop, fore_deg, base_angle=0):
    """Compute a natural, face-clearing prop tilt angle for a swinging combat arm."""
    if not prop:
        return 0
    sd = -1 if side == "L" else 1
    # Polearms & blades angle heroically outward/upward with the forearm swing
    if prop in ("trishula_d", "vel", "hala", "kukkuta", "ankusha"):
        return round(sd * max(18.0, min(42.0, 22.0 + abs(fore_deg) * 0.14)), 1)
    if prop in ("khadga", "gada", "musala", "vajra"):
        return round(sd * max(20.0, min(46.0, 26.0 + abs(fore_deg) * 0.16)), 1)
    if prop in ("padma_d", "padma_bud", "kalasha", "kamandalu", "shankha_d", "ghanta_d", "damaru"):
        return round(sd * max(6.0, min(18.0, abs(base_angle) or 10.0)), 1)
    return base_angle

def _front_pose_overrides(front_pose, front_pose_phase=0.5):
    """Fetch front_pose_engine.front_pose_params(front_pose, phase=front_pose_phase)."""
    if not front_pose:
        return {}
    import front_pose_engine as _fpe
    return dict(_fpe.front_pose_params(front_pose, phase=front_pose_phase))

def _merge_pose_arms(base_spec, override_arms, pose_tilt=0.0):
    """Merge Arm/tuple overrides onto a goddess's canonical arm layout while preserving sacred weapons/props."""
    base = _arms(base_spec)
    if override_arms is None:
        return base
    ov_list = list(override_arms)
    if not ov_list:
        return []
    # Legacy tuple-only override (e.g. ARMS8_BATTLE or custom tuple specs) -> preserve exact behavior
    if all(not isinstance(x, Arm) for x in ov_list):
        return _arms(ov_list)
    ov = [_to_arm(x, "L" if i % 2 == 0 else "R") for i, x in enumerate(ov_list)]
    # When a 2-arm combat pose (e.g., front_pose_engine) drives a 2-, 4-, or 8-arm goddess,
    # swing the primary combat arms while preserving sacred weapons/props and upper mandorla arms.
    if len(ov) == 2 and len(base) in (2, 4, 8):
        ov_by_side = {("L" if a.sd < 0 else "R"): a for a in ov}
        ovL = ov_by_side.get("L", ov[0])
        ovR = ov_by_side.get("R", ov[1])
        def _apply_combat(ba, oa):
            hold = oa.hold if oa.hold is not None else ba.hold
            hand = oa.hand
            if hold is not None and hand in ("open", "rest"):
                hand = "fist"
            if oa.hold is not None:
                h_ang, h_dx, h_dy = oa.hold_angle, oa.hold_dx, oa.hold_dy
            else:
                h_ang = _combat_hold_angle("L" if ba.sd < 0 else "R", hold, oa.fore, ba.hold_angle)
                h_dx, h_dy = ba.hold_dx, ba.hold_dy
            up_adj = oa.upper
            fo_adj = oa.fore
            # Give large sacred props (kalasha, veena, trishula, khadga, etc.) clean breathing room from the jaw/face
            if hold is not None and oa.hold is None:
                if fo_adj < -30:
                    up_adj = round(up_adj + 10.0, 1)
                    fo_adj = round(fo_adj + 18.0, 1)
                elif hold in ("kalasha", "kamandalu", "veena", "pustaka"):
                    up_adj = round(up_adj + 8.0, 1)
                    fo_adj = round(fo_adj + 12.0, 1)
            return _copy_arm(
                oa,
                side=("L" if ba.sd < 0 else "R"),
                upper=up_adj,
                fore=fo_adj,
                hand=hand,
                hold=hold,
                hold_angle=h_ang,
                hold_dx=h_dx,
                hold_dy=h_dy,
                back=False,
            )
        if len(base) == 2:
            return [_apply_combat(base[0], ovL), _apply_combat(base[1], ovR)]
        if len(base) == 4:
            # Lower pair swings in combat; upper back pair flares gracefully behind with sacred props
            u_lift = max(-6.0, min(10.0, 6.0 + abs(pose_tilt) * 0.45))
            upL = _copy_arm(base[2], upper=round(base[2].upper + u_lift, 1), fore=round(base[2].fore - 4.0, 1), dy=base[2].dy - 6, back=True)
            upR = _copy_arm(base[3], upper=round(base[3].upper + u_lift, 1), fore=round(base[3].fore - 4.0, 1), dy=base[3].dy - 6, back=True)
            return [_apply_combat(base[0], ovL), _apply_combat(base[1], ovR), upL, upR]
        # 8-arm Durga / Chandika: primary combat weapons (pair 1: trishula_d L, khadga R) swing in front;
        # lower sacred pair (shankha_d / ghanta_d) flares cleanly wide on back layer; upper pairs fan behind.
        cL = _apply_combat(base[2], ovL)
        cR = _apply_combat(base[3], ovR)
        loL = _copy_arm(base[0], upper=round(base[0].upper + 14.0, 1), fore=round(base[0].fore + 10.0, 1), dy=base[0].dy + 6, back=True)
        loR = _copy_arm(base[1], upper=round(base[1].upper + 14.0, 1), fore=round(base[1].fore + 10.0, 1), dy=base[1].dy + 6, back=True)
        u_lift = max(-4.0, min(8.0, 4.0 + abs(pose_tilt) * 0.35))
        b4 = _copy_arm(base[4], upper=round(base[4].upper + u_lift, 1), back=True)
        b5 = _copy_arm(base[5], upper=round(base[5].upper + u_lift, 1), back=True)
        b6 = _copy_arm(base[6], upper=round(base[6].upper + u_lift * 0.7, 1), back=True)
        b7 = _copy_arm(base[7], upper=round(base[7].upper + u_lift * 0.7, 1), back=True)
        return [loL, loR, cL, cR, b4, b5, b6, b7]
    return ov

# ---- multi-arm fan layout: hands placed by two-link IK on an arc so every hand and prop gets its own clear spot,
# upper/outer arms emerge from BEHIND the torso (arms_back layer) with depth shading, prop axes tilt outward like a mandorla
import math as _m
def _ik(sd, dy, T, sw=122, ul=200, fl=198):
    sx, sy = 540 + sd * sw, 985 + dy
    dx, dy_ = T[0] - sx, T[1] - sy; d = min(_m.hypot(dx, dy_), ul + fl - 4)
    al = _m.acos(max(-1, min(1, (ul * ul + d * d - fl * fl) / (2 * ul * d)))); base = _m.atan2(dy_, dx)
    best = None
    for sgn in (1, -1):
        ex, ey = sx + ul * _m.cos(base + sgn * al), sy + ul * _m.sin(base + sgn * al)
        sc = sd * (ex - sx) * 1.0 + (ey - sy) * .3            # prefer the elbow pushed outward and down
        if best is None or sc > best[0]: best = (sc, ex, ey)
    _, ex, ey = best
    wx, wy = sx + dx * min(1, d / max(1e-6, _m.hypot(dx, dy_))), sy + dy_ * min(1, d / max(1e-6, _m.hypot(dx, dy_)))
    up = _m.degrees(_m.atan2(sd * (ex - sx), ey - sy)); fo = _m.degrees(_m.atan2(sd * (wx - ex), wy - ey))
    return up, fo
FAN_A = (32, 74, 114, 148)            # polar angle of each hand from straight down, per side, low to high
FAN_R = (340, 384, 396, 380)
FAN_TH = (12, 30, 44, 24)             # prop axis tilt outward (deg)
FAN_DY = (-2, -6, -14, -20)
FAN_TILT = dict(trishula_d=46, bana=18, dhanush_bare=-4, dhanush_d=8, ghanta_d=0, chakra_d=0, khadga=44, shankha_d=14, padma_d=16)
def fan_arms(left, right, hands=None, angles=FAN_A, radii=FAN_R, tilts=FAN_TH, back_from=2, dxs=None):
    """left/right: four prop names (or None for an empty open hand) from the lowest hand to the highest. Returns the 8-arm spec list (L,R alternating)."""
    out = []
    for k in range(4):
        for sd, prop in ((-1, left[k]), (1, right[k])):
            a = _m.radians(angles[k]); sx = 540 + sd * 122
            T = (sx + sd * radii[k] * _m.sin(a), 985 + FAN_DY[k] + radii[k] * _m.cos(a))
            up, fo = _ik(sd, FAN_DY[k], T)
            kw = dict(hold_angle=sd * FAN_TILT.get(prop, tilts[k]), back=(k >= back_from))
            out.append((prop, up, fo, FAN_DY[k], "fist" if prop else "open", kw))
    return out
ARMS8 = fan_arms(("shankha_d", "trishula_d", "chakra_d", "padma_d"), ("ghanta_d", "khadga", "dhanush_bare", "bana"))
# battle stance: weapons raised dynamically in a clean mandorla fan with back-arm depth separation and zero weapon collisions
ARMS8_BATTLE = fan_arms(
    ("shankha_d", "trishula_d", "chakra_d", "padma_d"),
    ("ghanta_d", "dhanush_bare", "khadga", "bana"),
    angles=(38, 78, 118, 152), radii=(344, 392, 398, 384), tilts=(16, 48, 0, 20), back_from=2
)
FAN10_A = (26, 58, 92, 126, 156)
FAN10_R = (336, 378, 404, 394, 376)
FAN10_TH = (12, 28, 42, 32, 20)
FAN10_DY = (2, -2, -8, -15, -22)

def fan_arms10(left, right, angles=FAN10_A, radii=FAN10_R, tilts=FAN10_TH, dys=FAN10_DY, back_from=2):
    """Ten-arm Dashabhuja mandorla fan: five prop names per side from lowest to highest."""
    out = []
    for k in range(5):
        for sd, prop in ((-1, left[k]), (1, right[k])):
            a = _m.radians(angles[k]); sx = 540 + sd * 122
            T = (sx + sd * radii[k] * _m.sin(a), 985 + dys[k] + radii[k] * _m.cos(a))
            up, fo = _ik(sd, dys[k], T)
            kw = dict(hold_angle=sd * FAN_TILT.get(prop, tilts[k]), back=(k >= back_from))
            out.append((prop, up, fo, dys[k], "fist" if prop else "open", kw))
    return out

ARMS10 = fan_arms10(
    ("shankha_d", "trishula_d", "chakra_d", "dhanush_bare", "padma_d"),
    ("ghanta_d", "khadga", "gada", "bana", "nagapasha"),
)

# ---- All-weapon multi-arm combat engine (v12: delegates to multi_arm_combat.apply_all_weapon_combat with self-contained fallback)
_SHAKTI_PROP_LEN = {
    "trishula_d": 320, "vel": 330, "hala": 240, "kukkuta": 280, "ankusha": 215,
    "khadga": 270, "gada": 275, "musala": 255, "vajra": 195,
    "chakra_d": 120, "dhanush_bare": 210, "dhanush_d": 210, "bana": 255,
    "ghanta_d": 135, "shankha_d": 125, "damaru": 130, "nagapasha": 140,
    "padma_d": 145, "padma_bud": 145, "kalasha": 140, "kamandalu": 140,
    "akshamala": 120, "pustaka": 90, "veena": 210,
}

def _delegate_shakti_multi_arm(arms, combat_combo, combat_phase, arm_swings, view, facing, deity_name="durga"):
    """Delegate to multi_arm_combat.apply_all_weapon_combat when available; return (arms, body_defaults, fx_svg) or None."""
    try:
        import inspect
        import multi_arm_combat as _mac
        fn = getattr(_mac, "apply_all_weapon_combat", None)
        if not callable(fn):
            return None
        sig = inspect.signature(fn)
        params = sig.parameters
        kw = {}
        cand = {
            "arms": arms,
            "combo": combat_combo,
            "combat_combo": combat_combo,
            "phase": combat_phase,
            "combat_phase": combat_phase,
            "arm_swings": arm_swings,
            "view": view,
            "facing": facing,
            "deity": deity_name,
            "character": deity_name,
        }
        has_var_kw = any(p.kind == inspect.Parameter.VAR_KEYWORD for p in params.values())
        for k, val in cand.items():
            if k in params:
                kw[k] = val
        if not kw and has_var_kw:
            kw = dict(arms=arms, combo=combat_combo, phase=combat_phase, arm_swings=arm_swings, view=view, facing=facing, deity=deity_name)
        res = fn(**kw)
        if res is None:
            return None
        if isinstance(res, dict):
            r_arms = res.get("arms")
            r_body = res.get("body") or res.get("body_defaults") or {}
            r_fx = res.get("fx") or res.get("fx_svg")
            if r_arms:
                return ([_to_arm(a) for a in r_arms], dict(r_body), r_fx)
            return None
        if isinstance(res, tuple):
            if len(res) == 2:
                r_arms, second = res
                if isinstance(second, dict):
                    return ([_to_arm(a) for a in r_arms], dict(second), None)
                return ([_to_arm(a) for a in r_arms], {}, second)
            if len(res) >= 3:
                r_arms, r_body, r_fx = res[0], res[1], res[2]
                return ([_to_arm(a) for a in r_arms], dict(r_body or {}), r_fx)
        if isinstance(res, list) and res:
            return ([_to_arm(a) for a in res], {}, None)
    except Exception:
        return None
    return None

def _shakti_arm_joints_view(a, view="front", facing=1, sw=122, db=0.0):
    """Compute exact (S, E, W) wrist coordinates matching crayon_human._arms/_arms_tq/_arms_side."""
    fd = 1 if facing >= 0 else -1
    if view == "side":
        is_far = (a.sd == fd) or a.back
        sx = 540.0 + (fd * (14.0 + 14.0 * db) if is_far else -fd * (14.0 + 12.0 * db))
        sy = 982.0 + a.dy
        u_ang = (a.sd * a.upper) * fd
        f_ang = max(u_ang + 6.0, (a.sd * a.fore) * fd)
        ex = sx + fd * a.ul * math.sin(math.radians(u_ang))
        ey = sy + a.ul * math.cos(math.radians(u_ang))
        wx = ex + fd * a.fl * math.sin(math.radians(f_ang))
        wy = ey + a.fl * math.cos(math.radians(f_ang))
        return (sx, sy), (ex, ey), (wx, wy)
    if view == "three_quarter":
        is_far = (a.sd == fd) or a.back
        sw_a = (sw * (0.72 if is_far else 0.94)) - 6.0
        return a.joints(sw_a)
    return a.joints(sw - 8 if sw != 148 else 140)

def _shakti_weapon_tip(W, a):
    """Compute held weapon tip (tx, ty) and length L from wrist W and hold_angle."""
    L = _SHAKTI_PROP_LEN.get(a.hold, 110) if a.hold else 55
    rad = math.radians(a.hold_angle)
    gx = W[0] + a.hold_dx
    gy = W[1] + a.hold_dy
    tx = gx + L * math.sin(rad)
    ty = gy - L * math.cos(rad)
    return (tx, ty), L

def _guard_shakti_face_clearance(arms, view="front", facing=1):
    """Guarantee zero face/crown occlusion for all arms & held weapons across front, 3/4, and side views."""
    fd = 1 if facing >= 0 else -1
    fcx = 540.0 + (16.0 * fd if view == "side" else (6.0 * fd if view == "three_quarter" else 0.0))
    fcy = 738.0
    frx = 148.0 if view == "side" else 142.0
    fry = 168.0
    out = []
    for a in arms:
        cur = _copy_arm(a)
        for _ in range(6):
            S, E, W = _shakti_arm_joints_view(cur, view=view, facing=fd)
            tip, _ = _shakti_weapon_tip(W, cur)
            mid = ((W[0] + tip[0]) * 0.5, (W[1] + tip[1]) * 0.5)
            # Check wrist, weapon midpoint, and tip against the face ellipse
            hits = []
            for px, py in (W, mid, tip):
                val = ((px - fcx) / frx) ** 2 + ((py - fcy) / fry) ** 2
                hits.append(val)
            if min(hits) >= 1.02:
                break
            if view == "side":
                # Push forward or backward away from face depending on current u_ang
                u_ang = (cur.sd * cur.upper) * fd
                if u_ang >= 0:
                    cur = _copy_arm(cur, hold_angle=round(cur.hold_angle + 12.0 * fd, 1))
                    if hits[0] < 1.05:
                        new_u = max(25.0, min(112.0, u_ang - 12.0))
                        new_f = max(new_u + 14.0, (cur.sd * cur.fore) * fd - 8.0)
                        cur = _copy_arm(cur, upper=round(new_u * cur.sd * fd, 1), fore=round(new_f * cur.sd * fd, 1))
                else:
                    cur = _copy_arm(cur, hold_angle=round(cur.hold_angle - 12.0 * fd, 1))
                    if hits[0] < 1.05:
                        new_u = max(-118.0, u_ang - 12.0)
                        new_f = max(new_u + 12.0, (cur.sd * cur.fore) * fd - 10.0)
                        cur = _copy_arm(cur, upper=round(new_u * cur.sd * fd, 1), fore=round(new_f * cur.sd * fd, 1))
            else:
                sd = cur.sd
                # Tilt weapon outward away from center face & widen arm angle
                new_ha = cur.hold_angle + sd * 12.0
                new_up = cur.upper
                new_fo = cur.fore
                if hits[0] < 1.05:
                    new_up = max(28.0, min(145.0, cur.upper + 8.0))
                    new_fo = cur.fore + (10.0 if cur.fore < 95 else -8.0)
                cur = _copy_arm(cur, upper=round(new_up, 1), fore=round(new_fo, 1), hold_angle=round(new_ha, 1))
        out.append(cur)
    return out

def _apply_shakti_arm_swings(arms, arm_swings):
    """Apply optional per-arm swing overrides (dict by index/weapon or list/tuple)."""
    if not arm_swings:
        return arms
    out = []
    for idx, a in enumerate(arms):
        sw = None
        if isinstance(arm_swings, dict):
            if idx in arm_swings:
                sw = arm_swings[idx]
            elif a.hold and a.hold in arm_swings:
                sw = arm_swings[a.hold]
        elif isinstance(arm_swings, (list, tuple)) and idx < len(arm_swings):
            sw = arm_swings[idx]
        if sw is None:
            out.append(a)
            continue
        if isinstance(sw, (int, float)):
            v = max(-1.5, min(1.5, float(sw)))
            out.append(_copy_arm(
                a,
                upper=round(a.upper + v * 22.0, 1),
                fore=round(a.fore + v * 28.0, 1),
                hold_angle=round(a.hold_angle + a.sd * v * 18.0, 1),
            ))
        elif isinstance(sw, (list, tuple)):
            du = float(sw[0]) if len(sw) > 0 else 0.0
            df = float(sw[1]) if len(sw) > 1 else 0.0
            dh = float(sw[2]) if len(sw) > 2 else 0.0
            out.append(_copy_arm(a, upper=round(a.upper + du, 1), fore=round(a.fore + df, 1), hold_angle=round(a.hold_angle + dh, 1)))
        elif isinstance(sw, dict):
            upd = {}
            if "swing" in sw:
                v = float(sw["swing"])
                upd["upper"] = round(a.upper + v * 22.0, 1)
                upd["fore"] = round(a.fore + v * 28.0, 1)
                upd["hold_angle"] = round(a.hold_angle + a.sd * v * 18.0, 1)
            for fld in ("upper", "fore", "hold_angle", "dy", "ul", "fl"):
                if fld in sw:
                    upd[fld] = round(float(sw[fld]), 1)
            for fld in ("du", "df", "dh"):
                if fld in sw:
                    tgt = {"du": "upper", "df": "fore", "dh": "hold_angle"}[fld]
                    upd[tgt] = round(upd.get(tgt, getattr(a, tgt)) + float(sw[fld]), 1)
            out.append(_copy_arm(a, **upd))
        else:
            out.append(a)
    return out

def _shakti_side_multi_arm_combat(base_arms, combo="divine_whirlwind_slash", phase=0.5, facing=1):
    """Dedicated side-profile all-weapon choreography fanning 2/4/8/10 arms cleanly around the silhouette with zero face occlusion."""
    fd = 1 if facing >= 0 else -1
    n = len(base_arms)
    ph = float(phase)
    wave = math.sin((ph - 0.5) * math.pi * 2.0)

    def _mk_side(a, target_u, target_f, hold_a, back_flag, dy_val, ul_sc=1.0, fl_sc=1.0):
        # Convert desired world side angles (target_u, target_f with + = forward, - = backward)
        # into crayon_human._arms_side input angles: u_ang = (a.sd * a.upper) * fd.
        f_use = max(target_u + 10.0, target_f)
        return _copy_arm(
            a,
            upper=round(target_u * a.sd * fd, 1),
            fore=round(f_use * a.sd * fd, 1),
            ul=round(a.ul * ul_sc, 1),
            fl=round(a.fl * fl_sc, 1),
            hand="fist" if a.hold else "open",
            hold_angle=round(hold_a * fd, 1),
            dy=dy_val,
            back=back_flag,
        )

    if n >= 8:
        # 8- or 10-arm Durga/Chandika side whirlwind/barrage: fan weapons heroically forward, high-back, and low-sweep
        # Order in ARMS8: 0:shankha(L), 1:ghanta(R), 2:trishula(L), 3:khadga(R), 4:chakra(L), 5:dhanush(R), 6:padma(L), 7:bana(R)
        if combo in ("divine_whirlwind_slash", "side_combat_fan", "combat_fan"):
            # Sweeping diagonal whirlwind fan: wide non-overlapping separation across all 8/10 weapons
            slots = [
                # (target_u, target_f, hold_a, back, dy, ul_sc, fl_sc)
                (10 + 5 * wave, 28 + 6 * wave, 22, False, 12, 0.95, 0.94),     # 0: shankha_d (clean low forward-guard)
                (-34 - 5 * wave, -10 - 5 * wave, -32, True, 10, 0.95, 0.94),   # 1: ghanta_d (clean low back-sweep)
                (92 + 8 * wave, 122 + 8 * wave, 72, False, -4, 1.05, 1.05),    # 2: trishula_d (heroic forward-high thrust!)
                (54 - 6 * wave, 86 - 6 * wave, 54, False, 4, 1.03, 1.03),      # 3: khadga (sweeping mid-forward slash!)
                (130 + 6 * wave, 156 + 5 * wave, 22, True, -14, 1.00, 1.00),   # 4: chakra_d (high forward-arc spin)
                (-76 + 6 * wave, -48 + 6 * wave, -46, True, -6, 1.00, 1.00),   # 5: dhanush_bare (back-mid bow arc)
                (-118 - 5 * wave, -92 - 5 * wave, -56, True, -14, 0.98, 0.98), # 6: padma_d (high back lotus flourish)
                (-148 + 5 * wave, -126 + 5 * wave, -28, True, -18, 0.98, 0.98),# 7: bana (high back arrow ready)
                (110 - 5 * wave, 138 - 5 * wave, 48, True, -8, 0.98, 0.98),    # 8: extra 10-arm slot
                (-98 + 5 * wave, -70 + 5 * wave, -48, True, -12, 0.98, 0.98),  # 9: extra 10-arm slot
            ]
        elif combo == "raudra_final_strike":
            slots = [
                (14, 34, 24, False, 8, 0.96, 0.95),
                (-42, -16, -38, True, 8, 0.96, 0.95),
                (86 + 10 * wave, 114 + 8 * wave, 72, False, -4, 1.06, 1.05),
                (56 - 6 * wave, 92 - 6 * wave, 52, False, 2, 1.04, 1.02),
                (124, 150, 18, True, -12, 1.00, 1.00),
                (-78, -50, -46, True, -8, 1.00, 1.00),
                (-122, -96, -54, True, -16, 0.98, 0.98),
                (-150, -128, -24, True, -18, 0.98, 0.98),
                (102, 134, 54, True, -6, 0.98, 0.98),
                (-100, -72, -52, True, -12, 0.98, 0.98),
            ]
        else:
            slots = [
                (24 + 6 * wave, 46 + 6 * wave, 26, False, 6, 0.96, 0.95),
                (-34 - 6 * wave, -10 - 6 * wave, -32, True, 6, 0.96, 0.95),
                (72 + 10 * wave, 102 + 10 * wave, 58, False, -2, 1.03, 1.03),
                (44 - 8 * wave, 76 - 8 * wave, 42, False, 2, 1.01, 1.01),
                (114 + 8 * wave, 142 + 6 * wave, 20, True, -12, 1.00, 1.00),
                (-70 + 8 * wave, -42 + 8 * wave, -40, True, -8, 1.00, 1.00),
                (-112 - 6 * wave, -86 - 6 * wave, -52, True, -16, 0.98, 0.98),
                (-142 + 6 * wave, -118 + 6 * wave, -26, True, -18, 0.98, 0.98),
                (92 - 6 * wave, 122 - 6 * wave, 44, True, -6, 0.98, 0.98),
                (-92 + 6 * wave, -64 + 6 * wave, -46, True, -12, 0.98, 0.98),
            ]
        return [_mk_side(base_arms[i], *slots[i % len(slots)]) for i in range(n)]

    if n == 4:
        slots4 = [
            (74 + 10 * wave, 106 + 10 * wave, 52, False, 0, 1.02, 1.02),
            (36 - 8 * wave, 70 - 8 * wave, 36, False, 4, 1.00, 1.00),
            (-64 + 8 * wave, -36 + 8 * wave, -38, True, -10, 0.98, 0.98),
            (-124 - 6 * wave, -96 - 6 * wave, -46, True, -16, 0.98, 0.98),
        ]
        return [_mk_side(base_arms[i], *slots4[i]) for i in range(4)]

    # 2-arm goddess (e.g. Parvati) side combat
    slots2 = [
        (68 + 10 * wave, 104 + 10 * wave, 42, False, 0, 1.02, 1.02),
        (-48 - 8 * wave, -20 - 8 * wave, -34, True, -4, 0.98, 0.98),
    ]
    return [_mk_side(base_arms[i], *slots2[i % 2]) for i in range(n)]

def _shakti_combat_pose(base_arms, combo="all_weapons_barrage", phase=0.5, arm_swings=None, view="front", facing=1):
    """Compute dynamic all-weapon multi-arm combat poses and optional battle body defaults."""
    cname = str(combo or "all_weapons_barrage").strip().lower().replace("-", "_").replace(" ", "_")
    fd = 1 if facing >= 0 else -1
    ph = float(phase)
    n = len(base_arms)
    body_defaults = {}

    if cname in ("raudra_final_strike", "raudra", "final_strike"):
        body_defaults["expression"] = "fierce"
        body_defaults["tilt"] = 5.5 * fd
        body_defaults["head_tilt"] = 2.5 * fd
        if view == "side":
            body_defaults["legs"] = {"profile": fd, "L": {"thigh": 22, "knee": 16}, "R": {"thigh": -24, "knee": 14}}
        else:
            body_defaults["legs"] = {"L": {"thigh": 18, "knee": 10}, "R": {"thigh": 18, "knee": 10}}
    elif cname in ("divine_whirlwind_slash", "whirlwind_slash", "whirlwind", "side_combat_fan", "combat_fan"):
        body_defaults["expression"] = "fierce"
        body_defaults["tilt"] = 6.0 * fd
        body_defaults["head_tilt"] = 2.0 * fd
        if view == "side":
            body_defaults["legs"] = {"profile": fd, "L": {"thigh": 24, "knee": 18}, "R": {"thigh": -22, "knee": 14}}
        else:
            body_defaults["legs"] = {"L": {"thigh": 20, "knee": 12}, "R": {"thigh": 16, "knee": 8}}
    elif cname in ("defensive_mandala_ward", "guardian_ward", "ward"):
        body_defaults["expression"] = "stern"
        body_defaults["tilt"] = 2.0 * fd
        if view != "side":
            body_defaults["legs"] = {"L": {"thigh": 14, "knee": 8}, "R": {"thigh": 14, "knee": 8}}
    else:
        # all_weapons_barrage
        body_defaults["expression"] = "fierce"
        body_defaults["tilt"] = 4.5 * fd
        body_defaults["head_tilt"] = 2.0 * fd
        if view == "side":
            body_defaults["legs"] = {"profile": fd, "L": {"thigh": 20, "knee": 14}, "R": {"thigh": -20, "knee": 12}}
        else:
            body_defaults["legs"] = {"L": {"thigh": 16, "knee": 8}, "R": {"thigh": 16, "knee": 8}}

    if view == "side":
        posed = _shakti_side_multi_arm_combat(base_arms, combo=cname, phase=ph, facing=fd)
    else:
        posed = []
        for idx, a in enumerate(base_arms):
            pair = idx // 2
            sd = a.sd
            # Staggered kinetic wave across pairs and sides so every weapon fights simultaneously
            p_wave = math.sin((ph + pair * 0.23 + (0.0 if sd < 0 else 0.37)) * math.pi * 2.0)
            if n >= 8:
                # 8- or 10-arm Durga/Chandika: dynamic combat fan with strong primary strikes (pair 1) & fanned upper arcs
                if cname in ("raudra_final_strike", "raudra", "final_strike"):
                    if pair == 1:
                        du, df = (18.0 + 10.0 * p_wave, 26.0 + 12.0 * p_wave)
                        ha = sd * (56.0 + 8.0 * p_wave)
                    elif pair == 0:
                        du, df = (14.0 + 6.0 * p_wave, 16.0 + 8.0 * p_wave)
                        ha = sd * (24.0 + 6.0 * p_wave)
                    else:
                        du, df = (8.0 + 8.0 * p_wave, 10.0 + 10.0 * p_wave)
                        ha = a.hold_angle + sd * (14.0 + 6.0 * p_wave)
                elif cname in ("divine_whirlwind_slash", "whirlwind_slash", "whirlwind"):
                    swirl = 1.0 if sd > 0 else -1.0
                    du = 14.0 + 12.0 * p_wave * swirl
                    df = 20.0 + 16.0 * p_wave * swirl
                    ha = a.hold_angle + sd * (22.0 + 10.0 * p_wave)
                elif cname in ("defensive_mandala_ward", "guardian_ward", "ward"):
                    du = 8.0 + 4.0 * p_wave
                    df = -6.0 + 6.0 * p_wave
                    ha = sd * max(16.0, abs(a.hold_angle))
                else:
                    # all_weapons_barrage: heroic staggered barrage with generous inter-weapon separation
                    if pair == 1:
                        # Primary combat weapons (Trishula L, Khadga R) surge powerfully outward & clear of lower pair
                        du = 18.0 + 8.0 * p_wave
                        df = 26.0 + 10.0 * p_wave
                        ha = sd * (56.0 + 6.0 * p_wave)
                    elif pair == 0:
                        # Lower pair (Shankha L, Ghanta R) stays gracefully low-wide so Trishula/Khadga never collide
                        du = -4.0 + 4.0 * p_wave
                        df = -8.0 + 6.0 * p_wave
                        ha = sd * (18.0 + 4.0 * p_wave)
                    elif pair == 2:
                        # Mid-upper pair (Chakra L, Bow R) fans cleanly outward
                        du = 6.0 + 6.0 * p_wave
                        df = 4.0 + 8.0 * p_wave
                        ha = a.hold_angle + sd * (12.0 + 5.0 * p_wave)
                    else:
                        # Top pair (Lotus L, Arrow R) crowns the mandorla cleanly above
                        du = 10.0 + 5.0 * p_wave
                        df = 12.0 + 6.0 * p_wave
                        ha = a.hold_angle + sd * (14.0 + 5.0 * p_wave)
                new_u = max(34.0, min(156.0, a.upper + du))
                new_f = max(24.0, min(176.0, a.fore + df))
                # Keep primary combat pair on front layer and upper pairs cleanly depth-separated behind
                is_back = a.back if pair != 1 else False
                posed.append(_copy_arm(
                    a,
                    upper=round(new_u, 1),
                    fore=round(new_f, 1),
                    hand="fist" if a.hold else "open",
                    hold_angle=round(ha, 1),
                    back=is_back,
                ))
            elif n == 4:
                # 4-arm Shakti goddesses (Lakshmi, Saraswati, Matrikas): lower pair strikes wide, upper pair flares dynamically
                if pair == 0:
                    new_u = max(44.0, min(118.0, a.upper + 24.0 + 12.0 * p_wave))
                    new_f = max(48.0, min(148.0, a.fore + 28.0 + 14.0 * p_wave))
                    ha = sd * (34.0 + 10.0 * p_wave)
                    posed.append(_copy_arm(a, upper=round(new_u, 1), fore=round(new_f, 1), hand="fist" if a.hold else "open", hold_angle=round(ha, 1), back=False))
                else:
                    new_u = max(84.0, min(142.0, a.upper + 16.0 + 10.0 * p_wave))
                    new_f = max(126.0, min(172.0, a.fore - 6.0 + 10.0 * p_wave))
                    ha = sd * (28.0 + 8.0 * p_wave)
                    posed.append(_copy_arm(a, upper=round(new_u, 1), fore=round(new_f, 1), hand="fist" if a.hold else "open", hold_angle=round(ha, 1), back=True))
            else:
                # 2-arm goddess (Parvati): dynamic dual-arm radiant combat guard / strike
                new_u = max(46.0, min(124.0, a.upper + 28.0 + 14.0 * p_wave))
                new_f = max(56.0, min(154.0, a.fore + 24.0 + 14.0 * p_wave))
                ha = sd * (28.0 + 10.0 * p_wave)
                posed.append(_copy_arm(a, upper=round(new_u, 1), fore=round(new_f, 1), hand="fist" if a.hold else "open", hold_angle=round(ha, 1), back=False))

    posed = _apply_shakti_arm_swings(posed, arm_swings)
    posed = _guard_shakti_face_clearance(posed, view=view, facing=fd)
    return posed, body_defaults

def _shakti_arc_path(cx, cy, r_in, r_out, a0_deg, a1_deg, steps=10):
    """Build a tapered crescent slash ribbon SVG path (warm crayon style) between a0_deg and a1_deg."""
    pts_o, pts_i = [], []
    for i in range(steps + 1):
        t = i / steps
        ang = math.radians(a0_deg + (a1_deg - a0_deg) * t)
        taper = math.sin(t * math.pi)
        ro = r_in + (r_out - r_in) * (0.22 + 0.78 * taper)
        ri = r_in + (r_out - r_in) * (0.14 * (1.0 - taper))
        pts_o.append((cx + ro * math.cos(ang), cy + ro * math.sin(ang)))
        pts_i.append((cx + ri * math.cos(ang), cy + ri * math.sin(ang)))
    pts = pts_o + pts_i[::-1]
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"

def _render_shakti_weapon_fx(F, arms, combo="all_weapons_barrage", phase=0.5):
    """Render warm-crayon staggered weapon slash arcs, chakra spin rings, and whirlwind ribbons with zero face occlusion."""
    v = getattr(F, "view", "front")
    fd = getattr(F, "facing", 1)
    cname = str(combo or "all_weapons_barrage").strip().lower().replace("-", "_").replace(" ", "_")
    db = (getattr(F, "build", 1.0) - 1.0) * 1.0
    sw = getattr(F, "sw", 122)

    back_fx = []
    front_fx = []

    # Combo-level background kinetic energy ribbons (strictly behind body on 'back' layer)
    if cname in ("divine_whirlwind_slash", "whirlwind_slash", "whirlwind", "side_combat_fan", "combat_fan"):
        for r_in, r_out, a0, a1, col, op in (
            (320, 368, -155, -35, "#f2b840", 0.56),
            (350, 392, 18, 152, "#d84830", 0.48),
            (285, 322, -130, -55, "#fff2c0", 0.62),
            (310, 344, 35, 138, "#f4d068", 0.54),
        ):
            d_arc = _shakti_arc_path(540, 1020, r_in, r_out, a0, a1, steps=14)
            back_fx.append(f'<path d="{d_arc}" fill="{col}" opacity="{op:.2f}" stroke="none"/>')
    elif cname in ("raudra_final_strike", "raudra", "final_strike"):
        for r_in, r_out, a0, a1, col, op in (
            (340, 410, -165, -15, "#e06028", 0.52),
            (360, 418, -150, -30, "#f4c84a", 0.62),
            (310, 348, -140, -40, "#fff4cc", 0.68),
        ):
            d_arc = _shakti_arc_path(540, 990, r_in, r_out, a0, a1, steps=14)
            back_fx.append(f'<path d="{d_arc}" fill="{col}" opacity="{op:.2f}" stroke="none"/>')
    elif cname in ("defensive_mandala_ward", "guardian_ward", "ward"):
        back_fx.append('<circle cx="540" cy="1020" r="380" fill="none" stroke="#f2c14e" stroke-width="14" stroke-dasharray="42 22" opacity=".52"/>')
        back_fx.append('<circle cx="540" cy="1020" r="348" fill="none" stroke="#fff2c0" stroke-width="6" opacity=".62"/>')
    else:
        # all_weapons_barrage: crisp staggered kinetic arcs framing the mandorla
        for r_in, r_out, a0, a1, col, op in (
            (348, 386, -168, -112, "#f2b840", 0.54),
            (348, 386, -68, -12, "#f2b840", 0.54),
            (336, 370, 14, 68, "#d84830", 0.44),
            (336, 370, 112, 166, "#d84830", 0.44),
        ):
            d_arc = _shakti_arc_path(540, 1010, r_in, r_out, a0, a1, steps=12)
            back_fx.append(f'<path d="{d_arc}" fill="{col}" opacity="{op:.2f}" stroke="none"/>')

    # Per-weapon kinetic slash arcs & energy trails anchored to each arm's live wrist & weapon tip
    for idx, a in enumerate(arms):
        S, E, W = _shakti_arm_joints_view(a, view=v, facing=fd, sw=sw, db=db)
        tip, L = _shakti_weapon_tip(W, a)
        tx, ty = tip
        wx, wy = W
        dx, dy = tx - wx, ty - wy
        ang_deg = math.degrees(math.atan2(dy, dx))
        is_back = a.back or (v in ("side", "three_quarter") and a.sd == fd)
        bucket = back_fx if is_back else front_fx
        prop = a.hold

        if prop in ("trishula_d", "vel", "hala", "kukkuta"):
            # Crimson-gold thrusting spear-streak + crescent flare at tip
            d1 = _shakti_arc_path(wx, wy, L * 0.72, L * 1.12, ang_deg - 42, ang_deg + 24, steps=10)
            d2 = _shakti_arc_path(wx, wy, L * 0.86, L * 1.06, ang_deg - 30, ang_deg + 16, steps=8)
            bucket.append(f'<path d="{d1}" fill="#d84830" opacity=".62" stroke="none"/>')
            bucket.append(f'<path d="{d2}" fill="#fff2c0" opacity=".78" stroke="none"/>')
            # Thrusting speed-streaks along shaft axis
            ux, uy = math.cos(math.radians(ang_deg)), math.sin(math.radians(ang_deg))
            nx, ny = -uy, ux
            for off, ln in ((-22, 96), (0, 128), (22, 88)):
                x0, y0 = tx + nx * off - ux * 36, ty + ny * off - uy * 36
                x1, y1 = tx + nx * off + ux * ln, ty + ny * off + uy * ln
                bucket.append(f'<path d="M{x0:.1f} {y0:.1f} L{x1:.1f} {y1:.1f}" stroke="#f4c84a" stroke-width="5.5" stroke-linecap="round" opacity=".82"/>')
        elif prop in ("khadga", "gada", "musala", "vajra", "ankusha"):
            # Bold tapered warm-gold & saffron slash crescent hugging the weapon arc
            d1 = _shakti_arc_path(wx, wy, L * 0.52, L * 1.04, ang_deg - 54, ang_deg + 22, steps=12)
            d2 = _shakti_arc_path(wx, wy, L * 0.72, L * 0.98, ang_deg - 38, ang_deg + 14, steps=10)
            bucket.append(f'<path d="{d1}" fill="#e89a28" opacity=".68" stroke="none"/>')
            bucket.append(f'<path d="{d2}" fill="#fff4cc" opacity=".84" stroke="none"/>')
            bucket.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="15" fill="#fff4cc" opacity=".70" stroke="none"/>')
        elif prop == "chakra_d":
            # Spinning solar-disc motion rings & trailing golden sparks
            bucket.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="88" fill="none" stroke="#f2c14e" stroke-width="10" stroke-dasharray="34 18" opacity=".76"/>')
            bucket.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="106" fill="none" stroke="#e87a24" stroke-width="6" stroke-dasharray="22 26" opacity=".64"/>')
            bucket.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="64" fill="none" stroke="#fff4cc" stroke-width="4.5" opacity=".78"/>')
        elif prop in ("dhanush_bare", "dhanush_d", "bana"):
            # Golden archery glint & directional arrow speed-lines
            d1 = _shakti_arc_path(wx, wy, L * 0.65, L * 1.02, ang_deg - 34, ang_deg + 34, steps=10)
            bucket.append(f'<path d="{d1}" fill="#f4c84a" opacity=".52" stroke="none"/>')
            ux, uy = math.cos(math.radians(ang_deg)), math.sin(math.radians(ang_deg))
            bucket.append(f'<path d="M{tx - ux * 24:.1f} {ty - uy * 24:.1f} L{tx + ux * 86:.1f} {ty + uy * 86:.1f}" stroke="#fff4cc" stroke-width="6" stroke-linecap="round" opacity=".82"/>')
        elif prop in ("ghanta_d", "shankha_d", "damaru"):
            # Resonant warm-gold sonic ripple rings
            for r_s, op_s, sw_s in ((56, 0.72, 6), (82, 0.50, 4.5), (108, 0.32, 3.5)):
                bucket.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="{r_s}" fill="none" stroke="#f4d068" stroke-width="{sw_s}" stroke-dasharray="24 14" opacity="{op_s:.2f}"/>')
        else:
            # Lotus / sacred emblem / open blessing-guard hand: warm luminous aura ring
            bucket.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="54" fill="#fff2c8" opacity=".32" stroke="none"/>')
            bucket.append(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="70" fill="none" stroke="#f2c14e" stroke-width="5" stroke-dasharray="20 14" opacity=".62"/>')

    if back_fx:
        F.add("back", '<g stroke="none">' + "".join(back_fx) + "</g>")
    if front_fx:
        F.add("arms", '<g stroke="none">' + "".join(front_fx) + "</g>")

_ARMS4_TILT = dict(trishula_d=16, vel=16, hala=14, gada=12, vajra=10, kukkuta=14, musala=16, ankusha=18, dhanush_bare=-6, bana=14, chakra_d=0, nagapasha=16, padma_d=16, padma_bud=14)
def ARMS4(a, b, c, d):
    """four arms: lower pair on front layer angled cleanly outward, upper pair on arms_back layer raised wide with zero prop collisions"""
    ka = dict(hold_angle=-_ARMS4_TILT.get(a, 10)) if a else {}
    kb = dict(hold_dx=40, hold_dy=-10) if b in ("kapala", "kamandalu") else (dict(hold_angle=_ARMS4_TILT.get(b, 10)) if b else {})
    kc = dict(back=True, hold_angle=-_ARMS4_TILT.get(c, 12)) if c else dict(back=True)
    kd = dict(back=True, hold_angle=_ARMS4_TILT.get(d, 12)) if d else dict(back=True)
    # lower right holds vertical polearms/clubs slightly wider so they clear the upper-right hand
    r_up, r_fo = (34, 52) if b in ("kukkuta", "musala", "ankusha") else (30, 95)
    return [
        (a, 28, 22, 0, "fist" if a else "open", ka),
        (b, r_up, r_fo, 0, "fist" if b else "open", kb),
        (c, 74, 162, -14, "fist" if c else "open", kc),
        (d, 74, 162, -14, "fist" if d else "open", kd),
    ]

def _sari_hem_metrics(F, bot=1830.0, wt=190.0, prof=0):
    """Exact skirt hem flare & rise matching crayon_human._cloth_v2 so front-pose stepping legs stay aligned."""
    lg = getattr(F, "legs", None) or {}
    lift = getattr(F, "lift", (0.0, 0.0))
    hl = 78.0 * lift[0] * 1.55
    hr = 78.0 * lift[1] * 1.55
    sw_cap = 20.0 if prof else 36.0
    swL = min(sw_cap, 1.25 * max(0.0, float(lg.get("L", {}).get("thigh", 2)) - 12.0))
    swR = min(sw_cap, 1.25 * max(0.0, float(lg.get("R", {}).get("thigh", 2)) - 12.0))
    xl1 = 540.0 - wt - (3.6 if prof else 4.8) * swL
    xr1 = 540.0 + wt + (3.6 if prof else 4.8) * swR
    hl += (2.8 if prof else 3.4) * swL
    hr += (2.8 if prof else 3.4) * swR
    eL, eR = bot - hl, bot - hr
    hemC = (eL + eR) * 0.5 + 28.0
    return xl1, xr1, eL, eR, hemC

def _hem_band_svg(xl1, xr1, eL, eR, hemC, wt, bor, bc, acc, gl):
    """Build a curved golden zari border band hugging the exact wavy sari hem."""
    cLx, cRx = 540.0 - wt * 0.5, 540.0 + wt * 0.5
    def _curve(dy):
        return f"M{xl1 + 2:.1f} {eL + dy:.1f} Q{cLx:.1f} {eL + 40 + dy:.1f} 540 {hemC + dy:.1f} Q{cRx:.1f} {eR + 40 + dy:.1f} {xr1 - 2:.1f} {eR + dy:.1f}"
    def _band_poly(dy_top, dy_bot):
        return (f"M{xl1 + 2:.1f} {eL + dy_top:.1f} Q{cLx:.1f} {eL + 40 + dy_top:.1f} 540 {hemC + dy_top:.1f} "
                f"Q{cRx:.1f} {eR + 40 + dy_top:.1f} {xr1 - 2:.1f} {eR + dy_top:.1f} "
                f"L{xr1:.1f} {eR + dy_bot:.1f} Q{cRx:.1f} {eR + 40 + dy_bot:.1f} 540 {hemC + dy_bot:.1f} "
                f"Q{cLx:.1f} {eL + 40 + dy_bot:.1f} {xl1:.1f} {eL + dy_bot:.1f} Z")
    if bor == "wide":
        return (f'<path d="{_band_poly(-54, -2)}" fill="{bc}" stroke-width="5.5"/>'
                f'<path d="{_curve(-42)}" fill="none" stroke="{gl}" stroke-width="3.6" opacity=".88"/>'
                f'<path d="{_curve(-14)}" fill="none" stroke="{gl}" stroke-width="3.4" opacity=".82"/>')
    if bor == "double":
        return (f'<path d="{_curve(-36)}" fill="none" stroke="{bc}" stroke-width="9.5" stroke-linecap="round"/>'
                f'<path d="{_curve(-12)}" fill="none" stroke="{bc}" stroke-width="9.5" stroke-linecap="round"/>'
                f'<path d="{_curve(-24)}" fill="none" stroke="{acc}" stroke-width="4.2" opacity=".92"/>'
                f'<path d="{_curve(-37)}" fill="none" stroke="{gl}" stroke-width="2.4" opacity=".78"/>')
    if bor == "motif":
        # Woven temple triangles along the curved hem band
        pts = [_q((xl1 + 8, eL - 8), (cLx, eL + 32), (540, hemC - 8), t / 6) for t in range(7)] + \
              [_q((540, hemC - 8), (cRx, eR + 32), (xr1 - 8, eR - 8), t / 6) for t in range(1, 7)]
        tris = "".join(f'<path d="M{x - 9:.1f} {y + 2:.1f} L{x:.1f} {y - 18:.1f} L{x + 9:.1f} {y + 2:.1f} Z" fill="{acc}" stroke-width="2.6"/>' for x, y in pts)
        return f'<path d="{_band_poly(-38, -2)}" fill="{bc}" stroke-width="5"/>{tris}<path d="{_curve(-34)}" fill="none" stroke="{gl}" stroke-width="2.8" opacity=".8"/>'
    # zari scallop border
    pts = [_q((xl1 + 10, eL - 12), (cLx, eL + 28), (540, hemC - 12), t / 6) for t in range(7)] + \
          [_q((540, hemC - 12), (cRx, eR + 28), (xr1 - 10, eR - 12), t / 6) for t in range(1, 7)]
    sc = "".join(f'<path d="M{x - 10:.1f} {y:.1f} q10 -18 20 0" fill="none" stroke="{bc}" stroke-width="5"/>' for x, y in pts)
    return f'<path d="{_curve(-14)}" fill="none" stroke="{bc}" stroke-width="7.5"/>{sc}<path d="{_curve(-17)}" fill="none" stroke="{gl}" stroke-width="2.5" opacity=".78"/>'

def _style_sari(F, S, gd, gl, rr, rd):
    """every goddess wears a SARI; the variants (pallu side, body pattern, border, pleat style) come from her spec:
    pallu = L | R | front | double ; pattern = plain | stripes | dots | checks | buttas ; border = zari | motif | wide | double ; pleat = fan | nauvari"""
    pal, pat, bor, ple = S.get("pallu_side", "L"), S.get("pattern", "plain"), S.get("border", "zari"), S.get("pleat", "fan")
    acc = S.get("accent", gd); bc = S.get("border_col", gd)
    gem = S.get("gem", "#2f8f6a")
    v = getattr(F, "view", "front")
    seated = getattr(F, "pose", "stand") == "seat"

    if v == "side":
        # Leverage crayon_human v9 S-curve sari skirt (_lower_side) & S-curve blouse+pallu (_upper_side);
        # add anatomically aligned S-curve kamarbandh, diagonal sari pallu sash with zari borders,
        # skirt pattern, and rich golden zari hem trim.
        bm = F._body_metrics_side()
        xl_w = (bm["bx_lum"] + bm["bx_hip"]) * 0.5 - 4.0
        xr0 = max(bm["hip_x"], bm["waist_x"]) + 3.0
        xc = (xl_w + xr0) * 0.5
        # Skirt hem geometry matching crayon_human._lower_side
        if not seated:
            lg = getattr(F, "legs", None) or {}
            fd = getattr(F, "facing", 1)
            th_l = float(lg.get("L", {}).get("thigh", 0))
            th_r = float(lg.get("R", {}).get("thigh", 0))
            ang_min, ang_max = min(th_l, th_r), max(th_l, th_r)
            xl1 = xl_w - 22.0 - max(0.0, -ang_min) * 3.8 - 18.0
            xr1 = xr0 + 20.0 + max(0.0, ang_max) * 4.0 + 18.0
            lift = getattr(F, "lift", (0.0, 0.0))
            eL = 1830.0 - max(0.0, -ang_min) * 2.2 - 42.0 * (lift[1] if fd > 0 else lift[0])
            eR = 1830.0 - max(0.0, ang_max) * 2.6 - 42.0 * (lift[0] if fd > 0 else lift[1])
            hemC = (eL + eR) * 0.5 + 22.0
            clip = f'{F.uid}_skp_s'
            sk_poly = (f"M{xl_w:.1f} 1260 L{xr0:.1f} 1260 C{xr0 + 14:.1f} 1400 {xr1 + 8:.1f} {eR - 250:.1f} {xr1:.1f} {eR:.1f} "
                       f"Q{(xl1 + xr1) * 0.5:.1f} {hemC:.1f} {xl1:.1f} {eL:.1f} C{xl1 - 8:.1f} {eL - 250:.1f} {xl_w - 14:.1f} 1400 {xl_w:.1f} 1260 Z")
            pt = ""
            if pat == "buttas":
                pt = "".join(f'<path d="M{xl1 + 26 + i * 44 + (20 if j % 2 else 0):.0f} {1336 + j * 76} l5 -8 l5 8 l-5 8 z" fill="{acc}" stroke="none" opacity=".88"/>' for j in range(6) for i in range(6))
            elif pat == "dots":
                pt = "".join(f'<circle cx="{xl1 + 22 + i * 34 + (16 if j % 2 else 0):.0f}" cy="{1336 + j * 64}" r="4.5" fill="{acc}" stroke="none" opacity=".86"/>' for j in range(7) for i in range(7))
            elif pat == "stripes":
                pt = "".join(f'<path d="M{xl_w + 14 + i * 24:.0f} 1270 L{xl1 + 14 + i * 28:.0f} {hemC:.0f}" stroke="{acc}" stroke-width="4.5" opacity=".72"/>' for i in range(8))
            elif pat == "checks":
                pt = ("".join(f'<path d="M{xl1 + 16 + i * 36:.0f} 1270 V{hemC:.0f}" stroke="{acc}" stroke-width="3.6" opacity=".68"/>' for i in range(7))
                      + "".join(f'<path d="M{xl1 - 10:.0f} {1310 + j * 54} H{xr1 + 10:.0f}" stroke="{acc}" stroke-width="3.6" opacity=".68"/>' for j in range(9)))
            if pt:
                F.add("lower2", F._mirror(f'<clipPath id="{clip}"><path d="{sk_poly}"/></clipPath><g clip-path="url(#{clip})" stroke="none">{pt}</g>'))
            # Center pleats in side view (fan / nauvari)
            ple_bot = min(1824.0, hemC - 26.0)
            px_c = (xl_w + xr0) * 0.5 + 8.0
            if ple == "nauvari":
                nb = min(1756.0, hemC - 56.0)
                ple_s = (
                    f'<path d="M{px_c - 32:.1f} 1284 Q{px_c + 4:.1f} 1326 {px_c + 38:.1f} 1284 '
                    f'L{px_c + 52:.1f} {nb:.0f} Q{px_c + 4:.1f} {nb + 38:.0f} {px_c - 44:.1f} {nb:.0f} Z" fill="{rd}" stroke-width="5.5"/>'
                    + "".join(f'<path d="M{px_c - 20 + i * 11:.1f} 1304 L{px_c - 28 + i * 14:.1f} {nb + 8:.0f}" stroke="{mix(rd, "#221638", .3)}" stroke-width="3.5" opacity=".58"/>' for i in range(5))
                    + f'<path d="M{px_c - 44:.1f} {nb:.0f} Q{px_c + 4:.1f} {nb + 38:.0f} {px_c + 52:.1f} {nb:.0f}" fill="none" stroke="{bc}" stroke-width="7.5"/>'
                    + f'<path d="M{xl_w + 6:.1f} 1556 Q{px_c + 6:.1f} 1594 {xr0 + 18:.1f} 1556" fill="none" stroke="{bc}" stroke-width="6.5" opacity=".88"/>'
                )
                F.add("lower2", F._mirror(ple_s))
            elif ple == "fan":
                ple_s = (
                    f'<path d="M{px_c - 18:.1f} 1282 Q{px_c + 3:.1f} 1316 {px_c + 24:.1f} 1282 '
                    f'L{px_c + 34:.1f} {ple_bot:.0f} Q{px_c + 3:.1f} {ple_bot + 24:.0f} {px_c - 26:.1f} {ple_bot:.0f} Z" fill="{rd}" stroke-width="5.5"/>'
                    + f'<path d="M{px_c - 6:.1f} 1290 L{px_c - 10:.1f} {ple_bot:.0f} M{px_c + 4:.1f} 1292 V{ple_bot + 12:.0f} M{px_c + 14:.1f} 1290 L{px_c + 18:.1f} {ple_bot:.0f}" stroke="{mix(rd, "#221638", .3)}" stroke-width="4.2" opacity=".56"/>'
                )
                F.add("lower2", F._mirror(ple_s))
            # Rich golden zari hem trim hugging side skirt bottom
            mx = (xl1 + xr1) * 0.5
            s_hem_top = f"M{xl1 + 4:.1f} {eL - 42:.1f} Q{mx:.1f} {hemC - 42:.1f} {xr1 - 4:.1f} {eR - 42:.1f}"
            s_hem_mid = f"M{xl1 + 3:.1f} {eL - 24:.1f} Q{mx:.1f} {hemC - 24:.1f} {xr1 - 3:.1f} {eR - 24:.1f}"
            s_hem_bot = f"M{xl1 + 2:.1f} {eL - 6:.1f} Q{mx:.1f} {hemC - 6:.1f} {xr1 - 2:.1f} {eR - 6:.1f}"
            if bor == "wide":
                band_d = (f"M{xl1 + 4:.1f} {eL - 54:.1f} Q{mx:.1f} {hemC - 54:.1f} {xr1 - 4:.1f} {eR - 54:.1f} "
                          f"L{xr1 - 2:.1f} {eR - 2:.1f} Q{mx:.1f} {hemC - 2:.1f} {xl1 + 2:.1f} {eL - 2:.1f} Z")
                w_top = f"M{xl1 + 4:.1f} {eL - 42:.1f} Q{mx:.1f} {hemC - 42:.1f} {xr1 - 4:.1f} {eR - 42:.1f}"
                w_bot = f"M{xl1 + 2:.1f} {eL - 14:.1f} Q{mx:.1f} {hemC - 14:.1f} {xr1 - 2:.1f} {eR - 14:.1f}"
                hem_s = (f'<path d="{band_d}" fill="{bc}" stroke-width="5.2"/>'
                         f'<path d="{w_top}" fill="none" stroke="{gl}" stroke-width="3.4" opacity=".88"/>'
                         f'<path d="{w_bot}" fill="none" stroke="{gl}" stroke-width="3.2" opacity=".82"/>')
            elif bor == "motif":
                band_d = (f"M{xl1 + 4:.1f} {eL - 40:.1f} Q{mx:.1f} {hemC - 40:.1f} {xr1 - 4:.1f} {eR - 40:.1f} "
                          f"L{xr1 - 2:.1f} {eR - 2:.1f} Q{mx:.1f} {hemC - 2:.1f} {xl1 + 2:.1f} {eL - 2:.1f} Z")
                hem_s = (f'<path d="{band_d}" fill="{bc}" stroke-width="5"/>'
                         f'<path d="M{xl1 + 4:.1f} {eL - 36:.1f} Q{mx:.1f} {hemC - 36:.1f} {xr1 - 4:.1f} {eR - 36:.1f}" fill="none" stroke="{gl}" stroke-width="3.0" opacity=".84"/>')
                m_pts = [_q((xl1 + 16, eL - 10), (mx, hemC - 10), (xr1 - 16, eR - 10), t / 6) for t in range(7)]
                hem_s += "".join(f'<path d="M{x - 8:.1f} {y:.1f} L{x:.1f} {y - 16:.1f} L{x + 8:.1f} {y:.1f} Z" fill="{acc}" stroke-width="2.4"/>' for x, y in m_pts)
            elif bor == "double":
                hem_s = (f'<path d="{s_hem_top}" fill="none" stroke="{bc}" stroke-width="8.5" stroke-linecap="round"/>'
                         f'<path d="{s_hem_bot}" fill="none" stroke="{bc}" stroke-width="8.5" stroke-linecap="round"/>'
                         f'<path d="{s_hem_mid}" fill="none" stroke="{acc}" stroke-width="3.8" opacity=".92"/>'
                         f'<path d="{s_hem_top}" fill="none" stroke="{gl}" stroke-width="2.2" opacity=".78"/>')
            else:
                hem_s = (f'<path d="{s_hem_mid}" fill="none" stroke="{bc}" stroke-width="8" stroke-linecap="round"/>'
                         f'<path d="{s_hem_mid}" fill="none" stroke="{gl}" stroke-width="2.6" opacity=".82"/>')
            # Korvai temple-spire (rekku) woven zari triangles & vertical pleat zari edge trim
            rekku_pts = [_q((xl1 + 14, eL - 44), (mx, hemC - 44), (xr1 - 14, eR - 44), t / 6.0) for t in range(7)]
            korvai_s = "".join(
                f'<path d="M{x - 8:.1f} {y:.1f} L{x:.1f} {y - 16:.1f} L{x + 8:.1f} {y:.1f} Z" fill="{gd}" stroke="#2b1e1a" stroke-width="2.0" opacity=".92"/>'
                for x, y in rekku_pts
            )
            F.add("lower2", F._mirror(hem_s + korvai_s))
        # S-curve jewelled kamarbandh hugging lumbar hollow to front waist + hanging pearl meghala swags
        kb = (f'<path d="M{xl_w:.1f} 1236 Q{xc:.1f} 1258 {xr0:.1f} 1238 L{xr0 + 2:.1f} 1272 Q{xc:.1f} 1292 {xl_w - 4:.1f} 1270 Z" fill="{gd}" stroke-width="6.5"/>'
              f'<path d="M{xl_w + 4:.1f} 1245 Q{xc:.1f} 1266 {xr0 - 4:.1f} 1247" fill="none" stroke="{gl}" stroke-width="3.5" opacity=".84"/>'
              f'<path d="M{xl_w + 4:.1f} 1272 Q{(xl_w + xc) * 0.5:.1f} 1304 {xc:.1f} 1282 Q{(xc + xr0) * 0.5:.1f} 1306 {xr0 - 2:.1f} 1274" fill="none" stroke="{gd}" stroke-width="4.2"/>')
        for i in range(4):
            t = (i + 0.5) / 4.0
            gx = xl_w + (xr0 - xl_w) * t
            gy = 1256 + 10.0 * math.sin(t * math.pi)
            kb += f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="6.5" fill="{["#c0392b", gem][i % 2]}" stroke-width="3"/>'
            kb += f'<circle cx="{gx:.1f}" cy="{gy + 26:.1f}" r="3.6" fill="#fff6dc" stroke="{GOLD_D}" stroke-width="2.0"/>'
        # Ornate temple waist clasp medallion at front-side hip
        kb += f'<circle cx="{xr0 - 12:.1f}" cy="1256" r="10.5" fill="{gd}" stroke-width="3.5"/><circle cx="{xr0 - 12:.1f}" cy="1256" r="5.2" fill="{gem}" stroke="none"/><circle cx="{xr0 - 13.5:.1f}" cy="1254" r="1.8" fill="#fff6dc" stroke="none"/>'
        F.add("lower2", F._mirror(kb))
        # Diagonal sari pallu sash draping cleanly across the S-curve side chest from shoulder to waist + golden zari trim
        px0 = bm["bx_sh"] + 28.0
        nx_b = bm["bx_sh"] + 34.0
        nx_f = bm["chest_x"] - 34.0
        sh_x1, sh_x2 = bm["bx_sh"] + 34.0, bm["bx_sh"] + 78.0
        ch_x1, ch_x2 = bm["chest_x"] - 56.0, bm["chest_x"] - 8.0
        ws_x1, ws_x2 = bm["waist_x"] - 42.0, bm["waist_x"] + 6.0
        sash_d = (f"M{sh_x1:.1f} 930 L{sh_x2:.1f} 924 "
                  f"C{ch_x2 + 12:.1f} 1020 {ch_x2 + 4:.1f} 1126 {ws_x2:.1f} 1238 "
                  f"L{ws_x1:.1f} 1246 "
                  f"C{ch_x1 + 10:.1f} 1134 {ch_x1 + 12:.1f} 1028 {sh_x1:.1f} 930 Z")
        sash_e1 = f"M{sh_x1:.1f} 930 C{ch_x1 + 12:.1f} 1028 {ch_x1 + 10:.1f} 1134 {ws_x1:.1f} 1246"
        sash_e2 = f"M{sh_x2:.1f} 924 C{ch_x2 + 12:.1f} 1020 {ch_x2 + 4:.1f} 1126 {ws_x2:.1f} 1238"
        sash_buttas = "".join(
            f'<path d="M{(sh_x1 + sh_x2) * 0.5 + ((ws_x1 + ws_x2) * 0.5 - (sh_x1 + sh_x2) * 0.5) * t + 14 * math.sin(t * math.pi):.1f} {960 + t * 246:.1f} l4.5 -6.5 l4.5 6.5 l-4.5 6.5 Z" fill="{gl}" stroke="none" opacity=".92"/>'
            for t in (0.14, 0.34, 0.54, 0.74, 0.90)
        )
        sash_svg = (f'<path d="{sash_d}" fill="{rr}" stroke-width="6.5"/>'
                    f'<path d="M{(sh_x1 + sh_x2) * 0.5:.1f} 936 Q{(ch_x1 + ch_x2) * 0.5 + 10:.1f} 1078 {(ws_x1 + ws_x2) * 0.5:.1f} 1240" fill="none" stroke="{rd}" stroke-width="3.6" opacity=".6"/>'
                    f'<path d="{sash_e1}" fill="none" stroke="{bc}" stroke-width="8.5" stroke-linecap="round"/>'
                    f'<path d="{sash_e1}" fill="none" stroke="{gl}" stroke-width="2.5" opacity=".86"/>'
                    f'<path d="{sash_e2}" fill="none" stroke="{bc}" stroke-width="6.5" stroke-linecap="round" opacity=".92"/>'
                    f'<path d="{sash_e2}" fill="none" stroke="{gl}" stroke-width="2.0" opacity=".78"/>'
                    f'{sash_buttas}')
        # S-curve blouse neckline zari trim + back pallu zari border highlight
        neck_trim = (f'<path d="M{nx_b:.1f} 920 Q{(nx_b + nx_f) * 0.5 + 10:.1f} 958 {nx_f:.1f} 934" fill="none" stroke="{gd}" stroke-width="9" stroke-linecap="round"/>'
                     f'<path d="M{nx_b + 4:.1f} 922 Q{(nx_b + nx_f) * 0.5 + 10:.1f} 956 {nx_f - 4:.1f} 935" fill="none" stroke="{gl}" stroke-width="3" opacity=".82"/>'
                     f'<circle cx="{nx_f - 8:.1f}" cy="942" r="7.5" fill="{gem}" stroke-width="3.5"/>'
                     # Fitted choli blouse underbust zari hem band
                     f'<path d="M{bm["bx_mid"] + 4:.1f} 1126 Q{(bm["bx_mid"] + bm["chest_x"]) * 0.5:.1f} 1144 {bm["chest_x"] - 8:.1f} 1124" fill="none" stroke="{gd}" stroke-width="7.2" stroke-linecap="round"/>'
                     f'<path d="M{bm["bx_mid"] + 8:.1f} 1126 Q{(bm["bx_mid"] + bm["chest_x"]) * 0.5:.1f} 1142 {bm["chest_x"] - 12:.1f} 1124" fill="none" stroke="{gl}" stroke-width="2.4" opacity=".86"/>')
        pallu_edge = (f'<path d="M{px0 + 44:.1f} 940 C{px0 + 26:.1f} 1044 {px0 + 20:.1f} 1160 {px0 + 0:.1f} 1300" fill="none" stroke="{bc}" stroke-width="7.5" opacity=".94"/>'
                      f'<path d="M{px0 + 40:.1f} 944 C{px0 + 22:.1f} 1046 {px0 + 16:.1f} 1160 {px0 - 4:.1f} 1298" fill="none" stroke="{gl}" stroke-width="2.4" opacity=".82"/>'
                      f'<path d="M{px0 - 54:.1f} 1286 L{px0 + 4:.1f} 1298" fill="none" stroke="{bc}" stroke-width="11"/>'
                      f'<path d="M{px0 - 52:.1f} 1284 L{px0 + 2:.1f} 1296" fill="none" stroke="{gl}" stroke-width="3" opacity=".84"/>')
        if pal == "front":
            # Seedha (front) pleated pallu cascading from shoulder down front chest to upper thigh with rich dual golden zari borders & buttas
            fx1, fx2 = bm["chest_x"] - 46.0, bm["chest_x"] + 10.0
            f_e1 = f"M{sh_x1 + 14:.1f} 926 C{fx1 - 4:.1f} 1048 {fx1 - 2:.1f} 1184 {fx1 - 4:.1f} 1314"
            f_e2 = f"M{sh_x2 + 6:.1f} 934 C{fx2 + 6:.1f} 1046 {fx2 + 8:.1f} 1184 {fx2 + 2:.1f} 1318"
            fp_d = f"M{sh_x1 + 14:.1f} 926 L{sh_x2 + 6:.1f} 934 C{fx2 + 6:.1f} 1046 {fx2 + 8:.1f} 1184 {fx2 + 2:.1f} 1318 Q{(fx1 + fx2) * 0.5:.1f} 1346 {fx1 - 4:.1f} 1314 C{fx1 - 2:.1f} 1184 {fx1 - 4:.1f} 1048 {sh_x1 + 14:.1f} 926 Z"
            f_buttas = "".join(
                f'<path d="M{(fx1 + fx2) * 0.5 + (-6 if i % 2 else 6):.1f} {1002 + i * 62:.1f} l4.5 -6.5 l4.5 6.5 l-4.5 6.5 Z" fill="{gl}" stroke="none" opacity=".90"/>'
                for i in range(5)
            )
            f_fringe = "".join(
                f'<circle cx="{fx1 + 2 + i * 11:.1f}" cy="{1328 + 10 * math.sin((i / 4.0) * math.pi):.1f}" r="3.4" fill="#fff6dc" stroke="{GOLD_D}" stroke-width="1.8"/>'
                for i in range(5)
            )
            fp_svg = (
                f'<path d="{fp_d}" fill="{rr}" stroke-width="6.5"/>'
                + "".join(f'<path d="M{sh_x1 + 22 + i * 9:.1f} 944 L{fx1 + 4 + i * 11:.1f} 1312" stroke="{rd}" stroke-width="3.2" opacity=".62"/>' for i in range(5))
                + f'<path d="{f_e1}" fill="none" stroke="{bc}" stroke-width="8.0" stroke-linecap="round"/>'
                + f'<path d="{f_e1}" fill="none" stroke="{gl}" stroke-width="2.4" opacity=".86"/>'
                + f'<path d="{f_e2}" fill="none" stroke="{bc}" stroke-width="7.0" stroke-linecap="round"/>'
                + f'<path d="{f_e2}" fill="none" stroke="{gl}" stroke-width="2.2" opacity=".82"/>'
                + f_buttas
                + f'<path d="M{fx1 - 4:.1f} 1314 Q{(fx1 + fx2) * 0.5:.1f} 1346 {fx2 + 2:.1f} 1318" fill="none" stroke="{bc}" stroke-width="10"/>'
                + f'<path d="M{fx1 - 2:.1f} 1310 Q{(fx1 + fx2) * 0.5:.1f} 1340 {fx2:.1f} 1314" fill="none" stroke="{gl}" stroke-width="2.8" opacity=".88"/>'
                + f_fringe
            )
            F.add("upper", F._mirror(neck_trim + fp_svg))
        elif pal == "R":
            # Reverse-shoulder diagonal pallu drape in profile
            rs_d = (f"M{nx_f - 18:.1f} 928 L{nx_f + 10:.1f} 938 "
                    f"C{bm['chest_x'] - 16:.1f} 1034 {bm['waist_x'] - 24:.1f} 1138 {bm['bx_lum'] + 18:.1f} 1244 "
                    f"L{bm['bx_lum'] - 8:.1f} 1236 "
                    f"C{bm['bx_mid'] + 14:.1f} 1134 {bm['chest_x'] - 48:.1f} 1030 {nx_f - 18:.1f} 928 Z")
            rs_e1 = f"M{nx_f - 18:.1f} 928 C{bm['chest_x'] - 48:.1f} 1030 {bm['bx_mid'] + 14:.1f} 1134 {bm['bx_lum'] - 8:.1f} 1236"
            rs_e2 = f"M{nx_f + 10:.1f} 938 C{bm['chest_x'] - 16:.1f} 1034 {bm['waist_x'] - 24:.1f} 1138 {bm['bx_lum'] + 18:.1f} 1244"
            rs_svg = (f'<path d="{rs_d}" fill="{rr}" stroke-width="6.5"/>'
                      f'<path d="{rs_e1}" fill="none" stroke="{bc}" stroke-width="8.0" stroke-linecap="round"/>'
                      f'<path d="{rs_e1}" fill="none" stroke="{gl}" stroke-width="2.4" opacity=".84"/>'
                      f'<path d="{rs_e2}" fill="none" stroke="{bc}" stroke-width="6.0" stroke-linecap="round" opacity=".90"/>')
            F.add("upper", F._mirror(neck_trim + rs_svg))
        elif pal == "double":
            # Double cross-drape pallu in profile
            rs_d = (f"M{nx_f - 16:.1f} 930 L{nx_f + 8:.1f} 940 "
                    f"C{bm['chest_x'] - 18:.1f} 1032 {bm['waist_x'] - 28:.1f} 1130 {bm['bx_lum'] + 14:.1f} 1218 "
                    f"L{bm['bx_lum'] - 6:.1f} 1208 "
                    f"C{bm['bx_mid'] + 12:.1f} 1124 {bm['chest_x'] - 46:.1f} 1028 {nx_f - 16:.1f} 930 Z")
            rs_e1 = f"M{nx_f - 16:.1f} 930 C{bm['chest_x'] - 46:.1f} 1028 {bm['bx_mid'] + 12:.1f} 1124 {bm['bx_lum'] - 6:.1f} 1208"
            dbl_svg = (f'<path d="{rs_d}" fill="{rr}" stroke-width="6.0"/>'
                       f'<path d="{rs_e1}" fill="none" stroke="{bc}" stroke-width="7.0" stroke-linecap="round"/>'
                       f'<path d="{rs_e1}" fill="none" stroke="{gl}" stroke-width="2.2" opacity=".80"/>')
            F.add("upper", F._mirror(neck_trim + pallu_edge + dbl_svg + sash_svg))
        else:
            F.add("upper", F._mirror(neck_trim + pallu_edge + sash_svg))
        return

    if v == "three_quarter":
        # Leverage crayon_human v9 3/4 sari skirt (_lower_tq) & 3/4 blouse+pallu (_upper_tq);
        # add 3/4 skirt pattern, curved golden zari hem border, kamarbandh, neckline trim,
        # and full diagonal sari pallu sash with double golden zari borders.
        if not seated:
            xl1, xr1, eL, eR, hemC = _sari_hem_metrics(F, bot=1830.0, wt=176.0, prof=getattr(F, "facing", 1))
            clip = f'{F.uid}_skp_tq'
            sk_poly = (f"M412 1264 L658 1264 C668 1400 {xr1 + 4:.1f} {eR - 280:.1f} {xr1:.1f} {eR:.1f} "
                       f"Q628 {eR + 40:.1f} 540 {hemC:.1f} Q452 {eL + 40:.1f} {xl1:.1f} {eL:.1f} "
                       f"C{xl1 - 4:.1f} {eL - 280:.1f} 402 1400 412 1264 Z")
            pt = ""
            if pat == "buttas":
                pt = "".join(f'<path d="M{404 + i * 44 + (20 if j % 2 else 0)} {1334 + j * 72} l5.5 -9 l5.5 9 l-5.5 9 z" fill="{acc}" stroke="none" opacity=".88"/>' for j in range(7) for i in range(7))
            elif pat == "dots":
                pt = "".join(f'<circle cx="{404 + i * 32 + (16 if j % 2 else 0)}" cy="{1330 + j * 58}" r="4.8" fill="{acc}" stroke="none" opacity=".86"/>' for j in range(9) for i in range(9))
            elif pat == "stripes":
                pt = "".join(f'<path d="M{418 + i * 24} 1270 L{398 + i * 28} {hemC:.0f}" stroke="{acc}" stroke-width="4.5" opacity=".72"/>' for i in range(10))
            elif pat == "checks":
                pt = ("".join(f'<path d="M{396 + i * 36} 1270 V{hemC:.0f}" stroke="{acc}" stroke-width="3.8" opacity=".68"/>' for i in range(9))
                      + "".join(f'<path d="M360 {1306 + j * 52} H720" stroke="{acc}" stroke-width="3.8" opacity=".68"/>' for j in range(10)))
            if pt:
                F.add("lower2", F._mirror(f'<clipPath id="{clip}"><path d="{sk_poly}"/></clipPath><g clip-path="url(#{clip})" stroke="none">{pt}</g>'))
            # Center pleats in 3/4 view (fan / nauvari)
            ple_bot = min(1826.0, hemC - 26.0)
            if ple == "nauvari":
                nb = min(1758.0, hemC - 56.0)
                ple_tq = (
                    f'<path d="M488 1286 Q552 1334 614 1286 L646 {nb:.0f} Q552 {nb + 42:.0f} 454 {nb:.0f} Z" fill="{rd}" stroke-width="5.8"/>'
                    + "".join(f'<path d="M{504 + i * 18} 1306 L{482 + i * 24} {nb + 10:.0f}" stroke="{mix(rd, "#221638", .3)}" stroke-width="3.8" opacity=".58"/>' for i in range(6))
                    + f'<path d="M454 {nb:.0f} Q552 {nb + 42:.0f} 646 {nb:.0f}" fill="none" stroke="{bc}" stroke-width="7.8"/>'
                    + f'<path d="M430 1558 Q552 1596 664 1558" fill="none" stroke="{bc}" stroke-width="6.8" opacity=".88"/>'
                )
                F.add("lower2", F._mirror(ple_tq))
            elif ple == "fan":
                ple_tq = (
                    f'<path d="M516 1286 Q552 1324 588 1286 L608 {ple_bot:.0f} Q552 {ple_bot + 26:.0f} 496 {ple_bot:.0f} Z" fill="{rd}" stroke-width="5.8"/>'
                    + f'<path d="M534 1294 L526 {ple_bot:.0f} M552 1298 V{ple_bot + 14:.0f} M570 1294 L578 {ple_bot:.0f}" stroke="{mix(rd, "#221638", .3)}" stroke-width="4.6" opacity=".58"/>'
                )
                F.add("lower2", F._mirror(ple_tq))
            tq_mx = (xl1 + xr1) * 0.5
            tq_rekku_pts = [_q((xl1 + 18, eL - 44), (tq_mx, hemC - 44), (xr1 - 18, eR - 44), t / 7.0) for t in range(8)]
            tq_korvai = "".join(
                f'<path d="M{x - 9:.1f} {y:.1f} L{x:.1f} {y - 17:.1f} L{x + 9:.1f} {y:.1f} Z" fill="{gd}" stroke="#2b1e1a" stroke-width="2.0" opacity=".92"/>'
                for x, y in tq_rekku_pts
            )
            F.add("lower2", F._mirror(_hem_band_svg(xl1, xr1, eL, eR, hemC, 176.0, bor, bc, acc, gl) + tq_korvai))
        kb = (f'<path d="M412 1244 Q556 1288 658 1242 L658 1278 Q556 1322 414 1278 Z" fill="{gd}" stroke-width="7"/>'
              f'<path d="M420 1254 Q556 1296 650 1252" fill="none" stroke="{gl}" stroke-width="3.8" opacity=".84"/>'
              f'<path d="M424 1280 Q488 1318 552 1298 Q604 1320 648 1278" fill="none" stroke="{gd}" stroke-width="4.5"/>')
        for i in range(6):
            t = (i + 0.5) / 6.0
            gx = 424.0 + 222.0 * t
            gy = 1264.0 + 16.0 * math.sin(t * math.pi)
            kb += f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="7.0" fill="{["#c0392b", gem][i % 2]}" stroke-width="3.5"/>'
            kb += f'<circle cx="{gx:.1f}" cy="{gy + 28:.1f}" r="3.8" fill="#fff6dc" stroke="{GOLD_D}" stroke-width="2.0"/>'
        kb += f'<circle cx="556" cy="1282" r="11.5" fill="{gd}" stroke-width="3.8"/><circle cx="556" cy="1282" r="5.6" fill="{gem}" stroke="none"/><circle cx="554" cy="1280" r="1.8" fill="#fff6dc" stroke="none"/>'
        F.add("lower2", F._mirror(kb))
        neck_trim = (f'<path d="M506 916 Q556 972 606 918" fill="none" stroke="{gd}" stroke-width="11" stroke-linecap="round"/>'
                     f'<path d="M510 918 Q556 970 602 920" fill="none" stroke="{gl}" stroke-width="3.4" opacity=".86"/>'
                     f'<circle cx="556" cy="956" r="9.5" fill="{gem}" stroke-width="4"/>'
                     f'<circle cx="554" cy="954" r="2.2" fill="#fff6dc" stroke="none"/>'
                     # Fitted choli blouse underbust zari border & sleeve-cuff piping
                     f'<path d="M432 1124 Q550 1152 652 1120" fill="none" stroke="{gd}" stroke-width="7.8" stroke-linecap="round"/>'
                     f'<path d="M438 1124 Q550 1150 646 1120" fill="none" stroke="{gl}" stroke-width="2.6" opacity=".86"/>')
        # Diagonal sari pallu sash across 3/4 torso with rich golden zari double borders & buttas
        if pal == "front":
            sash_d = "M584 926 L646 952 L668 1318 Q624 1352 580 1314 Z"
            f_buttas_tq = "".join(
                f'<path d="M{616 + (-6 if i % 2 else 6)} {996 + i * 62} l4.8 -7 l4.8 7 l-4.8 7 Z" fill="{gl}" stroke="none" opacity=".92"/>'
                for i in range(5)
            )
            f_fringe_tq = "".join(
                f'<circle cx="{588 + i * 18}" cy="{1330 + 12 * math.sin((i / 4.0) * math.pi):.1f}" r="3.6" fill="#fff6dc" stroke="{GOLD_D}" stroke-width="1.8"/>'
                for i in range(5)
            )
            sash_svg = (f'<path d="{sash_d}" fill="{rr}" stroke-width="7"/>'
                        + "".join(f'<path d="M{596 + i * 10} 944 L{594 + i * 11} 1312" stroke="{rd}" stroke-width="3.5" opacity=".66"/>' for i in range(5))
                        + f'<path d="M584 926 L580 1314" fill="none" stroke="{bc}" stroke-width="8.5" stroke-linecap="round"/>'
                        + f'<path d="M584 926 L580 1314" fill="none" stroke="{gl}" stroke-width="2.6" opacity=".86"/>'
                        + f'<path d="M646 952 L668 1318" fill="none" stroke="{bc}" stroke-width="7.5" stroke-linecap="round"/>'
                        + f'<path d="M646 952 L668 1318" fill="none" stroke="{gl}" stroke-width="2.4" opacity=".82"/>'
                        + f_buttas_tq
                        + f'<path d="M580 1314 Q624 1352 668 1318" fill="none" stroke="{bc}" stroke-width="10"/>'
                        + f'<path d="M582 1310 Q624 1346 666 1314" fill="none" stroke="{gl}" stroke-width="2.8" opacity=".88"/>'
                        + f_fringe_tq)
        else:
            def _tq_diag(rev=False):
                if not rev:
                    d = "M446 942 L506 924 C554 1020 606 1120 658 1230 L616 1258 C558 1146 502 1044 446 942 Z"
                    e1 = "M446 942 C502 1044 558 1146 616 1258"
                    e2 = "M506 924 C554 1020 606 1120 658 1230"
                    bx0, bx1 = 486.0, 628.0
                else:
                    d = "M586 922 L636 942 C588 1044 532 1146 472 1254 L428 1234 C484 1128 536 1024 586 922 Z"
                    e1 = "M586 922 C536 1024 484 1128 428 1234"
                    e2 = "M636 942 C588 1044 532 1146 472 1254"
                    bx0, bx1 = 602.0, 456.0
                bt = "".join(
                    f'<path d="M{bx0 + (bx1 - bx0) * t:.1f} {956 + t * 252:.1f} l5 -7 l5 7 l-5 7 Z" fill="{gl}" stroke="none" opacity=".92"/>'
                    for t in (0.14, 0.34, 0.54, 0.74, 0.90)
                )
                return (f'<path d="{d}" fill="{rr}" stroke-width="7"/>'
                        f'<path d="{e1}" fill="none" stroke="{bc}" stroke-width="10" stroke-linecap="round"/>'
                        f'<path d="{e1}" fill="none" stroke="{gl}" stroke-width="2.8" opacity=".86"/>'
                        f'<path d="{e2}" fill="none" stroke="{bc}" stroke-width="6.5" stroke-linecap="round" opacity=".9"/>'
                        f'<path d="{e2}" fill="none" stroke="{gl}" stroke-width="2.2" opacity=".76"/>{bt}')
            if pal == "R":
                sash_svg = _tq_diag(True)
            elif pal == "double":
                sash_svg = _tq_diag(False) + _tq_diag(True)
            else:
                sash_svg = _tq_diag(False)
        # Subtle zari edge along the 3/4 draped left pallu fall (only for L / double pallu)
        if pal in ("L", "double"):
            pallu_edge = (f'<path d="M496 984 Q474 1130 492 1336" fill="none" stroke="{bc}" stroke-width="8.5" opacity=".92"/>'
                          f'<path d="M491 986 Q470 1130 487 1334" fill="none" stroke="{gl}" stroke-width="2.6" opacity=".80"/>')
        else:
            pallu_edge = ""
        F.add("upper", F._mirror(neck_trim + pallu_edge + sash_svg))
        return

    # --- front view: dynamic skirt flare matching crayon_human._cloth_v2 for wide/stepping legs
    flip = lambda d: __import__("re").sub(r"(-?\d+(?:\.\d+)?) (-?\d+(?:\.\d+)?)", lambda m: f"{1080 - float(m.group(1)):.0f} {m.group(2)}", d)
    xl1, xr1, eL, eR, hemC = _sari_hem_metrics(F, bot=1830.0, wt=190.0, prof=0)
    wide_stance = (abs(xl1 - 350.0) > 6.0) or (abs(xr1 - 730.0) > 6.0) or (abs(hemC - 1858.0) > 6.0)
    clip = f'{F.uid}_skp'
    if wide_stance:
        skirt = (f"M392 1260 L688 1260 C698 1400 {xr1 + 4:.1f} {eR - 280:.1f} {xr1:.1f} {eR:.1f} "
                 f"Q635 {eR + 40:.1f} 540 {hemC:.1f} Q445 {eL + 40:.1f} {xl1:.1f} {eL:.1f} "
                 f"C{xl1 - 4:.1f} {eL - 280:.1f} 382 1400 392 1260 Z")
    else:
        skirt = "M404 1290 L676 1290 L714 1866 L366 1866 Z"
    pt = ""
    if pat == "stripes":
        pt = "".join(f'<path d="M{370 + i * 26} 1270 L{xl1 + i * ((xr1 - xl1) / 13.0):.0f} {hemC + 10:.0f}" stroke="{acc}" stroke-width="5" opacity=".75"/>' for i in range(14))
    elif pat == "dots":
        pt = "".join(f'<circle cx="{320 + i * 32 + (16 if j % 2 else 0)}" cy="{1326 + j * 56}" r="5" fill="{acc}" stroke="none" opacity=".9"/>' for j in range(10) for i in range(15))
    elif pat == "checks":
        pt = "".join(f'<path d="M{300 + i * 36} 1270 V{hemC + 10:.0f}" stroke="{acc}" stroke-width="4" opacity=".7"/>' for i in range(14)) + "".join(f'<path d="M260 {1300 + j * 48} H820" stroke="{acc}" stroke-width="4" opacity=".7"/>' for j in range(12))
    elif pat == "buttas":
        pt = "".join(f'<path d="M{316 + i * 44 + (22 if j % 2 else 0)} {1336 + j * 70} l6 -10 l6 10 l-6 10 z" fill="{acc}" stroke="none" opacity=".9"/>' for j in range(8) for i in range(12))
    if not seated:
        F.add("lower2", f'<clipPath id="{clip}"><path d="{skirt}"/></clipPath><g clip-path="url(#{clip})" stroke="none">{pt}</g>')
    # --- pleats at the front of the skirt (scaled to dynamic hemC so wide/stepping poses never overhang)
    if seated:
        ple = "none"
    ple_bot = min(1830.0, hemC - 26.0)
    if ple == "nauvari":
        nb = min(1760.0, hemC - 56.0)
        F.add("lower2", f'<path d="M470 1290 Q540 1340 610 1290 L650 {nb:.0f} Q540 {nb + 46:.0f} 430 {nb:.0f} Z" fill="{rd}" stroke-width="6"/>'
              + "".join(f'<path d="M{490 + i * 20} 1310 L{466 + i * 27} {nb + 10:.0f}" stroke="{mix(rd, "#221638", .3)}" stroke-width="4" opacity=".6"/>' for i in range(7))
              + f'<path d="M430 {nb:.0f} Q540 {nb + 46:.0f} 650 {nb:.0f}" fill="none" stroke="{bc}" stroke-width="8"/><path d="M410 1560 Q540 1600 670 1560" fill="none" stroke="{bc}" stroke-width="7" opacity=".9"/>')
    elif ple == "fan":
        F.add("lower2", f'<path d="M500 1290 Q540 1330 580 1290 L604 {ple_bot:.0f} Q540 {ple_bot + 30:.0f} 476 {ple_bot:.0f} Z" fill="{rd}" stroke-width="6"/>'
              f'<path d="M520 1296 L512 {ple_bot:.0f} M540 1300 V{ple_bot + 16:.0f} M560 1296 L568 {ple_bot:.0f}" stroke="{mix(rd, "#221638", .3)}" stroke-width="5" opacity=".6"/>')
    # --- hem border (dynamic curved hem when stepping/wide stance, classic border when standing straight)
    if not seated:
        if wide_stance:
            F.add("lower2", _hem_band_svg(xl1, xr1, eL, eR, hemC, 190.0, bor, bc, acc, gl))
        else:
            hm = {"zari": "".join(f'<path d="M{384 + i * 24} 1852 q12 -22 24 0" fill="none" stroke="{bc}" stroke-width="5"/>' for i in range(12)),
                  "motif": f'<path d="M370 1822 H710 V1866 H370 Z" fill="{bc}" stroke-width="5"/>' + "".join(f'<path d="M{378 + i * 26} 1866 l10 -22 l10 22 z" fill="{acc}" stroke-width="3"/>' for i in range(12)),
                  "wide": f'<path d="M368 1814 H712 L716 1866 H364 Z" fill="{bc}" stroke-width="6"/><path d="M368 1826 H712 M364 1852 H716" stroke="{gl}" stroke-width="4" opacity=".85"/>',
                  "double": f'<path d="M370 1822 H710 M366 1850 H714" stroke="{bc}" stroke-width="9"/><path d="M370 1836 H710" stroke="{acc}" stroke-width="4"/>'}[bor]
            F.add("lower2", hm)
    # --- kamarbandh
    F.add("lower2", f'<path d="M396 1236 Q540 1290 684 1236 L684 1276 Q540 1330 396 1276 Z" fill="{gd}" stroke-width="8"/><path d="M404 1246 Q540 1298 676 1246" fill="none" stroke="{gl}" stroke-width="4" opacity=".8"/>'
          + "".join(f'<circle cx="{420 + i * 40}" cy="{1262 + 12 * (1 - abs(i - 3) / 3):.0f}" r="8" fill="{["#c0392b", S.get("gem", "#2f8f6a")][i % 2]}" stroke-width="4"/>' for i in range(7)))
    # --- pallu
    diag = "M404 948 L470 930 L690 1220 L640 1262 Z"
    def band(d, flipped=False, w=1):
        d = flip(d) if flipped else d
        e1 = flip("M404 948 L640 1262") if flipped else "M404 948 L640 1262"
        e2 = flip("M470 930 L690 1220") if flipped else "M470 930 L690 1220"
        return (f'<path d="{d}" fill="{rr}" stroke-width="8"/>'
                + (f'<path d="{e1}" stroke="{bc}" stroke-width="11"/><path d="{e1}" stroke="{gl}" stroke-width="3" opacity=".8"/><path d="{e2}" stroke="{bc}" stroke-width="6" opacity=".85"/>' if w else "")
                + "".join(f'<path d="M{(1080 - (500 + i * 26)) if flipped else (500 + i * 26)} {994 + i * 34 + (10 if i % 2 else 0)} l5 -7 l5 7 l-5 7 Z" fill="{gl}" stroke="none" opacity=".92"/>' for i in range(6)))
    if pal == "L": F.add("upper", band(diag))
    elif pal == "R": F.add("upper", band(diag, True))
    elif pal == "double": F.add("upper", band(diag) + band("M404 948 L470 930 L640 1150 L600 1190 Z", True))
    else:   # front (seedha) pallu: a pleated fall from the right shoulder to the knee
        F.add("upper", f'<path d="M606 934 L672 960 L706 1340 Q650 1380 610 1340 Z" fill="{rr}" stroke-width="8"/>' + "".join(f'<path d="M{622 + i * 12} 950 L{624 + i * 14} 1340" stroke="{rd}" stroke-width="4" opacity=".7"/>' for i in range(6)) + f'<path d="M610 1340 Q650 1380 706 1340" fill="none" stroke="{bc}" stroke-width="10"/>')
    # --- blouse trim
    F.add("upper", f'<path d="M470 928 Q540 990 610 928" fill="none" stroke="{gd}" stroke-width="12"/><path d="M470 928 Q540 990 610 928" fill="none" stroke="{gl}" stroke-width="4" opacity=".8"/>'
          f'<circle cx="540" cy="976" r="11" fill="{S.get("gem", "#2f8f6a")}" stroke-width="5"/><path d="M404 1010 q-10 26 4 52 M676 1010 q10 26 -4 52" fill="none" stroke="{gd}" stroke-width="10"/>')
STYLES = dict(sari=_style_sari)

def _cap(arms, col, o, frac=.23):
    """multi-armed beings: compact cloth cap in the garment colour so arm roots seat cleanly without boxy wings"""
    if len(arms) > 2: o.setdefault('sleeve', frac); o.setdefault('sleeve_col', col)
    return o

def _shade_back_arms(F):
    """Depth-separate arms_back from front arms by giving back arms a slightly cooler, shaded skin gradient."""
    if not F.layers.get("arms_back"): return
    sk = F.sk
    sb = mix(sk["base"], "#1e1634", .18); sm = mix(sk["mid"], "#1e1634", .18); sd_ = mix(sk["shade"], "#140e28", .22)
    gid = f"{F.uid}_skin_back"
    F.defs.append(f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="355" y1="0" x2="725" y2="0">'
                  f'<stop offset="0" stop-color="{sm}"/><stop offset=".5" stop-color="{sb}"/><stop offset="1" stop-color="{sd_}"/></linearGradient>')
    F.layers["arms_back"] = [s.replace(f"url(#{F.uid}_skin)", f"url(#{gid})") for s in F.layers["arms_back"]]

def _garland(F, col1="#d92b3a", col2="#fff3d6", kind="floral"):
    """Sacred layered floral garland (pushpamala / hibiscus-jasmine-marigold mala with emerald leaves) OR stylized temple-sculpture mundamala (for Chamunda) across front, 3/4, and side views."""
    v = getattr(F, "view", "front")

    def _blossom(x, y, r, c, idx):
        c2 = mix(c, "#faf2dc", .48)
        if kind == "mundamala":
            if idx % 2 == 0:
                # Respectful stylized carved warm-ivory temple-sculpture skull/medallion bead
                return (
                    f'<path d="M{x - r * 0.85:.1f} {y - r * 0.25:.1f} Q{x - r * 0.9:.1f} {y - r * 1.15:.1f} {x:.1f} {y - r * 1.15:.1f} '
                    f'Q{x + r * 0.9:.1f} {y - r * 1.15:.1f} {x + r * 0.85:.1f} {y - r * 0.25:.1f} '
                    f'Q{x + r * 0.55:.1f} {y + r * 0.85:.1f} {x:.1f} {y + r * 0.95:.1f} '
                    f'Q{x - r * 0.55:.1f} {y + r * 0.85:.1f} {x - r * 0.85:.1f} {y - r * 0.25:.1f} Z" '
                    f'fill="#f2ead4" stroke="#2b1e1a" stroke-width="2.8"/>'
                    f'<circle cx="{x - r * 0.30:.1f}" cy="{y - r * 0.18:.1f}" r="{max(1.8, r * 0.22):.1f}" fill="#2b1e1a" stroke="none"/>'
                    f'<circle cx="{x + r * 0.30:.1f}" cy="{y - r * 0.18:.1f}" r="{max(1.8, r * 0.22):.1f}" fill="#2b1e1a" stroke="none"/>'
                    f'<circle cx="{x:.1f}" cy="{y - r * 0.65:.1f}" r="{max(1.6, r * 0.18):.1f}" fill="#c0262c" stroke="none"/>'
                )
            # Alternating crimson hibiscus blossom + gold spacer
            return (
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 0.92:.1f}" fill="#c82832" stroke="#2b1e1a" stroke-width="2.6"/>'
                f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * 0.36:.1f}" fill="{GOLD}" stroke="none"/>'
            )
        # Lush multi-petal floral rosette (5-petal lotus/hibiscus or jasmine bud with emerald leaf accent)
        leaf = (
            f'<ellipse cx="{x + (r * 0.95 if idx % 2 else -r * 0.95):.1f}" cy="{y + r * 0.25:.1f}" rx="{r * 0.62:.1f}" ry="{r * 0.32:.1f}" '
            f'transform="rotate({28 if idx % 2 else -28} {x:.1f} {y:.1f})" fill="#2f6e44" stroke="#2b1e1a" stroke-width="2.0"/>'
        )
        return (
            f'{leaf}'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{c}" stroke="#2b1e1a" stroke-width="3.0"/>'
            f'<circle cx="{x - r * 0.32:.1f}" cy="{y - r * 0.24:.1f}" r="{r * 0.42:.1f}" fill="{c2}" stroke="none" opacity=".85"/>'
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{max(2.2, r * 0.28):.1f}" fill="{GOLD}" stroke="#2b1e1a" stroke-width="1.4"/>'
        )

    cord_col = "#5e1a24" if kind == "mundamala" else "#2f6e44"
    if v == "side":
        bm = F._body_metrics_side()
        cx = bm["chest_x"]
        pts = [_q((bm["bx_sh"] + 46, 924), (cx - 10, 1044), (cx - 12, 1170), t / 11) for t in range(12)]
        cord = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
        fl = "".join(
            _blossom(x, y, 11.2 if i >= 8 else 9.0, col1 if i % 2 == 0 else col2, i)
            for i, (x, y) in enumerate(pts[1:])
        )
        F.add("front", F._mirror(f'<path d="{cord}" fill="none" stroke="{cord_col}" stroke-width="7.2" opacity=".88"/>{fl}'))
        return
    if v == "three_quarter":
        pts = [_q((504, 924), (508, 1164), (562, 1184), t / 8) for t in range(9)] + [_q((562, 1184), (610, 1162), (610, 924), t / 8) for t in range(1, 9)]
        cord = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
        fl = "".join(
            _blossom(x, y, 11.8 if i in (6, 7, 8) else 9.2, col1 if i % 2 == 0 else col2, i)
            for i, (x, y) in enumerate(pts[1:-1])
        )
        F.add("front", F._mirror(f'<path d="{cord}" fill="none" stroke="{cord_col}" stroke-width="7.6" opacity=".88"/>{fl}'))
        return
    pts = [_q((476, 924), (482, 1170), (540, 1190), t / 8) for t in range(9)] + [_q((540, 1190), (598, 1170), (604, 924), t / 8) for t in range(1, 9)]
    cord = "M" + " L".join(f"{x:.0f} {y:.0f}" for x, y in pts)
    fl = "".join(
        _blossom(x, y, 12.2 if i in (6, 7, 8) else 9.6, col1 if i % 2 == 0 else col2, i)
        for i, (x, y) in enumerate(pts[1:-1])
    )
    F.add("front", f'<path d="{cord}" fill="none" stroke="{cord_col}" stroke-width="8" opacity=".88"/>{fl}')

def _animal_diadem(col=GOLD, gem="#c0392b", view="front"):
    """Ornate proportional karanda-mukuta diadem sitting respectfully atop Varahi's or Narasimhi's head across all views."""
    base = (
        f'<path d="M472 562 Q540 534 608 562 L592 504 L568 526 L540 462 L512 526 L488 504 Z" fill="{col}" stroke-width="6.5" stroke-linejoin="round"/>'
        f'<path d="M476 558 Q540 532 604 558" fill="none" stroke="#fff3c0" stroke-width="4" opacity=".85"/>'
        f'<circle cx="540" cy="522" r="10" fill="{gem}" stroke-width="4"/><circle cx="508" cy="542" r="6" fill="#2f8f6a" stroke-width="3"/><circle cx="572" cy="542" r="6" fill="#2f8f6a" stroke-width="3"/>'
    )
    if view == "side":
        return f'<g transform="translate(524 600) scale(0.92 0.92) translate(-540 -562)">{base}</g>'
    if view == "three_quarter":
        return f'<g transform="translate(544 574) scale(0.94 0.92) translate(-540 -562)">{base}</g>'
    return base

def _shakti_earrings_view(F, S, gd, gl):
    """Render ornate temple jhumka / makara-kundala earrings in side and 3/4 views (including animal-mask kundalas)."""
    v = getattr(F, "view", "front")
    if v == "front":
        return
    gem = S.get("gem", "#c0392b")
    mask = S.get("mask")
    def _jhumka_svg(x, y, sc=1.0, show_chain=False):
        # Ornate temple Karnaphool lotus-ruby stud + filigree dome jhumka bell + 5-pearl drop fringe + optional mattal ear-chain
        chain = (
            f'<path d="M-4 -4 Q-22 -24 -30 -52" fill="none" stroke="{gd}" stroke-width="3.4" stroke-dasharray="5 3" stroke-linecap="round"/>'
            f'<circle cx="-18" cy="-24" r="3.4" fill="#faf2dc" stroke="#2b1e1a" stroke-width="1.6"/>'
            if show_chain else ""
        )
        return (
            f'<g transform="translate({x:.1f} {y:.1f}) scale({sc:.2f})">'
            f'{chain}'
            # Lotus-petal Karnaphool stud at earlobe
            f'<circle cx="0" cy="0" r="14.0" fill="{gd}" stroke="#2b1e1a" stroke-width="4.0"/>'
            f'<circle cx="0" cy="0" r="10.0" fill="none" stroke="{gl}" stroke-width="2.0" stroke-dasharray="3 3" opacity=".92"/>'
            f'<circle cx="0" cy="0" r="6.2" fill="{gem}" stroke="#2b1e1a" stroke-width="1.8"/>'
            f'<circle cx="-2.2" cy="-2.2" r="2.2" fill="#faf2dc" stroke="none"/>'
            # Sculpted filigree gold jhumka bell dome with scalloped rim & ruby accents
            f'<path d="M-12 12 Q-25 48 0 58 Q25 48 12 12 Z" fill="{gd}" stroke="#2b1e1a" stroke-width="4.5" stroke-linejoin="round"/>'
            f'<path d="M-11 23 Q0 31 11 23 M-15 38 Q0 48 15 38" fill="none" stroke="{GOLD_D}" stroke-width="3.2"/>'
            f'<path d="M-16 46 Q-8 54 0 52 Q8 54 16 46" fill="none" stroke="{gl}" stroke-width="2.8" opacity=".90"/>'
            f'<path d="M-8 18 Q-12 34 -6 46" fill="none" stroke="{gl}" stroke-width="3.0" opacity=".88" stroke-linecap="round"/>'
            f'<circle cx="0" cy="31" r="3.4" fill="{gem}" stroke="#2b1e1a" stroke-width="1.6"/>'
            # Rich 5-pearl warm-ivory hanging jhumka fringe
            f'<circle cx="-17" cy="56" r="4.0" fill="#faf2dc" stroke="#2b1e1a" stroke-width="2.1"/>'
            f'<circle cx="-9" cy="63" r="4.6" fill="#faf2dc" stroke="#2b1e1a" stroke-width="2.2"/>'
            f'<circle cx="0" cy="68" r="5.2" fill="#faf2dc" stroke="#2b1e1a" stroke-width="2.3"/>'
            f'<circle cx="9" cy="63" r="4.6" fill="#faf2dc" stroke="#2b1e1a" stroke-width="2.2"/>'
            f'<circle cx="17" cy="56" r="4.0" fill="#faf2dc" stroke="#2b1e1a" stroke-width="2.1"/>'
            f'</g>'
        )
    if mask in ("boar", "lion"):
        # Respectful golden kundala ear-ornament hanging cleanly from boar/lion earlobes & sacred brow tilak
        if v == "side":
            ex, ey = (460.0, 642.0) if mask == "boar" else (484.0, 634.0)
            tx, ty = (616.0, 664.0) if mask == "boar" else (616.0, 674.0)
            svg = (
                _jhumka_svg(ex, ey, sc=0.84)
                + f'<ellipse cx="{tx:.1f}" cy="{ty:.1f}" rx="5.2" ry="8.2" fill="#c0262c" stroke="#2b1e1a" stroke-width="2.5"/>'
                + f'<circle cx="{tx - 1.2:.1f}" cy="{ty - 2.0:.1f}" r="1.8" fill="#ffcf66" stroke="none"/>'
            )
            F.add("headwear", F._mirror(svg))
        elif v == "three_quarter":
            nx_e, ny_e = (420.0, 640.0) if mask == "boar" else (440.0, 626.0)
            fx_e, fy_e = (656.0, 634.0) if mask == "boar" else (644.0, 624.0)
            svg = (
                _jhumka_svg(nx_e, ny_e, sc=0.80)
                + _jhumka_svg(fx_e, fy_e, sc=0.66)
                + f'<path d="M562 646 Q568 657 562 668 Q556 657 562 646 Z" fill="#c0262c" stroke="#2b1e1a" stroke-width="2.5"/>'
                + f'<circle cx="562" cy="657" r="2.5" fill="#ffcf66" stroke="none"/>'
            )
            F.add("headwear", F._mirror(svg))
        return
    if v == "side":
        hm = F._head_metrics_side()
        F.add("head_fx", F._mirror(_jhumka_svg(hm["ear_x"] - 2.0, hm["ear_y"] + 34.0, sc=1.04, show_chain=True)))
    elif v == "three_quarter":
        near_j = _jhumka_svg(426.0, 796.0, sc=1.02, show_chain=True)
        # Subtle far-ear gold jhumka peek for 3/4 depth symmetry
        far_j = _jhumka_svg(650.0, 794.0, sc=0.72)
        F.add("head_fx", F._mirror(near_j + far_j))


def _shakti_necklaces_view(F, S, gd, gl):
    """Render layered temple kanthi choker + sculpted hara pendant necklace cleanly in side and 3/4 views."""
    v = getattr(F, "view", "front")
    if v == "front":
        return
    gem = S.get("gem", "#c0392b")
    if v == "side":
        bm = F._body_metrics_side()
        nx_b, nx_f = bm["nk_b"] + 10.0, bm["nk_f"] + 16.0
        cx = bm["chest_x"]
        # Tier 1: fitted kanthi gold-and-gem choker hugging base of neck cleanly below chin
        choker = (
            f'<path d="M{nx_b:.1f} 916 Q{(nx_b + nx_f) * 0.5 + 8:.1f} 942 {nx_f:.1f} 922 '
            f'L{nx_f + 4:.1f} 936 Q{(nx_b + nx_f) * 0.5 + 8:.1f} 956 {nx_b - 2:.1f} 930 Z" '
            f'fill="{gd}" stroke="#2b1e1a" stroke-width="4.5" stroke-linejoin="round"/>'
            f'<path d="M{nx_b + 3:.1f} 923 Q{(nx_b + nx_f) * 0.5 + 8:.1f} 947 {nx_f - 2:.1f} 928" '
            f'fill="none" stroke="{gl}" stroke-width="2.6" opacity=".84"/>'
        )
        for i in range(4):
            t = (i + 0.5) / 4.0
            gx = nx_b + (nx_f - nx_b) * t + 3.0
            gy = 928.0 + 13.0 * math.sin(t * math.pi)
            choker += f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="4.2" fill="{["#c0392b", gem][i % 2]}" stroke="#2b1e1a" stroke-width="2.0"/>'
        # Tier 2: layered hara beaded gold necklace draping onto upper chest with gemstone pendant
        pts_h = [_q((nx_b + 10.0, 934.0), (cx - 48.0, 998.0), (cx - 10.0, 990.0), t / 7.0) for t in range(8)]
        d_h = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts_h)
        beads_h = "".join(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.8" fill="{gd if idx % 2 == 0 else "#fff6dc"}" stroke="#2b1e1a" stroke-width="2.2"/>'
            for idx, (x, y) in enumerate(pts_h[1:-1])
        )
        px, py = pts_h[-1]
        pendant = (
            f'<circle cx="{px - 4:.1f}" cy="{py + 4:.1f}" r="9.5" fill="{gd}" stroke="#2b1e1a" stroke-width="3.2"/>'
            f'<circle cx="{px - 4:.1f}" cy="{py + 4:.1f}" r="4.8" fill="{gem}" stroke="none"/>'
            f'<circle cx="{px - 5.5:.1f}" cy="{py + 2.5:.1f}" r="1.6" fill="#fff6dc" stroke="none"/>'
        )
        F.add("front", F._mirror(choker + f'<path d="{d_h}" fill="none" stroke="{GOLD_D}" stroke-width="5.0" stroke-linecap="round"/>' + beads_h + pendant))
    elif v == "three_quarter":
        # Tier 1: fitted kanthi choker in 3/4 view
        choker = (
            f'<path d="M500 914 Q556 954 612 916 L614 932 Q556 972 498 930 Z" fill="{gd}" stroke="#2b1e1a" stroke-width="4.8" stroke-linejoin="round"/>'
            f'<path d="M506 922 Q556 958 606 924" fill="none" stroke="{gl}" stroke-width="2.8" opacity=".84"/>'
        )
        for i in range(5):
            t = (i + 0.5) / 5.0
            gx = 508.0 + 96.0 * t
            gy = 928.0 + 20.0 * math.sin(t * math.pi)
            choker += f'<circle cx="{gx:.1f}" cy="{gy:.1f}" r="4.6" fill="{["#c0392b", gem][i % 2]}" stroke="#2b1e1a" stroke-width="2.2"/>'
        # Tier 2: sculpted hara pendant necklace draping gracefully over upper bust
        pts_h = [_q((502.0, 932.0), (558.0, 1046.0), (610.0, 932.0), t / 8.0) for t in range(9)]
        d_h = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts_h)
        beads_h = "".join(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.0" fill="{gd if idx % 2 == 0 else "#fff6dc"}" stroke="#2b1e1a" stroke-width="2.2"/>'
            for idx, (x, y) in enumerate(pts_h[1:-1])
        )
        mx, my = pts_h[4]
        pendant = (
            f'<path d="M{mx - 12:.1f} {my - 2:.1f} Q{mx:.1f} {my + 22:.1f} {mx + 12:.1f} {my - 2:.1f} Q{mx:.1f} {my - 10:.1f} {mx - 12:.1f} {my - 2:.1f} Z" '
            f'fill="{gd}" stroke="#2b1e1a" stroke-width="3.4"/>'
            f'<circle cx="{mx:.1f}" cy="{my + 3:.1f}" r="5.5" fill="{gem}" stroke="none"/>'
            f'<circle cx="{mx - 1.6:.1f}" cy="{my + 1.2:.1f}" r="1.8" fill="#fff6dc" stroke="none"/>'
        )
        F.add("front", F._mirror(choker + f'<path d="{d_h}" fill="none" stroke="{GOLD_D}" stroke-width="5.2" stroke-linecap="round"/>' + beads_h + pendant))


def _shakti_limb_regalia_view(F, S, gd, gl):
    """Render fitted blouse sleeve zari cuffs, ornate keyura armlets, stacked kankana bangles, and nupura anklets in side & 3/4 views."""
    v = getattr(F, "view", "front")
    if v == "front":
        return
    gem = S.get("gem", "#c0392b")
    fd = getattr(F, "facing", 1)
    bm = F._body_metrics_side()
    b_eff = bm["b_eff"]
    prof = (getattr(F, "legs", None) or {}).get("profile", 0)
    sw = getattr(F, "sw", 122)

    # 1. Arm sleeve zari cuffs, pointed keyura armlets & stacked kankana bangles aligned to live arm geometry
    for a in F.arms:
        is_far = (a.sd == fd) or a.back
        lay = "arms_back" if is_far else "arms"
        band_c = mix(gd, "#221638", 0.16) if is_far else gd
        if v == "side":
            sx = 540.0 + (fd * (14.0 + 14.0 * bm["db"]) if is_far else -fd * (14.0 + 12.0 * bm["db"]))
            sy = 982.0 + a.dy
            u_ang = (a.sd * a.upper) * fd
            raw_f = (a.sd * a.fore) * fd
            if prof:
                f_ang = u_ang + (22.0 if u_ang > 4.0 else 12.0)
            elif (a.sd * fd) < 0 and a.fore > a.upper:
                f_ang = min(u_ang - 6.0, raw_f)
            else:
                f_ang = max(u_ang + 6.0, raw_f)
            ex = sx + fd * a.ul * math.sin(math.radians(u_ang))
            ey = sy + a.ul * math.cos(math.radians(u_ang))
            wx = ex + fd * a.fl * math.sin(math.radians(f_ang))
            wy = ey + a.fl * math.cos(math.radians(f_ang))
            S_pt, E_pt, W_pt = (sx, sy), (ex, ey), (wx, wy)
            cU = ((sx + ex) * 0.5 - fd * 10.0, (sy + ey) * 0.5)
            cF = ((ex + wx) * 0.5 - fd * 8.0, (ey + wy) * 0.5)
            w_sc = (0.42 + 0.58 * b_eff) * 0.90
        else:
            sw_a = (sw * (0.72 if is_far else 0.94)) - 6.0
            S_pt, E_pt, W_pt = a.joints(sw_a)
            cU = ((S_pt[0] + E_pt[0]) * 0.5 + a.sd * 12.0, (S_pt[1] + E_pt[1]) * 0.5)
            cF = ((E_pt[0] + W_pt[0]) * 0.5 + a.sd * 8.0, (E_pt[1] + W_pt[1]) * 0.5)
            w_sc = (0.40 + 0.60 * b_eff) * (0.94 if is_far else 1.0)

        aU = math.degrees(math.atan2(E_pt[1] - S_pt[1], E_pt[0] - S_pt[0])) + 90.0
        aF = math.degrees(math.atan2(W_pt[1] - E_pt[1], W_pt[0] - E_pt[0])) + 90.0
        arm_reg = ""
        # Blouse sleeve zari cuff band at t=0.25 along upper arm
        cx_s, cy_s = _q(S_pt, cU, E_pt, 0.25)
        rw_s = 32.0 * w_sc
        arm_reg += (
            f'<g transform="translate({cx_s:.1f} {cy_s:.1f}) rotate({aU:.1f})">'
            f'<rect x="{-rw_s:.1f}" y="-5.5" width="{rw_s * 2:.1f}" height="11" rx="4.5" fill="{band_c}" stroke="#2b1e1a" stroke-width="3.6"/>'
            f'<line x1="{-rw_s + 4:.1f}" y1="-1.5" x2="{rw_s - 4:.1f}" y2="-1.5" stroke="{gl}" stroke-width="2.2" opacity=".82"/>'
            f'</g>'
        )
        # Ornate pointed temple keyura armlet crest at t=0.52 along upper arm
        kx, ky = _q(S_pt, cU, E_pt, 0.52)
        rw_k = 28.0 * w_sc
        arm_reg += (
            f'<g transform="translate({kx:.1f} {ky:.1f}) rotate({aU:.1f})">'
            f'<path d="M{-rw_k:.1f} 4 Q0 -16 {rw_k:.1f} 4 L{rw_k - 3:.1f} 11 Q0 2 {-rw_k + 3:.1f} 11 Z" '
            f'fill="{band_c}" stroke="#2b1e1a" stroke-width="3.4" stroke-linejoin="round"/>'
            f'<circle cx="0" cy="-1.5" r="5.2" fill="{gem}" stroke="#2b1e1a" stroke-width="2.0"/>'
            f'<circle cx="-1.5" cy="-3.0" r="1.6" fill="#fff6dc" stroke="none"/>'
            f'</g>'
        )
        # Stacked kankana bangles (gold + accent/gem + gold) near wrist (t=0.77, 0.84, 0.91)
        for bi, bt in enumerate((0.77, 0.84, 0.91)):
            bx, by_ = _q(E_pt, cF, W_pt, bt)
            rw_b = (21.5 - bi * 1.4) * w_sc
            bc_i = (mix("#c0392b", "#221638", 0.16) if is_far else "#c0392b") if bi == 1 else band_c
            arm_reg += (
                f'<g transform="translate({bx:.1f} {by_:.1f}) rotate({aF:.1f})">'
                f'<rect x="{-rw_b:.1f}" y="-4.2" width="{rw_b * 2:.1f}" height="8.4" rx="3.8" fill="{bc_i}" stroke="#2b1e1a" stroke-width="3.0"/>'
                f'<line x1="{-rw_b + 3:.1f}" y1="-1.2" x2="{rw_b - 3:.1f}" y2="-1.2" stroke="{gl}" stroke-width="1.8" opacity=".80"/>'
                f'</g>'
            )
        F.add(lay, arm_reg)

    # 2. Golden nupura anklets with pearl ghungroo bells cleanly seated at the visible ankles (standing poses)
    if getattr(F, "pose", "stand") != "seat":
        ank_svg = ""
        lg = getattr(F, "legs", None) or {}
        if v == "side":
            for sd in (fd, -fd):
                is_far = (sd == fd)
                sp = lg.get("L" if sd == -1 else "R", {})
                hx = 540.0 + (fd * 10.0 if is_far else -fd * 6.0)
                if prof:
                    th, sh = math.radians(sp.get("thigh", 0)), math.radians(sp.get("shin", 0))
                    ax = hx + 290.0 * math.sin(th) + 250.0 * math.sin(sh)
                    ay = 1310.0 + 290.0 * math.cos(th) + 250.0 * math.cos(sh)
                elif lg:
                    th = math.radians(sp.get("thigh", 4 if not is_far else -4))
                    sh = math.radians(sp.get("shin", -2 if not is_far else -6))
                    lift = sp.get("lift", 0.0)
                    ax = hx + fd * (290.0 * math.sin(th) + 250.0 * math.sin(sh))
                    ay = 1310.0 + 290.0 * math.cos(th) - lift * 65.0 + 250.0 * math.cos(sh) - lift * 40.0
                else:
                    ax = hx + (fd * 12.0 if is_far else -fd * 12.0)
                    ay = 1854.0
                ank_c = mix(gd, "#221638", 0.16) if is_far else gd
                ank_svg += (
                    f'<g transform="translate({ax:.1f} {ay:.1f})">'
                    f'<path d="M-21 -3 Q0 10 21 -3" fill="none" stroke="#2b1e1a" stroke-width="13.5" stroke-linecap="round"/>'
                    f'<path d="M-21 -3 Q0 10 21 -3" fill="none" stroke="{ank_c}" stroke-width="7.2" stroke-linecap="round"/>'
                    f'<path d="M-15 -1.5 Q0 7.5 15 -1.5" fill="none" stroke="{gl}" stroke-width="2.4" opacity=".84" stroke-linecap="round"/>'
                    f'<circle cx="-11" cy="5.5" r="3.4" fill="#fff6dc" stroke="#2b1e1a" stroke-width="2.0"/>'
                    f'<circle cx="0" cy="8.2" r="3.8" fill="{gem}" stroke="#2b1e1a" stroke-width="2.0"/>'
                    f'<circle cx="11" cy="5.5" r="3.4" fill="#fff6dc" stroke="#2b1e1a" stroke-width="2.0"/>'
                    f'</g>'
                )
        else:
            # 3/4 view ankles
            for sd in (fd, -fd):
                is_far = (sd == fd)
                sp = lg.get("L" if sd == -1 else "R", {})
                hx = 540.0 + sd * (42.0 if is_far else 48.0) * (0.55 + 0.45 * b_eff)
                if lg and ("thigh" in sp or "shin" in sp):
                    th, sh = math.radians(sp.get("thigh", 0)), math.radians(sp.get("shin", 0))
                    lift = sp.get("lift", 0.0)
                    ax = hx + fd * (290.0 * math.sin(th) + 250.0 * math.sin(sh)) * 0.82 + sd * 10.0
                    ay = 1310.0 + 290.0 * math.cos(th) - lift * 62.0 + 250.0 * math.cos(sh) - lift * 38.0
                else:
                    ax = 540.0 + sd * (50.0 if is_far else 52.0) + fd * 12.0
                    ay = 1854.0
                ank_c = mix(gd, "#221638", 0.16) if is_far else gd
                ank_svg += (
                    f'<g transform="translate({ax:.1f} {ay:.1f})">'
                    f'<path d="M-23 -3 Q0 11 23 -3" fill="none" stroke="#2b1e1a" stroke-width="14.0" stroke-linecap="round"/>'
                    f'<path d="M-23 -3 Q0 11 23 -3" fill="none" stroke="{ank_c}" stroke-width="7.6" stroke-linecap="round"/>'
                    f'<path d="M-16 -1.5 Q0 8.0 16 -1.5" fill="none" stroke="{gl}" stroke-width="2.6" opacity=".84" stroke-linecap="round"/>'
                    f'<circle cx="-12" cy="6.0" r="3.6" fill="#fff6dc" stroke="#2b1e1a" stroke-width="2.0"/>'
                    f'<circle cx="0" cy="8.8" r="4.0" fill="{gem}" stroke="#2b1e1a" stroke-width="2.0"/>'
                    f'<circle cx="12" cy="6.0" r="3.6" fill="#fff6dc" stroke="#2b1e1a" stroke-width="2.0"/>'
                    f'</g>'
                )
        if ank_svg:
            F.add("legs", ank_svg)


def _apply_regalia_mukuta(F, S, gd):
    """Apply multi-view myth_regalia mukuta (karanda_makuta or kirita_makuta) with calibrated 3/4 and side skull proportions and seated shishphool diadem rim."""
    import myth_regalia as _rg
    crown_col = S.get("crown") or gd
    gem1 = S.get("gem", "#c0392b")
    cstyle = S.get("crown_style", "kirita_makuta")
    hw_layer = F.layers["headwear"]
    n_before = len(hw_layer)
    if cstyle == "karanda_makuta":
        _rg.karanda_makuta(F, gold=crown_col, gem1=gem1)
    else:
        _rg.kirita_makuta(F, gold=crown_col, gem1=gem1)
    v = getattr(F, "view", "front")
    if v in ("side", "three_quarter") and len(hw_layer) > n_before:
        if v == "side":
            hm = F._head_metrics_side()
            cx_raw = (hm["occ_x"] + hm["fore_x"]) * 0.5 - 2.0
            ax = cx_raw if getattr(F, "facing", 1) >= 0 else (1080.0 - cx_raw)
            ay = 656.0
            if cstyle == "karanda_makuta":
                sx, sy, dy = 0.84, 0.96, 8.0
            else:
                sx, sy, dy = 0.88, 0.98, 7.0
            # Seated shishphool / diadem brow-band hugging skull from occiput to temple hairline + maang-tikka pendant
            x0, x1 = hm["occ_x"] + 26.0, hm["fore_x"] + 2.0
            by = hm["top_y"] + 48.0
            diadem_rim = (
                f'<path d="M{x0:.1f} {by + 4:.1f} Q{(x0 + x1) * 0.5:.1f} {by - 12:.1f} {x1:.1f} {by + 10:.1f} '
                f'L{x1 - 3:.1f} {by + 24:.1f} Q{(x0 + x1) * 0.5:.1f} {by + 4:.1f} {x0 - 2:.1f} {by + 18:.1f} Z" '
                f'fill="{crown_col}" stroke="#2b1e1a" stroke-width="4.5" stroke-linejoin="round"/>'
                f'<path d="M{x0 + 4:.1f} {by + 9:.1f} Q{(x0 + x1) * 0.5:.1f} {by - 5:.1f} {x1 - 4:.1f} {by + 14:.1f}" '
                f'fill="none" stroke="#fff3c0" stroke-width="2.8" opacity=".86"/>'
                + "".join(
                    f'<circle cx="{x0 + (x1 - x0) * (i + 0.5) / 6.0:.1f}" cy="{by + 18 - 10 * math.sin(((i + 0.5) / 6.0) * math.pi):.1f}" '
                    f'r="3.8" fill="#fff6dc" stroke="#2b1e1a" stroke-width="1.8"/>'
                    for i in range(6)
                )
                # Maang-tikka temple jewel drop seated cleanly above brow
                + f'<circle cx="{x1 - 4:.1f}" cy="{by + 28:.1f}" r="6.8" fill="{crown_col}" stroke="#2b1e1a" stroke-width="2.8"/>'
                + f'<circle cx="{x1 - 4:.1f}" cy="{by + 28:.1f}" r="3.4" fill="{gem1}" stroke="none"/>'
                + f'<circle cx="{x1 - 5.2:.1f}" cy="{by + 26.8:.1f}" r="1.2" fill="#fff6dc" stroke="none"/>'
            )
            seat_svg = F._mirror(diadem_rim)
        else:
            ax = 544.0 if getattr(F, "facing", 1) >= 0 else 536.0
            ay = 618.0
            if cstyle == "karanda_makuta":
                sx, sy, dy = 0.90, 0.98, 6.0
            else:
                sx, sy, dy = 0.94, 1.00, 4.0
            # Seated 3/4 shishphool brow-band with warm-pearl trim & central maang-tikka jewel
            diadem_rim = (
                f'<path d="M442 634 Q554 606 638 632 L636 648 Q554 624 444 650 Z" '
                f'fill="{crown_col}" stroke="#2b1e1a" stroke-width="4.6" stroke-linejoin="round"/>'
                f'<path d="M448 640 Q554 614 632 638" fill="none" stroke="#fff3c0" stroke-width="2.8" opacity=".86"/>'
                + "".join(
                    f'<circle cx="{454 + i * 28:.1f}" cy="{647 - 12 * math.sin((i / 6.0) * math.pi):.1f}" '
                    f'r="4.0" fill="#fff6dc" stroke="#2b1e1a" stroke-width="1.9"/>'
                    for i in range(7)
                )
                + f'<circle cx="566" cy="656" r="8.2" fill="{crown_col}" stroke="#2b1e1a" stroke-width="3.0"/>'
                + f'<circle cx="566" cy="656" r="4.0" fill="{gem1}" stroke="none"/>'
                + f'<circle cx="564.5" cy="654.5" r="1.4" fill="#fff6dc" stroke="none"/>'
            )
            seat_svg = F._mirror(diadem_rim)
        added = "".join(hw_layer[n_before:])
        hw_layer[n_before:] = [
            f'<g transform="translate({ax:.1f} {ay + dy:.1f}) scale({sx:.3f} {sy:.3f}) translate({-ax:.1f} {-ay:.1f})">{added}</g>' + seat_svg
        ]


# ---------------------------------------------------------------- universal canon pose hook (v14.0, Lane 09)
_POSE_GESTURES_HOOK = {
    "rest": (10, 6), "hang_out": (24, 14), "offer": (30, 95), "show": (30, 30),
    "raise": (62, 165), "abhaya": (62, 165), "varada": (34, 40),
    "strike_fwd": (88, 134), "strike_up": (120, 170), "wide": (96, 150),
    "overhead": (140, 176), "guard": (50, 120), "sweep_down": (70, 40),
    "hip": (34, -30), "namaste": (26, -34), "bless_high": (78, 172),
    "point": (68, 86), "bow_arms": (18, -22), "meditate": (18, -14),
    "shield_up": (58, 138), "crouch_arms": (28, 36), "leap_arms": (118, 162),
    "bow_hold": (88, 94), "bow_draw": (58, -42), "bow_release": (108, 148),
    "trishula_ready": (54, 134), "trishula_high": (128, 174),
    "shock_up": (98, 154), "heart_hand": (22, -26),
}

_VISEME_MAP_HOOK = {
    "ah": ("ah", 0.74, 1.02),
    "oh": ("oh", 0.58, 0.78),
    "o": ("oh", 0.58, 0.78),
    "ee": ("ee", 0.42, 1.16),
    "mm": ("smile", 0.00, 0.92),
    "closed": ("smile", 0.00, 0.92),
    "rest": ("smile", 0.00, 0.92),
    "grit": ("ee", 0.32, 1.08),
    "smile": ("smile", 0.00, 1.00),
    "roar": ("roar", 0.92, 1.12),
    "shout": ("roar", 0.92, 1.12),
    "gasp": ("gasp", 0.68, 0.88),
    "open": ("ah", 0.65, 1.00),
    "frown": ("frown", 0.12, 0.94),
}

_FIGURE_POSE_KEYS_HOOK = {
    "legs", "tilt", "head_tilt", "head_nod_dy", "blink", "lid", "brow_dy",
    "eye_pop", "gaze", "mouth", "mouth_open", "mouth_width",
    "hair_sway", "cloth_sway", "jewel_sway", "pallu_sway", "neck_sway",
    "braid_sway", "pose", "stance", "arm_overrides", "leg_overrides",
}


def _norm_weapon_token_hook(tok):
    s = str(tok or "").strip().lower()
    for suf in ("_kaumodaki", "_straight", "_broad", "_spiked", "_d", "_bare"):
        if s.endswith(suf) and len(s) > len(suf):
            s = s[:-len(suf)]
    return s


def _clone_arm_hook(a, **upd):
    from crayon_human import Arm as _Arm
    return _Arm(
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


def _apply_arm_entry_hook(base_arm, val):
    from crayon_human import Arm as _Arm
    if isinstance(val, _Arm):
        if val.hold is None and base_arm.hold is not None:
            return _clone_arm_hook(
                val, hold=base_arm.hold, hold_angle=base_arm.hold_angle,
                hold_dy=base_arm.hold_dy, hold_dx=base_arm.hold_dx,
            )
        return val
    if isinstance(val, str):
        u, f = _POSE_GESTURES_HOOK.get(val, (base_arm.upper, base_arm.fore))
        return _clone_arm_hook(base_arm, upper=u, fore=f)
    if isinstance(val, (tuple, list)) and len(val) >= 2:
        return _clone_arm_hook(base_arm, upper=float(val[0]), fore=float(val[1]))
    if isinstance(val, dict):
        upd = {}
        for k in ("side", "upper", "fore", "ul", "fl", "hand", "hold", "hold_angle", "dy", "hold_dy", "hold_dx", "back"):
            if k in val:
                upd[k] = val[k]
        return _clone_arm_hook(base_arm, **upd)
    return base_arm


def _hide_weapons_on_arms_hook(arms, hide_hand_weapon):
    if hide_hand_weapon is None or hide_hand_weapon is False:
        return arms
    out = [_clone_arm_hook(a) for a in arms]
    if hide_hand_weapon is True:
        return [
            _clone_arm_hook(a, hold=None, hand=("open" if a.hold is not None and a.hand == "fist" else a.hand))
            for a in out
        ]
    tokens = list(hide_hand_weapon) if isinstance(hide_hand_weapon, (list, tuple, set)) else [hide_hand_weapon]
    for tok in tokens:
        if isinstance(tok, bool):
            continue
        if isinstance(tok, int):
            if 0 <= tok < len(out):
                a = out[tok]
                out[tok] = _clone_arm_hook(a, hold=None, hand=("open" if a.hold is not None and a.hand == "fist" else a.hand))
        elif isinstance(tok, str):
            t_up = tok.strip().upper()
            if t_up in ("L", "R"):
                for i, a in enumerate(out):
                    if ("L" if getattr(a, "sd", -1) < 0 else "R") == t_up and a.hold is not None:
                        out[i] = _clone_arm_hook(a, hold=None, hand=("open" if a.hand == "fist" else a.hand))
            else:
                t_norm = _norm_weapon_token_hook(tok)
                for i, a in enumerate(out):
                    if a.hold is not None and (str(a.hold).lower() == tok.strip().lower() or _norm_weapon_token_hook(a.hold) == t_norm):
                        out[i] = _clone_arm_hook(a, hold=None, hand=("open" if a.hand == "fist" else a.hand))
    return out


def _apply_universal_pose_hook(arms, em, kw, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None):
    """Apply universal pose_dict, hide_hand_weapon, blink, and viseme overrides.

    Delegates to `canon_pose_hook` when present (Lane 01), with a complete built-in
    fallback so all canon builders work identically before and after Lane 01 merges.
    """
    kw = dict(kw)
    arms_out = [_clone_arm_hook(a) for a in arms] if arms else []
    em_out = em

    # Optional delegation to canon_pose_hook (Lane 01) when available
    try:
        import canon_pose_hook as _cph
        import inspect as _insp
        for _fn_name in ("apply_pose_hook", "apply_canon_pose", "resolve_canon_pose", "apply_pose_dict", "canon_pose_kwargs"):
            _fn = getattr(_cph, _fn_name, None)
            if callable(_fn):
                _sig = _insp.signature(_fn)
                _pool = dict(
                    arms=arms_out, default_arms=arms_out, em=em_out, expression=em_out,
                    kw=kw, kwargs=kw, pose_dict=pose_dict, pose=pose_dict,
                    hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme,
                )
                _call_kw = {k: v for k, v in _pool.items() if k in _sig.parameters}
                _res = _fn(**_call_kw)
                if isinstance(_res, dict):
                    if "arms" in _res and isinstance(_res["arms"], (list, tuple)):
                        arms_out = list(_res["arms"])
                    if "expression" in _res and _res["expression"]:
                        em_out = _res["expression"]
                    for _k, _v in _res.items():
                        if _k in _FIGURE_POSE_KEYS_HOOK and _v is not None:
                            kw[_k] = _v
                elif isinstance(_res, tuple) and len(_res) == 3:
                    _r_arms, _r_em, _r_kw = _res
                    if isinstance(_r_arms, (list, tuple)):
                        arms_out = list(_r_arms)
                    if _r_em:
                        em_out = _r_em
                    if isinstance(_r_kw, dict):
                        kw.update({k: v for k, v in _r_kw.items() if k in _FIGURE_POSE_KEYS_HOOK and v is not None})
                break
    except Exception:
        pass

    # Built-in fallback & normalization (guarantees consistent behavior even before Lane 01 merges)
    if isinstance(pose_dict, dict):
        kw.setdefault("pose_dict", pose_dict)
        p_arms = pose_dict.get("arms")
        if isinstance(p_arms, dict):
            for k, val in p_arms.items():
                if isinstance(k, int) or (isinstance(k, str) and k.isdigit()):
                    idx = int(k)
                    if 0 <= idx < len(arms_out):
                        arms_out[idx] = _apply_arm_entry_hook(arms_out[idx], val)
                elif isinstance(k, str) and k.upper() in ("L", "R"):
                    side_k = k.upper()
                    for idx, a in enumerate(arms_out):
                        if ("L" if getattr(a, "sd", -1) < 0 else "R") == side_k:
                            arms_out[idx] = _apply_arm_entry_hook(a, val)
                            break
        elif isinstance(p_arms, (list, tuple)):
            for idx, val in enumerate(p_arms):
                if idx < len(arms_out):
                    arms_out[idx] = _apply_arm_entry_hook(arms_out[idx], val)

        if "lean" in pose_dict and pose_dict["lean"] is not None and "tilt" not in pose_dict:
            kw.setdefault("tilt", float(pose_dict["lean"]))
        if ("gaze_dx" in pose_dict or "gaze_dy" in pose_dict) and "gaze" not in pose_dict:
            kw.setdefault("gaze", (float(pose_dict.get("gaze_dx", 0.0)), float(pose_dict.get("gaze_dy", 0.0))))
        for fk in _FIGURE_POSE_KEYS_HOOK:
            if fk in pose_dict and pose_dict[fk] is not None:
                kw[fk] = pose_dict[fk]
        if pose_dict.get("expression"):
            em_out = pose_dict["expression"]
        elif pose_dict.get("em"):
            em_out = pose_dict["em"]
        if hide_hand_weapon is None and "hide_hand_weapon" in pose_dict:
            hide_hand_weapon = pose_dict["hide_hand_weapon"]
        if blink is None and "blink" in pose_dict:
            blink = pose_dict["blink"]
        if viseme is None and "viseme" in pose_dict:
            viseme = pose_dict["viseme"]

    if blink is not None:
        bval = 1.0 if blink is True else (0.0 if blink is False else max(0.0, min(1.0, float(blink))))
        kw["blink"] = bval
        if bval > 0.02:
            kw["lid"] = max(float(kw.get("lid") or 0.0), min(0.95, bval * 0.92))

    if viseme is not None:
        if isinstance(viseme, dict):
            vname = str(viseme.get("viseme") or viseme.get("mouth") or viseme.get("shape") or "ah").strip().lower()
            m_shape, m_open, m_width = _VISEME_MAP_HOOK.get(vname, (vname, 0.55, 1.0))
            kw["mouth"] = viseme.get("mouth", m_shape)
            kw["mouth_open"] = float(viseme.get("mouth_open", m_open))
            kw["mouth_width"] = float(viseme.get("mouth_width", m_width))
        else:
            vname = str(viseme).strip().lower()
            m_shape, m_open, m_width = _VISEME_MAP_HOOK.get(vname, (vname, 0.55, 1.0))
            kw["mouth"] = m_shape
            kw["mouth_open"] = m_open
            kw["mouth_width"] = m_width

    if hide_hand_weapon is not None and hide_hand_weapon is not False:
        arms_out = _hide_weapons_on_arms_hook(arms_out, hide_hand_weapon)

    return arms_out, em_out, kw


def devi_base(uid, S, em="calm", view="front", facing=None, front_pose=None, front_pose_phase=0.5, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, halo=True, aura=None, **o):
    view, facing = ch.parse_view_and_facing(view, facing)
    o = dict(o)
    # Apply optional front_pose_engine preset as defaults (caller kwargs in `o` win)
    if front_pose:
        fp = _front_pose_overrides(front_pose, front_pose_phase)
        for k, val in fp.items():
            o.setdefault(k, val)
        if view == "front" and "view" in o:
            view = o.pop("view")
        else:
            o.pop("view", None)
    else:
        if "view" in o:
            view = o.pop("view")
    # Resolve expression override cleanly (avoids duplicate `expression` kwarg when passing **front_pose_params(...))
    if "expression" in o:
        expr_override = o.pop("expression")
        if expr_override:
            em = expr_override
    v = _norm_view(view)
    gd, gl = S.get("trim", GOLD), "#fff3c0"; rr = S.get("pallu", "#c0392b"); rd = mix(rr, "#221638", .35)
    mask = S.get("mask")
    pn = S.get("persona")
    if viseme is not None or (isinstance(pose_dict, dict) and pose_dict.get("viseme") is not None):
        _v_pre = viseme if viseme is not None else pose_dict.get("viseme")
        _, _, _v_kw = _apply_universal_pose_hook([], em, {}, viseme=_v_pre)
        for _vk, _vv in _v_kw.items():
            o.setdefault(_vk, _vv)
    explicit_mouth = o.get("mouth")
    use_persona = bool(pn and v == "front")
    if use_persona:
        em_key = _persona_register(pn, em)
        # Preserve expressive combat mouths (grit, ah, grin, shout) when supplied by front_pose_engine
        if explicit_mouth in ("grit", "ah", "grin", "open", "shout", "o"):
            em_key_m = f"{em_key}_m_{explicit_mouth}"
            if em_key_m not in ch.EXPR:
                e_copy = dict(ch.EXPR[em_key])
                e_copy["mouth"] = explicit_mouth
                ch.EXPR[em_key_m] = e_copy
            em_key = em_key_m
    use_regalia_crown = (not mask)
    hw = None if (mask or use_regalia_crown) else "kirita"
    override_arms = o.pop("arms", None)
    if override_arms == 10:
        override_arms = ARMS10
    pose_tilt = float(o.get("tilt") or 0.0)
    resolved_arms = _merge_pose_arms(S["arms"], override_arms, pose_tilt=pose_tilt)
    _combat_active = (combat_combo is not None) or (arm_swings is not None)
    _delegated_fx = None
    if _combat_active:
        _del = _delegate_shakti_multi_arm(
            resolved_arms, combat_combo, combat_phase, arm_swings,
            view=v, facing=facing, deity_name=S.get("persona", "durga"),
        )
        if _del is not None:
            resolved_arms, _c_body, _delegated_fx = _del
            resolved_arms = _guard_shakti_face_clearance(resolved_arms, view=v, facing=facing)
        else:
            resolved_arms, _c_body = _shakti_combat_pose(
                resolved_arms, combo=combat_combo, phase=combat_phase,
                arm_swings=arm_swings, view=v, facing=facing,
            )
        for _bk, _bv in _c_body.items():
            if _bk == "expression":
                if em == "calm" and not front_pose:
                    em = _bv
                    if use_persona:
                        em_key = _persona_register(pn, em)
            else:
                o.setdefault(_bk, _bv)
    if pose_dict is not None or hide_hand_weapon is not None or blink is not None or viseme is not None:
        resolved_arms, em, o = _apply_universal_pose_hook(
            resolved_arms, em, o,
            pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme,
        )
        if use_persona:
            em_key = _persona_register(pn, em)
            _em_m = o.get("mouth")
            if _em_m in ("grit", "ah", "grin", "open", "shout", "o", "oh", "ee", "roar", "gasp"):
                em_key_m = f"{em_key}_m_{_em_m}"
                if em_key_m not in ch.EXPR:
                    e_copy = dict(ch.EXPR[em_key])
                    e_copy["mouth"] = _em_m
                    ch.EXPR[em_key_m] = e_copy
                em_key = em_key_m
    F = Figure(uid, gender="female", pose=o.pop("pose", "stand"), skin=mkskin(S["skin"]) if isinstance(S["skin"], str) else S["skin"],
               hair=(S.get("hairstyle", "long") if not mask else "baldhead"), hair_color=S.get("hair", "#2b2220"),
               face=S.get("face", "oval"), nose_style=S.get("nose", "classic"), eye_style=S.get("eyes", "almond"), build=S.get("build", 1.0),
               headwear=hw, headwear_color=S.get("crown"), lower="sari", lower_color=S["sari"], trim=gd, upper="blouse", upper_color=S["blouse"],
               jewelry=(("regal_arms", "necklace", "anklets") if (v in ("side", "three_quarter") or mask) else ("earrings", "regal_arms", "necklace", "anklets")), expression=(em_key if use_persona else em),
               arms=resolved_arms, view=v, facing=facing, **_cap(resolved_arms, S["blouse"], o))
    _shade_back_arms(F)
    if use_persona:
        persona_face(F, pn, em, 0)
    elif pn and v == "three_quarter":
        persona_face_tq(F, pn, em)
    elif pn and v == "side":
        persona_face_side(F, pn, em)
    if use_regalia_crown:
        _apply_regalia_mukuta(F, S, gd)
    STYLES[S.get("style", "sari")](F, S, gd, gl, rr, rd)
    if v in ("side", "three_quarter"):
        _shakti_necklaces_view(F, S, gd, gl)
        _shakti_limb_regalia_view(F, S, gd, gl)
    if S.get("garland"): _garland(F, *S["garland"], kind=("mundamala" if pn == "chamunda" else "floral"))
    big = lambda svg: f'<g transform="translate(540 706) scale(1.1 1.2) translate(-540 -706)">{svg}</g>'   # mask is taller/wider than the human head so no human face shows through
    if mask == "boar":
        sk_b = S["skin"] if isinstance(S["skin"], str) else S["skin"]["base"]
        dk_b = S.get("hair", "#1c1418")
        if v == "side":
            head_svg = boar_head_side(sk_b, dk_b)
        elif v == "three_quarter":
            head_svg = big(boar_head_tq(sk_b, dk_b))
        else:
            head_svg = big(boar_head(sk_b, dk_b))
        m_svg = head_svg + _animal_diadem(gd, S.get("gem", "#c0392b"), view=v)
        F.add("headwear", F._mirror(m_svg) if v != "front" else m_svg)
    if mask == "lion":
        mane_svg = lion_mane(S.get("mane", "#c8742a"), S.get("mane2", "#8e4a1c"), view=v)
        F.add("backhair", F._mirror(mane_svg) if v != "front" else mane_svg)
        if v == "side":
            head_svg = lion_head_side(S["skin"], "#f2dcae")
        elif v == "three_quarter":
            head_svg = big(lion_head_tq(S["skin"], "#f2dcae"))
        else:
            head_svg = big(lion_head(S["skin"], "#f2dcae"))
        m_svg = head_svg + _animal_diadem(gd, S.get("gem", "#2f8f6a"), view=v)
        F.add("headwear", F._mirror(m_svg) if v != "front" else m_svg)
    if v in ("side", "three_quarter"):
        _shakti_earrings_view(F, S, gd, gl)
    for fn in S.get("extras", ()): fn(F)
    show_halo = (halo if aura is None else aura)
    if show_halo and S.get("halo", True):
        globals()["aura"](F, *S.get("aura", ("lotus",)))
    if _combat_active:
        if _delegated_fx:
            F.add("back", _delegated_fx)
        else:
            _render_shakti_weapon_fx(F, resolved_arms, combo=combat_combo, phase=combat_phase)
    return F

# ---------------------------------------------------------------- extras
def crescent_and_naga(F):    # Maheshvari: crescent moon seated on the crown, hooded serpent draped gracefully round the neck with zero chin overlap
    v = getattr(F, "view", "front")
    cr = f'<path d="M510 300 A34 34 0 1 0 570 300 A26 26 0 1 1 510 300 Z" fill="#f4efe0" stroke-width="6"/>'
    if v == "side":
        F.add("headwear", F._mirror(f'<g transform="translate(534 452) scale(0.84) translate(-540 -318)">{cr}</g>'))
    elif v == "three_quarter":
        F.add("headwear", F._mirror(f'<g transform="translate(556 410) scale(0.90) translate(-540 -318)">{cr}</g>'))
    else:
        F.add("headwear", cr)
    if v == "side":
        # Coil drapes cleanly around base of neck/shoulders (y=934..974); hood rises gracefully behind back-shoulder/nape (zero chin overlap!)
        body = "M476 926 Q492 972 544 976 Q586 974 596 942"
        ng = (f'<path d="{body}" fill="none" stroke-width="17" stroke-linecap="round"/><path d="{body}" fill="none" stroke="#6a8a6a" stroke-width="10.5" stroke-linecap="round"/>'
              f'<path d="{body}" fill="none" stroke="#9cb89a" stroke-width="3.2" stroke-dasharray="7 9"/>'
              f'<path d="M474 928 Q442 904 446 876 Q454 858 474 868 Q488 882 482 904 Z" fill="#6a8a6a" stroke-width="5.5" stroke-linejoin="round"/>'
              f'<circle cx="460" cy="878" r="3.4" fill="{INK}" stroke="none"/>'
              f'<path d="M446 870 l-14 -6 M446 870 l-11 4" stroke="#c0392b" stroke-width="2.6" stroke-linecap="round"/>')
        F.add("front", F._mirror(ng))
        return
    if v == "three_quarter":
        body = "M478 914 Q456 968 518 1000 Q580 1026 632 986 Q664 956 648 920"
        ng = (f'<path d="{body}" fill="none" stroke-width="20"/><path d="{body}" fill="none" stroke="#6a8a6a" stroke-width="13"/><path d="{body}" fill="none" stroke="#9cb89a" stroke-width="3.8" stroke-dasharray="8 10"/>'
              f'<path d="M640 924 Q678 894 662 864 Q652 846 630 858 Q620 876 632 894 Z" fill="#6a8a6a" stroke-width="6.5"/>'
              f'<circle cx="646" cy="872" r="3.8" fill="{INK}" stroke="none"/><path d="M662 860 l15 -7 M662 860 l11 4" stroke="#c0392b" stroke-width="2.8"/>')
        F.add("front", F._mirror(ng))
        return
    body = "M470 900 Q440 960 500 996 Q560 1030 620 990 Q660 960 640 912"
    ng = (f'<path d="{body}" fill="none" stroke-width="22"/><path d="{body}" fill="none" stroke="#6a8a6a" stroke-width="14"/><path d="{body}" fill="none" stroke="#9cb89a" stroke-width="4" stroke-dasharray="8 10"/>'
          f'<path d="M628 916 Q668 880 650 846 Q640 826 616 840 Q604 860 618 880 Z" fill="#6a8a6a" stroke-width="7"/><circle cx="634" cy="856" r="4" fill="{INK}" stroke="none"/><path d="M650 842 l16 -8 M650 842 l12 4" stroke="#c0392b" stroke-width="3"/>')
    F.add("front", ng)
def peacock_crest(F):        # Kaumari: sacred peacock feather plume crowning her kirita
    v = getattr(F, "view", "front")
    pc = ('<path d="M540 330 Q514 256 540 210 Q566 256 540 330 Z" fill="#1e7a68" stroke-width="5"/>'
          '<ellipse cx="540" cy="258" rx="14" ry="20" fill="#2e56a8" stroke="#f2c14e" stroke-width="3.5"/><circle cx="540" cy="256" r="6" fill="#182240" stroke="none"/>')
    if v == "side":
        F.add("headwear", F._mirror(f'<g transform="translate(514 414) scale(0.82) translate(-540 -330)">{pc}</g>'))
    elif v == "three_quarter":
        F.add("headwear", F._mirror(f'<g transform="translate(544 366) scale(0.90) translate(-540 -330)">{pc}</g>'))
    else:
        F.add("headwear", pc)
def thousand_eyes(F):        # Aindri: a row of small eyes along the crown band and shoulders
    v = getattr(F, "view", "front")
    if v == "side":
        hm = F._head_metrics_side()
        bm = F._body_metrics_side()
        x0 = hm["occ_x"] + 28.0
        x1 = hm["fore_x"] - 20.0
        by = hm["top_y"] + 24.0
        crown_eyes = "".join(
            f'<g transform="translate({x0 + i * ((x1 - x0) / 3.0):.1f} {by - 6.0 * math.sin((i / 3.0) * math.pi):.1f})">'
            f'<path d="M-9 0 Q0 -7 9 0 Q0 7 -9 0 Z" fill="#fff4d6" stroke-width="2.4"/><circle r="3.2" fill="{INK}" stroke="none"/></g>'
            for i in range(4)
        )
        F.add("headwear", F._mirror(crown_eyes))
        sx = (bm["bx_sh"] + bm["chest_x"]) * 0.5 - 4.0
        sh_eyes = "".join(
            f'<g transform="translate({sx:.1f} {996 + d})"><path d="M-10 0 Q0 -7.5 10 0 Q0 7.5 -10 0 Z" fill="#fff4d6" stroke-width="2.6"/><circle r="3.4" fill="{INK}" stroke="none"/></g>'
            for d in (0, 34)
        )
        F.add("upper", F._mirror(sh_eyes))
        return
    if v == "three_quarter":
        crown_eyes = "".join(
            f'<g transform="translate({458 + i * 43:.1f} {614 - 8 * math.sin((i / 4.0) * math.pi):.1f})">'
            f'<path d="M-11 0 Q0 -9 11 0 Q0 9 -11 0 Z" fill="#fff4d6" stroke-width="2.8"/><circle r="3.6" fill="{INK}" stroke="none"/></g>'
            for i in range(5)
        )
        F.add("headwear", F._mirror(crown_eyes))
        sh_eyes = "".join(
            f'<g transform="translate({s} {1004 + d})"><path d="M-10.5 0 Q0 -8 10.5 0 Q0 8 -10.5 0 Z" fill="#fff4d6" stroke-width="2.8"/><circle r="3.5" fill="{INK}" stroke="none"/></g>'
            for s in (446, 628) for d in (0, 36)
        )
        F.add("upper", F._mirror(sh_eyes))
        return
    F.add("headwear", "".join(f'<g transform="translate({448 + i * 46} {612 - 8 * math.sin(i * .5)})"><path d="M-12 0 Q0 -10 12 0 Q0 10 -12 0 Z" fill="#fff4d6" stroke-width="3"/><circle r="4" fill="{INK}" stroke="none"/></g>' for i in range(5)))
    F.add("upper", "".join(f'<g transform="translate({s} {1010 + d})"><path d="M-12 0 Q0 -9 12 0 Q0 9 -12 0 Z" fill="#fff4d6" stroke-width="3"/><circle r="4" fill="{INK}" stroke="none"/></g>' for s in (440, 640) for d in (0, 40)))


# ---------------------------------------------------------------- one luminous aura (prabha) per goddess/asura, drawn behind the figure around head/shoulders (centre 540,745)
def aura(F, kind, c1="#ffc45c", c2="#ff9a2e", c3="#fff0bd"):
    cx, cy = 540, 745
    if getattr(F, "view", "front") == "side" and hasattr(F, "_head_metrics_side"):
        hm = F._head_metrics_side()
        cx_raw = (hm["occ_x"] + hm["fore_x"]) * 0.5
        cx = round(cx_raw if getattr(F, "facing", 1) >= 0 else (1080.0 - cx_raw), 1)
    gid = f"{F.uid}_prabha"
    g_out = f"{F.uid}_prabha_bloom"
    # detect dark/negative aura (for asura leaders) so strokes & blooms stay atmospheric rather than harsh orange/white
    _lum = sum(int(c1.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
    dark = _lum < 210
    st_edge = mix(c2, "#221638", .38) if dark else mix(c2, "#5a2410", .35)
    core_col = c3 if dark else mix(c3, "#fff7e2", .45)
    F.defs.append(
        f'<radialGradient id="{gid}" cx="50%" cy="50%" r="50%">'
        f'<stop offset="0" stop-color="{core_col}" stop-opacity=".98"/>'
        f'<stop offset=".58" stop-color="{c1}" stop-opacity=".92"/>'
        f'<stop offset=".88" stop-color="{c2}" stop-opacity=".82"/>'
        f'<stop offset="1" stop-color="{c2}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="{g_out}" cx="50%" cy="50%" r="50%">'
        f'<stop offset=".55" stop-color="{c1}" stop-opacity="{".32" if dark else ".42"}"/>'
        f'<stop offset=".84" stop-color="{c2}" stop-opacity=".18"/>'
        f'<stop offset="1" stop-color="{c2}" stop-opacity="0"/></radialGradient>'
    )
    def ring(r, fill, sw=0, st="none", op=1.0):
        return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{st}" stroke-width="{sw}" opacity="{op}"/>'
    g = ring(392, f"url(#{g_out})")
    if kind == "lotus":
        # Luminous golden-saffron prabha for Chandika/Durga: soft radiant bloom, layered 24-petal lotus mandala, pearl filigree ring
        p_out = "".join(f'<path d="M{cx - 18} {cy - 252} Q{cx} {cy - 344} {cx + 18} {cy - 252} Z" transform="rotate({i * 15} {cx} {cy})" fill="{c1}" stroke="{c2}" stroke-width="4" opacity=".92"/>' for i in range(24))
        p_in = "".join(f'<ellipse cx="{cx}" cy="{cy - 246}" rx="17" ry="38" transform="rotate({i * 20 + 10} {cx} {cy})" fill="{c3}" stroke="{c2}" stroke-width="3.5" opacity=".9"/>' for i in range(18))
        beads = "".join(f'<circle cx="{cx + 226 * math.cos(a):.0f}" cy="{cy + 226 * math.sin(a):.0f}" r="5.5" fill="#fff8dc" stroke="{c2}" stroke-width="2"/>' for a in [i * math.pi / 16 for i in range(32)])
        g += p_out + ring(288, f"url(#{gid})", 5, c2) + p_in + ring(246, f"url(#{gid})", 4, "#e89a28") + beads + ring(204, core_col, 0, "none", .82)
    elif kind == "flame":
        for row, (r, col, n, ln) in enumerate(((296, c2, 22, 114), (278, c1, 22, 86))):
            for i in range(n):
                a = (i + row * .5) * 2 * math.pi / n
                x0, y0 = cx + (r - 40) * math.cos(a), cy + (r - 40) * math.sin(a)
                x1, y1 = cx + (r + ln - 40) * math.cos(a + .11), cy + (r + ln - 40) * math.sin(a + .11)
                nx, ny = -math.sin(a) * 19, math.cos(a) * 19
                g += f'<path d="M{x0 - nx:.0f} {y0 - ny:.0f} Q{(x0 + x1) / 2 - nx * .2:.0f} {(y0 + y1) / 2 - ny * .2:.0f} {x1:.0f} {y1:.0f} Q{(x0 + x1) / 2 + nx * 1.25:.0f} {(y0 + y1) / 2 + ny * 1.25:.0f} {x0 + nx:.0f} {y0 + ny:.0f} Z" fill="{col}" stroke="{st_edge}" stroke-width="3.5"/>'
        g += ring(258, f"url(#{gid})", 5, st_edge) + ring(212, core_col, 3, c1, .88 if not dark else .75)
    elif kind == "rays":
        for i in range(32):
            a = i * 2 * math.pi / 32; L = 348 if i % 2 == 0 else 298; w = .052
            g += f'<path d="M{cx + 224 * math.cos(a - w):.0f} {cy + 224 * math.sin(a - w):.0f} L{cx + L * math.cos(a):.0f} {cy + L * math.sin(a):.0f} L{cx + 224 * math.cos(a + w):.0f} {cy + 224 * math.sin(a + w):.0f} Z" fill="{c1 if i % 2 == 0 else c2}" stroke="{st_edge}" stroke-width="2.5" opacity=".92"/>'
        g += ring(246, f"url(#{gid})", 6, c1) + ring(204, core_col, 3, "#fff7e2", .85)
    elif kind == "moon":
        g += ring(322, f"url(#{gid})", 6, "#8fa2c4") + ring(284, c1, 3, "#a8b8d8", .9) + f'<path d="M{cx + 120} {cy - 220} A240 240 0 1 0 {cx + 120} {cy + 220} A190 190 0 1 1 {cx + 120} {cy - 220} Z" fill="{c2}" opacity=".38"/>' + ring(208, core_col, 0, "none", .88)
        g += "".join(f'<path d="M{cx + 302 * math.cos(a):.0f} {cy + 302 * math.sin(a) - 9:.0f} l3 7 l8 1 l-6 5 l2 8 l-7 -4 l-7 4 l2 -8 l-6 -5 l8 -1 z" fill="#fff7e2" stroke="#8fa2c4" stroke-width="2"/>' for a in [i * math.pi / 8 for i in range(16)])
    elif kind == "cloud":
        g += "".join(f'<circle cx="{cx + 286 * math.cos(a):.0f}" cy="{cy + 286 * math.sin(a):.0f}" r="50" fill="{c1}" stroke="{c2}" stroke-width="5"/>' for a in [i * math.pi / 8 for i in range(16)])
        g += "".join(f'<circle cx="{cx + 248 * math.cos(a):.0f}" cy="{cy + 248 * math.sin(a):.0f}" r="38" fill="{c3}" stroke="{c2}" stroke-width="4" opacity=".92"/>' for a in [(i + .5) * math.pi / 8 for i in range(16)]) + ring(236, f"url(#{gid})", 5, c2) + ring(194, core_col, 0, "none", .78)
    elif kind == "lightning":
        bolt_core = "#dce4ff" if dark else "#fffbe0"
        rim_col = mix(c2, "#8088ff", .35) if dark else "#5a8ab8"
        for i in range(10):
            a = i * 2 * math.pi / 10; pts = []
            for k in range(5):
                r = 236 + k * 36 + (16 if k % 2 else -14); aa = a + (.055 if k % 2 else -.055); pts.append((cx + r * math.cos(aa), cy + r * math.sin(aa)))
            pstr = " ".join(f"{x:.0f},{y:.0f}" for x, y in pts)
            g += f'<polyline points="{pstr}" fill="none" stroke="{c2}" stroke-width="15" stroke-linejoin="round" stroke-linecap="round" opacity=".88"/><polyline points="{pstr}" fill="none" stroke="{bolt_core}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/>'
        g += ring(252, f"url(#{gid})", 6, rim_col) + ring(206, core_col, 3, rim_col, .75 if dark else .9)
    elif kind == "water":
        g += ring(322, f"url(#{gid})", 6, c2) + "".join(f'<circle cx="{cx + 292 * math.cos(a):.0f}" cy="{cy + 292 * math.sin(a):.0f}" r="30" fill="{c3}" stroke="{c2}" stroke-width="4.5"/>' for a in [i * math.pi / 12 for i in range(24)])
        g += ring(262, c1, 4, c2) + "".join(ring(r, "none", 4.5, c2).replace("/>", ' stroke-dasharray="26 16"/>') for r in (238, 214)) + ring(190, core_col)
    elif kind == "mandala":
        g += ring(320, f"url(#{gid})", 6, c2) + "".join(f'<ellipse cx="{cx}" cy="{cy - 266}" rx="28" ry="50" transform="rotate({i * 22.5} {cx} {cy})" fill="{c3}" stroke="{c2}" stroke-width="4.5"/>' for i in range(16))
        g += ring(236, f"url(#{gid})", 5, c2) + "".join(f'<circle cx="{cx + 216 * math.cos(a):.0f}" cy="{cy + 216 * math.sin(a):.0f}" r="6.5" fill="{c2}"/>' for a in [i * math.pi / 14 for i in range(28)]) + ring(194, core_col, 0, "none", .9)
    F.add("back", f'<g>{g}</g>')

AURAS = dict(chandika=("lotus",), durga=("lotus",), brahmani=("mandala", "#f6ecc8", "#c8a040", "#fff8e0"), maheshvari=("moon", "#c9d4ea", "#5a6fa0", "#f4f6fc"), kaumari=("flame", "#ffb84a", "#e8602a", "#ffe9b0"),
             vaishnavi=("rays", "#f0c860", "#4a76b0", "#cfe0f4"), varahi=("cloud", "#7fae98", "#3f6a58", "#d6ead8"), narasimhi=("flame", "#ffa030", "#c0381c", "#ffd890"), aindri=("lightning", "#cfe8fa", "#e8b030", "#f4faff"),
             parvati=("lotus", "#ffd068", "#e08c28", "#fff3cc"), lakshmi=("lotus", "#ffc85c", "#d87a24", "#fff4d0"), saraswati=("mandala", "#f6ecc8", "#c8a040", "#fffaf0"),
             chamunda=("flame", "#d84830", "#7e1824", "#ffd08a"))
AURAS["maheshwari"] = AURAS["maheshvari"]
AURAS["indrani"] = AURAS["aindri"]

# ---------------------------------------------------------------- the goddesses (edit one spec to change one goddess)
SPECS = dict(
    chandika=dict(skin=md.CHANDIKA_SK, sari="#c0392b", pallu="#c0392b", blouse="#e8a21e", persona="chandika", garland=("#d92b3a", "#fff3d6"), arms=ARMS8, pallu_side="L", pattern="buttas", accent="#f2c14e", border="wide", border_col="#d49b2a"),
    brahmani=dict(skin="#f0d8a8", sari="#efe3c8", pallu="#efe3c8", blouse="#d9a040", crown="#e8c05c", hair="#3a2a20", hairstyle="bunhigh", face="long", eyes="hooded", nose="aquiline", persona="brahmani", gem="#c0392b", garland=("#fff8e6", "#f2c14e"),
                  pallu_side="R", pattern="plain", border="wide", border_col="#d9a040", arms=ARMS4("akshamala", "kamandalu", "pustaka", None)),
    maheshvari=dict(skin="#e8e0ea", sari="#cfc8dc", pallu="#b8aed0", blouse="#8e72b0", hair="#1c1418", hairstyle="bunhigh", face="narrow", eyes="hooded", persona="maheshvari", gem="#5ab0c0", pallu_side="front", pattern="stripes", accent="#7a5ca0",
                    border="motif", border_col="#5a4580", arms=ARMS4("trishula_d", "damaru", "nagapasha", None), extras=(crescent_and_naga,)),
    kaumari=dict(skin="#e8b070", sari="#a8322a", pallu="#b8442a", blouse="#d4562a", hair="#2b1c18", hairstyle="braid", face="heart", eyes="round", nose="button", persona="kaumari", gem="#2f8f6a", garland=("#e8502a", "#ffd060"), pallu_side="L", pattern="checks", accent="#6a1410",
                 border="double", pleat="nauvari", arms=ARMS4("vel", "kukkuta", "dhanush_bare", "bana"), extras=(peacock_crest,)),
    vaishnavi=dict(skin="#7f9cc0", sari="#e0b030", pallu="#e0b030", blouse="#3a5f8f", hair="#1c1c2c", hairstyle="bunlow", face="square", eyes="almond", nose="classic", persona="vaishnavi", gem="#c0392b", garland=("#f2c14e", "#2f8f6a"), pallu_side="R", pattern="dots", accent="#a8802a",
                   border="wide", border_col="#3a5f8f", arms=ARMS4("gada", "shankha_d", "chakra_d", "padma_d")),
    varahi=dict(skin="#5a6478", sari="#2a4a3a", pallu="#3f6a50", blouse="#a8802a", hair="#1c1418", mask="boar", gem="#c0392b", pallu_side="front", pattern="stripes", accent="#4f8a62", border="motif", border_col="#8e1f1b",
                arms=ARMS4("hala", "musala", "nagapasha", None)),
    narasimhi=dict(skin="#d99a4a", sari="#c8742a", pallu="#a8501c", blouse="#e8c05c", mask="lion", gem="#2f8f6a", pallu_side="L", pattern="buttas", accent="#6a2a10", border="double", border_col="#6a2a10", arms=ARMS4("gada", "chakra_d", None, None)),
    aindri=dict(skin="#e8c070", sari="#c4407a", pallu="#c4407a", blouse="#e8a21e", hair="#2b2220", hairstyle="wavy", face="moon", eyes="round", nose="broad", persona="aindri", gem="#4a76b0", garland=("#fff3d6", "#d94a88"), pallu_side="double", pattern="buttas", accent="#f0d070",
                border="wide", border_col="#2f8f6a", arms=ARMS4("vajra", "ankusha", "kalasha", "padma_bud"), extras=(thousand_eyes,)),
    parvati=dict(skin="#f0c492", sari="#227a56", pallu="#227a56", blouse="#b82c2c", crown="#e8c05c", crown_style="karanda_makuta", hair="#221916", hairstyle="bunlow", face="oval", eyes="almond", nose="classic", persona="parvati", gem="#c0392b", garland=("#fff3d6", "#e8a21e"),
                 pallu_side="L", pattern="buttas", accent="#e8b838", border="wide", border_col="#b82c2c",
                 arms=[("padma_d", 26, 98, 0, "fist", dict(hold_angle=-12)), (None, 24, 34, 0, "open", {})]),
    lakshmi=dict(skin="#f4cca0", sari="#c4283e", pallu="#c4283e", blouse="#e8a21e", crown="#f2c14e", crown_style="karanda_makuta", hair="#221916", hairstyle="long", face="oval", eyes="almond", nose="classic", persona="lakshmi", gem="#2f8f6a", garland=("#d92b3a", "#fff3d6"),
                 pallu_side="L", pattern="buttas", accent="#f2c14e", border="wide", border_col="#d49b2a",
                 arms=ARMS4("kalasha", None, "padma_d", "padma_d")),
    saraswati=dict(skin="#f6e0c4", sari="#f4efe4", pallu="#f4efe4", blouse="#e8c468", crown="#f0cc64", crown_style="karanda_makuta", hair="#221916", hairstyle="long", face="oval", eyes="almond", nose="classic", persona="saraswati", gem="#4a76b0", garland=("#fffaf0", "#f2c14e"),
                   pallu_side="L", pattern="plain", accent="#d49b2a", border="double", border_col="#d49b2a",
                   arms=ARMS4("veena", "pustaka", "akshamala", "padma_d")),
    chamunda=dict(skin="#4e4664", sari="#7a1824", pallu="#982230", blouse="#3c2848", crown="#d9a43c", crown_style="kirita_makuta", hair="#1c1418", hairstyle="wavy", face="narrow", eyes="almond", nose="strong", persona="chamunda", gem="#c0392b", garland=("#c82832", "#f2c14e"),
                  pallu_side="L", pattern="buttas", accent="#d9a43c", border="motif", border_col="#c9932c",
                  arms=ARMS4("trishula_d", "khadga", "nagapasha", "damaru")),
)
SPECS["durga"] = SPECS["chandika"]
SPECS["maheshwari"] = SPECS["maheshvari"]
SPECS["indrani"] = SPECS["aindri"]
NAMES = dict(chandika="Chandika (Durga)", durga="Durga", brahmani="Brahmani", maheshvari="Maheshvari", maheshwari="Maheshwari", kaumari="Kaumari", vaishnavi="Vaishnavi", varahi="Varahi", narasimhi="Narasimhi", aindri="Aindri (Indrani)", indrani="Indrani (Aindri)",
             chamunda="Chamunda", parvati="Parvati", lakshmi="Lakshmi", saraswati="Saraswati")

def shakti(name, uid=None, em="calm", arms=None, view="front", facing=None, front_pose=None, front_pose_phase=0.5, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, halo=True, aura=None, **o):
    if arms is not None:
        o = dict(o, arms=arms)
    _def_uids = {"indrani": "indr", "varahi": "varh"}
    return devi_base(uid or _def_uids.get(name, name[:3]), dict(SPECS[name], aura=AURAS[name]), em=em, view=view, facing=facing,
                     front_pose=front_pose, front_pose_phase=front_pose_phase,
                     combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
                     pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, halo=halo, aura=aura, **o)

def parvati(uid="pv", em="serene", arms=None, view="front", facing=None, front_pose=None, front_pose_phase=0.5, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, halo=True, aura=None, **o):
    """Parvati (Uma / Gauri): emerald-green sari with crimson-gold zari border, karanda mukuta, lotus & abhaya blessing."""
    spec = dict(SPECS["parvati"], aura=AURAS["parvati"])
    if arms is not None:
        o = dict(o, arms=arms)
    return devi_base(uid, spec, em=em, view=view, facing=facing,
                     front_pose=front_pose, front_pose_phase=front_pose_phase,
                     combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
                     pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, halo=halo, aura=aura, **o)

def lakshmi(uid="lk", em="serene", arms=None, view="front", facing=1, front_pose=None, front_pose_phase=0.5, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, halo=True, aura=None, **o):
    """Lakshmi (Mahalakshmi / Shri): crimson-gold silk sari, karanda mukuta, four arms with twin lotuses, kalasha, and varada blessing."""
    spec = dict(SPECS["lakshmi"], aura=AURAS["lakshmi"])
    if arms is not None:
        o = dict(o, arms=arms)
    return devi_base(uid, spec, em=em, view=view, facing=facing,
                     front_pose=front_pose, front_pose_phase=front_pose_phase,
                     combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
                     pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, halo=halo, aura=aura, **o)

def saraswati(uid="sw", em="serene", arms=None, view="front", facing=1, front_pose=None, front_pose_phase=0.5, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, halo=True, aura=None, **o):
    """Saraswati: luminous ivory-gold sari, karanda mukuta, four arms with veena, pustaka, akshamala, and lotus."""
    spec = dict(SPECS["saraswati"], aura=AURAS["saraswati"])
    if arms is not None:
        o = dict(o, arms=arms)
    return devi_base(uid, spec, em=em, view=view, facing=facing,
                     front_pose=front_pose, front_pose_phase=front_pose_phase,
                     combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
                     pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, halo=halo, aura=aura, **o)

def durga(uid="dg", em="calm", arms=None, view="front", facing=1, front_pose=None, front_pose_phase=0.5, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, halo=True, aura=None, **o):
    """Durga (Chandika): eight- or ten-armed crimson-and-gold warrior goddess with sacred weapons, lotus prabha, and all-weapon multi-arm combat."""
    o = dict(o)
    stance = o.pop("stance", "stand")
    dashabhuja = o.pop("dashabhuja", False)
    if (dashabhuja or arms == 10) and not isinstance(arms, (list, tuple)):
        arms = ARMS10
    elif stance == "battle" and arms is None and not front_pose and not combat_combo:
        arms = ARMS8_BATTLE; o.setdefault("tilt", 5); o.setdefault("head_tilt", 3)
    elif stance != "stand":
        o["stance"] = stance
    spec = dict(SPECS["chandika"], aura=AURAS["chandika"])
    if arms is not None:
        o["arms"] = arms
    return devi_base(uid, spec, em=em, view=view, facing=facing,
                     front_pose=front_pose, front_pose_phase=front_pose_phase,
                     combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
                     pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, halo=halo, aura=aura, **o)

def chandika(uid="ch", em="calm", arms=None, view="front", facing=1, front_pose=None, front_pose_phase=0.5, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, halo=True, aura=None, **o):
    """Chandika (Durga): eight- or ten-armed crimson-and-gold warrior goddess with full multi-arm combat parity."""
    return durga(uid=uid, em=em, arms=arms, view=view, facing=facing,
                 front_pose=front_pose, front_pose_phase=front_pose_phase,
                 combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
                 pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, halo=halo, aura=aura, **o)

def brahmani(uid="br", em="serene", arms=None, view="front", facing=1, front_pose=None, front_pose_phase=0.5, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, halo=True, aura=None, **o):
    """Brahmani Matrika: saffron-ivory silk sari, golden kirita, four arms with akshamala, kamandalu, and pustaka."""
    return shakti("brahmani", uid=uid, em=em, arms=arms, view=view, facing=facing,
                  front_pose=front_pose, front_pose_phase=front_pose_phase,
                  combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
                  pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, halo=halo, aura=aura, **o)

def maheshvari(uid="mh", em="calm", arms=None, view="front", facing=1, front_pose=None, front_pose_phase=0.5, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, halo=True, aura=None, **o):
    """Maheshvari (Maheshwari) Matrika: moonlit lilac-silver sari, crescent moon & naga, trishula, damaru, nagapasha."""
    return shakti("maheshvari", uid=uid, em=em, arms=arms, view=view, facing=facing,
                  front_pose=front_pose, front_pose_phase=front_pose_phase,
                  combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
                  pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, halo=halo, aura=aura, **o)

def maheshwari(uid="mh", em="calm", arms=None, view="front", facing=1, front_pose=None, front_pose_phase=0.5, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, halo=True, aura=None, **o):
    """Maheshwari Matrika (canonical spelling alias for Maheshvari)."""
    return maheshvari(uid=uid, em=em, arms=arms, view=view, facing=facing,
                      front_pose=front_pose, front_pose_phase=front_pose_phase,
                      combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
                      pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, halo=halo, aura=aura, **o)

def kaumari(uid="km", em="calm", arms=None, view="front", facing=1, front_pose=None, front_pose_phase=0.5, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, halo=True, aura=None, **o):
    """Kaumari Matrika: vermilion nauvari sari, peacock feather crest, vel spear, kukkuta standard, bow & arrow."""
    return shakti("kaumari", uid=uid, em=em, arms=arms, view=view, facing=facing,
                  front_pose=front_pose, front_pose_phase=front_pose_phase,
                  combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
                  pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, halo=halo, aura=aura, **o)

def vaishnavi(uid="vs", em="serene", arms=None, view="front", facing=1, front_pose=None, front_pose_phase=0.5, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, halo=True, aura=None, **o):
    """Vaishnavi Matrika: golden-yellow pitambara sari, deep-blue blouse, gada, shankha, chakra, and lotus."""
    return shakti("vaishnavi", uid=uid, em=em, arms=arms, view=view, facing=facing,
                  front_pose=front_pose, front_pose_phase=front_pose_phase,
                  combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
                  pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, halo=halo, aura=aura, **o)

def varahi(uid="varh", em="fierce", arms=None, view="front", facing=1, front_pose=None, front_pose_phase=0.5, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, halo=True, aura=None, **o):
    """Varahi Matrika: boar-headed Shakti in forest-green striped sari, golden choli, karanda diadem, hala, musala, and nagapasha."""
    return shakti("varahi", uid=uid, em=em, arms=arms, view=view, facing=facing,
                  front_pose=front_pose, front_pose_phase=front_pose_phase,
                  combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
                  pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, halo=halo, aura=aura, **o)

def narasimhi(uid="nr", em="fierce", arms=None, view="front", facing=1, front_pose=None, front_pose_phase=0.5, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, halo=True, aura=None, **o):
    """Narasimhi Matrika: lion-headed Shakti in saffron-amber sari, golden mane, karanda diadem, gada, and chakra."""
    return shakti("narasimhi", uid=uid, em=em, arms=arms, view=view, facing=facing,
                  front_pose=front_pose, front_pose_phase=front_pose_phase,
                  combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
                  pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, halo=halo, aura=aura, **o)

def aindri(uid="ai", em="calm", arms=None, view="front", facing=1, front_pose=None, front_pose_phase=0.5, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, halo=True, aura=None, **o):
    """Aindri (Indrani) Matrika: magenta-gold silk sari, thousand-eyes crown motif, vajra, ankusha, kalasha, lotus bud."""
    return shakti("aindri", uid=uid, em=em, arms=arms, view=view, facing=facing,
                  front_pose=front_pose, front_pose_phase=front_pose_phase,
                  combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
                  pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, halo=halo, aura=aura, **o)

def indrani(uid="indr", em="calm", arms=None, view="front", facing=1, front_pose=None, front_pose_phase=0.5, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, halo=True, aura=None, **o):
    """Indrani Matrika (canonical alias for Aindri)."""
    return aindri(uid=uid, em=em, arms=arms, view=view, facing=facing,
                  front_pose=front_pose, front_pose_phase=front_pose_phase,
                  combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
                  pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, halo=halo, aura=aura, **o)

def chamunda(uid="cm", em="fierce", arms=None, view="front", facing=1, front_pose=None, front_pose_phase=0.5, combat_combo=None, combat_phase=0.5, arm_swings=None, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, halo=True, aura=None, **o):
    """Chamunda Matrika: fierce dark-slate Shakti in deep crimson-gold sari, kirita mukuta, trishula, khadga, nagapasha, and damaru."""
    return shakti("chamunda", uid=uid, em=em, arms=arms, view=view, facing=facing,
                  front_pose=front_pose, front_pose_phase=front_pose_phase,
                  combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
                  pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, halo=halo, aura=aura, **o)

def sheet(out, names=("brahmani", "maheshvari", "kaumari", "vaishnavi", "varahi", "narasimhi", "aindri", "chandika"), name="shakti_elements.svg", per=4):
    figs = []
    for i, n in enumerate(names):
        f = shakti(n); sc = .22; col, row = i % per, i // per
        f.place(150 + col * 270, 105 + row * 400, sc); figs.append(f)
    h = 400 * ((len(names) + per - 1) // per) + 100
    lab = [(150 + (i % per) * 270, 105 + (i // per) * 400 + 285, 22, NAMES[n]) for i, n in enumerate(names)]
    open(os.path.join(out, name), "w").write(scene(figs, bg=f'<rect width="1100" height="{h}" fill="#ead9b8"/>', w=1100, h=h, labels=lab))
if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True); sheet(sys.argv[1])

def render(svg_path, png_path, width=1600):
    """Render an SVG file to PNG via cairosvg (no headless browser required)."""
    import cairosvg
    cairosvg.svg2png(url=svg_path, write_to=png_path, output_width=width)
    return png_path
