"""walkthrough.py <base-url> <out-dir> <canvas|vue> <tests folder of the Impact Pack> [only-the-button]: the use of the preview window of a Detailer, step by step, as one screenshot for each step.

The dot is added by this script to mark where the pointer is. It is not part of the feature.
"""
import os
import sys
import time
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

sys.path.insert(0, sys.argv[4])
os.environ.setdefault("IMPACT_E2E_CHECKPOINT", "SD1.5/V07_v07.safetensors")
import test_e2e_detailer_preview_window as cases

URL, OUT, RENDERER = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
FIRST, SECOND, PREVIEW = cases.FIRST, cases.SECOND, 30
VIEW = {"width": 1700, "height": 1000}
LAYOUT = {**{str(node_id): place for node_id, place in cases.LAYOUT.items()}, "20": [860, 0], "21": [1840, 0], "30": [2760, 0]}
REST = (900, 975)
ONLY_THE_BUTTON = sys.argv[5:] == ["only-the-button"]
SHOWS_ON_NODE = "(app, id) => LiteGraph.vueNodesMode ? String(id) in app.nodePreviewImages : app.graph.getNodeById(id).widgets.some(widget => widget.name === '$$canvas-image-preview')"


def glide(page, x, y):
    page.mouse.move(x, y, steps=12)
    page.wait_for_timeout(200)


def click(page, x, y):
    glide(page, x, y)
    page.mouse.click(x, y)
    page.wait_for_timeout(500)


def drag(page, start, end):
    glide(page, *start)
    page.mouse.down()
    page.mouse.move(*end, steps=20)
    page.mouse.up()
    page.wait_for_timeout(500)


def windows(page):
    return page.evaluate("() => [...document.querySelectorAll('.impact-preview-window')].map(box => [box.offsetLeft, box.offsetTop, box.offsetWidth, box.offsetHeight])")


def nodes(app, *ids):
    return app.evaluate("""(app, ids) => ids.map(id => {
        const element = document.querySelector(`[data-node-id="${id}"]`)?.getBoundingClientRect()
        if (element) return [element.left, element.top, element.width, element.height]
        const node = app.graph.getNodeById(id), scale = app.canvas.ds.scale
        return [...app.canvasPosToClientPos([node.pos[0], node.pos[1] - 30]), node.size[0] * scale, (node.size[1] + 30) * scale]
    })""", list(ids))


def title_of(app, node_id):
    return app.evaluate("(app, id) => { const node = app.graph.getNodeById(id); return app.canvasPosToClientPos([node.pos[0] + 130, node.pos[1] - 14]) }", node_id)


def shot(page, name, *rects, above=0):
    left = max(0, min(rect[0] for rect in rects) - 24)
    top = max(0, min(rect[1] for rect in rects) - 24 - above)
    right = min(VIEW["width"], max(rect[0] + rect[2] for rect in rects) + 24)
    bottom = min(VIEW["height"], max(rect[1] + rect[3] for rect in rects) + 24)
    page.screenshot(path=str(OUT / f"{name}.jpg"), type="jpeg", quality=92, clip={"x": left, "y": top, "width": right - left, "height": bottom - top})
    print(name, [round(value) for value in (left, top, right - left, bottom - top)])


def run(page, app):
    app.evaluate("""(app, seed) => {
        for (const node of app.graph._nodes) { const widget = node.widgets?.find(widget => widget.name === 'seed'); if (widget) widget.value = seed }
        for (const picture of document.querySelectorAll('.impact-preview-window img')) picture.dataset.before = picture.src
        app.canvas.setDirty(true, true)
    }""", time.time_ns() % 2 ** 40)
    button = page.get_by_test_id("queue-button").bounding_box()
    spot = (button["x"] + button["width"] / 2, button["y"] + button["height"] / 2)
    glide(page, *spot)
    with page.expect_response(lambda r: r.url.endswith("/prompt") and r.request.method == "POST") as submitted:
        page.mouse.click(*spot)
    glide(page, *REST)
    return submitted.value.json()["prompt_id"]


def finish(page, prompt_id):
    deadline = time.monotonic() + 300
    while time.monotonic() < deadline:
        entry = page.request.get(f"{URL}/history/{prompt_id}").json().get(prompt_id)
        if entry:
            assert entry["status"]["status_str"] == "success", entry["status"]
            return page.wait_for_timeout(1500)
        page.wait_for_timeout(300)
    raise TimeoutError(prompt_id)


def previews_in_window(page, index):
    page.wait_for_function("index => { const picture = document.querySelectorAll('.impact-preview-window img')[index]; return picture.naturalWidth && picture.src !== picture.dataset.before }", arg=index, timeout=120000)
    page.wait_for_timeout(2500)


def toolbox_button(page, app, node_id):
    click(page, *title_of(app, node_id))
    button = page.get_by_test_id("selection-toolbox").get_by_role("button", name=cases.BUTTON, exact=True)
    button.wait_for(state="visible", timeout=10000)
    box = button.bounding_box()
    spot = (box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    glide(page, *spot)
    page.wait_for_timeout(1600)
    return spot


with sync_playwright() as playwright:
    OUT.mkdir(parents=True, exist_ok=True)
    browser = playwright.chromium.launch(headless=True, channel="chrome")
    page = browser.new_context(viewport=VIEW, device_scale_factor=2, locale="en-US").new_page()
    page.set_default_timeout(30000)
    page.goto(URL, wait_until="domcontentloaded")
    expect(page.get_by_test_id("queue-button")).to_be_visible(timeout=60000)
    page.keyboard.press("Escape")
    app = page.evaluate_handle("async () => (await import('/scripts/app.js')).app")
    graph = cases.graph(2)
    graph["5"]["inputs"]["steps"] = 25
    for node_id, steps in ((FIRST, 150), (SECOND, 110)):
        graph[str(node_id)]["inputs"].update(steps=steps, guide_size=768, max_size=768, denoise=0.6)
    app.evaluate("""async (app, [graph, layout, vue]) => {
        await app.extensionManager.setting.set('Comfy.VueNodes.Enabled', vue)
        await app.extensionManager.setting.set('Comfy.Minimap.Visible', false)
        await app.extensionManager.setting.set('Comfy.Execution.PreviewMethod', 'latent2rgb')
        await new Promise(resolve => setTimeout(resolve, 1500))
        await app.loadApiJson(graph, 'two-detailers')
        for (const node of app.graph._nodes) {
            node.pos = layout[node.id]
            if (node.type === 'DetailerForEach') node.setSize([360, 900])
        }
        const canvas = app.canvas.canvas.getBoundingClientRect()
        app.canvas.ds.scale = 0.7
        app.canvas.ds.offset = [(110 - canvas.left) / 0.7 - 860, (290 - canvas.top) / 0.7]
        app.canvas.setDirty(true, true)
        const dot = document.createElement('div')
        dot.id = 'pointer-dot'
        dot.style.cssText = 'position:fixed;z-index:100000;width:16px;height:16px;margin:-8px 0 0 -8px;border-radius:50%;background:#ffd400cc;border:2px solid #000;pointer-events:none;left:-50px;top:-50px'
        document.body.append(dot)
        document.addEventListener('mousemove', event => { dot.style.left = event.clientX + 'px'; dot.style.top = event.clientY + 'px' }, true)
    }""", [graph, LAYOUT, RENDERER == "vue"])
    page.mouse.move(*REST)
    page.wait_for_timeout(1500)

    if not ONLY_THE_BUTTON:
        job = run(page, app)
        page.wait_for_function(f"app => ({SHOWS_ON_NODE})(app, {FIRST})", arg=app, timeout=120000)
        page.wait_for_timeout(3000)
        shot(page, "0-preview-on-the-node", *nodes(app, FIRST, SECOND))
        finish(page, job)

    spot = toolbox_button(page, app, FIRST)
    toolbox = page.get_by_test_id("selection-toolbox").bounding_box()
    first = nodes(app, FIRST)[0]
    page.evaluate("() => { document.getElementById('pointer-dot').style.display = 'none' }")
    shot(page, "1-the-button", [toolbox["x"], toolbox["y"], toolbox["width"] + 130, toolbox["height"]], [first[0], first[1], first[2], 260], above=50)
    page.evaluate("() => { document.getElementById('pointer-dot').style.display = '' }")
    if ONLY_THE_BUTTON:
        browser.close()
        sys.exit()
    page.mouse.click(*spot)
    page.wait_for_timeout(900)
    glide(page, *REST)
    shot(page, "2-the-window", *nodes(app, FIRST), *windows(page))

    spot = toolbox_button(page, app, SECOND)
    page.mouse.click(*spot)
    page.wait_for_timeout(900)
    click(page, *REST)

    job = run(page, app)
    previews_in_window(page, 0)
    shot(page, "3-run", *nodes(app, FIRST), windows(page)[0])
    left, top, width, height = windows(page)[0]
    drag(page, (left + width - 4, top + height - 4), (left + width + 150, top + height + 200))
    left, top, width, height = windows(page)[0]
    drag(page, (left + 80, top + 12), (left + 80 - 60, top + 12 - 110))
    glide(page, *REST)
    page.wait_for_timeout(600)
    shot(page, "4-resized-and-moved", *nodes(app, FIRST), windows(page)[0])
    previews_in_window(page, 1)
    shot(page, "5-two-detailers", *nodes(app, FIRST, SECOND, PREVIEW), *windows(page))
    finish(page, job)

    click(page, *title_of(app, SECOND))
    glide(page, *REST)
    page.wait_for_timeout(800)
    shot(page, "6-node-selected", *nodes(app, FIRST, SECOND), *windows(page), above=70)
    click(page, *REST)
    left, top, width, height = windows(page)[0]
    click(page, left + width / 2, top + height / 2)
    page.wait_for_timeout(800)
    shot(page, "7-window-clicked", *nodes(app, FIRST, SECOND), *windows(page), above=70)
    click(page, *REST)

    close = page.locator(".impact-preview-window").first.get_by_role("button").bounding_box()
    glide(page, close["x"] + close["width"] / 2, close["y"] + close["height"] / 2)
    page.wait_for_timeout(500)
    shot(page, "8-close", windows(page)[0])
    page.mouse.click(close["x"] + close["width"] / 2, close["y"] + close["height"] / 2)
    page.wait_for_timeout(800)
    job = run(page, app)
    previews_in_window(page, 0)
    shot(page, "9-one-window-closed", *nodes(app, FIRST, SECOND), *windows(page))
    finish(page, job)
    print(app.evaluate("(app, id) => JSON.stringify(app.graph.serialize().nodes.find(node => String(node.id) === String(id)).properties.impact_preview_window)", SECOND))
    browser.close()
