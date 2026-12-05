"""shot_307.py <port> <label>: Load Image (Inspire) against ComfyUI's Load Image on a PNG with transparent pixels, and after a
mask was painted in the MaskEditor. Everything is done on the page as a user does it. Writes inspire-307/shot-<label>.png and .txt."""
import hashlib
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from shots_lib import fit, lay_out, load, output_image, previews_shown, run, session
sys.path.insert(0, "/mnt/teratera/git/impact-pack-prs3-drafts/tests")
from test_e2e_preview_bridge import edit_mask, point  # noqa: E402

HERE = Path(__file__).resolve().parent
port, label = sys.argv[1], sys.argv[2]
OUT = HERE / "inspire-307"
NODE = "LoadImage //Inspire"
prompt = {
    "1": {"class_type": NODE, "inputs": {"image": "verify-seed.png", "image_data": ""}},
    "2": {"class_type": "LoadImage", "inputs": {"image": "stripes-under-transparency.png"}},
    "3": {"class_type": NODE, "inputs": {"image": "verify-seed.png", "image_data": ""}},
    "11": {"class_type": "PreviewImage", "inputs": {"images": ["1", 0]}},
    "12": {"class_type": "PreviewImage", "inputs": {"images": ["2", 0]}},
    "13": {"class_type": "PreviewImage", "inputs": {"images": ["3", 0]}},
}
W, H, PW = 330, 420, 330
places = {
    1: (0, 0, W, H, "Load Image (Inspire): PNG with transparent pixels"), 11: (W + 60, 0, PW, H, "IMAGE of Load Image (Inspire)"),
    2: (2 * (W + 60) + 80, 0, W, H, "Load Image (ComfyUI): the same PNG"), 12: (3 * (W + 60) + 80, 0, PW, H, "IMAGE of Load Image (ComfyUI)"),
    3: (0, H + 90, W, H, "Load Image (Inspire): mask painted in MaskEditor"), 13: (W + 60, H + 90, PW, H, "IMAGE of Load Image (Inspire)"),
}


def pick(ui, node_id, name):
    ui.page.mouse.click(*point(ui, node_id, widget="image"))
    ui.page.get_by_role("menuitem", name=name, exact=True).click()
    settle(ui, node_id, name)


def settle(ui, node_id, part):
    ui.page.evaluate("""async ({app, id, part}) => {
        const n = app.graph.getNodeById(id), w = n.widgets.find(w => w.name === 'image_data');
        let last, since = performance.now();
        for (const start = performance.now(); performance.now() - start < 20000;) {
            await new Promise(r => setTimeout(r, 100));
            const shown = n._img && n._img[0].src.includes(part) && n._img[0].complete;
            if (w._value !== last || !shown) { last = w._value; since = performance.now(); }
            else if (performance.now() - since > 1000) return;
        }
        throw new Error('the node did not take ' + part);
    }""", {"app": ui.app, "id": node_id, "part": part})


with session(port, HERE / "work" / f"pw-307-{label}") as ui:
    load(ui, HERE / "work" / f"wf-307-{label}.json", prompt)
    lay_out(ui, places)
    pick(ui, 1, "stripes-under-transparency.png")
    pick(ui, 3, "landscape.png")
    edit_mask(ui, 3, HERE / "work", f"307-{label}")
    settle(ui, 3, "clipspace")
    fit(ui)
    entry = run(ui)
    previews_shown(ui, entry)
    ui.page.mouse.move(5, 500)
    ui.page.screenshot(path=str(OUT / f"shot-{label}.png"))
    file = np.asarray(Image.open(HERE / "work" / "stripes-under-transparency.png").convert("RGBA")).astype(int)
    photo = np.asarray(Image.open(HERE / "work" / "landscape.png").convert("RGB")).astype(int)
    inspire, core, edited = (np.asarray(output_image(ui, entry, n)).astype(int) for n in (11, 12, 13))
    lines = [f"{label}, port {port}"]
    for name, got in (("Load Image (Inspire)", inspire), ("Load Image (ComfyUI)", core)):
        off = np.abs(got - file[..., :3]).max(-1)
        lines.append(f"{name}, PNG with transparent pixels: {int((off > 0).sum())} of {off.size} pixels differ from the colors of the file "
                     f"(of them {int((off[file[..., 3] == 255] > 0).sum())} opaque), md5 {hashlib.md5(got.astype(np.uint8).tobytes()).hexdigest()[:10]}")
    off = np.abs(edited - photo).max(-1)
    lines.append(f"Load Image (Inspire), mask painted in the MaskEditor: {int((off > 0).sum())} of {off.size} pixels differ from the picture, "
                 f"md5 {hashlib.md5(edited.astype(np.uint8).tobytes()).hexdigest()[:10]}")
    (OUT / f"shot-{label}.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
