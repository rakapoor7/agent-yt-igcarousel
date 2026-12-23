#!/usr/bin/env python3
"""Turn a finished carousel folder into a 9:16 Instagram Reel: <folder>/ig/reel.mp4
By default the Reel has NO music: the user adds a song from Instagram's library in the app. --music adds one.

  python make_reel.py 03_output/07-some-slug [--sec 0.5 (extra time per frame)]

- Frames are drawn natively in 9:16 from spec.json by reel_frames.py: the whole picture (never cropped) above
  big text, no "SWIPE" and no arrows, the KARM PAATH logo top-left; short cross-fades between frames.
- The last slide stays a little longer.
- Music: a licensed track from assets/music/ (mp3/m4a/wav the user added and may use), chosen in turn by the
  carousel number; if there is none, a bansuri (Krishna's flute) melody in Raag Bhupali over a tanpura drone is synthesised here
  (no samples, no AI), so there is never a copyright problem.
"""
import argparse, glob, os, re, subprocess, sys, tempfile, wave

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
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


# Raag Bhupali (Sa Re Ga Pa Dha): calm, devotional, often heard on the bansuri. (ratio to Sa, beats)
BHUPALI = [
    [(5/4, 2), (9/8, .75), (1, 2), (5/6, 1), (1, 1), (9/8, 2.5), (0, .75)],
    [(5/4, 1), (3/2, 1), (5/3, 2), (3/2, .75), (5/4, .75), (9/8, 1), (5/4, 3), (0, .75)],
    [(3/2, 1), (5/3, 1), (2, 2.5), (5/3, .75), (3/2, .75), (5/4, 1.5), (0, .5)],
    [(5/4, 1), (9/8, 1), (1, 1), (5/6, 1), (1, 4), (0, 1)],
]


def bansuri(seconds, sr=44100, sa=277.18, beat=0.62, seed=7):
    """A soft bamboo-flute line: breathy tone, gentle vibrato, gliding (meend) between notes, room echo."""
    rng = np.random.default_rng(seed)
    n = int(seconds * sr)
    f_t = np.zeros(n); a_t = np.zeros(n); since = np.zeros(n)
    pos, k = int(sr * 0.8), 0
    while pos < n:
        for ratio, b in BHUPALI[k % len(BHUPALI)]:
            m = int(b * beat * sr); end = min(n, pos + m)
            if ratio:
                f_t[pos:end] = sa * ratio; a_t[pos:end] = 1.0
                since[pos:end] = np.arange(end - pos) / sr
            else:
                f_t[pos:end] = f_t[pos - 1] if pos else sa
            pos = end
            if pos >= n:
                break
        k += 1
    f_t[f_t == 0] = sa

    def smooth(x, tau):
        a = np.exp(-1 / (tau * sr)); y = np.empty_like(x); acc = x[0]
        for i in range(0, len(x), 64):  # blockwise one-pole smoothing (fast enough)
            blk = x[i:i + 64]; acc = acc * a ** len(blk) + blk.mean() * (1 - a ** len(blk)); y[i:i + 64] = acc
        return y
    f = smooth(f_t, 0.06)           # meend: glide between notes
    amp = smooth(a_t, 0.09)         # soft tonguing, legato
    vib = 1 + 0.006 * np.minimum(1, since / 0.5) * np.sin(2 * np.pi * 5.2 * np.arange(n) / sr)
    ph = 2 * np.pi * np.cumsum(f * vib) / sr
    tone = np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
    breath = rng.standard_normal(n); breath = np.convolve(breath, np.ones(40) / 40, "same")
    out = amp * (tone * 0.9 + breath * 0.10 * (0.5 + 0.5 * np.sin(ph)))
    ir_len = int(sr * 2.0); t = np.arange(ir_len) / sr   # simple hall echo
    ir = rng.standard_normal(ir_len) * np.exp(-t * 3.2) * 0.007; ir[0] = 1
    L = 1 << int(np.ceil(np.log2(n + ir_len)))
    wet = np.fft.irfft(np.fft.rfft(out, L) * np.fft.rfft(ir, L), L)[:n]
    return wet / (np.abs(wet).max() + 1e-9)


def krishna_music(seconds, path, sr=44100):
    """Bansuri melody over the tanpura drone, written to a stereo wav."""
    tmp = path + ".tanpura.wav"; tanpura(seconds, tmp, sr)
    with wave.open(tmp) as w:
        tp = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, 2).astype(float) / 32767
    os.remove(tmp)
    fl = bansuri(seconds, sr)[: len(tp)]
    fade = np.minimum(1, np.minimum(np.arange(len(fl)) / (sr * 1.0), (len(fl) - np.arange(len(fl))) / (sr * 2.5)))
    mix = tp * 0.55 + np.stack([fl, np.roll(fl, int(sr * 0.015))], 1)[: len(tp)] * 0.42 * fade[:, None]
    mix = mix / (np.abs(mix).max() + 1e-9) * 0.8
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes((mix * 32767).astype(np.int16).tobytes())


def pick_music(folder):
    tracks = sorted(glob.glob(os.path.join(MUSIC_DIR, "*.mp3")) + glob.glob(os.path.join(MUSIC_DIR, "*.m4a")) +
                    glob.glob(os.path.join(MUSIC_DIR, "*.wav")))
    if not tracks:
        return None
    m = re.match(r"(\d+)", os.path.basename(os.path.abspath(folder)))
    return tracks[(int(m.group(1)) if m else 0) % len(tracks)]


def reading_time(slide, extra=0.0):
    """How long a frame stays, from reading psychology for viewers aged 30-60 reading Hinglish on a phone:
    ~1 s to take in the new picture, then ~3.2 words a second (slower than the ~4/s of fluent adults; big
    headline words are read at a glance), plus half a second to let the line land. 4.5-7.5 s a frame, so a
    7-frame Reel runs ~45 s: easy to read, short enough that people watch to the end."""
    words = sum(len(b["text"].replace("|", " ").split()) for b in slide["blocks"])
    return round(min(7.5, max(4.5, 1.0 + words / 3.2 + 0.5)) + extra, 1)


def main(folder, sec, with_music=False):
    import json
    from reel_frames import reel_frame
    spec = json.load(open(os.path.join(folder, "spec.json"), encoding="utf-8"))
    frames = [reel_frame(sl, spec, os.path.abspath(folder)) for sl in spec["slides"]]  # native 9:16, no arrows
    if not frames:
        sys.exit("no slides in spec.json")
    os.makedirs(os.path.join(folder, "ig"), exist_ok=True)
    for i, f in enumerate(frames, 1):  # keep a look at what the Reel shows
        f.convert("RGB").resize((540, 960)).save(os.path.join(folder, "ig", f"_reel_frame{i:02d}.jpg"), quality=80)
    out = os.path.join(folder, "ig", "reel.mp4")
    durs = [reading_time(sl, sec) for sl in spec["slides"]]
    durs[-1] += 2.0  # the closing lesson and call to action stay longer
    fade = 0.6       # a soft, unhurried cross-fade
    total = sum(durs)
    tmp = tempfile.mkdtemp()
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "21",
                            "-pix_fmt", "yuv420p", os.path.join(tmp, "v.mp4")], stdin=subprocess.PIPE)

    def compose(i, t_in):
        return frames[i]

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
    if not with_music:  # default: no music; the user adds a song from Instagram's library in the app
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(tmp, "v.mp4"), "-c:v", "copy", "-an",
                        "-movflags", "+faststart", out], check=True)
        print(out, f"{total:.1f}s", "no music (add it in the Instagram app)")
        return
    music = pick_music(folder)
    if music is None:
        music = os.path.join(tmp, "a.wav"); krishna_music(total + 1, music)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", os.path.join(tmp, "v.mp4"), "-i", music,
                    "-filter_complex", f"[1:a]afade=t=in:d=1,afade=t=out:st={total - 2:.2f}:d=2,volume=0.9[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-ar", "44100",
                    "-shortest", "-movflags", "+faststart", out], check=True)
    print(out, f"{total:.1f}s", "music:", os.path.basename(music) if MUSIC_DIR in music else "bansuri + tanpura (synthesised)")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("folder"); ap.add_argument("--sec", type=float, default=0.0, help="extra seconds on every frame")
    ap.add_argument("--music", action="store_true", help="add music (default: silent, the user adds a song in the app)")
    a = ap.parse_args(); main(a.folder, a.sec, a.music)
