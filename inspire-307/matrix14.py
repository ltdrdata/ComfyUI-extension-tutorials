# matrix14.py <out-name> [file ...]: each picture of files/ picked in Load Image (Inspire) as a user does, run from the page,
# and compared with ComfyUI's Load Image of the same file. Writes <out-name>/matrix.json and one line per picture.
import base64
import hashlib
import io
import json
import sys
import time
from argparse import Namespace
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, "/mnt/teratera/git/impact-pack-prs3-drafts/tests")
from e2e_ui import browser_session  # noqa: E402

BASE = "http://127.0.0.1:" + __import__("os").environ.get("PORT", "18201")
OUT = HERE / sys.argv[1]
OUT.mkdir(exist_ok=True)
names = sys.argv[2:] or sorted(p.name for p in (HERE / "files").iterdir())
NODE = "LoadImage //Inspire"

inspire = {
    "1": {"class_type": NODE, "inputs": {"image": "verify-seed.png", "image_data": ""}},
    "3": {"class_type": "PreviewImage", "inputs": {"images": ["1", 0]}},
    "5": {"class_type": "MaskToImage", "inputs": {"mask": ["1", 1]}},
    "7": {"class_type": "PreviewImage", "inputs": {"images": ["5", 0]}},
}
(OUT / "wf.api.json").write_text(json.dumps(inspire))


def core(name):
    return {
        "2": {"class_type": "LoadImage", "inputs": {"image": name}},
        "4": {"class_type": "PreviewImage", "inputs": {"images": ["2", 0]}},
        "6": {"class_type": "MaskToImage", "inputs": {"mask": ["2", 1]}},
        "8": {"class_type": "PreviewImage", "inputs": {"images": ["6", 0]}},
    }


def wait_history(ui, prompt_id):
    deadline = time.monotonic() + 120
    while time.monotonic() < deadline:
        entry = ui.page.request.get(f"{BASE}/history/{prompt_id}").json().get(prompt_id)
        if entry is not None:
            return entry
        time.sleep(0.25)
    raise TimeoutError(prompt_id)


def outputs(ui, entry, image_id, mask_id):
    if entry["status"]["status_str"] != "success":
        error = [m[1] for m in entry["status"]["messages"] if m[0] == "execution_error"]
        return {"error": f'{error[0]["exception_type"]}: {error[0]["exception_message"]}'.strip() if error else str(entry["status"])}
    got = {}
    for key, nid in (("image", image_id), ("mask", mask_id)):
        metas = entry["outputs"][nid]["images"]
        r = ui.page.request.get(f"{BASE}/view", params={k: metas[0][k] for k in ("filename", "subfolder", "type")})
        got[key] = np.asarray(Image.open(io.BytesIO(r.body())).convert("RGB")).astype(np.int16)
        got[key + " count"] = len(metas)
    return got


def differ(a, b):
    if a.shape != b.shape:
        return f"size {a.shape[1]}x{a.shape[0]} vs {b.shape[1]}x{b.shape[0]}"
    d = np.abs(a - b).max(-1)
    return "same" if not d.any() else f"{int((d > 0).sum())} of {d.size} pixels differ, largest {int(d.max())}"


report = {}
args = Namespace(base_url=BASE, browser_channel="chrome", headed=False, timeout=120, artifacts=OUT / "pw")
with browser_session(args) as ui:
    for name in names:
        row = report[name] = {}
        raw = (HERE / "files" / name).read_bytes()
        ui.new_workflow()
        ui.load_workflow(str(OUT / "wf.api.json"), 4)
        ui.choose(NODE, "image", name)
        # the pick is done when the node shows the file and image_data stays the same for a second
        state = ui.page.evaluate("""async ({app, name}) => {
            const n = app.graph._nodes.find(n => n.type === 'LoadImage //Inspire');
            const w = n.widgets.find(w => w.name === 'image_data');
            let last, since = performance.now();
            for (const start = performance.now(); performance.now() - start < 15000;) {
                await new Promise(r => setTimeout(r, 100));
                const shown = n._img && n._img[0].src.includes(encodeURIComponent(name)) && n._img[0].complete;
                if (w._value !== last || !shown) { last = w._value; since = performance.now(); }
                else if (performance.now() - since > 1000) break;
            }
            return {data: w._value, shown: !!(n._img && n._img[0].src.includes(encodeURIComponent(name))), natural: n._img ? [n._img[0].naturalWidth, n._img[0].naturalHeight] : null, src: n._img ? n._img[0].src : null};
        }""", {"app": ui.app, "name": name})
        data = state["data"] or ""
        row["page shows the file"] = state["shown"] and state["natural"] != [0, 0]
        row["image_data"] = data[:40].split(",")[0] if data else "(empty)"
        stored = base64.b64decode(data.split(",")[1]) if "," in data else b""
        row["image_data is the file"] = stored == raw
        row["image_data bytes"] = len(stored)
        row["file bytes"] = len(raw)
        (OUT / f"stored-{name}.bin").write_bytes(stored)
        with ui.page.expect_response(lambda r: r.url.endswith("/prompt") and r.request.method == "POST") as submitted:
            ui.page.get_by_test_id("queue-button").click()
        response = submitted.value
        if response.ok:
            a = outputs(ui, wait_history(ui, response.json()["prompt_id"]), "3", "7")
        else:
            a = {"error": f"rejected: {response.text()[:300]}"}
        r = ui.page.request.post(f"{BASE}/prompt", data=json.dumps({"prompt": core(name)}), headers={"Content-Type": "application/json"})
        b = outputs(ui, wait_history(ui, r.json()["prompt_id"]), "4", "8") if r.ok else {"error": f"rejected: {r.text()[:300]}"}
        row["Inspire"] = a.get("error", f'{a["image"].shape[1]}x{a["image"].shape[0]}') if "error" in a or "image" in a else "?"
        row["core"] = b.get("error", None) or f'{b["image"].shape[1]}x{b["image"].shape[0]}, {b["image count"]} picture(s)'
        if "error" not in a and "error" not in b:
            row["IMAGE against core"] = differ(a["image"], b["image"])
            row["MASK against core"] = differ(a["mask"], b["mask"])
        if "error" not in a:
            np.save(OUT / f"image-{name}.npy", a["image"].astype(np.uint8))
            np.save(OUT / f"mask-{name}.npy", a["mask"].astype(np.uint8))
        print(name, json.dumps(row, ensure_ascii=False), flush=True)
(OUT / "matrix.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
