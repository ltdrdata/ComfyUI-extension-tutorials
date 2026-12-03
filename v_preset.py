"""v_preset: the preset widget of SamplingSizeDetailerHookProvider fills in the resolutions."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rec import Rec

with Rec(sys.argv[1], HERE / "video", "sampling-size-preset") as r:
    state = lambda step: r.note(f"{step}: {r.value(6, 'resolutions').split()}")
    r.load(HERE / "wf" / "hooks-sampling-size.json", only=[6, 7, 16, 8], area=(70, 115, 1265, 610))
    r.start()
    state("start")
    r.say("resolutions lists the sizes that the Detailer may sample a crop at", 2200)
    r.say("preset fills in the set of a model. SDXL has nine sizes")
    r.pick(6, "preset", "SDXL", 2000)
    state("SDXL")
    r.say("Z-Image has eleven")
    r.pick(6, "preset", "Z-Image", 2000)
    state("Z-Image")
    r.say("A CoreML preset is one size: every crop is sampled at it")
    r.pick(6, "preset", "CoreML 512x768", 2000)
    state("CoreML 512x768")
    r.say("SD1.5 again. The list is text: edit it to add or remove a size")
    r.pick(6, "preset", "SD1.5", 2400)
    state("SD1.5")
