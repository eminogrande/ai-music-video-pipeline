"""Draw a big golden double-arch M onto the black cap of the Emin reference portrait.

Usage: .venv/bin/python mcd_cap.py <in.jpg> <out.jpg> [out-neutral.jpg]
The arches sit where the real logo was, only larger: two half-ellipse arcs in gold, slightly
blurred so they sit in the photograph instead of on top of it. The video model copies the cap
from the reference, so the M must already be there.
"""
import sys

from PIL import Image, ImageDraw, ImageFilter

GOLD = (246, 197, 48)
CX, CY = 683, 205            # centre of the old logo in fotos-emin/01-frontal.jpg
ARCH_W, ARCH_H, STROKE = 56, 84, 14
GAP = 26                     # distance of each arch centre from the M centre


def arches(img):
    im = img.copy()
    d = ImageDraw.Draw(im)
    for dx in (-GAP, GAP):
        x = CX + dx
        d.arc((x - ARCH_W // 2, CY - ARCH_H, x + ARCH_W // 2, CY + ARCH_H), 180, 360, fill=GOLD, width=STROKE)
    return im.filter(ImageFilter.GaussianBlur(0.9))


if __name__ == "__main__":
    img = Image.open(sys.argv[1]).convert("RGB")
    out = arches(img)
    out.save(sys.argv[2], quality=95)
    if len(sys.argv) > 3:
        out.save(sys.argv[3], quality=95)
    print(f"arches drawn at ({CX}, {CY}), each {ARCH_W} x {ARCH_H}, stroke {STROKE}, M width {2 * GAP + ARCH_W}")
