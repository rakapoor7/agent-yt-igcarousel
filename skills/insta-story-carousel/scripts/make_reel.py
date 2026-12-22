#!/usr/bin/env python3
"""Turn a finished carousel folder into a 9:16 Instagram Reel with soft music: <folder>/ig/reel.mp4

  python make_reel.py 03_output/07-some-slug [--sec 3.4]

- Each slide (01.png ...) sits in the middle of a 1080x1920 frame, over a blurred, darkened copy of itself,
  with a slow push-in and a short cross-fade to the next slide. The KARM PAATH logo is already on every slide
  (same top-left spot), so it is on the Reel too.
- The last slide stays a little longer.
- Music: a licensed track from assets/music/ (mp3/m4a/wav the user added and may use), chosen in turn by the
  carousel number; if there is none, a soft tanpura-style drone is synthesised here from sine waves
  (no samples, no AI), so there is never a copyright problem.
"""
import argparse, glob, os, re, subprocess, sys, tempfile, wave

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
MUSIC_DIR = os.path.join(HERE, "..", "assets", "music")
W, H, FPS = 1080, 1920, 30


def frame_bg(slide):
    bg = slide.resize((int(slide.width * H / slide.height), H), Image.LANCZOS)
    x = (bg.width - W) // 2
    bg = bg.crop((x, 0, x + W, H)).filter(ImageFilter.GaussianBlur(40))
    return ImageEnhance.Brightness(bg).enhance(0.45)


def tanpura(seconds, path, sr=44100):
    """A gentle drone: Sa (C#3) and Pa, plucked in the classic Pa-Sa-Sa-Sa(low) cycle, with soft harmonics."""
    sa = 138.59
    notes = [sa * 1.5 / 2 * 2, sa * 2, sa * 2, sa]  # Pa, Sa', Sa', Sa
    n = int(seconds * sr); out = np.zeros(n)
    t_note = np.arange(int(sr * 4.0)) / sr
    k, step = 0, 0.62
    pos = 0
    while pos < n:
        f = notes[k % 4]; k += 1
        env = np.exp(-t_note * 0.9) * (1 - np.exp(-t_note * 40))
        tone = sum(a * np.sin(2 * np.pi * f * h * t_note + h) for h, a in [(1, 1), (2, .5), (3, .35), (4, .22), (5, .14), (6, .08)])
        tone *= (1 + 0.004 * np.sin(2 * np.pi * 5 * t_note))  # tiny shimmer
        seg = (env * tone)[: n - pos]
        out[pos: pos + len(seg)] += seg
        pos += int(sr * step) if k % 4 else int(sr * step * 1.6)
    out += 0.25 * np.sin(2 * np.pi * sa / 2 * np.arange(n) / sr)  # low hum
    fade = np.minimum(1, np.minimum(np.arange(n) / (sr * 1.5), (n - np.arange(n)) / (sr * 2.0)))
    out = out * fade; out = out / (np.abs(out).max() + 1e-9) * 0.35
    st = np.stack([out, np.roll(out, int(sr * 0.012))], 1)  # slight stereo width
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((st * 32767).astype(np.int16).tobytes())


def pick_music(folder):
    tracks = sorted(glob.glob(os.path.join(MUSIC_DIR, "*.mp3")) + glob.glob(os.path.join(MUSIC_DIR, "*.m4a")) +
                    glob.glob(os.path.join(MUSIC_DIR, "*.wav")))
    if not tracks:
        return None
    m = re.match(r"(\d+)", os.path.basename(os.path.abspath(folder)))
    return tracks[(int(m.group(1)) if m else 0) % len(tracks)]


def main(folder, sec):
    slides = [Image.open(p).convert("RGB") for p in sorted(glob.glob(os.path.join(folder, "[0-9][0-9].png")))]
    if not slides:
        sys.exit("no slides found")
    os.makedirs(os.path.join(folder, "ig"), exist_ok=True)
    out = os.path.join(folder, "ig", "reel.mp4")
    durs = [sec] * (len(slides) - 1) + [sec + 1.6]
    fade = 0.35
    total = sum(durs)
    tmp = tempfile.mkdtemp()
    sw = W; sh = int(slides[0].height * W / slides[0].width)
    y0 = (H - sh) // 2
    # render frames to a raw pipe
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
                            "-pix_fmt", "yuv420p", os.path.join(tmp, "v.mp4")], stdin=subprocess.PIPE)
    prepared = []
    for s in slides:
        bg = frame_bg(s)
        prepared.append((bg, s.resize((sw, sh), Image.LANCZOS)))

    def compose(i, t_in):
        bg, fg = prepared[i]
        z = 1 + 0.035 * (t_in / durs[i])  # slow push-in
        fw, fh = int(sw * z), int(sh * z)
        f2 = fg.resize((fw, fh), Image.BILINEAR)
        fr = bg.copy(); fr.paste(f2, ((W - fw) // 2, y0 - (fh - sh) // 2))
        return fr

    for i, d in enumerate(durs):
        nfr = int(round(d * FPS))
        for k in range(nfr):
            t = k / FPS
            fr = compose(i, t)
            if i + 1 < len(durs) and t > d - fade:
                a = (t - (d - fade)) / fade
                fr = Image.blend(fr, compose(i + 1, 0), a)
            enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait()
    music = pick_music(folder)
    if music is None:
        music = os.path.join(tmp, "a.wav"); tanpura(total + 1, music)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(tmp, "v.mp4"), "-i", music,
                    "-filter_complex", f"[1:a]afade=t=in:d=1,afade=t=out:st={total - 2:.2f}:d=2,volume=0.9[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "44100",
                    "-shortest", "-movflags", "+faststart", out], check=True)
    print(out, f"{total:.1f}s", "music:", os.path.basename(music) if MUSIC_DIR in music else "synth tanpura")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("folder"); ap.add_argument("--sec", type=float, default=3.4)
    a = ap.parse_args(); main(a.folder, a.sec)
