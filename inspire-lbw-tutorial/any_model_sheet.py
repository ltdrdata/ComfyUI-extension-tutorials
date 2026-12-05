"""One line on models of different structure, from the pictures drawn for the pull request: python any_model_sheet.py <catalog pictures dir> <out.jpg>"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SOURCE, OUT = Path(sys.argv[1]), sys.argv[2]
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
BOLD = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
ROWS = [("sdxl", "SDXL", "9 in, 3 mid, 9 out"), ("sd35", "SD3.5 large", "38 double"), ("qwen", "Qwen-Image", "60 double"), ("zimage", "Z-Image", "30 single"), ("chroma", "Chroma", "19 double, 38 single")]
COLUMNS = [("the node bypassed", "(the node bypassed)"), ("the whole LoRA", "%default=1"), ("ALL-FRONT-HALF", "%default=0, base=1, all1of2=1"), ("ALL-BACK-HALF", "%default=0, base=1, all2of2=1")]
side, pad, label, head = 300, 8, 178, 34
canvas = Image.new("RGB", (label + len(COLUMNS) * (side + pad) + pad, head + len(ROWS) * (side + pad) + pad), "white")
draw = ImageDraw.Draw(canvas)
for column, (title, _) in enumerate(COLUMNS):
    draw.text((label + pad + column * (side + pad), 9), title, fill="black", font=BOLD)
used = {}
for row, (family, name, body) in enumerate(ROWS):
    record = json.loads((SOURCE / family / "record.json").read_text())
    y = head + row * (side + pad)
    draw.text((pad, y + 4), name, fill="black", font=BOLD)
    draw.text((pad, y + 28), body, fill="black", font=FONT)
    for column, (_, vector) in enumerate(COLUMNS):
        picture = next(key for key, value in record.items() if isinstance(value, dict) and value.get("block_vector") == vector and not key.endswith("-vector"))
        used.setdefault(family, {"about": record["about"], "positive": record["positive"]})[vector] = picture
        canvas.paste(Image.open(SOURCE / family / "pictures" / f"{picture}.jpg").resize((side, side), Image.LANCZOS), (label + pad + column * (side + pad), y))
canvas.save(OUT, quality=88)
print(json.dumps(used, indent=1))
