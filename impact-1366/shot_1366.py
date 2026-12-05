"""shot_1366.py <port> <label>: one workflow with four PixelTiledKSampleUpscalerProvider branches of Iterative Upscale (Latent): no hook,
a Denoise, a Cfg and a Steps schedule hook. Loaded in Chrome and started with Run. Writes impact-1366/shot-<label>.png and .txt."""
import hashlib
import sys
from pathlib import Path

import numpy as np

from shots_lib import lay_out, load, output_image, previews_shown, run, session

HERE = Path(__file__).resolve().parent
port, label = sys.argv[1], sys.argv[2]
OUT = HERE / "impact-1366"
CKPT = "SD1.5/epicrealism_naturalSinRC1VAE.safetensors"
HOOKS = [
    ("no hook", None),
    ("DenoiseScheduleHookProvider, to 0.2", ("DenoiseScheduleHookProvider", {"schedule_for_iteration": "simple", "target_denoise": 0.2})),
    ("CfgScheduleHookProvider, to 2", ("CfgScheduleHookProvider", {"schedule_for_iteration": "simple", "target_cfg": 2.0})),
    ("StepsScheduleHookProvider, to 2", ("StepsScheduleHookProvider", {"schedule_for_iteration": "simple", "target_steps": 2})),
]
prompt, places = {}, {}


def add(node_id, class_type, place, **inputs):
    prompt[str(node_id)] = {"class_type": class_type, "inputs": inputs}
    places[node_id] = place


add(1, "CheckpointLoaderSimple", (0, 0, 330, 110, None), ckpt_name=CKPT)
add(2, "CLIPTextEncode", (0, 160, 330, 130, "positive"), text="a photo of a city park with green trees and a wooden bench, daylight", clip=["1", 1])
add(3, "CLIPTextEncode", (0, 340, 330, 110, "negative"), text="blurry, lowres, watermark, text", clip=["1", 1])
add(4, "EmptyLatentImage", (0, 500, 330, 120, None), width=512, height=512, batch_size=1)
add(5, "KSampler", (0, 670, 330, 290, None), seed=3, steps=12, cfg=7.0, sampler_name="euler", scheduler="normal", denoise=1.0,
    model=["1", 0], positive=["2", 0], negative=["3", 0], latent_image=["4", 0])
previews = {}
for column, (name, hook) in enumerate(HOOKS):
    x, base = 420 + column * 380, 10 + column * 10
    inputs = dict(scale_method="lanczos", seed=3, steps=12, cfg=7.0, sampler_name="euler", scheduler="normal", denoise=0.6,
                  model=["1", 0], vae=["1", 2], positive=["2", 0], negative=["3", 0], tile_width=512, tile_height=512, tiling_strategy="simple")
    if hook:
        add(base, hook[0], (x, 0, 340, 90, None), **hook[1])
        inputs["pk_hook_opt"] = [str(base), 0]
    add(base + 1, "PixelTiledKSampleUpscalerProvider", (x, 140, 340, 400, None), **inputs)
    add(base + 2, "IterativeLatentUpscale", (x, 590, 340, 190, None), samples=["5", 0], upscale_factor=1.5, steps=3, temp_prefix="",
        upscaler=[str(base + 1), 0], step_mode="simple", vae_compression=8)
    add(base + 3, "VAEDecode", (x, 830, 340, 60, None), samples=[str(base + 2), 0], vae=["1", 2])
    add(base + 4, "PreviewImage", (x, 940, 340, 400, f"tiled provider: {name}"), images=[str(base + 3), 0])
    previews[name] = base + 4

with session(port, HERE / "work" / f"pw-1366-{label}") as ui:
    ui.page.set_viewport_size({"width": 2400, "height": 1500})  # below 60% zoom the page draws the nodes without their text
    load(ui, OUT / "tiled-upscaler-schedule-hooks.json", prompt)
    lay_out(ui, places)
    entry = run(ui)
    previews_shown(ui, entry)
    ui.page.mouse.move(5, 500)
    ui.page.screenshot(path=str(OUT / f"shot-{label}.png"))
    lines, reference = [f"{label}, port {port}"], None
    for name, node in previews.items():
        image = output_image(ui, entry, node)
        image.save(OUT / f"{label}-{name.split(',')[0].replace(' ', '-')}.png")
        pixels = np.asarray(image).astype(int)
        line = f"tiled provider, {name}: {image.width}x{image.height}, md5 {hashlib.md5(pixels.astype(np.uint8).tobytes()).hexdigest()[:10]}"
        if reference is None:
            reference = pixels
        else:
            diff = np.abs(pixels - reference)
            line += f", difference to the picture without a hook: mean {diff.mean():.2f}, largest {int(diff.max())}"
        lines.append(line)
    (OUT / f"shot-{label}.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
