"""m300_cpu.py <base-url>: on a server without CUDA, whether the noise of GPU(=A1111) follows the seed. KSampler (inspire), SD1.5, 256 x 256, 2 steps."""
import hashlib
import json
import sys
import time
import urllib.parse
import urllib.request
from io import BytesIO

from PIL import Image

BASE = sys.argv[1].rstrip("/")
stats = json.load(urllib.request.urlopen(BASE + "/system_stats"))
print("devices of the server:", [(d["name"], d["type"]) for d in stats["devices"]])
for mode in ("GPU(=A1111)", "CPU"):
    for seed in (3, 4, 3, 4):
        p = {"1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "SD1.5/epicrealism_naturalSinRC1VAE.safetensors"}},
             "2": {"class_type": "CLIPTextEncode", "inputs": {"text": "photo of a red apple on a wooden table", "clip": ["1", 1]}},
             "3": {"class_type": "CLIPTextEncode", "inputs": {"text": "blurry", "clip": ["1", 1]}},
             "4": {"class_type": "EmptyLatentImage", "inputs": {"width": 256, "height": 256, "batch_size": 1}},
             "5": {"class_type": "KSampler //Inspire", "inputs": {"model": ["1", 0], "seed": seed, "steps": 2, "cfg": 6.0, "sampler_name": "euler", "scheduler": "normal", "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["4", 0],
                                                                 "denoise": 1.0, "noise_mode": mode, "batch_seed_mode": "comfy", "variation_seed": 0, "variation_strength": 0.0}},
             "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
             "7": {"class_type": "PreviewImage", "inputs": {"images": ["6", 0]}}}
        prompt_id = json.load(urllib.request.urlopen(urllib.request.Request(BASE + "/prompt", data=json.dumps({"prompt": p}).encode(), headers={"Content-Type": "application/json"})))["prompt_id"]
        while True:
            history = json.load(urllib.request.urlopen(f"{BASE}/history/{prompt_id}"))
            if prompt_id in history:
                break
            time.sleep(1)
        entry = history[prompt_id]
        digest = "none"
        for output in entry["outputs"].values():
            for i in output.get("images", []):
                data = urllib.request.urlopen(f"{BASE}/view?" + urllib.parse.urlencode({"filename": i["filename"], "type": i["type"], "subfolder": i["subfolder"]})).read()
                digest = hashlib.md5(Image.open(BytesIO(data)).tobytes()).hexdigest()[:10]
        print(f"noise_mode {mode:<12} seed {seed}: {entry['status']['status_str']} | picture {digest}", flush=True)
