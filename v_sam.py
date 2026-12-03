"""v_sam: a mask from the SAM Detector on a Preview Bridge, and a Detailer that repaints only that mask."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from rec import Rec

with Rec(sys.argv[1], HERE / "video", "interactive-sam") as r:
    page = r.page
    r.load("<tutorials>/ComfyUI-Impact-Pack/images/interactive-sam-workflow.png", only=[1, 3, 8],
           positions={"1": (0, 0), "3": (370, 0), "8": (900, 0), "2": (0, 1500), "4": (400, 1500), "5": (900, 1500), "6": (1400, 1500), "7": (1800, 1500)},
           sizes={"1": (330, 310), "3": (490, 400), "8": (560, 400)})
    r.start()
    r.say("Run once: a Preview Bridge shows its picture only after it ran", 1500)
    r.run(2500, timeout=300000)
    r.say("Right-click the Preview Bridge and choose Open in SAM Detector")
    point = page.evaluate("() => { const n = window.app.graph.getNodeById(3); return window.app.canvasPosToClientPos([n.pos[0] + n.size[0] / 2, n.pos[1] - 15]); }")
    r.to(point, 500)
    page.mouse.down(button="right"); page.mouse.up(button="right"); page.wait_for_timeout(900)
    r.over(page.get_by_role("menuitem", name="Open in SAM Detector", exact=True), 900); r.click(600)
    canvas = page.locator("#pointsCanvas")
    canvas.wait_for(state="visible", timeout=120000)
    page.get_by_role("button", name="Save to node", exact=True).wait_for(state="visible", timeout=120000)
    page.wait_for_timeout(1500)
    box = canvas.bounding_box()
    at = lambda x, y: [box["x"] + box["width"] * x, box["y"] + box["height"] * y]
    r.say("Left-click points on the object: the shirt of the man")
    for x, y in ((0.38, 0.70), (0.31, 0.58)):
        r.to(at(x, y), 400); r.click(700)
    r.say("Right-click points to leave out: his face and his arms")
    for x, y in ((0.395, 0.30), (0.255, 0.93), (0.52, 0.93)):
        r.to(at(x, y), 400)
        page.mouse.down(button="right"); page.mouse.up(button="right"); page.wait_for_timeout(700)
    r.say("Detect: SAM returns the mask of the shirt")
    r.over(page.get_by_role("button", name="Detect", exact=True), 500)
    with page.expect_response(lambda response: response.url.endswith("/sam/detect"), timeout=180000) as detected:
        r.click(0)
    r.note(f"detect: {detected.value.status}")
    page.wait_for_timeout(2800)
    r.say("Save to node puts the mask on the Preview Bridge")
    r.over(page.get_by_role("button", name="Save to node", exact=True), 600)
    with page.expect_response(lambda response: response.url.endswith("/upload/mask")) as uploaded:
        r.click(0)
    r.note(f"upload: {uploaded.value.status}")
    canvas.wait_for(state="hidden")
    page.wait_for_timeout(2000)
    r.say("Run again: MASK to SEGS and Detailer (SEGS) repaint only the shirt, as a grey wool sweater", 600)
    r.run(4000, timeout=300000)
    r.note(f"result picture {r.picture(8)}")
