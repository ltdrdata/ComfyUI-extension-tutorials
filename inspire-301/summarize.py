"""Summary of one or two outputs of measure_models.py: python summarize.py before.json [after.json]"""
import collections
import json
import sys

runs = [json.load(open(path)) for path in sys.argv[1:]]
for family, rows in runs[0].items():
    layouts = collections.Counter((row["blocks"], row["layout"]) for row in rows)
    sizes = sorted({int(part.split(":")[1]) for row in rows for part in row["layout"].split()})
    print(f"\n## {family}: {len(rows)} LoRAs, {len(layouts)} block layouts, sub-blocks per block {sizes[:1] + sizes[-1:] if sizes else 'none'}")
    for (blocks, layout), count in layouts.most_common(4):
        print(f"   {count:>3} x {blocks} blocks: {layout[:150]}")
    names = list(dict.fromkeys(name for row in rows for name in row["cases"]))
    for name in names:
        cells = []
        for run in runs:
            got = [row["cases"][name]["same"] for row in run[family] if name in row["cases"]]
            cells.append(f"{sum(got):>3}/{len(got):<3}")
        print("   " + "  ".join(cells) + "  " + name)
