"""Journey for `control-impact drive`: the workflows of the PR text, each on its own canvas, run with the Run button.

  1-apply-after-apply   two LoRAs with block weights as it works without the change: one Apply LoRA Block Weight for each
  2-make-into-make      the second Make LoRA Block Weight takes the first as prev_lbw_model, then one Apply and one Save
  3-saved-file          the file of 2 through Load LoRA Block Weight and one Apply
  4-stack               one LBW_MODEL (a coat LoRA) in two stacks, with Stack LoRA Block Weight
  5-stack-reference     the two pictures of 4 with one Apply for each LoRA
  6-for-comparison      no LoRA, each of the two LoRAs of 1 alone, and both without block weights (LoRA Loader twice)
The pictures of 1, 2 and 3 must hold the same pixels, and each picture of 4 the pixels of its picture in 5.
The graph of each canvas is written beside its screenshot as the page serializes it.
"""
import hashlib
import json

# the character LoRAs on the middle block and OUT03 to OUT05 only, for the face and the hair; the coat LoRA at half strength there and whole on the other blocks.
# The base model does not draw the coat from its trigger words alone, so what the coat LoRA adds can be seen
CHARACTER = ("SD1.5/person/aliceInWonderlandDisney_v10.safetensors", "1,0,0,0,0,0,0,1,1,1,1,0,0,0,0,0,0")
STYLE = ("SD1.5/cloth/Plastic raincoat_V1.0.safetensors", "1,1,1,1,1,1,1,0.5,0.5,0.5,0.5,1,1,1,1,1,1")
OTHER = ("SD1.5/person/ChunLi_v1.safetensors", "1,0,0,0,0,0,0,1,1,1,1,0,0,0,0,0,0")
ALICE = "(best quality:1.2), alicewonderlandwaifu, 1girl, solo, blonde hair, plastic coat v1.0, standing in a street market, looking at viewer, upper body"
CHUNLI = "(best quality:1.2), chunli, 1girl, solo, plastic coat v1.0, standing in a street market, looking at viewer, upper body"
PREFIX = "pr-make"
LEFT = {"1": [0, 0], "3": [0, 190], "2": [0, 400, 300, 110]}


def base():
    return {"1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": "SD1.5/V07_v07.safetensors"}, "_meta": {"title": "Load Checkpoint"}},
            "2": {"class_type": "CLIPTextEncode", "inputs": {"text": "(worst quality:1.4), (nsfw, nude, topless:1.4), cleavage, closeup", "clip": ["1", 1]}},
            "3": {"class_type": "EmptyLatentImage", "inputs": {"width": 512, "height": 768, "batch_size": 1}}}


def branch(nodes, layout, at, x, y, model, clip, title, text=ALICE):
    """The prompt, the sampler, the decode and the preview of one picture, from x to the right."""
    nodes[f"{at}1"] = {"class_type": "CLIPTextEncode", "inputs": {"text": text, "clip": clip}}
    nodes[f"{at}2"] = {"class_type": "KSampler", "inputs": {"seed": 123, "steps": 24, "cfg": 6.5, "sampler_name": "dpmpp_2m", "scheduler": "karras", "denoise": 1.0,
                                                           "model": model, "positive": [f"{at}1", 0], "negative": ["2", 0], "latent_image": ["3", 0]}}
    nodes[f"{at}3"] = {"class_type": "VAEDecode", "inputs": {"samples": [f"{at}2", 0], "vae": ["1", 2]}}
    nodes[f"{at}4"] = {"class_type": "PreviewImage", "inputs": {"images": [f"{at}3", 0]}, "_meta": {"title": title}}
    layout.update({f"{at}1": [x, y, 300, 130], f"{at}2": [x + 340, y], f"{at}3": [x + 630, y], f"{at}4": [x + 870, y, 300, 480]})


def make(lora, prev=None):
    inputs = {"model": ["1", 0], "clip": ["1", 1], "category_filter": "All", "lora_name": lora[0], "inverse": False, "seed": 0, "A": 4.0, "B": 1.0,
              "preset": "Preset", "block_vector": lora[1], "bypass": False}
    if prev:
        inputs["prev_lbw_model"] = prev
    return {"class_type": "MakeLBW //Inspire", "inputs": inputs}


def apply(model, clip, lbw_model, strength=1.0):
    return {"class_type": "ApplyLBW //Inspire", "inputs": {"model": model, "clip": clip, "strength_model": strength, "strength_clip": strength, "lbw_model": lbw_model}}


def stack(prev, lbw_model, strength=1.0):
    return {"class_type": "StackLBW //Inspire", "inputs": {"prev_lbw_model": prev, "lbw_model": lbw_model, "strength_model": strength, "strength_clip": strength}}


def apply_after_apply():
    nodes, layout = base(), dict(LEFT)
    nodes["10"], nodes["11"] = make(CHARACTER), make(STYLE)
    nodes["20"] = apply(["1", 0], ["1", 1], ["10", 0])
    nodes["21"] = apply(["20", 0], ["20", 1], ["11", 0])
    layout.update({"10": [360, 0], "11": [800, 0], "20": [1240, 0], "21": [1240, 190]})
    branch(nodes, layout, 3, 1520, 0, ["21", 0], ["21", 1], "one Apply for each LoRA")
    return nodes, layout, [["Without the change: an LBW_MODEL holds one LoRA, so each needs its own Apply LoRA Block Weight", 340, -80, 2370, 600]], (-40, -120, 2730, 540)


def make_into_make():
    nodes, layout = base(), dict(LEFT)
    nodes["10"] = make(CHARACTER)
    nodes["12"] = make(STYLE, ["10", 0])
    nodes["42"] = apply(["1", 0], ["1", 1], ["12", 0])
    nodes["43"] = {"class_type": "SaveLBW //Inspire", "inputs": {"lbw_model": ["12", 0], "filename_prefix": PREFIX}}
    layout.update({"10": [360, 0], "12": [800, 0], "42": [1240, 0], "43": [1240, 190]})
    branch(nodes, layout, 5, 1520, 0, ["42", 0], ["42", 1], "Make into Make, one Apply")
    return nodes, layout, [["New: Make LoRA Block Weight takes the one before it as prev_lbw_model. One LBW_MODEL holds both LoRAs: one Apply, one Save", 340, -80, 2370, 600]], (-40, -120, 2730, 540)


def saved_file(file):
    nodes, layout = base(), dict(LEFT)
    nodes["60"] = {"class_type": "LoadLBW //Inspire", "inputs": {"lbw_model": file}}
    nodes["61"] = apply(["1", 0], ["1", 1], ["60", 0])
    layout.update({"60": [360, 0], "61": [700, 0]})
    branch(nodes, layout, 7, 980, 0, ["61", 0], ["61", 1], "the saved file, one Apply")
    return nodes, layout, [["The file Save LoRA Block Weight wrote: both LoRAs with their block weights, without the LoRA files", 340, -80, 1830, 600]], (-40, -120, 2190, 540)


def stacks(reference):
    """One LBW_MODEL (the coat) on two others. With `reference` the same two pictures by one Apply for each LoRA."""
    nodes, layout = base(), dict(LEFT)
    nodes["10"], nodes["11"], nodes["13"] = make(CHARACTER), make(STYLE), make(OTHER)
    layout.update({"10": [360, 0], "11": [360, 400], "13": [360, 800]})
    for at, y, first, strength, text, title in ((3, 0, "10", 1.0, ALICE, "the character and the coat"), (5, 800, "13", 0.6, CHUNLI, "another character and the same coat at 0.6")):
        if reference:
            nodes[f"{at}8"] = apply(["1", 0], ["1", 1], [first, 0])
            nodes[f"{at}9"] = apply([f"{at}8", 0], [f"{at}8", 1], ["11", 0], strength)
        else:
            nodes[f"{at}8"] = stack([first, 0], ["11", 0], strength)
            nodes[f"{at}9"] = apply(["1", 0], ["1", 1], [f"{at}8", 0])
        layout.update({f"{at}8": [800, y + 60], f"{at}9": [1080, y + 60]})
        branch(nodes, layout, at, 1360, y, [f"{at}9", 0], [f"{at}9", 1], title, text)
    title = "The same two pictures with one Apply for each LoRA" if reference else "New: Stack LoRA Block Weight puts an LBW_MODEL on another. The LBW_MODEL of the coat LoRA goes into two stacks, at 1 and at 0.6"
    return nodes, layout, [[title, 340, -80, 2210, 1400]], (-40, -120, 2570, 1340)


def alone():
    nodes, layout = base(), dict(LEFT)
    branch(nodes, layout, 3, 1360, 0, ["1", 0], ["1", 1], "no LoRA")
    for at, y, lora, title in ((5, 620, CHARACTER, "the first LoRA alone"), (7, 1240, STYLE, "the second LoRA alone")):
        nodes[f"{at}7"] = make(lora)
        nodes[f"{at}8"] = apply(["1", 0], ["1", 1], [f"{at}7", 0])
        layout.update({f"{at}7": [360, y], f"{at}8": [800, y]})
        branch(nodes, layout, at, 1360, y, [f"{at}8", 0], [f"{at}8", 1], title)
    nodes["97"] = {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["1", 1], "lora_name": CHARACTER[0], "strength_model": 1.0, "strength_clip": 1.0}}
    nodes["98"] = {"class_type": "LoraLoader", "inputs": {"model": ["97", 0], "clip": ["97", 1], "lora_name": STYLE[0], "strength_model": 1.0, "strength_clip": 1.0}}
    layout.update({"97": [360, 1860], "98": [800, 1860]})
    branch(nodes, layout, 9, 1360, 1860, ["98", 0], ["98", 1], "both LoRAs without block weights")
    return nodes, layout, [["For comparison: no LoRA, each LoRA alone with its block weights, and both LoRAs without block weights", 340, -80, 2210, 2460]], (-40, -120, 2570, 2400)


def show(ui, proof, name, nodes, layout, groups, box):
    ui.page.set_viewport_size({"width": 2560, "height": int((box[3] - box[1]) * 0.93) + 130})
    ui.new_workflow()
    ui.app.evaluate("""async (app, [prompt, layout, groups, box, name]) => {
        await app.extensionManager.setting.set('Comfy.Minimap.Visible', false)
        await app.loadApiJson(prompt, name)
        for (const node of app.graph._nodes) {
            const [x, y, width, height] = layout[String(node.id)]
            node.pos = [x, y]
            if (width) node.setSize([width, height])
            // the seed stays as it was run, so the picture on the screen is the picture of these values
            const control = node.widgets?.find(w => w.name === 'control_after_generate')
            if (control) control.value = 'fixed'
        }
        for (const [title, x, y, width, height] of groups) {
            const group = new LiteGraph.LGraphGroup(title)
            group.pos = [x, y]
            group.size = [width, height]
            app.graph.add(group)
        }
        const canvas = app.canvas.canvas.getBoundingClientRect()
        const scale = Math.min((canvas.width - 40) / (box[2] - box[0]), (canvas.height - 120) / (box[3] - box[1]), 1)
        app.canvas.ds.scale = scale
        app.canvas.ds.offset = [-box[0] + 20 / scale, -box[1] + 90 / scale]
        app.canvas.setDirty(true, true)
    }""", [nodes, layout, groups, list(box), name])
    entry = ui.run()
    assert entry["status"]["status_str"] == "success", entry["status"]
    ui.page.wait_for_timeout(9000)  # the previews are drawn and the toast of the finished job has gone
    proof.shot(name)
    (proof.folder / f"{name}.json").write_text(json.dumps(ui.app.evaluate("app => app.graph.serialize()"), indent=1))
    pictures = proof.images(name, entry, compare=False)
    seen = {nodes[node]["_meta"]["title"]: hashlib.sha256(images[0].convert("RGB").tobytes()).hexdigest()[:16] for node, images in pictures.items()}
    proof.step(name, seen)
    return seen


def run(ui, proof):
    listed = lambda: sorted(name for name in json.loads(proof.get("/object_info")[1])["LoadLBW //Inspire"]["input"]["required"]["lbw_model"][0] if name.startswith(PREFIX + "_"))
    before = listed()
    (reference,) = show(ui, proof, "1-apply-after-apply", *apply_after_apply()).values()
    (made,) = show(ui, proof, "2-make-into-make", *make_into_make()).values()
    (file,) = set(listed()) - set(before)
    proof.step("Save LoRA Block Weight wrote", file)
    ui.app.evaluate("app => app.refreshComboInNodes()")  # what the R key does: the page learns of the new file
    (loaded,) = show(ui, proof, "3-saved-file", *saved_file(file)).values()
    stacked = show(ui, proof, "4-stack", *stacks(False))
    applied = show(ui, proof, "5-stack-reference", *stacks(True))
    single = show(ui, proof, "6-for-comparison", *alone())
    assert reference == made == loaded, (reference, made, loaded)
    assert stacked == applied and len(set(stacked.values())) == 2, (stacked, applied)
    assert len({reference, *single.values()}) == 5, (reference, single)
