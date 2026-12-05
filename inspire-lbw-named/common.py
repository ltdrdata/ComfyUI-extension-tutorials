"""Shared by the measurements of the named weights of LoRA Block Weight: the base models of this machine, built from
their real files, and the LoRAs to try on each.

A model is built from the names and shapes of its file. A safetensors file is opened lazily; of a GGUF file only the
header is read for the structure. `real_weight` then reads single weights of the file, dequantized, for the
measurement on real weights. Run with `python -I`, inside a memory limit, one run at a time.
"""
import gzip
import importlib
import json
import logging
import re
import sys
from pathlib import Path

COMFY = "/mnt/teratera/git/impact-pack-verify-work/comfy-a20552b"
MODELS = Path("/mnt/teratera/git/ComfyUI/models")
SURVEY = Path("/mnt/teratera/git/impact-pack-verify-work/lbw-26/survey")
ZIMAGE = "/mnt/teratera/git/impact-pack-verify-work/zimage"

# name: (file, {stack: role read by hand}) - well-known stacks (input_blocks, double_blocks, ...) need no entry
BASES = {
    "SD1.5": ("checkpoints/v1-5-pruned-emaonly-fp16.safetensors", {}),
    "SD2.1": ("checkpoints/SD2.1/kmrnoV2_v10.safetensors", {}),
    "SDXL": ("checkpoints/sd_xl_base_1.0.safetensors", {}),
    "SSD-1B": ("checkpoints/SSD-1B/SSD-1B.safetensors", {}),
    "Stable Cascade C": ("checkpoints/Stable-Cascade/stable_cascade_stage_c.safetensors", {"down_blocks": "in", "up_blocks": "out"}),
    "SVD": ("checkpoints/SVD/svd_xt.safetensors", {}),
    "SD3 medium": ("checkpoints/SD3/sd3_medium.safetensors", {"joint_blocks": "double"}),
    "SD3.5 large (GGUF)": ("diffusion_models/SD3.5/sd3.5_large-Q8_0.gguf", {"joint_blocks": "double"}),
    "AuraFlow": ("checkpoints/AuraFlow/auraflow_v03.safetensors", {"double_layers": "double", "single_layers": "single"}),
    "FLUX.1": ("diffusion_models/FLUX1/flux1-dev-fp8.safetensors", {}),
    "FLUX.2 dev (GGUF)": ("diffusion_models/FLUX2/flux2-dev-Q3_K_S.gguf", {}),
    "FLUX.2 Klein 9B (GGUF)": ("diffusion_models/FLUX2/flux-2-klein-9b-Q8_0.gguf", {}),
    "FLUX.2 Klein 4B (GGUF)": ("diffusion_models/FLUX2-Klein-4B/flux-2-klein-4b-Q4_K_M.gguf", {}),
    "FLUX.3 Klein": ("diffusion_models/FLUX3/flux-3-image-klein-bf16.safetensors", {}),
    "Chroma (GGUF)": ("diffusion_models/Chroma/Chroma1-HD-Q4_K_M.gguf", {}),
    "HiDream": ("diffusion_models/hidream/hidream_i1_dev_fp8.safetensors", {"double_stream_blocks": "double", "single_stream_blocks": "single"}),
    "Hunyuan Video": ("diffusion_models/hunyuan_video/hunyuan_video_t2v_720p_bf16.safetensors", {}),
    "Cosmos 1.0": ("diffusion_models/cosmos-1.0/Cosmos-1_0-Diffusion-7B-Text2World.safetensors", {f"blocks.block{i}.blocks": "single" for i in range(28)}),
    "Qwen-Image": ("diffusion_models/qwen_image_2512_fp8_e4m3fn.safetensors", {"transformer_blocks": "double"}),
    "Qwen-Image-Edit 2511 (GGUF)": ("diffusion_models/qwen-image-edit-2511-Q4_K_M.gguf", {"transformer_blocks": "double"}),
    "Lumina 2": ("checkpoints/lumina/lumina_2.safetensors", {}),
    "Z-Image": (ZIMAGE + "/diffusion_models/z_image_turbo_int8_convrot.safetensors", {}),
    "LTXV": ("checkpoints/LTXV/ltx-video-2b-v0.9.5.safetensors", {"transformer_blocks": "single"}),
    "Mochi": ("checkpoints/mochi1/mochi_preview_dit_fp8_e4m3fn.safetensors", {"blocks": "double"}),
    "OmniGen2": ("diffusion_models/omnigen2_fp16.safetensors", {}),
    "Wan 2.1 T2V 1.3B (GGUF)": ("diffusion_models/wan2.1_t2v_1.3b-q4_k_m.gguf", {"blocks": "single"}),
    "PixArt-Sigma": ("checkpoints/PixArt-Sigma/PixArt-Sigma-XL-2-1024-MS.pth", {"blocks": "single"}),
    "ACE-Step 1.5": ("diffusion_models/acestep_v1.5_xl_sft_bf16.safetensors", {"decoder.layers": "single"}),
    "YuE2": ("checkpoints/yue2_3b_int8_convrot.safetensors", {"model.layers": "single"}),
}
# the base models fetched for this measurement (models/manifest.tsv); the roles are filled in by hand after the stacks are read
FETCHED = {
    "Wan 2.1 T2V 14B (GGUF)": ("diffusion_models/Wan2.1/wan2.1-t2v-14b-Q4_K_M.gguf", {"blocks": "single"}),
    "Wan 2.2 TI2V-5B (GGUF)": ("diffusion_models/Wan2.2/Wan2.2-TI2V-5B-Q4_K_M.gguf", {"blocks": "single"}),
    "Qwen-Image 2.1 (GGUF)": ("diffusion_models/Qwen-Image-2.1/qwen-image-2.1-Q4_K_M.gguf", {"transformer_blocks": "single"}),
    "LTX-2.3 (GGUF)": ("diffusion_models/LTX-2.3/ltx-2.3-22b-dev-Q3_K_S.gguf", {"transformer_blocks": "single"}),
    "Anima": ("diffusion_models/Anima/anima-base-v1.0.safetensors", {"blocks": "single"}),
    "Krea 2 (GGUF)": ("diffusion_models/Krea-2/Krea-2-Turbo-Q4_K_M.gguf", {"blocks": "single"}),
    "MiniMax H3 (GGUF)": ("diffusion_models/MiniMax-H3/minimax_h3_fl2va_pruned-Q3_K.gguf", {"blocks": "single"}),
    "Boogu (GGUF)": ("diffusion_models/Boogu/boogu-turbo-dit-Q4_0.gguf", {"double_stream_layers": "double", "single_stream_layers": "single"}),
    "Ideogram 4.0 (GGUF)": ("diffusion_models/Ideogram-4/ideogram4-Q4_0.gguf", {}),
    "MOSS Image (GGUF)": ("diffusion_models/MOSS-Image/MOSS-Image-SFT-Q4_K_M.gguf", {}),
    "ERNIE Image (GGUF)": ("diffusion_models/ERNIE-Image/ernie-image-turbo-Q4_K_M.gguf", {}),
    "HiDream-O1 (GGUF)": ("diffusion_models/HiDream-O1/hidream_o1_image_q5_0_akv.gguf", {"language_model.layers": "single"}),
    "MageFlow": ("diffusion_models/Mage-Flow/mage_flow_int8_convrot.safetensors", {"transformer_blocks": "double"}),
    "Lens (GGUF)": ("diffusion_models/Lens/lens_turbo-Q4_K_M.gguf", {"transformer_blocks": "double"}),
    "HunyuanDiT": ("checkpoints/HunyuanDiT/hunyuan_dit_1.2.safetensors", {"blocks": "single"}),
}
WELL_KNOWN = {"input_blocks": "in", "middle_block": "mid", "output_blocks": "out", "double_blocks": "double", "single_blocks": "single", "layers": "single"}
# which base a LoRA is for: by its folder on this machine, by the base its Civitai page names
LOCAL = [("SD1.5", ["/loras/SD1.5/", "/lcm/SD1.5/", "sd15_lora"]), ("SDXL", ["/loras/SDXL", "/lcm/SDXL/", "sdxl_lora"]), ("SSD-1B", ["/lcm/SSD-1B/"]),
         ("FLUX.1", ["/FLUX1/", "/FLUX-Kontext/"]), ("SD3 medium", ["/SD3/"]), ("Qwen-Image", ["Qwen-Image"]), ("Z-Image", ["z_image"])]
CIVITAI = [("SD1.5", r"^SD 1\.[45]"), ("SD2.1", r"^SD 2"), ("SDXL", r"^(SDXL|Pony|Illustrious|NoobAI|Playground)"), ("SSD-1B", r"^SSD"), ("Stable Cascade C", r"Cascade"), ("SVD", r"^SVD"),
           ("SD3.5 large (GGUF)", r"^SD 3\.5 Large"), ("SD3 medium", r"^SD 3"), ("AuraFlow", r"^AuraFlow"), ("FLUX.3 Klein", r"^Flux\.3"), ("FLUX.2 dev (GGUF)", r"^Flux\.2 D"),
           ("FLUX.2 Klein 9B (GGUF)", r"^Flux\.2 Klein 9B"), ("FLUX.2 Klein 4B (GGUF)", r"^Flux\.2 Klein 4B"), ("Chroma (GGUF)", r"^Chroma"), ("FLUX.1", r"^Flux\.1"),
           ("HiDream-O1 (GGUF)", r"^HiDream-O1"), ("HiDream", r"^HiDream"), ("Hunyuan Video", r"^Hunyuan Video"), ("HunyuanDiT", r"^Hunyuan 1"),
           ("Wan 2.2 TI2V-5B (GGUF)", r"^Wan Video 2\.2 TI2V"), ("Wan 2.1 T2V 14B (GGUF)", r"^Wan Video (14B|2\.2)"), ("Wan 2.1 T2V 1.3B (GGUF)", r"^Wan Video"),
           ("PixArt-Sigma", r"^PixArt"), ("ACE-Step 1.5", r"^ACE"), ("Cosmos 1.0", r"^Cosmos"), ("Qwen-Image 2.1 (GGUF)", r"^Qwen 2"), ("Qwen-Image", r"^Qwen"),
           ("Z-Image", r"^ZImage|^Z-Image|^Z Image"), ("Lumina 2", r"^Lumina"), ("LTX-2.3 (GGUF)", r"^LTXV ?2"), ("LTXV", r"^LTXV"), ("Mochi", r"^Mochi"), ("OmniGen2", r"^OmniGen"),
           ("Anima", r"^Anima"), ("Krea 2 (GGUF)", r"^Krea 2"), ("MiniMax H3 (GGUF)", r"^MiniMax H3"), ("Boogu (GGUF)", r"^Boogu"), ("Ideogram 4.0 (GGUF)", r"^Ideogram"),
           ("MOSS Image (GGUF)", r"^MOSS"), ("ERNIE Image (GGUF)", r"^Ernie"), ("MageFlow", r"^MageFlow"), ("Lens (GGUF)", r"^Lens")]
# the real LoRAs fetched for the base models: with the models, and later for the pictures. The first that loads is the one real_weights.py measures
FETCHED_LORAS = {
 'SD2.1': ['loras/SD2.1/NovelAILora.safetensors'],
 'Stable Cascade C': ['loras/Stable-Cascade/pixelcascade128-v0.1-hf.safetensors'],
 'Lumina 2': ['loras/Lumina2/studio_ghibli_lumina_000017200_comfy.safetensors'],
 'LTXV': ['loras/LTXV/slime_13b_comfy.safetensors', 'loras/LTXV/CyberLTXV_e15.safetensors'],
 'Lens (GGUF)': ['loras/Lens/lens-lora-sebastian-jessica-v2.safetensors'],
 'HunyuanDiT': ['loras/HunyuanDiT/adapter_model.safetensors'],
 'Wan 2.1 T2V 1.3B (GGUF)': ['loras/Wan2.1-1.3B/wan_flat_color_1.3b_v2.safetensors'],
 'YuE2': ['loras/YuE2/yue2_1980s_eurodisco_comfy-fused.safetensors', 'loras/YuE2/yue2_1980s_eurodisco_unfused.safetensors'],
'FLUX.2 Klein 4B (GGUF)': ['loras/FLUX2-Klein-4B/pixelart_lora.safetensors', 'loras/characters/klein4b/Neytiri-merge01.safetensors'],
 'MOSS Image (GGUF)': ['loras/MOSS-Image/moss_image_edit_lora_rank_64_bf16.safetensors', 'loras/characters/moss/MOSS-FF7T1f4.safetensors', 'loras/characters/moss/Mira.safetensors'],
 'Wan 2.2 TI2V-5B (GGUF)': ['loras/Wan2.2-5B/HSTcolorWan225b_000000600.safetensors', 'loras/characters/wan22/tifa-ff7-wan2.2_5b-v1.0-epoch100-vfxai.safetensors'],
 'MageFlow': ['loras/Mage-Flow/mage-flow-turbo-4-steps.safetensors', 'loras/characters/mageflow/theWeevilMageFlow4B_v1.safetensors'],
 'Anima': ['loras/Anima/anima_turboV10_extracted_lora_rank_016-fp16.safetensors',
           'loras/characters/anima/nami_elbaf.safetensors',
           'loras/characters/anima/alisa_mikhailovna_kujou-roshidere_s1-ana-anime-soralz.safetensors'],
 'Qwen-Image 2.1 (GGUF)': ['loras/Qwen-Image-2.1/p_q_image_2.1_8_steps_v0.1_comfyui_bf16.safetensors', 'loras/characters/qwen21/Qmar.safetensors'],
 'ERNIE Image (GGUF)': ['loras/ERNIE-Image/studio_ghibli_style_lora.safetensors', 'loras/characters/ernie/LightningFF.safetensors'],
 'Chroma (GGUF)': ['loras/Chroma/Chroma1-HD_r64.safetensors', 'loras/characters/chroma/ChromaTestMak10.safetensors'],
 'Ideogram 4.0 (GGUF)': ['loras/Ideogram-4/ideogram_4_unconditional_lora_r16.safetensors',
                         'loras/characters/ideogram4/4rtcl0wn_id4.safetensors',
                         'loras/Ideogram-4-style/Hammershoi_ideogram4.safetensors'],
 'Boogu (GGUF)': ['loras/Boogu/boogu_image_turbo_lora_rank_128_bf16.safetensors', 'loras/characters/boogu/Senko-san_NAI-V5-Curated_ORIGINAL-ANIME_ULTRA________boogu_3386846_epoch_10.safetensors'],
 'HiDream-O1 (GGUF)': ['loras/HiDream-O1/ClearAnime_HiDreamO1_c1-st6000.safetensors', 'loras/characters/hidreamo1/SamusAran_HiDreamO1_c1-st2000.safetensors'],
 'Krea 2 (GGUF)': ['loras/Krea-2/krea2_softwatercolor.safetensors', 'loras/characters/krea2/zy_Kerrigan_K2.safetensors', 'loras/characters/krea2/Tifa-L-800_000003200.safetensors'],
 'MiniMax H3 (GGUF)': ['loras/MiniMax-H3/h3-realism-people-t2v-i2v-r2v.safetensors', 'loras/characters/minimaxh3/Skeletor_1.5_H3.safetensors'],
 'LTX-2.3 (GGUF)': ['loras/LTX-2.3/3DREAL-light.safetensors', 'loras/characters/ltx23/LTX2.3_Fr0z3nElsa_V1_000007000.safetensors'],
 'Wan 2.1 T2V 14B (GGUF)': ['loras/Wan2.1-14B/anime-style-lora-m1-wan2.1-t2v-14b.safetensors', 'loras/characters/wan14b/wan_frieren_v1.safetensors'],
 'SD3.5 large (GGUF)': ['loras/SD3.5-Large/SD3.5-Large-Anime-LoRA.safetensors'],
 'AuraFlow': ['loras/AuraFlow/aura-pvc-2-_00010e_074520s.safetensors'],
 'FLUX.2 dev (GGUF)': ['loras/characters/flux2dev/jinx_lora_flux_2.safetensors', 'loras/FLUX2-dev/flux_2_dev_lora_comfy.safetensors', 'loras/FLUX2/Flux_2-Turbo-LoRA_comfyui.safetensors'],
 'FLUX.2 Klein 9B (GGUF)': ['loras/characters/klein9b/Gwen_Stacy-klein-9B.safetensors', 'loras/FLUX2-Klein-9B/dever_arcane_f2k_9b (arcane_visual_style).safetensors'],
 'FLUX.3 Klein': ['loras/FLUX3-Klein/Hammershoi_flux3_klein.safetensors', 'loras/FLUX3-Klein/pytorch_lora_weights.safetensors'],
 'HiDream': ['loras/characters/hidream/hidream_lora.safetensors', 'loras/characters/hidream/Elsa_Hidream_08.safetensors', 'loras/HiDream-I1/pytorch_lora_weights.safetensors'],
 'Hunyuan Video': ['loras/characters/hunyuanvideo/meguimin-30.safetensors', 'loras/HunyuanVideo/hyv_pixelart_e12.safetensors'],
 'Mochi': ['loras/Mochi-civitai/model_3200.lora.safetensors', 'loras/Mochi/pytorch_lora_weights.safetensors'],
 'Qwen-Image': ['loras/characters/qwen/elsa_v1.safetensors', 'loras/characters/qwen/qwen_frieren_v1.safetensors'],
 'Qwen-Image-Edit 2511 (GGUF)': ['loras/Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors'],
 'Z-Image': ['loras/characters/zimage/MistyPokemon_ZIT.safetensors'],
 'ACE-Step 1.5': ['loras/characters/acestep/ACE-step_1.5_XL_Ph0NK_lora_v1.safetensors']}


def start(pack):
    """Imports ComfyUI on the CPU and the LoRA Block Weight code of an Inspire Pack checkout; the warnings the pack sends are kept in `warnings`."""
    sys.path[:0] = [COMFY, str(pack)]
    from comfy.cli_args import args
    args.cpu = True
    import server

    class NoServer:
        routes = __import__("aiohttp").web.RouteTableDef()
        client_id = None

        def add_on_prompt_handler(self, handler):
            pass

    server.PromptServer.instance = NoServer()
    logging.getLogger().handlers[:] = [Warnings()]
    module = importlib.import_module("inspire.lora_block_weight")
    assert Path(module.__file__).resolve().parents[1] == Path(pack).resolve()
    return module


class Warnings(logging.Handler):
    seen = []

    def emit(self, record):
        text = record.getMessage()
        if "LoRA Block Weight:" in text:
            Warnings.seen.append(text.split("LoRA Block Weight:", 1)[1].strip())


def stand_in(shape):
    import torch
    return torch.zeros(()) if not shape else torch.zeros(1).expand(shape)


class Base:
    """A base model built from its file: `patcher` (a real ModelPatcher around the structure), `layout` and `children` read by this script."""

    def __init__(self, name):
        import comfy.model_detection
        import comfy.model_patcher
        import comfy.utils
        import torch
        self.name = name
        file, self.hand = {**BASES, **FETCHED}[name]
        self.path = Path(file) if file.startswith("/") else MODELS / file
        self.reader = None
        if self.path.suffix == ".gguf":
            import gguf
            self.reader = gguf.GGUFReader(str(self.path))
            original = {field.name[len("comfy.gguf.orig_shape."):]: tuple(int(v) for v in field.parts[field.data[0]]) if len(field.data) == 1 else tuple(int(field.parts[i][0]) for i in field.data)
                        for field in self.reader.fields.values() if field.name.startswith("comfy.gguf.orig_shape.")}
            self.tensors = {tensor.name: tensor for tensor in self.reader.tensors}
            self.shapes = {name: list(original.get(name, tuple(int(v) for v in reversed(tensor.shape)))) for name, tensor in self.tensors.items()}
            self.weights = {name: stand_in(shape) for name, shape in self.shapes.items()}
        else:
            self.weights = comfy.utils.load_torch_file(str(self.path))
        for prefix in (comfy.model_detection.unet_prefix_from_state_dict(self.weights), ""):
            config = comfy.model_detection.model_config_from_unet(self.weights, prefix)
            if config is not None:
                break
        assert config is not None, "ComfyUI does not know this model"
        self.prefix = prefix
        self.model = config.get_model(self.weights, prefix, device=torch.device("cpu"))
        # the layers of a quantized safetensors file have no weight until the file is loaded into the model
        self.loaded = any(key.endswith(".comfy_quant") for key in self.weights)
        if self.loaded:
            self.model.load_model_weights(self.weights, prefix)
        self.patcher = comfy.model_patcher.ModelPatcher(self.model, torch.device("cpu"), torch.device("cpu"))
        self.order = {key: i for i, key in enumerate(self.model.state_dict())}
        # every numbered part of the model: its numbers and the children of a block
        self.stacks = {}
        for key in self.order:
            pieces = key.split(".")[1:] if key.startswith("diffusion_model.") else None
            index = next((i for i, piece in enumerate(pieces or []) if piece.isdigit() and i > 0), None)
            if index is None:
                continue
            stack = self.stacks.setdefault(".".join(pieces[:index]), {"numbers": set(), "children": {}})
            stack["numbers"].add(int(pieces[index]))
            if len(pieces) - index > 2:
                stack["children"][pieces[index + 1]] = None

    def layout(self):
        """[(stack, role, count)] by hand: the well-known stacks alone when the model has any, else the stacks the hand table names."""
        known = [(stack, role, max(self.stacks[stack]["numbers"]) + 1) for stack, role in WELL_KNOWN.items() if stack in self.stacks]
        return known or [(stack, self.hand[stack], max(info["numbers"]) + 1) for stack, info in self.stacks.items() if stack in (self.hand or {})]

    def real_weight(self, key):
        """The weight of the file for a name of the model, as float32, and how it was read."""
        import torch
        name = key[len("diffusion_model."):]
        if self.reader is not None:
            import gguf
            name = self.prefix + name
            tensor = self.tensors.get(name)
            if tensor is None:
                return None, "not in the file"
            data = gguf.quants.dequantize(tensor.data, tensor.tensor_type)
            return torch.from_numpy(data.astype("float32")).reshape(self.shapes[name]), f"GGUF {tensor.tensor_type.name}"
        if self.loaded:
            import comfy.utils
            weight = comfy.utils.get_attr(self.model, key)
            if type(weight).__name__ == "QuantizedTensor" or type(getattr(weight, "data", None)).__name__ == "QuantizedTensor":
                return weight.dequantize().float(), "comfy_quant, dequantized"
            return weight.detach().float(), str(weight.dtype).replace("torch.", "")
        weight = self.weights.get(self.prefix + name)
        if weight is None:
            return None, "not in the file"
        if not weight.is_floating_point():
            return weight.float(), f"stored {weight.dtype}, cast"
        return weight.float(), str(weight.dtype).replace("torch.", "")


def clip_l():
    import comfy.sd
    return comfy.sd.load_clip([str(MODELS / "text_encoders/clip_l.safetensors")], clip_type=comfy.sd.CLIPType.FLUX)


def loras_for(name):
    """[(label, path of a real file or None, {name: shape} or None)] of the LoRAs meant for a base: local files, fetched files, Civitai headers."""
    found = []
    for file in FETCHED_LORAS.get(name, []):
        if (MODELS / file).exists():
            found.append((f"fetched {Path(file).name}", MODELS / file, None))
    for which in ("local", "civitai"):
        for path in sorted((SURVEY / "headers" / which).glob("*.json.gz")):
            data = json.load(gzip.open(path))
            if "keys" not in data:
                continue
            if which == "local":
                hint = next((base for base, marks in LOCAL if any(mark in data["file"] for mark in marks)), None)
                if hint == name:
                    found.append((f"local {Path(data['file']).name}", Path(data["file"]), None))
            else:
                hint = next((base for base, pattern in CIVITAI if re.search(pattern, data["base"])), None)
                if hint == name:
                    found.append((f"civitai {data['version']} ({data['base']})", None, data["keys"]))
    return found


def load_lora(path, keys):
    import comfy.utils
    return comfy.utils.load_torch_file(str(path), safe_load=True) if path is not None else {key: stand_in(shape) for key, shape in keys.items()}


def own_blocks(base, loaded):
    """[(role, stack, number, [key, ...])] by this script: the stacks of the hand layout, the weights of a block in the model's order."""
    layout = base.layout()
    found, outside = {}, []
    for key in loaded:
        name = key[0] if isinstance(key, tuple) else key
        block = None
        for at, (stack, role, _) in enumerate(layout):
            if name.startswith(f"diffusion_model.{stack}."):
                number = name[len(f"diffusion_model.{stack}."):].split(".")[0]
                if number.isdigit():
                    block = (at, int(number))
        if block is None:
            outside.append(key)
        else:
            found.setdefault(block, []).append(key)
    ordered = lambda keys: sorted(keys, key=lambda key: (base.order[key[0] if isinstance(key, tuple) else key], key[1:] if isinstance(key, tuple) else ()))
    return [(layout[at][1], layout[at][0], number, ordered(keys)) for (at, number), keys in sorted(found.items())], outside


def inside(block):
    role, stack, number, keys = block
    return [(key[0] if isinstance(key, tuple) else key)[len(f"diffusion_model.{stack}.{number}."):] for key in keys]
