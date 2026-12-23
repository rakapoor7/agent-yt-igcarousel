#!/usr/bin/env python3
"""Voiceover Reel: a calm narrator voice (ElevenLabs) reads <folder>/voiceover.json, word-by-word subtitles
light up in gold as each word is spoken, the story's whole picture breathes in slowly, flute + tanpura play softly
underneath. Writes <folder>/ig/reel.mp4 (music included, so it can be posted automatically).

  python voice_reel.py 03_output/09-some-slug [--regen]

- voiceover.json: {"segments": [{"hi": <Devanagari, read by the voice, never shown>,
                                  "roman": <Roman Hinglish subtitle, SAME number of words>}, ...]}, one per slide.
- The voice audio + word timings are cached in <folder>/ig/voice/ (seg01.mp3, seg01.json ...), so rebuilding the
  video never spends ElevenLabs credits again. --regen makes them afresh.
- The API key is a network secret injected by the proxy for api.elevenlabs.io (header xi-api-key): never in code.
- Layout keeps to Instagram's safe area (see reel_frames.py): logo, picture, headline, subtitles.
"""
import argparse, base64, json, os, re, subprocess, sys, tempfile, time

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from common import font, grade  # noqa: E402
from build_carousel import ACCENT, DARK, WHITE, add_logo  # noqa: E402
from reel_frames import CX, LOGO_AT, SAFE_BOTTOM, TEXT_W, TOP, measure, picture_for  # noqa: E402
from make_reel import krishna_music  # noqa: E402

W, H, FPS = 1080, 1920, 30
VOICE_ID = "uuyFQegRan8rpIQCGu9K"  # "Viraj - Calm Devotional Narrator", chosen by the user
MODEL = "eleven_multilingual_v2"
SETTINGS = {"stability": 0.6, "similarity_boost": 0.8, "style": 0.15, "use_speaker_boost": True, "speed": 1.05}
PAUSE = 0.35       # silence between slides
TAIL = 2.6         # after the last word: music + call to action
PIC_W = W - 120    # the picture sits above the right-side buttons, so it may use the full width (minus phone trim)
SUB_SIZE = 64
SUB_LINES = 2


# ---------------------------------------------------------------- voice
def tts(text, prev_text, next_text, out_mp3, out_json):
    calm = lambda x: x.replace("...", ",") if x else x  # "..." makes very long pauses; a comma breathes enough
    text, prev_text, next_text = calm(text), calm(prev_text), calm(next_text)
    body = {"text": text, "model_id": MODEL, "language_code": "hi", "voice_settings": SETTINGS}
    if prev_text:
        body["previous_text"] = prev_text
    if next_text:
        body["next_text"] = next_text
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}/with-timestamps?output_format=mp3_44100_128"
    for attempt, wait in enumerate([10, 30, 60, 0]):
        r = subprocess.run(["curl", "-sS", "-m", "120", "-X", "POST", url, "-H", "xi-api-key: proxy-injected",
                            "-H", "Content-Type: application/json", "-d", json.dumps(body)], capture_output=True, text=True)
        try:
            d = json.loads(r.stdout)
        except Exception:
            d = {"detail": r.stdout[:300] or r.stderr[:300]}
        if "audio_base64" in d:
            open(out_mp3, "wb").write(base64.b64decode(d["audio_base64"]))
            json.dump(d["alignment"], open(out_json, "w"), ensure_ascii=False)
            return
        print(f"ElevenLabs said (try {attempt + 1}): {d.get('detail')}")
        if not wait:
            sys.exit("NO VOICE: ElevenLabs did not answer. Reel not built.")
        time.sleep(wait)


def word_times(alignment):
    """Character timings -> [(start, end)] for each space-separated word."""
    out, cur = [], None
    for ch, s, e in zip(alignment["characters"], alignment["character_start_times_seconds"],
                        alignment["character_end_times_seconds"]):
        if ch.isspace():
            if cur:
                out.append(cur); cur = None
        elif cur is None:
            cur = [s, e]
        else:
            cur[1] = e
    if cur:
        out.append(cur)
    return out


def duration(mp3):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


# ---------------------------------------------------------------- picture
def base_layer(slide, spec, spec_dir):
    """Blurred full-screen background + the picture (whole) + the slide's headline, laid out in the safe area.
    Returns (background, picture, picture_box, headline_layer, subtitle_top)."""
    src = grade(Image.open(picture_for(slide, spec, spec_dir)).convert("RGB"), "warm", 0.15)
    l, t, r, b = slide.get("reel_trim") or spec.get("reel_trim") or (0, 0, 0, 0)
    src = src.crop((l, t, src.width - r, src.height - b))
    s = max(W / src.width, H / src.height)
    bg = src.resize((int(src.width * s) + 1, int(src.height * s) + 1), Image.LANCZOS)
    x, y = (bg.width - W) // 2, (bg.height - H) // 2
    bg = ImageEnhance.Brightness(bg.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(45))).enhance(0.32)
    bg = add_logo(Image.blend(bg, Image.new("RGB", (W, H), DARK), 0.35), LOGO_AT)

    heads = [blk for blk in slide["blocks"] if blk.get("style") == "big"]
    items = measure(heads)
    head_h = sum(len(li) * lh for _, _, li, lh in items)
    sub_h = int(SUB_SIZE * 1.4) * SUB_LINES
    pic_max_h = SAFE_BOTTOM - TOP - 40 - head_h - 50 - sub_h
    sc = min(PIC_W / src.width, pic_max_h / src.height)
    pic = src.resize((round(src.width * sc), round(src.height * sc)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 50, 2))
    total = pic.height + 40 + head_h + 50 + sub_h
    y0 = TOP + max(0, (SAFE_BOTTOM - TOP - total) // 2)
    px = CX - pic.width // 2 if pic.width <= TEXT_W else (W - pic.width) // 2
    box = (px, y0, pic.width, pic.height)

    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    y = y0 + pic.height + 40
    for _, f, lines, lh in items:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
        for i, ln in enumerate(lines):
            sd.text((CX, y + i * lh + 3), ln.lstrip("*"), font=f, fill=(0, 0, 0, 235), anchor="ma")
        layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
        d = ImageDraw.Draw(layer)
        for i, ln in enumerate(lines):
            d.text((CX, y + i * lh), ln.lstrip("*"), font=f, fill=ACCENT if ln.startswith("*") else WHITE, anchor="ma")
        y += len(lines) * lh
    return bg, pic, box, layer, y + 50


def chunks(words):
    """Group subtitle words into short phrases (<= 2 lines), breaking after punctuation."""
    f = font("body", SUB_SIZE)
    out, cur = [], []
    for i, w in enumerate(words):
        trial = cur + [i]
        lines = wrap([words[j] for j in trial], f)
        if cur and len(lines) > SUB_LINES:
            out.append(cur); trial = [i]
        cur = trial
        if re.search(r"[.?!:]$|\.\.\.$", w) and len(cur) >= 3:
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def wrap(ws, f):
    lines, line = [], ""
    for w in ws:
        t = (line + " " + w).strip()
        if line and f.getlength(t) > TEXT_W:
            lines.append(line); line = w
        else:
            line = t
    return lines + ([line] if line else [])


def draw_subs(im, words, idx_list, cur, top):
    """Draw one phrase; words already spoken white, the current word gold, the next ones faded."""
    f = font("body", SUB_SIZE)
    lh = int(SUB_SIZE * 1.4)
    d = ImageDraw.Draw(im)
    lines, line = [], []
    for j in idx_list:
        t = " ".join(words[k] for k in line + [j])
        if line and f.getlength(t) > TEXT_W:
            lines.append(line); line = [j]
        else:
            line.append(j)
    lines.append(line)
    for n, ln in enumerate(lines):
        txt = " ".join(words[k] for k in ln)
        x = CX - f.getlength(txt) / 2
        y = top + n * lh
        for k in ln:
            col = ACCENT if k == cur else (WHITE if cur is not None and k < cur else (200, 196, 188))
            d.text((x, y), words[k], font=f, fill=col, stroke_width=4, stroke_fill=(0, 0, 0))
            x += f.getlength(words[k] + " ")


# ---------------------------------------------------------------- main
def main(folder, regen=False):
    folder = os.path.abspath(folder)
    spec = json.load(open(os.path.join(folder, "spec.json"), encoding="utf-8"))
    vo = json.load(open(os.path.join(folder, "voiceover.json"), encoding="utf-8"))
    segs = vo["segments"]
    if len(segs) != len(spec["slides"]):
        sys.exit(f"voiceover.json has {len(segs)} segments but the story has {len(spec['slides'])} slides")
    vdir = os.path.join(folder, "ig", "voice"); os.makedirs(vdir, exist_ok=True)

    timeline, t = [], 0.4  # (slide_index, start, end, words, word_times)
    parts = []
    for i, sg in enumerate(segs):
        mp3, js = os.path.join(vdir, f"seg{i + 1:02d}.mp3"), os.path.join(vdir, f"seg{i + 1:02d}.json")
        if regen or not os.path.exists(mp3) or json.load(open(js)).get("_text") != sg["hi"]:
            tts(sg["hi"], segs[i - 1]["hi"] if i else None, segs[i + 1]["hi"] if i + 1 < len(segs) else None, mp3, js)
            a = json.load(open(js)); a["_text"] = sg["hi"]; json.dump(a, open(js, "w"), ensure_ascii=False)
        wt = word_times(json.load(open(js)))
        words = sg["roman"].split()
        dur = duration(mp3)
        if len(wt) != len(words):  # never wrong timing: spread the words evenly instead
            print(f"slide {i + 1}: {len(words)} subtitle words vs {len(wt)} spoken; spreading evenly")
            step = dur / len(words); wt = [[k * step, (k + 1) * step] for k in range(len(words))]
        timeline.append((i, t, t + dur, words, [(t + s, t + e) for s, e in wt]))
        parts.append((mp3, t))
        t += dur + PAUSE
    total = t - PAUSE + TAIL

    tmp = tempfile.mkdtemp()
    # audio: voice parts placed on the timeline + soft flute/tanpura under them
    music = os.path.join(tmp, "m.wav"); krishna_music(total + 0.5, music)
    inputs, filt = ["-i", music], []
    for k, (mp3, start) in enumerate(parts, 1):
        inputs += ["-i", mp3]
        filt.append(f"[{k}:a]adelay={int(start * 1000)}|{int(start * 1000)},aformat=channel_layouts=stereo[v{k}]")
    vmix = "".join(f"[v{k}]" for k in range(1, len(parts) + 1))
    filt.append(f"{vmix}amix=inputs={len(parts)}:normalize=0,volume=1.6[voice]")
    filt.append(f"[0:a]volume=0.13,afade=t=out:st={total - 2:.2f}:d=2[bed]")
    filt.append("[voice][bed]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]")
    audio = os.path.join(tmp, "a.m4a")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[a]",
                    "-t", f"{total:.2f}", "-c:a", "aac", "-b:a", "160k", audio], check=True)

    # video
    layers = [base_layer(sl, spec, folder) for sl in spec["slides"]]
    cta = spec["slides"][-1].get("cta", "Save karo • Share karo")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-i", audio, "-c:v", "libx264", "-preset", "medium", "-crf", "21",
                            "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", "-movflags", "+faststart",
                            os.path.join(folder, "ig", "reel.mp4")], stdin=subprocess.PIPE)
    starts = [tl[1] for tl in timeline]
    phrase_cache = {}

    def frame(tt):
        i = max(0, sum(1 for s in starts if s <= tt) - 1)
        si, s0, s1, words, wts = timeline[i]
        nxt = starts[i + 1] if i + 1 < len(starts) else total
        bg, pic, (px, py, pw, ph), layer, sub_top = layers[i]
        z = 1 + 0.045 * min(1, max(0, (tt - s0) / max(0.1, nxt - s0)))  # the whole picture slowly grows
        p = pic.resize((int(pw * z), int(ph * z)), Image.BILINEAR)
        im = bg.copy()
        im.paste(p, (px - (p.width - pw) // 2, py - (p.height - ph) // 2))
        im = im.convert("RGBA"); im.alpha_composite(layer); im = im.convert("RGB")
        if i not in phrase_cache:
            phrase_cache[i] = chunks(words)
        cur = None
        for k, (a, b) in enumerate(wts):
            if a <= tt:
                cur = k
        if i == len(timeline) - 1 and tt > s1 + 0.3:  # voice finished: call to action
            ImageDraw.Draw(im).text((CX, sub_top + 20), cta.upper(), font=font("label", 54), fill=ACCENT, anchor="ma")
        else:
            group = next((g for g in phrase_cache[i] if cur is not None and cur in g), phrase_cache[i][0])
            if tt >= s0 - 0.1:
                draw_subs(im, words, group, cur, sub_top)
        return im

    last = None  # last frame of the previous slide, for a soft cross-fade into the next one
    for n in range(int(total * FPS)):
        tt = n / FPS
        fr = frame(tt)
        i = max(0, sum(1 for s in starts if s <= tt) - 1)
        if i > 0 and tt - starts[i] < 0.5 and last is not None:
            fr = Image.blend(last, fr, (tt - starts[i]) / 0.5)
        elif i + 1 >= len(starts) or tt < starts[i + 1] - 1 / FPS:
            last = fr
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait()
    print(os.path.join(folder, "ig", "reel.mp4"), f"{total:.1f}s", "voice: Viraj + flute bed")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("folder"); ap.add_argument("--regen", action="store_true")
    a = ap.parse_args(); main(a.folder, a.regen)
