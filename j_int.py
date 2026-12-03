"""j_int: what the range of an ImpactInt linked to select is, in the two tutorial examples that name an input without a link and after a link made by hand."""
import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_e2e_switches import link
from tutlib import HERE

T = Path("<tutorials>/ComfyUI-Impact-Pack/workflow")
INTS = """app => app.graph._nodes.filter(n => n.type === 'ImpactInt').map(n => ({id: n.id, value: n.widgets[0].value, min: n.widgets[0].options.min, max: n.widgets[0].options.max,
    to: (n.outputs[0].links ?? []).map(l => { const k = app.graph.links.get ? app.graph.links.get(l) : app.graph.links[l]; const t = app.graph.getNodeById(k.target_id); return [t.type, t.inputs[k.target_slot].name, t.inputs.filter(i => i.name.startsWith('input') && i.link != null).length]; })}))"""


def run(ui, proof):
    for name in ("logic-ifnone.png", "logic-switch-none.png"):
        count = len(json.loads(Image.open(T / name).text["workflow"])["nodes"])
        ui.new_workflow()
        ui.load_workflow(str(T / name), count, check_node_errors=False)
        ui.page.wait_for_timeout(1500)
        proof.step(name, f"after loading: {ui.app.evaluate(INTS)}")
    ui.new_workflow()
    ui.load_workflow(str(HERE / "wf" / "switch-toolbox.json"), 7)
    ui.page.set_viewport_size({"width": 1900, "height": 900})
    ui.page.wait_for_timeout(500)
    number = int(ui.add_node("ImpactInt", "ImpactInt", 500, 780))
    proof.step("new", f"a new ImpactInt: {ui.app.evaluate(INTS)}")
    link(ui, number, 6, "select")
    ui.page.wait_for_timeout(800)
    proof.step("linked to Switch (Any)", f"{ui.app.evaluate(INTS)}")
    link(ui, number, 2, "select")
    ui.page.wait_for_timeout(800)
    proof.step("linked to Inversed Switch (Any) too", f"{ui.app.evaluate(INTS)}")
    proof.shot("int")
