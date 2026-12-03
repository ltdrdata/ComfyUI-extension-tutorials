"""c300.py <base-url> <input-dir> [only ...]: what the page shows after the fixes of the Inspire Pack (#299, #300), with the real mouse in headless Chrome."""
import json
import sys
import time
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from rec import Rec

BASE, INPUT, ONLY = sys.argv[1].rstrip("/"), Path(sys.argv[2]), sys.argv[3:]
CKPT = "SD1.5/epicrealism_naturalSinRC1VAE.safetensors"
SCRATCH = HERE / "scratch"
SCRATCH.mkdir(exist_ok=True)
NODE = "type => window.app.graph.nodes.find(n => n.type === type)?.id"
WIDGETS = """([id, names]) => { const node = window.app.graph.getNodeById(id), out = {};
    for (const name of names) { const w = node.widgets.find(w => w.name === name); const v = w?.value;
        out[name] = v === undefined ? 'no widget' : typeof v === 'string' && v.length > 60 ? `text of ${v.length} characters, ${v.slice(-12)}` : (typeof v === 'number' && Number.isNaN(v) ? 'NaN' : v);
        if (w?.inputEl) out[name + ' box'] = w.inputEl.disabled ? 'disabled' : w.inputEl.readOnly ? 'read only' : 'can be typed into'; }
    return out; }"""
CENTER = """async id => { const image = window.app.graph.getNodeById(id).imgs?.[0]; if (!image) return 'no picture';
    const bitmap = await createImageBitmap(await (await fetch(image.src)).blob()), canvas = new OffscreenCanvas(bitmap.width, bitmap.height);
    canvas.getContext('2d').drawImage(bitmap, 0, 0);
    return `${bitmap.width} x ${bitmap.height}, centre rgb ${[...canvas.getContext('2d').getImageData(bitmap.width >> 1, bitmap.height >> 1, 1, 1).data.slice(0, 3)]}`; }"""


def load(r, graph, name, count):
    file = SCRATCH / f"{name}.json"
    file.write_text(json.dumps(graph))
    r.page.locator("#comfy-file-input").set_input_files(str(file))
    r.page.wait_for_function("count => !window.app.configuringGraph && window.app.graph.nodes.length === count", arg=count, timeout=60000)
    r.page.wait_for_timeout(2000)
    r.page.evaluate("() => { window.app.canvas.ds.scale = 0.8; window.app.canvas.ds.offset = [120, 160]; window.app.canvas.setDirty(true, true); }")
    r.page.wait_for_timeout(800)


def run(r, wait=True):
    with r.page.expect_response(lambda response: response.url.endswith("/prompt") and response.request.method == "POST") as submitted:
        r.page.get_by_test_id("queue-button").first.click()
    if not submitted.value.ok:
        return {"refused": submitted.value.text()[:400]}
    prompt_id = submitted.value.json()["prompt_id"]
    while wait:
        entry = r.page.request.get(f"{BASE}/history/{prompt_id}").json().get(prompt_id)
        if entry is not None:
            r.page.wait_for_timeout(2500)
            return entry
        time.sleep(0.5)


def state(entry):
    if "refused" in entry:
        return "refused: " + entry["refused"]
    text = entry["status"]["status_str"]
    for message in entry["status"]["messages"]:
        if message[0] == "execution_error":
            text += f" in {message[1]['node_type']}: {message[1]['exception_message'].strip()[:160]}"
    return text


def load_image(r):
    upload = SCRATCH / "c-upload.png"
    loader, preview = r.page.evaluate("""() => { const app = window.app; app.graph.clear();
        const loader = LiteGraph.createNode('LoadImage //Inspire'); loader.pos = [0, 0]; app.graph.add(loader);
        const preview = LiteGraph.createNode('PreviewImage'); preview.pos = [420, 0]; app.graph.add(preview); loader.connect(0, preview, 0);
        app.canvas.ds.scale = 0.9; app.canvas.ds.offset = [120, 160]; app.canvas.setDirty(true, true); return [loader.id, preview.id]; }""")
    r.page.wait_for_timeout(3000)
    show = lambda step, entry=None: print(f"  {step}: {r.page.evaluate(WIDGETS, [loader, ['image', 'image_data']])}" + (f" | Run {state(entry)}, the preview shows {r.page.evaluate(CENTER, preview)}" if entry else ""), flush=True)
    show("a new node (0-first.png is blue, 0-second.png green)", run(r))
    r.pick(loader, "image", "0-second.png")
    r.page.wait_for_timeout(2500)
    show("after 0-second.png was picked in `image`", run(r))
    buttons = r.page.evaluate("id => window.app.graph.getNodeById(id).widgets.map(w => [w.name, w.type])", loader)
    print("  widgets of the node:", buttons)
    with r.page.expect_file_chooser(timeout=15000) as chooser:
        r.to(r.widget(loader, next(name for name, kind in buttons if kind == "button")), 400)
        r.click(300)
    chooser.value.set_files(str(upload))
    r.page.wait_for_timeout(4000)
    show("after the yellow c-upload.png was uploaded with the button", run(r))
    r.page.wait_for_timeout(1000)
    saved = SCRATCH / "load-image-kept.json"
    saved.write_text(json.dumps(r.page.evaluate("() => window.app.graph.serialize()")))
    Image.new("RGB", (64, 64), (255, 0, 0)).save(INPUT / "c-upload.png")
    r.page.reload()
    r.page.wait_for_function("() => window.app?.graph && Object.keys(LiteGraph.registered_node_types).length > 100", timeout=120000)
    r.page.wait_for_timeout(3000)
    r.page.keyboard.press("Escape")
    r.page.locator("#comfy-file-input").set_input_files(str(saved))
    r.page.wait_for_timeout(4000)
    loader, preview = r.page.evaluate(NODE, "LoadImage //Inspire"), r.page.evaluate(NODE, "PreviewImage")
    show("the workflow opened again after c-upload.png in the input folder was replaced by a red picture", run(r))


def wildcard(r):
    graph = {"1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
             "2": {"class_type": "WildcardEncode //Inspire", "inputs": {"model": ["1", 0], "clip": ["1", 1], "token_normalization": "none", "weight_interpretation": "comfy", "wildcard_text": "photo of a {red|blue|green|white|black} car",
                                                                       "populated_text": "", "mode": "populate", "Select to add LoRA": "Select the LoRA to add to the text", "Select to add Wildcard": "Select the Wildcard to add to the text", "seed": 1}},
             "3": {"class_type": "PreviewAny", "inputs": {"source": ["2", 3]}}}
    load(r, graph, "wildcard", 3)
    node = r.page.evaluate(NODE, "WildcardEncode //Inspire")
    show = lambda step, entry=None: print(f"  {step}: {r.page.evaluate(WIDGETS, [node, ['mode', 'populated_text', 'seed']])}" + (f" | Run {state(entry)}" if entry else ""), flush=True)
    show("loaded, mode populate, before a run")
    show("after a run in populate", run(r))
    r.pick(node, "mode", "reproduce")
    show("after reproduce was picked")
    r.page.evaluate("""id => { const w = window.app.graph.getNodeById(id).widgets.find(w => w.name === 'populated_text'); w.inputEl.focus(); }""", node)
    r.page.keyboard.press("Control+a")
    r.page.keyboard.type("photo of a pink car", delay=30)
    r.page.wait_for_timeout(500)
    show("after `photo of a pink car` was typed into populated_text")
    entry = run(r)
    show("after a run in reproduce", entry)
    print("    the text the server got in that run:", entry["prompt"][2][str(node)]["inputs"]["populated_text"], "| mode", entry["prompt"][2][str(node)]["inputs"]["mode"])
    entry = run(r)
    show("after the next run", entry)
    print("    the text the server got in that run:", entry["prompt"][2][str(node)]["inputs"]["populated_text"], "| mode", entry["prompt"][2][str(node)]["inputs"]["mode"])


def basic_pipe(r):
    graph = {"1": {"class_type": "MakeBasicPipe //Inspire", "inputs": {"ckpt_name": CKPT, "ckpt_key_opt": "", "positive_wildcard_text": "photo of a {red|blue|green|white|black} car", "negative_wildcard_text": "blurry, {lowres|noisy}",
                                                                      "Add selection to": True, "Select to add LoRA": "Select the LoRA to add to the text", "Select to add Wildcard": "Select the Wildcard to add to the text",
                                                                      "wildcard_mode": "populate", "positive_populated_text": "", "negative_populated_text": "", "token_normalization": "none", "weight_interpretation": "comfy",
                                                                      "stop_at_clip_layer": -1, "seed": 1}},
             "2": {"class_type": "PreviewAny", "inputs": {"source": ["1", 1]}}}
    load(r, graph, "basic-pipe", 2)
    node = r.page.evaluate(NODE, "MakeBasicPipe //Inspire")
    names = ["wildcard_mode", "positive_populated_text", "negative_populated_text", "stop_at_clip_layer", "weight_interpretation"]
    print(f"  loaded, wildcard_mode populate: {r.page.evaluate(WIDGETS, [node, names])}")
    entry = run(r)
    print(f"  after a run in populate: {r.page.evaluate(WIDGETS, [node, names])} | Run {state(entry)}")
    kept = entry["prompt"][3]["extra_pnginfo"]["workflow"]
    values = next(n for n in kept["nodes"] if n["type"] == "MakeBasicPipe //Inspire")["widgets_values"]
    print("  widgets_values of the node in the workflow of that run, which Save Image writes into its pictures:", values)
    file = SCRATCH / "basic-pipe-kept.json"
    file.write_text(json.dumps(kept))
    r.page.locator("#comfy-file-input").set_input_files(str(file))
    r.page.wait_for_timeout(4000)
    node = r.page.evaluate(NODE, "MakeBasicPipe //Inspire")
    print(f"  that workflow loaded into the page: {r.page.evaluate(WIDGETS, [node, names])}")


def global_seed(r):
    r.load("<tutorials>/ComfyUI-Inspire-Pack/workflow/global-seed-left-alone.png")
    sampler = r.page.evaluate(NODE, "KSampler")
    names = ["seed"]
    link = r.page.evaluate("id => { const node = window.app.graph.getNodeById(id), input = node.inputs.find(i => i.name === 'seed'); return input?.link ?? null; }", sampler)
    print(f"  loaded, the seed of KSampler is linked (link {link}): {r.page.evaluate(WIDGETS, [sampler, names])}")
    entry = run(r)
    print(f"  after Run: {r.page.evaluate(WIDGETS, [sampler, names])} | Run {state(entry)} | the seed input the server got: {entry['prompt'][2][str(sampler)]['inputs']['seed']}")
    kept = next(n for n in entry["prompt"][3]["extra_pnginfo"]["workflow"]["nodes"] if str(n["id"]) == str(sampler))
    print("    widgets_values of KSampler in the workflow of that run:", kept["widgets_values"])
    r.page.evaluate("id => { const node = window.app.graph.getNodeById(id); node.disconnectInput(node.inputs.findIndex(i => i.name === 'seed')); window.app.canvas.setDirty(true, true); }", sampler)
    r.page.wait_for_timeout(1000)
    print(f"  after the link was removed: {r.page.evaluate(WIDGETS, [sampler, names])}")


def global_sampler(r):
    graph = {"1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
             "2": {"class_type": "CLIPTextEncode", "inputs": {"text": "photo of a red apple", "clip": ["1", 1]}},
             "3": {"class_type": "CLIPTextEncode", "inputs": {"text": "blurry", "clip": ["1", 1]}},
             "4": {"class_type": "EmptyLatentImage", "inputs": {"width": 256, "height": 256, "batch_size": 1}},
             "5": {"class_type": "KSampler", "inputs": {"seed": 1, "steps": 4, "cfg": 6.0, "sampler_name": "euler", "scheduler": "normal", "denoise": 1.0, "model": ["1", 0], "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["4", 0]}},
             "6": {"class_type": "KSampler //Inspire", "inputs": {"model": ["1", 0], "seed": 1, "steps": 4, "cfg": 6.0, "sampler_name": "euler", "scheduler": "normal", "positive": ["2", 0], "negative": ["3", 0], "latent_image": ["4", 0], "denoise": 1.0,
                                                                 "noise_mode": "CPU", "batch_seed_mode": "comfy", "variation_seed": 0, "variation_strength": 0.0}},
             "7": {"class_type": "VAEDecode", "inputs": {"samples": ["5", 0], "vae": ["1", 2]}}, "8": {"class_type": "PreviewImage", "inputs": {"images": ["7", 0]}},
             "9": {"class_type": "VAEDecode", "inputs": {"samples": ["6", 0], "vae": ["1", 2]}}, "10": {"class_type": "PreviewImage", "inputs": {"images": ["9", 0]}},
             "11": {"class_type": "GlobalSampler //Inspire", "inputs": {"sampler_name": "dpmpp_2m", "scheduler": "AYS SD1"}}}
    load(r, graph, "global-sampler", 11)
    core, inspire = r.page.evaluate(NODE, "KSampler"), r.page.evaluate(NODE, "KSampler //Inspire")
    names = ["sampler_name", "scheduler"]
    print(f"  loaded, Global Sampler holds dpmpp_2m and AYS SD1: KSampler {r.page.evaluate(WIDGETS, [core, names])}, KSampler (inspire) {r.page.evaluate(WIDGETS, [inspire, names])}")
    entry = run(r)
    print(f"  after Run: KSampler {r.page.evaluate(WIDGETS, [core, names])}, KSampler (inspire) {r.page.evaluate(WIDGETS, [inspire, names])} | Run {state(entry)}")
    if "prompt" in entry:
        got = entry["prompt"][2]
        print(f"    the server got: KSampler {got[str(core)]['inputs']['sampler_name']}, {got[str(core)]['inputs']['scheduler']} | KSampler (inspire) {got[str(inspire)]['inputs']['sampler_name']}, {got[str(inspire)]['inputs']['scheduler']} | pictures {sum(len(o.get('images', [])) for o in entry['outputs'].values())}")


for name, color in (("0-first.png", (0, 0, 255)), ("0-second.png", (0, 255, 0))):
    Image.new("RGB", (64, 64), color).save(INPUT / name)
Image.new("RGB", (64, 64), (255, 255, 0)).save(SCRATCH / "c-upload.png")
(INPUT / "c-upload.png").unlink(missing_ok=True)
TESTS = {"load_image": load_image, "wildcard": wildcard, "basic_pipe": basic_pipe, "global_seed": global_seed, "global_sampler": global_sampler}
for name, test in TESTS.items():
    if ONLY and name not in ONLY:
        continue
    print(f"## {name}", flush=True)
    try:
        with Rec(BASE, SCRATCH / "video", name) as r:
            r.start()
            test(r)
    except Exception as error:
        print("  SCRIPT ERROR:", repr(error)[:500], flush=True)
