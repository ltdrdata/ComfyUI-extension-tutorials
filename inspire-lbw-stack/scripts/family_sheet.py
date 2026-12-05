"""family_sheet.py: one sheet of the prev_lbw_model pictures of every family drawn in make mode (pictures/<family>-make), a row for each family."""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
BOLD = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
COLUMNS = [("1-even", "Apply, then Apply (reference)"), ("2-make", "Make into Make, one Apply"), ("3-file", "Make into Make, saved, loaded"), ("4-load-on", "Load of the 2nd on Make of the 1st")]
ORDER = ["sd15", "sdxl", "flux1", "klein4b", "zimage", "chroma", "wan14b", "anima"]
cell, pad, head = 300, 10, 66
rows = [(family, json.loads(Path(f"pictures/{family}-make/record.json").read_text())) for family in ORDER]
canvas = Image.new("RGB", (pad + len(COLUMNS) * (cell + pad), 40 + len(rows) * (head + cell + pad)), "white")
draw = ImageDraw.Draw(canvas)
draw.text((pad, 10), "prev_lbw_model on 8 model families: the four pictures of a row must hold the same pixels (sha256 of the pixels under each title)", fill="black", font=BOLD)
for index, (family, record) in enumerate(rows):
    y = 40 + index * (head + cell + pad)
    loras = " + ".join(Path(name).stem for name in record["loras"])
    draw.text((pad, y), f"{record['about']}"[:150], fill="black", font=BOLD)
    draw.text((pad, y + 20), f"LoRAs: {loras}"[:160], fill="black", font=FONT)
    for column, (name, title) in enumerate(COLUMNS):
        x = pad + column * (cell + pad)
        same = record[name]["pixels sha256"] == record["1-even"]["pixels sha256"]
        draw.text((x, y + 42), f"{title[:36]}", fill="black", font=FONT)
        picture = Image.open(f"pictures/{family}-make/pictures/{name}.jpg")
        picture.thumbnail((cell, cell - 20), Image.LANCZOS)
        canvas.paste(picture, (x, y + head))
        draw.text((x, y + head + cell - 18), f"{record[name]['pixels sha256']}  {'same' if same else 'DIFFERENT'}", fill="black" if same else "red", font=FONT)
canvas.save("sheet-make-families.jpg", quality=88)
print(canvas.size)
