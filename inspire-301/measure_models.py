"""populated_vector of LoRA Loader (Block Weight) against what the loader applies, on the real LoRAs of this machine.

    python measure_models.py <Inspire Pack checkout> <out.json> [family ...]

Builds each base model once on the CPU, then runs load_lbw of the given checkout on every LoRA of that family
with vectors made for the blocks of that LoRA. SD1.5, SDXL and SD3 are loaded whole. FLUX.1 and Z-Image are built
from their files without the weights, and with CLIP-L as the text encoder: load_lbw reads only the names of the
weights. Run one at a time, inside a memory limit: systemd-run --user --scope -p MemoryMax=28G -p MemorySwapMax=0.
A family already in <out.json> is kept, so a run can go family by family. The expected string is built here from the ratio load_lbw gave
each weight, grouped by a block reading of this script's own, so the same run judges any checkout.
"""
import gc
import importlib
import json
import logging
import re
import resource
import sys
import time
from pathlib import Path

COMFY = "/mnt/teratera/git/impact-pack-verify-work/comfy-a20552b"
MODELS = Path("/mnt/teratera/git/ComfyUI/models")
ZIMAGE = Path("/mnt/teratera/git/impact-pack-verify-work/zimage")
PACK, OUT, WANTED = sys.argv[1], sys.argv[2], sys.argv[3:]

sys.path[:0] = [COMFY, PACK]
from comfy.cli_args import args
args.cpu = True
import comfy.lora
import comfy.sd
import comfy.utils
import server


class NoServer:
    routes = __import__("aiohttp").web.RouteTableDef()

    def add_on_prompt_handler(self, handler):
        pass


server.PromptServer.instance = NoServer()
lbw = importlib.import_module("inspire.lora_block_weight").LoraLoaderBlockWeight
assert Path(sys.modules["inspire.lora_block_weight"].__file__).resolve().parents[1] == Path(PACK).resolve()


class NotLoaded(logging.Handler):
    count = 0

    def emit(self, record):
        NotLoaded.count += "lora key not loaded" in record.getMessage()


logging.getLogger().addHandler(NotLoaded())
logging.getLogger().handlers[:] = [handler for handler in logging.getLogger().handlers if isinstance(handler, NotLoaded)]


def checkpoint(path):
    model, clip = comfy.sd.load_checkpoint_guess_config(str(path), output_vae=False, output_clip=True)[:2]
    return model, clip


def structure(path):
    """The model of a diffusion model file with its weights left out, and CLIP-L."""
    import comfy.model_detection
    import torch
    from types import SimpleNamespace
    weights = comfy.utils.load_torch_file(str(path))
    config = comfy.model_detection.model_config_from_unet(weights, "")
    assert config is not None, path
    model = SimpleNamespace(model=config.get_model(weights, "", device=torch.device("cpu")))
    clip = comfy.sd.load_clip([str(MODELS / "text_encoders/clip_l.safetensors")], clip_type=comfy.sd.CLIPType.FLUX)
    return model, clip


def loras(*patterns):
    return sorted({path for pattern in patterns for path in (MODELS / "loras").glob(pattern)})


FAMILIES = {
    "SD1.5": (lambda: checkpoint(MODELS / "checkpoints/v1-5-pruned-emaonly-fp16.safetensors"),
              lambda: loras("SD1.5/**/*.safetensors", "lcm/SD1.5/*.safetensors", "ipadapter/*sd15*.safetensors")),
    "SDXL": (lambda: checkpoint(MODELS / "checkpoints/sd_xl_base_1.0.safetensors"),
             lambda: loras("SDXL/**/*.safetensors", "SDXL-Lightning/*.safetensors", "lcm/SDXL/*.safetensors", "ipadapter/*sdxl*.safetensors")),
    "FLUX.1": (lambda: structure(MODELS / "diffusion_models/FLUX1/flux1-dev-fp8.safetensors"),
               lambda: loras("FLUX1/**/*.safetensors", "FLUX-Kontext/*.safetensors")),
    "Z-Image": (lambda: structure(ZIMAGE / "diffusion_models/z_image_turbo_int8_convrot.safetensors"), lambda: loras("z_image_turbo_childrens_drawings.safetensors") + [ZIMAGE / "loras/pixel_art_style_z_image_turbo.safetensors"]),
    "SD3": (lambda: checkpoint(MODELS / "checkpoints/SD3/sd3_medium_incl_clips.safetensors"),
            lambda: loras("HyperSD/SD3/*.safetensors")),
}
KINDS = ["input_blocks", "middle_block", "output_blocks", "double_blocks", "single_blocks", "layers"]
LABELS = dict(zip(KINDS, ["IN", "MID", "OUT", "DOUBLE", "SINGLE", "LAYER"]))
BLOCK = re.compile(r"diffusion_model\.(%s)\.(\d+)\." % "|".join(KINDS))


def blocks_of(loaded):
    """[(label, [key, ...])] in the order of the vector, and the keys outside the blocks."""
    found, outside = {}, []
    for key in loaded:
        match = BLOCK.match(key[0] if isinstance(key, tuple) else key)
        if match:
            found.setdefault((KINDS.index(match[1]), int(match[2])), []).append(key)
        else:
            outside.append(key)
    return [(LABELS[KINDS[kind]] + str(number), keys) for (kind, number), keys in sorted(found.items())], outside


def shown(value):
    return str(lbw.norm_value(value))


def render(values):
    values = [shown(value) for value in values]
    return values[0] if len(set(values)) == 1 else " ".join(values)


def numbers(count, start=0.1):
    return " ".join(str(round(start + 0.05 * i, 2)) for i in range(count))


def cases(blocks):
    sizes = [len(keys) for _, keys in blocks]
    plain = [["1", "0.5", "0", "0.25"][i % 4] for i in range(len(sizes))]

    def with_entry(index, entry):
        return plain[:index] + [entry] + plain[index + 1:]
    found = {"plain numbers, one for each block": plain,
             "the default vector of the node": "0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1".split(",")}
    wide = next((i for i, size in enumerate(sizes) if size >= 3), None)
    if wide is not None:
        found["a value for each sub-block of one block"] = with_entry(wide, numbers(sizes[wide]))
        found["3 values more than the block has sub-blocks"] = with_entry(wide, numbers(sizes[wide] + 3))
        found["2 values for a block of 3 or more"] = with_entry(wide, "0 1")
        found["equal values for one block"] = with_entry(wide, "0.5 0.5")
        found["a value for each sub-block, inverse"] = with_entry(wide, numbers(sizes[wide]))
    if sizes:
        small = sizes.index(min(sizes))
        found["30 values for the block with the fewest sub-blocks"] = with_entry(small, numbers(30))
        found["2 values for every block"] = ["0 1"] * len(sizes)
    if len(sizes) > 11:
        found["a vector of 12 entries whose last entry has 5 values"] = plain[:10] + ["0 1 0.5 0.7 0.9"]
    return found


def measure(model, clip, path, key_map):
    try:
        lora = comfy.utils.load_torch_file(str(path), safe_load=True)
    except Exception as error:  # a file on this machine that is not a readable safetensors file
        return {"lora": str(path), "unreadable": str(error)[:80], "blocks": 0, "layout": "", "outside": 0, "cases": {}}
    NotLoaded.count = 0
    blocks, outside = blocks_of(comfy.lora.load_lora(lora, key_map))
    result = {"lora": str(path), "blocks": len(blocks), "keys": len(lora), "keys not loaded": NotLoaded.count,
              "layout": " ".join(f"{label}:{len(keys)}" for label, keys in blocks), "outside": len(outside), "cases": {}}
    for name, entries in cases(blocks).items():
        vector = ",".join(["0.75"] + entries + ["1"] * max(0, 11 - len(entries)))
        weights, muted, populated = lbw.load_lbw(model, clip, lora, name.endswith("inverse"), 0, 4.0, 1.0, vector)
        assert not set(weights) & set(muted)

        def ratio(key):
            return weights[key][1] if key in weights else 0
        base = shown(0.25 if name.endswith("inverse") else 0.75)
        assert all(shown(ratio(key)) == base for key in outside), (name, path)
        applied = [[ratio(key) for key in keys] for _, keys in blocks]
        reached = applied[:len(entries)]
        expected = ",".join([base] + [render(values) for values in reached])
        result["cases"][name] = {"vector": vector, "populated": populated, "applied": expected, "same": populated == expected,
                                 "past the vector": [render(values) for values in applied[len(entries):]]}
    return result


results = json.loads(Path(OUT).read_text()) if Path(OUT).exists() else {}
for family, (load, files) in FAMILIES.items():
    if family in results or (WANTED and family not in WANTED):
        continue
    started = time.time()
    model, clip = load()
    key_map = comfy.lora.model_lora_keys_clip(clip.cond_stage_model, comfy.lora.model_lora_keys_unet(model.model))
    results[family] = [measure(model, clip, path, key_map) for path in files()]
    print(f"{family}: {len(results[family])} LoRAs in {time.time() - started:.0f} s, peak memory of the process "
          f"{resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576:.1f} GB", flush=True)
    del model, clip, key_map
    gc.collect()
    Path(OUT).write_text(json.dumps(results, indent=1))
