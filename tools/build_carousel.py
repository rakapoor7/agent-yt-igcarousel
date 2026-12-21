"""Render a whole carousel from a spec.json (see 03_output/*/spec.json).

Slide types
  cover : your photo (tools/make_cover.py)
  split : Format B, two video frames stacked (top/bottom), each with a short serif caption
  full  : one video frame filling the slide, caption in the lower third (optional amber CTA)

Frames are pulled at full resolution and their burned-in subtitles removed (tools/clean_frame.py),
cached in <video folder>/frames/t<seconds>.png.

Usage: .venv/bin/python -I tools/build_carousel.py 03_output/<slug>/spec.json
"""
import json
import os
import subprocess
import sys

import cv2
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from clean_frame import clean, grab  # noqa: E402
from make_cover import grade, grain  # noqa: E402

W, H = 1080, 1350
GAP = 6
SERIF = "/System/Library/Fonts/Supplemental/Times New Roman.ttf"
SANS = "/System/Library/Fonts/Avenir Next Condensed.ttc"
WHITE = (250, 246, 238)
ACCENT = (232, 181, 92)


def frame(video, t):
    cache = os.path.join(os.path.dirname(video), "frames", f"t{t:g}.png")
    if not os.path.exists(cache):
        os.makedirs(os.path.dirname(cache), exist_ok=True)
        grab(video, t, cache)
        cv2.imwrite(cache, clean(cv2.imread(cache))[0])
    im = Image.open(cache).convert("RGB")
    # light, consistent film look across every slide
    return grade(im, "warm", 0.6)


def caption(canvas, text, cx, y, size=46, anchor="ma"):
    """White serif text with a soft shadow (the ref-2 look). y = top of the block."""
    f = ImageFont.truetype(SERIF, size)
    lines = text.split("|")
    lh = int(size * 1.25)
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    for i, l in enumerate(lines):
        sd.text((cx, y + i * lh + 2), l, font=f, fill=(0, 0, 0, 230), anchor=anchor)
    shadow = shadow.filter(ImageFilter.GaussianBlur(5))
    canvas.alpha_composite(shadow)
    d = ImageDraw.Draw(canvas)
    for i, l in enumerate(lines):
        d.text((cx, y + i * lh), l, font=f, fill=WHITE, anchor=anchor)
    return y + len(lines) * lh


def shade(img, y0, y1, alpha):
    """Darken a horizontal band with a soft gradient, for text legibility."""
    w, h = img.size
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rectangle((0, y0, w, y1), fill=alpha)
    m = m.filter(ImageFilter.GaussianBlur(60))
    return Image.composite(Image.new("RGB", (w, h), (0, 0, 0)), img, m)


def half(video, part, hh):
    im = ImageOps.fit(frame(video, part["t"]), (W, hh), Image.LANCZOS,
                      centering=(part.get("cx", 0.5), part.get("cy", 0.5)))
    n = len(part["text"].split("|"))
    ty = int(hh * 0.80) - (n - 1) * 29
    im = shade(im, ty - 20, ty + n * 58 + 10, 120).convert("RGBA")
    caption(im, part["text"], W // 2, ty)
    return im.convert("RGB")


def split(video, s):
    hh = (H - GAP) // 2
    c = Image.new("RGB", (W, H), (12, 10, 8))
    c.paste(half(video, s["top"], hh), (0, 0))
    c.paste(half(video, s["bottom"], hh), (0, hh + GAP))
    return c


def full(video, s):
    im = ImageOps.fit(frame(video, s["t"]), (W, H), Image.LANCZOS,
                      centering=(s.get("cx", 0.5), s.get("cy", 0.5)))
    lines = s["text"].split("|")
    ty = int(H * s.get("ty", 0.62)) - (len(lines) - 1) * 30
    im = shade(im, ty - 60, H if "ty" not in s else ty + len(lines) * 62 + 60, 150).convert("RGBA")
    y = caption(im, s["text"], W // 2, ty, size=50)
    if s.get("cta"):
        d = ImageDraw.Draw(im)
        f = ImageFont.truetype(SANS, 44, index=2)
        label = s["cta"].upper()
        tw = f.getlength(label)
        x0 = (W - tw - 64) / 2
        yy = y + 70
        d.text((x0, yy), label, font=f, fill=ACCENT)
        ax = x0 + tw + 64
        d.line((ax - 48, yy + 26, ax, yy + 26), fill=ACCENT, width=4)
        d.line((ax - 16, yy + 12, ax, yy + 26, ax - 16, yy + 40), fill=ACCENT, width=4, joint="curve")
    return im.convert("RGB")


FUTURA = "/System/Library/Fonts/Supplemental/Futura.ttc"  # index 4 = Condensed ExtraBold
SERIF_IT = "/System/Library/Fonts/Supplemental/Times New Roman Italic.ttf"


def backdrop(path, pan, light, blur=5, zoom=1.0):
    """One shared scene for every slide: pans across a wide frame (pan) and/or pushes in (zoom),
    and brightens as the story moves on."""
    src = grade(Image.open(path).convert("RGB"), "warm", 1.0)
    src = src.resize((int(src.width * H * zoom / src.height), int(H * zoom)), Image.LANCZOS)
    x = int(pan * (src.width - W))
    y = (src.height - H) // 2
    im = src.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(blur))
    return ImageEnhance.Brightness(im).enhance(light)


AVENIR = "/System/Library/Fonts/Avenir Next.ttc"  # 2 = Demi Bold, 5 = Medium
KICKER_COLOR = (238, 226, 204)


def block_font(b):
    """Small lines: clean geometric sans (Avenir Next) for readability on phones.
    kicker = Demi Bold (lead-in above the headline), body = Medium (lines below it)."""
    st = b.get("style", "body")
    if st == "big":
        return None
    if st == "kicker":
        return ImageFont.truetype(AVENIR, b.get("size", 48), index=2)
    return ImageFont.truetype(AVENIR, b.get("size", 50), index=5)


def art_backdrop(path, fx, fy, zoom, light, y=None, warm=0.35, fade=(0.27, 0.53)):
    """Full-bleed artwork (e.g. a public-domain painting): cover-fit, push in by `zoom` around the
    focus point (fx, fy), then fade the lower part into a deep dark tone so text sits cleanly."""
    src = Image.open(path).convert("RGB")
    scale = max(W / src.width, H / src.height) * zoom
    src = src.resize((int(src.width * scale), int(src.height * scale)), Image.LANCZOS)
    x = min(max(int(fx * src.width - W / 2), 0), src.width - W)
    if y is None:
        y = min(max(int(fy * src.height - H / 2), 0), src.height - H)
    else:  # y = 0 top of the picture ... 1 bottom of the picture
        y = int(y * (src.height - H))
    im = src.crop((x, y, x + W, y + H)).filter(ImageFilter.UnsharpMask(2, 60, 2))
    im = grade(im, "warm", warm) if warm else im
    im = ImageEnhance.Brightness(im).enhance(light)
    grad = Image.linear_gradient("L").resize((W, H))  # 0 at top -> 255 at bottom
    # art stays clear in the top ~28%, fully dark from ~53% down: text lives on the dark half
    f0, f1 = fade[0] * 255, fade[1] * 255
    grad = grad.point(lambda v: 0 if v < f0 else min(250, int((v - f0) / (f1 - f0) * 250)))
    return Image.composite(Image.new("RGB", (W, H), (16, 9, 6)), im, grad)


def text_slide(s, root):
    from make_cover import vignette
    if s.get("scene"):
        from scene import render_scene
        im = vignette(render_scene(s["scene"], root), 0.3)
        s["art"] = s.get("art") or True  # same text layout as art slides
    elif s.get("art"):
        a = s["art"]
        im = vignette(art_backdrop(os.path.join(root, a["path"]), a.get("fx", 0.5), a.get("fy", 0.4),
                                   a.get("zoom", 1.0), s.get("light", 1.0), a.get("y"), a.get("warm", 0.35),
                                   tuple(a.get("fade", (0.27, 0.53)))), 0.35)
    else:
        im = vignette(backdrop(os.path.join(root, s["bg"]), s.get("pan", 0.5), s.get("light", 0.5),
                               zoom=s.get("zoom", 1.0)), 0.5)
    # measure the stack
    items = []
    for b in s["blocks"]:
        lines = b["text"].split("|")
        if b.get("style") == "big":
            size = b.get("size", 140 if s.get("art") else 190)
            while size > 80:
                f = ImageFont.truetype(FUTURA, size, index=4)
                if all(f.getlength(l.upper().lstrip("*")) <= W - 150 for l in lines):
                    break
                size -= 6
            lines = [l.upper() for l in lines]
            lh = int(size * 0.98)
        else:
            f = block_font(b)
            # shrink until every line fits inside the side margins
            while any(f.getlength(l.lstrip("*")) > W - 130 for l in lines) and f.size > 34:
                f = ImageFont.truetype(f.path, f.size - 2, index=f.index)
            lh = int(f.size * 1.36)
        items.append((b, f, lines, lh))
    gap = 30 if s.get("art") else 44
    total = sum(len(l) * lh for _, _, l, lh in items) + gap * (len(items) - 1)
    if s.get("art"):
        y = int(H * s.get("ty", 0.50))  # top-anchored on the dark lower half
    else:
        y = int(H * s.get("cy", 0.46) - total / 2)
    im = shade(im, y - 80, y + total + 80, 0 if s.get("art") else 135).convert("RGBA")
    for b, f, lines, lh in items:
        color = ACCENT if b.get("accent") else (KICKER_COLOR if b.get("style") == "kicker" else WHITE)
        shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow)
        for i, l in enumerate(lines):
            sd.text((W / 2, y + i * lh + 3), l.lstrip("*"), font=f, fill=(0, 0, 0, 235), anchor="ma")
        im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(7)))
        d = ImageDraw.Draw(im)
        for i, l in enumerate(lines):
            c = ACCENT if l.startswith("*") else color
            d.text((W / 2, y + i * lh), l.lstrip("*"), font=f, fill=c, anchor="ma")
        y += len(lines) * lh + gap
    if s.get("cta"):
        # closing slide: centred amber call to action instead of the arrow
        d = ImageDraw.Draw(im)
        f = ImageFont.truetype(SANS, 44, index=2)
        d.text((W / 2, H - (100 if s.get("art") else 150)), s["cta"].upper(), font=f, fill=ACCENT, anchor="ma")
    elif s.get("arrow", True):
        d = ImageDraw.Draw(im)
        ax, ay = W - 80, H - (70 if s.get("art") else 130)
        if s.get("swipe"):
            d.text((ax - 76, ay), s["swipe"], font=ImageFont.truetype(SANS, 42, index=2), fill=ACCENT, anchor="rm")
        d.line((ax - 56, ay, ax, ay), fill=ACCENT, width=5)
        d.line((ax - 20, ay - 18, ax, ay, ax - 20, ay + 18), fill=ACCENT, width=5, joint="curve")
    return im.convert("RGB")


def main(spec_path):
    spec = json.load(open(spec_path))
    out_dir = os.path.dirname(os.path.abspath(spec_path))
    video = os.path.join(ROOT, spec["video"])
    for i, s in enumerate(spec["slides"], 1):
        out = os.path.join(out_dir, f"{i:02d}.png")
        if s["type"] in ("cover", "photo"):
            cmd = [sys.executable, "-I", os.path.join(ROOT, "tools", "make_cover.py"),
                   "--photo", os.path.join(ROOT, s["photo"]), "--hook", s["hook"],
                   "--kicker", s.get("kicker", ""), "--grade", s.get("grade", "vintage"), "--out", out]
            if spec.get("handle"):
                cmd += ["--handle", spec["handle"]]
            for k in ("bg", "swipe"):
                if s.get(k):
                    cmd += [f"--{k}", os.path.join(ROOT, s[k]) if k == "bg" else s[k]]
            if s.get("bg_pan") is not None:
                cmd += ["--bg-pan", str(s["bg_pan"]), "--bg-light", str(s.get("bg_light", 0.6))]
            subprocess.run(cmd, check=True, capture_output=True)
            continue
        if s["type"] == "text":
            img = text_slide(s, ROOT)
        else:
            img = split(video, s) if s["type"] == "split" else full(video, s)
        grain(img).save(out)
        print(out)


if __name__ == "__main__":
    main(sys.argv[1])
