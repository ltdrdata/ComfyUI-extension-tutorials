"""outter_sheet.py <463 folder> <fix out folder> <core.py of 9.6> <core.py of the fix> <out.png>
Where SAMDetector puts the Outter negative points on a 896 x 1152 picture, on 9.6 and on the fix, and the mask each gives."""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
Q, FX, OLD, NEW, OUT = sys.argv[1:6]
L = lambda f: np.array(Image.open(f).convert("L")) > 127
def hints(path):
    s = open(path).read(); i = s.index("def gen_negative_hints"); ns = {}; exec(s[i:s.index("\n\n\n", i)], ns); return ns["gen_negative_hints"]
def norm(limit, start, size):
    if start < 0: return 0, int(min(limit, size))
    if start + size > limit: return int(max(0, limit - size)), limit
    return start, int(start + size)
def crop_region(mask, factor=3.0):
    ys, xs = np.where(mask); x1, y1, x2, y2 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    cw, ch = (x2 - x1) * factor, (y2 - y1) * factor
    a, b = norm(mask.shape[1], int(x1 + (x2 - x1) / 2 - cw / 2), cw); c, d = norm(mask.shape[0], int(y1 + (y2 - y1) / 2 - ch / 2), ch)
    return a, c, b, d
pic = Image.open(f"{Q}/inputs/i463-picture.png").convert("RGB"); W, H = pic.size
det = L(f"{Q}/inputs/i463-detector.png"); mod = L(f"{Q}/inputs/i463-modified-1.png"); stroke = L(f"{Q}/refs/stroke-1-necklace.png")
S = 0.36; CW, CH = int(1160 * S), int(H * S)
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12); bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)
def points_panel(fn, region, title):
    pts, _ = fn(H, W, *region)   # as the node calls it: image.shape[0], image.shape[1]
    c = Image.new("RGB", (CW, CH), (225, 225, 225)); c.paste(pic.resize((int(W * S), CH)), (0, 0)); d = ImageDraw.Draw(c)
    d.rectangle([region[0] * S, region[1] * S, region[2] * S - 1, region[3] * S - 1], outline=(255, 255, 0), width=2)
    out = 0
    for x, y in pts:
        bad = not (0 <= x < W and 0 <= y < H); out += bad
        d.ellipse([x * S - 2, y * S - 2, x * S + 2, y * S + 2], fill=(255, 0, 0) if bad else (0, 120, 255))
    d.line([W * S, 0, W * S, CH], fill=(0, 0, 0), width=1)
    ys = [p[1] for p in pts]
    return c, [title, f"{len(pts)} negative points, {out} outside the picture" + (f", rows y {min(ys)}-{max(ys)} of {H}" if pts else "")]
def mask_panel(path, title):
    m = L(path); im = np.array(pic).astype(float)
    im[m & det] = 0.4 * im[m & det] + 0.6 * np.array([255, 255, 255]); im[det & ~m] = 0.4 * im[det & ~m] + 0.6 * np.array([255, 0, 0]); im[m & ~mod] = 0.4 * im[m & ~mod] + 0.6 * np.array([255, 150, 0])
    c = Image.new("RGB", (CW, CH), (225, 225, 225)); c.paste(Image.fromarray(im.astype(np.uint8)).resize((int(W * S), CH)), (0, 0))
    return c, [title, f"detector mask kept {100 * (m & det).sum() / det.sum():.1f}%, {int((m & ~mod).sum())} px outside the edited mask"]
old, new = hints(OLD), hints(NEW); whole, one = crop_region(mod), crop_region(stroke)
base = f"i463-hints-p1/i463/p1/whole/center-1"
rows = [("A  The whole edited mask as one SEG (its crop region, yellow, is the whole picture): the negative points", [
            points_panel(old, whole, "9.6"), points_panel(new, whole, "fix")]),
        ("B  The mask SAMDetector (combined) returns for A, detection_hint center-1 (white = detector mask kept, red = detector mask lost, orange = outside the edited mask)", [
            mask_panel(f"{Q}/out/{base}.Outter_00001_.png", "9.6, Outter"), mask_panel(f"{FX}/{base}.Outter_00001_.png", "fix, Outter"),
            mask_panel(f"{FX}/{base}.False_00001_.png", "fix, mask_hint_use_negative False")]),
        ("C  One painted stroke as a SEG (crop region yellow): the negative points", [points_panel(old, one, "9.6"), points_panel(new, one, "fix")])]
pad = 14; width = pad + 3 * (CW + pad); height = 78 + sum(24 + 34 + CH + 16 for _ in rows)
sheet = Image.new("RGB", (width, height), "white"); d = ImageDraw.Draw(sheet)
d.text((pad, 8), "SAMDetector, mask_hint_use_negative Outter, on a picture of 896 x 1152: where the negative points go, 9.6 (b566dde6) and the fix", font=bold, fill="black")
d.text((pad, 28), "Each panel shows x 0-1160: the picture ends at the black line (x 896), the grey beyond it is not part of the picture. Blue dot = negative point inside the picture,", font=font, fill="black")
d.text((pad, 44), "red dot = negative point outside it. The points are those gen_negative_hints returns for the arguments the node passes (height, width, crop region).", font=font, fill="black")
y = 70
for title, panels in rows:
    d.text((pad, y), title, font=bold, fill="black"); y += 24
    for k, (im, lines) in enumerate(panels):
        x = pad + k * (CW + pad)
        d.text((x, y), lines[0], font=bold, fill="black"); d.text((x, y + 16), lines[1], font=font, fill="black"); sheet.paste(im, (x, y + 34))
    y += 34 + CH + 16
sheet.save(OUT); print(sheet.size, whole, one)
