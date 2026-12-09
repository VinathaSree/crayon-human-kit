"""usage: python3 bench.py <module_dir> <out_dir>   (runs <module_dir>/demo_humans.py, renders every svg it writes to png)"""
import glob, os, subprocess, sys
from playwright.sync_api import sync_playwright
mod, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
os.makedirs(out, exist_ok=True)
subprocess.run([sys.executable, os.path.join(mod, "demo_humans.py")], cwd=out, env=dict(os.environ, PYTHONPATH=mod), check=True)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    for f in sorted(glob.glob(os.path.join(out, "*.svg"))):
        svg = open(f).read(); h = int(svg.split('height="')[1].split('"')[0]); w = int(svg.split('width="')[1].split('"')[0])
        pg = b.new_page(viewport={"width": w, "height": h}); pg.goto("file://" + f); pg.wait_for_timeout(400)
        pg.screenshot(path=f[:-4] + ".png")
    b.close()
print("rendered", out)
try:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import audit
    print("\n".join(audit.audit(sorted(glob.glob(os.path.join(out, "*.svg"))))))
except Exception as ex:
    print("audit skipped:", ex)
