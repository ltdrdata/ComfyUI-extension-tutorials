"""The weights of a real SD1.5 model after LoRA Block Weight, sub-block by sub-block.

    python measure_weights.py <Inspire Pack checkout> <out.md>

Loads v1-5-pruned-emaonly-fp16 and the LoRA EuropeanStyleDress on the CPU, weights the LoRA with a vector that
gives sub-block values, and reads the patched weights of the model. For each weight of the LoRA:

    share = <patched - base, full - base> / <full - base, full - base>

where `full` is the model with the whole LoRA from ComfyUI's own loader. A share of 0.5 means the weight got half
of the LoRA. The shares are read on four ways to apply the vector: the loader node, Make + Apply, the hook, and a
saved and loaded LBW file. They are compared with populated_vector, entry by entry.
Run inside a memory limit: systemd-run --user --scope -p MemoryMax=28G -p MemorySwapMax=0.
"""
import importlib
import json
import re
import sys
import tempfile
from pathlib import Path

COMFY = "/mnt/teratera/git/impact-pack-verify-work/comfy-a20552b"
MODELS = Path("/mnt/teratera/git/ComfyUI/models")
LORA = "SD1.5/cloth/EuropeanStyleDress.safetensors"
PACK, OUT = sys.argv[1], Path(sys.argv[2])

sys.path[:0] = [COMFY, PACK]
from comfy.cli_args import args
args.cpu = True
import comfy.hooks
import comfy.lora
import comfy.sd
import comfy.utils
import folder_paths
import server


class NoServer:
    routes = __import__("aiohttp").web.RouteTableDef()

    def add_on_prompt_handler(self, handler):
        pass


server.PromptServer.instance = NoServer()
nodes = importlib.import_module("inspire.lora_block_weight")
folder_paths.add_model_folder_path("loras", str(MODELS / "loras"))
lbw_folder = tempfile.mkdtemp()
folder_paths.folder_names_and_paths["lbw_models"] = ([lbw_folder], {".safetensors"})

KINDS = ["input_blocks", "middle_block", "output_blocks"]
BLOCK = re.compile(r"diffusion_model\.(%s)\.(\d+)\." % "|".join(KINDS))
model, clip = comfy.sd.load_checkpoint_guess_config(str(MODELS / "checkpoints/v1-5-pruned-emaonly-fp16.safetensors"), output_vae=False, output_clip=True)[:2]
lora = comfy.utils.load_torch_file(str(MODELS / "loras" / LORA), safe_load=True)
key_map = comfy.lora.model_lora_keys_clip(clip.cond_stage_model, comfy.lora.model_lora_keys_unet(model.model))
found, outside = {}, []
for key in comfy.lora.load_lora(lora, key_map):
    name = key[0] if isinstance(key, tuple) else key
    match = BLOCK.match(name)
    if match:
        found.setdefault((KINDS.index(match[1]), int(match[2])), []).append(name)
    else:
        outside.append(name)
blocks = [(["IN", "MID", "OUT"][kind] + str(number), keys) for (kind, number), keys in sorted(found.items())]
wanted = set(outside) | {key for _, keys in blocks for key in keys}


def read(model, clip, hooks=None, keep=lambda key, weight: weight.detach().float().clone()):
    """keep(key, weight) of each patched weight of the LoRA. Nothing else of the patched model is held."""
    got = {}
    for patcher, target in ((model, comfy.hooks.EnumWeightTarget.Model), (clip.patcher, comfy.hooks.EnumWeightTarget.Clip)):
        if hooks is None:
            patcher.patch_model()
        else:
            patcher = patcher.clone()
            patcher.register_all_hook_patches(hooks, comfy.hooks.create_target_dict(target))
            patcher.patch_hooks(hooks)
        state = patcher.model.state_dict()
        got.update({key: keep(key, state[key]) for key in wanted if key in state})
        del state
        patcher.unpatch_hooks() if hooks is not None else patcher.unpatch_model()
    return got


base = read(model, clip)
assert set(base) == wanted, (len(base), len(wanted))
full = read(*comfy.sd.load_lora_for_models(model, clip, lora, 1.0, 1.0))


def share(key, weight):
    diff = (full[key] - base[key]).double()
    return float(((weight.detach().double() - base[key].double()) * diff).sum() / (diff * diff).sum())


def shares(got):
    return [[got[key] for key in keys] for _, keys in blocks], [got[key] for key in outside]


def ways(vector, a):
    loaded_model, loaded_clip, populated = nodes.LoraLoaderBlockWeight.load_lora_for_models(model, clip, lora, 1.0, 1.0, False, 0, a, 1.0, vector)
    made, made_populated = nodes.MakeLBW().doit(model, clip, LORA, False, 0, a, 1.0, "Preset", vector)
    assert made_populated == populated
    for old in Path(lbw_folder).iterdir():
        old.unlink()
    nodes.SaveLBW().doit(made, "measure")
    (file,) = Path(lbw_folder).iterdir()
    saved = nodes.LoadLBW().doit(file.name)[0]
    return populated, {"LoRA Loader (Block Weight)": read(loaded_model, loaded_clip, keep=share),
                       "Make + Apply LoRA Block Weight": read(*nodes.ApplyLBW.doit(model, clip, 1.0, 1.0, made), keep=share),
                       "Create Hook LoRA Block Weight": read(model, clip, nodes.CreateHookLBW.doit(made, 1.0, 1.0)[0], keep=share),
                       "Save + Load + Apply": read(*nodes.ApplyLBW.doit(model, clip, 1.0, 1.0, saved), keep=share)}


def numbers(count, start, step):
    return " ".join(str(round(start + step * i, 2)) for i in range(count))


sizes = [len(keys) for _, keys in blocks]
VECTORS = {
    "one sub-block alone (B7.SUB7 of the tutorial, A 1)": ("0,0,0,0,0,0, 0 0 0 0 0 0 A 0 0 0 0 0 ,0,0,0,0,0,0,0,0,0,0", 1.0),
    "sub-block values of every kind": (",".join(["0.75", "0.5", "0 1", numbers(12, 0.1, 0.05), numbers(30, 0.2, 0.05), "0.25 0.25", "0 0 0 0 0 0 A 0 0 0 0 0",
                                                 "1", "1 0", "0 0 0 1", "a 0 A", "0.5", "0", "1 1 1", "0 1 0 1 0 1", "2", "0.3"]), 2.0),
}
lines, record, worst = [f"# Weights of SD1.5 after LoRA Block Weight, by sub-block\n", f"Checkout `{PACK}`. Model `v1-5-pruned-emaonly-fp16`, LoRA `{LORA}`: "
                        f"{len(blocks)} blocks, {sum(sizes)} weights in them, {len(outside)} outside (text encoder). CPU.\n",
                        "`share` is the part of the LoRA a weight got: 0 none, 1 the whole LoRA as ComfyUI's loader applies it.\n"], {}, 0.0
for title, (vector, a) in VECTORS.items():
    populated, got = ways(vector, a)
    entries = populated.split(",")
    typed = vector.split(",")
    lines += [f"\n## {title}\n", f"`block_vector`: `{vector}`, `A` {a}\n", f"`populated_vector`: `{populated}`\n"]
    record[title] = {"vector": vector, "populated_vector": populated, "ways": {}}
    for way, weights in got.items():
        block_shares, outside_shares = shares(weights)
        lines += [f"\n### {way}\n", "| block | sub-blocks | entry typed | populated_vector | share each sub-block got | largest gap |", "| --- | --- | --- | --- | --- | --- |"]
        gap_base = max(abs(value - float(entries[0])) for value in outside_shares)
        lines.append(f"| base | {len(outside)} | `{typed[0].strip()}` | `{entries[0]}` | {min(outside_shares):.3f} to {max(outside_shares):.3f} | {gap_base:.4f} |")
        gaps = [gap_base]
        for (label, keys), measured, entry, written in zip(blocks, block_shares, entries[1:], typed[1:]):
            values = [float(value) for value in entry.split(" ")]
            expected = values if len(values) > 1 else values * len(keys)
            assert len(expected) == len(keys), (label, entry)
            gap = max(abs(m - e) for m, e in zip(measured, expected))
            gaps.append(gap)
            written = written.strip()
            lines.append(f"| {label} | {len(keys)} | `{written if len(written) < 60 else written[:57] + '...'}` | `{entry}` | {' '.join(f'{value:.2f}' for value in measured)} | {gap:.4f} |")
        lines.append(f"\nLargest gap between `populated_vector` and the measured share on this way: {max(gaps):.4f}\n")
        worst = max(worst, max(gaps))
        record[title]["ways"][way] = {"shares": block_shares, "outside": outside_shares, "largest gap": max(gaps)}
lines.insert(3, f"Largest gap between `populated_vector` and a measured share, over all vectors and ways: **{worst:.4f}**\n")
OUT.write_text("\n".join(lines) + "\n")
OUT.with_suffix(".json").write_text(json.dumps(record, indent=1))
import resource
print(f"peak memory {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576:.1f} GB")
print(f"largest gap {worst:.4f}; {len(blocks)} blocks, sizes {sizes}; wrote {OUT}")
