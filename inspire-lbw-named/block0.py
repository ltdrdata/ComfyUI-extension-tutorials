"""The weight names inside the first block of each stack of a base model: python -I block0.py <pack> name ..."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import common
common.start(sys.argv[1])
for name in sys.argv[2:]:
    file = {**common.BASES, **common.FETCHED}[name][0]
    if not (common.MODELS / file).exists():
        print(name, "| not here yet"); continue
    base = common.Base(name)
    for stack, info in base.stacks.items():
        if not info["children"]:
            continue
        first = min(info["numbers"])
        names = [key[len(f"diffusion_model.{stack}.{first}."):] for key in base.order if key.startswith(f"diffusion_model.{stack}.{first}.")]
        print(f"{name} | {stack} x{max(info['numbers']) + 1} | " + " ".join(n.replace(".weight", "") for n in names if not n.endswith(".bias")))
