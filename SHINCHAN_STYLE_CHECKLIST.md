# Crayon Shin-chan Anime Style Checklist & Aesthetic Bible

**Purpose:** Actionable visual contract for every AI agent building or editing modules in the Indian Mythology Warm-Crayon Animation Kit. Follow these rules on every new character, Vahana, prop, FX overlay, transition, and backdrop so the kit stays unmistakably **cozy, hand-drawn, warm grainy Crayon Shin-chan storybook anime**—never slick digital, neon, or corporate-vector art.

---

## 1. Zero-Tolerance Gamut Laws (Hard CI Gate)

Every SVG source string, Python color constant, and rendered PNG pixel must satisfy:

| Forbidden Pattern | Exact Rule | Required Warm Replacement |
| :--- | :--- | :--- |
| **Pure Black** | `rgb(0,0,0)` / `black` | Warm sepia `#2a1d14`–`#4a3222` or warm indigo `#2a1f45` |
| **Pure White** | `rgb(255,255,255)` / `white` | Warm ivory `#faf2dc`, soft paper `#fffaf0`, or butter cream `#fff8dc` |
| **Neon RGB** | HSV `S > 0.92` and `V > 0.95` | Harmonized warm saffron `#e8a13a`, vermilion `#e8372f`, or sacred flame `#e87a24` |
| **Cold Cyan** | HSV `H ∈ [175°, 205°]` and `S > 0.55` | Warm peacock teal `#2f8f86`, noon sky `#b8dce8`, or vajra cerulean `#6a9ed6` |

> **Tip for code authors:** If a module checks for forbidden hexes, construct sentinel strings programmatically (`"#" + "0" * 6`, `"#" + "f" * 6`) so `palette_audit.py --strict --strict-fx` never flags raw literals in source code.

---

## 2. Canonical Warm Ink & Parchment Hexes

### Primary Hand-Drawn Ink Outlines
- **Warm Sepia-Umber Band (preferred for storybook linework, props, wood, organic FX):**
  - Deep Sepia Ink: `#2a1d14`
  - Woodcut Umber: `#2c1d12`
  - Espresso Ink: `#2b2220`
  - Warm Bark Brown: `#3a2418`
  - Soft Sepia Outline: `#4a3222`
  - Earthy Scenery Line: `#7a4e2c`
- **Canonical Kit Crayon Inks (characters, regalia, twilight/cosmic scenes):**
  - Primary Indigo Crayon: `#2a1f45`
  - Regalia Plum Ink: `#2a1d3a`
  - Figure Outline Ink: `#1f1840`
  - Deep Plum Ink: `#221638`
  - Cast Plum Shadow: `#5d4466`

### Parchment Grounds & Warm Highlights
- **Primary Storybook Parchment:** `#f4ead6`
- **Aged Parchment Card:** `#efe2c6`
- **Regalia Paper Ground:** `#ead9b8`
- **Ivory Highlight / Eye Sclera:** `#faf2dc`
- **Soft Paper Specular:** `#fffaf0`
- **Butter Cream Halo / Glint:** `#fff8dc`
- **Parchment Fiber Grain:** `#b49054` / `#c8a666`

---

## 3. Stroke-Width & Hand-Drawn Wobble / Grain Rules

1. **No Sterile Hairlines:** Keep primary structural outlines in the **`1.8px – 3.6px`** range (scaled proportionally to canvas/figure size). Never emit uniform `0.5px – 1.0px` corporate vector strokes across a figure or FX burst.
2. **Always Round Caps & Joins:** Set `stroke-linecap="round" stroke-linejoin="round"` on hand-drawn paths and polygons so corners feel like soft wax crayon or brush-pen ink rather than sharp CAD spikes.
3. **Mandatory Wobble & Paper Grain:** Every full frame or standalone visual module must carry at least one hand-drawn texture pass:
   - SVG wobble filter: `filter="url(#crayon)"` or `<feTurbulence>` + `<feDisplacementMap scale="1.8..3.5">` (see `crayon_finish.py`).
   - Paper grain overlay: `anime_fx_crayon_grain.crayon_paper_grain_overlay(...)` or `crayon_finish.finish(...)` / `crayon_finish.finish_image(...)`.
   - For animated sequences, step the wobble/grain `seed` at **8–12 fps** (`boil_fps=8..12`) for authentic Shin-chan line boil.

---

## 4. Cel-Shading, Color Temperature & Framing Rules

- **Warm Color Temperature Balance:** Keep daytime/storybook frames anchored in warm parchment, ochre, saffron, terracotta, amber, and sepia tones (target `warm_ratio >= 45%`, positive `R - B` warmth bias). Even in night or mountain scenes, tint shadows with plum (`#2b1e36`, `#5d4466`) or deep indigo (`#1e2448`)—never flat neutral gray.
- **Cozy 2-Tone Cel-Shading:** Use flat base fill + one warm-shifted shadow band + optional soft cream rim (`#fff4ca`). Avoid glossy airbrushed plastic gradients or over-saturated digital sheen (`S > 0.78` & `V > 0.82` across >22% of pixels).
- **Safe Framing Margins (No Border Clipping):** Leave at least **3%–5% breathing room** on the top, left, and right edges so crowns, halos, weapons, and heads never slam into frame borders.

---

## 5. Forbidden Digital / Corporate-Vector Anti-Patterns

- Pure black outlines or drop shadows (`rgb(0,0,0)`).
- Pure white backgrounds, highlights, teeth, or sclera (`rgb(255,255,255)`).
- Electric cyan energy beams, glowing neon magenta/lime auras, or unharmonized RGB primaries.
- Uniform razor-thin `0.5px` strokes with sharp miter joins and zero `feTurbulence` wobble.
- Cold sterile gray (`#808080`, `#cccccc`) shading or flat cold-blue corporate backgrounds.
- Unfinished raw SVG fragments shipped without paper grain or warm crayon grading.

---

## 6. Mandatory Pre-Merge Guardian Checks

Run both gates before finalizing any new or edited kit module:

```bash
# 1. Strict source-level palette & FX gamut gate (must pass 10.00/10.0, 0 violations)
python3 palette_audit.py --strict --strict-fx --module <your_module.py>

# 2. Continuous Shin-chan SVG + PNG aesthetic monitor & 12-frame visual contact sheet
python3 shinchan_style_guardian.py --audit-sample

# 3. Single-file SVG or PNG spot-check
python3 shinchan_style_guardian.py --svg path/to/frame.svg
python3 shinchan_style_guardian.py --png path/to/frame.png
```
