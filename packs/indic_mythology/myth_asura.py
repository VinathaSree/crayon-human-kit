"""myth_asura.py: Iconic Asuras Character Engine (v61.0.0) — Ravana, Mahisha, Hiranyakashipu, Shumbha, Nishumbha, Bhasmasura, Kumbhakarna, Tarakasura,
plus Devi Mahatmya generals (Dhumralochana, Chanda, Munda) and Asura soldiers.

Built on the warm grainy Shin-chan crayon palette (0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan) with full multi-view parity
(`view="front"|"three_quarter"|"side"`, `facing=1|-1`) and full front-pose, `unarmed=False`, `pose_dict`, `blink`, `viseme`,
& combat-override support (`front_pose`, `front_pose_phase`, direct `arms`, `legs`, and `**front_pose_engine.front_pose_params(...)`).

v49.0.0 Track C — Side & 3/4 Facial & Regalia Fidelity Upgrades:
- Fierce Asura Facial & Crown Fidelity (side & 3/4 parity with front):
  * Ravana's 10-head crown seating: extended tapered neck-stems deeply seated into a tiered bronze-gold gorget-mantle with neck-socket collars (zero floating/detached side heads).
  * Sharpened curved warm-ivory fangs (#faf2dc) with enamel bevel, royal curling handlebar mustaches with spiral tips, thick expressive warrior brows with glabella furrows.
  * Authentic forehead tripundra (Ravana, Bhasmasura) & royal crimson-gold tilak (Mahisha, Hiranyakashipu, Shumbha, Nishumbha, Kumbhakarna, Tarakasura) across front/3/4/side.
  * Mahisha's ribbed sweeping buffalo horns with separated near/far S-curve silhouettes, 5-6 sculpted rib rings, and gilded riveted ferrules in side & 3/4.
  * Ornate heavy gold makara/lotus kundala earrings with ruby cores and hanging gold bead drops anchored to ear landmarks across all 3 views.
- Warlord Regalia & Armor Parity (side & 3/4 parity with front):
  * Layered bronze-gold cuirass with sunburst medallion bezel, fluted lamellar bevels, and filigree-scrolled double-tiered spiked pauldrons (removed translucent chest blotch).
  * Enriched waist kamarbandh sashes with diagonal brocade pleats, double zari trim, diamond clasp, and hanging twin tassels.
  * Pleated royal dhoti drapes (kachha fan-folds + double gold zari hem border) seated cleanly beneath tassets.
  * Anatomically joint-tracked heavy armlets (keyura), wrist bangles (kankana), and royal anklets (nupura/toda) with zero drift or clipping.
- Added Bhasmasura antagonist with full front / 3/4 / side parity and 100% backward compatibility.

python3 myth_asura.py <outdir> -> asura_elements.svg"""
import sys, os, math
import crayon_human as ch
from crayon_human import Figure, Arm, scene, PROPS, GOLD
from myth_gods import mix
import myth_devi as md
import myth_shakti as sh

try:
    import front_pose_engine as fpe
except Exception:
    fpe = None

INK = md.INK
OLD = dict(bz="#b9823c", bd="#7e5420", bl="#e3b868", ir="#4a4f60", crest="#a8322a", crest_l="#e8736b")

USAGE_NOTES = {
    "module": "myth_asura.py",
    "version": "80.0.0",
    "title": "Iconic Asuras Character Engine (v80.0.0 — Authentic Demon War Armours)",
    "views": ("front", "three_quarter", "side"),
    "palette_policy": "Warm grainy Shin-chan crayon palette (0 pure black, 0 pure white, 0 neon RGB, 0 cold cyan).",
    "iconic_asuras": {
        "ravana": {
            "role": "Dashanana King of Lanka (10-headed, multi-arm royal sovereign)",
            "builder": "ravana(uid='rav', view='front'|'three_quarter'|'side', n_arms=6|10, ...)",
            "features": [
                "Connected 10-head royal crown arc with extended neck-stems seated into a tiered bronze-gold collar-mantle (zero floating heads or clipping across front, 3/4, and side).",
                "Multi-arm bronze-gold shoulder socket plates supporting 6-arm default or 10-arm war-rig.",
                "Shaivite forehead tripundra + crimson bindu, ornate gold kundalas, towering golden kirita crown, royal Lanka bronze-gold armor, crimson kamarbandh, pleated zari dhoti, and heavy keyura/kankana/nupura regalia.",
            ],
        },
        "mahisha": {
            "role": "Mahishasura, Buffalo-Horned Asura Emperor",
            "builder": "mahisha(uid='mahi', view='front'|'three_quarter'|'side', ...)",
            "features": [
                "Sweeping ribbed obsidian-bronze buffalo horns with sculpted growth rings, gilded riveted ferrules, and warm-crayon rim highlights across front, 3/4, and side.",
                "Broad-shouldered 2.5D armored relief, royal crimson-gold forehead tilak, heavy gold kundalas, fierce brow ridge, curling handlebar mustache, and curved warm-ivory fangs.",
            ],
        },
        "hiranyakashipu": {
            "role": "Golden Daitya Sovereign (Narasimha Purana)",
            "builder": "hiranyakashipu(uid='hira', view='front'|'three_quarter'|'side', ...)",
            "features": [
                "Radiant spiked golden sun-crown with ruby centerpiece, imperial copper-bronze skin, royal forehead tilak, heavy gold kundalas, swept curling mustache, and sharp fangs.",
                "Ornate gilded chestplate with sunburst medallion, layered bronze-gold pauldrons, saffron-crimson kamarbandh, pleated dhoti, heavy keyura/kankana, and war-mace.",
            ],
        },
        "shumbha": {
            "role": "Emperor of the Three Worlds (Devi Mahatmya)",
            "builder": "shumbha(uid='shum', view='front'|'three_quarter'|'side', ...)",
            "features": [
                "Tall royal golden spiked crown-helm with twin crimson plumes, royal tilak, heavy gold kundalas, broad gilded lamellar cuirass, royal plum-gold kamarbandh, pleated dhoti, and Maha-Khadga.",
            ],
        },
        "nishumbha": {
            "role": "Iron-Armored Mace Juggernaut (Devi Mahatmya)",
            "builder": "nishumbha(uid='nish', view='front'|'three_quarter'|'side', ...)",
            "features": [
                "Broadest muscular silhouette, heavy iron-bronze ribbed horned helm with gilded ferrules, royal tilak, heavy kundalas, indigo-gold kamarbandh, pleated dhoti, and spiked Naga-Gada.",
            ],
        },
        "bhasmasura": {
            "role": "Ash-Crowned Boon-Usurper Asura (Shiva Purana)",
            "builder": "bhasmasura(uid='bhas', view='front'|'three_quarter'|'side', ...)",
            "features": [
                "Ash-bronze spiked war-crown, Shaivite ash tripundra with blazing ember bindu, fierce curved ivory fangs, curling handlebar mustache, heavy gold kundalas, layered bronze-ember armor, crimson kamarbandh, and iconic raised boon-hand.",
            ],
        },
        "kumbhakarna": {
            "role": "Colossal Warrior Brother of Ravana (Ramayana)",
            "builder": "kumbhakarna(uid='kumb', view='front'|'three_quarter'|'side', ...)",
            "features": [
                "Massive broad-shouldered colossal build (1.62), bronze-iron horned war-crown, oversized spiked pauldrons, thick ochre-crimson waist sash, and colossal war-mace.",
            ],
        },
        "tarakasura": {
            "role": "Fierce Asura Conqueror of Svarga (Skanda Purana)",
            "builder": "tarakasura(uid='tara', view='front'|'three_quarter'|'side', ...)",
            "features": [
                "Athletic broad-shouldered war build, dark-plum & antiqued-gold crescent-horned war-helm, winged pauldrons, deep-plum waist sash, war-spear, and great shield.",
            ],
        },
    },
    "legacy_cast": ("dhumralochana", "chanda", "munda", "soldier_spear", "soldier_sword", "asura_warrior"),
    "compatibility": "100% backward-compatible with v28-v48 asura(), ravana(), shumbha(), nishumbha(), mahisha(), hiranyakashipu(), kumbhakarna(), tarakasura(), dhumralochana(), chanda(), munda(), soldier_spear(), soldier_sword(), asura_warrior(), sheet(), and render().",
}


def _flip(F, svg):
    if not svg:
        return ""
    if getattr(F, "facing", 1) < 0 and getattr(F, "view", "front") != "front":
        return f'<g transform="translate(1080 0) scale(-1 1)">{svg}</g>'
    return svg


def _as_gem(x, y, r=7.5, col="#c0392b", rim=GOLD):
    return (f'<circle cx="{x}" cy="{y}" r="{r + 2.5:.1f}" fill="{rim}" stroke="#2a1d3a" stroke-width="2.5"/>'
            f'<circle cx="{x}" cy="{y}" r="{r:.1f}" fill="{col}" stroke="#2a1d3a" stroke-width="2.2"/>'
            f'<circle cx="{x - r * 0.32:.1f}" cy="{y - r * 0.32:.1f}" r="{max(1.8, r * 0.32):.1f}" fill="#f7e9c6" stroke="none"/>')


def _as_tassel(x, y, col="#a8322a", n=5, ln=48):
    s = "".join(
        f'<path d="M{x} {y} Q{x + (i - (n - 1) / 2) * 14:.1f} {y + ln * .52:.1f} {x + (i - (n - 1) / 2) * 10:.1f} {y + ln:.1f}" fill="none" stroke="{col}" stroke-width="4.5" stroke-linecap="round"/>'
        for i in range(n)
    )
    s += (f'<path d="M{x - 9} {y + 10} Q{x} {y - 2} {x + 9} {y + 10} Q{x} {y + 14} {x - 9} {y + 10} Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="2.8"/>'
          f'<circle cx="{x}" cy="{y}" r="6" fill="{GOLD}" stroke="#2a1d3a" stroke-width="2.8"/>'
          f'<circle cx="{x - 2}" cy="{y - 2}" r="2" fill="#f7e9c6" stroke="none"/>')
    return s


def bhala(f):   # Museum-grade Asura war-spear: fluted dark shaft, beveled Damascus leaf-blade, lotus gold collar & layered crimson tassel
    return (
        '<rect x="-8" y="-380" width="16" height="524" rx="4" fill="#4a2e22" stroke="#2a1d3a" stroke-width="6.5"/>'
        '<path d="M-3 -370 V134" stroke="#8a624a" stroke-width="3.4" opacity=".78"/>'
        + "".join(
            f'<rect x="-11" y="{y}" width="22" height="12" rx="3" fill="{GOLD}" stroke="#2a1d3a" stroke-width="3.6"/>'
            f'<path d="M-8 {y + 3.5} H8" stroke="#f7e9c6" stroke-width="2" opacity=".86"/>'
            for y in (-320, -180, -30, 108)
        )
        # Beveled Damascus leaf blade with shaded right face & warm-ivory honed edge
        + '<path d="M-28 -380 Q-34 -454 0 -536 Q34 -454 28 -380 Z" fill="#cfd6e6" stroke="#2a1d3a" stroke-width="6.8"/>'
        + '<path d="M0 -382 V-530 Q30 -454 24 -382 Z" fill="#78829e" opacity=".44" stroke="none"/>'
        + '<path d="M-22 -424 L22 -442 M-18 -462 L18 -476 M-12 -496 L12 -506" stroke="#8a96b2" stroke-width="2.4" opacity=".52"/>'
        + '<path d="M0 -524 V-386" stroke="#4f5a76" stroke-width="4.2"/>'
        + '<path d="M-16 -394 Q-20 -454 -2 -522" fill="none" stroke="#f7e9c6" stroke-width="4.2" opacity=".94"/>'
        # Twin side wing-lugs + lotus-chased gold socket collar + ruby cabochon
        + '<path d="M-14 -376 Q-46 -392 -42 -426 Q-26 -408 -12 -404 Z M14 -376 Q46 -392 42 -426 Q26 -408 12 -404 Z" fill="#9aa4bc" stroke="#2a1d3a" stroke-width="4.5"/>'
        + f'<path d="M-26 -372 Q-22 -396 0 -396 Q22 -396 26 -372 Q0 -362 -26 -372 Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="5"/>'
        + _as_gem(0, -382, 6.8, "#c0392b")
        + _as_tassel(0, -356, "#a8322a", 5, 56)
        + '<path d="M-9 144 L0 182 L9 144 Z" fill="#9aa4bc" stroke="#2a1d3a" stroke-width="4.6"/>'
    )


def dhal(f):    # Museum-grade bronze-and-hide round war shield: riveted brass rim, filigree ring, fluted steel boss & cardinal studs
    rivs = "".join(
        f'<circle cx="{84 * math.cos(i * .5236):.1f}" cy="{84 * math.sin(i * .5236):.1f}" r="4.6" fill="#e8c05c" stroke="#2a1d3a" stroke-width="2.4"/>'
        for i in range(12)
    )
    studs = "".join(
        f'<circle cx="{52 * math.cos(a):.1f}" cy="{52 * math.sin(a):.1f}" r="8.5" fill="{GOLD}" stroke="#2a1d3a" stroke-width="3.4"/>'
        f'<circle cx="{52 * math.cos(a) - 2.2:.1f}" cy="{52 * math.sin(a) - 2.2:.1f}" r="2.6" fill="#f7e9c6" stroke="none"/>'
        for a in (0.785, 2.356, 3.927, 5.498)
    )
    body = (
        '<circle r="96" fill="#4f4858" stroke="#2a1d3a" stroke-width="8.5"/>'
        '<circle r="80" fill="#7a3e28" stroke="#2a1d3a" stroke-width="4.5"/>'
        '<path d="M0 -80 A80 80 0 0 1 0 80 A60 80 0 0 0 0 -80 Z" fill="#4e2214" opacity=".4" stroke="none"/>'
        '<circle r="64" fill="none" stroke="#e8c05c" stroke-width="6.5"/>'
        '<circle r="54" fill="none" stroke="#a87620" stroke-width="2.6" stroke-dasharray="10 8"/>'
        + rivs + studs
        + '<circle r="29" fill="#b4bcd0" stroke="#2a1d3a" stroke-width="6"/>'
        + '<path d="M0 -29 A29 29 0 0 1 0 29 A18 29 0 0 0 0 -29 Z" fill="#6f7892" opacity=".45" stroke="none"/>'
        + '<path d="M-16 -14 Q-6 -24 8 -22" fill="none" stroke="#f7e9c6" stroke-width="3.6" opacity=".92"/>'
        + _as_gem(0, 0, 8.0, "#c0392b")
        + '<path d="M-64 -48 Q-34 -78 12 -78" fill="none" stroke="#f7e9c6" stroke-width="4.5" opacity=".72"/>'
    )
    return f'<g transform="scale(0.55 1)">{body}</g>' if getattr(f, "view", "front") == "side" else body


def chandrahasa(f):  # Ravana's iconic Shiva-gifted crescent moon-blade: sweeping Damascus blade, golden crescent guard with ruby/emerald, wrapped hilt & lotus pommel
    return (
        # Sweeping crescent moon Damascus blade
        '<path d="M-28 -72 C-42 -210 -46 -380 -14 -520 C12 -624 58 -696 98 -726 C104 -616 74 -510 52 -410 C32 -316 32 -184 26 -72 Z" fill="#d4dceb" stroke="#2a1d3a" stroke-width="7.5"/>'
        # Shaded back bevel & recessed fuller groove
        '<path d="M-2 -74 C-4 -220 4 -370 28 -500 C46 -592 74 -660 94 -714 C98 -614 70 -510 50 -410 C30 -316 30 -184 24 -74 Z" fill="#7c88a8" opacity=".42" stroke="none"/>'
        '<path d="M-10 -96 C-18 -240 -14 -390 12 -514 C28 -586 52 -644 76 -684" fill="none" stroke="#525e7c" stroke-width="5.5" opacity=".82"/>'
        # Watered Damascus steel ripples & diagonal metallic glint
        '<path d="M-24 -180 Q4 -198 22 -176 M-28 -280 Q2 -298 28 -276 M-22 -380 Q10 -398 40 -374 M-6 -480 Q26 -496 56 -472 M22 -576 Q50 -590 74 -568" fill="none" stroke="#8a96b4" stroke-width="2.6" opacity=".55"/>'
        '<path d="M-32 -320 L38 -366 L36 -344 L-32 -298 Z" fill="#f7e9c6" opacity=".54" stroke="none"/>'
        # Razor-bright warm-ivory honed leading edge
        '<path d="M-20 -90 C-34 -220 -36 -384 -6 -516 C18 -614 56 -678 86 -708" fill="none" stroke="#f7e9c6" stroke-width="5.2" opacity=".95"/>'
        # Gold damascene moon-scroll inlay near ricasso
        f'<path d="M-12 -118 Q0 -148 12 -118 Q0 -106 -12 -118 Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="3"/>'
        # Ornate gilded crescent-moon crossguard with lotus wings & ruby/emerald cabochons
        f'<path d="M-108 -86 Q-64 -42 0 -58 Q64 -42 108 -86 Q76 -98 0 -82 Q-76 -98 -108 -86 Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="7"/>'
        '<path d="M-92 -82 Q-46 -62 0 -70 Q46 -62 92 -82" fill="none" stroke="#f7e9c6" stroke-width="3.2" opacity=".88"/>'
        + _as_gem(0, -70, 11.5, "#c0392b")
        + _as_gem(-66, -74, 7.2, "#2f8f6a")
        + _as_gem(66, -74, 7.2, "#2f8f6a")
        # Diamond-wrapped crimson leather hilt seated cleanly at y=0
        + '<rect x="-13" y="-58" width="26" height="148" rx="6" fill="#5e1a24" stroke="#2a1d3a" stroke-width="6.5"/>'
        + "".join(f'<path d="M-12 {y} L12 {y + 16} M12 {y} L-12 {y + 16}" stroke="{GOLD}" stroke-width="4" opacity=".92"/>' for y in (-46, -22, 2, 26, 50))
        # Sculpted lotus pommel with ruby finial & flowing crimson-gold tassel
        + f'<path d="M-28 92 Q0 72 28 92 Q22 122 0 126 Q-22 122 -28 92 Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="6"/>'
        + _as_gem(0, 104, 7.5, "#c0392b")
        + _as_tassel(0, 126, "#a82824", 5, 58)
    )


def asura_khadga(f):  # Upgraded forged Damascus war-sword for Chanda & Asura elite warriors
    return (
        '<path d="M-20 -58 L-24 -360 Q-10 -440 22 -482 Q38 -400 24 -350 L20 -58 Z" fill="#cfd6e6" stroke="#2a1d3a" stroke-width="7"/>'
        '<path d="M0 -60 L0 -470 Q32 -400 20 -350 L18 -60 Z" fill="#78829e" opacity=".42" stroke="none"/>'
        '<path d="M-20 -240 L22 -268 L20 -250 L-20 -222 Z" fill="#f7e9c6" opacity=".52" stroke="none"/>'
        '<path d="M-14 -72 L-16 -356 Q-6 -420 16 -464" fill="none" stroke="#f7e9c6" stroke-width="4" opacity=".94"/>'
        '<path d="M0 -72 V-440" stroke="#525e7c" stroke-width="3.8"/>'
        f'<path d="M-72 -56 Q-40 -86 0 -68 Q40 -86 72 -56 L62 -36 Q0 -52 -62 -36 Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="6.5"/>'
        + _as_gem(0, -56, 8.5, "#c0392b")
        + '<rect x="-11" y="-42" width="22" height="122" rx="5" fill="#4e1c24" stroke="#2a1d3a" stroke-width="6"/>'
        + "".join(f'<path d="M-10 {y} L10 {y + 14} M10 {y} L-10 {y + 14}" stroke="{GOLD}" stroke-width="3.6"/>' for y in (-32, -10, 12, 34, 56))
        + f'<path d="M-24 82 Q0 66 24 82 Q18 106 0 110 Q-18 106 -24 82 Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="5.5"/>'
        + _as_gem(0, 92, 6.2, "#5a2a8a")
    )


def asura_trishula(f):  # Forged dark-steel & gold Asura war-trishula
    return (
        '<rect x="-9" y="-330" width="18" height="476" rx="5" fill="#3a282c" stroke="#2a1d3a" stroke-width="7"/>'
        '<path d="M-3 -320 V136" stroke="#78585e" stroke-width="3.6" opacity=".78"/>'
        + "".join(
            f'<rect x="-13" y="{y}" width="26" height="14" rx="4" fill="{GOLD}" stroke="#2a1d3a" stroke-width="4"/>'
            for y in (-290, -160, -20, 114)
        )
        # Side curved prongs with shaded bevels & warm-ivory honed edges
        + '<path d="M-10 -330 C-78 -342 -106 -420 -82 -504 C-68 -446 -46 -394 -10 -374 Z" fill="#cfd6e6" stroke="#2a1d3a" stroke-width="6.5"/>'
        + '<path d="M10 -330 C78 -342 106 -420 82 -504 C68 -446 46 -394 10 -374 Z" fill="#a2acc4" stroke="#2a1d3a" stroke-width="6.5"/>'
        + '<path d="M-76 -490 C-94 -418 -68 -356 -16 -344" fill="none" stroke="#f7e9c6" stroke-width="3.8" opacity=".92"/>'
        # Central spear prong
        + '<path d="M-18 -334 Q-22 -442 0 -558 Q22 -442 18 -334 Z" fill="#d4dceb" stroke="#2a1d3a" stroke-width="7"/>'
        + '<path d="M0 -336 V-550 Q18 -442 14 -336 Z" fill="#78829e" opacity=".44" stroke="none"/>'
        + '<path d="M-8 -350 Q-10 -442 -1 -542" fill="none" stroke="#f7e9c6" stroke-width="4" opacity=".95"/>'
        # Gold lotus collar & ruby cabochon + crimson tassel
        + f'<path d="M-30 -326 Q-24 -356 0 -356 Q24 -356 30 -326 Q0 -314 -30 -326 Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="5.5"/>'
        + _as_gem(0, -338, 8.2, "#c0392b")
        + _as_tassel(0, -304, "#a82824", 5, 56)
        + '<path d="M-10 146 L0 186 L10 146 Z" fill="#9aa4bc" stroke="#2a1d3a" stroke-width="4.8"/>'
    )


PROPS.update(bhala=bhala, dhal=dhal, chandrahasa=chandrahasa, asura_khadga=asura_khadga, asura_trishula=asura_trishula)


def maha_khadga(f):   # Museum-grade Shumbha/Mahisha/Ravana great-sword: beveled Damascus broad curved blade, serrated spine, fuller, gold dragon-wing guard with rubies, wrapped grip & lotus pommel
    return (
        '<path d="M-34 -72 L-40 -432 Q-20 -640 56 -722 Q76 -560 38 -432 L34 -72 Z" fill="#d2dae8" stroke="#2a1d3a" stroke-width="7.8"/>'
        # Shaded back bevel & deep fuller groove
        '<path d="M0 -76 L2 -432 Q22 -578 52 -710 Q70 -562 34 -432 L30 -76 Z" fill="#7c88a6" opacity=".44" stroke="none"/>'
        '<path d="M-6 -96 Q-8 -400 34 -686" fill="none" stroke="#525e7c" stroke-width="6" opacity=".82"/>'
        # Watered Damascus steel waves & diagonal specular sheen
        '<path d="M-30 -180 Q0 -198 30 -180 M-34 -280 Q0 -298 34 -280 M-32 -380 Q4 -398 36 -380 M-18 -490 Q16 -508 48 -488" fill="none" stroke="#8a96b4" stroke-width="2.8" opacity=".55"/>'
        '<path d="M-36 -324 L36 -368 L34 -344 L-36 -300 Z" fill="#f7e9c6" opacity=".52" stroke="none"/>'
        # Razor-bright warm-ivory leading edge highlight
        '<path d="M-28 -90 L-32 -430 Q-12 -618 48 -702" fill="none" stroke="#f7e9c6" stroke-width="5.2" opacity=".95"/>'
        # Beveled serrated back teeth with lit edge
        '<path d="M-40 -150 l-20 18 l20 18 M-40 -230 l-22 16 l22 16 M-40 -310 l-22 16 l22 16 M-38 -390 l-20 14 l20 14" fill="#9aa4bc" stroke="#2a1d3a" stroke-width="5"/>'
        # Sculpted gold dragon-wing quillon guard with lotus petals & gems
        f'<path d="M-112 -72 Q-70 -116 0 -92 Q70 -116 112 -72 Q70 -48 0 -62 Q-70 -48 -112 -72 Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="7.5"/>'
        '<path d="M-96 -74 Q-48 -98 0 -82 Q48 -98 96 -74" fill="none" stroke="#f7e9c6" stroke-width="3.4" opacity=".9"/>'
        + _as_gem(0, -78, 12.5, "#c0392b")
        + _as_gem(-74, -74, 7.8, "#5a2a8a")
        + _as_gem(74, -74, 7.8, "#5a2a8a")
        # Diamond-wrapped crimson hilt seated at y=0
        + '<rect x="-13" y="-62" width="26" height="152" rx="6" fill="#4e1a28" stroke="#2a1d3a" stroke-width="6.8"/>'
        + "".join(f'<path d="M-12 {y} L12 {y + 18} M12 {y} L-12 {y + 18}" stroke="{GOLD}" stroke-width="4.2" opacity=".92"/>' for y in (-48, -22, 4, 30, 56))
        # Lotus pommel with amethyst gem & flowing tassel
        + f'<path d="M-28 94 Q0 76 28 94 Q22 122 0 126 Q-22 122 -28 94 Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="6.5"/>'
        + _as_gem(0, 104, 7.5, "#5a2a8a")
        + _as_tassel(0, 126, "#5a2a8a", 5, 62)
    )


def naga_gada(f):     # Museum-grade Nishumbha/Kumbhakarna/Ravana fluted iron war-mace: beveled spikes, gilded skull crest, lotus collar, chain links & banded haft
    sp = ""
    for i in range(12):
        a = i * math.pi / 6.0
        x0, y0 = 104 * math.cos(a - 0.10), -380 + 104 * math.sin(a - 0.10)
        xt, yt = 186 * math.cos(a), -380 + 186 * math.sin(a)
        x1, y1 = 104 * math.cos(a + 0.10), -380 + 104 * math.sin(a + 0.10)
        xm, ym = 104 * math.cos(a), -380 + 104 * math.sin(a)
        sp += (f'<path d="M{x0:.1f} {y0:.1f} L{xt:.1f} {yt:.1f} L{x1:.1f} {y1:.1f} Z" fill="#cfd6e6" stroke="#2a1d3a" stroke-width="5"/>'
               f'<path d="M{xm:.1f} {ym:.1f} L{xt:.1f} {yt:.1f} L{x1:.1f} {y1:.1f} Z" fill="#78829e" opacity=".52" stroke="none"/>')
    return (
        '<rect x="-15" y="-300" width="30" height="464" rx="8" fill="#3a282c" stroke="#2a1d3a" stroke-width="7.5"/>'
        '<path d="M-5 -290 V154" stroke="#76565c" stroke-width="4.5" opacity=".76"/>'
        + "".join(
            f'<rect x="-19" y="{y - 7}" width="38" height="14" rx="4" fill="{GOLD}" stroke="#2a1d3a" stroke-width="4.2"/>'
            f'<path d="M-14 {y - 3} H14" stroke="#f7e9c6" stroke-width="2.4" opacity=".88"/>'
            for y in (-236, -134, -30, 74, 146)
        )
        # Forged iron chains hanging from mace neck
        + '<path d="M-56 -302 q-32 24 -12 54 q24 -12 30 -46 M56 -302 q32 24 12 54 q-24 -12 -30 -46" fill="none" stroke="#2a1d3a" stroke-width="14" stroke-linecap="round"/>'
        + '<path d="M-56 -302 q-32 24 -12 54 q24 -12 30 -46 M56 -302 q32 24 12 54 q-24 -12 -30 -46" fill="none" stroke="#9aa4bc" stroke-width="7.5" stroke-linecap="round"/>'
        + sp
        # Fluted heavy iron sphere with dual-tone shading & specular arc
        + '<circle cy="-380" r="112" fill="#4f566a" stroke="#2a1d3a" stroke-width="8.5"/>'
        + '<path d="M0 -492 A112 112 0 0 1 0 -268 A74 112 0 0 0 0 -492 Z" fill="#323848" opacity=".55" stroke="none"/>'
        + "".join(f'<path d="M0 -490 Q{dx} -380 0 -270" fill="none" stroke="#2a1d3a" stroke-width="4.2" opacity=".72"/>' for dx in (-76, -38, 38, 76))
        + '<circle cy="-380" r="82" fill="#687086" stroke="#2a1d3a" stroke-width="4.5"/>'
        + '<path d="M-74 -434 Q-32 -478 24 -446" fill="none" stroke="#f7e9c6" stroke-width="6.5" opacity=".85"/>'
        # Lotus-petal neck collar
        + f'<path d="M-36 -272 Q-28 -300 0 -300 Q28 -300 36 -272 Q0 -260 -36 -272 Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="5.5"/>'
        # Sculpted shaded ivory skull crest with gilded brow & ruby bindu
        + '<path d="M-40 -418 Q-44 -472 0 -480 Q44 -472 40 -418 Q24 -396 0 -396 Q-24 -396 -40 -418 Z" fill="#f2ead4" stroke="#2a1d3a" stroke-width="5.5"/>'
        + '<path d="M2 -478 Q38 -470 36 -418 Q22 -398 0 -398 Z" fill="#c8baa0" opacity=".42" stroke="none"/>'
        + f'<path d="M-36 -454 Q0 -466 36 -454" fill="none" stroke="{GOLD}" stroke-width="6.5"/>'
        + _as_gem(0, -460, 5.5, "#c0392b")
        + '<circle cx="-14" cy="-442" r="8.5" fill="#2a1d3a" stroke="none"/><circle cx="14" cy="-442" r="8.5" fill="#2a1d3a" stroke="none"/>'
        + '<circle cx="-14" cy="-442" r="3" fill="#e8602a" stroke="none"/><circle cx="14" cy="-442" r="3" fill="#e8602a" stroke="none"/>'
        + '<path d="M-16 164 L0 202 L16 164 Z" fill="#9aa4bc" stroke="#2a1d3a" stroke-width="5"/>'
    )


def hiranya_gada(f):  # Museum-grade Hiranyakashipu/Ravana royal golden war-mace: fluted melon-ribbed gilded sphere, beveled spikes, ruby filigree heart & lotus collar
    sp = ""
    for i in range(12):
        a = i * math.pi / 6.0
        x0, y0 = 96 * math.cos(a - 0.11), -380 + 96 * math.sin(a - 0.11)
        xt, yt = 158 * math.cos(a), -380 + 158 * math.sin(a)
        x1, y1 = 96 * math.cos(a + 0.11), -380 + 96 * math.sin(a + 0.11)
        xm, ym = 96 * math.cos(a), -380 + 96 * math.sin(a)
        sp += (f'<path d="M{x0:.1f} {y0:.1f} L{xt:.1f} {yt:.1f} L{x1:.1f} {y1:.1f} Z" fill="#f2d68a" stroke="#2a1d3a" stroke-width="4.8"/>'
               f'<path d="M{xm:.1f} {ym:.1f} L{xt:.1f} {yt:.1f} L{x1:.1f} {y1:.1f} Z" fill="#a8741e" opacity=".48" stroke="none"/>')
    return (
        '<rect x="-14" y="-300" width="28" height="460" rx="8" fill="#5e2a18" stroke="#2a1d3a" stroke-width="7.5"/>'
        + "".join(f'<path d="M-13 {y} L13 {y + 18} M13 {y} L-13 {y + 18}" stroke="{GOLD}" stroke-width="3.6" opacity=".88"/>' for y in (-220, -160, -80, -20, 40, 100))
        + "".join(
            f'<rect x="-18" y="{y - 7}" width="36" height="14" rx="4" fill="{GOLD}" stroke="#2a1d3a" stroke-width="4.2"/>'
            f'<path d="M-13 {y - 3} H13" stroke="#f7e9c6" stroke-width="2.4" opacity=".9"/>'
            for y in (-244, -124, -4, 118)
        )
        + sp
        # Fluted gilded sphere with rich gold/bronze bevels & warm-ivory ridge glints
        + '<circle cy="-380" r="104" fill="#d9a238" stroke="#2a1d3a" stroke-width="8.5"/>'
        + '<path d="M0 -484 A104 104 0 0 1 0 -276 A68 104 0 0 0 0 -484 Z" fill="#9c6a18" opacity=".48" stroke="none"/>'
        + "".join(f'<path d="M0 -482 Q{dx} -380 0 -278" fill="none" stroke="#8a5a14" stroke-width="4.6" opacity=".82"/>' for dx in (-76, -38, 38, 76))
        + "".join(f'<path d="M-2 -474 Q{dx} -380 -2 -286" fill="none" stroke="#f7e9c6" stroke-width="3.4" opacity=".85"/>' for dx in (-68, -32))
        + '<path d="M-98 -380 Q0 -354 98 -380" fill="none" stroke="#8a5a14" stroke-width="6.5"/>'
        + '<path d="M-94 -386 Q0 -362 94 -386" fill="none" stroke="#f7e9c6" stroke-width="2.8" opacity=".85"/>'
        # Lotus neck collar
        + f'<path d="M-36 -278 Q-28 -304 0 -304 Q28 -304 36 -278 Q0 -266 -36 -278 Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="5.5"/>'
        + "".join(f'<path d="M{xx - 10} -278 Q{xx} -300 {xx + 10} -278 Z" fill="#f2d68a" stroke="#2a1d3a" stroke-width="2.5"/>' for xx in (-18, 0, 18))
        # Central ruby cabochon & twin emerald studs + stepped golden crown finial
        + _as_gem(0, -380, 19.0, "#a8322a")
        + _as_gem(-52, -374, 8.5, "#2f8f6a")
        + _as_gem(52, -374, 8.5, "#2f8f6a")
        + f'<path d="M-26 -484 L0 -548 L26 -484 Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="5.8"/>'
        + '<path d="M-10 -488 L-1 -536" stroke="#f7e9c6" stroke-width="3.2" opacity=".9"/>'
        + _as_gem(0, -548, 6.2, "#c0392b")
        + f'<path d="M-30 162 Q0 198 30 162 Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="5.5"/>'
    )


def dhuma_parashu(f): # Museum-grade Dhumralochana/Ravana double-crescent battle-axe: forged Damascus blades, honed warm-ivory edges, lotus gold socket & subtle smoke wisps
    smoke = "".join(
        f'<path d="M{x} {y} q{dx} -50 {dx * -.4:.0f} -100 q{-dx * .8:.0f} -40 {dx * .5:.0f} -86" fill="none" stroke="#4a4854" stroke-width="{w}" stroke-linecap="round" opacity=".52"/>'
        for x, y, dx, w in ((-124, -520, 26, 13), (132, -500, -22, 11), (0, -648, 18, 9))
    )
    return (
        '<rect x="-11" y="-560" width="22" height="706" rx="6" fill="#3e2a22" stroke="#2a1d3a" stroke-width="7.5"/>'
        '<path d="M-4 -548 V136" stroke="#7a5a4a" stroke-width="3.6" opacity=".76"/>'
        + "".join(
            f'<rect x="-15" y="{y}" width="30" height="14" rx="4" fill="{GOLD}" stroke="#2a1d3a" stroke-width="4"/>'
            for y in (-410, -240, -60, 112)
        )
        + smoke
        # Forged Damascus twin crescent blades with honed warm-ivory bevels & fuller arcs
        + '<path d="M-12 -544 Q-144 -608 -154 -470 Q-122 -416 -12 -438 Z" fill="#cfd6e6" stroke="#2a1d3a" stroke-width="7.5"/>'
        + '<path d="M-126 -548 Q-150 -506 -144 -462 Q-126 -428 -102 -432 Q-126 -468 -126 -512 Z" fill="#f7e9c6" opacity=".78" stroke="none"/>'
        + '<path d="M-18 -522 Q-106 -556 -130 -476" fill="none" stroke="#f7e9c6" stroke-width="5" opacity=".94"/>'
        + '<path d="M-24 -462 Q-76 -474 -110 -448" fill="none" stroke="#626e8a" stroke-width="4.2" opacity=".82"/>'
        + '<path d="M12 -544 Q144 -608 154 -470 Q122 -416 12 -438 Z" fill="#9ea8c0" stroke="#2a1d3a" stroke-width="7.5"/>'
        + '<path d="M126 -548 Q150 -506 144 -462 Q126 -428 102 -432 Q126 -468 126 -512 Z" fill="#f7e9c6" opacity=".62" stroke="none"/>'
        + '<path d="M18 -522 Q106 -556 130 -476" fill="none" stroke="#f7e9c6" stroke-width="4.2" opacity=".85"/>'
        # Riveted lotus gold socket collar with central ruby cabochon
        + f'<rect x="-20" y="-546" width="40" height="110" rx="8" fill="{GOLD}" stroke="#2a1d3a" stroke-width="5.5"/>'
        + _as_gem(0, -490, 12.5, "#c0392b")
        + "".join(f'<circle cx="0" cy="{yy}" r="4.2" fill="#f2d68a" stroke="#2a1d3a" stroke-width="2.2"/>' for yy in (-530, -450))
        # Forged Damascus spear-tip finial & butt spike
        + '<path d="M-12 -558 L0 -706 L12 -558 Z" fill="#cfd6e6" stroke="#2a1d3a" stroke-width="5.5"/>'
        + '<path d="M0 -560 V-700 L10 -560 Z" fill="#78829e" opacity=".44" stroke="none"/>'
        + '<path d="M-5 -570 L-1 -692" stroke="#f7e9c6" stroke-width="3.2" opacity=".92"/>'
        + f'<path d="M-11 146 L0 186 L11 146 Z" fill="{GOLD}" stroke="#2a1d3a" stroke-width="4.8"/>'
    )


def pattisha(f):      # Museum-grade Munda/Ravana war-glaive: gold-banded haft, beveled Damascus pole-blade, hooked spur, sculpted skull boss & crimson horsehair tassel
    return (
        '<rect x="-10" y="-440" width="20" height="584" rx="6" fill="#322822" stroke="#2a1d3a" stroke-width="7.5"/>'
        '<path d="M-3 -430 V134" stroke="#6c5648" stroke-width="3.6" opacity=".76"/>'
        + "".join(
            f'<rect x="-14" y="{y}" width="28" height="14" rx="4" fill="{GOLD}" stroke="#2a1d3a" stroke-width="4"/>'
            for y in (-320, -180, -30, 112)
        )
        # Broad curved Damascus glaive blade with dual-tone bevel & warm-ivory honed edge
        + '<path d="M-26 -440 Q-94 -564 -20 -706 Q12 -768 38 -694 Q68 -602 26 -440 Z" fill="#cfd6e6" stroke="#2a1d3a" stroke-width="7.5"/>'
        + '<path d="M4 -444 Q32 -578 16 -732 Q42 -670 52 -590 Q56 -514 24 -444 Z" fill="#78829e" opacity=".44" stroke="none"/>'
        + '<path d="M-4 -454 Q-34 -582 10 -694" fill="none" stroke="#525e7c" stroke-width="5" opacity=".82"/>'
        + '<path d="M-22 -460 Q-76 -568 -14 -694 Q4 -726 14 -738" fill="none" stroke="#f7e9c6" stroke-width="4.8" opacity=".95"/>'
        # Hooked back spur with beveled gleam
        + '<path d="M26 -524 Q94 -546 104 -482 Q66 -492 30 -470 Z" fill="#9ea8c0" stroke="#2a1d3a" stroke-width="5.5"/>'
        + '<path d="M34 -514 Q82 -528 94 -492" fill="none" stroke="#f7e9c6" stroke-width="3" opacity=".88"/>'
        # Lotus gold collar + sculpted shaded ivory skull boss + crimson horsehair tassel
        + f'<rect x="-22" y="-448" width="44" height="18" rx="5" fill="{GOLD}" stroke="#2a1d3a" stroke-width="5"/>'
        + '<path d="M-34 -398 Q-38 -440 0 -446 Q38 -440 34 -398 Q18 -380 0 -380 Q-18 -380 -34 -398 Z" fill="#f2ead4" stroke="#2a1d3a" stroke-width="5.5"/>'
        + '<path d="M2 -444 Q34 -438 30 -398 Q18 -382 0 -382 Z" fill="#c8baa0" opacity=".42" stroke="none"/>'
        + '<circle cx="-12" cy="-416" r="7" fill="#2a1d3a" stroke="none"/><circle cx="12" cy="-416" r="7" fill="#2a1d3a" stroke="none"/>'
        + _as_gem(0, -434, 4.8, "#c0392b")
        + _as_tassel(0, -378, "#a8322a", 6, 118)
        + '<path d="M-10 144 L0 184 L10 144 Z" fill="#9aa4bc" stroke="#2a1d3a" stroke-width="4.8"/>'
    )


def maha_dhal(f):     # Museum-grade Mahisha/Ravana/Chanda Kirtimukha war-shield: riveted iron rim, 12 beveled spikes, damascene gold ring & sculpted bronze-crimson Kirtimukha lion-demon boss
    sp = ""
    for i in range(12):
        a = i * math.pi / 6.0
        x0, y0 = 148 * math.cos(a - 0.11), 148 * math.sin(a - 0.11)
        xt, yt = 198 * math.cos(a), 198 * math.sin(a)
        x1, y1 = 148 * math.cos(a + 0.11), 148 * math.sin(a + 0.11)
        xm, ym = 148 * math.cos(a), 148 * math.sin(a)
        sp += (f'<path d="M{x0:.1f} {y0:.1f} L{xt:.1f} {yt:.1f} L{x1:.1f} {y1:.1f} Z" fill="#cfd6e6" stroke="#2a1d3a" stroke-width="4.8"/>'
               f'<path d="M{xm:.1f} {ym:.1f} L{xt:.1f} {yt:.1f} L{x1:.1f} {y1:.1f} Z" fill="#78829e" opacity=".52" stroke="none"/>')
    rivs = "".join(
        f'<circle cx="{138 * math.cos(i * .5236):.1f}" cy="{138 * math.sin(i * .5236):.1f}" r="5.2" fill="{GOLD}" stroke="#2a1d3a" stroke-width="2.5"/>'
        for i in range(12)
    )
    body = (
        sp
        + '<circle r="156" fill="#464b5c" stroke="#2a1d3a" stroke-width="9.5"/>'
        + '<circle r="126" fill="#74241a" stroke="#2a1d3a" stroke-width="6"/>'
        + '<path d="M0 -126 A126 126 0 0 1 0 126 A88 126 0 0 0 0 -126 Z" fill="#48120e" opacity=".46" stroke="none"/>'
        + f'<circle r="102" fill="none" stroke="{GOLD}" stroke-width="8"/>'
        + '<circle r="90" fill="none" stroke="#9e6c1c" stroke-width="3" stroke-dasharray="14 10"/>'
        + rivs
        # Sculpted embossed bronze-gold Kirtimukha lion-demon boss (museum-grade temple relief)
        + f'<path d="M-74 -18 C-82 -68 -44 -96 0 -98 C44 -96 82 -68 74 -18 C78 24 46 66 0 74 C-46 66 -78 24 -74 -18 Z" fill="#c98e32" stroke="#2a1d3a" stroke-width="6"/>'
        + '<path d="M0 -96 C42 -94 78 -66 72 -18 C74 22 44 62 0 72 Z" fill="#8f5c18" opacity=".42" stroke="none"/>'
        # Fierce layered Kirtimukha brows & horns
        + f'<path d="M-52 -78 Q-76 -116 -46 -130 Q-32 -106 -24 -84 M52 -78 Q76 -116 46 -130 Q32 -106 24 -84" fill="{GOLD}" stroke="#2a1d3a" stroke-width="5"/>'
        + '<path d="M-60 -34 Q-36 -64 -8 -44 L-6 -24 Q-32 -20 -60 -34 Z M60 -34 Q36 -64 8 -44 L6 -24 Q32 -20 60 -34 Z" fill="#f5c85c" stroke="#2a1d3a" stroke-width="4.5"/>'
        + '<circle cx="-30" cy="-36" r="7.5" fill="#c0392b" stroke="#2a1d3a" stroke-width="2"/><circle cx="30" cy="-36" r="7.5" fill="#c0392b" stroke="#2a1d3a" stroke-width="2"/>'
        + '<circle cx="-32" cy="-38" r="2.6" fill="#f7e9c6" stroke="none"/><circle cx="28" cy="-38" r="2.6" fill="#f7e9c6" stroke="none"/>'
        # Sculpted nose ridge, ruby bindu, and ivory fangs
        + _as_gem(0, -64, 7.5, "#c0392b")
        + '<path d="M-46 16 Q0 42 46 16 L38 46 Q0 62 -38 46 Z" fill="#3a1214" stroke="#2a1d3a" stroke-width="4.5"/>'
        + '<path d="M-36 22 L-28 46 L-18 26 Z M36 22 L28 46 L18 26 Z" fill="#f7eed6" stroke="#2a1d3a" stroke-width="3"/>'
        + '<path d="M-14 26 L-8 38 L-2 26 M2 26 L8 38 L14 26" fill="#f7eed6" stroke="#2a1d3a" stroke-width="2.6"/>'
        + '<path d="M-98 -68 Q-54 -116 14 -118" fill="none" stroke="#f7e9c6" stroke-width="5.5" opacity=".76"/>'
    )
    return f'<g transform="scale(0.55 1)">{body}</g>' if getattr(f, "view", "front") == "side" else body


PROPS.update(maha_khadga=maha_khadga, naga_gada=naga_gada, hiranya_gada=hiranya_gada, dhuma_parashu=dhuma_parashu, pattisha=pattisha, maha_dhal=maha_dhal)


def _recolor(F, new):
    for L in list(F.layers):
        out = []
        for s in F.layers[L]:
            for k, c in OLD.items():
                if k in new:
                    s = s.replace(c, new[k])
            out.append(s)
        F.layers[L] = out


def _wrap_x(svg, cx, sx):
    if abs(sx - 1.0) < 0.005:
        return svg
    return f'<g transform="translate({cx:.1f} 0) scale({sx:.3f} 1) translate({-cx:.1f} 0)">{svg}</g>'


def _asura_rim_col(armor):
    """Warm-crayon rim highlight harmonized to each asura's metallic armor highlight."""
    return mix(armor["bl"], "#e8b48a", 0.38)


def _muscle(F, skin, armor, k, wf=1.0):
    """2.5D sculpted broad-shouldered metallic pectoral bevel & oblique relief harmonized to the cuirass across front, 3/4, and side views."""
    vw = getattr(F, "view", "front")
    bl, bd = armor["bl"], armor["bd"]
    spec = mix(bl, "#faf0d4", 0.44)
    shd = mix(bd, "#2a1d3a", 0.38)
    rim = _asura_rim_col(armor)
    if vw == "side":
        # Clean metallic chest-plate contour bevels aligned to the side cuirass (zero translucent skin blotch)
        pec = (f'<path d="M558 996 Q604 988 634 1018" fill="none" stroke="{spec}" stroke-width="3.6" opacity="{min(0.74, .52 * k):.2f}" stroke-linecap="round"/>'
               f'<path d="M548 1062 Q608 1080 640 1044" fill="none" stroke="{shd}" stroke-width="{3.6 + 1.8 * k:.1f}" opacity=".68" stroke-linecap="round"/>'
               f'<path d="M472 952 Q522 976 588 962" fill="none" stroke="{rim}" stroke-width="3.4" opacity=".54" stroke-linecap="round"/>')
        abs_ = ("".join(f'<path d="M552 {1112 + 34 * i} Q588 {1122 + 34 * i} 612 {1110 + 34 * i}" fill="none" stroke="{shd}" stroke-width="{2.6 + 1.4 * k:.1f}" opacity=".46" stroke-linecap="round"/>' for i in range(3))
                + f'<path d="M538 1106 Q530 1166 540 1230" fill="none" stroke="{shd}" stroke-width="2.8" opacity=".38"/>')
        F.add("front", _flip(F, pec + abs_))
        return
    if vw == "three_quarter":
        pec = (f'<path d="M466 1004 Q510 984 540 1018" fill="none" stroke="{spec}" stroke-width="3.8" opacity="{min(0.74, .52 * k):.2f}" stroke-linecap="round"/>'
               f'<path d="M462 1068 Q514 1088 548 1042" fill="none" stroke="{shd}" stroke-width="{3.8 + 1.8 * k:.1f}" opacity=".66" stroke-linecap="round"/>'
               f'<path d="M582 1004 Q616 986 640 1018" fill="none" stroke="{spec}" stroke-width="3.6" opacity="{min(0.70, .48 * k):.2f}" stroke-linecap="round"/>'
               f'<path d="M574 1066 Q620 1086 646 1042" fill="none" stroke="{shd}" stroke-width="{3.8 + 1.8 * k:.1f}" opacity=".66" stroke-linecap="round"/>'
               f'<path d="M432 968 Q544 1002 642 968" fill="none" stroke="{rim}" stroke-width="3.4" opacity=".54" stroke-linecap="round"/>')
        abs_ = ("".join(f'<path d="M518 {1118 + 36 * i} Q558 {1130 + 36 * i} 602 {1118 + 36 * i}" fill="none" stroke="{shd}" stroke-width="{2.8 + 1.4 * k:.1f}" opacity=".48" stroke-linecap="round"/>' for i in range(3))
                + f'<path d="M476 1104 Q492 1168 490 1232 M630 1104 Q616 1168 616 1232" fill="none" stroke="{shd}" stroke-width="2.8" opacity=".38"/>')
        F.add("front", _flip(F, _wrap_x(pec + abs_, 532.0, wf)))
        return
    pec = lambda sg: (f'<path d="M{540 + sg * 24} 1004 Q{540 + sg * 82} 978 {540 + sg * 116} 1020" fill="none" stroke="{spec}" stroke-width="3.8" opacity="{min(0.76, .54 * k):.2f}" stroke-linecap="round"/>'
                      f'<path d="M{540 + sg * 16} 1072 Q{540 + sg * 90} 1098 {540 + sg * 130} 1046" fill="none" stroke="{shd}" stroke-width="{4.0 + 2.0 * k:.1f}" opacity=".68" stroke-linecap="round"/>')
    clav = f'<path d="M438 968 Q540 1004 642 968" fill="none" stroke="{rim}" stroke-width="3.6" opacity=".56"/>'
    abs_ = ("".join(f'<path d="M{540 - 48} {1120 + 36 * i} Q540 {1134 + 36 * i} {540 + 48} {1120 + 36 * i}" fill="none" stroke="{shd}" stroke-width="{3.0 + 1.5 * k:.1f}" opacity=".50"/>' for i in range(3))
            + f'<path d="M540 1098 V1248" stroke="{shd}" stroke-width="{3.6 + 1.5 * k:.1f}" opacity=".50"/>'
            + f'<path d="M452 1106 Q468 1170 468 1236 M628 1106 Q612 1170 612 1236" fill="none" stroke="{shd}" stroke-width="3.0" opacity=".40"/>')
    F.add("front", _wrap_x(pec(-1) + pec(1) + clav + abs_, 540.0, wf))


def _arm_joints_exact(F, a):
    """Compute exact (S, E, W, is_far) matching crayon_human's arm kinematics across front, 3/4, and side views."""
    vw = getattr(F, "view", "front")
    fd = getattr(F, "facing", 1)
    if getattr(F, "_is_anime", False) and hasattr(F, "arm_joints_for_view"):
        S, E, W = F.arm_joints_for_view(a)
        is_far = ((a.sd == fd) or bool(getattr(a, "back", False))) if vw in ("side", "three_quarter") else bool(getattr(a, "back", False))
        return S, E, W, is_far
    if vw == "side":
        bm = F._body_metrics_side()
        is_kid = bm["is_kid"]
        is_far = (a.sd == fd) or a.back
        ul = a.ul * ((.78 if F.age == "infant" else .84) if is_kid else 1.0)
        fl = a.fl * ((.78 if F.age == "infant" else .84) if is_kid else 1.0)
        if getattr(F, "_bt_active", False) and not is_kid:
            _sh_cx = (bm["bx_sh"] + bm["chest_x"]) * 0.5 - 6.0
            sx = _sh_cx + (fd * 14.0 if is_far else -fd * 14.0)
            sy = 982 + a.dy + getattr(F, "_bt_droop", 0.0)
        else:
            sx = 540 + (fd * (14 + 14 * bm["db"]) if is_far else -fd * (14 + 12 * bm["db"]))
            sy = 982 + a.dy
        if is_kid:
            sy = 905 + (sy - 905) * 0.88
        prof = (getattr(F, "legs", None) or {}).get("profile", 0)
        if prof:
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
        return (sx, sy), (ex, ey), (wx, wy), is_far
    if vw == "three_quarter":
        bm = F._body_metrics_side()
        is_kid = bm["is_kid"]
        is_far = (a.sd == fd) or a.back
        sw_a = (F.sw * (0.72 if is_far else 0.94)) - (10 if is_kid else 6)
        S, E, W = a.joints(sw_a)
        droop = getattr(F, "_bt_droop", 0.0)
        if droop:
            S = (S[0], S[1] + droop)
            E = (E[0], E[1] + droop)
            W = (W[0], W[1] + droop)
        return S, E, W, is_far
    S, E, W = a.joints(F.sw)
    return S, E, W, bool(getattr(a, "back", False))


def _deltoid_and_armbands(F, armor, wf=1.0, arms=None, style="default"):
    """Anatomically joint-tracked spiked bronze-gold keyura (armlets) & double-beaded studded kankana (war wrist bracers) across front, 3/4, and side views."""
    vw = getattr(F, "view", "front")
    bz, bd, bl, cr, crl = armor["bz"], armor["bd"], armor["bl"], armor["crest"], armor["crest_l"]
    ir = armor["ir"]
    spec = mix(bl, "#faf0d4", 0.46)
    spike_hl = mix(ir, "#f4ead4", 0.50)
    rim = _asura_rim_col(armor)
    g_body, g_yoke, g_paul = _register_armor_grads(F, armor)

    def _keyura_glyph(w_half=34.0, h_half=18.5):
        return (
            # Lateral forged war-spikes flanking the upper keyura cuff
            f'<path d="M{-w_half + 2:.1f} {-h_half + 4:.1f} L{-w_half - 15:.1f} {-h_half - 14:.1f} L{-w_half + 13:.1f} {-h_half + 1:.1f} Z" fill="{ir}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
            f'<path d="M{w_half - 2:.1f} {-h_half + 4:.1f} L{w_half + 15:.1f} {-h_half - 14:.1f} L{w_half - 13:.1f} {-h_half + 1:.1f} Z" fill="{ir}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
            f'<path d="M{-w_half + 4:.1f} {-h_half + 2:.1f} L{-w_half - 10:.1f} {-h_half - 10:.1f} M{w_half - 4:.1f} {-h_half + 2:.1f} L{w_half + 10:.1f} {-h_half - 10:.1f}" fill="none" stroke="{spike_hl}" stroke-width="2.0" opacity=".86" stroke-linecap="round"/>'
            # Sculpted double-rimmed bronze-gold armlet cuff with flared spiked lotus crest
            f'<path d="M{-w_half:.1f} {-h_half:.1f} Q0 {-h_half + 9:.1f} {w_half:.1f} {-h_half:.1f} '
            f'L{w_half * 0.94:.1f} {h_half:.1f} Q0 {h_half + 10:.1f} {-w_half * 0.94:.1f} {h_half:.1f} Z" fill="url(#{g_paul})" stroke-width="5.2"/>'
            f'<path d="M{-w_half * 0.88:.1f} {-h_half + 5:.1f} Q0 {-h_half + 13:.1f} {w_half * 0.88:.1f} {-h_half + 5:.1f}" fill="none" stroke="{spec}" stroke-width="3.4" opacity=".92"/>'
            f'<path d="M{-w_half * 0.84:.1f} {h_half - 4:.1f} Q0 {h_half + 5:.1f} {w_half * 0.84:.1f} {h_half - 4:.1f}" fill="none" stroke="{bd}" stroke-width="3.6" opacity=".82"/>'
            # Crowned spiked keyura lotus finial + gold filigree studs + faceted ruby centerpiece
            f'<path d="M-20 {-h_half + 3:.1f} L-12 {-h_half - 14:.1f} L-5 {-h_half + 1:.1f} L0 {-h_half - 24:.1f} L5 {-h_half + 1:.1f} L12 {-h_half - 14:.1f} L20 {-h_half + 3:.1f} Z" fill="{bl}" stroke="{INK}" stroke-width="3.4" stroke-linejoin="round"/>'
            f'<path d="M0 {-h_half - 20:.1f} V{-h_half + 1:.1f}" stroke="{spec}" stroke-width="2.2" opacity=".90"/>'
            f'<polygon points="0,{-h_half - 6:.1f} 14,1 0,{h_half + 7:.1f} -14,1" fill="{bz}" stroke-width="3.8"/>'
            f'<circle cx="0" cy="1" r="7.0" fill="{cr}" stroke-width="2.6"/>'
            f'<circle cx="-2.2" cy="-1.2" r="2.4" fill="#faf0d4" stroke="none" opacity=".94"/>'
            f'<circle cx="{-w_half * 0.62:.1f}" cy="1" r="3.6" fill="{spec}" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="{w_half * 0.62:.1f}" cy="1" r="3.6" fill="{spec}" stroke="{INK}" stroke-width="1.8"/>'
        )

    def _kankana_glyph(w_half=25.0, h_half=16.5):
        return (
            # Layered double-beaded studded Asura war wrist bracer / kankana bangle stack
            f'<path d="M{-w_half:.1f} {-h_half:.1f} Q0 {-h_half + 5:.1f} {w_half:.1f} {-h_half:.1f} '
            f'L{w_half * 0.92:.1f} {h_half:.1f} Q0 {h_half + 6:.1f} {-w_half * 0.92:.1f} {h_half:.1f} Z" fill="url(#{g_paul})" stroke-width="4.6"/>'
            f'<path d="M{-w_half * 0.92:.1f} {-h_half + 4.5:.1f} Q0 {-h_half + 9:.1f} {w_half * 0.92:.1f} {-h_half + 4.5:.1f}" fill="none" stroke="{spec}" stroke-width="3.4" opacity=".94"/>'
            f'<path d="M{-w_half * 0.90:.1f} {h_half - 4.5:.1f} Q0 {h_half + 1:.1f} {w_half * 0.90:.1f} {h_half - 4.5:.1f}" fill="none" stroke="{bd}" stroke-width="3.4" opacity=".82"/>'
            f'<path d="M{-w_half * 0.86:.1f} 0 H{w_half * 0.86:.1f}" stroke="{bd}" stroke-width="2.8" opacity=".68"/>'
            f'<circle cx="{-w_half * 0.64:.1f}" cy="0" r="3.4" fill="{spec}" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="{w_half * 0.64:.1f}" cy="0" r="3.4" fill="{spec}" stroke="{INK}" stroke-width="1.8"/>'
            f'<polygon points="0,-9 8,0 0,9 -8,0" fill="{bl}" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="0" cy="0" r="5.2" fill="{cr}" stroke-width="2.2"/>'
            f'<circle cx="-1.6" cy="-1.6" r="1.8" fill="#faf0d4" stroke="none" opacity=".94"/>'
        )

    def _vambrace_glyph(w_half=24.0, h_half=28.0, sd=-1):
        """Forged spiked bronze/plum-iron Asura war-vambrace aligned along forearm axis."""
        sp_dir = -1 if sd < 0 else 1
        sp_x = sp_dir * (w_half - 1.0)
        sp_tip = sp_dir * (w_half + 15.0)
        return (
            f'<path d="M{-w_half:.1f} {-h_half:.1f} Q0 {-h_half + 6:.1f} {w_half:.1f} {-h_half:.1f} '
            f'L{w_half * 0.86:.1f} {h_half:.1f} Q0 {h_half + 6:.1f} {-w_half * 0.86:.1f} {h_half:.1f} Z" '
            f'fill="url(#{g_body})" stroke="{INK}" stroke-width="4.4"/>'
            f'<path d="M{sp_x:.1f} {-h_half * 0.58:.1f} L{sp_tip:.1f} {-h_half * 0.82:.1f} L{sp_x * 0.86:.1f} {-h_half * 0.14:.1f} Z" '
            f'fill="{ir}" stroke="{INK}" stroke-width="3.0" stroke-linejoin="round"/>'
            f'<path d="M{sp_x * 0.94:.1f} {h_half * 0.06:.1f} L{sp_tip * 0.94:.1f} {h_half * 0.24:.1f} L{sp_x * 0.84:.1f} {h_half * 0.52:.1f} Z" '
            f'fill="{ir}" stroke="{INK}" stroke-width="2.8" stroke-linejoin="round"/>'
            f'<path d="M0 {-h_half + 4:.1f} V{h_half - 4:.1f}" stroke="{spec}" stroke-width="3.2" opacity=".88" stroke-linecap="round"/>'
            f'<path d="M{-w_half * 0.88:.1f} {-h_half + 5:.1f} Q0 {-h_half + 10:.1f} {w_half * 0.88:.1f} {-h_half + 5:.1f}" fill="none" stroke="{bl}" stroke-width="3.2" opacity=".90"/>'
            f'<path d="M{-w_half * 0.80:.1f} {h_half - 5:.1f} Q0 {h_half + 1:.1f} {w_half * 0.80:.1f} {h_half - 5:.1f}" fill="none" stroke="{bl}" stroke-width="3.0" opacity=".86"/>'
            f'<circle cx="{-w_half * 0.44:.1f}" cy="-8" r="2.8" fill="{spec}" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="{w_half * 0.44:.1f}" cy="-8" r="2.8" fill="{spec}" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="{-w_half * 0.40:.1f}" cy="10" r="2.8" fill="{spec}" stroke="{INK}" stroke-width="1.6"/>'
            f'<circle cx="{w_half * 0.40:.1f}" cy="10" r="2.8" fill="{spec}" stroke="{INK}" stroke-width="1.6"/>'
            f'<polygon points="0,-7 6,1 0,9 -6,1" fill="{cr}" stroke="{INK}" stroke-width="2.0"/>'
        )

    # Render exact joint-tracked keyura & kankana on each arm (placed in arms or arms_back for true depth sorting)
    front_parts, back_parts = [], []
    seen_primary = set()
    for a in (arms or ()):
        S, E, W, is_far = _arm_joints_exact(F, a)
        dux, duy = E[0] - S[0], E[1] - S[1]
        bx = S[0] + dux * 0.50
        by = S[1] + duy * 0.50
        rot_u = math.degrees(math.atan2(duy, dux)) - 90.0

        dfx, dfy = W[0] - E[0], W[1] - E[1]
        wx = E[0] + dfx * 0.84
        wy = E[1] + dfy * 0.84
        rot_f = math.degrees(math.atan2(dfy, dfx)) - 90.0

        wh_k = 30.0 if is_far else 35.0
        wh_w = 21.5 if is_far else 25.5
        target = back_parts if is_far else front_parts
        sd_key = (a.sd, is_far)
        if sd_key not in seen_primary or not is_far:
            target.append(f'<g transform="translate({bx:.1f} {by:.1f}) rotate({rot_u:.1f})">{_keyura_glyph(wh_k, 18.0)}</g>')
            seen_primary.add(sd_key)
        if style != "soldier":
            vx = E[0] + dfx * 0.50
            vy = E[1] + dfy * 0.50
            wh_v = 20.5 if is_far else 24.0
            hh_v = 23.0 if is_far else 27.5
            target.append(f'<g transform="translate({vx:.1f} {vy:.1f}) rotate({rot_f:.1f})">{_vambrace_glyph(wh_v, hh_v, sd=getattr(a, "sd", -1))}</g>')
        target.append(f'<g transform="translate({wx:.1f} {wy:.1f}) rotate({rot_f:.1f})">{_kankana_glyph(wh_w, 15.5)}</g>')

    if vw == "side":
        front_parts.append(f'<path d="M476 1018 Q522 1034 570 1016" fill="none" stroke="{rim}" stroke-width="3.6" opacity=".64"/>')
    if back_parts:
        F.add("arms_back", "".join(back_parts))
    if front_parts:
        F.add("arms", "".join(front_parts))


def _asura_layered_necklaces(F, armor, wf=1.0):
    """Three-tier royal Asura necklaces (beaded gold kanthi choker, warm-ivory muktavali pearl festoon & ruby-pendant hara) draped cleanly over the kavacha across front, 3/4, and side views."""
    vw = getattr(F, "view", "front")
    bz, bd, bl, cr, crl = armor["bz"], armor["bd"], armor["bl"], armor["crest"], armor["crest_l"]
    spec = mix(bl, "#faf0d4", 0.48)
    pearl = "#faf2dc"

    def _pearl_arc(p0, p1, p2, n=9, r=4.6):
        pts = []
        for i in range(n):
            t = (i + 0.5) / n
            mt = 1.0 - t
            x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
            y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
            pts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{pearl}" stroke="{INK}" stroke-width="1.8"/>')
        return "".join(pts)

    def _gold_studs(p0, p1, p2, n=7, r=4.4):
        pts = []
        for i in range(n):
            t = (i + 0.5) / n
            mt = 1.0 - t
            x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
            y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
            c = cr if i == n // 2 else spec
            pts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r + (1.6 if i == n // 2 else 0.0):.1f}" fill="{c}" stroke="{INK}" stroke-width="2.0"/>')
        return "".join(pts)

    if vw == "side":
        # Draping cleanly from the side gorget across the projecting armored chest contour
        svg = (
            # Tier 1: Heavy beaded gold kanthi choker hugging the side gorget seam
            f'<path d="M466 934 Q534 974 606 946" fill="none" stroke="{INK}" stroke-width="9.4" stroke-linecap="round"/>'
            f'<path d="M466 934 Q534 974 606 946" fill="none" stroke="{bl}" stroke-width="5.6" stroke-linecap="round"/>'
            + _gold_studs((474, 938), (538, 976), (602, 950), n=6, r=4.0)
            # Tier 2: Warm-ivory muktavali pearl chain draping across upper kavacha
            + f'<path d="M472 946 Q550 1018 634 988" fill="none" stroke="{bz}" stroke-width="3.6" opacity=".88"/>'
            + _pearl_arc((476, 948), (552, 1020), (632, 990), n=8, r=4.4)
            # Tier 3: Deep royal gold hara chain curving below the pectoral medallion with ruby drop
            + f'<path d="M484 960 Q568 1094 646 1054" fill="none" stroke="{INK}" stroke-width="7.0" stroke-linecap="round" opacity=".82"/>'
            f'<path d="M484 960 Q568 1094 646 1054" fill="none" stroke="{bl}" stroke-width="3.8" stroke-linecap="round"/>'
            f'<polygon points="622,1064 634,1080 622,1096 610,1080" fill="{bl}" stroke="{INK}" stroke-width="3.0"/>'
            f'<circle cx="622" cy="1080" r="5.4" fill="{cr}" stroke="{INK}" stroke-width="2.0"/>'
            f'<circle cx="620" cy="1078" r="1.9" fill="{pearl}" stroke="none" opacity=".94"/>'
        )
        F.add("upper", _flip(F, svg))
        return

    if vw == "three_quarter":
        svg = (
            # Tier 1: Heavy gold kanthi choker with central ruby pendant
            f'<path d="M454 934 Q548 996 626 936" fill="none" stroke="{INK}" stroke-width="10.0" stroke-linecap="round"/>'
            f'<path d="M454 934 Q548 996 626 936" fill="none" stroke="{bl}" stroke-width="6.0" stroke-linecap="round"/>'
            + _gold_studs((464, 940), (548, 998), (620, 942), n=7, r=4.4)
            # Tier 2: Warm-ivory muktavali pearl festoon draping gracefully over upper cuirass
            + f'<path d="M438 946 Q550 1044 638 948" fill="none" stroke="{bz}" stroke-width="3.8" opacity=".88"/>'
            + _pearl_arc((444, 950), (550, 1044), (634, 952), n=11, r=4.5)
            # Tier 3: Royal war-hara chain with faceted ruby lotus pendant below chest medallion
            + f'<path d="M430 960 Q554 1134 644 962" fill="none" stroke="{INK}" stroke-width="7.4" stroke-linecap="round" opacity=".82"/>'
            f'<path d="M430 960 Q554 1134 644 962" fill="none" stroke="{bl}" stroke-width="4.0" stroke-linecap="round"/>'
            f'<polygon points="558,1068 574,1088 558,1108 542,1088" fill="{bl}" stroke="{INK}" stroke-width="3.4"/>'
            f'<circle cx="558" cy="1088" r="6.8" fill="{cr}" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="555.5" cy="1085.5" r="2.2" fill="{pearl}" stroke="none" opacity=".94"/>'
            f'<circle cx="558" cy="1113" r="4.4" fill="{pearl}" stroke="{INK}" stroke-width="1.8"/>'
        )
        F.add("upper", _flip(F, _wrap_x(svg, 532.0, wf)))
        return

    # Front view: symmetrical 3-tier royal kanthi, muktavali & ruby-pendant hara
    svg = (
        f'<path d="M454 934 Q540 996 626 934" fill="none" stroke="{INK}" stroke-width="10.0" stroke-linecap="round"/>'
        f'<path d="M454 934 Q540 996 626 934" fill="none" stroke="{bl}" stroke-width="6.0" stroke-linecap="round"/>'
        + _gold_studs((464, 940), (540, 998), (616, 940), n=7, r=4.4)
        + f'<path d="M438 946 Q540 1044 642 946" fill="none" stroke="{bz}" stroke-width="3.8" opacity=".88"/>'
        + _pearl_arc((444, 950), (540, 1044), (636, 950), n=11, r=4.5)
        + f'<path d="M428 960 Q540 1134 652 960" fill="none" stroke="{INK}" stroke-width="7.4" stroke-linecap="round" opacity=".82"/>'
        f'<path d="M428 960 Q540 1134 652 960" fill="none" stroke="{bl}" stroke-width="4.0" stroke-linecap="round"/>'
        f'<polygon points="540,1068 556,1088 540,1108 524,1088" fill="{bl}" stroke="{INK}" stroke-width="3.4"/>'
        f'<circle cx="540" cy="1088" r="6.8" fill="{cr}" stroke="{INK}" stroke-width="2.2"/>'
        f'<circle cx="537.5" cy="1085.5" r="2.2" fill="{pearl}" stroke="none" opacity=".94"/>'
        f'<circle cx="540" cy="1113" r="4.4" fill="{pearl}" stroke="{INK}" stroke-width="1.8"/>'
    )
    F.add("upper", _wrap_x(svg, 540.0, wf))


def _asura_anklets(F, armor):
    """Sculpted royal bronze-gold studded Asura war anklets (nupura/toda) anchored cleanly to ankle landmarks across front, 3/4, and side views."""
    vw = getattr(F, "view", "front")
    bz, bd, bl, cr = armor["bz"], armor["bd"], armor["bl"], armor["crest"]
    spec = mix(bl, "#faf0d4", 0.46)

    def _cuff(cx, cy, rot, rx=25.0):
        return (
            f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({rot:.1f})">'
            f'<path d="M{-rx:.1f} -11 Q0 2 {rx:.1f} -11 L{rx * 1.06:.1f} 6 Q0 20 {-rx * 1.06:.1f} 6 Z" fill="{bz}" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
            f'<path d="M{-rx * 0.90:.1f} -6 Q0 6 {rx * 0.90:.1f} -6" fill="none" stroke="{spec}" stroke-width="3.0" opacity=".90" stroke-linecap="round"/>'
            f'<path d="M{-rx * 0.92:.1f} 3 Q0 15 {rx * 0.92:.1f} 3" fill="none" stroke="{bd}" stroke-width="2.8" opacity=".78" stroke-linecap="round"/>'
            f'<circle cx="{-rx * 0.56:.1f}" cy="3.5" r="3.4" fill="{bl}" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="{rx * 0.56:.1f}" cy="3.5" r="3.4" fill="{bl}" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="0" cy="4.5" r="5.4" fill="{cr}" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="-1.6" cy="3.0" r="1.8" fill="#faf0d4" stroke="none" opacity=".92"/>'
            f'</g>'
        )

    if vw == "side":
        svg = _cuff(562.0, 1842.0, 6.0, 22.0) + _cuff(522.0, 1842.0, 6.0, 24.0)
        F.add("legs", _flip(F, svg))
        return
    if vw == "three_quarter":
        svg = _cuff(602.0, 1842.0, 5.0, 23.0) + _cuff(500.0, 1842.0, 5.0, 25.0)
        F.add("legs", _flip(F, svg))
        return
    F.add("legs", _cuff(474.0, 1842.0, -4.0, 25.0) + _cuff(606.0, 1842.0, 4.0, 25.0))


def _asura_dhoti_drape(F, dhoti_col, armor, wf=1.0, style="default"):
    """Layered pleated royal Asura dhoti drapes (cascading kachha fan-folds + double gold zari hem & jewel trim)
    across front, 3/4, and side views, with dynamic knee-break deformation & clipping from `_cloth_mesh_anchors`,
    IK-bent knees, and kneeling poses."""
    vw = getattr(F, "view", "front")
    bz, bd, bl, cr = armor["bz"], armor["bd"], armor["bl"], armor["crest"]
    col = dhoti_col or "#4c1c38"
    dk = mix(col, "#221638", 0.44)
    mid = mix(col, "#221638", 0.16)
    hl = mix(col, "#f2d8a4", 0.34)
    spec = mix(bl, "#faf0d4", 0.44)
    is_anime = bool(getattr(F, "_is_anime", False))
    pm = getattr(F, "_pm", None) or {}
    is_kneel = bool(getattr(F, "kneel", False)) or str(getattr(F, "pose", "stand")).lower() == "kneel"

    # 1. Check for live _cloth_mesh_anchors OR active IK bent-knee lunge
    anchors = getattr(F, "_cloth_mesh_anchors", None)
    ik_legs = getattr(F, "_ik_legs", None)
    ik_active = bool(hasattr(F, "_ik_active") and F._ik_active() and isinstance(ik_legs, dict) and "L" in ik_legs and "R" in ik_legs)

    def _pt(val):
        if isinstance(val, (tuple, list)) and len(val) >= 2:
            return float(val[0]), float(val[1])
        if isinstance(val, dict) and "x" in val and "y" in val:
            return float(val["x"]), float(val["y"])
        return None

    kL = kR = aL = aR = None
    custom_clip_d = None
    wy_anc = None
    if isinstance(anchors, dict) and anchors:
        custom_clip_d = anchors.get("clip_path") or anchors.get("silhouette_path") or anchors.get("body_path")
        knees_d = anchors.get("knees") if isinstance(anchors.get("knees"), dict) else {}
        ankles_d = anchors.get("ankles") if isinstance(anchors.get("ankles"), dict) else {}
        kL = _pt(anchors.get("knee_L") or anchors.get("L_knee") or knees_d.get("L"))
        kR = _pt(anchors.get("knee_R") or anchors.get("R_knee") or knees_d.get("R"))
        aL = _pt(anchors.get("ankle_L") or anchors.get("L_ankle") or ankles_d.get("L"))
        aR = _pt(anchors.get("ankle_R") or anchors.get("R_ankle") or ankles_d.get("R"))
        if "waist_y" in anchors and anchors["waist_y"] is not None:
            wy_anc = float(anchors["waist_y"])
    if (kL is None or kR is None) and ik_active:
        _, kL_t, aL_t = ik_legs["L"]
        _, kR_t, aR_t = ik_legs["R"]
        kL = kL or (float(kL_t[0]), float(kL_t[1]))
        kR = kR or (float(kR_t[0]), float(kR_t[1]))
        aL = aL or (float(aL_t[0]), float(aL_t[1]))
        aR = aR or (float(aR_t[0]), float(aR_t[1]))

    # Determine whether knees are significantly bent/split (lunge / dynamic stance / cloth_mesh_anchors)
    has_knee_break = False
    if custom_clip_d or (isinstance(anchors, dict) and anchors and (kL is not None or kR is not None)):
        has_knee_break = True
    elif kL is not None and kR is not None and not is_kneel:
        if abs(kL[0] - kR[0]) > 145.0 or abs(kL[1] - kR[1]) > 22.0 or min(kL[1], kR[1]) < (float(pm.get("knee_y", 1560.0)) - 25.0):
            has_knee_break = True

    if has_knee_break and not is_kneel:
        wx = 540.0 + float(getattr(F, "hip_dx", 0.0))
        wy = wy_anc if wy_anc is not None else ((float(pm.get("waist_y", 1136.0)) + 24.0 if is_anime else 1244.0) + float(getattr(F, "hip_dy", 0.0)))
        wb = float(getattr(F, "bw", 128.0))
        if kL is None:
            kL = (wx - 90.0, wy + 290.0)
        if kR is None:
            kR = (wx + 90.0, wy + 290.0)
        if aL is None:
            aL = (kL[0] - 18.0, kL[1] + 250.0)
        if aR is None:
            aR = (kR[0] + 18.0, kR[1] + 250.0)
        # Ensure L is visually left and R is visually right for clean contour
        if kL[0] > kR[0]:
            kL, kR = kR, kL
            aL, aR = aR, aL
        xl0 = wx - wb - 14.0
        xr0 = wx + wb + 14.0
        knL_x = min(xl0 - 20.0, kL[0] - 42.0)
        knR_x = max(xr0 + 20.0, kR[0] + 42.0)
        xl1 = min(knL_x + 12.0, aL[0] - 38.0)
        xr1 = max(knR_x - 12.0, aR[0] + 38.0)
        eL = min(aL[1] - 58.0, max(kL[1] + 74.0, wy + 235.0))
        eR = min(aR[1] - 58.0, max(kR[1] + 74.0, wy + 235.0))
        hemC = min(max(eL, eR) + 22.0, min(aL[1], aR[1]) - 18.0)
        cx_hem = 0.5 * (xl1 + xr1)

        body_d = custom_clip_d or (
            f"M{xl0:.1f} {wy:.1f} L{xr0:.1f} {wy:.1f} "
            f"C{xr0 + 18:.1f} {0.5 * (wy + kR[1]):.1f} {knR_x + 14:.1f} {kR[1] - 12:.1f} {xr1:.1f} {eR:.1f} "
            f"Q{0.5 * (cx_hem + xr1):.1f} {eR + 24:.1f} {cx_hem:.1f} {hemC:.1f} "
            f"Q{0.5 * (cx_hem + xl1):.1f} {eL + 24:.1f} {xl1:.1f} {eL:.1f} "
            f"C{knL_x - 14:.1f} {kL[1] - 12:.1f} {xl0 - 18:.1f} {0.5 * (wy + kL[1]):.1f} {xl0:.1f} {wy:.1f} Z"
        )
        clip_id = f"{F.uid}_asuraKneeDhotiC"
        hem_mid = (
            f"M{xl1 + 2:.1f} {eL - 22:.1f} Q{0.5 * (cx_hem + xl1):.1f} {eL + 4:.1f} {cx_hem:.1f} {hemC - 22:.1f} "
            f"Q{0.5 * (cx_hem + xr1):.1f} {eR + 4:.1f} {xr1 - 2:.1f} {eR - 22:.1f}"
        )
        hem_bot = (
            f"M{xl1:.1f} {eL:.1f} Q{0.5 * (cx_hem + xl1):.1f} {eL + 24:.1f} {cx_hem:.1f} {hemC:.1f} "
            f"Q{0.5 * (cx_hem + xr1):.1f} {eR + 24:.1f} {xr1:.1f} {eR:.1f}"
        )
        # Deformed kachha center panel + knee-tension folds clipped cleanly inside the bent-knee silhouette
        kachha = (
            f'<path d="M{wx - 36:.1f} {wy + 28:.1f} Q{0.5 * (wx + cx_hem) - 34:.1f} {0.5 * (wy + hemC):.1f} {cx_hem - 48:.1f} {hemC - 10:.1f} '
            f'Q{cx_hem:.1f} {hemC + 10:.1f} {cx_hem + 48:.1f} {hemC - 10:.1f} '
            f'Q{0.5 * (wx + cx_hem) + 34:.1f} {0.5 * (wy + hemC):.1f} {wx + 36:.1f} {wy + 28:.1f} Z" '
            f'fill="{mid}" stroke="{INK}" stroke-width="4.4" opacity=".92"/>'
        )
        knee_folds = (
            f'<path d="M{wx - wb * 0.44:.1f} {wy + 34:.1f} Q{0.5 * (wx + kL[0]):.1f} {0.5 * (wy + kL[1]):.1f} {kL[0] - 18:.1f} {kL[1] + 18:.1f} '
            f'M{wx - wb * 0.16:.1f} {wy + 40:.1f} Q{0.5 * (wx + kL[0]) + 16:.1f} {0.5 * (wy + kL[1]) + 14:.1f} {kL[0] + 12:.1f} {kL[1] + 44:.1f} '
            f'M{wx + wb * 0.44:.1f} {wy + 34:.1f} Q{0.5 * (wx + kR[0]):.1f} {0.5 * (wy + kR[1]):.1f} {kR[0] + 18:.1f} {kR[1] + 18:.1f} '
            f'M{wx + wb * 0.16:.1f} {wy + 40:.1f} Q{0.5 * (wx + kR[0]) - 16:.1f} {0.5 * (wy + kR[1]) + 14:.1f} {kR[0] - 12:.1f} {kR[1] + 44:.1f}" '
            f'fill="none" stroke="{dk}" stroke-width="4.6" opacity=".74" stroke-linecap="round"/>'
            f'<path d="M{wx:.1f} {wy + 42:.1f} Q{0.5 * (wx + cx_hem):.1f} {0.5 * (wy + hemC):.1f} {cx_hem:.1f} {hemC - 16:.1f} '
            f'M{wx - wb * 0.30:.1f} {wy + 48:.1f} Q{0.5 * (wx + kL[0]):.1f} {0.5 * (wy + kL[1]):.1f} {kL[0] - 4:.1f} {kL[1] + 24:.1f} '
            f'M{wx + wb * 0.30:.1f} {wy + 48:.1f} Q{0.5 * (wx + kR[0]):.1f} {0.5 * (wy + kR[1]):.1f} {kR[0] + 4:.1f} {kR[1] + 24:.1f}" '
            f'fill="none" stroke="{hl}" stroke-width="3.2" opacity=".58" stroke-linecap="round"/>'
        )
        brocade = ""
        if style == "ravana":
            bpts = [
                (0.5 * (wx + kL[0]), 0.5 * (wy + kL[1]) + 30.0),
                (cx_hem, 0.5 * (wy + hemC) + 20.0),
                (0.5 * (wx + kR[0]), 0.5 * (wy + kR[1]) + 30.0),
                (kL[0] + 8.0, kL[1] + 26.0),
                (cx_hem, hemC - 82.0),
                (kR[0] - 8.0, kR[1] + 26.0),
            ]
            brocade = "".join(
                f'<polygon points="{bx:.1f},{by - 12:.1f} {bx + 11:.1f},{by:.1f} {bx:.1f},{by + 12:.1f} {bx - 11:.1f},{by:.1f}" '
                f'fill="none" stroke="#d49a38" stroke-width="2.6" opacity=".88"/>'
                f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="3.4" fill="#f0d284" stroke="{INK}" stroke-width="1.4"/>'
                for bx, by in bpts
            )
        zari = (
            f'<path d="{hem_bot}" fill="none" stroke="{INK}" stroke-width="18" stroke-linecap="round"/>'
            f'<path d="{hem_bot}" fill="none" stroke="{bz}" stroke-width="12" stroke-linecap="round"/>'
            f'<path d="{hem_bot}" fill="none" stroke="{spec}" stroke-width="3.8" opacity=".92" stroke-linecap="round"/>'
            f'<path d="{hem_mid}" fill="none" stroke="{bl}" stroke-width="4.2" opacity=".86" stroke-linecap="round"/>'
        )
        drape_kb = (
            f'<clipPath id="{clip_id}"><path d="{body_d}"/></clipPath>'
            f'<g clip-path="url(#{clip_id})">{kachha}{knee_folds}{brocade}</g>{zari}'
        )
        F.add("lower2", drape_kb)
        return

    # 2. Grounded kneeling pose: contour crimson dhoti & zari hem cleanly around bent kneeling thighs/knees (y=1252..1498)
    if is_kneel:
        if vw == "side":
            blk = "M470 1248 L580 1248 Q624 1332 652 1424 Q630 1468 570 1476 L474 1468 Q450 1398 470 1248 Z"
            cid = f"{F.uid}_asuraKneelC"
            inner = (
                f'<path d="M512 1262 Q546 1352 578 1468 Q540 1476 502 1468 Q494 1362 496 1262 Z" fill="{mid}" stroke="{INK}" stroke-width="4.2" opacity=".92"/>'
                f'<path d="M492 1270 Q512 1364 534 1462 M544 1268 Q576 1358 612 1446 M574 1278 Q606 1356 638 1424" fill="none" stroke="{dk}" stroke-width="4.4" opacity=".74" stroke-linecap="round"/>'
                f'<path d="M524 1280 Q548 1364 574 1454" fill="none" stroke="{hl}" stroke-width="3.2" opacity=".58" stroke-linecap="round"/>'
                + (
                    "".join(
                        f'<polygon points="{bx},{by - 10} {bx + 10},{by} {bx},{by + 10} {bx - 10},{by}" fill="none" stroke="#d49a38" stroke-width="2.4" opacity=".88"/>'
                        f'<circle cx="{bx}" cy="{by}" r="3.0" fill="#f0d284" stroke="{INK}" stroke-width="1.3"/>'
                        for bx, by in ((518, 1362), (576, 1368), (546, 1424))
                    )
                    if style == "ravana" else ""
                )
            )
            zari = (
                f'<path d="M474 1462 Q566 1476 648 1424" fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
                f'<path d="M474 1462 Q566 1476 648 1424" fill="none" stroke="{bz}" stroke-width="10.5" stroke-linecap="round"/>'
                f'<path d="M476 1462 Q566 1476 646 1424" fill="none" stroke="{spec}" stroke-width="3.6" opacity=".92" stroke-linecap="round"/>'
                f'<path d="M476 1446 Q564 1460 642 1410" fill="none" stroke="{bl}" stroke-width="3.8" opacity=".84" stroke-linecap="round"/>'
            )
            F.add("lower2", _flip(F, f'<clipPath id="{cid}"><path d="{blk}"/></clipPath><g clip-path="url(#{cid})">{inner}</g>{zari}'))
            return
        if vw == "three_quarter":
            blk = "M438 1252 L636 1252 Q694 1326 694 1414 Q686 1468 634 1480 Q536 1492 436 1472 Q394 1454 404 1392 Q414 1320 438 1252 Z"
            cid = f"{F.uid}_asuraKneelC"
            inner = (
                f'<path d="M512 1264 Q536 1368 524 1482 Q566 1492 604 1478 Q592 1368 584 1264 Z" fill="{mid}" stroke="{INK}" stroke-width="4.4" opacity=".92"/>'
                f'<path d="M454 1272 Q436 1368 446 1466 M504 1276 Q506 1374 504 1476 M574 1274 Q590 1372 598 1474 M628 1272 Q658 1362 668 1452" fill="none" stroke="{dk}" stroke-width="4.6" opacity=".74" stroke-linecap="round"/>'
                f'<path d="M478 1286 Q472 1372 478 1464 M546 1286 Q558 1376 562 1470" fill="none" stroke="{hl}" stroke-width="3.2" opacity=".58" stroke-linecap="round"/>'
                + (
                    "".join(
                        f'<polygon points="{bx},{by - 11} {bx + 10},{by} {bx},{by + 11} {bx - 10},{by}" fill="none" stroke="#d49a38" stroke-width="2.5" opacity=".88"/>'
                        f'<circle cx="{bx}" cy="{by}" r="3.2" fill="#f0d284" stroke="{INK}" stroke-width="1.3"/>'
                        for bx, by in ((462, 1374), (558, 1380), (642, 1374), (562, 1438))
                    )
                    if style == "ravana" else ""
                )
            )
            zari = (
                f'<path d="M412 1462 Q546 1496 680 1462" fill="none" stroke="{INK}" stroke-width="16" stroke-linecap="round"/>'
                f'<path d="M412 1462 Q546 1496 680 1462" fill="none" stroke="{bz}" stroke-width="11" stroke-linecap="round"/>'
                f'<path d="M416 1462 Q546 1496 676 1462" fill="none" stroke="{spec}" stroke-width="3.6" opacity=".92" stroke-linecap="round"/>'
                f'<path d="M418 1446 Q546 1480 674 1446" fill="none" stroke="{bl}" stroke-width="4.0" opacity=".86" stroke-linecap="round"/>'
            )
            F.add("lower2", _flip(F, f'<clipPath id="{cid}"><path d="{blk}"/></clipPath><g clip-path="url(#{cid})">{inner}</g>{zari}'))
            return
        # Front kneel
        blk = "M414 1256 L666 1256 Q734 1322 736 1404 Q738 1468 696 1484 Q540 1502 384 1484 Q342 1468 344 1404 Q346 1322 414 1256 Z"
        cid = f"{F.uid}_asuraKneelC"
        inner = (
            f'<path d="M498 1266 Q506 1376 492 1492 Q540 1502 588 1492 Q574 1376 582 1266 Z" fill="{mid}" stroke="{INK}" stroke-width="4.4" opacity=".92"/>'
            f'<path d="M446 1276 Q418 1372 412 1476 M484 1280 Q478 1378 476 1486 M596 1280 Q602 1378 604 1486 M634 1276 Q662 1372 668 1476" fill="none" stroke="{dk}" stroke-width="4.6" opacity=".74" stroke-linecap="round"/>'
            f'<path d="M388 1434 Q432 1384 490 1418 M692 1434 Q648 1384 590 1418" fill="none" stroke="{dk}" stroke-width="5.6" opacity=".70" stroke-linecap="round"/>'
            f'<path d="M540 1288 V1486 M464 1292 Q448 1380 446 1474 M616 1292 Q632 1380 634 1474" fill="none" stroke="{hl}" stroke-width="3.2" opacity=".58" stroke-linecap="round"/>'
            + (
                "".join(
                    f'<polygon points="{bx},{by - 11} {bx + 10},{by} {bx},{by + 11} {bx - 10},{by}" fill="none" stroke="#d49a38" stroke-width="2.5" opacity=".88"/>'
                    f'<circle cx="{bx}" cy="{by}" r="3.2" fill="#f0d284" stroke="{INK}" stroke-width="1.3"/>'
                    for bx, by in ((432, 1378), (540, 1384), (648, 1378), (540, 1446))
                )
                if style == "ravana" else ""
            )
        )
        zari = (
            f'<path d="M350 1472 Q540 1510 730 1472" fill="none" stroke="{INK}" stroke-width="17" stroke-linecap="round"/>'
            f'<path d="M350 1472 Q540 1510 730 1472" fill="none" stroke="{bz}" stroke-width="11.5" stroke-linecap="round"/>'
            f'<path d="M354 1472 Q540 1510 726 1472" fill="none" stroke="{spec}" stroke-width="3.8" opacity=".92" stroke-linecap="round"/>'
            f'<path d="M358 1456 Q540 1492 722 1456" fill="none" stroke="{bl}" stroke-width="4.0" opacity=".86" stroke-linecap="round"/>'
        )
        F.add("lower2", f'<clipPath id="{cid}"><path d="{blk}"/></clipPath><g clip-path="url(#{cid})">{inner}</g>{zari}')
        return

    if vw == "side":
        # Exact side dhoti bounds: x=396..662, hem curve M396 1721 Q466 1749 537 1742 Q599 1748 662 1720
        drape = (
            # Layered cascading outer & inner kachha fan-folds draping cleanly below tassets
            f'<path d="M482 1344 Q556 1466 574 1732 Q518 1746 462 1728 Q476 1480 450 1344 Z" fill="{mid}" stroke="{INK}" stroke-width="4.4" opacity=".92"/>'
            f'<path d="M518 1346 Q594 1468 614 1730 Q568 1746 516 1736 Q526 1484 494 1346 Z" fill="{mix(col, "#5c2234", 0.22)}" stroke="{INK}" stroke-width="4.6" opacity=".94"/>'
            # Sculpted deep vertical & diagonal pleat creases + warm highlight ridges
            f'<path d="M424 1354 Q412 1528 412 1710 M456 1352 Q448 1532 444 1722 M494 1354 Q498 1536 492 1730 M534 1358 Q548 1540 546 1732 M574 1360 Q596 1536 606 1722 M612 1358 Q638 1524 644 1710" '
            f'fill="none" stroke="{dk}" stroke-width="4.6" opacity=".74" stroke-linecap="round"/>'
            f'<path d="M442 1372 Q436 1530 432 1712 M512 1370 Q522 1538 518 1722 M554 1374 Q572 1536 578 1720 M596 1374 Q620 1528 628 1710" '
            f'fill="none" stroke="{hl}" stroke-width="3.2" opacity=".58" stroke-linecap="round"/>'
            # Gold vertical kachha piping along central front pleat edge
            f'<path d="M518 1356 Q530 1536 520 1726" fill="none" stroke="{bl}" stroke-width="3.4" opacity=".76" stroke-linecap="round"/>'
            # Rich woven double-band royal gold zari hem border with jewel diamonds
            f'<path d="M398 1696 Q468 1724 537 1717 Q598 1723 659 1695 L661 1721 Q599 1749 537 1743 Q466 1750 397 1722 Z" fill="{bz}" stroke="{INK}" stroke-width="4.4"/>'
            f'<path d="M401 1705 Q468 1732 537 1725 Q598 1731 657 1704" fill="none" stroke="{spec}" stroke-width="3.8" opacity=".92"/>'
            f'<path d="M401 1688 Q468 1714 537 1708 Q598 1714 657 1687" fill="none" stroke="{bl}" stroke-width="4.2" opacity=".86"/>'
            + "".join(f'<polygon points="{424 + i * 44},1712 {432 + i * 44},1721 {424 + i * 44},1730 {416 + i * 44},1721" fill="{cr}" stroke="{INK}" stroke-width="2.2"/>' for i in range(5))
            # Woven temple-spire (gopuram) zari triangles above hem + flowing uttariya hip-ribbon with gold tassel
            + "".join(f'<path d="M{408 + i * 36} 1692 L{418 + i * 36} 1672 L{428 + i * 36} 1692 Z" fill="{bl}" stroke="{INK}" stroke-width="2.0" opacity=".92"/>' for i in range(7))
            + f'<path d="M446 1294 Q418 1408 388 1538 Q404 1564 426 1546 Q448 1422 470 1300 Z" fill="{cr}" stroke="{INK}" stroke-width="4.4" opacity=".94"/>'
            + f'<path d="M450 1304 Q426 1412 398 1536" fill="none" stroke="{bl}" stroke-width="4.2" opacity=".90" stroke-linecap="round"/>'
            + f'<path d="M392 1534 Q408 1554 424 1542" fill="none" stroke="{spec}" stroke-width="4.6" stroke-linecap="round"/>'
        )
        extra = ""
        if style == "ravana":
            extra = (
                f'<path d="M518 1356 Q530 1536 520 1726 M594 1364 Q616 1536 624 1712" fill="none" stroke="#d49a38" stroke-width="4.4" opacity=".88"/>'
                + "".join(
                    f'<polygon points="{cx},{cy - 12} {cx + 11},{cy} {cx},{cy + 12} {cx - 11},{cy}" fill="none" stroke="#d49a38" stroke-width="2.6" opacity=".88"/>'
                    f'<circle cx="{cx}" cy="{cy}" r="3.4" fill="#f0d284" stroke="{INK}" stroke-width="1.4"/>'
                    for cx, cy in ((472, 1458), (558, 1456), (468, 1546), (564, 1548), (466, 1632), (572, 1634))
                )
            )
        elif style == "mahisha":
            extra = (
                f'<path d="M416 1352 L404 1708 L442 1720 L452 1354 Z M488 1354 L484 1728 L534 1732 L526 1356 Z M566 1358 L592 1722 L636 1710 L604 1358 Z" '
                f'fill="#9b2a1c" stroke="{INK}" stroke-width="3.6" opacity=".76"/>'
                f'<path d="M404 1666 Q530 1698 654 1664" fill="none" stroke="#3a261c" stroke-width="9.0"/>'
                f'<path d="M406 1666 Q530 1698 652 1664" fill="none" stroke="#d49a38" stroke-width="3.6" stroke-dasharray="12 10"/>'
            )
        elif style in ("shumbha", "nishumbha", "kumbhakarna", "bhasmasura", "tarakasura", "hiranyakashipu"):
            trim_c = "#d49a38" if style in ("shumbha", "hiranyakashipu", "tarakasura") else bl
            extra = (
                f'<path d="M404 1668 Q530 1700 654 1666" fill="none" stroke="{trim_c}" stroke-width="4.2" opacity=".84"/>'
                + "".join(f'<circle cx="{432 + i * 52}" cy="{1682 + (6 if i in (1, 2) else 0)}" r="4.0" fill="{trim_c}" stroke="{INK}" stroke-width="1.8"/>' for i in range(5))
            )
        F.add("lower2", _flip(F, drape + extra))
        return

    if vw == "three_quarter":
        drape = (
            f'<path d="M454 1352 Q472 1544 452 1746 Q504 1762 554 1752 Q546 1548 542 1352 Z" fill="{mid}" stroke="{INK}" stroke-width="4.4" opacity=".90"/>'
            f'<path d="M506 1352 Q552 1544 526 1752 Q568 1766 614 1748 Q598 1546 594 1352 Z" fill="{mix(col, "#5c2234", 0.22)}" stroke="{INK}" stroke-width="4.8" opacity=".94"/>'
            f'<path d="M412 1358 Q400 1542 402 1724 M454 1356 Q446 1546 450 1744 M496 1362 Q500 1548 494 1748 M540 1368 Q550 1554 546 1746 M580 1368 Q588 1552 588 1744 M636 1358 Q656 1538 666 1724" '
            f'fill="none" stroke="{dk}" stroke-width="4.8" opacity=".74" stroke-linecap="round"/>'
            f'<path d="M432 1378 Q424 1544 426 1732 M476 1378 Q476 1548 474 1740 M558 1380 Q566 1554 566 1736 M614 1378 Q626 1542 636 1728" '
            f'fill="none" stroke="{hl}" stroke-width="3.4" opacity=".58" stroke-linecap="round"/>'
            f'<path d="M530 1362 Q542 1546 530 1744 M592 1362 Q596 1544 606 1740" fill="none" stroke="{bl}" stroke-width="3.2" opacity=".74" stroke-linecap="round"/>'
            f'<path d="M384 1704 Q461 1746 540 1732 Q619 1746 696 1704 L698 1731 Q619 1773 540 1759 Q461 1773 382 1731 Z" fill="{bz}" stroke="{INK}" stroke-width="4.6"/>'
            f'<path d="M387 1713 Q461 1754 540 1740 Q619 1754 693 1713" fill="none" stroke="{spec}" stroke-width="4.0" opacity=".92"/>'
            f'<path d="M387 1695 Q461 1737 540 1723 Q619 1737 693 1695" fill="none" stroke="{bl}" stroke-width="4.4" opacity=".86"/>'
            + "".join(f'<polygon points="{418 + i * 48},1726 {426 + i * 48},1735 {418 + i * 48},1744 {410 + i * 48},1735" fill="{cr}" stroke="{INK}" stroke-width="2.2"/>' for i in range(6))
            + "".join(f'<path d="M{396 + i * 40} 1702 L{407 + i * 40} 1680 L{418 + i * 40} 1702 Z" fill="{bl}" stroke="{INK}" stroke-width="2.0" opacity=".92"/>' for i in range(7))
            + f'<path d="M402 1296 Q364 1414 344 1554 Q366 1580 390 1558 Q404 1426 426 1302 Z" fill="{cr}" stroke="{INK}" stroke-width="4.6" opacity=".94"/>'
            + f'<path d="M406 1306 Q372 1418 354 1548" fill="none" stroke="{bl}" stroke-width="4.4" opacity=".90" stroke-linecap="round"/>'
            + f'<path d="M348 1548 Q368 1570 388 1552" fill="none" stroke="{spec}" stroke-width="4.8" stroke-linecap="round"/>'
        )
        extra = ""
        if style == "ravana":
            extra = (
                f'<path d="M530 1362 Q542 1546 530 1744 M592 1362 Q596 1544 606 1740" fill="none" stroke="#d49a38" stroke-width="4.6" opacity=".90"/>'
                + "".join(
                    f'<polygon points="{cx},{cy - 13} {cx + 12},{cy} {cx},{cy + 13} {cx - 12},{cy}" fill="none" stroke="#d49a38" stroke-width="2.8" opacity=".88"/>'
                    f'<circle cx="{cx}" cy="{cy}" r="3.6" fill="#f0d284" stroke="{INK}" stroke-width="1.5"/>'
                    for cx, cy in ((442, 1468), (562, 1472), (636, 1468), (440, 1562), (566, 1566), (644, 1560), (442, 1650), (570, 1654), (650, 1646))
                )
            )
        elif style == "mahisha":
            extra = (
                f'<path d="M402 1356 L390 1720 L440 1738 L448 1356 Z M504 1356 L512 1748 L574 1746 L566 1356 Z M606 1356 L640 1736 L686 1718 L652 1356 Z" '
                f'fill="#9b2a1c" stroke="{INK}" stroke-width="3.8" opacity=".76"/>'
                f'<path d="M388 1674 Q540 1724 692 1674" fill="none" stroke="#3a261c" stroke-width="9.5"/>'
                f'<path d="M392 1674 Q540 1724 688 1674" fill="none" stroke="#d49a38" stroke-width="3.8" stroke-dasharray="14 10"/>'
            )
        elif style in ("shumbha", "nishumbha", "kumbhakarna", "bhasmasura", "tarakasura", "hiranyakashipu"):
            trim_c = "#d49a38" if style in ("shumbha", "hiranyakashipu", "tarakasura") else bl
            extra = (
                f'<path d="M390 1676 Q540 1724 690 1676" fill="none" stroke="{trim_c}" stroke-width="4.4" opacity=".84"/>'
                + "".join(f'<circle cx="{420 + i * 48}" cy="{1694 + (8 if i in (2, 3) else 0)}" r="4.2" fill="{trim_c}" stroke="{INK}" stroke-width="1.8"/>' for i in range(6))
            )
        F.add("lower2", _flip(F, drape + extra))
        return

    # Front view: symmetrical royal pleated kachha & woven gold zari hem
    drape = (
        f'<path d="M494 1356 Q504 1548 486 1748 Q540 1766 594 1748 Q576 1548 586 1356 Z" fill="{mid}" stroke="{INK}" stroke-width="4.6" opacity=".92"/>'
        f'<path d="M424 1362 Q410 1546 412 1726 M464 1362 Q458 1550 462 1744 M522 1372 V1746 M558 1372 V1746 M616 1362 Q622 1550 618 1744 M656 1362 Q670 1546 668 1726" '
        f'fill="none" stroke="{dk}" stroke-width="4.6" opacity=".72" stroke-linecap="round"/>'
        f'<path d="M540 1378 V1738 M444 1380 Q436 1546 438 1732 M636 1380 Q644 1546 642 1732" fill="none" stroke="{hl}" stroke-width="3.2" opacity=".56" stroke-linecap="round"/>'
        f'<path d="M388 1708 Q464 1748 540 1736 Q616 1748 692 1708 L694 1734 Q616 1772 540 1760 Q464 1772 386 1734 Z" fill="{bz}" stroke="{INK}" stroke-width="4.6"/>'
        f'<path d="M390 1717 Q464 1756 540 1744 Q616 1756 690 1717" fill="none" stroke="{spec}" stroke-width="3.8" opacity=".90"/>'
        f'<path d="M390 1698 Q464 1738 540 1726 Q616 1738 690 1698" fill="none" stroke="{bl}" stroke-width="4.2" opacity=".84"/>'
        + "".join(f'<polygon points="{420 + i * 48},1730 {427 + i * 48},1738 {420 + i * 48},1746 {413 + i * 48},1738" fill="{cr}" stroke="{INK}" stroke-width="2.0"/>' for i in range(6))
    )
    extra = ""
    if style == "ravana":
        extra = (
            f'<path d="M494 1360 Q502 1548 486 1744 M586 1360 Q578 1548 594 1744" fill="none" stroke="#d49a38" stroke-width="4.6" opacity=".90"/>'
            + "".join(
                f'<polygon points="{cx},{cy - 13} {cx + 12},{cy} {cx},{cy + 13} {cx - 12},{cy}" fill="none" stroke="#d49a38" stroke-width="2.8" opacity=".88"/>'
                f'<circle cx="{cx}" cy="{cy}" r="3.6" fill="#f0d284" stroke="{INK}" stroke-width="1.5"/>'
                for cx, cy in ((442, 1472), (540, 1474), (638, 1472), (440, 1564), (540, 1568), (640, 1564), (440, 1652), (540, 1656), (640, 1652))
            )
        )
    elif style == "mahisha":
        extra = (
            f'<path d="M408 1358 L394 1722 L446 1740 L454 1358 Z M502 1358 L492 1748 L588 1748 L578 1358 Z M626 1358 L634 1740 L686 1722 L672 1358 Z" '
            f'fill="#9b2a1c" stroke="{INK}" stroke-width="3.8" opacity=".76"/>'
            f'<path d="M392 1676 Q540 1724 688 1676" fill="none" stroke="#3a261c" stroke-width="9.5"/>'
            f'<path d="M396 1676 Q540 1724 684 1676" fill="none" stroke="#d49a38" stroke-width="3.8" stroke-dasharray="14 10"/>'
        )
    elif style in ("shumbha", "nishumbha", "kumbhakarna", "bhasmasura", "tarakasura", "hiranyakashipu"):
        trim_c = "#d49a38" if style in ("shumbha", "hiranyakashipu", "tarakasura") else bl
        extra = (
            f'<path d="M394 1678 Q540 1726 686 1678" fill="none" stroke="{trim_c}" stroke-width="4.4" opacity=".84"/>'
            + "".join(f'<circle cx="{422 + i * 47}" cy="{1696 + (8 if i in (2, 3) else 0)}" r="4.2" fill="{trim_c}" stroke="{INK}" stroke-width="1.8"/>' for i in range(6))
        )
    F.add("lower2", drape + extra)


def _waist_sash(F, sash_col, armor, wf=1.0, style="default"):
    """Ornate studded royal Asura kamarbandh war belt & draped brocade sash with riveted plates, jeweled clasp & twin tassels across all 3 views."""
    vw = getattr(F, "view", "front")
    bz, bd, bl, cr, crl = armor["bz"], armor["bd"], armor["bl"], armor["crest"], armor["crest_l"]
    col = sash_col or cr
    dk = mix(col, "#2a1d3a", 0.42)
    hl = mix(col, "#f2d8a4", 0.38)
    spec = mix(bl, "#faf0d4", 0.46)

    if vw == "side":
        sash = (
            # Studded bronze-gold upper war-belt plates seated above the brocade kamarbandh
            f'<path d="M430 1222 Q526 1252 624 1220 L624 1244 Q526 1274 430 1244 Z" fill="{bz}" stroke="{INK}" stroke-width="5.2"/>'
            f'<path d="M436 1228 Q526 1256 618 1226" fill="none" stroke="{spec}" stroke-width="3.2" opacity=".88"/>'
            + _rivets([(454, 1236), (488, 1246), (526, 1252), (564, 1248), (600, 1238)], spec, 4.0)
            # Layered crimson/plum brocade kamarbandh sash with diagonal pleats & double zari trim
            + f'<path d="M428 1238 Q526 1272 624 1238 L622 1290 Q526 1322 430 1290 Z" fill="{col}" stroke-width="6.2"/>'
            f'<path d="M434 1246 Q526 1278 618 1246 M436 1282 Q526 1312 616 1282" fill="none" stroke="{bl}" stroke-width="4.8" opacity=".96"/>'
            f'<path d="M442 1258 Q526 1288 610 1258 M444 1270 Q526 1300 608 1270" fill="none" stroke="{dk}" stroke-width="3.6" opacity=".70"/>'
            f'<path d="M454 1252 Q526 1280 598 1252" fill="none" stroke="{hl}" stroke-width="2.8" opacity=".60"/>'
            # Draped royal brocade sash tail falling along the hip with double gold zari fringe
            f'<path d="M558 1284 Q602 1362 586 1476 Q556 1502 526 1466 Q544 1368 518 1292 Z" fill="{col}" stroke-width="5.8"/>'
            f'<path d="M532 1458 Q556 1484 582 1464" fill="none" stroke="{bl}" stroke-width="7.8"/>'
            f'<path d="M534 1446 Q556 1470 580 1452" fill="none" stroke="{spec}" stroke-width="3.6" opacity=".92"/>'
            f'<path d="M546 1308 Q570 1384 560 1452 M534 1316 Q552 1386 544 1446" fill="none" stroke="{hl}" stroke-width="3.2" opacity=".66"/>'
            # Sculpted bronze-gold side buckle clasp with twin hanging gold-beaded tassels
            f'<path d="M590 1286 Q582 1332 588 1364 M610 1286 Q618 1330 614 1360" fill="none" stroke="{bl}" stroke-width="4.8" stroke-linecap="round"/>'
            f'<circle cx="588" cy="1366" r="6.2" fill="{spec}" stroke="{INK}" stroke-width="2.4"/>'
            f'<circle cx="614" cy="1362" r="6.2" fill="{spec}" stroke="{INK}" stroke-width="2.4"/>'
            f'<polygon points="602,1224 630,1260 602,1296 574,1260" fill="{bz}" stroke-width="5.4"/>'
            f'<polygon points="602,1236 618,1260 602,1284 586,1260" fill="{cr}" stroke-width="3.4"/>'
            f'<circle cx="599" cy="1255" r="3.8" fill="{spec}" stroke="none" opacity=".94"/>'
        )
        extra_s = ""
        if style == "ravana":
            extra_s = (
                f'<path d="M440 1288 Q494 1336 544 1296 Q584 1330 618 1286" fill="none" stroke="#d49a38" stroke-width="5.2" stroke-dasharray="9 6" stroke-linecap="round"/>'
                + _as_gem(470, 1266, 6.2, "#2f8f6a", "#d49a38")
                + _as_gem(534, 1274, 7.2, "#9b2a1c", "#f0d284")
            )
        elif style == "mahisha":
            extra_s = (
                f'<path d="M584 1236 Q568 1218 582 1208 Q592 1222 602 1228 M620 1236 Q636 1218 622 1208 Q612 1222 602 1228" fill="#d49a38" stroke="{INK}" stroke-width="3.2"/>'
            )
        F.add("lower2", _flip(F, sash + extra_s))
        return

    if vw == "three_quarter":
        sash = (
            # Studded bronze-gold upper war-belt plates seated cleanly above brocade sash
            f'<path d="M390 1222 Q544 1262 666 1222 L666 1246 Q544 1284 390 1246 Z" fill="{bz}" stroke="{INK}" stroke-width="5.4"/>'
            f'<path d="M398 1228 Q544 1266 658 1228" fill="none" stroke="{spec}" stroke-width="3.4" opacity=".88"/>'
            + _rivets([(418, 1238), (464, 1252), (512, 1260), (606, 1258), (646, 1242)], spec, 4.2)
            # Layered brocade kamarbandh sash with diagonal pleats & double gold zari trim
            + f'<path d="M388 1238 Q544 1282 668 1238 L666 1292 Q544 1330 390 1292 Z" fill="{col}" stroke-width="6.4"/>'
            f'<path d="M394 1246 Q544 1288 662 1246 M396 1284 Q544 1322 660 1284" fill="none" stroke="{bl}" stroke-width="5.0" opacity=".96"/>'
            f'<path d="M408 1260 Q544 1298 650 1260 M412 1272 Q544 1308 646 1272" fill="none" stroke="{dk}" stroke-width="3.8" opacity=".70"/>'
            f'<path d="M424 1252 Q544 1286 636 1252" fill="none" stroke="{hl}" stroke-width="3.0" opacity=".60"/>'
            # Flowing central-offset royal sash tail with double zari border
            f'<path d="M524 1292 Q556 1380 538 1492 Q568 1518 602 1486 Q586 1382 596 1290 Z" fill="{col}" stroke-width="6.0"/>'
            f'<path d="M542 1482 Q568 1506 598 1478" fill="none" stroke="{bl}" stroke-width="7.8"/>'
            f'<path d="M544 1470 Q568 1492 596 1466" fill="none" stroke="{spec}" stroke-width="3.6" opacity=".92"/>'
            f'<path d="M550 1314 Q566 1396 560 1468 M574 1314 Q584 1394 582 1462" fill="none" stroke="{hl}" stroke-width="3.4" opacity=".66"/>'
            # Twin hanging gold tassels + central jeweled bronze-gold royal clasp
            f'<path d="M540 1294 Q528 1342 532 1378 M576 1294 Q588 1342 584 1378" fill="none" stroke="{bl}" stroke-width="5.0" stroke-linecap="round"/>'
            f'<circle cx="532" cy="1380" r="6.4" fill="{spec}" stroke="{INK}" stroke-width="2.5"/>'
            f'<circle cx="584" cy="1380" r="6.4" fill="{spec}" stroke="{INK}" stroke-width="2.5"/>'
            f'<polygon points="558,1228 592,1264 558,1300 524,1264" fill="{bz}" stroke-width="5.8"/>'
            f'<polygon points="558,1240 580,1264 558,1288 536,1264" fill="{cr}" stroke-width="3.6"/>'
            f'<circle cx="554" cy="1259" r="4.2" fill="{spec}" stroke="none" opacity=".94"/>'
        )
        extra_s = ""
        if style == "ravana":
            extra_s = (
                f'<path d="M408 1290 Q478 1344 542 1298 M574 1298 Q622 1338 656 1288" fill="none" stroke="#d49a38" stroke-width="5.2" stroke-dasharray="9 6" stroke-linecap="round"/>'
                + _as_gem(458, 1266, 6.8, "#2f8f6a", "#d49a38")
                + _as_gem(630, 1264, 6.5, "#2f8f6a", "#d49a38")
                + _as_gem(558, 1264, 9.5, "#9b2a1c", "#f0d284")
            )
        elif style == "mahisha":
            extra_s = (
                f'<path d="M534 1236 Q516 1214 532 1204 Q544 1220 558 1228 M582 1236 Q600 1214 584 1204 Q572 1220 558 1228" fill="#d49a38" stroke="{INK}" stroke-width="3.4"/>'
            )
        F.add("lower2", _flip(F, _wrap_x(sash + extra_s, 532.0, wf)))
        return

    # Front view: symmetric studded war-belt + royal kamarbandh + central hanging sash-panel, tassels & jeweled medallion clasp
    sash = (
        f'<path d="M394 1222 Q540 1264 686 1222 L686 1246 Q540 1286 394 1246 Z" fill="{bz}" stroke="{INK}" stroke-width="5.4"/>'
        + _rivets([(424, 1240), (474, 1254), (606, 1254), (656, 1240)], spec, 4.2)
        + f'<path d="M394 1236 Q540 1282 686 1236 L684 1290 Q540 1330 396 1290 Z" fill="{col}" stroke-width="6.6"/>'
        f'<path d="M402 1244 Q540 1288 678 1244 M404 1282 Q540 1320 676 1282" fill="none" stroke="{bl}" stroke-width="4.8" opacity=".96"/>'
        f'<path d="M418 1260 Q540 1300 662 1260" fill="none" stroke="{dk}" stroke-width="3.8" opacity=".68"/>'
        f'<path d="M504 1290 Q512 1386 502 1490 Q540 1516 578 1490 Q568 1386 576 1290 Z" fill="{col}" stroke-width="6.2"/>'
        f'<path d="M506 1482 Q540 1506 574 1482" fill="none" stroke="{bl}" stroke-width="7.8"/>'
        f'<path d="M508 1470 Q540 1492 572 1470" fill="none" stroke="{spec}" stroke-width="3.6" opacity=".90"/>'
        f'<path d="M524 1314 Q528 1394 524 1468 M556 1314 Q552 1394 556 1468" fill="none" stroke="{hl}" stroke-width="3.2" opacity=".64"/>'
        f'<path d="M520 1294 Q506 1340 510 1376 M560 1294 Q574 1340 570 1376" fill="none" stroke="{bl}" stroke-width="4.8" stroke-linecap="round"/>'
        f'<circle cx="510" cy="1378" r="6.2" fill="{spec}" stroke="{INK}" stroke-width="2.5"/>'
        f'<circle cx="570" cy="1378" r="6.2" fill="{spec}" stroke="{INK}" stroke-width="2.5"/>'
        f'<polygon points="540,1228 574,1266 540,1302 506,1266" fill="{bz}" stroke-width="5.8"/>'
        f'<polygon points="540,1240 562,1266 540,1292 518,1266" fill="{cr}" stroke-width="3.6"/>'
        f'<circle cx="536" cy="1261" r="4.0" fill="{spec}" stroke="none" opacity=".94"/>'
    )
    extra_s = ""
    if style == "ravana":
        extra_s = (
            f'<path d="M410 1288 Q466 1344 520 1298 M560 1298 Q614 1344 670 1288" fill="none" stroke="#d49a38" stroke-width="5.4" stroke-dasharray="9 6" stroke-linecap="round"/>'
            + _as_gem(458, 1266, 7.0, "#2f8f6a", "#d49a38")
            + _as_gem(622, 1266, 7.0, "#2f8f6a", "#d49a38")
            + _as_gem(540, 1266, 10.0, "#9b2a1c", "#f0d284")
        )
    elif style == "mahisha":
        extra_s = (
            f'<path d="M514 1236 Q494 1214 512 1204 Q526 1220 540 1228 M566 1236 Q586 1214 568 1204 Q554 1220 540 1228" fill="#d49a38" stroke="{INK}" stroke-width="3.4"/>'
        )
    F.add("lower2", _wrap_x(sash + extra_s, 540.0, wf))


def _multiarm_shoulder_sockets(F, armor, arms, wf=1.0):
    """Dynamic bronze-gold multi-arm shoulder socket plates & deltoid pauldron cups seated at each arm's
    solved (S_x, S_y) joint within <= 3 px, rotated by 0.35 * arm.upper across front, 3/4, and side views."""
    if not arms or len(arms) <= 2:
        return
    vw = getattr(F, "view", "front")
    fd = 1 if getattr(F, "facing", 1) >= 0 else -1
    is_anime = bool(getattr(F, "_is_anime", False))
    pm = getattr(F, "_pm", None) or {}
    sh_y = float(pm.get("shoulder_y", 868.0)) + 10.0 if is_anime else 975.0
    bz, bd, bl, cr = armor["bz"], armor["bd"], armor["bl"], armor["crest"]
    g_body, g_yoke, g_paul = _register_armor_grads(F, armor)

    def _solve_root(arm):
        if hasattr(F, "arm_joints_for_view"):
            (sx, sy), _, _ = F.arm_joints_for_view(arm)
            return float(sx), float(sy)
        sd = float(getattr(arm, "sd", 1))
        dy = float(getattr(arm, "dy", 0.0))
        sw = float(getattr(F, "sw", 148.0))
        if vw == "side":
            return 540.0 + (fd * 24.0 if getattr(arm, "back", False) else -fd * 18.0), sh_y + dy
        if vw in ("three_quarter", "3/4", "tq"):
            is_far = (sd == fd) or bool(getattr(arm, "back", False))
            sx = 540.0 + (fd * 0.68 * sw if is_far else -fd * 0.56 * sw)
            return sx, sh_y + dy
        return 540.0 + sd * (sw - 6.0), sh_y + dy

    # Group solved shoulder roots by side ('L' vs 'R') to draw unified backing hubs + per-arm rotated deltoid cups
    by_side = {"L": [], "R": []}
    for arm in arms:
        sx, sy = _solve_root(arm)
        sd = int(getattr(arm, "sd", -1 if sx < 540.0 else 1))
        side_k = "L" if sd < 0 else "R"
        by_side[side_k].append((arm, sx, sy, sd))

    parts = []
    # 1. Unified bronze-gold shoulder socket backing plate per side spanning the solved arm roots
    for side_k, items in by_side.items():
        if not items:
            continue
        xs = [it[1] for it in items]
        ys = [it[2] for it in items]
        min_x, max_x = min(xs) - 28.0, max(xs) + 28.0
        min_y, max_y = min(ys) - 24.0, max(ys) + 26.0
        cx_h = 0.5 * (min_x + max_x)
        cy_h = 0.5 * (min_y + max_y)
        rx_h = max(32.0, 0.5 * (max_x - min_x) + 10.0)
        ry_h = max(34.0, 0.5 * (max_y - min_y) + 12.0)
        parts.append(
            f'<ellipse cx="{cx_h:.1f}" cy="{cy_h:.1f}" rx="{rx_h:.1f}" ry="{ry_h:.1f}" '
            f'fill="{bd}" stroke="{INK}" stroke-width="5.6"/>'
            f'<path d="M{cx_h - rx_h * 0.72:.1f} {cy_h + ry_h * 0.15:.1f} '
            f'Q{cx_h:.1f} {cy_h + ry_h * 0.86:.1f} {cx_h + rx_h * 0.72:.1f} {cy_h + ry_h * 0.15:.1f}" '
            f'fill="none" stroke="#7c4a12" stroke-width="4.2" opacity=".76"/>'
        )

    # 2. Per-arm deltoid pauldron cups centered directly on (S_x, S_y), rotated by 0.35 * arm.upper
    # Render back arms first, then foreground arms on top
    ordered = sorted(
        [(arm, sx, sy, sd) for items in by_side.values() for (arm, sx, sy, sd) in items],
        key=lambda t: (0 if getattr(t[0], "back", False) else 1, t[2]),
    )
    for arm, sx, sy, sd in ordered:
        is_back = bool(getattr(arm, "back", False))
        upper_deg = float(getattr(arm, "upper", 0.0))
        if vw == "side":
            rot = 0.35 * (sd * upper_deg) * fd
        else:
            rot = -sd * 0.35 * upper_deg
        rx = 29.0 if is_back else 34.0
        ry = 21.0 if is_back else 25.0
        fill_grad = f"url(#{g_body})" if is_back else f"url(#{g_paul})"
        cup = (
            f'<g data-socket-root="{sx:.1f},{sy:.1f}" transform="translate({sx:.1f} {sy:.1f}) rotate({rot:.1f})">'
            f'<ellipse cx="0" cy="0" rx="{rx:.1f}" ry="{ry:.1f}" fill="{fill_grad}" stroke="{INK}" stroke-width="5.0"/>'
            # Cel metallic shadow plane (#7c4a12) along lower deltoid cup edge
            f'<path d="M{-rx * 0.86:.1f} {ry * 0.14:.1f} Q0 {ry * 0.96:.1f} {rx * 0.86:.1f} {ry * 0.14:.1f} '
            f'Q0 {ry * 0.56:.1f} {-rx * 0.86:.1f} {ry * 0.14:.1f} Z" fill="#7c4a12" stroke="none" opacity=".72"/>'
            # Crisp metallic cel specular wedge (#fff4c4) along upper rim
            f'<path d="M{-rx * 0.68:.1f} {-ry * 0.24:.1f} Q0 {-ry * 0.82:.1f} {rx * 0.56:.1f} {-ry * 0.32:.1f} '
            f'Q0 {-ry * 0.44:.1f} {-rx * 0.68:.1f} {-ry * 0.24:.1f} Z" fill="#fff4c4" stroke="none" opacity=".88"/>'
            f'<circle cx="0" cy="0" r="{5.5 if is_back else 6.8:.1f}" fill="{cr}" stroke="{INK}" stroke-width="2.4"/>'
            f'<circle cx="-1.8" cy="-1.8" r="2.0" fill="#fff4c4" stroke="none" opacity=".92"/>'
            f'</g>'
        )
        parts.append(cup)

    F.add("upper", "".join(parts))


def _horn(F, col="#4a3030", big=1.0):
    """Sweeping asura/buffalo horns placed in head-tracked layers so they follow head_tilt and head_nod_dy."""
    vw = getattr(F, "view", "front")
    hl = mix(col, "#f2d8a4", 0.44)
    if vw == "side":
        svg = (f'<path d="M538 576 Q{572 + 24 * big:.0f} {496 - 16 * big:.0f} {618 + 20 * big:.0f} {454 - 28 * big:.0f} Q{578 + 10 * big:.0f} {524 - 8 * big:.0f} 558 584 Z" fill="{col}" stroke-width="6.5"/>'
               f'<path d="M548 564 Q{578 + 18 * big:.0f} {502 - 12 * big:.0f} {610 + 16 * big:.0f} {462 - 24 * big:.0f}" fill="none" stroke="{hl}" stroke-width="3.8" opacity=".78"/>'
               f'<path d="M506 576 Q{480 - 16 * big:.0f} {504 - 16 * big:.0f} {512 - 6 * big:.0f} {458 - 22 * big:.0f} Q518 518 532 576 Z" fill="{mix(col, "#221638", .3)}" stroke-width="6"/>')
        F.add("headwear", _flip(F, svg))
        return
    if vw == "three_quarter":
        svg = (f'<path d="M456 562 Q{414 - 18 * big:.0f} 472 {450 - 6 * big:.0f} {412 - 28 * big:.0f} Q458 482 504 542 Z" fill="{col}" stroke-width="6.8"/>'
               f'<path d="M452 548 Q{424 - 14 * big:.0f} 480 {448 - 4 * big:.0f} {426 - 24 * big:.0f}" fill="none" stroke="{hl}" stroke-width="3.8" opacity=".76"/>'
               f'<path d="M622 562 Q{664 + 18 * big:.0f} 472 {630 + 6 * big:.0f} {412 - 28 * big:.0f} Q624 482 578 542 Z" fill="{col}" stroke-width="6.8"/>'
               f'<path d="M626 548 Q{654 + 14 * big:.0f} 480 {632 + 4 * big:.0f} {426 - 24 * big:.0f}" fill="none" stroke="{hl}" stroke-width="3.6" opacity=".72"/>')
        F.add("backhair", _flip(F, svg))
        return
    F.add("backhair",
          f'<path d="M452 560 Q{410 - 20 * big:.0f} 470 {446 - 6 * big:.0f} {410 - 30 * big:.0f} Q452 480 500 540 Z" fill="{col}" stroke-width="7"/>'
          f'<path d="M448 546 Q{420 - 16 * big:.0f} 478 {444 - 4 * big:.0f} {424 - 24 * big:.0f}" fill="none" stroke="{hl}" stroke-width="3.8" opacity=".78"/>'
          f'<path d="M628 560 Q{670 + 20 * big:.0f} 470 {634 + 6 * big:.0f} {410 - 30 * big:.0f} Q628 480 580 540 Z" fill="{col}" stroke-width="7"/>'
          f'<path d="M632 546 Q{660 + 16 * big:.0f} 478 {636 + 4 * big:.0f} {424 - 24 * big:.0f}" fill="none" stroke="{hl}" stroke-width="3.8" opacity=".78"/>')


def _asura_glowing_eyes(F, armor, expr_name, blink=None):
    """Render fierce glowing amber/vermilion Asura eyes with warm-ivory sclera, sculpted winged upper-lash rims & dual warm-ivory/amber catchlights across front, 3/4, and side views."""
    if blink is True or (isinstance(blink, (int, float)) and float(blink) > 0.35):
        return
    if str(expr_name or "").strip().lower() in ("sleep", "sleepy", "closed", "bliss", "meditate", "meditative", "dead", "laugh", "cry"):
        return
    vw = getattr(F, "view", "front")
    # Warm-crayon glowing vermilion/amber iris palette (0 neon, 0 pure white, 0 pure black)
    sclera = "#faf2dc"
    sclera_sh = "#d6c4a8"
    outer_ring = "#c83b24"
    amber_core = "#e47422"
    gold_glow = "#f2b844"
    amber_glint = "#f6d478"
    pupil_ink = "#241428"
    glint = "#faf2dc"
    lid_ink = "#24162c"

    if vw == "side":
        hm = F._head_metrics_side()
        ex, ey = hm["eye_x"], hm["eye_y"]
        ix, iy = ex + 11.8, ey + 0.5
        svg = (
            # Clean warm-ivory sclera contour + subtle upper lid cast shadow
            f'<path d="M{ex - 16:.1f} {ey - 2.0:.1f} Q{ex + 4:.1f} {ey - 12.2:.1f} {ex + 21:.1f} {ey - 1.5:.1f} '
            f'Q{ex + 5:.1f} {ey + 11.2:.1f} {ex - 16:.1f} {ey - 2.0:.1f} Z" fill="{sclera}" stroke="{lid_ink}" stroke-width="2.2"/>'
            f'<path d="M{ex - 14:.1f} {ey - 2.4:.1f} Q{ex + 4:.1f} {ey - 11.2:.1f} {ex + 20:.1f} {ey - 1.8:.1f} '
            f'Q{ex + 4:.1f} {ey - 6.2:.1f} {ex - 14:.1f} {ey - 2.4:.1f} Z" fill="{sclera_sh}" stroke="none" opacity=".72"/>'
            # Glowing amber-vermilion Asura iris + slit-oval pupil + warm-ivory & amber catchlights
            f'<ellipse cx="{ix:.1f}" cy="{iy:.1f}" rx="6.6" ry="9.8" fill="{outer_ring}" stroke="{lid_ink}" stroke-width="1.9"/>'
            f'<ellipse cx="{ix + 0.4:.1f}" cy="{iy + 0.4:.1f}" rx="5.0" ry="7.8" fill="{amber_core}" stroke="none"/>'
            f'<ellipse cx="{ix + 0.6:.1f}" cy="{iy + 3.0:.1f}" rx="3.4" ry="3.4" fill="{gold_glow}" stroke="none" opacity=".94"/>'
            f'<ellipse cx="{ix + 0.6:.1f}" cy="{iy:.1f}" rx="2.4" ry="5.0" fill="{pupil_ink}" stroke="none"/>'
            f'<circle cx="{ix + 2.0:.1f}" cy="{iy - 3.6:.1f}" r="3.0" fill="{glint}" stroke="none"/>'
            f'<circle cx="{ix - 1.4:.1f}" cy="{iy + 3.4:.1f}" r="1.7" fill="{amber_glint}" stroke="none" opacity=".94"/>'
            # Bold sculpted winged upper-lash rim + upper eyelid crease + crisp lower warrior liner
            f'<path d="M{ex - 25:.1f} {ey - 10.5:.1f} Q{ex + 1:.1f} {ey - 16.5:.1f} {ex + 24:.1f} {ey - 3.8:.1f} '
            f'L{ex + 21:.1f} {ey + 0.2:.1f} Q{ex + 2:.1f} {ey - 9.8:.1f} {ex - 17:.1f} {ey - 3.2:.1f} Z" fill="{lid_ink}" stroke="none"/>'
            f'<path d="M{ex - 16:.1f} {ey - 14.5:.1f} Q{ex + 4:.1f} {ey - 19.5:.1f} {ex + 20:.1f} {ey - 10.5:.1f}" fill="none" stroke="{lid_ink}" stroke-width="2.2" opacity=".62" stroke-linecap="round"/>'
            f'<path d="M{ex - 14:.1f} {ey + 8.8:.1f} Q{ex + 6:.1f} {ey + 12.6:.1f} {ex + 19:.1f} {ey + 8.2:.1f}" fill="none" stroke="{lid_ink}" stroke-width="2.6" opacity=".82" stroke-linecap="round"/>'
        )
        F.add("face", _flip(F, svg))
        return

    if vw == "three_quarter":
        svg = (
            # Near (left) eye: clean warm-ivory sclera + upper-lid shadow + fiery amber-vermilion iris
            f'<path d="M495 752 Q524 738 551 752 Q525 765 495 752 Z" fill="{sclera}" stroke="{lid_ink}" stroke-width="2.2"/>'
            f'<path d="M497 751 Q524 739 549 751 Q524 745 497 751 Z" fill="{sclera_sh}" stroke="none" opacity=".70"/>'
            f'<ellipse cx="527.5" cy="752.8" rx="9.8" ry="8.0" fill="{outer_ring}" stroke="{lid_ink}" stroke-width="1.9"/>'
            f'<ellipse cx="527.5" cy="753.2" rx="7.6" ry="6.4" fill="{amber_core}" stroke="none"/>'
            f'<ellipse cx="527.5" cy="756.0" rx="5.2" ry="2.6" fill="{gold_glow}" stroke="none" opacity=".94"/>'
            f'<ellipse cx="527.5" cy="752.8" rx="3.5" ry="4.8" fill="{pupil_ink}" stroke="none"/>'
            f'<circle cx="530.8" cy="749.4" r="3.1" fill="{glint}" stroke="none"/>'
            f'<circle cx="524.4" cy="756.0" r="1.8" fill="{amber_glint}" stroke="none" opacity=".94"/>'
            # Sculpted winged upper-lash rim + lid fold crease + lower liner (near eye)
            f'<path d="M487 743 Q522 733 554 748 L550 753 Q523 741 495 750 Z" fill="{lid_ink}" stroke="none"/>'
            f'<path d="M498 737 Q523 730 547 740" fill="none" stroke="{lid_ink}" stroke-width="2.1" opacity=".58" stroke-linecap="round"/>'
            f'<path d="M500 761 Q526 766 548 760" fill="none" stroke="{lid_ink}" stroke-width="2.5" opacity=".78" stroke-linecap="round"/>'
            # Far (right) eye: clean warm-ivory sclera + upper-lid shadow + fiery amber-vermilion iris
            f'<path d="M586 752 Q609 738 630 752 Q609 765 586 752 Z" fill="{sclera}" stroke="{lid_ink}" stroke-width="2.2"/>'
            f'<path d="M588 751 Q609 739 628 751 Q609 745 588 751 Z" fill="{sclera_sh}" stroke="none" opacity=".70"/>'
            f'<ellipse cx="610.5" cy="752.8" rx="8.4" ry="7.8" fill="{outer_ring}" stroke="{lid_ink}" stroke-width="1.9"/>'
            f'<ellipse cx="610.5" cy="753.2" rx="6.3" ry="6.2" fill="{amber_core}" stroke="none"/>'
            f'<ellipse cx="610.5" cy="756.0" rx="4.2" ry="2.5" fill="{gold_glow}" stroke="none" opacity=".94"/>'
            f'<ellipse cx="610.5" cy="752.8" rx="3.0" ry="4.5" fill="{pupil_ink}" stroke="none"/>'
            f'<circle cx="613.2" cy="749.4" r="2.7" fill="{glint}" stroke="none"/>'
            f'<circle cx="608.0" cy="756.0" r="1.6" fill="{amber_glint}" stroke="none" opacity=".94"/>'
            # Sculpted winged upper-lash rim + lid fold crease + lower liner (far eye)
            f'<path d="M583 748 Q609 733 636 743 L630 750 Q609 741 586 753 Z" fill="{lid_ink}" stroke="none"/>'
            f'<path d="M590 740 Q609 731 628 737" fill="none" stroke="{lid_ink}" stroke-width="2.0" opacity=".56" stroke-linecap="round"/>'
            f'<path d="M590 760 Q610 766 626 761" fill="none" stroke="{lid_ink}" stroke-width="2.4" opacity=".76" stroke-linecap="round"/>'
        )
        F.add("face", _flip(F, svg))
        return

    # Front view: symmetrical glowing amber-vermilion eyes with winged upper-lash contours & warm-ivory glints
    svg = (
        f'<circle cx="492.0" cy="753.0" r="9.8" fill="{outer_ring}" stroke="{lid_ink}" stroke-width="1.9"/>'
        f'<circle cx="492.0" cy="753.4" r="7.6" fill="{amber_core}" stroke="none"/>'
        f'<ellipse cx="492.0" cy="756.2" rx="5.2" ry="2.7" fill="{gold_glow}" stroke="none" opacity=".92"/>'
        f'<ellipse cx="492.0" cy="753.0" rx="3.7" ry="4.7" fill="{pupil_ink}" stroke="none"/>'
        f'<circle cx="495.4" cy="749.4" r="3.1" fill="{glint}" stroke="none"/>'
        f'<circle cx="488.8" cy="756.4" r="1.6" fill="{amber_glint}" stroke="none" opacity=".92"/>'
        f'<path d="M462 745 Q492 736 520 749 L517 753 Q492 742 468 750 Z" fill="{lid_ink}" stroke="none"/>'
        f'<circle cx="588.0" cy="753.0" r="9.8" fill="{outer_ring}" stroke="{lid_ink}" stroke-width="1.9"/>'
        f'<circle cx="588.0" cy="753.4" r="7.6" fill="{amber_core}" stroke="none"/>'
        f'<ellipse cx="588.0" cy="756.2" rx="5.2" ry="2.7" fill="{gold_glow}" stroke="none" opacity=".92"/>'
        f'<ellipse cx="588.0" cy="753.0" rx="3.7" ry="4.7" fill="{pupil_ink}" stroke="none"/>'
        f'<circle cx="591.4" cy="749.4" r="3.1" fill="{glint}" stroke="none"/>'
        f'<circle cx="584.8" cy="756.4" r="1.6" fill="{amber_glint}" stroke="none" opacity=".92"/>'
        f'<path d="M560 749 Q588 736 618 745 L612 750 Q588 742 563 753 Z" fill="{lid_ink}" stroke="none"/>'
    )
    F.add("face", svg)


def _asura_fierce_brow(F, expr_name, hair_color):
    """Sculpt sharpened expressive angled Asura warrior V-brow ridges, feathered outer temple spikes & deep glabella furrows across front, 3/4, and side views."""
    if expr_name not in ("angry", "asura_angry", "fierce_raudra"):
        return
    vw = getattr(F, "view", "front")
    bdy = float(getattr(F, "brow_dy", 0.0) or 0.0)
    bc = hair_color or "#1c1418"
    _h = bc.lstrip("#")
    _is_light = len(_h) == 6 and (int(_h[0:2], 16) + int(_h[2:4], 16) + int(_h[4:6], 16)) > 420
    brow_ink = mix(bc, INK, 0.45) if _is_light else INK
    brow_hl = mix(bc, "#e8c89e", 0.42)
    sw_b = "3.2" if _is_light else "4.6"
    sw_c = "2.8" if _is_light else "3.8"
    op_c = ".62" if _is_light else ".88"

    if vw == "side":
        hm = F._head_metrics_side()
        ex, ey, gx = hm["eye_x"], hm["eye_y"], hm["glab_x"]
        y_top = ey - 45.0 + bdy
        y_low = ey - 9.0 + bdy
        svg = (
            # Sharpened angular warrior side brow with double-feathered temple spike & overhanging scowl ridge
            f'<path d="M{ex - 54:.1f} {y_top - 10.0:.1f} '
            f'Q{ex - 10:.1f} {y_top - 2.0:.1f} {gx + 16:.1f} {y_low - 9.0:.1f} '
            f'L{gx + 11:.1f} {y_low + 10.0:.1f} '
            f'Q{ex - 10:.1f} {y_top + 20.0:.1f} {ex - 48:.1f} {y_top + 13.0:.1f} '
            f'L{ex - 36:.1f} {y_top + 4.0:.1f} L{ex - 50:.1f} {y_top + 1.0:.1f} Z" '
            f'fill="{bc}" stroke="{brow_ink}" stroke-width="{sw_b}" stroke-linejoin="round"/>'
            f'<path d="M{ex - 40:.1f} {y_top - 1.0:.1f} Q{ex - 6:.1f} {y_top + 6.0:.1f} {gx + 8:.1f} {y_low - 1.0:.1f}" '
            f'fill="none" stroke="{brow_hl}" stroke-width="3.0" opacity=".68" stroke-linecap="round"/>'
            # Deep double glabella scowl furrows + nasal-bridge tension crease + upper-lid shadow crease
            f'<path d="M{gx - 8:.1f} {y_low - 22.0:.1f} Q{gx - 1:.1f} {y_low - 6.0:.1f} {gx - 3:.1f} {y_low + 9.0:.1f} '
            f'M{gx - 17:.1f} {y_low - 15.0:.1f} Q{gx - 10:.1f} {y_low - 4.0:.1f} {gx - 11:.1f} {y_low + 6.0:.1f} '
            f'M{gx + 1:.1f} {y_low + 12.0:.1f} Q{gx + 9:.1f} {y_low + 15.0:.1f} {gx + 14:.1f} {y_low + 11.0:.1f}" '
            f'fill="none" stroke="{brow_ink}" stroke-width="{sw_c}" opacity="{op_c}" stroke-linecap="round"/>'
            f'<path d="M{ex - 18:.1f} {y_low + 9.0:.1f} Q{ex + 4:.1f} {y_low + 4.0:.1f} {gx + 8:.1f} {y_low + 12.0:.1f}" '
            f'fill="none" stroke="{brow_ink}" stroke-width="3.2" opacity=".68" stroke-linecap="round"/>'
        )
        F.add("face", _flip(F, svg))
        return

    if vw == "three_quarter":
        y0 = 703.0 + bdy
        svg = (
            # Near (left) sharpened sculpted fierce warrior brow with dramatic flared double outer wing
            f'<path d="M452 {y0 - 24:.1f} Q508 {y0 - 10:.1f} 551 {y0 + 16:.1f} L544 {y0 + 32:.1f} Q504 {y0 + 11:.1f} 456 {y0 + 0:.1f} L468 {y0 - 8:.1f} L455 {y0 - 12:.1f} Z" '
            f'fill="{bc}" stroke="{brow_ink}" stroke-width="{sw_b}" stroke-linejoin="round"/>'
            f'<path d="M466 {y0 - 14:.1f} Q508 {y0 - 3:.1f} 543 {y0 + 16:.1f}" fill="none" stroke="{brow_hl}" stroke-width="2.9" opacity=".64" stroke-linecap="round"/>'
            # Far (right) sharpened sculpted fierce warrior brow
            f'<path d="M638 {y0 - 24:.1f} Q604 {y0 - 10:.1f} 569 {y0 + 16:.1f} L576 {y0 + 32:.1f} Q606 {y0 + 11:.1f} 635 {y0 + 0:.1f} L625 {y0 - 8:.1f} L635 {y0 - 12:.1f} Z" '
            f'fill="{bc}" stroke="{brow_ink}" stroke-width="{sw_b}" stroke-linejoin="round"/>'
            f'<path d="M626 {y0 - 14:.1f} Q598 {y0 - 3:.1f} 576 {y0 + 16:.1f}" fill="none" stroke="{brow_hl}" stroke-width="2.7" opacity=".60" stroke-linecap="round"/>'
            # Deep glabella V-furrow scowl lines + nasal bridge tension wrinkle
            f'<path d="M551 {y0 - 2:.1f} L556 {y0 + 29:.1f} M569 {y0 - 2:.1f} L564 {y0 + 29:.1f} M549 {y0 + 33:.1f} Q560 {y0 + 38:.1f} 571 {y0 + 33:.1f}" '
            f'fill="none" stroke="{brow_ink}" stroke-width="{sw_c}" opacity="{op_c}" stroke-linecap="round"/>'
        )
        F.add("face", _flip(F, svg))
        return

    # Front view: crisp symmetrical fierce Asura brow ridges + glabella V-scowl
    y0 = 706.0 + bdy
    svg = (
        f'<path d="M442 {y0 - 22:.1f} Q492 {y0 - 7:.1f} 531 {y0 + 16:.1f} L524 {y0 + 30:.1f} Q486 {y0 + 12:.1f} 444 {y0 - 1:.1f} L454 {y0 - 10:.1f} Z" '
        f'fill="{bc}" stroke="{brow_ink}" stroke-width="{sw_b}" stroke-linejoin="round"/>'
        f'<path d="M638 {y0 - 22:.1f} Q588 {y0 - 7:.1f} 549 {y0 + 16:.1f} L556 {y0 + 30:.1f} Q594 {y0 + 12:.1f} 636 {y0 - 1:.1f} L626 {y0 - 10:.1f} Z" '
        f'fill="{bc}" stroke="{brow_ink}" stroke-width="{sw_b}" stroke-linejoin="round"/>'
        f'<path d="M454 {y0 - 13:.1f} Q492 {y0 - 2:.1f} 522 {y0 + 15:.1f} M626 {y0 - 13:.1f} Q588 {y0 - 2:.1f} 558 {y0 + 15:.1f}" '
        f'fill="none" stroke="{brow_hl}" stroke-width="2.7" opacity=".60" stroke-linecap="round"/>'
        f'<path d="M531 {y0 - 1:.1f} L536 {y0 + 28:.1f} M549 {y0 - 1:.1f} L544 {y0 + 28:.1f}" '
        f'fill="none" stroke="{brow_ink}" stroke-width="{sw_c}" opacity="{op_c}" stroke-linecap="round"/>'
    )
    F.add("face", svg)


# Backward-compatible alias
def _asura_side_fierce_brow(F, expr_name, hair_color):
    return _asura_fierce_brow(F, expr_name, hair_color)


def _asura_warrior_beard(F, beard, hair_color, armor=None):
    """Sculpt layered warrior beards (full bifurcated royal beard for Shumbha/elders, or regal chin-tuft & sideburn framing for handlebar warlords) across front, 3/4, and side views."""
    if not beard:
        return
    vw = getattr(F, "view", "front")
    hc = hair_color or "#1c1418"
    hi = mix(hc, "#e8c89e", 0.42)
    dk = mix(hc, "#241428", 0.34)
    bl = (armor or {}).get("bl", "#f0d284")
    bz = (armor or {}).get("bz", "#d49a38")

    if beard == "full":
        if vw == "side":
            hm = F._head_metrics_side()
            jx = hm["jaw_x"]
            cy = hm["chin_y"]
            ex, ey = hm["ear_x"], hm["ear_y"]
            svg = (
                # Layered sculpted warrior cheek-to-jaw full beard with pointed royal chin-tuft
                f'<path d="M{ex + 16:.1f} {ey + 20:.1f} Q{ex + 32:.1f} {ey + 68:.1f} {jx - 54:.1f} {cy + 4:.1f} '
                f'Q{jx - 16:.1f} {cy + 40:.1f} {jx + 12:.1f} {cy + 30:.1f} '
                f'Q{jx + 24:.1f} {cy + 6:.1f} {jx + 14:.1f} {cy - 22:.1f} '
                f'Q{jx + 4:.1f} {cy - 6:.1f} {jx - 20:.1f} {cy - 12:.1f} '
                f'Q{ex + 44:.1f} {ey + 62:.1f} {ex + 30:.1f} {ey + 18:.1f} Z" '
                f'fill="{hc}" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
                # Sculpted warm-crayon hair strand ridges along jaw & chin
                f'<path d="M{ex + 28:.1f} {ey + 48:.1f} Q{jx - 32:.1f} {cy + 14:.1f} {jx + 12:.1f} {cy + 20:.1f} '
                f'M{jx - 44:.1f} {cy - 2:.1f} Q{jx - 14:.1f} {cy + 26:.1f} {jx + 18:.1f} {cy + 10:.1f} '
                f'M{jx - 18:.1f} {cy + 18:.1f} Q{jx + 4:.1f} {cy + 32:.1f} {jx + 20:.1f} {cy + 24:.1f}" '
                f'fill="none" stroke="{hi}" stroke-width="2.8" opacity=".62" stroke-linecap="round"/>'
                f'<path d="M{jx - 28:.1f} {cy + 16:.1f} Q{jx - 4:.1f} {cy + 36:.1f} {jx + 16:.1f} {cy + 28:.1f}" '
                f'fill="none" stroke="{dk}" stroke-width="3.2" opacity=".72" stroke-linecap="round"/>'
                # Subtle royal gold beard-clasp bead at chin tip
                f'<ellipse cx="{jx + 8:.1f}" cy="{cy + 24:.1f}" rx="5.5" ry="3.8" fill="{bl}" stroke="{INK}" stroke-width="2.2"/>'
            )
            F.add("face", _flip(F, svg))
            return
        if vw == "three_quarter":
            svg = (
                # Layered 3/4 warrior full beard wrapping jawline with sculpted twin-point royal chin
                f'<path d="M448 806 Q442 868 486 908 Q536 942 574 944 Q612 938 634 900 Q646 860 640 806 '
                f'Q624 854 600 882 Q570 898 538 892 Q492 880 468 836 Z" '
                f'fill="{hc}" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
                f'<path d="M474 868 Q514 912 568 922 M494 888 Q542 928 594 918 M624 862 Q610 902 586 916" '
                f'fill="none" stroke="{hi}" stroke-width="2.8" opacity=".62" stroke-linecap="round"/>'
                f'<path d="M540 912 L568 938 L594 912" fill="none" stroke="{dk}" stroke-width="3.4" opacity=".68" stroke-linecap="round"/>'
                f'<rect x="560" y="928" width="16" height="9" rx="3.5" fill="{bl}" stroke="{INK}" stroke-width="2.2"/>'
            )
            F.add("face", _flip(F, svg))
            return
        # Front view: sculpted symmetrical royal full beard
        svg = (
            f'<path d="M444 806 Q442 872 486 912 Q518 940 540 944 Q562 940 594 912 Q638 872 636 806 '
            f'Q616 858 588 886 Q562 900 540 900 Q518 900 492 886 Q464 858 444 806 Z" '
            f'fill="{hc}" stroke="{INK}" stroke-width="5.2" stroke-linejoin="round"/>'
            f'<path d="M468 870 Q502 914 540 926 Q578 914 612 870 M494 892 Q522 922 540 924 Q558 922 586 892" '
            f'fill="none" stroke="{hi}" stroke-width="2.8" opacity=".60" stroke-linecap="round"/>'
            f'<rect x="531" y="928" width="18" height="9" rx="3.5" fill="{bl}" stroke="{INK}" stroke-width="2.2"/>'
        )
        F.add("face", svg)
        return

    if beard == "handlebar":
        # Regal Asura warrior chin-tuft (soul-patch) & sculpted sideburn framing in side & 3/4 views
        if vw == "side":
            hm = F._head_metrics_side()
            jx = hm["jaw_x"]
            cy = hm["chin_y"]
            ex, ey = hm["ear_x"], hm["ear_y"]
            svg = (
                f'<path d="M{ex + 14:.1f} {ey - 8:.1f} Q{ex + 28:.1f} {ey + 24:.1f} {ex + 18:.1f} {ey + 48:.1f} '
                f'Q{ex + 8:.1f} {ey + 36:.1f} {ex + 6:.1f} {ey + 8:.1f} Z" fill="{hc}" stroke="{INK}" stroke-width="3.2"/>'
                f'<path d="M{jx - 8:.1f} {cy - 18:.1f} Q{jx + 8:.1f} {cy - 10:.1f} {jx + 14:.1f} {cy + 4:.1f} '
                f'Q{jx + 2:.1f} {cy + 8:.1f} {jx - 12:.1f} {cy - 6:.1f} Z" fill="{hc}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
                f'<path d="M{jx - 4:.1f} {cy - 12:.1f} Q{jx + 4:.1f} {cy - 4:.1f} {jx + 8:.1f} {cy + 2:.1f}" fill="none" stroke="{hi}" stroke-width="2.0" opacity=".58" stroke-linecap="round"/>'
            )
            F.add("face", _flip(F, svg))
        elif vw == "three_quarter":
            svg = (
                f'<path d="M554 888 Q568 894 580 888 Q574 912 567 918 Q558 912 554 888 Z" fill="{hc}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
                f'<path d="M563 894 L567 912" fill="none" stroke="{hi}" stroke-width="2.0" opacity=".58" stroke-linecap="round"/>'
            )
            F.add("face", _flip(F, svg))


def _asura_royal_mustache(F, beard, hair_color):
    """Sculpt a bold curved royal Asura handlebar mustache with layered hair bevels, upper-lip shadow & tight upturned spiral tips clearing the fangs cleanly across front, 3/4, and side views."""
    if beard not in ("handlebar", "full"):
        return
    vw = getattr(F, "view", "front")
    hc = hair_color or "#1c1418"
    hi = mix(hc, "#e8c89e", 0.48)
    dk = mix(hc, "#241428", 0.36)

    if vw == "side":
        hm = F._head_metrics_side()
        jx = hm["jaw_x"]
        my = hm["chin_y"] - 43.0
        uy = my - 11.0
        mx = jx - 1.0
        svg = (
            # Soft cast shadow grounding mustache onto upper lip
            f'<path d="M{jx + 14:.1f} {uy - 1:.1f} Q{mx - 22:.1f} {uy + 18:.1f} {mx - 66:.1f} {uy + 14:.1f} '
            f'Q{mx - 36:.1f} {uy + 26:.1f} {jx + 12:.1f} {uy + 5:.1f} Z" fill="#241428" opacity=".28" stroke="none"/>'
            # Full sculpted royal handlebar wing sweeping cleanly past cheek into a tight upturned spiral curl
            f'<path d="M{jx + 18:.1f} {uy - 19:.1f} '
            f'Q{mx - 12:.1f} {uy - 34:.1f} {mx - 50:.1f} {uy - 8:.1f} '
            f'Q{mx - 86:.1f} {uy + 15:.1f} {mx - 108:.1f} {uy - 16:.1f} '
            f'Q{mx - 114:.1f} {uy - 46:.1f} {mx - 80:.1f} {uy - 48:.1f} '
            f'Q{mx - 58:.1f} {uy - 44:.1f} {mx - 63:.1f} {uy - 22:.1f} '
            f'Q{mx - 76:.1f} {uy - 22:.1f} {mx - 75:.1f} {uy - 9:.1f} '
            f'Q{mx - 56:.1f} {uy + 28:.1f} {mx - 12:.1f} {uy + 10:.1f} '
            f'Q{jx + 8:.1f} {uy + 6:.1f} {jx + 18:.1f} {uy - 3:.1f} Z" '
            f'fill="{hc}" stroke="{INK}" stroke-width="5.0" stroke-linejoin="round"/>'
            # Layered warm-crayon hair strand highlights & lower bevel groove
            f'<path d="M{jx + 8:.1f} {uy - 13:.1f} Q{mx - 26:.1f} {uy - 18:.1f} {mx - 64:.1f} {uy - 2:.1f} '
            f'Q{mx - 88:.1f} {uy + 5:.1f} {mx - 98:.1f} {uy - 18:.1f} Q{mx - 100:.1f} {uy - 36:.1f} {mx - 80:.1f} {uy - 38:.1f}" '
            f'fill="none" stroke="{hi}" stroke-width="3.6" opacity=".72" stroke-linecap="round"/>'
            f'<path d="M{mx - 10:.1f} {uy - 2:.1f} Q{mx - 46:.1f} {uy + 11:.1f} {mx - 76:.1f} {uy - 2:.1f}" '
            f'fill="none" stroke="{hi}" stroke-width="2.4" opacity=".52" stroke-linecap="round"/>'
            f'<path d="M{mx - 16:.1f} {uy + 6:.1f} Q{mx - 50:.1f} {uy + 18:.1f} {mx - 82:.1f} {uy + 4:.1f}" '
            f'fill="none" stroke="{dk}" stroke-width="2.6" opacity=".60" stroke-linecap="round"/>'
        )
        F.add("face", _flip(F, svg))
        return

    if vw == "three_quarter":
        svg = (
            # Soft lip-top shadow anchor
            f'<path d="M474 832 Q566 814 646 832 Q566 826 474 832 Z" fill="#241428" opacity=".24" stroke="none"/>'
            # Near (left) grand sculpted royal handlebar wing sweeping cleanly above left fang into tight spiral loop
            f'<path d="M566 820 Q522 802 474 830 Q434 848 414 816 Q410 786 442 786 Q462 788 458 806 Q444 804 445 814 Q468 830 514 806 Q546 792 566 804 Z" '
            f'fill="{hc}" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
            # Far (right) grand sculpted royal handlebar wing foreshortened cleanly around right cheek
            f'<path d="M566 820 Q602 803 636 828 Q660 842 675 814 Q675 788 652 790 Q638 792 640 806 Q652 804 650 812 Q632 824 604 806 Q584 794 566 804 Z" '
            f'fill="{hc}" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
            f'<path d="M558 812 Q510 802 458 824 Q432 824 426 806 M574 812 Q614 804 650 822 Q664 820 666 808" fill="none" stroke="{hi}" stroke-width="3.2" opacity=".72" stroke-linecap="round"/>'
            f'<path d="M548 818 Q508 818 470 830 M584 818 Q616 818 640 826" fill="none" stroke="{hi}" stroke-width="2.2" opacity=".48" stroke-linecap="round"/>'
        )
        F.add("face", _flip(F, svg))
        return

    # Front view: crisp symmetrical royal handlebar mustache sweeping above the fangs
    svg = (
        f'<path d="M540 818 Q496 804 456 828 Q426 846 408 816 Q406 792 432 794 Q448 796 446 810 Q434 808 434 816 Q456 830 494 808 Q522 794 540 806 Z" '
        f'fill="{hc}" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
        f'<path d="M540 818 Q584 804 624 828 Q654 846 672 816 Q674 792 648 794 Q632 796 634 810 Q646 808 646 816 Q624 830 586 808 Q558 794 540 806 Z" '
        f'fill="{hc}" stroke="{INK}" stroke-width="4.8" stroke-linejoin="round"/>'
        f'<path d="M532 811 Q490 806 444 824 M548 811 Q590 806 636 824" fill="none" stroke="{hi}" stroke-width="2.8" opacity=".62" stroke-linecap="round"/>'
    )
    F.add("face", svg)


# Backward-compatible alias
def _asura_side_mustache(F, beard, hair_color):
    return _asura_royal_mustache(F, beard, hair_color)


def _tusk(F):
    """Sculpt sleek perspective-curved warm-ivory (#faf2dc) Asura canine fangs with dark mouth-corner gum pocket, enamel bevel & specular ridge across front, 3/4, and side views."""
    vw = getattr(F, "view", "front")
    if vw == "side":
        hm = F._head_metrics_side()
        jx = hm["jaw_x"]
        my = hm["chin_y"] - 40.0
        svg = (
            # Dark snarling mouth-corner shadow pocket anchoring both fangs cleanly into jaw
            f'<path d="M{jx - 22:.1f} {my + 12:.1f} Q{jx + 4:.1f} {my + 22:.1f} {jx + 20:.1f} {my + 4:.1f} Q{jx + 2:.1f} {my + 30:.1f} {jx - 22:.1f} {my + 19:.1f} Z" fill="#3e1824" stroke="none" opacity=".90"/>'
            # Far-side fang tip peeking forward at lip edge (shaded warm-ivory for 2.5D depth)
            f'<path d="M{jx + 6:.1f} {my + 11:.1f} Q{jx + 23:.1f} {my - 6:.1f} {jx + 27:.1f} {my - 34:.1f} Q{jx + 15:.1f} {my - 13:.1f} {jx + 1:.1f} {my + 8:.1f} Z" '
            f'fill="#e8dec4" stroke="{INK}" stroke-width="3.6" stroke-linejoin="round"/>'
            # Primary near-side sleek curved warm-ivory canine tusk with S-curve tip sweeping past mustache
            f'<path d="M{jx - 5:.1f} {my + 20:.1f} '
            f'Q{jx + 20:.1f} {my - 5:.1f} {jx + 22:.1f} {my - 48:.1f} '
            f'Q{jx + 4:.1f} {my - 20:.1f} {jx - 18:.1f} {my + 15:.1f} '
            f'Q{jx - 12:.1f} {my + 24:.1f} {jx - 5:.1f} {my + 20:.1f} Z" '
            f'fill="#faf2dc" stroke="{INK}" stroke-width="4.6" stroke-linejoin="round"/>'
            # Enamel shading bevel + crisp warm-ivory specular ridge
            f'<path d="M{jx - 10:.1f} {my + 16:.1f} Q{jx + 4:.1f} {my - 8:.1f} {jx + 14:.1f} {my - 36:.1f}" '
            f'fill="none" stroke="#d4be96" stroke-width="3.2" stroke-linecap="round" opacity=".90"/>'
            f'<path d="M{jx - 2:.1f} {my + 10:.1f} Q{jx + 11:.1f} {my - 10:.1f} {jx + 17:.1f} {my - 34:.1f}" '
            f'fill="none" stroke="#faf0d4" stroke-width="2.2" stroke-linecap="round" opacity=".96"/>'
        )
        F.add("face", _flip(F, svg))
        return
    if vw == "three_quarter":
        svg = (
            # Snarling mouth-corner depth shadow framing lower lip cleanly beneath fangs
            f'<path d="M514 866 Q568 882 620 864 Q568 892 514 876 Z" fill="#3e1824" stroke="none" opacity=".86"/>'
            # Near (left) larger sculpted outward-curved warm-ivory tusk
            f'<path d="M520 880 Q494 846 502 798 Q526 830 542 872 Q531 884 520 880 Z" '
            f'fill="#faf2dc" stroke="{INK}" stroke-width="4.6" stroke-linejoin="round"/>'
            f'<path d="M524 872 Q508 844 509 810" fill="none" stroke="#d4be96" stroke-width="2.8" stroke-linecap="round" opacity=".92"/>'
            f'<path d="M529 867 Q515 844 514 816" fill="none" stroke="#faf0d4" stroke-width="2.0" stroke-linecap="round" opacity=".96"/>'
            # Far (right) perspective-foreshortened curved warm-ivory tusk (narrower & subtly shaded)
            f'<path d="M612 876 Q632 846 626 804 Q608 832 596 869 Q604 880 612 876 Z" '
            f'fill="#f2e8cf" stroke="{INK}" stroke-width="4.2" stroke-linejoin="round"/>'
            f'<path d="M609 868 Q620 844 620 816" fill="none" stroke="#d4be96" stroke-width="2.4" stroke-linecap="round" opacity=".88"/>'
            f'<path d="M605 864 Q616 844 616 822" fill="none" stroke="#faf0d4" stroke-width="1.8" stroke-linecap="round" opacity=".92"/>'
        )
        F.add("face", _flip(F, svg))
        return
    F.add("face",
          f'<path d="M500 878 Q478 846 486 804 Q506 834 518 871 Q509 882 500 878 Z" fill="#faf2dc" stroke="{INK}" stroke-width="4.6" stroke-linejoin="round"/>'
          f'<path d="M503 870 Q490 846 491 818" fill="none" stroke="#d8c6a0" stroke-width="2.6" stroke-linecap="round" opacity=".92"/>'
          f'<path d="M580 878 Q602 846 594 804 Q574 834 562 871 Q571 882 580 878 Z" fill="#faf2dc" stroke="{INK}" stroke-width="4.6" stroke-linejoin="round"/>'
          f'<path d="M577 870 Q590 846 589 818" fill="none" stroke="#d8c6a0" stroke-width="2.6" stroke-linecap="round" opacity=".92"/>')


def _asura_kundala(F, armor):
    """Ornate earlobe-anchored sculpted gold Makara-Kundala earrings (dragon-scroll hoop, filigree crest, faceted ruby cabochon & triple gold-pearl drops) across front, 3/4, and side views."""
    vw = getattr(F, "view", "front")
    bz, bd, bl, cr, crl = armor["bz"], armor["bd"], armor["bl"], armor["crest"], armor["crest_l"]
    spec = mix(bl, "#faf0d4", 0.50)

    def _makara_ear(cx, cy, sc=1.0, flip_h=False):
        sx = -sc if flip_h else sc
        return (
            f'<g transform="translate({cx:.1f} {cy:.1f}) scale({sx:.2f} {sc:.2f})">'
            # Sculpted golden Makara snout clasp gripping the earlobe
            f'<path d="M-11 -26 Q0 -38 14 -24 L10 -12 Q2 -20 -8 -14 Z" fill="{bl}" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>'
            f'<circle cx="4" cy="-24" r="2.4" fill="{cr}" stroke="none"/>'
            # Sweeping curved Makara-Kundala coiled dragon body hoop with dorsal crest fins
            f'<path d="M-18 -10 C-28 4 -24 26 0 28 C24 26 28 4 18 -10 C24 -2 18 18 0 18 C-18 18 -24 -2 -18 -10 Z" fill="{bz}" stroke="{INK}" stroke-width="4.4" stroke-linejoin="round"/>'
            f'<path d="M-24 2 L-32 -4 L-23 12 M24 2 L32 -4 L23 12" fill="{bl}" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round"/>'
            # Inner lotus-filigree medallion & faceted ruby core
            f'<circle cx="0" cy="2" r="14.5" fill="{bl}" stroke="{INK}" stroke-width="3.2"/>'
            f'<circle cx="0" cy="2" r="10.5" fill="none" stroke="{bd}" stroke-width="2.2" stroke-dasharray="3.5 3.5" opacity=".88"/>'
            f'<polygon points="0,-8 8,2 0,12 -8,2" fill="{cr}" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="-2.2" cy="-0.5" r="2.4" fill="{spec}" stroke="none" opacity=".96"/>'
            # Ornate triple hanging gold-and-ivory pearl bell drops
            f'<circle cx="-12" cy="28" r="5.0" fill="{bl}" stroke="{INK}" stroke-width="2.4"/>'
            f'<circle cx="0" cy="35" r="6.4" fill="{bz}" stroke="{INK}" stroke-width="2.6"/>'
            f'<circle cx="0" cy="35" r="2.8" fill="{cr}" stroke="none"/>'
            f'<circle cx="0" cy="43" r="3.4" fill="#faf2dc" stroke="{INK}" stroke-width="1.8"/>'
            f'<circle cx="12" cy="28" r="5.0" fill="{bl}" stroke="{INK}" stroke-width="2.4"/>'
            f'<path d="M-14 -12 Q0 -19 14 -12" fill="none" stroke="{spec}" stroke-width="2.8" opacity=".92" stroke-linecap="round"/>'
            f'</g>'
        )

    if vw == "side":
        hm = F._head_metrics_side()
        ex, ey = hm["ear_x"] - 1.5, hm["ear_y"] + 40.0
        F.add("face", _flip(F, _makara_ear(ex, ey, 1.06)))
        return
    if vw == "three_quarter":
        # Single earlobe-anchored heavy gold Makara-Kundala on the visible near ear
        F.add("face", _flip(F, _makara_ear(430.0, 804.0, 1.06)))
        return
    F.add("face", _makara_ear(428.0, 804.0, 1.02, False) + _makara_ear(652.0, 804.0, 1.02, True))


def _cape(F, col, trim=None, wf=1.0):
    """Billowing royal Asura uttariya battle cape with dynamic wind-swept S-curve hem, layered inner shadow lining, woven zari diamond trim & shoulder-clasp brooch across all 3 views."""
    vw = getattr(F, "view", "front")
    dk = mix(col, "#221638", .40)
    lining = mix(col, "#1e1428", .54)
    rim = mix(col, "#f2d8a4", .44)
    t_col = trim or "#e3b868"
    t_hi = mix(t_col, "#faf0d4", .44)
    if vw == "side":
        tr = (f'<path d="M242 1618 Q366 1696 508 1638" fill="none" stroke="{t_col}" stroke-width="11.5" opacity=".96" stroke-linecap="round"/>'
              f'<path d="M250 1606 Q366 1680 502 1624" fill="none" stroke="{t_hi}" stroke-width="4.4" opacity=".90" stroke-linecap="round"/>'
              + "".join(f'<polygon points="{284 + i * 48},{1638 + (16 if i in (1, 2) else 4)} {292 + i * 48},{1646 + (16 if i in (1, 2) else 4)} {284 + i * 48},{1654 + (16 if i in (1, 2) else 4)} {276 + i * 48},{1646 + (16 if i in (1, 2) else 4)}" fill="{t_hi}" stroke="{INK}" stroke-width="2.0"/>' for i in range(4)))
        svg = (
            # Inner billowing lining layer peeking cleanly behind wind-swept outer fold
            f'<path d="M472 936 Q378 1190 326 1648 Q420 1700 512 1640 Q482 1344 494 1140 Z" fill="{lining}" stroke="{INK}" stroke-width="6.8"/>'
            # Sweeping wind-billowed S-curve outer uttariya battle cape
            f'<path d="M476 924 Q332 1148 236 1620 Q366 1704 510 1642 Q466 1340 486 1136 Q464 1026 476 924 Z" fill="{col}" stroke-width="7.8"/>'
            f'<path d="M466 938 Q336 1160 248 1606" fill="none" stroke="{rim}" stroke-width="5.4" opacity=".62" stroke-linecap="round"/>'
            f'<path d="M438 1004 Q350 1272 308 1598 M456 1094 Q404 1344 398 1624 M474 1180 Q446 1390 458 1626" fill="none" stroke="{dk}" stroke-width="5.6" opacity=".70" stroke-linecap="round"/>'
            f'{tr}'
            f'<circle cx="242" cy="1628" r="7.4" fill="{t_hi}" stroke="{INK}" stroke-width="2.6"/>'
        )
        F.add("back", _flip(F, svg))
        return
    if vw == "three_quarter":
        tr = (f'<path d="M304 1626 Q518 1692 716 1624" fill="none" stroke="{t_col}" stroke-width="11.5" opacity=".96" stroke-linecap="round"/>'
              f'<path d="M312 1614 Q518 1678 710 1612" fill="none" stroke="{t_hi}" stroke-width="4.4" opacity=".90" stroke-linecap="round"/>'
              + "".join(f'<polygon points="{358 + i * 64},1644 {366 + i * 64},1652 {358 + i * 64},1660 {350 + i * 64},1652" fill="{t_hi}" stroke="{INK}" stroke-width="2.0"/>' for i in range(6)))
        svg = (
            # Inner billowing shadow lining peeking at flared hem edges
            f'<path d="M406 936 Q288 1204 320 1648 Q518 1708 704 1646 Q726 1204 636 936 Z" fill="{lining}" stroke="{INK}" stroke-width="6.6"/>'
            # Billowing outer wind-swept battle cape silhouette with layered folds
            f'<path d="M402 926 Q278 1196 300 1638 Q518 1702 720 1636 Q734 1196 640 926 Z" fill="{col}" stroke-width="8.0"/>'
            f'<path d="M408 940 Q294 1198 312 1620 M636 940 Q720 1198 708 1618" fill="none" stroke="{rim}" stroke-width="5.0" opacity=".60" stroke-linecap="round"/>'
            f'<path d="M446 994 Q398 1298 408 1614 M596 994 Q634 1298 622 1612 M518 1020 Q512 1320 516 1636" fill="none" stroke="{dk}" stroke-width="5.8" opacity=".68" stroke-linecap="round"/>'
            f'{tr}'
            f'<circle cx="304" cy="1638" r="7.4" fill="{t_hi}" stroke="{INK}" stroke-width="2.6"/>'
            f'<circle cx="716" cy="1636" r="6.8" fill="{t_hi}" stroke="{INK}" stroke-width="2.6"/>'
        )
        F.add("back", _flip(F, _wrap_x(svg, 532.0, max(1.0, wf))))
        return
    tr = (f'<path d="M348 1630 Q540 1686 732 1630" fill="none" stroke="{t_col}" stroke-width="11.5" opacity=".96" stroke-linecap="round"/>'
          f'<path d="M354 1618 Q540 1672 726 1618" fill="none" stroke="{t_hi}" stroke-width="4.4" opacity=".90" stroke-linecap="round"/>')
    front_svg = (f'<path d="M416 928 Q314 1198 344 1642 Q540 1698 736 1642 Q766 1198 664 928 Z" fill="{col}" stroke-width="8"/>'
                 f'<path d="M422 940 Q328 1198 354 1626 M658 940 Q752 1198 726 1626" fill="none" stroke="{rim}" stroke-width="4.8" opacity=".56"/>'
                 f'<path d="M466 998 Q432 1300 442 1610 M614 998 Q648 1300 638 1610" fill="none" stroke="{dk}" stroke-width="6" opacity=".66"/>{tr}')
    F.add("back", _wrap_x(front_svg, 540.0, max(1.0, wf)))


def _crown(F, gold="#e8c05c"):   # royal spiked crown above the helm band
    vw = getattr(F, "view", "front")
    raw = (f'<path d="M452 520 L458 450 L492 490 L520 424 L540 480 L560 424 L588 490 L622 450 L628 520 Z" fill="{gold}" stroke-width="7"/>'
           '<circle cx="540" cy="468" r="10" fill="#c0392b" stroke-width="4"/><circle cx="496" cy="494" r="7" fill="#2f8f6a" stroke-width="3"/><circle cx="584" cy="494" r="7" fill="#4a6fa8" stroke-width="3"/>')
    if vw == "side":
        F.add("headwear", _flip(F, f'<g transform="translate(524 0) scale(.82 1) translate(-540 0)">{raw}</g>'))
    elif vw == "three_quarter":
        F.add("headwear", _flip(F, f'<g transform="translate(546 0) scale(.92 1) translate(-540 0)">{raw}</g>'))
    else:
        F.add("headwear", raw)


def _register_armor_grads(F, armor):
    """Register unique per-figure bronze/iron bevel gradients in F.defs (zero duplicate SVG IDs)."""
    bz, bd, bl = armor["bz"], armor["bd"], armor["bl"]
    g_body = f"{F.uid}_arm_body"
    g_yoke = f"{F.uid}_arm_yoke"
    g_paul = f"{F.uid}_arm_paul"
    existing = "".join(F.defs)
    if f'id="{g_body}"' not in existing:
        top_c = mix(bz, bl, 0.30)
        bot_c = mix(bz, bd, 0.36)
        F.defs.append(
            f'<linearGradient id="{g_body}" x1="0" y1="0" x2="0.18" y2="1">'
            f'<stop offset="0%" stop-color="{top_c}"/>'
            f'<stop offset="48%" stop-color="{bz}"/>'
            f'<stop offset="100%" stop-color="{bot_c}"/>'
            f'</linearGradient>'
        )
    if f'id="{g_yoke}"' not in existing:
        F.defs.append(
            f'<linearGradient id="{g_yoke}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0%" stop-color="{mix(bz, bl, 0.50)}"/>'
            f'<stop offset="65%" stop-color="{mix(bz, bl, 0.24)}"/>'
            f'<stop offset="100%" stop-color="{bz}"/>'
            f'</linearGradient>'
        )
    if f'id="{g_paul}"' not in existing:
        F.defs.append(
            f'<linearGradient id="{g_paul}" x1="0.1" y1="0" x2="0.85" y2="1">'
            f'<stop offset="0%" stop-color="{mix(bz, bl, 0.44)}"/>'
            f'<stop offset="52%" stop-color="{bz}"/>'
            f'<stop offset="100%" stop-color="{mix(bz, bd, 0.36)}"/>'
            f'</linearGradient>'
        )
    return g_body, g_yoke, g_paul


def _rivets(pts, col, r=4.5):
    return "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" stroke-width="2.8"/>' for x, y in pts)


def _asura_forehead_tilak(F, style="royal_tilak", armor=None):
    """Authentic perspective-wrapped forehead tripundra (Shaivite) or fierce royal crimson-gold Asura tilak contoured tightly around front, 3/4, and side forehead curvature."""
    vw = getattr(F, "view", "front")
    cr = (armor or {}).get("crest", "#c83b24")
    bl = (armor or {}).get("bl", "#f2d68a")
    if style == "tripundra":
        if vw == "side":
            hm = F._head_metrics_side()
            gx, ey = hm["glab_x"], hm["eye_y"]
            svg = (
                # Perspective-wrapped ash tripundra sweeping backward from curved frontal brow plane
                f'<g stroke="{INK}" stroke-width="7.8" fill="none" opacity="0.58" stroke-linecap="round">'
                f'<path d="M{gx - 42:.1f} {ey - 57:.1f} Q{gx - 12:.1f} {ey - 53:.1f} {gx + 7:.1f} {ey - 56:.1f}"/>'
                f'<path d="M{gx - 44:.1f} {ey - 45:.1f} Q{gx - 12:.1f} {ey - 41:.1f} {gx + 8:.1f} {ey - 44:.1f}"/>'
                f'<path d="M{gx - 40:.1f} {ey - 33:.1f} Q{gx - 12:.1f} {ey - 29:.1f} {gx + 7:.1f} {ey - 32:.1f}"/></g>'
                f'<g stroke="#f2ead6" stroke-width="5.2" fill="none" opacity="0.97" stroke-linecap="round">'
                f'<path d="M{gx - 42:.1f} {ey - 57:.1f} Q{gx - 12:.1f} {ey - 53:.1f} {gx + 7:.1f} {ey - 56:.1f}"/>'
                f'<path d="M{gx - 44:.1f} {ey - 45:.1f} Q{gx - 12:.1f} {ey - 41:.1f} {gx + 8:.1f} {ey - 44:.1f}"/>'
                f'<path d="M{gx - 40:.1f} {ey - 33:.1f} Q{gx - 12:.1f} {ey - 29:.1f} {gx + 7:.1f} {ey - 32:.1f}"/></g>'
                # Horizontally foreshortened crimson bindu hugging the frontal brow edge
                f'<ellipse cx="{gx + 2.5:.1f}" cy="{ey - 44:.1f}" rx="4.8" ry="8.0" fill="#c83b24" stroke="{INK}" stroke-width="2.4"/>'
                f'<circle cx="{gx + 1.0:.1f}" cy="{ey - 46.5:.1f}" r="2.0" fill="#faf2dc" stroke="none" opacity=".94"/>'
            )
            F.add("face", _flip(F, svg))
            return
        if vw == "three_quarter":
            svg = (
                # Perspective-wrapped 3/4 ash tripundra: wider near-temple sweep tapering sharply around far brow curvature
                f'<g stroke="{INK}" stroke-width="9.0" fill="none" opacity="0.58" stroke-linecap="round">'
                '<path d="M496 657 Q562 670 616 651"/>'
                '<path d="M492 671 Q562 684 618 665"/>'
                '<path d="M497 685 Q562 698 614 679"/></g>'
                '<g stroke="#f2ead6" stroke-width="6.0" fill="none" opacity="0.97" stroke-linecap="round">'
                '<path d="M496 657 Q562 670 616 651"/>'
                '<path d="M492 671 Q562 684 618 665"/>'
                '<path d="M497 685 Q562 698 614 679"/></g>'
                f'<ellipse cx="564" cy="672" rx="7.2" ry="8.4" fill="#c83b24" stroke="{INK}" stroke-width="2.8"/>'
                f'<circle cx="561.5" cy="669.5" r="2.6" fill="#faf2dc" stroke="none" opacity=".94"/>'
            )
            F.add("face", _flip(F, svg))
            return
        F.add("face",
              f'<g stroke="{INK}" stroke-width="9.2" fill="none" opacity="0.56" stroke-linecap="round">'
              '<path d="M494 648 Q540 658 586 648"/>'
              '<path d="M490 662 Q540 672 590 662"/>'
              '<path d="M494 676 Q540 686 586 676"/></g>'
              '<g stroke="#f2ead6" stroke-width="6.4" fill="none" opacity="0.96" stroke-linecap="round">'
              '<path d="M494 648 Q540 658 586 648"/>'
              '<path d="M490 662 Q540 672 590 662"/>'
              '<path d="M494 676 Q540 686 586 676"/></g>'
              f'<circle cx="540" cy="664" r="8.4" fill="#c83b24" stroke="{INK}" stroke-width="2.8"/>'
              f'<circle cx="537.5" cy="661.5" r="2.7" fill="#faf2dc" stroke="none" opacity=".94"/>')
        return

    # Fierce royal Asura flame/spear tilak with perspective-wrapped gold crescent base
    if vw == "side":
        hm = F._head_metrics_side()
        gx, ey = hm["glab_x"], hm["eye_y"]
        svg = (
            f'<path d="M{gx - 15:.1f} {ey - 28:.1f} Q{gx - 1:.1f} {ey - 17:.1f} {gx + 8:.1f} {ey - 26:.1f}" fill="none" stroke="{INK}" stroke-width="5.6" stroke-linecap="round"/>'
            f'<path d="M{gx - 15:.1f} {ey - 28:.1f} Q{gx - 1:.1f} {ey - 17:.1f} {gx + 8:.1f} {ey - 26:.1f}" fill="none" stroke="{bl}" stroke-width="3.4" stroke-linecap="round"/>'
            f'<path d="M{gx + 1:.1f} {ey - 20:.1f} Q{gx + 9:.1f} {ey - 44:.1f} {gx + 2:.1f} {ey - 66:.1f} '
            f'Q{gx - 8:.1f} {ey - 44:.1f} {gx + 1:.1f} {ey - 20:.1f} Z" fill="#c83b24" stroke="{INK}" stroke-width="2.6"/>'
            f'<path d="M{gx + 1:.1f} {ey - 27:.1f} L{gx + 1.5:.1f} {ey - 55:.1f}" stroke="{bl}" stroke-width="2.6" stroke-linecap="round"/>'
            f'<ellipse cx="{gx + 1:.1f}" cy="{ey - 25:.1f}" rx="3.8" ry="4.8" fill="{bl}" stroke="{INK}" stroke-width="2.0"/>'
            f'<circle cx="{gx:.1f}" cy="{ey - 26.5:.1f}" r="1.5" fill="#faf2dc" stroke="none" opacity=".92"/>'
        )
        F.add("face", _flip(F, svg))
        return
    if vw == "three_quarter":
        svg = (
            f'<path d="M542 692 Q564 708 584 690" fill="none" stroke="{INK}" stroke-width="6.4" stroke-linecap="round"/>'
            f'<path d="M542 692 Q564 708 584 690" fill="none" stroke="{bl}" stroke-width="3.8" stroke-linecap="round"/>'
            f'<path d="M564 704 Q549 678 565 644 Q579 678 564 704 Z" fill="#c83b24" stroke="{INK}" stroke-width="3.0"/>'
            f'<path d="M564 696 L565 656" stroke="{bl}" stroke-width="2.8" stroke-linecap="round"/>'
            f'<ellipse cx="564" cy="688" rx="4.8" ry="5.4" fill="{bl}" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="562.5" cy="686.5" r="1.8" fill="#faf2dc" stroke="none" opacity=".92"/>'
        )
        F.add("face", _flip(F, svg))
        return
    F.add("face",
          f'<path d="M540 702 Q524 676 540 642 Q556 676 540 702 Z" fill="#c83b24" stroke="{INK}" stroke-width="3.0"/>'
          f'<path d="M520 690 Q540 706 560 690" fill="none" stroke="{bl}" stroke-width="4.0" stroke-linecap="round"/>'
          f'<path d="M540 694 V654" stroke="{bl}" stroke-width="2.8" stroke-linecap="round"/>'
          f'<circle cx="540" cy="686" r="5.4" fill="{bl}" stroke="{INK}" stroke-width="2.2"/>')


def _ravana_tripundra(F):
    """Shaivite forehead tripundra + crimson bindu on Ravana's main head across front, 3/4, and side views."""
    return _asura_forehead_tilak(F, style="tripundra")


def _darken_luminance(hex_col, frac):
    """Darken a hex color's luminance by `frac` (e.g. 0.06 per depth ring), staying within warm-crayon gamut."""
    s = str(hex_col or "#7c4e36").strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6:
        return hex_col
    r = int(s[0:2], 16)
    g = int(s[2:4], 16)
    b = int(s[4:6], 16)
    k = max(0.35, min(1.0, 1.0 - float(frac)))
    # Slight warm-plum shadow shift while guaranteeing exact >= frac luminance reduction
    rr = max(32, min(250, int(round(r * k))))
    gg = max(20, min(244, int(round(g * k * 0.98))))
    bb = max(34, min(236, int(round(b * k * 1.01))))
    return f"#{rr:02x}{gg:02x}{bb:02x}"


def _mini_ravana_head(cx, cy, sc, tilt, skin_col, armor, vw="front", depth=0.25, stem_len=310,
                      fan_idx=0, fan_yaw_deg=0.0, depth_ring=None, closed_eyes=False):
    """Render one torso-locked secondary Ravana head with progressive angle-based foreshortening,
    6%/ring depth luminance step-down, ink opacity falloff, directional inter-head occlusion shadow,
    and metallic cel highlights/shadow planes on the kirita crown."""
    bz, bd, bl, cr, crl = armor["bz"], armor["bd"], armor["bl"], armor["crest"], armor["crest_l"]
    if depth_ring is None:
        depth_ring = max(1, min(4, abs(int(fan_idx)) if fan_idx else int(round(max(1.0, depth * 5.0)))))
    ring = max(1, min(4, int(depth_ring)))
    # 6% luminance drop per depth ring (ring 1=-6%, 2=-12%, 3=-18%, 4=-24%)
    lum_drop = 0.06 * ring
    sk = _darken_luminance(skin_col, lum_drop)
    sk_hi = _darken_luminance(mix(skin_col, "#e8c89e", 0.24), lum_drop)
    sk_sh = _darken_luminance(mix(skin_col, "#241428", 0.26), lum_drop * 0.5)
    c_gold = _darken_luminance(bz, lum_drop)
    c_hi = _darken_luminance(mix(bl, "#faf0d4", 0.30), lum_drop * 0.75)
    c_dk = _darken_luminance(bd, lum_drop * 0.85)
    c_cel_hi = _darken_luminance("#fff4c4", lum_drop * 0.65)
    c_cel_sh = _darken_luminance("#7c4a12", lum_drop * 0.55)
    ink_op = round(max(0.68, 0.90 - 0.073 * (ring - 1)), 3)
    occ_op = round(min(0.34, 0.24 + 0.025 * ring), 3)
    sl = int(stem_len)

    # Progressive perspective yaw: shift facial centerline by sin(yaw)*34px & compress far cheek/ear by cos(yaw)
    yaw_rad = math.radians(float(fan_yaw_deg))
    sx_f = math.sin(yaw_rad) * 34.0
    far_comp = max(0.38, math.cos(yaw_rad))
    sgn_y = 1 if fan_yaw_deg > 1.0 else (-1 if fan_yaw_deg < -1.0 else 0)

    if vw == "side":
        # Side-profile secondary head fanned cleanly along the rear parabolic collar-arc
        body = (
            f'<path d="M-40 70 L-54 {sl} L46 {sl} L32 70 Z" fill="{sk_sh}" stroke="{INK}" stroke-width="7.0" stroke-opacity="{ink_op}"/>'
            f'<path d="M-44 98 Q-4 118 36 98 L40 126 Q-4 146 -48 126 Z" fill="{c_gold}" stroke="{INK}" stroke-width="5.0" stroke-opacity="{ink_op}"/>'
            f'<path d="M-40 108 Q-4 126 32 108" fill="none" stroke="{c_cel_hi}" stroke-width="3.6" opacity=".88"/>'
            f'<path d="M-66 -32 C-72 -98 -22 -136 30 -126 C72 -118 86 -72 82 -26 L94 4 L80 18 L82 48 Q74 88 22 96 Q-46 98 -64 46 Z" '
            f'fill="{sk}" stroke="{INK}" stroke-width="7.8" stroke-opacity="{ink_op}"/>'
            f'<path d="M-54 -40 C-54 -94 -16 -122 28 -114" fill="none" stroke="{sk_hi}" stroke-width="4.4" opacity=".48"/>'
            f'<ellipse cx="-24" cy="14" rx="14" ry="22" fill="{sk}" stroke="{INK}" stroke-width="5.2" stroke-opacity="{ink_op}"/>'
            f'<circle cx="-24" cy="42" r="13" fill="{c_gold}" stroke="{INK}" stroke-width="3.8" stroke-opacity="{ink_op}"/>'
            f'<circle cx="-24" cy="42" r="5.5" fill="{cr}" stroke="none"/>'
            f'<path d="M14 -40 Q52 -34 82 -14 L77 -2 Q50 -16 14 -26 Z" fill="#1c1418" stroke="{INK}" stroke-width="3.8" stroke-opacity="{ink_op}"/>'
            + (f'<path d="M38 -5 Q52 4 66 -5" fill="none" stroke="{INK}" stroke-width="4.2" stroke-linecap="round" stroke-opacity="{ink_op}"/>' if closed_eyes else (
            f'<ellipse cx="52" cy="-5" rx="14" ry="8.5" fill="#faf2dc" stroke="{INK}" stroke-width="3.4" stroke-opacity="{ink_op}"/>'
            f'<circle cx="56" cy="-5" r="6.2" fill="#e47422" stroke="#c83b24" stroke-width="1.6"/>'
            f'<circle cx="57" cy="-5" r="3.0" fill="#241428" stroke="none"/>'
            f'<circle cx="59" cy="-7.5" r="2.0" fill="#faf2dc" stroke="none"/>')) +
            f'<path d="M34 -62 H75 M32 -52 H76 M34 -42 H75" stroke="#f2ead6" stroke-width="4.6" opacity=".90" stroke-linecap="round"/>'
            f'<circle cx="68" cy="-52" r="5.4" fill="#c83b24" stroke="{INK}" stroke-width="1.8" stroke-opacity="{ink_op}"/>'
            f'<path d="M82 34 Q52 22 20 40 Q0 54 -14 34 Q-10 18 10 22 Q24 38 48 28 Q68 18 84 28 Z" fill="#1c1418" stroke="{INK}" stroke-width="4.2" stroke-opacity="{ink_op}"/>'
            f'<path d="M60 60 Q80 44 86 16 Q70 36 50 58 Z" fill="#faf2dc" stroke="{INK}" stroke-width="3.8" stroke-opacity="{ink_op}"/>'
            # Directional inter-head occlusion shadow on front/right edge cast by closer inner head
            f'<path d="M36 -120 Q84 -86 84 12 Q80 76 30 94 Q60 44 58 -24 Q58 -82 36 -120 Z" fill="#241428" stroke="none" opacity="{occ_op}"/>'
            # Flush-seated golden kirita crown with metallic cel highlight wedge (#fff4c4) & cel shadow plane (#7c4a12)
            f'<path d="M-78 -62 L-56 -226 Q2 -272 18 -280 Q34 -272 64 -222 L82 -64 Q4 -90 -78 -62 Z" fill="{c_gold}" stroke="{INK}" stroke-width="7.8" stroke-opacity="{ink_op}"/>'
            f'<path d="M18 -276 Q34 -268 62 -220 L78 -66 Q44 -78 24 -76 L26 -248 Z" fill="{c_cel_sh}" stroke="none" opacity=".70"/>'
            f'<path d="M-64 -74 L-48 -216 Q-26 -246 -8 -258 L-28 -78 Z" fill="{c_cel_hi}" stroke="none" opacity=".82"/>'
            f'<path d="M-80 -64 Q4 -94 84 -64 L86 -36 Q4 -66 -82 -36 Z" fill="{c_dk}" stroke="{INK}" stroke-width="5.8" stroke-opacity="{ink_op}"/>'
            f'<path d="M-74 -50 Q4 -78 78 -50" fill="none" stroke="{c_cel_hi}" stroke-width="4.2" opacity=".90"/>'
            f'<path d="M-58 -126 Q6 -148 68 -126 M-48 -178 Q8 -196 58 -178" fill="none" stroke="{c_hi}" stroke-width="5.2" opacity=".88"/>'
            f'<circle cx="14" cy="-280" r="14.5" fill="{c_hi}" stroke="{INK}" stroke-width="4.8" stroke-opacity="{ink_op}"/>'
            f'<circle cx="58" cy="-56" r="9.5" fill="{cr}" stroke="{INK}" stroke-width="3.2" stroke-opacity="{ink_op}"/>'
            f'<circle cx="14" cy="-152" r="9.5" fill="#1e8a5c" stroke="{INK}" stroke-width="3.2" stroke-opacity="{ink_op}"/>'
        )
    else:
        # Perspective-foreshortened head: compress far side by cos(yaw) and shift facial centerline by sin(yaw)*34
        if sgn_y < 0:
            # Turning left: left cheek is far (compressed), right cheek is near
            lx = -78.0 * far_comp
            rx = 78.0
            ear_l_rx = 14.0 * far_comp
            ear_r_rx = 14.0
            show_ear_l = abs(fan_yaw_deg) < 42.0
            show_ear_r = True
            eye_l_rx = 15.0 * max(0.55, far_comp)
            eye_r_rx = 15.0
            eye_l_x = sx_f - 32.0 * max(0.58, far_comp)
            eye_r_x = sx_f + 32.0
        elif sgn_y > 0:
            # Turning right: right cheek is far (compressed), left cheek is near
            lx = -78.0
            rx = 78.0 * far_comp
            ear_l_rx = 14.0
            ear_r_rx = 14.0 * far_comp
            show_ear_l = True
            show_ear_r = abs(fan_yaw_deg) < 42.0
            eye_l_rx = 15.0
            eye_r_rx = 15.0 * max(0.55, far_comp)
            eye_l_x = sx_f - 32.0
            eye_r_x = sx_f + 32.0 * max(0.58, far_comp)
        else:
            lx, rx = -78.0, 78.0
            ear_l_rx = ear_r_rx = 14.0
            show_ear_l = show_ear_r = True
            eye_l_rx = eye_r_rx = 15.0
            eye_l_x, eye_r_x = -34.0, 34.0

        jaw_l = lx * 0.56
        jaw_r = rx * 0.56
        cx_c = sx_f * 0.45  # crown apex shifts subtly with yaw

        ears_svg = ""
        if show_ear_l:
            ears_svg += (
                f'<ellipse cx="{lx - 3:.1f}" cy="8" rx="{ear_l_rx:.1f}" ry="22" fill="{sk}" stroke="{INK}" stroke-width="5.2" stroke-opacity="{ink_op}"/>'
                f'<circle cx="{lx - 3:.1f}" cy="38" r="{12.5 * max(0.65, ear_l_rx / 14.0):.1f}" fill="{c_gold}" stroke="{INK}" stroke-width="3.8" stroke-opacity="{ink_op}"/>'
                f'<circle cx="{lx - 3:.1f}" cy="38" r="5.0" fill="{cr}" stroke="none"/>'
            )
        if show_ear_r:
            ears_svg += (
                f'<ellipse cx="{rx + 3:.1f}" cy="8" rx="{ear_r_rx:.1f}" ry="22" fill="{sk}" stroke="{INK}" stroke-width="5.2" stroke-opacity="{ink_op}"/>'
                f'<circle cx="{rx + 3:.1f}" cy="38" r="{12.5 * max(0.65, ear_r_rx / 14.0):.1f}" fill="{c_gold}" stroke="{INK}" stroke-width="3.8" stroke-opacity="{ink_op}"/>'
                f'<circle cx="{rx + 3:.1f}" cy="38" r="5.0" fill="{cr}" stroke="none"/>'
            )

        # Directional inter-head occlusion shadow cast by the adjacent inner head onto this head's inner-facing cheek & crown
        if fan_idx < 0:
            # Left fan head: inner neighbor is on the RIGHT (+x)
            occ_svg = (
                f'<path d="M{rx * 0.35:.1f} -124 Q{rx + 4:.1f} -96 {rx:.1f} -32 Q{rx + 2:.1f} 52 {jaw_r:.1f} 88 '
                f'Q{rx * 0.28:.1f} 54 {rx * 0.25:.1f} -26 Z" fill="#241428" stroke="none" opacity="{occ_op}"/>'
            )
            crown_occ = (
                f'<path d="M{cx_c + 10:.1f} -256 L{rx * 0.78:.1f} -222 L{rx + 5:.1f} -62 Q{rx * 0.4:.1f} -76 {cx_c + 12:.1f} -76 Z" '
                f'fill="#241428" stroke="none" opacity="{occ_op * 0.9:.3f}"/>'
            )
        elif fan_idx > 0:
            # Right fan head: inner neighbor is on the LEFT (-x)
            occ_svg = (
                f'<path d="M{lx * 0.35:.1f} -124 Q{lx - 4:.1f} -96 {lx:.1f} -32 Q{lx - 2:.1f} 52 {jaw_l:.1f} 88 '
                f'Q{lx * 0.28:.1f} 54 {lx * 0.25:.1f} -26 Z" fill="#241428" stroke="none" opacity="{occ_op}"/>'
            )
            crown_occ = (
                f'<path d="M{cx_c - 10:.1f} -256 L{lx * 0.78:.1f} -222 L{lx - 5:.1f} -62 Q{lx * 0.4:.1f} -76 {cx_c - 12:.1f} -76 Z" '
                f'fill="#241428" stroke="none" opacity="{occ_op * 0.9:.3f}"/>'
            )
        else:
            # Rear-crown apex: soft crescent occlusion along lower jaw from hero crown in front
            occ_svg = f'<path d="M-58 46 Q0 82 58 46 Q40 96 0 104 Q-40 96 -58 46 Z" fill="#241428" stroke="none" opacity="{occ_op}"/>'
            crown_occ = ""

        # Neck stem + riveted collar + head + foreshortened features + cel-shaded kirita crown
        body = (
            f'<path d="M-40 72 L-54 {sl} L54 {sl} L40 72 Z" fill="{sk_sh}" stroke="{INK}" stroke-width="7.0" stroke-opacity="{ink_op}"/>'
            f'<path d="M-46 100 Q0 122 46 100 L50 128 Q0 150 -50 128 Z" fill="{c_gold}" stroke="{INK}" stroke-width="5.2" stroke-opacity="{ink_op}"/>'
            f'<path d="M-42 112 Q0 130 42 112" fill="none" stroke="{c_cel_hi}" stroke-width="3.6" opacity=".88"/>'
            f'<path d="M{lx:.1f} -34 Q{lx - 4:.1f} -124 {sx_f * 0.3:.1f} -132 Q{rx + 4:.1f} -124 {rx:.1f} -34 '
            f'Q{rx + 4:.1f} 54 {jaw_r:.1f} 88 Q{sx_f * 0.4:.1f} 104 {jaw_l:.1f} 88 Q{lx - 4:.1f} 54 {lx:.1f} -34 Z" '
            f'fill="{sk}" stroke="{INK}" stroke-width="7.8" stroke-opacity="{ink_op}"/>'
            + ears_svg +
            # Fierce angled V-brows & glowing amber-vermilion eyes shifted by sin(yaw)*34px
            f'<path d="M{eye_l_x - eye_l_rx * 1.9:.1f} -38 Q{eye_l_x:.1f} -30 {sx_f - 7:.1f} -10 L{sx_f - 12:.1f} 2 Q{eye_l_x:.1f} -14 {eye_l_x - eye_l_rx * 2.0:.1f} -24 Z '
            f'M{eye_r_x + eye_r_rx * 1.9:.1f} -38 Q{eye_r_x:.1f} -30 {sx_f + 7:.1f} -10 L{sx_f + 12:.1f} 2 Q{eye_r_x:.1f} -14 {eye_r_x + eye_r_rx * 2.0:.1f} -24 Z" '
            f'fill="#1c1418" stroke="{INK}" stroke-width="3.6" stroke-opacity="{ink_op}"/>'
            + (f'<path d="M{eye_l_x - eye_l_rx:.1f} -4 Q{eye_l_x:.1f} 5 {eye_l_x + eye_l_rx:.1f} -4 M{eye_r_x - eye_r_rx:.1f} -4 Q{eye_r_x:.1f} 5 {eye_r_x + eye_r_rx:.1f} -4" fill="none" stroke="{INK}" stroke-width="4.2" stroke-linecap="round" stroke-opacity="{ink_op}"/>' if closed_eyes else (
            f'<ellipse cx="{eye_l_x:.1f}" cy="-4" rx="{eye_l_rx:.1f}" ry="9" fill="#faf2dc" stroke="{INK}" stroke-width="3.4" stroke-opacity="{ink_op}"/>'
            f'<ellipse cx="{eye_r_x:.1f}" cy="-4" rx="{eye_r_rx:.1f}" ry="9" fill="#faf2dc" stroke="{INK}" stroke-width="3.4" stroke-opacity="{ink_op}"/>'
            f'<circle cx="{eye_l_x + 2:.1f}" cy="-4" r="{6.2 * max(0.7, eye_l_rx / 15.0):.1f}" fill="#e47422" stroke="#c83b24" stroke-width="1.5"/>'
            f'<circle cx="{eye_l_x + 2:.1f}" cy="-4" r="2.8" fill="#241428" stroke="none"/><circle cx="{eye_l_x + 3.5:.1f}" cy="-6.5" r="1.9" fill="#faf2dc" stroke="none"/>'
            f'<circle cx="{eye_r_x - 2:.1f}" cy="-4" r="{6.2 * max(0.7, eye_r_rx / 15.0):.1f}" fill="#e47422" stroke="#c83b24" stroke-width="1.5"/>'
            f'<circle cx="{eye_r_x - 2:.1f}" cy="-4" r="2.8" fill="#241428" stroke="none"/><circle cx="{eye_r_x - 0.5:.1f}" cy="-6.5" r="1.9" fill="#faf2dc" stroke="none"/>')) +
            # Crisp Shaivite tripundra & crimson bindu shifted with yaw
            f'<path d="M{sx_f - 36 * far_comp:.1f} -60 Q{sx_f:.1f} -54 {sx_f + 36 * far_comp:.1f} -60 '
            f'M{sx_f - 38 * far_comp:.1f} -50 Q{sx_f:.1f} -44 {sx_f + 38 * far_comp:.1f} -50 '
            f'M{sx_f - 36 * far_comp:.1f} -40 Q{sx_f:.1f} -34 {sx_f + 36 * far_comp:.1f} -40" '
            f'stroke="#f2ead6" stroke-width="4.6" fill="none" opacity=".92" stroke-linecap="round"/>'
            f'<circle cx="{sx_f:.1f}" cy="-50" r="5.6" fill="#c83b24" stroke="{INK}" stroke-width="1.8" stroke-opacity="{ink_op}"/>'
            # Nose, bared mouth, royal handlebar mustache & twin ivory fangs
            f'<path d="M{sx_f:.1f} -8 L{sx_f - 9:.1f} 24 Q{sx_f:.1f} 30 {sx_f + 9:.1f} 24 Z" fill="{sk_sh}" stroke="{INK}" stroke-width="3.0" stroke-opacity="{ink_op}"/>'
            f'<path d="M{sx_f - 28 * far_comp:.1f} 46 Q{sx_f:.1f} 62 {sx_f + 28 * far_comp:.1f} 46 Q{sx_f + 22 * far_comp:.1f} 68 {sx_f:.1f} 70 Q{sx_f - 22 * far_comp:.1f} 68 {sx_f - 28 * far_comp:.1f} 46 Z" '
            f'fill="#5a1e28" stroke="{INK}" stroke-width="3.8" stroke-opacity="{ink_op}"/>'
            f'<path d="M{sx_f:.1f} 36 Q{sx_f - 26 * far_comp:.1f} 24 {sx_f - 54 * far_comp:.1f} 44 Q{sx_f - 70 * far_comp:.1f} 54 {sx_f - 78 * far_comp:.1f} 36 '
            f'Q{sx_f - 74 * far_comp:.1f} 20 {sx_f - 58 * far_comp:.1f} 24 Q{sx_f - 44 * far_comp:.1f} 38 {sx_f - 22 * far_comp:.1f} 26 '
            f'Q{sx_f - 8:.1f} 22 {sx_f:.1f} 28 Q{sx_f + 8:.1f} 22 {sx_f + 22 * far_comp:.1f} 26 Q{sx_f + 44 * far_comp:.1f} 38 {sx_f + 58 * far_comp:.1f} 24 '
            f'Q{sx_f + 74 * far_comp:.1f} 20 {sx_f + 78 * far_comp:.1f} 36 Q{sx_f + 70 * far_comp:.1f} 54 {sx_f + 54 * far_comp:.1f} 44 Q{sx_f + 26 * far_comp:.1f} 24 {sx_f:.1f} 36 Z" '
            f'fill="#1c1418" stroke="{INK}" stroke-width="4.2" stroke-opacity="{ink_op}"/>'
            f'<path d="M{sx_f - 30 * far_comp:.1f} 68 Q{sx_f - 44 * far_comp:.1f} 48 {sx_f - 40 * far_comp:.1f} 20 Q{sx_f - 26 * far_comp:.1f} 40 {sx_f - 18 * far_comp:.1f} 64 Z '
            f'M{sx_f + 30 * far_comp:.1f} 68 Q{sx_f + 44 * far_comp:.1f} 48 {sx_f + 40 * far_comp:.1f} 20 Q{sx_f + 26 * far_comp:.1f} 40 {sx_f + 18 * far_comp:.1f} 64 Z" '
            f'fill="#faf2dc" stroke="{INK}" stroke-width="3.8" stroke-opacity="{ink_op}"/>'
            + occ_svg +
            # Flush-seated towering golden kirita crown with metallic cel highlight wedge (#fff4c4) & shadow plane (#7c4a12)
            f'<path d="M{lx - 6:.1f} -64 L{lx * 0.74:.1f} -228 Q{cx_c:.1f} -278 {cx_c:.1f} -284 Q{cx_c:.1f} -278 {rx * 0.74:.1f} -228 L{rx + 6:.1f} -64 Q{cx_c:.1f} -92 {lx - 6:.1f} -64 Z" '
            f'fill="{c_gold}" stroke="{INK}" stroke-width="7.8" stroke-opacity="{ink_op}"/>'
            # Cel metallic shadow plane (#7c4a12) on right half & specular wedge (#fff4c4) on left facet
            f'<path d="M{cx_c + 4:.1f} -278 Q{cx_c + 24:.1f} -252 {rx * 0.72:.1f} -224 L{rx + 2:.1f} -66 Q{rx * 0.36:.1f} -82 {cx_c + 6:.1f} -80 Z" '
            f'fill="{c_cel_sh}" stroke="none" opacity=".68"/>'
            f'<path d="M{lx * 0.84:.1f} -74 L{lx * 0.66:.1f} -218 Q{lx * 0.32:.1f} -250 {cx_c - 6:.1f} -266 L{lx * 0.36:.1f} -78 Z" '
            f'fill="{c_cel_hi}" stroke="none" opacity=".84"/>'
            + crown_occ +
            f'<path d="M{lx - 8:.1f} -66 Q{cx_c:.1f} -96 {rx + 8:.1f} -66 L{rx + 10:.1f} -38 Q{cx_c:.1f} -68 {lx - 10:.1f} -38 Z" '
            f'fill="{c_dk}" stroke="{INK}" stroke-width="5.8" stroke-opacity="{ink_op}"/>'
            f'<path d="M{lx:.1f} -52 Q{cx_c:.1f} -80 {rx:.1f} -52" fill="none" stroke="{c_cel_hi}" stroke-width="4.2" opacity=".90"/>'
            f'<path d="M{lx * 0.82:.1f} -128 Q{cx_c:.1f} -150 {rx * 0.82:.1f} -128 M{lx * 0.66:.1f} -180 Q{cx_c:.1f} -198 {rx * 0.66:.1f} -180" '
            f'fill="none" stroke="{c_hi}" stroke-width="5.2" opacity=".88"/>'
            f'<circle cx="{cx_c:.1f}" cy="-284" r="14.5" fill="{c_hi}" stroke="{INK}" stroke-width="4.8" stroke-opacity="{ink_op}"/>'
            f'<circle cx="{cx_c - 3:.1f}" cy="-287" r="4.2" fill="{c_cel_hi}" stroke="none" opacity=".92"/>'
            f'<polygon points="{sx_f:.1f},-80 {sx_f + 14:.1f},-58 {sx_f:.1f},-36 {sx_f - 14:.1f},-58" fill="{cr}" stroke="{INK}" stroke-width="3.6" stroke-opacity="{ink_op}"/>'
            f'<circle cx="{sx_f:.1f}" cy="-152" r="9.5" fill="#1e8a5c" stroke="{INK}" stroke-width="3.4" stroke-opacity="{ink_op}"/>'
        )
    return (
        f'<g data-ravana-head="{fan_idx}" data-depth-ring="{ring}" '
        f'transform="translate({cx:.1f} {cy:.1f}) rotate({tilt:.1f}) scale({sc:.3f})">{body}</g>'
    )


def _ravana_ten_head_arc(F, skin_col, armor, em=""):
    """Unified torso-locked 10-head royal fan for Ravana across front, 3/4, and side views.
    Injects curved bronze-gold skandha-gorget + riveted neck-collar rings + 9 secondary heads into
    `multihead_back` (fallback `back`, NEVER `backhair`) so all 9 heads remain 100% torso-locked across
    standing, lunge, and kneel (tilt=+-25 deg -> 0 px detachment)."""
    vw = getattr(F, "view", "front")
    _em_low = str(em or getattr(F, "expression", "") or getattr(F, "em", "") or getattr(F, "expr", "") or "").lower()
    _eyes_low = str(getattr(F, "eyes", "") or "").lower()
    _closed_eyes = (_em_low in ("sleep", "sleepy", "closed", "bliss", "meditate", "meditative", "dead", "laugh", "cry") or _eyes_low in ("closed", "sleep", "sleepy", "meditative", "bliss", "happy_closed", "laugh"))
    bz, bd, bl, cr = armor["bz"], armor["bd"], armor["bl"], armor["crest"]
    spec = "#fff4c4"
    g_body, g_yoke, g_paul = _register_armor_grads(F, armor)

    # Target torso-locked layer: multihead_back if present in F.layers, else back (NEVER backhair!)
    target_layer = "multihead_back" if "multihead_back" in getattr(F, "layers", {}) else "back"

    is_anime = bool(getattr(F, "_is_anime", False))
    pm = getattr(F, "_pm", None) or {}
    # Dynamic gorget Y anchored to shoulder_y in theatrical_anime (y=810..900), storybook (y=855..945)
    sh_y = float(pm.get("shoulder_y", 868.0)) if is_anime else 913.0
    gy_top = sh_y - 58.0
    gy_mid = sh_y - 22.0
    gy_bot = sh_y + 32.0
    hero_sc = float(getattr(F, "hs", 0.615)) if is_anime else 0.72
    # Scale ramp: 1.00 (center) -> 0.80 -> 0.70 -> 0.62 -> 0.55 (outermost)
    ring_scales = {1: 0.80 * hero_sc, 2: 0.70 * hero_sc, 3: 0.62 * hero_sc, 4: 0.55 * hero_sc}
    # Hero face center Y in world coords
    hero_cy = (float(pm.get("head_pivot_y", 786.0)) + hero_sc * (720.0 - 892.0)) if is_anime else 712.0

    def _neck_collar_ring(nx, ny, sc_r):
        rx = 28.0 * sc_r + 12.0
        ry = 9.0 * sc_r + 5.0
        return (
            f'<ellipse cx="{nx:.1f}" cy="{ny:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{bz}" stroke="{INK}" stroke-width="4.0"/>'
            f'<path d="M{nx - rx * 0.76:.1f} {ny - 1.5:.1f} Q{nx:.1f} {ny + ry * 0.78:.1f} {nx + rx * 0.76:.1f} {ny - 1.5:.1f}" '
            f'fill="none" stroke="{spec}" stroke-width="3.0" opacity=".90"/>'
            f'<circle cx="{nx - rx * 0.45:.1f}" cy="{ny + 1.5:.1f}" r="2.8" fill="{spec}" stroke="{INK}" stroke-width="1.2"/>'
            f'<circle cx="{nx + rx * 0.45:.1f}" cy="{ny + 1.5:.1f}" r="2.8" fill="{spec}" stroke="{INK}" stroke-width="1.2"/>'
        )

    def _stem_for(cy_h, sc_h, tilt_h, target_y):
        cos_t = max(0.55, math.cos(math.radians(abs(tilt_h))))
        return max(170, int(round((target_y - cy_h) / max(0.22, sc_h * cos_t))) + 38)

    if vw == "side":
        # Continuous shallow-parabolic rear skandha-gorget fanning all 9 side-profile heads behind the hero
        x_l, x_r = 186.0, 560.0
        mantle_back = (
            f'<path d="M{x_l:.1f} {gy_top + 16:.1f} Q376 {gy_top - 48:.1f} {x_r:.1f} {gy_top - 4:.1f} '
            f'L{x_r + 8:.1f} {gy_bot + 4:.1f} Q374 {gy_bot + 14:.1f} {x_l - 4:.1f} {gy_bot - 6:.1f} Z" '
            f'fill="{bd}" stroke="{INK}" stroke-width="7.4"/>'
        )
        mantle_front = (
            f'<path d="M{x_l + 6:.1f} {gy_mid + 6:.1f} Q376 {gy_top - 16:.1f} {x_r - 2:.1f} {gy_mid - 6:.1f} '
            f'L{x_r + 2:.1f} {gy_bot:.1f} Q374 {gy_bot + 8:.1f} {x_l + 4:.1f} {gy_bot - 10:.1f} Z" '
            f'fill="url(#{g_yoke})" stroke="{INK}" stroke-width="6.4"/>'
            f'<path d="M{x_l + 18:.1f} {gy_mid + 12:.1f} Q376 {gy_top - 2:.1f} {x_r - 12:.1f} {gy_mid + 2:.1f} '
            f'L{x_r - 14:.1f} {gy_mid + 16:.1f} Q376 {gy_top + 14:.1f} {x_l + 20:.1f} {gy_mid + 24:.1f} Z" '
            f'fill="{spec}" stroke="none" opacity=".76"/>'
            f'<path d="M{x_l + 12:.1f} {gy_bot - 22:.1f} Q374 {gy_bot - 6:.1f} {x_r - 4:.1f} {gy_bot - 18:.1f} '
            f'L{x_r - 2:.1f} {gy_bot - 4:.1f} Q374 {gy_bot + 6:.1f} {x_l + 10:.1f} {gy_bot - 10:.1f} Z" '
            f'fill="#7c4a12" stroke="none" opacity=".72"/>'
            + "".join(f'<circle cx="{cx:.1f}" cy="{gy_mid + dy:.1f}" r="7.0" fill="{cr}" stroke="{INK}" stroke-width="2.4"/>'
                      for cx, dy in ((244, 18), (322, 2), (402, -4), (482, 0)))
            + _rivets([(284, gy_mid + 10), (362, gy_mid - 2), (442, gy_mid - 2)], spec, 4.2)
        )
        # 9 side-profile secondary heads along a shallow-parabolic fan (drawn outer-to-inner)
        side_specs = [
            # (fan_idx, depth_ring, cx, cy_off, tilt, yaw)
            (-4, 4, 218.0,  36.0, -18.0, -52.0),
            ( 4, 4, 272.0, -28.0, -15.0, -44.0),
            (-3, 3, 258.0,  18.0, -14.0, -38.0),
            ( 3, 3, 336.0, -54.0, -11.0, -32.0),
            ( 0, 3, 476.0, -96.0,   4.0,  10.0),
            (-2, 2, 314.0,   6.0, -10.0, -26.0),
            ( 2, 2, 404.0, -48.0,  -6.0, -20.0),
            (-1, 1, 384.0,  -4.0,  -6.0, -14.0),
            ( 1, 1, 452.0, -24.0,  -2.0,  -8.0),
        ]
        heads_parts = []
        collars = []
        for fidx, ring, hx, dy_h, tlt, yaw in side_specs:
            sc_h = ring_scales[ring]
            hy = hero_cy + dy_h * (0.85 if is_anime else 1.0)
            sl = _stem_for(hy, sc_h, tlt, gy_bot - 8.0)
            heads_parts.append(_mini_ravana_head(
                hx, hy, sc_h, tlt, skin_col, armor, vw="side",
                depth=ring * 0.16, stem_len=sl, fan_idx=fidx, fan_yaw_deg=yaw, depth_ring=ring, closed_eyes=_closed_eyes
            ))
            collars.append(_neck_collar_ring(hx + 6.0, gy_mid + 4.0, sc_h))
        F.add(target_layer, _flip(F, mantle_back + "".join(heads_parts) + mantle_front + "".join(collars)))
        return

    # Front & Three-Quarter views: continuous shallow-parabolic shoulder-yoke fan (4 left + 4 right + 1 rear-crown apex)
    is_tq = (vw == "three_quarter")
    cx0 = 536.0 if is_tq else 540.0
    # Horizontal fan spread scaled proportionally to hero_sc so heads never overlap unnaturally or float apart
    sp_sc = 1.0 if is_anime else 1.18
    if is_tq:
        # Perspective-foreshortened right (far) side vs fuller left (near) side
        dx_l = {1: -88.0 * sp_sc, 2: -166.0 * sp_sc, 3: -234.0 * sp_sc, 4: -292.0 * sp_sc}
        dx_r = {1:  80.0 * sp_sc, 2:  148.0 * sp_sc, 3:  206.0 * sp_sc, 4:  254.0 * sp_sc}
    else:
        dx_l = {1: -88.0 * sp_sc, 2: -166.0 * sp_sc, 3: -234.0 * sp_sc, 4: -292.0 * sp_sc}
        dx_r = {1:  88.0 * sp_sc, 2:  166.0 * sp_sc, 3:  234.0 * sp_sc, 4:  292.0 * sp_sc}

    # Shallow parabolic drop from center -> outer heads
    dy_parab = {1: 12.0, 2: 34.0, 3: 64.0, 4: 100.0}
    yaw_by_ring = {1: 16.0, 2: 30.0, 3: 44.0, 4: 56.0}
    tilt_by_ring = {1: 4.5, 2: 9.0, 3: 13.5, 4: 18.0}

    x_left = cx0 + dx_l[4] - 46.0
    x_right = cx0 + dx_r[4] + 46.0

    # Curved bronze-gold skandha-gorget anchored across shoulders with cel specular wedge (#fff4c4) & cel shadow (#7c4a12)
    mantle_back = (
        f'<path d="M{x_left:.1f} {gy_top + 28:.1f} Q{cx0:.1f} {gy_top - 48:.1f} {x_right:.1f} {gy_top + 28:.1f} '
        f'L{x_right - 18:.1f} {gy_bot + 6:.1f} Q{cx0:.1f} {gy_bot - 36:.1f} {x_left + 18:.1f} {gy_bot + 6:.1f} Z" '
        f'fill="{bd}" stroke="{INK}" stroke-width="7.6"/>'
    )
    mantle_front = (
        f'<path d="M{x_left + 10:.1f} {gy_mid + 12:.1f} Q{cx0:.1f} {gy_top - 20:.1f} {x_right - 10:.1f} {gy_mid + 12:.1f} '
        f'L{x_right - 22:.1f} {gy_bot:.1f} Q{cx0:.1f} {gy_bot - 38:.1f} {x_left + 22:.1f} {gy_bot:.1f} Z" '
        f'fill="url(#{g_yoke})" stroke="{INK}" stroke-width="6.4"/>'
        # Metallic cel specular wedge (#fff4c4) along upper rim
        f'<path d="M{x_left + 28:.1f} {gy_mid + 16:.1f} Q{cx0:.1f} {gy_top - 8:.1f} {x_right - 28:.1f} {gy_mid + 16:.1f} '
        f'L{x_right - 34:.1f} {gy_mid + 26:.1f} Q{cx0:.1f} {gy_top + 6:.1f} {x_left + 34:.1f} {gy_mid + 26:.1f} Z" '
        f'fill="{spec}" stroke="none" opacity=".82"/>'
        # Metallic cel shadow plane (#7c4a12) along lower gorget underside
        f'<path d="M{x_left + 26:.1f} {gy_bot - 16:.1f} Q{cx0:.1f} {gy_bot - 52:.1f} {x_right - 26:.1f} {gy_bot - 16:.1f} '
        f'L{x_right - 24:.1f} {gy_bot - 2:.1f} Q{cx0:.1f} {gy_bot - 38:.1f} {x_left + 24:.1f} {gy_bot - 2:.1f} Z" '
        f'fill="#7c4a12" stroke="none" opacity=".74"/>'
        + "".join(
            f'<circle cx="{cx0 + dgx:.1f}" cy="{gy_mid + dgy:.1f}" r="7.2" fill="{cr}" stroke="{INK}" stroke-width="2.5"/>'
            for dgx, dgy in ((-230, 22), (-150, 6), (-74, -4), (74, -4), (150, 6), (230, 22))
        )
        + _rivets([
            (cx0 - 190, gy_mid + 14), (cx0 - 112, gy_mid + 0),
            (cx0 + 112, gy_mid + 0), (cx0 + 190, gy_mid + 14),
        ], spec, 4.2)
    )

    # Paint order: outermost ring 4 -> ring 3 + rear-crown apex -> ring 2 -> ring 1 (innermost overlaps outer)
    fan_specs = []
    for ring in (4, 3, 2, 1):
        sc_h = ring_scales[ring]
        hy = hero_cy + dy_parab[ring] * (0.92 if is_anime else 1.0)
        tlt = tilt_by_ring[ring]
        yaw = yaw_by_ring[ring]
        # Left head (-ring)
        fan_specs.append((-ring, ring, cx0 + dx_l[ring], hy, sc_h, -tlt, -yaw))
        # Right head (+ring)
        fan_specs.append((ring, ring, cx0 + dx_r[ring], hy, sc_h, tlt, yaw))
        if ring == 3:
            # 9th secondary head: rear-crown apex seated cleanly behind central hero crown
            apex_y = hero_cy - (96.0 if is_anime else 132.0)
            fan_specs.append((0, 3, cx0 + (4.0 if is_tq else 0.0), apex_y, ring_scales[3], 2.0 if is_tq else 0.0, 6.0 if is_tq else 0.0))

    heads_parts = []
    collars = []
    for fidx, ring, hx, hy, sc_h, tlt, yaw in fan_specs:
        # Compute local gorget entry Y along the parabolic upper curve
        u = min(1.0, abs(hx - cx0) / max(1.0, 0.5 * (x_right - x_left)))
        collar_y = (gy_top - 4.0) + (gy_mid + 18.0 - (gy_top - 4.0)) * (u * u)
        sl = _stem_for(hy, sc_h, tlt, gy_bot - 6.0)
        heads_parts.append(_mini_ravana_head(
            hx, hy, sc_h, tlt, skin_col, armor, vw=vw,
            depth=ring * 0.16, stem_len=sl, fan_idx=fidx, fan_yaw_deg=yaw, depth_ring=ring, closed_eyes=_closed_eyes
        ))
        if fidx != 0:
            collars.append(_neck_collar_ring(hx, collar_y + 8.0, sc_h))

    combined = mantle_back + "".join(heads_parts) + mantle_front + "".join(collars)
    F.add(target_layer, _flip(F, combined) if is_tq else combined)


def _front_helm(style, armor, horn_col=None):
    """Front-view war helmet, recolored cleanly into `armor` palette (plus dedicated styles for Mahisha, Ravana, Hiranyakashipu, Kumbhakarna, Tarakasura)."""
    bz, bd, bl, ir = armor["bz"], armor["bd"], armor["bl"], armor["ir"]
    cr, crl = armor["crest"], armor["crest_l"]
    rim = _asura_rim_col(armor)
    spec = mix(bl, "#faf0d4", 0.42)
    rv = lambda pts, r=4.5: _rivets(pts, bl, r)

    if style == "mahisha_horned":
        hc = horn_col or "#2a2230"
        hcl = mix(hc, "#f2d8a4", .48)
        rim_h = "#f2d8a4"
        horn = lambda sg: (
            # Sweeping, broad buffalo horn with warm-crayon outer rim highlight & gilded ferrule collar
            f'<path d="M{540 + sg * 92} 576 Q{540 + sg * 224} 578 {540 + sg * 234} 454 Q{540 + sg * 230} 398 {540 + sg * 182} 358 '
            f'Q{540 + sg * 176} 428 {540 + sg * 134} 470 Q{540 + sg * 98} 498 {540 + sg * 70} 524 Z" fill="{hc}" stroke-width="8.2"/>'
            f'<path d="M{540 + sg * 102} 566 Q{540 + sg * 212} 560 {540 + sg * 222} 456 Q{540 + sg * 218} 408 {540 + sg * 184} 372" fill="none" stroke="{rim_h}" stroke-width="5.2" opacity=".84" stroke-linecap="round"/>'
            f'<path d="M{540 + sg * 124} 546 Q{540 + sg * 192} 532 {540 + sg * 200} 460" fill="none" stroke="{hcl}" stroke-width="4.4" opacity=".76"/>'
            # Ribbed ridges along the horn base
            f'<path d="M{540 + sg * 116} 570 q{sg * 16} -8 {sg * 22} -24 M{540 + sg * 138} 548 q{sg * 14} -6 {sg * 20} -22 M{540 + sg * 160} 520 q{sg * 12} -6 {sg * 16} -20" fill="none" stroke="{bl}" stroke-width="4.4" opacity=".72"/>'
            # Gilded horn-base ferrule ring
            f'<path d="M{540 + sg * 80} 524 Q{540 + sg * 100} 548 {540 + sg * 104} 576 L{540 + sg * 120} 574 Q{540 + sg * 114} 542 {540 + sg * 94} 516 Z" fill="{bl}" stroke-width="5.2"/>'
        )
        dome = (f'<path d="M436 650 Q430 498 540 474 Q650 498 644 650 Q600 596 540 596 Q480 596 436 650 Z" fill="{bz}" stroke-width="8"/>'
                f'<path d="M444 628 Q540 566 636 628" fill="none" stroke="{bl}" stroke-width="8" opacity=".88"/>'
                f'<path d="M450 600 Q540 540 630 600 L636 626 Q540 568 444 626 Z" fill="{bd}" stroke-width="5"/>'
                f'<path d="M540 474 V598" stroke="{bd}" stroke-width="7"/>')
        cheek = (f'<path d="M436 646 L422 752 Q442 778 456 748 L456 646 Z '
                 f'M644 646 L658 752 Q638 778 624 748 L624 646 Z" fill="{bz}" stroke-width="7"/>')
        nasal = f'<path d="M533 600 H547 V690 H533 Z" fill="{bd}" stroke-width="4"/>'
        crest = f'<path d="M516 484 Q540 426 564 484 Z" fill="{cr}" stroke-width="6"/><path d="M534 476 Q540 444 546 476" fill="none" stroke="{crl}" stroke-width="3.8" opacity=".84"/>'
        dome_bevel = (f'<path d="M452 586 Q476 502 540 486 Q604 502 628 586" fill="none" stroke="{rim}" stroke-width="4.5" opacity=".72"/>'
                      f'<path d="M466 566 Q492 508 534 494" fill="none" stroke="{spec}" stroke-width="4.8" opacity=".78"/>')
        return horn(-1) + horn(1) + dome + dome_bevel + crest + cheek + nasal + rv([(480, 590), (600, 590), (448, 690), (632, 690)], 4)

    if style == "ravana_kirita":
        # Towering Lanka royal kirita-makuta crown seated on main head with cel specular wedge & shadow plane
        return (
            f'<path d="M436 634 L464 446 Q540 388 540 378 Q540 388 616 446 L644 634 Q540 598 436 634 Z" fill="{bz}" stroke-width="8"/>'
            f'<path d="M544 384 Q568 408 612 448 L638 628 Q592 610 546 606 Z" fill="#7c4a12" stroke="none" opacity=".66"/>'
            f'<path d="M450 622 L474 456 Q504 418 532 396 L504 608 Z" fill="#fff4c4" stroke="none" opacity=".82"/>'
            f'<path d="M432 630 Q540 592 648 630 L650 662 Q540 624 430 662 Z" fill="{bd}" stroke-width="6.5"/>'
            f'<path d="M440 644 Q540 608 640 644" fill="none" stroke="{spec}" stroke-width="4.8" opacity=".88"/>'
            f'<path d="M454 558 Q540 526 626 558 M468 492 Q540 464 612 492" fill="none" stroke="{bl}" stroke-width="6.5" opacity=".88"/>'
            f'<path d="M454 614 L478 462" fill="none" stroke="{spec}" stroke-width="5.2" opacity=".76"/>'
            f'<path d="M626 614 L602 462" fill="none" stroke="{rim}" stroke-width="4.4" opacity=".62"/>'
            f'<circle cx="540" cy="378" r="16" fill="{bl}" stroke-width="5.5"/>'
            f'<circle cx="540" cy="378" r="7" fill="{cr}" stroke-width="2.5"/>'
            f'<polygon points="540,602 558,630 540,658 522,630" fill="{cr}" stroke-width="4.5"/>'
            f'<circle cx="540" cy="524" r="11" fill="#1e8a5c" stroke-width="4"/>'
            + rv([(474, 636), (504, 628), (576, 628), (606, 636)], 4.2)
        )

    if style == "hiranya_crown":
        # Radiant spiked golden Daitya sun-crown for Hiranyakashipu
        pts = "M432 634 L434 522 L472 570 L496 472 L522 554 L540 412 L558 554 L584 472 L608 570 L646 522 L648 634"
        return (
            f'<path d="{pts} Q540 598 432 634 Z" fill="{bz}" stroke-width="8"/>'
            f'<path d="M452 608 L452 544 M496 594 L496 496 M540 588 V440 M584 594 L584 496 M628 608 L628 544" stroke="{spec}" stroke-width="5.2" opacity=".84" fill="none"/>'
            f'<path d="M428 636 Q540 594 652 636 L654 670 Q540 628 426 670 Z" fill="{bd}" stroke-width="7"/>'
            f'<path d="M434 648 Q540 608 646 648" fill="none" stroke="{spec}" stroke-width="5.0" opacity=".88"/>'
            f'<polygon points="540,606 558,634 540,664 522,634" fill="{cr}" stroke-width="4.8"/>'
            f'<circle cx="540" cy="512" r="12" fill="{cr}" stroke-width="4"/>'
            f'<circle cx="536" cy="508" r="3.8" fill="{spec}" stroke="none" opacity=".86"/>'
            + rv([(466, 646), (502, 636), (578, 636), (614, 646)], 4.2)
            + f'<path d="M432 668 L424 736 Q442 752 456 728 L458 668 Z M648 668 L656 736 Q638 752 624 728 L622 668 Z" fill="{bz}" stroke-width="6"/>'
        )

    if style == "bhasma_helm":
        # Ash-bronze spiked war-crown with blazing ember ruby crest for Bhasmasura
        pts = "M434 636 L440 532 L476 576 L504 484 L526 558 L540 422 L554 558 L576 484 L604 576 L640 532 L646 636"
        return (
            f'<path d="{pts} Q540 600 434 636 Z" fill="{bz}" stroke-width="7.8"/>'
            f'<path d="M454 610 L456 552 M502 596 L504 508 M540 590 V450 M578 596 L576 508 M626 610 L624 552" stroke="{spec}" stroke-width="4.8" opacity=".84" fill="none"/>'
            f'<path d="M430 638 Q540 596 650 638 L652 670 Q540 630 428 670 Z" fill="{bd}" stroke-width="6.8"/>'
            f'<path d="M436 650 Q540 612 644 650" fill="none" stroke="{spec}" stroke-width="4.8" opacity=".88"/>'
            f'<polygon points="540,606 558,634 540,664 522,634" fill="{cr}" stroke-width="4.6"/>'
            f'<circle cx="540" cy="518" r="11" fill="{cr}" stroke-width="3.8"/>'
            f'<circle cx="536" cy="514" r="3.4" fill="#faf0d4" stroke="none" opacity=".88"/>'
            + rv([(470, 646), (504, 636), (576, 636), (610, 646)], 4.2)
        )

    if style == "kumbha_helm":
        # Colossal bronze-iron war-crown with thick upward bull horns for Kumbhakarna
        hc = horn_col or "#3a2822"
        horn = lambda sg: (
            f'<path d="M{540 + sg * 92} 574 Q{540 + sg * 194} 556 {540 + sg * 198} 454 Q{540 + sg * 172} 418 {540 + sg * 150} 404 '
            f'Q{540 + sg * 154} 454 {540 + sg * 124} 490 Q{540 + sg * 96} 514 {540 + sg * 76} 534 Z" fill="{hc}" stroke-width="8"/>'
            f'<path d="M{540 + sg * 106} 562 Q{540 + sg * 182} 540 {540 + sg * 186} 460" fill="none" stroke="#f2d8a4" stroke-width="4.6" opacity=".80"/>'
            f'<path d="M{540 + sg * 84} 532 L{540 + sg * 106} 574 L{540 + sg * 122} 568 L{540 + sg * 98} 524 Z" fill="{bl}" stroke-width="4.8"/>'
        )
        dome = (f'<path d="M432 648 Q426 492 540 466 Q654 492 648 648 Q596 594 540 594 Q484 594 432 648 Z" fill="{bz}" stroke-width="8.2"/>'
                f'<path d="M442 624 Q540 564 638 624" fill="none" stroke="{bl}" stroke-width="8" opacity=".86"/>'
                f'<path d="M448 594 Q540 536 632 594 L638 624 Q540 566 442 624 Z" fill="{bd}" stroke-width="5.5"/>'
                f'<path d="M540 466 L540 596" stroke="{bd}" stroke-width="7.5"/>'
                f'<path d="M524 470 L540 404 L556 470 Z" fill="{bl}" stroke-width="6"/>')
        return horn(-1) + horn(1) + dome + rv([(474, 588), (540, 566), (606, 588)], 4.6)

    if style == "taraka_helm":
        # Dark-plum & antiqued-gold crescent-horned war-helm with crimson plume for Tarakasura
        hc = horn_col or "#4a2448"
        horn = lambda sg: (
            f'<path d="M{540 + sg * 86} 568 Q{540 + sg * 176} 520 {540 + sg * 168} 418 Q{540 + sg * 144} 466 {540 + sg * 108} 504 Q{540 + sg * 84} 524 {540 + sg * 70} 534 Z" fill="{hc}" stroke-width="7.5"/>'
            f'<path d="M{540 + sg * 98} 556 Q{540 + sg * 162} 510 {540 + sg * 160} 436" fill="none" stroke="#f2d8a4" stroke-width="4.2" opacity=".82"/>'
        )
        plume = f'<path d="M518 486 Q540 398 562 486 Z" fill="{cr}" stroke-width="6.5"/><path d="M534 476 Q540 426 546 476" fill="none" stroke="{crl}" stroke-width="3.8" opacity=".86"/>'
        dome = (f'<path d="M436 648 Q430 500 540 476 Q650 500 644 648 Q596 598 540 598 Q484 598 436 648 Z" fill="{bz}" stroke-width="8"/>'
                f'<path d="M446 626 Q540 568 634 626" fill="none" stroke="{spec}" stroke-width="7.5" opacity=".88"/>'
                f'<path d="M454 598 Q540 544 626 598 L634 626 Q540 570 446 626 Z" fill="{bd}" stroke-width="5"/>'
                f'<polygon points="540,566 554,592 540,618 526,592" fill="{cr}" stroke-width="4.2"/>')
        cheek = (f'<path d="M436 646 L422 748 Q442 772 456 742 L456 646 Z M644 646 L658 748 Q638 772 624 742 L624 646 Z" fill="{bz}" stroke-width="6.8"/>')
        return horn(-1) + horn(1) + plume + dome + cheek + rv([(480, 592), (600, 592)], 4.2)

    rv_ph = lambda pts, r=4.5: _rivets(pts, "__ASURA_BL__", r)
    raw = md._helm(style, "__ASURA_BZ__", "__ASURA_BD__", "__ASURA_BL__", "__ASURA_IR__", rv_ph)
    raw = raw.replace(OLD["crest"], cr).replace(OLD["crest_l"], crl)
    raw = (raw.replace("__ASURA_BZ__", bz)
              .replace("__ASURA_BD__", bd)
              .replace("__ASURA_BL__", bl)
              .replace("__ASURA_IR__", ir))
    bevel_glint = f'<path d="M454 584 Q482 506 538 490" fill="none" stroke="{rim}" stroke-width="4.4" opacity=".62"/>'
    return raw + bevel_glint


def _tq_helm(style, armor, horn_col=None):
    """Three-quarter view war helmet aligned to 3/4 skull (x=424..648, nose centerline x=568) so nasal bar & cheek guards never obscure eyes."""
    bz, bd, bl, ir = armor["bz"], armor["bd"], armor["bl"], armor["ir"]
    cr, crl = armor["crest"], armor["crest_l"]
    rim = _asura_rim_col(armor)
    spec = mix(bl, "#faf0d4", 0.42)
    rv = lambda pts, r=4.2: _rivets(pts, bl, r)

    dome = (f'<path d="M424 654 Q418 502 536 478 Q646 502 644 648 Q604 598 564 598 Q484 598 424 654 Z" fill="{bz}" stroke-width="7.8"/>'
            f'<path d="M436 594 Q456 508 536 488 Q606 504 632 588" fill="none" stroke="{rim}" stroke-width="4.2" opacity=".64"/>'
            f'<path d="M448 568 Q476 510 528 494" fill="none" stroke="{spec}" stroke-width="4.4" opacity=".76"/>'
            f'<path d="M432 630 Q554 570 638 628" fill="none" stroke="{bl}" stroke-width="7.5" opacity=".88"/>'
            f'<path d="M438 602 Q552 544 632 602 L638 628 Q552 572 432 628 Z" fill="{bd}" stroke-width="5"/>'
            f'<path d="M552 480 Q562 538 566 600" fill="none" stroke="{bd}" stroke-width="6.5"/>')
    cheek = (f'<path d="M426 650 L418 754 Q440 778 456 748 L458 648 Z" fill="{bz}" stroke-width="6.8"/>'
             f'<path d="M634 646 L646 734 Q634 752 624 732 L624 646 Z" fill="{bd}" stroke-width="5.8"/>')
    nasal = f'<path d="M562 600 H575 V686 H562 Z" fill="{bd}" stroke-width="4"/>'

    if style == "ravana_kirita":
        return (
            # Flush-seated royal Lanka kirita crown with lotus-petal filigree tiers, cel specular wedge & shadow plane
            f'<path d="M424 644 L458 446 Q544 386 546 374 Q548 386 616 446 L644 640 Q554 606 424 644 Z" fill="{bz}" stroke-width="7.8"/>'
            f'<path d="M552 384 Q580 412 614 450 L638 634 Q598 618 554 614 Z" fill="#7c4a12" stroke="none" opacity=".66"/>'
            f'<path d="M438 632 L468 456 Q502 414 536 392 L500 618 Z" fill="#fff4c4" stroke="none" opacity=".82"/>'
            # Soft warm-plum brow-cast shadow grounding the multi-tier kirita crown flush onto the forehead
            f'<path d="M422 670 Q554 632 648 666 L646 684 Q554 650 424 686 Z" fill="#241428" stroke="none" opacity=".26"/>'
            # Lotus-petal scalloped lower diadem rim flush-seated onto skull browline
            f'<path d="M420 638 Q554 598 648 634 L650 668 Q554 632 418 672 Z" fill="{bd}" stroke-width="6.4"/>'
            f'<path d="M430 652 Q554 614 642 648" fill="none" stroke="{spec}" stroke-width="5.0" opacity=".92"/>'
            f'<path d="M440 624 Q468 602 496 618 Q526 594 556 610 Q584 594 610 616 Q628 604 640 622" fill="none" stroke="{bl}" stroke-width="4.4" opacity=".88"/>'
            f'<path d="M446 562 Q546 528 624 560 M462 494 Q546 464 610 492" fill="none" stroke="{bl}" stroke-width="6.4" opacity=".90"/>'
            f'<path d="M446 618 L474 462" fill="none" stroke="{spec}" stroke-width="5.2" opacity=".80"/>'
            f'<path d="M546 392 V604" fill="none" stroke="{spec}" stroke-width="3.2" opacity=".52"/>'
            f'<circle cx="546" cy="374" r="16" fill="{bl}" stroke-width="5.2"/>'
            f'<circle cx="546" cy="374" r="7.2" fill="{cr}" stroke-width="2.4"/>'
            f'<circle cx="543" cy="371" r="2.4" fill="#faf2dc" stroke="none" opacity=".92"/>'
            f'<polygon points="560,606 578,634 560,664 542,634" fill="{cr}" stroke-width="4.6"/>'
            f'<circle cx="556" cy="630" r="3.4" fill="#faf2dc" stroke="none" opacity=".92"/>'
            f'<circle cx="554" cy="524" r="11.5" fill="#1e8a5c" stroke-width="3.8"/>'
            f'<circle cx="551" cy="521" r="3.0" fill="#faf2dc" stroke="none" opacity=".90"/>'
            + rv([(464, 646), (506, 636), (604, 638), (630, 646)], 4.2)
        )

    if style == "hiranya_crown":
        pts = "M424 636 L428 524 L468 572 L496 474 L524 556 L552 414 L574 556 L598 476 L618 570 L644 526 L644 634"
        return (
            f'<path d="{pts} Q552 600 424 636 Z" fill="{bz}" stroke-width="7.8"/>'
            f'<path d="M446 610 L448 546 M494 596 L500 498 M552 590 V444 M596 596 L594 500 M630 608 L630 546" stroke="{spec}" stroke-width="5.0" opacity=".84" fill="none"/>'
            f'<path d="M422 668 Q552 630 646 664 L644 682 Q552 648 424 684 Z" fill="#241428" stroke="none" opacity=".26"/>'
            f'<path d="M432 618 Q472 592 512 608 Q552 586 592 606 Q620 594 640 614" fill="none" stroke="{bl}" stroke-width="4.2" opacity=".88"/>'
            f'<path d="M420 638 Q552 596 648 634 L648 668 Q552 630 418 672 Z" fill="{bd}" stroke-width="6.8"/>'
            f'<path d="M428 650 Q552 610 642 646" fill="none" stroke="{spec}" stroke-width="4.8" opacity=".88"/>'
            f'<polygon points="560,608 576,634 560,662 544,634" fill="{cr}" stroke-width="4.6"/>'
            f'<circle cx="552" cy="516" r="11" fill="{cr}" stroke-width="3.8"/>'
            + rv([(462, 650), (506, 638), (604, 638)], 4.0)
            + f'<path d="M426 670 L423 718 Q440 730 454 712 L456 670 Z" fill="{bz}" stroke-width="5.6"/>'
        )

    if style == "kumbha_helm":
        hc = horn_col or "#3a2822"
        far_hc = mix(hc, "#221638", .24)
        horn_l = (f'<path d="M446 574 Q352 554 348 456 Q374 422 396 410 Q392 458 422 492 Q448 514 468 534 Z" fill="{hc}" stroke-width="7.8"/>'
                  f'<path d="M432 562 Q364 540 360 462" fill="none" stroke="#f2d8a4" stroke-width="4.4" opacity=".80"/>'
                  f'<path d="M456 534 L434 574 L420 568 L442 526 Z" fill="{bl}" stroke-width="4.6"/>')
        horn_r = (f'<path d="M618 564 Q686 546 692 464 Q672 434 654 422 Q656 462 634 492 Q616 510 600 526 Z" fill="{far_hc}" stroke-width="7.2"/>'
                  f'<path d="M630 552 Q676 534 680 470" fill="none" stroke="#f2d8a4" stroke-width="3.8" opacity=".72"/>')
        spike = f'<path d="M532 478 L548 412 L564 478 Z" fill="{bl}" stroke-width="5.8"/>'
        return horn_r + horn_l + dome + spike + rv([(484, 592), (602, 592)], 4.2)

    if style == "taraka_helm":
        hc = horn_col or "#4a2448"
        far_hc = mix(hc, "#221638", .24)
        horn_l = (f'<path d="M448 568 Q364 522 372 422 Q396 468 430 506 Q452 526 466 536 Z" fill="{hc}" stroke-width="7.4"/>'
                  f'<path d="M436 556 Q378 512 380 438" fill="none" stroke="#f2d8a4" stroke-width="4.0" opacity=".82"/>')
        horn_r = (f'<path d="M618 562 Q682 522 676 434 Q658 472 630 506 Q614 524 602 532 Z" fill="{far_hc}" stroke-width="6.8"/>')
        plume = f'<path d="M524 484 Q548 402 572 484 Z" fill="{cr}" stroke-width="6.2"/>'
        return horn_r + horn_l + plume + dome + cheek + rv([(484, 592), (602, 592)], 4.0)

    if style == "bhasma_helm":
        pts = "M426 638 L434 534 L472 578 L502 486 L528 560 L550 424 L572 558 L596 488 L616 574 L642 534 L642 634"
        return (
            f'<path d="{pts} Q552 602 426 638 Z" fill="{bz}" stroke-width="7.8"/>'
            f'<path d="M448 612 L452 554 M498 598 L504 510 M550 592 V452 M594 598 L592 512 M628 610 L628 556" stroke="{spec}" stroke-width="4.8" opacity=".84" fill="none"/>'
            f'<path d="M424 668 Q552 632 644 666 L642 682 Q552 648 426 684 Z" fill="#241428" stroke="none" opacity=".26"/>'
            f'<path d="M434 620 Q474 596 514 610 Q552 590 590 608 Q618 598 638 616" fill="none" stroke="{bl}" stroke-width="4.0" opacity=".86"/>'
            f'<path d="M422 640 Q552 598 646 636 L646 668 Q552 632 420 672 Z" fill="{bd}" stroke-width="6.8"/>'
            f'<path d="M430 652 Q552 612 640 648" fill="none" stroke="{spec}" stroke-width="4.6" opacity=".88"/>'
            f'<polygon points="560,608 576,634 560,662 544,634" fill="{cr}" stroke-width="4.6"/>'
            f'<circle cx="550" cy="520" r="10.5" fill="{cr}" stroke-width="3.8"/>'
            + rv([(464, 650), (508, 638), (602, 638)], 4.0)
        )

    if style in ("horned", "mahisha_horned"):
        hc = horn_col if style == "mahisha_horned" and horn_col else ir
        hcl = mix(hc, "#f2d8a4", .48)
        far_hc = mix(hc, "#221638", .22)
        rim_h = "#f6e2b4"
        # Sweeping ribbed buffalo horns in 3/4 view with 5 sculpted rib ridges & gilded riveted ferrules
        horn_l = (f'<path d="M448 578 Q312 586 300 454 Q304 396 356 352 Q368 424 408 470 Q446 500 474 524 Z" fill="{hc}" stroke-width="8.2"/>'
                  f'<path d="M436 568 Q326 568 314 456 Q318 408 356 368" fill="none" stroke="{rim_h}" stroke-width="5.4" opacity=".88" stroke-linecap="round"/>'
                  f'<path d="M416 548 Q348 538 342 460" fill="none" stroke="{hcl}" stroke-width="4.4" opacity=".78"/>'
                  # Ribbed buffalo horn growth rings
                  f'<path d="M424 574 q-16 -10 -22 -30 M396 560 q-14 -10 -20 -28 M368 538 q-14 -8 -18 -26 M344 508 q-12 -8 -14 -24 M328 474 q-10 -6 -10 -20" fill="none" stroke="{bl}" stroke-width="4.4" opacity=".78" stroke-linecap="round"/>'
                  f'<path d="M418 572 q-14 -10 -20 -28 M390 558 q-12 -10 -18 -26 M362 536 q-12 -8 -16 -24" fill="none" stroke="{INK}" stroke-width="2.6" opacity=".62"/>'
                  # Gilded riveted ferrule collar
                  f'<path d="M464 522 Q442 548 438 580 L418 578 Q426 542 448 514 Z" fill="{bl}" stroke-width="5.2"/>'
                  + rv([(448, 534), (440, 554), (434, 570)], 3.2))
        horn_r = (f'<path d="M618 566 Q718 562 732 454 Q734 404 694 366 Q686 428 652 470 Q624 496 600 518 Z" fill="{far_hc}" stroke-width="7.6"/>'
                  f'<path d="M628 556 Q706 546 718 458 Q718 416 692 382" fill="none" stroke="{rim_h}" stroke-width="4.4" opacity=".80" stroke-linecap="round"/>'
                  f'<path d="M642 558 q14 -8 18 -24 M668 542 q12 -8 16 -22 M692 518 q10 -6 14 -20" fill="none" stroke="{bl}" stroke-width="3.8" opacity=".68" stroke-linecap="round"/>'
                  f'<path d="M604 516 Q622 540 626 568 L642 566 Q636 534 618 510 Z" fill="{bz}" stroke-width="4.8"/>')
        crest = (f'<path d="M518 486 Q546 420 574 486 Z" fill="{cr}" stroke-width="6.2"/>'
                 f'<path d="M538 478 Q546 440 554 478" fill="none" stroke="{crl}" stroke-width="3.8" opacity=".86"/>')
        return horn_r + horn_l + dome + crest + cheek + nasal + rv([(484, 592), (602, 592), (442, 694)], 4)

    if style == "crown":
        pl_l = (f'<path d="M438 564 Q360 522 374 422 Q402 480 444 522 Z" fill="{cr}" stroke-width="7"/>'
                f'<path d="M426 542 Q382 500 384 442" fill="none" stroke="{crl}" stroke-width="4.8" opacity=".78"/>')
        pl_r = f'<path d="M628 558 Q686 520 676 432 Q654 482 618 520 Z" fill="{mix(cr, "#221638", .18)}" stroke-width="6.5"/>'
        pts = "M424 638 L430 550 L464 588 L490 500 L520 568 L554 440 L578 566 L604 502 L620 584 L644 548 L644 636"
        return (pl_r + pl_l + f'<path d="{pts} Q554 602 424 638 Z" fill="{bz}" stroke-width="7.8"/>'
                f'<path d="M442 614 L444 562 M486 598 L502 522 M554 592 V470 M602 596 L594 524 M632 612 L632 560" stroke="{spec}" stroke-width="5.5" opacity=".84" fill="none"/>'
                f'<path d="M424 680 Q554 632 644 676 L642 694 Q554 648 426 696 Z" fill="#241428" stroke="none" opacity=".26"/>'
                f'<path d="M434 624 Q474 598 514 614 Q554 590 594 612 Q620 600 638 620" fill="none" stroke="{bl}" stroke-width="4.2" opacity=".88"/>'
                f'<path d="M422 652 Q554 598 646 648 L646 680 Q554 632 422 684 Z" fill="{bz}" stroke-width="7.8"/>'
                f'<path d="M428 662 Q554 608 640 658" fill="none" stroke="{spec}" stroke-width="4.8" opacity=".88"/>'
                f'<path d="M562 618 L574 642 L562 666 L550 642 Z" fill="#c0392b" stroke-width="4.8"/>'
                f'<circle cx="554" cy="520" r="10.5" fill="#5a2a8a" stroke-width="4"/>'
                + rv([(462, 658), (506, 642), (602, 642), (628, 654)], 4)
                + f'<path d="M426 682 L423 722 Q440 734 454 716 L456 682 Z" fill="{bz}" stroke-width="5.6"/>'
                + f'<path d="M632 678 L640 732 Q628 746 620 726 L622 678 Z" fill="{bd}" stroke-width="5.5"/>')

    if style == "cap":
        mail_l = (f'<path d="M412 684 L406 800 Q432 830 456 790 L460 684 Z" fill="{bd}" stroke-width="6.8"/>'
                  + "".join(f'<circle cx="{420 + 10 * (i % 3)}" cy="{702 + (i // 3) * 20}" r="3.6" fill="{ir}" stroke="none"/>' for i in range(15)))
        mail_r = (f'<path d="M626 684 L630 762 Q642 778 650 754 L646 684 Z" fill="{bd}" stroke-width="5.8"/>'
                  + "".join(f'<circle cx="{632 + 9 * (i % 2)}" cy="{698 + (i // 2) * 18}" r="3.2" fill="{ir}" stroke="none"/>' for i in range(8)))
        return (mail_r + mail_l
                + f'<path d="M424 652 Q420 532 536 512 Q646 532 642 648 Q598 606 556 606 Q478 606 424 652 Z" fill="{bz}" stroke-width="7.8"/>'
                f'<path d="M420 648 Q554 592 646 646 L648 668 Q554 614 418 670 Z" fill="{bl}" stroke-width="5.8"/>'
                f'<path d="M438 602 Q552 544 632 600" fill="none" stroke="{bd}" stroke-width="5" opacity=".7"/>'
                + rv([(484, 562), (596, 562), (546, 542), (438, 660), (632, 656)], 4) + nasal)

    if style == "cone":
        return (f'<path d="M432 644 Q438 522 542 442 Q634 522 638 640 Q594 606 558 606 Q486 606 432 644 Z" fill="{bz}" stroke-width="7.8"/>'
                f'<path d="M436 628 Q552 578 634 626" fill="none" stroke="{bl}" stroke-width="6.8" opacity=".85"/>'
                f'<path d="M438 622 Q552 568 632 620 L636 644 Q552 594 434 646 Z" fill="{bd}" stroke-width="5"/>'
                f'<path d="M542 446 Q552 526 556 606 M496 502 Q478 562 464 622 M588 504 Q604 562 616 620" fill="none" stroke="{bd}" stroke-width="5" opacity=".7"/>'
                f'<path d="M536 450 L542 404 L548 450 Z" fill="{ir}" stroke-width="5"/>'
                + cheek + nasal + rv([(504, 562), (582, 562), (442, 692)], 4))

    if style == "swept":
        horn_l = (f'<path d="M448 556 Q390 524 390 442 Q392 362 354 318 Q348 388 358 452 Q368 542 432 592 Z" fill="{ir}" stroke-width="7.6"/>'
                  f'<path d="M424 544 Q378 502 376 432 Q374 382 360 342" fill="none" stroke="{bl}" stroke-width="4.6" opacity=".75"/>')
        horn_r = f'<path d="M618 552 Q664 520 666 446 Q666 376 694 334 Q698 396 688 454 Q678 534 628 582 Z" fill="{mix(ir, "#221638", .22)}" stroke-width="7"/>'
        plume = f'<path d="M546 482 Q504 402 564 332 Q552 402 592 442 Q602 472 572 502 Z" fill="{cr}" stroke-width="7"/><path d="M554 402 Q566 382 572 352" fill="none" stroke="{crl}" stroke-width="4.8" opacity=".7"/>'
        return horn_r + horn_l + dome + plume + cheek + nasal + rv([(552, 560), (484, 590), (602, 590)], 4)

    if style == "skull":
        return (f'<ellipse cx="536" cy="508" rx="34" ry="30" fill="#1c1418" stroke-width="7"/>'
                f'<path d="M512 488 Q536 472 560 488" fill="none" stroke="{ir}" stroke-width="5" opacity=".8"/>'
                f'<path d="M506 518 Q536 536 566 518" fill="none" stroke="{bl}" stroke-width="7"/>'
                f'<path d="M424 666 Q416 542 536 518 Q648 542 642 662 Q598 618 554 618 Q478 618 424 666 Z" fill="{bz}" stroke-width="7.8"/>'
                f'<path d="M438 638 Q552 578 634 636" fill="none" stroke="{bl}" stroke-width="6.8" opacity=".85"/>'
                f'<path d="M546 522 Q556 570 558 620 M492 542 Q480 592 466 638 M594 542 Q604 592 614 636" fill="none" stroke="{bd}" stroke-width="5.8" opacity=".8"/>'
                f'<path d="M534 612 Q532 580 560 576 Q586 580 584 612 Q574 628 560 628 Q544 628 534 612 Z" fill="#efe6cf" stroke-width="5.8"/>'
                f'<circle cx="550" cy="598" r="5.5" fill="#2a1d3a" stroke="none"/><circle cx="570" cy="598" r="5.5" fill="#2a1d3a" stroke="none"/>'
                + rv([(462, 602), (616, 602), (446, 652), (628, 650)], 4)
                + f'<path d="M428 666 L424 726 Q440 740 454 718 L454 666 Z" fill="{bz}" stroke-width="6"/>'
                + f'<path d="M628 662 L636 716 Q624 730 616 712 L618 662 Z" fill="{bd}" stroke-width="5.5"/>')

    if style == "hooded":
        return (f'<path d="M440 520 Q356 474 344 404 Q404 434 456 474 Z" fill="{bz}" stroke-width="7"/>'
                f'<path d="M418 742 Q386 642 430 562 Q474 482 536 478 Q604 482 646 562 Q676 636 650 734 Q644 770 628 790 Q636 696 616 660 Q584 626 544 628 Q490 630 458 664 Q436 702 450 800 Q424 780 418 742 Z" fill="{bz}" stroke-width="7.8"/>'
                f'<path d="M452 658 Q546 606 624 654" fill="none" stroke="{bl}" stroke-width="6.8" opacity=".8"/>'
                f'<path d="M442 700 Q432 780 448 840" fill="none" stroke="{bd}" stroke-width="5" opacity=".65"/>')

    return (dome + f'<path d="M546 478 L534 402 Q598 418 578 510 Z" fill="{cr}" stroke-width="7"/>'
            f'<path d="M550 422 Q572 438 566 492" fill="none" stroke="{crl}" stroke-width="4.8" opacity=".7"/>'
            + cheek + nasal + rv([(550, 560), (484, 592), (602, 592), (442, 694)], 4))


def _side_helm(style, armor, horn_col=None):
    """True side-profile war helmets fitted to side headP (back x=420, crown x=522 y=598, brow x=627 y=664, nose x=660 y=795).
    Zero front cheek-guards or mail ever obstruct the face; nasal bars sit cleanly at the front brow edge."""
    bz, bd, bl, ir = armor["bz"], armor["bd"], armor["bl"], armor["ir"]
    cr, crl = armor["crest"], armor["crest_l"]
    rim = _asura_rim_col(armor)
    spec = mix(bl, "#faf0d4", 0.42)
    rv = lambda pts, r=4.2: _rivets(pts, bl, r)

    dome = (f'<path d="M416 704 C406 588 446 488 532 480 C600 476 638 552 634 656 '
            f'Q576 632 512 636 Q456 642 416 704 Z" fill="{bz}" stroke-width="7.8"/>'
            f'<path d="M426 634 C424 556 462 498 532 490 C578 486 608 524 622 586" fill="none" stroke="{rim}" stroke-width="4.2" opacity=".64"/>'
            f'<path d="M442 588 C452 536 482 502 526 496" fill="none" stroke="{spec}" stroke-width="4.4" opacity=".76"/>'
            f'<path d="M422 678 Q514 606 632 642" fill="none" stroke="{bl}" stroke-width="7" opacity=".88"/>'
            f'<path d="M422 652 Q514 584 630 622 L634 652 Q514 614 418 684 Z" fill="{bd}" stroke-width="5"/>'
            f'<path d="M526 482 Q518 552 514 632" fill="none" stroke="{bd}" stroke-width="5.5" opacity=".75"/>')
    brow_sh = f'<path d="M420 684 Q520 624 632 654 L630 670 Q520 642 422 698 Z" fill="#241428" stroke="none" opacity=".25"/>'
    dome = brow_sh + dome
    ear_cheek = (f'<path d="M454 654 L448 708 Q472 722 496 704 L502 650 Z" fill="{bz}" stroke-width="6.0"/>'
                 f'<path d="M466 664 L464 702" fill="none" stroke="{bl}" stroke-width="3.6" opacity=".76"/>')
    nasal = f'<path d="M620 644 L636 644 L636 672 L622 668 Z" fill="{bd}" stroke-width="4.0"/>'

    if style == "ravana_kirita":
        return (
            # Flush-seated side-profile royal Lanka kirita crown with lotus filigree diadem, cel specular wedge & shadow plane
            f'<path d="M414 662 L452 448 Q530 384 538 374 Q552 386 600 448 L634 646 Q524 618 414 662 Z" fill="{bz}" stroke-width="7.8"/>'
            f'<path d="M544 384 Q572 414 598 452 L628 640 Q584 628 544 624 Z" fill="#7c4a12" stroke="none" opacity=".66"/>'
            f'<path d="M428 650 L462 458 Q496 416 528 392 L492 634 Z" fill="#fff4c4" stroke="none" opacity=".82"/>'
            f'<path d="M412 686 Q524 646 638 672 L636 688 Q524 662 414 702 Z" fill="#241428" stroke="none" opacity=".26"/>'
            f'<path d="M410 658 Q524 616 638 642 L640 674 Q524 648 408 690 Z" fill="{bd}" stroke-width="6.4"/>'
            f'<path d="M418 672 Q524 632 634 656" fill="none" stroke="{spec}" stroke-width="5.0" opacity=".92"/>'
            f'<path d="M428 638 Q462 612 496 626 Q532 604 568 620 Q598 608 626 630" fill="none" stroke="{bl}" stroke-width="4.4" opacity=".88"/>'
            f'<path d="M440 568 Q532 534 612 564 M456 498 Q536 468 596 494" fill="none" stroke="{bl}" stroke-width="6.4" opacity=".90"/>'
            f'<path d="M436 630 L466 466" fill="none" stroke="{spec}" stroke-width="5.2" opacity=".80"/>'
            f'<circle cx="538" cy="374" r="16" fill="{bl}" stroke-width="5.2"/>'
            f'<circle cx="538" cy="374" r="7.2" fill="{cr}" stroke-width="2.4"/>'
            f'<circle cx="535" cy="371" r="2.4" fill="#faf2dc" stroke="none" opacity=".92"/>'
            f'<polygon points="614,628 628,652 614,676 600,652" fill="{cr}" stroke-width="4.4"/>'
            f'<circle cx="612" cy="648" r="2.8" fill="#faf2dc" stroke="none" opacity=".92"/>'
            f'<circle cx="540" cy="526" r="11" fill="#1e8a5c" stroke-width="3.8"/>'
            f'<circle cx="537" cy="523" r="2.8" fill="#faf2dc" stroke="none" opacity=".90"/>'
            + rv([(454, 664), (506, 650), (562, 648)], 4.2)
        )

    if style == "hiranya_crown":
        pts = "M418 644 L424 526 L460 572 L488 476 L516 558 L544 414 L568 556 L594 478 L612 572 L634 528 L634 640"
        return (
            f'<path d="{pts} Q528 612 418 644 Z" fill="{bz}" stroke-width="7.8"/>'
            f'<path d="M440 618 L442 548 M488 600 L492 500 M544 594 V444 M592 600 L590 502 M622 612 L622 550" stroke="{spec}" stroke-width="4.8" opacity=".84" fill="none"/>'
            f'<path d="M416 680 Q528 642 636 672 L634 688 Q528 658 418 696 Z" fill="#241428" stroke="none" opacity=".26"/>'
            f'<path d="M426 626 Q466 602 504 616 Q544 596 584 614 Q612 604 630 622" fill="none" stroke="{bl}" stroke-width="4.2" opacity=".88"/>'
            f'<path d="M414 648 Q528 612 638 642 L638 674 Q528 644 412 684 Z" fill="{bd}" stroke-width="6.8"/>'
            f'<path d="M422 660 Q528 624 632 652" fill="none" stroke="{spec}" stroke-width="4.6" opacity=".88"/>'
            f'<polygon points="616,632 628,654 616,676 604,654" fill="{cr}" stroke-width="4.4"/>'
            f'<circle cx="614" cy="650" r="2.6" fill="#faf2dc" stroke="none" opacity=".92"/>'
            f'<circle cx="544" cy="518" r="10.5" fill="{cr}" stroke-width="3.8"/>'
            f'<circle cx="541" cy="515" r="2.6" fill="#faf2dc" stroke="none" opacity=".90"/>'
            + rv([(456, 660), (506, 644), (558, 642)], 4.0)
            + f'<path d="M454 672 L452 712 Q474 724 496 708 L500 666 Z" fill="{bz}" stroke-width="5.6"/>'
        )

    if style == "kumbha_helm":
        hc = horn_col or "#3a2822"
        far_hc = mix(hc, "#221638", .28)
        far_horn = f'<path d="M562 558 Q638 534 662 448 Q646 416 626 404 Q628 452 596 488 Q568 512 544 530 Z" fill="{far_hc}" stroke-width="7"/>'
        near_horn = (f'<path d="M506 576 Q596 574 624 468 Q604 422 580 404 Q584 458 544 496 Q510 520 482 536 Z" fill="{hc}" stroke-width="7.8"/>'
                     f'<path d="M512 564 Q586 556 610 472" fill="none" stroke="#f2d8a4" stroke-width="4.6" opacity=".82"/>'
                     f'<path d="M492 536 L516 578 L532 572 L506 528 Z" fill="{bl}" stroke-width="4.6"/>')
        spike = f'<path d="M512 482 L530 412 L548 482 Z" fill="{bl}" stroke-width="5.8"/>'
        return far_horn + dome + spike + near_horn + ear_cheek + rv([(454, 646), (528, 616), (594, 624)], 4.2)

    if style == "taraka_helm":
        hc = horn_col or "#4a2448"
        far_hc = mix(hc, "#221638", .28)
        far_horn = (
            f'<path d="M558 552 Q640 508 656 410 Q624 462 582 502 Q556 522 540 532 Z" fill="{far_hc}" stroke-width="6.8"/>'
            f'<path d="M568 542 Q630 502 644 426" fill="none" stroke="#f2d8a4" stroke-width="3.6" opacity=".76" stroke-linecap="round"/>'
        )
        near_horn = (
            f'<path d="M494 574 Q588 532 606 406 Q570 468 524 512 Q496 534 474 544 Z" fill="{hc}" stroke-width="7.6"/>'
            f'<path d="M504 562 Q576 520 594 426" fill="none" stroke="#f2d8a4" stroke-width="4.6" opacity=".88" stroke-linecap="round"/>'
            f'<path d="M514 558 q12 -10 14 -24 M538 538 q10 -10 12 -22 M560 512 q8 -8 10 -20" fill="none" stroke="{bl}" stroke-width="3.8" opacity=".78" stroke-linecap="round"/>'
            f'<path d="M480 540 Q494 560 498 580 L514 574 Q508 552 494 534 Z" fill="{bl}" stroke-width="4.6"/>'
        )
        plume = (
            f'<path d="M496 488 Q526 392 558 486 Z" fill="{cr}" stroke-width="6.4"/>'
            f'<path d="M518 478 Q528 422 538 478" fill="none" stroke="{crl}" stroke-width="3.8" opacity=".88"/>'
            f'<polygon points="616,622 630,646 616,670 602,646" fill="{bz}" stroke="{INK}" stroke-width="3.8"/>'
            f'<circle cx="616" cy="646" r="6.4" fill="{cr}" stroke="{INK}" stroke-width="2.0"/>'
            f'<circle cx="614" cy="644" r="2.0" fill="#faf2dc" stroke="none" opacity=".92"/>'
        )
        return far_horn + plume + dome + near_horn + ear_cheek + nasal + rv([(454, 646), (528, 616), (586, 624)], 4.0)

    if style == "bhasma_helm":
        pts = "M420 646 L428 536 L464 578 L492 486 L518 560 L544 424 L568 558 L592 488 L612 574 L632 534 L632 640"
        return (
            f'<path d="{pts} Q528 614 420 646 Z" fill="{bz}" stroke-width="7.8"/>'
            f'<path d="M442 620 L446 556 M490 602 L494 510 M544 596 V452 M590 602 L588 512 M620 614 L620 556" stroke="{spec}" stroke-width="4.6" opacity=".84" fill="none"/>'
            f'<path d="M418 680 Q528 644 634 674 L632 690 Q528 660 420 696 Z" fill="#241428" stroke="none" opacity=".26"/>'
            f'<path d="M426 628 Q466 604 504 618 Q544 598 584 616 Q610 606 628 624" fill="none" stroke="{bl}" stroke-width="4.0" opacity=".86"/>'
            f'<path d="M416 650 Q528 614 636 644 L636 676 Q528 646 414 684 Z" fill="{bd}" stroke-width="6.8"/>'
            f'<path d="M424 662 Q528 626 630 654" fill="none" stroke="{spec}" stroke-width="4.6" opacity=".88"/>'
            f'<polygon points="614,634 626,654 614,674 602,654" fill="{cr}" stroke-width="4.4"/>'
            f'<circle cx="544" cy="522" r="10.5" fill="{cr}" stroke-width="3.8"/>'
            + rv([(456, 662), (506, 646), (558, 644)], 4.0)
        )

    if style in ("horned", "mahisha_horned"):
        hc = horn_col if style == "mahisha_horned" and horn_col else ir
        hcl = mix(hc, "#f2d8a4", .52)
        far_hc = mix(hc, "#221638", .28)
        rim_h = "#f6e2b4"
        # True 2.5D sweeping water-buffalo war horns in side profile: parallel-perspective S-curves sweeping boldly forward-upward & curving back at the tips with 6 sculpted rib rings & flush temple ferrules
        far_horn = (
            f'<path d="M562 560 Q684 568 744 456 Q770 392 718 326 Q706 404 648 464 Q600 502 548 522 Z" fill="{far_hc}" stroke-width="7.6"/>'
            f'<path d="M572 548 Q676 550 730 456 Q748 404 716 346" fill="none" stroke="{rim_h}" stroke-width="4.8" opacity=".82" stroke-linecap="round"/>'
            f'<path d="M594 550 q16 -10 22 -28 M628 538 q16 -10 22 -26 M660 518 q14 -8 20 -24 M690 488 q12 -8 16 -22" fill="none" stroke="{bl}" stroke-width="4.0" opacity=".72" stroke-linecap="round"/>'
        )
        near_horn = (
            f'<path d="M492 588 Q622 612 698 486 Q734 414 676 340 Q662 426 594 490 Q542 528 484 544 Z" fill="{mix(hc, "#4a3838", .22)}" stroke-width="8.4"/>'
            f'<path d="M504 578 Q616 594 684 484 Q712 422 674 360" fill="none" stroke="{rim_h}" stroke-width="6.0" opacity=".94" stroke-linecap="round"/>'
            f'<path d="M518 556 Q600 560 652 480" fill="none" stroke="{hcl}" stroke-width="4.4" opacity=".82"/>'
            # 6 bold sculpted buffalo-horn growth-rib rings (gold highlight + dark ink groove)
            f'<path d="M524 584 q16 -12 22 -34 M556 582 q16 -12 22 -32 M590 572 q16 -12 20 -30 M622 552 q14 -10 18 -28 M650 524 q12 -10 16 -26 M674 490 q10 -8 12 -22" fill="none" stroke="{bl}" stroke-width="4.8" opacity=".88" stroke-linecap="round"/>'
            f'<path d="M518 582 q16 -12 22 -32 M550 580 q16 -12 22 -30 M584 570 q16 -12 20 -28 M616 550 q14 -10 18 -26" fill="none" stroke="{INK}" stroke-width="2.8" opacity=".68"/>'
            # Heavy gilded riveted temple horn-socket ferrule collar seating horn flush to helm dome
            f'<path d="M478 540 Q498 564 504 596 L526 592 Q518 556 498 532 Z" fill="{bl}" stroke="{INK}" stroke-width="5.2"/>'
            + rv([(492, 546), (502, 566), (512, 584)], 3.5)
        )
        crest = (
            f'<path d="M494 488 Q532 404 570 488 Z" fill="{cr}" stroke-width="6.4"/>'
            f'<path d="M522 480 Q532 428 542 480" fill="none" stroke="{crl}" stroke-width="4.2" opacity=".90"/>'
            # Ornate frontal brow-guard ruby medallion
            f'<polygon points="618,622 632,646 618,670 604,646" fill="{bz}" stroke="{INK}" stroke-width="4.0"/>'
            f'<circle cx="618" cy="646" r="6.8" fill="{cr}" stroke="{INK}" stroke-width="2.2"/>'
            f'<circle cx="616" cy="644" r="2.2" fill="#faf2dc" stroke="none" opacity=".92"/>'
        )
        brow_lock = (
            f'<path d="M416 676 Q522 624 634 652 L636 676 Q522 648 414 700 Z" fill="{bd}" stroke="{INK}" stroke-width="5.6"/>'
            f'<path d="M422 686 Q522 636 630 662" fill="none" stroke="{spec}" stroke-width="3.6" opacity=".88"/>'
        )
        return far_horn + dome + brow_lock + crest + near_horn + ear_cheek + nasal + rv([(454, 666), (528, 644), (586, 650), (474, 700)], 4.2)

    if style == "crown":
        plume_front = (f'<path d="M614 558 Q664 526 654 444 Q634 490 604 524 Z" fill="{mix(cr, "#221638", .18)}" stroke-width="6.2"/>'
                       f'<path d="M622 538 Q648 504 644 458" fill="none" stroke="{crl}" stroke-width="3.8" opacity=".62"/>')
        plume_back = (f'<path d="M462 566 Q372 528 380 424 Q418 480 474 524 Z" fill="{cr}" stroke-width="7"/>'
                      f'<path d="M448 542 Q394 502 392 444" fill="none" stroke="{crl}" stroke-width="4.8" opacity=".78"/>')
        pts = ("M422 642 L426 552 L458 590 L482 496 L512 566 L544 440 "
               "L568 564 L596 498 L614 584 L634 548 L634 640")
        return (plume_front + plume_back
                + f'<path d="{pts} Q532 612 422 642 Z" fill="{bz}" stroke-width="7.8"/>'
                f'<path d="M440 618 L442 564 M482 600 L492 522 M544 596 V472 M592 600 L588 524 M622 614 L622 562" stroke="{spec}" stroke-width="5.2" opacity=".84" fill="none"/>'
                f'<path d="M418 684 Q528 644 634 674 L632 690 Q528 660 420 700 Z" fill="#241428" stroke="none" opacity=".26"/>'
                f'<path d="M428 628 Q468 604 506 618 Q544 598 584 616 Q610 606 628 624" fill="none" stroke="{bl}" stroke-width="4.2" opacity=".88"/>'
                f'<path d="M416 654 Q528 614 636 644 L636 676 Q528 646 414 688 Z" fill="{bz}" stroke-width="7.8"/>'
                f'<path d="M422 666 Q528 626 632 654" fill="none" stroke="{spec}" stroke-width="4.8" opacity=".88"/>'
                f'<path d="M614 634 L626 654 L614 674 L602 654 Z" fill="#c0392b" stroke-width="4.5"/>'
                f'<circle cx="612" cy="650" r="2.4" fill="#faf2dc" stroke="none" opacity=".92"/>'
                f'<circle cx="544" cy="524" r="10" fill="#5a2a8a" stroke-width="4"/>'
                f'<circle cx="541" cy="521" r="2.4" fill="#faf2dc" stroke="none" opacity=".90"/>'
                + rv([(456, 662), (506, 646), (558, 644)], 4)
                + f'<path d="M416 686 Q528 650 636 676" fill="none" stroke="{bl}" stroke-width="4.2" opacity=".90" stroke-linecap="round"/>'
                + f'<path d="M454 674 L452 714 Q474 726 496 710 L500 668 Z" fill="{bz}" stroke-width="5.6"/>')

    if style == "cap":
        mail_back = (f'<path d="M414 684 L402 818 Q444 846 498 812 L506 676 Z" fill="{bd}" stroke-width="6.8"/>'
                     + "".join(f'<circle cx="{420 + 16 * (i % 5)}" cy="{700 + (i // 5) * 20}" r="3.6" fill="{ir}" stroke="none"/>' for i in range(25)))
        cap_dome = (f'<path d="M414 688 C406 588 450 516 530 512 C600 508 638 574 634 652 '
                    f'Q572 628 510 634 Q454 640 414 688 Z" fill="{bz}" stroke-width="7.8"/>'
                    f'<path d="M410 682 Q518 614 638 646 L640 668 Q518 636 408 704 Z" fill="{bl}" stroke-width="5.8"/>'
                    f'<path d="M432 624 Q520 562 622 612" fill="none" stroke="{bd}" stroke-width="5" opacity=".7"/>')
        return mail_back + cap_dome + nasal + rv([(466, 586), (536, 558), (596, 584), (444, 676), (618, 654)], 4)

    if style == "cone":
        cone_dome = (f'<path d="M420 682 C422 574 472 486 530 442 C586 486 632 562 634 650 '
                     f'Q574 628 514 634 Q462 640 420 682 Z" fill="{bz}" stroke-width="7.8"/>'
                     f'<path d="M424 662 Q522 606 632 636" fill="none" stroke="{bl}" stroke-width="6.5" opacity=".85"/>'
                     f'<path d="M424 652 Q522 596 630 626 L634 652 Q522 622 420 680 Z" fill="{bd}" stroke-width="5"/>'
                     f'<path d="M530 446 L526 626 M484 510 Q470 572 462 636 M574 510 Q590 570 600 626" fill="none" stroke="{bd}" stroke-width="5" opacity=".7"/>'
                     f'<path d="M524 448 L530 402 L536 448 Z" fill="{ir}" stroke-width="5"/>')
        return cone_dome + ear_cheek + nasal + rv([(496, 574), (566, 574), (484, 704)], 4)

    if style == "swept":
        far_horn = f'<path d="M562 548 Q604 514 606 436 Q606 370 634 330 Q638 392 628 448 Q618 524 574 574 Z" fill="{mix(ir, "#221638", .28)}" stroke-width="6.8"/>'
        near_horn = (f'<path d="M512 564 Q456 528 456 444 Q456 368 416 322 Q410 392 422 456 Q434 544 494 594 Z" fill="{ir}" stroke-width="7.6"/>'
                     f'<path d="M490 548 Q444 504 442 434 Q440 384 424 344" fill="none" stroke="{bl}" stroke-width="4.6" opacity=".75"/>')
        plume = f'<path d="M528 482 Q478 402 536 334 Q526 404 566 444 Q576 474 548 502 Z" fill="{cr}" stroke-width="7"/><path d="M534 404 Q544 382 550 354" fill="none" stroke="{crl}" stroke-width="4.8" opacity=".7"/>'
        return far_horn + dome + plume + near_horn + ear_cheek + nasal + rv([(454, 646), (528, 616), (594, 624)], 4)

    if style == "skull":
        cap = (f'<ellipse cx="514" cy="508" rx="34" ry="30" fill="#1c1418" stroke-width="7"/>'
               f'<path d="M490 488 Q514 472 538 488" fill="none" stroke="{ir}" stroke-width="5" opacity=".8"/>'
               f'<path d="M484 518 Q514 536 544 518" fill="none" stroke="{bl}" stroke-width="6.8"/>'
               f'<path d="M416 692 C408 588 448 522 528 518 C598 516 638 576 634 658 Q574 632 512 638 Q454 644 416 692 Z" fill="{bz}" stroke-width="7.8"/>'
               f'<path d="M426 664 Q518 606 630 644" fill="none" stroke="{bl}" stroke-width="6.5" opacity=".85"/>'
               f'<path d="M524 522 L520 634 M474 544 Q464 596 456 648 M576 544 Q586 594 596 638" fill="none" stroke="{bd}" stroke-width="5.5" opacity=".8"/>'
               f'<path d="M566 616 Q564 584 590 580 Q614 584 612 616 Q604 632 590 632 Q576 632 566 616 Z" fill="#efe6cf" stroke-width="5.5"/>'
               f'<circle cx="582" cy="602" r="5" fill="#2a1d3a" stroke="none"/><circle cx="600" cy="602" r="5" fill="#2a1d3a" stroke="none"/>')
        return cap + ear_cheek + rv([(454, 624), (532, 608), (484, 704)], 4)

    if style == "hooded":
        return (f'<path d="M430 532 Q342 486 322 414 Q388 442 446 482 Z" fill="{bz}" stroke-width="7"/>'
                f'<path d="M412 754 C394 644 424 538 492 488 C552 464 622 508 638 618 L634 662 '
                f'Q580 626 520 638 Q476 654 472 722 Q472 790 510 832 L462 842 Q420 812 412 754 Z" fill="{bz}" stroke-width="7.8"/>'
                f'<path d="M442 668 Q526 610 626 646" fill="none" stroke="{bl}" stroke-width="6.5" opacity=".8"/>'
                f'<path d="M446 588 Q434 676 446 764 M478 552 Q462 630 468 700" fill="none" stroke="{bd}" stroke-width="5" opacity=".68"/>')

    crest = (f'<path d="M528 480 Q462 406 408 424 Q444 468 430 534 Q478 518 528 504 Z" fill="{cr}" stroke-width="7"/>'
             f'<path d="M510 448 Q466 436 442 468" fill="none" stroke="{crl}" stroke-width="4.8" opacity=".75"/>')
    return crest + dome + ear_cheek + nasal + rv([(454, 646), (528, 616), (594, 624), (484, 704)], 4)



def _asura_armor_style(name):
    """Map an Asura name to its historically grounded v80.0.0 war-armour archetype."""
    if name in ("ravana", "mahisha", "shumbha", "nishumbha", "kumbhakarna", "bhasmasura", "hiranyakashipu", "tarakasura"):
        return name
    if name in ("dhumralochana", "chanda", "munda"):
        return "general"
    return "soldier"


def _demon_crest_medallion(cx, cy, sc, armor, vw="front"):
    """Embossed golden Kirtimukha / Lankan demon-crest breastplate emblem for Ravana across front, 3/4, and side."""
    sx = 0.62 if vw == "side" else (0.88 if vw == "three_quarter" else 1.0)
    rays = "".join(
        f'<path d="M{46 * math.cos(a):.1f} {46 * math.sin(a):.1f} L{66 * math.cos(a):.1f} {66 * math.sin(a):.1f} '
        f'L{48 * math.cos(a + 0.19):.1f} {48 * math.sin(a + 0.19):.1f} Z" fill="#d49a38" stroke="{INK}" stroke-width="2.2"/>'
        for a in [i * math.pi / 6.0 for i in range(12)]
    )
    return (
        f'<g transform="translate({cx:.1f} {cy:.1f}) scale({sc * sx:.3f} {sc:.3f})">'
        + rays
        + f'<circle r="48" fill="#9b2a1c" stroke="{INK}" stroke-width="4.4"/>'
        + f'<circle r="41" fill="#d49a38" stroke="{INK}" stroke-width="3.6"/>'
        # Embossed golden demon-face (Kirtimukha) mask with flared horns, fiery ruby eyes & ivory fangs
        + f'<path d="M-32 -10 C-36 -32 -18 -42 0 -42 C18 -42 36 -32 32 -10 C34 12 20 30 0 34 C-20 30 -34 12 -32 -10 Z" fill="#f0d284" stroke="{INK}" stroke-width="3.8"/>'
        + f'<path d="M-24 -32 Q-38 -52 -18 -56 Q-12 -44 -10 -34 M24 -32 Q38 -52 18 -56 Q12 -44 10 -34" fill="#d49a38" stroke="{INK}" stroke-width="3.2"/>'
        + f'<path d="M-28 -16 Q-14 -30 -3 -18 L-3 -8 Q-14 -6 -28 -16 Z M28 -16 Q14 -30 3 -18 L3 -8 Q14 -6 28 -16 Z" fill="#422832" stroke="{INK}" stroke-width="2.4"/>'
        + f'<circle cx="-13" cy="-14" r="4.6" fill="#9b2a1c" stroke="{INK}" stroke-width="1.6"/>'
        + f'<circle cx="13" cy="-14" r="4.6" fill="#9b2a1c" stroke="{INK}" stroke-width="1.6"/>'
        + '<circle cx="-14.5" cy="-15.5" r="1.6" fill="#faf0d4" stroke="none"/>'
        + '<circle cx="11.5" cy="-15.5" r="1.6" fill="#faf0d4" stroke="none"/>'
        + _as_gem(0, -28, 4.4, "#9b2a1c", "#f0d284")
        + f'<path d="M-20 8 Q0 20 20 8 L16 24 Q0 30 -16 24 Z" fill="#3a261c" stroke="{INK}" stroke-width="2.8"/>'
        + f'<path d="M-16 11 L-12 24 L-7 13 Z M16 11 L12 24 L7 13 Z" fill="#faf0d4" stroke="{INK}" stroke-width="1.8"/>'
        + '</g>'
    )


def _asura_chest_overlay_svg(style, armor, vw="front"):
    """Character-specific authentic epic Asura breastplate overlays across front, 3/4, and side views."""
    bz, bd, bl, ir, cr = armor["bz"], armor["bd"], armor["bl"], armor["ir"], armor["crest"]
    spec = mix(bl, "#faf0d4", 0.45)
    shd = mix(bd, "#221638", 0.36)

    if style == "ravana":
        # Lankan royal war kavacha: embossed golden demon-crest breastplate + crimson-gold filigree chest panels
        if vw == "side":
            return (
                f'<path d="M466 1018 Q544 1044 636 1014 M468 1134 Q544 1158 618 1134" fill="none" stroke="#d49a38" stroke-width="6.2" opacity=".92"/>'
                f'<path d="M474 1084 L544 1112 L620 1082 M474 1170 L544 1196 L614 1170" fill="none" stroke="#9b2a1c" stroke-width="4.4" opacity=".88"/>'
                + _demon_crest_medallion(608, 1048, 0.88, armor, vw="side")
            )
        if vw == "three_quarter":
            return (
                f'<path d="M412 1018 Q552 1062 666 1018 M414 1138 Q554 1174 660 1138" fill="none" stroke="#d49a38" stroke-width="6.4" opacity=".92"/>'
                f'<path d="M424 1088 L556 1126 L658 1088 M428 1174 L556 1208 L652 1174" fill="none" stroke="#9b2a1c" stroke-width="4.6" opacity=".88"/>'
                + _demon_crest_medallion(556, 1054, 0.96, armor, vw="three_quarter")
            )
        return (
            f'<path d="M406 1016 Q540 1064 674 1016 M412 1138 Q540 1176 668 1138" fill="none" stroke="#d49a38" stroke-width="6.6" opacity=".92"/>'
            f'<path d="M418 1086 L540 1128 L662 1086 M424 1174 L540 1210 L656 1174" fill="none" stroke="#9b2a1c" stroke-width="4.8" opacity=".88"/>'
            + _demon_crest_medallion(540, 1054, 1.02, armor, vw="front")
        )

    if style == "mahisha":
        # Heavy ribbed warm-sepia/bronze spiked war-plate + bold riveted channavira battle straps + horned bull boss
        if vw == "side":
            ribs = "".join(
                f'<path d="M452 {1064 + 42 * i} L556 {1102 + 42 * i} L642 {1068 + 42 * i}" fill="none" stroke="#3a261c" stroke-width="8.5" stroke-linejoin="round"/>'
                f'<path d="M458 {1057 + 42 * i} L556 {1094 + 42 * i} L638 {1062 + 42 * i}" fill="none" stroke="#d49a38" stroke-width="3.6" opacity=".88"/>'
                for i in range(4)
            )
            flank_spikes = (
                f'<path d="M446 1088 L420 1072 L454 1112 Z M448 1152 L424 1142 L456 1176 Z" fill="#422832" stroke="{INK}" stroke-width="4.2"/>'
            )
            channavira = (
                f'<path d="M474 934 Q550 1066 616 1244" fill="none" stroke="#3a261c" stroke-width="20" stroke-linecap="round"/>'
                f'<path d="M474 934 Q550 1066 616 1244" fill="none" stroke="#9b2a1c" stroke-width="11" stroke-linecap="round"/>'
                f'<path d="M474 934 Q550 1066 616 1244" fill="none" stroke="#d49a38" stroke-width="3.2" stroke-dasharray="10 10"/>'
                # Horned bull sternum boss
                f'<path d="M588 1020 Q574 996 592 986 Q602 1004 612 1012 M636 1020 Q650 996 632 986 Q622 1004 612 1012" fill="#d49a38" stroke="{INK}" stroke-width="3.4"/>'
                f'<ellipse cx="612" cy="1032" rx="22" ry="26" fill="#3a261c" stroke="{INK}" stroke-width="4.8"/>'
                f'<ellipse cx="612" cy="1032" rx="13" ry="16" fill="#9b2a1c" stroke="#d49a38" stroke-width="3.2"/>'
            )
            return ribs + flank_spikes + channavira
        if vw == "three_quarter":
            ribs = "".join(
                f'<path d="M402 {1066 + 42 * i} L556 {1112 + 42 * i} L668 {1068 + 42 * i}" fill="none" stroke="#3a261c" stroke-width="9.0" stroke-linejoin="round"/>'
                f'<path d="M408 {1059 + 42 * i} L556 {1104 + 42 * i} L664 {1061 + 42 * i}" fill="none" stroke="#d49a38" stroke-width="3.6" opacity=".88"/>'
                for i in range(4)
            )
            flank_spikes = (
                f'<path d="M390 1086 L356 1066 L396 1114 Z M396 1152 L364 1140 L404 1178 Z '
                f'M676 1086 L706 1068 L670 1112 Z M670 1150 L698 1138 L664 1176 Z" fill="#422832" stroke="{INK}" stroke-width="4.4"/>'
            )
            channavira = (
                f'<path d="M422 942 L648 1240 M646 944 L420 1238" fill="none" stroke="#3a261c" stroke-width="20" stroke-linecap="round"/>'
                f'<path d="M422 942 L648 1240 M646 944 L420 1238" fill="none" stroke="#9b2a1c" stroke-width="11" stroke-linecap="round"/>'
                f'<path d="M422 942 L648 1240 M646 944 L420 1238" fill="none" stroke="#d49a38" stroke-width="3.2" stroke-dasharray="10 10"/>'
                f'<path d="M524 1022 Q504 992 526 980 Q540 1002 556 1012 M588 1022 Q608 992 586 980 Q572 1002 556 1012" fill="#d49a38" stroke="{INK}" stroke-width="3.8"/>'
                f'<circle cx="556" cy="1036" r="28" fill="#3a261c" stroke="{INK}" stroke-width="5.0"/>'
                f'<circle cx="556" cy="1036" r="17" fill="#9b2a1c" stroke="#d49a38" stroke-width="3.6"/>'
                f'<circle cx="551" cy="1030" r="4.0" fill="#faf0d4" stroke="none" opacity=".90"/>'
            )
            return ribs + flank_spikes + channavira
        # Front view
        ribs = "".join(
            f'<path d="M402 {1066 + 42 * i} L540 {1114 + 42 * i} L678 {1066 + 42 * i}" fill="none" stroke="#3a261c" stroke-width="9.5" stroke-linejoin="round"/>'
            f'<path d="M408 {1059 + 42 * i} L540 {1106 + 42 * i} L672 {1059 + 42 * i}" fill="none" stroke="#d49a38" stroke-width="3.8" opacity=".88"/>'
            for i in range(4)
        )
        flank_spikes = (
            f'<path d="M388 1086 L354 1066 L396 1114 Z M396 1152 L362 1140 L404 1178 Z '
            f'M692 1086 L726 1066 L684 1114 Z M684 1152 L718 1140 L676 1178 Z" fill="#422832" stroke="{INK}" stroke-width="4.4"/>'
        )
        channavira = (
            f'<path d="M424 942 L656 1242 M656 942 L424 1242" fill="none" stroke="#3a261c" stroke-width="21" stroke-linecap="round"/>'
            f'<path d="M424 942 L656 1242 M656 942 L424 1242" fill="none" stroke="#9b2a1c" stroke-width="11.5" stroke-linecap="round"/>'
            f'<path d="M424 942 L656 1242 M656 942 L424 1242" fill="none" stroke="#d49a38" stroke-width="3.4" stroke-dasharray="10 10"/>'
            f'<path d="M506 1022 Q486 992 508 980 Q524 1002 540 1012 M574 1022 Q594 992 572 980 Q556 1002 540 1012" fill="#d49a38" stroke="{INK}" stroke-width="4.0"/>'
            f'<circle cx="540" cy="1036" r="30" fill="#3a261c" stroke="{INK}" stroke-width="5.2"/>'
            f'<circle cx="540" cy="1036" r="18" fill="#9b2a1c" stroke="#d49a38" stroke-width="3.8"/>'
            f'<circle cx="534" cy="1030" r="4.2" fill="#faf0d4" stroke="none" opacity=".92"/>'
        )
        return ribs + flank_spikes + channavira

    if style == "shumbha":
        # Imperial antique-gold & deep plum-iron diamond-quilted yoke + plum-crimson royal sunburst crest
        cx = 612 if vw == "side" else (556 if vw == "three_quarter" else 540)
        x0 = 468 if vw == "side" else (418 if vw == "three_quarter" else 420)
        x1 = 626 if vw == "side" else (654 if vw == "three_quarter" else 660)
        scales = "".join(
            f'<polygon points="{x},{y - 14} {x + 14},{y} {x},{y + 14} {x - 14},{y}" fill="#422832" stroke="#d49a38" stroke-width="2.6" opacity=".88"/>'
            for y in (1096, 1146, 1196)
            for x in range(x0 + 24, x1 - 14, 38)
        )
        return (
            scales
            + f'<path d="M{cx - 46} 1026 L{cx} 992 L{cx + 46} 1026 L{cx} 1068 Z" fill="#422832" stroke="#d49a38" stroke-width="4.6"/>'
            + _as_gem(cx, 1030, 11.5, "#7a2448", "#f0d284")
        )

    if style == "nishumbha":
        # Heavy deep plum-iron & warm sepia X-braced juggernaut chestguard with heavy rivets & spiked central boss
        if vw == "side":
            return (
                f'<path d="M462 948 L628 1226 M456 1188 L636 968" fill="none" stroke="#422832" stroke-width="18" stroke-linecap="round"/>'
                f'<path d="M462 948 L628 1226 M456 1188 L636 968" fill="none" stroke="#b89888" stroke-width="4.2" opacity=".82"/>'
                + _rivets([(486, 988), (526, 1056), (576, 1140), (496, 1138), (590, 1022)], "#d49a38", 5.2)
                + f'<polygon points="612,994 636,1030 612,1066 588,1030" fill="#422832" stroke="#d49a38" stroke-width="4.2"/>'
            )
        cx = 556 if vw == "three_quarter" else 540
        return (
            f'<path d="M416 948 L664 1236 M664 948 L416 1236" fill="none" stroke="#422832" stroke-width="20" stroke-linecap="round"/>'
            f'<path d="M416 948 L664 1236 M664 948 L416 1236" fill="none" stroke="#b89888" stroke-width="4.6" opacity=".82"/>'
            + _rivets([(446, 984), (492, 1036), (620, 1036), (638, 1204), (442, 1204), (492, 1150), (610, 1150)], "#d49a38", 5.4)
            + f'<polygon points="{cx},994 {cx + 36},1034 {cx},{1074} {cx - 36},1034" fill="#422832" stroke="#d49a38" stroke-width="4.8"/>'
            + _as_gem(cx, 1034, 10.5, "#9b2a1c", "#d49a38")
        )

    if style == "kumbhakarna":
        # Colossal riveted sepia-bronze siege chestguard with heavy horizontal bolt-bands
        x0 = 450 if vw == "side" else (398 if vw == "three_quarter" else 396)
        x1 = 640 if vw == "side" else (668 if vw == "three_quarter" else 684)
        cx = 610 if vw == "side" else (556 if vw == "three_quarter" else 540)
        bands = "".join(
            f'<path d="M{x0 + 8} {y} Q{cx} {y + 24} {x1 - 8} {y}" fill="none" stroke="#3a261c" stroke-width="14" stroke-linecap="round"/>'
            f'<path d="M{x0 + 14} {y - 3} Q{cx} {y + 20} {x1 - 14} {y - 3}" fill="none" stroke="#d49a38" stroke-width="3.6" opacity=".86"/>'
            for y in (1088, 1154, 1216)
        )
        studs = _rivets([(x, y + 10) for y in (1088, 1154, 1216) for x in range(x0 + 36, x1 - 20, 56)], "#f0d284", 5.0)
        return bands + studs + f'<circle cx="{cx}" cy="1034" r="30" fill="#3a261c" stroke="#d49a38" stroke-width="5.2"/>' + _as_gem(cx, 1034, 12.0, "#9b2a1c", "#f0d284")

    if style == "bhasmasura":
        # Ember-charred sepia-bronze fluted chestguard with glowing crimson trident-flame chest sigil
        cx = 608 if vw == "side" else (556 if vw == "three_quarter" else 540)
        flutes = "".join(
            f'<path d="M{cx + dx} 1076 V1236" stroke="#3a261c" stroke-width="5.2" opacity=".76"/>'
            f'<path d="M{cx + dx - 3} 1080 V1232" stroke="#d49a38" stroke-width="2.2" opacity=".68"/>'
            for dx in ((-52, -26, 0, 26) if vw == "side" else (-92, -56, -24, 24, 56, 92))
        )
        sigil = (
            f'<path d="M{cx} 986 L{cx + 12} 1024 L{cx + 32} 1002 L{cx + 22} 1044 L{cx} 1078 L{cx - 22} 1044 L{cx - 32} 1002 L{cx - 12} 1024 Z" '
            f'fill="#9b2a1c" stroke="#d49a38" stroke-width="3.8"/>'
            f'<path d="M{cx} 1002 L{cx + 9} 1034 L{cx} 1060 L{cx - 9} 1034 Z" fill="#e07454" stroke="none"/>'
        )
        return flutes + sigil

    if style == "hiranyakashipu":
        # Radiant antique-gold solar-ray embossed breastplate
        cx = 612 if vw == "side" else (556 if vw == "three_quarter" else 540)
        rays = "".join(
            f'<path d="M{cx + 30 * math.cos(a):.1f} {1032 + 30 * math.sin(a):.1f} L{cx + 68 * math.cos(a):.1f} {1032 + 68 * math.sin(a):.1f}" '
            f'stroke="#f0d284" stroke-width="4.4" stroke-linecap="round" opacity=".88"/>'
            for a in [i * math.pi / 6.0 for i in range(12)]
        )
        return rays + _as_gem(cx, 1032, 13.0, "#9b2a1c", "#f0d284")

    if style == "tarakasura":
        # Deep plum-iron & antique-gold crescent-crested cuirass with diagonal channavira straps
        cx = 612 if vw == "side" else (556 if vw == "three_quarter" else 540)
        straps = (
            f'<path d="M474 942 L614 1236" fill="none" stroke="#422832" stroke-width="15" stroke-linecap="round"/>'
            f'<path d="M474 942 L614 1236" fill="none" stroke="#d49a38" stroke-width="3.8" stroke-dasharray="12 8"/>'
            if vw == "side" else
            f'<path d="M424 944 L654 1236 M654 944 L424 1236" fill="none" stroke="#422832" stroke-width="15" stroke-linecap="round"/>'
            f'<path d="M424 944 L654 1236 M654 944 L424 1236" fill="none" stroke="#d49a38" stroke-width="3.8" stroke-dasharray="12 8"/>'
        )
        crescent = (
            f'<path d="M{cx - 32} 1020 A32 32 0 1 0 {cx + 32} 1020 A24 22 0 1 1 {cx - 32} 1020 Z" fill="#d49a38" stroke="{INK}" stroke-width="3.6"/>'
            + _as_gem(cx, 1024, 9.5, "#8e2848", "#f0d284")
        )
        return straps + crescent

    if style == "general":
        cx = 612 if vw == "side" else (556 if vw == "three_quarter" else 540)
        return (
            _rivets([(cx - 48, 1096), (cx + 48, 1096), (cx - 42, 1166), (cx + 42, 1166)], spec, 4.4)
            + f'<polygon points="{cx},1000 {cx + 26},1030 {cx},1060 {cx - 26},1030" fill="{bd}" stroke="{bl}" stroke-width="3.6"/>'
        )
    return ""


def _asura_pauldron_extra_svg(style, sg, armor, vw="front", g_body=None, g_paul=None):
    """Character-specific authentic Asura pauldron cresting (Ravana triple-tiered spiked, Mahisha horn-crested, Shumbha winged spire, Nishumbha anvil double-spike, Kumbhakarna tusk-spiked, Bhasmasura flame-spiked, Tarakasura crescent-blade)."""
    bz, bd, bl, ir, cr = armor["bz"], armor["bd"], armor["bl"], armor["ir"], armor["crest"]
    spec = mix(bl, "#faf0d4", 0.46)
    spike_hl = mix(ir, "#f4ead4", 0.48)

    if vw == "side":
        px, py, sd = 516, 948, -1
    elif vw == "three_quarter":
        px, py, sd = (368, 948, -1) if sg < 0 else (686, 948, 1)
    else:
        px, py, sd = 540 + sg * 168, 948, sg

    if style == "ravana":
        # Third ornate Lankan scalloped gold tier + secondary curved royal war-spike + crimson lotus crest
        return (
            f'<path d="M{px + sd * 56} {py + 62} Q{px + sd * 62} {py + 22} {px - sd * 38} {py + 24} L{px - sd * 46} {py + 88} Q{px + sd * 30} {py + 96} {px + sd * 56} {py + 62} Z" fill="#9b2a1c" stroke="{INK}" stroke-width="5.2" opacity=".92"/>'
            f'<path d="M{px + sd * 46} {py + 62} Q{px + sd * 12} {py + 84} {px - sd * 34} {py + 76}" fill="none" stroke="#d49a38" stroke-width="5.2"/>'
            f'<path d="M{px + sd * 24} {py - 32} L{px + sd * 78} {py - 84} L{px - sd * 8} {py - 28} Z" fill="#d49a38" stroke="{INK}" stroke-width="4.6" stroke-linejoin="round"/>'
            f'<path d="M{px + sd * 20} {py - 36} L{px + sd * 68} {py - 76}" stroke="#faf0d4" stroke-width="2.6" opacity=".88"/>'
            + _as_gem(px, py + 18, 9.2, "#9b2a1c", "#f0d284")
        )

    if style == "mahisha":
        # Sweeping ribbed buffalo-horn pauldron crest bolted with antique-gold ferrule
        return (
            f'<path d="M{px + sd * 12} {py - 26} C{px + sd * 68} {py - 46} {px + sd * 92} {py - 92} {px + sd * 56} {py - 122} '
            f'C{px + sd * 60} {py - 84} {px + sd * 36} {py - 56} {px - sd * 16} {py - 34} Z" fill="#3a261c" stroke="{INK}" stroke-width="5.2"/>'
            f'<path d="M{px + sd * 30} {py - 46} Q{px + sd * 58} {py - 72} {px + sd * 56} {py - 108}" fill="none" stroke="#b89878" stroke-width="3.2" opacity=".78"/>'
            f'<path d="M{px - sd * 14} {py - 32} Q{px + sd * 6} {py - 44} {px + sd * 24} {py - 26} L{px + sd * 16} {py - 16} Q{px} {py - 28} {px - sd * 20} {py - 22} Z" fill="#d49a38" stroke="{INK}" stroke-width="3.6"/>'
            + _rivets([(px + sd * 26, py + 24), (px - sd * 22, py + 24), (px + sd * 4, py + 46)], "#d49a38", 4.0)
            + _as_gem(px, py + 18, 8.5, "#9b2a1c", "#d49a38")
        )

    if style == "shumbha":
        # Winged plum-iron & antique-gold spire pauldron
        return (
            f'<path d="M{px + sd * 16} {py - 30} L{px + sd * 70} {py - 96} L{px + sd * 36} {py - 20} L{px + sd * 74} {py - 42} L{px + sd * 16} {py + 4} Z" fill="#422832" stroke="#d49a38" stroke-width="3.8"/>'
            + _as_gem(px, py + 18, 8.8, "#7a2448", "#f0d284")
        )

    if style == "nishumbha":
        # Brutal double-spiked deep plum-iron anvil pauldron with heavy brass rivets
        return (
            f'<path d="M{px + sd * 6} {py - 34} L{px + sd * 38} {py - 92} L{px - sd * 16} {py - 30} Z '
            f'M{px + sd * 34} {py - 18} L{px + sd * 84} {py - 54} L{px + sd * 24} {py + 6} Z" fill="#422832" stroke="{INK}" stroke-width="4.4"/>'
            + _rivets([(px - sd * 22, py + 12), (px + sd * 24, py + 12), (px, py + 42)], "#d49a38", 4.4)
        )

    if style == "kumbhakarna":
        # Tusk-spiked colossal bronze-sepia siege pauldron
        return (
            f'<path d="M{px + sd * 20} {py - 28} Q{px + sd * 74} {py - 56} {px + sd * 68} {py - 102} Q{px + sd * 36} {py - 64} {px - sd * 10} {py - 32} Z" fill="#e8dcc0" stroke="{INK}" stroke-width="4.6"/>'
            + _rivets([(px - sd * 20, py + 24), (px + sd * 22, py + 24)], "#d49a38", 4.6)
        )

    if style == "bhasmasura":
        # Jagged flame-crested ember-bronze spikes
        return (
            f'<path d="M{px - sd * 12} {py - 32} L{px + sd * 14} {py - 84} L{px + sd * 24} {py - 34} L{px + sd * 64} {py - 72} L{px + sd * 42} {py - 12} Z" fill="#9b2a1c" stroke="#d49a38" stroke-width="3.6"/>'
        )

    if style == "tarakasura":
        # Swept crescent-blade plum-gold pauldron crest
        return (
            f'<path d="M{px + sd * 4} {py - 36} Q{px + sd * 62} {py - 98} {px + sd * 80} {py - 34} Q{px + sd * 46} {py - 52} {px + sd * 12} {py - 16} Z" fill="#d49a38" stroke="{INK}" stroke-width="4.0"/>'
        )

    if style == "hiranyakashipu":
        # Lotus-tiered radiant gold spiked pauldron
        return (
            f'<path d="M{px - sd * 14} {py - 30} L{px + sd * 18} {py - 78} L{px + sd * 38} {py - 24} Z" fill="#f0d284" stroke="{INK}" stroke-width="3.8"/>'
            + _as_gem(px, py + 18, 8.5, "#9b2a1c", "#f0d284")
        )
    return ""


def _asura_tasset_extra_svg(style, armor, vw="front"):
    """Distinctive lamellar waist tasset ornaments (pointed gold Lanka trim, Mahisha spiked bronze tassets, studded plum-iron tassets)."""
    bl, cr = armor["bl"], armor["crest"]
    if vw == "side":
        xs = [462 + i * 42 for i in range(4)]
    elif vw == "three_quarter":
        xs = [426 + i * 48 for i in range(5)]
    else:
        xs = [430 + i * 44 for i in range(6)]

    if style == "ravana":
        return "".join(
            f'<path d="M{x - 14} 1358 L{x} 1384 L{x + 14} 1358" fill="none" stroke="#d49a38" stroke-width="4.2"/>'
            f'<circle cx="{x}" cy="1334" r="5.2" fill="#9b2a1c" stroke="#f0d284" stroke-width="2.2"/>'
            for x in xs
        )
    if style == "mahisha":
        return "".join(
            f'<path d="M{x - 10} 1366 L{x} 1396 L{x + 10} 1366 Z" fill="#422832" stroke="{INK}" stroke-width="3.2"/>'
            f'<circle cx="{x}" cy="1316" r="4.8" fill="#d49a38" stroke="{INK}" stroke-width="2.0"/>'
            f'<path d="M{x - 14} 1338 H{x + 14}" stroke="#3a261c" stroke-width="4.4"/>'
            for x in xs
        )
    if style in ("shumbha", "nishumbha", "kumbhakarna", "bhasmasura", "tarakasura", "hiranyakashipu", "general"):
        accent = "#d49a38" if style in ("shumbha", "hiranyakashipu", "tarakasura", "kumbhakarna") else bl
        return "".join(
            f'<path d="M{x - 12} 1344 H{x + 12}" stroke="{accent}" stroke-width="3.8" opacity=".88"/>'
            f'<circle cx="{x}" cy="1316" r="4.4" fill="{accent}" stroke="{INK}" stroke-width="1.8"/>'
            f'<polygon points="{x},1354 {x + 6},1366 {x},1378 {x - 6},1366" fill="{cr}" stroke="{INK}" stroke-width="1.8"/>'
            for x in xs
        )
    return ""


def _front_armor(F, armor, helm, build, horn_col=None, arms=None, style="default"):
    """Build full-coverage front-view ornate bronze-gold lamellar armour, double-tiered spiked pauldrons, gorget, tassets, and helm scaled cleanly to `build`."""
    bz, bd, bl, ir = armor["bz"], armor["bd"], armor["bl"], armor["ir"]
    cr, crl = armor["crest"], armor["crest_l"]
    rim = _asura_rim_col(armor)
    spec = mix(bl, "#faf0d4", 0.42)
    shd = mix(bd, "#221638", 0.36)
    g_body, g_yoke, g_paul = _register_armor_grads(F, armor)
    wf = max(1.06, min(1.58, build * 1.06))
    rv = lambda pts, r=5.0: _rivets(pts, bl, r)
    w = lambda s: _wrap_x(s, 540.0, wf)

    under = (f'<g clip-path="url(#{F.uid}_torsoC)">'
             f'<rect x="240" y="890" width="600" height="402" fill="{bd}" stroke="none"/>'
             f'<path d="M260 950 H820 M260 1030 H820 M260 1110 H820 M260 1190 H820" stroke="{shd}" stroke-width="5" opacity=".55"/>'
             f'</g>')

    tas = "".join(
        f'<path d="M{410 + i * 44} 1262 L{452 + i * 44} 1262 L{448 + i * 44} 1372 Q{430 + i * 44} 1390 {414 + i * 44} 1372 Z" fill="url(#{g_body})" stroke-width="6"/>'
        f'<path d="M{419 + i * 44} 1272 V1362" stroke="{spec}" stroke-width="3.6" opacity=".78"/>'
        f'<path d="M{443 + i * 44} 1272 V1364" stroke="{shd}" stroke-width="3.6" opacity=".48"/>'
        f'<path d="M{416 + i * 44} 1368 Q{430 + i * 44} 1382 {444 + i * 44} 1368" fill="none" stroke="{rim}" stroke-width="3.4" opacity=".58"/>'
        for i in range(6)
    )
    belt = (f'<path d="M398 1250 H682 V1286 H398 Z" fill="{bd}" stroke-width="7"/>'
            f'<path d="M404 1256 H676" stroke="{bl}" stroke-width="3.5" opacity=".72"/>'
            f'<path d="M404 1280 H676" stroke="{shd}" stroke-width="3.5" opacity=".55"/>')
    F.add("lower2", w(tas + _asura_tasset_extra_svg(style, armor, "front") + belt + rv([(420 + i * 50, 1268) for i in range(6)])))

    # Broad-shouldered lamellar breastplate with sculpted bronze-gold filigree, keel highlight & warm-crayon rim
    plate = "M416 926 Q540 988 664 926 L696 1090 Q678 1250 540 1264 Q402 1250 384 1090 Z"
    lames = "".join(
        f'<path d="M{404 + 4 * k} {1074 + 40 * k} Q540 {1104 + 40 * k} {676 - 4 * k} {1074 + 40 * k}" fill="none" stroke="{shd}" stroke-width="4.5" opacity=".48"/>'
        f'<path d="M{404 + 4 * k} {1070 + 40 * k} Q540 {1100 + 40 * k} {676 - 4 * k} {1070 + 40 * k}" fill="none" stroke="{bd}" stroke-width="7.5"/>'
        f'<path d="M{414 + 4 * k} {1061 + 40 * k} Q540 {1091 + 40 * k} {666 - 4 * k} {1061 + 40 * k}" fill="none" stroke="{spec}" stroke-width="4.0" opacity=".84"/>'
        for k in range(4)
    )
    chest = (f'<path d="{plate}" fill="url(#{g_body})" stroke-width="8"/>'
             f'<path d="M416 934 Q540 996 664 934 L676 1002 Q540 1062 404 1002 Z" fill="url(#{g_yoke})" stroke-width="6.2"/>'
             f'<path d="M396 1088 Q412 1234 532 1254 M684 1088 Q668 1234 548 1254" fill="none" stroke="{rim}" stroke-width="4.8" opacity=".62"/>'
             f'{lames}<path d="M540 996 V1262" stroke="{bd}" stroke-width="8"/>'
             f'<path d="M535 1002 V1254" stroke="{spec}" stroke-width="3.4" opacity=".68"/>'
             f'<path d="M426 958 Q540 1012 654 958" fill="none" stroke="{spec}" stroke-width="7.8" opacity=".88"/>'
             f'<circle cx="540" cy="1030" r="28" fill="{bd}" stroke="none" opacity=".50"/>'
             f'<circle cx="540" cy="1030" r="25" fill="{cr}" stroke-width="7"/><circle cx="540" cy="1030" r="12" fill="{crl}" stroke-width="3"/>'
             f'<circle cx="534" cy="1024" r="3.8" fill="#faf0d4" opacity=".88" stroke="none"/>'
             + rv([(436 + i * 41, 984 + 14 * math.sin(i * .6)) for i in range(6)] + [(398, 1100), (682, 1100), (406, 1180), (674, 1180)]))
    F.add("upper", under + w(chest + _asura_chest_overlay_svg(style, armor, "front")))

    # Double-tiered ornate bronze-gold spiked pauldrons (track raised-arm dy & shoulder lift dynamically)
    by_sd = {getattr(a, "sd", -1): a for a in (arms or ())}
    spike_hl = mix(ir, "#f4ead4", 0.48)

    def _paul_one(sg):
        a = by_sd.get(sg)
        pdy = 0.72 * float(getattr(a, "dy", 0.0)) if a else 0.0
        up_deg = float(getattr(a, "upper", 30.0)) if a else 30.0
        rot = (sg * -16.0 * min(1.0, (up_deg - 95.0) / 55.0)) if up_deg > 95.0 else 0.0
        raw_p = (
            # Lower layered lamellar skirt of pauldron
            f'<path d="M{540 + sg * 224} 992 Q{540 + sg * 238} 944 {540 + sg * 134} 946 L{540 + sg * 116} 1034 Q{540 + sg * 198} 1044 {540 + sg * 224} 992 Z" fill="url(#{g_body})" stroke-width="7.2"/>'
            # Upper flared ornate bronze-gold pauldron cap
            f'<path d="M{540 + sg * 226} 962 Q{540 + sg * 246} 884 {540 + sg * 118} 908 L{540 + sg * 98} 1018 Q{540 + sg * 196} 1030 {540 + sg * 226} 962 Z" fill="url(#{g_paul})" stroke-width="8.2"/>'
            f'<path d="M{540 + sg * 220} 990 Q{540 + sg * 236} 930 {540 + sg * 148} 936" fill="none" stroke="{bd}" stroke-width="7"/>'
            f'<path d="M{540 + sg * 212} 968 Q{540 + sg * 186} 1018 {540 + sg * 110} 1014" fill="none" stroke="{shd}" stroke-width="4.5" opacity=".48"/>'
            # Forged shoulder spike with gold collar
            f'<path d="M{540 + sg * 204} 918 L{540 + sg * 244} 854 L{540 + sg * 168} 904 Z" fill="{ir}" stroke-width="6.2"/>'
            f'<path d="M{540 + sg * 194} 910 L{540 + sg * 234} 866" fill="none" stroke="{spike_hl}" stroke-width="3.4" opacity=".82"/>'
            f'<path d="M{540 + sg * 214} 950 Q{540 + sg * 222} 918 {540 + sg * 168} 924" fill="none" stroke="{spec}" stroke-width="5.8" opacity=".88"/>'
            f'<path d="M{540 + sg * 220} 956 Q{540 + sg * 234} 900 {540 + sg * 134} 914" fill="none" stroke="{rim}" stroke-width="4.2" opacity=".68"/>'
            f'<circle cx="{540 + sg * 158}" cy="968" r="8.5" fill="{cr}" stroke-width="3.5"/>'
            + _asura_pauldron_extra_svg(style, sg, armor, "front", g_body, g_paul)
        )
        if abs(pdy) > 0.5 or abs(rot) > 0.5:
            px0 = 540 + sg * 150
            return f'<g transform="translate(0 {pdy:.1f}) rotate({rot:.1f} {px0} 960)">{raw_p}</g>'
        return raw_p

    F.add("arms", w(_paul_one(-1) + _paul_one(1)))
    F.add("neck", w(f'<path d="M474 898 Q540 940 606 898 L618 942 Q540 986 462 942 Z" fill="url(#{g_yoke})" stroke-width="7"/>'
                    f'<path d="M478 912 Q540 950 602 912" fill="none" stroke="{spec}" stroke-width="5.0" opacity=".88"/>'
                    f'<path d="M470 936 Q540 976 610 936" fill="none" stroke="{shd}" stroke-width="3.8" opacity=".48"/>'))
    F.add("headwear", _front_helm(helm, armor, horn_col=horn_col))
    return wf


def _profile_armor(F, armor, helm, vw, build=1.2, horn_col=None, style="default"):
    """Build anatomically fitted side / three_quarter ornate bronze-gold lamellar armour, double-tiered pauldrons, tassets, gorget, and profile-accurate helm."""
    bz, bd, bl, ir = armor["bz"], armor["bd"], armor["bl"], armor["ir"]
    cr, crl = armor["crest"], armor["crest_l"]
    rim = _asura_rim_col(armor)
    spec = mix(bl, "#faf0d4", 0.42)
    shd = mix(bd, "#221638", 0.36)
    spike_hl = mix(ir, "#f4ead4", 0.48)
    g_body, g_yoke, g_paul = _register_armor_grads(F, armor)
    rv = lambda pts, r=4.5: _rivets(pts, bl, r)

    under = (f'<g clip-path="url(#{F.uid}_torsoC)">'
             f'<rect x="240" y="896" width="600" height="390" fill="{bd}" stroke="none"/>'
             f'<path d="M280 960 H800 M280 1040 H800 M280 1120 H800 M280 1200 H800" stroke="{shd}" stroke-width="5" opacity=".52"/>'
             f'</g>')

    if vw == "side":
        tas = "".join(
            f'<path d="M{442 + i * 42} 1262 L{482 + i * 42} 1262 L{478 + i * 42} 1368 Q{462 + i * 42} 1384 {446 + i * 42} 1368 Z" fill="url(#{g_body})" stroke-width="5.5"/>'
            f'<path d="M{451 + i * 42} 1272 V1358" stroke="{spec}" stroke-width="3.2" opacity=".78"/>'
            f'<path d="M{473 + i * 42} 1272 V1360" stroke="{shd}" stroke-width="3.2" opacity=".46"/>'
            f'<path d="M{448 + i * 42} 1364 Q{462 + i * 42} 1378 {475 + i * 42} 1364" fill="none" stroke="{rim}" stroke-width="3.0" opacity=".56"/>'
            for i in range(4)
        )
        belt = (f'<path d="M434 1248 H618 V1284 H434 Z" fill="{bd}" stroke-width="6.5"/>'
                f'<path d="M440 1254 H612" stroke="{bl}" stroke-width="3.2" opacity=".72"/>')
        F.add("lower2", _flip(F, tas + _asura_tasset_extra_svg(style, armor, "side") + belt + rv([(456 + i * 46, 1266) for i in range(4)])))

        plate = "M452 914 Q532 950 616 932 C662 974 670 1038 652 1080 C626 1130 616 1188 620 1262 Q528 1284 434 1260 C434 1212 480 1172 476 1142 C428 1054 422 976 452 914 Z"
        lames = "".join(
            f'<path d="M{454 + (8 if k == 1 else 0)} {1074 + 38 * k} Q544 {1100 + 38 * k} {642 - 6 * k} {1074 + 38 * k}" fill="none" stroke="{shd}" stroke-width="4" opacity=".46"/>'
            f'<path d="M{454 + (8 if k == 1 else 0)} {1070 + 38 * k} Q544 {1096 + 38 * k} {642 - 6 * k} {1070 + 38 * k}" fill="none" stroke="{bd}" stroke-width="6.8"/>'
            f'<path d="M{462 + (8 if k == 1 else 0)} {1062 + 38 * k} Q544 {1088 + 38 * k} {636 - 6 * k} {1062 + 38 * k}" fill="none" stroke="{spec}" stroke-width="3.6" opacity=".84"/>'
            for k in range(4)
        )
        side_cuirass = (f'<path d="{plate}" fill="url(#{g_body})" stroke-width="7.5"/>'
                        f'<path d="M454 924 Q534 960 618 940 L648 1002 Q548 1038 438 1002 Z" fill="url(#{g_yoke})" stroke-width="5.8"/>'
                        # Diagonal studded channavira war-harness strap across side cuirass
                        f'<path d="M484 942 Q552 1068 614 1236" fill="none" stroke="{bd}" stroke-width="14" stroke-linecap="round" opacity=".82"/>'
                        f'<path d="M484 942 Q552 1068 614 1236" fill="none" stroke="{bl}" stroke-width="5.4" stroke-linecap="round" opacity=".88"/>'
                        f'<path d="M618 940 C656 980 662 1036 644 1078 C622 1126 610 1186 612 1254" fill="none" stroke="{rim}" stroke-width="5.0" opacity=".72"/>'
                        f'{lames}<path d="M464 954 Q544 986 630 966" fill="none" stroke="{spec}" stroke-width="6.8" opacity=".92"/>'
                        # Sunburst bronze-gold pectoral medallion bezel with radiating petals & ruby cabochon
                        f'<ellipse cx="618" cy="1028" rx="28" ry="34" fill="{bl}" stroke="{INK}" stroke-width="4.4"/>'
                        f'<ellipse cx="618" cy="1028" rx="22" ry="28" fill="{bz}" stroke="{INK}" stroke-width="3.8"/>'
                        f'<ellipse cx="618" cy="1028" rx="15" ry="20" fill="{cr}" stroke-width="4.8"/><ellipse cx="620" cy="1026" rx="7.5" ry="10.5" fill="{crl}" stroke-width="2.4"/>'
                        f'<circle cx="616" cy="1019" r="3.4" fill="#faf0d4" opacity=".94" stroke="none"/>'
                        f'<path d="M472 1002 Q536 1026 592 1012" fill="none" stroke="{bl}" stroke-width="4.0" opacity=".82"/>'
                        # Sculpted side pectoral kavacha plate bevel + filigree collar scroll
                        f'<path d="M464 934 Q534 966 616 948" fill="none" stroke="{spec}" stroke-width="4.0" opacity=".88" stroke-linecap="round"/>'
                        f'<path d="M532 1054 Q588 1076 638 1046" fill="none" stroke="{shd}" stroke-width="5.2" opacity=".64" stroke-linecap="round"/>'
                        f'<path d="M538 1048 Q588 1068 634 1040" fill="none" stroke="{spec}" stroke-width="3.0" opacity=".76" stroke-linecap="round"/>'
                        # Layered side-buckled kavacha flank straps & embossed lotus-scroll chest rim
                        f'<path d="M438 1022 H494 M446 1106 H498 M442 1188 H496" fill="none" stroke="{bd}" stroke-width="9.0" stroke-linecap="round"/>'
                        f'<path d="M442 1022 H490 M450 1106 H494 M446 1188 H492" fill="none" stroke="{bl}" stroke-width="3.6" stroke-linecap="round"/>'
                        f'<rect x="478" y="1014" width="16" height="16" rx="3" fill="{bz}" stroke="{INK}" stroke-width="2.6"/>'
                        f'<rect x="482" y="1098" width="16" height="16" rx="3" fill="{bz}" stroke="{INK}" stroke-width="2.6"/>'
                        f'<rect x="480" y="1180" width="16" height="16" rx="3" fill="{bz}" stroke="{INK}" stroke-width="2.6"/>' 
                        + rv([(468 + i * 35, 982 + 8 * math.sin(i * .7)) for i in range(5)] + [(512, 996), (544, 1054), (576, 1128), (598, 1188), (458, 1110), (624, 1110), (462, 1190), (614, 1190)]))
        F.add("upper", _flip(F, under + side_cuirass + _asura_chest_overlay_svg(style, armor, "side")))

        F.add("neck", _flip(F, f'<path d="M460 900 Q522 934 578 902 L586 942 Q522 978 452 938 Z" fill="url(#{g_yoke})" stroke-width="6.5"/>'
                            f'<path d="M466 912 Q522 942 574 914" fill="none" stroke="{spec}" stroke-width="4.4" opacity=".86"/>'))

        # Double-tiered spiked side pauldron centered on the visible near shoulder
        paul = (f'<path d="M464 988 Q500 946 576 952 L582 1030 Q512 1044 464 988 Z" fill="url(#{g_body})" stroke-width="6.8"/>'
                f'<path d="M456 956 Q472 888 558 910 L584 1018 Q506 1038 456 956 Z" fill="url(#{g_paul})" stroke-width="7.8"/>'
                f'<path d="M462 984 Q500 936 570 940" fill="none" stroke="{bd}" stroke-width="6.5"/>'
                f'<path d="M472 972 Q512 1018 572 1012" fill="none" stroke="{shd}" stroke-width="4" opacity=".48"/>'
                f'<path d="M482 916 L444 852 L520 904 Z" fill="{ir}" stroke-width="5.8"/>'
                f'<path d="M488 910 L454 864" fill="none" stroke="{spike_hl}" stroke-width="3.2" opacity=".84"/>'
                f'<path d="M474 912 Q496 902 522 906" fill="none" stroke="{bl}" stroke-width="5.2" stroke-linecap="round"/>'
                f'<path d="M474 948 Q506 920 554 926" fill="none" stroke="{spec}" stroke-width="5.6" opacity=".90"/>'
                f'<path d="M462 954 Q478 898 550 916" fill="none" stroke="{rim}" stroke-width="4.2" opacity=".68"/>'
                f'<path d="M480 996 Q518 1022 566 1008" fill="none" stroke="{bl}" stroke-width="3.8" opacity=".82"/>'
                f'<circle cx="522" cy="968" r="12.5" fill="{bz}" stroke="{INK}" stroke-width="3.6"/>'
                f'<circle cx="522" cy="968" r="7.5" fill="{cr}" stroke-width="2.6"/>'
                f'<circle cx="520" cy="966" r="2.4" fill="#faf0d4" stroke="none" opacity=".88"/>')
        F.add("arms", _flip(F, paul + _asura_pauldron_extra_svg(style, -1, armor, "side", g_body, g_paul)))
        F.add("headwear", _flip(F, _side_helm(helm, armor, horn_col=horn_col)))
        return 1.0

    # three_quarter view
    wf = max(1.02, min(1.38, build * 0.96))
    w = lambda s: _wrap_x(s, 532.0, wf)

    tas = "".join(
        f'<path d="M{404 + i * 48} 1262 L{448 + i * 48} 1262 L{444 + i * 48} 1370 Q{426 + i * 48} 1388 {408 + i * 48} 1370 Z" fill="url(#{g_body})" stroke-width="5.8"/>'
        f'<path d="M{413 + i * 48} 1272 V1360" stroke="{spec}" stroke-width="3.4" opacity=".78"/>'
        f'<path d="M{439 + i * 48} 1272 V1362" stroke="{shd}" stroke-width="3.4" opacity=".46"/>'
        f'<path d="M{410 + i * 48} 1366 Q{426 + i * 48} 1380 {441 + i * 48} 1366" fill="none" stroke="{rim}" stroke-width="3.2" opacity=".56"/>'
        for i in range(5)
    )
    belt = (f'<path d="M394 1248 H662 V1284 H394 Z" fill="{bd}" stroke-width="6.8"/>'
            f'<path d="M400 1254 H656" stroke="{bl}" stroke-width="3.4" opacity=".72"/>')
    F.add("lower2", _flip(F, w(tas + _asura_tasset_extra_svg(style, armor, "three_quarter") + belt + rv([(418 + i * 52, 1266) for i in range(5)]))))

    plate = "M394 926 Q546 986 660 928 L688 1090 Q668 1248 544 1264 Q402 1248 382 1090 Z"
    lames = "".join(
        f'<path d="M{398 + 4 * k} {1074 + 39 * k} Q552 {1102 + 39 * k} {672 - 4 * k} {1074 + 39 * k}" fill="none" stroke="{shd}" stroke-width="4.2" opacity=".46"/>'
        f'<path d="M{398 + 4 * k} {1070 + 39 * k} Q552 {1098 + 39 * k} {672 - 4 * k} {1070 + 39 * k}" fill="none" stroke="{bd}" stroke-width="7.2"/>'
        f'<path d="M{408 + 4 * k} {1061 + 39 * k} Q552 {1089 + 39 * k} {664 - 4 * k} {1061 + 39 * k}" fill="none" stroke="{spec}" stroke-width="3.8" opacity=".84"/>'
        for k in range(4)
    )
    tq_cuirass = (f'<path d="{plate}" fill="url(#{g_body})" stroke-width="7.8"/>'
                  f'<path d="M398 934 Q546 992 660 936 L672 1002 Q546 1058 394 1002 Z" fill="url(#{g_yoke})" stroke-width="6.0"/>'
                  # Crossed studded channavira war-harness straps meeting at pectoral sunburst medallion
                  f'<path d="M432 952 Q504 1012 558 1030 Q604 1008 648 954 M558 1030 Q494 1142 426 1234 M558 1030 Q610 1140 648 1230" fill="none" stroke="{bd}" stroke-width="11" stroke-linecap="round" opacity=".76"/>'
                  f'<path d="M432 952 Q504 1012 558 1030 Q604 1008 648 954 M558 1030 Q494 1142 426 1234 M558 1030 Q610 1140 648 1230" fill="none" stroke="{bl}" stroke-width="4.2" stroke-linecap="round" opacity=".86"/>'
                  f'<path d="M392 1088 Q410 1232 536 1254 M678 1088 Q660 1232 552 1254" fill="none" stroke="{rim}" stroke-width="4.8" opacity=".68"/>'
                  f'{lames}<path d="M558 994 V1262" stroke="{bd}" stroke-width="7.5"/>'
                  f'<path d="M553 1000 V1254" stroke="{spec}" stroke-width="3.4" opacity=".72"/>'
                  f'<path d="M412 958 Q548 1010 652 960" fill="none" stroke="{spec}" stroke-width="7.6" opacity=".92"/>'
                  # Sculpted 3/4 pectoral kavacha plate relief bevels & upper filigree trim
                  f'<path d="M406 942 Q546 998 656 944" fill="none" stroke="{spec}" stroke-width="3.6" opacity=".84" stroke-linecap="round"/>'
                  f'<path d="M446 1054 Q502 1078 548 1046 M570 1046 Q616 1074 654 1044" fill="none" stroke="{shd}" stroke-width="5.0" opacity=".62" stroke-linecap="round"/>'
                  f'<path d="M450 1048 Q502 1070 544 1040 M574 1040 Q616 1066 650 1038" fill="none" stroke="{spec}" stroke-width="2.8" opacity=".74" stroke-linecap="round"/>'
                  # Ornate sunburst pectoral medallion with 8 gold filigree petals & glowing ruby centerpiece
                  + "".join(f'<ellipse cx="{558 + 30 * math.cos(a):.1f}" cy="{1030 + 30 * math.sin(a):.1f}" rx="8.5" ry="5.5" transform="rotate({math.degrees(a):.1f} {558 + 30 * math.cos(a):.1f} {1030 + 30 * math.sin(a):.1f})" fill="{bl}" stroke="{INK}" stroke-width="2.4"/>' for a in [i * math.pi / 4.0 for i in range(8)])
                  + f'<circle cx="558" cy="1030" r="30" fill="{bz}" stroke="{INK}" stroke-width="4.6"/>'
                  f'<circle cx="558" cy="1030" r="22" fill="{cr}" stroke-width="5.6"/><circle cx="560" cy="1029" r="10.5" fill="{crl}" stroke-width="2.6"/>'
                  f'<circle cx="554" cy="1023" r="3.8" fill="#faf0d4" opacity=".94" stroke="none"/>'
                  + rv([(424 + i * 41, 984 + 12 * math.sin(i * .6)) for i in range(6)] + [(396, 1100), (672, 1100), (404, 1180), (664, 1180)]))
    F.add("upper", _flip(F, under + w(tq_cuirass + _asura_chest_overlay_svg(style, armor, "three_quarter"))))

    F.add("neck", _flip(F, f'<path d="M480 898 Q544 938 600 900 L610 940 Q544 984 470 940 Z" fill="url(#{g_yoke})" stroke-width="6.8"/>'
                        f'<path d="M484 912 Q544 948 596 914" fill="none" stroke="{spec}" stroke-width="4.6" opacity=".88"/>'))

    paul_l = (f'<path d="M322 990 Q312 944 416 948 L434 1032 Q352 1042 322 990 Z" fill="url(#{g_body})" stroke-width="6.8"/>'
              f'<path d="M318 962 Q302 886 422 910 L442 1018 Q348 1030 318 962 Z" fill="url(#{g_paul})" stroke-width="8.0"/>'
              f'<path d="M322 988 Q306 930 394 936" fill="none" stroke="{bd}" stroke-width="6.8"/>'
              f'<path d="M332 972 Q364 1016 432 1012" fill="none" stroke="{shd}" stroke-width="4" opacity=".48"/>'
              f'<path d="M340 918 L302 856 L378 906 Z" fill="{ir}" stroke-width="6.0"/>'
              f'<path d="M346 910 L312 868" fill="none" stroke="{spike_hl}" stroke-width="3.2" opacity=".82"/>'
              f'<path d="M330 950 Q322 918 374 924" fill="none" stroke="{spec}" stroke-width="5.6" opacity=".88"/>'
              f'<path d="M322 956 Q312 900 408 916" fill="none" stroke="{rim}" stroke-width="4.0" opacity=".66"/>'
              f'<path d="M332 914 Q356 904 382 908" fill="none" stroke="{bl}" stroke-width="5.2" stroke-linecap="round"/>'
              f'<path d="M336 998 Q376 1020 426 1006" fill="none" stroke="{bl}" stroke-width="3.8" opacity=".82"/>'
              f'<circle cx="384" cy="968" r="12.5" fill="{bz}" stroke="{INK}" stroke-width="3.6"/>'
              f'<circle cx="384" cy="968" r="7.5" fill="{cr}" stroke-width="2.6"/>'
              f'<circle cx="382" cy="966" r="2.4" fill="#faf0d4" stroke="none" opacity=".88"/>')
    paul_r = (f'<path d="M732 962 Q746 894 644 914 L628 1016 Q708 1026 732 962 Z" fill="url(#{g_paul})" stroke-width="7.4"/>'
              f'<path d="M716 920 L748 860 L680 908 Z" fill="{ir}" stroke-width="5.8"/>'
              f'<path d="M726 954 Q738 906 656 918" fill="none" stroke="{rim}" stroke-width="3.6" opacity=".60"/>'
              f'<circle cx="678" cy="966" r="7" fill="{cr}" stroke-width="3.0"/>')
    F.add("arms", _flip(F, w(paul_l + _asura_pauldron_extra_svg(style, -1, armor, "three_quarter", g_body, g_paul) + paul_r + _asura_pauldron_extra_svg(style, 1, armor, "three_quarter", g_body, g_paul))))
    F.add("headwear", _flip(F, _tq_helm(helm, armor, horn_col=horn_col)))
    return wf


def _ravana_arms(view="front", n_arms=6):
    """Ravana's royal Lanka multi-arm war rig (default 6 arms, optional 10 arms) with clean silhouette clearance across front/3/4/side."""
    vw = str(view or "front").lower()
    if vw in ("3/4", "three-quarter", "3q", "tq", "3/4_left", "3/4_right", "three_quarter_left", "three_quarter_right"):
        vw = "three_quarter"
    elif vw in ("side_left", "side_right", "profile", "profile_left", "profile_right"):
        vw = "side"
    if n_arms >= 8:
        specs_l = [
            ("maha_dhal",    34,  20,  14,  10, False, 200, 194),
            ("bhala",        64,  76,   4, -14, True,  214, 208),
            ("pattisha",     92, 108,  -6, -24, True,  228, 220),
            ("dhuma_parashu",112,128, -14, -18, True,  238, 228),
            ("dhal",         48, -28,  20,  14, True,  196, 190),
        ]
        specs_r = [
            ("chandrahasa",  38,  48,  14,  14, False, 204, 198),
            ("naga_gada",    68,  82,   4,  18, True,  218, 212),
            ("asura_trishula",94, 110,  -6,  22, True,  230, 222),
            ("pattisha",    114, 130, -14,  16, True,  240, 230),
            ("hiranya_gada", 52,  66,  20, -12, True,  202, 196),
        ]
    elif vw == "side":
        specs_l = [
            ("maha_dhal",    34,  22,  14,   8, False, 200, 194),
            ("bhala",        74,  92,   0, -18, True,  218, 212),
            ("pattisha",    106, 124, -12, -24, True,  230, 222),
        ]
        specs_r = [
            ("chandrahasa",  38,  52,  14,  14, False, 206, 200),
            ("naga_gada",    72,  88,   0,  20, True,  220, 214),
            ("hiranya_gada",102, 120, -12,  16, True,  230, 222),
        ]
    else:
        specs_l = [
            ("maha_dhal",    36,  18,  12,   8, False, 200, 194),
            ("bhala",        72,  88,  -2, -16, True,  218, 210),
            ("pattisha",    104, 122, -14, -24, True,  232, 224),
        ]
        specs_r = [
            ("chandrahasa",  38,  48,  12,  14, False, 204, 198),
            ("naga_gada",    74,  90,  -2,  20, True,  220, 212),
            ("dhuma_parashu",106, 124, -14,  18, True,  234, 226),
        ]
    per_side = max(1, min(len(specs_l), int(n_arms) // 2))
    specs_l = specs_l[:per_side]
    specs_r = specs_r[:per_side]
    out = []
    for lp, lu, lf, ldy, lha, lb, lul, lfl in specs_l:
        out.append(Arm("L", lu, lf, ul=lul, fl=lfl, hand="fist", hold=lp, hold_angle=lha, dy=ldy, hold_dy=-6, back=lb))
    for rp, ru, rf, rdy, rha, rb, rul, rfl in specs_r:
        out.append(Arm("R", ru, rf, ul=rul, fl=rfl, hand="fist", hold=rp, hold_angle=rha, dy=rdy, hold_dy=-6, back=rb))
    return out


FACE = {
    "ravana": dict(face="square", beard="handlebar", hair="baldhead", hair_color="#1c1418", nose_style="aquiline", eye_style="hooded", muscle=1.28, build=1.42, helm="ravana_kirita"),
    "hiranyakashipu": dict(face="long", beard="handlebar", hair_color="#2a1a14", nose_style="aquiline", eye_style="hooded", muscle=1.22, build=1.38, helm="hiranya_crown"),
    "kumbhakarna": dict(face="square", beard="handlebar", hair="baldhead", hair_color="#1c1418", nose_style="broad", eye_style="round", muscle=1.45, build=1.62, helm="kumbha_helm"),
    "tarakasura": dict(face="long", beard="handlebar", hair_color="#1c1418", nose_style="aquiline", eye_style="hooded", muscle=1.18, build=1.32, helm="taraka_helm"),
    "bhasmasura": dict(face="square", beard="handlebar", hair_color="#1c1418", nose_style="aquiline", eye_style="hooded", muscle=1.24, build=1.36, helm="bhasma_helm"),
    "shumbha": dict(face="long", beard="full", hair_color="#2a1a14", nose_style="aquiline", eye_style="hooded", muscle=.95, build=1.22, helm="crown"),
    "nishumbha": dict(face="round", beard=None, hair="baldhead", nose_style="broad", eye_style="round", muscle=1.35, build=1.68, helm="horned"),
    "mahisha": dict(face="square", beard="handlebar", hair_color="#1a1216", nose_style="broad", eye_style="hooded", muscle=1.30, build=1.44, helm="mahisha_horned"),
    "indrajit": dict(face="long", beard=None, hair="long", hair_color="#1c1420", nose_style="aquiline", eye_style="hooded", muscle=0.88, build=1.22, helm="crown"),
    "asura_warrior": dict(face="square", beard="goatee", hair="short", hair_color="#22161c", nose_style="broad", eye_style="hooded", muscle=0.92, build=1.24, helm="horned"),
    "soldier_spear": dict(face="oval", beard="goatee", nose_style="button", eye_style="almond", muscle=0.0, build=1.0, helm="cone"),
    "soldier_sword": dict(face="square", beard=None, nose_style="classic", eye_style="round", muscle=0.0, build=1.08, helm="cap"),
    "dhumralochana": dict(face="narrow", beard="sage", hair_color="#c9cedc", nose_style="aquiline", eye_style="hooded", muscle=.25, build=.98, helm="hooded", age="elder"),
    "chanda": dict(face="heart", beard="french", hair_color="#5a1a10", nose_style="broad", eye_style="almond", muscle=1.0, build=1.12, helm="swept"),
    "munda": dict(face="moon", beard="handlebar", hair="baldhead", nose_style="button", eye_style="round", muscle=1.0, build=1.52, helm="skull"),
}

SPECS = dict(
    ravana=dict(
        aura=("flame", "#240a18", "#b8442a", "#3a1220"),
        skin="#7c4e36", dhoti="#7a1f1e", sash="#9b2a1c",
        armor=dict(bz="#d49a38", bd="#7d521a", bl="#f0d284", ir="#422832", crest="#9b2a1c", crest_l="#d96854"),
        cape="#6e1c24", cape_trim="#e8c05c", horns=None, build=1.42, multi_head=True, tripundra=True,
        arms=_ravana_arms("front", 6),
    ),
    hiranyakashipu=dict(
        aura=("flame", "#261208", "#c87822", "#3e1e0c"),
        skin="#a66238", dhoti="#6a201c", sash="#9e3020",
        armor=dict(bz="#dca638", bd="#885c1c", bl="#f6dc8e", ir="#5a4236", crest="#b82c24", crest_l="#ee7868"),
        cape="#7a241c", cape_trim="#f2d47e", horns=None, build=1.38,
        arms=[Arm("L", 34, -26, hand="fist"), Arm("R", 40, 50, hand="fist", hold="hiranya_gada", hold_dy=-6, hold_angle=14)],
    ),
    kumbhakarna=dict(
        aura=("cloud", "#201410", "#8c4a28", "#321e16"),
        skin="#784a3a", dhoti="#58241c", sash="#8c2e1e",
        armor=dict(bz="#8c5a32", bd="#3a261c", bl="#d49a38", ir="#422832", crest="#9b2a1c", crest_l="#d96854"),
        cape="#4e241c", cape_trim="#d9a63a", horns=("#3a2822", 1.35), build=1.62,
        arms=[Arm("L", 36, -24, hand="fist"), Arm("R", 44, 54, hand="fist", hold="naga_gada", hold_dy=-6, hold_angle=16)],
    ),
    tarakasura=dict(
        aura=("lightning", "#1c0e28", "#8e3aa0", "#2c143e"),
        skin="#7e5058", dhoti="#32183a", sash="#6c2258",
        armor=dict(bz="#b4803c", bd="#684620", bl="#ecc67e", ir="#4e3e5c", crest="#8e2848", crest_l="#d86c8e"),
        cape="#481844", cape_trim="#e8c05c", horns=("#4a2448", 1.25), build=1.32,
        arms=[Arm("L", 36, 18, hand="fist", hold="maha_dhal", hold_dy=-4), Arm("R", 38, 46, hand="fist", hold="bhala", hold_dy=-6, hold_angle=12)],
    ),
    bhasmasura=dict(
        aura=("flame", "#221010", "#c84c24", "#361812"),
        skin="#7a5e52", dhoti="#4c1e1c", sash="#9b2a1c",
        armor=dict(bz="#8e6036", bd="#3a261c", bl="#d49a38", ir="#422832", crest="#9b2a1c", crest_l="#e07454"),
        cape="#4e1a18", cape_trim="#e8b862", horns=None, build=1.36, tripundra=True,
        arms=[Arm("L", 36, 22, hand="fist", hold="bhala", hold_dy=-6, hold_angle=-8), Arm("R", 52, 92, hand="open")],
    ),
    shumbha=dict(
        aura=("flame", "#1a0a28", "#7a2aa8", "#2a1240"),
        skin="#b06a3e", dhoti="#4c1d34", sash="#7a2448",
        armor=dict(bz="#d49a38", bd="#7a541c", bl="#f0d284", ir="#422832", crest="#7a2448", crest_l="#b86488"),
        cape="#6a2a5a", cape_trim="#e8c05c", crown=True, horns=("#e8c05c", 1.1), build=1.35,
        arms=[Arm("L", 34, -30, hand="fist"), Arm("R", 36, 46, hand="fist", hold="maha_khadga", hold_dy=-6, hold_angle=12)],
    ),
    nishumbha=dict(
        aura=("lightning", "#12122a", "#5860d8", "#1c1c3c"),
        skin="#7a4a5a", dhoti="#342236", sash="#542840",
        armor=dict(bz="#583c48", bd="#422832", bl="#b89888", ir="#7a5e6c", crest="#9b2a1c", crest_l="#d46858"),
        cape="#2a2a4a", cape_trim="#9aa0bc", horns=("#2a2230", 1.5), build=1.45,
        arms=[Arm("L", 34, -30, hand="fist"), Arm("R", 42, 54, hand="fist", hold="naga_gada", hold_dy=-6, hold_angle=18)],
    ),
    mahisha=dict(
        aura=("flame", "#240808", "#a8322a", "#3a1010"),
        skin="#6a4a3e", dhoti="#7a1e1a", sash="#9b2a1c",
        armor=dict(bz="#68432d", bd="#3a261c", bl="#d49a38", ir="#422832", crest="#9b2a1c", crest_l="#d96854"),
        cape="#6a1a1a", cape_trim="#e8c05c", horns=("#2a2230", 1.6), build=1.44,
        arms=[Arm("L", 36, 18, hand="fist", hold="maha_dhal", hold_dy=-4), Arm("R", 38, 48, hand="fist", hold="maha_khadga", hold_dy=-6, hold_angle=14)],
    ),
    soldier_spear=dict(
        skin="#a3623c", dhoti="#3d281c", sash="#6a3a24",
        armor=dict(bz="#8a5a3a", bd="#5a3a24", bl="#c9a070", ir="#6a6e80", crest="#6a3a24", crest_l="#a06a44"),
        horns=("#4a3030", .8), build=1.1,
        arms=[Arm("L", 34, -30, hand="fist"), Arm("R", 34, 40, hand="fist", hold="bhala", hold_dy=-6, hold_angle=8)],
    ),
    indrajit=dict(
        aura=("lightning", "#18102c", "#6c52c8", "#241840"),
        skin="#9e6a4a", dhoti="#2c2046", sash="#9b2a2a",
        armor=dict(bz="#cf9832", bd="#745018", bl="#f2d688", ir="#302442", crest="#9b2a2a", crest_l="#e06e5c"),
        cape="#581c36", cape_trim="#e8c05c", crown=True, horns=None, build=1.22,
        arms=[Arm("L", 36, 26, hand="bow_grip", hold="raudra_bow", hold_dy=-6, hold_angle=-8), Arm("R", 38, 46, hand="fist", hold="nagapasha", hold_dy=-6, hold_angle=12)],
    ),
    asura_warrior=dict(
        skin="#6e4c56", dhoti="#3c1e24", sash="#7e2824",
        armor=dict(bz="#7e3a32", bd="#481e1c", bl="#d48c6a", ir="#382c3a", crest="#9e2c22", crest_l="#df6e58"),
        horns=("#3a2028", 1.15), build=1.24,
        arms=[Arm("L", 36, 18, hand="fist", hold="maha_dhal", hold_dy=-4), Arm("R", 38, 48, hand="fist", hold="dhuma_parashu", hold_dy=-6, hold_angle=14)],
    ),
    soldier_sword=dict(
        skin="#8e5a46", dhoti="#2b303e", sash="#3a4a6a",
        armor=dict(bz="#6a6e80", bd="#3e4150", bl="#b8bccc", ir="#8a5a3a", crest="#3a4a6a", crest_l="#6a82b4"),
        horns=None, build=1.1,
        arms=[Arm("L", 36, 16, hand="fist", hold="dhal", hold_dy=-4), Arm("R", 34, 40, hand="fist", hold="asura_khadga", hold_dy=-6, hold_angle=10)],
    ),
)
SPECS.update(
    dhumralochana=dict(
        aura=("cloud", "#1c1c24", "#4a4a5a", "#26262e"),
        skin="#8a8a96", dhoti="#2e303a", sash="#444656",
        armor=dict(bz="#4a4a56", bd="#2a2a34", bl="#8a8a9a", ir="#c9cedc", crest="#3a3a46", crest_l="#7a7a8a"),
        cape="#3a3a46", horns=("#2a2a34", 1.2), build=1.35,
        arms=[Arm("L", 34, -30, hand="fist"), Arm("R", 40, 50, hand="fist", hold="dhuma_parashu", hold_dy=-6, hold_angle=16)],
    ),
    chanda=dict(
        aura=("flame", "#240606", "#b01c14", "#3a0c0c"),
        skin="#b8523a", dhoti="#4a1616", sash="#84201a",
        armor=dict(bz="#a8322a", bd="#6a1a14", bl="#e0705a", ir="#4a4f60", crest="#e8a21e", crest_l="#ffd070"),
        cape="#7a1a1a", horns=("#5a2a1a", 1.0), build=1.3,
        arms=[Arm("L", 36, 18, hand="fist", hold="maha_dhal", hold_dy=-4), Arm("R", 34, 42, hand="fist", hold="asura_khadga", hold_dy=-6, hold_angle=10)],
    ),
    munda=dict(
        aura=("cloud", "#08200f", "#2a8a52", "#0e2c1a"),
        skin="#6a7a5a", dhoti="#1d3328", sash="#28503c",
        armor=dict(bz="#3a5a4a", bd="#1a3a2a", bl="#7aa08a", ir="#c9cedc", crest="#1a3a2a", crest_l="#4a8a6a"),
        cape="#1a3a2a", horns=None, build=1.3,
        arms=[Arm("L", 34, -30, hand="fist"), Arm("R", 36, 46, hand="fist", hold="pattisha", hold_dy=-6, hold_angle=12)],
    ),
)

NAMES = dict(
    ravana="Ravana",
    mahisha="Mahisha",
    hiranyakashipu="Hiranyakashipu",
    shumbha="Shumbha",
    nishumbha="Nishumbha",
    kumbhakarna="Kumbhakarna",
    tarakasura="Tarakasura",
    bhasmasura="Bhasmasura",
    indrajit="Indrajit (Meghnad)",
    asura_warrior="Asura Warrior",
    soldier_spear="Soldier (spear)",
    soldier_sword="Soldier (sword, shield)",
    dhumralochana="Dhumralochana",
    chanda="Chanda",
    munda="Munda",
)


def _default_uid(name):
    return name.replace("soldier_", "sol_") if name.startswith("soldier_") else name[:4]


def _asura_expr(em):
    """'angry' without the red anger-squiggle fx (it read as a stray red scribble on every helmet)."""
    if em == "angry":
        ch.EXPR.setdefault("asura_angry", {k: v for k, v in ch.EXPR["angry"].items() if k != "fx"})
        return "asura_angry"
    return em


def _arm_side(a):
    return "L" if getattr(a, "sd", -1) < 0 else "R"


def _clone_arm(a, **updates):
    kw = dict(side=_arm_side(a), upper=a.upper, fore=a.fore, ul=a.ul, fl=a.fl, hand=a.hand,
              hold=a.hold, hold_angle=a.hold_angle, dy=a.dy, hold_dy=a.hold_dy,
              hold_dx=a.hold_dx, back=a.back)
    kw.update(updates)
    return Arm(**kw)


def _apply_weapons_to_pose_arms(pose_arms, default_arms, pose_name):
    """Preserve each Asura's iconic weapon on front_pose arms when the pose doesn't force unarmed hands."""
    key = str(pose_name).strip().lower().replace("-", "_").replace(" ", "_")
    by_side = {_arm_side(a): a for a in (default_arms or ())}
    out = []
    for pa in pose_arms:
        side = _arm_side(pa)
        da = by_side.get(side)
        if not da or not da.hold:
            out.append(pa)
            continue
        if key in ("cross_arm_block", "archer_front_aim"):
            out.append(pa)
            continue
        if key == "overhead_cleave_ready":
            if side == "R":
                out.append(_clone_arm(pa, hold=da.hold, hold_dy=da.hold_dy, hold_angle=-10))
            else:
                out.append(pa)
            continue
        if key == "victory_salute":
            if side == "R":
                out.append(_clone_arm(pa, hold=da.hold, hold_dy=da.hold_dy, hold_angle=6))
            else:
                out.append(pa)
            continue
        if pa.hold is None:
            out.append(_clone_arm(pa, hold=da.hold, hold_dy=da.hold_dy, hold_angle=da.hold_angle))
        else:
            out.append(pa)
    return out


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
    "a": ("ah", 0.78, 1.04),
    "ah": ("ah", 0.74, 1.02),
    "i": ("ee", 0.34, 1.18),
    "u": ("oh", 0.44, 0.68),
    "oo": ("oh", 0.44, 0.68),
    "e": ("ee", 0.52, 1.06),
    "o": ("oh", 0.60, 0.78),
    "oh": ("oh", 0.58, 0.78),
    "ee": ("ee", 0.42, 1.16),
    "fv": ("ee", 0.16, 0.98),
    "m": ("smile", 0.00, 0.92),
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
    for suf in ("_d", "_bare"):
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
    """Apply universal pose_dict, hide_hand_weapon, blink, and viseme overrides."""
    kw = dict(kw)
    arms_out = [_clone_arm_hook(a) for a in arms] if arms else []
    em_out = em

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
            if "mouth_open" not in kw or kw["mouth_open"] is None:
                kw["mouth_open"] = m_open
            if "mouth_width" not in kw or kw["mouth_width"] is None:
                kw["mouth_width"] = m_width

    if hide_hand_weapon is not None and hide_hand_weapon is not False:
        arms_out = _hide_weapons_on_arms_hook(arms_out, hide_hand_weapon)

    return arms_out, em_out, kw



_ASURA_UID_COUNTER = [0]

def _sanitize_asura_hex(val, default="#3a2a3a"):
    """Sanitize and warm-crayon-harmonize a hex color string; reject XML injection or forbidden hex."""
    if val is None or not isinstance(val, str):
        return default
    s = val.strip()
    if any(ch in s for ch in ('"', "'", "<", ">", "&", ";", " ")):
        return default
    import re as _re
    m = _re.fullmatch(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", s)
    if not m:
        return default
    hx = m.group(1)
    if len(hx) == 3:
        hx = "".join(c * 2 for c in hx)
    r, g, b = int(hx[0:2], 16) / 255.0, int(hx[2:4], 16) / 255.0, int(hx[4:6], 16) / 255.0
    import colorsys as _cs
    h, sat, v = _cs.rgb_to_hsv(r, g, b)
    h_deg = h * 360.0
    if v < 0.08:
        return "#2a1d14"
    if v > 0.99 and sat < 0.02:
        return "#faf2dc"
    if sat > 0.92 and v > 0.95:
        sat = 0.76
        v = 0.88
    if 175.0 <= h_deg <= 205.0 and sat > 0.55:
        h_deg = 212.0
        sat = min(sat, 0.48)
    rr, gg, bb = _cs.hsv_to_rgb(h_deg / 360.0, sat, v)
    return f"#{int(round(rr * 255)):02x}{int(round(gg * 255)):02x}{int(round(bb * 255)):02x}"

def asura(name, uid=None, em="angry", view="front", facing=None, front_pose=None, front_pose_phase=0.5, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    if name not in SPECS:
        raise ValueError(f"Unknown asura canon {name!r}; expected one of {sorted(SPECS.keys())}")
    S = SPECS[name]
    if not uid:
        _ASURA_UID_COUNTER[0] += 1
        uid = f"{_default_uid(name)}_{_ASURA_UID_COUNTER[0]}"
    fc = dict(FACE[name])
    mus = fc.pop("muscle")
    helm = o.pop("helm", fc.pop("helm", "crest"))
    n_arms_opt = o.pop("n_arms", None)
    o.pop("wf", None)
    show_halo = bool(halo if aura is None else aura)
    eff_unarmed = bool(unarmed) or bool(o.pop("unarmed", False)) or bool(isinstance(pose_dict, dict) and pose_dict.get("unarmed"))
    if eff_unarmed and (hide_hand_weapon is None or hide_hand_weapon is False):
        hide_hand_weapon = True

    _raw_view_in = o.get("view", view)
    _parsed_v, _parsed_fc = ch.parse_view_and_facing(_raw_view_in)
    vw_pre = _parsed_v
    default_arms = _ravana_arms(vw_pre, max(2, min(10, int(n_arms_opt))) if n_arms_opt is not None else 6) if name == "ravana" else S["arms"]

    fp_overrides = {}
    if front_pose is not None:
        if fpe is None:
            raise ImportError("front_pose_engine is required when front_pose is specified")
        fp_overrides = dict(fpe.front_pose_params(front_pose, phase=front_pose_phase))
        if view is not None and str(view).lower() != "front":
            fp_overrides.pop("view", None)
        if "arms" in fp_overrides and "arms" not in o:
            fp_overrides["arms"] = _apply_weapons_to_pose_arms(fp_overrides["arms"], default_arms, front_pose)

    merged = {}
    merged.update(fp_overrides)
    merged.update(o)

    _raw_vw = merged.pop("view", view)
    vw, _vw_fc = ch.parse_view_and_facing(_raw_vw)
    _eff_facing = merged.pop("facing", facing)
    if _eff_facing is None:
        _eff_facing = _vw_fc

    _emo_kw = merged.pop("emotion", None)
    expr_raw = merged.pop("expression", _emo_kw if _emo_kw is not None else em)
    expr = _asura_expr(expr_raw)
    arms = merged.pop("arms", default_arms)
    pose = merged.pop("pose", "stand")
    if pose_dict is not None or hide_hand_weapon is not None or blink is not None or viseme is not None:
        arms, expr_hooked, merged = _apply_universal_pose_hook(
            arms, expr, merged,
            pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme,
        )
        expr = _asura_expr(expr_hooked)
        pose = merged.pop("pose", pose)
    build = merged.pop("build", fc.pop("build", 1.2))
    lower_color = _sanitize_asura_hex(merged.pop("lower_color", S.get("dhoti", "#3a2a3a")), S.get("dhoti", "#3a2a3a"))
    for _ck, _cdef in (
        ("upper_color", S.get("dhoti", "#3a2a3a")),
        ("trim", "#d89c36"),
        ("headwear_color", "#d89c36"),
        ("sleeve_col", "#3a2a3a"),
        ("hair_color", "#2a1d14"),
    ):
        if _ck in merged and merged[_ck] is not None:
            merged[_ck] = _sanitize_asura_hex(merged[_ck], _cdef)
    _skin_default = sh.mkskin(S["skin"])
    skin = merged.pop("skin", _skin_default)
    if isinstance(skin, str):
        if skin not in getattr(ch, "SKINS", {}):
            skin = _skin_default

    fig_kw = dict(
        gender=merged.pop("gender", "male"),
        pose=pose,
        skin=skin,
        hair=merged.pop("hair", fc.pop("hair", "short")),
        hair_color=merged.pop("hair_color", fc.pop("hair_color", "#1c1418")),
        beard=merged.pop("beard", fc.pop("beard", "handlebar")),
        face=merged.pop("face", fc.pop("face", "square")),
        build=build,
        nose_style=merged.pop("nose_style", fc.pop("nose_style", "classic")),
        eye_style=merged.pop("eye_style", fc.pop("eye_style", "almond")),
        headwear=merged.pop("headwear", None),
        lower=merged.pop("lower", "dhoti"),
        lower_color=lower_color,
        upper=merged.pop("upper", "bare"),
        jewelry=merged.pop("jewelry", ("earrings", "armlets", "bangles", "anklets")),
        expression=expr,
        arms=arms,
        view=vw,
        facing=_eff_facing,
    )
    for k, v in fc.items():
        fig_kw.setdefault(k, v)
    merged.pop("unarmed", None)
    merged.pop("halo", None)
    merged.pop("aura", None)
    fig_kw.update(merged)

    _strip_anger = False
    if vw in ("side", "three_quarter") and fig_kw.get("expression") == "asura_angry":
        fig_kw["expression"] = "angry"
        _explicit_fx = fig_kw.get("fx") or ()
        _strip_anger = "anger" not in _explicit_fx

    # Prevent duplicate default crayon_human jewelry/mustache under bespoke sculpted Asura regalia
    orig_jewelry = tuple(fig_kw.get("jewelry") or ())
    orig_beard = fig_kw.get("beard")
    _standing_default_legs = (fig_kw.get("pose", "stand") == "stand" and not fig_kw.get("legs") and not fig_kw.get("leg_L_foot") and not fig_kw.get("leg_R_foot"))
    if not name.startswith("soldier_"):
        _strip_j = {"earrings", "armlets", "bangles"}
        if _standing_default_legs:
            _strip_j.add("anklets")
        fig_kw["jewelry"] = tuple(j for j in orig_jewelry if j not in _strip_j)
    if orig_beard in ("handlebar", "full"):
        fig_kw["beard"] = None

    F = Figure(uid, **fig_kw)
    F.jewelry = orig_jewelry

    if _strip_anger and "fx" in F.layers:
        import re as _re
        F.layers["fx"] = [
            _re.sub(r'<g fill="none" stroke="#e8372f"[^>]*>.*?</g>', "", item)
            for item in F.layers["fx"]
        ]

    horn_col = S["horns"][0] if S.get("horns") else None
    armor_style = _asura_armor_style(name)
    # Pleated royal dhoti drapes (seated on lower2 beneath tassets & kamarbandh)
    if fig_kw.get("lower") == "dhoti":
        _asura_dhoti_drape(F, lower_color, S["armor"], style=armor_style)
    if vw in ("side", "three_quarter"):
        wf = _profile_armor(F, S["armor"], helm, vw, build=build, horn_col=horn_col, style=armor_style)
    else:
        wf = _front_armor(F, S["armor"], helm, build=build, horn_col=horn_col, arms=arms, style=armor_style)

    # Layered royal Asura necklaces (kanthi, muktavali pearl festoon & ruby-pendant hara) over kavacha
    if not name.startswith("soldier_"):
        _asura_layered_necklaces(F, S["armor"], wf=wf)
    # Multi-arm bronze-gold shoulder socket hubs when character has >2 arms (e.g. Ravana)
    _multiarm_shoulder_sockets(F, S["armor"], arms, wf=wf)
    # Ornate draped royal Asura waist sash (kamarbandh) & joint-tracked heavy keyura/vambraces/kankana
    _waist_sash(F, S.get("sash"), S["armor"], wf=wf, style=armor_style)
    _deltoid_and_armbands(F, S["armor"], wf=wf, arms=arms, style=armor_style)

    if mus:
        _muscle(F, S["skin"], S["armor"], mus, wf=wf)
    if S.get("cape"):
        _cape(F, S["cape"], S.get("cape_trim"), wf=wf)
    if S.get("multi_head"):
        _ravana_ten_head_arc(F, S["skin"], S["armor"], em=fig_kw.get("expression", ""))
    if S.get("tripundra"):
        _asura_forehead_tilak(F, style="tripundra", armor=S["armor"])
    elif name in ("mahisha", "hiranyakashipu", "shumbha", "nishumbha", "kumbhakarna", "tarakasura"):
        _asura_forehead_tilak(F, style="royal_tilak", armor=S["armor"])

    if "anklets" in orig_jewelry and not name.startswith("soldier_") and _standing_default_legs:
        _asura_anklets(F, S["armor"])
    if "earrings" in orig_jewelry and not name.startswith("soldier_"):
        _asura_kundala(F, S["armor"])
    _asura_glowing_eyes(F, S["armor"], fig_kw.get("expression"), blink=blink)
    _asura_fierce_brow(F, fig_kw.get("expression"), fig_kw.get("hair_color"))
    _asura_warrior_beard(F, orig_beard, fig_kw.get("hair_color"), armor=S["armor"])
    _asura_royal_mustache(F, orig_beard, fig_kw.get("hair_color"))
    _tusk(F)
    F.halo = show_halo
    if show_halo and S.get("aura"):
        sh.aura(F, *S["aura"])
    return F


def ravana(uid="rav", em="angry", view="front", facing=None, n_arms=6, front_pose=None, front_pose_phase=0.5, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    return asura("ravana", uid=uid, em=em, view=view, facing=facing, n_arms=n_arms, front_pose=front_pose, front_pose_phase=front_pose_phase, pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed, halo=halo, aura=aura, **o)


def hiranyakashipu(uid="hira", em="angry", view="front", facing=None, front_pose=None, front_pose_phase=0.5, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    return asura("hiranyakashipu", uid=uid, em=em, view=view, facing=facing, front_pose=front_pose, front_pose_phase=front_pose_phase, pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed, halo=halo, aura=aura, **o)


def kumbhakarna(uid="kumb", em="angry", view="front", facing=None, front_pose=None, front_pose_phase=0.5, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    return asura("kumbhakarna", uid=uid, em=em, view=view, facing=facing, front_pose=front_pose, front_pose_phase=front_pose_phase, pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed, halo=halo, aura=aura, **o)


def tarakasura(uid="tara", em="angry", view="front", facing=None, front_pose=None, front_pose_phase=0.5, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    return asura("tarakasura", uid=uid, em=em, view=view, facing=facing, front_pose=front_pose, front_pose_phase=front_pose_phase, pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed, halo=halo, aura=aura, **o)


def bhasmasura(uid="bhas", em="angry", view="front", facing=None, front_pose=None, front_pose_phase=0.5, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    return asura("bhasmasura", uid=uid, em=em, view=view, facing=facing, front_pose=front_pose, front_pose_phase=front_pose_phase, pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed, halo=halo, aura=aura, **o)


def shumbha(uid="shum", em="angry", view="front", facing=None, front_pose=None, front_pose_phase=0.5, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    return asura("shumbha", uid=uid, em=em, view=view, facing=facing, front_pose=front_pose, front_pose_phase=front_pose_phase, pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed, halo=halo, aura=aura, **o)


def nishumbha(uid="nish", em="angry", view="front", facing=None, front_pose=None, front_pose_phase=0.5, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    return asura("nishumbha", uid=uid, em=em, view=view, facing=facing, front_pose=front_pose, front_pose_phase=front_pose_phase, pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed, halo=halo, aura=aura, **o)


def mahisha(uid="mahi", em="angry", view="front", facing=None, front_pose=None, front_pose_phase=0.5, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    return asura("mahisha", uid=uid, em=em, view=view, facing=facing, front_pose=front_pose, front_pose_phase=front_pose_phase, pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed, halo=halo, aura=aura, **o)


def dhumralochana(uid="dhum", em="angry", view="front", facing=None, front_pose=None, front_pose_phase=0.5, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    return asura("dhumralochana", uid=uid, em=em, view=view, facing=facing, front_pose=front_pose, front_pose_phase=front_pose_phase, pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed, halo=halo, aura=aura, **o)


def chanda(uid="chan", em="angry", view="front", facing=None, front_pose=None, front_pose_phase=0.5, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    return asura("chanda", uid=uid, em=em, view=view, facing=facing, front_pose=front_pose, front_pose_phase=front_pose_phase, pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed, halo=halo, aura=aura, **o)


def munda(uid="mund", em="angry", view="front", facing=None, front_pose=None, front_pose_phase=0.5, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    return asura("munda", uid=uid, em=em, view=view, facing=facing, front_pose=front_pose, front_pose_phase=front_pose_phase, pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed, halo=halo, aura=aura, **o)


def soldier_spear(uid="sol_spear", em="angry", view="front", facing=None, front_pose=None, front_pose_phase=0.5, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    return asura("soldier_spear", uid=uid, em=em, view=view, facing=facing, front_pose=front_pose, front_pose_phase=front_pose_phase, pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed, halo=halo, aura=aura, **o)


def soldier_sword(uid="sol_sword", em="angry", view="front", facing=None, front_pose=None, front_pose_phase=0.5, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    return asura("soldier_sword", uid=uid, em=em, view=view, facing=facing, front_pose=front_pose, front_pose_phase=front_pose_phase, pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed, halo=halo, aura=aura, **o)


def indrajit(uid="indr", em="angry", view="front", facing=None, front_pose=None, front_pose_phase=0.5, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    return asura("indrajit", uid=uid, em=em, view=view, facing=facing, front_pose=front_pose, front_pose_phase=front_pose_phase, pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed, halo=halo, aura=aura, **o)


def asura_warrior(uid="asw", em="angry", weapon=None, view="front", facing=None, front_pose=None, front_pose_phase=0.5, pose_dict=None, hide_hand_weapon=None, blink=None, viseme=None, unarmed=False, halo=True, aura=None, **o):
    key = "soldier_spear" if weapon == "spear" else ("soldier_sword" if weapon == "sword" else "asura_warrior")
    return asura(key, uid=uid, em=em, view=view, facing=facing, front_pose=front_pose, front_pose_phase=front_pose_phase, pose_dict=pose_dict, hide_hand_weapon=hide_hand_weapon, blink=blink, viseme=viseme, unarmed=unarmed, halo=halo, aura=aura, **o)


def sheet(out, names=tuple(NAMES), name="asura_elements.svg", per=4, view="front", facing=1):
    names = tuple(names)
    figs = []
    for i, n in enumerate(names):
        f = asura(n, view=view, facing=facing)
        f.place(150 + (i % per) * 270, 150 + (i // per) * 420, .22)
        figs.append(f)
    h = 420 * ((len(names) + per - 1) // per) + 60
    lab = [(150 + (i % per) * 270, 150 + (i // per) * 420 + 292, 20, NAMES[n]) for i, n in enumerate(names)]
    open(os.path.join(out, name), "w").write(scene(figs, bg=f'<rect width="1100" height="{h}" fill="#ead9b8"/>', w=1100, h=h, labels=lab))


if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    sheet(sys.argv[1])


def render(svg_path, png_path, width=1600):
    """Render an SVG file to PNG via cairosvg (no headless browser required)."""
    import cairosvg
    cairosvg.svg2png(url=svg_path, write_to=png_path, output_width=width)
    return png_path
