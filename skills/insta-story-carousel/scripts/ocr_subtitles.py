"""Read subtitles that are burned into a video (for videos with no YouTube captions).
Needs the `tesseract` command (apt-get install -y tesseract-ocr).

Usage: python ocr_subtitles.py VIDEO OUT/transcript.md [--band 0.80 0.96] [--every 1]
--band is the strip (top, bottom as fractions of the height) where the subtitles sit.
"""
import argparse, difflib, glob, os, re, subprocess, sys, tempfile
import cv2

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ffmpeg  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("out")
ap.add_argument("--band", nargs=2, type=float, default=[0.80, 0.96])
ap.add_argument("--every", type=float, default=1.0)
a = ap.parse_args()
tmp = tempfile.mkdtemp()
top, bot = a.band
subprocess.run([ffmpeg(), "-v", "error", "-i", a.video, "-vf",
                f"fps=1/{a.every},crop=iw*0.7:ih*{bot-top}:iw*0.15:ih*{top},scale=-1:200",
                os.path.join(tmp, "f%05d.png")], check=True)
lines, prev = [], ""
for i, p in enumerate(sorted(glob.glob(os.path.join(tmp, "f*.png")))):
    g = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2GRAY)
    _, t = cv2.threshold(g, 200, 255, cv2.THRESH_BINARY_INV)
    cv2.imwrite(p, t)
    txt = subprocess.run(["tesseract", p, "-", "--psm", "6"], capture_output=True, text=True).stdout
    txt = " ".join(l.strip() for l in txt.splitlines() if len(re.sub(r"[^A-Za-z]", "", l)) >= 4)
    if not txt:
        prev = ""; continue
    if difflib.SequenceMatcher(None, txt, prev).ratio() > 0.7:
        continue
    prev = txt
    s = int(i * a.every)
    lines.append(f"[{s // 60:02d}:{s % 60:02d}] {txt}")
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
open(a.out, "w", encoding="utf-8").write(
    f"# Transcript (OCR of burned-in subtitles; expect some noise)\n\n" + "\n".join(lines) + "\n")
print(a.out)
