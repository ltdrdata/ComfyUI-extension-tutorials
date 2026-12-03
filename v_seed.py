"""v_seed: Global Seed (Inspire) gives one seed to every sampler at each Run."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rec import Rec

with Rec(sys.argv[1], HERE / "video", "global-seed") as r:
    state = lambda step: r.note(f"{step}: Global Seed {r.value(11, 'value')}, KSampler {r.value(5, 'seed')}, KSampler (Advanced) {r.value(6, 'noise_seed')}, Seed Logger {r.value(12, 'seed')}, pictures {r.picture(9)} {r.picture(10)}")
    r.load("<tutorials>/ComfyUI-Inspire-Pack/workflow/global-seed.png", only=[11, 12, 5, 6, 9, 10],
           positions={"11": (0, 0), "12": (0, 190), "5": (400, 0), "6": (400, 330), "9": (790, 0), "10": (1170, 0), "1": (0, 1500), "2": (500, 1500), "3": (1000, 1500), "4": (1500, 1500), "7": (2000, 1500), "8": (2400, 1500)},
           sizes={"11": (340, 130), "12": (340, 230), "5": (330, 262), "6": (330, 334), "9": (340, 560), "10": (340, 560)})
    r.start()
    state("start")
    r.say("Three nodes hold three seeds: 1, 2 and 3. Global Seed holds 102, with increment", 3000)
    r.say("Run: Global Seed adds 1 and gives 103 to every seed, without a link", 600)
    r.run(2800, timeout=300000)
    state("after the first Run")
    r.say("Both samplers used 103, so the two cfg values are compared on one scene", 2600)
    r.say("Run again: every seed becomes 104, and both pictures change together", 600)
    r.run(3200, timeout=300000)
    state("after the second Run")
