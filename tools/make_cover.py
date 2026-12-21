"""Cover slide (slide 01) built from one of the user's own photos.

Layout, back to front:
  1. The same photo, blurred, darkened and given a vintage grade (keeps the real setting, adds mood)
  2. A big hook headline, drawn BEHIND the person ("text behind subject" look)
  3. The person, cut out with tools/cutout (Apple Vision), lightly graded to match
  4. A small serif lead-in above the hook, a swipe cue, film grain and a vignette

Usage:
  .venv/bin/python -I tools/make_cover.py --photo my-pics/IMG_0524.heic \
      --kicker "If you're 35 and still feel behind…" --hook "YOU'RE NOT LATE" \
      --out 03_output/<slug>/01.png [--grade vintage|warm|mono] [--handle @you]
"""
import argparse
import sys as _sys
_sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1080, 1350
CREAM = (246, 236, 214)
ACCENT = (232, 181, 92)  # warm amber, used for the swipe cue
FUTURA = "/System/Library/Fonts/Supplemental/Futura.ttc"  # index 4 = Condensed ExtraBold
SERIF_IT = "/System/Library/Fonts/Supplemental/Times New Roman Italic.ttf"
SANS = "/System/Library/Fonts/Avenir Next Condensed.ttc"  # index 2 = Demi Bold


def load_jpeg(photo, tmp):
    """Convert any input (HEIC included) to an upright JPEG using macOS sips."""
    out = os.path.join(tmp, "src.jpg")
    subprocess.run(["sips", "-s", "format", "jpeg", "-Z", "2400", photo, "--out", out],
                   check=True, capture_output=True)
    return out


def cutout(jpg, tmp):
    exe = os.path.join(ROOT, "tools", "cutout")
    if not os.path.exists(exe):
        subprocess.run(["swiftc", "-O", os.path.join(ROOT, "tools", "cutout.swift"), "-o", exe], check=True)
    out = os.path.join(tmp, "cut.png")
    subprocess.run([exe, jpg, out], check=True, capture_output=True)
    return Image.open(out).convert("RGBA")


def grade(img, mode, strength=1.0):
    """Vintage-style colour grade. strength 1 = backdrop, lower = subject (keeps skin natural)."""
    rgb = img.convert("RGB")
    if mode == "mono":
        g = ImageOps.grayscale(rgb)
        toned = ImageOps.colorize(g, (28, 24, 20), (240, 228, 205))
    else:
        sat = 0.55 if mode == "vintage" else 0.85
        toned = ImageEnhance.Color(rgb).enhance(sat)
        r, g, b = toned.split()
        lift = 18 if mode == "vintage" else 8  # faded blacks
        r = r.point(lambda v: min(255, int(v * 1.06 + lift)))
        g = g.point(lambda v: min(255, int(v * 1.00 + lift * 0.8)))
        b = b.point(lambda v: min(255, int(v * 0.86 + lift * 0.5)))
        toned = Image.merge("RGB", (r, g, b))
        toned = ImageEnhance.Contrast(toned).enhance(0.92 if mode == "vintage" else 1.0)
    out = Image.blend(rgb, toned, strength)
    if img.mode == "RGBA":
        out.putalpha(img.getchannel("A"))
    return out


def grain(img, amount=14):
    noise = Image.effect_noise(img.size, 40).convert("L")
    noise = noise.point(lambda v: 128 + (v - 128) * amount // 40)
    over = Image.merge("RGB", (noise, noise, noise))
    return Image.blend(img, ImageChops_overlay(img, over), 0.5)


def ImageChops_overlay(a, b):
    from PIL import ImageChops
    return ImageChops.overlay(a, b)


def vignette(img, strength=0.55):
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse((-W * 0.25, -H * 0.15, W * 1.25, H * 1.15), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new("RGB", (W, H), (10, 8, 6))
    return Image.composite(img, Image.blend(img, dark, strength), mask)


def fit_lines(text, font_path, index, max_w, start, min_size):
    """Largest font size at which every line fits max_w. Lines split on '|' or newline."""
    lines = [l.strip() for l in text.replace("|", "\n").split("\n") if l.strip()]
    size = start
    while size > min_size:
        f = ImageFont.truetype(font_path, size, index=index)
        if all(f.getlength(l) <= max_w for l in lines):
            return f, lines
        size -= 4
    return ImageFont.truetype(font_path, min_size, index=index), lines


def wrap(text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if font.getlength(t) <= max_w:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--photo", required=True)
    ap.add_argument("--hook", required=True, help="2–4 words, big. Use | to force line breaks.")
    ap.add_argument("--kicker", default="", help="small serif lead-in above the hook")
    ap.add_argument("--swipe", default="SWIPE")
    ap.add_argument("--handle", default="")
    ap.add_argument("--grade", default="vintage", choices=["vintage", "warm", "mono"])
    ap.add_argument("--subject-height", type=float, default=0.74, help="share of slide height")
    ap.add_argument("--bg", default="", help="optional backdrop image instead of the blurred photo")
    ap.add_argument("--bg-pan", type=float, default=0.5)
    ap.add_argument("--bg-light", type=float, default=0.6)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()

    with tempfile.TemporaryDirectory() as tmp:
        jpg = load_jpeg(a.photo, tmp)
        src = Image.open(jpg).convert("RGB")
        person = cutout(jpg, tmp)

    # Feather any side where the cutout was cut off by the photo's own frame (selfies, close crops),
    # so there is no hard straight edge.
    import numpy as np
    al = np.asarray(person.getchannel("A")).astype(float)
    hh_, ww_ = al.shape
    ramp = 90
    touch_left = al[:, 0].max() > 30
    touch_right = al[:, -1].max() > 30
    for side in ("top",):
        edge = al[0, :]
        if edge.max() > 30:
            r = np.linspace(0, 1, ramp)
            if side == "left":
                al[:, :ramp] *= r[None, :]
            elif side == "right":
                al[:, -ramp:] *= r[::-1][None, :]
            else:
                al[:ramp, :] *= r[:, None]
    person.putalpha(Image.fromarray(al.astype("uint8")))

    # 1. backdrop: the same photo, cover-fit, blurred, graded, darkened
    if a.bg:
        from build_carousel import backdrop
        bg = backdrop(a.bg, a.bg_pan, a.bg_light)
    else:
        bg = ImageOps.fit(src, (W, H), Image.LANCZOS, centering=(0.5, 0.4))
        bg = bg.filter(ImageFilter.GaussianBlur(22))
        bg = grade(bg, a.grade, 1.0)
        bg = ImageEnhance.Brightness(bg).enhance(0.48)
    canvas = vignette(bg, 0.6)

    d = ImageDraw.Draw(canvas)
    margin = 80

    # 4a. kicker (serif italic) at the top
    y = 110
    if a.kicker:
        kf = ImageFont.truetype(SERIF_IT, 50)
        for line in wrap(a.kicker, kf, W - 2 * margin):
            d.text((W / 2, y), line, font=kf, fill=CREAM, anchor="ma")
            y += 62
        y += 18

    # 2. hook, big, behind the person
    hf, hlines = fit_lines(a.hook.upper(), FUTURA, 4, W - 2 * margin + 20, 230, 90)
    lh = int(hf.size * 0.98)
    for line in hlines:
        d.text((W / 2, y), line, font=hf, fill=CREAM, anchor="ma")
        y += lh

    # 3. person on top of the hook. The head may overlap only the lower ~30% of the last
    #    hook line, so the headline always stays readable.
    person = person.crop(person.getchannel("A").getbbox())
    # Full-length shots: keep waist-up so the face is big (faces stop the scroll).
    # The cut edge is hidden by the dark band at the bottom.
    if person.height / person.width > 1.7:
        person = person.crop((0, 0, person.width, int(person.width * 1.45)))
        person = person.crop(person.getchannel("A").getbbox())
    top_min = int(y - lh * 0.30)  # y is now just below the hook
    max_h = min(H * a.subject_height, H - top_min)
    scale = max_h / person.height
    if person.width * scale > W * 0.95:
        scale = W * 0.95 / person.width
    person = person.resize((int(person.width * scale), int(person.height * scale)), Image.LANCZOS)
    person = grade(person, a.grade, 0.45 if a.grade != "mono" else 1.0)
    px, py = (W - person.width) // 2, H - person.height
    # A side cut off by the photo frame sits flush with the slide edge, so it reads as natural framing.
    # (Photos cut off on BOTH sides, e.g. tight selfies, don't suit this layout: pick another photo.)
    if touch_right and touch_left:
        print("warning: photo is cut off on both sides; a less tightly framed photo will look better",
              file=sys.stderr)
    elif touch_right and not touch_left:
        px = W - person.width
    elif touch_left and not touch_right:
        px = 0
    # soft shadow so the cutout sits in the scene instead of floating
    shadow = Image.new("RGBA", person.size, (0, 0, 0, 0))
    shadow.putalpha(person.getchannel("A").point(lambda v: int(v * 0.55)))
    shadow = shadow.filter(ImageFilter.GaussianBlur(24))
    canvas = canvas.convert("RGBA")
    canvas.alpha_composite(shadow, (px + 10, py + 18))
    canvas.alpha_composite(person, (px, py))
    canvas = canvas.convert("RGB")

    # 4b. bottom band so the swipe cue stays legible over clothing
    band = Image.new("L", (W, H), 0)
    ImageDraw.Draw(band).rectangle((0, H - 230, W, H), fill=255)
    band = band.filter(ImageFilter.GaussianBlur(70))
    canvas = Image.composite(Image.blend(canvas, Image.new("RGB", (W, H), (8, 6, 4)), 0.7), canvas, band)
    d = ImageDraw.Draw(canvas)
    sf = ImageFont.truetype(SANS, 40, index=2)
    # cue goes on the side with open space
    if px + person.width >= W - 5 and px > 5:
        ax = margin + int(sf.getlength(a.swipe)) + 62
    else:
        ax = W - margin
    d.line((ax - 46, H - 128, ax, H - 128), fill=ACCENT, width=4)
    d.line((ax - 16, H - 142, ax, H - 128, ax - 16, H - 114), fill=ACCENT, width=4, joint="curve")
    d.text((ax - 62, H - 150), a.swipe, font=sf, fill=ACCENT, anchor="ra")
    if a.handle:
        d.text((margin, H - 150), a.handle, font=sf, fill=CREAM, anchor="la")

    canvas = grain(canvas)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    canvas.save(a.out, quality=95)
    print(a.out)


if __name__ == "__main__":
    sys.exit(main())
