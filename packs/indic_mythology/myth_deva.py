"""myth_deva.py: the devas who lose their offices to Shumbha and Nishumbha (Devi Mahatmya ch.5): Indra, Surya, Chandra, Agni, Vayu, Varuna, Kubera, Yama.
Same builder idea as myth_shakti.py: deva_base(uid, spec) + SPECS; auras and shared props come from myth_shakti. python3 myth_deva.py <outdir> -> deva_elements.svg
Supports multi-view pass-through: view="front"|"three_quarter"|"side" and facing=1|-1 (defaults to front, 1),
plus universal canon_pose_hook (pose_dict, front_pose, front_pose_phase, arm_swings, hide_hand_weapon, blink, viseme)
and multi_arm_combat (combat_combo, combat_phase), plus first-class `unarmed=False` support.
v28.0.0 polish: golden celestial gorget/shoulder armor, richer silk sash folds, and warm solar/Vedic rim highlights across front, 3/4, and side views.
v82.0.0 Track C Vedic Devas Side & 3/4 Facial, Armour & Regalia Parity: all 10 Vedic Devas (indra, surya, chandra, agni, varuna, vayu, yama, kubera, kama, brihaspati) upgraded to v80 royal armour/regalia richness across front, 3/4, and side: flush crown seating with two-tier warm-plum brow shadows, perspective-aligned tilaks/solar-disc/third-eye marks, expressive lashed eyes with warm-ivory glints, ornate Makara-Kundala earrings, crisp Agni/Yama/Brihaspati/Varuna beard & mustache contours, gilded royal Kavacha chest filigree for Indra/Surya/Yama, 3-strand yajnopavita, ornate oddiyanam kamarbandh with mekhala festoons, korvai-bordered pitambara/dhoti pleats, stacked keyura armlets & triple kankana bangles, and fuller billowing uttariya scarves.
v66.0.0 Track C side & 3/4 facial & sacred regalia fidelity: sculpted upper-lash rims & twin warm-ivory eye catchlights, perspective-wrapped forehead tilaks, flush two-tier warm-plum crown brow-cast shadows, single earlobe-anchored ornate Makara-Kundalas (zero double-earrings), 3-strand curved yajnopavita, layered Kanthi+Hara+Ratna-Hara necklaces, ornate kamarbandh with mekhala festoons, curved pleated dhoti hems, dynamic arm-aligned curved Keyura armlets & triple Kankana bangles, seated Nupura anklets, and billowing uttariya scarves.
v41.0.0 side & 3/4 parity upgrade: seated mukuta diadem/brow-band & plumes, Surya/Chandra aligned inner nimbus, ornate makara-kundala earrings, Agni/Yama fierce brow & mustache clarity, triple-strand curved diagonal yajnopavita, layered gold hara & floral/rudraksha garlands, billowing uttariya shoulder scarves, crisp layered pitambara pleats, kamarbandh tassels, and nupura anklets across side & 3/4 views.
Research (Matsya Purana ch.260-261, Agni Purana ch.51, Vishnudharmottara, dikpala sculpture of Nalanda / Bhubaneswar / Pattadakal): Indra - thunderbolt (vajra) and blue lotus, elephant Airavata;
Agni - rosary and water pot / spear / flames, ram or goat; Yama - staff and noose, buffalo; Varuna - noose, sea-monster (makara) or fish; Vayu - banner / flag, gazelle; Kubera - mace and money pot, plump;
Surya - lotus in each hand, radiant disc, chariot of seven horses; Chandra - crescent, white skin, antelope."""
import sys, os, math
import crayon_human as ch
from crayon_human import Figure, Arm, scene, PROPS, GOLD, GOLD_D, RED, _q
from myth_gods import mix
import myth_devi as md
import myth_shakti as sh
INK = md.INK

def _flip(F, svg):
    if not svg:
        return ""
    if getattr(F, "facing", 1) < 0 and getattr(F, "view", "front") != "front":
        return f'<g transform="translate(1080 0) scale(-1 1)">{svg}</g>'
    return svg

def _norm_view(v):
    vn = str(v or "front").lower().strip().replace("-", "_").replace("/", "_")
    if vn in ("3_4", "three_quarter", "34", "tq"):
        return "three_quarter"
    if vn in ("side", "profile"):
        return "side"
    return "front"

def _nonfront_jewelry(v, front_j):
    """Strip base crayon_human earrings/armlets/bangles in 3/4 and side views so single earlobe-anchored
    Makara-Kundalas, curved Keyura armlets, and stacked Kankana bangles render cleanly with zero double-earrings or overlap."""
    if _norm_view(v) == "front":
        return front_j
    return tuple(j for j in front_j if j not in ("earrings", "armlets", "bangles"))


def _apply_combat_combo(base_arms, combat_combo, combat_phase, view, facing, build=1.0):
    """Apply multi_arm_combat.apply_all_weapon_combat when combat_combo is requested."""
    if combat_combo is None:
        return base_arms, []
    try:
        import multi_arm_combat as _mac
        sw = 148.0 * float(build or 1.0)
        new_arms, fx_list = _mac.apply_all_weapon_combat(
            base_arms,
            combo=combat_combo,
            phase=0.5 if combat_phase is None else float(combat_phase),
            view=view or "front",
            facing=facing,
            sw=sw,
        )
        return new_arms, fx_list
    except Exception:
        return base_arms, []

def _deva_gem(x, y, r=7.5, col=RED, rim=GOLD):
    return (f'<circle cx="{x}" cy="{y}" r="{r + 2.6:.1f}" fill="{rim}" stroke="#2a1d3a" stroke-width="2.6"/>'
            f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="{col}" stroke="#2a1d3a" stroke-width="2.2"/>'
            f'<circle cx="{x - r * 0.32:.1f}" cy="{y - r * 0.32:.1f}" r="{max(1.8, r * 0.32):.1f}" fill="#f7e9c6" stroke="none"/>')

def _deva_tassel(x, y, col="#c0392b", n=5, ln=46):
    s = "".join(
        f'<path d="M{x} {y} Q{x + (i - (n - 1) / 2) * 14:.1f} {y + ln * .52:.1f} {x + (i - (n - 1) / 2) * 10:.1f} {y + ln:.1f}" fill="none" stroke="{col}" stroke-width="4.4" stroke-linecap="round"/>'
        for i in range(n)
    )
    s += (f'<path d="M{x - 9} {y + 10} Q{x} {y - 2} {x + 9} {y + 10} Q{x} {y + 14} {x - 9} {y + 10} Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="2.8"/>'
          f'<circle cx="{x}" cy="{y}" r="6" fill="{GOLD}" stroke="#2a1d3a" stroke-width="2.8"/>'
          f'<circle cx="{x - 2}" cy="{y - 2}" r="2" fill="#f7e9c6" stroke="none"/>')
    return s

def indra_vajra(f):
    """Indra's museum-grade celestial Vajra: double-ended 4-prong gilded thunderbolt with diamond spear cores, lotus hub, sapphire/ruby collars & warm-ivory bevel glints."""
    def _prong_end(sign):
        # sign = -1 for upper end, +1 for lower end
        y_hub = sign * 58
        y_mid = sign * 150
        y_tip = sign * 246
        y_claw_out = sign * 146
        y_claw_in = sign * 222
        return (
            # Subtle celestial lightning shimmer behind prongs
            f'<ellipse cx="0" cy="{sign * 152}" rx="56" ry="86" fill="#f5d88c" opacity=".18" stroke="none"/>'
            # Outer sculpted twin curving lightning prongs (lit + shaded bevel)
            f'<path d="M-24 {y_hub} C-68 {y_hub + sign * 36} -76 {y_claw_out} -22 {y_claw_in} C-44 {y_claw_out + sign * 12} -44 {y_hub + sign * 42} -12 {y_hub + sign * 8} Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="6"/>'
            f'<path d="M24 {y_hub} C68 {y_hub + sign * 36} 76 {y_claw_out} 22 {y_claw_in} C44 {y_claw_out + sign * 12} 44 {y_hub + sign * 42} 12 {y_hub + sign * 8} Z" fill="#c49430" stroke="#2a1d3a" stroke-width="6"/>'
            f'<path d="M-24 {y_hub + sign * 12} C-58 {y_hub + sign * 44} -62 {y_claw_out} -24 {y_claw_in - sign * 8}" fill="none" stroke="#f7e9c6" stroke-width="3.6" opacity=".9"/>'
            # Inner secondary prongs
            f'<path d="M-14 {y_hub + sign * 6} C-38 {y_mid} -36 {y_claw_in - sign * 18} -12 {y_claw_in - sign * 2} C-22 {y_mid + sign * 8} -20 {y_hub + sign * 34} -6 {y_hub + sign * 12} Z" fill="#e8c05c" stroke="#2a1d3a" stroke-width="4.5"/>'
            f'<path d="M14 {y_hub + sign * 6} C38 {y_mid} 36 {y_claw_in - sign * 18} 12 {y_claw_in - sign * 2} C22 {y_mid + sign * 8} 20 {y_hub + sign * 34} 6 {y_hub + sign * 12} Z" fill="#b48426" stroke="#2a1d3a" stroke-width="4.5"/>'
            # Central diamond-faceted thunderbolt spearhead
            f'<path d="M-16 {y_hub + sign * 4} L0 {y_tip} L16 {y_hub + sign * 4} Z" fill="#e8c86a" stroke="#2a1d3a" stroke-width="5.5"/>'
            f'<path d="M0 {y_hub + sign * 4} L0 {y_tip} L15 {y_hub + sign * 4} Z" fill="#a87620" opacity=".48" stroke="none"/>'
            f'<path d="M-8 {y_hub + sign * 22} L-1 {y_tip - sign * 16}" fill="none" stroke="#f7e9c6" stroke-width="3.8" opacity=".92"/>'
            # Lotus petal collar at prong base
            + "".join(
                f'<path d="M{xx - 10} {y_hub} Q{xx} {y_hub + sign * 22} {xx + 10} {y_hub} Z" fill="#f0d07a" stroke="#2a1d3a" stroke-width="2.6"/>'
                for xx in (-18, 0, 18)
            )
            # Warm golden lightning crackle arcs
            + f'<path d="M-56 {y_claw_out} L-72 {y_claw_out + sign * 18} L-58 {y_claw_out + sign * 34} M56 {y_claw_out} L72 {y_claw_out + sign * 18} L58 {y_claw_out + sign * 34}" fill="none" stroke="#f7e9c6" stroke-width="3.2" stroke-linecap="round" opacity=".88"/>'
        )
    s = _prong_end(-1) + _prong_end(1)
    # Sculpted central grip seated cleanly at y=0 with twin lotus rings & sapphire/ruby gems
    s += (
        f'<rect x="-14" y="-56" width="28" height="112" rx="8" fill="#6a241e" stroke="#2a1d3a" stroke-width="6"/>'
        + "".join(f'<path d="M-13 {y} L13 {y + 14} M13 {y} L-13 {y + 14}" stroke="{GOLD}" stroke-width="3.6" opacity=".9"/>' for y in (-44, -22, 0, 22))
        + f'<rect x="-26" y="-64" width="52" height="18" rx="6" fill="{GOLD}" stroke="#2a1d3a" stroke-width="5"/>'
        + f'<rect x="-26" y="46" width="52" height="18" rx="6" fill="{GOLD}" stroke="#2a1d3a" stroke-width="5"/>'
        + f'<path d="M-22 -58 H22 M-22 52 H22" stroke="#f7e9c6" stroke-width="2.6" opacity=".88"/>'
        + _deva_gem(0, -55, 7.0, "#4a7ec4")
        + _deva_gem(0, 55, 7.0, "#4a7ec4")
        + _deva_gem(0, 0, 8.5, RED)
    )
    return s

def indra_ankusha(f):
    """Indra's royal elephant-goad (Ankusha): fluted mahogany-and-gold shaft, lotus socket with sapphire gem, Damascus-bevel spear & curved hook with warm-ivory edge gleam."""
    s = (
        '<rect x="-9" y="-230" width="18" height="350" rx="5" fill="#5e3220" stroke="#2a1d3a" stroke-width="6.5"/>'
        '<path d="M-3 -222 V112" stroke="#9e623c" stroke-width="3.8" opacity=".78"/>'
        + "".join(
            f'<rect x="-13" y="{y}" width="26" height="14" rx="4" fill="{GOLD}" stroke="#2a1d3a" stroke-width="4"/>'
            f'<path d="M-10 {y + 4} H10" stroke="#f7e9c6" stroke-width="2.2" opacity=".85"/>'
            for y in (-180, -80, 40, 108)
        )
        # Forged Damascus spear tip
        + '<path d="M-14 -230 Q-18 -296 0 -362 Q18 -296 14 -230 Z" fill="#cfd6e6" stroke="#2a1d3a" stroke-width="6.5"/>'
        + '<path d="M0 -232 V-356 Q15 -296 12 -232 Z" fill="#7c88a6" opacity=".42" stroke="none"/>'
        + '<path d="M-7 -242 Q-9 -296 -1 -348" fill="none" stroke="#f7e9c6" stroke-width="3.6" opacity=".94"/>'
        # Curved Damascus goad hook
        + '<path d="M10 -256 C78 -270 112 -226 98 -164 C86 -178 72 -184 56 -178 C66 -208 54 -226 10 -224 Z" fill="#cfd6e6" stroke="#2a1d3a" stroke-width="6"/>'
        + '<path d="M16 -248 C70 -258 96 -222 88 -178" fill="none" stroke="#f7e9c6" stroke-width="3.6" opacity=".92"/>'
        # Lotus socket collar with sapphire cabochon & crimson tassel
        + f'<path d="M-24 -222 Q-20 -248 0 -248 Q20 -248 24 -222 Q0 -212 -24 -222 Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="5"/>'
        + _deva_gem(0, -232, 7.5, "#4a7ec4")
        + _deva_tassel(-10, -172, "#c0392b", 4, 42)
        + f'<path d="M-10 120 L0 154 L10 120 Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="4.5"/>'
    )
    return s

def agni_shakti(f):
    """Agni's blazing flame-spear (Vahni-Shakti): fluted bronze-gold shaft, lotus collar with ruby cabochon, Damascus leaf-blade wreathed in 3-tier sculpted flames."""
    s = (
        '<ellipse cx="0" cy="-350" rx="68" ry="118" fill="#f0a838" opacity=".22" stroke="none"/>'
        '<rect x="-9" y="-250" width="18" height="380" rx="5" fill="#6a2818" stroke="#2a1d3a" stroke-width="6.5"/>'
        '<path d="M-3 -242 V122" stroke="#b85a32" stroke-width="3.6" opacity=".78"/>'
        + "".join(
            f'<rect x="-13" y="{y}" width="26" height="14" rx="4" fill="{GOLD}" stroke="#2a1d3a" stroke-width="4"/>'
            f'<path d="M-10 {y + 4} H10" stroke="#f7e9c6" stroke-width="2.2" opacity=".88"/>'
            for y in (-220, -110, 20, 114)
        )
        # Sculpted outer crimson-orange flame halo tongues
        + '<path d="M-24 -248 C-74 -304 -62 -384 -18 -424 C-26 -372 -12 -356 0 -470 C16 -356 28 -372 22 -424 C66 -384 74 -304 24 -248 Z" fill="#d95224" stroke="#2a1d3a" stroke-width="5.5"/>'
        # Mid golden-amber flame layer
        + '<path d="M-18 -252 C-48 -296 -42 -354 -10 -386 C-12 -346 -2 -334 0 -430 C6 -334 14 -346 12 -386 C44 -354 48 -296 18 -252 Z" fill="#f0a430" stroke="#2a1d3a" stroke-width="3.5"/>'
        # Forged gold-inlaid spear core
        + '<path d="M-18 -250 Q-22 -334 0 -414 Q22 -334 18 -250 Z" fill="#e8c05c" stroke="#2a1d3a" stroke-width="5"/>'
        + '<path d="M0 -252 V-408 Q18 -334 14 -252 Z" fill="#b47820" opacity=".42" stroke="none"/>'
        + '<path d="M-6 -264 Q-8 -330 -1 -398" fill="none" stroke="#f7e9c6" stroke-width="4" opacity=".95"/>'
        # Lotus socket collar + ruby cabochon + saffron tassel + butt spike
        + f'<path d="M-26 -244 Q-22 -272 0 -272 Q22 -272 26 -244 Q0 -234 -26 -244 Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="5"/>'
        + "".join(f'<path d="M{xx - 8} -244 Q{xx} -264 {xx + 8} -244 Z" fill="#f2d68a" stroke="#2a1d3a" stroke-width="2.4"/>' for xx in (-14, 0, 14))
        + _deva_gem(0, -254, 7.5, RED)
        + _deva_tassel(0, -206, "#e86824", 5, 48)
        + f'<path d="M-10 130 L0 166 L10 130 Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="4.8"/>'
    )
    return s

def varuna_pasha(f):
    """Varuna's celestial Nagapasha: braided gold-emerald serpent noose with sculpted hooded Naga head, ruby eyes, golden crown crest & scale-hatched coils."""
    s = (
        # Coiled braided golden-emerald serpent noose loops
        '<ellipse cx="0" cy="-148" rx="68" ry="96" fill="none" stroke="#2a1d3a" stroke-width="19"/>'
        '<ellipse cx="0" cy="-148" rx="68" ry="96" fill="none" stroke="#3c826e" stroke-width="11"/>'
        '<ellipse cx="0" cy="-148" rx="68" ry="96" fill="none" stroke="#e8c05c" stroke-width="4.5" stroke-dasharray="14 10"/>'
        '<ellipse cx="-4" cy="-152" rx="54" ry="78" fill="none" stroke="#2a1d3a" stroke-width="14"/>'
        '<ellipse cx="-4" cy="-152" rx="54" ry="78" fill="none" stroke="#529e88" stroke-width="7.5"/>'
        '<path d="M-54 -208 Q-24 -244 18 -238" fill="none" stroke="#f7e9c6" stroke-width="3.2" opacity=".88"/>'
        # Sculpted hooded Naga serpent head crowning the loop
        '<path d="M-36 -236 C-56 -272 -32 -316 0 -322 C32 -316 56 -272 36 -236 C20 -224 -20 -224 -36 -236 Z" fill="#327260" stroke="#2a1d3a" stroke-width="5.5"/>'
        '<path d="M-24 -244 C-36 -272 -18 -302 0 -306 C18 -302 36 -272 24 -244 Z" fill="#5aa890" stroke="#2a1d3a" stroke-width="3.2"/>'
        '<path d="M-18 -256 Q0 -266 18 -256 M-16 -274 Q0 -282 16 -274" fill="none" stroke="#e8c05c" stroke-width="3" opacity=".88"/>'
        '<path d="M-16 -260 Q-18 -294 0 -298 Q18 -294 16 -260 Q0 -248 -16 -260 Z" fill="#3c826e" stroke="#2a1d3a" stroke-width="4"/>'
        '<circle cx="-8" cy="-276" r="4.2" fill="#e84030" stroke="#2a1d3a" stroke-width="1.5"/>'
        '<circle cx="8" cy="-276" r="4.2" fill="#e84030" stroke="#2a1d3a" stroke-width="1.5"/>'
        + _deva_gem(0, -296, 5.2, RED)
        # Braided gold grip collar seated cleanly at y=0 + hanging rope tail
        + f'<rect x="-14" y="-58" width="28" height="106" rx="7" fill="{GOLD}" stroke="#2a1d3a" stroke-width="5.5"/>'
        + "".join(f'<path d="M-12 {y} L12 {y + 14}" stroke="#8a5c18" stroke-width="3.6"/>' for y in (-48, -28, -8, 12, 32))
        + _deva_gem(0, -48, 6.2, "#4a7ec4")
        + '<path d="M0 48 Q26 88 8 130 Q-10 156 12 178" fill="none" stroke="#2a1d3a" stroke-width="14" stroke-linecap="round"/>'
        + '<path d="M0 48 Q26 88 8 130 Q-10 156 12 178" fill="none" stroke="#e8c05c" stroke-width="7.5" stroke-linecap="round"/>'
    )
    return s

def yama_pasha(f):
    """Yama's Kala-Pasha: dark-iron and gilded crimson fate-noose with horned skull-clasp knot & braided coils."""
    s = (
        '<ellipse cx="0" cy="-148" rx="66" ry="92" fill="none" stroke="#2a1d3a" stroke-width="18"/>'
        '<ellipse cx="0" cy="-148" rx="66" ry="92" fill="none" stroke="#8a2824" stroke-width="10"/>'
        '<ellipse cx="0" cy="-148" rx="66" ry="92" fill="none" stroke="#d8a848" stroke-width="4" stroke-dasharray="12 10"/>'
        '<ellipse cx="4" cy="-152" rx="50" ry="74" fill="none" stroke="#2a1d3a" stroke-width="13"/>'
        '<ellipse cx="4" cy="-152" rx="50" ry="74" fill="none" stroke="#5a5e72" stroke-width="7"/>'
        '<path d="M-50 -204 Q-16 -238 22 -232" fill="none" stroke="#f7e9c6" stroke-width="3" opacity=".85"/>'
        # Skull clasp knot
        + f'<rect x="-14" y="-58" width="28" height="106" rx="7" fill="#4a4e60" stroke="#2a1d3a" stroke-width="5.5"/>'
        + "".join(f'<path d="M-13 {y} H13" stroke="{GOLD}" stroke-width="5"/>' for y in (-42, -14, 14, 42))
        + '<path d="M-22 -64 Q-24 -94 0 -98 Q24 -94 22 -64 Q12 -52 0 -52 Q-12 -52 -22 -64 Z" fill="#f2ead4" stroke="#2a1d3a" stroke-width="4.5"/>'
        + '<circle cx="-8" cy="-76" r="4.5" fill="#2a1d3a" stroke="none"/><circle cx="8" cy="-76" r="4.5" fill="#2a1d3a" stroke="none"/>'
        + _deva_gem(0, -90, 4.8, RED)
        + '<path d="M0 48 Q-24 88 -6 130 Q12 158 -8 178" fill="none" stroke="#2a1d3a" stroke-width="13" stroke-linecap="round"/>'
        + '<path d="M0 48 Q-24 88 -6 130 Q12 158 -8 178" fill="none" stroke="#a8322a" stroke-width="7" stroke-linecap="round"/>'
    )
    return s

def surya_padma(f):
    """Surya's radiant golden solar lotus: gilded stem, multi-layered lotus petals with warm-ivory rim gleam & solar rays."""
    rays = "".join(
        f'<path d="M{34 * math.cos(math.radians(a)):.1f} {-138 + 34 * math.sin(math.radians(a)):.1f} L{54 * math.cos(math.radians(a)):.1f} {-138 + 54 * math.sin(math.radians(a)):.1f}" stroke="#f2c64c" stroke-width="3.6" stroke-linecap="round" opacity=".82"/>'
        for a in range(0, 360, 30)
    )
    return (
        '<circle cx="0" cy="-138" r="58" fill="#f5d276" opacity=".24" stroke="none"/>'
        + rays
        + '<path d="M-6 88 Q-10 -20 -4 -102 L4 -102 Q10 -20 6 88 Z" fill="#8a6c28" stroke="#2a1d3a" stroke-width="5"/>'
        + '<path d="M-2 78 V-96" stroke="#f2d68a" stroke-width="2.6" opacity=".85"/>'
        + '<path d="M-44 -116 Q-58 -164 -20 -178 Q-10 -144 -14 -112 Z" fill="#d96844" stroke="#2a1d3a" stroke-width="4.5"/>'
        + '<path d="M44 -116 Q58 -164 20 -178 Q10 -144 14 -112 Z" fill="#c44e32" stroke="#2a1d3a" stroke-width="4.5"/>'
        + '<path d="M-30 -112 Q-38 -174 0 -196 Q38 -174 30 -112 Z" fill="#f09458" stroke="#2a1d3a" stroke-width="5"/>'
        + '<path d="M-16 -112 Q-20 -164 0 -184 Q20 -164 16 -112 Z" fill="#f6c478" stroke="#2a1d3a" stroke-width="3.8"/>'
        + '<path d="M-16 -130 Q-14 -164 -2 -180" fill="none" stroke="#f7e9c6" stroke-width="3.2" opacity=".92"/>'
        + f'<path d="M-22 -106 Q0 -122 22 -106 Q0 -94 -22 -106 Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="4"/>'
        + _deva_gem(0, -142, 6.2, RED)
    )

def danda(f):
    """Yama's museum-grade Kāla-daṇḍa mace-staff: fluted iron-and-ebony shaft with gold damascene collars, sculpted horned ivory skull finial with gilded lotus brow & ruby bindu, crimson silk tassel."""
    return (
        '<rect x="-11" y="-310" width="22" height="448" rx="6" fill="#3a282c" stroke="#2a1d3a" stroke-width="7.5"/>'
        '<path d="M-4 -300 V128" stroke="#78585e" stroke-width="4.5" opacity=".78"/>'
        + "".join(
            f'<rect x="-15" y="{y - 7}" width="30" height="14" rx="4" fill="{GOLD}" stroke="#2a1d3a" stroke-width="4"/>'
            f'<path d="M-11 {y - 3} H11" stroke="#f7e9c6" stroke-width="2.4" opacity=".88"/>'
            for y in (-232, -148, -64, 24, 114)
        )
        # Sculpted lotus-petal neck collar under skull
        + f'<path d="M-28 -286 Q-24 -308 0 -308 Q24 -308 28 -286 Q0 -274 -28 -286 Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="5"/>'
        + "".join(f'<path d="M{xx - 9} -286 Q{xx} -306 {xx + 9} -286 Z" fill="#f0d07a" stroke="#2a1d3a" stroke-width="2.4"/>' for xx in (-16, 0, 16))
        # Sweeping ribbed buffalo horns with warm-ivory rim highlights
        + '<path d="M-34 -356 Q-72 -396 -52 -434 Q-30 -408 -20 -366 Z M34 -356 Q72 -396 52 -434 Q30 -408 20 -366 Z" fill="#5c4448" stroke="#2a1d3a" stroke-width="5.5"/>'
        + '<path d="M-42 -374 Q-60 -402 -48 -424 M42 -374 Q60 -402 48 -424" fill="none" stroke="#f7e9c6" stroke-width="3" opacity=".82"/>'
        # Sculpted shaded ivory skull finial
        + '<path d="M-40 -318 Q-44 -380 0 -390 Q44 -380 40 -318 Q28 -290 0 -290 Q-28 -290 -40 -318 Z" fill="#f2ead4" stroke="#2a1d3a" stroke-width="6.5"/>'
        + '<path d="M4 -388 Q40 -378 36 -320 Q24 -294 0 -292 Z" fill="#cbbda0" opacity=".45" stroke="none"/>'
        + '<path d="M-32 -346 Q-32 -374 -6 -382" fill="none" stroke="#faf5e6" stroke-width="3.6" opacity=".92"/>'
        + f'<path d="M-38 -358 Q0 -372 38 -358" fill="none" stroke="{GOLD}" stroke-width="8"/>'
        + _deva_gem(0, -365, 6.2, RED)
        + '<ellipse cx="-15" cy="-340" rx="9.5" ry="10.5" fill="#2a1d3a" stroke="none"/><ellipse cx="15" cy="-340" rx="9.5" ry="10.5" fill="#2a1d3a" stroke="none"/>'
        + '<circle cx="-15" cy="-340" r="3.4" fill="#e8602a" stroke="none"/><circle cx="15" cy="-340" r="3.4" fill="#e8602a" stroke="none"/>'
        + '<path d="M0 -326 L-5.5 -315 H5.5 Z" fill="#2a1d3a" stroke="none"/><path d="M-14 -306 h28 M-7 -311 v10 M0 -311 v10 M7 -311 v10" stroke="#2a1d3a" stroke-width="3.8"/>'
        # Layered crimson silk tassel & forged iron butt-spike
        + _deva_tassel(12, -264, "#c0392b", 5, 56)
        + '<path d="M-11 138 L0 176 L11 138 Z" fill="#8a8fa2" stroke="#2a1d3a" stroke-width="5"/>'
        + '<path d="M-5 140 L-1 168" stroke="#f7e9c6" stroke-width="2.5" opacity=".88"/>'
    )

def dhvaja(f):
    """Vayu's museum-grade wind-swept banner: fluted gold-banded staff, Damascus spear finial, swallow-tail sage-emerald pennant with gold brocade border & wind-swirl motif."""
    return (
        '<rect x="-7" y="-388" width="14" height="516" rx="4" fill="#7a4c26" stroke="#2a1d3a" stroke-width="6"/>'
        '<path d="M-2 -378 V120" stroke="#c89458" stroke-width="3.2" opacity=".78"/>'
        + "".join(f'<rect x="-10" y="{y}" width="20" height="10" rx="3" fill="{GOLD}" stroke="#2a1d3a" stroke-width="3.5"/>' for y in (-374, -296, -120, 114))
        # Forged gold-and-steel spear finial
        + '<path d="M-11 -388 L0 -448 L11 -388 Z" fill="#cfd6e6" stroke="#2a1d3a" stroke-width="5"/>'
        + '<path d="M-4 -392 L-1 -438" stroke="#f7e9c6" stroke-width="2.8" opacity=".92"/>'
        + _deva_gem(0, -384, 6.2, "#2f8f6a")
        # Swallow-tail wind banner streaming outward to the left
        + '<path d="M-7 -374 Q-78 -396 -144 -360 Q-188 -342 -232 -374 L-198 -334 L-234 -290 Q-176 -314 -130 -294 Q-70 -266 -7 -302 Z" fill="#5e9c8c" stroke="#2a1d3a" stroke-width="6.5"/>'
        + '<path d="M-7 -334 Q-74 -318 -134 -334 Q-172 -344 -204 -334 L-230 -294 Q-174 -314 -130 -296 Q-70 -270 -7 -304 Z" fill="#467c6e" opacity=".45" stroke="none"/>'
        + f'<path d="M-10 -367 Q-78 -386 -142 -354 Q-182 -338 -216 -362" fill="none" stroke="{GOLD}" stroke-width="5.5" opacity=".95"/>'
        + f'<path d="M-10 -308 Q-70 -276 -128 -300 Q-170 -318 -216 -298" fill="none" stroke="{GOLD}" stroke-width="5" opacity=".9"/>'
        + '<path d="M-36 -336 Q-62 -352 -86 -334 Q-112 -316 -140 -334 M-52 -318 Q-78 -330 -106 -316" fill="none" stroke="#f4f2e2" stroke-width="4.8" opacity=".9"/>'
        + _deva_tassel(-7, -296, "#e8c05c", 4, 44)
        + f'<path d="M-10 128 L0 162 L10 128 Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="4.8"/>'
    )

def agni_jvala(f):
    """Agni's museum-grade lotus-chased brass brazier held on the palm: warm glow halo, sculpted lotus-petal bowl with ruby cabochon, 3-tier licking flame tongues & sparks."""
    return (
        '<circle cx="0" cy="-112" r="84" fill="#f0a838" opacity=".24" stroke="none"/>'
        '<circle cx="0" cy="-104" r="52" fill="#f6d888" opacity=".32" stroke="none"/>'
        # Sculpted lotus-chased brass fire bowl
        '<path d="M-58 -40 Q-54 12 0 16 Q54 12 58 -40 Z" fill="#c98a3a" stroke="#2a1d3a" stroke-width="7"/>'
        '<path d="M0 -40 Q50 -40 54 -40 Q50 10 0 14 Z" fill="#9a6220" opacity=".42" stroke="none"/>'
        + "".join(f'<path d="M{xx - 14} -36 Q{xx} -4 {xx + 14} -36 Z" fill="#e8c05c" stroke="#2a1d3a" stroke-width="2.6"/>' for xx in (-32, -10, 12, 34))
        + '<path d="M-44 -32 Q-38 -2 -8 6" fill="none" stroke="#f7e9c6" stroke-width="4.2" opacity=".9"/>'
        + '<ellipse cy="-40" rx="58" ry="13" fill="#e8c05c" stroke="#2a1d3a" stroke-width="5.5"/>'
        + _deva_gem(0, -14, 6.5, RED)
        # 3-tier sculpted sacred flames
        + '<path d="M-46 -44 Q-66 -118 -22 -168 Q-26 -108 0 -92 Q-6 -158 28 -204 Q26 -132 52 -102 Q62 -68 46 -44 Z" fill="#d94e22" stroke="#2a1d3a" stroke-width="5.5"/>'
        + '<path d="M-28 -46 Q-36 -100 -6 -134 Q0 -94 18 -84 Q32 -92 28 -46 Z" fill="#f2a238" stroke="#2a1d3a" stroke-width="3.6"/>'
        + '<path d="M-10 -48 Q-12 -84 4 -108 Q16 -78 12 -48 Z" fill="#faf0c6" stroke="none"/>'
        + '<circle cx="-34" cy="-178" r="4.2" fill="#f2c852" stroke="none"/><circle cx="36" cy="-184" r="3.6" fill="#faf0c6" stroke="none"/><circle cx="6" cy="-218" r="3.2" fill="#f2c852" stroke="none"/>'
    )

def nila_padma(f):
    """Indra's blue lotus: luminous sapphire petals with golden stamen highlight."""
    base = PROPS["padma_bud"](f).replace("#e8a0b8", "#7aa8e8").replace("#d97a98", "#4e78c4")
    return base + '<circle cx="0" cy="-102" r="6" fill="#f2c852" stroke="none" opacity=".9"/>'

def soma_kalasha(f):
    """Chandra's nectar pot in moon-silver with pearl band."""
    return PROPS["kalasha"](f).replace(GOLD, "#dfe6f2").replace("#c0392b", "#9ab0d8")

def kama_dhanush(f):
    """Kamadeva's Ikshu-dhanush (sugarcane bow): segmented emerald-gold cane arc, buzzing warm-gold bee-string, and lotus blossom tips."""
    return (
        '<path d="M-26 -246 Q-78 -124 -26 0 Q-78 124 -26 246" fill="none" stroke="#2a1d3a" stroke-width="20" stroke-linecap="round"/>'
        '<path d="M-26 -246 Q-78 -124 -26 0 Q-78 124 -26 246" fill="none" stroke="#5b9652" stroke-width="11.5" stroke-linecap="round"/>'
        '<path d="M-30 -240 Q-74 -124 -30 0 Q-74 124 -30 240" fill="none" stroke="#a6d282" stroke-width="3.6" stroke-linecap="round" opacity=".82"/>'
        # Sugarcane golden node rings
        + "".join(
            f'<path d="M{x - 9} {y} L{x + 9} {y}" stroke="{GOLD}" stroke-width="5.5" stroke-linecap="round"/>'
            for x, y in ((-44, -182), (-52, -118), (-42, -56), (-42, 56), (-52, 118), (-44, 182))
        )
        # Buzzing golden bee-string
        + '<path d="M-24 -240 L-12 0 L-24 240" fill="none" stroke="#5a381e" stroke-width="3.6" stroke-dasharray="6 5"/>'
        + "".join(f'<ellipse cx="{-16 - (i % 2) * 3}" cy="{-180 + i * 72}" rx="4.2" ry="2.6" fill="#d99a28" stroke="#2a1d3a" stroke-width="1.3"/>' for i in range(6))
        # Lotus flower tips & central silk-gold grip
        + '<circle cx="-26" cy="-248" r="14" fill="#e67e96" stroke="#2a1d3a" stroke-width="4"/><circle cx="-26" cy="-248" r="5" fill="#f5d276" stroke="none"/>'
        + '<circle cx="-26" cy="248" r="14" fill="#e67e96" stroke="#2a1d3a" stroke-width="4"/><circle cx="-26" cy="248" r="5" fill="#f5d276" stroke="none"/>'
        + f'<rect x="-35" y="-28" width="20" height="56" rx="6" fill="{GOLD}" stroke="#2a1d3a" stroke-width="4.5"/>'
        + _deva_gem(-25, 0, 5.5, RED)
    )

def kama_pushpa_bana(f):
    """Kamadeva's floral arrow (Pushpa-bana): gilded shaft tipped with a blooming five-petal rose lotus and twin leaf fletching."""
    return (
        '<rect x="-5" y="-210" width="10" height="310" rx="4" fill="#c99636" stroke="#2a1d3a" stroke-width="4.5"/>'
        '<path d="M-2 -200 V94" stroke="#f7e9c6" stroke-width="2.2" opacity=".86"/>'
        '<path d="M-24 -198 Q-32 -236 0 -258 Q32 -236 24 -198 Q0 -186 -24 -198 Z" fill="#e67a92" stroke="#2a1d3a" stroke-width="4.8"/>'
        '<path d="M-12 -202 Q-14 -232 0 -246 Q14 -232 12 -202 Z" fill="#f4b2c0" stroke="#2a1d3a" stroke-width="2.6"/>'
        '<circle cx="0" cy="-222" r="5.2" fill="#f5d276" stroke="none"/>'
        '<path d="M-6 70 Q-26 92 -18 118 Q-4 108 -2 86 Z M6 70 Q26 92 18 118 Q4 108 2 86 Z" fill="#5e9654" stroke="#2a1d3a" stroke-width="3.6"/>'
    )

def guru_pustaka(f):
    """Brihaspati's sacred Vedic palm-leaf manuscript (Pustaka): gilded ivory-parchment folio bound in crimson silk cord with golden lotus seal."""
    return (
        '<rect x="-66" y="-26" width="132" height="46" rx="10" fill="#e8cfa0" stroke="#2a1d3a" stroke-width="6"/>'
        '<path d="M-60 -12 H60 M-60 4 H60" stroke="#a6804a" stroke-width="3" opacity=".7"/>'
        '<rect x="-62" y="-34" width="124" height="16" rx="6" fill="#9e3824" stroke="#2a1d3a" stroke-width="4.8"/>'
        f'<path d="M-54 -26 H54" stroke="{GOLD}" stroke-width="3.4" opacity=".9"/>'
        '<path d="M-16 -34 V20 M16 -34 V20" stroke="#c0392b" stroke-width="6.5"/>'
        f'<path d="M-16 -34 V20 M16 -34 V20" stroke="{GOLD}" stroke-width="2.4"/>'
        + _deva_gem(0, -6, 6.8, "#f0c040")
    )

# Register yama_danda & upgraded Vedic Deva weapons explicitly
PROPS.update(
    danda=danda, yama_danda=danda, dhvaja=dhvaja, agni_jvala=agni_jvala,
    nila_padma=nila_padma, soma_kalasha=soma_kalasha,
    indra_vajra=indra_vajra, indra_ankusha=indra_ankusha,
    agni_shakti=agni_shakti, varuna_pasha=varuna_pasha,
    yama_pasha=yama_pasha, surya_padma=surya_padma,
    kama_dhanush=kama_dhanush, kama_pushpa_bana=kama_pushpa_bana,
    guru_pustaka=guru_pustaka,
)

def ARMS2(a, b): return [(a, 62, 165, -12), (b, 62, 165, -12)]
def ARMS2L(a, b): return [(a, 24, 14, 0), (b, 30, 95, 0)]

def _wrap_x_deva(svg, cx, sx):
    if abs(sx - 1.0) < 0.008:
        return svg
    return f'<g transform="translate({cx:.1f} 0) scale({sx:.3f} 1) translate({-cx:.1f} 0)">{svg}</g>'

def _halo_on(halo=True, aura=None):
    return bool(halo if aura is None else aura)

def _deva_default_arms(S, view="front", facing=1):
    """View-aware default arm staging so side-view deva arms never shoot behind the back or cover the face."""
    base = sh._arms(S["arms"])
    vn = str(view or "front").lower().replace("-", "_").replace("/", "_")
    if vn not in ("side", "profile"):
        return base
    fd = 1 if (facing is None or facing >= 0) else -1
    near_side = "L" if fd > 0 else "R"
    far_side = "R" if fd > 0 else "L"
    def _sarm(side_name, tu, tf, orig, hang, dy, back):
        sd = -1 if side_name == "L" else 1
        f_use = max(float(tu) + 8.0, float(tf))
        return Arm(
            side_name,
            round(float(tu) * sd * fd, 1),
            round(f_use * sd * fd, 1),
            ul=getattr(orig, "ul", 200),
            fl=getattr(orig, "fl", 196),
            hand=getattr(orig, "hand", "fist" if getattr(orig, "hold", None) else "open"),
            hold=getattr(orig, "hold", None),
            hold_angle=round(float(hang) * fd, 1),
            dy=dy,
            hold_dx=getattr(orig, "hold_dx", 0.0),
            hold_dy=getattr(orig, "hold_dy", 0.0),
            back=back,
        )
    if len(base) <= 2:
        out = []
        if len(base) >= 1:
            out.append(_sarm(near_side, 18, 72, base[0], 16, 4, False))
        if len(base) >= 2:
            out.append(_sarm(far_side, 48, 104, base[1], 12, -2, False))
        return out
    out = [
        _sarm(near_side, 14, 66, base[0], 18, 4, False),
        _sarm(far_side, 46, 102, base[1], 12, -2, False),
        _sarm(near_side, -54, -18, base[2], -16, -12, True),
        _sarm(far_side, 78, 126, base[3], 14, -14, True),
    ]
    for extra in base[4:]:
        out.append(extra)
    return out

def _deva_rim_col(S, gl):
    """Warm solar/Vedic rim highlight harmonized to each deva's elemental palette."""
    tk = S.get("tilak", "")
    return {
        "surya": "#ffdf78",
        "agni": "#ffc470",
        "indra": "#ffeaa8",
        "vayu": "#edf6dc",
        "varuna": "#f2ecd2",
        "yama": "#e8c49a",
        "kama": "#ffd6c8",
        "brihaspati": "#ffebb0",
    }.get(tk, mix(gl, "#ffe69a", 0.45))

def _register_deva_grads(F, gd, gl):
    """Register unique per-figure golden & antiqued-bronze celestial armor gradients in F.defs (zero duplicate SVG IDs)."""
    g_gd = f"{F.uid}_deva_gd"
    g_ym = f"{F.uid}_deva_ym"
    existing = "".join(F.defs)
    if f'id="{g_gd}"' not in existing:
        top_c = mix(gd, gl, 0.46)
        mid_c = mix(gd, "#f4d478", 0.16)
        bot_c = mix(gd, "#5e3e14", 0.34)
        F.defs.append(
            f'<linearGradient id="{g_gd}" x1="0" y1="0" x2="0.18" y2="1">'
            f'<stop offset="0%" stop-color="{top_c}"/>'
            f'<stop offset="38%" stop-color="{mid_c}"/>'
            f'<stop offset="68%" stop-color="{gd}"/>'
            f'<stop offset="100%" stop-color="{bot_c}"/>'
            f'</linearGradient>'
        )
    if f'id="{g_ym}"' not in existing:
        F.defs.append(
            f'<linearGradient id="{g_ym}" x1="0" y1="0" x2="0.2" y2="1">'
            f'<stop offset="0%" stop-color="#8b6254"/>'
            f'<stop offset="45%" stop-color="#5c3e3a"/>'
            f'<stop offset="100%" stop-color="#3c2628"/>'
            f'</linearGradient>'
        )
    return g_gd

def _royal_war_kavacha(F, S, gd, gl):
    """v82.0 Track C: Royal gilded Kavacha chest filigree & war-cuirass for Indra, Surya, and Yama
    (plus refined celestial channavira filigree for Agni/Varuna/Brihaspati/Kama/Vayu) across front, 3/4, and side.
    Clipped cleanly to torsoC for zero overhang or clipping."""
    tk = S.get("tilak", "")
    vw = _norm_view(getattr(F, "view", "front"))
    u = F.uid
    g_gd = _register_deva_grads(F, gd, gl)
    g_ym = f"{u}_deva_ym"
    dk = mix(gd, "#4a2c10", 0.48)
    gem_c = S.get("gem", "#c0392b")
    build = float(getattr(F, "build", S.get("build", 1.0)) or 1.0)
    sx_tq = 1.0 + max(0.0, build - 1.0) * 0.55

    # Helper: embossed solar / vajra / dharma chest medallion
    def _chest_boss(cx, cy, r=38.0, sx=1.0, mode="indra"):
        inner = []
        if mode == "surya":
            for i in range(16):
                a = i * 22.5
                if i % 2 == 0:
                    inner.append(f'<path d="M-4.6 {-r * 0.60:.1f} L0 {-r * 1.38:.1f} L4.6 {-r * 0.60:.1f} Z" transform="rotate({a:.1f})" fill="#f5d478" stroke="{INK}" stroke-width="2.0"/>')
                else:
                    inner.append(f'<path d="M-3.5 {-r * 0.60:.1f} Q-5.5 {-r * 0.90:.1f} 0 {-r * 1.15:.1f} Q5.5 {-r * 0.90:.1f} 3.5 {-r * 0.60:.1f} Z" transform="rotate({a:.1f})" fill="#d48828" stroke="{INK}" stroke-width="1.8"/>')
            inner.append(f'<circle cx="0" cy="0" r="{r * 0.66:.1f}" fill="url(#{g_gd})" stroke="{INK}" stroke-width="4.2"/>')
            inner.append(f'<circle cx="0" cy="0" r="{r * 0.48:.1f}" fill="none" stroke="#fff6dc" stroke-width="2.0" stroke-dasharray="3 5"/>')
            inner.append(f'<circle cx="0" cy="0" r="{r * 0.28:.1f}" fill="#c8401c" stroke="{INK}" stroke-width="2.4"/>')
            inner.append(f'<circle cx="{-r * 0.10:.1f}" cy="{-r * 0.10:.1f}" r="{max(2.2, r * 0.10):.1f}" fill="#fffaf0" stroke="none"/>')
        elif mode == "yama":
            # Embossed bronze-gold Dharma-Kirtimukha war boss
            for i in range(8):
                a = i * 45.0
                inner.append(f'<path d="M-5.0 {-r * 0.58:.1f} L0 {-r * 1.16:.1f} L5.0 {-r * 0.58:.1f} Z" transform="rotate({a:.1f})" fill="{gd}" stroke="{INK}" stroke-width="2.0"/>')
            inner.append(f'<circle cx="0" cy="0" r="{r * 0.68:.1f}" fill="url(#{g_ym})" stroke="{INK}" stroke-width="4.4"/>')
            inner.append(f'<circle cx="0" cy="0" r="{r * 0.54:.1f}" fill="none" stroke="{gd}" stroke-width="3.2"/>')
            inner.append(f'<circle cx="-8" cy="-3" r="4.0" fill="#c8382a" stroke="{INK}" stroke-width="1.4"/><circle cx="8" cy="-3" r="4.0" fill="#c8382a" stroke="{INK}" stroke-width="1.4"/>')
            inner.append(f'<path d="M-11 9 Q0 16 11 9" fill="none" stroke="{gl}" stroke-width="2.6" stroke-linecap="round"/>')
            inner.append(f'<circle cx="0" cy="-12" r="3.4" fill="#fff6dc" stroke="{INK}" stroke-width="1.4"/>')
        else:
            # Indra royal 12-petal lotus & vajra-diamond chest medallion
            for i in range(12):
                a = i * 30.0
                inner.append(f'<path d="M-4.6 {-r * 0.56:.1f} Q0 {-r * 1.16:.1f} 4.6 {-r * 0.56:.1f} Z" transform="rotate({a:.1f})" fill="#f5d478" stroke="{INK}" stroke-width="1.9"/>')
            inner.append(f'<circle cx="0" cy="0" r="{r * 0.64:.1f}" fill="url(#{g_gd})" stroke="{INK}" stroke-width="4.2"/>')
            inner.append(f'<circle cx="0" cy="0" r="{r * 0.46:.1f}" fill="none" stroke="#fff6dc" stroke-width="2.0" stroke-dasharray="2 5"/>')
            inner.append(f'<path d="M0 {-r * 0.34:.1f} L{r * 0.24:.1f} 0 L0 {r * 0.34:.1f} L{-r * 0.24:.1f} 0 Z" fill="{gem_c}" stroke="{INK}" stroke-width="2.2"/>')
            inner.append(f'<circle cx="{-r * 0.08:.1f}" cy="{-r * 0.10:.1f}" r="2.4" fill="#fffaf0" stroke="none"/>')
        return f'<g transform="translate({cx:.1f} {cy:.1f}) scale({sx:.3f} 1)">{"".join(inner)}</g>'

    # Full royal war Kavacha (or gilded chest filigree overlay when v80 lamellar/solar cuirass is already wired) for Indra, Surya, Yama
    if tk in ("indra", "surya", "yama"):
        has_v80 = bool(getattr(F, "_v80_surya_kavacha", False) or getattr(F, "_v80_varman_war", False))
        if has_v80:
            # Add refined gilded pectoral filigree arcs & embossed royal chest medallion right over the v80 armour
            rib_lt = "#f4d478" if tk == "yama" else "#fff6dc"
            if vw == "side":
                bm = F._body_metrics_side() if hasattr(F, "_body_metrics_side") else {}
                xb = float(bm.get("bx_mid", 464.0)) - 4.0
                xf = float(bm.get("chest_x", 602.0)) + 10.0
                xm = (xb + xf) * 0.5
                ov = (
                    f'<g clip-path="url(#{u}_torsoC)" stroke-linecap="round">'
                    f'<path d="M{xb + 12:.0f} 972 Q{xm + 12:.0f} 1042 {xf - 6:.0f} 982" fill="none" stroke="{rib_lt}" stroke-width="3.2" opacity=".88"/>'
                    f'<path d="M{xb + 14:.0f} 1138 Q{xm + 8:.0f} 1176 {xf - 8:.0f} 1140" fill="none" stroke="{gd}" stroke-width="4.2" opacity=".86"/>'
                    f'<path d="M{xb + 18:.0f} 1131 Q{xm + 8:.0f} 1168 {xf - 12:.0f} 1133" fill="none" stroke="{rib_lt}" stroke-width="2.4" stroke-dasharray="3 9" opacity=".88"/>'
                    f'</g>'
                )
                if tk != "surya":
                    ov += _chest_boss(xf - 26.0, 1022.0, r=32.0, sx=0.52, mode=tk)
                F.add("upper", _flip(F, ov))
            elif vw == "three_quarter":
                cx = 562.0
                ov = (
                    f'<g clip-path="url(#{u}_torsoC)" stroke-linecap="round">'
                    f'<path d="M352 968 Q{cx:.0f} 1072 714 968" fill="none" stroke="{rib_lt}" stroke-width="3.4" opacity=".88"/>'
                    f'<path d="M362 1142 Q{cx:.0f} 1190 704 1142" fill="none" stroke="{gd}" stroke-width="4.4" opacity=".86"/>'
                    f'<path d="M368 1134 Q{cx:.0f} 1182 698 1134" fill="none" stroke="{rib_lt}" stroke-width="2.6" stroke-dasharray="3 10" opacity=".88"/>'
                    f'</g>'
                )
                if tk != "surya":
                    ov += _chest_boss(cx, 1020.0, r=34.0, sx=0.84, mode=tk)
                F.add("upper", _flip(F, _wrap_x_deva(ov, 540.0, sx_tq)))
            else:
                ov = (
                    f'<g clip-path="url(#{u}_torsoC)" stroke-linecap="round">'
                    f'<path d="M338 968 Q540 1078 742 968" fill="none" stroke="{rib_lt}" stroke-width="3.6" opacity=".88"/>'
                    f'<path d="M350 1144 Q540 1194 730 1144" fill="none" stroke="{gd}" stroke-width="4.6" opacity=".86"/>'
                    f'<path d="M356 1136 Q540 1186 724 1136" fill="none" stroke="{rib_lt}" stroke-width="2.6" stroke-dasharray="3 11" opacity=".88"/>'
                    f'</g>'
                )
                if tk != "surya":
                    ov += _chest_boss(540.0, 1022.0, r=36.0, sx=1.0, mode=tk)
                F.add("arms" if getattr(F, "_v80_varman_war", False) else "upper", _wrap_x_deva(ov, 540.0, sx_tq))
            return
        fill_g = g_ym if tk == "yama" else g_gd
        rib_dk = "#2a1d3a" if tk == "yama" else dk
        rib_lt = "#f2c868" if tk == "yama" else "#fff6dc"
        tas_fill = g_ym if tk == "yama" else g_gd
        if vw == "side":
            bm = F._body_metrics_side() if hasattr(F, "_body_metrics_side") else {}
            xb = float(bm.get("bx_mid", 464.0)) - 8.0
            xf = float(bm.get("chest_x", 602.0)) + 14.0
            xm = (xb + xf) * 0.5
            bx_h = float(bm.get("bx_hip", 466.0))
            hx = float(bm.get("hip_x", 598.0))
            d_plate = f"M{xb:.0f} 930 L{xf:.0f} 930 L{xf:.0f} 1186 Q{xm:.0f} 1220 {xb:.0f} 1186 Z"
            s = (
                f'<g clip-path="url(#{u}_torsoC)">'
                f'<path d="{d_plate}" fill="url(#{fill_g})" stroke="{INK}" stroke-width="6.0"/>'
                # Sculpted pectoral filigree ribs & beaded waist border
                f'<path d="M{xb + 10:.0f} 968 Q{xm + 12:.0f} 1050 {xf - 6:.0f} 978" fill="none" stroke="{rib_lt}" stroke-width="3.4" opacity=".86" stroke-linecap="round"/>'
                f'<path d="M{xb + 12:.0f} 1046 Q{xm + 10:.0f} 1084 {xf - 8:.0f} 1054" fill="none" stroke="{rib_dk}" stroke-width="3.8" opacity=".68" stroke-linecap="round"/>'
                f'<path d="M{xb + 12:.0f} 1094 Q{xm + 10:.0f} 1134 {xf - 8:.0f} 1102" fill="none" stroke="{rib_dk}" stroke-width="3.6" opacity=".62" stroke-linecap="round"/>'
                f'<path d="M{xb + 12:.0f} 1144 Q{xm + 8:.0f} 1182 {xf - 6:.0f} 1146" fill="none" stroke="{gd}" stroke-width="4.2" opacity=".82" stroke-linecap="round"/>'
                f'<path d="M{xb + 16:.0f} 1136 Q{xm + 8:.0f} 1174 {xf - 10:.0f} 1138" fill="none" stroke="{rib_lt}" stroke-width="2.4" stroke-dasharray="3 9" opacity=".84" stroke-linecap="round"/>'
                f'</g>'
            )
            # Embossed foreshortened chest medallion seated cleanly on side chest contour
            s += _chest_boss(xf - 30.0, 1022.0, r=36.0, sx=0.52, mode=tk)
            # Scalloped / pointed waist tassets above kamarbandh
            tassets = []
            for i in range(5):
                t = i / 4.0
                tx = bx_h + 10.0 + t * (hx - bx_h - 14.0)
                ty = 1188.0 + 18.0 * (1.0 - (2.0 * t - 1.0) ** 2)
                if tk == "surya":
                    tassets.append(f'<path d="M{tx - 10:.0f} {ty - 2:.0f} L{tx:.0f} {ty + 30:.0f} L{tx + 10:.0f} {ty - 2:.0f} Z" fill="url(#{tas_fill})" stroke="{INK}" stroke-width="3.2"/>')
                else:
                    tassets.append(
                        f'<path d="M{tx - 10:.0f} {ty - 2:.0f} Q{tx - 10:.0f} {ty + 22:.0f} {tx:.0f} {ty + 28:.0f} Q{tx + 10:.0f} {ty + 22:.0f} {tx + 10:.0f} {ty - 2:.0f} Z" fill="url(#{tas_fill})" stroke="{INK}" stroke-width="3.2"/>'
                        f'<circle cx="{tx:.0f}" cy="{ty + 11:.0f}" r="2.8" fill="{gem_c if tk == "yama" else "#fff6dc"}" stroke="{INK}" stroke-width="1.2"/>'
                    )
            s += "".join(tassets)
            F.add("upper", _flip(F, s))
            return

        if vw == "three_quarter":
            cx = 562.0
            d_plate = f"M320 930 L466 930 Q{cx:.0f} 1018 622 930 L740 930 L740 1186 Q{cx:.0f} 1232 320 1186 Z"
            s = (
                f'<g clip-path="url(#{u}_torsoC)">'
                f'<path d="{d_plate}" fill="url(#{fill_g})" stroke="{INK}" stroke-width="6.2"/>'
                f'<path d="M348 964 Q{cx:.0f} 1080 718 964" fill="none" stroke="{rib_lt}" stroke-width="3.6" opacity=".86" stroke-linecap="round"/>'
                f'<path d="M362 1046 Q456 1088 544 1068 M708 1046 Q640 1088 584 1068" fill="none" stroke="{rib_dk}" stroke-width="3.8" opacity=".68" stroke-linecap="round"/>'
                f'<path d="M360 1094 Q{cx:.0f} 1138 706 1094" fill="none" stroke="{rib_dk}" stroke-width="3.6" opacity=".64" stroke-linecap="round"/>'
                f'<path d="M358 1142 Q{cx:.0f} 1192 708 1142" fill="none" stroke="{gd}" stroke-width="4.4" opacity=".84" stroke-linecap="round"/>'
                f'<path d="M364 1134 Q{cx:.0f} 1184 702 1134" fill="none" stroke="{rib_lt}" stroke-width="2.6" stroke-dasharray="3 10" opacity=".84" stroke-linecap="round"/>'
                f'</g>'
            )
            s += _chest_boss(cx, 1020.0, r=40.0, sx=0.84, mode=tk)
            tassets = []
            for i in range(7):
                t = i / 6.0
                tx = 424.0 + t * 222.0
                ty = 1188.0 + 28.0 * (1.0 - (2.0 * t - 1.0) ** 2)
                if tk == "surya":
                    tassets.append(f'<path d="M{tx - 11:.0f} {ty - 2:.0f} L{tx:.0f} {ty + 32:.0f} L{tx + 11:.0f} {ty - 2:.0f} Z" fill="url(#{tas_fill})" stroke="{INK}" stroke-width="3.4"/>')
                else:
                    tassets.append(
                        f'<path d="M{tx - 11:.0f} {ty - 2:.0f} Q{tx - 11:.0f} {ty + 24:.0f} {tx:.0f} {ty + 30:.0f} Q{tx + 11:.0f} {ty + 24:.0f} {tx + 11:.0f} {ty - 2:.0f} Z" fill="url(#{tas_fill})" stroke="{INK}" stroke-width="3.4"/>'
                        f'<circle cx="{tx:.0f}" cy="{ty + 12:.0f}" r="3.0" fill="{gem_c if tk == "yama" else "#fff6dc"}" stroke="{INK}" stroke-width="1.3"/>'
                    )
            s += "".join(tassets)
            F.add("upper", _flip(F, _wrap_x_deva(s, 540.0, sx_tq)))
            return

        # Front view
        d_plate = "M300 932 L454 932 Q540 1022 626 932 L780 932 L780 1186 Q540 1236 300 1186 Z"
        s = (
            f'<g clip-path="url(#{u}_torsoC)">'
            f'<path d="{d_plate}" fill="url(#{fill_g})" stroke="{INK}" stroke-width="6.4"/>'
            f'<path d="M332 964 Q540 1086 748 964" fill="none" stroke="{rib_lt}" stroke-width="3.8" opacity=".88" stroke-linecap="round"/>'
            f'<path d="M346 1046 Q434 1092 522 1068 M734 1046 Q646 1092 558 1068" fill="none" stroke="{rib_dk}" stroke-width="4.0" opacity=".68" stroke-linecap="round"/>'
            f'<path d="M346 1098 Q540 1146 734 1098" fill="none" stroke="{rib_dk}" stroke-width="3.8" opacity=".64" stroke-linecap="round"/>'
            f'<path d="M346 1144 Q540 1196 734 1144" fill="none" stroke="{gd}" stroke-width="4.6" opacity=".86" stroke-linecap="round"/>'
            f'<path d="M352 1136 Q540 1188 728 1136" fill="none" stroke="{rib_lt}" stroke-width="2.6" stroke-dasharray="3 11" opacity=".84" stroke-linecap="round"/>'
            f'</g>'
        )
        s += _chest_boss(540.0, 1022.0, r=42.0, sx=1.0, mode=tk)
        tassets = []
        for i in range(9):
            t = i / 8.0
            tx = 414.0 + t * 252.0
            ty = 1190.0 + 32.0 * (1.0 - (2.0 * t - 1.0) ** 2) * 0.85
            if tk == "surya":
                tassets.append(f'<path d="M{tx - 11:.0f} {ty - 2:.0f} L{tx:.0f} {ty + 34:.0f} L{tx + 11:.0f} {ty - 2:.0f} Z" fill="url(#{tas_fill})" stroke="{INK}" stroke-width="3.6"/>')
            else:
                tassets.append(
                    f'<path d="M{tx - 11:.0f} {ty - 2:.0f} Q{tx - 11:.0f} {ty + 24:.0f} {tx:.0f} {ty + 32:.0f} Q{tx + 11:.0f} {ty + 24:.0f} {tx + 11:.0f} {ty - 2:.0f} Z" fill="url(#{tas_fill})" stroke="{INK}" stroke-width="3.6"/>'
                    f'<circle cx="{tx:.0f}" cy="{ty + 13:.0f}" r="3.2" fill="{gem_c if tk == "yama" else "#fff6dc"}" stroke="{INK}" stroke-width="1.3"/>'
                )
        s += "".join(tassets)
        F.add("upper", _wrap_x_deva(s, 540.0, sx_tq))
        return

    # Subtle gilded Channavira crossed warrior straps for Agni & Varuna across front/3/4/side
    if tk in ("agni", "varuna") and not getattr(F, "_v80_varman_war", False):
        if vw == "side":
            bm = F._body_metrics_side() if hasattr(F, "_body_metrics_side") else {}
            xb = float(bm.get("bx_sh", 464.0)) + 16.0
            xf = float(bm.get("chest_x", 602.0)) - 4.0
            xm = (xb + xf) * 0.52
            ch_svg = (
                f'<g stroke-linecap="round">'
                f'<path d="M{xb:.0f} 956 Q{xm:.0f} 1068 {xf:.0f} 1180" fill="none" stroke="{INK}" stroke-width="11.5"/>'
                f'<path d="M{xb:.0f} 956 Q{xm:.0f} 1068 {xf:.0f} 1180" fill="none" stroke="{gd}" stroke-width="6.5"/>'
                f'<path d="M{xb + 2:.0f} 958 Q{xm:.0f} 1068 {xf - 2:.0f} 1178" fill="none" stroke="#fff6dc" stroke-width="2.0" stroke-dasharray="2 10"/>'
                f'<circle cx="{xm + 8:.0f}" cy="1054" r="11" fill="url(#{g_gd})" stroke="{INK}" stroke-width="3.0"/>'
                f'<circle cx="{xm + 8:.0f}" cy="1054" r="4.8" fill="{gem_c}" stroke="{INK}" stroke-width="1.6"/>'
                f'<circle cx="{xm + 6.5:.0f}" cy="1052.5" r="1.6" fill="#fffaf0" stroke="none"/>'
                f'</g>'
            )
            F.add("upper", _flip(F, ch_svg))
        elif vw == "three_quarter":
            ch_svg = (
                f'<g stroke-linecap="round">'
                f'<path d="M460 956 Q544 1068 626 1186 M614 954 Q544 1064 446 1184" fill="none" stroke="{INK}" stroke-width="12.0"/>'
                f'<path d="M460 956 Q544 1068 626 1186 M614 954 Q544 1064 446 1184" fill="none" stroke="{gd}" stroke-width="6.8"/>'
                f'<path d="M462 958 Q544 1068 624 1184 M612 956 Q544 1064 448 1182" fill="none" stroke="#fff6dc" stroke-width="2.1" stroke-dasharray="2 11"/>'
                f'<circle cx="546" cy="1056" r="13.5" fill="url(#{g_gd})" stroke="{INK}" stroke-width="3.2"/>'
                f'<circle cx="546" cy="1056" r="6.0" fill="{gem_c}" stroke="{INK}" stroke-width="1.8"/>'
                f'<circle cx="544" cy="1054" r="2.0" fill="#fffaf0" stroke="none"/>'
                f'</g>'
            )
            F.add("upper", _flip(F, _wrap_x_deva(ch_svg, 540.0, sx_tq)))
        else:
            ch_svg = (
                f'<g stroke-linecap="round">'
                f'<path d="M446 956 Q540 1072 634 1188 M634 956 Q540 1072 446 1188" fill="none" stroke="{INK}" stroke-width="12.5"/>'
                f'<path d="M446 956 Q540 1072 634 1188 M634 956 Q540 1072 446 1188" fill="none" stroke="{gd}" stroke-width="7.0"/>'
                f'<path d="M448 958 Q540 1072 632 1186 M632 958 Q540 1072 448 1186" fill="none" stroke="#fff6dc" stroke-width="2.2" stroke-dasharray="2 11"/>'
                f'<circle cx="540" cy="1062" r="14.5" fill="url(#{g_gd})" stroke="{INK}" stroke-width="3.4"/>'
                f'<circle cx="540" cy="1062" r="6.5" fill="{gem_c}" stroke="{INK}" stroke-width="2.0"/>'
                f'<circle cx="538" cy="1060" r="2.2" fill="#fffaf0" stroke="none"/>'
                f'</g>'
            )
            F.add("upper", _wrap_x_deva(ch_svg, 540.0, sx_tq))

def _cloth(F, S, gd, gl):
    vw = getattr(F, "view", "front")
    sa, dh = S["sash"], S["dhoti"]
    sa_dk = mix(sa, "#221638", 0.38)
    sa_lt = mix(sa, "#fff8ec", 0.46)
    g_gd = _register_deva_grads(F, gd, gl)
    gem_c = S.get("gem", "#2f8f6a")
    build = float(getattr(F, "build", S.get("build", 1.0)) or 1.0)
    if vw == "side":
        sx_side = 1.0 + max(0.0, build - 1.0) * 1.18
        HEM = (f'<path d="M426 1738 Q528 1766 624 1738" fill="none" stroke="{gd}" stroke-width="11" stroke-linecap="round"/>'f'<path d="M430 1726 Q528 1752 620 1726" fill="none" stroke="{gl}" stroke-width="3.4" opacity=".86" stroke-linecap="round"/>')
        # Diagonal uttariya sash draped naturally over the S-curve side torso with layered silk folds
        band = "M490 930 Q536 926 566 942 Q610 1054 606 1230 Q584 1248 558 1244 Q552 1086 490 930 Z"
        upper_svg = (f'<path d="{band}" transform="translate(5 8)" fill="#221638" opacity=".22" stroke="none"/>'
                     f'<path d="{band}" fill="{sa}" stroke-width="7"/>'
                     f'<path d="M494 934 Q556 1084 562 1240" fill="none" stroke="{gd}" stroke-width="8"/>'
                     f'<path d="M500 940 Q560 1084 566 1236" fill="none" stroke="{gl}" stroke-width="2.6" opacity=".78"/>'
                     f'<path d="M562 946 Q604 1056 600 1222" fill="none" stroke="{sa_lt}" stroke-width="4.5" opacity=".72"/>'
                     f'<path d="M522 976 Q568 1068 576 1178 M546 984 Q586 1072 590 1188" fill="none" stroke="{sa_dk}" stroke-width="3.4" opacity=".52"/>'
                     f'<path d="M534 996 Q574 1076 582 1172" fill="none" stroke="{sa_lt}" stroke-width="2.6" opacity=".48"/>'
                     f'<path d="M594 1236 Q610 1300 598 1362 L568 1350 Q578 1296 566 1246 Z" fill="{sa}" stroke-width="5.5"/>'
                     f'<path d="M582 1252 Q592 1300 584 1348" fill="none" stroke="{sa_dk}" stroke-width="2.8" opacity=".48"/>'
                     f'<path d="M570 1356 L600 1368" stroke="{gd}" stroke-width="7"/>'
                     f'<path d="M572 1350 L598 1360" stroke="{gl}" stroke-width="2.4" opacity=".82"/>'
                     + "".join(f'<circle cx="{528 + i * 11}" cy="{966 + i * 44}" r="4.5" fill="{gl}" stroke="none" opacity=".9"/>' for i in range(5)))
        F.add("upper", _flip(F, _wrap_x_deva(upper_svg, 456.0, sx_side)))
        # Side waistband fitted to S-curve waist (x=444..612, expanded forward for high build like Kubera) with beveled clasp
        gems = ""
        for i in range(5):
            gx = 462 + i * 33
            gy = 1262 + 6 * (1 - abs(i - 2) / 2.2)
            gcol = ["#c0392b", gem_c][i % 2]
            gems += f'<circle cx="{gx}" cy="{gy:.0f}" r="6.5" fill="{gcol}" stroke-width="3.5"/><circle cx="{gx - 2}" cy="{gy - 2:.0f}" r="2" fill="#fff8e8" opacity=".85" stroke="none"/>'
        buckle = f'<ellipse cx="576" cy="1268" rx="14" ry="18" fill="url(#{g_gd})" stroke-width="4.5"/><circle cx="577" cy="1268" r="6" fill="{gem_c}" stroke-width="2.5"/><circle cx="575" cy="1265" r="2" fill="#fff8e8" stroke="none" opacity=".85"/>'
        belt_svg = (f'<path d="M444 1244 Q528 1278 612 1244 L612 1280 Q528 1314 444 1280 Z" fill="#221638" opacity=".18" stroke="none"/>'
                    f'<path d="M444 1238 Q528 1272 612 1238 L612 1272 Q528 1306 444 1272 Z" fill="url(#{g_gd})" stroke-width="7"/>'
                    f'<path d="M450 1246 Q528 1282 606 1246" fill="none" stroke="{gl}" stroke-width="3.8" opacity=".88"/>'
                    + gems + buckle
                    + f'<path d="M458 1282 Q502 1316 544 1288 M546 1288 Q578 1314 606 1278" fill="none" stroke="{gd}" stroke-width="4.6" stroke-linecap="round"/>'
                    + f'<path d="M462 1284 Q502 1314 542 1288 M548 1288 Q578 1312 604 1280" fill="none" stroke="#fff6dc" stroke-width="2.2" stroke-dasharray="1 8" stroke-linecap="round"/>'
                    + f'<path d="M556 1284 Q554 1364 576 1412 Q598 1364 592 1282 Z" fill="{sa}" stroke-width="5.5"/>'
                    f'<path d="M574 1296 Q574 1352 576 1396" fill="none" stroke="{sa_dk}" stroke-width="2.8" opacity=".45"/>'
                    f'<path d="M562 1388 L590 1388" stroke="{gd}" stroke-width="6.2"/>'
                    f'<circle cx="576" cy="1414" r="5" fill="{gd}" stroke-width="2.4"/>')
        dh_dk = mix(dh, "#221638", 0.36)
        dh_lt = mix(dh, "#fff8ec", 0.36)
        korvai_side = "".join(
            f'<path d="M{434 + i * 24} 1732 L{446 + i * 24} 1712 L{458 + i * 24} 1732 Z" fill="{gd}" stroke="{INK}" stroke-width="2.0" opacity=".92"/>'
            for i in range(8)
        )
        pleats_side = (
            f'<path d="M464 1288 Q452 1500 438 1724 M496 1294 Q490 1506 482 1728 M532 1296 Q534 1508 534 1730 M566 1294 Q572 1506 578 1728 M594 1290 Q604 1502 612 1722" fill="none" stroke="{dh_dk}" stroke-width="4.4" opacity=".48" stroke-linecap="round"/>'
            f'<path d="M472 1292 Q460 1502 446 1722 M504 1298 Q498 1508 490 1726 M540 1300 Q542 1510 542 1728 M574 1298 Q580 1508 586 1726" fill="none" stroke="{dh_lt}" stroke-width="3.4" opacity=".54" stroke-linecap="round"/>'
            f'<path d="M562 1284 Q576 1448 574 1626 L610 1620 Q616 1444 600 1284 Z" fill="{dh_lt}" opacity=".46" stroke-width="4.4"/>'
            f'<path d="M578 1304 Q588 1446 588 1612 M592 1304 Q600 1446 600 1608" fill="none" stroke="{dh_dk}" stroke-width="2.6" opacity=".42"/>'
            f'<path d="M574 1616 L610 1610" stroke="{gd}" stroke-width="8.5"/><path d="M576 1608 L608 1602" stroke="{gl}" stroke-width="2.8" opacity=".88"/>'
            + korvai_side
        )
        lower_svg = ("" if F.pose == "seat" else pleats_side + HEM) + _wrap_x_deva(belt_svg, 444.0, sx_side)
        F.add("lower2", _flip(F, lower_svg))
        return
    if vw == "three_quarter":
        HEM = (f'<path d="M398 1738 Q536 1770 670 1738" fill="none" stroke="{gd}" stroke-width="11.5" stroke-linecap="round"/>'f'<path d="M404 1726 Q536 1756 664 1726" fill="none" stroke="{gl}" stroke-width="3.6" opacity=".86" stroke-linecap="round"/>')
        band = "M418 936 Q466 922 500 932 Q594 1024 648 1218 Q626 1240 604 1248 Q536 1090 418 936 Z"
        upper_svg = (f'<path d="{band}" transform="translate(6 9)" fill="#221638" opacity=".24" stroke="none"/>'
                     f'<path d="{band}" fill="{sa}" stroke-width="7.5"/>'
                     f'<path d="M424 940 Q536 1090 606 1244" fill="none" stroke="{gd}" stroke-width="8.5"/>'
                     f'<path d="M432 946 Q542 1092 610 1240" fill="none" stroke="{gl}" stroke-width="2.8" opacity=".78"/>'
                     f'<path d="M498 936 Q592 1032 642 1210" fill="none" stroke="{sa_lt}" stroke-width="5" opacity=".72"/>'
                     f'<path d="M472 978 Q544 1068 608 1192 M514 978 Q574 1054 624 1172" fill="none" stroke="{sa_dk}" stroke-width="3.6" opacity=".52"/>'
                     f'<path d="M494 988 Q560 1068 616 1184" fill="none" stroke="{sa_lt}" stroke-width="2.8" opacity=".48"/>'
                     f'<path d="M628 1232 Q648 1298 636 1364 L604 1350 Q616 1298 604 1250 Z" fill="{sa}" stroke-width="6"/>'
                     f'<path d="M618 1250 Q630 1300 620 1350" fill="none" stroke="{sa_dk}" stroke-width="3" opacity=".48"/>'
                     f'<path d="M606 1358 L638 1372" stroke="{gd}" stroke-width="7.5"/>'
                     f'<path d="M608 1350 L636 1362" stroke="{gl}" stroke-width="2.6" opacity=".82"/>'
                     + "".join(f'<circle cx="{474 + i * 22}" cy="{960 + i * 36 + (i * i) * .5:.0f}" r="4.8" fill="{gl}" stroke="none" opacity=".92"/>' for i in range(6)))
        sx_tq = 1.0 + max(0.0, build - 1.0) * 0.65
        F.add("upper", _flip(F, _wrap_x_deva(upper_svg, 540.0, sx_tq)))
        gems = ""
        for i in range(6):
            gx = 426 + i * 41
            gy = 1262 + 10 * (1 - abs(i - 2.5) / 2.8)
            gcol = ["#c0392b", gem_c][i % 2]
            gems += f'<circle cx="{gx}" cy="{gy:.0f}" r="7" fill="{gcol}" stroke-width="3.8"/><circle cx="{gx - 2}" cy="{gy - 2:.0f}" r="2.1" fill="#fff8e8" opacity=".85" stroke="none"/>'
        buckle = f'<ellipse cx="554" cy="1272" rx="18" ry="20" fill="url(#{g_gd})" stroke-width="5"/><circle cx="554" cy="1272" r="7.5" fill="{gem_c}" stroke-width="2.8"/><circle cx="551" cy="1269" r="2.2" fill="#fff8e8" stroke="none" opacity=".88"/>'
        lower_svg = (f'<path d="M406 1244 Q534 1288 656 1244 L656 1282 Q534 1326 406 1282 Z" fill="#221638" opacity=".18" stroke="none"/>'
                     f'<path d="M406 1236 Q534 1280 656 1236 L656 1272 Q534 1316 406 1272 Z" fill="url(#{g_gd})" stroke-width="7.5"/>'
                     f'<path d="M414 1246 Q534 1290 648 1246" fill="none" stroke="{gl}" stroke-width="4" opacity=".88"/>'
                     + gems + buckle
                     + f'<path d="M420 1284 Q478 1326 534 1292 M572 1292 Q614 1322 648 1280" fill="none" stroke="{gd}" stroke-width="4.8" stroke-linecap="round"/>'
                     + f'<path d="M424 1286 Q478 1324 532 1292 M574 1292 Q614 1320 644 1282" fill="none" stroke="#fff6dc" stroke-width="2.2" stroke-dasharray="1 9" stroke-linecap="round"/>'
                     + f'<path d="M534 1288 Q528 1376 554 1426 Q580 1376 572 1288 Z" fill="{sa}" stroke-width="6"/>'
                     f'<path d="M554 1298 Q552 1358 554 1410" fill="none" stroke="{sa_dk}" stroke-width="3" opacity=".46"/>'
                     f'<path d="M538 1400 L570 1400" stroke="{gd}" stroke-width="6.5"/>'
                     f'<circle cx="554" cy="1428" r="5.4" fill="{gd}" stroke-width="2.5"/>')
        dh_dk = mix(dh, "#221638", 0.36)
        dh_lt = mix(dh, "#fff8ec", 0.36)
        korvai_tq = "".join(
            f'<path d="M{408 + i * 25} 1734 L{420 + i * 25} 1712 L{432 + i * 25} 1734 Z" fill="{gd}" stroke="{INK}" stroke-width="2.0" opacity=".92"/>'
            for i in range(10)
        )
        pleats_tq = (
            f'<path d="M438 1292 Q424 1504 412 1728 M478 1298 Q472 1508 466 1730 M522 1300 Q524 1510 524 1732 M566 1300 Q572 1510 578 1732 M608 1296 Q618 1506 626 1730 M636 1292 Q648 1502 658 1726" fill="none" stroke="{dh_dk}" stroke-width="4.5" opacity=".48" stroke-linecap="round"/>'
            f'<path d="M446 1296 Q432 1506 420 1726 M486 1302 Q480 1510 474 1728 M530 1304 Q532 1512 532 1730 M574 1304 Q580 1512 586 1730 M616 1300 Q626 1508 634 1728" fill="none" stroke="{dh_lt}" stroke-width="3.4" opacity=".52" stroke-linecap="round"/>'
            + korvai_tq
        )
        full_tq_lower = ("" if F.pose == "seat" else pleats_tq + HEM) + lower_svg
        F.add("lower2", _flip(F, _wrap_x_deva(full_tq_lower, 540.0, sx_tq)))
        return
    # Front view with deeper silk sash folds, double zari border & beveled celestial clasp
    HEM = f'<path d="M396 1752 H684" stroke="{gd}" stroke-width="12"/><path d="M400 1738 H680" stroke="{gl}" stroke-width="4" opacity=".85"/>'
    band = "M424 934 Q470 920 500 930 Q600 1020 664 1218 Q640 1240 616 1250 Q540 1090 424 934 Z"   # sash follows the chest curve over the left shoulder to the right hip
    F.add("upper", f'<path d="{band}" transform="translate(6 10)" fill="#221638" opacity=".24" stroke="none"/>'
          f'<path d="{band}" fill="{sa}" stroke-width="8"/>'
          f'<path d="M430 938 Q540 1090 618 1246" fill="none" stroke="{gd}" stroke-width="9"/>'
          f'<path d="M438 944 Q546 1092 622 1242" fill="none" stroke="{gl}" stroke-width="2.8" opacity=".80"/>'
          f'<path d="M498 934 Q598 1030 656 1210" fill="none" stroke="{sa_lt}" stroke-width="5" opacity=".72"/>'
          f'<path d="M560 1000 Q600 1060 624 1120 M520 1000 Q560 1070 592 1130 M476 968 Q528 1044 584 1168" fill="none" stroke="{sa_dk}" stroke-width="3.8" opacity=".52"/>'
          f'<path d="M500 974 Q556 1054 610 1164" fill="none" stroke="{sa_lt}" stroke-width="3" opacity=".50"/>'
          f'<path d="M640 1232 Q664 1300 650 1368 L616 1352 Q630 1300 616 1252 Z" fill="{sa}" stroke-width="6"/>'
          f'<path d="M632 1252 Q644 1302 634 1354" fill="none" stroke="{sa_dk}" stroke-width="3.2" opacity=".48"/>'
          f'<path d="M618 1360 L652 1376" stroke="{gd}" stroke-width="8"/>'
          f'<path d="M620 1352 L650 1366" stroke="{gl}" stroke-width="2.8" opacity=".82"/>'
          + "".join(f'<circle cx="{478 + i * 24}" cy="{958 + i * 36 + (i * i) * .6:.0f}" r="5" fill="{gl}" stroke="none" opacity=".92"/>' for i in range(6)))
    # Waistband with beveled gold gradient, underside shadow, specular gems & central lotus clasp
    gems = ""
    for i in range(7):
        gx = 422 + i * 39
        gy = 1262 + 11 * (1 - abs(i - 3) / 3)
        gcol = ["#c0392b", gem_c][i % 2]
        gems += f'<circle cx="{gx}" cy="{gy:.0f}" r="7.5" fill="{gcol}" stroke-width="4"/><circle cx="{gx - 2}" cy="{gy - 2:.0f}" r="2.2" fill="#fff8e8" opacity=".85" stroke="none"/>'
    buckle = f'<ellipse cx="540" cy="1274" rx="20" ry="22" fill="url(#{g_gd})" stroke-width="5.2"/><circle cx="540" cy="1274" r="8.5" fill="{gem_c}" stroke-width="3"/><circle cx="537" cy="1271" r="2.4" fill="#fff8e8" stroke="none" opacity=".88"/>'
    F.add("lower2", f'<path d="M398 1244 Q540 1292 682 1244 L682 1284 Q540 1332 398 1284 Z" fill="#221638" opacity=".18" stroke="none"/>'
          f'<path d="M398 1236 Q540 1284 682 1236 L682 1274 Q540 1322 398 1274 Z" fill="url(#{g_gd})" stroke-width="8"/><path d="M406 1246 Q540 1296 674 1246" fill="none" stroke="{gl}" stroke-width="4.2" opacity=".88"/>'
          + gems + buckle
          + f'<path d="M520 1290 Q512 1380 540 1430 Q568 1380 560 1290 Z" fill="{sa}" stroke-width="6"/>'
          f'<path d="M540 1300 V1414" fill="none" stroke="{sa_dk}" stroke-width="3.2" opacity=".46"/>{"" if F.pose == "seat" else HEM}')

def _celestial_armor(F, S, gd, gl):
    """Golden Vedic celestial collar (kanthi-kavacha) and sculpted lotus shoulder caps across front, 3/4, and side views."""
    vw = getattr(F, "view", "front")
    g_gd = _register_deva_grads(F, gd, gl)
    dk = mix(gd, "#4a2c10", 0.42)
    gem_c = S.get("gem", "#c0392b")
    build = float(getattr(F, "build", S.get("build", 1.0)) or 1.0)
    sx = max(0.88, min(1.16, 0.96 + (build - 1.0) * 0.55))

    if vw == "side":
        gorget = (f'<path d="M462 908 Q522 942 578 914 L588 948 Q524 980 456 942 Z" fill="url(#{g_gd})" stroke-width="6"/>'
                  f'<path d="M468 918 Q522 948 574 922" fill="none" stroke="{gl}" stroke-width="3.8" opacity=".88"/>'
                  f'<path d="M464 940 Q524 970 582 944" fill="none" stroke="{dk}" stroke-width="3.2" opacity=".52"/>'
                  + "".join(f'<circle cx="{482 + i * 28}" cy="{944 + (8 if i == 1 else 2)}" r="3.6" fill="{gl}" stroke="{dk}" stroke-width="1.8"/>' for i in range(3))
                  + f'<circle cx="566" cy="936" r="7" fill="{gem_c}" stroke-width="3"/><circle cx="564" cy="934" r="2.2" fill="#fff8e8" stroke="none" opacity=".9"/>')
        paul = (f'<path d="M468 954 Q484 904 548 920 L562 978 Q514 996 468 954 Z" fill="url(#{g_gd})" stroke-width="6"/>'
                f'<path d="M478 948 Q498 918 542 928" fill="none" stroke="{gl}" stroke-width="4" opacity=".88"/>'
                f'<path d="M478 962 Q514 984 554 972" fill="none" stroke="{dk}" stroke-width="3.5" opacity=".55"/>'
                f'<circle cx="516" cy="948" r="6.2" fill="{gem_c}" stroke-width="2.8"/><circle cx="514" cy="946" r="2" fill="#fff8e8" stroke="none" opacity=".88"/>')
        F.add("neck", _flip(F, gorget))
        F.add("upper", _flip(F, paul))
        return

    if vw == "three_quarter":
        gorget = (f'<path d="M472 906 Q544 950 606 908 L620 946 Q544 990 460 944 Z" fill="url(#{g_gd})" stroke-width="6.2"/>'
                  f'<path d="M478 916 Q544 958 602 918" fill="none" stroke="{gl}" stroke-width="4" opacity=".88"/>'
                  f'<path d="M468 940 Q544 982 614 942" fill="none" stroke="{dk}" stroke-width="3.4" opacity=".52"/>'
                  + "".join(f'<circle cx="{486 + i * 36}" cy="{944 + (12 if i in (1, 2) else 4)}" r="3.8" fill="{gl}" stroke="{dk}" stroke-width="1.8"/>' for i in range(4))
                  + f'<path d="M544 954 L554 972 L544 988 L534 972 Z" fill="{gem_c}" stroke-width="3"/>'
                  f'<circle cx="542" cy="968" r="2.2" fill="#fff8e8" stroke="none" opacity=".9"/>')
        # Near shoulder cap (viewer's left, behind near arm in upper layer) with pauldron gem
        paul_l = (f'<path d="M384 954 Q392 908 456 916 L462 964 Q414 978 384 954 Z" fill="url(#{g_gd})" stroke-width="5.8"/>'
                  f'<path d="M392 944 Q406 918 450 924" fill="none" stroke="{gl}" stroke-width="3.8" opacity=".86"/>'
                  f'<path d="M394 956 Q420 970 456 958" fill="none" stroke="{dk}" stroke-width="3.2" opacity=".52"/>'
                  f'<circle cx="422" cy="942" r="5.8" fill="{gem_c}" stroke-width="2.6"/><circle cx="420" cy="940" r="1.9" fill="#fff8e8" stroke="none" opacity=".88"/>')
        # Far shoulder trim (viewer's right): sleek fitted crest hugging actual 3/4 torso contour (x=590..646) without floating oval
        paul_r = (f'<path d="M590 912 Q624 916 644 944 Q622 936 590 928 Z" fill="url(#{g_gd})" stroke-width="5.0"/>'
                  f'<path d="M596 917 Q622 921 638 938" fill="none" stroke="{gl}" stroke-width="3.2" opacity=".82"/>')
        # Subtle warm-crayon 2.5D shoulder-to-chest transition shading
        sh_shade = (f'<path d="M452 946 Q538 996 616 944" fill="none" stroke="{dk}" stroke-width="7" opacity=".18" stroke-linecap="round"/>'
                    f'<path d="M592 932 Q620 938 640 956" fill="none" stroke="{dk}" stroke-width="5.5" opacity=".20" stroke-linecap="round"/>')
        F.add("torso_fx", _flip(F, _wrap_x_deva(sh_shade, 540.0, sx)))
        F.add("neck", _flip(F, _wrap_x_deva(gorget, 540.0, sx)))
        F.add("upper", _flip(F, _wrap_x_deva(paul_l + paul_r, 540.0, sx)))
        return

    # Front view: symmetric Vedic celestial gorget & lotus-petal shoulder caps
    gorget = (f'<path d="M466 904 Q540 952 614 904 L628 946 Q540 994 452 946 Z" fill="url(#{g_gd})" stroke-width="6.5"/>'
              f'<path d="M472 914 Q540 960 608 914" fill="none" stroke="{gl}" stroke-width="4.2" opacity=".90"/>'
              f'<path d="M460 940 Q540 984 620 940" fill="none" stroke="{dk}" stroke-width="3.6" opacity=".54"/>'
              f'<path d="M540 952 L552 972 L540 992 L528 972 Z" fill="{gem_c}" stroke-width="3.4"/>'
              f'<circle cx="537" cy="968" r="2.4" fill="#fff8e8" stroke="none" opacity=".9"/>'
              + "".join(f'<circle cx="{486 + i * 27}" cy="{942 + (14 if i in (1, 2, 3) else 6)}" r="3.8" fill="{gl}" stroke="{dk}" stroke-width="1.8"/>' for i in range(5)))
    paul = lambda sg: (
        f'<path d="M{540 + sg * 184} 960 Q{540 + sg * 182} 902 {540 + sg * 98} 916 L{540 + sg * 92} 974 Q{540 + sg * 148} 992 {540 + sg * 184} 960 Z" fill="url(#{g_gd})" stroke-width="6.5"/>'
        f'<path d="M{540 + sg * 174} 948 Q{540 + sg * 162} 916 {540 + sg * 106} 924" fill="none" stroke="{gl}" stroke-width="4.2" opacity=".88"/>'
        f'<path d="M{540 + sg * 172} 964 Q{540 + sg * 142} 982 {540 + sg * 98} 968" fill="none" stroke="{dk}" stroke-width="3.6" opacity=".54"/>'
        f'<circle cx="{540 + sg * 138}" cy="946" r="6.2" fill="{gem_c}" stroke-width="2.8"/><circle cx="{540 + sg * 138 - 2}" cy="944" r="2" fill="#fff8e8" stroke="none" opacity=".85"/>'
    )
    F.add("neck", _wrap_x_deva(gorget, 540.0, sx))
    F.add("upper", _wrap_x_deva(paul(-1) + paul(1), 540.0, sx))

def _celestial_rim(F, S, gd, gl):
    """Warm solar/Vedic rim highlights hugging the kirita crown tiers, celestial shoulder caps, and dhoti edges across front, 3/4, and side views."""
    vw = getattr(F, "view", "front")
    rim = _deva_rim_col(S, gl)
    # Exact kirita crown tier specular bevels (aligned to KIRITA(f) geometry in crayon_human)
    kirita_rim_raw = (
        f'<path d="M452 588 L476 478 M488 464 L506 382 M538 338 L528 372" fill="none" stroke="{rim}" stroke-width="4.4" opacity=".76" stroke-linecap="round"/>'
        f'<path d="M628 588 L604 478 M592 464 L574 382" fill="none" stroke="{rim}" stroke-width="3.4" opacity=".54" stroke-linecap="round"/>'
        f'<path d="M424 600 Q540 550 656 600" fill="none" stroke="{rim}" stroke-width="3.6" opacity=".64" stroke-linecap="round"/>'
    )
    if vw == "side":
        hw_rim = F._wrap_crown_for_view(kirita_rim_raw) if hasattr(F, "_wrap_crown_for_view") else kirita_rim_raw
        up_rim = f'<path d="M474 948 Q494 912 544 924" fill="none" stroke="{rim}" stroke-width="3.8" opacity=".64" stroke-linecap="round"/>'
        lo_rim = f'<path d="M612 1284 L622 1726" fill="none" stroke="{rim}" stroke-width="4.0" opacity=".52" stroke-linecap="round"/>'
        F.add("headwear", _flip(F, hw_rim))
        F.add("upper", _flip(F, up_rim))
        if F.pose != "seat":
            F.add("lower2", _flip(F, lo_rim))
        return
    if vw == "three_quarter":
        build = float(getattr(F, "build", S.get("build", 1.0)) or 1.0)
        sx = max(0.88, min(1.16, 0.96 + (build - 1.0) * 0.55))
        hw_rim = F._wrap_crown_for_view(kirita_rim_raw) if hasattr(F, "_wrap_crown_for_view") else kirita_rim_raw
        up_rim = f'<path d="M388 948 Q408 914 456 918 M642 940 Q622 916 594 914" fill="none" stroke="{rim}" stroke-width="3.6" opacity=".62" stroke-linecap="round"/>'
        lo_rim = f'<path d="M414 1286 L406 1728 M654 1286 L664 1728" fill="none" stroke="{rim}" stroke-width="4.0" opacity=".50" stroke-linecap="round"/>'
        F.add("headwear", _flip(F, hw_rim))
        F.add("upper", _flip(F, _wrap_x_deva(up_rim, 540.0, sx)))
        if F.pose != "seat":
            F.add("lower2", _flip(F, lo_rim))
        return
    # Front view
    up_rim = f'<path d="M366 952 Q380 912 442 920 M714 952 Q700 912 638 920" fill="none" stroke="{rim}" stroke-width="4.0" opacity=".62" stroke-linecap="round"/>'
    lo_rim = f'<path d="M406 1288 L398 1730 M674 1288 L682 1730" fill="none" stroke="{rim}" stroke-width="4.2" opacity=".52" stroke-linecap="round"/>'
    F.add("headwear", kirita_rim_raw)
    F.add("upper", up_rim)
    if F.pose != "seat":
        F.add("lower2", lo_rim)

def _dstyle(F, S, gd, gl):
    """dhoti variants drawn over the base drape (pattern fills come from Figure(pattern=...)):
    plain | wide_border (double zari hem + side border on the hanging end) | fishtail (pleated fan between the knees, zig-zag end) | patka (knotted sash, two hanging ends)"""
    vw = getattr(F, "view", "front")
    st, dh = S.get("dstyle", "plain"), S["dhoti"]
    dk, lt = mix(dh, "#221638", .35), mix(dh, "#fff8ec", .4)
    pt = S.get("pattern")
    out_svg = ""
    if pt:   # bolder, two-colour weave laid over the drape (the engine's own pattern is too faint at this scale); folds stay visible through it
        c2 = S.get("pat2") or mix(dh, "#fff8ec" if sum(int(dh[i:i + 2], 16) for i in (1, 3, 5)) < 380 else "#221638", .55)
        pid = f"{F.uid}_dp"
        body = {"stripes": f'<rect width="44" height="44" fill="none"/><rect x="0" width="12" height="44" fill="{c2}"/><rect x="18" width="4" height="44" fill="{gd}"/>',
                "checks": f'<rect width="56" height="56" fill="none"/><rect width="28" height="56" fill="{c2}" opacity=".6"/><rect width="56" height="28" fill="{c2}" opacity=".6"/><path d="M0 0 H56 M0 0 V56" stroke="{gd}" stroke-width="3"/>',
                "dots": f'<circle cx="14" cy="14" r="7" fill="{gd}"/><circle cx="14" cy="14" r="3" fill="{c2}"/><circle cx="42" cy="42" r="7" fill="{gd}"/><circle cx="42" cy="42" r="3" fill="{c2}"/>'}[pt]
        sz = 44 if pt == "stripes" else 56
        F.defs.append(f'<pattern id="{pid}" width="{sz}" height="{sz}" patternUnits="userSpaceOnUse">{body}</pattern>')
        if vw == "side":
            out_svg += f'<path d="M448 1262 L610 1262 L624 1734 Q528 1762 426 1734 Z" fill="url(#{pid})" opacity=".58" stroke="none"/>'
        elif vw == "three_quarter":
            out_svg += f'<path d="M412 1260 L654 1260 L674 1736 Q536 1766 392 1736 Z" fill="url(#{pid})" opacity=".60" stroke="none"/>'
        else:
            out_svg += f'<path d="M404 1260 L676 1260 L706 1736 Q540 1768 374 1736 Z" fill="url(#{pid})" opacity=".62" stroke="none"/>'
    if st == "wide_border":
        if vw == "side":
            out_svg += (f'<path d="M426 1700 H626" stroke="{gd}" stroke-width="20"/><path d="M428 1678 H624" stroke="{dk}" stroke-width="7"/>'
                        + "".join(f'<path d="M{436 + i * 25} 1720 l9 -11 l9 11 l-9 11 Z" fill="{gl}" stroke-width="3"/>' for i in range(7))
                        + f'<path d="M578 1300 V1590" stroke="{gd}" stroke-width="8" opacity=".92"/>')
        elif vw == "three_quarter":
            out_svg += (f'<path d="M404 1700 H668" stroke="{gd}" stroke-width="21"/><path d="M406 1676 H666" stroke="{dk}" stroke-width="7.5"/>'
                        + "".join(f'<path d="M{416 + i * 24} 1722 l10 -12 l10 12 l-10 12 Z" fill="{gl}" stroke-width="3"/>' for i in range(10))
                        + f'<path d="M614 1300 V1590" stroke="{gd}" stroke-width="8.5" opacity=".95"/>')
        else:
            out_svg += (f'<path d="M398 1700 H684" stroke="{gd}" stroke-width="22"/><path d="M400 1676 H682" stroke="{dk}" stroke-width="8"/>'
                        + "".join(f'<path d="M{410 + i * 24} 1722 l10 -12 l10 12 l-10 12 Z" fill="{gl}" stroke-width="3"/>' for i in range(11))
                        + f'<path d="M626 1300 V1590 M716 1300 V1590" stroke="{gd}" stroke-width="9" opacity=".95"/>')
    elif st == "fishtail":
        if vw == "side":
            pts = "M534 1288 L600 1288 L614 1736 " + "".join(f"L{614 - (i + 1) * 18:.0f} {1736 + (18 if i % 2 == 0 else -4)} " for i in range(5)) + "L524 1736 Z"
            out_svg += (f'<path d="{pts}" fill="{lt}" stroke-width="6.5"/>'
                        + "".join(f'<path d="M{542 + i * 13} 1300 Q{540 + i * 13} 1500 {528 + i * 16} 1728" fill="none" stroke="{dk}" stroke-width="3.5" opacity=".55"/>' for i in range(5))
                        + f'<path d="M524 1734 L614 1734" stroke="{gd}" stroke-width="9"/>')
        elif vw == "three_quarter":
            pts = "M508 1290 L598 1290 L618 1740 " + "".join(f"L{618 - (i + 1) * 26:.0f} {1740 + (20 if i % 2 == 0 else -4)} " for i in range(7)) + "L488 1740 Z"
            out_svg += (f'<path d="{pts}" fill="{lt}" stroke-width="6.8"/>'
                        + "".join(f'<path d="M{516 + i * 14} 1300 Q{512 + i * 15} 1500 {488 + i * 18} 1730" fill="none" stroke="{dk}" stroke-width="3.8" opacity=".55"/>' for i in range(7))
                        + f'<path d="M488 1736 L618 1736" stroke="{gd}" stroke-width="9.5"/>')
        else:
            pts = "M492 1290 L588 1290 L610 1740 " + "".join(f"L{610 - (i + 1) * 28.5:.0f} {1740 + (22 if i % 2 == 0 else -4)} " for i in range(7)) + "L470 1740 Z"
            out_svg += (f'<path d="{pts}" fill="{lt}" stroke-width="7"/>'
                        + "".join(f'<path d="M{500 + i * 15} 1300 Q{496 + i * 16} 1500 {470 + i * 20} 1730" fill="none" stroke="{dk}" stroke-width="4" opacity=".55"/>' for i in range(7))
                        + f'<path d="M470 1736 L610 1736" stroke="{gd}" stroke-width="10"/>')
    elif st == "patka":
        if vw == "side":
            # Tucked flush inside the slim side waist/hip silhouette (fixes Vayu build=0.9 side overhang)
            out_svg += (f'<path d="M460 1230 H596 V1268 H460 Z" fill="{S.get("sash")}" stroke-width="6.2"/><circle cx="556" cy="1250" r="15.5" fill="{S.get("sash")}" stroke-width="5.2"/>'
                        f'<path d="M548 1260 Q536 1354 544 1456 L570 1448 Q570 1352 566 1264 Z" fill="{S.get("sash")}" stroke-width="5.2"/>'
                        f'<path d="M562 1260 Q578 1336 588 1422 L564 1434 Q556 1352 556 1264 Z" fill="{S.get("sash")}" stroke-width="5.2"/>'
                        f'<path d="M546 1448 L568 1442 M566 1430 L586 1418" stroke="{gd}" stroke-width="6.8"/>')
        elif vw == "three_quarter":
            out_svg += (f'<path d="M410 1226 H654 V1270 H410 Z" fill="{S.get("sash")}" stroke-width="6.8"/><circle cx="556" cy="1252" r="19" fill="{S.get("sash")}" stroke-width="5.8"/>'
                        f'<path d="M546 1262 Q518 1360 528 1468 L562 1458 Q564 1360 562 1266 Z" fill="{S.get("sash")}" stroke-width="5.8"/>'
                        f'<path d="M564 1262 Q592 1340 610 1428 L578 1446 Q562 1360 560 1266 Z" fill="{S.get("sash")}" stroke-width="5.8"/>'
                        f'<path d="M530 1460 L560 1452 M582 1442 L608 1422" stroke="{gd}" stroke-width="7.5"/>')
        else:
            out_svg += (f'<path d="M404 1226 H678 V1270 H404 Z" fill="{S.get("sash")}" stroke-width="7"/><circle cx="540" cy="1252" r="20" fill="{S.get("sash")}" stroke-width="6"/>'
                        f'<path d="M530 1262 Q500 1360 512 1470 L548 1460 Q550 1360 548 1266 Z" fill="{S.get("sash")}" stroke-width="6"/><path d="M550 1262 Q580 1340 600 1430 L566 1448 Q548 1360 546 1266 Z" fill="{S.get("sash")}" stroke-width="6"/>'
                        f'<path d="M514 1462 L546 1454 M570 1444 L598 1424" stroke="{gd}" stroke-width="8"/>')
    if out_svg:
        F.add("lower2", _flip(F, out_svg))


def _mukuta_detail(F, S, gd, gl):
    """Seated royal mukuta diadem brow-band with flush two-tier warm-plum brow-cast shadows, carved gold arches, pearl festoons, and forehead gem across front, 3/4, and side."""
    vw = _norm_view(getattr(F, "view", "front"))
    g_gd = _register_deva_grads(F, gd, gl)
    dk = mix(gd, "#4a2c10", 0.44)
    gem_c = S.get("gem", "#c0392b")
    # Coordinates in canonical front kirita frame (base band y~592..626, center x=540)
    diadem_raw = (
        f'<path d="M422 612 Q540 572 658 612 L652 632 Q540 594 428 632 Z" fill="url(#{g_gd})" stroke-width="5.6"/>'
        f'<path d="M430 615 Q540 578 650 615" fill="none" stroke="{gl}" stroke-width="3.4" opacity=".90"/>'
        f'<path d="M432 627 Q540 590 648 627" fill="none" stroke="{dk}" stroke-width="2.8" opacity=".55"/>'
        # Carved lotus arch crest on lower tier + pearl festoon beads
        f'<path d="M466 594 Q502 558 540 572 Q578 558 614 594" fill="none" stroke="{gl}" stroke-width="3.6" opacity=".82"/>'
        + "".join(
            f'<circle cx="{448 + i * 23}" cy="{616 - 14 * math.sin(i * math.pi / 8):.0f}" r="3.6" fill="#fff6dc" stroke="{dk}" stroke-width="1.6"/>'
            for i in range(9)
        )
        # Central forehead jewel (lalata-ratna) seated on the brow band
        + f'<path d="M540 574 L552 592 L540 610 L528 592 Z" fill="{gem_c}" stroke-width="3.2"/>'
        f'<circle cx="537" cy="588" r="2.6" fill="#fffaf0" stroke="none" opacity=".92"/>'
        # Side crown ear-flanges (karnapatra) seated cleanly at temple base
        f'<path d="M424 612 Q404 624 410 648 Q424 644 432 628 Z" fill="url(#{g_gd})" stroke-width="4.4"/>'
        f'<path d="M656 612 Q676 624 670 648 Q656 644 648 628 Z" fill="url(#{g_gd})" stroke-width="4.4"/>'
        f'<circle cx="418" cy="632" r="4.2" fill="{gem_c}" stroke-width="2"/><circle cx="662" cy="632" r="4.2" fill="{gem_c}" stroke-width="2"/>'
    )
    if vw == "three_quarter":
        # Two-tier flush warm-plum brow-cast shadow + seated golden lower circlet hugging the 3/4 hairline
        brow_shadow_tq = (
            f'<g stroke-linecap="round">'
            f'<path d="M450 632 Q544 610 632 628" fill="none" stroke="#3a2418" stroke-width="12.0" opacity="0.22"/>'
            f'<path d="M458 627 Q544 607 624 623" fill="none" stroke="#3a2418" stroke-width="6.4" opacity="0.36"/>'
            # Upper-tier filigree pearl-arch framing the kirita tiers cleanly
            f'<path d="M494 552 Q546 536 596 552" fill="none" stroke="#fff6dc" stroke-width="2.8" stroke-dasharray="2 8" opacity="0.90"/>'
            f'<path d="M510 476 Q546 464 582 476" fill="none" stroke="{gl}" stroke-width="2.4" stroke-dasharray="2 7" opacity="0.82"/>'
            f'</g>'
        )
        wrapped = F._wrap_crown_for_view(diadem_raw) if hasattr(F, "_wrap_crown_for_view") else diadem_raw
        # Nudge diadem down +5px to seat completely flush onto the 3/4 forehead dome
        F.add("headwear", _flip(F, brow_shadow_tq + f'<g transform="translate(0 5)">{wrapped}</g>'))
    elif vw == "side":
        hm = F._head_metrics_side() if hasattr(F, "_head_metrics_side") else {}
        cx_h = (float(hm.get("occ_x", 456.0)) + float(hm.get("fore_x", 627.0))) * 0.5
        ty = float(hm.get("top_y", 598.0))
        # Two-tier flush warm-plum brow-cast shadow + seated profile temple clasp
        brow_shadow_side = (
            f'<g stroke-linecap="round">'
            f'<path d="M{cx_h - 66:.0f} {ty + 30:.0f} Q{cx_h + 6:.0f} {ty + 13:.0f} {cx_h + 78:.0f} {ty + 30:.0f}" fill="none" stroke="#3a2418" stroke-width="12.0" opacity="0.22"/>'
            f'<path d="M{cx_h - 58:.0f} {ty + 25:.0f} Q{cx_h + 6:.0f} {ty + 10:.0f} {cx_h + 70:.0f} {ty + 25:.0f}" fill="none" stroke="#3a2418" stroke-width="6.2" opacity="0.36"/>'
            # Upper-tier filigree arches framing the kirita tiers cleanly in side profile
            f'<path d="M{cx_h - 32:.0f} {ty - 46:.0f} Q{cx_h + 4:.0f} {ty - 60:.0f} {cx_h + 38:.0f} {ty - 44:.0f}" fill="none" stroke="#fff6dc" stroke-width="2.6" stroke-dasharray="2 8" opacity="0.88"/>'
            f'<path d="M{cx_h - 22:.0f} {ty - 120:.0f} Q{cx_h + 4:.0f} {ty - 130:.0f} {cx_h + 28:.0f} {ty - 118:.0f}" fill="none" stroke="{gl}" stroke-width="2.2" stroke-dasharray="2 7" opacity="0.82"/>'
            f'</g>'
        )
        wrapped = F._wrap_crown_for_view(diadem_raw) if hasattr(F, "_wrap_crown_for_view") else diadem_raw
        # Nudge diadem down +6px to seat completely flush onto the side skull/forehead hairline
        F.add("headwear", _flip(F, brow_shadow_side + f'<g transform="translate(0 6)">{wrapped}</g>'))
    else:
        F.add("headwear", diadem_raw)

def _halo_seat_nimbus(F, S, gd, gl):
    """Aligned inner solar/lunar filigree nimbus ring seated cleanly behind Surya/Chandra head in side & 3/4 views."""
    vw = getattr(F, "view", "front")
    tk = S.get("tilak", "")
    ak = (S.get("aura") or ("",))[0]
    if tk != "surya" and ak not in ("rays", "moon"):
        return
    if vw == "side" and hasattr(F, "_head_metrics_side"):
        hm = F._head_metrics_side()
        cx_raw = (hm["occ_x"] + hm["fore_x"]) * 0.5
        cx = round(cx_raw if getattr(F, "facing", 1) >= 0 else (1080.0 - cx_raw), 1)
    elif vw == "three_quarter":
        cx = 544.0 if getattr(F, "facing", 1) >= 0 else 536.0
    else:
        cx = 540.0
    cy = 745.0
    is_moon = (ak == "moon")
    ring_c = "#dce4f4" if is_moon else "#f4c448"
    rim_c = "#8fa2c4" if is_moon else "#c8481c"
    dots = "".join(
        f'<circle cx="{cx + 184 * math.cos(i * math.pi / 12):.0f}" cy="{cy + 184 * math.sin(i * math.pi / 12):.0f}" r="4.8" fill="#fff6dc" stroke="{rim_c}" stroke-width="1.8" opacity=".9"/>'
        for i in range(24)
    )
    nimbus = (
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="196" fill="none" stroke="{ring_c}" stroke-width="5.5" opacity=".78"/>'
        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="172" fill="none" stroke="{rim_c}" stroke-width="3.2" stroke-dasharray="12 10" opacity=".68"/>'
        + dots
    )
    F.add("back", f'<g>{nimbus}</g>')

def _mv_makara_kundala_svg(x, y, gd=GOLD, gem_col=RED, scale=1.0, flip=1):
    """Single earlobe-anchored ornate Indian Makara-Kundala golden earring (curled mythical scroll + gem cabochon + twin-highlight pearl finial)."""
    s = float(scale)
    fl = 1 if flip >= 0 else -1
    return (
        f'<g transform="translate({x:.1f} {y:.1f}) scale({s * fl:.3f} {s:.3f})">'
        # Top stud ring & gem cabochon seated cleanly on exact earlobe
        f'<circle cx="0" cy="0" r="11.2" fill="{gd}" stroke="{INK}" stroke-width="3.2"/>'
        f'<circle cx="0" cy="0" r="8.2" fill="none" stroke="#fff6dc" stroke-width="1.4" stroke-dasharray="1 4" opacity="0.84"/>'
        f'<circle cx="0" cy="0" r="5.0" fill="{gem_col}" stroke="{INK}" stroke-width="1.2"/>'
        f'<circle cx="-1.8" cy="-1.8" r="1.8" fill="#fffaf0" stroke="none"/>'
        # Curled S-scroll Makara body sweeping gracefully below earlobe
        f'<path d="M-4 9 C-15 14 -14 29 -2 33 C9 36 15 26 8 18 C4 14 -1 16 1 21" '
        f'fill="none" stroke="{INK}" stroke-width="9.0" stroke-linecap="round"/>'
        f'<path d="M-4 9 C-15 14 -14 29 -2 33 C9 36 15 26 8 18 C4 14 -1 16 1 21" '
        f'fill="none" stroke="{gd}" stroke-width="5.0" stroke-linecap="round"/>'
        f'<path d="M-5 11 C-11 16 -10 26 -2 30" fill="none" stroke="#fff6dc" stroke-width="2.1" opacity="0.90" stroke-linecap="round"/>'
        # Flared lotus-fin crest & dangling triple-pearl jhumka finial
        f'<path d="M8 18 Q17 12 18 21 Q13 26 8 22 Z" fill="{gd}" stroke="{INK}" stroke-width="2.0"/>'
        f'<circle cx="-7" cy="36" r="3.4" fill="#fff6dc" stroke="{INK}" stroke-width="1.5"/>'
        f'<circle cx="5" cy="36" r="3.4" fill="#fff6dc" stroke="{INK}" stroke-width="1.5"/>'
        f'<circle cx="-1" cy="40" r="5.0" fill="#fffaf0" stroke="{INK}" stroke-width="2.0"/>'
        f'<circle cx="-2.5" cy="38.4" r="1.7" fill="#ffe9b3" stroke="none"/>'
        f'</g>'
    )

def _kundala_detail(F, S, gd, gl):
    """Single earlobe-anchored ornate Makara-Kundalas in side & 3/4 views (zero double-earrings or cheek overlap), symmetric lotus-drop kundalas in front."""
    vw = _norm_view(getattr(F, "view", "front"))
    g_gd = _register_deva_grads(F, gd, gl)
    dk = mix(gd, "#4a2c10", 0.45)
    gem_c = S.get("gem", "#c0392b")

    if vw == "side":
        hm = F._head_metrics_side() if hasattr(F, "_head_metrics_side") else {}
        ex = float(hm.get("ear_x", 500.0)) - 2.0
        ey = float(hm.get("ear_y", 764.0)) + 32.0
        F.add("head_fx", _flip(F, _mv_makara_kundala_svg(ex, ey, gd=gd, gem_col=gem_c, scale=0.98, flip=1)))
        return
    if vw == "three_quarter":
        _hw = ch.FACES.get(getattr(F, "face", "oval"), ch.FACES["oval"])[0]
        _elx = 540.0 - _hw - 8.0
        F.add("head_fx", _flip(F, _mv_makara_kundala_svg(_elx, 794.0, gd=gd, gem_col=gem_c, scale=1.02, flip=1)))
        return

    def _drop(cx, cy, sc=1.0):
        return (
            f'<g transform="translate({cx:.1f} {cy:.1f}) scale({sc:.2f})">'
            f'<circle cx="0" cy="0" r="19" fill="url(#{g_gd})" stroke-width="4.6"/>'
            f'<circle cx="0" cy="0" r="13.5" fill="none" stroke="{gl}" stroke-width="2.4" opacity=".88"/>'
            f'<circle cx="0" cy="0" r="7.5" fill="{gem_c}" stroke-width="2.6"/>'
            f'<circle cx="-2.4" cy="-2.4" r="2.4" fill="#fffaf0" stroke="none" opacity=".92"/>'
            f'<path d="M-8 17 Q0 28 8 17 L4 34 Q0 42 -4 34 Z" fill="url(#{g_gd})" stroke-width="3.4"/>'
            f'<circle cx="0" cy="39" r="4.8" fill="#fff6dc" stroke="{dk}" stroke-width="2.0"/>'
            f'<circle cx="-11" cy="24" r="3.4" fill="#fff6dc" stroke="{dk}" stroke-width="1.6"/>'
            f'<circle cx="11" cy="24" r="3.4" fill="#fff6dc" stroke="{dk}" stroke-width="1.6"/>'
            f'</g>'
        )
    F.add("head_fx", _drop(392.0, 798.0, 0.96) + _drop(688.0, 798.0, 0.96))

def _mv_divine_eyes_side_tq(F):
    """v66.0 Track C: Sculpted upper-lash rims, warm upper-lid crease, warm amber iris depth,
    and twin warm-ivory eye catchlights for 3/4 and side views (auto-skips closed/blinking eyes)."""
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
            wing_dx = (-7.5 if idx_e == 0 else 5.5)
            wing_dy = -3.8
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
            parts.append(
                f'<path d="{crease_d}" fill="none" stroke="{sk_shade}" stroke-width="2.4" opacity="0.46" stroke-linecap="round"/>'
                f'<path d="{lash_d}" fill="none" stroke="{INK}" stroke-width="{6.2 if idx_e == 0 else 5.4:.1f}" stroke-linecap="round"/>'
                f'<path d="M{px_ - 5.2 * x_sc:.1f} {py_ + 3.4:.1f} Q{px_:.1f} {py_ + 6.4:.1f} {px_ + 5.2 * x_sc:.1f} {py_ + 3.4:.1f}" '
                f'fill="none" stroke="#c88a48" stroke-width="2.3" opacity="0.62" stroke-linecap="round"/>'
                f'<circle cx="{px_ - 3.8 * x_sc:.1f}" cy="{py_ - 3.6:.1f}" r="{3.1 * x_sc:.2f}" fill="#fffaf0" stroke="none"/>'
                f'<circle cx="{px_ + 3.2 * x_sc:.1f}" cy="{py_ + 3.0:.1f}" r="{1.55 * x_sc:.2f}" fill="#ffe9b3" opacity="0.92" stroke="none"/>'
            )
        F.add("face", _flip(F, f'<g>{"".join(parts)}</g>'))
    else:
        hm = F._head_metrics_side() if hasattr(F, "_head_metrics_side") else {}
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
        F.add("face", _flip(F,
              f'<g>'
              f'<path d="M{x_back - 4.5:.1f} {ey - 0.8:.1f} Q{ex - 1.0:.1f} {ey - ry_s * 1.38:.1f} {x_ufront + 4.8:.1f} {y_ufront - 2.0:.1f}" '
              f'fill="none" stroke="{INK}" stroke-width="6.8" stroke-linecap="round"/>'
              f'<path d="M{x_back - 1.5:.1f} {ey + 0.6:.1f} Q{x_back - 6.5:.1f} {ey - 2.4:.1f} {x_back - 9.5:.1f} {ey - 5.2:.1f}" '
              f'fill="none" stroke="{INK}" stroke-width="2.8" stroke-linecap="round"/>'
              f'<path d="M{x_ufront + 2.0:.1f} {y_ufront - 1.2:.1f} q5.5 -2.6 8.2 -5.2" '
              f'fill="none" stroke="{INK}" stroke-width="2.8" stroke-linecap="round"/>'
              f'<ellipse cx="{ix - 0.3:.1f}" cy="{iy + 3.4:.1f}" rx="{irx * 0.56:.1f}" ry="2.4" fill="#c88a48" opacity="0.68" stroke="none"/>'
              f'<circle cx="{ix + 1.4:.1f}" cy="{iy - 3.6:.1f}" r="2.9" fill="#fffaf0" stroke="none"/>'
              f'<circle cx="{ix - 1.5:.1f}" cy="{iy + 3.3:.1f}" r="1.45" fill="#ffe9b3" opacity="0.92" stroke="none"/>'
              f'</g>'))

def _fierce_face_detail(F, S):
    """Crisp Vedic brow & sculpted beard/mustache contours for Agni, Yama, Brihaspati, Varuna, Indra, and Kubera in side & 3/4 views."""
    vw = _norm_view(getattr(F, "view", "front"))
    tk = S.get("tilak", "")
    if tk not in ("agni", "yama", "brihaspati", "indra", "varuna", "kubera"):
        return
    if vw == "side":
        hm = F._head_metrics_side() if hasattr(F, "_head_metrics_side") else {}
        ex = float(hm.get("eye_x", 602.0))
        ey = float(hm.get("eye_y", 748.0))
        nx = float(hm.get("nose_x", 660.0))
        ny = float(hm.get("nose_y", 795.0))
        if tk == "agni":
            svg = (
                # Fierce thickened fiery auburn brow hugging the exact side brow ridge
                f'<path d="M{ex - 26:.0f} {ey - 23:.0f} Q{ex - 2:.0f} {ey - 31:.0f} {ex + 20:.0f} {ey - 21:.0f} L{ex + 17:.0f} {ey - 29:.0f} Q{ex - 2:.0f} {ey - 38:.0f} {ex - 28:.0f} {ey - 28:.0f} Z" fill="#5e1e0c" stroke="{INK}" stroke-width="2.2"/>'
                f'<path d="M{ex - 24:.0f} {ey - 29:.0f} Q{ex - 2:.0f} {ey - 36:.0f} {ex + 16:.0f} {ey - 28:.0f}" fill="none" stroke="#f0a848" stroke-width="2.6" opacity=".84" stroke-linecap="round"/>'
                # Sculpted upturned fiery mustache seated flush on upper lip
                f'<path d="M{nx - 24:.0f} {ny + 42:.0f} Q{nx - 38:.0f} {ny + 47:.0f} {nx - 52:.0f} {ny + 34:.0f} Q{nx - 42:.0f} {ny + 55:.0f} {nx - 20:.0f} {ny + 49:.0f} Z" fill="#6e240e" stroke="{INK}" stroke-width="2.4"/>'
                f'<path d="M{nx - 25:.0f} {ny + 44:.0f} Q{nx - 38:.0f} {ny + 48:.0f} {nx - 47:.0f} {ny + 38:.0f}" fill="none" stroke="#e89440" stroke-width="2.2" opacity=".80" stroke-linecap="round"/>'
                # Crisp flame-tapered auburn goatee contour seated on side chin
                f'<path d="M{nx - 38:.0f} {ny + 74:.0f} Q{nx - 28:.0f} {ny + 106:.0f} {nx - 18:.0f} {ny + 114:.0f} Q{nx - 16:.0f} {ny + 94:.0f} {nx - 20:.0f} {ny + 72:.0f} Z" fill="#6e240e" stroke="{INK}" stroke-width="2.6"/>'
                f'<path d="M{nx - 30:.0f} {ny + 80:.0f} Q{nx - 24:.0f} {ny + 98:.0f} {nx - 20:.0f} {ny + 106:.0f}" fill="none" stroke="#e89440" stroke-width="2.0" opacity=".76" stroke-linecap="round"/>'
            )
            F.add("face", _flip(F, svg))
        elif tk == "yama":
            svg = (
                # High-contrast fierce furrowed brow hugging exact brow ridge with warm bronze upper rim
                f'<path d="M{ex - 28:.0f} {ey - 22:.0f} Q{ex - 2:.0f} {ey - 32:.0f} {ex + 22:.0f} {ey - 19:.0f} L{ex + 19:.0f} {ey - 29:.0f} Q{ex - 2:.0f} {ey - 40:.0f} {ex - 30:.0f} {ey - 28:.0f} Z" fill="#241b2c" stroke="{INK}" stroke-width="2.4"/>'
                f'<path d="M{ex - 25:.0f} {ey - 29:.0f} Q{ex - 2:.0f} {ey - 38:.0f} {ex + 18:.0f} {ey - 28:.0f}" fill="none" stroke="#d4aa78" stroke-width="2.8" opacity=".82" stroke-linecap="round"/>'
                # Sharp imperial handlebar mustache seated flush on upper lip with crisp bronze catchlight
                f'<path d="M{nx - 22:.0f} {ny + 40:.0f} Q{nx - 40:.0f} {ny + 48:.0f} {nx - 58:.0f} {ny + 29:.0f} Q{nx - 44:.0f} {ny + 57:.0f} {nx - 18:.0f} {ny + 49:.0f} Z" fill="#241b2c" stroke="{INK}" stroke-width="2.6"/>'
                f'<path d="M{nx - 24:.0f} {ny + 43:.0f} Q{nx - 40:.0f} {ny + 49:.0f} {nx - 53:.0f} {ny + 33:.0f}" fill="none" stroke="#c8a074" stroke-width="2.4" opacity=".78" stroke-linecap="round"/>'
                # Crisp sculpted French-beard jaw & chin contour in side profile
                f'<path d="M{nx - 52:.0f} {ny + 56:.0f} Q{nx - 42:.0f} {ny + 88:.0f} {nx - 20:.0f} {ny + 98:.0f} Q{nx - 14:.0f} {ny + 84:.0f} {nx - 18:.0f} {ny + 68:.0f} Q{nx - 32:.0f} {ny + 74:.0f} {nx - 52:.0f} {ny + 56:.0f} Z" fill="#241b2c" stroke="{INK}" stroke-width="2.6"/>'
                f'<path d="M{nx - 44:.0f} {ny + 68:.0f} Q{nx - 34:.0f} {ny + 84:.0f} {nx - 22:.0f} {ny + 90:.0f}" fill="none" stroke="#c8a074" stroke-width="2.0" opacity=".70" stroke-linecap="round"/>'
            )
            F.add("face", _flip(F, svg))
        elif tk == "brihaspati":
            svg = (
                # Dignified sage-gold/ivory brows & flowing guru mustache + beard contour in side profile
                f'<path d="M{ex - 26:.0f} {ey - 24:.0f} Q{ex - 2:.0f} {ey - 34:.0f} {ex + 18:.0f} {ey - 22:.0f} L{ex + 16:.0f} {ey - 29:.0f} Q{ex - 2:.0f} {ey - 40:.0f} {ex - 28:.0f} {ey - 29:.0f} Z" fill="#d8ccb0" stroke="{INK}" stroke-width="2.2"/>'
                f'<path d="M{ex - 22:.0f} {ey - 29:.0f} Q{ex - 2:.0f} {ey - 36:.0f} {ex + 14:.0f} {ey - 27:.0f}" fill="none" stroke="#fffaf0" stroke-width="2.2" opacity=".90" stroke-linecap="round"/>'
                f'<path d="M{nx - 22:.0f} {ny + 42:.0f} Q{nx - 42:.0f} {ny + 48:.0f} {nx - 58:.0f} {ny + 56:.0f} Q{nx - 40:.0f} {ny + 58:.0f} {nx - 18:.0f} {ny + 50:.0f} Z" fill="#e6dcc2" stroke="{INK}" stroke-width="2.4"/>'
                f'<path d="M{nx - 24:.0f} {ny + 45:.0f} Q{nx - 40:.0f} {ny + 50:.0f} {nx - 52:.0f} {ny + 54:.0f}" fill="none" stroke="#fffaf0" stroke-width="2.0" opacity=".88" stroke-linecap="round"/>'
                f'<path d="M{nx - 66:.0f} {ny + 52:.0f} Q{nx - 58:.0f} {ny + 122:.0f} {nx - 24:.0f} {ny + 162:.0f} Q{nx - 8:.0f} {ny + 126:.0f} {nx - 14:.0f} {ny + 74:.0f}" fill="none" stroke="{INK}" stroke-width="4.2" stroke-linecap="round"/>'
                f'<path d="M{nx - 56:.0f} {ny + 68:.0f} Q{nx - 46:.0f} {ny + 114:.0f} {nx - 26:.0f} {ny + 146:.0f} M{nx - 38:.0f} {ny + 76:.0f} Q{nx - 30:.0f} {ny + 112:.0f} {nx - 20:.0f} {ny + 138:.0f}" fill="none" stroke="#fffaf0" stroke-width="2.4" opacity=".82" stroke-linecap="round"/>'
            )
            F.add("face", _flip(F, svg))
        elif tk == "varuna":
            svg = (
                f'<path d="M{nx - 24:.0f} {ny + 42:.0f} Q{nx - 38:.0f} {ny + 48:.0f} {nx - 50:.0f} {ny + 38:.0f}" fill="none" stroke="#a6c4d0" stroke-width="2.4" opacity=".76" stroke-linecap="round"/>'
                f'<path d="M{nx - 56:.0f} {ny + 70:.0f} Q{nx - 44:.0f} {ny + 112:.0f} {nx - 26:.0f} {ny + 142:.0f} M{nx - 38:.0f} {ny + 78:.0f} Q{nx - 28:.0f} {ny + 110:.0f} {nx - 20:.0f} {ny + 132:.0f}" fill="none" stroke="#8caab8" stroke-width="2.2" opacity=".68" stroke-linecap="round"/>'
            )
            F.add("face", _flip(F, svg))
        elif tk in ("indra", "kubera"):
            svg = f'<path d="M{nx - 24:.0f} {ny + 42:.0f} Q{nx - 38:.0f} {ny + 48:.0f} {nx - 50:.0f} {ny + 36:.0f}" fill="none" stroke="#c8a470" stroke-width="2.4" opacity=".74" stroke-linecap="round"/>'
            F.add("face", _flip(F, svg))
        return

    if vw == "three_quarter":
        if tk == "agni":
            svg = (
                # Fierce thickened fire brows hugging exact 3/4 brow lines
                f'<path d="M500 726 Q524 714 548 730 L545 720 Q524 706 498 718 Z" fill="#5e1e0c" stroke="{INK}" stroke-width="2.2"/>'
                f'<path d="M590 730 Q610 715 628 725 L626 717 Q609 708 588 721 Z" fill="#5e1e0c" stroke="{INK}" stroke-width="2.2"/>'
                f'<path d="M502 719 Q524 710 544 722 M591 721 Q609 711 625 718" fill="none" stroke="#f0a848" stroke-width="2.4" opacity=".84" stroke-linecap="round"/>'
                # Sculpted upturned mustache seated flush on Agni upper lip
                f'<path d="M582 836 Q558 844 540 829 Q552 851 582 845 Q606 849 620 831 Q604 842 582 836 Z" fill="#6e240e" stroke="{INK}" stroke-width="2.4"/>'
                f'<path d="M546 835 Q562 844 580 839 M586 839 Q602 843 614 835" fill="none" stroke="#e89440" stroke-width="2.1" opacity=".80" stroke-linecap="round"/>'
                # Crisp tapered flame goatee contour on 3/4 chin
                f'<path d="M560 868 Q572 900 584 908 Q596 898 602 868 Q582 878 560 868 Z" fill="#6e240e" stroke="{INK}" stroke-width="2.6"/>'
                f'<path d="M570 874 Q578 892 584 900 M592 874 Q588 890 584 898" fill="none" stroke="#e89440" stroke-width="2.0" opacity=".76" stroke-linecap="round"/>'
            )
            F.add("face", _flip(F, svg))
        elif tk == "yama":
            svg = (
                # Fierce furrowed dark-ebony brows hugging exact 3/4 brow lines with warm bronze catchlight
                f'<path d="M498 728 Q524 714 549 732 L546 720 Q524 704 496 718 Z" fill="#241b2c" stroke="{INK}" stroke-width="2.4"/>'
                f'<path d="M589 732 Q610 714 630 726 L628 717 Q609 706 587 722 Z" fill="#241b2c" stroke="{INK}" stroke-width="2.4"/>'
                f'<path d="M500 719 Q524 708 545 722 M590 721 Q609 709 627 718" fill="none" stroke="#d4aa78" stroke-width="2.6" opacity=".82" stroke-linecap="round"/>'
                # Regal imperial handlebar mustache seated flush on Yama upper lip
                f'<path d="M582 834 Q554 844 532 825 Q546 853 582 845 Q610 851 626 827 Q608 842 582 834 Z" fill="#241b2c" stroke="{INK}" stroke-width="2.6"/>'
                f'<path d="M538 832 Q558 844 580 838 M586 838 Q604 842 620 832" fill="none" stroke="#c8a074" stroke-width="2.2" opacity=".78" stroke-linecap="round"/>'
                # Crisp sculpted French-beard jaw & chin contour in 3/4
                f'<path d="M542 862 Q558 898 584 904 Q608 896 616 862 Q594 878 582 878 Q564 878 542 862 Z" fill="#241b2c" stroke="{INK}" stroke-width="2.6"/>'
                f'<path d="M554 872 Q570 892 584 895 Q598 892 608 872" fill="none" stroke="#c8a074" stroke-width="2.0" opacity=".70" stroke-linecap="round"/>'
            )
            F.add("face", _flip(F, svg))
        elif tk == "brihaspati":
            svg = (
                # Dignified arched sage-ivory brows, guru mustache & flowing sage beard contours in 3/4
                f'<path d="M500 724 Q524 710 546 726 L544 718 Q524 704 498 716 Z" fill="#d8ccb0" stroke="{INK}" stroke-width="2.2"/>'
                f'<path d="M590 726 Q609 712 626 722 L624 715 Q609 706 588 718 Z" fill="#d8ccb0" stroke="{INK}" stroke-width="2.2"/>'
                f'<path d="M502 718 Q524 708 543 720 M591 719 Q609 710 623 716" fill="none" stroke="#fffaf0" stroke-width="2.0" opacity=".90" stroke-linecap="round"/>'
                f'<path d="M582 835 Q554 844 536 854 Q554 858 582 846 Q606 856 620 848 Q604 842 582 835 Z" fill="#e6dcc2" stroke="{INK}" stroke-width="2.4"/>'
                f'<path d="M542 848 Q562 848 580 841 M586 841 Q602 846 614 847" fill="none" stroke="#fffaf0" stroke-width="2.0" opacity=".88" stroke-linecap="round"/>'
                f'<path d="M532 868 Q544 926 582 958 Q616 924 624 868" fill="none" stroke="{INK}" stroke-width="4.2" stroke-linecap="round"/>'
                f'<path d="M548 878 Q556 916 580 944 M582 878 Q584 918 582 948 M608 876 Q602 914 586 942" fill="none" stroke="#fffaf0" stroke-width="2.4" opacity=".84" stroke-linecap="round"/>'
            )
            F.add("face", _flip(F, svg))
        elif tk == "varuna":
            svg = (
                '<path d="M544 834 Q564 842 584 836 M590 836 Q608 840 620 832" fill="none" stroke="#a6c4d0" stroke-width="2.2" opacity=".74" stroke-linecap="round"/>'
                '<path d="M550 878 Q560 916 580 942 M582 880 Q584 918 582 946 M606 876 Q600 912 586 940" fill="none" stroke="#8caab8" stroke-width="2.2" opacity=".68" stroke-linecap="round"/>'
            )
            F.add("face", _flip(F, svg))
        elif tk in ("indra", "kubera"):
            svg = '<path d="M544 834 Q564 842 584 836 M590 836 Q608 840 620 832" fill="none" stroke="#c8a470" stroke-width="2.4" opacity=".74" stroke-linecap="round"/>'
            F.add("face", _flip(F, svg))

def _yajnopavita(F, S, gd, gl):
    """Triple-strand curved diagonal yajnopavita (sacred thread) with warm-ink definition & golden Brahma-granthi knot across front, 3/4, and side views."""
    vw = _norm_view(getattr(F, "view", "front"))
    build = float(getattr(F, "build", S.get("build", 1.0)) or 1.0)
    if vw == "side":
        bm = F._body_metrics_side() if hasattr(F, "_body_metrics_side") else {}
        bx_sh = float(bm.get("bx_sh", 464.0))
        ch_x = float(bm.get("chest_x", 602.0))
        w_x = float(bm.get("waist_x", 596.0))
        mid_x = (bx_sh + ch_x) * 0.56
        svg = (
            f'<g stroke-linecap="round">'
            f'<path d="M{bx_sh + 24:.0f} 964 Q{mid_x:.0f} 1084 {w_x - 4:.0f} 1218" fill="none" stroke="{INK}" stroke-width="12.4" opacity="0.74"/>'
            f'<path d="M{bx_sh + 22:.0f} 965 Q{mid_x - 2:.0f} 1085 {w_x - 7:.0f} 1219" fill="none" stroke="#fff9eb" stroke-width="3.2"/>'
            f'<path d="M{bx_sh + 26:.0f} 963 Q{mid_x + 2:.0f} 1083 {w_x - 3:.0f} 1217" fill="none" stroke="#f2c968" stroke-width="2.5"/>'
            f'<path d="M{bx_sh + 30:.0f} 961 Q{mid_x + 5:.0f} 1081 {w_x + 1:.0f} 1215" fill="none" stroke="#faf2dc" stroke-width="2.5"/>'
            f'<circle cx="{(bx_sh + ch_x) * 0.50:.0f}" cy="1032" r="5.8" fill="{gd}" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="{(bx_sh + ch_x) * 0.50 - 1.2:.0f}" cy="1030.8" r="1.7" fill="#fffaf0" stroke="none"/>'
            f'</g>'
        )
        F.add("upper", _flip(F, svg))
        return
    if vw == "three_quarter":
        sx_tq = 1.0 + max(0.0, build - 1.0) * 0.65
        svg = (
            f'<g stroke-linecap="round">'
            f'<path d="M482 964 Q542 1086 622 1218" fill="none" stroke="{INK}" stroke-width="13.0" opacity="0.74"/>'
            f'<path d="M480 965 Q539 1087 618 1219" fill="none" stroke="#fff9eb" stroke-width="3.3"/>'
            f'<path d="M484 963 Q544 1085 623 1217" fill="none" stroke="#f2c968" stroke-width="2.6"/>'
            f'<path d="M488 961 Q548 1083 627 1215" fill="none" stroke="#faf2dc" stroke-width="2.6"/>'
            f'<circle cx="516" cy="1028" r="6.4" fill="{gd}" stroke="{INK}" stroke-width="2.3"/>'
            f'<circle cx="514.8" cy="1026.5" r="1.8" fill="#fffaf0" stroke="none"/>'
            f'</g>'
        )
        F.add("upper", _flip(F, _wrap_x_deva(svg, 540.0, sx_tq)))
        return
    thread_c = "#f6eed8"
    shadow_c = "#8a6838"
    svg = (
        f'<path d="M454 934 Q550 1072 638 1234" fill="none" stroke="{shadow_c}" stroke-width="12" opacity=".46" stroke-linecap="round"/>'
        f'<path d="M452 934 Q548 1072 636 1234" fill="none" stroke="{thread_c}" stroke-width="4.8" stroke-linecap="round"/>'
        f'<path d="M461 932 Q557 1070 644 1232" fill="none" stroke="{thread_c}" stroke-width="3.8" stroke-linecap="round" opacity=".92"/>'
        f'<path d="M445 936 Q541 1074 629 1236" fill="none" stroke="#e4d4b0" stroke-width="2.8" stroke-linecap="round" opacity=".88"/>'
        f'<circle cx="500" cy="1006" r="6.8" fill="{gd}" stroke-width="2.6"/><circle cx="498" cy="1004" r="2.2" fill="{gl}" stroke="none"/>'
    )
    F.add("upper", svg)

def _necklaces_and_garland(F, S, gd, gl):
    """Layered Kanthi + Hara + Ratna-Hara gold necklaces + continuous floral vanamala or rudraksha mala across front, 3/4, and side torsos."""
    vw = _norm_view(getattr(F, "view", "front"))
    dk = mix(gd, "#4a2c10", 0.45)
    gem_c = S.get("gem", "#c0392b")
    tk = S.get("tilak", "")
    is_rudraksha = tk in ("agni", "yama", "brihaspati")
    build = float(getattr(F, "build", S.get("build", 1.0)) or 1.0)
    fl1, fl2 = {
        "indra": ("#f2c85b", "#e88a9a"),
        "surya": ("#f4a836", "#d94e2a"),
        "chandra": ("#f4efe4", "#9ab0d8"),
        "vayu": ("#f4f2dc", "#84b898"),
        "varuna": ("#f4efe0", "#e696a8"),
        "kubera": ("#f0be48", "#d45436"),
        "kama": ("#f28aa0", "#f6d47a"),
    }.get(tk, ("#f2c45a", "#e68e9c"))

    def _mala_beads(pts):
        out = []
        for idx, (bx, by) in enumerate(pts):
            if is_rudraksha:
                out.append(
                    f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="6.8" fill="#7a3f1e" stroke="{INK}" stroke-width="2.3"/>'
                    f'<circle cx="{bx - 1.6:.1f}" cy="{by - 1.8:.1f}" r="2.0" fill="#c9884a" stroke="none" opacity=".88"/>'
                )
                if idx % 2 == 0:
                    out.append(f'<circle cx="{bx:.1f}" cy="{by + 6.0:.1f}" r="2.2" fill="{gd}" stroke="none"/>')
            else:
                fc = fl1 if idx % 2 == 0 else fl2
                out.append(
                    f'<ellipse cx="{bx - 4:.1f}" cy="{by + 2:.1f}" rx="5.2" ry="3.0" fill="#5e8a4c" stroke="{dk}" stroke-width="1.3" transform="rotate(-24 {bx:.1f} {by:.1f})"/>'
                    f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="7.2" fill="{fc}" stroke="{INK}" stroke-width="2.2"/>'
                    f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="2.6" fill="#fff4d0" stroke="none"/>'
                )
        return "".join(out)

    if vw == "side":
        bm = F._body_metrics_side() if hasattr(F, "_body_metrics_side") else {}
        nk_b = float(bm.get("nk_b", 486.0))
        nk_f = float(bm.get("nk_f", 574.0))
        ch_x = float(bm.get("chest_x", 602.0))
        # Layered Kanthi choker + draped Hara + lower Ratna-Hara loop along exact side chest contour
        hara = (
            f'<g stroke-linecap="round">'
            f'<path d="M{nk_b + 6:.0f} 948 Q{(nk_b + nk_f) * 0.54:.0f} 974 {nk_f + 16:.0f} 958" fill="none" stroke="{INK}" stroke-width="11.6"/>'
            f'<path d="M{nk_b + 6:.0f} 948 Q{(nk_b + nk_f) * 0.54:.0f} 974 {nk_f + 16:.0f} 958" fill="none" stroke="{gd}" stroke-width="6.6"/>'
            f'<path d="M{nk_b + 12:.0f} 950 Q{(nk_b + nk_f) * 0.54:.0f} 972 {nk_f + 12:.0f} 958" fill="none" stroke="#fff6dc" stroke-width="2.3" stroke-dasharray="1 9"/>'
            f'<path d="M{nk_b + 12:.0f} 966 Q{ch_x - 24:.0f} 1024 {ch_x - 2:.0f} 1020" fill="none" stroke="{INK}" stroke-width="9.6"/>'
            f'<path d="M{nk_b + 12:.0f} 966 Q{ch_x - 24:.0f} 1024 {ch_x - 2:.0f} 1020" fill="none" stroke="{gd}" stroke-width="5.4"/>'
            f'<circle cx="{ch_x - 4:.0f}" cy="1020" r="8.2" fill="{gd}" stroke="{INK}" stroke-width="2.5"/>'
            f'<circle cx="{ch_x - 4:.0f}" cy="1020" r="3.8" fill="{gem_c}" stroke="none"/>'
            f'<circle cx="{ch_x - 5.2:.0f}" cy="1018.8" r="1.3" fill="#fffaf0" stroke="none"/>'
            f'<path d="M{nk_b + 18:.0f} 982 Q{ch_x - 30:.0f} 1068 {ch_x - 4:.0f} 1064" fill="none" stroke="{INK}" stroke-width="7.2" opacity="0.72"/>'
            f'<path d="M{nk_b + 18:.0f} 982 Q{ch_x - 30:.0f} 1068 {ch_x - 4:.0f} 1064" fill="none" stroke="{gd}" stroke-width="3.8"/>'
            f'<path d="M{nk_b + 22:.0f} 986 Q{ch_x - 28:.0f} 1064 {ch_x - 6:.0f} 1062" fill="none" stroke="#fffaf0" stroke-width="2.2" stroke-dasharray="1 10"/>'
            f'</g>'
        )
        pts = [(nk_b + 14 + (ch_x - nk_b - 6) * (i / 8.0), 968 + 158 * math.sin((i / 8.0) * math.pi * 0.85)) for i in range(9)]
        d_str = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        mala = f'<path d="{d_str}" fill="none" stroke="{dk}" stroke-width="4.8" opacity=".42" stroke-linecap="round"/>' + _mala_beads(pts)
        F.add("upper", _flip(F, hara + mala))
        return

    if vw == "three_quarter":
        sx_tq = 1.0 + max(0.0, build - 1.0) * 0.65
        hara = (
            f'<g stroke-linecap="round">'
            f'<path d="M498 948 Q554 978 602 948" fill="none" stroke="{INK}" stroke-width="12.2"/>'
            f'<path d="M498 948 Q554 978 602 948" fill="none" stroke="{gd}" stroke-width="7.0"/>'
            f'<path d="M504 950 Q554 976 596 950" fill="none" stroke="#fff6dc" stroke-width="2.4" stroke-dasharray="1 10"/>'
            f'<path d="M480 968 Q556 1044 614 968" fill="none" stroke="{INK}" stroke-width="10.4"/>'
            f'<path d="M480 968 Q556 1044 614 968" fill="none" stroke="{gd}" stroke-width="5.8"/>'
            f'<path d="M486 972 Q556 1038 608 972" fill="none" stroke="#fff6dc" stroke-width="2.3" stroke-dasharray="1 11"/>'
            f'<circle cx="556" cy="1014" r="9.2" fill="{gd}" stroke="{INK}" stroke-width="2.8"/>'
            f'<circle cx="556" cy="1014" r="4.4" fill="{gem_c}" stroke="none"/>'
            f'<circle cx="554.5" cy="1012.5" r="1.5" fill="#fffaf0" stroke="none"/>'
            f'<path d="M474 986 Q556 1094 618 984" fill="none" stroke="{INK}" stroke-width="7.6" opacity="0.72"/>'
            f'<path d="M474 986 Q556 1094 618 984" fill="none" stroke="{gd}" stroke-width="4.0"/>'
            f'<path d="M480 990 Q556 1086 612 988" fill="none" stroke="#fffaf0" stroke-width="2.3" stroke-dasharray="1 12"/>'
            f'</g>'
        )
        pts = [(466 + i * 15.6, 962 + 196 * math.sin(i * math.pi / 10.0)) for i in range(11)]
        d_str = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
        mala = f'<path d="{d_str}" fill="none" stroke="{dk}" stroke-width="5.0" opacity=".40" stroke-linecap="round"/>' + _mala_beads(pts)
        F.add("upper", _flip(F, _wrap_x_deva(hara + mala, 540.0, sx_tq)))
        return

    # Front view
    hara = (
        f'<path d="M452 946 Q540 1036 628 946" fill="none" stroke="{dk}" stroke-width="10" opacity=".30" stroke-linecap="round"/>'
        f'<path d="M452 942 Q540 1032 628 942" fill="none" stroke="{gd}" stroke-width="7.2" stroke-linecap="round"/>'
        f'<path d="M460 942 Q540 1024 620 942" fill="none" stroke="{gl}" stroke-width="2.6" opacity=".86" stroke-linecap="round"/>'
        f'<path d="M540 996 L552 1018 L540 1036 L528 1018 Z" fill="{gem_c}" stroke-width="3"/>'
        f'<circle cx="537" cy="1012" r="2.2" fill="#fffaf0" stroke="none"/>'
    )
    pts = [(452 + i * 17.6, 952 + 236 * math.sin(i * math.pi / 10.0)) for i in range(11)]
    d_str = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    mala = f'<path d="{d_str}" fill="none" stroke="{dk}" stroke-width="5.4" opacity=".34"/>' + _mala_beads(pts)
    F.add("upper", hara + mala)

def _billowing_uttariya(F, S, gd, gl):
    """Wind-swept billowing uttariya silk shoulder scarf with double gold zari borders & tassels across front, 3/4, and side views."""
    vw = getattr(F, "view", "front")
    sa = S["sash"]
    sa_dk = mix(sa, "#221638", 0.36)
    sa_lt = mix(sa, "#fff8ec", 0.44)

    if vw == "side":
        # Billowing wind-swept S-curve silk scarf trailing gracefully behind the shoulder & back (in `back` layer: zero arm/weapon clipping)
        scarf = (
            f'<path d="M472 954 Q404 1002 368 1104 Q336 1212 362 1352 Q342 1390 322 1424 L384 1442 Q414 1350 414 1230 Q426 1114 482 996 Z" fill="{sa}" stroke="{INK}" stroke-width="6.5"/>'
            f'<path d="M470 960 Q406 1008 372 1108 Q342 1214 366 1350" fill="none" stroke="{gd}" stroke-width="8.2"/>'
            f'<path d="M476 968 Q414 1016 380 1114 Q350 1218 372 1348" fill="none" stroke="{gl}" stroke-width="2.6" opacity=".88"/>'
            f'<path d="M466 984 Q414 1084 398 1220 Q396 1316 378 1412" fill="none" stroke="{sa_dk}" stroke-width="3.8" opacity=".48"/>'
            f'<path d="M444 1018 Q396 1110 384 1222" fill="none" stroke="{sa_lt}" stroke-width="3.4" opacity=".60"/>'
            f'<path d="M326 1422 L382 1438" stroke="{gd}" stroke-width="9.0"/>'
            f'<path d="M329 1413 L381 1429" stroke="{gl}" stroke-width="2.8" opacity=".88"/>'
            + "".join(f'<path d="M{330 + i * 11} {1426 + i * 3} l-5 20" stroke="{gd}" stroke-width="3.8" stroke-linecap="round"/>' for i in range(6))
        )
        F.add("back", _flip(F, scarf))
        return

    if vw == "three_quarter":
        left_rib = (
            f'<path d="M412 956 Q336 1030 310 1152 Q292 1266 320 1398 L376 1384 Q356 1262 374 1158 Q392 1062 434 988 Z" fill="{sa}" stroke="{INK}" stroke-width="6.5"/>'
            f'<path d="M410 962 Q338 1034 314 1154 Q298 1264 324 1394" fill="none" stroke="{gd}" stroke-width="8.0"/>'
            f'<path d="M416 968 Q346 1040 322 1158 Q306 1266 330 1390" fill="none" stroke="{gl}" stroke-width="2.6" opacity=".86"/>'
            f'<path d="M394 1014 Q346 1116 348 1248" fill="none" stroke="{sa_lt}" stroke-width="3.4" opacity=".58"/>'
            f'<path d="M322 1394 L374 1382" stroke="{gd}" stroke-width="8.5"/>'
            f'<path d="M324 1386 L372 1374" stroke="{gl}" stroke-width="2.6" opacity=".86"/>'
            + "".join(f'<path d="M{326 + i * 10} {1394 - i * 2} l-3 19" stroke="{gd}" stroke-width="3.6" stroke-linecap="round"/>' for i in range(6))
        )
        right_rib = (
            f'<path d="M642 954 Q706 1028 728 1142 Q740 1248 714 1368 L666 1356 Q686 1246 674 1146 Q660 1054 624 986 Z" fill="{sa}" stroke="{INK}" stroke-width="6.2"/>'
            f'<path d="M644 960 Q704 1032 724 1144 Q734 1248 710 1364" fill="none" stroke="{gd}" stroke-width="7.6"/>'
            f'<path d="M648 966 Q698 1036 718 1146 Q726 1248 704 1360" fill="none" stroke="{gl}" stroke-width="2.4" opacity=".84"/>'
            f'<path d="M668 1354 L712 1366" stroke="{gd}" stroke-width="8.0"/>'
            + "".join(f'<path d="M{672 + i * 8} {1358 + i * 2} l3 17" stroke="{gd}" stroke-width="3.4" stroke-linecap="round"/>' for i in range(6))
        )
        F.add("back", _flip(F, left_rib + right_rib))
        return

    # Front view: symmetric flowing uttariya ribbons behind the elbows/hips
    def _frib(sg):
        x0 = 540 + sg * 150
        x1 = 540 + sg * 206
        x2 = 540 + sg * 214
        x3 = 540 + sg * 194
        x4 = 540 + sg * 154
        return (
            f'<path d="M{x0} 962 Q{x1} 1044 {x2} 1166 Q{x2 + sg * 8} 1272 {x3} 1384 L{x4} 1372 Q{x4 + sg * 18} 1262 {x4 + sg * 10} 1158 Q{x0 + sg * 8} 1064 {x0 - sg * 14} 992 Z" fill="{sa}" stroke-width="6.4"/>'
            f'<path d="M{x0} 968 Q{x1} 1048 {x2} 1168 Q{x2 + sg * 6} 1270 {x3} 1380" fill="none" stroke="{gd}" stroke-width="7.4"/>'
            f'<path d="M{x4} 1370 L{x3} 1382" stroke="{gd}" stroke-width="8"/>'
        )
    F.add("back", _frib(-1) + _frib(1))

def _mv_arm_regalia_bands(F, S, gd, gl):
    """Dynamic arm-aligned curved Keyura armlets with lotus-crest medallions & stacked triple Kankana wrist bangles for 3/4 and side views (zero overlap/clipping)."""
    v = _norm_view(getattr(F, "view", "front"))
    if v == "front":
        return
    arms = getattr(F, "arms", None) or []
    if not arms:
        return
    fd = 1 if getattr(F, "facing", 1) >= 0 else -1
    sw = getattr(F, "sw", 148.0)
    gem_col = S.get("gem", RED)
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
                sw_a = (sw * (0.72 if is_far else 0.94)) - 6.0
                S_pt, E_pt, W_pt = arm.joints(sw_a)
                sx, sy, ex, ey, wx, wy = S_pt[0], S_pt[1], E_pt[0], E_pt[1], W_pt[0], W_pt[1]

            ux, uy = ex - sx, ey - sy
            ul = math.hypot(ux, uy) or 1.0
            nx, ny = -uy / ul, ux / ul
            # Sculpted anatomically curved Keyura armlet centered at t=0.44 along upper arm
            ax, ay = sx + ux * 0.44, sy + uy * 0.44
            aw = 22.0 if not is_far else 19.0
            a1x, a1y = ax - nx * aw, ay - ny * aw
            a2x, a2y = ax + nx * aw, ay + ny * aw
            amx, amy = ax + (ux / ul) * 5.0, ay + (uy / ul) * 5.0
            cx, cy = ax - (ux / ul) * 9.2, ay - (uy / ul) * 9.2
            # Pointed lotus-crest Keyura crown above upper armlet
            tipx, tipy = ax - (ux / ul) * 18.0, ay - (uy / ul) * 18.0
            l1x, l1y = ax - nx * (aw * 0.42) - (ux / ul) * 5.0, ay - ny * (aw * 0.42) - (uy / ul) * 5.0
            l2x, l2y = ax + nx * (aw * 0.42) - (ux / ul) * 5.0, ay + ny * (aw * 0.42) - (uy / ul) * 5.0
            keyura = (
                f'<path d="M{l1x:.1f} {l1y:.1f} Q{tipx:.1f} {tipy:.1f} {l2x:.1f} {l2y:.1f} Z" fill="{gd}" stroke="{INK}" stroke-width="2.6"/>'
                f'<path d="M{a1x:.1f} {a1y:.1f} Q{amx:.1f} {amy:.1f} {a2x:.1f} {a2y:.1f}" fill="none" stroke="{INK}" stroke-width="16.2" stroke-linecap="round"/>'
                f'<path d="M{a1x:.1f} {a1y:.1f} Q{amx:.1f} {amy:.1f} {a2x:.1f} {a2y:.1f}" fill="none" stroke="{gd}" stroke-width="10.0" stroke-linecap="round"/>'
                f'<path d="M{a1x:.1f} {a1y:.1f} Q{amx:.1f} {amy:.1f} {a2x:.1f} {a2y:.1f}" fill="none" stroke="#fff6dc" stroke-width="2.8" stroke-dasharray="2 7" stroke-linecap="round"/>'
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="7.6" fill="{gd}" stroke="{INK}" stroke-width="2.5"/>'
                f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3.6" fill="{gem_col}" stroke="none"/>'
                f'<circle cx="{cx - 1.4:.1f}" cy="{cy - 1.4:.1f}" r="1.3" fill="#fffaf0" stroke="none"/>'
            )

            # Stacked curved Kankana wrist bangles (triple cuff with central gem-studded main bangle) along forearm
            fx, fy = wx - ex, wy - ey
            fl = math.hypot(fx, fy) or 1.0
            fnx, fny = -fy / fl, fx / fl
            bw_b = 17.5 if not is_far else 15.2
            bangles = []
            for idx_b, bt in enumerate((0.78, 0.85, 0.92)):
                bx, by = ex + fx * bt, ey + fy * bt
                b1x, b1y = bx - fnx * bw_b, by - fny * bw_b
                b2x, b2y = bx + fnx * bw_b, by + fny * bw_b
                bmx, bmy = bx + (fx / fl) * 3.6, by + (fy / fl) * 3.6
                sw_in = 10.6 if idx_b == 1 else 8.4
                sw_g = 6.0 if idx_b == 1 else 4.5
                b_seg = (
                    f'<path d="M{b1x:.1f} {b1y:.1f} Q{bmx:.1f} {bmy:.1f} {b2x:.1f} {b2y:.1f}" fill="none" stroke="{INK}" stroke-width="{sw_in:.1f}" stroke-linecap="round"/>'
                    f'<path d="M{b1x:.1f} {b1y:.1f} Q{bmx:.1f} {bmy:.1f} {b2x:.1f} {b2y:.1f}" fill="none" stroke="{gd}" stroke-width="{sw_g:.1f}" stroke-linecap="round"/>'
                    f'<path d="M{b1x:.1f} {b1y:.1f} Q{bmx:.1f} {bmy:.1f} {b2x:.1f} {b2y:.1f}" fill="none" stroke="#fff6dc" stroke-width="1.9" opacity="0.86" stroke-linecap="round"/>'
                )
                if idx_b == 1:
                    b_seg += f'<circle cx="{bmx:.1f}" cy="{bmy:.1f}" r="3.4" fill="{gem_col}" stroke="{INK}" stroke-width="1.4"/><circle cx="{bmx - 1.0:.1f}" cy="{bmy - 1.0:.1f}" r="1.1" fill="#fffaf0" stroke="none"/>'
                bangles.append(b_seg)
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

def _limb_regalia(F, S, gd, gl):
    """Ornate nupura anklets with gem cabochon & ghungroo bells seated cleanly on the ankles across front, 3/4, and side views."""
    if F.pose == "seat":
        return
    vw = _norm_view(getattr(F, "view", "front"))
    g_gd = _register_deva_grads(F, gd, gl)
    dk = mix(gd, "#4a2c10", 0.45)
    gem_c = S.get("gem", "#c0392b")

    def _anklet(cx, cy, rx=20.0, sc=1.0):
        return (
            f'<g transform="translate({cx:.1f} {cy:.1f}) scale({sc:.2f})">'
            f'<path d="M{-rx:.1f} -4 Q0 10 {rx:.1f} -4 L{rx:.1f} 8 Q0 22 {-rx:.1f} 8 Z" fill="url(#{g_gd})" stroke-width="4.2"/>'
            f'<path d="M{-rx + 3:.1f} 0 Q0 12 {rx - 3:.1f} 0" fill="none" stroke="{gl}" stroke-width="2.4" opacity=".88"/>'
            f'<circle cx="0" cy="8" r="5.2" fill="{gem_c}" stroke-width="2.2"/>'
            f'<circle cx="-1.5" cy="6.5" r="1.6" fill="#fffaf0" stroke="none"/>'
            f'<circle cx="{-rx * 0.55:.1f}" cy="11" r="3.0" fill="{gl}" stroke="{dk}" stroke-width="1.4"/>'
            f'<circle cx="{rx * 0.55:.1f}" cy="11" r="3.0" fill="{gl}" stroke="{dk}" stroke-width="1.4"/>'
            f'</g>'
        )

    if vw == "side":
        svg = _anklet(560.0, 1820.0, 18.5, 0.94) + _anklet(520.0, 1820.0, 19.5, 1.0)
        F.add("legs", _flip(F, svg))
        return
    if vw == "three_quarter":
        svg = _anklet(596.0, 1820.0, 19.0, 0.96) + _anklet(498.0, 1820.0, 20.0, 1.0)
        F.add("legs", _flip(F, svg))
        return
    F.add("legs", _anklet(468.0, 1846.0, 20.5, 1.0) + _anklet(612.0, 1846.0, 20.5, 1.0))

def _apply_delegated_deva_parity(F, name, halo_on=True):
    """Apply non-invasive side & 3/4 facial, crown, earring, armlet/bangle, yajnopavita, uttariya, and anklet parity to delegated devas (chandra, kubera)."""
    vw = _norm_view(getattr(F, "view", "front"))
    if vw not in ("side", "three_quarter"):
        return F
    S = SPECS[name]
    gd, gl = S.get("trim", GOLD), "#fff3c0"
    _mv_divine_eyes_side_tq(F)
    _mukuta_detail(F, S, gd, gl)
    _kundala_detail(F, S, gd, gl)
    _yajnopavita(F, S, gd, gl)
    _mv_arm_regalia_bands(F, S, gd, gl)
    _billowing_uttariya(F, S, gd, gl)
    _limb_regalia(F, S, gd, gl)
    if name == "chandra":
        F.add("face", _tilak("chandra", 706, view=F.view, facing=F.facing, F=F))
    if name == "kubera":
        _wire_v80_deva_attire(F, S, gd, gl, armored=True)
    if halo_on and name == "chandra":
        _halo_seat_nimbus(F, S, gd, gl)
    return F

def _wire_v80_deva_attire(F, S, gd, gl, armored=True):
    """Wire v80 authentic Indian armours & royal silk choga into Vedic Devas across front, 3/4, and side views
    and layer v82 gilded chest filigree & royal pauldrons with zero clipping."""
    if not armored:
        return
    attire = S.get("v80_attire")
    if not attire:
        return
    vw = _norm_view(getattr(F, "view", "front"))
    try:
        from dataclasses import replace as _dc_replace
        import garment_engine as _ge
        import myth_regalia as _mr
    except Exception:
        return

    if attire == "surya_divya":
        _mr.kavacha_surya_divya(F, color="#e8b838", rim="#f4dc8c", gem1=S.get("gem", "#c8401c"))
        _mr.kshatriya_pauldrons(F, color="#e8b838", rim="#fff0b0", gem1=S.get("gem", "#c8401c"))
        F._v80_surya_kavacha = True
        return

    if attire == "varman_war":
        pal = S.get("v80_palette") or {}
        lam_col = pal.get("lamellar_col", "#b07b38")
        lam_trim = pal.get("lamellar_trim", gd)
        lam_con = pal.get("lamellar_contrast", "#7d2424")
        strap_col = pal.get("strap_col", "#7a3e2a")
        strap_gold = pal.get("strap_gold", gd)
        pld_col = pal.get("pauldron_col", lam_col)
        pld_rim = pal.get("pauldron_rim", gl)
        gem_c = pal.get("gem", S.get("gem", RED))

        sp_lam = _dc_replace(
            _ge.get_garment("varman_lamellar"),
            color=lam_col,
            trim=lam_trim,
            contrast_color=lam_con,
            channavira=False,
        )
        _ge.composite_on_figure(F, sp_lam)

        up_before = len(F.layers.get("upper", []))
        _mr.channavira_war_straps(F, color=strap_col, gold=strap_gold, gem1=gem_c)
        if vw == "front" and len(F.layers.get("upper", [])) > up_before:
            moved = F.layers["upper"][up_before:]
            del F.layers["upper"][up_before:]
            for chunk in moved:
                F.add("arms", chunk)

        _mr.kshatriya_pauldrons(F, color=pld_col, rim=pld_rim, gem1=gem_c)
        F._v80_varman_war = True
        return

    if attire == "royal_choga":
        seated = getattr(F, "pose", "stand") == "seat"
        sp_choga = _dc_replace(
            _ge.get_garment("royal_choga_overcoat"),
            sleeve="none",
            length=("hip" if seated else "ankle"),
            color="#4a2342",
            trim=gd,
            contrast_color="#8c2334",
            border_style="zari_buti",
            pattern="brocade",
        )
        build_eff = float(getattr(F, "sw", 148.0)) / 148.0
        b_svg, f_svg = _ge.render_garment(
            sp_choga,
            view=getattr(F, "view", "front"),
            facing=getattr(F, "facing", 1),
            gender=getattr(F, "gender", "male"),
            build=build_eff,
            legs=getattr(F, "legs", None),
            cloth_sway=float(getattr(F, "cloth_sway", 0.0) or 0.0),
            pallu_sway=float(getattr(F, "pallu_sway", 0.0) or 0.0),
            auto_blouse=False,
        )
        if b_svg:
            F.add("back", b_svg)
        if f_svg:
            F.add("upper", f_svg)
        return

def deva_base(
    uid, S, em="calm", view="front", facing=None,
    pose_dict=None, front_pose=None, front_pose_phase=0.5,
    combat_combo=None, combat_phase=0.5, arm_swings=None,
    hide_hand_weapon=None, blink=None, viseme=None, unarmed=False,
    halo=True, aura=None, armored=True, **o,
):
    gd, gl = S.get("trim", GOLD), "#fff3c0"
    kw = dict(o)
    kw.pop("halo", None)
    kw.pop("aura", None)
    eff_unarmed = bool(unarmed) or bool(kw.pop("unarmed", False)) or bool(isinstance(pose_dict, dict) and pose_dict.get("unarmed"))
    if eff_unarmed and (hide_hand_weapon is None or hide_hand_weapon is False):
        hide_hand_weapon = True
    pose_val = kw.pop("pose", "stand")
    expr_val = kw.pop("expression", em)
    arms_override = kw.pop("arms", None)
    view, facing = ch.parse_view_and_facing(view, facing)
    base_arms = arms_override if arms_override is not None else _deva_default_arms(S, view=view, facing=facing)
    build_val = kw.pop("build", S.get("build", 1.0))

    # Multi-arm combat support when combat_combo is requested
    combat_fx = []
    if combat_combo is not None:
        base_arms, combat_fx = _apply_combat_combo(
            base_arms, combat_combo, combat_phase, view, facing, build=build_val,
        )
        if expr_val == "calm" and front_pose is None and not (isinstance(pose_dict, dict) and pose_dict.get("expression")):
            combo_l = str(combat_combo).lower()
            expr_val = "angry" if any(k in combo_l for k in ("raudra", "unleash", "final")) else "stern"

    fig_kw = dict(
        gender="male", pose=pose_val, skin=sh.mkskin(S["skin"]),
        hair=S.get("hairstyle", "short"), hair_color=S.get("hair", "#1c1418"),
        beard=S.get("beard"), face=S.get("face", "oval"),
        nose_style=S.get("nose", "classic"), eye_style=S.get("eyes", "almond"),
        build=build_val, headwear="kirita", headwear_color=S.get("crown"),
        lower="dhoti", lower_color=S["dhoti"], trim=gd, upper="bare",
        jewelry=_nonfront_jewelry(view, ("earrings", "armlets", "bangles", "necklace")),
        expression=expr_val, pattern=S.get("pattern"),
        arms=base_arms, view=view, facing=facing,
    )
    fig_kw.update(kw)

    # Route through universal canon_pose_hook so BOTH structured front_pose_params AND flat dicts
    # (l_arm, r_arm, l_leg, r_leg), front_pose, arm_swings, hide_hand_weapon, blink, viseme work cleanly
    hook_active = any(
        x is not None
        for x in (pose_dict, front_pose, arm_swings, hide_hand_weapon, blink, viseme)
    )
    if hook_active:
        import canon_pose_hook as _cph
        fig_kw = _cph.apply_pose_dict_to_figure_kwargs(
            fig_kw,
            pose_dict=pose_dict,
            front_pose=front_pose,
            front_pose_phase=front_pose_phase,
            arm_swings=arm_swings,
            hide_hand_weapon=hide_hand_weapon,
            blink=blink,
            viseme=viseme,
            view=view,
            facing=facing,
        )
        # Prevent double-application of deltas inside Figure.__init__
        fig_kw.pop("pose_dict", None)
        fig_kw.pop("front_pose", None)
        fig_kw.pop("arm_swings", None)
        fig_kw.pop("hide_hand_weapon", None)
        fig_kw.pop("viseme", None)

    F = Figure(uid, **fig_kw)
    if pose_dict is not None:
        F.pose_dict = pose_dict
    if hide_hand_weapon is not None:
        F.hide_hand_weapon = hide_hand_weapon
    if viseme is not None:
        F.viseme = viseme
    if arm_swings is not None:
        F.arm_swings = arm_swings

    _billowing_uttariya(F, S, gd, gl)
    _cloth(F, S, gd, gl)
    _yajnopavita(F, S, gd, gl)
    _celestial_armor(F, S, gd, gl)
    _wire_v80_deva_attire(F, S, gd, gl, armored=armored)
    _royal_war_kavacha(F, S, gd, gl)
    _necklaces_and_garland(F, S, gd, gl)
    _mv_arm_regalia_bands(F, S, gd, gl)
    _limb_regalia(F, S, gd, gl)
    if F.pose != "seat": _dstyle(F, S, gd, gl)
    _mukuta_detail(F, S, gd, gl)
    _kundala_detail(F, S, gd, gl)
    _mv_divine_eyes_side_tq(F)
    _fierce_face_detail(F, S)
    for fn in S.get("extras", ()): fn(F)
    _celestial_rim(F, S, gd, gl)
    if S.get("tilak"): F.add("face", _tilak(S["tilak"], 718 if S["tilak"] == "indra" else 706, view=F.view, facing=F.facing, F=F))
    if _halo_on(halo, aura):
        sh.aura(F, *S["aura"])
        _halo_seat_nimbus(F, S, gd, gl)
    if combat_fx:
        F.add("fx", "".join(combat_fx))
    return F

def _tilak(kind, y=706, view="front", facing=1, F=None):
    g = _tilak_raw(kind, y)
    if not g:
        return ""
    vw = _norm_view(view)
    if vw == "side":
        tx, ty = 616.0, float(y)
        if F is not None and hasattr(F, "_head_metrics_side"):
            hm = F._head_metrics_side()
            tx = float(hm.get("fore_x", 627.0)) - 10.5
            ty = float(hm.get("top_y", 598.0)) + (112.0 if kind == "indra" else 104.0)
        # Perspective-foreshortened forehead wrap hugging the profile brow curvature
        svg = f'<g transform="translate({tx:.1f} {ty:.1f}) skewY(5) scale(0.56 1.18) translate(-540 {-y})">{g}</g>'
        return f'<g transform="translate(1080 0) scale(-1 1)">{svg}</g>' if facing < 0 else svg
    if vw == "three_quarter":
        _hw = ch.FACES.get(getattr(F, "face", "oval"), ch.FACES["oval"])[0] if F is not None else 108.0
        tx = 540.0 + _hw * 0.30
        # Perspective-wrapped 3/4 forehead mark aligned cleanly to the 3/4 brow midline
        svg = f'<g transform="translate({tx:.1f} {y}) skewY(2.5) scale(1.04 1.28) translate(-540 {-y})">{g}</g>'
        return f'<g transform="translate(1080 0) scale(-1 1)">{svg}</g>' if facing < 0 else svg
    return f'<g transform="translate(540 {y}) scale(1.55) translate(-540 {-y})">{g}</g>'
def _tilak_raw(kind, y):
    """individual forehead marks for the gods (each god has his own): sandal / sacred-ash / vermilion, drawn at the brow centre"""
    if kind == "indra":   # tall sandalwood urdhva-pundra with gold diamond & sahasraksha third-eye brow glint
        return (f'<path d="M540 {y - 16} V{y + 10}" stroke="#f4e6c0" stroke-width="7" stroke-linecap="round"/>'
                f'<path d="M530 {y - 10} Q540 {y - 16} 550 {y - 10} Q540 {y - 4} 530 {y - 10} Z" fill="#fff8ec" stroke="{INK}" stroke-width="2.0"/>'
                f'<circle cx="540" cy="{y - 10}" r="2.2" fill="#4a7ec4" stroke="none"/>'
                f'<path d="M540 {y - 4} L547 {y + 3} L540 {y + 11} L533 {y + 3} Z" fill="#e8c05c" stroke="{INK}" stroke-width="2.6"/>')
    if kind == "surya":   # radiant red-gold solar disc with 8 crisp rays & warm-ivory glint
        return (f'<circle cx="540" cy="{y}" r="8.5" fill="#c8401c" stroke="{INK}" stroke-width="2.8"/>'
                f'<circle cx="537.5" cy="{y - 2.5}" r="2.2" fill="#fffaf0" stroke="none"/>'
                f'<g stroke="#e8a21e" stroke-width="3.6" stroke-linecap="round">'
                + "".join(f'<path d="M{540 + 11.5 * math.cos(math.radians(a)):.1f} {y + 11.5 * math.sin(math.radians(a)):.1f} L{540 + 17.5 * math.cos(math.radians(a)):.1f} {y + 17.5 * math.sin(math.radians(a)):.1f}"/>' for a in range(0, 360, 45)) + '</g>')
    if kind == "agni":    # layered vermilion & amber flame with warm-ivory core spark
        return (f'<path d="M540 {y + 12} Q526 {y} 536 {y - 10} Q538 {y - 2} 544 {y - 6} Q542 {y - 14} 546 {y - 18} Q556 {y - 4} 554 {y + 4} Q552 {y + 12} 540 {y + 12} Z" fill="#d9381e" stroke="{INK}" stroke-width="2.8"/>'
                f'<path d="M540 {y + 9} Q534 {y + 2} 541 {y - 8} Q548 {y + 2} 540 {y + 9} Z" fill="#f5c85c" stroke="none"/>')
    if kind == "vayu":    # soft cloud-ivory swirl with sage rim
        return f'<path d="M526 {y + 4} Q530 {y - 8} 540 {y - 2} Q548 {y - 10} 554 {y} Q548 {y + 8} 540 {y + 4} Q534 {y + 10} 526 {y + 4} Z" fill="#f4faf6" stroke="{INK}" stroke-width="2.8"/>'
    if kind == "varuna":  # two wave lines over a luminous pearl
        return (f'<path d="M524 {y - 8} q8 -8 16 0 q8 8 16 0 M524 {y + 2} q8 -8 16 0 q8 8 16 0" fill="none" stroke="#e8f4f6" stroke-width="5" stroke-linecap="round"/>'
                f'<circle cx="540" cy="{y + 14}" r="4.8" fill="#fff8ec" stroke="{INK}" stroke-width="2.4"/>')
    if kind == "kubera":  # embossed gold coin with ruby centre
        return f'<circle cx="540" cy="{y}" r="9" fill="#e8c050" stroke="{INK}" stroke-width="3.2"/><circle cx="540" cy="{y}" r="3.8" fill="#c0262c" stroke="none"/><path d="M532 {y - 5} Q540 {y - 10} 548 {y - 5}" fill="none" stroke="#fff3c0" stroke-width="2.4"/>'
    if kind == "yama":    # dark crimson vertical dharma slash, warm ash tripundra bar & brow bindu
        return (f'<path d="M540 {y - 16} V{y + 12}" stroke="#8a1c16" stroke-width="7.2" stroke-linecap="round"/>'
                f'<path d="M523 {y - 5} H557 M526 {y + 2} H554" stroke="#dfd8ce" stroke-width="3.0" stroke-linecap="round" opacity=".88"/>'
                f'<circle cx="540" cy="{y - 2}" r="3.8" fill="#d94228" stroke="{INK}" stroke-width="1.6"/>')
    if kind == "kama":    # vermilion pushpa-bindu framed by a golden petal-crescent
        return (f'<path d="M528 {y + 2} Q540 {y + 13} 552 {y + 2}" fill="none" stroke="#e8c05c" stroke-width="4.2" stroke-linecap="round"/>'
                f'<circle cx="540" cy="{y - 2}" r="6.2" fill="#d9445c" stroke="{INK}" stroke-width="2.4"/>'
                f'<circle cx="538" cy="{y - 4}" r="1.8" fill="#fffaf0" stroke="none"/>')
    if kind == "brihaspati":  # sacred three-line sandalwood tripundra with golden guru bindu
        return (f'<path d="M522 {y - 9} Q540 {y - 13} 558 {y - 9} M522 {y - 1} Q540 {y - 5} 558 {y - 1} M524 {y + 7} Q540 {y + 3} 556 {y + 7}" fill="none" stroke="#f5e6c4" stroke-width="3.6" stroke-linecap="round"/>'
                f'<circle cx="540" cy="{y - 1}" r="5.0" fill="#e8b838" stroke="{INK}" stroke-width="2.0"/>'
                f'<circle cx="538.5" cy="{y - 2.5}" r="1.5" fill="#fffaf0" stroke="none"/>')
    if kind == "chandra":  # silver-ivory lunar crescent tilak
        return f'<path d="M530 {y - 2} Q540 {y + 12} 550 {y - 2} Q540 {y + 5} 530 {y - 2} Z" fill="#f4efe0" stroke="{INK}" stroke-width="2.2"/>'
    return ""
TILAK = ("indra", "surya", "agni", "vayu", "varuna", "kubera", "yama", "kama", "brihaspati")   # Chandra is canon (myth_ep2) and gets lunar crescent parity in side/3/4

def _moon(F):
    vw = getattr(F, "view", "front")
    raw = '<path d="M510 296 A34 34 0 1 0 570 296 A26 26 0 1 1 510 296 Z" fill="#f4efe0" stroke-width="6"/>'
    if vw in ("side", "three_quarter") and hasattr(F, "_wrap_crown_for_view"):
        F.add("headwear", _flip(F, F._wrap_crown_for_view(raw)))
    else:
        F.add("headwear", raw)

def _flame_crest(F):
    vw = getattr(F, "view", "front")
    raw = '<path d="M470 370 Q450 300 490 260 Q490 310 520 322 Q508 262 548 214 Q548 280 584 296 Q580 250 612 232 Q622 300 600 370 Z" fill="#e8602a" stroke-width="7"/><path d="M510 366 Q500 318 530 290 Q536 330 560 340 Q570 316 580 300 Q588 336 570 366 Z" fill="#ffb347" stroke="none"/>'
    if vw in ("side", "three_quarter") and hasattr(F, "_wrap_crown_for_view"):
        F.add("headwear", _flip(F, F._wrap_crown_for_view(raw)))
    else:
        F.add("headwear", raw)

def _eyes(F):
    vw = getattr(F, "view", "front")
    if vw == "front":
        sh.thousand_eyes(F)
        return
    if vw == "side":
        hw_raw = "".join(f'<g transform="translate({476 + i * 64} {596 - 10 * math.sin(i * math.pi / 2)})"><path d="M-11 0 Q0 -9 11 0 Q0 9 -11 0 Z" fill="#fff8ec" stroke-width="2.8"/><circle r="3.6" fill="{INK}" stroke="none"/></g>' for i in range(3))
        hw = F._wrap_crown_for_view(hw_raw) if hasattr(F, "_wrap_crown_for_view") else hw_raw
        up = "".join(f'<g transform="translate(526 {1004 + d})"><path d="M-11 0 Q0 -8 11 0 Q0 8 -11 0 Z" fill="#fff8ec" stroke-width="2.8"/><circle r="3.6" fill="{INK}" stroke="none"/></g>' for d in (0, 38))
        F.add("headwear", _flip(F, hw))
        F.add("upper", _flip(F, up))
        return
    # three_quarter
    hw_raw = "".join(f'<g transform="translate({466 + i * 49} {598 - 10 * math.sin(i * math.pi / 3)})"><path d="M-11.5 0 Q0 -9.5 11.5 0 Q0 9.5 -11.5 0 Z" fill="#fff8ec" stroke-width="3"/><circle r="3.8" fill="{INK}" stroke="none"/></g>' for i in range(4))
    hw = F._wrap_crown_for_view(hw_raw) if hasattr(F, "_wrap_crown_for_view") else hw_raw
    up = "".join(f'<g transform="translate({s} {1010 + d})"><path d="M-11.5 0 Q0 -8.5 11.5 0 Q0 8.5 -11.5 0 Z" fill="#fff8ec" stroke-width="3"/><circle r="3.8" fill="{INK}" stroke="none"/></g>' for s in (436, 620) for d in (0, 40))
    F.add("headwear", _flip(F, hw))
    F.add("upper", _flip(F, up))

def _surya_kavacha(F):
    """Warm solar-rim chest radiance behind Surya's embossed Surya-Divya-Kavacha medallion."""
    vw = _norm_view(getattr(F, "view", "front"))
    raw = '<circle cx="540" cy="1022" r="46" fill="#ffdf78" opacity=".22" stroke="none"/>'
    if vw == "side":
        bm = F._body_metrics_side() if hasattr(F, "_body_metrics_side") else {}
        cx_s = float(bm.get("chest_x", 602.0)) - 16.0
        F.add("upper", _flip(F, f'<g transform="translate({cx_s:.1f} 1022) scale(.56 1) translate(-540 -1022)">{raw}</g>'))
    elif vw == "three_quarter":
        F.add("upper", _flip(F, f'<g transform="translate(562 1022) scale(.84 1) translate(-540 -1022)">{raw}</g>'))
    else:
        F.add("upper", raw)

SPECS = dict(
    indra=dict(dstyle="fishtail", skin="#e8c070", dhoti="#c0392b", sash="#4a76b0", crown="#e8c05c", hair="#2b2220", beard="handlebar", face="square", eyes="almond", nose="classic", gem="#4fa3ff", build=1.1,
               arms=sh.ARMS4("indra_vajra", "indra_ankusha", "nila_padma", None), extras=(_eyes,), aura=("lightning", "#cfe8fa", "#e8b030", "#f4faff")),
    surya=dict(pattern="stripes", dstyle="wide_border", skin="#d9803a", dhoti="#e8a21e", sash="#c0392b", crown="#f0c040", hair="#3a1c10", beard=None, face="round", eyes="round", nose="classic", gem="#c0392b", arms=ARMS2("surya_padma", "surya_padma"),
               extras=(_surya_kavacha,), aura=("rays", "#f6b040", "#c8401c", "#ffe4a0")),
    chandra=dict(skin="#e4e6f2", dhoti="#f4efe4", sash="#9ab0d8", crown="#dfe6f2", hair="#1c1c2c", beard=None, face="oval", eyes="hooded", nose="button", gem="#5a82c8", build=.95, trim="#c8d0e0",
                 arms=ARMS2("soma_kalasha", None), extras=(_moon,), aura=("moon", "#c9d4ea", "#5a6fa0", "#f4f6fc")),
    agni=dict(pattern="checks", skin="#d9503a", dhoti="#e8a21e", sash="#a8322a", crown="#e8c05c", hair="#7a2a10", beard="goatee", face="long", eyes="almond", nose="aquiline", gem="#e8602a", build=1.0,
              arms=sh.ARMS4("agni_shakti", "kamandalu", "agni_jvala", None), extras=(_flame_crest,), aura=("flame", "#ffb84a", "#e8602a", "#ffe9b0")),
    vayu=dict(dstyle="patka", skin="#a8bcae", dhoti="#d6ece4", sash="#4a8070", crown="#cfd8d0", hair="#2b3a34", beard=None, face="long", eyes="hooded", nose="aquiline", gem="#2f8f6a", build=.9, trim="#b8c8c0",
              arms=ARMS2L("dhvaja", None), aura=("cloud", "#cfd8d0", "#7a8a80", "#f0f4f0")),
    varuna=dict(pattern="dots", skin="#6a9ab0", dhoti="#3c6a92", sash="#e8e0c8", crown="#c8d8e0", hair="#1c2a30", beard="sage", face="oval", eyes="almond", nose="broad", gem="#5ab0c0", build=1.05, trim="#d8e4e8",
                arms=sh.ARMS4("varuna_pasha", "shankha_d", "padma_d", None), aura=("water", "#9fd0d8", "#436b8c", "#e4f4f6")),
    kubera=dict(dstyle="wide_border", pattern="dots", skin="#e8d098", dhoti="#8e3a1c", sash="#2f8f6a", crown="#e8c05c", hair="#1c1418", beard="handlebar", face="round", eyes="round", nose="broad", gem="#c0392b", build=1.3,
                arms=ARMS2L("gada", "kalasha"), aura=("mandala", "#f0d070", "#a8802a", "#fff4c8")),
    yama=dict(pattern="checks", skin="#3f5a52", dhoti="#6a1410", sash="#2a2a34", crown="#8a8a9a", hair="#1c1624", beard="french", face="square", eyes="hooded", nose="aquiline", gem="#c0392b", build=1.15, trim="#a8802a",
              arms=sh.ARMS4("yama_danda", "yama_pasha", None, None), aura=("flame", "#a83a2a", "#4a1010", "#e8b0a0")),
    kama=dict(dstyle="fishtail", skin="#e6a878", dhoti="#d45672", sash="#4f8c5c", crown="#e8c05c", hair="#261a24", beard=None, face="oval", eyes="almond", nose="classic", gem="#d9445c", build=0.96,
              arms=ARMS2("kama_dhanush", "kama_pushpa_bana"), aura=("mandala", "#f4b8c4", "#c85272", "#fff0d8")),
    brihaspati=dict(dstyle="wide_border", pattern="stripes", skin="#e2b468", dhoti="#e09a28", sash="#a83c24", crown="#e8c05c", hair="#dfd4b8", beard="sage", face="long", eyes="almond", nose="aquiline", gem="#e8b838", build=1.04,
                    arms=ARMS2("guru_pustaka", "kamandalu"), aura=("mandala", "#f4d478", "#b87a24", "#fff4cc")),
)
for _n in TILAK: SPECS[_n]["tilak"] = _n
SPECS["surya"]["v80_attire"] = "surya_divya"
SPECS["indra"]["v80_attire"] = "varman_war"
SPECS["indra"]["v80_palette"] = dict(
    lamellar_col="#c99438", lamellar_trim=GOLD, lamellar_contrast="#3f6294",
    strap_col="#3f6294", strap_gold=GOLD, pauldron_col="#c99438", pauldron_rim="#f4dc8c", gem="#4a76b0",
)
SPECS["agni"]["v80_attire"] = "varman_war"
SPECS["agni"]["v80_palette"] = dict(
    lamellar_col="#b85a2e", lamellar_trim=GOLD, lamellar_contrast="#8e281c",
    strap_col="#7a2418", strap_gold=GOLD, pauldron_col="#c46830", pauldron_rim=GOLD, gem="#e8602a",
)
SPECS["vayu"]["v80_attire"] = "varman_war"
SPECS["vayu"]["v80_palette"] = dict(
    lamellar_col="#6b8e80", lamellar_trim="#c8d6cc", lamellar_contrast="#416b5d",
    strap_col="#3d6658", strap_gold="#d8c070", pauldron_col="#7c9e90", pauldron_rim="#d8c070", gem="#2f8f6a",
)
SPECS["yama"]["v80_attire"] = "varman_war"
SPECS["yama"]["v80_palette"] = dict(
    lamellar_col="#544858", lamellar_trim="#c49438", lamellar_contrast="#7a1c1c",
    strap_col="#6a1e24", strap_gold="#c49438", pauldron_col="#5e4c58", pauldron_rim="#c49438", gem="#c0392b",
)
SPECS["kubera"]["v80_attire"] = "royal_choga"
_DEVA_UID_SEQ = [0]

def _auto_deva_uid(prefix: str) -> str:
    _DEVA_UID_SEQ[0] += 1
    return f"{prefix}_{_DEVA_UID_SEQ[0]}"

NAMES = dict(indra="Indra", surya="Surya", chandra="Chandra", agni="Agni", vayu="Vayu", varuna="Varuna", kubera="Kubera", yama="Yama", kama="Kama", brihaspati="Brihaspati")

def deva(
    name, uid=None, em="calm", view="front", facing=None,
    pose_dict=None, front_pose=None, front_pose_phase=0.5,
    combat_combo=None, combat_phase=0.5, arm_swings=None,
    hide_hand_weapon=None, blink=None, viseme=None, unarmed=False,
    halo=True, aura=None, armored=True, **o,
):
    view, facing = ch.parse_view_and_facing(view, facing)
    eff_unarmed = bool(unarmed) or bool(o.pop("unarmed", False)) or bool(isinstance(pose_dict, dict) and pose_dict.get("unarmed"))
    eff_hide = True if (eff_unarmed and (hide_hand_weapon is None or hide_hand_weapon is False)) else hide_hand_weapon
    # canon rule: a character that already exists in the kit is reused, never redrawn
    if name == "chandra":
        import myth_ep2
        ch_kw = dict(o)
        if pose_dict is not None: ch_kw["pose_dict"] = pose_dict
        if front_pose is not None:
            ch_kw["front_pose"] = front_pose
            ch_kw["front_pose_phase"] = front_pose_phase
        if arm_swings is not None: ch_kw["arm_swings"] = arm_swings
        if eff_hide is not None: ch_kw["hide_hand_weapon"] = eff_hide
        if blink is not None: ch_kw["blink"] = blink
        if viseme is not None: ch_kw["viseme"] = viseme
        ch_kw["halo"] = halo
        ch_kw["aura"] = aura
        if combat_combo is not None and "arms" not in ch_kw:
            c_arms, c_fx = _apply_combat_combo(
                [Arm("L", 12, 6), Arm("R", 24, 58, hand="fist", hold="kumuda", hold_dy=-18)],
                combat_combo, combat_phase, view, facing, build=1.0,
            )
            ch_kw["arms"] = c_arms
            F = myth_ep2.chandra(uid or _auto_deva_uid("chd"), em, view=view, facing=facing, **ch_kw)
            if c_fx:
                F.add("fx", "".join(c_fx))
            return _apply_delegated_deva_parity(F, "chandra", halo_on=_halo_on(halo, aura))
        F = myth_ep2.chandra(uid or _auto_deva_uid("chd"), em, view=view, facing=facing, **ch_kw)
        return _apply_delegated_deva_parity(F, "chandra", halo_on=_halo_on(halo, aura))
    if name == "kubera":   # the approved pot-bellied Kubera (tusks, belly, money bag, mongoose) lives in myth_kubera
        import myth_kubera
        F = myth_kubera.kubera(
            uid or _auto_deva_uid("kub"), em, view=view, facing=facing,
            pose_dict=pose_dict, front_pose=front_pose, front_pose_phase=front_pose_phase,
            combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
            hide_hand_weapon=eff_hide, blink=blink, viseme=viseme,
            halo=halo, aura=aura, **o,
        )
        return _apply_delegated_deva_parity(F, "kubera", halo_on=_halo_on(halo, aura))
    _k = str(name or "indra").strip().lower()
    if _k not in SPECS:
        _k = "indra"
    return deva_base(
        uid or _auto_deva_uid(_k[:3]), SPECS[_k], em=em, view=view, facing=facing,
        pose_dict=pose_dict, front_pose=front_pose, front_pose_phase=front_pose_phase,
        combat_combo=combat_combo, combat_phase=combat_phase, arm_swings=arm_swings,
        hide_hand_weapon=eff_hide, blink=blink, viseme=viseme, unarmed=eff_unarmed,
        halo=halo, aura=aura, armored=armored, **o,
    )

def sheet(out, names=tuple(NAMES), name="deva_elements.svg", per=4, view="front", facing=1):
    figs = []
    for i, n in enumerate(names):
        f = deva(n, view=view, facing=facing); f.place(150 + (i % per) * 270, 150 + (i // per) * 420, .22); figs.append(f)
    h = 420 * ((len(names) + per - 1) // per) + 60
    lab = [(150 + (i % per) * 270, 150 + (i // per) * 420 + 292, 22, NAMES[n]) for i, n in enumerate(names)]
    open(os.path.join(out, name), "w").write(scene(figs, bg=f'<rect width="1100" height="{h}" fill="#ead9b8"/>', w=1100, h=h, labels=lab))
if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True); sheet(sys.argv[1])
