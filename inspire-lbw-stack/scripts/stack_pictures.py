"""Pictures of Stack LoRA Block Weight, from a running ComfyUI.

    python -B stack_pictures.py <base-url> <out-dir> <family>

Two LoRAs of the family, each with a block vector and strengths of its own, drawn four ways with everything else the same:

    first   the first LoRA alone (Make + Apply)
    chain   Make + Apply for the first, then Make + Apply for the second: what works without the new node
    stack   Make + Stack for each, then one Apply (1, 1). The same prompt saves the stack with Save LoRA Block Weight
    file    Load LoRA Block Weight of that file, then one Apply (1, 1)

chain, stack and file must have the same pixels, and first must not. Pixels are compared exactly. The first picture after
the model is loaded is made apart and is not compared. Writes pictures/, sheet.jpg and record.json into <out-dir>/<family>.

    python -B stack_pictures.py <base-url> <out-dir> <family> repeat

Does the same picture come out of the same prompt twice on this GPU? chain and stack are drawn three times each in turn, and the file once,
into <out-dir>/<family>-repeat. A text before the colon of the first vector, which the node drops, makes ComfyUI run each again.

    python -B stack_pictures.py <base-url> <out-dir> <family> make

prev_lbw_model of Make and Load LoRA Block Weight, into <out-dir>/<family>-make. Both LoRAs at one pair of strengths, drawn four ways:
    even     Make + Apply for the first, then Make + Apply for the second (the reference). The same prompt saves the second LBW_MODEL alone
    make     the Make of the second LoRA takes the first as prev_lbw_model, then one Apply. The same prompt saves the result
    file     Load LoRA Block Weight of that file, then one Apply
    load-on  Load LoRA Block Weight of the second saved alone, with the Make of the first as prev_lbw_model, then one Apply
"""
import hashlib
import io
import json
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import families
from pairs import SECOND_LORA

BASE, FAMILY = sys.argv[1].rstrip("/"), sys.argv[3]
REPEAT, MAKE = sys.argv[4:] == ["repeat"], sys.argv[4:] == ["make"]
OUT = Path(sys.argv[2]) / (FAMILY + "-" + sys.argv[4] if sys.argv[4:] else FAMILY)
(OUT / "pictures").mkdir(parents=True, exist_ok=True)
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)
FIRST = ",".join(["1"] + [["1", "0.75", "0.5"][i % 3] for i in range(61)])
SECOND = ",".join(["1"] + [["0.5", "1"][i % 2] for i in range(61)])
if FAMILY == "sd15":
    build, about = families.sd15, "V07_v07 (SD1.5). Seed 123, 30 steps, dpmpp_2m_sde karras, 560x864."
else:
    about, _, spec = families.TABLE[FAMILY]
    build = lambda vector: families.graph(spec, vector)
PREFIX = f"stack-{FAMILY}"


def stacked(way, lbw_file=None, tag="", save=True):
    nodes = build("1")
    loader = nodes.pop("5")["inputs"]
    del nodes["15"]
    model, clip, base = loader["model"], loader["clip"], loader["strength_model"]
    loras = [loader["lora_name"], SECOND_LORA.get(FAMILY, loader["lora_name"])]
    strengths = [(round(0.9 * base, 4), 0.8), (round(0.6 * base, 4), 0.5)]

    def make(lora, vector):
        return {"class_type": "MakeLBW //Inspire", "inputs": {"model": model, "clip": clip, "category_filter": "All", "lora_name": lora, "inverse": False, "seed": 0, "A": 4.0, "B": 1.0,
                                                              "preset": "Preset", "block_vector": vector, "bypass": False}}

    def apply(model, clip, strengths, lbw_model):
        return {"class_type": "ApplyLBW //Inspire", "inputs": {"model": model, "clip": clip, "strength_model": strengths[0], "strength_clip": strengths[1], "lbw_model": lbw_model}}

    def stack(lbw_model, strengths, prev=None):
        return {"class_type": "StackLBW //Inspire", "inputs": {"lbw_model": lbw_model, "strength_model": strengths[0], "strength_clip": strengths[1], **({"prev_lbw_model": prev} if prev else {})}}

    even = (round(0.7 * base, 4), 0.6)
    if way not in ("file", "file-even"):
        # the text before the colon is dropped by the node: the same weights, and a prompt ComfyUI does not take from its cache
        nodes["60"], nodes["61"] = make(loras[0], tag + FIRST), make(loras[1], SECOND)
    if way == "first":
        nodes["70"] = apply(model, clip, strengths[0], ["60", 0])
        out = "70"
    elif way == "chain":
        nodes["70"] = apply(model, clip, strengths[0], ["60", 0])
        nodes["71"] = apply(["70", 0], ["70", 1], strengths[1], ["61", 0])
        out = "71"
    elif way == "stack":
        nodes["72"] = stack(["60", 0], strengths[0])
        nodes["73"] = stack(["61", 0], strengths[1], ["72", 0])
        nodes["74"] = apply(model, clip, (1.0, 1.0), ["73", 0])
        if save:
            nodes["75"] = {"class_type": "SaveLBW //Inspire", "inputs": {"lbw_model": ["73", 0], "filename_prefix": PREFIX}}
        out = "74"
    elif way == "even":
        nodes["70"] = apply(model, clip, even, ["60", 0])
        nodes["71"] = apply(["70", 0], ["70", 1], even, ["61", 0])
        if save:
            nodes["78"] = {"class_type": "SaveLBW //Inspire", "inputs": {"lbw_model": ["61", 0], "filename_prefix": PREFIX + "-alone"}}
        out = "71"
    elif way == "make":
        nodes["61"]["inputs"]["prev_lbw_model"] = ["60", 0]
        nodes["74"] = apply(model, clip, even, ["61", 0])
        nodes["75"] = {"class_type": "SaveLBW //Inspire", "inputs": {"lbw_model": ["61", 0], "filename_prefix": PREFIX}}
        out = "74"
    elif way == "load-on":
        del nodes["61"]
        nodes["76"] = {"class_type": "LoadLBW //Inspire", "inputs": {"lbw_model": lbw_file, "prev_lbw_model": ["60", 0]}}
        nodes["77"] = apply(model, clip, even, ["76", 0])
        out = "77"
    else:
        nodes["76"] = {"class_type": "LoadLBW //Inspire", "inputs": {"lbw_model": lbw_file}}
        nodes["77"] = apply(model, clip, even if way == "file-even" else (1.0, 1.0), ["76", 0])
        out = "77"
    for node in nodes.values():
        for name, value in node["inputs"].items():
            if value in (["5", 0], ["5", 1]):
                node["inputs"][name] = [out, value[1]]
    return nodes, loras, strengths


def call(path, data=None):
    request = urllib.request.Request(BASE + path, data=json.dumps(data).encode() if data else None, headers={"Content-Type": "application/json"})
    body = urllib.request.urlopen(request).read()
    return json.loads(body) if body.strip() else {}


def saved_files(prefix=PREFIX):
    listed = call("/object_info")["LoadLBW //Inspire"]["input"]["required"]["lbw_model"][0]
    return sorted(name for name in listed if name.startswith(prefix + "_"))


record = {"about": about, "first vector": FIRST, "second vector": SECOND,
          "GPU memory in use by others at the start, MiB": subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.strip()}


def picture(name, way, **more):
    nodes, loras, strengths = stacked(way, **more)
    record.update({"loras": loras, "strengths (model, clip)": strengths})
    sent = call("/prompt", {"prompt": nodes})
    while True:
        entry = call("/history/" + sent["prompt_id"]).get(sent["prompt_id"])
        if entry:
            break
        time.sleep(0.5)
    if entry["status"]["status_str"] != "success":
        raise RuntimeError(next((message[1]["exception_message"] for message in entry["status"]["messages"] if message[0] == "execution_error"), str(entry["status"])))
    cached = [node for message in entry["status"]["messages"] if message[0] == "execution_cached" for node in message[1].get("nodes", [])]
    image = entry["outputs"]["14"]["images"][0]
    data = urllib.request.urlopen(f"{BASE}/view?filename={image['filename']}&subfolder={image['subfolder']}&type={image['type']}").read()
    pixels = np.asarray(Image.open(io.BytesIO(data)).convert("RGB"))
    Image.fromarray(pixels).save(OUT / "pictures" / f"{name}.jpg", quality=92)
    record[name] = {"pixels sha256": hashlib.sha256(pixels.tobytes()).hexdigest()[:16], "sampler ran": "12" not in cached, "nodes": sorted({node["class_type"] for node in nodes.values() if "LBW" in node["class_type"]})}
    (OUT / "record.json").write_text(json.dumps(record, indent=1))
    print(name, record[name]["pixels sha256"], "ran" if record[name]["sampler ran"] else "CACHED", flush=True)
    return pixels.astype(np.int16)


before = saved_files()
if MAKE:
    picture("0-cold", "even", tag="first:", save=False)
    alone_before = saved_files(PREFIX + "-alone")
    chain = picture("1-even", "even")
    (alone,) = set(saved_files(PREFIX + "-alone")) - set(alone_before)
    made = picture("2-make", "make")
    (file,) = set(saved_files()) - set(before)
    loaded = picture("3-file", "file-even", lbw_file=file)
    on = picture("4-load-on", "load-on", lbw_file=alone)
    difference = lambda a, b: round(float(np.abs(a - b).mean()), 3)
    record["verdict"] = {"make has the pixels of even": bool((made == chain).all()), "file has the pixels of even": bool((loaded == chain).all()), "load-on has the pixels of even": bool((on == chain).all()),
                         "mean differences from even": [difference(made, chain), difference(loaded, chain), difference(on, chain)],
                         "every sampler ran": all(record[name]["sampler ran"] for name in ("1-even", "2-make", "3-file", "4-load-on"))}
    (OUT / "record.json").write_text(json.dumps(record, indent=1))
    print(json.dumps(record["verdict"]))
    sys.exit()
picture("0-cold", "chain", tag="first:")
if REPEAT:
    seen = {}
    for turn in "abc":
        for way in ("chain", "stack"):
            picture(f"{turn}-{way}", way, tag=f"{turn}:", save=turn == "a")
            seen[f"{turn}-{way}"] = record[f"{turn}-{way}"]["pixels sha256"]
    (file,) = set(saved_files()) - set(before)
    picture("d-file", "file", lbw_file=file)
    seen["d-file"] = record["d-file"]["pixels sha256"]
    record["verdict"] = {"different pictures among the seven": len(set(seen.values())), "among the three of chain": len({seen[f"{r}-chain"] for r in "abc"}),
                         "among the three of stack": len({seen[f"{r}-stack"] for r in "abc"}), "every sampler ran": all(record[name]["sampler ran"] for name in seen)}
    (OUT / "record.json").write_text(json.dumps(record, indent=1))
    print(json.dumps(record["verdict"]), json.dumps(seen))
    sys.exit()
first = picture("1-first", "first")
chain = picture("2-chain", "chain")
try:
    stack = picture("3-stack", "stack")
except RuntimeError as error:
    if "[SaveLBW]" not in str(error):
        raise
    # a LoRA with a patch applied through a function: Save LoRA Block Weight refuses it, as it does for one LoRA. The stack is drawn without the Save node.
    record["not saved"] = str(error).strip()
    stack = picture("3-stack", "stack", save=False)
if "not saved" in record:
    loaded = None
else:
    (file,) = set(saved_files()) - set(before)
    record["saved file"] = file
    loaded = picture("4-file", "file", lbw_file=file)
difference = lambda a, b: round(float(np.abs(a - b).mean()), 3)
record["verdict"] = {"stack has the pixels of chain": bool((stack == chain).all()), "file has the pixels of chain": None if loaded is None else bool((loaded == chain).all()),
                     "mean difference of a pixel value, stack and chain": difference(stack, chain), "file and chain": None if loaded is None else difference(loaded, chain),
                     "first LoRA alone and chain": difference(first, chain),
                     "every sampler ran": all(record[name]["sampler ran"] for name in ("1-first", "2-chain", "3-stack", "4-file") if name in record)}
(OUT / "record.json").write_text(json.dumps(record, indent=1))

width = 380
height = width * chain.shape[0] // chain.shape[1]
pad, text = 8, 62
canvas = Image.new("RGB", (pad + 4 * (width + pad), 64 + text + height + pad), "white")
draw = ImageDraw.Draw(canvas)
draw.text((pad, 8), about[:200], fill="black", font=FONT)
draw.text((pad, 28), f"1: {Path(record['loras'][0]).stem} {record['strengths (model, clip)'][0]}    2: {Path(record['loras'][1]).stem} {record['strengths (model, clip)'][1]}"[:200], fill="black", font=FONT)
for index, (title, note, pixels) in enumerate([
        ("LoRA 1 alone", f"differs from the next: {difference(first, chain)}", first), ("Apply, then Apply (works today)", "the reference", chain),
        ("Stack + Stack, one Apply", f"same pixels as the reference: {record['verdict']['stack has the pixels of chain']}", stack),
        ("the stack saved, loaded, one Apply", f"same pixels as the reference: {record['verdict']['file has the pixels of chain']}", loaded)][:3 if loaded is None else 4]):
    x = pad + index * (width + pad)
    draw.text((x, 56), title, fill="black", font=FONT)
    draw.text((x, 76), note, fill="black", font=FONT)
    canvas.paste(Image.fromarray(pixels.astype(np.uint8)).resize((width, height), Image.LANCZOS), (x, 56 + text))
canvas.save(OUT / "sheet.jpg", quality=90)
print(json.dumps(record["verdict"]))
