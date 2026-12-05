"""runs_308_counters.py <port> <label>: two prompts sent one right after the other, the second while the first still runs.
Each makes a batch of pictures, enlarges it (which takes the first prompt a moment), splits it into a list and counts the list with
List Counter and Random Generator for List. Appends to inspire-308/runs-<label>.txt."""
import json
import sys
import time
import urllib.request
from pathlib import Path

port, label = sys.argv[1], sys.argv[2]
BASE = f"http://127.0.0.1:{port}"
OUT = Path(__file__).resolve().parent / "inspire-308" / f"runs-{label}.txt"


def prompt(count):
    return {
        "1": {"class_type": "EmptyImage", "inputs": {"width": 64, "height": 64, "batch_size": count, "color": 0}},
        "2": {"class_type": "ImageScale", "inputs": {"image": ["1", 0], "upscale_method": "lanczos", "width": 3072, "height": 3072, "crop": "disabled"}},
        "3": {"class_type": "ImpactImageBatchToImageList", "inputs": {"image": ["2", 0]}},
        "4": {"class_type": "ListCounter //Inspire", "inputs": {"signal": ["3", 0], "base_value": 0}},
        "5": {"class_type": "PreviewAny", "inputs": {"source": ["4", 0]}},
        "6": {"class_type": "RandomGeneratorForList //Inspire", "inputs": {"signal": ["3", 0], "seed": 7}},
        "7": {"class_type": "PreviewAny", "inputs": {"source": ["6", 1]}},
    }


def post(body):
    r = urllib.request.urlopen(urllib.request.Request(BASE + "/prompt", data=json.dumps({"prompt": body}).encode(), headers={"Content-Type": "application/json"}))
    return json.loads(r.read())["prompt_id"], time.monotonic()


def wait(pid):
    while True:
        entry = json.loads(urllib.request.urlopen(f"{BASE}/history/{pid}").read()).get(pid)
        if entry:
            return entry
        time.sleep(0.1)


def started(entry):
    return next(m[1]["timestamp"] for m in entry["status"]["messages"] if m[0] == "execution_start")


def ended(entry):
    return next(m[1]["timestamp"] for m in entry["status"]["messages"] if m[0] in ("execution_success", "execution_error"))


(first, t1), (second, t2) = post(prompt(5)), post(prompt(6))
a, b = wait(first), wait(second)
lines = ["", "Two prompts, the second sent while the first runs:",
         f"the second was sent {int((t2 - t1) * 1000)} ms after the first; the first ran for {ended(a) - started(a)} ms"]
for name, entry in (("first prompt, 5 items", a), ("second prompt, 6 items", b)):
    lines.append(f"{name}: List Counter {', '.join(entry['outputs']['5']['text'])} | Random Generator for List, last 4 digits: {', '.join(t[-4:] for t in entry['outputs']['7']['text'])}")
with OUT.open("a") as f:
    f.write("\n".join(lines) + "\n")
print(label, "\n".join(lines))
