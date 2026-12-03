"""v_switch: the button of the selection toolbox selects a node in the Inversed Switch (Any) and the Switch (Any) it lies between."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rec import Rec

BUTTON = '[data-testid="selection-toolbox"] button[aria-label="Impact: Select in the linked switches"]'
ROWS = ".litecontextmenu .litemenu-entry"
SELECTS = "() => Object.fromEntries(window.app.graph.nodes.filter(n => n.widgets?.some(w => w.name === 'sel_mode')).map(n => [n.type, n.widgets.find(w => w.name === 'select').value]))"

with Rec(sys.argv[1], HERE / "video", "switch-toolbox") as r:
    page = r.page
    button, rows = page.locator(BUTTON), page.locator(ROWS)
    r.load(HERE / "wf" / "switch-toolbox.json", positions={"1": (0, 0), "2": (320, 40), "3": (610, 0), "4": (610, 110), "5": (610, 260), "6": (910, 40), "7": (1200, 0)},
           sizes={"1": (260, 300), "2": (230, 150), "3": (240, 46), "4": (240, 82), "5": (240, 82), "6": (230, 190), "7": (330, 300)})
    r.start()
    r.note(f"start: {page.evaluate(SELECTS)}")
    r.say("Inversed Switch (Any) sends the picture to output1, and Switch (Any) takes input1. A bar marks both", 2600)
    r.run(2200)
    r.say("Select Detect Edges (Canny). The toolbox has a button for the switches it is linked to")
    r.to(r.title(4)); r.click(900)
    r.over(button, 1900)
    r.say("The button opens a menu with both switches")
    r.click(1000)
    r.note(f"menu: {[e.inner_text() for e in rows.all() if e.inner_text()]}")
    r.over(rows.filter(has_text="Inversed Switch"), 800)
    r.over(rows.filter(has_text="Switch (Any): input2"), 800)
    r.say("All selects the node in both: the bars move to output2 and input2")
    r.over(rows.filter(has_text="All"), 900); r.click(1800)
    r.note(f"after All: {page.evaluate(SELECTS)}")
    r.to(r.away, 300)
    r.say("Run: only the Canny branch runs, and the preview shows its edges", 600)
    r.run(3000)
