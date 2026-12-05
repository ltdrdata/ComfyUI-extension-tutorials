# compare.py: the outputs of Load Image (Inspire) before and after the fix, one line per picture.
import json
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps
H = Path(__file__).parent
b, a = (json.loads((H / d / "matrix.json").read_text()) for d in ("before", "after"))
for name in sorted(b):
    fb, fa = (H / d / f"image-{name}.npy" for d in ("before", "after"))
    if not fb.exists() or not fa.exists():
        print(f"{name}: before {b[name].get('Inspire')} | after {a[name].get('Inspire')}"); continue
    ib, ia = np.load(fb).astype(int), np.load(fa).astype(int)
    mb, ma = (np.load(H / d / f"mask-{name}.npy").astype(int) for d in ("before", "after"))
    if ib.shape != ia.shape:
        print(f"{name}: SIZE {ib.shape} -> {ia.shape}"); continue
    transparent = mb[..., 0] > 0
    d = np.abs(ib - ia).max(-1)
    line = [f"MASK {'same' if np.array_equal(mb, ma) else 'DIFFERENT'}", f"opaque pixels {'same' if not d[~transparent].any() else f'DIFFERENT ({int((d[~transparent] > 0).sum())}, largest {int(d[~transparent].max())})'}"]
    if transparent.any():
        line.append(f"{int((d[transparent] > 0).sum())} of {int(transparent.sum())} not opaque pixels changed")
        try:
            with Image.open(H / "files" / name) as i:
                ref = np.asarray(ImageOps.exif_transpose(i).convert("RGB")).astype(int)
            if ref.shape == ia.shape:
                for label, x in (("before", ib), ("after", ia)):
                    e = np.abs(x - ref).max(-1)[transparent]
                    line.append(f"{label}: {int((e > 0).sum())} off the file (largest {int(e.max())})")
        except Exception:
            pass
    line.append(f"image_data {b[name]['image_data bytes']} -> {a[name]['image_data bytes']} bytes")
    print(f"{name}: " + ", ".join(line))
