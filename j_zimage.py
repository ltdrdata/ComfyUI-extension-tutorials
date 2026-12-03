"""j_zimage: a Z-Image LoRA with a block weight for each of its 30 layers."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tutlib import build

LORA = "z_image_turbo_childrens_drawings.safetensors"
ROWS = [("no LoRA", None), ("ZIMAGE-ALL: every layer", "ZIMAGE-ALL"), ("ZIMAGE-1to10: layers 0 to 9", "ZIMAGE-1to10"), ("ZIMAGE-11to20: layers 10 to 19", "ZIMAGE-11to20"), ("ZIMAGE-21to30: layers 20 to 29", "ZIMAGE-21to30")]
PROMPT = {
    "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "z_image_turbo_bf16.safetensors", "weight_dtype": "default"}},
    "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_4b.safetensors", "type": "lumina2", "device": "default"}},
    "3": {"class_type": "VAELoader", "inputs": {"vae_name": "ae.safetensors"}},
    "4": {"class_type": "ModelSamplingAuraFlow", "inputs": {"shift": 3.0, "model": ["1", 0]}},
    "5": {"class_type": "CLIPTextEncode", "inputs": {"text": "A red fox sitting in a forest clearing, with a small wooden cabin behind it.", "clip": ["2", 0]}},
    "6": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["5", 0]}},
    "7": {"class_type": "EmptySD3LatentImage", "inputs": {"width": 1024, "height": 1024, "batch_size": 1}},
    "8": {"class_type": "LoraBlockInfo //Inspire", "inputs": {"model": ["4", 0], "clip": ["2", 0], "lora_name": LORA, "block_info": ""}},
}
POSITIONS = {"1": (0, 0), "2": (0, 170), "3": (0, 370), "4": (420, 0), "5": (420, 150), "6": (420, 400), "7": (420, 500), "8": (0, 700)}
SIZES = {"1": (340, 106), "2": (340, 130), "3": (340, 58), "4": (340, 58), "5": (340, 190), "6": (340, 26), "7": (340, 106), "8": (760, 900)}
for row, (title, preset) in enumerate(ROWS):
    y, base = row * 480, 10 * (row + 1)
    model = ["4", 0]
    if preset:
        PROMPT[str(base)] = {"class_type": "LoraLoaderBlockWeight //Inspire", "inputs": {"model": ["4", 0], "clip": ["2", 0], "category_filter": "All", "lora_name": LORA, "strength_model": 1.0, "strength_clip": 1.0,
                                                                                         "inverse": False, "seed": 0, "A": 4.0, "B": 1.0, "preset": "Preset", "block_vector": preset, "bypass": False}}
        POSITIONS[str(base)], SIZES[str(base)] = (860, y), (360, 420)
        model = [str(base), 0]
    PROMPT[str(base + 1)] = {"class_type": "KSampler", "inputs": {"seed": 264, "steps": 8, "cfg": 1.0, "sampler_name": "res_multistep", "scheduler": "simple", "denoise": 1.0,
                                                                  "model": model, "positive": ["5", 0], "negative": ["6", 0], "latent_image": ["7", 0]}}
    PROMPT[str(base + 2)] = {"class_type": "VAEDecode", "inputs": {"samples": [str(base + 1), 0], "vae": ["3", 0]}}
    PROMPT[str(base + 3)] = {"class_type": "PreviewImage", "inputs": {"images": [str(base + 2), 0]}, "_meta": {"title": title}}
    POSITIONS[str(base + 1)], POSITIONS[str(base + 2)], POSITIONS[str(base + 3)] = (1280, y), (1640, y), (1900, y)
    SIZES[str(base + 1)], SIZES[str(base + 2)], SIZES[str(base + 3)] = (300, 262), (200, 46), (420, 440)


def run(ui, proof):
    build(ui, proof, "lbw-zimage", PROMPT, POSITIONS, SIZES)
