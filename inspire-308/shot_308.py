"""shot_308.py <port> <label>: a Foreach List loop over a folder that holds one picture, without initial_input, run on the page.
Writes inspire-308/shot-<label>.png and the first lines of runs-<label>.txt."""
import sys
from pathlib import Path

from shots_lib import lay_out, load, previews_shown, run, session

HERE = Path(__file__).resolve().parent
port, label = sys.argv[1], sys.argv[2]
OUT = HERE / "inspire-308"
loop = {
    "1": {"class_type": "LoadImageListFromDir //Inspire", "inputs": {"directory": str(HERE / "work" / "one-picture"), "image_load_cap": 0, "start_index": 0, "load_always": True, "sort_method": "Alphabetical (ASC)"}},
    "2": {"class_type": "WorklistToItemList //Inspire", "inputs": {"item": ["1", 0]}},
    "3": {"class_type": "ForeachListBegin //Inspire", "inputs": {"item_list": ["2", 0]}},
    "4": {"class_type": "ImageBatch", "inputs": {"image1": ["3", 3], "image2": ["3", 2]}},
    "5": {"class_type": "ForeachListEnd //Inspire", "inputs": {"flow_control": ["3", 0], "remained_list": ["3", 1], "intermediate_output": ["4", 0]}},
    "6": {"class_type": "PreviewImage", "inputs": {"images": ["5", 0]}},
}
places = {1: (0, 0, 380, 250, None), 2: (430, 0, 260, 90, None), 3: (740, 0, 300, 150, None),
          4: (0, 330, 260, 110, None), 5: (310, 330, 320, 140, None), 6: (680, 300, 360, 340, "Preview Image: the result of the loop")}
lines = [f"{label}, port {port}"]
with session(port, HERE / "work" / f"pw-308-{label}") as ui:
    load(ui, HERE / "work" / f"wf-308-{label}.json", loop)
    lay_out(ui, places)
    entry = run(ui, expect_success=False)
    status = entry["status"]["status_str"]
    if status == "success":
        previews_shown(ui, entry)
        lines.append(f"loop over one picture without initial_input: success, {len(entry['outputs']['6']['images'])} picture in the result")
    else:
        error = next(m[1] for m in entry["status"]["messages"] if m[0] == "execution_error")
        ui.page.wait_for_timeout(1500)
        lines.append(f"loop over one picture without initial_input: {status}, node {error['node_type']}: {error['exception_type']}: {error['exception_message'].strip()}")
    ui.page.mouse.move(5, 500)
    ui.page.screenshot(path=str(OUT / f"shot-{label}.png"))

(OUT / f"runs-{label}.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
