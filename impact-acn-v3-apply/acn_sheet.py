"""acn_sheet.py <449 folder> <fix acn folder> <out.png>: the Impact route workflow on 9.6 and on the fix, with Advanced-ControlNet 1.6.0."""
import sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont
Q, FX, OUT = sys.argv[1:4]
font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12); bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)
src = json.load(open(f"{Q}/measures.json"))["source"]; m = json.load(open(f"{FX}/measures.json"))
face = [i for i, f in enumerate(src) if f["found"]]; T = 0.089
def counts(run):
    o = [(src[i]["openness"], run[i]["openness"] if run[i]["found"] else float("nan")) for i in face]
    return sum(1 for s, r in o if s > T and r > T), sum(1 for s, r in o if s <= T and r <= T)
shots = [(f"{Q}/out/i449-impact-s1/i449-impact-s1.png", "9.6 (b566dde6): the run stops in Detailer For Video"), (f"{FX}/out/i449-impact-s1/i449-impact-s1.png", "fix: the run ends, 40 frames saved")]
SW, SH = 800, 500; pad = 14
frames = [4, 13, 16, 23, 30]; box = (194, 243, 474, 563); FS = 150
rows = [("source video", lambda i: f"{Q}/out/i449-masks/src", src),
        ("AnimateDiff result, before the detailer", lambda i: f"{FX}/out/i449-impact-s1/none", m["i449-impact-s1/none"]),
        ("ControlNetApply (SEGS), after the detailer", lambda i: f"{FX}/out/i449-impact-s1/impact", m["i449-impact-s1/impact"]),
        ("ControlNetApplyAdvanced (SEGS), after the detailer", lambda i: f"{FX}/out/i449-impact-adv-s1/impact", m["i449-impact-adv-s1/impact"])]
import glob
width = pad * 3 + SW * 2; height = 96 + SH + 60 + len(rows) * (FS * (box[3] - box[1]) // (box[2] - box[0]) + 40) + 10
sheet = Image.new("RGB", (width, height), "white"); d = ImageDraw.Draw(sheet)
d.text((pad, 8), "ControlNetApply (SEGS) -> Detailer For Video with an AnimateDiff model and Advanced-ControlNet 1.6.0: 9.6 stops, the fix runs", font=bold, fill="black")
d.text((pad, 28), "One workflow, loaded and run on the page on each side: AnimateDiff video-to-video of a 40-frame video, then MASK to SEGS for Video (mouth masks) -> ControlNetApply (SEGS)", font=font, fill="black")
d.text((pad, 44), "with the line art of the source frames -> Detailer For Video. seed 1. Mouth openness = inner-lip gap / mouth width (MediaPipe landmarks); open above 0.089.", font=font, fill="black")
y = 70
for k, (f, title) in enumerate(shots):
    x = pad + k * (SW + pad); d.text((x, y), title, font=bold, fill="black"); sheet.paste(Image.open(f).convert("RGB").resize((SW, SH)), (x, y + 20))
y += 20 + SH + 14
d.text((pad, y), "Frames of the fix run, cut around the mouth (x 194-474, y 243-563 of 576 x 768). Of the 19 source frames with the mouth open and the 18 with it closed:", font=bold, fill="black"); y += 24
FH = FS * (box[3] - box[1]) // (box[2] - box[0])
for name, folder, run in rows:
    a, b = counts(run) if run is not src else (19, 18)
    d.text((pad, y + FH // 2 - 16), name, font=bold, fill="black"); d.text((pad, y + FH // 2 + 2), f"open {a} of 19, closed {b} of 18", font=font, fill="black")
    files = sorted(glob.glob(folder(0) + "/f_*.png"))
    for k, i in enumerate(frames):
        x = 420 + k * (FS + 12)
        sheet.paste(Image.open(files[i]).convert("RGB").crop(box).resize((FS, FH)), (x, y))
        d.text((x, y + FH + 2), f"frame {i}: openness {run[i]['openness']:.2f}" if run[i]["found"] else f"frame {i}: no face", font=font, fill="black")
    y += FH + 40
sheet.save(OUT); print(sheet.size)
