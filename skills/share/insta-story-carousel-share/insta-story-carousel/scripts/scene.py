"""Story scenes on ONE Krishna picture: silhouette props (cat, Indian palace with doors) sit on the
picture's horizon, and a tone per slide carries the mood. Used by build_carousel for slides with "scene".

scene spec:
  {"img": "assets/krishna-pics/lordkrishna3.jpeg", "tone": "gold|fear|lost|glory",
   "props": [{"type": "cat", "x": 300, "h": 130, "flip": true},
             {"type": "palace", "x": 880, "w": 300, "state": "closed|open"}],
   "sparkles": true}
  or {"split": [left_scene, right_scene]}  (left half / right half, soft seam in the middle)
"""
import os
import random
import sys

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

W, H = 1080, 1350
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)  # the skill folder: assets/cat_walk.png lives there
sys.path.insert(0, HERE)
from common import resolve  # noqa: E402
SS = 4  # supersampling for drawn shapes

# where things are in the source picture (fractions of its height) and where they land on the slide
HEAD_FRAC, HORIZON_FRAC = 0.28, 0.69
HEAD_Y, HORIZON_Y = 50, 700
DARK = (16, 9, 6)


def base(path):
    """Fit the picture so Krishna's crown..the horizon spans HEAD_Y..HORIZON_Y; fill the thin side
    margins with a blurred copy so it stays full-bleed."""
    src = Image.open(path).convert("RGB")
    hs = (HORIZON_Y - HEAD_Y) / (HORIZON_FRAC - HEAD_FRAC)
    sc = hs / src.height
    im = src.resize((round(src.width * sc), round(hs)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(2, 50, 2))
    ox, oy = (W - im.width) // 2, round(HEAD_Y - HEAD_FRAC * hs)

    # side margins: stretch the picture's own edge columns outward (its edges are smooth gradients)
    canvas = Image.new("RGB", (W, H), DARK)
    edge_l = im.crop((0, 0, 3, im.height)).resize((ox + 40, im.height)).filter(ImageFilter.GaussianBlur(8))
    edge_r = im.crop((im.width - 3, 0, im.width, im.height)).resize((W - ox - im.width + 40, im.height)).filter(ImageFilter.GaussianBlur(8))
    canvas.paste(edge_l, (0, oy))
    canvas.paste(edge_r, (ox + im.width - 40, oy))

    m = Image.new("L", im.size, 255)
    d = ImageDraw.Draw(m)
    r = 40
    for i in range(r):
        v = int(255 * i / r)
        d.line([(i, 0), (i, im.height)], fill=v)
        d.line([(im.width - 1 - i, 0), (im.width - 1 - i, im.height)], fill=v)
    canvas.paste(im, (ox, oy), m)
    return canvas


def _catmull(pts, n=10):
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in range(2)))
    out.append(pts[-1])
    return out


def palace(w, state="closed"):
    """Indian palace silhouette (onion domes, minarets, chhatris, arched gate). Returns (RGBA, glow L)."""
    S = SS
    Wc, Hc = 600, 520
    m = Image.new("L", (Wc * S, Hc * S), 0)
    gate = Image.new("L", m.size, 0)
    win = Image.new("L", m.size, 0)
    d, dg, dw = ImageDraw.Draw(m), ImageDraw.Draw(gate), ImageDraw.Draw(win)

    def R(x0, y0, x1, y1, dd=d):
        dd.rectangle([x0 * S, y0 * S, x1 * S, y1 * S], fill=255)

    def dome(cx, base_y, wd, ht):
        prof = [(0.40, 0), (0.47, 0.1), (0.50, 0.25), (0.46, 0.45), (0.33, 0.65), (0.16, 0.82), (0.05, 0.93), (0.0, 1.0)]
        right = _catmull([(cx + px * wd, base_y - py * ht) for px, py in prof])
        left = [(2 * cx - x, y) for x, y in reversed(right)]
        d.polygon([(x * S, y * S) for x, y in right + left], fill=255)
        R(cx - 1.6, base_y - ht - wd * 0.28, cx + 1.6, base_y - ht + 2)
        d.ellipse([(cx - wd * 0.045) * S, (base_y - ht - wd * 0.17) * S, (cx + wd * 0.045) * S, (base_y - ht - wd * 0.08) * S], fill=255)

    def arch(x0, x1, spring, top, bottom, dd):
        cx = (x0 + x1) / 2
        curve = _catmull([(x0, spring), (x0 + (x1 - x0) * 0.1, spring - (spring - top) * 0.55),
                          (cx - (x1 - x0) * 0.12, top + (spring - top) * 0.12), (cx, top)])
        pts = [(x0, bottom)] + curve + [(2 * cx - x, y) for x, y in reversed(curve)] + [(x1, bottom)]
        dd.polygon([(x * S, y * S) for x, y in pts], fill=255)

    # wings, main block, parapets
    R(15, 385, 115, 520); R(485, 385, 585, 520); R(110, 300, 490, 520)
    for x in range(15, 115, 18): R(x, 375, x + 10, 386)
    for x in range(489, 585, 18): R(x, 375, x + 10, 386)
    for x in range(112, 488, 19): R(x, 289, x + 11, 301)
    # central drum + great dome
    R(222, 268, 378, 302); dome(300, 270, 175, 175)
    # chhatris on the corners of the block
    for cx in (152, 448):
        R(cx - 24, 256, cx - 19, 300); R(cx + 19, 256, cx + 24, 300); R(cx - 29, 250, cx + 29, 258)
        dome(cx, 252, 50, 42)
    # minarets
    for cx in (68, 532):
        R(cx - 17, 175, cx + 17, 520); R(cx - 24, 300, cx + 24, 309); R(cx - 23, 222, cx + 23, 230)
        dome(cx, 178, 44, 52)
    # windows (small arches) and the great gate
    for x in (135, 175, 395, 435):
        arch(x, x + 22, 350, 328, 372, dw)
    arch(258, 342, 438, 372, 520, dg)

    gate_a = gate.resize((Wc, Hc), Image.LANCZOS)
    win_a = win.resize((Wc, Hc), Image.LANCZOS)
    body = m.resize((Wc, Hc), Image.LANCZOS)
    rgba = Image.new("RGBA", (Wc, Hc), (8, 5, 4, 0))
    rgba.putalpha(body)
    if state == "open":
        lit = Image.new("RGBA", (Wc, Hc), (255, 205, 120, 255))
        rgba.paste(lit, (0, 0), gate_a)
        rgba.paste(Image.new("RGBA", (Wc, Hc), (255, 190, 100, 255)), (0, 0), win_a)
        glow = ImageChops.lighter(gate_a, win_a.point(lambda v: v // 2))
    else:  # shut doors: a faint outline of the arch and a seam down the middle
        edge = gate_a.filter(ImageFilter.FIND_EDGES).point(lambda v: min(255, v * 3))
        edge = edge.filter(ImageFilter.MaxFilter(3))
        rgba.paste(Image.new("RGBA", (Wc, Hc), (170, 125, 85, 255)), (0, 0), edge)
        ImageDraw.Draw(rgba).line([(300, 380), (300, 520)], fill=(150, 108, 72, 255), width=3)
        glow = Image.new("L", (Wc, Hc), 0)
    h = round(w * Hc / Wc)
    return rgba.resize((w, h), Image.LANCZOS), glow.resize((w, h), Image.LANCZOS)


def put(canvas, prop, x, base_y, glow=None, glow_color=(255, 180, 90)):
    px, py = round(x - prop.width / 2), round(base_y - prop.height)
    if glow is not None and glow.getbbox():
        layer = Image.new("L", canvas.size, 0)
        layer.paste(glow, (px, py))
        for rad, k in ((60, 1.0), (18, 0.9)):
            g = layer.filter(ImageFilter.GaussianBlur(rad)).point(lambda v, k=k: min(255, int(v * 2.2 * k)))
            canvas = ImageChops.screen(canvas, Image.composite(Image.new("RGB", canvas.size, glow_color),
                                                               Image.new("RGB", canvas.size, 0), g))
        # light spilling out of the gate onto the ground
        spill = Image.new("L", canvas.size, 0)
        gx = px + prop.width / 2
        ImageDraw.Draw(spill).polygon([(gx - prop.width * 0.08, base_y), (gx + prop.width * 0.08, base_y),
                                       (gx + prop.width * 0.3, base_y + 70), (gx - prop.width * 0.3, base_y + 70)], fill=110)
        spill = spill.filter(ImageFilter.GaussianBlur(14))
        canvas = ImageChops.screen(canvas, Image.composite(Image.new("RGB", canvas.size, glow_color),
                                                           Image.new("RGB", canvas.size, 0), spill))
    canvas = canvas.convert("RGBA")
    canvas.alpha_composite(prop, (px, py))
    return canvas.convert("RGB")


def cat(h, flip=False):
    c = Image.open(os.path.join(ROOT, "assets", "cat_walk.png")).convert("RGBA")
    c = c.resize((round(c.width * h / c.height), h), Image.LANCZOS)
    return ImageOps.mirror(c) if flip else c


def sparkles(canvas, n=70, seed=7):
    rnd = random.Random(seed)
    layer = Image.new("L", canvas.size, 0)
    d = ImageDraw.Draw(layer)
    for _ in range(n):
        x, y = rnd.uniform(40, W - 40), rnd.uniform(40, HORIZON_Y - 30)
        r = rnd.choice([1.5, 2, 2.5, 3, 4])
        d.ellipse([x - r, y - r, x + r, y + r], fill=rnd.randint(150, 255))
    glow = ImageChops.lighter(layer, layer.filter(ImageFilter.GaussianBlur(6)).point(lambda v: min(255, v * 3)))
    gold = Image.composite(Image.new("RGB", canvas.size, (255, 214, 140)), Image.new("RGB", canvas.size, 0), glow)
    return ImageChops.screen(canvas, gold)


def tone(im, mode):
    if mode == "fear":
        g = ImageOps.colorize(ImageOps.grayscale(im), (5, 7, 11), (205, 214, 224))
        return ImageEnhance.Brightness(g).enhance(0.85)
    if mode == "lost":
        g = ImageOps.colorize(ImageOps.grayscale(im), (2, 3, 5), (110, 116, 128))
        return ImageEnhance.Contrast(ImageEnhance.Brightness(g).enhance(0.62)).enhance(1.15)
    if mode == "glory":
        im = ImageEnhance.Color(im).enhance(1.2)
        bloom = ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(28))).enhance(0.55)
        return ImageEnhance.Brightness(ImageChops.screen(im, bloom)).enhance(1.05)
    return ImageEnhance.Color(im).enhance(1.08)  # gold: the picture as it is


def one(spec, root):
    im = base(resolve(spec["img"], root))
    for p in spec.get("props", []):
        if p["type"] == "cat":
            im = put(im, cat(p.get("h", 130), p.get("flip", False)), p["x"], HORIZON_Y + p.get("dy", 4))
        elif p["type"] == "palace":
            body, glow = palace(p.get("w", 300), p.get("state", "closed"))
            im = put(im, body, p["x"], HORIZON_Y + p.get("dy", 6), glow)
    if spec.get("sparkles"):
        im = sparkles(im)
    return tone(im, spec.get("tone", "gold"))


def fade_bottom(im, start=HORIZON_Y + 25, end=HORIZON_Y + 150):
    grad = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(grad)
    for y in range(start, H):
        d.line([(0, y), (W, y)], fill=min(248, int(248 * (y - start) / (end - start))))
    return Image.composite(Image.new("RGB", (W, H), DARK), im, grad)


def render_scene(spec, root):
    if "split" in spec:
        left, right = (one(s, root) for s in spec["split"])
        ramp = Image.new("L", (W, 1))
        ramp.putdata([0 if x < W / 2 - 40 else 255 if x > W / 2 + 40 else int((x - W / 2 + 40) / 80 * 255) for x in range(W)])
        mask = ramp.resize((W, H))  # 0 = left scene, 255 = right scene
        im = Image.composite(right, left, mask)
    else:
        im = one(spec, root)
    return fade_bottom(im)
