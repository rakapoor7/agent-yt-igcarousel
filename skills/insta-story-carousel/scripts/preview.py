"""Tile slides into one preview image (3 per row) for a quick review.
Usage: python preview.py out.jpg 01.png 02.png ..."""
import sys

from PIL import Image


def preview(paths, out, w=432, h=540, cols=3):
    rows = (len(paths) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w + 8), rows * (h + 8)), "white")
    for i, p in enumerate(paths):
        sheet.paste(Image.open(p).convert("RGB").resize((w, h), Image.LANCZOS), ((i % cols) * (w + 8), (i // cols) * (h + 8)))
    sheet.save(out, quality=88)
    return out


if __name__ == "__main__":
    print(preview(sys.argv[2:], sys.argv[1]))
