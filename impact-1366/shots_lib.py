"""shots_lib.py: what the three shot scripts share. A page of an isolated server in Chrome: load an API workflow, lay the
nodes out, run with the Run button, wait until the previews show, take the screenshot."""
import io
import json
import sys
import time
from argparse import Namespace
from pathlib import Path

from PIL import Image

sys.path.insert(0, "/mnt/teratera/git/impact-pack-prs3-drafts/tests")
from e2e_ui import browser_session  # noqa: E402


def session(port, artifacts, width=1900, height=1200):
    args = Namespace(base_url=f"http://127.0.0.1:{port}", browser_channel="chrome", headed=False, timeout=600, artifacts=Path(artifacts))
    return browser_session(args)


def load(ui, path, prompt):
    Path(path).write_text(json.dumps(prompt, indent=1))
    ui.new_workflow()
    ui.load_workflow(str(path), len(prompt))


def lay_out(ui, places):
    """places: {node id: (x, y, width, height, title or None)}"""
    ui.app.evaluate("""(app, places) => {
        for (const [id, [x, y, w, h, title]] of Object.entries(places)) {
            const node = app.graph.getNodeById(Number(id));
            node.pos = [x, y];
            node.size = [w, h];
            if (title) node.title = title;
        }
        app.canvas.setDirty(true, true);
    }""", {str(k): list(v) for k, v in places.items()})
    fit(ui)


def fit(ui):
    ui.app.evaluate("app => { app.canvas.deselectAll(); app.canvas.setDirty(true, true); }")  # Fit View fits the selection when there is one
    ui.page.get_by_role("button", name="Fit View (.)", exact=True).click()
    ui.page.wait_for_timeout(800)


def run(ui, expect_success=True):
    with ui.page.expect_response(lambda r: r.url.endswith("/prompt") and r.request.method == "POST") as submitted:
        ui.page.get_by_test_id("queue-button").click()
    response = submitted.value
    assert response.ok, response.text()[:400]
    pid = response.json()["prompt_id"]
    deadline = time.monotonic() + 600
    while time.monotonic() < deadline:
        entry = ui.page.request.get(f"{ui.base_url}/history/{pid}").json().get(pid)
        if entry is not None:
            if expect_success:
                assert entry["status"]["status_str"] == "success", entry["status"]
            return entry
        time.sleep(0.25)
    raise TimeoutError(pid)


def output_image(ui, entry, node_id, index=0):
    meta = entry["outputs"][str(node_id)]["images"][index]
    r = ui.page.request.get(f"{ui.base_url}/view", params={k: meta[k] for k in ("filename", "subfolder", "type")})
    return Image.open(io.BytesIO(r.body())).convert("RGB")


def previews_shown(ui, entry):
    outputs = {node: len(output["images"]) for node, output in entry["outputs"].items() if output.get("images")}
    ui.page.wait_for_function("""({app, outputs}) => Object.entries(outputs).every(([id, count]) => {
        const images = app.graph.getNodeById(Number(id))?.imgs;
        return images?.length === count && images.every(image => image.complete && image.naturalWidth > 0);
    })""", arg={"app": ui.app, "outputs": outputs})
    ui.page.wait_for_timeout(700)
