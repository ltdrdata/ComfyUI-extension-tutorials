# Combination with CLIPSeg

`CLIPSegDetectorProvider` gives a `BBOX_DETECTOR` that finds what a text names, such as `face` or `hand`. The CLIPSeg model does the finding. Give the detector to `FaceDetailer`, `ToDetailerPipe` or `BBOX Detector (SEGS)`, like the `BBOX_DETECTOR` of a detection model.

* Take it for things that no detection model of yours finds.
* To find things by a text without another node pack, take `SAM3 Detect` of ComfyUI with [Bounding Boxes to SEGS](detectors.md#bounding-boxes-to-segs).

## CLIPSegDetectorProvider

* It needs the `CLIPSeg` node of [time-river/ComfyUI-CLIPSeg](https://github.com/time-river/ComfyUI-CLIPSeg): put the file `custom_nodes/clipseg.py` of that repository into the `custom_nodes` folder of ComfyUI. The repository `biegert/ComfyUI-CLIPSeg` no longer exists.
  * Without that node, the provider stops with an error that names `time-river/ComfyUI-CLIPSeg`.
  * The `CLIPSeg` node loads the model `CIDAS/clipseg-rd64-refined` from Hugging Face. It downloads it on the first run and reads it from the Hugging Face cache after that.
* `text`: what to find. Left empty, it finds `face` when `FaceDetailer` or `FaceDetailer (pipe)` uses it. Other nodes pass the empty text to CLIPSeg as it is.
* `threshold`: CLIPSeg keeps the areas that it is more certain of than this value.
* `blur`: blurs what CLIPSeg found, after `threshold`.
* `dilation_factor`: grows the areas, after `blur`.
* `threshold` and `dilation_factor` of this node take the place of the `threshold` and `dilation` of the detector node, and of `bbox_threshold` and `bbox_dilation` of `FaceDetailer`. Those have no effect with this detector.
* Each separate area that CLIPSeg finds becomes a SEG, and the mask of the SEG is its box. `crop_factor` and `drop_size` of the detector node apply as with any detector.
* Every SEG has the label `A`. Leave `labels` of `BBOX Detector (SEGS)` at `all`.
* `BBOX Detector (combined)` returns the areas that CLIPSeg found as they are, not their boxes.
* For the shape of the object instead of its box, give the detector a SAM model: `sam_model_opt` of `FaceDetailer`, or a [SAM Detector](detectors.md#sam-detector) after `BBOX Detector (SEGS)`.
* The SEGS carry no picture of their own, as those of `MASK to SEGS`. `SEGSPreview` needs the image in `fallback_image_opt`, and `SEGS Classify` in `ref_image_opt`.

[![CLIPSegDetectorProvider with the text hair](../workflow/clipseg-detector-provider.png)](../workflow/clipseg-detector-provider.png)

* `CLIPSegDetectorProvider` with the text `hair` gives its detector to `BBOX Detector (SEGS)` and to `BBOX Detector (combined)`.
* `BBOX Detector (SEGS)` returns a SEG for the hair of each person. `SEGS to MASK (combined)` shows their masks: the boxes.
* `BBOX Detector (combined)` returns the hair as CLIPSeg found it, after the `threshold`, `blur` and `dilation_factor` of the provider.
* The example image is [sam-two-people.png](../images/sam-two-people.png).

## The example

The workflow below refines a face that CLIPSeg finds. It needs the `CLIPSeg` node above.

[![FaceDetailer (pipe) with the face that CLIPSeg finds](clipseg.png)](clipseg.png)

* `KSampler (pipe)` makes a full-body photo of a young woman with a long dark ponytail, walking towards the camera on a path in a park in autumn in a white sleeveless summer dress, with `SD1.5/epicrealism_naturalSinRC1VAE.safetensors` at 512 x 768. `Upscale Image (using Model)` with `RealESRGAN_x2.pth` makes it 1024 x 1536. Her face is small in the photo, and the upscale enlarges it with its flaws.
* `CLIPSegDetectorProvider` with the text `face` gives the `bbox_detector` of `BasicPipe -> DetailerPipe`, and `SAMLoader (Impact)` its `sam_model_opt`.
* `BBOX Detector (SEGS)` with the same detector shows in its `SEGSPreview` what CLIPSeg found: the box of an area around her head and shoulders, larger than the face after `blur` and `dilation_factor`. SAM cuts it to her shape inside the box.
* `FaceDetailer (pipe)` redraws that area at `denoise` 0.5 with the prompt of the pipe. `cropped_refined` shows the same crop region after the redraw: her eyes and her teeth come out clean, and she keeps her smile.
