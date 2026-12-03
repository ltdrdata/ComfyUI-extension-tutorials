"""j_sampling: the example of SamplingSizeDetailerHookProvider. Two detectors with the hook, one DetailerDebug (SEGS)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_e2e_preview_bridge import choose
from tutlib import build

PROMPT = {
    "1": {"class_type": "LoadImage", "inputs": {"image": "sam-two-people.png"}},
    "15": {"class_type": "UltralyticsDetectorProvider", "inputs": {"model_name": "bbox/face_yolov8m.pt"}},
    "3": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "SD1.5/epicrealism_naturalSinRC1VAE.safetensors"}},
    "4": {"class_type": "CLIPTextEncode", "inputs": {"text": "photo of a man and a woman walking on a park path, detailed face, detailed skin", "clip": ["3", 1]}},
    "5": {"class_type": "CLIPTextEncode", "inputs": {"text": "blurry, lowres, deformed, cartoon, painting", "clip": ["3", 1]}},
    "6": {"class_type": "SamplingSizeDetailerHookProvider", "inputs": {"resolutions": "1024x1024"}, "_meta": {"title": "SamplingSizeDetailerHookProvider: the SD1.5 preset"}},
    "7": {"class_type": "DetailerAdvancedOptionsHook", "inputs": {"return_by_cycle_step": False, "vae_encode_mode": "inherit", "vae_decode_mode": "inherit", "vae_tile_size": 512, "vae_tile_overlap": 64, "return_upscaled_crops": True},
          "_meta": {"title": "Detailer Advanced Options Hook: crops at the sampled size"}},
    "8": {"class_type": "DetailerHookCombine", "inputs": {"hook1": ["6", 0], "hook2": ["7", 0]}},
    "16": {"class_type": "BboxDetectorSEGS", "inputs": {"threshold": 0.5, "dilation": 10, "crop_factor": 3.0, "drop_size": 10, "labels": "all", "bbox_detector": ["15", 0], "image": ["1", 0], "detailer_hook": ["6", 0]},
           "_meta": {"title": "BBOX Detector (SEGS): crop_factor 3, the hook"}},
    "10": {"class_type": "SEGSPreview", "inputs": {"alpha_mode": True, "min_alpha": 0.4, "segs": ["16", 0], "fallback_image_opt": ["1", 0]}, "_meta": {"title": "the crop regions"}},
    "11": {"class_type": "DetailerForEachDebug", "inputs": {"guide_size": 512.0, "guide_size_for": True, "max_size": 1024.0, "seed": 3, "steps": 25, "cfg": 6.0, "sampler_name": "dpmpp_2m", "scheduler": "karras", "denoise": 0.4,
                                                              "feather": 5, "noise_mask": True, "force_inpaint": True, "wildcard": "[ASC]photo of a man walking on a park path, detailed face, detailed skin[SEP]photo of a woman walking on a park path, detailed face, detailed skin", "cycle": 1, "inpaint_model": False, "noise_mask_feather": 20, "tiled_encode": False, "tiled_decode": False,
                                                              "image": ["1", 0], "segs": ["16", 0], "model": ["3", 0], "clip": ["3", 1], "vae": ["3", 2], "positive": ["4", 0], "negative": ["5", 0], "detailer_hook": ["8", 0]},
           "_meta": {"title": "DetailerDebug (SEGS): each crop at its listed resolution"}},
    "13": {"class_type": "PreviewImage", "inputs": {"images": ["11", 2]}, "_meta": {"title": "cropped_refined: each crop at the size it was sampled at"}},
    "14": {"class_type": "PreviewImage", "inputs": {"images": ["11", 0]}, "_meta": {"title": "the result"}},
}
POSITIONS = {"1": (0, 0), "15": (0, 480), "3": (0, 620), "4": (0, 780), "5": (0, 990), "6": (450, 0), "7": (450, 320),
             "16": (1090, 0), "8": (1090, 360), "10": (1687, 0), "11": (1090, 470), "13": (2330, 0), "14": (1687, 540)}
SIZES = {"1": (360, 420), "2": (360, 78), "15": (360, 78), "3": (360, 98), "4": (360, 150), "5": (360, 110), "6": (500, 260), "7": (550, 178), "9": (507, 300), "16": (507, 300), "17": (320, 66), "8": (320, 46),
         "10": (560, 480), "11": (507, 720), "13": (860, 480), "14": (1100, 700)}


def run(ui, proof):
    def pick(ui):
        choose(ui, "6", "preset", "SD1.5")
    build(ui, proof, "hooks-sampling-size", PROMPT, POSITIONS, SIZES, pick)
