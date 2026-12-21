"""Grab a full-resolution frame from a video and remove burned-in subtitle text.

The text is found as small bright, near-neutral strokes inside the subtitle band (white top-hat
filter, so large bright areas like sky are ignored). It is then inpainted from the surrounding pixels.

Usage: .venv/bin/python -I tools/clean_frame.py VIDEO SECONDS OUT.png [--band 0.38 0.66] [--no-clean]
"""
import argparse
import subprocess

import cv2
import numpy as np


def grab(video, t, out):
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(t), "-i", video,
                    "-frames:v", "1", out], check=True)


def clean(img, band=(0.38, 0.66), xband=(0.05, 0.95)):
    h, w = img.shape[:2]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21))
    tophat = cv2.morphologyEx(gray, cv2.MORPH_TOPHAT, k)
    sat = img.max(axis=2).astype(int) - img.min(axis=2).astype(int)
    mask = ((tophat > 45) & (gray > 150) & (sat < 60)).astype(np.uint8) * 255
    region = np.zeros_like(mask)
    region[int(h * band[0]):int(h * band[1]), int(w * xband[0]):int(w * xband[1])] = 255
    mask = cv2.bitwise_and(mask, region)
    # keep only text-like rows: subtitle strokes cluster on a horizontal line
    mask = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
    return cv2.inpaint(img, mask, 9, cv2.INPAINT_TELEA), mask


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("t", type=float)
    ap.add_argument("out")
    ap.add_argument("--band", nargs=2, type=float, default=[0.38, 0.66])
    ap.add_argument("--no-clean", action="store_true")
    a = ap.parse_args()
    grab(a.video, a.t, a.out)
    if not a.no_clean:
        img = cv2.imread(a.out)
        out, _ = clean(img, tuple(a.band))
        cv2.imwrite(a.out, out)
    print(a.out)
