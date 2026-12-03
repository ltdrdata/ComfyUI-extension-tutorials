"""m300.py <base-url> <server.log> <input-dir> [only ...]: what the nodes of the Inspire Pack do after its fixes of small faults (#300), one real run for each statement of the tutorial that the fixes touch."""
import hashlib
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from io import BytesIO
from pathlib import Path

from PIL import Image

BASE, LOG, INPUT = sys.argv[1].rstrip("/"), Path(sys.argv[2]), Path(sys.argv[3])
ONLY = sys.argv[4:]
INFO = json.load(urllib.request.urlopen(BASE + "/object_info"))
CKPT = "SD1.5/epicrealism_naturalSinRC1VAE.safetensors"


def combo(node, name, index=0):
    spec = INFO[node]["input"].get("required", {}).get(name) or INFO[node]["input"]["optional"][name]
    return spec[0][index] if isinstance(spec[0], list) else spec[1]["options"][index]


def base():
    return {"1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
            "2": {"class_type": "CLIPTextEncode", "inputs": {"text": "photo of a red apple on a wooden table", "clip": ["1", 1]}},
            "3": {"class_type": "CLIPTextEncode", "inputs": {"text": "blurry", "clip": ["1", 1]}}}


def run(prompt):
    request = urllib.request.Request(BASE + "/prompt", data=json.dumps({"prompt": prompt}).encode(), headers={"Content-Type": "application/json"})
    try:
        prompt_id = json.load(urllib.request.urlopen(request))["prompt_id"]
    except urllib.error.HTTPError as error:
        return {"status": {"status_str": "refused", "messages": []}, "refused": error.read().decode(), "outputs": {}}
    while True:
        history = json.load(urllib.request.urlopen(f"{BASE}/history/{prompt_id}"))
        if prompt_id in history:
            return history[prompt_id]
        time.sleep(0.5)


def status(entry):
    text = entry["status"]["status_str"]
    if text == "refused":
        return "refused: " + entry["refused"][:300]
    for message in entry["status"]["messages"]:
        if message[0] == "execution_error":
            text += f" in {message[1]['node_type']}: {message[1]['exception_message'].strip()[:300]}"
    return text


def cached(entry):
    return sorted(n for m in entry["status"]["messages"] if m[0] == "execution_cached" for n in m[1]["nodes"])


def text(entry, node):
    out = entry["outputs"].get(node, {}).get("text")
    return out if out is None else [t if len(t) < 200 else t[:200] + "..." for t in out]


def pixels(entry, node=None):
    for key, output in entry["outputs"].items():
        if node in (None, key) and output.get("images"):
            i = output["images"][0]
            data = urllib.request.urlopen(f"{BASE}/view?" + urllib.parse.urlencode({"filename": i["filename"], "type": i["type"], "subfolder": i["subfolder"]})).read()
            return Image.open(BytesIO(data))


def pic(entry, node=None):
    image = pixels(entry, node)
    return "none" if image is None else hashlib.md5(image.tobytes()).hexdigest()[:10]


def log_from(position):
    with LOG.open() as log:
        log.seek(position)
        return log.read()


def sample(p, model, latent, positive=("2", 0), seed=0, steps=6, at="90"):
    p[at] = {"class_type": "KSampler", "inputs": {"seed": seed, "steps": steps, "cfg": 6.0, "sampler_name": "euler", "scheduler": "normal", "denoise": 1.0, "model": model, "positive": list(positive), "negative": ["3", 0], "latent_image": latent}}
    p[at + "1"] = {"class_type": "VAEDecode", "inputs": {"samples": [at, 0], "vae": ["1", 2]}}
    p[at + "2"] = {"class_type": "PreviewImage", "inputs": {"images": [at + "1", 0]}}


def noise_sample(p, noise, width, height):
    p["80"] = {"class_type": "EmptyLatentImage", "inputs": {"width": width, "height": height, "batch_size": 1}}
    p["81"] = {"class_type": "KSamplerAdvanced //Inspire", "inputs": {"model": ["1", 0], "add_noise": True, "noise_seed": 0, "steps": 6, "cfg": 6.0, "sampler_name": "euler", "scheduler": "normal", "positive": ["2", 0], "negative": ["3", 0],
                                                                     "latent_image": ["80", 0], "start_at_step": 0, "end_at_step": 10000, "noise_mode": "CPU", "return_with_leftover_noise": False,
                                                                     "batch_seed_mode": combo("KSamplerAdvanced //Inspire", "batch_seed_mode"), "variation_seed": 0, "variation_strength": 0.0, "noise_opt": noise}}
    p["82"] = {"class_type": "VAEDecode", "inputs": {"samples": ["81", 0], "vae": ["1", 2]}}
    p["83"] = {"class_type": "PreviewImage", "inputs": {"images": ["82", 0]}}


def explorer(seed_prompt, width, height, at, mode="CPU"):
    return {at + "0": {"class_type": "EmptyLatentImage", "inputs": {"width": width, "height": height, "batch_size": 1}},
            at: {"class_type": "SeedExplorer //Inspire", "inputs": {"latent": [at + "0", 0], "seed_prompt": seed_prompt, "enable_additional": False, "additional_seed": 0, "additional_strength": 0.0, "noise_mode": mode,
                                                                   "initial_batch_seed_mode": combo("SeedExplorer //Inspire", "initial_batch_seed_mode")}}}


def seed_explorer():
    for mode in ("CPU", "GPU(=A1111)"):
        for seed_prompt in ("3", "8", "3, 8:1.0", "3, 8:0.5"):
            start = LOG.stat().st_size
            p = base(); p.update(explorer(seed_prompt, 256, 256, "5", mode)); noise_sample(p, ["5", 0], 256, 256)
            entry = run(p)
            print(f"  noise_mode {mode:<12} seed_prompt {seed_prompt!r:<12} {status(entry)} | picture {pic(entry)} | IGNORED lines in the log: {log_from(start).count('IGNORED')}")


def composite_noise():
    for mode, x, y in (("left-top", 0, 0), ("right-top", 0, 0), ("xy", 16, 0), ("left-bottom", 0, 0), ("xy", 0, 8), ("right-bottom", 0, 0), ("xy", 16, 8), ("center", 0, 0), ("xy", 8, 4)):
        p = base(); p.update(explorer("1", 384, 320, "5")); p.update(explorer("2", 256, 256, "6"))
        p["7"] = {"class_type": "CompositeNoise //Inspire", "inputs": {"destination": ["5", 0], "source": ["6", 0], "mode": mode, "x": x, "y": y}}
        noise_sample(p, ["7", 0], 384, 320)
        entry = run(p)
        print(f"  384 x 320 destination, 256 x 256 source, mode {mode:<12} x {x:<2} y {y}: {status(entry)} | picture {pic(entry)}")


def hypertile():
    def one(tile_seed, sampler_seed, tiles=True):
        p = base()
        p["4"] = {"class_type": "EmptyLatentImage", "inputs": {"width": 768, "height": 512, "batch_size": 1}}
        if tiles:
            p["5"] = {"class_type": "HyperTile //Inspire", "inputs": {"model": ["1", 0], "tile_size": 320, "swap_size": 2, "max_depth": 0, "scale_depth": False, "seed": tile_seed}}
        sample(p, ["5", 0] if tiles else ["1", 0], ["4", 0], seed=sampler_seed)
        entry = run(p)
        return f"{status(entry)} | picture {pic(entry)} | cached nodes {cached(entry)}"
    print("  no HyperTile, sampler seed 3:", one(0, 3, False))
    for sampler_seed in (3, 4, 3, 4):
        print(f"  HyperTile seed 5, sampler seed {sampler_seed}:", one(5, sampler_seed))
    print("  HyperTile seed 6, sampler seed 3:", one(6, 3))


def filled(node, given):
    inputs = {}
    for name, spec in INFO[node]["input"].get("required", {}).items():
        if name in given:
            inputs[name] = given[name]
        elif isinstance(spec[0], list):
            inputs[name] = spec[0][0]
        elif len(spec) > 1 and "default" in spec[1]:
            inputs[name] = spec[1]["default"]
        elif spec[0] == "COMBO":
            inputs[name] = spec[1]["options"][0]
        else:
            inputs[name] = ""
    return inputs


def adv_clip_message():
    print("  BNK_CLIPTextEncodeAdvanced is served:", "BNK_CLIPTextEncodeAdvanced" in INFO)
    p = base()
    p["5"] = {"class_type": "WildcardEncode //Inspire", "inputs": filled("WildcardEncode //Inspire", {"model": ["1", 0], "clip": ["1", 1], "weight_interpretation": "comfy", "wildcard_text": "a cat", "populated_text": "a cat", "mode": "fixed"})}
    p["6"] = {"class_type": "PreviewAny", "inputs": {"source": ["5", 3]}}
    print("  Wildcard Encode (Inspire), weight_interpretation comfy:", status(run(p)))
    p = {"5": {"class_type": "MakeBasicPipe //Inspire", "inputs": filled("MakeBasicPipe //Inspire", {"ckpt_name": CKPT, "positive_wildcard_text": "a cat", "negative_wildcard_text": "blurry", "positive_populated_text": "a cat",
                                                                                                    "negative_populated_text": "blurry", "wildcard_mode": "fixed", "weight_interpretation": "comfy"})},
         "6": {"class_type": "PreviewAny", "inputs": {"source": ["5", 1]}}}
    print("  Make Basic Pipe (Inspire):", status(run(p)))


def conditioning_percentage():
    for node, inputs in (("ConditioningUpscale //Inspire", {"scalar": 2}), ("ConditioningStretch //Inspire", {"resolutionX": 512, "resolutionY": 512, "newWidth": 768, "newHeight": 512})):
        for area in ("percentage", "pixels"):
            p = base()
            p["4"] = {"class_type": "EmptyLatentImage", "inputs": {"width": 512, "height": 512, "batch_size": 1}}
            if area == "percentage":
                p["5"] = {"class_type": "ConditioningSetAreaPercentage", "inputs": {"conditioning": ["2", 0], "width": 0.5, "height": 1.0, "x": 0.0, "y": 0.0, "strength": 1.0}}
            else:
                p["5"] = {"class_type": "ConditioningSetArea", "inputs": {"conditioning": ["2", 0], "width": 256, "height": 512, "x": 0, "y": 0, "strength": 1.0}}
            p["6"] = {"class_type": node, "inputs": dict(inputs, conditioning=["5", 0])}
            p["7"] = {"class_type": "PreviewAny", "inputs": {"source": ["6", 0]}}
            entry = run(p)
            shown = (text(entry, "7") or [""])[0]
            area_text = shown[shown.find("'area'"):][:60] if "'area'" in shown else "no area in the text"
            print(f"  {node}, area in {area}: {status(entry)} | {area_text}")


def lbw_bypass():
    def one(bypass, lora=True):
        p = base()
        p["4"] = {"class_type": "EmptyLatentImage", "inputs": {"width": 384, "height": 384, "batch_size": 1}}
        model = ["1", 0]
        if lora:
            p["5"] = {"class_type": "MakeLBW //Inspire", "inputs": filled("MakeLBW //Inspire", {"model": ["1", 0], "clip": ["1", 1], "lora_name": "SD1.5/cloth/EuropeanStyleDress.safetensors", "block_vector": "1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1", "bypass": bypass})}
            p["6"] = {"class_type": "ApplyLBW //Inspire", "inputs": filled("ApplyLBW //Inspire", {"model": ["1", 0], "clip": ["1", 1], "lbw_model": ["5", 0]})}
            p["7"] = {"class_type": "PreviewAny", "inputs": {"source": ["5", 1]}}
            model = ["6", 0]
        sample(p, model, ["4", 0], seed=3)
        entry = run(p)
        return f"{status(entry)} | picture {pic(entry, '902')} | populated_vector {text(entry, '7')}"
    print("  without the LoRA:", one(False, False))
    print("  bypass off:", one(False))
    print("  bypass on:", one(True))


def directories():
    root = INPUT / "t300"
    (root / "empty").mkdir(parents=True, exist_ok=True)
    (root / "nopicture").mkdir(exist_ok=True)
    (root / "nopicture" / "note.txt").write_text("no picture here")
    (root / "pictures").mkdir(exist_ok=True)
    for i, color in enumerate(((200, 30, 30), (30, 30, 200))):
        Image.new("RGB", (64, 64), color).save(root / "pictures" / f"{i}.png")
    for node in ("LoadImagesFromDir //Inspire", "LoadImageListFromDir //Inspire"):
        for name, start in (("missing", 0), ("empty", 0), ("nopicture", 0), ("pictures", 5), ("pictures", 0)):
            p = {"1": {"class_type": node, "inputs": {"directory": str(root / name), "image_load_cap": 0, "start_index": start, "load_always": False, "sort_method": combo(node, "sort_method")}},
                 "2": {"class_type": "PreviewImage", "inputs": {"images": ["1", 0]}}}
            print(f"  {node}, folder {name}, start_index {start}: {status(run(p)).replace(str(root), '<input>/t300')}")


def color_map():
    Image.new("RGB", (64, 64), (200, 30, 30)).save(INPUT / "t300-red.png")
    for min_pixels in (500, 5000):
        start = LOG.stat().st_size
        p = {"1": {"class_type": "LoadImage", "inputs": {"image": "t300-red.png"}},
             "2": {"class_type": "ColorMapToMasks //Inspire", "inputs": {"color_map": ["1", 0], "min_pixels": min_pixels, "max_count": 5}},
             "3": {"class_type": "SelectNthMask //Inspire", "inputs": {"masks": ["2", 0], "idx": 0}},
             "4": {"class_type": "MaskPreview", "inputs": {"mask": ["3", 0]}},
             "5": {"class_type": "MaskPreview", "inputs": {"mask": ["2", 0]}}}
        entry = run(p)
        sizes = {node: (pixels(entry, node).size if pixels(entry, node) else None) for node in ("4", "5")}
        print(f"  one 64 x 64 picture of one color, min_pixels {min_pixels}: {status(entry)} | Select Nth Mask gives {sizes['4']}, the node itself {sizes['5']} | warnings of the node in the log: {log_from(start).count('ColorMapToMasks')}")


def prompts_from_dir():
    def prompt(reload, label=False):
        p = {"1": {"class_type": "LoadPromptsFromDir //Inspire", "inputs": {"prompt_dir": "example", "reload": reload, "load_cap": 0, "start_index": 0}},
             "2": {"class_type": "UnzipPrompt //Inspire", "inputs": {"zipped_prompt": ["1", 0]}},
             "3": {"class_type": "PreviewAny", "inputs": {"source": ["2", 2]}},
             "4": {"class_type": "PreviewAny", "inputs": {"source": ["1", 1]}},
             "5": {"class_type": "PreviewAny", "inputs": {"source": ["1", 2]}}}
        if label:
            p["6"] = {"class_type": "LoadImageListFromDir //Inspire", "inputs": {"directory": str(INPUT / "t300" / "pictures"), "image_load_cap": 0, "start_index": 0, "load_always": False, "sort_method": combo("LoadImageListFromDir //Inspire", "sort_method")}}
            p["7"] = {"class_type": "BindImageListPromptList //Inspire", "inputs": {"images": ["6", 0], "zipped_prompts": ["1", 0], "default_positive": "", "default_negative": ""}}
            p["8"] = {"class_type": "PreviewAny", "inputs": {"source": ["7", 3]}}
            p["9"] = {"class_type": "PreviewAny", "inputs": {"source": ["7", 1]}}
        return p
    first = run(prompt(True))
    print(f"  reload on, first run: {status(first)} | count {text(first, '4')} | remaining_count {text(first, '5')} | names {len(text(first, '3') or [])}")
    second = run(prompt(True))
    print(f"  reload on, the same prompt again: {status(second)} | cached nodes {cached(second)}")
    file = Path(sys.argv[0]).resolve().parents[1] / "packs" / "comfyui-inspire-pack" / "prompts" / "example" / "prompt1.txt"
    original = file.read_bytes()
    file.write_bytes(original + b"\n")
    third = run(prompt(True))
    file.write_bytes(original)
    print(f"  reload on, after a byte was added to prompt1.txt: {status(third)} | cached nodes {cached(third)}")
    fourth = run(prompt(True, True))
    print(f"  Bind [ImageList, PromptList] with prompt_label linked: {status(fourth)} | prompt_label {[t.split('/')[-1] for t in (text(fourth, '8') or [])]} | positive texts {len(text(fourth, '9') or [])}")


def float_range():
    for step, limit in ((0.25, 3), (0.3, 100), (0.3, 5), (0.3, 4)):
        p = {"1": {"class_type": "FloatRange //Inspire", "inputs": {"start": 0.0, "stop": 1.0, "step": step, "limit": limit, "ensure_end": True}},
             "2": {"class_type": "PreviewAny", "inputs": {"source": ["1", 0]}}}
        entry = run(p)
        print(f"  0 to 1, step {step}, limit {limit}, ensure_end on: {status(entry)} | {[round(float(t), 4) for t in text(entry, '2')]}")


def random_for_list():
    def one(limit):
        p = {"1": {"class_type": "FloatRange //Inspire", "inputs": {"start": 0.0, "stop": 1.0, "step": 0.5, "limit": limit, "ensure_end": True}}}
        for at, seed in (("2", 7), ("3", 7), ("4", 8)):
            p[at] = {"class_type": "RandomGeneratorForList //Inspire", "inputs": {"signal": ["1", 0], "seed": seed}}
            p[at + "0"] = {"class_type": "PreviewAny", "inputs": {"source": [at, 1]}}
        entry = run(p)
        return status(entry), text(entry, "20"), text(entry, "30"), text(entry, "40")
    for name, limit in (("first run", 100), ("a run with another limit, so the nodes run again", 99)):
        state, a, b, c = one(limit)
        print(f"  {name}: {state} | seed 7: {a} | another node with seed 7: {b} | seed 8: {c}")


def get(path):
    try:
        with urllib.request.urlopen(BASE + path) as response:
            return response.status, response.read().decode()
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode()


def post(path, body):
    try:
        with urllib.request.urlopen(urllib.request.Request(BASE + path, data=body.encode())) as response:
            return response.status, response.read().decode()
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode()


def backend_cache():
    get("/inspire/cache/clear")
    start = LOG.stat().st_size
    p = {"1": {"class_type": "FloatRange //Inspire", "inputs": {"start": 0.0, "stop": 1.0, "step": 0.5, "limit": 100, "ensure_end": True}},
         "2": {"class_type": "CacheBackendDataList //Inspire", "inputs": {"key": "*", "tag": "text", "data": ["1", 0]}},
         "3": {"class_type": "PreviewAny", "inputs": {"source": ["2", 0]}},
         "4": {"class_type": "CacheBackendDataList //Inspire", "inputs": {"key": "numbers", "tag": "text", "data": ["1", 0]}},
         "5": {"class_type": "PreviewAny", "inputs": {"source": ["4", 0]}}}
    entry = run(p)
    print(f"  Cache Backend Data List with key *: {status(entry)} | data opt {text(entry, '3')} | with key numbers {text(entry, '5')}")
    print("    log:", [l.split('] ', 1)[-1] for l in log_from(start).split('\n') if 'reserved' in l])
    listing = get("/inspire/cache/list")[1]
    print("    cache list:", listing.replace("\n", " / "))
    code, body = post("/inspire/cache/settings", listing.rstrip("\n") + "\n\nfruit: 2\n")
    print(f"  Save Settings with an empty line before `fruit: 2`: {code} {body!r}")
    print("    cache list:", get("/inspire/cache/list")[1].replace("\n", " / "))
    entry = run({"1": {"class_type": "RemoveBackendData //Inspire", "inputs": {"key": "*"}}, "2": {"class_type": "PreviewAny", "inputs": {"source": ["1", 0]}}})
    print(f"  Remove Backend Data with *: {status(entry)}")
    print("    cache list:", get("/inspire/cache/list")[1].replace("\n", " / "))
    entry = run({"1": {"class_type": "FloatRange //Inspire", "inputs": {"start": 0.0, "stop": 1.0, "step": 1.0, "limit": 100, "ensure_end": True}},
                 "2": {"class_type": "CacheBackendData //Inspire", "inputs": {"key": "a+b & c", "tag": "text", "data": ["1", 0]}}, "3": {"class_type": "PreviewAny", "inputs": {"source": ["2", 0]}},
                 "4": {"class_type": "CacheBackendData //Inspire", "inputs": {"key": "a b", "tag": "text", "data": ["1", 0]}}, "5": {"class_type": "PreviewAny", "inputs": {"source": ["4", 0]}}})
    print(f"  keys `a+b & c` and `a b` cached: {status(entry)} | {get('/inspire/cache/list')[1].split('----')[0].strip().replace(chr(10), ' / ')}")
    print("    remove `a+b & c`, the key encoded as the page now sends it:", get("/inspire/cache/remove?key=" + urllib.parse.quote("a+b & c", safe=""))[0], "| left:", get("/inspire/cache/list")[1].split("----")[0].strip().replace("\n", " / "))
    get("/inspire/cache/clear")


def ipadapter_pipe():
    p = base()
    p["4"] = {"class_type": "IPAdapterModelLoader", "inputs": {"ipadapter_file": "ip-adapter-plus_sd15.safetensors"}}
    p["5"] = {"class_type": "ToIPAdapterPipe //Inspire", "inputs": {"ipadapter": ["4", 0], "model": ["1", 0]}}
    p["6"] = {"class_type": "FromIPAdapterPipe //Inspire", "inputs": {"ipadapter_pipe": ["5", 0]}}
    p["7"] = {"class_type": "PreviewAny", "inputs": {"source": ["6", 2]}}
    entry = run(p)
    print(f"  ToIPAdapterPipe without clip_vision: {status(entry)} | clip_vision of FromIPAdapterPipe {text(entry, '7')}")


def depth_mask():
    Image.new("RGB", (64, 64), (255, 0, 0)).save(INPUT / "t300-pure-red.png")
    for spec in ("#FF0000:1.0", "#ff0000:1.0", " #FF0000:1.0", "red:1.0"):
        p = {"1": {"class_type": "LoadImage", "inputs": {"image": "t300-pure-red.png"}},
             "2": {"class_type": "ColorMaskToDepthMask //Inspire", "inputs": {"color_mask": ["1", 0], "spec": spec, "base_value": 0.0, "dilation": 0, "flatten_method": combo("ColorMaskToDepthMask //Inspire", "flatten_method")}},
             "3": {"class_type": "MaskPreview", "inputs": {"mask": ["2", 0]}}}
        entry = run(p)
        image = pixels(entry)
        print(f"  a red picture, spec {spec!r}: {status(entry)} | the mask is {'white' if image and image.convert('L').getextrema()[0] > 250 else 'black' if image and image.convert('L').getextrema()[1] < 5 else image and image.convert('L').getextrema()}")


def mediapipe_hook():
    for hook in (False, True):
        p = {"1": {"class_type": "LoadImage", "inputs": {"image": "sam-two-people.png"}},
             "2": {"class_type": "MediaPipeFaceMeshDetectorProvider //Inspire", "inputs": filled("MediaPipeFaceMeshDetectorProvider //Inspire", {})},
             "3": {"class_type": "BboxDetectorSEGS", "inputs": {"threshold": 0.5, "dilation": 0, "crop_factor": 3.0, "drop_size": 10, "labels": "all", "bbox_detector": ["2", 0], "image": ["1", 0]}},
             "4": {"class_type": "PreviewAny", "inputs": {"source": ["3", 0]}}}
        if hook:
            p["5"] = {"class_type": "CropRegionEqualMarginDetailerHookProvider", "inputs": {}}
            p["3"]["inputs"]["detailer_hook"] = ["5", 0]
        entry = run(p)
        shown = (text(entry, "4") or [""])[0]
        print(f"  BBOX Detector (SEGS) with the MediaPipe FaceMesh detector, detailer_hook {'linked' if hook else 'not linked'}: {status(entry)} | {shown[:400]}")


TESTS = {"seed_explorer": seed_explorer, "composite_noise": composite_noise, "hypertile": hypertile, "adv_clip_message": adv_clip_message, "conditioning_percentage": conditioning_percentage, "lbw_bypass": lbw_bypass,
         "directories": directories, "color_map": color_map, "prompts_from_dir": prompts_from_dir, "float_range": float_range, "random_for_list": random_for_list, "backend_cache": backend_cache,
         "ipadapter_pipe": ipadapter_pipe, "depth_mask": depth_mask, "mediapipe_hook": mediapipe_hook}
for name, test in TESTS.items():
    if not ONLY or name in ONLY:
        print(f"## {name}", flush=True)
        try:
            test()
        except Exception as error:
            print("  SCRIPT ERROR:", repr(error)[:300])
        sys.stdout.flush()
