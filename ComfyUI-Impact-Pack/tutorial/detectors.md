# Detectors

The Impact Pack's Detector includes three main types: BBOX, SEGM, and SAM.
* The Detector detects specific regions based on the model and returns processed data in the form of SEGS.
  - `SEGS` is a comprehensive data format that includes information required for **Detailer operations**, such as `masks`, `bbox`, `crop regions`, `confidence`, `label`, and `controlnet` information.
  - Through SEGS, conditioning can be applied for Detailer[[ControlNet](https://www.youtube.com/watch?v=RoWzBo9I0MQ)], and SEGS can also be categorized using information such as labels or size within SEGS[[SEGSFilter](https://www.youtube.com/watch?v=4IjplfhDU60), [Crowd Control](https://www.youtube.com/watch?v=9GSQlxZFrLI)]. The videos show an older version of the nodes.

  - bbox: Detected regions are represented by rectangular bounding boxes consisting of left, top, right, and bottom coordinates.
  - mask: Represents the silhouette of the object within the bbox as a mask, providing a more precise delineation of the object's area. In the case of BBOX detector, the mask area covers the entire bbox region.
  - crop region: Determines the size of the region to be cropped based on the bbox.
    - When the bbox is formed near the border, the area on the opposite side is expanded, resulting in the bbox being off-centered within the crop region.
    - Having a larger crop region provides more context for a more natural inpaint, but it also increases the time required for inpainting.


* BBOX stands for Bounding Box, which captures detection areas as rectangular regions.
  - For example, using the `bbox/face_yolov8m.pt` model, you can obtain masks for the rectangular regions of faces.
  - This can be obtained using the `BBOX_DETECTOR` obtained through `UltralyticsDetectorProvider`, `ONNXDetectorProvider` or [CLIPSegDetectorProvider](clipseg.md#clipsegdetectorprovider).

* SEGM stands for Segmentation, which captures detection areas in the form of silhouettes.
  - For instance, when using the `segm/person_yolov8n-seg.pt` model, you can obtain silhouette masks for human shapes.
  - This can be obtained using the `SEGM_DETECTOR` obtained through `UltralyticsDetectorProvider`.

* SAM generates silhouette masks using the [Segment Anything](https://segment-anything.com/) technique.
  - It cannot be used independently but, when used in conjunction with a `BBOX` model to specify the target for detection, it can create finely detailed silhouette masks for the detected objects.


## Ultralytics Detector

The `UltralyticsDetectorProvider` node loads Ultralytics' detection models and returns either a `BBOX_DETECTOR` or `SEGM_DETECTOR`.
* It is a node of the [Impact Subpack](https://github.com/ltdrdata/ComfyUI-Impact-Subpack). It lists the models in `models/ultralytics/bbox` as `bbox/...` and those in `models/ultralytics/segm` as `segm/...`.
* When using a model that starts with `bbox/`, only `BBOX_DETECTOR` is valid, and `SEGM_DETECTOR` cannot be used.
* If using a model that starts with `segm/`, both `BBOX_DETECTOR` and `SEGM_DETECTOR` can be used.
* `BBOX_DETECTOR` and `SEGM_DETECTOR` can be used with the `BBOX Detector` node and `SEGM Detector` node, respectively. 

The workflow below gives the two outputs of one `segm/` model to the two detector nodes, and the silhouettes to a Detailer.

[![The BBOX_DETECTOR and the SEGM_DETECTOR of a segm model, and a Detailer on the silhouettes](../images/detectors.png)](../images/detectors.png)

* `UltralyticsDetectorProvider` loads `segm/person_yolov8m-seg.pt`, a model for people.
* `BBOX Detector (SEGS)` takes its `BBOX_DETECTOR` and returns a SEG for each person whose mask is the box of the person.
* `SEGM Detector (SEGS)` takes its `SEGM_DETECTOR` and returns the same people with their silhouettes as masks.
* The two `SEGSPreview` nodes show each SEG over the photo, faded outside its mask: a box around each person, and the outline of each person.
* `Detailer (SEGS)` redraws the two people inside their silhouettes with `SD1.5/epicrealism_naturalSinRC1VAE.safetensors` at `denoise` 0.7, with a prompt for each person in `wildcard`, from left to right (`[ASC]` and `[SEP]`). The man now wears a red and black checked flannel shirt and the woman a yellow summer dress. The park around them stays as it was, since only the silhouettes are redrawn. With the boxes, the park inside each box would be redrawn as well.
* The example image is [sam-two-people.png](../images/sam-two-people.png).

### The red X on the SEGM output

The red X that `UltralyticsDetectorProvider` shows on its `SEGM_DETECTOR` output is not an error. The Impact Pack draws it when the selected model name neither starts with `segm/` nor contains `-seg`: such a model gives no `SEGM_DETECTOR`, so leave that output unconnected and use `BBOX_DETECTOR`.


## BBOX Detector (SEGS) and SEGM Detector (SEGS)

`BBOX Detector (SEGS)` (`BboxDetectorSEGS`) takes a `BBOX_DETECTOR`, and `SEGM Detector (SEGS)` (`SegmDetectorSEGS`) takes a `SEGM_DETECTOR`. Both return the detections in an image as `SEGS`, and both have the same inputs.

* `threshold`: a detection that the model scores lower than this is left out. Lower it when an object is missed, raise it when other things are found as well.
* `dilation`: grows the mask of each detection, with a square kernel of this size in pixels. With a BBOX detector the mask is a box, and it stays a box, only larger.
* `crop_factor`: the crop region is this many times as wide and as high as the bbox, and at most the size of the image.
* `drop_size`: a detection is kept only when its bbox is wider and higher than this many pixels. Raise it to leave out small faces in the background.
* `labels`: the labels to keep, separated by commas, such as `person, car`. `all` (the default) keeps every detection.
  * The label of a detection comes from the model. `Decompose (SEGS)` and `From SEG_ELT` show the label of each SEG, as the workflow [detector-labels.png](#the-labels-of-a-model) does.
  * `eyes`, `eyebrows` and `pupils` keep the left and the right part of the [MediaPipe face mesh](mediapipe.md).
* `detailer_hook` (optional): a hook that filters the detections, such as the SEGS filter hooks of [Detailer hooks](detailer_hooks.md#choose-which-detections-to-refine).
* The nodes take one image. A batch of several images stops with an error. Turn the batch into a list as [Batching with Detailer](batching-detailer.md) shows: the node then runs once for each image.

The workflow below gives the `SEGM_DETECTOR` of `segm/yolov8m-seg.pt` to two `SEGM Detector (SEGS)` nodes. Both keep the label `person`, and they differ only in `drop_size`. The SEGS of `drop_size` 100 go to a `Detailer (SEGS)` with the prompt `photo of a young woman in a yellow blazer and a white blouse, short hair, detailed face` at `denoise` 0.45.

[![SEGM Detector (SEGS) with drop_size 10 and 100, and a Detailer on drop_size 100](../workflow/segm-detector-drop-size.png)](../workflow/segm-detector-drop-size.png)

* With `drop_size` 10, the detector keeps the three people. `SEGSPreview` shows each SEG faded outside its mask, and the mask is the silhouette of the person. A Detailer on these SEGS would redraw the small man in the background with the prompt of the women as well, and turn him into a young woman in a suit.
* With `drop_size` 100, the small man is left out, because his bbox is not both wider and higher than 100 pixels. The Detailer refines the two women only, and he stays as he was.
* The example image is [combination-original.png](../images/combination-original.png).

### The labels of a model

[![The labels of a model with many classes, and a Detailer on the people](../workflow/detector-labels.png)](../workflow/detector-labels.png)

* `UltralyticsDetectorProvider` loads `segm/yolov8m-seg.pt`, a model for many kinds of objects. Its `BBOX_DETECTOR` goes to two `BBOX Detector (SEGS)` nodes.
* With `labels` `all`, the detector keeps every SEG: three people, a car and a tie. `Decompose (SEGS)` gives the SEGs as a list, `From SEG_ELT` the `label` of each, and `String List to String` joins the labels into one text.
* With `labels` `person`, it keeps the three people, and `SEGSPreview` shows them. `Detailer (SEGS)` refines them at `denoise` 0.4, with a prompt for each person in `wildcard`, from left to right. The car is not a SEG of this detector, so the Detailer leaves it as it was.
* The example image is [combination-original.png](../images/combination-original.png).


## BBOX Detector (combined) and SEGM Detector (combined)

`BBOX Detector (combined)` (`BboxDetectorCombined_v2`) and `SEGM Detector (combined)` (`SegmDetectorCombined_v2`) return a `MASK` in place of `SEGS`. It is one mask in the size of the image that holds every detection.

* Take them where a plain mask is wanted, such as for inpainting or a mask operation.
* `threshold` and `dilation` work as above. `dilation` is 4 by default for the BBOX node and 0 for the SEGM node.
* There is no `crop_factor`, `drop_size` or `labels`. The mask holds every detection above `threshold`, whatever its label.
* When nothing is found, the mask is empty.

In the workflow below, the two combined detectors take the two outputs of the person model `segm/person_yolov8m-seg.pt`, and each mask keeps the people sharp in front of a blurred background.

[![BBOX Detector (combined) and SEGM Detector (combined): the two masks, and each mask in use](../workflow/detectors-segs-and-mask.png)](../workflow/detectors-segs-and-mask.png)

* `BBOX Detector (combined)` returns one mask with the box of each person, and `SEGM Detector (combined)` one mask with the silhouette of each person. The two `Preview Mask` nodes show the two masks, each in the size of the photo.
* `Blur Image` blurs the photo, `Gaussian Blur Mask` softens the edge of each mask, and `Image Composite Masked` puts the sharp photo over the blurred one where the mask is.
* With the boxes, the park inside the boxes stays sharp around the people. With the silhouettes, only the people stay sharp, as with a portrait lens.
* The silhouette of a segmentation model such as `person_yolov8m-seg` is coarse and a little larger than the person, so a thin rim of the sharp background stays around the hair. A negative `dilation`, such as -8, shrinks the silhouettes and removes the rim; for a finer outline, give the people to SAM.
* The example image is [sam-two-people.png](../images/sam-two-people.png).


## ONNX Detector (SEGS/legacy)

`ONNX Detector (SEGS/legacy) - use BBOXDetector` (`ONNXDetectorSEGS`) is `BBOX Detector (SEGS)` under an old name. It has the same inputs and gives the same result, and it stays so that old workflows still load. Take `BBOX Detector (SEGS)` in a new workflow.

* `ONNXDetectorProvider` loads an `.onnx` model from `models/onnx` and returns a `BBOX_DETECTOR`. Give it to `BBOX Detector (SEGS)` like any other `BBOX_DETECTOR`.
* It takes a model in one of two formats. [ONNX detection models](ONNX.md) says where to get such models and has a workflow for them.
  * A detection model that Ultralytics YOLO exported to ONNX, in V9.3.1 or later. The labels of its SEGS are the class names of the model, such as `face`.
  * The NudeNet model `detector_v2_base_checkpoint.onnx`, which the ONNX detector was written for. The labels of its SEGS are the class numbers of the model, such as `0` or `2`. Write these numbers in `labels`.
* A model in another format stops the detector node with an error. In V9.3.1 or later the error names the two formats.
* The model runs on the CPU.

In the workflow below, the legacy node finds the faces, and `Detailer (SEGS)` refines them.

[![ONNX Detector (SEGS/legacy) with a Detailer](../workflow/onnx-detector-legacy.png)](../workflow/onnx-detector-legacy.png)

* `ONNXDetectorProvider` loads `yolov8n-face-lindevs.onnx`, a face model exported by Ultralytics YOLO.
* `ONNX Detector (SEGS/legacy)` finds the two faces. `SEGSPreview` shows the SEG of each face over the photo: the box of the face, and around it the rest of the crop region, faded. It takes the photo in `fallback_image_opt`, since the SEGS of an ONNX model carry no picture of their own.
* `Detailer (SEGS)` refines the two faces with `SD1.5/epicrealism_naturalSinRC1VAE.safetensors` at `denoise` 0.35. Its `wildcard` gives each face its own prompt, from left to right (`[ASC]` and `[SEP]`, see [Special syntax for Detailer wildcard](ImpactWildcard.md#special-syntax-for-detailer-wildcard)).
* `BBOX Detector (SEGS)` in place of the legacy node gives the same SEGS and the same result. To move an old workflow over, make that change: its inputs and widgets have the same names in the same order.
* The example image is [sam-two-people.png](../images/sam-two-people.png).


## SAM Detector

`SAMDetector (combined)` (`SAMDetectorCombined`) and `SAMDetector (segmented)` (`SAMDetectorSegmented`) find the shape of the object in each SEG with SAM. They take the `SEGS` of a detector, the image the SEGS were found in, and the `SAM_MODEL` of `SAMLoader (Impact)`.

* SAM does not find objects by itself. The SEGS say where to look, and SAM finds the outline of what is there.
* `SAMDetector (combined)` returns one `MASK` that holds the shapes of all SEGs.
* `SAMDetector (segmented)` returns the same mask as `combined_mask`, and the shape of each SEG as `batch_masks`: a batch with a mask in the size of the image for each SEG.
  * Only `combined_mask` is dilated.
  * With `detection_hint` `mask-points`, `batch_masks` holds one mask for all SEGs.
* To give the SEGS the shapes, put the SEGS and the mask into `Pixelwise(SEGS & MASK)`. The [Simple Detector](#simple-detector) does the detection, SAM and this step in one node.
* Only the `SAM_MODEL` of `SAMLoader (Impact)` works. The `SAM_MODEL` of another pack's loader, such as the one of WAS Node Suite, stops the node with an error that says to use `SAMLoader (Impact)`.

The workflow below uses the `BBOX Detector` to generate `SEGS`, and then the `SAMDetector` nodes to create more precise segments.

[![SAM in the boxes of the faces, and a Detailer on the shapes](../images/detectors-sam-v2.png)](../images/detectors-sam-v2.png)

* `BBOX Detector (SEGS)` finds the two faces. `SEGS to MASK (combined)` shows their boxes.
* `SAMLoader (Impact)` loads the SAM model `sam_vit_b_01ec64.pth`, and in each box SAM finds the face. `SAMDetector (combined)` returns both faces in one mask, and `SAMDetector (segmented)` a mask for each face in `batch_masks`; a `Preview Mask` shows each.
* `Pixelwise(SEGS & MASK)` cuts each SEG of the BBOX detector to the mask of `SAMDetector (combined)`, and `SEGSPreview` shows the SEGS over the photo, faded outside the shapes.
* `Detailer (SEGS)` refines the faces inside their shapes with `SD1.5/epicrealism_naturalSinRC1VAE.safetensors` at `denoise` 0.35, with a prompt for each face in `wildcard`. Hair and background outside the shapes are not redrawn.
* The example image is [sam-two-people.png](../images/sam-two-people.png).

### Inputs of the SAM detectors

* `detection_hint`: what SAM gets for each SEG. The node's tooltip recommends `center-1`: the other hints were added as experiments and do not work well.
  * `center-1`: the box of the SEG and one point at its center.
  * `none`: the box only.
  * `horizontal-2`: the box and two points on its horizontal center line, at one third and two thirds of its width. `vertical-2`: the same on the vertical center line.
  * `rect-4`: the box and the four points of `horizontal-2` and `vertical-2`, which form a diamond.
  * `diamond-4`: the box and four points at one third and two thirds of its width and of its height, which form a rectangle.
  * `mask-point-bbox`: the same as `center-1`.
  * `mask-area`: the box and points on a grid over the mask of the SEG, where the mask is above `mask_hint_threshold`. It is for SEGS whose mask is a shape, such as those of `MASK to SEGS`.
  * `mask-points`: no boxes. The center of each SEG is a point, and all points go to SAM together, which returns one shape. See [Mask Pointer](maskpointer.md).
* `threshold`: SAM proposes several masks for a box, each with a score. The masks that score at least `threshold` are joined; when none does, the best one is used. A higher value gives a narrower mask: for a person it may take only the clothes.
* `bbox_expansion`: widens the box of each SEG by this many pixels on every side before SAM gets it.
* `dilation`: grows the result mask, with a square kernel of this size in pixels. A negative value shrinks it.
* `mask_hint_threshold`: used by `mask-area` only, see above.
* `mask_hint_use_negative`: adds points that SAM must leave out of the mask.
  * `False`: none.
  * `Small`: with `mask-points`, a SEG narrower than 10 pixels becomes a point to leave out. With `mask-area`, the points where the mask of the SEG is 0.
  * `Outter`: points on a grid outside the crop region of each SEG. It does not apply to `mask-points`. The code lays the grid out with the width and the height of the picture swapped, so on a picture that is not square the points miss part of it and fall outside it.

### SAM, SAM2 and SAM3 models

`SAMLoader (Impact)` selects the kind of model by the file name, and the nodes that take a `SAM_MODEL` work with each of them.

| Model | Files | What it needs |
| --- | --- | --- |
| SAM | `.pth`, `.pt` or `.safetensors` files in `models/sams`. A name with `vit_h` or `vit_l` selects that model, any other name is ViT-B. | Nothing more. The `.safetensors` form, such as the files of [kornia/sam](https://huggingface.co/kornia/sam), loads since V9.0.2. |
| SAM2 | `sam2_hiera_*.pt` and `sam2.1_hiera_*.pt` in `models/sams`, under their original names. | The `sam2` package. Since V9.1 it is not installed with `requirements.txt`: run `pip install -r requirements-sam2.txt` in the Impact Pack directory with the Python of ComfyUI. |
| SAM3 | A file whose name starts with `sam3`, in `models/sams` or `models/checkpoints`, such as [`sam3.1_multiplex_fp16.safetensors`](https://huggingface.co/Comfy-Org/sam3.1/resolve/main/checkpoints/sam3.1_multiplex_fp16.safetensors). | Impact Pack V9.1 or later and ComfyUI v0.21.0 or later. No extra package: it runs on ComfyUI's own SAM3. |

* A [MobileSAM](https://github.com/ChaoningZhang/MobileSAM) file, such as `mobile_sam.pt`, loads as a SAM model under any file name (V9.4 or later).
* `SAMLoader (Impact)` does not list a file whose name holds `hq`.
* A SAM3 model works in `SAMDetector (combined)`, `SAMDetector (segmented)`, the `Simple Detector` nodes and the `sam_model_opt` of the detailers. Since V9.1 a SAM2 model works in `SAMDetector (segmented)` too.
* SAM3 returns one mask for a prompt, without a score. The `threshold` of a SAM detector does not apply to it.
* The SAM editor (`Open in SAM Detector`) takes SAM models, and after V9.4 SAM2 and SAM3 models too. See [Interactive SAM + PreviewBridge](sam_with_preview_bridge.md#the-model-of-the-sam-detector).

`device_mode` says where a SAM or SAM2 model is kept between detections.
* `AUTO`: the model moves to the GPU for a detection and back to the CPU afterwards.
* `Prefer GPU`: the model moves to the GPU once and stays there. When the VRAM is short it stays on the CPU, with a line in the log.
* `CPU`: the model runs on the CPU.
* Since V9.1.1 the three modes work for a SAM2 model as well. Before, `Prefer GPU` failed in `SAMLoader (Impact)` and `CPU` ran on the GPU.
* `device_mode` does not apply to a SAM3 model. ComfyUI's model management places it.

The workflow below gives the two faces that the `BBOX Detector` finds to a SAM3 model, as in [SAM Detector](#sam-detector). `SAMDetector (combined)` returns one mask with both faces, and the `batch_masks` of `SAMDetector (segmented)` holds a mask for each face. `Detailer (SEGS)` refines the faces inside their shapes. To use another model, select it in `SAMLoader (Impact)`. The rest of the workflow stays as it is.

[![SAM3 in the SAM detectors](../workflow/sam3-detectors.png)](../workflow/sam3-detectors.png)

* The example image is [sam-two-people.png](../images/sam-two-people.png).


## Simple Detector

The `Simple Detector` first performs primary detection using `BBOX_DETECTOR` and then generates `SEGS` using the intersected mask from the detection results of `SEGM_DETECTOR` or `SAMDetector`. In `Simple Detector (SEGS)` (`ImpactSimpleDetectorSEGS`) it does in one node what `BBOX Detector (SEGS)`, a SAM detector or `SEGM Detector (SEGS)`, and `Pixelwise(SEGS & MASK)` do in three.

* `sam_model_opt` and `segm_detector_opt` are both optional inputs, and if neither of them is provided, the detection results from BBOX are returned as is. When both inputs are provided, `sam_model_opt` takes precedence, and the `segm_detector_opt` input is ignored.

* `SAM` needs a detector to say where to look, but it gives finer shapes than a `SEGM` model. The workflow below compares the two. Without a second model, the masks are the boxes.

[![The Simple Detector with SAM and with a person SEGM model, and a Detailer on the SAM shapes](../images/detectors-simple.png)](../images/detectors-simple.png)

* The two `Simple Detector (SEGS)` nodes find the faces with `bbox/face_yolov8m.pt`. One has `sam_vit_b_01ec64.pth` in `sam_model_opt`, the other the `SEGM_DETECTOR` of `segm/person_yolov8n-seg.pt` in `segm_detector_opt`. The two `SEGSPreview` nodes show their SEGS over the photo.
* With SAM, each face is cut to its shape. With the person SEGM model, the silhouette of the person covers nearly the whole box of the face, so each face keeps nearly its box: a person model gives little gain for faces.
* `Detailer (SEGS)` refines the faces inside the SAM shapes with `SD1.5/epicrealism_naturalSinRC1VAE.safetensors` at `denoise` 0.35, with a prompt for each face in `wildcard`.
* The example image is [sam-two-people.png](../images/sam-two-people.png).

### Inputs of the Simple Detector

* `bbox_threshold`, `bbox_dilation`, `crop_factor` and `drop_size` are the `threshold`, `dilation`, `crop_factor` and `drop_size` of the BBOX detection, as in `BBOX Detector (SEGS)`.
* `sub_threshold` and `sub_dilation` are the `threshold` and `dilation` of the second step, SAM or the SEGM detection.
* `sub_bbox_expansion` widens the box that SAM gets by this many pixels on every side. It applies to SAM only.
* The mask of each SEG is the part of the SAM or SEGM mask that lies inside the mask of its BBOX detection. Raise `bbox_dilation` when the silhouette reaches out of the box.
* `sam_mask_hint_threshold` has no effect. The Simple Detector gives SAM the hint `center-1`, and the value applies to `mask-area` only.
* `post_dilation` grows the final mask of each SEG. A negative value shrinks it.
* There is no `labels` input. Filter the result with `SEGS Filter (label)`.
* `Simple Detector (SEGS)` takes one image, as `BBOX Detector (SEGS)` does.

### Simple Detector (SEGS/pipe)

`Simple Detector (SEGS/pipe)` (`ImpactSimpleDetectorSEGSPipe`) takes `bbox_detector`, `segm_detector_opt`, `sam_model_opt` and `detailer_hook` from a `DETAILER_PIPE`, such as the one of `ToDetailerPipe` or the `detailer_pipe` output of `FaceDetailer`. The other inputs and the rules are those of `Simple Detector (SEGS)`, and the `detailer_hook` of the pipe applies to the detection as in `BBOX Detector (SEGS)`.

[![Simple Detector (SEGS/pipe) with the detectors of a detailer pipe](../workflow/simple-detector-pipe.png)](../workflow/simple-detector-pipe.png)

* `ToDetailerPipe` puts the checkpoint, the two prompts, the face model `bbox/face_yolov8m.pt` and the SAM model `sam_vit_b_01ec64.pth` into one `DETAILER_PIPE`, the pipe that a Detailer (pipe) takes.
* `Simple Detector (SEGS/pipe)` takes the face model and the SAM model from the pipe. The masks of its SEGs are the faces as SAM found them, not their boxes: `SEGSPreview` shows the shapes over the photo.
* The detector does not use the checkpoint and the prompts of the pipe. `DetailerPipe -> BasicPipe` takes them out of the same pipe, and `Detailer (SEGS/pipe)` refines the faces with them at `denoise` 0.35, with a prompt for each face in its `wildcard`.
* The example image is [sam-two-people.png](../images/sam-two-people.png).


## Simple Detector For AnimateDiff

`Simple Detector For AnimateDiff` is a detector designed for video processing, such as AnimateDiff, based on the Simple Detector.

* In the node menu it is `Simple Detector for Video (SEGS)` (`ImpactSimpleDetectorSEGS_for_AD`). It takes the frames as a batch in `image_frames`, runs the detection of the Simple Detector on each frame, and returns one `SEGS` for all frames. It has no `post_dilation`.
* The basic configuration is similar to the Simple Detector, but additional features such as `masking_mode` and `segs_pivot` are provided.
* `masking_mode` configures how masks are composed:
  * `Pivot SEGS`: Utilizes only one mask from the segs specified by `segs_pivot`. When used in conjunction with the Combined mask, it employs a unified mask that encompasses all frames.
  * `Combine neighboring frames`: each frame's mask is joined with the masks of the frame before it and of the frame after it. Up to V9.4 the node joins the frame before twice and never the frame after, and the first two frames keep their own masks, so the masks are narrower there.
  * `Don't combine`: Uses the original mask for each frame without combining them.
  * With `Combine neighboring frames` and `Don't combine`, the mask of each SEG is a batch with a mask for every frame, cut to the SEG of `segs_pivot`.
* `segs_pivot` sets the mask image that serves as the basis for identifying SEGS.
  * `Combined mask`: Combines the masks of all frames into one frame before identifying separate masks for each SEGS. If moving objects overlap, they may be recognized as a single object.
  * `1st frame mask`: takes the SEGS from the mask of the first frame. The SEGS leave the node without the picture of the first frame, so a video Detailer crops every frame itself. It works after V9.4. Up to V9.4, with `Pivot SEGS` the node returns a list in place of `SEGS`, and the next node stops with `'Tensor' object has no attribute 'cropped_mask'`. With the other two modes, the node itself stops with that error. Use `Combined mask` there.

In the workflow below, the two masking modes blur the face of a woman who walks toward the camera, in every frame of a video.

[![Simple Detector for Video with Pivot SEGS and with Don't combine, each blurring the face](../workflow/simple-detector-for-video.png)](../workflow/simple-detector-for-video.png)

* `Load Video` and `Get Video Components` of ComfyUI give the 12 frames of [detector-video-walk.mp4](../images/inputs/detector-video-walk.mp4). Put the video in the `input` folder of ComfyUI. The face model `bbox/face_yolov8m.pt` finds her face in each frame.
* `SEGS to Mask Batch` gives the masks of the SEGS, `Blur Image` blurs the frames, and `Image Composite Masked` puts the blurred frames over the frames where the mask is.
* With `Pivot SEGS`, the face has one mask: the area that its boxes cover in all frames. The same area is blurred in every frame, along the whole path of her face.
* With `Don't combine`, the face has the box of each frame, and the blur follows her face from frame to frame.
* With `sam_model_opt` or `segm_detector_opt`, SAM or the SEGM model runs on every frame, as in the Simple Detector.
* To refine the face in every frame instead, give the `SEGS` to `Detailer For Video (SEGS/pipe)`, see [Detailers for video](detailers.md#detailers-for-video).


## SAM2 Video Detector / SAM3 Video Detector

`SAM2 Video Detector (SEGS)` and `SAM3 Video Detector (SEGS)` track objects through the frames of a video.

* The `bbox_detector` finds the objects in the first frame. The SAM model then follows each of them through all frames.
  * When the first frame has no object, the last frame is tried, and the objects are followed backwards.
* The result is a `SEGS` with one SEG for each object. The mask of a SEG is a batch that holds the mask of that object in every frame.
* `SAM2 Video Detector (SEGS)` needs a SAM2 model, and `SAM3 Video Detector (SEGS)` (V9.1 or later) needs a SAM3 model. Each node reports the other kind of model as an error.
* `sam2_threshold` of the SAM2 node decides which pixels belong to the mask. At 0.5, the default, a pixel belongs to it when SAM2 finds it more likely in than out. The node compares the raw score of SAM2 with `sam2_threshold` x 100 - 50, so a small change of the value is a large change of the mask: 0.6 already keeps only the pixels SAM2 is nearly sure of. The SAM3 node has no such input: SAM3 returns masks.

In the workflow below, the `BBOX_DETECTOR` of the person model `segm/person_yolov8m-seg.pt` finds the woman in the first frame of [detector-video-walk.mp4](../images/inputs/detector-video-walk.mp4), and `SAM3 Video Detector (SEGS)` follows her through the 12 frames while she walks toward the camera. Her mask in every frame keeps her sharp in front of a blurred background.

[![SAM3 Video Detector (SEGS), with the background blurred around the tracked person](../workflow/sam3-video-detector.png)](../workflow/sam3-video-detector.png)

* Put the video in the `input` folder of ComfyUI. `Load Video` and `Get Video Components` are nodes of ComfyUI. A batch of frames from any other node works the same way.
* `drop_size` 100 leaves out the small people in the background, so the one SEG is the woman. With `drop_size` 10 a person in the background is a second SEG, and `SEGS to Mask Batch` gives the 12 masks of the first SEG and then the 12 of the second.
* `SEGS to Mask Batch` gives her mask in each of the 12 frames, and `Preview Mask` shows them: the mask follows her from frame to frame. `Gaussian Blur Mask` softens its edge, and `Image Composite Masked` puts each frame over a blurred copy of it, through that mask: wherever she walks, she stays sharp.
* To give the boxes of the tracked objects to nodes of ComfyUI such as `Draw BBoxes` and `Crop By Bounding Boxes`, see [The boxes of a video](segs.md#the-boxes-of-a-video).

The same workflow with `SAM2 Video Detector (SEGS)` and the SAM2 model `sam2.1_hiera_small.pt` tracks her as well:

[![SAM2 Video Detector (SEGS), with the background blurred around the tracked person](../workflow/sam2-video-detector.png)](../workflow/sam2-video-detector.png)

* `sam2_threshold` is 0.5, the default.
* `SAMLoader (Impact)` loads the SAM2 model only with the `sam2` package installed, see [SAM, SAM2 and SAM3 models](#sam-sam2-and-sam3-models).


## MASK to SEGS

`MASK to SEGS` makes `SEGS` from a mask, so that a mask from any source can be given to the Detailer.

* `combined` off: every separate area of the mask becomes a SEG of its own.
* `combined` on: the whole mask becomes one SEG. Its bbox is the box around all areas.
* `bbox_fill`: the mask of each SEG is replaced by its bbox. With `combined` on, that is the box around all areas.
* `crop_factor`: the size of the crop region around the bbox, as in the detectors.
* `drop_size`: with `combined` off, an area is kept only when its bbox is wider and higher than this many pixels.
* `contour_fill`: with `combined` off, the mask of each SEG is its area with the holes filled, at full strength. Off, the mask keeps the values of the input mask inside the area, holes and soft edges included. With `combined` on it does nothing.
* `MASK to SEGS for Video` does the same for a batch of masks.

In the workflow below, the mask is the alpha channel of [sam-two-people-mask.png](../images/inputs/sam-two-people-mask.png): a mask over the two faces, as the mask editor of `Load Image` paints one. Put the picture in the `input` folder of ComfyUI.

[![MASK to SEGS with combined and bbox_fill, and a Detailer](../workflow/mask-to-segs-combined.png)](../workflow/mask-to-segs-combined.png)

* `Load Image` gives the mask at its `MASK` output, and three `MASK to SEGS` nodes make SEGS of it at `crop_factor` 1.5. A `SEGSPreview` shows the SEGS of each over the photo.
* With `combined` off, there is a SEG for each face. With `combined` on, one SEG holds both faces. With `bbox_fill` on as well, the mask of that one SEG is its whole bbox.
* `Detailer (SEGS)` refines each face of `combined` off inside its area of the mask with `SD1.5/epicrealism_naturalSinRC1VAE.safetensors` at `denoise` 0.35, with a prompt for each face in `wildcard`.
* Since V9.1.1 the bbox of a `combined` SEG ends where the mask ends. Before, it was one pixel short on the right and at the bottom, and `bbox_fill` with `combined` on did not fill the box of the mask. A workflow that uses `combined` gets results that differ by these pixels.

## Bounding Boxes to SEGS

`Bounding Boxes to SEGS` (`ImpactBoundingBoxesToSEGS`, V9.3 or later) makes `SEGS` from the `BOUNDING_BOX` that nodes of ComfyUI give, so that what they find can be given to the Detailer. `SAM3 Detect`, `Run Real-Time Detection (RT-DETR)`, `Detect Face Landmarks (MediaPipe)`, `Create Bounding Boxes` and `Bounding Box` give such boxes.

* Each box becomes a SEG, as `BBOX Detector (SEGS)` gives it: the mask of the SEG is the box.
* `image`: the image that the boxes belong to. It gives the `SEGS` their size, and each SEG the picture of its crop region.
* `crop_factor`: the size of the crop region around the bbox, as in the detectors.
* The `label` and the `score` of a box become the label and the confidence of its SEG. A box without them gets an empty label and a confidence of 1.
* A box that reaches over the border of the image is cut to the image. A box outside the image gives no SEG. When no box is left, the result is a `SEGS` without SEGs.
* The node takes the boxes of one image. The boxes of several frames and a batch of several images stop with an error, as in the detectors.

In the workflow below, `SAM3 Detect` of ComfyUI finds the faces that the text `face:4` names, at most four of them. `Bounding Boxes to SEGS` turns its `bboxes` into `SEGS`. `SEGSPreview` shows the two SEGs, and `Detailer (SEGS)` refines them.

[![Bounding Boxes to SEGS](../workflow/bounding-boxes-to-segs.png)](../workflow/bounding-boxes-to-segs.png)

* The `Load Checkpoint` node titled SAM3 loads `sam3.1_multiplex_fp16.safetensors` for `SAM3 Detect`. It is the file that `SAMLoader (Impact)` loads, see [SAM, SAM2 and SAM3 models](#sam-sam2-and-sam3-models).
* `Detailer (SEGS)` samples with `SD1.5/epicrealism_naturalSinRC1VAE.safetensors` at `denoise` 0.35. Its `wildcard` gives each face its own prompt, from left to right (`[ASC]` and `[SEP]`, see [Special syntax for Detailer wildcard](ImpactWildcard.md#special-syntax-for-detailer-wildcard)), so the man and the woman stay who they are and only get sharper.
* To get the shape of each object instead of its box, give the `SEGS` to a [SAM Detector](#sam-detector), as after a BBOX detector. The `masks` of `SAM3 Detect` become `SEGS` through [MASK to SEGS](#mask-to-segs).
* For the other direction, see [SEGS to bounding boxes](segs.md#segs-to-bounding-boxes).


## Classifying SEGS

`SEGS Classify` (`ImpactSEGSClassify`) splits a `SEGS` in two by what an image classifier sees in each SEG, such as female and male faces. The classifier is a model from Hugging Face that `HF Transformers Classifier Provider` (`ImpactHFTransformersClassifierProvider`) loads.

### HF Transformers Classifier Provider

* `preset_repo_id`: the Hugging Face repository of an image classification model, such as `rizvandwiki/gender-classification-2`, a model for gender classification. `Manual repo id` takes the repository written in `manual_repo_id`.
* The node downloads the model from Hugging Face the first time it runs, and reads it from the Hugging Face cache after that. The environment variable `HF_HOME` sets where the cache is.
* `device_mode`: `CPU` runs the model on the CPU. `AUTO` and `Prefer GPU` do the same: the model runs on the device of ComfyUI, normally the GPU.

The workflow below gives the classifier to `SEGS Classify`, which is explained in the next section.

[![SEGS Classify with a gender classifier](../workflow/segs-classify.png)](../workflow/segs-classify.png)

* `BBOX Detector (SEGS)` finds the faces. `HF Transformers Classifier Provider` loads `rizvandwiki/gender-classification-2`, which is downloaded on the first run.
* `SEGS Classify` with `#Female > #Male` gives the faces that the model finds more female than male to `filtered_SEGS`, and the other faces to `remained_SEGS`. A `SEGSPreview` shows each part.
* `String List to String` joins the `detected_labels` into one text, and `Preview as Text` shows it.
* The example image is [sam-two-people.png](../images/sam-two-people.png).

### SEGS Classify

* The classifier looks at the crop region of each SEG, not only at its bbox. The `crop_factor` of the detector decides how much of the surroundings it sees.
* `preset_expr` holds the condition. `Manual expr` takes the condition written in `manual_expr`.
* A condition is one comparison of a label with a number or with another label, such as `female > 0.5` or `#Female > #Male`. The operators are `>`, `<`, `>=`, `<=` and `=`.
  * A label stands for the score the model gives the SEG for that label. The labels are those of the model: see the `config.json` of its repository, or the `detected_labels` output.
  * `#Female` stands for whichever of `female`, `Female`, `Human Female`, `woman`, `women` and `girl` the model returns, and `#Male` for `male`, `Male`, `Human Male`, `man`, `men` and `boy`. One condition then works with models that name their labels differently.
  * Text after the comparison is ignored, so `and` and `or` do not work. Write a number as `0.5`, not `.5`.
  * A label with a space in its name cannot be written in a condition. `#Female` and `#Male` cover `Human Female` and `Human Male`.
* `filtered_SEGS` holds the SEGs for which the condition holds, and `remained_SEGS` all others.
  * A SEG also goes to `remained_SEGS` when a label of the condition is not among the labels the model returned for it.
  * A condition that is not a comparison sends every SEG to `remained_SEGS`, without an error.
* `ref_image_opt`: the image the SEGS were detected in. SEGS from `ONNXDetectorProvider` or `MASK to SEGS` carry no picture of their own, and the classifier then reads their crop region from this image. Without it, such SEGs go to `remained_SEGS`.
* `detected_labels`: the labels the model returned for the SEGs, as a list with each label once. `rizvandwiki/gender-classification-2` returns `female` and `male`.

The workflow below refines the faces of a man and a woman with a prompt for each.

[![A Detailer for each gender](../workflow/gender-senstivie-detailer.png)](../workflow/gender-senstivie-detailer.png)

* `Load Image` loads [gender-couple.png](../images/inputs/gender-couple.png), a photo of a couple hugging on a balcony by the sea, made with `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`. Put it in the `input` folder of ComfyUI.
* `Simple Detector (SEGS)` finds the faces, and `SEGS Classify` with `#Female > #Male` splits them. The two `SEGSPreview` nodes show the woman in `filtered_SEGS` and the man in `remained_SEGS`. The `crop_factor` of the detector is 2: the faces are close together, and a larger crop region would show the classifier both of them.
* The first `Detailer (SEGS/pipe)` takes `filtered_SEGS` with the prompt `a smiling woman in her late thirties wearing round glasses, ...` in its `wildcard`, at `denoise` 0.55. The second takes its result, `remained_SEGS` and the `basic_pipe` of the first, with the prompt `a smiling man in his late thirties with a thick dark beard, ...` at `denoise` 0.6.
* Each face gets the prompt of its part: the woman gets round glasses and the man a dark beard, and both smile broadly. A single Detailer would give both faces the same prompt.

### String List to String

`String List to String` (`StringListToString`) joins the items of a list of strings into one string, such as the `detected_labels` of `SEGS Classify` above.

* It takes the whole list in one run and returns one string.
* `join_with` goes between two items. `\n`, the default, is a line break; with `, `, a comma and a space, the items are in one line, as the labels of [The labels of a model](#the-labels-of-a-model) are.

In the workflow below, `String List to String` joins a list of two prompts, one for each face, into the `wildcard` of `Detailer (SEGS)`.

[![String List to String joining two prompts into the wildcard of a Detailer](../workflow/string-list-to-string.png)](../workflow/string-list-to-string.png)

* `Make List (Any)` makes a list of the two prompts. The first starts with `[ASC]`, which takes the faces from left to right.
* `String List to String` joins them with ` [SEP] `, the separator of the Detailer wildcard (see [Special syntax for Detailer wildcard](ImpactWildcard.md#special-syntax-for-detailer-wildcard)). `Preview as Text` shows the joined text.
* `Detailer (SEGS)` takes the text in `wildcard` and refines each face that `BBOX Detector (SEGS)` finds with its own prompt: the man on the left with the first, the woman with the second.
* The example image is [sam-two-people.png](../images/sam-two-people.png).
