"""Render a carousel from spec.json into 01.png, 02.png, ... next to the spec, plus _preview.jpg.

Every slide is a "text" slide: one backdrop + a centred stack of text blocks. The backdrop is one of
  bg    : a (cleaned) video frame, panned / zoomed / brightened per slide   (keys: pan, zoom, light)
  art   : one artwork, cover-fitted in the top half, text on a dark lower half (key: art {...})
  scene : the Krishna scene system - one picture + silhouette props + mood tone (key: scene {...})
See references/spec-reference.md for every key, and assets/examples/*/spec.json for real specs.

Usage: python build_carousel.py path/to/spec.json
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import H, W, font, grade, grain, resolve, smaller, vignette  # noqa: E402

WHITE = (250, 246, 238)
KICKER_COLOR = (238, 226, 204)
ACCENT = (232, 181, 92)
DARK = (16, 9, 6)


def shade(img, y0, y1, alpha):
    """Darken a horizontal band with a soft gradient, for text legibility."""
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).rectangle((0, y0, img.width, y1), fill=alpha)
    return Image.composite(Image.new("RGB", img.size, (0, 0, 0)), img, m.filter(ImageFilter.GaussianBlur(60)))


def backdrop(path, pan, light, blur=5, zoom=1.0):
    """One shared scene for every slide: pan across a wide frame and/or push in, brighten as the story moves on."""
    src = grade(Image.open(path).convert("RGB"), "warm", 1.0)
    src = src.resize((int(src.width * H * zoom / src.height), int(H * zoom)), Image.LANCZOS)
    x, y = int(pan * (src.width - W)), (src.height - H) // 2
    im = src.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(blur))
    return ImageEnhance.Brightness(im).enhance(light)


def art_backdrop(path, fx, fy, zoom, light, y=None, warm=0.35, fade=(0.27, 0.53)):
    """Full-bleed artwork: cover-fit, push in by zoom around (fx, fy) or crop at height y (0..1),
    then fade the lower part into a deep dark tone so the text sits cleanly."""
    src = Image.open(path).convert("RGB")
    scale = max(W / src.width, H / src.height) * zoom
    src = src.resize((int(src.width * scale), int(src.height * scale)), Image.LANCZOS)
    x = min(max(int(fx * src.width - W / 2), 0), src.width - W)
    y = min(max(int(fy * src.height - H / 2), 0), src.height - H) if y is None else int(y * (src.height - H))
    im = src.crop((x, y, x + W, y + H)).filter(ImageFilter.UnsharpMask(2, 60, 2))
    im = ImageEnhance.Brightness(grade(im, "warm", warm) if warm else im).enhance(light)
    f0, f1 = fade[0] * 255, fade[1] * 255
    grad = Image.linear_gradient("L").resize((W, H))
    grad = grad.point(lambda v: 0 if v < f0 else min(250, int((v - f0) / (f1 - f0) * 250)))
    return Image.composite(Image.new("RGB", (W, H), DARK), im, grad)


def block_font(b):
    st = b.get("style", "body")
    return font("kicker", b.get("size", 54)) if st == "kicker" else font("body", b.get("size", 58))


def text_slide(s, spec_dir):
    lower = bool(s.get("scene") or s.get("art"))  # art/scene slides: text on the dark lower half
    if s.get("scene"):
        from scene import render_scene
        im = vignette(render_scene(s["scene"], spec_dir), 0.3)
    elif s.get("art"):
        a = s["art"]
        im = vignette(art_backdrop(resolve(a["path"], spec_dir), a.get("fx", 0.5), a.get("fy", 0.4), a.get("zoom", 1.0),
                                   s.get("light", 1.0), a.get("y"), a.get("warm", 0.35),
                                   tuple(a.get("fade", (0.27, 0.53)))), 0.35)
    else:
        im = vignette(backdrop(resolve(s["bg"], spec_dir), s.get("pan", 0.5), s.get("light", 0.5),
                               zoom=s.get("zoom", 1.0)), 0.5)

    items = []  # measure the stack
    for b in s["blocks"]:
        lines = b["text"].split("|")
        if b.get("style") == "big":
            size = b.get("size", 140 if lower else 190)
            while size > 80:
                f = font("big", size)
                if all(f.getlength(l.upper().lstrip("*")) <= W - 150 for l in lines):
                    break
                size -= 6
            lines, lh = [l.upper() for l in lines], int(size * 0.98)
        else:
            f = block_font(b)
            while any(f.getlength(l.lstrip("*")) > W - 130 for l in lines) and f.size > 34:
                f = smaller(f)
            lh = int(f.size * 1.36)
        items.append((b, f, lines, lh))
    gap = 30 if lower else 44
    total = sum(len(l) * lh for _, _, l, lh in items) + gap * (len(items) - 1)
    y = int(H * s.get("ty", 0.50)) if lower else int(H * s.get("cy", 0.46) - total / 2)
    im = shade(im, y - 80, y + total + 80, 0 if lower else 135).convert("RGBA")

    for b, f, lines, lh in items:
        color = ACCENT if b.get("accent") else (KICKER_COLOR if b.get("style") == "kicker" else WHITE)
        shadow = Image.new("RGBA", im.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow)
        for i, l in enumerate(lines):
            sd.text((W / 2, y + i * lh + 3), l.lstrip("*"), font=f, fill=(0, 0, 0, 235), anchor="ma")
        im.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(7)))
        d = ImageDraw.Draw(im)
        for i, l in enumerate(lines):
            d.text((W / 2, y + i * lh), l.lstrip("*"), font=f, fill=ACCENT if l.startswith("*") else color, anchor="ma")
        y += len(lines) * lh + gap

    d = ImageDraw.Draw(im)
    if s.get("cta"):  # closing slide: centred amber call to action instead of the arrow
        d.text((W / 2, H - (100 if lower else 150)), s["cta"].upper(), font=font("label", 44), fill=ACCENT, anchor="ma")
    elif s.get("arrow", True):
        ax, ay = W - 80, H - (70 if lower else 130)
        if s.get("swipe"):
            d.text((ax - 76, ay), s["swipe"], font=font("label", 42), fill=ACCENT, anchor="rm")
        d.line((ax - 56, ay, ax, ay), fill=ACCENT, width=5)
        d.line((ax - 20, ay - 18, ax, ay, ax - 20, ay + 18), fill=ACCENT, width=5, joint="curve")
    return im.convert("RGB")


LOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "logo", "karmpaath-watermark.png")
LOGO_POS = (22, 18)  # top-left, the same on every slide and every Reel (the user's rule)


def add_logo(im, pos=None):
    """Stamp the transparent KARM PAATH watermark at the fixed top-left position (Reels: top-left of the safe area)."""
    global LOGO_POS
    saved = LOGO_POS
    if pos:
        LOGO_POS = pos
    try:
        return _add_logo(im)
    finally:
        LOGO_POS = saved


def _add_logo(im):
    if not os.path.exists(LOGO):
        return im
    logo = Image.open(LOGO).convert("RGBA")
    # soft dark patch behind the logo, so it reads on bright frames (moon, sun) too
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((LOGO_POS[0] + 6, LOGO_POS[1] + 6, LOGO_POS[0] + logo.width - 6,
                                         LOGO_POS[1] + logo.height - 6), radius=30, fill=150)
    im = Image.composite(Image.new("RGB", im.size, (8, 5, 3)), im.convert("RGB"), m.filter(ImageFilter.GaussianBlur(22)))
    out = im.convert("RGBA")
    out.alpha_composite(logo, LOGO_POS)
    return out.convert("RGB")


def main(spec_path):
    spec = json.load(open(spec_path, encoding="utf-8"))
    out_dir = os.path.dirname(os.path.abspath(spec_path))
    outs = []
    for i, s in enumerate(spec["slides"], 1):
        out = os.path.join(out_dir, f"{i:02d}.png")
        im = grain(text_slide(s, out_dir))
        if spec.get("logo", True):
            im = add_logo(im)
        im.save(out)
        outs.append(out)
        print(out)
    from preview import preview
    print(preview(outs, os.path.join(out_dir, "_preview.jpg")))


if __name__ == "__main__":
    main(sys.argv[1])
