"""embed.py <png>: adds the prompt of the run (from the .history.json beside it) to the PNG, next to the workflow."""
import json
import sys
from pathlib import Path

from PIL import Image
from PIL.PngImagePlugin import PngInfo

png = Path(sys.argv[1])
image = Image.open(png)
entry = json.loads(png.with_suffix(".history.json").read_text())
info = PngInfo()
info.add_text("prompt", json.dumps(entry["prompt"][2], separators=(",", ":")))
info.add_text("workflow", image.text["workflow"])
image.save(png, pnginfo=info, optimize=True)
print(png.name, image.size, list(Image.open(png).text))
