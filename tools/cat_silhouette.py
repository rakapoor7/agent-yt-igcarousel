"""Make a smooth black walking-cat silhouette (RGBA PNG) from the Apple cat emoji's outline.
Usage: python tools/cat_silhouette.py out.png"""
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

f = ImageFont.truetype("/System/Library/Fonts/Apple Color Emoji.ttc", 160)
im = Image.new("RGBA", (240, 220), (0, 0, 0, 0))
ImageDraw.Draw(im).text((20, 20), "🐈", font=f, embedded_color=True)
a = im.getchannel("A").crop(im.getbbox())
a = a.resize((a.width * 4, a.height * 4), Image.LANCZOS).filter(ImageFilter.GaussianBlur(3))
a = a.point(lambda v: 255 if v > 128 else 0).filter(ImageFilter.GaussianBlur(1.2))  # crisp but anti-aliased
out = Image.new("RGBA", a.size, (8, 5, 4, 255))
out.putalpha(a)
out.save(sys.argv[1])
print(out.size)
