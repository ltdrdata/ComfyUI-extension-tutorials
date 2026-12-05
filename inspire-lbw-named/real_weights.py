"""Named-weight lines measured on real weights: the share of a real LoRA that real weights of a real base model get.

    python -I real_weights.py <Inspire Pack checkout> <out.json> [base ...]

For every base model that has a real LoRA file on this machine: LoRA Loader (Block Weight) of the checkout patches
a ModelPatcher of the model with each line of LINES. For a sample of the weights (four of each block, a different
four from block to block so every sub-block name is met) the weight is read from the model file, dequantized, and
patched by ComfyUI's calculate_weight with the patches the node left on the ModelPatcher. For each sampled weight

    share = <patched - base, full - base> / <full - base, full - base>

where `full` is the same weight with the whole LoRA from ComfyUI's own loader. The share is compared with the value
oracle.py expects for that weight. A base already in <out.json> is kept. Run inside a memory limit.
"""
import json
import resource
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
import oracle

PACK, OUT, WANTED = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
pack = common.start(PACK)
import comfy.lora
import comfy.sd

LINES = ["%default=0, base=1, all2of2=1", "%all=~[1,0.6,0.2]", "%default=0.7, base=0.4, all1of3=[0.2 0.5 1]", "%double.text=0, double.image=0.5", "%all.cross=0.25, all.self=0.75",
         "%default=0.5, base=1, DOUBLE0-3=0.9, SINGLE0-3=0.1, IN4-8=0.9, OUT0-3=0.1"]


def part(key, weight):
    return weight.narrow(*key[1]) if isinstance(key, tuple) and len(key) > 1 and key[1] is not None else weight


def measure(base, clip, label, path, presets):
    lora = common.load_lora(path, None)
    key_map = comfy.lora.model_lora_keys_clip(clip.cond_stage_model, comfy.lora.model_lora_keys_unet(base.model, {}))
    blocks, outside = common.own_blocks(base, comfy.lora.load_lora(lora, key_map))
    model = {"layout": base.layout(), "blocks": [(role, stack, number, common.inside(block)) for block in blocks for role, stack, number, _ in [block]]}
    sample = [(i, (i * 3 + j) % len(block[3])) for i, block in enumerate(blocks) for j in range(min(4, len(block[3])))]
    sample = sorted(set(sample))
    full_patcher = comfy.sd.load_lora_for_models(base.patcher, clip, lora, 1.0, 1.0)[0]
    row = {"lora": label, "blocks": len(blocks), "weights": sum(len(block[3]) for block in blocks), "sampled": len(sample), "base weights read as": {}, "lines": {}}
    runs = {}
    for spec in LINES:
        common.Warnings.seen.clear()
        patcher, _, populated = pack.LoraLoaderBlockWeight.load_lora_for_models(base.patcher, clip, lora, 1.0, 1.0, False, 0, 4.0, 1.0, spec)
        _, values, notes = oracle.named(model, spec, presets)
        runs[spec] = (patcher, values)
        row["lines"][spec] = {"measured": 0, "largest gap": 0.0, "warned": common.Warnings.seen[:1], "expected a warning": bool(notes),
                              "populated": populated if len(populated) < 300 else populated[:300] + "...", "by block": {}}
    # one weight of the model at a time, so only a few copies are held
    by_name = {}
    for i, k in sample:
        key = blocks[i][3][k]
        by_name.setdefault(key[0] if isinstance(key, tuple) else key, []).append((i, k, key))
    for name, picked in by_name.items():
        weight, how = base.real_weight(name)
        row["base weights read as"][how] = row["base weights read as"].get(how, 0) + 1
        if weight is None or name not in full_patcher.patches:
            continue
        full = comfy.lora.calculate_weight(full_patcher.patches[name], weight.clone(), name)
        for spec, (patcher, values) in runs.items():
            patched = comfy.lora.calculate_weight(patcher.patches[name], weight.clone(), name) if name in patcher.patches else weight
            line = row["lines"][spec]
            for i, k, key in picked:
                diff = (part(key, full) - part(key, weight)).double()
                norm = float((diff * diff).sum())
                if norm == 0:
                    continue
                share = float(((part(key, patched) - part(key, weight)).double() * diff).sum() / norm)
                line["measured"] += 1
                line["largest gap"] = round(max(line["largest gap"], abs(share - values[i][k])), 5)
                line["by block"].setdefault(f"{blocks[i][1]}.{blocks[i][2]}", []).append([name, round(share, 4), values[i][k]])
            del patched
        del weight, full
    return row


results = json.loads(OUT.read_text()) if OUT.exists() else {}
clip = common.clip_l()
presets = pack.load_preset_dict()
for name in {**common.BASES, **common.FETCHED}:
    if name in results or (WANTED and name not in WANTED):
        continue
    real = [(label, path) for label, path, _ in common.loras_for(name) if path is not None and path.exists()]
    if not real:
        continue
    started = time.time()
    try:
        base = common.Base(name)
    except Exception as error:
        results[name] = {"not built": str(error)[:120]}
        print(name, results[name], flush=True)
        continue
    rows = []
    for label, path in real:
        try:
            rows.append(measure(base, clip, label, path, presets))
        except Exception as error:
            rows.append({"lora": label, "failed": f"{type(error).__name__}: {str(error)[:120]}"})
        if any("lines" in row for row in rows):
            break
    results[name] = {"class": type(base.model).__name__, "file": base.path.name, "loras": rows}
    done = [row for row in rows if "lines" in row]
    print(f"{name}: " + ("; ".join(f"{spec} gap {line['largest gap']} ({line['measured']})" for spec, line in done[0]["lines"].items()) if done else str(rows)[:300])
          + f" | {time.time() - started:.0f} s, peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576:.1f} GB", flush=True)
    del base
    OUT.write_text(json.dumps(results, indent=1))
