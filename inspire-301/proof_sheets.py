"""Lays the saved pictures of proof_pictures.py out as sheets: python proof_sheets.py <proof dir>"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(sys.argv[1])
record = json.loads((OUT / "pictures.json").read_text())
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
BOLD = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
BLOCKS = ["IN1", "IN2", "IN4", "IN5", "IN7", "IN8", "MID1"] + [f"OUT{n}" for n in range(3, 12)]
chosen = next(name.split("-")[0] for name in record if name.endswith("-sub01"))
place = 1 + BLOCKS.index(chosen)


def entry(name):
    return record[name]["block_vector"].split(",")[place].strip()


def same(a, b):
    return "same pixels" if record[a]["pixels sha256"] == record[b]["pixels sha256"] else "OTHER PIXELS"


def sheet(file, title, cells, per_row):
    width, height, pad, text = 280, 432, 8, 62
    rows = (len(cells) + per_row - 1) // per_row
    canvas = Image.new("RGB", (pad + per_row * (width + pad), 44 + rows * (text + height + pad)), "white")
    draw = ImageDraw.Draw(canvas)
    draw.text((pad, 10), title, fill="black", font=BOLD)
    for index, (lines, name) in enumerate(cells):
        x, y = pad + (index % per_row) * (width + pad), 44 + (index // per_row) * (text + height + pad)
        for number, line in enumerate(lines):
            draw.text((x, y + number * 19), line, fill="black", font=FONT)
        canvas.paste(Image.open(OUT / "pictures" / f"{name}.jpg").resize((width, height), Image.LANCZOS), (x, y + text))
    canvas.save(OUT / file, quality=90)


sheet("sheet-blocks.jpg", "Each block of the LoRA alone at 1. The base entry is 1 in every picture. Same seed and prompt.",
      [(["base only", "1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0"], "base-only"), (["whole LoRA", "1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1"], "whole-lora")]
      + [([f"{block} alone", f"entry {1 + BLOCKS.index(block) + 1} of 17 is 1"], f"block-{block}") for block in BLOCKS], 9)
sheet("sheet-sub-blocks.jpg", f"The 12 sub-blocks of {chosen}. Only the entry of {chosen} changes; the other blocks are 0 and the base is 1. Same seed and prompt.",
      [(["base only", f"entry of {chosen}: 0"], "base-only"), ([f"{chosen}, all 12 sub-blocks", f"entry of {chosen}: 1"], f"block-{chosen}"),
       (["sub-blocks 1 to 6", entry(f"{chosen}-first-half")], f"{chosen}-first-half"), (["sub-blocks 7 to 12", entry(f"{chosen}-second-half")], f"{chosen}-second-half")]
      + [([f"sub-block {index} alone", entry(f"{chosen}-sub{index:02d}")], f"{chosen}-sub{index:02d}") for index in range(1, 13)], 8)
PAIRS = ["One value is every sub-block", "The last value holds for the rest", "Values past the 12th are not used", "All sub-blocks at 1 is the block at 1"]
cells = []
for number, claim in enumerate(PAIRS, 1):
    b = f"pair{number}-b" if f"pair{number}-b" in record else f"block-{chosen}"
    short = entry(f"pair{number}-a")
    cells += [([claim, "entry: " + (short if len(short) < 28 else f"{len(short.split(' '))} values")], f"pair{number}-a"),
              (["entry: " + (entry(b) if len(entry(b)) < 28 else f"{len(entry(b).split(' '))} values"), same(f"pair{number}-a", b)], b)]
sheet("sheet-same-pictures.jpg", f"Two entries of {chosen} that weight its 12 sub-blocks the same way give the same picture, pixel for pixel.", cells, 8)
print(chosen, [same(f"pair{n}-a", f"pair{n}-b" if f"pair{n}-b" in record else f"block-{chosen}") for n in range(1, 5)])
