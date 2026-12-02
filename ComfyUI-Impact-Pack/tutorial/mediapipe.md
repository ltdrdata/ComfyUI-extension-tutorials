## MediaPipe FaceMesh to SEGS

`MediaPipe FaceMesh to SEGS` (`MediaPipeFaceMeshToSEGS`) makes SEGS of the parts of faces: the face, the mouth, the eyebrows, the eyes and the pupils. A Detailer can then refine one part, such as the eyes, without a detection model for it.

* The node does not read the photo. It reads the face mesh picture that `MediaPipe Face Mesh` (`MediaPipe-FaceMeshPreprocessor`) of [ControlNet Auxiliary Preprocessors](https://github.com/Fannovel16/comfyui_controlnet_aux) draws, and finds each part by the colour that this preprocessor draws it in.
  * With a recent `mediapipe`, the preprocessor of ControlNet Auxiliary Preprocessors needs the model file `face_landmarker.task` in its folder `ckpts/mediapipe`, or at the path in the environment variable `CONTROLNET_AUX_FACE_LANDMARKER`. It does not download the file: its error names the address to download it from.
* `face`, `mouth`, `left_eyebrow`, `left_eye`, `left_pupil`, `right_eyebrow`, `right_eye`, `right_pupil`: the parts to make SEGS of. Each part of each face becomes a SEG, and the name of the part is its label.
  * To keep some parts of the SEGS, use `SEGS Filter (label)`. Its presets `eyes`, `eyebrows` and `pupils` take both sides.
* The mask of a SEG is the area inside the outline that the preprocessor drew for the part.
* `bbox_fill`: the mask of each SEG is its box instead.
* `dilation`: grows the mask of each part, with a square kernel of this size in pixels. A negative value shrinks it. A pupil is a few pixels wide, so it needs `dilation` for a mask that is large enough to refine.
* `crop_factor`: the crop region is this many times as wide and as high as the box of the part.
* `crop_min_size`: the crop region is at least this many pixels wide and high. An eye is small, so `crop_factor` alone gives a small crop region.
* `drop_size`: a part is kept only when its box is wider and higher than this many pixels.
* The SEGS have the size of the mesh picture. Set `resolution` of the preprocessor so that the mesh picture has the size of the photo, as below.
* The node takes one picture. Of a batch, it uses the first picture and says so in the log and on the node. Turn a batch into a list with `Image Batch to Image List`.

[![MediaPipe FaceMesh to SEGS](mediapipe-workflow.png)](mediapipe-workflow.png)

* `Load Image` loads [mediapipe-underwater.png](../images/inputs/mediapipe-underwater.png), a close-up portrait made with `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`. Put it into `ComfyUI/input`.
* `MediaPipe Face Mesh` draws the mesh of the face it finds. With `resolution` 512, the width of the photo, the mesh picture is 512x768 like the photo.
* `MediaPipe FaceMesh to SEGS` with `left_eye` and `right_eye` enabled returns a SEG for each eye.
* `DetailerDebug (SEGS)` repaints the two eyes at `denoise` 0.6 with the prompt `bright green eyes, detailed iris`. Its `cropped` and `cropped_refined` show the crop region of each eye before and after. The rest of the face stays as it was.

## MediaPipe FaceMesh Detector Provider

`MediaPipeFaceMesh Detector Provider` (`MediaPipeFaceMeshDetectorProvider //Inspire`) is a node of the [Inspire Pack](https://github.com/ltdrdata/ComfyUI-Inspire-Pack). It needs the Impact Pack and [ControlNet Auxiliary Preprocessors](https://github.com/Fannovel16/comfyui_controlnet_aux).

* It gives a `BBOX_DETECTOR` and a `SEGM_DETECTOR` for `FaceDetailer` and the detector nodes. They run `MediaPipe Face Mesh` and `MediaPipe FaceMesh to SEGS` on the picture they get, in one step.
* The parts and `max_faces` are set on the provider. The `threshold` of the detector node is the `min_confidence` of the preprocessor.
* The mesh is drawn at the size of the picture, so the SEGS fit the picture.
* The mask of a SEG of the `BBOX_DETECTOR` is the box of the part. The `SEGM_DETECTOR` gives the outline of the part.

* Give the `BBOX_DETECTOR` to `FaceDetailer` to refine the parts with a prompt of their own. Give it the `SEGM_DETECTOR` too, as `segm_detector_opt`, to repaint the outline of each part instead of its box.

[![The two detectors of MediaPipeFaceMesh Detector Provider](../workflow/mediapipe-detector.png)](../workflow/mediapipe-detector.png)

* `Load Image` loads the portrait of the example above.
* The provider has `mouth` enabled. `FaceDetailer` takes its `BBOX_DETECTOR` as `bbox_detector` and its `SEGM_DETECTOR` as `segm_detector_opt`. It then uses the SEGS of the `SEGM_DETECTOR`, whose mask is the outline of the lips, grown by `bbox_dilation`.
* `FaceDetailer` repaints the lips at `denoise` 0.6 with the prompt `glossy bright red lipstick`. `cropped_refined` shows the crop region of the mouth after the repaint.
