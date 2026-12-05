"""Named-weight lines on real models and real LoRAs: what the Inspire Pack gives each weight against oracle.py.

    python -I differential.py <Inspire Pack checkout> <out.json> [base ...]

For every base model of common.py that is on this machine: builds it from its file, and for the LoRAs meant for it
(real files on this machine, and the names and shapes of Civitai LoRAs) runs load_lbw of the checkout on each line
of SPECS. Each weight of the LoRA is compared with the value oracle.py expects from a block reading of this script's
own (the hand-read roles of common.py). LoRAs with the same blocks are tried twice at most.
A base already in <out.json> is kept. Run inside a memory limit.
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

SPECS = [
    "%default=0.5, base=1", "%default=0, base=1, all2of2=1", "%all1of3=1, all2of3=0.6, all3of3=0.2", "%all=~[1,0.6,0.2]", "%default=0, base=1, double=1", "%single=0.5", "%layer=0.5",
    "%default=0, base=1, double1of3=1", "%all4of4=0.5", "%default=0, base=1, in=1", "%out=0.3, mid=0.6", "%all2-3of4=0.25",
    "%default=0, base=1, IN7-8=1, MID=1, OUT3-5=1", "%DOUBLE0-6=0.2, SINGLE12=0.4", "%SINGLE20=0.1", "%LAYER3-5=0.3", "%IN04=0.3, MID1=0.2", "%default=0, OUT=1",
    "%in2=0.5, out1-3=0.2", "%all3=0.3", "%double2-4=0.1", "%single1=0, layer2=0.5",
    "%double.text=0", "%double.image=0.3", "%all.cross=0.5", "%all.self=0.2, all.ff=0.7", "%default=0.7, base=1, IN8.attn2.to_v=1.5", "%all.to_q=0.1", "%all3of3.cross=0.5",
    "%default=0, base=1, all3of3=1, all3of3.cross=0.5", "%single.linear1=0.3, double.img_attn=0.6",
    "%in=[0.2,0.4,0.6,0.8,1,1]", "%all=[0 0.2 0.5 1]", "%default=0.7, base=1, IN8=[0 0.2 0.3 0.4 0.5 0.6 0.8 1 1.1 1.2 0.9 0.1]", "%all=[0.1,0.2,0.3]", "%double=[1 0, 0 1]",
    "%all.cross=[1 0.5 0.2 0]", "%single=~[1,0.5,0]", "%OUT3-8=~[1,0]", "%all2of2=~[0.2,0.8]", "%double=~[0 1,1 0]", "%all=~[1,0.6,0.2], IN8=0, SINGLE5=0.9",
    "%SD-OUTALL, MID=0.5", "%ALL-BACK-HALF, all.cross=0.5", "%DOUBLE-ALL, double.text=0", "%default=0.3, SDXL-OUTALL, base=0.5",
    "%mid=-1, in=A, out=0.5", "%bogus=1, in=0.5", "%IN99=0.5, double9of3=1", "%all=[0.5", "%default=0.2, base=0.9, default=0.4",
    # the forms that read before: a vector as long as the blocks (made for each LoRA), a short vector, a preset by name, a name before the value
    "<vector>", "1,0.5", "0.5", "ALL-BACK-HALF", "DOUBLE-ALL", "MINE:%default=0.5, base=1", "MINE:<vector>",
]


def run(base, clip, presets):
    result = {"class": type(base.model).__name__, "layout by hand": [[stack, role, count] for stack, role, count in base.layout()], "loras": [], "skipped": []}
    result["layout by the pack"] = [list(row) for row in pack.block_stacks(list(base.model.state_dict()))]
    seen = {}
    for label, path, keys in common.loras_for(base.name):
        try:
            lora = common.load_lora(path, keys)
        except Exception as error:
            result["skipped"].append([label, f"unreadable: {str(error)[:60]}"])
            continue
        key_map = comfy.lora.model_lora_keys_clip(clip.cond_stage_model, comfy.lora.model_lora_keys_unet(base.model, {}))
        loaded = comfy.lora.load_lora(lora, key_map)
        blocks, outside = common.own_blocks(base, loaded)
        names = len({key.rsplit(".", 1)[0].replace(".lora_down", "").replace(".lora_up", "").replace(".lora_A", "").replace(".lora_B", "").replace(".alpha", "") for key in lora})
        if not blocks or len(loaded) * 3 < names:
            result["skipped"].append([label, f"not for this base: {len(loaded)} weights taken of about {names}"])
            continue
        signature = (tuple((stack, number, len(keys)) for _, stack, number, keys in blocks), len(outside))
        seen[signature] = seen.get(signature, 0) + 1
        if seen[signature] > 2:
            result["skipped"].append([label, "same blocks as two LoRAs already tried"])
            continue
        _, by_pack, _ = pack.sort_blocks(base.model, loaded)
        row = {"lora": label, "real file": path is not None, "weights": len(loaded), "blocks": len(blocks), "outside": len(outside),
               "blocks as the pack sorts them": [[stack, number, [key for key, _ in patches]] for (stack, number), patches in by_pack] == [[stack, number, keys] for _, stack, number, keys in blocks],
               "lines": {}}
        model = {"layout": base.layout(), "blocks": [(role, stack, number, common.inside(block)) for block in blocks for role, stack, number, _ in [block]]}
        cycle = ",".join(["0.75"] + [["1", "0.5", "0", "0.25"][i % 4] for i in range(len(blocks))])
        for spec in (spec.replace("<vector>", cycle) for spec in SPECS):
            common.Warnings.seen.clear()
            try:
                weights, muted, populated = pack.LoraLoaderBlockWeight.load_lbw(base.patcher, clip, lora, False, 0, 4.0, 1.0, spec)
            except Exception as error:
                row["lines"][spec] = {"stopped": f"{type(error).__name__}: {str(error)[:80]}"}
                continue
            expected_base, values, notes = oracle.resolve(model, spec, presets)
            got = lambda key: weights[key][1] if key in weights else 0.0
            wrong = [(key if isinstance(key, str) else key[0], got(key), value) for block, block_values in zip(blocks, values) for key, value in zip(block[3], block_values) if abs(got(key) - value) > 1e-9]
            wrong += [(key if isinstance(key, str) else key[0], got(key), expected_base) for key in outside if abs(got(key) - expected_base) > 1e-9]
            row["lines"]["<vector>" if spec == cycle else "MINE:<vector>" if spec == "MINE:" + cycle else spec] = line = {"wrong": len(wrong), "of": len(loaded), "warned": bool(common.Warnings.seen), "expected a warning": bool(notes), "populated": populated if len(populated) < 400 else populated[:400] + "..."}
            if wrong:
                line["first wrong"] = [list(item) for item in wrong[:3]]
                line["warning"] = common.Warnings.seen[:1]
                line["expected notes"] = notes
        result["loras"].append(row)
    return result


results = json.loads(OUT.read_text()) if OUT.exists() else {}
clip = common.clip_l()
presets = pack.load_preset_dict()
for name in {**common.BASES, **common.FETCHED}:
    if name in results or (WANTED and name not in WANTED):
        continue
    started = time.time()
    try:
        base = common.Base(name)
    except Exception as error:
        results[name] = {"not built": str(error)[:120]}
        print(name, results[name], flush=True)
        continue
    results[name] = run(base, clip, presets)
    lines = [line for row in results[name]["loras"] for line in row["lines"].values()]
    print(f"{name}: {len(results[name]['loras'])} LoRAs tried, {len(results[name]['skipped'])} skipped, {len(lines)} lines, {sum(1 for line in lines if line.get('wrong') or 'stopped' in line)} with a wrong weight or a stop, "
          f"{time.time() - started:.0f} s, peak {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1048576:.1f} GB", flush=True)
    del base
    OUT.write_text(json.dumps(results, indent=1))
