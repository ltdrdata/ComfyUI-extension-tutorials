"""The warning of LoRA Block Weight on the page, in both renderers: python details_e2e.py <base-url> <workflow.json> <out-dir>
Loads the workflow, runs it, takes a picture of the graph with the bubbles, opens Details of each bubble, takes a picture and writes its text."""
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
scale = 0.5
width, height = 1900, 1150
BUBBLES = """() => [...document.querySelectorAll('.inspire-lbw-bubble')].filter(b => !b.hidden).map(b => { const r = b.getBoundingClientRect(); return {text: b.querySelector('span').textContent, left: r.left, bottom: r.bottom}; })"""
NODES = """() => app.graph._nodes.filter(n => n.type.startsWith('LoraLoaderBlockWeight')).map(n => { const [x, y] = app.canvas.ds.convertOffsetToCanvas([n.pos[0], n.pos[1] - LiteGraph.NODE_TITLE_HEIGHT]); const r = app.canvas.canvas.getBoundingClientRect(); return {id: n.id, left: r.left + x, top: r.top + y, vector: n.widgets.find(w => w.name === 'block_vector').value}; })"""
report = {}
with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    page = shot.open_page(browser, base, width, height)
    for renderer, vue in (("nodes2", True), ("classic", False)):
        page.evaluate("async vue => { await app.extensionManager.setting.set('Comfy.VueNodes.Enabled', vue); }", vue)
        page.reload()
        page.wait_for_function(shot.READY, timeout=120000)
        page.wait_for_timeout(3000)
        page.keyboard.press("Escape")
        shot.load(page, file, len(graph["nodes"]))
        page.evaluate(shot.FIT, [x0, y0 - 70, scale, shot.LEFT, shot.TOP])
        # the nodes may be in the cache of the server while this page has no warning of them: another seed makes them run again
        page.evaluate("seed => { for (const n of app.graph._nodes) { const w = n.widgets?.find(w => w.name === 'seed'); if (w) w.value = seed; } }", int(time.time()) % 100000 + vue)
        with page.expect_response(lambda r: r.url.endswith("/prompt") and r.request.method == "POST") as submitted:
            page.get_by_test_id("queue-button").click()
        prompt_id = submitted.value.json()["prompt_id"]
        while True:
            entry = page.request.get(f"{base}/history/{prompt_id}").json().get(prompt_id)
            if entry is not None:
                break
            time.sleep(1)
        page.wait_for_timeout(3000)
        page.mouse.move(width - 5, height - 5)
        bubbles, nodes = page.evaluate(BUBBLES), page.evaluate(NODES)
        page.screenshot(path=str(out / f"{renderer}-graph.png"))
        details = []
        buttons = page.locator(".inspire-lbw-details")
        for i in range(buttons.count()):
            buttons.nth(i).click()
            page.wait_for_timeout(400)
            dialog = page.locator("dialog.inspire-lbw-dialog")
            details.append(dialog.inner_text())
            page.screenshot(path=str(out / f"{renderer}-details-{i + 1}.png"))
            dialog.get_by_role("button", name="Close").click()
            page.wait_for_timeout(200)
        impact = page.evaluate("() => document.querySelectorAll('.impact-none-bubble').length")
        report[renderer] = {"run": entry["status"]["status_str"], "bubbles": bubbles, "loaders": nodes, "impact bubbles": impact, "details": details,
                            "populated": {node: output.get("text") for node, output in entry["outputs"].items()}}
        # a cached rerun shows the bubbles again
        if renderer == "nodes2":
            with page.expect_response(lambda r: r.url.endswith("/prompt") and r.request.method == "POST") as again:
                page.get_by_test_id("queue-button").click()
            again_id = again.value.json()["prompt_id"]
            while page.request.get(f"{base}/history/{again_id}").json().get(again_id) is None:
                time.sleep(1)
            page.wait_for_timeout(2000)
            report[renderer]["bubbles after a cached rerun"] = len(page.evaluate(BUBBLES))
            # zoom and pan: the bubbles follow
            page.evaluate(shot.FIT, [x0 + 300, y0 + 200, 0.8, shot.LEFT, shot.TOP])
            page.wait_for_timeout(600)
            report[renderer]["after zoom"] = {"bubbles": page.evaluate(BUBBLES), "loaders": page.evaluate(NODES)}
            page.screenshot(path=str(out / "nodes2-zoomed.png"))
    page.evaluate("async () => { await app.extensionManager.setting.set('Comfy.VueNodes.Enabled', false); }")
    browser.close()
(out / "report.json").write_text(json.dumps(report, indent=1))
for renderer, r in report.items():
    print(renderer, r["run"], "bubbles", len(r["bubbles"]), "impact bubbles", r["impact bubbles"], "details", len(r["details"]), "cached", r.get("bubbles after a cached rerun"))
