"""One frame every N seconds, tiled with timestamps, to see what a video looks like and pick a backdrop.
Usage: python contact_sheet.py VIDEO OUT.jpg [--every 30] [--cols 8]"""
import argparse
import glob
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ffmpeg  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("video")
ap.add_argument("out")
ap.add_argument("--every", type=float, default=30)
ap.add_argument("--cols", type=int, default=8)
a = ap.parse_args()
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([ffmpeg(), "-loglevel", "error", "-i", a.video, "-vf", f"fps=1/{a.every},scale=320:-2",
                    os.path.join(tmp, "f_%04d.jpg")], check=True)
    fs = sorted(glob.glob(os.path.join(tmp, "f_*.jpg")))[:96]
    w, h = Image.open(fs[0]).size
    sheet = Image.new("RGB", (w * a.cols, h * ((len(fs) + a.cols - 1) // a.cols)), "black")
    for i, f in enumerate(fs):
        x, y = (i % a.cols) * w, (i // a.cols) * h
        sheet.paste(Image.open(f), (x, y))
        t = int(i * a.every)
        d = ImageDraw.Draw(sheet)
        d.rectangle((x, y, x + 64, y + 18), fill="black")
        d.text((x + 4, y + 3), f"{t // 60}:{t % 60:02d} ({t}s)", fill="yellow")
    sheet.save(a.out, quality=82)
print(a.out, f"({len(fs)} frames, every {a.every:g}s)")
