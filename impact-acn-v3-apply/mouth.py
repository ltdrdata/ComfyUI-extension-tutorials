"""mouth.py: the mouth measure of #449.

openness = gap between the inner lips at the middle (MediaPipe face landmarks 13 and 14) / mouth width (corners 61 and 291).
Landmarks come from the MediaPipe FaceLandmarker task file that comfyui_controlnet_aux ships, read in place.
`python mouth.py <png> ...` prints the measure of each picture."""
import sys
from pathlib import Path
import numpy as np
import mediapipe as mp
from PIL import Image

TASK = "<git>"
LIPS = [61, 146, 91, 181, 84, 17, 314, 405, 321, 375, 291, 409, 270, 269, 267, 0, 37, 39, 40, 185]  # outer lip contour
_landmarker = None


def landmarker():
    global _landmarker
    if _landmarker is None:
        options = mp.tasks.vision.FaceLandmarkerOptions(base_options=mp.tasks.BaseOptions(model_asset_path=TASK), num_faces=1,
                                                        min_face_detection_confidence=0.5, output_face_blendshapes=True)
        _landmarker = mp.tasks.vision.FaceLandmarker.create_from_options(options)
    return _landmarker


def measure(path):
    """{'found', 'openness', 'gap', 'width', 'jaw_open', 'lips'} of the first face in the picture; found False when there is none."""
    rgb = np.ascontiguousarray(np.array(Image.open(path).convert("RGB")))
    h, w = rgb.shape[:2]
    result = landmarker().detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))
    if not result.face_landmarks:
        return dict(found=False)
    p = np.array([(l.x * w, l.y * h) for l in result.face_landmarks[0]])
    gap, width = np.linalg.norm(p[13] - p[14]), np.linalg.norm(p[61] - p[291])
    jaw = next(c.score for c in result.face_blendshapes[0] if c.category_name == "jawOpen")
    return dict(found=True, openness=float(gap / width), gap=float(gap), width=float(width), jaw_open=float(jaw), lips=p[LIPS].round(1).tolist())


if __name__ == "__main__":
    for f in sys.argv[1:]:
        m = measure(f)
        print(Path(f).name, "no face" if not m["found"] else f"openness {m['openness']:.3f} gap {m['gap']:.1f} width {m['width']:.1f} jawOpen {m['jaw_open']:.3f}")
