"""usage: python3 audit.py <svg> [<svg> ...]   - layout audit of figure groups in rendered SVG sheets (needs Chrome).
reports: figures cut by the frame, figure-figure overlap, text labels touching a figure. Output lines start with WARN or INFO."""
import sys, os
from playwright.sync_api import sync_playwright
JS = """() => {
  const svg = document.querySelector('svg'); const W = +svg.getAttribute('width'), H = +svg.getAttribute('height');
  const figs = [...svg.querySelectorAll(':scope > g[filter="url(#crayon)"]')].map(g => { const r = g.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; });
  const txt = [...svg.querySelectorAll(':scope > text')].map(t => { const r = t.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom, t.textContent]; });
  return {W, H, figs, txt};
}"""
def inter(a, b):
    w = min(a[2], b[2]) - max(a[0], b[0]); h = min(a[3], b[3]) - max(a[1], b[1])
    return max(0, w) * max(0, h)
def area(a): return max(1, (a[2] - a[0]) * (a[3] - a[1]))
def audit(paths):
    out = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); pg = b.new_page(viewport={"width": 1280, "height": 1700})
        for f in paths:
            pg.goto("file://" + os.path.abspath(f)); r = pg.evaluate(JS); n = os.path.basename(f)
            for i, a in enumerate(r["figs"]):
                over = [k for k, v in (("left", -a[0]), ("top", -a[1]), ("right", a[2] - r["W"]), ("bottom", a[3] - r["H"])) if v > 6]
                if over: out.append(f"INFO {n}: figure {i} cut by frame ({', '.join(over)}) - fine for bust crops, check props/flags")
                for j in range(i + 1, len(r["figs"])):
                    o = inter(a, r["figs"][j]) / min(area(a), area(r["figs"][j]))
                    if o > .25: out.append(f"WARN {n}: figures {i} and {j} overlap {o*100:.0f}% of the smaller box")
                for t in r["txt"]:
                    if inter(a, t[:4]) > 0: out.append(f"WARN {n}: label '{t[4]}' touches figure {i}")
        b.close()
    return out
if __name__ == "__main__":
    res = audit(sys.argv[1:]); print("\n".join(res) if res else "audit: no warnings")
