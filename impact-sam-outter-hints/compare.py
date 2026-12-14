"""compare.py <463 folder> <fix out folder>: every SAMDetector result of the hint sweeps, on 9.6 and on the fix branch.

For each result: whether the two masks are pixel-equal, and for the Outter results the share of each added stroke that is kept,
the pixels outside the modified mask, and the share of the detector mask kept, before and after."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
Q, F = Path(sys.argv[1]), Path(sys.argv[2])
L = lambda f: np.array(Image.open(f).convert("L")) > 127
det = L(Q / "inputs/i463-detector.png")
for n in (1, 2):
    mod = L(Q / f"inputs/i463-modified-{n}.png")
    add = {k: L(Q / f"refs/stroke-{n}-{k}.png") & ~det for k in ("necklace", "blouse")}
    same = {"Outter": [0, 0], "other": [0, 0]}
    print(f"painting {n}")
    for a in sorted((Q / f"out/i463-hints-p{n}/i463/p{n}").glob("*/*_00001_.png")):
        if a.parent.name.startswith("strokes-in-graph"):
            continue
        b = F / f"i463-hints-p{n}/i463/p{n}" / a.parent.name / a.name
        x, y = L(a), L(b)
        kind = "Outter" if ".Outter" in a.name else "other"
        same[kind][0] += 1; same[kind][1] += int((x == y).all())
        if kind == "Outter":
            cells = []
            for m in (x, y):
                cells.append(f"necklace {100 * (m & add['necklace']).sum() / add['necklace'].sum():3.0f}%  blouse {100 * (m & add['blouse']).sum() / add['blouse'].sum():3.0f}%"
                             f"  outside {int((m & ~mod).sum()):6d}  detector {100 * (m & det).sum() / det.sum():5.1f}%")
            print(f"  {a.parent.name + '/' + a.name[:-11]:30s} 9.6: {cells[0]}   fix: {cells[1]}")
    print(f"  pixel-equal to 9.6: Outter {same['Outter'][1]} of {same['Outter'][0]}, every other result {same['other'][1]} of {same['other'][0]}")
