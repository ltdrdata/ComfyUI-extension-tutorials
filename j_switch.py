"""j_switch: the toolbox button that selects a node in the switches it is linked to, and the bar of Inversed Switch (Any)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_e2e_switches import MENU_ROWS, PICK, click_title, menu_rows, selects
from test_e2e_widget_catalog import export_workflow
from shot import close_other_tabs
from tutlib import HERE, build

PROMPT = {
    "1": {"class_type": "LoadImage", "inputs": {"image": "sam-two-people.png"}},
    "2": {"class_type": "ImpactInversedSwitch", "inputs": {"select": 1, "sel_mode": False, "input": ["1", 0]}},
    "3": {"class_type": "ImageInvert", "inputs": {"image": ["2", 0]}},
    "4": {"class_type": "Canny", "inputs": {"low_threshold": 0.4, "high_threshold": 0.8, "image": ["2", 1]}},
    "5": {"class_type": "ImageBlur", "inputs": {"blur_radius": 15, "sigma": 5.0, "image": ["2", 2]}},
    "6": {"class_type": "ImpactSwitch", "inputs": {"select": 1, "sel_mode": False, "input1": ["3", 0], "input2": ["4", 0], "input3": ["5", 0]}},
    "7": {"class_type": "PreviewImage", "inputs": {"images": ["6", 0]}},
}
POSITIONS = {"1": (0, 0), "2": (420, 60), "3": (800, 0), "4": (800, 130), "5": (800, 290), "6": (1180, 60), "7": (1560, 0)}
SIZES = {"1": (340, 330), "2": (300, 150), "3": (300, 46), "4": (300, 82), "5": (300, 82), "6": (300, 190), "7": (460, 330)}
VIEW = """(app, [x, y, scale]) => { app.canvas.ds.scale = scale; app.canvas.ds.offset = [x, y]; app.canvas.setDirty(true, true); }"""
STATE = "app => app.graph._nodes.map(n => [n.id, n.type, (n.inputs ?? []).map(i => [i.name, i.link]), (n.outputs ?? []).map(o => [o.name, (o.links ?? []).length])])"


def shown(ui, node_id):
    ui.page.wait_for_function("""({app, id}) => { const images = app.graph.getNodeById(id)?.imgs; return images?.length && images.every(i => i.complete && i.naturalWidth > 0); }""", arg={"app": ui.app, "id": node_id})
    ui.page.wait_for_function("() => document.querySelectorAll('.p-toast-message').length === 0", timeout=60000)
    ui.page.wait_for_timeout(1200)


def shot(ui, name):
    ui.page.screenshot(path=str(HERE / "out" / f"{name}.png"))


def run(ui, proof):
    build(ui, proof, "switch-toolbox", PROMPT, POSITIONS, SIZES)
    ui.page.set_viewport_size({"width": 1900, "height": 640})
    close_other_tabs(ui.page, "switch-toolbox")
    ui.app.evaluate(VIEW, [110, 190, 0.85])
    ui.page.wait_for_timeout(800)
    ui.run()
    shown(ui, 7)
    proof.step("before", f"select of each switch: {selects(ui)}")
    click_title(ui, 4)
    button = ui.page.locator(PICK)
    button.wait_for(state="visible")
    button.hover()
    ui.page.wait_for_timeout(1200)
    shot(ui, "switch-toolbox-button")
    button.click()
    ui.page.locator(MENU_ROWS).first.wait_for(state="visible")
    ui.page.wait_for_timeout(500)
    proof.step("menu", f"rows of the menu: {menu_rows(ui)}")
    shot(ui, "switch-toolbox-menu")
    ui.page.locator(MENU_ROWS).filter(has_text="All").click()
    proof.step("picked", f"select of each switch after All: {selects(ui)}")
    ui.page.mouse.click(700, 600)
    ui.page.wait_for_timeout(500)
    entry = ui.run()
    (HERE / "out" / "switch-toolbox-picked.history.json").write_text(json.dumps(entry, default=str))
    shown(ui, 7)
    ui.page.mouse.move(1890, 630)
    ui.page.wait_for_timeout(800)
    shot(ui, "switch-toolbox-picked")
    export_workflow(ui, HERE / "wf" / "switch-toolbox-picked.json")
