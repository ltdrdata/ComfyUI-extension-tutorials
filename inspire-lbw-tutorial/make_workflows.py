"""Writes the two workflows of the page from the rows of lbw-vectors.json: python make_workflows.py"""
import copy
import json
from pathlib import Path

source = json.loads(Path("../tut/lbw-vectors.json").read_text())
nodes = {node["id"]: node for node in source["nodes"]}
PERCENT = [("the back half of the model", "%default=0, base=1, all2of2=1"),
           ("three values stretched over the model", "%all=~[1,0.5,0]"),
           ("blocks by their ID", "%default=0, base=1, IN7-8=1, MID=1, OUT3-5=1"),
           ("a value for each output block in turn", "%default=0, base=1, out=[1,0.8,0.6]"),
           ("a preset, then one change", "%SD-OUTALL, MID=0.5"),
           ("sub-block values of one block", "%default=0, base=1, IN8=[0 0 0 0 0 0 1 0 0 0 0 0]"),
           ("the cross attention of one block", "%default=0, base=1, IN8.cross=1"),
           ("a preset for any model", "ALL-FRONT-HALF")]
MARKS = [("a FLUX preset on an SD1.5 LoRA", "FLUX-ALL"),
         ("names of blocks the LoRA does not have", "%default=0, base=1, double=1, out=1, in9=1, mid=-1"),
         ("14 values for 12 sub-blocks, 9 entries for 16 blocks", "1,0 1 0 1 0 1 0 1 0 1 0 1 0 1,1,1,1,1,1,1,1,1"),
         ("weights that fit", "%default=0, base=1, out=1")]


def workflow(rows, step):
    graph = {key: copy.deepcopy(value) for key, value in source.items() if key not in ("nodes", "links", "widget_idx_map")}
    graph["nodes"], graph["links"] = [copy.deepcopy(nodes[1])], []
    graph["nodes"][0]["outputs"][0]["links"], graph["nodes"][0]["outputs"][1]["links"] = [], []
    link = 0
    for row, (title, vector) in enumerate(rows):
        loader, preview = copy.deepcopy(nodes[10]), copy.deepcopy(nodes[11])
        loader["id"], preview["id"] = 2 + 2 * row, 3 + 2 * row
        loader["pos"], preview["pos"] = [640, step * row], [1190, step * row]
        loader["order"], preview["order"] = 1 + 2 * row, 2 + 2 * row
        loader["title"], preview["title"] = title, "populated_vector"
        loader["widgets_values"][10] = vector
        if "widgets_values_named" in loader:
            loader["widgets_values_named"]["block_vector"] = vector
        for slot, kind in ((0, "MODEL"), (1, "CLIP")):
            link += 1
            graph["links"].append([link, 1, slot, loader["id"], slot, kind])
            graph["nodes"][0]["outputs"][slot]["links"].append(link)
            loader["inputs"][slot]["link"] = link
        link += 1
        graph["links"].append([link, loader["id"], 2, preview["id"], 0, "STRING"])
        loader["outputs"][2]["links"] = [link]
        preview["inputs"][0]["link"] = link
        graph["nodes"] += [loader, preview]
    graph["last_node_id"], graph["last_link_id"] = 1 + 2 * len(rows), link
    return graph


Path("lbw-percent.json").write_text(json.dumps(workflow(PERCENT, 430), indent=1))
Path("marks.json").write_text(json.dumps(workflow(MARKS, 560), indent=1))
print("written")
