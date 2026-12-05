"""How much of a LoRA file a base model takes, and its blocks: python -I lora_fit.py <pack> "<base>=<lora under models/loras>" ..."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
pack = common.start(sys.argv[1])
import comfy.lora
clip = common.clip_l()
for pair in sys.argv[2:]:
    name, file = pair.split("=", 1)
    path = common.MODELS / "loras" / file
    if not path.exists():
        print(name, "| not here yet:", file); continue
    base = common.Base(name)
    lora = common.load_lora(path, None)
    loaded = comfy.lora.load_lora(lora, comfy.lora.model_lora_keys_clip(clip.cond_stage_model, comfy.lora.model_lora_keys_unet(base.model, {})))
    layout, blocks, others = pack.sort_blocks(base.model, loaded)
    ids = [pack.block_id(layout, stack, number) for (stack, number), _ in blocks]
    print(f"{name} | {file} | {len(lora)} tensors, {len(loaded)} weights taken, {len(blocks)} blocks ({ids[0] if ids else ''}..{ids[-1] if ids else ''}), {len(others)} outside", flush=True)
    del base
