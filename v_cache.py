"""v_cache: Cache Bridge (Inspire) keeps a picture, gives it on later runs, and takes a new one after a flip of trigger."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rec import Rec

with Rec(sys.argv[1], HERE / "video", "cache-bridge") as r:
    page = r.page
    state = lambda step: r.note(f"{step}: seed {r.value(5, 'seed')}, trigger {r.value(7, 'trigger')}, picture {r.picture(8)}")
    r.load(HERE / "wf" / "cache-bridge-video.json", positions={"1": (0, 0), "2": (0, 150), "3": (0, 330), "4": (0, 480), "5": (370, 0), "6": (720, 0), "7": (720, 100), "8": (1080, 0)},
           sizes={"1": (310, 98), "2": (310, 130), "3": (310, 100), "4": (310, 106), "5": (290, 262), "6": (300, 46), "7": (300, 130), "8": (460, 380)})
    r.start()
    r.say("Run: the sampler makes a picture, and Cache Bridge keeps it under the key lighthouse", 2000)
    r.run(2500)
    state("first run")
    r.say("The seed is on randomize and has changed. Run again: the bridge gives the kept picture, the sampler does not run", 1800)
    r.run(2500)
    state("second run, seed changed")
    r.say("Click trigger. A flip in either direction makes the next run take a new picture")
    r.to(r.widget(7, "trigger"), 500); r.click(1200)
    r.run(2500)
    state("run after the flip")
    r.say("Without another flip, the bridge gives that picture again", 1200)
    r.run(2200)
    state("run without a flip")
    r.say("Mute the node at data, VAE Decode, with Ctrl+M. Nothing before the bridge is in the run, and it gives the kept picture")
    r.to(r.title(6), 500); r.click(700)
    page.keyboard.press("Control+m"); page.wait_for_timeout(1300)
    r.to(r.away, 300); r.click(500)
    r.run(3000)
    state("run with VAE Decode muted")
