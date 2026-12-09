"""usage: python3 compare.py <old_out> <new_out> <dest>  -> compare_<name>.png (OLD | NEW); sheets only in NEW are NEW-only"""
import glob, os, sys
from PIL import Image, ImageDraw
old, new, dest = sys.argv[1:4]; os.makedirs(dest, exist_ok=True)
for f in sorted(glob.glob(os.path.join(new, "*.png"))):
    name = os.path.basename(f); b = Image.open(f).convert("RGB"); op = os.path.join(old, name)
    a = Image.open(op).convert("RGB") if os.path.exists(op) else None
    W = (a.width + 20 if a else 0) + b.width; H = max(a.height if a else 0, b.height) + 60
    im = Image.new("RGB", (W, H), "white"); d = ImageDraw.Draw(im); x = 0
    if a: im.paste(a, (0, 60)); d.text((20, 18), "OLD", fill="black"); x = a.width + 20
    im.paste(b, (x, 60)); d.text((x + 20, 18), "NEW" if a else "NEW (no old equivalent)", fill="black")
    im.save(os.path.join(dest, "compare_" + name))
print("compare written to", dest)
