"""Shared helpers: where files are, which fonts to use, ffmpeg, and the film look (grade/grain/vignette)."""
import os
import shutil
import sys

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
SKILL_DIR = os.path.dirname(SCRIPTS)
W, H = 1080, 1350


def resolve(path, *extra_dirs):
    """Find a file named in a spec: absolute, else relative to the current folder, any extra
    folders (e.g. the spec's own folder), then the skill folder (bundled assets/ live there)."""
    if os.path.isabs(path):
        return path
    for base in (os.getcwd(), *extra_dirs, SKILL_DIR):
        p = os.path.join(base, path)
        if os.path.exists(p):
            return p
    raise FileNotFoundError(f"can't find {path!r} (looked in the current folder, {extra_dirs} and {SKILL_DIR})")


# ---- fonts -----------------------------------------------------------------------------------
# The look was designed with macOS system fonts. Other systems fall back to the closest common font.
FONTS = {
    #        macOS (path, index)                                         fallbacks (Windows, Linux)
    "big":   [("/System/Library/Fonts/Supplemental/Futura.ttc", 4),       # Futura Condensed ExtraBold
              (os.path.join(SKILL_DIR, "assets", "fonts", "Anton-Regular.ttf"), 0, None),
              ("C:/Windows/Fonts/impact.ttf", 0), ("/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf", 0),
              ("/usr/share/fonts/TTF/DejaVuSansCondensed-Bold.ttf", 0)],
    "kicker": [("/System/Library/Fonts/Avenir Next.ttc", 2),              # Avenir Next Demi Bold
               (os.path.join(SKILL_DIR, "assets", "fonts", "NunitoSans-Variable.ttf"), 0, [650, 100, 12, 500]),
               ("C:/Windows/Fonts/seguisb.ttf", 0), ("C:/Windows/Fonts/arialbd.ttf", 0),
               ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 0), ("/usr/share/fonts/TTF/DejaVuSans-Bold.ttf", 0)],
    "body":  [("/System/Library/Fonts/Avenir Next.ttc", 5),               # Avenir Next Medium
              (os.path.join(SKILL_DIR, "assets", "fonts", "NunitoSans-Variable.ttf"), 0, [550, 100, 12, 500]),
              ("C:/Windows/Fonts/segoeui.ttf", 0), ("C:/Windows/Fonts/arial.ttf", 0),
              ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 0), ("/usr/share/fonts/TTF/DejaVuSans.ttf", 0)],
    "label": [("/System/Library/Fonts/Avenir Next Condensed.ttc", 2),     # SWIPE / CTA
              (os.path.join(SKILL_DIR, "assets", "fonts", "Oswald-Variable.ttf"), 0, [600]),
              ("C:/Windows/Fonts/arialnb.ttf", 0), ("C:/Windows/Fonts/arialbd.ttf", 0),
              ("/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf", 0),
              ("/usr/share/fonts/TTF/DejaVuSansCondensed-Bold.ttf", 0)],
}
_warned = set()


def font(kind, size):
    for path, index, *axes in FONTS[kind]:
        if os.path.exists(path):
            if not path.startswith("/System") and kind not in _warned:
                _warned.add(kind)
                print(f"note: macOS font for '{kind}' not found, using {os.path.basename(path)}", file=sys.stderr)
            f = ImageFont.truetype(path, size, index=index)
            if axes and axes[0]:
                f.set_variation_by_axes(axes[0])   # variable font: weight, width, ...
                f._axes = axes[0]
            return f
    if kind not in _warned:
        _warned.add(kind)
        print(f"warning: no font found for '{kind}', using Pillow's default", file=sys.stderr)
    return ImageFont.load_default(size)


def smaller(f, step=2):
    """Same font, a little smaller (works for both file fonts and the default font)."""
    if getattr(f, "path", None):
        g = ImageFont.truetype(f.path, f.size - step, index=getattr(f, "index", 0))
        if getattr(f, "_axes", None):   # keep a variable font's weight
            g.set_variation_by_axes(f._axes)
            g._axes = f._axes
        return g
    return ImageFont.load_default(f.size - step)


# ---- ffmpeg ----------------------------------------------------------------------------------
def ffmpeg():
    exe = shutil.which("ffmpeg")
    if exe:
        return exe
    try:
        import imageio_ffmpeg  # installed by setup.sh when there's no system ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        sys.exit("ffmpeg not found: run scripts/setup.sh (or install ffmpeg)")


# ---- the film look ---------------------------------------------------------------------------
def grade(img, mode, strength=1.0):
    """Vintage/warm/mono colour grade; strength blends it with the original."""
    rgb = img.convert("RGB")
    if mode == "mono":
        toned = ImageOps.colorize(ImageOps.grayscale(rgb), (28, 24, 20), (240, 228, 205))
    else:
        toned = ImageEnhance.Color(rgb).enhance(0.55 if mode == "vintage" else 0.85)
        r, g, b = toned.split()
        lift = 18 if mode == "vintage" else 8  # faded blacks
        r = r.point(lambda v: min(255, int(v * 1.06 + lift)))
        g = g.point(lambda v: min(255, int(v * 1.00 + lift * 0.8)))
        b = b.point(lambda v: min(255, int(v * 0.86 + lift * 0.5)))
        toned = ImageEnhance.Contrast(Image.merge("RGB", (r, g, b))).enhance(0.92 if mode == "vintage" else 1.0)
    out = Image.blend(rgb, toned, strength)
    if img.mode == "RGBA":
        out.putalpha(img.getchannel("A"))
    return out


def grain(img, amount=14):
    noise = Image.effect_noise(img.size, 40).convert("L").point(lambda v: 128 + (v - 128) * amount // 40)
    return Image.blend(img, ImageChops.overlay(img, Image.merge("RGB", (noise, noise, noise))), 0.5)


def vignette(img, strength=0.55):
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).ellipse((-W * 0.25, -H * 0.15, W * 1.25, H * 1.15), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(160))
    return Image.composite(img, Image.blend(img, Image.new("RGB", (W, H), (10, 8, 6)), strength), mask)
