"""propslib.py (v3.0) - everyday & Indian mythological/devotional props with grip anchors.
Origin (0,0) = where the hand holds it, up = -y.
Register: crayon_human.PROPS.update(propslib.PROPS)  ->  Arm("R", 40, 120, hold="kamandalu", hold_angle=0)
"""
import math

OUT = "#1f1840"


def _mixc(h, f):
    c = h.lstrip("#")
    r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    if f <= 1:
        return "#%02x%02x%02x" % (int(r * f), int(g * f), int(b * f))
    k = f - 1
    return "#%02x%02x%02x" % (int(r + (255 - r) * k), int(g + (255 - g) * k), int(b + (255 - b) * k))


def _glint(x, y, sz=6.5, col="#fffaf0", op=0.88):
    """crisp 4-point storybook specular glint"""
    s2 = sz * 0.24
    return (f'<path d="M{x:.1f} {y - sz:.1f} Q{x:.1f} {y - s2:.1f} {x + sz:.1f} {y:.1f} '
            f'Q{x:.1f} {y + s2:.1f} {x:.1f} {y + sz:.1f} Q{x:.1f} {y + s2:.1f} {x - sz:.1f} {y:.1f} '
            f'Q{x:.1f} {y - s2:.1f} {x:.1f} {y - sz:.1f} Z" fill="{col}" stroke="none" opacity="{op:.2f}"/>')


# =========================================================================== EVERYDAY PROPS

def plate(f):  # steel thali with brushed metal shine, grip contact shadow, charred roti, spiced dal & steam curl
    return (
        # Underside metal base & natural hand-grip contact shadow at (0,0)
        '<ellipse cx="0" cy="-14" rx="88" ry="20" fill="#8f98a3" stroke-width="8"/>'
        '<ellipse cx="0" cy="-6" rx="34" ry="11" fill="#221638" opacity=".26" stroke="none"/>'
        '<ellipse cx="0" cy="-22" rx="98" ry="22" fill="#d6dce3" stroke-width="8"/>'
        '<ellipse cx="0" cy="-24" rx="78" ry="13" fill="#eef2f6" stroke="none"/>'
        # Brushed steel rim specular highlight & subtle inner rim shadow
        '<path d="M-86 -20 Q-34 -8 48 -14" fill="none" stroke="#ffffff" stroke-width="5" opacity=".82"/>'
        '<path d="M52 -14 Q82 -18 90 -24" fill="none" stroke="#a6b0bc" stroke-width="4" opacity=".65"/>'
        # Soft food cast shadow onto plate
        '<ellipse cx="4" cy="-25" rx="68" ry="8" fill="#6b5e4c" opacity=".22" stroke="none"/>'
        # Warm folded roti on left with toasted blister spots
        '<path d="M-74 -26 Q-58 -58 -22 -46 Q-36 -24 -74 -26 Z" fill="#f3d28f" stroke-width="6"/>'
        '<path d="M-60 -36 Q-46 -44 -34 -36" fill="none" stroke="#c88d42" stroke-width="3.5"/>'
        '<circle cx="-54" cy="-42" r="3" fill="#b36c28" stroke="none" opacity=".75"/>'
        '<circle cx="-40" cy="-34" r="2.4" fill="#b36c28" stroke="none" opacity=".7"/>'
        # Spiced dal/rice mound with warm ghee highlight & tadka specks
        '<path d="M-46 -26 Q-22 -72 16 -66 Q58 -68 74 -26 Z" fill="#e89a34" stroke-width="7"/>'
        '<path d="M18 -64 Q54 -62 70 -28 L24 -28 Z" fill="#c7761c" opacity=".34" stroke="none"/>'
        '<path d="M-32 -34 Q-10 -58 22 -56" fill="none" stroke="#ffe099" stroke-width="5" opacity=".78"/>'
        # Sabzi / curry garnish, toasted cumin specks & fresh coriander leaves
        '<circle cx="-12" cy="-48" r="8" fill="#d94e2a" stroke-width="4"/>'
        '<circle cx="-14" cy="-50" r="2.4" fill="#ffad8f" stroke="none"/>'
        '<circle cx="18" cy="-52" r="8.5" fill="#6aa83a" stroke-width="4"/>'
        '<circle cx="16" cy="-54" r="2.4" fill="#c8f29b" stroke="none"/>'
        '<circle cx="42" cy="-38" r="7.5" fill="#d94e2a" stroke-width="4"/>'
        '<circle cx="4" cy="-38" r="5" fill="#fff2c2" stroke-width="3"/>'
        '<circle cx="30" cy="-46" r="2.2" fill="#5a2e12" stroke="none"/>'
        '<circle cx="-24" cy="-36" r="2.2" fill="#5a2e12" stroke="none"/>'
        '<path d="M-4 -56 q8 -6 14 2 M26 -48 q8 -5 12 3" fill="none" stroke="#3c7a28" stroke-width="4"/>'
        # Delicate warm aroma wisp & rim glint
        '<path d="M-12 -74 q8 -12 0 -24 M16 -72 q-6 -10 2 -20" fill="none" stroke="#ffffff" stroke-width="3.2" opacity=".52"/>'
        + _glint(-72, -18, 5.5)
    )


def glass(f):  # tapered clear tumbler with meniscus, water caustics, condensation, grip shadow & specular glint
    return (
        '<path d="M-36 -104 L36 -104 L26 24 L-26 24 Z" fill="#dff4f9" fill-opacity=".84" stroke-width="8"/>'
        # Water body + cool depth gradient + internal caustic arc
        '<path d="M-31 -54 L31 -54 L25 18 L-25 18 Z" fill="#7c96a8" stroke="none"/>'
        '<path d="M8 -54 L31 -54 L25 18 L6 18 Z" fill="#4d6e8a" opacity=".48" stroke="none"/>'
        '<path d="M-18 -38 Q-2 -24 16 -34" fill="none" stroke="#d8f6ff" stroke-width="4" opacity=".58"/>'
        # Tiny sparkling water bubbles / condensation specks
        '<circle cx="-12" cy="-28" r="2.6" fill="#faf2dc" opacity=".72" stroke="none"/>'
        '<circle cx="10" cy="-16" r="2.0" fill="#faf2dc" opacity=".68" stroke="none"/>'
        '<circle cx="-6" cy="-8" r="1.8" fill="#faf2dc" opacity=".60" stroke="none"/>'
        # Natural grip contact shadow band around (0,0)
        '<rect x="-28" y="-12" width="56" height="26" rx="10" fill="#1e3a52" opacity=".20" stroke="none"/>'
        # Water surface meniscus ellipse + crisp foam highlight
        '<ellipse cx="0" cy="-54" rx="31" ry="7" fill="#b4e6fb" stroke="#4d6e8a" stroke-width="4"/>'
        '<path d="M-22 -55 Q0 -50 20 -55" fill="none" stroke="#faf2dc" stroke-width="2.5" opacity=".78"/>'
        # Thick refracted glass base
        '<path d="M-24 14 Q0 22 24 14 L26 24 Q0 30 -26 24 Z" fill="#c4e2ec" stroke-width="5"/>'
        '<path d="M-16 20 Q0 24 14 20" fill="none" stroke="#faf2dc" stroke-width="3" opacity=".72"/>'
        # Vertical specular highlight, secondary rim gleam & star glint
        '<path d="M-24 -94 L-18 8" stroke="#faf2dc" stroke-width="7.5" opacity=".84" fill="none"/>'
        '<path d="M22 -90 L18 -14" stroke="#faf2dc" stroke-width="3.5" opacity=".48" fill="none"/>'
        '<ellipse cx="0" cy="-104" rx="36" ry="8.5" fill="#eefbff" stroke-width="6"/>'
        '<path d="M-26 -104 Q0 -98 22 -103" fill="none" stroke="#faf2dc" stroke-width="2.6" opacity=".82"/>'
        + _glint(-23, -92, 6.0)
    )


def book(f):  # textured hardcover book with 3D page block, brass corners, ribbed spine, grip shadow & bookmark
    return (
        # Ribbon bookmark peeking below bottom edge
        '<path d="M8 22 L8 50 L18 42 L28 50 L28 22 Z" fill="#e04338" stroke-width="5"/>'
        '<path d="M14 24 V42" fill="none" stroke="#ff9a92" stroke-width="2.5" opacity=".7"/>'
        # 3D cream page block on right & bottom edge with fine page striations
        '<path d="M52 -92 L68 -86 L68 28 L52 24 Z" fill="#f7eed6" stroke-width="6"/>'
        '<path d="M52 -88 L68 -82 L68 -72 L52 -78 Z" fill="#d9cbb0" opacity=".55" stroke="none"/>'
        '<path d="M57 -80 V20 M62 -78 V22 M66 -76 V22" fill="none" stroke="#c8b896" stroke-width="2.5"/>'
        # Main hardcover body with subtle linen cover texture & lower shading
        '<rect x="-62" y="-96" width="116" height="122" rx="8" fill="#3a6ab0" stroke-width="8"/>'
        '<path d="M-42 6 H50 V20 Q50 24 44 24 H-42 Z" fill="#25477c" opacity=".32" stroke="none"/>'
        # Subtle leather/linen grain dashes on cover
        '<path d="M-34 -30 H-20 M28 -26 H42 M-32 -4 H-18 M26 10 H42" stroke="#28508a" stroke-width="2.6" opacity=".45" fill="none"/>'
        # Darker spine with embossed gold ribs & spine edge highlight
        '<path d="M-62 -96 L-44 -96 L-44 26 L-62 26 Z" fill="#25477c" stroke-width="6"/>'
        '<path d="M-56 -90 V20" stroke="#4f7cc2" stroke-width="3" opacity=".45" fill="none"/>'
        '<path d="M-60 -74 H-46 M-60 -46 H-46 M-60 4 H-46" stroke="#e0b44a" stroke-width="4.8" fill="none"/>'
        # Brass corner protectors on right cover corners
        '<path d="M36 -94 H52 V-78 Z M36 24 H52 V8 Z" fill="#e0b44a" stroke-width="3.5"/>'
        # Cover highlight sheen
        '<path d="M-36 -88 H40" stroke="#7baae8" stroke-width="5" opacity=".68" fill="none"/>'
        # Framed title plate with drop shadow
        '<rect x="-30" y="-73" width="72" height="36" rx="5" fill="#1e365c" opacity=".26" stroke="none"/>'
        '<rect x="-32" y="-76" width="72" height="36" rx="5" fill="#f5e9cc" stroke-width="5"/>'
        '<path d="M-22 -62 H28 M-22 -52 H16" stroke="#8a5a30" stroke-width="5" fill="none"/>'
        # Decorative cover diamond motif with gold highlight
        '<path d="M4 -20 L16 -8 L4 4 L-8 -8 Z" fill="#e0b44a" stroke-width="4"/>'
        '<path d="M4 -15 L10 -9 L4 -3" fill="none" stroke="#fff0b3" stroke-width="2.5" opacity=".8"/>'
        # Natural grip contact shadow around (0,0)
        '<ellipse cx="4" cy="4" rx="28" ry="18" fill="#1a2640" opacity=".24" stroke="none"/>'
        + _glint(46, -88, 5.2)
    )


def phone(f):  # modern smartphone with metallic chamfer bezel, crisp UI cards, grip shadow & curved glass glint
    return (
        '<rect x="-32" y="-96" width="64" height="122" rx="14" fill="#262b36" stroke-width="8"/>'
        # Chamfered metallic bezel highlight along left/top rim
        '<path d="M-28 -84 V12 M-22 -92 H18" stroke="#626b80" stroke-width="3" opacity=".75" fill="none"/>'
        # Side power/volume nubs
        '<path d="M34 -68 V-50 M34 -40 V-28" stroke="#1f1840" stroke-width="5"/>'
        # Screen with layered sky/app gradient feel
        '<rect x="-25" y="-86" width="50" height="98" rx="7" fill="#70bde3" stroke="none"/>'
        '<rect x="-25" y="-44" width="50" height="56" rx="4" fill="#8fd2f0" opacity=".55" stroke="none"/>'
        # Subtle status bar & UI chat cards with mini avatar dots
        '<circle cx="-17" cy="-80" r="2.2" fill="#ffffff" opacity=".85" stroke="none"/>'
        '<rect x="6" y="-82" width="14" height="4" rx="2" fill="#ffffff" opacity=".75" stroke="none"/>'
        '<rect x="-19" y="-70" width="30" height="11" rx="4.5" fill="#ffffff" opacity=".88" stroke="none"/>'
        '<circle cx="-14" cy="-64.5" r="2.8" fill="#e87a5a" stroke="none"/>'
        '<rect x="-11" y="-54" width="30" height="11" rx="4.5" fill="#dff6d8" opacity=".92" stroke="none"/>'
        '<circle cx="13" cy="-48.5" r="2.8" fill="#469a62" stroke="none"/>'
        '<rect x="-19" y="-38" width="26" height="11" rx="4.5" fill="#ffffff" opacity=".88" stroke="none"/>'
        # Natural grip contact shadow across lower body around (0,0)
        '<rect x="-28" y="-12" width="56" height="28" rx="8" fill="#161a24" opacity=".26" stroke="none"/>'
        # Diagonal glass glare + crisp star glint
        '<path d="M-20 -78 L16 -30 M-10 -80 L18 -44" stroke="#ffffff" stroke-width="5" opacity=".50" fill="none"/>'
        # Top speaker notch & bottom home pill
        '<rect x="-10" y="-89" width="20" height="5" rx="2.5" fill="#181b22" stroke="none"/>'
        '<rect x="-10" y="16" width="20" height="3.5" rx="2" fill="#8a92a4" stroke="none"/>'
        + _glint(-16, -76, 5.5)
    )


def umbrella(f, col="#d1446a"):  # fuller paneled umbrella canopy with wooden J-handle grain, grip shadow & brass finial
    dk = _mixc(col, .65)
    lt = _mixc(col, 1.36)
    return (
        # Wooden J-hook handle extending cleanly below grip (0,0) with wood highlight & grip shadow
        '<path d="M0 0 V30 Q0 54 -26 54 Q-44 54 -44 36" fill="none" stroke-width="14"/>'
        '<path d="M0 0 V30 Q0 54 -26 54 Q-44 54 -44 36" fill="none" stroke="#8b5528" stroke-width="7"/>'
        '<path d="M-2 10 V30 Q-2 48 -24 49" fill="none" stroke="#c88d52" stroke-width="2.8" opacity=".68"/>'
        '<ellipse cx="0" cy="4" rx="12" ry="14" fill="#221638" opacity=".24" stroke="none"/>'
        '<rect x="-7" y="-8" width="14" height="10" rx="3" fill="#e0b44a" stroke-width="4"/>'
        '<path d="M-4 -4 H4" stroke="#fff0b3" stroke-width="2.4" opacity=".85" fill="none"/>'
        # Metallic shaft with specular edge
        '<path d="M0 -8 V-200" stroke-width="11"/>'
        '<path d="M0 -8 V-200" stroke="#7d8694" stroke-width="4.5" fill="none"/>'
        '<path d="M-2 -14 V-180" stroke="#dce4ee" stroke-width="2" opacity=".75" fill="none"/>'
        # Darker canopy interior peek + underside rib spokes
        f'<path d="M-188 -184 Q-132 -204 -94 -184 Q-46 -204 0 -184 Q46 -204 94 -184 Q132 -204 188 -184 '
        f'Q132 -164 94 -176 Q46 -160 0 -174 Q-46 -160 -94 -176 Q-132 -164 -188 -184 Z" fill="{dk}" stroke-width="5"/>'
        '<path d="M0 -178 L-94 -184 M0 -178 L94 -184" stroke="#3c3f4a" stroke-width="3" opacity=".55" fill="none"/>'
        # Main fuller canopy silhouette
        f'<path d="M-192 -184 Q-154 -318 0 -336 Q154 -318 192 -184 '
        f'Q142 -204 96 -184 Q48 -204 0 -184 Q-48 -204 -96 -184 Q-142 -204 -192 -184 Z" fill="{col}" stroke-width="8"/>'
        # Shaded right panels & lit left panels + crisp fabric sheen
        f'<path d="M0 -336 Q154 -318 192 -184 Q142 -204 96 -184 Q48 -204 0 -184 Z" fill="{dk}" opacity=".30" stroke="none"/>'
        f'<path d="M-164 -210 Q-112 -296 -18 -322" fill="none" stroke="{lt}" stroke-width="9.5" opacity=".62"/>'
        f'<path d="M-140 -224 Q-96 -288 -26 -314" fill="none" stroke="#ffffff" stroke-width="3.2" opacity=".32"/>'
        f'<path d="M-84 -204 Q-52 -276 -8 -314" fill="none" stroke="{lt}" stroke-width="5" opacity=".38"/>'
        # Crisp curved rib seams + scalloped brass rib tips
        f'<path d="M0 -334 L0 -186 M0 -334 Q-68 -282 -96 -186 M0 -334 Q68 -282 96 -186" stroke="{dk}" stroke-width="6" fill="none"/>'
        '<circle cx="-96" cy="-184" r="4" fill="#e0b44a" stroke-width="2.5"/>'
        '<circle cx="96" cy="-184" r="4" fill="#e0b44a" stroke-width="2.5"/>'
        # Brass ferrule & finial tip with glint
        '<path d="M0 -336 V-356" stroke-width="9"/>'
        '<circle cx="0" cy="-356" r="7.5" fill="#e0b44a" stroke-width="4"/>'
        + _glint(-2, -358, 5.5)
    )


def bat(f):  # authentic willow cricket bat with textured chevron grip, contact shadow, wood grain & metallic sticker
    return (
        # Rubber grip handle centered around (0,0) with grip shadow
        '<rect x="-12" y="-44" width="24" height="84" rx="8" fill="#4e342e" stroke-width="7"/>'
        '<path d="M-10 -30 L0 -22 L10 -30 M-10 -12 L0 -4 L10 -12 M-10 6 L0 14 L10 6 M-10 24 L0 32 L10 24" fill="none" stroke="#d49658" stroke-width="4"/>'
        '<rect x="-13" y="-12" width="26" height="24" rx="6" fill="#1a1210" opacity=".26" stroke="none"/>'
        # Main willow blade
        '<path d="M-14 -44 L-38 -82 L-38 -254 Q0 -272 38 -254 L38 -82 L14 -44 Z" fill="#ebd098" stroke-width="8"/>'
        # 3D right-bevel shading & left-bevel warm highlight along central ridge
        '<path d="M0 -262 Q20 -260 36 -252 L36 -84 L12 -46 L0 -46 Z" fill="#cfa664" opacity=".56" stroke="none"/>'
        '<path d="M-28 -244 V-92" fill="none" stroke="#fff6de" stroke-width="6.5" opacity=".72"/>'
        # Spliced V-neck & central spine ridge
        '<path d="M-14 -48 L0 -96 L14 -48" fill="#b88446" opacity=".48" stroke-width="4"/>'
        '<path d="M0 -258 V-88" stroke="#9e7036" stroke-width="5" fill="none" opacity=".78"/>'
        # Fine willow wood grain striations
        '<path d="M-22 -242 V-104 M-10 -248 V-112 M12 -246 V-108 M24 -236 V-102" stroke="#b58a4a" stroke-width="2.6" fill="none" opacity=".55"/>'
        # Maker sticker band with glossy highlight stripe
        '<path d="M-34 -168 Q0 -158 34 -168 L34 -146 Q0 -136 -34 -146 Z" fill="#d94e2a" opacity=".88" stroke-width="4"/>'
        '<path d="M-28 -160 Q0 -152 26 -160" fill="none" stroke="#ffd28a" stroke-width="3.5" opacity=".82"/>'
        # Dark rubber toe guard
        '<path d="M-36 -252 Q0 -270 36 -252 L36 -242 Q0 -258 -36 -242 Z" fill="#3a3d46" stroke-width="4"/>'
        + _glint(-26, -242, 5.5)
    )


def ladle(f):  # stainless steel ladle with wood-grain riveted grip, contact shadow, brushed bowl, hot dal & steam curl
    return (
        # Riveted wooden lower handle around grip (0,0)
        '<rect x="-11" y="-26" width="22" height="72" rx="9" fill="#8b5528" stroke-width="7"/>'
        '<path d="M-5 -20 V38" fill="none" stroke="#c88d52" stroke-width="3" opacity=".62"/>'
        '<rect x="-12" y="-10" width="24" height="22" rx="6" fill="#221638" opacity=".24" stroke="none"/>'
        '<circle cx="0" cy="-14" r="3.8" fill="#e0b44a" stroke="none"/>'
        '<circle cx="0" cy="30" r="4.5" fill="#1f1840" stroke="none"/>'
        # Steel neck shaft with crisp specular streak
        '<path d="M0 -26 V-148" stroke-width="13"/>'
        '<path d="M0 -26 V-148" stroke="#c8d0d8" stroke-width="6.5" fill="none"/>'
        '<path d="M-2 -34 V-142" stroke="#ffffff" stroke-width="2.8" opacity=".82" fill="none"/>'
        # Metallic ladle bowl with outer curve, lower shade & inner depth
        '<path d="M-46 -152 Q-48 -220 0 -220 Q48 -220 46 -152 Q0 -126 -46 -152 Z" fill="#cfd6de" stroke-width="8"/>'
        '<path d="M10 -216 Q44 -212 44 -152 Q24 -138 4 -138 Z" fill="#9ea8b4" opacity=".42" stroke="none"/>'
        '<ellipse cx="0" cy="-170" rx="38" ry="18" fill="#8b949e" stroke-width="5"/>'
        # Hot simmering dal/curry pool inside bowl + tadka specks & coriander
        '<ellipse cx="0" cy="-168" rx="32" ry="12" fill="#e68a28" stroke="none"/>'
        '<path d="M-18 -170 Q0 -176 16 -168" fill="none" stroke="#ffe099" stroke-width="4.2" opacity=".86"/>'
        '<circle cx="10" cy="-168" r="3.5" fill="#4e9a52" stroke="none"/>'
        '<circle cx="-8" cy="-165" r="2.2" fill="#c83728" stroke="none"/>'
        # Outer bowl rim gleam + delicate rising steam wisp + star glint
        '<path d="M-36 -144 Q0 -132 34 -144" fill="none" stroke="#ffffff" stroke-width="4.8" opacity=".78"/>'
        '<path d="M-8 -196 q6 -12 -2 -24 M10 -198 q-6 -10 2 -22" fill="none" stroke="#ffffff" stroke-width="3" opacity=".55"/>'
        + _glint(-32, -150, 5.5)
    )


def bag(f):  # structured school satchel/backpack with padded handle, grip shadow, stitched canvas, flap shadow & gleaming buckles
    return (
        # Padded carry handle looping right through grip (0,0) with contact shadow
        '<path d="M-26 12 Q-26 -24 0 -24 Q26 -24 26 12" fill="none" stroke-width="13"/>'
        '<path d="M-26 12 Q-26 -24 0 -24 Q26 -24 26 12" fill="none" stroke="#365872" stroke-width="6"/>'
        '<ellipse cx="0" cy="-22" rx="14" ry="8" fill="#182a40" opacity=".28" stroke="none"/>'
        # Main satchel body with bottom shading & subtle canvas weave stitches
        '<rect x="-74" y="6" width="148" height="114" rx="22" fill="#4d6e8a" stroke-width="8"/>'
        '<path d="M-70 96 Q0 112 70 96 L70 104 Q70 118 52 118 L-52 118 Q-70 118 -70 104 Z" fill="#365872" opacity=".50" stroke="none"/>'
        '<path d="M-64 56 V100 M64 56 V100" stroke="#365872" stroke-width="3" stroke-dasharray="6 6" opacity=".55" fill="none"/>'
        # Front zippered pocket with subtle drop shadow & zipper pull shine
        '<rect x="-42" y="68" width="88" height="44" rx="10" fill="#1d4466" opacity=".24" stroke="none"/>'
        '<rect x="-44" y="64" width="88" height="44" rx="10" fill="#f7c948" stroke-width="6"/>'
        '<path d="M-36 74 H36" stroke="#b58318" stroke-width="4" fill="none"/>'
        '<path d="M-36 74 H36" stroke="#fff0b3" stroke-width="2" stroke-dasharray="4 4" opacity=".65" fill="none"/>'
        '<circle cx="24" cy="74" r="4.8" fill="#e0b44a" stroke-width="3"/>'
        # Flap drop shadow onto satchel body
        '<path d="M-72 48 Q0 68 72 48 L72 56 Q0 76 -72 56 Z" fill="#1a3e5e" opacity=".24" stroke="none"/>'
        # Curved top flap with highlight & stitched edge
        '<path d="M-74 28 Q-74 6 -52 6 L52 6 Q74 6 74 28 L74 44 Q0 62 -74 44 Z" fill="#3c5d78" stroke-width="8"/>'
        '<path d="M-58 18 H58" stroke="#7c96a8" stroke-width="5.2" opacity=".68" fill="none"/>'
        '<path d="M-64 38 Q0 54 64 38" stroke="#7c96a8" stroke-width="2.6" stroke-dasharray="8 6" opacity=".58" fill="none"/>'
        # Twin vertical leather buckle straps with stitched seams & gleaming brass clasps
        '<rect x="-42" y="10" width="14" height="46" rx="4" fill="#8b5528" stroke-width="4.5"/>'
        '<rect x="28" y="10" width="14" height="46" rx="4" fill="#8b5528" stroke-width="4.5"/>'
        '<path d="M-35 16 V40 M35 16 V40" stroke="#c88d52" stroke-width="2.2" stroke-dasharray="4 4" opacity=".75" fill="none"/>'
        '<rect x="-44" y="42" width="18" height="14" rx="3" fill="#e0b44a" stroke-width="3.5"/>'
        '<rect x="26" y="42" width="18" height="14" rx="3" fill="#e0b44a" stroke-width="3.5"/>'
        '<path d="M-40 46 H-30 M30 46 H40" stroke="#fff0b3" stroke-width="2.4" opacity=".88" fill="none"/>'
        + _glint(-36, 46, 4.8)
    )


# =========================================================================== MYTHOLOGICAL & DEVOTIONAL PROPS

def kamandalu(f):
    """Rishi's sacred water pot (Kamandalu): arched brass bail handle at grip (0,0), hammered copper-brass vessel,
    graceful pouring spout with holy water drop, lotus-petal waist band, and flared pedestal foot."""
    return (
        # Curved brass bail handle looping through grip (0,0) with specular rim & grip shadow
        '<path d="M-42 62 C-48 -14 -24 -16 0 -16 C24 -16 48 -14 42 62" fill="none" stroke-width="13"/>'
        '<path d="M-42 62 C-48 -14 -24 -16 0 -16 C24 -16 48 -14 42 62" fill="none" stroke="#e0b44a" stroke-width="6.5"/>'
        '<path d="M-38 26 C-38 -8 -18 -13 4 -13" fill="none" stroke="#fff3c0" stroke-width="2.6" opacity=".82"/>'
        '<ellipse cx="0" cy="-14" rx="16" ry="7" fill="#221638" opacity=".24" stroke="none"/>'
        # Graceful curved pouring spout on right with glistening sacred water drop
        '<path d="M40 86 Q76 80 86 48 Q92 40 84 36 Q74 36 70 46 Q62 66 42 68 Z" fill="#c97b38" stroke-width="6.5"/>'
        '<path d="M48 76 Q72 68 80 46" fill="none" stroke="#f2c478" stroke-width="3.2" opacity=".76"/>'
        '<ellipse cx="86" cy="40" rx="5.5" ry="3.2" fill="#8c5c16" stroke-width="2.5" transform="rotate(-24 86 40)"/>'
        '<path d="M90 50 Q94 58 90 62 Q86 58 90 50 Z" fill="#b8dce8" stroke="#4c7a98" stroke-width="2.2"/>'
        # Flared brass pedestal base
        '<path d="M-28 138 L-38 156 Q0 166 38 156 L28 138 Z" fill="#b9823c" stroke-width="7"/>'
        '<path d="M-30 154 Q0 162 30 154" fill="none" stroke="#ffe27a" stroke-width="3.2" opacity=".72"/>'
        # Main rounded hammered copper-brass vessel belly
        '<path d="M-20 44 C-54 58 -62 114 -30 140 Q0 152 30 140 C62 114 54 58 20 44 Z" fill="#c97b38" stroke-width="8"/>'
        # Warm right-side core shading & hammered luster left highlight
        '<path d="M6 48 C48 60 54 114 26 138 Q6 146 -6 144 C26 122 30 74 6 48 Z" fill="#8a4a1c" opacity=".46" stroke="none"/>'
        '<path d="M-38 74 C-46 96 -40 118 -24 130" fill="none" stroke="#f5cb82" stroke-width="7.5" opacity=".72"/>'
        '<path d="M-34 80 C-40 96 -36 112 -24 122" fill="none" stroke="#fff3c0" stroke-width="2.8" opacity=".82"/>'
        # Engraved gold lotus-petal girdle around vessel waist
        '<path d="M-50 96 Q0 110 50 96" fill="none" stroke="#e0b44a" stroke-width="6.5"/>'
        '<path d="M-44 98 Q-34 114 -22 102 Q-10 116 0 103 Q10 116 22 102 Q34 114 44 98" fill="none" stroke="#9c6b1c" stroke-width="3.5"/>'
        '<circle cx="-22" cy="100" r="2.6" fill="#fff3c0" stroke="none"/>'
        '<circle cx="0" cy="102" r="2.8" fill="#fff3c0" stroke="none"/>'
        '<circle cx="22" cy="100" r="2.6" fill="#fff3c0" stroke="none"/>'
        # Narrow decorative neck collar & domed brass lid with finial
        '<rect x="-22" y="28" width="44" height="18" rx="6" fill="#e0b44a" stroke-width="6.5"/>'
        '<path d="M-16 34 H16" fill="none" stroke="#fff3c0" stroke-width="3" opacity=".8"/>'
        '<ellipse cx="0" cy="26" rx="28" ry="8" fill="#e8c05c" stroke-width="6"/>'
        '<path d="M-18 22 Q0 4 18 22 Z" fill="#e0b44a" stroke-width="5.5"/>'
        '<circle cx="0" cy="4" r="6" fill="#e8c05c" stroke-width="4"/>'
        # Handle side hinge rings
        '<circle cx="-42" cy="60" r="6.5" fill="#e0b44a" stroke-width="4"/>'
        '<circle cx="42" cy="60" r="6.5" fill="#e0b44a" stroke-width="4"/>'
        + _glint(-32, 74, 6.2)
    )


def palm_manuscript(f):
    """Tied palm-leaf grantha (Tala-patra pothi): stacked aged palm leaves, carved rosewood cover boards,
    gold end-caps, sacred crimson binding cord with dangling tassels & incised script lines. Grip at (0,0)."""
    return (
        # Dangling crimson silk tassels below grip (0,0) with gold beads
        '<path d="M-6 26 Q-14 48 -20 62 M6 26 Q14 48 22 62" fill="none" stroke="#c94236" stroke-width="5.5"/>'
        '<circle cx="-20" cy="64" r="4.5" fill="#e0b44a" stroke-width="3"/>'
        '<circle cx="22" cy="64" r="4.5" fill="#e0b44a" stroke-width="3"/>'
        '<path d="M-20 68 L-26 84 M-20 68 L-19 86 M-20 68 L-14 83" fill="none" stroke="#c94236" stroke-width="3.2"/>'
        '<path d="M22 68 L16 83 M22 68 L22 86 M22 68 L28 84" fill="none" stroke="#c94236" stroke-width="3.2"/>'
        # Lower wooden board edge & thick striated palm-leaf stack
        '<rect x="-118" y="4" width="236" height="22" rx="7" fill="#6e3f1a" stroke-width="7"/>'
        '<rect x="-112" y="-16" width="224" height="24" rx="4" fill="#ebd6a4" stroke-width="6.5"/>'
        # Crisp horizontal leaf striations showing dozens of palm leaves
        '<path d="M-108 -10 H108 M-108 -4 H108 M-108 2 H108" fill="none" stroke="#b49054" stroke-width="2.4" opacity=".82"/>'
        '<path d="M40 -14 H108 V6 H40 Z" fill="#c8a666" opacity=".36" stroke="none"/>'
        # Slightly fanned peeking top palm leaf with incised ancient script strokes
        '<path d="M-104 -32 L106 -38 L108 -16 L-104 -14 Z" fill="#f4ead6" stroke-width="5.5"/>'
        '<path d="M-86 -26 H-28 M-16 -27 H44 M56 -28 H92" fill="none" stroke="#7a4e2c" stroke-width="2.5" opacity=".78"/>'
        '<path d="M-80 -20 H-38 M-10 -21 H34 M62 -22 H86" fill="none" stroke="#7a4e2c" stroke-width="2.0" opacity=".62"/>'
        # Top carved wooden cover board (patli) with warm wood sheen & decorative gold trim
        '<rect x="-120" y="-44" width="240" height="24" rx="8" fill="#8b5528" stroke-width="7.5"/>'
        '<path d="M-108 -38 H108" fill="none" stroke="#c88d52" stroke-width="4.2" opacity=".72"/>'
        # Decorative brass end-caps on left and right of cover board
        '<rect x="-120" y="-44" width="20" height="24" rx="5" fill="#e0b44a" stroke-width="5"/>'
        '<rect x="100" y="-44" width="20" height="24" rx="5" fill="#e0b44a" stroke-width="5"/>'
        '<path d="M-114 -36 H-106 M106 -36 H114" fill="none" stroke="#fff3c0" stroke-width="2.4" opacity=".85"/>'
        # Sacred carved lotus/diamond medallion on cover
        '<path d="M-56 -32 L-46 -39 L-36 -32 L-46 -25 Z M36 -32 L46 -39 L56 -32 L46 -25 Z" fill="#e0b44a" stroke-width="3"/>'
        # Twin crimson sacred binding cords wrapped neatly at center grip (0,0)
        '<rect x="-18" y="-46" width="12" height="74" rx="4" fill="#c94236" stroke-width="4.5"/>'
        '<rect x="6" y="-46" width="12" height="74" rx="4" fill="#c94236" stroke-width="4.5"/>'
        '<path d="M-13 -40 V20 M11 -40 V20" fill="none" stroke="#ef8974" stroke-width="2.4" opacity=".68"/>'
        # Center knot + grip contact shadow
        '<ellipse cx="0" cy="-6" rx="22" ry="13" fill="#221638" opacity=".20" stroke="none"/>'
        '<ellipse cx="0" cy="24" rx="15" ry="7" fill="#e8372f" stroke-width="4"/>'
        + _glint(-110, -38, 5.2)
    )


def japa_mala(f):
    """Sacred Rudraksha prayer beads (Japa Mala): teardrop hanging loop of grooved Rudraksha beads on red-gold
    thread, crowned at the base with a gold-capped Sumeru guru bead and flowing crimson-saffron tassel. Grip at (0,0)."""
    parts = []
    # Connecting sacred crimson thread loop
    parts.append('<path d="M0 -8 C-56 10 -66 102 0 144 C66 102 56 10 0 -8 Z" fill="none" stroke="#c94236" stroke-width="5"/>')
    # Flowing crimson-saffron silk tassel hanging below Sumeru bead
    parts.append(
        '<path d="M0 156 L-16 206 Q0 214 16 206 Z" fill="#c94236" stroke-width="6"/>'
        '<path d="M-8 164 L-12 204 M0 162 L0 208 M8 164 L12 204" fill="none" stroke="#e8a13a" stroke-width="2.8" opacity=".78"/>'
        '<path d="M-5 162 L-5 205 M5 162 L5 205" fill="none" stroke="#8e2a22" stroke-width="2.2" opacity=".65"/>'
        '<rect x="-9" y="152" width="18" height="10" rx="4" fill="#e0b44a" stroke-width="4"/>'
        '<path d="M-5 156 H5" fill="none" stroke="#fff3c0" stroke-width="2.2" opacity=".85"/>'
    )
    # 18 textured Rudraksha beads around the teardrop catenary loop
    n_beads = 18
    for i in range(n_beads):
        ang = -math.pi / 2 + (2 * math.pi * i) / n_beads
        # Teardrop shaping: narrower near top grip (0,0), fuller lower down
        y_norm = (math.sin(ang) + 1.0) * 0.5  # 0 at top, 1 at bottom
        rx = 22 + 34 * math.sin(y_norm * math.pi * 0.85)
        bx = rx * math.cos(ang)
        by = 68 + 74 * math.sin(ang)
        if i == 9:  # skip exact bottom slot for larger Sumeru guru bead
            continue
        br = 9.5 if (i in (0, 1, 17)) else 10.5
        parts.append(
            f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="{br:.1f}" fill="#8a4824" stroke-width="4.5"/>'
            f'<path d="M{bx - 3.5:.1f} {by - br * .65:.1f} Q{bx - 5.5:.1f} {by:.1f} {bx - 3.5:.1f} {by + br * .65:.1f} '
            f'M{bx + 3.2:.1f} {by - br * .65:.1f} Q{bx + 5.2:.1f} {by:.1f} {bx + 3.2:.1f} {by + br * .65:.1f}" '
            f'fill="none" stroke="#4a2210" stroke-width="2.0" opacity=".75"/>'
            f'<circle cx="{bx - 3.0:.1f}" cy="{by - 3.0:.1f}" r="2.6" fill="#d48e56" stroke="none" opacity=".72"/>'
        )
    # Prominent Sumeru (Guru) bead at bottom with gold filigree caps
    parts.append(
        '<circle cx="0" cy="142" r="14.5" fill="#7c3c1c" stroke-width="5.5"/>'
        '<path d="M-5 130 Q-8 142 -5 154 M0 128 V156 M5 130 Q8 142 5 154" fill="none" stroke="#3c1a0a" stroke-width="2.2" opacity=".75"/>'
        '<path d="M-11 133 Q0 127 11 133 L8 128 Q0 124 -8 128 Z" fill="#e0b44a" stroke-width="3"/>'
        '<path d="M-11 151 Q0 157 11 151 L8 156 Q0 160 -8 156 Z" fill="#e0b44a" stroke-width="3"/>'
        '<circle cx="-4" cy="138" r="3.4" fill="#d48e56" stroke="none" opacity=".78"/>'
    )
    # Subtle grip contact shadow near top (0,0)
    parts.append('<ellipse cx="0" cy="-2" rx="18" ry="10" fill="#221638" opacity=".22" stroke="none"/>')
    parts.append(_glint(-5, 134, 5.0))
    return "".join(parts)


def aarti_thali(f):
    """Ornate temple-brass puja plate with glowing diya flame, warm light spill, kumkum & haldi bowls,
    marigold blossoms, rose petals, and curling incense wisp. Grip under plate at (0,0)."""
    return (
        # Underside brass base & hand-grip contact shadow at (0,0)
        '<ellipse cx="0" cy="-14" rx="92" ry="20" fill="#9c6b1c" stroke-width="8"/>'
        '<ellipse cx="0" cy="-6" rx="34" ry="11" fill="#221638" opacity=".26" stroke="none"/>'
        # Main hammered temple-brass thali rim & luminous center
        '<ellipse cx="0" cy="-24" rx="106" ry="24" fill="#e0b44a" stroke-width="8"/>'
        '<ellipse cx="0" cy="-26" rx="84" ry="15" fill="#f0cb68" stroke="#9c6b1c" stroke-width="3.5"/>'
        # Warm golden firelight spill onto the brass plate from the diya
        '<ellipse cx="4" cy="-28" rx="64" ry="13" fill="#fff3c0" opacity=".45" stroke="none"/>'
        '<path d="M-92 -20 Q-30 -6 60 -14" fill="none" stroke="#fff3c0" stroke-width="5" opacity=".82"/>'
        # Left tiny brass katoris: kumkum (crimson) & haldi (turmeric)
        '<path d="M-70 -30 Q-70 -16 -54 -16 Q-38 -16 -38 -30 Z" fill="#c8962c" stroke-width="4.5"/>'
        '<ellipse cx="-54" cy="-30" rx="16" ry="5.5" fill="#c94236" stroke-width="3.5"/>'
        '<path d="M-64 -32 Q-54 -40 -44 -32 Z" fill="#e8372f" stroke="none"/>'
        '<path d="M-40 -38 Q-40 -26 -26 -26 Q-12 -26 -12 -38 Z" fill="#c8962c" stroke-width="4.2"/>'
        '<ellipse cx="-26" cy="-38" rx="14" ry="4.8" fill="#e8a21e" stroke-width="3.2"/>'
        '<path d="M-34 -39 Q-26 -46 -18 -39 Z" fill="#f5c23b" stroke="none"/>'
        # Fresh marigold flower, pink rose petals & tulsi leaves on right side of thali
        '<path d="M44 -28 Q58 -40 72 -30 Q58 -22 44 -28 Z" fill="#4a7a3c" stroke-width="3.2"/>'
        '<circle cx="56" cy="-34" r="12" fill="#e88a1e" stroke-width="4.5"/>'
        '<circle cx="56" cy="-34" r="7.5" fill="#f5b836" stroke="#c86814" stroke-width="2.5"/>'
        '<circle cx="56" cy="-34" r="3.2" fill="#ffe27a" stroke="none"/>'
        '<ellipse cx="76" cy="-24" rx="9" ry="5" fill="#d1446a" stroke-width="3" transform="rotate(-14 76 -24)"/>'
        '<ellipse cx="38" cy="-20" rx="8" ry="4.5" fill="#e86a94" stroke-width="3" transform="rotate(12 38 -20)"/>'
        # Centerpiece sculpted brass diya lamp with melted ghee pool
        '<path d="M-18 -40 L-12 -24 H18 L24 -40 Z" fill="#b9823c" stroke-width="5"/>'
        '<path d="M-28 -44 Q-26 -24 2 -24 Q28 -24 38 -42 Q26 -50 2 -48 Q-20 -48 -28 -44 Z" fill="#e0b44a" stroke-width="6.5"/>'
        '<ellipse cx="4" cy="-44" rx="24" ry="7" fill="#e8a21e" stroke-width="3.5"/>'
        '<path d="M-16 -32 Q0 -26 20 -34" fill="none" stroke="#fff3c0" stroke-width="3.5" opacity=".78"/>'
        # Glowing layered aarti flame with warm halo & bright butter-cream core
        '<circle cx="24" cy="-70" r="34" fill="#e89224" opacity=".18" stroke="none"/>'
        '<circle cx="24" cy="-68" r="22" fill="#ffe27a" opacity=".28" stroke="none"/>'
        '<path d="M24 -44 Q8 -58 14 -76 Q20 -92 24 -102 Q30 -90 36 -74 Q40 -56 24 -44 Z" fill="#e87a24" stroke="#b34414" stroke-width="3.5"/>'
        '<path d="M24 -48 Q15 -60 19 -74 Q22 -84 24 -90 Q28 -82 31 -72 Q34 -58 24 -48 Z" fill="#ffe27a" stroke="none"/>'
        '<ellipse cx="24" cy="-62" rx="4.8" ry="11" fill="#fffaf0" stroke="none"/>'
        # Delicate rising sacred incense/camphor wisp
        '<path d="M-46 -46 q8 -14 -2 -28 q-8 -12 4 -24" fill="none" stroke="#fff8dc" stroke-width="3.2" opacity=".56"/>'
        + _glint(24, -98, 6.5, "#fff8dc", 0.92)
    )


def shankha_conch(f):
    """Sacred white Panchajanya conch shell: sculpted pearlescent ivory whorls, blush-coral aperture lip,
    engraved temple-gold band & finial cap, and soft lustrous highlights. Grip at (0,0), spire pointing up (-y)."""
    return (
        # Main pearlescent conch body with tapered lower canal and flared shoulder
        '<path d="M-14 26 Q-18 6 -34 -18 C-56 -52 -46 -112 -4 -138 C36 -124 62 -76 50 -28 C42 2 18 14 10 30 Q-2 36 -14 26 Z" fill="#fff8e8" stroke-width="8"/>'
        # Soft shaded ivory underside & spiral form shadow
        '<path d="M10 -128 C42 -108 54 -64 44 -26 C36 2 16 14 8 26 L-4 24 C16 4 28 -40 10 -128 Z" fill="#e2d0b0" opacity=".55" stroke="none"/>'
        # Deep flared rose-coral inner aperture mouth on right-front
        '<path d="M18 -96 C46 -84 54 -44 36 -16 C22 2 8 10 4 -4 C2 -22 10 -64 18 -96 Z" fill="#e8a49c" stroke-width="6"/>'
        '<path d="M22 -84 C40 -74 44 -44 30 -20 C20 -6 12 -4 10 -18 C10 -36 16 -64 22 -84 Z" fill="#c8726a" opacity=".55" stroke="none"/>'
        '<path d="M40 -72 C48 -54 44 -30 32 -16" fill="none" stroke="#fff4dc" stroke-width="3.5" opacity=".82"/>'
        # Stepped spiraling conch apex whorls at top (-y)
        '<path d="M-26 -118 Q-4 -146 20 -126 Q14 -110 -4 -110 Q-18 -110 -26 -118 Z" fill="#f7ebd2" stroke-width="6.5"/>'
        '<path d="M-18 -134 Q-2 -158 14 -140 Q8 -128 -4 -128 Z" fill="#fff8e8" stroke-width="6"/>'
        '<path d="M-10 -148 Q0 -170 10 -152 Z" fill="#e0b44a" stroke-width="5"/>'
        '<circle cx="0" cy="-168" r="5" fill="#e8c05c" stroke-width="3.5"/>'
        # Curved sculptural shell ridges & warm ochre grooves
        '<path d="M-38 -44 Q-12 -60 12 -48 M-40 -72 Q-14 -90 14 -76 M-30 -98 Q-8 -114 14 -102" fill="none" stroke="#c9a76a" stroke-width="4.2" opacity=".78"/>'
        # Ornate engraved temple-gold sacred band & vermilion tilak dots
        '<path d="M-36 -28 Q-10 -42 12 -30 L10 -18 Q-12 -30 -32 -16 Z" fill="#e0b44a" stroke-width="4.5"/>'
        '<circle cx="-18" cy="-28" r="3.2" fill="#c94236" stroke="none"/>'
        '<circle cx="-4" cy="-30" r="3.2" fill="#c94236" stroke="none"/>'
        # Gold lower mouthpiece ferrule
        '<ellipse cx="-2" cy="28" rx="14" ry="6.5" fill="#e0b44a" stroke-width="4.5"/>'
        # Pearl luster highlight along left curve & subtle grip shadow
        '<path d="M-36 -66 C-38 -88 -26 -108 -10 -118" fill="none" stroke="#ffffff" stroke-width="6" opacity=".84"/>'
        '<ellipse cx="-4" cy="2" rx="22" ry="13" fill="#221638" opacity=".18" stroke="none"/>'
        + _glint(-28, -92, 6.0)
    )


def veena(f):
    """Goddess Saraswati's sacred Saraswati Veena: carved jackwood resonator (kudam) with gold lotus rosette,
    secondary gourd (tumba), fretted neck (dandi) at grip (0,0), taut brass strings, tuning pegs & carved Yali scroll."""
    return (
        # Secondary gourd resonator (tumba) tucked behind upper-left neck
        '<circle cx="-32" cy="-98" r="28" fill="#a85a2a" stroke-width="7"/>'
        '<path d="M-46 -112 Q-52 -96 -42 -82" fill="none" stroke="#e09858" stroke-width="4.5" opacity=".7"/>'
        '<circle cx="-32" cy="-98" r="9" fill="#e0b44a" stroke-width="3.5"/>'
        # Carved tuning pegs (birudai) protruding from pegbox
        '<path d="M-12 -148 L-34 -154 M-12 -134 L-34 -138 M12 -144 L34 -150 M12 -130 L34 -134" stroke="#6e3818" stroke-width="6.5"/>'
        '<circle cx="-36" cy="-155" r="5" fill="#e0b44a" stroke-width="3"/>'
        '<circle cx="-36" cy="-138" r="5" fill="#e0b44a" stroke-width="3"/>'
        '<circle cx="36" cy="-150" r="5" fill="#e0b44a" stroke-width="3"/>'
        '<circle cx="36" cy="-134" r="5" fill="#e0b44a" stroke-width="3"/>'
        # Ornate curved Yali (mythical dragon/makara) scroll head at top (-y)
        '<path d="M-14 -154 C-18 -188 2 -214 26 -208 C46 -202 48 -178 32 -172 C20 -168 18 -182 28 -184 C32 -192 20 -198 10 -192 C0 -184 4 -168 14 -154 Z" fill="#c97b38" stroke-width="7"/>'
        '<path d="M-4 -184 Q12 -204 30 -198" fill="none" stroke="#ffe27a" stroke-width="4" opacity=".82"/>'
        '<circle cx="24" cy="-188" r="3.5" fill="#e8372f" stroke="none"/>'
        # Large pear-shaped sculpted jackwood resonator (kudam) below grip
        '<path d="M-20 44 C-64 62 -74 130 -44 166 C-18 194 18 194 44 166 C74 130 64 62 20 44 Z" fill="#9e5024" stroke-width="8"/>'
        # Warm 3D shading & polished wood highlight on kudam
        '<path d="M8 50 C54 66 64 128 38 162 C18 184 2 186 -6 184 C26 164 40 110 8 50 Z" fill="#6b3214" opacity=".46" stroke="none"/>'
        '<path d="M-48 86 C-56 116 -48 146 -28 164" fill="none" stroke="#e09c5a" stroke-width="7" opacity=".72"/>'
        # Gold inlay soundboard border & carved lotus rosette medallion
        '<ellipse cx="0" cy="122" rx="46" ry="52" fill="#b86430" stroke="#e0b44a" stroke-width="4.5"/>'
        '<circle cx="0" cy="108" r="18" fill="#6b3214" stroke="#e0b44a" stroke-width="4"/>'
        '<circle cx="0" cy="108" r="7" fill="#e0b44a" stroke="none"/>'
        # Raised brass bridge (kudirai) & tailpiece at bottom
        '<rect x="-22" y="138" width="44" height="12" rx="4" fill="#e0b44a" stroke-width="4"/>'
        '<path d="M-12 178 H12 L8 190 H-8 Z" fill="#e0b44a" stroke-width="4"/>'
        # Tapered fretted neck (dandi) passing through grip (0,0)
        '<path d="M-13 -154 L13 -154 L18 52 L-18 52 Z" fill="#8a441e" stroke-width="7.5"/>'
        '<path d="M-7 -148 L-10 46" fill="none" stroke="#c8844c" stroke-width="3.8" opacity=".62"/>'
        # Brass frets along neck
        + "".join(f'<path d="M-12 {y} H12" stroke="#e0b44a" stroke-width="3.2"/>' for y in (-124, -104, -84, -64, -44, -24, -4, 16, 36))
        # Four taut gleaming playing strings running from pegbox to bridge
        + '<path d="M-6 -146 L-9 138 M-2 -146 L-3 138 M2 -146 L3 138 M6 -146 L9 138" stroke="#fff3c0" stroke-width="2.0" opacity=".88"/>'
        # Subtle grip contact shadow around (0,0)
        '<ellipse cx="0" cy="0" rx="18" ry="14" fill="#221638" opacity=".22" stroke="none"/>'
        + _glint(-38, 92, 6.0)
    )


def bansuri(f):
    """Lord Krishna's sacred bamboo flute (Bansuri) with crimson-gold silk bindings, 6 finger holes,
    dangling tassel, and an iridescent peacock feather (morpankh) tied near the end. Grip at (0,0)."""
    return (
        '<g transform="rotate(-12)">'
        # Iridescent peacock feather (morpankh) arching gracefully from the upper-right binding
        '<path d="M72 -10 Q96 -52 132 -66" fill="none" stroke="#8a5a2c" stroke-width="4.5"/>'
        '<path d="M90 -44 Q112 -82 146 -78 Q162 -64 146 -40 Q122 -24 90 -44 Z" fill="#2f8f6a" stroke-width="5.5"/>'
        '<path d="M98 -46 Q116 -72 140 -70 Q150 -60 138 -44 Q120 -34 98 -46 Z" fill="#2f8f86" stroke="none"/>'
        '<ellipse cx="128" cy="-58" rx="15" ry="11" fill="#e0b44a" stroke-width="3" transform="rotate(-22 128 -58)"/>'
        '<ellipse cx="130" cy="-58" rx="9.5" ry="6.8" fill="#2e3a6a" stroke="none" transform="rotate(-22 130 -58)"/>'
        '<ellipse cx="132" cy="-59" rx="4.2" ry="3.2" fill="#6a9ed6" stroke="none" transform="rotate(-22 132 -59)"/>'
        '<circle cx="134" cy="-60" r="1.8" fill="#fffaf0" stroke="none"/>'
        # Delicate feather barbule highlights
        '<path d="M102 -56 L92 -66 M114 -68 L110 -80 M144 -68 L156 -74 M144 -48 L156 -44" fill="none" stroke="#6ea87e" stroke-width="2.6" opacity=".82"/>'
        # Dangling crimson-gold silk tassel hanging from right end
        '<path d="M118 10 Q124 30 120 46" fill="none" stroke="#c94236" stroke-width="4"/>'
        '<circle cx="120" cy="46" r="4.2" fill="#e0b44a" stroke-width="2.5"/>'
        '<path d="M120 50 L114 66 M120 50 L120 68 M120 50 L126 66" fill="none" stroke="#c94236" stroke-width="3.2"/>'
        # Main golden-amber seasoned bamboo flute cylinder centered around grip (0,0)
        '<rect x="-132" y="-12" width="264" height="24" rx="10" fill="#e6b85c" stroke-width="7"/>'
        # Cylindrical lower shade & warm sunlit top sheen
        '<path d="M-126 2 H126 Q126 10 120 10 H-120 Q-126 10 -126 2 Z" fill="#b8802c" opacity=".48" stroke="none"/>'
        '<path d="M-120 -7 H120" fill="none" stroke="#fff3c0" stroke-width="4.2" opacity=".82"/>'
        # Natural bamboo node rings
        '<path d="M-64 -11 V11 M56 -11 V11" fill="none" stroke="#9c6b1c" stroke-width="3.5" opacity=".75"/>'
        # Crimson & temple-gold silk thread bindings at ends and feather mount
        '<rect x="-118" y="-13" width="16" height="26" rx="3" fill="#c94236" stroke-width="4"/>'
        '<path d="M-114 -12 V12 M-106 -12 V12" stroke="#e0b44a" stroke-width="2.4"/>'
        '<rect x="64" y="-13" width="18" height="26" rx="3" fill="#c94236" stroke-width="4"/>'
        '<path d="M69 -12 V12 M77 -12 V12" stroke="#e0b44a" stroke-width="2.4"/>'
        '<rect x="108" y="-13" width="14" height="26" rx="3" fill="#c94236" stroke-width="4"/>'
        # Blowhole on left + 6 crisp oval finger holes along center
        '<ellipse cx="-88" cy="-1" rx="6.5" ry="4.5" fill="#2c1d12" stroke="#9c6b1c" stroke-width="2"/>'
        + "".join(f'<ellipse cx="{x}" cy="-1" rx="5.2" ry="4.0" fill="#2c1d12" stroke="#9c6b1c" stroke-width="1.8"/>'
                  for x in (-42, -24, -6, 12, 30, 48))
        # Subtle grip contact shadow at (0,0)
        + '<ellipse cx="0" cy="2" rx="18" ry="12" fill="#221638" opacity=".20" stroke="none"/>'
        + _glint(-96, -8, 5.2)
        + '</g>'
    )


def kalasha(f):
    """Sacred Purna Kalasha: hammered copper-brass pot with red auspicious tilak, mauli neck thread,
    5 fanning green mango leaves, and a fibrous husked coconut crowned with kumkum. Grip at (0,0)."""
    return (
        # Five radiating auspicious green mango leaves fanning behind & around the coconut
        '<path d="M-24 -76 Q-64 -108 -74 -70 Q-48 -58 -22 -66 Z" fill="#4a7a3c" stroke-width="5.5"/>'
        '<path d="M-64 -76 Q-46 -80 -28 -70" fill="none" stroke="#8ac06c" stroke-width="2.4" opacity=".78"/>'
        '<path d="M24 -76 Q64 -108 74 -70 Q48 -58 22 -66 Z" fill="#4a7a3c" stroke-width="5.5"/>'
        '<path d="M64 -76 Q46 -80 28 -70" fill="none" stroke="#8ac06c" stroke-width="2.4" opacity=".78"/>'
        '<path d="M-16 -84 Q-44 -134 -24 -146 Q-6 -124 -8 -84 Z" fill="#5e9444" stroke-width="5.5"/>'
        '<path d="M-26 -136 Q-20 -114 -12 -90" fill="none" stroke="#a6d684" stroke-width="2.4" opacity=".78"/>'
        '<path d="M16 -84 Q44 -134 24 -146 Q6 -124 8 -84 Z" fill="#5e9444" stroke-width="5.5"/>'
        '<path d="M26 -136 Q20 -114 12 -90" fill="none" stroke="#a6d684" stroke-width="2.4" opacity=".78"/>'
        '<path d="M-10 -90 Q0 -158 10 -90 Z" fill="#4a7a3c" stroke-width="5"/>'
        # Husked sacred brown coconut nestled in the center with tuft & crimson kumkum tilak
        '<path d="M-26 -78 C-30 -116 -14 -136 0 -138 C14 -136 30 -116 26 -78 Q0 -68 -26 -78 Z" fill="#8a5228" stroke-width="7"/>'
        '<path d="M6 -134 C22 -124 28 -102 24 -78 L4 -74 C12 -96 14 -116 6 -134 Z" fill="#5c3416" opacity=".46" stroke="none"/>'
        '<path d="M-14 -118 Q-18 -100 -14 -84 M-4 -128 Q-6 -104 -4 -82 M8 -120 Q12 -102 10 -84" fill="none" stroke="#b87c48" stroke-width="2.5" opacity=".68"/>'
        '<path d="M-5 -136 L0 -150 L5 -136 Z" fill="#6b3e1c" stroke-width="4"/>'
        '<circle cx="0" cy="-108" r="4.5" fill="#e8372f" stroke="none"/>'
        # Flared brass neck & rolled lip
        '<path d="M-32 -78 Q0 -66 32 -78 L24 -56 Q0 -48 -24 -56 Z" fill="#e0b44a" stroke-width="6.5"/>'
        '<path d="M-24 -72 Q0 -64 24 -72" fill="none" stroke="#fff3c0" stroke-width="3" opacity=".82"/>'
        # Sacred red-yellow mauli thread tied around the narrow neck
        '<rect x="-26" y="-60" width="52" height="10" rx="4" fill="#c94236" stroke-width="4"/>'
        '<path d="M-20 -55 H20" fill="none" stroke="#ffe27a" stroke-width="2.4" stroke-dasharray="6 5"/>'
        # Main hammered copper-brass rounded Kalasha pot belly
        '<path d="M-24 -50 C-66 -34 -68 22 -30 42 Q0 52 30 42 C68 22 66 -34 24 -50 Z" fill="#d98438" stroke-width="8"/>'
        '<path d="M8 -46 C52 -32 58 20 26 40 Q8 46 -6 44 C26 24 34 -22 8 -46 Z" fill="#8f4a1a" opacity=".44" stroke="none"/>'
        '<path d="M-42 -18 C-48 4 -40 24 -24 34" fill="none" stroke="#f5cb82" stroke-width="7.5" opacity=".74"/>'
        '<path d="M-38 -12 C-42 4 -36 20 -24 28" fill="none" stroke="#fff3c0" stroke-width="2.8" opacity=".84"/>'
        # Decorative gold shoulder & base rings + auspicious crimson tilak motif on front belly
        '<path d="M-46 -26 Q0 -14 46 -26" fill="none" stroke="#e0b44a" stroke-width="4.5"/>'
        '<path d="M0 -14 V16 M-14 1 H14 M0 -14 H12 M0 16 H-12 M-14 1 V-10 M14 1 V12" fill="none" stroke="#c94236" stroke-width="4.2"/>'
        '<ellipse cx="0" cy="46" rx="28" ry="8" fill="#b9823c" stroke-width="6"/>'
        # Natural grip contact shadow around (0,0)
        '<ellipse cx="0" cy="20" rx="24" ry="12" fill="#221638" opacity=".18" stroke="none"/>'
        + _glint(-38, -16, 6.0)
    )


def damaru_prop(f):
    """Lord Shiva's sacred hourglass pellet drum (Damaru): carved rosewood hourglass shell, stretched parchment
    drumheads, tensioned cotton zig-zag lacing, crimson-gold waist wrap at grip (0,0), and swinging striker pellets."""
    return (
        # Swinging braided striker cords & ivory/gold striker pellets (left & right)
        '<path d="M-16 0 Q-58 -6 -66 -34" fill="none" stroke="#c94236" stroke-width="5"/>'
        '<circle cx="-68" cy="-38" r="9.5" fill="#f4ead6" stroke-width="4.5"/>'
        '<circle cx="-70" cy="-41" r="2.8" fill="#ffffff" stroke="none" opacity=".8"/>'
        '<path d="M-76 -26 Q-84 -40 -74 -52" fill="none" stroke="#ffe27a" stroke-width="2.8" opacity=".68"/>'
        '<path d="M16 0 Q58 8 66 36" fill="none" stroke="#c94236" stroke-width="5"/>'
        '<circle cx="68" cy="40" r="9.5" fill="#f4ead6" stroke-width="4.5"/>'
        '<circle cx="66" cy="37" r="2.8" fill="#ffffff" stroke="none" opacity=".8"/>'
        '<path d="M76 28 Q84 42 74 54" fill="none" stroke="#ffe27a" stroke-width="2.8" opacity=".68"/>'
        # Carved hourglass rosewood/copper body centered at grip (0,0)
        '<path d="M-54 -62 L54 -62 Q34 -18 16 0 Q34 18 54 62 L-54 62 Q-34 18 -16 0 Q-34 -18 -54 -62 Z" fill="#9e4c28" stroke-width="8"/>'
        # Right-side 3D shading & left warm wood specular
        '<path d="M6 -60 L50 -60 Q32 -18 14 0 Q32 18 50 60 L6 60 Q20 18 6 0 Q20 -18 6 -60 Z" fill="#6b2e14" opacity=".46" stroke="none"/>'
        '<path d="M-40 -52 Q-26 -20 -12 -4 M-12 4 Q-26 20 -40 52" fill="none" stroke="#d98c54" stroke-width="5.5" opacity=".72"/>'
        # Tensioned zig-zag cotton lacing cords connecting top and bottom rims
        '<path d="M-46 -56 L-28 56 L-10 -56 L10 56 L28 -56 L46 56" fill="none" stroke="#f4ead6" stroke-width="3.6" opacity=".88"/>'
        '<path d="M-46 56 L-28 -56 L-10 56 L10 -56 L28 56 L46 -56" fill="none" stroke="#d4b882" stroke-width="2.6" opacity=".68"/>'
        # Top & bottom stretched parchment drumheads with rim hoops
        '<ellipse cx="0" cy="-62" rx="54" ry="14" fill="#f4e4c0" stroke-width="7"/>'
        '<ellipse cx="0" cy="-62" rx="40" ry="8" fill="#e6cfa0" stroke="#b49054" stroke-width="2.5"/>'
        '<path d="M-38 -65 Q0 -72 34 -65" fill="none" stroke="#fffaf0" stroke-width="3.2" opacity=".82"/>'
        '<ellipse cx="0" cy="62" rx="54" ry="14" fill="#e6cfa0" stroke-width="7"/>'
        '<path d="M-38 66 Q0 72 36 66" fill="none" stroke="#b49054" stroke-width="3.2" opacity=".75"/>'
        # Crimson-gold sacred silk waist band around grip (0,0) with dangling cloth ribbon
        '<path d="M6 8 Q18 28 12 44 L22 40 Q28 24 14 6 Z" fill="#c94236" stroke-width="4"/>'
        '<rect x="-22" y="-11" width="44" height="22" rx="8" fill="#c94236" stroke-width="5.5"/>'
        '<path d="M-16 -4 H16 M-16 4 H16" fill="none" stroke="#e0b44a" stroke-width="3.2"/>'
        '<ellipse cx="0" cy="0" rx="18" ry="10" fill="#221638" opacity=".20" stroke="none"/>'
        + _glint(-36, -64, 5.5)
    )


def lotus_bloom(f):
    """Held pink sacred Padma lotus in full radiant bloom: sturdy curved green stem at grip (0,0),
    sepal cup, 3 layered tiers of sculpted rose-to-blush petals with veins, golden seed-pod center & dewdrop glint."""
    return (
        # Sturdy curved green lotus stem passing through grip (0,0) with highlight & grip shadow
        '<path d="M2 88 Q10 34 0 -46" fill="none" stroke-width="16"/>'
        '<path d="M2 88 Q10 34 0 -46" fill="none" stroke="#4a823c" stroke-width="9.5"/>'
        '<path d="M-1 80 Q5 34 -2 -40" fill="none" stroke="#8ac06c" stroke-width="3.2" opacity=".76"/>'
        '<ellipse cx="4" cy="0" rx="11" ry="14" fill="#221638" opacity=".24" stroke="none"/>'
        # Rolled green sepal cup cradling the base of the bloom
        '<path d="M-24 -48 Q-12 -32 0 -38 Q12 -32 24 -48 Q10 -56 0 -52 Q-10 -56 -24 -48 Z" fill="#4a823c" stroke-width="5.5"/>'
        # Tier 1: Outer broad deep-rose lotus petals
        '<path d="M0 -48 Q-58 -42 -80 -76 Q-46 -94 -8 -66 Z" fill="#c83c66" stroke-width="6.5"/>'
        '<path d="M0 -48 Q58 -42 80 -76 Q46 -94 8 -66 Z" fill="#c83c66" stroke-width="6.5"/>'
        '<path d="M-6 -52 Q-52 -82 -58 -124 Q-22 -118 -4 -74 Z" fill="#d1446a" stroke-width="6.5"/>'
        '<path d="M6 -52 Q52 -82 58 -124 Q22 -118 4 -74 Z" fill="#d1446a" stroke-width="6.5"/>'
        # Tier 2: Mid-layer luminous lotus-pink petals with delicate vein strokes
        '<path d="M-4 -50 Q-38 -88 -34 -144 Q-4 -128 0 -64 Z" fill="#e86a94" stroke-width="6.5"/>'
        '<path d="M4 -50 Q38 -88 34 -144 Q4 -128 0 -64 Z" fill="#e86a94" stroke-width="6.5"/>'
        '<path d="M-26 -124 Q-18 -96 -6 -66 M26 -124 Q18 -96 6 -66" fill="none" stroke="#ffd6e8" stroke-width="2.6" opacity=".72"/>'
        # Golden sacred seed-pod (karnika) & glowing stamens peeking from the center
        '<ellipse cx="0" cy="-78" rx="22" ry="14" fill="#e8b838" stroke-width="5"/>'
        '<circle cx="-8" cy="-80" r="2.6" fill="#9c6b1c" stroke="none"/>'
        '<circle cx="0" cy="-83" r="2.6" fill="#9c6b1c" stroke="none"/>'
        '<circle cx="8" cy="-80" r="2.6" fill="#9c6b1c" stroke="none"/>'
        '<path d="M-16 -84 L-22 -98 M-8 -88 L-10 -104 M0 -90 L0 -106 M8 -88 L10 -104 M16 -84 L22 -98" stroke="#e0b44a" stroke-width="2.6"/>'
        '<circle cx="-22" cy="-99" r="3" fill="#ffe27a" stroke="none"/>'
        '<circle cx="-10" cy="-105" r="3" fill="#ffe27a" stroke="none"/>'
        '<circle cx="0" cy="-107" r="3.2" fill="#ffe27a" stroke="none"/>'
        '<circle cx="10" cy="-105" r="3" fill="#ffe27a" stroke="none"/>'
        '<circle cx="22" cy="-99" r="3" fill="#ffe27a" stroke="none"/>'
        # Tier 3: Inner upright blush-pink front petals framing the golden heart
        '<path d="M0 -46 Q-32 -78 -20 -126 Q0 -110 0 -46 Z" fill="#f592b4" stroke-width="6"/>'
        '<path d="M0 -46 Q32 -78 20 -126 Q0 -110 0 -46 Z" fill="#f592b4" stroke-width="6"/>'
        '<path d="M0 -44 Q-20 -82 0 -138 Q20 -82 0 -44 Z" fill="#ffc4dc" stroke-width="6.5"/>'
        '<path d="M0 -56 V-120" fill="none" stroke="#fffaf0" stroke-width="3.2" opacity=".72"/>'
        # Tiny sparkling morning dewdrop on left mid-petal
        '<circle cx="-24" cy="-96" r="4" fill="#fffaf0" opacity=".82" stroke="#d1446a" stroke-width="1.5"/>'
        + _glint(0, -134, 6.0, "#fffaf0", 0.90)
    )


def nagapasha(f):
    """Celestial Nagapasha (serpent noose of Varuna, Indrajit, Chamunda, Maheshvari, Varahi & Ravana).
    Origin (0,0) = hand grip with coiled gold tassel-clasp, up = -y.
    Upgraded v38:
      - Richer golden-banded emerald-jade serpent scales (#28543d / #3b7858 / #629c76 + #d49a38 / #f6d47a)
      - Double-ringed royal hood spectacle markings (warm-gold #f6d47a & crimson #c84228)
      - Glowing forehead nagamani lotus-jewel halo (#f6d47a / #faf2dc in lotus petal bezel)
      - Coiled gold tassel-clasp grip with crimson gem boss & hanging braided gold tassel
    """
    back_coil = "M-12 -18 Q-78 -48 -86 -106 Q-84 -166 -16 -170 Q46 -172 64 -120"
    front_coil = "M-10 4 Q-54 -10 -68 -56 Q-76 -118 -14 -142 Q42 -156 62 -108 Q74 -74 44 -46"
    tail_coil = "M-8 6 Q-26 38 -8 68 Q16 88 32 58 Q38 42 18 32"
    return (
        # Subtle warm-gold & jade celestial aura behind the cobra hood & noose
        '<ellipse cx="56" cy="-102" rx="52" ry="46" fill="#f6d47a" opacity=".24" stroke="none"/>'
        '<ellipse cx="-14" cy="-100" rx="78" ry="58" fill="#3b7858" opacity=".11" stroke="none"/>'
        # Back serpent noose arc (deep forest-jade + golden-banded scale rings)
        f'<path d="{back_coil}" fill="none" stroke="#2a1d14" stroke-width="27" stroke-linecap="round"/>'
        f'<path d="{back_coil}" fill="none" stroke="#28543d" stroke-width="19" stroke-linecap="round"/>'
        f'<path d="{back_coil}" fill="none" stroke="#3b7858" stroke-width="12" stroke-dasharray="11 7" stroke-linecap="round"/>'
        f'<path d="{back_coil}" fill="none" stroke="#9c6b1c" stroke-width="17" stroke-dasharray="3.5 18.5" stroke-dashoffset="2" stroke-linecap="butt" opacity=".88"/>'
        f'<path d="{back_coil}" fill="none" stroke="#d49a38" stroke-width="14" stroke-dasharray="2.5 19.5" stroke-dashoffset="2.5" stroke-linecap="butt"/>'
        f'<path d="{back_coil}" fill="none" stroke="#f6d47a" stroke-width="4.5" stroke-dasharray="6 16" opacity=".84" stroke-linecap="round"/>'
        # Coiled serpent tail below the hand grip with golden-banded scales & tail-tip clasp
        f'<path d="{tail_coil}" fill="none" stroke="#2a1d14" stroke-width="19" stroke-linecap="round"/>'
        f'<path d="{tail_coil}" fill="none" stroke="#28543d" stroke-width="13" stroke-linecap="round"/>'
        f'<path d="{tail_coil}" fill="none" stroke="#3b7858" stroke-width="8" stroke-dasharray="7 6" stroke-linecap="round"/>'
        f'<path d="{tail_coil}" fill="none" stroke="#d49a38" stroke-width="11" stroke-dasharray="2.4 13.6" stroke-linecap="butt"/>'
        f'<path d="{tail_coil}" fill="none" stroke="#f6d47a" stroke-width="3.2" stroke-dasharray="4 12" stroke-linecap="round"/>'
        '<path d="M18 32 L36 21 L29 41 Z" fill="#d49a38" stroke="#2a1d14" stroke-width="3.5" stroke-linejoin="round"/>'
        '<circle cx="24" cy="34" r="5.2" fill="#c84228" stroke="#2a1d14" stroke-width="2.5"/>'
        # Front braided serpent noose arc (rich golden-banded emerald-jade scales)
        f'<path d="{front_coil}" fill="none" stroke="#2a1d14" stroke-width="30" stroke-linecap="round"/>'
        f'<path d="{front_coil}" fill="none" stroke="#3b7858" stroke-width="22" stroke-linecap="round"/>'
        f'<path d="{front_coil}" fill="none" stroke="#28543d" stroke-width="11" stroke-dasharray="4 9" opacity=".68" stroke-linecap="round"/>'
        f'<path d="{front_coil}" fill="none" stroke="#629c76" stroke-width="7.5" stroke-dasharray="7 8" opacity=".90" stroke-linecap="round"/>'
        f'<path d="{front_coil}" fill="none" stroke="#9c6b1c" stroke-width="20" stroke-dasharray="4.2 19.8" stroke-dashoffset="6" stroke-linecap="butt" opacity=".92"/>'
        f'<path d="{front_coil}" fill="none" stroke="#d49a38" stroke-width="17" stroke-dasharray="3.0 21.0" stroke-dashoffset="6.6" stroke-linecap="butt"/>'
        f'<path d="{front_coil}" fill="none" stroke="#f6d47a" stroke-width="6.5" stroke-dasharray="2.2 21.8" stroke-dashoffset="7.0" stroke-linecap="round" opacity=".96"/>'
        f'<path d="{front_coil}" fill="none" stroke="#faf2dc" stroke-width="2.2" stroke-dasharray="3 21" stroke-dashoffset="3" opacity=".82" stroke-linecap="round"/>'
        # Coiled gold tassel-clasp grip at (0,0) with contact shadow & hanging braided gold tassel
        '<ellipse cx="-4" cy="4" rx="24" ry="16" fill="#2a1d14" opacity=".24" stroke="none"/>'
        # Hanging braided gold tassel-clasp below grip
        '<circle cx="-4" cy="20" r="6.5" fill="none" stroke="#d49a38" stroke-width="4.2"/>'
        '<circle cx="-4" cy="20" r="6.5" fill="none" stroke="#2a1d14" stroke-width="1.6"/>'
        '<path d="M-8 25 L-13 44 M-4 26 L-4 48 M0 25 L5 44" fill="none" stroke="#c84228" stroke-width="3.4" stroke-linecap="round"/>'
        '<path d="M-10 26 L-15 41 M-4 27 L-4 46 M2 26 L7 41" fill="none" stroke="#f6d47a" stroke-width="1.8" stroke-linecap="round"/>'
        '<circle cx="-13" cy="45" r="2.8" fill="#f6d47a" stroke="#2a1d14" stroke-width="1.4"/>'
        '<circle cx="-4" cy="49" r="3.4" fill="#d49a38" stroke="#2a1d14" stroke-width="1.5"/>'
        '<circle cx="5" cy="45" r="2.8" fill="#f6d47a" stroke="#2a1d14" stroke-width="1.4"/>'
        # Coiled gold grip collar rings
        '<rect x="-25" y="-15" width="42" height="30" rx="10" fill="#d49a38" stroke="#2a1d14" stroke-width="5.5"/>'
        '<path d="M-21 -8 H13 M-22 0 H14 M-21 8 H13" fill="none" stroke="#9c6b1c" stroke-width="3.6" stroke-linecap="round"/>'
        '<path d="M-19 -10 H11 M-20 -2 H12 M-19 6 H11" fill="none" stroke="#f6d47a" stroke-width="2.4" opacity=".90" stroke-linecap="round"/>'
        '<circle cx="-4" cy="0" r="6.8" fill="#c84228" stroke="#2a1d14" stroke-width="2.8"/>'
        '<circle cx="-4" cy="0" r="3.2" fill="#f6d47a" stroke="none"/>'
        '<circle cx="-5.5" cy="-1.5" r="1.6" fill="#faf2dc" stroke="none" opacity=".92"/>'
        # Flared hooded king-cobra neck & majestic Naga hood (gold-trimmed emerald-jade)
        '<path d="M20 -52 Q12 -90 28 -120 Q52 -142 80 -126 Q102 -106 90 -72 Q76 -50 46 -44 Z" '
        'fill="#3b7858" stroke="#2a1d14" stroke-width="6.5" stroke-linejoin="round"/>'
        # Inner hood depth shadow & double gold-trimmed hood rim
        '<path d="M29 -56 Q25 -88 38 -110 Q56 -124 74 -112 Q88 -96 78 -74 Q66 -56 46 -52 Z" '
        'fill="#28543d" stroke="#d49a38" stroke-width="3.4"/>'
        '<path d="M22 -64 Q17 -96 32 -118 Q54 -136 78 -122 Q96 -104 86 -74" '
        'fill="none" stroke="#d49a38" stroke-width="4.5" stroke-linecap="round"/>'
        '<path d="M25 -68 Q21 -94 35 -114 Q54 -130 75 -118" '
        'fill="none" stroke="#f6d47a" stroke-width="2.0" opacity=".86" stroke-linecap="round"/>'
        # Double-ringed royal hood spectacle markings (warm-gold #f6d47a & crimson #c84228) + bridge
        '<path d="M40 -90 Q54 -84 68 -90" fill="none" stroke="#f6d47a" stroke-width="2.8" stroke-linecap="round"/>'
        '<path d="M41 -88 Q54 -82 67 -88" fill="none" stroke="#c84228" stroke-width="1.6" stroke-linecap="round"/>'
        # Left royal spectacle double-ring
        '<circle cx="38" cy="-94" r="7.2" fill="none" stroke="#f6d47a" stroke-width="2.4"/>'
        '<circle cx="38" cy="-94" r="4.6" fill="none" stroke="#c84228" stroke-width="2.0"/>'
        '<circle cx="38" cy="-94" r="2.0" fill="#f6d47a" stroke="none"/>'
        # Right royal spectacle double-ring
        '<circle cx="70" cy="-94" r="7.2" fill="none" stroke="#f6d47a" stroke-width="2.4"/>'
        '<circle cx="70" cy="-94" r="4.6" fill="none" stroke="#c84228" stroke-width="2.0"/>'
        '<circle cx="70" cy="-94" r="2.0" fill="#f6d47a" stroke="none"/>'
        # Patterned ventral hood scale ribs
        '<path d="M34 -74 Q54 -84 74 -74 M36 -64 Q54 -72 70 -64 M40 -55 Q54 -62 66 -55" '
        'fill="none" stroke="#f6d47a" stroke-width="2.4" opacity=".84" stroke-linecap="round"/>'
        # Sculpted king-cobra crown & fierce open jaw
        '<path d="M38 -109 Q56 -126 78 -113 Q90 -104 96 -94 Q82 -91 66 -93 Q54 -96 40 -96 Z" '
        'fill="#3b7858" stroke="#2a1d14" stroke-width="5" stroke-linejoin="round"/>'
        '<path d="M46 -110 Q60 -118 76 -108" fill="none" stroke="#629c76" stroke-width="2.8" opacity=".85"/>'
        # Open crimson inner mouth & lower jaw
        '<path d="M62 -95 L93 -93 L85 -77 L58 -84 Z" fill="#8e2a22" stroke="#2a1d14" stroke-width="3.5" stroke-linejoin="round"/>'
        '<path d="M56 -84 Q72 -75 87 -77 Q74 -69 54 -75 Z" fill="#28543d" stroke="#2a1d14" stroke-width="4" stroke-linejoin="round"/>'
        # Sharp curved warm-ivory fangs (#faf2dc)
        '<path d="M74 -93 L77 -79 L81 -92 Z M84 -93 L87 -80 L90 -92 Z" '
        'fill="#faf2dc" stroke="#2a1d14" stroke-width="2.2" stroke-linejoin="round"/>'
        # Forked crimson tongue (#c84228) flicking out
        '<path d="M84 -85 Q96 -84 107 -90 M101 -87 L111 -81 M101 -87 L112 -94" '
        'fill="none" stroke="#c84228" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>'
        # Fierce glowing amber-gold eye with slit pupil
        '<ellipse cx="70" cy="-104" rx="6.4" ry="4.5" fill="#f6d47a" stroke="#2a1d14" stroke-width="2.4"/>'
        '<ellipse cx="71" cy="-104" rx="1.8" ry="3.8" fill="#2a1d14" stroke="none"/>'
        '<circle cx="68.5" cy="-105.5" r="1.5" fill="#faf2dc" stroke="none"/>'
        # Glowing forehead Nagamani lotus-jewel halo (#f6d47a / #faf2dc)
        '<circle cx="56" cy="-116" r="18" fill="#f6d47a" opacity=".28" stroke="none"/>'
        '<circle cx="56" cy="-116" r="12" fill="#faf2dc" opacity=".36" stroke="none"/>'
        # 6-petal miniature golden lotus bezel around nagamani
        '<path d="M56 -129 Q60 -122 56 -116 Q52 -122 56 -129 Z '
        'M67 -122 Q62 -117 56 -116 Q61 -121 67 -122 Z '
        'M67 -110 Q61 -112 56 -116 Q62 -114 67 -110 Z '
        'M56 -103 Q52 -110 56 -116 Q60 -110 56 -103 Z '
        'M45 -110 Q50 -114 56 -116 Q51 -112 45 -110 Z '
        'M45 -122 Q51 -121 56 -116 Q50 -117 45 -122 Z" '
        'fill="#d49a38" stroke="#2a1d14" stroke-width="1.6" stroke-linejoin="round"/>'
        '<circle cx="56" cy="-116" r="6.8" fill="#d49a38" stroke="#2a1d14" stroke-width="2.4"/>'
        '<circle cx="56" cy="-116" r="4.5" fill="#f6d47a" stroke="none"/>'
        '<circle cx="54.5" cy="-117.5" r="1.9" fill="#faf2dc" stroke="none"/>'
        + _glint(56, -116, 11.5, "#faf2dc", 0.94)
        + _glint(-48, -124, 5.5, "#f6d47a", 0.88)
    )




# =========================================================================== UNIQUE MYTHOLOGICAL GADAS (MACES)

def duryodhana_gada(f):
    """Duryodhana's Sovereign Kaurava Gada: imperial dark-bronze, deep crimson & burnished-gold
    flanged/spiked royal mace with a flared Naga-crest cobra crown finial and crimson silk grip wrap.
    Origin (0,0) = hand grip, up = -y."""
    ink = "#2a1d14"
    return (
        # Subtle imperial crimson-gold aura behind Naga-crest crown
        '<ellipse cx="0" cy="-214" rx="74" ry="86" fill="#d8a034" opacity="0.14" stroke="none"/>'
        # Spiked sovereign pommel & crimson silk tassel below grip
        f'<path d="M-4 94 Q-10 116 -14 128 M4 94 Q10 116 14 128" fill="none" stroke="#a82c24" stroke-width="4.5" stroke-linecap="round"/>'
        f'<path d="M-16 126 L-14 144 L-8 128 Z M8 128 L14 144 L16 126 Z" fill="#c83c30" stroke="{ink}" stroke-width="2.5" stroke-linejoin="round"/>'
        f'<path d="M-18 76 L0 104 L18 76 Z" fill="#d8a034" stroke="{ink}" stroke-width="5.5" stroke-linejoin="round"/>'
        f'<ellipse cx="0" cy="76" rx="20" ry="9" fill="#4c3424" stroke="{ink}" stroke-width="5"/>'
        # Reinforced dark-bronze shaft with burnished-gold spine
        f'<path d="M-13 72 L-15 -146 L15 -146 L13 72 Z" fill="#4c3424" stroke="{ink}" stroke-width="7"/>'
        f'<path d="M-6 68 L-7 -142" fill="none" stroke="#8a6042" stroke-width="5.2" opacity="0.72"/>'
        f'<path d="M5 68 L6 -142" fill="none" stroke="#d8a034" stroke-width="3.2" opacity="0.88"/>'
        # Crimson silk grip wrap around (0,0) with burnished-gold diagonal cross-lacing
        f'<rect x="-17" y="-44" width="34" height="88" rx="8" fill="#a82c24" stroke="{ink}" stroke-width="6"/>'
        '<path d="M-14 -32 L14 -14 M14 -32 L-14 -14 M-14 -8 L14 10 M14 -8 L-14 10 M-14 16 L14 34 M14 16 L-14 34" '
        'fill="none" stroke="#e8b848" stroke-width="3.4" stroke-linecap="round"/>'
        '<ellipse cx="0" cy="0" rx="19" ry="14" fill="#2a1d14" opacity="0.22" stroke="none"/>'
        # Upper & lower burnished-gold royal grip collars
        f'<rect x="-21" y="-52" width="42" height="14" rx="5" fill="#d8a034" stroke="{ink}" stroke-width="4.8"/>'
        f'<rect x="-21" y="38" width="42" height="14" rx="5" fill="#d8a034" stroke="{ink}" stroke-width="4.8"/>'
        '<path d="M-14 -45 H14 M-14 45 H14" fill="none" stroke="#f5dc8c" stroke-width="2.6" opacity="0.86"/>'
        # Naga-scale armored neck collar below mace head
        f'<path d="M-24 -128 Q0 -116 24 -128 L34 -154 Q0 -142 -34 -154 Z" fill="#c83c30" stroke="{ink}" stroke-width="5.5" stroke-linejoin="round"/>'
        f'<path d="M-28 -144 Q0 -132 28 -144" fill="none" stroke="#f2ca68" stroke-width="4"/>'
        # Protruding flanged/spiked bronze-gold royal war blades (left & right silhouette!)
        f'<path d="M-46 -248 L-74 -236 L-56 -214 L-78 -204 L-56 -192 L-72 -170 L-44 -164 Z" fill="#d8a034" stroke="{ink}" stroke-width="5.5" stroke-linejoin="round"/>'
        f'<path d="M46 -248 L74 -236 L56 -214 L78 -204 L56 -192 L72 -170 L44 -164 Z" fill="#b88224" stroke="{ink}" stroke-width="5.5" stroke-linejoin="round"/>'
        # Main imperial dark-bronze flanged mace head
        f'<path d="M-32 -148 C-60 -168 -64 -238 -34 -262 Q0 -276 34 -262 C64 -238 60 -168 32 -148 Z" fill="#4c3424" stroke="{ink}" stroke-width="7.5"/>'
        # Crimson recessed royal panels & raised burnished-gold vertical flanges
        f'<path d="M-24 -154 C-46 -174 -48 -234 -24 -256 L-8 -260 C-18 -230 -18 -178 -8 -150 Z" fill="#9c2820" stroke="{ink}" stroke-width="3.5"/>'
        f'<path d="M24 -154 C46 -174 48 -234 24 -256 L8 -260 C18 -230 18 -178 8 -150 Z" fill="#7c1e18" stroke="{ink}" stroke-width="3.5"/>'
        # Central raised burnished-gold imperial rib with war spikes
        f'<path d="M-11 -150 C-15 -186 -15 -224 -10 -262 L10 -262 C15 -224 15 -186 11 -150 Z" fill="#d8a034" stroke="{ink}" stroke-width="4.5"/>'
        f'<path d="M-4 -254 V-156" fill="none" stroke="#f6e09c" stroke-width="4.2" opacity="0.86"/>'
        # Equatorial studded bronze-gold imperial belt with conical studs
        f'<path d="M-54 -206 Q0 -192 54 -206" fill="none" stroke="{ink}" stroke-width="14"/>'
        f'<path d="M-52 -206 Q0 -192 52 -206" fill="none" stroke="#d8a034" stroke-width="8"/>'
        f'<circle cx="-34" cy="-201" r="5.5" fill="#f2ca68" stroke="{ink}" stroke-width="2.5"/>'
        f'<circle cx="0" cy="-198" r="7.2" fill="#c83c30" stroke="{ink}" stroke-width="2.8"/>'
        f'<circle cx="34" cy="-201" r="5.5" fill="#f2ca68" stroke="{ink}" stroke-width="2.5"/>'
        f'<circle cx="0" cy="-232" r="5.2" fill="#f2ca68" stroke="{ink}" stroke-width="2.4"/>'
        f'<circle cx="0" cy="-168" r="5.2" fill="#f2ca68" stroke="{ink}" stroke-width="2.4"/>'
        # Flared Naga-crest cobra crown finial atop the mace head!
        f'<path d="M-16 -262 C-34 -276 -36 -304 -18 -318 Q0 -330 18 -318 C36 -304 34 -276 16 -262 Z" fill="#d8a034" stroke="{ink}" stroke-width="6" stroke-linejoin="round"/>'
        f'<path d="M-10 -266 C-22 -278 -22 -298 -10 -310 Q0 -318 10 -310 C22 -298 22 -278 10 -266 Z" fill="#a82c24" stroke="#f2ca68" stroke-width="2.8"/>'
        # Cobra hood spectacle arcs & glowing ruby crown jewel
        f'<path d="M-12 -294 Q0 -286 12 -294 M-10 -282 Q0 -276 10 -282" fill="none" stroke="#f6e09c" stroke-width="2.5" stroke-linecap="round"/>'
        f'<path d="M-7 -318 L0 -336 L7 -318 Z" fill="#f2ca68" stroke="{ink}" stroke-width="3.5" stroke-linejoin="round"/>'
        f'<circle cx="0" cy="-302" r="5.2" fill="#e04234" stroke="{ink}" stroke-width="2.2"/>'
        f'<circle cx="-1.5" cy="-303.5" r="1.8" fill="#faf2dc" stroke="none"/>'
        + _glint(-38, -236, 6.0, "#faf2dc", 0.90)
        + _glint(0, -330, 5.5, "#f6e09c", 0.92)
    )


def bhima_gada(f):
    """Bhima's Vrikodara Lohagada: massive heavy hammered iron-terracotta & bronze titan mace
    with thick studded war ribs, colossal iron battering cap, and riveted war grip.
    Origin (0,0) = hand grip, up = -y."""
    ink = "#2a1d14"
    return (
        # Massive iron counterweight ball pommel below grip
        f'<circle cx="0" cy="86" r="22" fill="#5a423a" stroke="{ink}" stroke-width="6.5"/>'
        f'<path d="M-12 76 Q-6 70 4 72" fill="none" stroke="#9c7260" stroke-width="3.5" opacity="0.72"/>'
        f'<circle cx="0" cy="86" r="6" fill="#b88446" stroke="{ink}" stroke-width="2.5"/>'
        # Extra-thick reinforced titan iron-bronze shaft
        f'<path d="M-18 68 L-21 -140 L21 -140 L18 68 Z" fill="#5a423a" stroke="{ink}" stroke-width="7.5"/>'
        f'<path d="M-9 62 L-10 -134" fill="none" stroke="#9c6e58" stroke-width="6.5" opacity="0.65"/>'
        f'<path d="M8 62 L9 -134" fill="none" stroke="#3c2a26" stroke-width="5.5" opacity="0.58"/>'
        # Riveted heavy leather & bronze war grip at (0,0)
        f'<rect x="-21" y="-44" width="42" height="88" rx="9" fill="#6a3c24" stroke="{ink}" stroke-width="6.5"/>'
        '<path d="M-18 -26 H18 M-18 -8 H18 M-18 10 H18 M-18 28 H18" fill="none" stroke="#b88446" stroke-width="4.2"/>'
        '<ellipse cx="0" cy="0" rx="22" ry="15" fill="#2a1d14" opacity="0.24" stroke="none"/>'
        # Heavy forged bronze neck reinforcement bands with rivets
        f'<rect x="-28" y="-142" width="56" height="22" rx="6" fill="#b88446" stroke="{ink}" stroke-width="6"/>'
        f'<circle cx="-16" cy="-131" r="3.8" fill="#e6c078" stroke="{ink}" stroke-width="2"/>'
        f'<circle cx="0" cy="-131" r="3.8" fill="#e6c078" stroke="{ink}" stroke-width="2"/>'
        f'<circle cx="16" cy="-131" r="3.8" fill="#e6c078" stroke="{ink}" stroke-width="2"/>'
        # Colossal heavy hammered iron-terracotta titan mace head (broadest & heaviest!)
        f'<ellipse cx="0" cy="-212" rx="66" ry="74" fill="#6e4a3e" stroke="{ink}" stroke-width="8.5"/>'
        # Right-side forged iron core shadow & left hammered terracotta-iron warm sheen
        f'<path d="M12 -282 C52 -270 64 -240 62 -204 C60 -168 38 -144 8 -140 C34 -162 42 -246 12 -282 Z" fill="#3e2a24" opacity="0.55" stroke="none"/>'
        f'<path d="M-46 -248 C-56 -222 -54 -188 -38 -164" fill="none" stroke="#a66e54" stroke-width="9" opacity="0.68" stroke-linecap="round"/>'
        # Thick vertical hammered bronze-iron war ribs
        f'<path d="M-36 -276 C-56 -234 -56 -190 -36 -148" fill="none" stroke="{ink}" stroke-width="13" stroke-linecap="round"/>'
        f'<path d="M-36 -276 C-56 -234 -56 -190 -36 -148" fill="none" stroke="#b88446" stroke-width="7.2" stroke-linecap="round"/>'
        f'<path d="M36 -276 C56 -234 56 -190 36 -148" fill="none" stroke="{ink}" stroke-width="13" stroke-linecap="round"/>'
        f'<path d="M36 -276 C56 -234 56 -190 36 -148" fill="none" stroke="#9a6832" stroke-width="7.2" stroke-linecap="round"/>'
        f'<path d="M0 -284 V-142" fill="none" stroke="{ink}" stroke-width="14" stroke-linecap="round"/>'
        f'<path d="M0 -284 V-142" fill="none" stroke="#c89452" stroke-width="8.0" stroke-linecap="round"/>'
        # Thick heavy equatorial forged iron-bronze belt
        f'<path d="M-64 -212 Q0 -196 64 -212" fill="none" stroke="{ink}" stroke-width="16"/>'
        f'<path d="M-62 -212 Q0 -196 62 -212" fill="none" stroke="#b88446" stroke-width="9.5"/>'
        # Chunky pyramid war studs studded along the ribs & outer rim!
        + "".join(
            f'<polygon points="{sx},{sy - 8} {sx + 7},{sy} {sx},{sy + 8} {sx - 7},{sy}" '
            f'fill="#e2b870" stroke="{ink}" stroke-width="2.6" stroke-linejoin="round"/>'
            for sx, sy in (
                (-46, -242), (-52, -210), (-44, -176),
                (0, -252), (0, -206), (0, -166),
                (46, -242), (52, -210), (44, -176),
            )
        )
        # Hammered iron dimple texture specks
        + '<circle cx="-22" cy="-232" r="3.4" fill="#4c322a" opacity="0.55" stroke="none"/>'
        '<circle cx="-18" cy="-184" r="3.0" fill="#4c322a" opacity="0.55" stroke="none"/>'
        '<circle cx="22" cy="-226" r="3.6" fill="#3e2a24" opacity="0.60" stroke="none"/>'
        '<circle cx="20" cy="-178" r="3.2" fill="#3e2a24" opacity="0.60" stroke="none"/>'
        # Heavy blunt-spiked iron titan battering cap at top
        f'<path d="M-28 -278 L-16 -306 L0 -322 L16 -306 L28 -278 Q0 -286 -28 -278 Z" fill="#b88446" stroke="{ink}" stroke-width="6.5" stroke-linejoin="round"/>'
        f'<path d="M-10 -298 L0 -314 L10 -298" fill="none" stroke="#f2d698" stroke-width="3.2" opacity="0.82"/>'
        + _glint(-44, -252, 6.0, "#f5e6cc", 0.86)
    )


def kaumodaki(f):
    """Vishnu / Krishna's Kaumodaki Gada: radiant lotus-petalled golden celestial mace
    with layered sculpted lotus petals, warm-jade jewels, and a miniature chakra-lotus finial.
    Origin (0,0) = hand grip, up = -y."""
    ink = "#2a1d14"
    return (
        # Soft warm-gold celestial radiance behind the lotus mace head
        '<circle cx="0" cy="-214" r="82" fill="#f5d678" opacity="0.22" stroke="none"/>'
        '<circle cx="0" cy="-214" r="64" fill="#faf0cc" opacity="0.18" stroke="none"/>'
        # Sculpted lotus-bud golden pommel below grip
        f'<path d="M-14 70 Q0 108 14 70 Z" fill="#e8b842" stroke="{ink}" stroke-width="5.5" stroke-linejoin="round"/>'
        f'<circle cx="0" cy="72" r="10" fill="#f5d678" stroke="{ink}" stroke-width="4.5"/>'
        # Chased slender temple-gold celestial shaft
        f'<path d="M-11 66 L-13 -138 L13 -138 L11 66 Z" fill="#e2b03a" stroke="{ink}" stroke-width="6.5"/>'
        f'<path d="M-5 60 L-6 -132" fill="none" stroke="#faf0cc" stroke-width="4.5" opacity="0.86"/>'
        # Ornate lotus-filigree grip around (0,0) with warm-jade jewel studs
        f'<rect x="-15" y="-42" width="30" height="84" rx="8" fill="#f2ca5c" stroke="{ink}" stroke-width="5.5"/>'
        '<path d="M-11 -28 L0 -18 L11 -28 M-11 -4 L0 6 L11 -4 M-11 20 L0 30 L11 20" fill="none" stroke="#b87e1c" stroke-width="3.2"/>'
        f'<circle cx="0" cy="0" r="5.5" fill="#3f8268" stroke="{ink}" stroke-width="2.4"/>'
        '<ellipse cx="0" cy="0" rx="16" ry="12" fill="#2a1d14" opacity="0.16" stroke="none"/>'
        # Flared golden lotus-sepal collar cradling the mace head
        f'<path d="M-40 -148 Q-20 -122 0 -134 Q20 -122 40 -148 Q20 -164 0 -158 Q-20 -164 -40 -148 Z" fill="#e8b842" stroke="{ink}" stroke-width="5.5" stroke-linejoin="round"/>'
        # Outer blooming golden lotus-petal silhouette!
        f'<path d="M-24 -152 C-66 -166 -70 -226 -42 -258 C-26 -246 -20 -206 -24 -152 Z" fill="#e8b842" stroke="{ink}" stroke-width="6" stroke-linejoin="round"/>'
        f'<path d="M24 -152 C66 -166 70 -226 42 -258 C26 -246 20 -206 24 -152 Z" fill="#d49e2c" stroke="{ink}" stroke-width="6" stroke-linejoin="round"/>'
        # Inner luminous lotus-gold & rose-blush sculpted petal tiers
        f'<ellipse cx="0" cy="-212" rx="46" ry="60" fill="#f5d678" stroke="{ink}" stroke-width="7"/>'
        # Layered sculpted golden lotus petals wrapping the orb
        f'<path d="M-38 -182 Q-46 -222 -22 -260 Q-6 -234 -14 -176 Z" fill="#e8b842" stroke="{ink}" stroke-width="4.5" stroke-linejoin="round"/>'
        f'<path d="M38 -182 Q46 -222 22 -260 Q6 -234 14 -176 Z" fill="#dca430" stroke="{ink}" stroke-width="4.5" stroke-linejoin="round"/>'
        f'<path d="M0 -156 Q-24 -202 0 -270 Q24 -202 0 -156 Z" fill="#faf0cc" stroke="{ink}" stroke-width="4.8" stroke-linejoin="round"/>'
        # Delicate lotus-rose inner petal accents & warm-jade Kaustubha center jewel
        f'<path d="M0 -174 Q-13 -208 0 -248 Q13 -208 0 -174 Z" fill="#e68a94" opacity="0.58" stroke="none"/>'
        f'<polygon points="0,-226 11,-212 0,-198 -11,-212" fill="#3f8268" stroke="{ink}" stroke-width="2.8" stroke-linejoin="round"/>'
        f'<circle cx="-2" cy="-215" r="2.4" fill="#faf2dc" stroke="none"/>'
        # Upturned golden lotus crown petals & miniature spoked Sudarshana Chakra finial!
        f'<path d="M-24 -264 Q0 -294 24 -264 Q10 -272 0 -268 Q-10 -272 -24 -264 Z" fill="#f5d678" stroke="{ink}" stroke-width="4.8" stroke-linejoin="round"/>'
        f'<circle cx="0" cy="-302" r="18" fill="#e8b842" stroke="{ink}" stroke-width="5"/>'
        f'<circle cx="0" cy="-302" r="11" fill="#faf0cc" stroke="{ink}" stroke-width="2.6"/>'
        '<path d="M0 -318 V-286 M-16 -302 H16 M-11 -313 L11 -291 M11 -313 L-11 -291" stroke="#b87e1c" stroke-width="2.4"/>'
        f'<circle cx="0" cy="-302" r="5" fill="#3f8268" stroke="{ink}" stroke-width="2"/>'
        + _glint(-32, -240, 7.0, "#faf2dc", 0.94)
        + _glint(0, -322, 6.0, "#faf2dc", 0.94)
    )


def hanuman_gada(f):
    """Hanuman's Devotional War Mace: warm saffron-gold temple-fluted dome mace with
    a classic kalasha spire finial, sacred sindoor tilak, and fluttering saffron neck ribbon.
    Origin (0,0) = hand grip, up = -y."""
    ink = "#2a1d14"
    return (
        # Fluttering sacred saffron-vermilion devotional ribbon tied at the neck of the mace!
        f'<path d="M16 -136 Q52 -148 76 -124 Q58 -116 42 -124 Q64 -102 82 -86 Q56 -88 34 -106 Q20 -116 12 -128 Z" '
        f'fill="#d84c26" stroke="{ink}" stroke-width="5" stroke-linejoin="round"/>'
        '<path d="M24 -130 Q48 -134 66 -122 M28 -116 Q50 -106 70 -92" fill="none" stroke="#f5c654" stroke-width="2.8" opacity="0.86"/>'
        # Classic rounded temple-brass pommel below grip
        f'<circle cx="0" cy="84" r="16" fill="#e69628" stroke="{ink}" stroke-width="6"/>'
        f'<path d="M-8 78 Q0 72 8 78" fill="none" stroke="#faf0cc" stroke-width="3" opacity="0.8"/>'
        # Warm saffron-gold devotional shaft
        f'<path d="M-12 72 L-14 -140 L14 -140 L12 72 Z" fill="#e69628" stroke="{ink}" stroke-width="7"/>'
        f'<path d="M-5 66 L-6 -134" fill="none" stroke="#f7dc84" stroke-width="4.8" opacity="0.82"/>'
        # Saffron-vermilion devotional cloth grip wrap at (0,0)
        f'<rect x="-16" y="-42" width="32" height="84" rx="8" fill="#d84c26" stroke="{ink}" stroke-width="5.8"/>'
        '<path d="M-13 -28 H13 M-13 -10 H13 M-13 8 H13 M-13 26 H13" fill="none" stroke="#f5c654" stroke-width="3.6"/>'
        '<ellipse cx="0" cy="0" rx="17" ry="12" fill="#2a1d14" opacity="0.20" stroke="none"/>'
        # Sacred neck knot & temple-brass collar ring
        f'<rect x="-22" y="-146" width="44" height="16" rx="6" fill="#d84c26" stroke="{ink}" stroke-width="5"/>'
        '<path d="M-16 -138 H16" fill="none" stroke="#f7dc84" stroke-width="2.6"/>'
        # Classic warm saffron-gold temple-fluted melon-dome mace head
        f'<ellipse cx="0" cy="-212" rx="54" ry="66" fill="#f0ae34" stroke="{ink}" stroke-width="7.5"/>'
        # Warm 3D shading on right side & luminous sunlit saffron-gold highlight on left
        f'<path d="M12 -276 C44 -264 54 -236 52 -206 C50 -174 32 -152 8 -148 C30 -170 36 -244 12 -276 Z" fill="#c4741c" opacity="0.46" stroke="none"/>'
        f'<path d="M-36 -246 C-44 -222 -42 -190 -28 -166" fill="none" stroke="#faf0cc" stroke-width="7.5" opacity="0.78" stroke-linecap="round"/>'
        # Deep symmetrical temple-dome fluting ribs (iconic Hanuman Gada silhouette!)
        f'<path d="M-26 -272 C-42 -232 -42 -190 -26 -152" fill="none" stroke="#b66816" stroke-width="5.2" stroke-linecap="round"/>'
        f'<path d="M26 -272 C42 -232 42 -190 26 -152" fill="none" stroke="#a65c12" stroke-width="5.2" stroke-linecap="round"/>'
        f'<path d="M-11 -276 C-18 -234 -18 -188 -11 -148" fill="none" stroke="#c4741c" stroke-width="4.2" stroke-linecap="round"/>'
        f'<path d="M11 -276 C18 -234 18 -188 11 -148" fill="none" stroke="#b66816" stroke-width="4.2" stroke-linecap="round"/>'
        # Temple-gold scalloped equatorial band + sacred sindoor vermilion tilak on front flute!
        f'<path d="M-52 -212 Q0 -198 52 -212" fill="none" stroke="#c4741c" stroke-width="8"/>'
        f'<path d="M-50 -212 Q0 -198 50 -212" fill="none" stroke="#f7dc84" stroke-width="3.6"/>'
        # Vertical sacred Hanuman sindoor tilak mark
        f'<path d="M0 -238 Q-7 -220 0 -192 Q7 -220 0 -238 Z" fill="#d84c26" stroke="{ink}" stroke-width="2.4" stroke-linejoin="round"/>'
        '<circle cx="0" cy="-214" r="3.2" fill="#f7dc84" stroke="none"/>'
        # Classic tiered temple Kalasha spire finial at apex
        f'<ellipse cx="0" cy="-276" rx="22" ry="7" fill="#e69628" stroke="{ink}" stroke-width="4.5"/>'
        f'<path d="M-16 -278 Q-12 -298 0 -302 Q12 -298 16 -278 Z" fill="#f2b83e" stroke="{ink}" stroke-width="5"/>'
        f'<path d="M-7 -300 L0 -326 L7 -300 Z" fill="#f7dc84" stroke="{ink}" stroke-width="4.5" stroke-linejoin="round"/>'
        + _glint(-32, -242, 6.2, "#faf2dc", 0.92)
        + _glint(0, -322, 5.5, "#faf2dc", 0.92)
    )


# =========================================================================== UNIQUE MYTHOLOGICAL BOW PROPS

def _make_bow_prop(bow_name):
    """Create a propslib.PROPS-compatible renderer delegating to weapon_archery.render_celestial_bow
    with lazy import (zero circular import, 100% single-source-of-truth parity)."""
    def _render_bow(f):
        import weapon_archery
        return weapon_archery.render_celestial_bow(
            bow_name=bow_name, cx=0.0, cy=0.0, angle_deg=0.0,
            scale=1.0, draw_amt=0.0, facing=1, string_locked=False,
        )
    _render_bow.__name__ = bow_name
    _render_bow.__doc__ = f"Unique mythological bow prop '{bow_name}' (grip at (0,0), up = -y)."
    return _render_bow


gandiva = _make_bow_prop("gandiva")
vijaya = _make_bow_prop("vijaya")
kodanda = _make_bow_prop("kodanda")
sharnga = _make_bow_prop("sharnga")
pinaka = _make_bow_prop("pinaka")
gangeya_bow = _make_bow_prop("gangeya_bow")
bhishma_bow = _make_bow_prop("bhishma_bow")
acharya_bow = _make_bow_prop("acharya_bow")
drona_bow = _make_bow_prop("drona_bow")
raudra_bow = _make_bow_prop("raudra_bow")
abhimanyu_bow = _make_bow_prop("abhimanyu_bow")
shweta_bow = _make_bow_prop("shweta_bow")
uttara_bow = _make_bow_prop("uttara_bow")


PROPS = {
    # Everyday props
    "plate": plate,
    "glass": glass,
    "book": book,
    "phone": phone,
    "umbrella": umbrella,
    "bat": bat,
    "ladle": ladle,
    "bag": bag,
    # 10 Indian mythological & devotional props
    "kamandalu": kamandalu,
    "palm_manuscript": palm_manuscript,
    "japa_mala": japa_mala,
    "aarti_thali": aarti_thali,
    "shankha_conch": shankha_conch,
    "veena": veena,
    "bansuri": bansuri,
    "kalasha": kalasha,
    "damaru_prop": damaru_prop,
    "lotus_bloom": lotus_bloom,
    "nagapasha": nagapasha,
    # 4 Unique Mythological Gadas (Maces)
    "duryodhana_gada": duryodhana_gada,
    "bhima_gada": bhima_gada,
    "kaumodaki": kaumodaki,
    "hanuman_gada": hanuman_gada,
    # 10 Unique Mythological Bows (+ warrior aliases)
    "gandiva": gandiva,
    "vijaya": vijaya,
    "kodanda": kodanda,
    "sharnga": sharnga,
    "pinaka": pinaka,
    "gangeya_bow": gangeya_bow,
    "bhishma_bow": bhishma_bow,
    "acharya_bow": acharya_bow,
    "drona_bow": drona_bow,
    "raudra_bow": raudra_bow,
    "abhimanyu_bow": abhimanyu_bow,
    "shweta_bow": shweta_bow,
    "uttara_bow": uttara_bow,
}
