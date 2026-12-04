"""The marks of LoRA Block Weight on the page: python warn_e2e.py <base-url> <workflow.json> <out.png>
Turns the Nodes 2.0 renderer on, loads the workflow, runs it and takes a picture of the graph with the marks."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, "/mnt/teratera/git/impact-pack-verify-work/tut-recent")
from playwright.sync_api import sync_playwright
import shot

base, file, out = sys.argv[1].rstrip("/"), sys.argv[2], sys.argv[3]
graph = json.loads(Path(file).read_text())
x0, y0, x1, y1 = shot.bounds(graph)
scale = 0.9
width, height = int((x1 - x0) * scale) + shot.LEFT + 60, int((y1 - y0) * scale) + shot.TOP + 140
with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = shot.open_page(browser, base, max(width, 1000), max(height, 600))
    page.evaluate("async () => { await app.extensionManager.setting.set('Comfy.VueNodes.Enabled', true); }")
    page.reload()
    page.wait_for_function(shot.READY, timeout=120000)
    page.wait_for_timeout(3000)
    page.keyboard.press("Escape")
    shot.load(page, file, len(graph["nodes"]))
    page.evaluate(shot.FIT, [x0, y0 - 70, scale, shot.LEFT, shot.TOP])
    with page.expect_response(lambda r: r.url.endswith("/prompt") and r.request.method == "POST") as submitted:
        page.get_by_test_id("queue-button").click()
    prompt_id = submitted.value.json()["prompt_id"]
    while True:
        entry = page.request.get(f"{base}/history/{prompt_id}").json().get(prompt_id)
        if entry is not None:
            break
        time.sleep(1)
    print("run:", entry["status"]["status_str"])
    page.wait_for_timeout(4000)
    page.mouse.move(width - 5, height - 5)
    marks = page.evaluate("() => [...document.querySelectorAll('.impact-none-bubble')].filter(b => !b.hidden).map(b => b.textContent)")
    for mark in marks:
        print("mark:", mark)
    for node, output in sorted(entry["outputs"].items(), key=lambda item: int(item[0])):
        print("populated_vector", node, output.get("text"))
    page.wait_for_timeout(1000)
    page.screenshot(path=out)
    page.evaluate("async () => { await app.extensionManager.setting.set('Comfy.VueNodes.Enabled', false); }")
    browser.close()
