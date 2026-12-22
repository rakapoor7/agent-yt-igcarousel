"""Make a 1080x1350 backdrop: a video frame across the top (TOP px tall), dark below.
Use it as an `art` path with "fade": [0.495, 0.535] and "ty": 0.535 so faces stay visible above the text.
Usage: topframe.py FRAME OUT [--fx 0.5] [--fy 0.5] [--zoom 1.0] [--top 700] [--trim L,T,R,B]"""
import argparse
from PIL import Image
ap = argparse.ArgumentParser()
ap.add_argument("frame"); ap.add_argument("out")
ap.add_argument("--fx", type=float, default=0.5); ap.add_argument("--fy", type=float, default=0.5)
ap.add_argument("--zoom", type=float, default=1.0); ap.add_argument("--top", type=int, default=790)
ap.add_argument("--trim", default="0,0,0,0")
a = ap.parse_args()
W, H = 1080, 1350
im = Image.open(a.frame).convert("RGB")
l, t, r, b = map(int, a.trim.split(","))
im = im.crop((l, t, im.width - r, im.height - b))
s = max(a.top / im.height, W / im.width) * a.zoom  # always cover the full width
im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
x = min(max(int(a.fx * im.width - W / 2), 0), im.width - W)
y = min(max(int(a.fy * im.height - a.top / 2), 0), im.height - a.top)
canvas = Image.new("RGB", (W, H), (16, 9, 6))
canvas.paste(im.crop((x, y, x + W, y + a.top)), (0, 0))
canvas.save(a.out)
