"""Download a YouTube video + its captions into a folder and write a readable transcript.md.

Usage: python fetch_video.py URL OUT_DIR [--langs en,en-orig,hi,hi-orig] [--no-video]
Writes OUT_DIR/video.mp4, video.<lang>.vtt, video.info.json and transcript.md ([mm:ss] paragraphs every 45 s).
Also: python fetch_video.py --transcript-only some.vtt OUT_DIR   (rebuild transcript.md from a .vtt)
"""
import argparse
import glob
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ffmpeg  # noqa: E402


def vtt_to_transcript(vtt, out, every=45):
    text = open(vtt, encoding="utf-8").read()
    cues = re.findall(r"(\d+):(\d+):(\d+)\.\d+ --> [^\n]*\n(.*?)(?:\n\n|\Z)", text, re.S)
    words, last = [], ""
    for hh, mm, ss, body in cues:
        t = int(hh) * 3600 + int(mm) * 60 + int(ss)
        for line in body.splitlines():
            line = re.sub(r"<[^>]+>", "", line).strip()
            if not line or line == last:
                continue
            # auto-captions roll: each cue repeats the previous line, so keep only the new part
            if last and line.startswith(last):
                line = line[len(last):].strip()
            elif last and last.endswith(line):
                continue
            last = re.sub(r"<[^>]+>", "", body.splitlines()[-1]).strip()
            if line:
                words.append((t, line))
    paras, cur, start = [], [], None
    for t, line in words:
        if start is None:
            start = t
        if t - start >= every and cur:
            paras.append((start, " ".join(cur)))
            cur, start = [], t
        cur.append(line)
    if cur:
        paras.append((start, " ".join(cur)))
    with open(out, "w", encoding="utf-8") as f:
        f.write(f"# Transcript (from {os.path.basename(vtt)})\n\n")
        for s, p in paras:
            f.write(f"[{s // 60:02d}:{s % 60:02d}] {re.sub(r'  +', ' ', p)}\n\n")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("out_dir")
    ap.add_argument("--langs", default="en,en-orig,hi,hi-orig")
    ap.add_argument("--no-video", action="store_true", help="captions + info only")
    ap.add_argument("--transcript-only", action="store_true", help="url is a .vtt file; just rebuild transcript.md")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    if a.transcript_only:
        print(vtt_to_transcript(a.url, os.path.join(a.out_dir, "transcript.md")))
        return
    base = [sys.executable, "-m", "yt_dlp", "--ffmpeg-location", ffmpeg(), "-o", os.path.join(a.out_dir, "video.%(ext)s")]
    subs = ["--write-subs", "--write-auto-subs", "--sub-format", "vtt", "--write-info-json"]
    if a.no_video:
        subprocess.run(base + subs + ["--skip-download", "--sub-langs", a.langs, a.url])
    else:
        subprocess.run(base + ["-f", "bv*[height<=1080][ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b", "--merge-output-format", "mp4", a.url], check=True)
        # captions separately, one language at a time: asking for many at once often gets HTTP 429
        for lang in a.langs.split(","):
            subprocess.run(base + subs + ["--skip-download", "--sub-langs", lang, a.url])
            if glob.glob(os.path.join(a.out_dir, "*.vtt")):
                break
    vtts = sorted(glob.glob(os.path.join(a.out_dir, "*.vtt")))
    if not vtts:
        print("no captions found: watch the video or use a different one", file=sys.stderr)
        return
    print(vtt_to_transcript(vtts[0], os.path.join(a.out_dir, "transcript.md")))


if __name__ == "__main__":
    main()
