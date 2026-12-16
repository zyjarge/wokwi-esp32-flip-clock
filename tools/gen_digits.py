#!/usr/bin/env python3
"""Generate 4-bit alpha digit glyphs for the flip clock (50x76 cells, 10 digits)."""
from PIL import Image, ImageDraw, ImageFont
import sys

W, H = 50, 76
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PAD_X, PAD_Y = 3, 3   # ink padding inside cell

def render(size, ch):
    f = ImageFont.truetype(FONT, size)
    im = Image.new("L", (size * 2, size * 2), 0)
    d = ImageDraw.Draw(im)
    d.text((size // 2, size // 2), ch, fill=255, font=f)
    return im

def ink_bbox(im):
    return im.getbbox()

# find largest size with all glyphs fitting
chosen = None
for size in range(130, 40, -1):
    ims = {c: render(size, c) for c in "0123456789"}
    bbs = {c: ink_bbox(im) for c, im in ims.items()}
    if any(b is None for b in bbs.values()):
        continue
    y0 = min(b[1] for b in bbs.values()); y1 = max(b[3] for b in bbs.values())
    xw = max(b[2] - b[0] for b in bbs.values())
    if (y1 - y0) <= H - 2 * PAD_Y and xw <= W - 2 * PAD_X:
        chosen = (size, ims, bbs, y0, y1)
        break
if not chosen:
    sys.exit("no fitting size")

size, ims, bbs, y0, y1 = chosen
ih = y1 - y0
off_y = (H - ih) // 2 - y0
print(f"font {FONT.split('/')[-1]} size {size}: ink h={ih} w={max(b[2]-b[0] for b in bbs.values())} y=[{y0},{y1}] off_y={off_y}")

# build cells
cells = []
for c in "0123456789":
    im = ims[c]; x0, yb0, x1, yb1 = bbs[c]
    crop = im.crop((x0, y0, x0 + (x1 - x0), y1))  # common vertical band, own horizontal band
    cw = x1 - x0
    cell = Image.new("L", (W, H), 0)
    ox = (W - cw) // 2
    oy = PAD_Y  # fill vertical extent (condensed flip-clock look)
    cell.paste(crop.resize((cw, H - 2 * PAD_Y), Image.LANCZOS), (ox, oy))
    cells.append(cell)

# quantize to 4-bit
out = []
for c, cell in zip("0123456789", cells):
    px = cell.load()
    nib = [[min(15, (px[x, y] * 15 + 127) // 255) for x in range(W)] for y in range(H)]
    out.append(nib)

with open("/mnt/data/workspaces/esp32/digits_body.h", "w") as f:
    f.write("#define DIGIT_W 50\n#define DIGIT_H 76\n")
    f.write("PROGMEM const uint8_t DIGIT_ALPHA[10][DIGIT_H][DIGIT_W / 2] = {\n")
    for nib in out:
        f.write("  {\n")
        for y in range(H):
            row = []
            for x in range(0, W, 2):
                row.append((nib[y][x] << 4) | nib[y][x + 1])
            f.write("    {" + ",".join(f"0x{b:02X}" for b in row) + "},\n")
        f.write("  },\n")
    f.write("};\n")
print("wrote digits_body.h")

# preview
prev = Image.new("L", (W * 10 + 9 * 6, H), 40)
for i, cell in enumerate(cells):
    prev.paste(cell, (i * (W + 6), 0))
prev.save("/mnt/data/workspaces/esp32/digits_preview.png")
