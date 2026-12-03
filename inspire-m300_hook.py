"""m300_hook.py <base-url>: the crop regions that BBOX Detector (SEGS) gives with the MediaPipe FaceMesh detector, with and without a detailer hook that changes crop regions."""
import json
import re
import sys
import time
import urllib.request

BASE = sys.argv[1].rstrip("/")
for hook in (False, True):
    p = {"1": {"class_type": "LoadImage", "inputs": {"image": "sam-two-people.png"}},
         "2": {"class_type": "MediaPipeFaceMeshDetectorProvider //Inspire", "inputs": {"max_faces": 10, "face": True, "mouth": False, "left_eyebrow": False, "left_eye": False, "left_pupil": False, "right_eyebrow": False, "right_eye": False, "right_pupil": False}},
         "3": {"class_type": "BboxDetectorSEGS", "inputs": {"threshold": 0.5, "dilation": 0, "crop_factor": 3.0, "drop_size": 10, "labels": "all", "bbox_detector": ["2", 0], "image": ["1", 0]}},
         "4": {"class_type": "PreviewAny", "inputs": {"source": ["3", 0]}}}
    if hook:
        p["5"] = {"class_type": "CropRegionEqualMarginDetailerHookProvider", "inputs": {}}
        p["3"]["inputs"]["detailer_hook"] = ["5", 0]
    prompt_id = json.load(urllib.request.urlopen(urllib.request.Request(BASE + "/prompt", data=json.dumps({"prompt": p}).encode(), headers={"Content-Type": "application/json"})))["prompt_id"]
    while True:
        history = json.load(urllib.request.urlopen(f"{BASE}/history/{prompt_id}"))
        if prompt_id in history:
            break
        time.sleep(0.5)
    entry = history[prompt_id]
    shown = entry["outputs"].get("4", {}).get("text", [""])[0]
    print(f"detailer_hook {'linked' if hook else 'not linked'}: {entry['status']['status_str']} | crop regions {re.findall('crop_region=([^a-z]*), bbox', shown)} | bbox {re.findall('bbox=([^a-z]*), label', shown)}")
