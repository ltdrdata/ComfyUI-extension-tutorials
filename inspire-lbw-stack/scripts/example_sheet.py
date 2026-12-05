"""example_sheet.py <evidence folder of ui_pr.py>: the pictures the workflows of ui_pr.py gave, side by side, with the sha256 of their pixels."""
import hashlib
import importlib.util
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FOLDER = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("ui_pr", Path(__file__).with_name("ui_pr.py"))
ui_pr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ui_pr)
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
BOLD = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
name = lambda lora: Path(lora[0]).stem


def sheet(file, lines, columns, reference_of):
    width, pad, text = 300, 10, 64
    pictures = [Image.open(FOLDER / f"{source}-0.png").convert("RGB") for _, _, source in columns]
    digests = [hashlib.sha256(picture.tobytes()).hexdigest()[:16] for picture in pictures]
    height = width * pictures[0].height // pictures[0].width
    top = 12 + 20 * len(lines)
    canvas = Image.new("RGB", (pad + len(columns) * (width + pad), top + text + height + pad), "white")
    draw = ImageDraw.Draw(canvas)
    for index, line in enumerate(lines):
        draw.text((pad, 8 + 20 * index), line, fill="black", font=BOLD if index == 0 else FONT)
    for index, ((title, note, _), picture, digest) in enumerate(zip(columns, pictures, digests)):
        x = pad + index * (width + pad)
        reference = reference_of.get(index)
        if reference is not None:
            note = f"same pixels as column {reference + 1}: {digest == digests[reference]}"
        draw.text((x, top), title, fill="black", font=BOLD)
        draw.text((x, top + 20), note, fill="black", font=FONT)
        draw.text((x, top + 40), f"sha256 {digest}", fill="black", font=FONT)
        canvas.paste(picture.resize((width, height), Image.LANCZOS), (x, top + text))
    canvas.save(FOLDER / file, quality=90)
    print(file, canvas.size, digests)


about = "V07_v07 (SD1.5). Seed 123, 24 steps, dpmpp_2m karras, cfg 6.5, 512x768. Every LoRA at strength 1 unless said."
sheet("sheet-example.jpg",
      ["Two LoRAs, each with its own block weights, as one LBW_MODEL and as one file", about + " One prompt for all seven.",
       f"LoRA 1: {name(ui_pr.CHARACTER)}  {ui_pr.CHARACTER[1]}", f"LoRA 2: {name(ui_pr.STYLE)}  {ui_pr.STYLE[1]}"],
      [("no LoRA", "", "6-for-comparison-node34"), ("LoRA 1 alone", "with its block weights", "6-for-comparison-node54"), ("LoRA 2 alone", "with its block weights", "6-for-comparison-node74"),
       ("1 and 2, no block weights", "LoRA Loader twice", "6-for-comparison-node94"),
       ("1 and 2: Apply, then Apply", "works without the change", "1-apply-after-apply-node34"), ("1 and 2: Make into Make", "", "2-make-into-make-node54"),
       ("1 and 2: the saved file", "", "3-saved-file-node74")], {5: 4, 6: 4})
sheet("sheet-stack-example.jpg",
      ["One LBW_MODEL (LoRA 2, the coat) in two stacks, with Stack LoRA Block Weight", about + " One prompt for each pair.",
       f"LoRA 1: {name(ui_pr.CHARACTER)}   LoRA 2: {name(ui_pr.STYLE)}   LoRA 3: {name(ui_pr.OTHER)}  {ui_pr.OTHER[1]}"],
      [("1 and 2: Apply, then Apply", "works without the change", "5-stack-reference-node34"), ("1 and 2: Stack, one Apply", "", "4-stack-node34"),
       ("3 and 2 at 0.6: Apply, then Apply", "works without the change", "5-stack-reference-node54"), ("3 and 2 at 0.6: Stack, one Apply", "", "4-stack-node54")], {1: 0, 3: 2})
