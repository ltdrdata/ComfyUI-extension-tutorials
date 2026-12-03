"""c300_adapter.py <base-url>: in the Regional Adapter example of the tutorial, pick another file in `image` of Load Image (Inspire) and read what the node holds and the errors of the page."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from rec import Rec

errors = []
with Rec(sys.argv[1], HERE / "scratch" / "video", "adapter") as r:
    r.page.on("pageerror", lambda error: errors.append(str(error)[:200]))
    r.page.on("console", lambda message: errors.append(message.text[:200]) if message.type == "error" else None)
    r.load("<tutorials>/ComfyUI-Inspire-Pack/workflow/regional-adapter.png")
    node = r.page.evaluate("() => window.app.graph.nodes.find(n => n.type === 'LoadImage //Inspire').id")
    read = lambda: r.page.evaluate("id => { const n = window.app.graph.getNodeById(id), d = n.widgets.find(w => w.name === 'image_data').value; return `image ${n.widgets.find(w => w.name === 'image').value}, image_data ${d.length} characters ending ${d.slice(-10)}, picture on the node ${n.imgs?.[0]?.naturalWidth} x ${n.imgs?.[0]?.naturalHeight}`; }", node)
    r.page.evaluate("id => { const n = window.app.graph.getNodeById(id); window.app.canvas.ds.scale = 0.8; window.app.canvas.ds.offset = [200 - n.pos[0] * 0.8, 200 - n.pos[1] * 0.8]; window.app.canvas.setDirty(true, true); }", node)
    r.page.wait_for_timeout(1500)
    r.start()
    print("loaded:", read())
    errors.clear()
    r.to(r.widget(node, "image"), 400)
    r.click(1200)
    r.over(r.page.locator(".litecontextmenu .litemenu-entry").filter(has_text="sam-two-people.png").first, 700)
    r.click(1500)
    r.page.wait_for_timeout(3000)
    print("after sam-two-people.png (1024 x 576) was picked:", read())
    print("errors of the page after the pick:", errors or "none")
