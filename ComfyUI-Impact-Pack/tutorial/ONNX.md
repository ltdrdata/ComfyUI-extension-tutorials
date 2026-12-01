# ONNX detection models

## ONNXDetectorProvider

`ONNXDetectorProvider` loads an `.onnx` model from `models/onnx` and returns a `BBOX_DETECTOR`. Give it to `BBOX Detector (SEGS)`, `FaceDetailer` or any other node that takes a `BBOX_DETECTOR`.

* It takes a model in one of two formats, shown in the two sections below: the NudeNet model `detector_v2_base_checkpoint.onnx`, and a detection model that Ultralytics YOLO exported. The workflow under [Models exported by Ultralytics YOLO](#models-exported-by-ultralytics-yolo) gives its detector to a Detailer.
* A model in another format stops the detector node with an error that names the two formats.
* The model runs on the CPU, with the `onnxruntime` package. When the package is missing, the first run of the detector installs it with `pip`.
* The mask of each SEG is its box.
* The SEGS carry no picture of their own. `SEGS Classify` needs `ref_image_opt` for them, see [Classifying SEGS](detectors.md#classifying-segs).


<a id="nudenet-need-to-update-document"></a>
### NudeNet

[NudeNet](https://github.com/notAI-tech/NudeNet) detects NSFW content in pictures with an ONNX model. `ONNXDetectorProvider` was written for this model.

* Download [detector_v2_base_checkpoint.onnx](https://github.com/notAI-tech/NudeNet/releases/download/v0/detector_v2_base_checkpoint.onnx) and place it into **ComfyUI/models/onnx**.
* This model is a RetinaNet model. The labels of its SEGS are the class numbers of the model, such as `0` or `2`. Write these numbers in `labels` of `BBOX Detector (SEGS)` to keep those classes only.
* To try it, select `detector_v2_base_checkpoint.onnx` in `ONNXDetectorProvider` of the workflow [below](#models-exported-by-ultralytics-yolo). The rest of the workflow stays as it is.
* On pictures of clothed people, as in the examples of this tutorial, the model finds next to nothing above a `threshold` of 0.2.


### Models exported by Ultralytics YOLO
In V9.3.1 or later, `ONNXDetectorProvider` takes a detection model that Ultralytics YOLO exported to ONNX. It gives a `BBOX_DETECTOR` without the Impact Subpack and without the `ultralytics` package.

* Place the `.onnx` file into **ComfyUI/models/onnx**.
  * A model that is published as ONNX works as it is, such as `yolov8n-face-lindevs.onnx` from the [releases of lindevs/yolov8-face](https://github.com/lindevs/yolov8-face/releases).
  * To export a model of your own, run `yolo export model=<name>.pt format=onnx` where `ultralytics` is installed.
* The labels of the SEGS are the class names that the model holds, such as `face`. Write these names in `labels` of `BBOX Detector (SEGS)`.
* A model with a fixed input size and a model with a free one both work, and so does a model that filters its own boxes, such as YOLOv10. Of a model with masks, only the boxes are used.

In the workflow below, `ONNXDetectorProvider` loads `yolov8n-face-lindevs.onnx`. `BBOX Detector (SEGS)` finds the two faces, `SEGSPreview` shows them, and `Detailer (SEGS)` refines them.

[![An ONNX model exported by Ultralytics YOLO](../workflow/onnx-yolo-model.png)](../workflow/onnx-yolo-model.png)

* `SEGSPreview` takes the photo in `fallback_image_opt`, since the SEGS of this detector carry no picture of their own.
* `Detailer (SEGS)` refines the faces with `SD1.5/epicrealism_naturalSinRC1VAE.safetensors` at `denoise` 0.35, with a prompt for each face in `wildcard`.
* The picture holds the workflow. The example image is [sam-two-people.png](../images/sam-two-people.png).


### Other ONNX models
* `ONNXDetectorProvider` takes the two formats above. Other ONNX detection models, such as those of the [PINTO_model_zoo](https://github.com/PINTO0309/PINTO_model_zoo), have formats of their own. A model that is in neither of the two formats stops the detector node with an error.
