# Basic auto face detection and refine example.

This page is archived. For the same job take `FaceDetailer`, which detects and refines in one node, as [Detailers](detailers.md#facedetailer--facedetailer-pipe) shows. [Detectors](detectors.md) and [Detailers](detailers.md) explain every option.

[![DetailerDebug (SEGS/pipe) with noise_mask disabled and enabled](../workflow/advanced-simple.png)](../workflow/advanced-simple.png)

* `UltralyticsDetectorProvider` of the [Impact Subpack](https://github.com/ltdrdata/ComfyUI-Impact-Subpack) loads a detection model. A `bbox/` model gives a `BBOX_DETECTOR` only. A `segm/` model gives a `SEGM_DETECTOR` as well.
  * `bbox/face_yolov8m.pt` finds faces as boxes. `segm/person_yolov8m-seg.pt` finds the silhouettes of people.
  * A SAM model cuts the box of each detection to the silhouette inside it, more exactly than a SEGM model. See [Detectors](detectors.md#sam-detector).
* `BBOX Detector (combined)` returns all detections as one mask. `BBOX Detector (SEGS)` returns `SEGS`: for each detection its crop, its mask, its crop region, its confidence and its label. The Detailer nodes take `SEGS`.
* `noise_mask` decides what the Detailer samples. Enabled, it samples only the mask of each detection and keeps the rest of the crop. Disabled, it samples the whole crop region, and only the masked part is pasted back.
* In the workflow, epiCRealism makes a photo of a woman in a black suit holding a book in an office at 512x768, and `Upscale Image By` makes it twice as large. `BBOX Detector (SEGS)` finds her face.
* Two `DetailerDebug (SEGS/pipe)` nodes refine it with `denoise` 0.6, one with `noise_mask` disabled and one with it enabled. They take the checkpoint and the prompts from the `basic_pipe` that `KSampler (pipe)` passes on. `DetailerDebug (SEGS/pipe)` is `Detailer (SEGS/pipe)` with outputs for the crops.
* `cropped` shows the crop before. `cropped_refined` shows the crop as it was sampled. With `noise_mask` disabled, the whole crop is new: the wall behind her, her hair and her blouse change too. With it enabled, only the box of the face is new. Both paste back only the box.
* The large preview shows the result with `noise_mask` enabled.

* Detector node
    * **threshold**: a detection whose confidence is lower is left out.
    * **dilation**: grows the mask of each detection.
    * **crop_factor**: the crop region is this many times as large as the box of the detection. With a small value the Detailer sees little of the surroundings, and the result can fit them badly.

* Detailer node
    * **guide_size**: the Detailer enlarges each crop until the shorter side of the box (or of the crop region) reaches this size, samples it there and scales it back.
    * **guide_size_for**: whether `guide_size` applies to the box of the detection (`bbox`) or to the crop region around it (`crop_region`).
    * **max_size**: the longer side of the enlarged crop is at most this size. It keeps a long, thin box from being enlarged too much.
    * **feather**: blurs the edge of the mask with which the refined crop is pasted back, so the edge does not show. The value is the width of the blur.
    * **force_inpaint**: when it is off, a detection whose box is already as large as `guide_size` is skipped. When it is on, such a detection is refined at its own size, without enlarging it. It is useful when the aim is to change the area with another prompt rather than to add detail.
    * **noise_mask**: see above.
    * The other options are those of `KSampler`, which the Detailer uses to sample each crop.
