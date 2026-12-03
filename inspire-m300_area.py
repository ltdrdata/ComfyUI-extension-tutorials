"""m300_area.py <base-url>: the area of a conditioning after Conditioning Upscale (Inspire) and Conditioning Stretch (Inspire), for an area in percentages and one in pixels."""
import json
import re
import sys
import time
import urllib.request

BASE = sys.argv[1].rstrip("/")
for node, inputs in (("ConditioningUpscale //Inspire", {"scalar": 2}), ("ConditioningStretch //Inspire", {"resolutionX": 512, "resolutionY": 512, "newWidth": 768, "newHeight": 512})):
    for kind, area in (("percentage", {"class_type": "ConditioningSetAreaPercentage", "inputs": {"conditioning": ["2", 0], "width": 0.5, "height": 1.0, "x": 0.0, "y": 0.0, "strength": 1.0}}),
                       ("pixels", {"class_type": "ConditioningSetArea", "inputs": {"conditioning": ["2", 0], "width": 256, "height": 512, "x": 0, "y": 0, "strength": 1.0}})):
        p = {"1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "SD1.5/epicrealism_naturalSinRC1VAE.safetensors"}},
             "2": {"class_type": "CLIPTextEncode", "inputs": {"text": "a red apple", "clip": ["1", 1]}},
             "5": area, "6": {"class_type": node, "inputs": dict(inputs, conditioning=["5", 0])},
             "7": {"class_type": "PreviewAny", "inputs": {"source": ["5", 0]}}, "8": {"class_type": "PreviewAny", "inputs": {"source": ["6", 0]}}}
        prompt_id = json.load(urllib.request.urlopen(urllib.request.Request(BASE + "/prompt", data=json.dumps({"prompt": p}).encode(), headers={"Content-Type": "application/json"})))["prompt_id"]
        while True:
            history = json.load(urllib.request.urlopen(f"{BASE}/history/{prompt_id}"))
            if prompt_id in history:
                break
            time.sleep(0.5)
        entry = history[prompt_id]
        find = lambda at: re.findall(r"'area': (\([^)]*\))", entry["outputs"].get(at, {}).get("text", [""])[0])
        errors = [m[1]["exception_message"].strip()[:120] for m in entry["status"]["messages"] if m[0] == "execution_error"]
        print(f"{node}, area in {kind}: {entry['status']['status_str']} {errors or ''} | area before {find('7')} | after {find('8')}")
