"""Draw the KARM PAATH logo (transparent PNGs) from code: a minimal peacock feather whose stem curves like a path,
plus the wordmark (icon: a diya flame). Run: python make_logo.py  -> assets/logo/*.png"""
import math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "..", "assets", "fonts")
OUT = os.path.join(HERE, "..", "assets", "logo")
GOLD, WHITE, DEEP = (232, 181, 92, 255), (250, 246, 238, 255), (28, 70, 96, 255)


# The wordmark font (the user picks it). Options tried: Oswald (condensed), Cinzel, Marcellus, Montserrat.
WORDMARK_FONT = ("Marcellus-Regular.ttf", 400)  # chosen by the user


def oswald(size, weight=None, file=None):
    file, w = (file, weight) if file else WORDMARK_FONT
    f = ImageFont.truetype(os.path.join(FONTS, file), size)
    try:
        f.set_variation_by_axes([w])
    except Exception:
        pass
    return f


def diya(h, color=GOLD, inner=WHITE):
    """Modern line-art diya, h px tall: one slim gold outline for the bowl and a sleek flame with a light core.
    Drawn 4x and scaled down for smooth edges."""
    S = 4; H = h * S; W = int(H * 1.0)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    lw = max(2, int(H * 0.05)); cx = W / 2

    def flame(top, bottom, r):
        """Pointed flame: round base, sides curving in to a sharp, slightly S-shaped tip."""
        cy = bottom - r; pts = []
        for i in range(161):
            a = 2 * math.pi * i / 160
            x, y = math.sin(a), -math.cos(a)
            if y < 0:
                k = -y
                pts.append((cx + r * x * (1 - k) ** 1.6 + r * 0.12 * k ** 2, cy - (cy - top) * k))
            else:
                pts.append((cx + r * x, cy + r * y))
        return pts

    # bowl: a slim open crescent, drawn as one even line (outer curve + rim), like a modern icon
    bx0, bx1, by = W * 0.08, W * 0.92, H * 0.62
    d.arc((bx0, by - H * 0.26, bx1, by + H * 0.26), 0, 180, fill=color, width=lw)
    d.line((bx0 + lw * 0.2, by, bx1 - lw * 0.2, by), fill=color, width=lw)
    d.line((cx - W * 0.10, by + H * 0.26 + lw * 0.2, cx + W * 0.10, by + H * 0.26 + lw * 0.2), fill=color, width=lw)
    # flame: sleek, filled gold, with a small light core; it sits just above the rim
    d.polygon(flame(H * 0.06, by - lw * 1.6, W * 0.105), fill=color)
    d.polygon(flame(H * 0.30, by - lw * 2.3, W * 0.045), fill=inner)
    bb = im.getbbox(); im = im.crop((bb[0] - 2, bb[1] - 2, bb[2] + 2, bb[3] + 2))
    return im.resize((max(1, im.width * h // im.height), h), Image.LANCZOS)


feather = diya  # the old name, kept so lockup() works unchanged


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
