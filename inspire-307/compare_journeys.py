# compare_journeys.py: what Load Image (Inspire) gave in each journey, before and after the fix, against the picture it should give.
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).parent
photo = np.asarray(Image.open(H / "files/m-photo.png").convert("RGB")).astype(int)
rgba = np.asarray(Image.open(H / "files/m-rgba.png").convert("RGBA")).astype(int)
expect = {"mask-editor": photo, "mask-editor-twice": photo, "mask-editor-transparent": rgba[..., :3], "clipspace": rgba[..., :3], "paste": rgba[..., :3], "drop": rgba[..., :3], "saved-workflow": rgba[..., :3], "data-pick": rgba[..., :3]}
for name, want in expect.items():
    line = []
    arrays = {}
    for label, folder in (("before", "j-before"), ("after", "j-after")):
        f = H / folder / f"{name}-image.npy"
        if not f.exists():
            line.append(f"{label}: no output"); continue
        image, mask = np.load(f).astype(int), np.load(H / folder / f"{name}-mask.npy").astype(int)[..., 0]
        arrays[label] = (image, mask)
        if image.shape != want.shape:
            line.append(f"{label}: size {image.shape[1]}x{image.shape[0]}"); continue
        off = np.abs(image - want).max(-1)
        line.append(f"{label}: {int((off > 0).sum())} of {off.size} pixels off the picture ({int((off[mask > 0] > 0).sum())} of them under the mask), mask covers {int((mask > 0).sum())}")
        painted = H / folder / f"{name}-painted.npy"
        if painted.exists():
            p = np.load(painted).astype(int)
            if p.shape == mask.shape:
                line.append(f"mask against the painted one: largest gap {int(np.abs(mask - p).max())}")
    if len(arrays) == 2 and arrays["before"][1].shape == arrays["after"][1].shape:
        (ib, mb), (ia, ma) = arrays["before"], arrays["after"]
        outside = (mb == 0) & (ma == 0)
        line.append(f"outside the masks before and after {'same' if np.array_equal(ib[outside], ia[outside]) else 'DIFFERENT'}")
    print(f"{name}: " + "; ".join(line))
