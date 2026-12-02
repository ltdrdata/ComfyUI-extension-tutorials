# SAMDetection Application

* **This page is archived. The SAM detectors and all their inputs are on [Detectors](detectors.md#sam-detector). To make the mask of an object by clicking on it, use [Interactive SAM + PreviewBridge](sam_with_preview_bridge.md).** The technique below still works.

* By using the segmentation feature of SAM, a rough mask becomes the exact shape of an object, which a Detailer can then change without touching what lies around it.

[![A rough mask made exact by SAM](../images/sam.png)](../images/sam.png)

* `Load Image` loads [sam-rough-top.png](../images/inputs/sam-rough-top.png): the photo [sam-two-people.png](../images/sam-two-people.png) with a rough mask painted over the top of the woman in the mask editor (right-click `Load Image`, `Open in MaskEditor`). Put it into `ComfyUI/input`. `Load Image` shows the painted area in grey and returns it as `MASK`. The mask spills over her arm, the strap of her bag and the path.
* `MASK to SEGS` with `combined` on makes one SEG of the rough mask.
* `SAMDetector (combined)` gives SAM the box of that SEG and, with `detection_hint` `center-1`, the center of the box. SAM returns the shape of what it finds there: the top.
* `Pixelwise(SEGS & MASK)` keeps the part of the SEG that the mask of SAM covers. Its `SEGSPreview` shows the top alone over the photo. It keeps only what both masks cover, so paint the rough mask over all of the object.
* `Detailer (SEGS)` repaints that shape with the prompt `a red and white striped t-shirt`. It uses the inpainting model `SD1.5/epicrealism_v10-inpainting.safetensors` with `inpaint_model` on and `denoise` 1.0: an inpainting model sees the photo around the mask, so it draws a new top that fits her. Outside the shape, her arm, the man and the path stay as they were.

* The ```detection_hint``` in ```SAMDetector (combined)``` says which points inside the box SAM gets. ```center-1``` is one point at the center of the box. ```horizontal-2``` is two points on the horizontal center line, and ```vertical-2``` two points on the vertical center line. ```rect-4``` is these four points together, which form a diamond, and ```diamond-4``` is four points at one third and two thirds of the width and the height, which form a rectangle. See [Inputs of the SAM detectors](detectors.md#inputs-of-the-sam-detectors) for the other hints.

* Unlike in face detection, for non-rigid objects, the center point may not always be the segmentation area, so be careful not to assume that the center point is always the segmentation area. `none` then gives SAM the box only.
