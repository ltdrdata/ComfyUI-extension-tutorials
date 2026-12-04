"""Pictures of LoRA Loader (Block Weight) with sub-block values, from a running ComfyUI: python proof_pictures.py <base-url> <out-dir>

The settings are those of the smallest example of the tutorial (epiCRealism, EuropeanStyleDress, seed 123, 30 steps,
560x864). Only block_vector changes. The base entry is 1 in every vector, so the text encoder part of the LoRA is the
same in all pictures. Each picture is one prompt. Pixels are compared exactly.
"""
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
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "pictures").mkdir(exist_ok=True)
LORA = "SD1.5/cloth/EuropeanStyleDress.safetensors"
TEXT = "(photorealistic:1.2), (best quality:1.2), a woman sitting at a table in a cafe, cup of coffee, short blond hair, blue eyes, blue european style dress, pearl necklace, looking at viewer"
BLOCKS = ["IN1", "IN2", "IN4", "IN5", "IN7", "IN8", "MID1"] + [f"OUT{n}" for n in range(3, 12)]
SUBS = 12
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
record = {}


def call(path, data=None):
    request = urllib.request.Request(BASE + path, data=json.dumps(data).encode() if data else None, headers={"Content-Type": "application/json"})
    body = urllib.request.urlopen(request).read()
    return json.loads(body) if body.strip() else {}


def picture(name, vector, again=False):
    """Queues one prompt with this block_vector and returns its pixels. `again` unloads the models and empties the cache of the server first."""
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
    if again:
        call("/free", {"unload_models": True, "free_memory": True})
    sent = call("/prompt", {"prompt": prompt})
    while True:
        entry = call("/history/" + sent["prompt_id"]).get(sent["prompt_id"])
        if entry:
            break
        time.sleep(0.5)
    assert entry["status"]["status_str"] == "success", entry["status"]
    ran = [message[1].get("nodes", []) for message in entry["status"]["messages"] if message[0] == "execution_cached"]
    image = entry["outputs"]["14"]["images"][0]
    data = urllib.request.urlopen(f"{BASE}/view?filename={image['filename']}&subfolder={image['subfolder']}&type={image['type']}").read()
    pixels = np.asarray(Image.open(io.BytesIO(data)).convert("RGB"))
    Image.fromarray(pixels).save(OUT / "pictures" / f"{name}.jpg", quality=92)
    record[name] = {"block_vector": vector, "populated_vector": entry["outputs"]["15"]["text"][0], "pixels sha256": hashlib.sha256(pixels.tobytes()).hexdigest()[:16],
                    "sampler ran": "12" not in [node for nodes in ran for node in nodes]}
    print(name, record[name]["pixels sha256"], "ran" if record[name]["sampler ran"] else "CACHED", flush=True)
    return pixels.astype(np.int16)


def vector(entries):
    return ",".join(["1"] + [entries.get(block, "0") for block in BLOCKS])


def difference(a, b):
    return float(np.abs(a - b).mean())


def sheet(file, title, cells, per_row, reference=None, gain=8):
    """cells: [(label lines, pixels)]. With a reference, a second picture under each shows |picture - reference| times gain."""
    width, height, pad, text = 280, 432, 8, 58
    rows = (len(cells) + per_row - 1) // per_row
    cell_height = text + height + (height + 4 if reference is not None else 0) + pad
    canvas = Image.new("RGB", (pad + per_row * (width + pad), 40 + rows * cell_height), "white")
    draw = ImageDraw.Draw(canvas)
    draw.text((pad, 10), title, fill="black", font=FONT)
    for index, (lines, pixels) in enumerate(cells):
        x, y = pad + (index % per_row) * (width + pad), 40 + (index // per_row) * cell_height
        for number, line in enumerate(lines):
            draw.text((x, y + number * 18), line, fill="black", font=FONT)
        canvas.paste(Image.fromarray(pixels.astype(np.uint8)).resize((width, height), Image.LANCZOS), (x, y + text))
        if reference is not None:
            heat = np.clip(np.abs(pixels - reference) * gain, 0, 255).astype(np.uint8)
            canvas.paste(Image.fromarray(heat).resize((width, height), Image.LANCZOS), (x, y + text + height + 4))
    canvas.save(OUT / file, quality=90)


none = picture("base-only", vector({}))
none_again = picture("base-only-again", vector({}), again=True)
whole = picture("whole-lora", vector({block: "1" for block in BLOCKS}))
alone = {block: picture(f"block-{block}", vector({block: "1"})) for block in BLOCKS}
effect = {block: difference(pixels, none) for block, pixels in alone.items()}
chosen = max(effect, key=effect.get)
subs = {}
for index in range(SUBS):
    entry = " ".join("1" if i == index else "0" for i in range(SUBS))
    subs[index + 1] = picture(f"{chosen}-sub{index + 1:02d}", vector({chosen: entry}))
first_half = picture(f"{chosen}-first-half", vector({chosen: " ".join(["1"] * 6 + ["0"] * 6)}))
second_half = picture(f"{chosen}-second-half", vector({chosen: " ".join(["0"] * 6 + ["1"] * 6)}))
thirty = " ".join(str(round(0.2 + 0.05 * i, 2)) for i in range(30))
PAIRS = [("one value is every sub-block", "0.5", " ".join(["0.5"] * SUBS)),
         ("the last value holds for the rest", "0 1", " ".join(["0"] + ["1"] * (SUBS - 1))),
         ("values past the last sub-block are not used", thirty, " ".join(thirty.split(" ")[:SUBS])),
         ("all sub-blocks at 1 is the block at 1", " ".join(["1"] * SUBS), "1")]
pairs = []
for number, (claim, short, long) in enumerate(PAIRS, 1):
    a = picture(f"pair{number}-a", vector({chosen: short}))
    b = alone[chosen] if long == "1" else picture(f"pair{number}-b", vector({chosen: long}))
    fed_back = picture(f"pair{number}-populated", record[f"pair{number}-a"]["populated_vector"])
    pairs.append((claim, short, long, a, b, fed_back))

sheet("sheet-blocks.jpg", f"Each block of the LoRA alone at 1 (base 1). Below each: |picture - base only| x8. Mean difference of a pixel value, 0 to 255.",
      [(["base only", "1,0,0,...", ""], none), (["whole LoRA", "1,1,1,...", f"diff {difference(whole, none):.2f}"], whole)]
      + [([block + " alone", "", f"diff {effect[block]:.2f}"], pixels) for block, pixels in alone.items()], 9, none)
sheet(f"sheet-sub-blocks.jpg", f"Each of the 12 sub-blocks of {chosen} alone at 1, the other blocks 0 (base 1). Below each: |picture - base only| x8.",
      [(["base only", "", ""], none), ([f"{chosen} alone", "entry: 1", f"diff {effect[chosen]:.2f}"], alone[chosen]),
       (["first 6 sub-blocks", "1 1 1 1 1 1 0 0 0 0 0 0", f"diff {difference(first_half, none):.2f}"], first_half),
       (["last 6 sub-blocks", "0 0 0 0 0 0 1 1 1 1 1 1", f"diff {difference(second_half, none):.2f}"], second_half)]
      + [([f"sub-block {index} alone", " ".join("1" if i == index - 1 else "0" for i in range(SUBS)), f"diff {difference(pixels, none):.2f}"], pixels) for index, pixels in subs.items()], 8, none)
sheet("sheet-same-pictures.jpg", f"Entries of {chosen} that weight its 12 sub-blocks the same way give the same pixels. Third picture: populated_vector of the first, given as block_vector.",
      [cell for claim, short, long, a, b, fed in pairs for cell in (
          ([claim[:36], f"entry: {short[:30]}", ""], a), (["", f"entry: {long[:30]}", f"same pixels: {bool((a == b).all())}"], b), (["", "its populated_vector", f"same pixels: {bool((a == fed).all())}"], fed))], 6)

distinct = len({record[f"{chosen}-sub{index:02d}"]["pixels sha256"] for index in subs})
lines = ["# Pictures of sub-block weights\n",
         f"epiCRealism, `{LORA}`, seed 123, 30 steps, dpmpp_2m_sde karras, 560x864, one run each. Only `block_vector` changes, and its base entry is always 1.",
         "`diff` is the mean difference of a pixel value (0 to 255) from the picture with the base only.\n",
         f"- The same vector run twice, with the models unloaded in between: same pixels **{bool((none == none_again).all())}**, and the sampler ran again **{record['base-only-again']['sampler ran']}**.",
         f"- Whole LoRA against base only: diff {difference(whole, none):.2f}.",
         f"- Block with the largest effect alone: **{chosen}**, diff {effect[chosen]:.2f}. All blocks: " + ", ".join(f"{block} {value:.2f}" for block, value in effect.items()) + ".",
         f"- The 12 sub-blocks of {chosen}, each alone at 1: {distinct} different pictures of 12, none equal to the base-only picture: **{all(not (pixels == none).all() for pixels in subs.values())}**.",
         f"- First 6 sub-blocks against last 6: different pictures **{not (first_half == second_half).all()}**, diff from base only {difference(first_half, none):.2f} and {difference(second_half, none):.2f}.\n",
         f"| sub-block of {chosen} alone | diff from base only | diff from {chosen} alone |", "| --- | --- | --- |"]
lines += [f"| {index} | {difference(pixels, none):.2f} | {difference(pixels, alone[chosen]):.2f} |" for index, pixels in subs.items()]
lines += ["", f"| claim | entry of {chosen} | other entry | same pixels | `populated_vector` of the first | given back as `block_vector`: same pixels |", "| --- | --- | --- | --- | --- | --- |"]
for number, (claim, short, long, a, b, fed) in enumerate(pairs, 1):
    populated = record[f"pair{number}-a"]["populated_vector"].split(",")[1 + BLOCKS.index(chosen)]
    lines.append(f"| {claim} | `{short if len(short) < 40 else short[:37] + '...'}` | `{long}` | **{bool((a == b).all())}** | `{populated}` | **{bool((a == fed).all())}** |")
lines += ["", "Sheets: `sheet-blocks.jpg`, `sheet-sub-blocks.jpg`, `sheet-same-pictures.jpg`. Every picture is in `pictures/`, and `pictures.json` has its vector, its `populated_vector` and the hash of its pixels."]
(OUT / "pictures.md").write_text("\n".join(lines) + "\n")
(OUT / "pictures.json").write_text(json.dumps(record, indent=1))
print("\n".join(lines[3:8]))
