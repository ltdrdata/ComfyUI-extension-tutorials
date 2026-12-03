"""m300_progress.py <base-url>: KSampler Advanced Progress (Inspire) with a model of 16 latent channels (Z-Image) on the Empty Latent Image of ComfyUI, omit_start_latent off."""
import json
import sys
import time
import urllib.request

BASE = sys.argv[1].rstrip("/")
p = {"1": {"class_type": "UNETLoader", "inputs": {"unet_name": "z_image_turbo_bf16.safetensors", "weight_dtype": "default"}},
     "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_4b.safetensors", "type": "lumina2", "device": "default"}},
     "3": {"class_type": "VAELoader", "inputs": {"vae_name": "ae.safetensors"}},
     "4": {"class_type": "ModelSamplingAuraFlow", "inputs": {"shift": 3.0, "model": ["1", 0]}},
     "5": {"class_type": "CLIPTextEncode", "inputs": {"text": "A red fox sitting in a forest clearing.", "clip": ["2", 0]}},
     "6": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["5", 0]}},
     "7": {"class_type": "EmptyLatentImage", "inputs": {"width": 512, "height": 512, "batch_size": 1}},
     "8": {"class_type": "KSamplerAdvancedProgress //Inspire", "inputs": {"model": ["4", 0], "add_noise": True, "noise_seed": 3, "steps": 4, "cfg": 1.0, "sampler_name": "res_multistep", "scheduler": "simple", "positive": ["5", 0], "negative": ["6", 0],
                                                                         "latent_image": ["7", 0], "start_at_step": 0, "end_at_step": 10000, "noise_mode": "CPU", "return_with_leftover_noise": False, "interval": 1,
                                                                         "omit_start_latent": False, "omit_final_latent": False}},
     "9": {"class_type": "VAEDecode", "inputs": {"samples": ["8", 1], "vae": ["3", 0]}},
     "10": {"class_type": "PreviewImage", "inputs": {"images": ["9", 0]}}}
prompt_id = json.load(urllib.request.urlopen(urllib.request.Request(BASE + "/prompt", data=json.dumps({"prompt": p}).encode(), headers={"Content-Type": "application/json"})))["prompt_id"]
while True:
    history = json.load(urllib.request.urlopen(f"{BASE}/history/{prompt_id}"))
    if prompt_id in history:
        break
    time.sleep(1)
entry = history[prompt_id]
line = entry["status"]["status_str"]
for message in entry["status"]["messages"]:
    if message[0] == "execution_error":
        line += f" in {message[1]['node_type']}: {message[1]['exception_message'].strip()[:300]}"
print(f"Z-Image, Empty Latent Image of ComfyUI, omit_start_latent off, 4 steps, interval 1: {line} | pictures of progress_latent: {sum(len(o.get('images', [])) for o in entry['outputs'].values())}")
