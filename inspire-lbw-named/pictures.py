"""Pictures of named-weight lines of LoRA Loader (Block Weight), from a running ComfyUI.

    python pictures.py <base-url> <out-dir> <family> [lines]        family: sd15 or a name of TABLE; lines: only the first so many
    python pictures.py <base-url> <out-dir> <family> pilot          two pictures only, without the LoRA and with all of it: is the LoRA to be seen at all?
    python pictures.py <base-url> <out-dir> <family> again          the whole LoRA three times through Load LoRA of the core with the node bypassed, and three times through the node:
                                                                    does the same model give the same picture twice?
    python pictures.py <base-url> <out-dir> <family> candidates     for each row "LoRA file<tab>prompt" of <out-dir>/<family>/candidates.txt: the model without the LoRA and with all of it
    python pictures.py <base-url> <out-dir> <family> probe          the model without the LoRA on each prompt of <out-dir>/<family>/probe.txt: what does the base model do with a prompt?

For each line of the family: one picture with the line as block_vector, and one with the populated_vector the node
returned for it given back as block_vector. The two must have the same pixels: the line weights the model as the
vector it shows. Everything but block_vector is the same in all pictures of a family. Pixels are compared exactly.
In klein4b and anima the prompt is encoded by the text encoder as loaded, before the LoRA node, so it is encoded once.
Writes pictures/, a sheet, record.json and pictures.md into <out-dir>/<family>.
"""
import hashlib
import io
import json
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
import soundfile
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import catalog
import sound_compare

BASE, FAMILY = sys.argv[1].rstrip("/"), sys.argv[3]
OUT = Path(sys.argv[2]) / FAMILY
(OUT / "pictures").mkdir(parents=True, exist_ok=True)
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 14)


NONE = "(the node bypassed)"


def lbw(lora, vector, model, clip):
    return {"class_type": "LoraLoaderBlockWeight //Inspire", "inputs": {
        "category_filter": "All", "lora_name": lora, "strength_model": 1.0, "strength_clip": 1.0, "inverse": False, "seed": 0, "A": 4.0, "B": 1.0,
        "preset": "Preset", "block_vector": "1" + vector[len(NONE):] if vector.startswith(NONE) else vector, "bypass": vector.startswith(NONE), "model": model, "clip": clip}}


def prompts(nodes):
    """The positive and the negative prompt of a graph, read back from the sampler."""
    def text(link):
        node, inputs = nodes[link[0]]["class_type"], nodes[link[0]]["inputs"]
        if node == "ConditioningZeroOut":
            return "(the positive prompt, zeroed)"
        if "text" in inputs:
            return inputs["text"]
        if "prompt" in inputs:
            return inputs["prompt"] if link[1] == 0 else inputs.get("negative_prompt", "")
        if "tags" in inputs:
            return inputs["tags"]
        return text(inputs["conditioning"] if "conditioning" in inputs else inputs["negative" if link[1] else "positive"])
    inputs = nodes["12"]["inputs"]
    inputs = nodes[inputs["guider"][0]]["inputs"] if "guider" in inputs else inputs
    return text(inputs["positive"] if "positive" in inputs else inputs["conditioning"]), text(inputs["negative"]) if "negative" in inputs else "(none: one prediction a step)"


def sd15(vector):
    return {"1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "SD1.5/V07_v07.safetensors"}},
            "2": {"class_type": "CLIPTextEncode", "inputs": {"text": "(worst quality:1.4), (nsfw, nude, topless:1.4), cleavage, closeup", "clip": ["1", 1]}},
            "3": {"class_type": "EmptyLatentImage", "inputs": {"width": 560, "height": 864, "batch_size": 1}},
            "5": lbw("SD1.5/person/aliceInWonderlandDisney_v10.safetensors", vector, ["1", 0], ["1", 1]),
            "11": {"class_type": "CLIPTextEncode", "inputs": {"text": "(best quality:1.2), 1girl, solo, standing in a street market, looking at viewer, upper body", "clip": ["5", 1]}},
            "12": {"class_type": "KSampler", "inputs": {"seed": 123, "steps": 30, "cfg": 6.0, "sampler_name": "dpmpp_2m_sde", "scheduler": "karras", "denoise": 1.0,
                                                        "model": ["5", 0], "positive": ["11", 0], "negative": ["2", 0], "latent_image": ["3", 0]}},
            "13": {"class_type": "VAEDecode", "inputs": {"samples": ["12", 0], "vae": ["1", 2]}},
            "14": {"class_type": "PreviewImage", "inputs": {"images": ["13", 0]}},
            "15": {"class_type": "PreviewAny", "inputs": {"source": ["5", 2]}}}


def graph(spec, vector):
    """A text-to-image prompt from a table entry: the loaders, the LoRA node, the model patches after it, the two prompts, one KSampler."""
    nodes = {}
    if "checkpoint" in spec:
        nodes["1"] = {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": spec["checkpoint"]}}
        model, clip, vae = ["1", 0], ["1", 1], ["1", 2]
    else:
        nodes["1"] = {"class_type": spec["unet"][0], "inputs": spec["unet"][1]}
        nodes["2"] = {"class_type": spec["clip"][0], "inputs": spec["clip"][1]}
        if "vae of the checkpoint" in spec:
            nodes["3"] = {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": spec["vae of the checkpoint"]}}
        else:
            nodes["3"] = {"class_type": "VAELoader", "inputs": {"vae_name": spec["vae"]}}
        model, clip, vae = ["1", 0], ["2", 0], ["3", 2 if "vae of the checkpoint" in spec else 0]
    nodes["4"] = {"class_type": spec["latent"][0], "inputs": {**spec["latent"][1], **({"vae": vae} if spec.get("latent takes the VAE") else {})}}
    for number, (file, strength) in enumerate(spec.get("loras before", []), 40):
        # a LoRA the model needs to sample in few steps: loaded whole, before the node under test
        nodes[str(number)] = {"class_type": "LoraLoaderModelOnly", "inputs": {"model": model, "lora_name": file, "strength_model": strength}}
        model = [str(number), 0]
    nodes["5"] = lbw(spec["lora"], vector, model, clip)
    model = ["5", 0]
    for number, (kind, inputs) in enumerate(spec.get("patches", []), 20):
        nodes[str(number)] = {"class_type": kind, "inputs": {**inputs, "model": model}}
        model = [str(number), 0]
    text_clip = ["5", 1] if spec.get("clip through the LoRA") else clip
    positive, negative, latent = ["6", 0], ["7", 0], ["4", 0]
    if "encoder" in spec:
        # a model with its own text node: it gives the positive and the negative prompt, and for some models the latent
        if spec.get("sound"):
            nodes["6"] = {"class_type": spec["encoder"][0], "inputs": {**spec["encoder"][1], "clip": text_clip, "tags": spec["positive"]}}
            nodes["7"] = {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["6", 0]}}
        else:
            nodes["6"] = {"class_type": spec["encoder"][0], "inputs": {**spec["encoder"][1], "clip": text_clip, "prompt": spec["positive"],
                                                                      **({} if spec.get("no negative prompt") else {"negative_prompt": spec.get("negative") or ""}),
                                                                      **({"vae": vae} if spec.get("encoder takes the VAE") else {})}}
            negative = ["6", 1]
        if spec.get("latent from the encoder"):
            del nodes["4"]
            latent = ["6", 1 if spec.get("no negative prompt") else 2]
    else:
        nodes["6"] = {"class_type": "CLIPTextEncode", "inputs": {"text": spec["positive"], "clip": text_clip}}
        if spec.get("negative") is None:
            nodes["7"] = {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["6", 0]}}
        else:
            nodes["7"] = {"class_type": "CLIPTextEncode", "inputs": {"text": spec["negative"], "clip": text_clip}}
    if "guidance" in spec:
        nodes["8"] = {"class_type": "FluxGuidance", "inputs": {"conditioning": positive, "guidance": spec["guidance"]}}
        positive = ["8", 0]
    if "conditioning" in spec:
        nodes["9"] = {"class_type": spec["conditioning"][0], "inputs": {**spec["conditioning"][1], "positive": positive, "negative": negative}}
        positive, negative = ["9", 0], ["9", 1]
    if "sound latent" in spec:
        # a model of picture and sound: an empty sound latent goes in beside the picture latent, and only the picture comes out
        nodes["50"] = {"class_type": "VAELoader", "inputs": {"vae_name": spec["sound vae"]}}
        nodes["51"] = {"class_type": spec["sound latent"][0], "inputs": {**spec["sound latent"][1], "audio_vae": ["50", 0]}}
        nodes["52"] = {"class_type": "LTXVConcatAVLatent", "inputs": {"video_latent": latent, "audio_latent": ["51", 0]}}
        latent = ["52", 0]
    steps, cfg, sampler, scheduler = spec["sampler"]
    if isinstance(scheduler, tuple):
        # a model with a scheduler node of its own, and for some the unconditional prediction from a second model
        if "negative model" in spec:
            nodes["30"] = {"class_type": "UNETLoader", "inputs": {"unet_name": spec["negative model"], "weight_dtype": "default"}}
            nodes["31"] = {"class_type": "DualModelGuider", "inputs": {"model": model, "positive": positive, "cfg": cfg, "model_negative": ["30", 0], "negative": negative}}
        elif spec.get("no negative prompt"):
            nodes["31"] = {"class_type": "BasicGuider", "inputs": {"model": model, "conditioning": positive}}
        else:
            nodes["31"] = {"class_type": "CFGGuider", "inputs": {"model": model, "positive": positive, "negative": negative, "cfg": cfg}}
        nodes["32"] = {"class_type": "KSamplerSelect", "inputs": {"sampler_name": sampler}}
        nodes["33"] = {"class_type": scheduler[0], "inputs": {**scheduler[1], **({"steps": steps} if steps else {}), **({"model": model} if scheduler[0] == "BasicScheduler" else {})}}
        nodes["34"] = {"class_type": "RandomNoise", "inputs": {"noise_seed": 123}}
        nodes["12"] = {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["34", 0], "guider": ["31", 0], "sampler": ["32", 0], "sigmas": ["33", 0], "latent_image": latent}}
    else:
        nodes["12"] = {"class_type": "KSampler", "inputs": {"seed": 123, "steps": steps, "cfg": cfg, "sampler_name": sampler, "scheduler": scheduler, "denoise": 1.0,
                                                            "model": model, "positive": positive, "negative": negative, "latent_image": latent}}
    samples = ["12", 0]
    if "sound latent" in spec:
        nodes["53"] = {"class_type": "LTXVSeparateAVLatent", "inputs": {"av_latent": samples}}
        samples = ["53", 0]
    if spec.get("sound"):
        nodes["13"] = {"class_type": "VAEDecodeAudio", "inputs": {"samples": samples, "vae": vae}}
        nodes["14"] = {"class_type": "SaveAudio", "inputs": {"audio": ["13", 0], "filename_prefix": "audio/lbw"}}
    else:
        nodes["13"] = {"class_type": "VAEDecode", "inputs": {"samples": samples, "vae": vae}}
        nodes["14"] = {"class_type": "PreviewImage", "inputs": {"images": ["13", 0]}}
    nodes["15"] = {"class_type": "PreviewAny", "inputs": {"source": ["5", 2]}}
    return nodes


WHOLE, HALVES = ("whole LoRA", "%default=1"), [("front half of the model", "%default=0, base=1, all1of2=1"), ("back half of the model", "%default=0, base=1, all2of2=1"),
                                               ("the preset ALL-BACK-HALF", "ALL-BACK-HALF"), ("weaker toward the end", "%all=~[1,0.5,0]")]
# the lines of a family follow the roles its model has
LINES_BY_BODY = {
    "unet": [WHOLE, ("blocks off, text encoder on", "%default=0, base=1")] + HALVES + [
        ("IN blocks only: the preset IN-ALL", "IN-ALL"), ("OUT blocks only", "%default=0, base=1, out=1"), ("MID halved", "%mid=0.5"),
        ("cross attention off", "%all.cross=0"), ("self attention off", "%all.self=0")],
    "double and single": [WHOLE, ("LoRA off", "%default=0")] + HALVES + [
        ("two-stream blocks only", "%default=0, base=1, double=1"), ("one-stream blocks only: the preset SINGLE-ALL", "SINGLE-ALL"),
        ("text side of the two-stream blocks off", "%double.text=0"), ("image side of the two-stream blocks off", "%double.image=0"),
        ("first third of the two-stream blocks", "%default=0, base=1, double1of3=1")],
    "double": [WHOLE, ("LoRA off", "%default=0")] + HALVES + [
        ("first third", "%default=0, base=1, double1of3=1"), ("last third", "%default=0, base=1, double3of3=1"),
        ("text side off", "%double.text=0"), ("image side off", "%double.image=0")],
    "single with cross attention": [WHOLE, ("LoRA off", "%default=0")] + HALVES + [
        ("middle third", "%default=0, base=1, all2of3=1"), ("cross attention off", "%all.cross=0"), ("self attention off", "%all.self=0"), ("feed-forward off", "%all.ff=0")],
    "single": [WHOLE, ("LoRA off", "%default=0")] + HALVES + [
        ("first third", "%default=0, base=1, single1of3=1"), ("middle third", "%default=0, base=1, all2of3=1"), ("feed-forward off", "%all.ff=0")],
}
SCENE = "a lighthouse on a rocky coast at dusk, fishing boats in the harbor, seagulls in the sky"
WHERE = "standing on a pier at dusk, a lighthouse and fishing boats behind, upper body, looking at the viewer"
# Ideogram 4.0 is trained on captions in JSON, and its weights hold a filter that answers with the picture "Image blocked by safety filter". Without a LoRA it gave that
# picture for six plain prompts out of six, and for every caption in JSON of a man on the pier; the caption of its template, one of the lighthouse alone and this one of a
# clown on the pier gave pictures (pictures/ideogram4/probe-2 and probe-3). bbox is top, left, bottom, right in thousandths.
IDEOGRAM = json.dumps({"aspect_ratio": "1:1", "high_level_description": "A photograph of a clown standing on a pier at dusk, a lighthouse and fishing boats behind.",
                       "compositional_deconstruction": {"background": "A harbor at dusk with a lighthouse and fishing boats behind the pier.", "elements": [
                           {"type": "obj", "bbox": [150, 250, 1000, 750], "desc": "A clown standing on the pier, looking at the camera."}]}}, separators=(",", ":"))
TABLE = {
    "sdxl": ("SDXL base 1.0, character LoRA DQSage (the Sage of Dragon Quest III). Seed 123, 25 steps, dpmpp_2m karras, cfg 7, 1024x1024.", "unet", {
        "checkpoint": "sd_xl_base_1.0.safetensors", "lora": "SDXL/person/DQSage.safetensors", "latent": ("EmptyLatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "positive": "dqsage, a woman standing on a city street at dusk, looking at the viewer, upper body", "negative": "worst quality, blurry, nsfw", "sampler": (25, 7.0, "dpmpp_2m", "karras"), "clip through the LoRA": True}),
    "ssd1b": ("SSD-1B with its LCM LoRA. Seed 123, 6 steps, lcm sgm_uniform, cfg 1, 1024x1024.", "unet", {
        "checkpoint": "SSD-1B/SSD-1B.safetensors", "latent": ("EmptyLatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "positive": SCENE, "negative": "worst quality, blurry", "sampler": (6, 1.0, "lcm", "sgm_uniform"), "clip through the LoRA": True}),
    "sd3": ("SD3 medium, style LoRA Yarn_art_SD3_LoRA (things made of yarn). Seed 123, 28 steps, euler sgm_uniform, cfg 4.5, shift 3, 1024x1024.", "double", {
        "checkpoint": "SD3/sd3_medium_incl_clips_t5xxlfp8.safetensors", "lora": "SD3-medium/Yarn_art_SD3_LoRA.safetensors",
        "latent": ("EmptySD3LatentImage", {"width": 1024, "height": 1024, "batch_size": 1}), "patches": [("ModelSamplingSD3", {"shift": 3.0})],
        "positive": "a girl standing on a pier at dusk, a lighthouse and fishing boats behind, upper body, looking at the viewer, yarn art style", "negative": "worst quality, blurry",
        "sampler": (28, 4.5, "euler", "sgm_uniform")}),
    "flux1": ("FLUX.1 dev (GGUF Q8_0), character LoRA GC Mai Shiranui (Mai Shiranui). Seed 123, 20 steps, euler simple, cfg 1, guidance 3.5, 832x1216.", "double and single", {
        "unet": ("UnetLoaderGGUF", {"unet_name": "FLUX1/flux1-dev-Q8_0.gguf"}),
        "clip": ("DualCLIPLoader", {"clip_name1": "clip_l.safetensors", "clip_name2": "t5xxl_fp8_e4m3fn.safetensors", "type": "flux", "device": "default"}), "vae": "ae.safetensors",
        "lora": "FLUX1/person/GC Mai Shiranui.safetensors", "latent": ("EmptySD3LatentImage", {"width": 832, "height": 1216, "batch_size": 1}),
        "positive": "mai shiranui, a photo of a woman standing on a pier at dusk, a lighthouse and fishing boats behind, full body, looking at the viewer", "guidance": 3.5, "sampler": (20, 1.0, "euler", "simple")}),
    "qwen": ("Qwen-Image 2512 (GGUF Q3_K_M), LoRA Qwen-Image-Lightning-4steps. Seed 123, 4 steps, euler simple, cfg 1, shift 3.1, 1024x1024.", "double", {
        "unet": ("UnetLoaderGGUF", {"unet_name": "Qwen-Image-2512/qwen-image-2512-Q3_K_M.gguf"}),
        "clip": ("CLIPLoader", {"clip_name": "qwen_2.5_vl_7b_fp8_scaled.safetensors", "type": "qwen_image", "device": "default"}), "vae": "qwen_image_vae.safetensors",
        "latent": ("EmptySD3LatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "patches": [("ModelSamplingAuraFlow", {"shift": 3.1})], "positive": SCENE, "sampler": (4, 1.0, "euler", "simple")}),
    "zimage": ("Z-Image turbo (GGUF Q5_K_M), LoRA z_image_turbo_childrens_drawings. Seed 123, 8 steps, res_multistep simple, cfg 1, shift 3, 1024x1024.", "single", {
        "unet": ("UnetLoaderGGUF", {"unet_name": "z-image-turbo-Q5_K_M.gguf"}), "clip": ("CLIPLoaderGGUF", {"clip_name": "Qwen3-4B-Q5_K_M.gguf", "type": "lumina2"}), "vae": "ae.safetensors",
        "latent": ("EmptySD3LatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "patches": [("ModelSamplingAuraFlow", {"shift": 3.0})], "positive": "a children's drawing of " + SCENE, "sampler": (8, 1.0, "res_multistep", "simple")}),
    "chroma": ("Chroma1-HD (GGUF Q4_K_M), LoRA Chroma1-HD_r64. Seed 123, 26 steps, euler beta, cfg 3.5, shift 1, 1024x1024.", "double and single", {
        "unet": ("UnetLoaderGGUF", {"unet_name": "Chroma/Chroma1-HD-Q4_K_M.gguf"}), "clip": ("CLIPLoader", {"clip_name": "t5xxl_fp8_e4m3fn.safetensors", "type": "chroma", "device": "default"}),
        "vae": "ae.safetensors", "latent": ("EmptySD3LatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "patches": [("ModelSamplingAuraFlow", {"shift": 1.0})], "positive": "a photograph of " + SCENE, "negative": "low quality, blurred, sketch", "sampler": (26, 3.5, "euler", "beta")}),
    "wan14b": ("Wan 2.1 T2V 14B (GGUF Q4_K_M), LoRA anime-style-lora-m1. One frame. Seed 123, 20 steps, uni_pc simple, cfg 6, shift 8, 832x480.", "single with cross attention", {
        "unet": ("UnetLoaderGGUF", {"unet_name": "Wan2.1/wan2.1-t2v-14b-Q4_K_M.gguf"}), "clip": ("CLIPLoader", {"clip_name": "umt5_xxl_fp8_e4m3fn_scaled.safetensors", "type": "wan", "device": "default"}),
        "vae": "wan_2.1_vae.safetensors", 
        "latent": ("EmptyHunyuanLatentVideo", {"width": 832, "height": 480, "length": 1, "batch_size": 1}), "patches": [("ModelSamplingSD3", {"shift": 8.0})],
        "positive": "anime style, " + SCENE, "negative": "blurry, low quality, static, text, watermark", "sampler": (20, 6.0, "uni_pc", "simple")}),
    "mageflow": ("MageFlow (int8), LoRA mage-flow-turbo-4-steps. Seed 123, 4 steps, euler simple, cfg 1, 1024x1024.", "double", {
        "unet": ("UNETLoader", {"unet_name": "Mage-Flow/mage_flow_int8_convrot.safetensors", "weight_dtype": "default"}),
        "clip": ("CLIPLoader", {"clip_name": "qwen3vl_4b_bf16.safetensors", "type": "mage", "device": "default"}), "vae": "Mage-Flow/mage_flow_vae_bf16.safetensors",
        "latent": ("EmptyLatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "encoder": ("TextEncodeMageFlowEdit", {"width": 1024, "height": 1024, "batch_size": 1}), "encoder takes the VAE": True, "latent from the encoder": True,
        "positive": "a photograph of " + SCENE, "sampler": (4, 1.0, "euler", "simple")}),
    "krea2": ("Krea 2 Turbo (fp8), LoRA krea2_softwatercolor. Seed 123, 8 steps, euler simple, cfg 1, 1024x1024.", "single", {
        "unet": ("UNETLoader", {"unet_name": "Krea-2-fp8/krea2_turbo_fp8_scaled.safetensors", "weight_dtype": "default"}),
        "clip": ("CLIPLoader", {"clip_name": "qwen3vl_4b_bf16.safetensors", "type": "krea2", "device": "default"}), "vae": "qwen_image_vae.safetensors",
        "latent": ("EmptyLatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "positive": SCENE + ", soft watercolor style", "sampler": (8, 1.0, "euler", "simple")}),
    "moss": ("MOSS Image SFT (int8), LoRA moss_image_edit_lora. Seed 123, 25 steps, er_sde simple, cfg 2.5, 1024x1024.", "single", {
        "unet": ("UNETLoader", {"unet_name": "MOSS-Image-int8/moss_image_sft_int8_convrot.safetensors", "weight_dtype": "default"}),
        "clip": ("CLIPLoader", {"clip_name": "MOSS-Image/qwen3.5_9b_w4a8_gptq.safetensors", "type": "moss_image", "device": "default"}), "vae": "flux2-vae.safetensors",
        "latent": ("EmptyFlux2LatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "positive": "a photograph of " + SCENE, "negative": "", "sampler": (25, 2.5, "er_sde", "simple")}),
    "ernie": ("ERNIE Image Turbo (GGUF Q4_K_M), LoRA studio_ghibli_style. Seed 123, 8 steps, euler simple, cfg 1, 1024x1024.", "single", {
        "unet": ("UnetLoaderGGUF", {"unet_name": "ERNIE-Image/ernie-image-turbo-Q4_K_M.gguf"}),
        "clip": ("CLIPLoader", {"clip_name": "ERNIE-Image/ministral-3-3b.safetensors", "type": "flux2", "device": "default"}), "vae": "flux2-vae.safetensors",
        "latent": ("EmptyFlux2LatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "positive": "studio ghibli style, " + SCENE, "sampler": (8, 1.0, "euler", "simple")}),
    "boogu": ("Boogu Image Turbo (GGUF Q4_0), LoRA boogu_image_turbo_lora. Seed 123, 4 steps, lcm sgm_uniform, cfg 1, 1024x1024.", "double and single", {
        "unet": ("UnetLoaderGGUF", {"unet_name": "Boogu/boogu-turbo-dit-Q4_0.gguf"}),
        "clip": ("CLIPLoader", {"clip_name": "qwen3vl_8b/qwen3vl_8b_fp8_scaled.safetensors", "type": "boogu", "device": "default"}), "vae": "ae.safetensors",
        "latent": ("EmptyLatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "positive": "a photograph of " + SCENE, "sampler": (4, 1.0, "lcm", "sgm_uniform")}),
    "qwen21": ("Qwen-Image 2.1 (int8), LoRA p_q_image_2.1_8_steps. Seed 123, 8 steps, euler simple, cfg 1, 1024x1024.", "single", {
        "unet": ("UNETLoader", {"unet_name": "Qwen-Image-2.1-int8/qwen_image_2.1_int8_convrot.safetensors", "weight_dtype": "default"}),
        "clip": ("CLIPLoader", {"clip_name": "qwen3vl_8b/qwen3vl_8b_fp8_scaled.safetensors", "type": "qwen_image", "device": "default"}), "vae": "Qwen-Image-2.1/qwen_image_2.1_vae_bf16.safetensors",
        "latent": ("EmptyLatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "encoder": ("TextEncodeQwenImage21", {"resolution": 1024}), "positive": "a photograph of " + SCENE, "sampler": (8, 1.0, "euler", "simple")}),
    "wan22": ("Wan 2.2 TI2V-5B (GGUF Q4_K_M), LoRA HSTcolorWan225b. One frame. Seed 123, 20 steps, uni_pc simple, cfg 5, shift 8, 1280x704.", "single with cross attention", {
        "unet": ("UnetLoaderGGUF", {"unet_name": "Wan2.2/Wan2.2-TI2V-5B-Q4_K_M.gguf"}), "clip": ("CLIPLoader", {"clip_name": "umt5_xxl_fp8_e4m3fn_scaled.safetensors", "type": "wan", "device": "default"}),
        "vae": "Wan2.2/Wan2.2_VAE.safetensors", 
        "latent": ("Wan22ImageToVideoLatent", {"width": 1280, "height": 704, "length": 1, "batch_size": 1}), "latent takes the VAE": True, "patches": [("ModelSamplingSD3", {"shift": 8.0})],
        "positive": "a hand-colored historical photograph of " + SCENE, "negative": "blurry, low quality, static, text, watermark", "sampler": (20, 5.0, "uni_pc", "simple")}),
    "sd35": ("SD3.5 large (GGUF Q8_0), LoRA SD3.5-Large-Anime-LoRA. Seed 123, 20 steps, euler sgm_uniform, cfg 4, 1024x1024.", "double", {
        "unet": ("UnetLoaderGGUF", {"unet_name": "SD3.5/sd3.5_large-Q8_0.gguf"}),
        "clip": ("TripleCLIPLoader", {"clip_name1": "clip_l.safetensors", "clip_name2": "clip_g.safetensors", "clip_name3": "t5xxl_fp8_e4m3fn.safetensors"}),
        "vae of the checkpoint": "SD3/sd3_medium.safetensors", "lora": "SD3.5-Large/SD3.5-Large-Anime-LoRA.safetensors",
        "latent": ("EmptySD3LatentImage", {"width": 1024, "height": 1024, "batch_size": 1}), "positive": "a girl " + WHERE, "negative": "worst quality, blurry", "sampler": (20, 4.0, "euler", "sgm_uniform")}),
    "auraflow": ("AuraFlow v0.3, style LoRA auraflow-v0.3-pvc-style (PVC figure). Seed 123, 25 steps, euler normal, cfg 3.5, shift 1.73, 1024x1024.", "double and single", {
        "checkpoint": "AuraFlow/auraflow_v03.safetensors", "lora": "AuraFlow/aura-pvc-2-_00010e_074520s.safetensors", "latent": ("EmptyLatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "patches": [("ModelSamplingAuraFlow", {"shift": 1.73})], "positive": "pvc figure, a close-up of the face of a girl standing on a pier at dusk, a lighthouse and fishing boats behind, looking at the viewer", "negative": "worst quality, blurry", "sampler": (25, 3.5, "euler", "normal")}),
    "klein9b": ("FLUX.2 Klein 9B (GGUF Q8_0), LoRA dever_arcane_f2k_9b. Seed 123, 4 steps, euler, Flux2Scheduler, cfg 1, 1024x1024.", "double and single", {
        "unet": ("UnetLoaderGGUF", {"unet_name": "FLUX2/flux-2-klein-9b-Q8_0.gguf"}), "clip": ("CLIPLoader", {"clip_name": "qwen_3_8b_fp8mixed.safetensors", "type": "flux2", "device": "default"}),
        "vae": "flux2-vae.safetensors", "latent": ("EmptyFlux2LatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "positive": "arcane_visual_style, " + SCENE, "sampler": (4, 1.0, "euler", ("Flux2Scheduler", {"width": 1024, "height": 1024}))}),
    "flux2dev": ("FLUX.2 dev (GGUF Q2_K: Q3_K_S, 15.8 GB, does not fit the 16 GB card), LoRA flux_2_dev_lora_comfy. Seed 123, 20 steps, euler, Flux2Scheduler, guidance 4, 1024x1024.", "double and single", {
        "unet": ("UnetLoaderGGUF", {"unet_name": "FLUX2/flux2-dev-Q2_K.gguf"}), "clip": ("CLIPLoader", {"clip_name": "mistral_3_small_flux2_fp8.safetensors", "type": "flux2", "device": "default"}),
        "vae": "flux2-vae.safetensors", "latent": ("EmptyFlux2LatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "positive": "a photograph of " + SCENE, "guidance": 4.0, "sampler": (20, 1.0, "euler", ("Flux2Scheduler", {"width": 1024, "height": 1024}))}),
    "flux3klein": ("FLUX.3 Klein (bf16), LoRA Hammershoi_flux3_klein. Seed 123, 15 steps, er_sde simple, cfg 1, 1024x1024.", "single", {
        "unet": ("UNETLoader", {"unet_name": "FLUX3/flux-3-image-klein-bf16.safetensors", "weight_dtype": "default"}), "clip": ("CLIPLoader", {"clip_name": "qwen3vl_4b_bf16.safetensors", "type": "flux3", "device": "default"}),
        "vae": "flux2-vae.safetensors", "lora": "FLUX3-Klein/Hammershoi_flux3_klein.safetensors", "latent": ("EmptyFlux2LatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "positive": "a painting of a woman " + WHERE, "negative": "", "sampler": (15, 1.0, "er_sde", "simple")}),
    "hidream": ("HiDream I1 dev (GGUF Q4_0), LoRA HiDream-I1-Full-ink-drawing. Seed 123, 28 steps, lcm normal, cfg 1, shift 6, 1024x1024.", "double and single", {
        "unet": ("UnetLoaderGGUF", {"unet_name": "HiDream-I1/hidream-i1-dev-Q4_0.gguf"}),
        "clip": ("QuadrupleCLIPLoader", {"clip_name1": "clip_l.safetensors", "clip_name2": "clip_g.safetensors", "clip_name3": "t5xxl_fp8_e4m3fn.safetensors", "clip_name4": "llama_3.1_8b_instruct_fp8_scaled.safetensors"}),
        "vae": "ae.safetensors", "latent": ("EmptySD3LatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "patches": [("ModelSamplingSD3", {"shift": 6.0})], "positive": "an ink drawing of " + SCENE, "negative": "bad ugly jpeg artifacts", "sampler": (28, 1.0, "lcm", "normal")}),
    "hunyuanvideo": ("Hunyuan Video T2V (bf16), LoRA hyv_pixelart. One frame. Seed 123, 20 steps, euler simple, cfg 1, guidance 6, shift 7, 848x480.", "double and single", {
        "unet": ("UNETLoader", {"unet_name": "hunyuan_video/hunyuan_video_t2v_720p_bf16.safetensors", "weight_dtype": "fp8_e4m3fn"}),
        "clip": ("DualCLIPLoader", {"clip_name1": "clip_l.safetensors", "clip_name2": "llava_llama3_fp8_scaled.safetensors", "type": "hunyuan_video", "device": "default"}),
        "vae": "hunyuan_video_vae_bf16.safetensors", "latent": ("EmptyHunyuanLatentVideo", {"width": 848, "height": 480, "length": 1, "batch_size": 1}),
        "patches": [("ModelSamplingSD3", {"shift": 7.0})], "positive": "pixel art, " + SCENE, "guidance": 6.0, "sampler": (20, 1.0, "euler", "simple")}),
    "hidreamo1": ("HiDream-O1 Image (fp8 checkpoint), LoRA ClearAnime_HiDreamO1. Seed 123, 40 steps, dpmpp_2m_sde_gpu normal, cfg 5, noise scale 8, 1024x1024.", "single", {
        "checkpoint": "HiDream-O1/hidream_o1_image_fp8_scaled.safetensors", 
        "latent": ("EmptyHiDreamO1LatentImage", {"width": 1024, "height": 1024, "batch_size": 1}), "patches": [("ModelNoiseScale", {"noise_scale": 8.0})],
        "positive": "anime illustration of " + SCENE, "negative": "", "sampler": (40, 5.0, "dpmpp_2m_sde_gpu", "normal")}),
    "ideogram4": ("Ideogram 4.0 (fp8, with its unconditional model), LoRA Hammershoi_ideogram4. Seed 123, 20 steps, euler, Ideogram4Scheduler mu 0 std 1.75 (the preset Default of its template), cfg 7 with cfg 3 from 70%, 1024x1024. The prompt is a caption in JSON, as the model is trained.", "single", {
        "unet": ("UNETLoader", {"unet_name": "Ideogram-4-fp8/ideogram4_fp8_scaled.safetensors", "weight_dtype": "default"}), "negative model": "Ideogram-4-fp8/ideogram4_unconditional_fp8_scaled.safetensors",
        "clip": ("CLIPLoader", {"clip_name": "qwen3vl_8b/qwen3vl_8b_fp8_scaled.safetensors", "type": "ideogram4", "device": "default"}), "vae": "flux2-vae.safetensors",
        "latent": ("EmptyFlux2LatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "patches": [("CFGOverride", {"cfg": 3.0, "start_percent": 0.7, "end_percent": 1.0})],
        "positive": "a painting in the style of Vilhelm Hammershoi of " + SCENE, "sampler": (20, 7.0, "euler", ("Ideogram4Scheduler", {"width": 1024, "height": 1024, "mu": 0.0, "std": 1.75}))}),
    "ltx23": ("LTX-2.3 22B dev (GGUF Q3_K_S) with its distilled LoRA at 0.5, LoRA 3DREAL-light. One frame; the sound latent is sampled with it and dropped. "
              "Seed 123, the 8 steps of the template, euler, cfg 1, 768x512.", "single with cross attention", {
        "unet": ("UnetLoaderGGUF", {"unet_name": "LTX-2.3/ltx-2.3-22b-dev-Q3_K_S.gguf"}),
        "clip": ("DualCLIPLoader", {"clip_name1": "LTX-2.3/gemma_3_12B_it_fp4_mixed.safetensors", "clip_name2": "LTX-2.3/ltx-2.3_text_projection_bf16.safetensors", "type": "ltxv", "device": "default"}),
        "vae": "LTX-2.3/LTX23_video_vae_bf16.safetensors", "sound vae": "LTX-2.3/LTX23_audio_vae_bf16.safetensors",
        "loras before": [("LTX-2.3/ltx_2.3_22b_distilled_1.1_lora_dynamic_fro09_avg_rank_111_bf16.safetensors", 0.5)], 
        "latent": ("EmptyLTXVLatentVideo", {"width": 768, "height": 512, "length": 1, "batch_size": 1}), "sound latent": ("LTXVEmptyLatentAudio", {"frames_number": 1, "frame_rate": 24.0, "batch_size": 1}),
        "conditioning": ("LTXVConditioning", {"frame_rate": 24.0}), "positive": "3D render, " + SCENE, "negative": "pc game, console game, video game, cartoon, childish, ugly",
        "sampler": (None, 1.0, "euler", ("ManualSigmas", {"sigmas": "1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0"}))}),
    "minimaxh3": ("MiniMax H3 (pruned, int8) with its 8-step turbo LoRA, LoRA h3-realism-people. Five frames, the first is shown; the sound is sampled with them and dropped. "
                  "Seed 123, 8 steps, res_multistep simple, 832x480.", "single", {
        "unet": ("UNETLoader", {"unet_name": "MiniMax-H3-int8/minimax_h3_fl2va_pruned_int8_convrot.safetensors", "weight_dtype": "default"}),
        "clip": ("CLIPLoader", {"clip_name": "MiniMax-H3/qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors", "type": "minimax", "device": "default"}),
        "vae": "MiniMax-H3/minimax_h3_video_vae_int8_convrot.safetensors",
        "loras before": [("MiniMax-H3/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors", 1.0)], 
        "latent": ("EmptyLatentImage", {"width": 832, "height": 480, "batch_size": 1}), "encoder": ("MiniMaxH3ImageToVideo", {"width": 832, "height": 480, "length": 5}),
        "encoder takes the VAE": True, "latent from the encoder": True, "no negative prompt": True,
        "positive": "a realistic photograph of an old fisherman mending a net on the pier, " + SCENE, "sampler": (8, 1.0, "res_multistep", ("BasicScheduler", {"scheduler": "simple", "denoise": 1.0}))}),
    "klein4b": ("FLUX.2 Klein 4B (GGUF Q4_K_M), LoRA x. Seed 123, 4 steps, euler, Flux2Scheduler, cfg 1, 1024x1024.", "double and single", {
        "unet": ("UnetLoaderGGUF", {"unet_name": "FLUX2-Klein-4B/flux-2-klein-4b-Q4_K_M.gguf"}), "clip": ("CLIPLoader", {"clip_name": "FLUX2-Klein-4B/qwen_3_4b_fp4_flux2.safetensors", "type": "flux2", "device": "default"}),
        "vae": "flux2-vae.safetensors", "latent": ("EmptyFlux2LatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "sampler": (4, 1.0, "euler", ("Flux2Scheduler", {"width": 1024, "height": 1024}))}),
    "anima": ("Anima base v1.0, LoRA x. Seed 123, 8 steps, euler simple, cfg 1, 1024x1024.", "single with cross attention", {
        "unet": ("UNETLoader", {"unet_name": "Anima/anima-base-v1.0.safetensors", "weight_dtype": "default"}), "clip": ("CLIPLoader", {"clip_name": "Anima/qwen_3_06b_base.safetensors", "type": "stable_diffusion", "device": "default"}),
        "vae": "qwen_image_vae.safetensors", "latent": ("EmptyLatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "negative": "worst quality, low quality, score_1, score_2, score_3, blurry, jpeg artifacts, sepia", "sampler": (8, 1.0, "euler", "simple")}),
    "acestep": ("ACE-Step 1.5 XL SFT, a model of sound, style LoRA ACE-step_1.5_XL_Ph0NK (phonk music). 20 seconds. Seed 123, 50 steps, euler simple, cfg 7, shift 3. "
                "The picture of a sound is its spectrogram, low notes at the bottom, with the hash of its samples in the last rows: two pictures are the same exactly when the sounds are.",
                "single with cross attention", {
        "sound": True, "unet": ("UNETLoader", {"unet_name": "acestep_v1.5_xl_sft_bf16.safetensors", "weight_dtype": "default"}),
        "clip": ("DualCLIPLoader", {"clip_name1": "qwen_0.6b_ace15.safetensors", "clip_name2": "qwen_4b_ace15.safetensors", "type": "ace", "device": "default"}), "vae": "ace_1.5_vae.safetensors",
        "lora": "characters/acestep/ACE-step_1.5_XL_Ph0NK_lora_v1.safetensors", "latent": ("EmptyAceStep1.5LatentAudio", {"seconds": 20.0, "batch_size": 1}),
        "encoder": ("TextEncodeAceStepAudio1.5", {"lyrics": "[instrumental]", "seed": 123, "bpm": 120, "duration": 20.0, "timesignature": "4", "language": "en", "keyscale": "E minor",
                                                  "generate_audio_codes": True, "cfg_scale": 2.0, "temperature": 0.85, "top_p": 0.9, "top_k": 0, "min_p": 0.0}),
        "patches": [("ModelSamplingAuraFlow", {"shift": 3.0})], "positive": "instrumental, drums, bass, synthesizer", "sampler": (50, 7.0, "euler", "simple")}),
}
# The LoRA of a family is one of a character a viewer knows, so that a picture shows what a line kept of it: the file under models/loras, who it is, the prompt, and the
# LoRAs the model needs before it to sample in few steps. The prompt says nothing of the character: a plain person and the place. What the picture has of the
# character comes from the LoRA.
# The word a LoRA was trained with is in the prompt, and nothing else of the character: without the word the LoRAs tried (Z-Image, Klein 9B, Klein 4B, FLUX.1, Qwen-Image,
# Chroma, SDXL D.Va) showed a plain person. The Alice LoRA of SD1.5 is the one that shows its character without a word. SD3, SD3.5, AuraFlow v0.3 and FLUX.3 Klein keep the LoRA of their entry: none of a character was found.
CHARACTERS = {
    "ssd1b": ("SDXL/person/2b_nier_automata.safetensors", "2B of NieR: Automata, an SDXL LoRA", "2b, a woman " + WHERE, ["lcm/SSD-1B/pytorch_lora_weights.safetensors"]),
    "flux2dev": ("characters/flux2dev/jinx_lora_flux_2.safetensors", "Jinx of Arcane", "Jinx, a woman standing on a pier in daylight, a lighthouse and fishing boats behind, upper body, looking at the viewer", []),
    "klein9b": ("characters/klein9b/Gwen_Stacy-klein-9B.safetensors", "Gwen Stacy of Spider-Verse", "Gwen Stacy, a young woman " + WHERE, []),
    "klein4b": ("characters/klein4b/Neytiri-merge01.safetensors", "Neytiri of Avatar", "NEYTIRI, a woman " + WHERE, []),
    "chroma": ("characters/chroma/ChromaTestMak10.safetensors", "Makima of Chainsaw Man", "Makima, a woman " + WHERE, []),
    "hidream": ("characters/hidream/hidream_lora.safetensors", "Natsu Dragneel of Fairy Tail", "xly, a man " + WHERE, []),
    "qwen": ("characters/qwen/elsa_v1.safetensors", "Elsa of Frozen", "a woman " + WHERE, ["Qwen-Image-Lightning-4steps-V1.0.safetensors"]),
    "qwen21": ("characters/qwen21/Qmar.safetensors", "Marinette of Miraculous", "qmar, a girl " + WHERE,
               ["Qwen-Image-2.1/p_q_image_2.1_8_steps_v0.1_comfyui_bf16.safetensors"]),
    "zimage": ("characters/zimage/MistyPokemon_ZIT.safetensors", "Misty of Pokemon", "Misty, a girl " + WHERE, []),
    "anima": ("characters/anima/nami_elbaf.safetensors", "Nami of One Piece",
              "n4m1, 1girl, solo, " + WHERE,
              ["Anima/anima_turboV10_extracted_lora_rank_016-fp16.safetensors"]),
    "krea2": ("characters/krea2/zy_Kerrigan_K2.safetensors", "Kerrigan of StarCraft", "zy_kerrigan, a woman " + WHERE, []),
    "moss": ("characters/moss/MOSS-FF7T1f4.safetensors", "Tifa Lockhart of Final Fantasy VII",
             "FF7T1f4, a woman " + WHERE, []),
    "ernie": ("characters/ernie/LightningFF.safetensors", "Lightning of Final Fantasy XIII", "LightningFF, a woman " + WHERE, []),
    "boogu": ("characters/boogu/Senko-san_NAI-V5-Curated_ORIGINAL-ANIME_ULTRA________boogu_3386846_epoch_10.safetensors", "Senko of The Helpful Fox Senko-san", "senko_san, a girl " + WHERE, []),
    "mageflow": ("characters/mageflow/theWeevilMageFlow4B_v1.safetensors", "The Weevil", "W33vil, a person " + WHERE, ["Mage-Flow/mage-flow-turbo-4-steps.safetensors"]),
    "ideogram4": ("characters/ideogram4/4rtcl0wn_id4.safetensors", "Art the Clown", IDEOGRAM, []),
    "hidreamo1": ("characters/hidreamo1/SamusAran_HiDreamO1_c1-st2000.safetensors", "Samus Aran", "s4mus, a woman " + WHERE, []),
    "wan14b": ("characters/wan14b/wan_frieren_v1.safetensors", "Frieren", "frieren, sousou no frieren, anime girl " + WHERE, []),
    "wan22": ("characters/wan22/tifa-ff7-wan2.2_5b-v1.0-epoch100-vfxai.safetensors", "Tifa Lockhart", "a woman " + WHERE, []),
    "hunyuanvideo": ("characters/hunyuanvideo/meguimin-30.safetensors", "Megumin of KonoSuba", "Megumin, a girl " + WHERE, []),
    "ltx23": ("characters/ltx23/LTX2.3_Fr0z3nElsa_V1_000007000.safetensors", "Elsa of Frozen", "Fr0z3nElsa, a woman " + WHERE, []),
    "minimaxh3": ("characters/minimaxh3/Skeletor_1.5_H3.safetensors", "Skeletor", "Skeletor, a man " + WHERE, []),
}
for family, (file, who, positive, before) in CHARACTERS.items():
    about, body, spec = TABLE[family]
    named = f", character LoRA {Path(file).stem} ({who})" + (f" after {' and '.join(Path(name).stem for name in before)}" if before else "") + ". "
    TABLE[family] = (re.sub(r", LoRA .*?\. (?=Seed|One frame|Five frames)|(?<=SSD-1B) with its LCM LoRA\. ", lambda match: named, about, count=1), body,
                     {**spec, "lora": file, "positive": positive, "loras before": spec.get("loras before", []) + [(name, 1.0) for name in before]})


FAMILIES = {
    "sd15": (sd15, "V07_v07 (SD1.5), character LoRA aliceInWonderlandDisney_v10 (Alice of Alice in Wonderland): 16 blocks (IN1 2 4 5 7 8, MID1, OUT3..11), 12 weights each. Seed 123, 30 steps, dpmpp_2m_sde karras, 560x864.", [
        ("whole LoRA", "%default=1"), ("blocks off, text encoder on", "%default=0, base=1"),
        ("back half of the model", "%default=0, base=1, all2of2=1"), ("the preset SD-OUTALL (same blocks)", "SD-OUTALL"),
        ("deep blocks by ID", "%default=0, base=1, IN7-8=1, MID=1, OUT3-5=1"), ("weaker toward the end", "%all=~[1,0.6,0.2]"),
        ("cross attention off", "%all.cross=0"), ("self attention off", "%all.self=0"), ("cross attention of the deep OUT blocks only", "%default=0, base=1, OUT3-5.cross=1"),
        ("one block, sub-block by sub-block", "%default=0.7, base=1, IN8=[0 0 0 0 0 0 0 1 1 1 1 0]"), ("a preset, then MID halved", "%SD-OUTALL, MID=0.5"),
        ("one weight alone", "%default=0, base=1, OUT4.attn2.to_v=1")]),
}
ONLY_NONE, PILOT, PROBE, AGAIN = sys.argv[4:] == ["none"], sys.argv[4:] == ["pilot"], sys.argv[4:] in (["probe"], ["candidates"]), sys.argv[4:] == ["again"]
CANDIDATES = sys.argv[4:] == ["candidates"]
if FAMILY in TABLE:
    about, body, spec = TABLE[FAMILY]
    build, LINES = (lambda vector: graph(spec, vector)), LINES_BY_BODY[body][:int(sys.argv[4]) if len(sys.argv) > 4 and not ONLY_NONE and not PILOT and not PROBE and not AGAIN else None]
else:
    build, about, LINES = FAMILIES[FAMILY]
SOUND = FAMILY in TABLE and bool(spec.get("sound"))
POSITIVE, NEGATIVE = prompts(build(""))
record = {name: entry for name, entry in json.loads((OUT / "record.json").read_text()).items() if isinstance(entry, dict)} if ONLY_NONE or BASE == "describe" else {}


def save():
    if PROBE or AGAIN:
        (OUT / ("candidates.json" if CANDIDATES else "probe.json" if PROBE else "again.json")).write_text(json.dumps(record, indent=1))
        return
    if PILOT:
        (OUT / "pilot.json").write_text(json.dumps({"about": about, "positive": POSITIVE, "negative": NEGATIVE, **record}, indent=1))
        catalog.write()
        return
    (OUT / "record.json").write_text(json.dumps({"about": about, "positive": POSITIVE, "negative": NEGATIVE, "expected": 2 * (sum(name.endswith("-line") for name in record) if ONLY_NONE or BASE == "describe" else len(LINES)) + 2, **record}, indent=1))
    catalog.write()


if BASE != "describe" and not ONLY_NONE and not PILOT and not PROBE and not AGAIN and (catalog.HERE / "pending.txt").exists():
    (catalog.HERE / "pending.txt").write_text("".join(name + "\n" for name in (catalog.HERE / "pending.txt").read_text().split() if name != FAMILY))
if BASE == "describe":
    # the prompts into the record of pictures made before the record held them: no server is asked
    save()
    sys.exit()


def call(path, data=None):
    request = urllib.request.Request(BASE + path, data=json.dumps(data).encode() if data else None, headers={"Content-Type": "application/json"})
    body = urllib.request.urlopen(request).read()
    return json.loads(body) if body.strip() else {}


def spectrogram(samples):
    """A sound as a picture: time to the right, low notes at the bottom, louder is lighter. The last eight rows hold the sha256 of the samples."""
    mono = samples.reshape(len(samples), -1).astype(np.float64).mean(axis=1)
    frames = np.stack([mono[at:at + 2048] * np.hanning(2048) for at in range(0, len(mono) - 2048, 1024)])
    level = 20 * np.log10(np.abs(np.fft.rfft(frames, axis=1))[:, :512] + 1.0)
    gray = np.clip(level / level.max() * 255, 0, 255).astype(np.uint8).T[::-1]
    image = np.asarray(Image.fromarray(gray).resize((768, 376), Image.LANCZOS).convert("RGB"))
    mark = np.frombuffer(hashlib.sha256(samples.tobytes()).digest(), dtype=np.uint8)
    return np.concatenate([image, np.tile(np.repeat(mark, 24)[None, :, None], (8, 1, 3))])


def picture(name, vector, what=""):
    sent = call("/prompt", {"prompt": build(vector)})
    while True:
        entry = call("/history/" + sent["prompt_id"]).get(sent["prompt_id"])
        if entry:
            break
        time.sleep(0.5)
    assert entry["status"]["status_str"] == "success", entry["status"]
    cached = [node for message in entry["status"]["messages"] if message[0] == "execution_cached" for node in message[1].get("nodes", [])]
    image = entry["outputs"]["14"]["audio" if SOUND else "images"][0]
    data = urllib.request.urlopen(f"{BASE}/view?filename={image['filename']}&subfolder={image['subfolder']}&type={image['type']}").read()
    if SOUND:
        (OUT / "pictures" / f"{name}.flac").write_bytes(data)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(OUT / "pictures" / f"{name}.flac"), "-b:a", "64k", str(OUT / "pictures" / f"{name}.mp3")], check=True)
        pixels = spectrogram(soundfile.read(io.BytesIO(data), dtype="int16")[0])
    else:
        pixels = np.asarray(Image.open(io.BytesIO(data)).convert("RGB"))
    Image.fromarray(pixels).save(OUT / "pictures" / f"{name}.jpg", quality=92)
    record[name] = {"what": what, "block_vector": vector, "populated_vector": (entry["outputs"].get("15", {}).get("text") or [""])[0], "pixels sha256": hashlib.sha256(pixels.tobytes()).hexdigest()[:16],
                    "sampler ran": not any(node in cached for node in ("12",))}
    save()
    print(name, record[name]["pixels sha256"], "ran" if record[name]["sampler ran"] else "CACHED", vector[:70], flush=True)
    return pixels.astype(np.int16)


def difference(a, b):
    return float(np.abs(a - b).mean())


# the first picture after the model is loaded is made apart: ComfyUI can load and patch a model another way the first time, and the pixels then differ a little
# It gets a name before the line, which the node drops: the same weights, and a prompt ComfyUI does not take from its cache when the line comes again.
if AGAIN:
    # the vector of a bypassed node is not read, so a space more in it only makes ComfyUI run the prompt again
    before = spec.get("loras before", [])
    spec["loras before"] = before + [(spec["lora"], 1.0)]
    for number in range(3):
        picture(f"again-core-{number}", NONE + " " * number, "whole LoRA through Load LoRA of the core, the node bypassed")
    spec["loras before"] = before
    for number in range(3):
        picture(f"again-node-{number}", f"run{number}:%default=1", "whole LoRA through the node")
    for number in range(2):
        picture(f"again-none-{number}", NONE + " " * (number + 5), "LoRA not applied (the node bypassed)")
    sys.exit()
if CANDIDATES:
    for number, row in enumerate((OUT / "candidates.txt").read_text().splitlines()):
        spec["lora"], spec["positive"] = row.split("\t")
        picture(f"cand-{number:02d}-none", NONE, row)
        picture(f"cand-{number:02d}-whole", "%default=1", row)
    sys.exit()
if PROBE:
    for number, text in enumerate((OUT / "probe.txt").read_text().splitlines()):
        spec["positive"] = text
        picture(f"probe-{number:02d}", NONE, text)
    sys.exit()
if PILOT:
    picture("pilot-none", NONE, "LoRA not applied (the node bypassed)")
    picture("pilot-whole", LINES[0][1], "whole LoRA")
    sys.exit()
if ONLY_NONE:
    # the picture without the LoRA for a family made before that picture was part of a run
    picture("00-none", NONE, "LoRA not applied (the node bypassed)")
    sys.exit()
cold = picture("00-cold", "first:" + LINES[0][1], "the first picture after loading the model")
none = picture("00-none", NONE, "LoRA not applied (the node bypassed)")
rows = []
for number, (what, line) in enumerate(LINES, 1):
    a = picture(f"{number:02d}-line", line, what)
    populated = record[f"{number:02d}-line"]["populated_vector"]
    b = picture(f"{number:02d}-vector", populated, what)
    rows.append((what, line, populated, a, b))
whole, off = rows[0][3], rows[1][3]
width = 300
height = width * whole.shape[0] // whole.shape[1]
pad, text, per_row = 8, 76, 6
canvas = Image.new("RGB", (pad + per_row * (width + pad), 40 + ((len(rows) + per_row - 1) // per_row) * (text + 2 * height + 4 + pad)), "white")
draw = ImageDraw.Draw(canvas)
draw.text((pad, 10), f"{about}  Below each picture: |picture - LoRA off| x8.", fill="black", font=FONT)
for index, (what, line, populated, a, b) in enumerate(rows):
    x, y = pad + (index % per_row) * (width + pad), 40 + (index // per_row) * (text + 2 * height + 4 + pad)
    for at, words in enumerate([what[:40], line[:40], line[40:80], f"= its vector: {bool((a == b).all())}   diff from off {difference(a, off):.2f}"]):
        draw.text((x, y + at * 18), words, fill="black", font=FONT)
    canvas.paste(Image.fromarray(a.astype(np.uint8)).resize((width, height), Image.LANCZOS), (x, y + text))
    canvas.paste(Image.fromarray(np.clip(np.abs(a - off) * 8, 0, 255).astype(np.uint8)).resize((width, height), Image.LANCZOS), (x, y + text + height + 4))
canvas.save(OUT / "sheet.jpg", quality=90)

catalog.write()
distinct = len({record[f"{number:02d}-line"]["pixels sha256"] for number in range(1, len(rows) + 1)})
lines = [f"# Pictures of named-weight lines: {FAMILY}\n", about + " One run each. Only `block_vector` changes.\n",
         f"- Every line against its own `populated_vector` given back as `block_vector`: same pixels in **{sum(bool((a == b).all()) for _, _, _, a, b in rows)} of {len(rows)}**.",
         f"- Different pictures among the {len(rows)} lines: **{distinct}**.",
         f"- Whole LoRA against LoRA off: mean difference of a pixel value {difference(whole, off):.2f} (0 to 255).",
         f"- The sampler ran for every picture (none came from the cache): **{all(entry['sampler ran'] for entry in record.values())}**.",
         f"- The first picture after the model was loaded against the same line run again: same pixels **{bool((cold == rows[0][3]).all())}**, mean difference of a pixel value {difference(cold, rows[0][3]):.2f}. It is not among the {len(rows)} lines.\n",
         f"- The node bypassed (LoRA not applied) against `{rows[1][1]}`: same pixels **{bool((none == rows[1][3]).all())}**, mean difference of a pixel value {difference(none, rows[1][3]):.2f}. "
         f"Whole LoRA against the node bypassed: {difference(whole, none):.2f}.\n",
         "- Positive prompt: " + POSITIVE, "- Negative prompt: " + NEGATIVE + "\n",
         "![sheet](sheet.jpg)\n",
         "| what | block_vector | populated_vector | same pixels as its vector | diff from LoRA off | diff from whole LoRA |", "| --- | --- | --- | --- | --- | --- |"]
for what, line, populated, a, b in rows:
    lines.append(f"| {what} | `{line}` | `{populated if len(populated) < 150 else populated[:150] + '...'}` | {bool((a == b).all())} | {difference(a, off):.2f} | {difference(a, whole):.2f} |")
(OUT / "pictures.md").write_text("\n".join(lines) + "\n")
save()
if SOUND:
    sound_compare.write(OUT)
    catalog.write()
print(lines[2], lines[3], sep="\n")
