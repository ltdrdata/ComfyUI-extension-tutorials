"""j_dilate: Dilate Mask on a batch of two masks."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tutlib import build

PROMPT = {
    "1": {"class_type": "SAMLoader", "inputs": {"model_name": "sam_vit_b_01ec64.pth", "device_mode": "AUTO"}},
    "2": {"class_type": "LoadImage", "inputs": {"image": "sam-two-people.png"}},
    "3": {"class_type": "UltralyticsDetectorProvider", "inputs": {"model_name": "bbox/face_yolov8m.pt"}},
    "4": {"class_type": "BboxDetectorSEGS", "inputs": {"threshold": 0.5, "dilation": 0, "crop_factor": 3.0, "drop_size": 10, "labels": "all", "bbox_detector": ["3", 0], "image": ["2", 0]}},
    "5": {"class_type": "SAMDetectorSegmented", "inputs": {"detection_hint": "center-1", "dilation": 0, "threshold": 0.93, "bbox_expansion": 0, "mask_hint_threshold": 0.7, "mask_hint_use_negative": "False",
                                                             "sam_model": ["1", 0], "segs": ["4", 0], "image": ["2", 0]}},
    "7": {"class_type": "ImpactDilateMask", "inputs": {"dilation": 50, "mask": ["5", 1]}, "_meta": {"title": "Dilate Mask: 50, on the batch"}},
    "9": {"class_type": "MaskPreview", "inputs": {"mask": ["7", 0]}, "_meta": {"title": "after: each mask of the batch grown by Dilate Mask"}},
    "10": {"class_type": "MaskPreview", "inputs": {"mask": ["5", 1]}, "_meta": {"title": "before: batch_masks, the mask of each face as SAM found it"}},
}
POSITIONS = {"1": (0, 0), "2": (0, 152), "3": (0, 542), "4": (430, 260), "5": (840, 0), "7": (1250, 0), "9": (1701, 0), "10": (1701, 410)}
SIZES = {"1": (320, 82), "2": (340, 320), "3": (320, 78), "4": (320, 224), "5": (320, 218), "7": (361, 58), "9": (1000, 340), "10": (1000, 340)}


def run(ui, proof):
    build(ui, proof, "dilate-mask-batch", PROMPT, POSITIONS, SIZES)
