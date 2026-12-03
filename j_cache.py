"""j_cache: a sampler, Cache Bridge (Inspire) and a preview."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tutlib import build

PROMPT = {
    "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "SD1.5/epicrealism_naturalSinRC1VAE.safetensors"}},
    "2": {"class_type": "CLIPTextEncode", "inputs": {"text": "photo of a white lighthouse on a rocky cliff at sunset, waves, dramatic sky, detailed", "clip": ["1", 1]}},
    "3": {"class_type": "CLIPTextEncode", "inputs": {"text": "blurry, lowres, deformed, cartoon, painting", "clip": ["1", 1]}},
    "4": {"class_type": "EmptyLatentImage", "inputs": {"width": 768, "height": 512, "batch_size": 1}},
    "5": {"class_type": "KSampler", "inputs": {"seed": 1, "steps": 20, "cfg": 6.0, "sampler_name": "dpmpp_2m", "scheduler": "karras", "denoise": 1.0, "model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["4", 0]}},
    "6": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}},
    "7": {"class_type": "CacheBridge //Inspire", "inputs": {"key": "lighthouse", "tag": "image", "trigger": False, "data": ["6", 0]}},
    "8": {"class_type": "PreviewImage", "inputs": {"images": ["7", 0]}, "_meta": {"title": "the picture that Cache Bridge gives"}},
}
POSITIONS = {"1": (0, 0), "2": (0, 160), "3": (0, 350), "4": (0, 510), "5": (380, 0), "6": (740, 0), "7": (740, 110), "8": (1120, 0)}
SIZES = {"1": (320, 98), "2": (320, 130), "3": (320, 100), "4": (320, 106), "5": (300, 262), "6": (320, 46), "7": (320, 130), "8": (520, 420)}


def run(ui, proof):
    build(ui, proof, "cache-bridge", PROMPT, POSITIONS, SIZES)
