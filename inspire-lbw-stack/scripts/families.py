"""The picture workflow of each model family, the same table as the proof of the named block weights uses, so that this proof draws the same models
with the same settings. STYLE holds the LoRA an entry had before its character LoRA took its place: the second LoRA of a stack."""
import re
from pathlib import Path

NONE = "(the node bypassed)"


def lbw(lora, vector, model, clip):
    return {"class_type": "LoraLoaderBlockWeight //Inspire", "inputs": {
        "category_filter": "All", "lora_name": lora, "strength_model": 1.0, "strength_clip": 1.0, "inverse": False, "seed": 0, "A": 4.0, "B": 1.0,
        "preset": "Preset", "block_vector": "1" if vector == NONE else vector, "bypass": vector == NONE, "model": model, "clip": clip}}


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
    nodes["5"]["inputs"]["strength_model"] = spec.get("strength", 1.0)
    model = ["5", 0]
    for number, (kind, inputs) in enumerate(spec.get("patches", []), 20):
        nodes[str(number)] = {"class_type": kind, "inputs": {**inputs, "model": model}}
        model = [str(number), 0]
    text_clip = ["5", 1] if spec.get("clip through the LoRA") else clip
    positive, negative, latent = ["6", 0], ["7", 0], ["4", 0]
    if "encoder" in spec:
        # a model with its own text node: it gives the positive and the negative prompt, and for some models the latent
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
TABLE = {
    "sdxl": ("SDXL base 1.0, character LoRA DQSage (the Sage of Dragon Quest III). Seed 123, 25 steps, dpmpp_2m karras, cfg 7, 1024x1024.", "unet", {
        "checkpoint": "sd_xl_base_1.0.safetensors", "lora": "SDXL/person/DQSage.safetensors", "latent": ("EmptyLatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "positive": "dqsage, a woman standing on a city street at dusk, looking at the viewer, upper body", "negative": "worst quality, blurry, nsfw", "sampler": (25, 7.0, "dpmpp_2m", "karras"), "clip through the LoRA": True}),
    "ssd1b": ("SSD-1B with its LCM LoRA. Seed 123, 6 steps, lcm sgm_uniform, cfg 1, 1024x1024.", "unet", {
        "checkpoint": "SSD-1B/SSD-1B.safetensors", "latent": ("EmptyLatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "positive": SCENE, "negative": "worst quality, blurry", "sampler": (6, 1.0, "lcm", "sgm_uniform"), "clip through the LoRA": True}),
    "sd3": ("SD3 medium, LoRA Hyper-SD3-16steps-CFG at strength 0.125. Seed 123, 16 steps, euler sgm_uniform, cfg 5, shift 3, 1024x1024.", "double", {
        "checkpoint": "SD3/sd3_medium_incl_clips_t5xxlfp8.safetensors", "lora": "HyperSD/SD3/Hyper-SD3-16steps-CFG-lora.safetensors", "strength": 0.125,
        "latent": ("EmptySD3LatentImage", {"width": 1024, "height": 1024, "batch_size": 1}), "patches": [("ModelSamplingSD3", {"shift": 3.0})],
        "positive": SCENE, "negative": "worst quality, blurry", "sampler": (16, 5.0, "euler", "sgm_uniform")}),
    "flux1": ("FLUX.1 dev (GGUF Q8_0), character LoRA GC Mai Shiranui (Mai Shiranui). Seed 123, 20 steps, euler simple, cfg 1, guidance 3.5, 1024x1024.", "double and single", {
        "unet": ("UnetLoaderGGUF", {"unet_name": "FLUX1/flux1-dev-Q8_0.gguf"}),
        "clip": ("DualCLIPLoader", {"clip_name1": "clip_l.safetensors", "clip_name2": "t5xxl_fp8_e4m3fn.safetensors", "type": "flux", "device": "default"}), "vae": "ae.safetensors",
        "lora": "FLUX1/person/GC Mai Shiranui.safetensors", "latent": ("EmptySD3LatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "positive": "a photo of a woman standing on a pier at dusk, a lighthouse and fishing boats behind, upper body, looking at the viewer", "guidance": 3.5, "sampler": (20, 1.0, "euler", "simple")}),
    "qwen": ("Qwen-Image 2512 (fp8), LoRA Qwen-Image-Lightning-4steps. Seed 123, 4 steps, euler simple, cfg 1, shift 3.1, 1024x1024.", "double", {
        "unet": ("UNETLoader", {"unet_name": "qwen_image_2512_fp8_e4m3fn.safetensors", "weight_dtype": "default"}),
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
        "latent": ("EmptySD3LatentImage", {"width": 1024, "height": 1024, "batch_size": 1}), "positive": "anime style, " + SCENE, "negative": "worst quality, blurry", "sampler": (20, 4.0, "euler", "sgm_uniform")}),
    "auraflow": ("AuraFlow v0.3, style LoRA auraflow-v0.3-pvc-style (PVC figure). Seed 123, 25 steps, euler normal, cfg 3.5, shift 1.73, 1024x1024.", "double and single", {
        "checkpoint": "AuraFlow/auraflow_v03.safetensors", "lora": "AuraFlow/aura-pvc-2-_00010e_074520s.safetensors", "latent": ("EmptyLatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "patches": [("ModelSamplingAuraFlow", {"shift": 1.73})], "positive": "pvc figure, a close-up of the face of a girl standing on a pier at dusk, a lighthouse and fishing boats behind, looking at the viewer", "negative": "worst quality, blurry", "sampler": (25, 3.5, "euler", "normal")}),
    "klein9b": ("FLUX.2 Klein 9B (GGUF Q8_0), LoRA dever_arcane_f2k_9b. Seed 123, 4 steps, euler, Flux2Scheduler, cfg 1, 1024x1024.", "double and single", {
        "unet": ("UnetLoaderGGUF", {"unet_name": "FLUX2/flux-2-klein-9b-Q8_0.gguf"}), "clip": ("CLIPLoader", {"clip_name": "qwen_3_8b_fp8mixed.safetensors", "type": "flux2", "device": "default"}),
        "vae": "flux2-vae.safetensors", "latent": ("EmptyFlux2LatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "positive": "arcane_visual_style, " + SCENE, "sampler": (4, 1.0, "euler", ("Flux2Scheduler", {"width": 1024, "height": 1024}))}),
    "flux2dev": ("FLUX.2 dev (GGUF Q3_K_S), LoRA flux_2_dev_lora_comfy. Seed 123, 20 steps, euler, Flux2Scheduler, guidance 4, 1024x1024.", "double and single", {
        "unet": ("UnetLoaderGGUF", {"unet_name": "FLUX2/flux2-dev-Q3_K_S.gguf"}), "clip": ("CLIPLoader", {"clip_name": "mistral_3_small_flux2_fp8.safetensors", "type": "flux2", "device": "default"}),
        "vae": "flux2-vae.safetensors", "latent": ("EmptyFlux2LatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "positive": "a photograph of " + SCENE, "guidance": 4.0, "sampler": (20, 1.0, "euler", ("Flux2Scheduler", {"width": 1024, "height": 1024}))}),
    "flux3klein": ("FLUX.3 Klein (bf16), LoRA Hammershoi_flux3_klein. Seed 123, 15 steps, er_sde simple, cfg 1, 1024x1024.", "single", {
        "unet": ("UNETLoader", {"unet_name": "FLUX3/flux-3-image-klein-bf16.safetensors", "weight_dtype": "default"}), "clip": ("CLIPLoader", {"clip_name": "qwen3vl_4b_bf16.safetensors", "type": "flux3", "device": "default"}),
        "vae": "flux2-vae.safetensors", "lora": "FLUX3-Klein/Hammershoi_flux3_klein.safetensors", "latent": ("EmptyFlux2LatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "positive": "a photograph of " + SCENE + ", seen from a low angle", "negative": "", "sampler": (15, 1.0, "er_sde", "simple")}),
    "hidream": ("HiDream I1 dev (fp8), LoRA HiDream-I1-Full-ink-drawing. Seed 123, 28 steps, lcm normal, cfg 1, shift 6, 1024x1024.", "double and single", {
        "unet": ("UNETLoader", {"unet_name": "hidream/hidream_i1_dev_fp8.safetensors", "weight_dtype": "default"}),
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
    "ideogram4": ("Ideogram 4.0 (fp8, with its unconditional model), LoRA Hammershoi_ideogram4. Seed 123, 20 steps, euler, Ideogram4Scheduler mu 0.5 std 1.75, cfg 7 with cfg 3 from 70%, 1024x1024.", "single", {
        "unet": ("UNETLoader", {"unet_name": "Ideogram-4-fp8/ideogram4_fp8_scaled.safetensors", "weight_dtype": "default"}), "negative model": "Ideogram-4-fp8/ideogram4_unconditional_fp8_scaled.safetensors",
        "clip": ("CLIPLoader", {"clip_name": "qwen3vl_8b/qwen3vl_8b_fp8_scaled.safetensors", "type": "ideogram4", "device": "default"}), "vae": "flux2-vae.safetensors",
        "latent": ("EmptyFlux2LatentImage", {"width": 1024, "height": 1024, "batch_size": 1}),
        "patches": [("CFGOverride", {"cfg": 3.0, "start_percent": 0.7, "end_percent": 1.0})],
        "positive": "a painting in the style of Vilhelm Hammershoi of " + SCENE, "sampler": (20, 7.0, "euler", ("Ideogram4Scheduler", {"width": 1024, "height": 1024, "mu": 0.5, "std": 1.75}))}),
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
}
WHERE = "standing on a pier at dusk, a lighthouse and fishing boats behind, upper body, looking at the viewer"
# The LoRA of a family is one of a character a viewer knows, so that a picture shows what a line kept of it: the file under models/loras, who it is, the prompt, and the
# LoRAs the model needs before it to sample in few steps. The prompt says nothing of the character: a plain person and the place. What the picture has of the
# character comes from the LoRA.
# The word a LoRA was trained with is in the prompt only where the LoRA does not show its character without it: Z-Image and Klein 9B were tried without and showed a plain person. SD3, SD3.5, AuraFlow v0.3 and FLUX.3 Klein keep the LoRA of their entry: none of a character was found.
CHARACTERS = {
    "ssd1b": ("SDXL/person/SailorJupiter.safetensors", "Sailor Jupiter, an SDXL LoRA", "sailorjupiter, a woman " + WHERE, ["lcm/SSD-1B/pytorch_lora_weights.safetensors"]),
    "flux2dev": ("characters/flux2dev/jinx_lora_flux_2.safetensors", "Jinx of Arcane", "a woman " + WHERE, []),
    "klein9b": ("characters/klein9b/Gwen_Stacy-klein-9B.safetensors", "Gwen Stacy of Spider-Verse", "Gwen Stacy, a young woman " + WHERE, []),
    "klein4b": ("characters/klein4b/Neytiri-merge01.safetensors", "Neytiri of Avatar", "a woman " + WHERE, []),
    "chroma": ("characters/chroma/ChromaTestMak10.safetensors", "Makima of Chainsaw Man", "a woman " + WHERE, []),
    "hidream": ("characters/hidream/Elsa_Hidream_08.safetensors", "Elsa of Frozen", "a woman " + WHERE, []),
    "qwen": ("characters/qwen/qwen_frieren_v1.safetensors", "Frieren", "a girl " + WHERE, ["Qwen-Image-Lightning-4steps-V1.0.safetensors"]),
    "qwen21": ("characters/qwen21/Qmar.safetensors", "Marinette of Miraculous", "a girl " + WHERE,
               ["Qwen-Image-2.1/p_q_image_2.1_8_steps_v0.1_comfyui_bf16.safetensors"]),
    "zimage": ("characters/zimage/MistyPokemon_ZIT.safetensors", "Misty of Pokemon", "Misty, a girl " + WHERE, []),
    "anima": ("characters/anima/alisa_mikhailovna_kujou-roshidere_s1-ana-anime-soralz.safetensors", "Alya of Roshidere",
              "alisa mikhailovna kujou (roshidere), 1girl, solo, " + WHERE,
              ["Anima/anima_turboV10_extracted_lora_rank_016-fp16.safetensors"]),
    "krea2": ("characters/krea2/Tifa-L-800_000003200.safetensors", "Tifa Lockhart", "a woman " + WHERE, []),
    "moss": ("characters/moss/Emilia-Base-Moss-V2.safetensors", "Emilia of Re:Zero",
             "a girl " + WHERE, []),
    "ernie": ("characters/ernie/LightningFF.safetensors", "Lightning of Final Fantasy XIII", "a woman " + WHERE, []),
    "boogu": ("characters/boogu/sulleytest3_boogu_3470712_epoch_9.safetensors", "Sulley of Monsters, Inc.", "a monster " + WHERE, []),
    "mageflow": ("characters/mageflow/theWeevilMageFlow4B_v1.safetensors", "The Weevil", "a person " + WHERE, ["Mage-Flow/mage-flow-turbo-4-steps.safetensors"]),
    "ideogram4": ("characters/ideogram4/4rtcl0wn_id4.safetensors", "Art the Clown", "a clown " + WHERE, []),
    "hidreamo1": ("characters/hidreamo1/SamusAran_HiDreamO1_c1-st2000.safetensors", "Samus Aran", "a woman " + WHERE, []),
    "wan14b": ("characters/wan14b/wan_frieren_v1.safetensors", "Frieren", "a girl " + WHERE, []),
    "wan22": ("characters/wan22/tifa-ff7-wan2.2_5b-v1.0-epoch100-vfxai.safetensors", "Tifa Lockhart", "a woman " + WHERE, []),
    "hunyuanvideo": ("characters/hunyuanvideo/meguimin-30.safetensors", "Megumin of KonoSuba", "a girl " + WHERE, []),
    "ltx23": ("characters/ltx23/LTX2.3_Fr0z3nElsa_V1_000007000.safetensors", "Elsa of Frozen", "a woman " + WHERE, []),
    "minimaxh3": ("characters/minimaxh3/Skeletor_1.5_H3.safetensors", "Skeletor", "a man " + WHERE, []),
}
STYLE = {family: spec["lora"] for family, (_, _, spec) in TABLE.items() if "lora" in spec}
for family, (file, who, positive, before) in CHARACTERS.items():
    about, body, spec = TABLE[family]
    named = f", character LoRA {Path(file).stem} ({who})" + (f" after {' and '.join(Path(name).stem for name in before)}" if before else "") + ". "
    TABLE[family] = (re.sub(r", LoRA .*?\. (?=Seed|One frame|Five frames)|(?<=SSD-1B) with its LCM LoRA\. ", lambda match: named, about, count=1), body,
                     {**spec, "lora": file, "positive": positive, "loras before": spec.get("loras before", []) + [(name, 1.0) for name in before]})


