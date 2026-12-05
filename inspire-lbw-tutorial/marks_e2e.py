"""The warning of LoRA Block Weight for the tutorial: python marks_e2e.py <base-url> <workflow.json> <out-dir>
Nodes 2.0. Runs the workflow, takes a picture of the graph with the bubbles, opens Details of the second bubble and takes a picture of it."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, "/mnt/teratera/git/impact-pack-verify-work/tut-recent")
from playwright.sync_api import sync_playwright
import shot

base, file, out = sys.argv[1].rstrip("/"), sys.argv[2], Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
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
    page.evaluate("seed => { for (const n of app.graph._nodes) { const w = n.widgets?.find(w => w.name === 'seed'); if (w) w.value = seed; } }", int(time.time()) % 100000)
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
    page.wait_for_function("() => document.querySelectorAll('.p-toast-message').length === 0", timeout=60000)
    page.mouse.move(width - 5, height - 5)
    page.evaluate(shot.FIT, [x0, y0 - 70, scale, shot.LEFT, shot.TOP])
    page.wait_for_timeout(1500)
    bubbles = page.evaluate("() => [...document.querySelectorAll('.inspire-lbw-bubble')].filter(b => !b.hidden).map(b => { const r = b.getBoundingClientRect(); return {text: b.querySelector('span').textContent, top: r.top}; })")
    print("bubbles:", len(bubbles), "impact bubbles:", page.evaluate("() => [...document.querySelectorAll('.impact-none-bubble')].filter(b => !b.hidden).length"))
    for node, output in sorted(entry["outputs"].items(), key=lambda item: int(item[0])):
        print("populated_vector", node, output.get("text"))
    page.screenshot(path=str(out / "marks.png"))
    order = sorted(range(len(bubbles)), key=lambda i: bubbles[i]["top"])
    texts = {}
    for place, name in ((1, "details"), (0, "details-preset"), (2, "details-values")):
        page.locator(".inspire-lbw-bubble:not([hidden]) .inspire-lbw-details").nth(order[place]).click()
        dialog = page.locator(".inspire-lbw-dialog")
        dialog.wait_for()
        page.wait_for_timeout(500)
        dialog.screenshot(path=str(out / f"{name}.png"))
        texts[name] = dialog.inner_text()
        dialog.get_by_role("button", name="Close").click()
        page.wait_for_timeout(300)
    (out / "details.json").write_text(json.dumps(texts, indent=1))
    page.evaluate("async () => { await app.extensionManager.setting.set('Comfy.VueNodes.Enabled', false); }")
    browser.close()
