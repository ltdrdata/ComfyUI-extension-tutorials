"""Every line of named weights and every preset on the tutorial page against the measurement: python check_page.py <page.md> <measured.json> ...
A row of a table whose first cell is a line and that holds a vector must hold the vector the node made of the line for the LoRA of the examples."""
import json
import re
import sys
from pathlib import Path

page = Path(sys.argv[1]).read_text()
measured = {}
for file in sys.argv[2:]:
    for model, row in json.loads(Path(file).read_text()).items():
        measured.setdefault(model, {}).update(row["lines"])
sd15 = measured["SD1.5"]
vector = re.compile(r"`(-?[\d.]+(?:[ ,]-?[\d.]+){9,})`")
checked = wrong = unknown = 0
for number, line in enumerate(page.splitlines(), 1):
    if not line.startswith("|"):
        continue
    cells = [cell.strip() for cell in line.strip("|").split("|")]
    first = re.fullmatch(r"`([^`]+)`", cells[0])
    given = [match for cell in cells[1:] for match in vector.findall(cell)]
    if first is None or not given or "," not in given[0]:
        continue
    key = first[1]
    if key not in sd15:
        unknown += 1
        print(f"{number}: not measured: {key}")
        continue
    checked += 1
    if sd15[key].get("populated") != given[0]:
        wrong += 1
        print(f"{number}: {key}\n   page     {given[0]}\n   measured {sd15[key].get('populated', sd15[key])}")
print(f"rows with a line and a vector: {checked} checked, {wrong} differ, {unknown} not measured")
names = {tuple(names) for _, names in json.loads(Path(sys.argv[2]).read_text())["SD1.5"]["blocks"]}
print("every block of the examples LoRA has the same 12 sub-blocks:", len(names) == 1, [name.replace("1.transformer_blocks.0.", "").replace("1.", "").replace(".weight", "") for name in next(iter(names))])
for key in ("%IN-ALL, MID=0.5", "%default=0, base=1, IN8.ff.net.2=1", "%default=0, base=1, IN8.self=1", "%default=1", "%default=0, base=1, in1-3=1", "%default=0, base=1, OUT3-5=1", "%default=0, base=1, all2of3=1", "%default=0, base=1, MID=1"):
    print(key, "->", sd15[key].get("populated"), [note[0] for note in sd15[key].get("notes", [])])
flux = measured["FLUX.1"]
for key in ("ALL-1of3", "%default=1"):
    parts = flux[key]["populated"].split(",")
    print("FLUX", key, len(parts), "".join("1" if part == "1" else "0" for part in parts))
