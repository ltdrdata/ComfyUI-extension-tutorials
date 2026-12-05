"""The numbered parts of each fetched base model, read from its real file: python -I stacks.py <Inspire Pack checkout> [name ...]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import common

common.start(sys.argv[1])
for name in sys.argv[2:] or common.FETCHED:
    file = common.FETCHED.get(name, common.BASES.get(name))[0]
    if not (common.MODELS / file).exists():
        print(name, "| not here yet")
        continue
    try:
        base = common.Base(name)
    except Exception as error:
        print(name, "| NOT BUILT:", str(error)[:120])
        continue
    print(f"{name} [{type(base.model).__name__}] " + " | ".join(f"{stack}({max(info['numbers']) + 1}):{','.join(list(info['children'])[:9])}" for stack, info in base.stacks.items() if info["children"]), flush=True)
    del base
