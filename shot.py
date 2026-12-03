"""Loads a workflow file into the ComfyUI page through the file input, runs it, takes a screenshot of the whole graph,
embeds a workflow in the PNG, and loads the PNG back on a fresh page to count its nodes.

Usage:
  python shot.py run <base-url> <run.json> <out.png> <embed.json> [scale]
  python shot.py check <base-url> <png>
"""
import json
import sys
import time
from pathlib import Path

from PIL import Image
from PIL.PngImagePlugin import PngInfo
from playwright.sync_api import sync_playwright

READY = "() => window.app && window.app.graph && window.LiteGraph && Object.keys(LiteGraph.registered_node_types).length > 100"
SETTINGS = """async () => { const s = app.extensionManager.setting; await s.set('Comfy.Locale', 'en'); await s.set('Comfy.TutorialCompleted', true);
    for (const [k, v] of [['LiteGraph.Canvas.MinFontSizeForLOD', 1], ['Comfy.Minimap.Visible', false], ['Comfy.Graph.CanvasInfo', false]]) try { await s.set(k, v); } catch (e) {} }"""
FIT = """([x0, y0, scale, left, top]) => { app.canvas.ds.scale = scale; app.canvas.ds.offset = [-x0 + left / scale, -y0 + top / scale]; app.canvas.setDirty(true, true); }"""
TABS = "() => document.querySelectorAll('[data-testid=workflow-tab]').length"
LEFT, TOP = 90, 125


def bounds(graph):
    boxes = [(n["pos"][0], n["pos"][1] - 40, n["pos"][0] + n["size"][0], n["pos"][1] + n["size"][1]) for n in graph["nodes"]]
    return min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)


def open_page(browser, base, width=1600, height=1000):
    context = browser.new_context(viewport={"width": width, "height": height}, locale="en-US")
    page = context.new_page()
    page.goto(base)
    page.wait_for_function(READY, timeout=120000)
    page.evaluate(SETTINGS)
    page.reload()
    page.wait_for_function(READY, timeout=120000)
    page.wait_for_timeout(3000)
    page.keyboard.press("Escape")
    page.wait_for_timeout(500)
    return page


def load(page, file, count):
    page.locator("#comfy-file-input").set_input_files(str(file))
    page.wait_for_function("count => !app.configuringGraph && app.graph._nodes.length === count && app.graph._nodes.every(n => !n.has_errors)", arg=count, timeout=60000)
    page.wait_for_timeout(1500)
    close_other_tabs(page, Path(file).name.split(".")[0])


def close_other_tabs(page, keep):
    tabs = page.get_by_test_id("workflow-tab")
    for _ in range(tabs.count()):
        other = tabs.filter(has_not_text=keep)
        if other.count() == 0:
            break
        other.first.hover()
        other.first.get_by_test_id("close-workflow-button").click()
        page.wait_for_timeout(800)
        dialog = page.locator(".p-dialog")
        if dialog.count():
            print("dialog:", dialog.first.inner_text().replace("\n", " | "))
            dialog.first.get_by_role("button", name="No", exact=True).click()
            page.wait_for_timeout(800)
    page.mouse.move(5, 500)
    page.wait_for_timeout(500)
    assert tabs.count() == 1, tabs.count()


def run(base, run_json, out_png, embed_json, scale):
    graph = json.loads(Path(run_json).read_text())
    x0, y0, x1, y1 = bounds(graph)
    width, height = int((x1 - x0) * scale) + LEFT + 60, int((y1 - y0) * scale) + TOP + 80
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = open_page(browser, base, max(width, 1000), max(height, 600))
        load(page, run_json, len(graph["nodes"]))
        page.evaluate(FIT, [x0, y0, scale, LEFT, TOP])
        with page.expect_response(lambda r: r.url.endswith("/prompt") and r.request.method == "POST") as submitted:
            page.get_by_test_id("queue-button").click()
        assert submitted.value.ok, submitted.value.text()
        prompt_id = submitted.value.json()["prompt_id"]
        started = time.monotonic()
        while True:
            entry = page.request.get(f"{base}/history/{prompt_id}").json().get(prompt_id)
            if entry is not None:
                break
            assert time.monotonic() - started < 7200
            time.sleep(2)
        print("run:", entry["status"]["status_str"], f"{time.monotonic() - started:.0f} s", flush=True)
        assert entry["status"]["status_str"] == "success", entry["status"]
        Path(out_png).with_suffix(".history.json").write_text(json.dumps(entry, indent=1, default=str))
        for node, output in entry["outputs"].items():
            print("  output", node, [(i["filename"], i["type"]) for i in output.get("images", [])])
        page.wait_for_timeout(4000)
        page.wait_for_function("() => document.querySelectorAll('.p-toast-message').length === 0", timeout=60000)
        page.mouse.move(width - 5, height - 5)
        page.evaluate(FIT, [x0, y0, scale, LEFT, TOP])
        page.wait_for_timeout(2000)
        print("tabs:", page.evaluate(TABS))
        page.screenshot(path=str(out_png))
        browser.close()
    info = PngInfo()
    info.add_text("workflow", json.dumps(json.loads(Path(embed_json).read_text()), separators=(",", ":")))
    Image.open(out_png).save(out_png, pnginfo=info, optimize=True)


def drop(base, png):
    """Drops the PNG on the canvas as a file of a drag from the desktop would, on a fresh page."""
    import base64
    expected = json.loads(Image.open(png).text["workflow"])
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = open_page(browser, base)
        data = base64.b64encode(Path(png).read_bytes()).decode()
        page.evaluate("""([data, name]) => {
            const bytes = Uint8Array.from(atob(data), c => c.charCodeAt(0));
            const transfer = new DataTransfer();
            transfer.items.add(new File([bytes], name, {type: 'image/png'}));
            const canvas = document.querySelector('#graph-canvas');
            const r = canvas.getBoundingClientRect(), at = {clientX: r.x + r.width / 2, clientY: r.y + r.height / 2};
            for (const type of ['dragenter', 'dragover', 'drop']) canvas.dispatchEvent(new DragEvent(type, {dataTransfer: transfer, bubbles: true, cancelable: true, ...at}));
        }""", [data, Path(png).name])
        page.wait_for_function("count => !app.configuringGraph && app.graph._nodes.length === count", arg=len(expected["nodes"]), timeout=60000)
        page.wait_for_timeout(1500)
        types = page.evaluate("() => app.graph._nodes.map(n => n.type).sort()")
        print(Path(png).name, "dropped: nodes", len(types), "expected", len(expected["nodes"]))
        assert types == sorted(n["type"] for n in expected["nodes"])
        browser.close()


def check(base, png):
    expected = json.loads(Image.open(png).text["workflow"])
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = open_page(browser, base)
        before = page.evaluate("() => app.graph._nodes.length")
        page.locator("#comfy-file-input").set_input_files(str(png))
        page.wait_for_function("count => !app.configuringGraph && app.graph._nodes.length === count", arg=len(expected["nodes"]), timeout=60000)
        page.wait_for_timeout(1500)
        loaded = page.evaluate("() => ({count: app.graph._nodes.length, links: Object.keys(app.graph.links ?? {}).length || app.graph.links?.size, types: app.graph._nodes.map(n => n.type).sort(), errors: app.graph._nodes.filter(n => n.has_errors).map(n => n.type), dirs: app.graph._nodes.flatMap(n => (n.widgets ?? []).filter(w => w.name === 'directory').map(w => w.value))})")
        print(Path(png).name, "nodes before", before, "loaded", loaded["count"], "expected", len(expected["nodes"]), "links", loaded["links"], "errors", loaded["errors"], "directory", loaded["dirs"])
        assert loaded["types"] == sorted(n["type"] for n in expected["nodes"])
        browser.close()



def look(base, file, out_png, scale):
    graph = json.loads(Path(file).read_text())
    x0, y0, x1, y1 = bounds(graph)
    width, height = int((x1 - x0) * scale) + LEFT + 60, int((y1 - y0) * scale) + TOP + 80
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        page = open_page(browser, base, max(width, 1000), max(height, 600))
        load(page, file, len(graph["nodes"]))
        page.evaluate(FIT, [x0, y0, scale, LEFT, TOP])
        page.wait_for_timeout(1500)
        page.screenshot(path=str(out_png))
        browser.close()


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(sys.argv[2].rstrip("/"), sys.argv[3], sys.argv[4], sys.argv[5], float(sys.argv[6]) if len(sys.argv) > 6 else 0.8)
    elif sys.argv[1] == "look":
        look(sys.argv[2].rstrip("/"), sys.argv[3], sys.argv[4], float(sys.argv[5]) if len(sys.argv) > 5 else 0.8)
    elif sys.argv[1] == "drop":
        drop(sys.argv[2].rstrip("/"), sys.argv[3])
    else:
        check(sys.argv[2].rstrip("/"), sys.argv[3])
