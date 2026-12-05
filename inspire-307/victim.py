# victim.py: does a run of copies make the browser drop a WebGL context of somebody else? With and without loseContext.
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright
H = Path(__file__).parent
with sync_playwright() as p:
    b = p.chromium.launch(channel="chrome")
    for label, src in (("with loseContext", (H / "candidate.js").read_text()), ("without loseContext", (H / "candidate.js").read_text().replace("gl.getExtension('WEBGL_lose_context')?.loseContext();", ""))):
        page = b.new_page(); page.goto("http://127.0.0.1:18201", wait_until="domcontentloaded")
        page.add_script_tag(content=src)
        print(label, page.evaluate("""async () => {
            window.victim = document.createElement('canvas').getContext('webgl');
            const img = new Image(); img.src = '/api/view?filename=m-rgba.png&type=input';
            await new Promise(r => img.onload = r);
            const t = performance.now(); let ok = 0, first;
            for (let i = 0; i < 40; i++) { const u = copy_image(img); first ??= u; if (u && u === first) ok++; }
            await new Promise(r => setTimeout(r, 200));
            return { copies: ok, 'ms per copy': (performance.now() - t - 200) / 40, 'the other context was lost': victim.isContextLost() };
        }"""))
        page.close()
    b.close()
