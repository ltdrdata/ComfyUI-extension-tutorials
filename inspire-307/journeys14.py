# journeys14.py <out-name>: the ways a picture reaches Load Image (Inspire) other than a pick, on the page of PORT.
# Each journey ends with a Run and writes the IMAGE and the MASK the node gave. compare_journeys.py reads two such folders.
import base64, io, json, os, re, sys, time
from argparse import Namespace
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, "/mnt/teratera/git/impact-pack-prs3-drafts/tests")
from e2e_ui import browser_session  # noqa: E402
from test_e2e_preview_bridge import context_menu, edit_mask, point  # noqa: E402

BASE = "http://127.0.0.1:" + os.environ.get("PORT", "18201")
OUT = HERE / sys.argv[1]
OUT.mkdir(exist_ok=True)
only = sys.argv[2:]
NODE = "LoadImage //Inspire"


def workflow(count=1):
    wf = {}
    for n in range(count):
        k = n * 10
        wf[str(k + 1)] = {"class_type": NODE, "inputs": {"image": "verify-seed.png", "image_data": ""}}
        wf[str(k + 3)] = {"class_type": "PreviewImage", "inputs": {"images": [str(k + 1), 0]}}
        wf[str(k + 5)] = {"class_type": "MaskToImage", "inputs": {"mask": [str(k + 1), 1]}}
        wf[str(k + 7)] = {"class_type": "PreviewImage", "inputs": {"images": [str(k + 5), 0]}}
    path = OUT / f"wf-{count}.api.json"
    path.write_text(json.dumps(wf))
    return path, count * 4


def settle(ui, node_id, part):
    """Wait until the node shows a picture whose address holds `part` and image_data stays the same for a second."""
    return ui.page.evaluate("""async ({app, id, part}) => {
        const n = app.graph.getNodeById(id), w = n.widgets.find(w => w.name === 'image_data');
        let last, since = performance.now();
        for (const start = performance.now(); performance.now() - start < 20000;) {
            await new Promise(r => setTimeout(r, 100));
            const shown = n._img && n._img[0].src.includes(part) && n._img[0].complete;
            if (w._value !== last || !shown) { last = w._value; since = performance.now(); }
            else if (performance.now() - since > 1000) return {src: n._img[0].src.slice(0, 160), image: n.widgets.find(w => w.name === 'image').value};
        }
        return {src: n._img ? n._img[0].src.slice(0, 160) : null, timeout: true, image: n.widgets.find(w => w.name === 'image').value};
    }""", {"app": ui.app, "id": int(node_id), "part": part})


def run(ui, name, ids=("3", "7")):
    with ui.page.expect_response(lambda r: r.url.endswith("/prompt") and r.request.method == "POST") as submitted:
        ui.page.get_by_test_id("queue-button").click()
    response = submitted.value
    assert response.ok, response.text()[:300]
    pid = response.json()["prompt_id"]
    for _ in range(480):
        entry = ui.page.request.get(f"{BASE}/history/{pid}").json().get(pid)
        if entry is not None:
            break
        time.sleep(0.25)
    assert entry["status"]["status_str"] == "success", entry["status"]
    for key, nid in zip(("image", "mask"), ids):
        meta = entry["outputs"][nid]["images"][0]
        r = ui.page.request.get(f"{BASE}/view", params={k: meta[k] for k in ("filename", "subfolder", "type")})
        np.save(OUT / f"{name}-{key}.npy", np.asarray(Image.open(io.BytesIO(r.body())).convert("RGB")))
    ui.page.screenshot(path=str(OUT / f"{name}.png"))


def pick(ui, name, node_id="1"):
    ui.page.mouse.click(*point(ui, node_id, widget="image"))
    ui.page.get_by_role("menuitem", name=name, exact=True).click()
    return settle(ui, node_id, name)


def fresh(ui, count=1):
    ui.new_workflow()
    path, nodes = workflow(count)
    ui.load_workflow(str(path), nodes)


def j_mask_editor(ui):
    """A mask painted on an opaque picture in the MaskEditor and saved."""
    fresh(ui)
    pick(ui, "m-photo.png")
    painted = edit_mask(ui, 1, OUT, "mask-editor")
    np.save(OUT / "mask-editor-painted.npy", np.asarray(painted))
    state = settle(ui, "1", "clipspace")
    run(ui, "mask-editor")
    return state


def j_mask_editor_twice(ui):
    """The mask painted, saved, then the editor opened again on the saved picture and another mask saved."""
    fresh(ui)
    pick(ui, "m-photo.png")
    edit_mask(ui, 1, OUT, "mask-editor-twice-1")
    settle(ui, "1", "clipspace")
    painted = edit_mask(ui, 1, OUT, "mask-editor-twice-2", right=True)
    np.save(OUT / "mask-editor-twice-painted.npy", np.asarray(painted))
    ui.page.wait_for_timeout(500)
    state = settle(ui, "1", "clipspace")
    run(ui, "mask-editor-twice")
    return state


def j_mask_editor_transparent(ui):
    """The MaskEditor on a picture that already has transparent pixels."""
    fresh(ui)
    pick(ui, "m-rgba.png")
    painted = edit_mask(ui, 1, OUT, "mask-editor-transparent")
    np.save(OUT / "mask-editor-transparent-painted.npy", np.asarray(painted))
    state = settle(ui, "1", "clipspace")
    run(ui, "mask-editor-transparent")
    return state


def j_clipspace(ui):
    """Copy (Clipspace) on one node, Paste (Clipspace) on another."""
    fresh(ui, 2)
    pick(ui, "m-rgba.png", "1")
    context_menu(ui, 1, "Copy (Clipspace)")
    # The menu entry Paste (Clipspace) pasted nothing under this driver, on the server before the fix too: the function it stands for is called.
    ui.page.evaluate("""async () => { const {ComfyApp, app} = await import('/scripts/app.js'); ComfyApp.pasteFromClipspace(app.graph.getNodeById(11)); }""")
    state = settle(ui, "11", "data:image/png")
    run(ui, "clipspace", ("13", "17"))
    return state


def file_event(ui, node_id, name, kind):
    data = base64.b64encode((HERE / "files" / name).read_bytes()).decode()
    x, y = point(ui, node_id, menu=True)
    ui.page.mouse.click(x, y)  # select the node
    ui.page.evaluate("""({data, name, kind, x, y}) => {
        const bytes = Uint8Array.from(atob(data), c => c.charCodeAt(0));
        const transfer = new DataTransfer();
        transfer.items.add(new File([bytes], 'journey-' + kind + '-' + name, {type: 'image/png'}));
        if (kind === 'paste')
            document.dispatchEvent(new ClipboardEvent('paste', {clipboardData: transfer, bubbles: true, cancelable: true}));
        else {
            const target = document.elementFromPoint(x, y + 60);
            for (const type of ['dragenter', 'dragover', 'drop'])
                target.dispatchEvent(new DragEvent(type, {dataTransfer: transfer, bubbles: true, cancelable: true, clientX: x, clientY: y + 60}));
        }
    }""", {"data": data, "name": name, "kind": kind, "x": x, "y": y})
    return settle(ui, node_id, f"journey-{kind}")


def j_paste(ui):
    """A picture pasted from the clipboard onto the selected node."""
    fresh(ui)
    state = file_event(ui, "1", "m-rgba.png", "paste")
    run(ui, "paste")
    return state


def j_drop(ui):
    """A file dropped on the node."""
    fresh(ui)
    state = file_event(ui, "1", "m-rgba.png", "drop")
    run(ui, "drop")
    return state


def j_saved_workflow(ui):
    """A workflow saved after a pick, loaded again: the node keeps its picture and gives it."""
    fresh(ui)
    pick(ui, "m-rgba.png")
    saved = ui.app.evaluate("app => JSON.stringify(app.graph.serialize())")
    path = OUT / "saved-workflow.json"
    path.write_text(saved)
    ui.new_workflow()
    ui.load_workflow(str(path), 4)
    ui.page.wait_for_timeout(1500)
    state = ui.app.evaluate("""app => { const n = app.graph._nodes.find(n => n.type === 'LoadImage //Inspire'); const v = n.widgets.find(w => w.name === 'image_data')._value; return {ids: app.graph._nodes.map(n => [n.id, n.type]), stored: v.length}; }""")
    ids = {t: str(i) for i, t in state["ids"]}
    previews = [str(i) for i, t in state["ids"] if t == "PreviewImage"]
    run(ui, "saved-workflow", tuple(sorted(previews, key=int)))
    return state


def j_data_pick(ui):
    """#DATA picked after a file: the picture stays."""
    fresh(ui)
    pick(ui, "m-rgba.png")
    ui.page.mouse.click(*point(ui, "1", widget="image"))
    ui.page.get_by_role("menuitem", name="#DATA", exact=True).click()
    ui.page.wait_for_timeout(1500)
    run(ui, "data-pick")
    return {"image": ui.app.evaluate("app => app.graph.getNodeById(1).widgets.find(w => w.name === 'image').value")}


journeys = {f.__name__[2:].replace("_", "-"): f for f in (j_mask_editor, j_mask_editor_twice, j_mask_editor_transparent, j_clipspace, j_paste, j_drop, j_saved_workflow, j_data_pick)}
report = {}
for name, journey in journeys.items():
    if only and name not in only:
        continue
    args = Namespace(base_url=BASE, browser_channel="chrome", headed=False, timeout=120, artifacts=OUT / "pw" / name)
    try:
        with browser_session(args) as ui:
            report[name] = {"done": True, "state": journey(ui)}
    except BaseException as e:  # a journey that fails says so and the next one runs
        report[name] = {"done": False, "error": str(e).splitlines()[0][:300] if str(e) else type(e).__name__}
    print(name, json.dumps(report[name], ensure_ascii=False)[:400], flush=True)
(OUT / ("journeys.json" if not only else "journeys-" + "-".join(only) + ".json")).write_text(json.dumps(report, indent=1, ensure_ascii=False))
