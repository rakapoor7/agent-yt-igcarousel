"""Draw the KARM PAATH logo (transparent PNGs) from code: a minimal peacock feather whose stem curves like a path,
plus the wordmark. Run: python make_logo.py  -> assets/logo/*.png"""
import math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "assets", "fonts")
OUT = os.path.join(HERE, "..", "assets", "logo")
GOLD, WHITE, DEEP = (232, 181, 92, 255), (250, 246, 238, 255), (28, 70, 96, 255)


def oswald(size, weight=500):
    f = ImageFont.truetype(os.path.join(FONTS, "Oswald-Variable.ttf"), size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def feather(h, color=GOLD, eye=WHITE, tilt=14):
    """Feather icon, h px tall: a slim pointed vane with an eye, on a stem that curves like a path.
    Drawn 4x and scaled down for smooth edges."""
    S = 4; H = h * S; W = int(H * 0.56)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lw = max(2, int(H * 0.04))
    a = math.radians(tilt); ca, sa = math.cos(a), math.sin(a)
    ox, oy = W * 0.50, H * 0.50
    def P(x, y):  # local coords (0,0 = vane centre, y up is negative), rotated by tilt, placed in the canvas
        return (ox + x * ca - y * sa, oy - H * 0.14 + x * sa + y * ca)
    ry, rx = H * 0.30, H * 0.13
    # vane: a pointed lens, x = rx * (1 - (y/ry)^2)
    right = [P(rx * (1 - (y / ry) ** 2), y) for y in [ry * (i / 40 * 2 - 1) for i in range(41)]]
    left = [P(-rx * (1 - (y / ry) ** 2), y) for y in [ry * (1 - i / 40 * 2) for i in range(41)]]
    d.line(right + left + [right[0]], fill=color, width=lw, joint="curve")
    # eye: a gold drop with a light centre, a little above the middle
    ex, ey = P(0, -ry * 0.18); er = rx * 0.52
    d.ellipse((ex - er, ey - er * 1.15, ex + er, ey + er), fill=color)
    d.ellipse((ex - er * 0.40, ey - er * 0.40, ex + er * 0.40, ey + er * 0.40), fill=eye)
    # stem: continues from the bottom tip and bends gently, like a path going forward
    stem = [P(-H * 0.05 * math.sin(t * math.pi * 0.9) - H * 0.02 * t, ry + t * H * 0.36) for t in [i / 30 for i in range(31)]]
    d.line(stem, fill=color, width=lw, joint="curve")
    bb = im.getbbox(); im = im.crop((bb[0] - lw, bb[1] - lw, bb[2] + lw, bb[3] + lw))
    return im.resize((max(1, im.width * h // im.height), h), Image.LANCZOS)


def wordmark(size, track=0.14, karm=WHITE, paath=GOLD):
    f = oswald(size, 500)
    words = [("KARM", karm), ("PAATH", paath)]
    space = size * 0.42
    def wlen(w):
        return sum(f.getlength(c) for c in w) + size * track * (len(w) - 1)
    W = int(wlen("KARM") + space + wlen("PAATH")) + 4
    asc, desc = f.getmetrics()
    im = Image.new("RGBA", (W, asc + desc), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 0
    for k, (w, col) in enumerate(words):
        for c in w:
            d.text((x, 0), c, font=f, fill=col); x += f.getlength(c) + size * track
        x += space - size * track
    bb = im.getbbox()
    return im.crop((0, bb[1], im.width, bb[3]))


def lockup(height, karm=WHITE):
    """Feather + wordmark on one line, `height` px tall (the feather's height)."""
    ic = feather(height)
    wm = wordmark(int(height * 0.62), karm=karm)
    gap = int(height * 0.18)
    im = Image.new("RGBA", (ic.width + gap + wm.width, height), (0, 0, 0, 0))
    im.alpha_composite(ic, (0, 0))
    im.alpha_composite(wm, (ic.width + gap, int(height * 0.60 - wm.height / 2)))
    return im


def with_shadow(im, blur=6, alpha=150):
    """Soft dark halo so the white/gold logo stays readable on bright frames."""
    pad = blur * 3
    out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    a = im.split()[3].point(lambda v: v * alpha // 255)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sh.putalpha(a)
    out.alpha_composite(sh, (pad, pad)); out = out.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(im, (pad, pad))
    return out


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    lockup(400).save(os.path.join(OUT, "karmpaath-logo.png"))                       # master, transparent
    lockup(400, karm=(40, 28, 20, 255)).save(os.path.join(OUT, "karmpaath-logo-dark.png"))  # for light backgrounds
    with_shadow(lockup(58)).save(os.path.join(OUT, "karmpaath-watermark.png"))      # what goes on every slide
    feather(400).save(os.path.join(OUT, "karmpaath-icon.png"))
    print("ok")
