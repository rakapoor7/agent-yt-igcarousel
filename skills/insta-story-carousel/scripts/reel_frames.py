"""Native 9:16 Reel frames (1080x1920), drawn from a carousel's spec.json - not the carousel slides themselves.

Each frame shows the story's picture WHOLE (never cropped: fitted inside the frame, with a blurred copy of the same
picture filling the space around it), then the slide's text below in large type. No "SWIPE" and no arrows: a Reel
is watched, not swiped. The last frame keeps the call to action. The KARM PAATH logo sits top-left as everywhere.

Optional "reel_trim": [left, top, right, bottom] pixels, only to drop a channel logo at an edge (e.g. NETFLIX).
Which picture: slide["reel_art"] > spec["reel_art"] > the slide's own "bg" frame > the art path (last resort).
"""
import os
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import font, grade, resolve, smaller  # noqa: E402
from build_carousel import ACCENT, DARK, KICKER_COLOR, WHITE, add_logo  # noqa: E402

W, H = 1080, 1920
TOP = 170          # below the logo
PIC_MAX_H = 1000   # the picture never takes more than this
GAP = 70           # picture -> text


def picture_for(slide, spec, spec_dir):
    p = slide.get("reel_art") or spec.get("reel_art") or slide.get("bg") or (slide.get("art") or {}).get("path")
    return resolve(p, spec_dir)


def measure(blocks):
    items = []
    for b in blocks:
        lines = b["text"].split("|")
        if b.get("style") == "big":
            size = 150
            while size > 80:
                f = font("big", size)
                if all(f.getlength(l.upper().lstrip("*")) <= W - 140 for l in lines):
                    break
                size -= 6
            lines, lh = [l.upper() for l in lines], int(size * 0.98)
        else:
            f = font("kicker", 60) if b.get("style") == "kicker" else font("body", 62)
            while any(f.getlength(l.lstrip("*")) > W - 120 for l in lines) and f.size > 36:
                f = smaller(f)
            lh = int(f.size * 1.36)
        items.append((b, f, lines, lh))
    return items


def reel_frame(slide, spec, spec_dir):
    src = Image.open(picture_for(slide, spec, spec_dir)).convert("RGB")
    l, t, r, b = slide.get("reel_trim") or spec.get("reel_trim") or (0, 0, 0, 0)  # only to drop a channel logo
    src = grade(src.crop((l, t, src.width - r, src.height - b)), "warm", 0.15)
    light = min(max(slide.get("light", 1.0), 0.9), 1.15)

    # background: the same picture, cover-fitted, blurred and dark (fills the frame, nothing important is lost)
    s = max(W / src.width, H / src.height)
    bg = src.resize((int(src.width * s) + 1, int(src.height * s) + 1), Image.LANCZOS)
    x, y = (bg.width - W) // 2, (bg.height - H) // 2
    bg = ImageEnhance.Brightness(bg.crop((x, y, x + W, y + H)).filter(ImageFilter.GaussianBlur(45))).enhance(0.32)
    im = Image.blend(bg, Image.new("RGB", (W, H), DARK), 0.35)

    # the picture itself, whole
    s = min(W / src.width, PIC_MAX_H / src.height)
    pic = ImageEnhance.Brightness(src.resize((round(src.width * s), round(src.height * s)), Image.LANCZOS)).enhance(light)
    pic = pic.filter(ImageFilter.UnsharpMask(2, 50, 2))

    items = measure(slide["blocks"])
    gap = 34
    text_h = sum(len(l) * lh for _, _, l, lh in items) + gap * (len(items) - 1)
    room_bottom = H - (260 if slide.get("cta") else 170)
    total = pic.height + GAP + text_h
    y0 = max(TOP, (TOP + room_bottom - total) // 2)
    px = (W - pic.width) // 2
    shadow = Image.new("L", (W, H), 0)
    ImageDraw.Draw(shadow).rectangle((px, y0, px + pic.width, y0 + pic.height), fill=170)
    im = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), im, shadow.filter(ImageFilter.GaussianBlur(30)))
    im.paste(pic, (px, y0))

    im = im.convert("RGBA")
    y = y0 + pic.height + GAP
    for b, f, lines, lh in items:
        color = KICKER_COLOR if b.get("style") == "kicker" else WHITE
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(sh)
        for i, l in enumerate(lines):
            sd.text((W / 2, y + i * lh + 3), l.lstrip("*"), font=f, fill=(0, 0, 0, 235), anchor="ma")
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)))
        d = ImageDraw.Draw(im)
        for i, l in enumerate(lines):
            d.text((W / 2, y + i * lh), l.lstrip("*"), font=f, fill=ACCENT if l.startswith("*") else color, anchor="ma")
        y += len(lines) * lh + gap
    if slide.get("cta"):
        ImageDraw.Draw(im).text((W / 2, H - 200), slide["cta"].upper(), font=font("label", 50), fill=ACCENT, anchor="ma")
    return add_logo(im.convert("RGB"))
