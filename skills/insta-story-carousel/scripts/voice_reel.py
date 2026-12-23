#!/usr/bin/env python3
"""Voiceover Reel: a calm narrator voice (ElevenLabs, "Viraj") reads <folder>/voiceover.json. There is NO fixed text
on screen: each subtitle word POPS IN at the moment it is spoken (gold while it is being said, then white); when a
phrase ends it clears and the next phrase builds up. The picture is shown whole and slowly grows; flute + tanpura
play softly underneath. Writes <folder>/ig/reel.mp4 (music included, so it can be posted automatically).

  python voice_reel.py 03_output/09-some-slug [--regen]

- voiceover.json: {"picture": <path, optional; else spec.json's reel_art>, "trim": [l,t,r,b] optional,
                   "cta": <end text, optional>,
                   "segments": [{"hi": <Devanagari, read by the voice, never shown>,
                                 "roman": <Roman Hinglish subtitle, SAME number of words>,
                                 "picture": <optional: switch picture from here>}, ...]}
- Story rule (the user's): a DIVINE story (Krishna, Arjun, Kurukshetra, the Gita) carries the lesson, not an everyday
  example; Krishna speaks only real Gita teachings; the last line may speak to the viewer.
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
from common import resolve  # noqa: E402
from reel_frames import CX, LOGO_AT, SAFE_BOTTOM, TEXT_W, TOP  # noqa: E402
from make_reel import krishna_music  # noqa: E402

W, H, FPS = 1080, 1920, 30
VOICE_ID = "uuyFQegRan8rpIQCGu9K"  # "Viraj - Calm Devotional Narrator", chosen by the user
MODEL = "eleven_v3"   # most natural phrasing: flows through a thought, pauses where it ends (v2 paused mid-thought)
SETTINGS = {"stability": 0.5, "similarity_boost": 0.8}   # v3 "natural"
# How to write "hi" so it is DELIVERED right (the user's rule: pause only where the meaning pauses):
#   - no comma inside a continuous thought ("इसे रोकना हवा को रोकने जैसा है", not "इसे रोकना, हवा को...")
#   - "," = a short breath, "।" / "?" / "!" = end of a thought, "..." = a deliberate, dramatic pause
#   - key words go at the END of a short sentence, where the voice naturally leans on them
#   - optional v3 tags (never shown in subtitles, don't count as words): [softly] [warmly] [calm] [pause]
TEMPO = 0.9           # v3 speaks briskly; slow the finished take by 10% (pitch unchanged) for a calm, sober pace
MID_PAUSE = 0.3       # a silence this long after a word WITHOUT punctuation is a delivery mistake -> voice it again
TRIES = 3
PAUSE = 0.35       # silence between slides
TAIL = 2.6         # after the last word: music + call to action
SUB_SIZE = 92      # big, bold subtitle words (Anton, upper case)
SUB_LH = 104
SUB_LINES = 2
SUB_TOP = SAFE_BOTTOM - SUB_LINES * SUB_LH - 10   # subtitles live at the bottom of the safe area
POP = 0.16         # seconds a word takes to pop in


# ---------------------------------------------------------------- voice
def tts(text, prev_text, next_text, out_mp3, out_json):
    """Voice one segment; listen back for pauses in the middle of a thought and re-voice (keep the best take)."""
    best = None
    for take in range(TRIES):
        _tts_once(text, out_mp3 + ".take", out_json + ".take")
        bad = mid_pauses(json.load(open(out_json + ".take")), out_mp3 + ".take")
        if best is None or len(bad) < best:
            best = len(bad)
            os.replace(out_mp3 + ".take", out_mp3); os.replace(out_json + ".take", out_json)
        print(f"  take {take + 1}: " + ("flows right" if not bad else "pauses mid-thought after: " + ", ".join(bad)))
        if not bad:
            break
    for f in (out_mp3 + ".take", out_json + ".take"):
        if os.path.exists(f):
            os.remove(f)
    if TEMPO != 1:  # slow it down, and stretch the word timings by the same amount
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", out_mp3, "-filter:a", f"atempo={TEMPO}", "-b:a", "128k",
                        out_mp3 + ".slow.mp3"], check=True)
        os.replace(out_mp3 + ".slow.mp3", out_mp3)
        a = json.load(open(out_json))
        for k in ("character_start_times_seconds", "character_end_times_seconds"):
            a[k] = [x / TEMPO for x in a[k]]
        a["_tempo"] = TEMPO
        json.dump(a, open(out_json, "w"), ensure_ascii=False)


def mid_pauses(alignment, mp3):
    """Words after which the voice really goes silent (measured in the audio) although the text does not pause."""
    r = subprocess.run(["ffmpeg", "-i", mp3, "-af", "silencedetect=n=-28dB:d=0.15", "-f", "null", "-"],
                       capture_output=True, text=True)
    sil = [(float(a) - float(b), float(a)) for a, b in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", r.stderr)]
    ws = word_times(alignment, with_text=True)
    bad = []
    for k in range(len(ws) - 1):
        w, s, e = ws[k]
        nxt = ws[k + 1][1]
        if re.search(r"[,.?!:;।…]$", w):
            continue
        if any(s0 >= s and e0 <= nxt + 0.25 and e0 - s0 >= MID_PAUSE and s0 >= e - 0.25 for s0, e0 in sil):
            bad.append(w)
    return bad


def _tts_once(text, out_mp3, out_json):
    body = {"text": text, "model_id": MODEL, "language_code": "hi", "voice_settings": SETTINGS}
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


def word_times(alignment, with_text=False):
    """Character timings -> [(start, end)] for each space-separated word ([v3 tags] are skipped)."""
    out, cur, tag = [], None, False
    for ch, s, e in zip(alignment["characters"], alignment["character_start_times_seconds"],
                        alignment["character_end_times_seconds"]):
        if ch == "[":
            tag = True
        if tag:
            tag = ch != "]"
            continue
        if ch.isspace():
            if cur:
                out.append(cur); cur = None
        elif cur is None:
            cur = [ch, s, e]
        else:
            cur[0] += ch; cur[2] = e
    if cur:
        out.append(cur)
    return out if with_text else [(s, e) for _, s, e in out]


def duration(mp3):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", mp3],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


# ---------------------------------------------------------------- picture
def background(path, trim):
    src = grade(Image.open(path).convert("RGB"), "warm", 0.12)
    l, t, r, b = trim or (0, 0, 0, 0)
    src = src.crop((l, t, src.width - r, src.height - b))
    s = max(W / src.width, H / src.height)
    bg = src.resize((int(src.width * s) + 1, int(src.height * s) + 1), Image.LANCZOS)
    x, y = (bg.width - W) // 2, (bg.height - H) // 2
    bg = ImageEnhance.Brightness(bg.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(45))).enhance(0.30)
    bg = add_logo(Image.blend(bg, Image.new("RGB", (W, H), DARK), 0.35), LOGO_AT)
    # the picture: whole, as big as fits between the logo and the subtitles
    box_h = SUB_TOP - 40 - TOP
    sc = min((W - 160) / src.width, box_h / src.height)
    pic = src.resize((round(src.width * sc), round(src.height * sc)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 50, 2))
    cx = CX if pic.width <= TEXT_W else W // 2
    return bg, pic, (cx, TOP + (box_h - pic.height) // 2 + pic.height // 2)


def phrases(words, wts):
    """Split the subtitle words into phrases (at most 2 lines) that follow the VOICE and the MEANING:
    first at sentence ends and real pauses; a sentence too long for 2 lines is split at a comma or the narrator's
    longest breath, near the middle - never just because a line filled up."""
    f = font("big", SUB_SIZE)
    fits = lambda idx: len(layout([words[j] for j in idx], f)) <= SUB_LINES
    gap = lambda i: wts[i + 1][0] - wts[i][1] if i + 1 < len(wts) else 9
    units, cur = [], []
    for i, w in enumerate(words):
        cur.append(i)
        if re.search(r"[.?!:।]$|\.\.\.$", w) or gap(i) >= 0.45:
            units.append(cur); cur = []
    if cur:
        units.append(cur)

    def split(u):
        if fits(u) or len(u) < 2:
            return [u]
        best = None
        for j in range(1, len(u)):
            left = words[u[j - 1]]
            score = abs(len(u) / 2 - j) - (6 if left.endswith(",") else 0) - 10 * min(gap(u[j - 1]), 0.6)
            if best is None or score < best[0]:
                best = (score, j)
        j = best[1]
        return split(u[:j]) + split(u[j:])

    return [p for u in units for p in split(u)]


def layout(ws, f):
    """Lines of words that fit the safe width."""
    lines, line = [], []
    for w in ws:
        t = " ".join(line + [w]).upper()
        if line and f.getlength(t) > TEXT_W:
            lines.append(line); line = [w]
        else:
            line.append(w)
    return lines + ([line] if line else [])


def word_tile(word, col, f):
    """One word as a small RGBA image with a soft shadow and outline (so it can be scaled for the pop)."""
    w = int(f.getlength(word)) + 40
    tile = Image.new("RGBA", (w, SUB_LH + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", tile.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((20, 24), word, font=f, fill=(0, 0, 0, 220))
    tile.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(tile).text((20, 18), word, font=f, fill=col, stroke_width=3, stroke_fill=(0, 0, 0))
    return tile


def draw_phrase(im, words, group, wts, tt, f):
    """Words of the phrase appear one by one, each at the moment it is spoken, in its final place."""
    lines = layout([words[k] for k in group], f)
    sp = f.getlength(" ")
    y0 = SUB_TOP + (SUB_LINES - len(lines)) * SUB_LH // 2
    k = group[0]
    for n, ln in enumerate(lines):
        ups = [w.upper() for w in ln]
        x = CX - (sum(f.getlength(u) for u in ups) + sp * (len(ups) - 1)) / 2
        for u in ups:
            start, end = wts[k]
            if tt >= start:
                speaking = tt <= end + 0.05
                tile = word_tile(u, ACCENT if speaking else WHITE, f)
                a = min(1.0, (tt - start) / POP)
                z = 1.28 - 0.28 * (1 - (1 - a) ** 3)  # pops from 128% down to 100%
                if z != 1:
                    tile = tile.resize((int(tile.width * z), int(tile.height * z)), Image.BILINEAR)
                if a < 1:
                    tile.putalpha(tile.getchannel("A").point(lambda v: int(v * min(1, a * 2.5))))
                cx, cy = x + f.getlength(u) / 2, y0 + n * SUB_LH + SUB_LH / 2
                im.alpha_composite(tile, (int(cx - tile.width / 2), int(cy - tile.height / 2 + 6)))
            x += f.getlength(u) + sp
            k += 1


# ---------------------------------------------------------------- main
def main(folder, regen=False):
    folder = os.path.abspath(folder)
    spec_p = os.path.join(folder, "spec.json")
    spec = json.load(open(spec_p, encoding="utf-8")) if os.path.exists(spec_p) else {}
    vo = json.load(open(os.path.join(folder, "voiceover.json"), encoding="utf-8"))
    segs = vo["segments"]
    vdir = os.path.join(folder, "ig", "voice"); os.makedirs(vdir, exist_ok=True)

    timeline, parts, t = [], [], 0.5  # (start, end, words, word_times, picture)
    pic_path = vo.get("picture") or spec.get("reel_art")
    for i, sg in enumerate(segs):
        mp3, js = os.path.join(vdir, f"seg{i + 1:02d}.mp3"), os.path.join(vdir, f"seg{i + 1:02d}.json")
        if regen or not os.path.exists(js) or json.load(open(js)).get("_text") != sg["hi"]:
            tts(sg["hi"], segs[i - 1]["hi"] if i else None, segs[i + 1]["hi"] if i + 1 < len(segs) else None, mp3, js)
            a = json.load(open(js)); a["_text"] = sg["hi"]; json.dump(a, open(js, "w"), ensure_ascii=False)
        wt = word_times(json.load(open(js)))
        words = sg["roman"].split()
        dur = duration(mp3)
        if len(wt) != len(words):  # never show a word at the wrong time: spread evenly instead, and say so
            print(f"segment {i + 1}: {len(words)} subtitle words vs {len(wt)} spoken; spreading evenly")
            step = dur / len(words); wt = [[k * step, (k + 1) * step] for k in range(len(words))]
        pic_path = sg.get("picture") or pic_path
        timeline.append((t, t + dur, words, [(t + s, t + e) for s, e in wt], pic_path))
        parts.append((mp3, t))
        t += dur + PAUSE
    total = t - PAUSE + TAIL

    tmp = tempfile.mkdtemp()
    music = os.path.join(tmp, "m.wav"); krishna_music(total + 0.5, music)
    inputs, filt = ["-i", music], []
    for k, (mp3, start) in enumerate(parts, 1):
        inputs += ["-i", mp3]
        filt.append(f"[{k}:a]adelay={int(start * 1000)}|{int(start * 1000)},aformat=channel_layouts=stereo[v{k}]")
    filt.append("".join(f"[v{k}]" for k in range(1, len(parts) + 1)) + f"amix=inputs={len(parts)}:normalize=0,volume=1.6[voice]")
    filt.append(f"[0:a]volume=0.13,afade=t=out:st={total - 2:.2f}:d=2[bed]")
    filt.append("[voice][bed]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]")
    audio = os.path.join(tmp, "a.m4a")
    subprocess.run(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", ";".join(filt), "-map", "[a]",
                    "-t", f"{total:.2f}", "-c:a", "aac", "-b:a", "160k", audio], check=True)

    trim = vo.get("trim") or spec.get("reel_trim")
    looks = {p: background(resolve(p, folder), trim) for p in {tl[4] for tl in timeline}}
    groups = [phrases(tl[2], tl[3]) for tl in timeline]
    f = font("big", SUB_SIZE)
    cta = vo.get("cta") or "Follow karo • Share karo"
    out = os.path.join(folder, "ig", "reel.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-i", audio, "-c:v", "libx264", "-preset", "medium", "-crf", "21",
                            "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", "-movflags", "+faststart", out],
                           stdin=subprocess.PIPE)
    for n in range(int(total * FPS)):
        tt = n / FPS
        i = max(0, sum(1 for tl in timeline if tl[0] <= tt) - 1)
        s0, s1, words, wts, pp = timeline[i]
        bg, pic, (cx, cy) = looks[pp]
        z = 1 + 0.07 * tt / total  # the whole picture slowly grows through the Reel
        p = pic.resize((int(pic.width * z), int(pic.height * z)), Image.BILINEAR)
        im = bg.copy(); im.paste(p, (int(cx - p.width / 2), int(cy - p.height / 2)))
        im = im.convert("RGBA")
        if i == len(timeline) - 1 and tt > s1 + 0.4:  # the voice has finished: call to action
            a = min(1, (tt - s1 - 0.4) / 0.4)
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(lay).text((CX, SUB_TOP + 40), cta.upper(), font=font("big", 70), fill=ACCENT + (int(255 * a),),
                                     anchor="ma", stroke_width=3, stroke_fill=(0, 0, 0, int(255 * a)))
            im.alpha_composite(lay)
        else:
            # the phrase holding the latest spoken word; it clears 0.6 s after its last word if nothing follows
            spoken = [k for k, (a, b) in enumerate(wts) if a <= tt]
            if spoken:
                g = next(g for g in groups[i] if spoken[-1] in g)
                nxt_start = wts[g[-1] + 1][0] if g[-1] + 1 < len(wts) else s1 + 10
                if not (spoken[-1] == g[-1] and tt > wts[g[-1]][1] + 0.6 and tt < nxt_start):
                    draw_phrase(im, words, g, wts, tt, f)
        enc.stdin.write(im.convert("RGB").tobytes())
    enc.stdin.close(); enc.wait()
    print(out, f"{total:.1f}s", "voice: Viraj, word-by-word pop subtitles, flute bed")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("folder"); ap.add_argument("--regen", action="store_true")
    a = ap.parse_args(); main(a.folder, a.regen)
