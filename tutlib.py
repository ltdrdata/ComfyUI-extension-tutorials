"""tutlib: loads an API prompt into the page, lays the nodes out, and exports the workflow with the page's own Export."""
import json
from pathlib import Path

from test_e2e_widget_catalog import export_workflow

HERE = Path(__file__).resolve().parent
LAYOUT = """(app, [positions, sizes]) => {
    for (const node of app.graph._nodes) {
        const id = String(node.id);
        if (positions[id]) node.pos = positions[id];
        if (sizes[id]) node.setSize(sizes[id]);
    }
    app.graph.setDirtyCanvas(true, true);
}"""


FIXED = """app => { for (const node of app.graph._nodes) for (const widget of node.widgets ?? []) if (widget.name === 'control_after_generate') widget.value = 'fixed'; }"""


def build(ui, proof, name, prompt, positions, sizes, before_export=None):
    api = HERE / "wf" / f"{name}.api.json"
    api.write_text(json.dumps(prompt, indent=1))
    ui.page.set_viewport_size({"width": 2400, "height": 1440})
    ui.new_workflow()
    ui.load_workflow(str(api), len(prompt))
    ui.app.evaluate(LAYOUT, [positions, sizes])
    ui.app.evaluate(FIXED)
    ui.page.wait_for_timeout(800)
    if before_export:
        before_export(ui)
    ui.app.evaluate(LAYOUT, [positions, sizes])
    ui.page.wait_for_timeout(500)
    out = HERE / "wf" / f"{name}.json"
    export_workflow(ui, out)
    graph = json.loads(out.read_text())
    proof.step(name, f"exported {len(graph['nodes'])} nodes, {len(graph['links'])} links")
