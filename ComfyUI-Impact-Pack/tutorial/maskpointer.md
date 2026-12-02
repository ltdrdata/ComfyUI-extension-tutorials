# Mask Pointer: Using the position prompt of SAM to mask

* **This page is archived. To pick an object by clicking points on it, use the SAM Detector of a Preview Bridge: [Interactive SAM + PreviewBridge](sam_with_preview_bridge.md).** The technique below still works.

* **```Mask Pointer``` is an approach to using small masks indicated by mask points in the ```detection_hint``` as prompts for SAM.** Paint a few dots on an object in a mask, and SAM returns the shape of the object under the dots.

[![Dots on a shirt as points for SAM](maskpointer.png)](maskpointer.png)

* `Load Image` loads [maskpointer-dots.png](../images/inputs/maskpointer-dots.png): the photo [sam-two-people.png](../images/sam-two-people.png) with dots painted in the mask editor (right-click `Load Image`, `Open in MaskEditor`). Put it into `ComfyUI/input`. Three large dots are on the shirt of the man, and small dots on his face, his neck, his forearms and the hand of the woman on his arm.
* `Image Composite Masked` of ComfyUI paints the red picture of `Empty Image` where the mask is, so that the first preview shows the dots over the photo.
* `MASK to SEGS` with `combined` off makes a SEG of each dot.
* `SAMDetector (combined)` with `detection_hint` `mask-points` gives the centers of all dots to SAM together, without boxes. With `mask_hint_use_negative` `Small`, the small dots are points to leave out. SAM returns the shirt.
* The second `MASK to SEGS`, with `combined` on, makes one SEG of that shape, which its `SEGSPreview` shows over the photo. `Detailer (SEGS)` repaints it with the prompt `a red and black plaid flannel shirt`, with the inpainting model as in [SAMDetection Application](sam.md).
* With the large dots alone, SAM returns the whole man, his face and arms too. With `center-1` in place of `mask-points`, SAM gets the small box of each dot and returns a small shape inside each box, no larger than the dots.

## The hints that read the mask

* **mask-points**: the center of each SEG is a point for SAM. All points go to SAM in one prompt, without boxes, and SAM returns one shape.
  * Set `combined` of `MASK to SEGS` to off. With `combined` on, all dots are one SEG, and SAM gets only its center.
  * With `mask_hint_use_negative` `Small`, a dot narrower than 10 pixels is a point that SAM must leave out of the shape. Paint larger dots on the object and smaller dots on what to leave out.
* **mask-area**: SAM gets the box of each SEG and points on a grid over its mask: the points where the mask is above `mask_hint_threshold`.
  * With `mask_hint_use_negative` `Small`, the points where the mask is 0 are points to leave out. The points where the mask is above 0 but not above `mask_hint_threshold` are not used at all.
* With either hint, `SAMDetector (segmented)` returns the shape in `batch_masks` too. See [Inputs of the SAM detectors](detectors.md#inputs-of-the-sam-detectors) for the other inputs.
