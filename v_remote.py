"""v_remote: Remote Int and Remote Boolean set widgets of other nodes when the prompt is queued."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rec import Rec

with Rec(sys.argv[1], HERE / "video", "logic-remote") as r:
    state = lambda step: r.note(f"{step}: select {r.value(7, 'select')}, cond {r.value(8, 'cond')}, switch gave {r.text(9)!r}, branch gave {r.text(10)!r}")
    r.setting("Comfy.NodeBadge.NodeIdBadgeMode", "Show all")
    r.load("<tutorials>/ComfyUI-Impact-Pack/workflow/logic-remote.png")
    r.start()
    state("start")
    r.say("select of the switch (node 7) is 1, and cond of the branch (node 8) is false", 2800)
    r.say("Remote Int names node 7 and select with 2. Remote Boolean names node 8 and cond with true", 3000)
    r.say("Run: the server sets both widgets before any node runs", 600)
    r.run(1500)
    r.say("select is 2 and cond is true. The same run already used them: a green apple, on a wooden table", 3800)
    state("after Run")
    r.setting("Comfy.NodeBadge.NodeIdBadgeMode", "None")
