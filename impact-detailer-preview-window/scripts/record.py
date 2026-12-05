"""record.py <base-url> <out-dir> <canvas|vue> <tests folder of the Impact Pack>: a screen recording of the preview window of a Detailer, with two Detailers, at a pace a person can follow.

The dot that follows the pointer and the caption at the bottom are added by this script for the recording. They are not part of the feature.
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
FIRST, SECOND = cases.FIRST, cases.SECOND
SIZE = {"width": 2000, "height": 1040}
LAYOUT = {**{str(node_id): place for node_id, place in cases.LAYOUT.items()}, "20": [860, 0], "21": [1840, 0], "30": [2760, 0]}
REST = (1500, 960)


def caption(page, text, hold=2400):
    page.evaluate("text => { document.getElementById('rec-caption').textContent = text }", text)
    page.wait_for_timeout(hold)


def glide(page, x, y, steps=24):
    page.mouse.move(x, y, steps=steps)
    page.wait_for_timeout(250)


def click(page, x, y):
    glide(page, x, y)
    page.mouse.click(x, y)
    page.wait_for_timeout(500)


def drag(page, start, end):
    glide(page, *start)
    page.mouse.down()
    page.mouse.move(*end, steps=40)
    page.wait_for_timeout(200)
    page.mouse.up()
    page.wait_for_timeout(500)


def boxes(page):
    return page.evaluate("() => [...document.querySelectorAll('.impact-preview-window')].map(box => [box.offsetLeft, box.offsetTop, box.offsetWidth, box.offsetHeight])")


def title_of(app, node_id):
    return app.evaluate("(app, id) => { const node = app.graph.getNodeById(id); return app.canvasPosToClientPos([node.pos[0] + 130, node.pos[1] - 14]) }", node_id)


def run(page, app):
    app.evaluate("""(app, seed) => {
        for (const node of app.graph._nodes) { const widget = node.widgets?.find(widget => widget.name === 'seed'); if (widget) widget.value = seed }
        for (const box of document.querySelectorAll('.impact-preview-window')) {
            box.loads = 0
            box.counted ??= box.querySelector('img').addEventListener('load', () => { box.loads++ }) ?? true
        }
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
            return page.wait_for_timeout(1800)
        page.wait_for_timeout(300)
    raise TimeoutError(prompt_id)


def press_button(page, app, node_id):
    click(page, *title_of(app, node_id))
    button = page.get_by_test_id("selection-toolbox").get_by_role("button", name=cases.BUTTON, exact=True)
    button.wait_for(state="visible", timeout=10000)
    box = button.bounding_box()
    glide(page, box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    page.wait_for_timeout(1600)  # the tooltip of the button
    page.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    page.wait_for_timeout(900)


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(headless=True, channel="chrome")
    context = browser.new_context(viewport=SIZE, locale="en-US", record_video_dir=str(OUT), record_video_size=SIZE)
    page = context.new_page()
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
        app.canvas.ds.scale = 0.6
        app.canvas.ds.offset = [40, 330]
        app.canvas.setDirty(true, true)
        const dot = document.createElement('div')
        dot.style.cssText = 'position:fixed;z-index:100000;width:18px;height:18px;margin:-9px 0 0 -9px;border-radius:50%;background:#ffd400cc;border:2px solid #000;pointer-events:none;left:-50px;top:-50px'
        document.body.append(dot)
        document.addEventListener('mousemove', event => { dot.style.left = event.clientX + 'px'; dot.style.top = event.clientY + 'px' }, true)
        document.addEventListener('mousedown', () => { dot.style.background = '#ff5a00' }, true)
        document.addEventListener('mouseup', () => { dot.style.background = '#ffd400cc' }, true)
        const caption = document.createElement('div')
        caption.id = 'rec-caption'
        caption.style.cssText = 'position:fixed;z-index:100000;left:50%;bottom:16px;transform:translateX(-50%);max-width:1700px;padding:10px 24px;border-radius:8px;background:#000d;color:#fff;font:600 22px sans-serif;pointer-events:none;text-align:center'
        document.body.append(caption)
    }""", [graph, LAYOUT, RENDERER == "vue"])
    page.mouse.move(*REST)
    page.wait_for_timeout(1500)

    caption(page, f"Preview window of a Detailer, with two Detailers ({'Vue nodes' if RENDERER == 'vue' else 'canvas nodes'})", 2600)
    caption(page, "1. Without the option: each Detailer shows its sampling preview on the node, and the wildcard box gives up its room", 1500)
    finish(page, run(page, app))

    caption(page, "2. Select a Detailer. The selection toolbox has a new button: Impact: Preview in a window", 1200)
    press_button(page, app, FIRST)
    caption(page, "3. The preview gets a window of its own. The preview left on the node is gone, and the wildcard box has its room back", 3200)
    caption(page, "4. The same for the second Detailer. Each window carries the title and the ID of its node", 1000)
    press_button(page, app, SECOND)
    page.wait_for_timeout(1200)

    caption(page, "5. A window and its node are selected together: select a node, and its window is outlined", 800)
    click(page, *REST)
    click(page, *title_of(app, FIRST))
    page.wait_for_timeout(1800)
    caption(page, "   ... or click a window, and its node is selected", 600)
    left, top, width, height = boxes(page)[1]
    click(page, left + width / 2, top + height / 2)
    page.wait_for_timeout(2000)
    click(page, *REST)

    caption(page, "6. Run: each Detailer previews in its own window. The nodes keep their size", 1200)
    job = run(page, app)
    page.wait_for_function("() => document.querySelector('.impact-preview-window').loads > 14", timeout=120000)
    caption(page, "7. Drag the corner to resize a window. The picture follows", 600)
    left, top, width, height = boxes(page)[0]
    drag(page, (left + width - 4, top + height - 4), (left + width + 150, top + height + 200))
    caption(page, "   Drag the title bar to move it", 500)
    left, top, width, height = boxes(page)[0]
    drag(page, (left + 80, top + 12), (left + 80 - 60, top + 12 - 110))
    glide(page, *REST)
    caption(page, "The place and the size of a window are saved with the workflow", 800)
    finish(page, job)

    caption(page, "8. Close a window, or press the button again, and that Detailer previews on its node again", 1200)
    left, top, width, height = boxes(page)[0]
    close = page.locator(".impact-preview-window").first.get_by_role("button").bounding_box()
    click(page, close["x"] + close["width"] / 2, close["y"] + close["height"] / 2)
    page.wait_for_timeout(1000)
    finish(page, run(page, app))
    caption(page, "The first Detailer previewed on its node, the second in its window", 2600)
    video = page.video
    context.close()
    browser.close()
    target = OUT / f"detailer-preview-window-{RENDERER}.webm"
    Path(video.path()).rename(target)
    print(target)
