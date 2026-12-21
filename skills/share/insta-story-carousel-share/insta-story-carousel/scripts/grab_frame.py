"""Grab a full-resolution frame from a video and remove burned-in subtitle text, for use as a slide backdrop.

The text is found as small bright, near-neutral strokes inside the subtitle band (white top-hat filter,
so large bright areas like sky are ignored) and inpainted from the surrounding pixels.
To remove a PERSON or object as well, pass --erase with ellipses "cx,cy,rx,ry" in pixels (repeatable).

Usage: python grab_frame.py VIDEO SECONDS OUT.png [--band 0.38 0.66] [--no-clean] [--erase 820,540,120,300]
"""
import argparse
import os
import subprocess
import sys

import cv2
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ffmpeg  # noqa: E402


def grab(video, t, out):
    subprocess.run([ffmpeg(), "-loglevel", "error", "-y", "-ss", str(t), "-i", video, "-frames:v", "1", out], check=True)


def clean(img, band=(0.38, 0.66), xband=(0.05, 0.95)):
    h, w = img.shape[:2]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    tophat = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
    sat = img.max(axis=2).astype(int) - img.min(axis=2).astype(int)
    mask = ((tophat > 45) & (gray > 150) & (sat < 60)).astype(np.uint8) * 255
    region = np.zeros_like(mask)
    region[int(h * band[0]):int(h * band[1]), int(w * xband[0]):int(w * xband[1])] = 255
    mask = cv2.dilate(cv2.bitwise_and(mask, region), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    return cv2.inpaint(img, mask, 9, cv2.INPAINT_TELEA), mask


def erase(img, ellipses):
    mask = np.zeros(img.shape[:2], np.uint8)
    for cx, cy, rx, ry in ellipses:
        cv2.ellipse(mask, (cx, cy), (rx, ry), 0, 0, 360, 255, -1)
    return cv2.inpaint(img, mask, 15, cv2.INPAINT_TELEA)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("t", type=float)
    ap.add_argument("out")
    ap.add_argument("--band", nargs=2, type=float, default=[0.38, 0.66])
    ap.add_argument("--no-clean", action="store_true")
    ap.add_argument("--erase", action="append", default=[], help="cx,cy,rx,ry ellipse to inpaint (pixels)")
    a = ap.parse_args()
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    grab(a.video, a.t, a.out)
    img = cv2.imread(a.out)
    if not a.no_clean:
        img, _ = clean(img, tuple(a.band))
    if a.erase:
        img = erase(img, [tuple(int(v) for v in e.split(",")) for e in a.erase])
    cv2.imwrite(a.out, img)
    print(a.out)
