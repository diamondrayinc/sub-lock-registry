#!/usr/bin/env python3
"""Render static/og/og-default.png (1200x630) and assets/favicon.svg from conf.py."""
import glob, os
from PIL import Image, ImageDraw, ImageFont
import conf as C
HERE = os.path.dirname(os.path.abspath(__file__))
def font(pat, size):
    for p in glob.glob(pat, recursive=True):
        try: return ImageFont.truetype(p, size)
        except Exception: pass
    return ImageFont.load_default()
F = "/usr/share/fonts/truetype/**/Asap-VariableFont*.ttf"
im = Image.new("RGB", (1200, 630), C.OG_BG)
d = ImageDraw.Draw(im)
d.rectangle([0, 0, 1200, 14], fill="#c58b17")
d.text((70, 150), C.SITE, font=font(F, 92), fill="white")
d.text((70, 290), C.OG_L1, font=font(F, 44), fill="#f5c65b")
d.text((70, 345), C.OG_L2, font=font(F, 44), fill="#f5c65b")
d.text((70, 480), C.OG_L3, font=font(F, 32), fill="#dbe7ee")
d.text((70, 540), C.OPERATOR, font=font(F, 32), fill="#9fb8c6")
os.makedirs(os.path.join(HERE, "static", "og"), exist_ok=True)
im.save(os.path.join(HERE, "static", "og", "og-default.png"), optimize=True)
open(os.path.join(HERE, "assets", "favicon.svg"), "w").write(f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect width="64" height="64" rx="14" fill="{C.OG_BG}"/>
  <rect x="6" y="6" width="52" height="52" rx="10" fill="none" stroke="#f5c65b" stroke-width="3"/>
  <text x="32" y="42" text-anchor="middle" font-family="system-ui,sans-serif" font-size="26" font-weight="800" fill="#ffffff">{C.FAVICON_TXT}</text>
</svg>
''')
print("og + favicon written")
