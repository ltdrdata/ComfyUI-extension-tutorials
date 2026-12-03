"""v_int: an ImpactInt linked to the select of switches takes their range."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rec import Rec

INT = "() => { const w = window.app.graph.getNodeById(8).widgets[0]; return `value ${w.value}, range ${w.options.min}..${w.options.max}`; }"

with Rec(sys.argv[1], HERE / "video", "impactint-range") as r:
    page = r.page
    r.load(HERE / "wf" / "impactint-range.json", positions={"1": (0, 0), "2": (320, 40), "3": (610, 0), "4": (610, 110), "5": (610, 260), "6": (910, 40), "7": (1200, 0), "8": (320, 290)},
           sizes={"1": (260, 300), "2": (230, 150), "3": (240, 46), "4": (240, 82), "5": (240, 82), "6": (230, 190), "7": (330, 300), "8": (230, 58)})
    r.start()
    r.note(f"start: {page.evaluate(INT)}")
    r.say("A new ImpactInt holds 0, a number that no switch has", 2200)
    r.say("Link it to select of Switch (Any): it becomes 1 and takes the range of the switch, 1 to 3")
    r.drag(r.slot(8, 0, False), r.slot(6, "select", True), 2000)
    r.note(f"linked to Switch (Any): {page.evaluate(INT)}")
    r.say("Link it to select of Inversed Switch (Any) too. One number now sets both")
    r.drag(r.slot(8, 0, False), r.slot(2, "select", True), 1800)
    r.note(f"linked to both: {page.evaluate(INT)}")
    r.say("Type 9: the switches have three, so it becomes 3")
    r.type_number(8, "value", 9, 2000)
    r.note(f"after typing 9: {page.evaluate(INT)}")
    r.to(r.away, 300)
    r.say("Run: the Blur branch runs. With select linked, a weaker bar marks what the run took", 600)
    r.run(3200)
    r.note(f"after Run: {page.evaluate(INT)}")
