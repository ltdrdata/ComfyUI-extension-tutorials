"""The order of the sub-blocks of a real SD1.5 LoRA as an Inspire Pack checkout sorts them, as one short hash: python -I order.py <pack>
Run it several times: each process has its own hash seed, as each start of ComfyUI has."""
import hashlib
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
pack = common.start(sys.argv[1])
import comfy.lora
base, clip = common.Base("SD1.5"), common.clip_l()
lora = common.load_lora(common.MODELS / "loras/SD1.5/cloth/EuropeanStyleDress.safetensors", None)
loaded = comfy.lora.load_lora(lora, comfy.lora.model_lora_keys_clip(clip.cond_stage_model, comfy.lora.model_lora_keys_unet(base.model, {})))
blocks = pack.sort_blocks(base.model, loaded)[-2]
names = [key if isinstance(key, str) else key[0] for _, patches in blocks for key, _ in patches]
_, _, populated = pack.LoraLoaderBlockWeight.load_lbw(base.patcher, clip, lora, False, 0, 4.0, 1.0, "1,0,0,0,0,0,0 0.1 0.2 0.3 0.4 0.5 0.6 0.7 0.8 0.9 1 1.1,0,0,0,0,0,0,0,0,0,0")
first = [name.split("transformer_blocks.0.")[-1].replace(".weight", "") if "transformer_blocks" in name else name.rsplit(".", 2)[-2] for name in names[60:72]]
print(Path(sys.argv[1]).name, hashlib.sha256("\n".join(names).encode()).hexdigest()[:12], "IN8:", " ".join(first))
