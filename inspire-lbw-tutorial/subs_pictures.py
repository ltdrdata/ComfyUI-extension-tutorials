"""The sub-blocks of IN8 of the tutorial's LoRA, each alone, from a running ComfyUI: python subs_pictures.py <base-url> <out-dir>
The settings are those of the sheet of blocks (epiCRealism, EuropeanStyleDress, seed 123, 30 steps, 560x864). Only block_vector changes."""
import hashlib
import io
import json
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

BASE, OUT = sys.argv[1].rstrip("/"), Path(sys.argv[2])
(OUT / "pictures").mkdir(parents=True, exist_ok=True)
LORA = "SD1.5/cloth/EuropeanStyleDress.safetensors"
TEXT = "(photorealistic:1.2), (best quality:1.2), a woman sitting at a table in a cafe, cup of coffee, short blond hair, blue eyes, blue european style dress, pearl necklace, looking at viewer"
NAMES = ["proj_in", "attn1.to_q", "attn1.to_k", "attn1.to_v", "attn1.to_out.0", "ff.net.0.proj", "ff.net.2", "attn2.to_q", "attn2.to_k", "attn2.to_v", "attn2.to_out.0", "proj_out"]
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
BOLD = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
record = {}


def call(path, data=None):
    request = urllib.request.Request(BASE + path, data=json.dumps(data).encode() if data else None, headers={"Content-Type": "application/json"})
    body = urllib.request.urlopen(request).read()
    return json.loads(body) if body.strip() else {}


def picture(name, vector):
    prompt = {"1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "SD1.5/epicrealism_naturalSinRC1VAE.safetensors"}},
              "2": {"class_type": "CLIPTextEncode", "inputs": {"text": "(worst quality:1.4), nsfw, nude, cleavage, closeup", "clip": ["1", 1]}},
              "3": {"class_type": "EmptyLatentImage", "inputs": {"width": 560, "height": 864, "batch_size": 1}},
              "5": {"class_type": "LoraLoaderBlockWeight //Inspire", "inputs": {
                  "category_filter": "All", "lora_name": LORA, "strength_model": 1.0, "strength_clip": 1.0, "inverse": False, "seed": 0, "A": 4.0, "B": 1.0,
                  "preset": "Preset", "block_vector": vector, "bypass": False, "model": ["1", 0], "clip": ["1", 1]}},
              "11": {"class_type": "CLIPTextEncode", "inputs": {"text": TEXT, "clip": ["5", 1]}},
              "12": {"class_type": "KSampler", "inputs": {"seed": 123, "steps": 30, "cfg": 6.0, "sampler_name": "dpmpp_2m_sde", "scheduler": "karras", "denoise": 1.0,
                                                          "model": ["5", 0], "positive": ["11", 0], "negative": ["2", 0], "latent_image": ["3", 0]}},
              "13": {"class_type": "VAEDecode", "inputs": {"samples": ["12", 0], "vae": ["1", 2]}},
              "14": {"class_type": "PreviewImage", "inputs": {"images": ["13", 0]}},
              "15": {"class_type": "PreviewAny", "inputs": {"source": ["5", 2]}}}
    sent = call("/prompt", {"prompt": prompt})
    while True:
        entry = call("/history/" + sent["prompt_id"]).get(sent["prompt_id"])
        if entry:
            break
        time.sleep(0.5)
    assert entry["status"]["status_str"] == "success", entry["status"]
    image = entry["outputs"]["14"]["images"][0]
    data = urllib.request.urlopen(f"{BASE}/view?filename={image['filename']}&subfolder={image['subfolder']}&type={image['type']}").read()
    pixels = np.asarray(Image.open(io.BytesIO(data)).convert("RGB"))
    Image.fromarray(pixels).save(OUT / "pictures" / f"{name}.jpg", quality=92)
    record[name] = {"block_vector": vector, "populated_vector": entry["outputs"]["15"]["text"][0], "pixels sha256": hashlib.sha256(pixels.tobytes()).hexdigest()[:16]}
    print(name, record[name]["pixels sha256"], record[name]["populated_vector"], flush=True)
    return name


def in8(entry):
    return f"1,0,0,0,0,0,{entry},0,0,0,0,0,0,0,0,0,0"


def one(index):
    return " ".join("1" if i == index else "0" for i in range(12))


cells = [(["base only", "entry of IN8: 0"], picture("base-only", in8("0"))),
         (["IN8, all 12 sub-blocks", "entry of IN8: 1"], picture("IN8", in8("1"))),
         (["attn1, sub-blocks 2 to 5", "%default=0, base=1, IN8.self=1"], picture("IN8-self", "%default=0, base=1, IN8.self=1")),
         (["attn2, sub-blocks 8 to 11", "%default=0, base=1, IN8.cross=1"], picture("IN8-cross", "%default=0, base=1, IN8.cross=1"))]
cells += [([f"sub-block {index + 1} alone: {NAMES[index]}", one(index)], picture(f"IN8-sub{index + 1:02d}", in8(one(index)))) for index in range(12)]
# the same weights written the other way give the same pixels
checks = {"IN8-self": in8("0 1 1 1 1 0 0 0 0 0 0 0"), "IN8-cross": in8("0 0 0 0 0 0 0 1 1 1 1 0"), "IN8-sub07": "%default=0, base=1, IN8.ff.net.2=1", "IN8-sub10": "%default=0, base=1, IN8.attn2.to_v=1"}
same = {name: record[picture(f"{name}-other-form", vector)]["pixels sha256"] == record[name]["pixels sha256"] for name, vector in checks.items()}
print("same pixels in the other form:", same)

width, height, pad, text, per_row = 280, 432, 8, 62, 8
rows = (len(cells) + per_row - 1) // per_row
canvas = Image.new("RGB", (pad + per_row * (width + pad), 44 + rows * (text + height + pad)), "white")
draw = ImageDraw.Draw(canvas)
draw.text((pad, 10), "The 12 sub-blocks of IN8. Only the entry of IN8 changes; the other blocks are 0 and the base is 1. Same seed and prompt.", fill="black", font=BOLD)
for index, (lines, name) in enumerate(cells):
    x, y = pad + (index % per_row) * (width + pad), 44 + (index // per_row) * (text + height + pad)
    for number, line in enumerate(lines):
        draw.text((x, y + number * 19), line, fill="black", font=FONT)
    canvas.paste(Image.open(OUT / "pictures" / f"{name}.jpg").resize((width, height), Image.LANCZOS), (x, y + text))
canvas.save(OUT / "lbw-sub-blocks.jpg", quality=90)
distinct = len({record[f"IN8-sub{index:02d}"]["pixels sha256"] for index in range(1, 13)})
(OUT / "pictures.json").write_text(json.dumps({"pictures": record, "same pixels in the other form": same, "different pictures of the 12 sub-blocks": distinct}, indent=1))
print("different pictures of the 12 sub-blocks:", distinct)
