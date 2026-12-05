"""What the tutorial says of LoRA Block Weight, run on the code: python measure.py <Inspire checkout> <out.json> [case ...]
Each case is a real base model and a real LoRA file; each line goes through load_lbw, and the notes the node would send are kept."""
import json
import sys
from pathlib import Path

sys.path.insert(0, "/mnt/teratera/git/impact-pack-verify-work/lbw-26/named")
import common

PACK, OUT, WANTED = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
pack = common.start(PACK)
import comfy.lora
import comfy.sd
import comfy.utils

sent = []
pack.warn_on_node = lambda notes, lora: sent.append((notes, lora))
L = common.MODELS / "loras"

SD15 = [
    "1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1", ("1,A,A,A,a,a,a,B,B,B,b,b,b,0,0,0,0", {"A": 2.0, "B": 0.6}), ("1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0", {"inverse": True}), "SD-OUTALL", "SD-ALL", "SD-NONE", "SD-INALL",
    "MYTEST:1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1",
    "%default=0, base=0.5, in=0.3, in1-3=1.0", "% mid=0.4, default=0.2, in1-3=0.7, out4=1.0",
    ("B7.SUB7:0,0,0,0,0,0, 0 0 0 0 0 0 A 0 0 0 0 0 ,0,0,0,0,0,0,0,0,0,0", {"A": 1.0}),
    "%out=1, out2=0.5", "%out2=0.5, out=1", "%default=0, base=1, in=1", "%default=0, base=1, out=1", "%default=0, out=A", "%default=0, out=-1", ("%default=1, out=2", {"inverse": True}),
    "%in7=1", "%default=0, double=1", "FLUX-ALL", "1,1,1,1,1,1,1,1,1,1", "1", "1,0 1 1 1 1 1 1 1 1 1 1 1 1 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1", "1,0 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1",
    "%default=0, base=1, all=1", "%all=0.5", "%default=0, all=1",
    "ALL-FRONT-HALF", "ALL-BACK-HALF", "ALL-1of3", "ALL-2of3", "ALL-3of3", "IN-ALL", "MID-ALL", "OUT-ALL", "DOUBLE-ALL", "SINGLE-ALL",
    "%default=0, base=1, all1of2=1", "%default=0, base=1, all2of2=1", "%default=0, base=1, out1of2=1", "%default=0, base=1, out2of2=1", "%default=0, base=1, all2-3of3=1",
    "%default=0, base=1, IN7-8=1, MID=1, OUT3-5=1", "%default=0, base=1, IN3=1", "%default=0, base=1, in3=1", "%default=0, base=1, IN4=1", "%default=0, base=1, out1=1", "%default=0, base=1, OUT3=1",
    "%default=0, base=1, MID1=1", "%default=0, base=1, mid1=1", "%default=0, base=1, IN=1",
    "%all=~[1,0.5,0]", "%default=0, base=1, out=~[1,0]", "%default=0, base=1, out=[1,0.8,0.6]", "%default=0, base=1, out=[1,0.8,0.6,0.4,0.2,0.1,0.9,0.7,0.5,0.3,0.05]",
    "%default=0, base=1, IN8=[0 0 0 0 0 0 1 0 0 0 0 0]", "%default=0, base=1, IN8=[0 1]", "%default=0, base=1, in=[1 0, 0 1]",
    "%all.cross=0", "%all.attn2.to_v=0", "%default=0, base=1, IN8.attn2=1", "%all.self=0.5, all.ff=0.2", "%default=0, base=1, IN8.to_v=1", "%default=0, base=1, IN8.proj_in=1",
    "%default=0, base=1, IN8.attn2=[1 0.5]", "%all.text=0",
    "%SD-OUTALL, MID=0.5", "%SD-INALL, base=0", "%ALL-BACK-HALF, all.cross=0.5", "%default=0, base=1, IN-ALL, MID=0.5", "%SD-ROUT, in=0",
    "%mid=-1", "%bogus=1", "%IN99=1", "%in9=1", "%double=1", "%single.cross=0.5", "%ALL=1", "%all=1abc", "%out=A", "%out", "x", "NO-SUCH-PRESET",
    "%default=0, base=1, layer=1",
    "%IN-ALL, MID=0.5", "%default=0, base=1, IN8.ff.net.2=1", "%default=0, base=1, IN8.self=1", "%default=0, base=1, IN8.cross=1", "%default=1", "%default=0, base=1, all1of3=1",
    "%default=0, base=1, in1-3=1", "%default=0, base=1, OUT3-5=1", "%default=0, base=1, all2of3=1", "%default=0, base=1, MID=1", "%default=0, base=1, mid=1",
]
FLUX = [
    "1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1", "FLUX-ALL", "%default=0, base=1, single=1", "%default=0, base=1, double=1", "ALL-FRONT-HALF", "ALL-BACK-HALF", "ALL-2of3", "DOUBLE-ALL", "SINGLE-ALL", "IN-ALL",
    "%default=0, base=1, DOUBLE0-6=1, SINGLE12=1", "%layer=0.5", "%double.text=0", "%double.image=0", "%single.linear1=0", "%in=1", "%all.cross=0.5", "%default=0, base=1, double1of3=1",
    "%all=~[1,0.5,0]", "ALL-1of3", "%default=0, base=1, all1of3=1", "%default=1", "%default=0, single1-5=1", "%DOUBLE25=1", "%single.text=0", "%default=0, base=1, double.img_attn=1", "%SD-OUTALL, MID=0.5",
]
ZIMAGE = [
    "1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1", "ZIMAGE-ALL", "ZIMAGE-11to20", "%default=0, base=1, layer11-20=1", "%default=0, base=1, LAYER10-19=1", "%default=0, base=1, single11-20=1", "ALL-2of3", "ALL-BACK-HALF",
    "%default=0, base=1, layer=1", "%default=0, base=1, single=1", "SINGLE-ALL", "DOUBLE-ALL", "%all.attention=0", "%all.self=0", "%all.ff=0", "%all=~[0,1]",
]
ANY = [
    "1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1", "ALL-FRONT-HALF", "ALL-BACK-HALF", "ALL-1of3", "DOUBLE-ALL", "SINGLE-ALL", "IN-ALL", "%default=0, base=1, double=1", "%default=0, base=1, single=1",
    "%double.text=0", "%double.image=0", "%all.cross=0.5", "%all.self=0.5", "%all.ff=0.5", "%default=0, base=1, SINGLE0-9=1", "%default=0, base=1, DOUBLE0-11=1", "%all=~[1,0.5,0]", "%layer=0.5",
]
CASES = {
    "SD1.5": ("checkpoint", "checkpoints/SD1.5/epicrealism_naturalSinRC1VAE.safetensors", L / "SD1.5/cloth/EuropeanStyleDress.safetensors", SD15),
    "FLUX.1": ("base", "FLUX.1", L / "FLUX1/person/GC Mai Shiranui.safetensors", FLUX),
    "Z-Image": ("base", "Z-Image", L / "z_image_turbo_childrens_drawings.safetensors", ZIMAGE),
    "SD3 medium": ("base", "SD3 medium", None, ANY),
    "Wan 2.1 T2V 14B (GGUF)": ("base", "Wan 2.1 T2V 14B (GGUF)", L / "characters/wan14b/wan_frieren_v1.safetensors", ANY),
    "Qwen-Image": ("base", "Qwen-Image", L / "characters/qwen/qwen_frieren_v1.safetensors", ANY),
    "SDXL": ("base", "SDXL", L / "SDXL/style/Ice.safetensors", ["1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1", "SDXL-OUTALL", "SDXL-ALL", "ALL-BACK-HALF", "OUT-ALL", "%default=0, base=1, out=1", "%all.cross=0.5", "%all.self=0.5", "%all.ff=0.5"]),
}

results = json.loads(OUT.read_text()) if OUT.exists() else {}
for name, (kind, source, lora_path, lines) in CASES.items():
    if WANTED and name not in WANTED:
        continue
    if kind == "checkpoint":
        model, clip = comfy.sd.load_checkpoint_guess_config(str(common.MODELS / source), output_vae=False, output_clip=True)[:2]
    else:
        base = common.Base(source)
        model, clip = base.patcher, common.clip_l()
        if lora_path is None:
            lora_path = next(path for label, path, keys in common.loras_for(source) if path is not None)
    lora = comfy.utils.load_torch_file(str(lora_path), safe_load=True)
    loaded = comfy.lora.load_lora(lora, comfy.lora.model_lora_keys_clip(clip.cond_stage_model, comfy.lora.model_lora_keys_unet(model.model, {})))
    layout, blocks, others = pack.sort_blocks(model.model, loaded)
    row = results[name] = {"lora": str(lora_path), "weights": len(loaded), "layout": [list(item) for item in layout], "base weights": len(others),
                           "blocks": [[pack.block_id(layout, stack, number), [pack.name_in_block(key[0] if isinstance(key, tuple) else key, stack) for key, _ in patches]] for (stack, number), patches in blocks],
                           "block info": pack.LoraBlockInfo.extract_info(model, clip, lora), "lines": {}}
    for line in lines:
        line, options = line if isinstance(line, tuple) else (line, {})
        sent.clear()
        common.Warnings.seen.clear()
        try:
            weights, muted, populated = pack.LoraLoaderBlockWeight.load_lbw(model, clip, lora, options.get("inverse", False), 5, options.get("A", 4.0), options.get("B", 1.0), line)
        except Exception as error:
            row["lines"][line + (" " + json.dumps(options) if options else "")] = {"stopped": f"{type(error).__name__}: {error}"}
            continue
        row["lines"][line + (" " + json.dumps(options) if options else "")] = {
            "populated": populated, "applied": len(weights), "muted": len(muted),
            "notes": [list(note) for notes, _ in sent for note in notes], "log": list(common.Warnings.seen)}
    OUT.write_text(json.dumps(results, indent=1))
    print(name, len(row["lines"]), "lines", flush=True)
    del model
