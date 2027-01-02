# Detailers

A Detailer crops each area of a `SEGS` from the image, enlarges the crop, samples it again with a KSampler and pastes the result back. It has the widgets of `KSampler` and the following:

* `guide_size`: the size the Detailer enlarges a crop to. The shorter side of the bbox, or of the crop region (see `guide_size_for`), becomes `guide_size`, and the whole crop region is enlarged by the same factor.
  * With `force_inpaint` off, an area whose bbox is at least `guide_size` wide and high is skipped, and so is an area that `guide_size` would not enlarge.
* `guide_size_for`: what `guide_size` measures. `bbox` measures the bbox that the detector found, `crop_region` the crop region around it. (See [Detectors](detectors.md) for `bbox` and `crop_region`.)
  - With `bbox`, the enlarged crop region is `crop_factor` times as large as `guide_size`, unless `max_size` stops it first.
* `max_size`: the longer side of the enlarged crop is at most this many pixels. It keeps a long, thin area from being enlarged too far.
  - The enlarged size is rounded down to a size the VAE keeps whole: a multiple of 8 for SD1.5, SDXL, SD3 and FLUX.1, and of 16 for FLUX.2. `Upscaler (SEGS)`, `Upscaler (SEGS/pipe)` and the Detailers for video round the size of a crop in the same way.
* `force_inpaint` (on by default): no area is skipped for its size. An area that `guide_size` would not enlarge is sampled at its own size. This is useful when the aim is to change the area with another prompt rather than to add detail.
* `noise_mask`: on, only the mask of each area is sampled, and the rest of the crop region stays as it is. Off, the whole crop region is sampled, and only the masked part is pasted back. [advanced-simple.png](../workflow/advanced-simple.png) shows what each samples.
* `inpaint_model`: on, the crop and its mask go through ComfyUI's `InpaintModelConditioning`, as an inpaint model needs. It applies only with `noise_mask` on.
* `noise_mask_feather` (20 by default): with `noise_mask` on, blurs the edge of the noise mask over about this many pixels of the picture on each side and samples with ComfyUI's Differential Diffusion, so that the change fades out toward the edge of the mask. `0` turns both off. See [Feathering the noise mask](#feathering-the-noise-mask).
* `refiner_ratio`: when the pipe holds a refiner, the share of the steps that the refiner samples at the end. The base model samples the rest.
* `cycle`: samples each crop this many times, each time on the result of the time before. With a hook, the cycles can add noise between them or lower the denoise step by step, first building the shape and then refining it ([Detailer Hooks](detailer_hooks.md)).

See [Detailer Hooks](detailer_hooks.md) for choosing, connecting and combining
schedulers, noise, samplers, previews and detection filters.
[Detailer Advanced Options](detailer_advanced_options.md) covers per-cycle image
batches, VAE tiling and crop outputs at the sampled size through the same hook input.


## Which Detailer to take

* `FaceDetailer` detects and refines in one node. It takes the image, the models, the prompts and a detector, and works on a batch of images.
* `FaceDetailer (pipe)` (`FaceDetailerPipe`) does the same with the models, prompts and detectors from a `DETAILER_PIPE`. Take it for a second pass, or for SDXL with a refiner.
* `Detailer (SEGS)` (`DetailerForEach`) refines a `SEGS` that other nodes made. Take it when the areas have to be filtered, labeled or changed before they are refined.
* `SEGSDetailer` refines a `SEGS` without pasting it. `SEGSPaste` pastes it afterwards, once you have looked at the results or picked some.
* `MaskDetailer (pipe)` (`MaskDetailerPipe`) refines the areas of a mask, such as one painted in the mask editor.
* `Detailer For Video (SEGS/pipe)` and `SEGSDetailer For Video (SEGS/pipe)` refine an area in all frames of a video in one sampling.
* The Detailers other than `FaceDetailer`, `FaceDetailer (pipe)` and the two for video stop with an error on a batch of images. See [Batching with Detailer](batching-detailer.md).

## Inputs the Detailers share

The section of each Detailer names the inputs it lacks.

* `feather`: blurs the edge of the mask with which the refined crop is pasted back. At `0` the edge is hard.
  * It goes to 1024, and above 30 the blend gets wider with the value, as far as the mask bears it. A mask with a part under about 60 pixels across, or closer than 30 pixels to the border of its crop, keeps the edge of 30, so that a small mask does not fade away.
  * `noise_mask_feather` goes to 1024 too.
* `seed`: each SEG is sampled with `seed` plus its place in the `SEGS`, counted from 0. Each further `cycle` adds 1.
* `positive`, `negative`: when a conditioning holds a mask, such as one from `Conditioning (Set Mask)`, each SEG gets the part of the mask inside its crop region.
  * When the conditioning went through ComfyUI's `Apply ControlNet`, each SEG gets the part of the ControlNet hint inside its crop region. Only the hint of ComfyUI's ControlNet and T2I-Adapter is cut; other kinds keep their whole hint. The conditioning itself keeps its whole hint for the nodes after the Detailer. See [A ControlNet in the conditioning](#a-controlnet-in-the-conditioning).
* `wildcard`: a prompt for the SEGs. When it is not empty, it is encoded with the Detailer's `clip` and replaces `positive` for every SEG. It takes wildcards and LoRA tags.
  * A special syntax gives each SEG its own prompt, adds the prompt to `positive` in place of replacing it, or skips SEGs. See [Special syntax for Detailer wildcard](ImpactWildcard.md#special-syntax-for-detailer-wildcard) and [The wildcard of a Detailer](#the-wildcard-of-a-detailer).
  * The options of `{a|b}` and of a `__name__` wildcard are drawn again for each SEG, with the seed that SEG is sampled with. The same `seed` and text give the same prompts.
* `detailer_hook`: a hook that changes how the Detailer samples or pastes, or which detections it keeps. See [Detailer Hooks](detailer_hooks.md).
  * A hook that filters detections works where the detection happens: in `FaceDetailer` and in the detector nodes, not in `Detailer (SEGS)`.
* `tiled_encode`, `tiled_decode`: encode the enlarged crop and decode the sampled result in tiles of 512 pixels with an overlap of 64, so the VAE does not take a large crop at once.
  * With `tiled_decode` off, a decode that fails is tried again in tiles.
  * [Detailer Advanced Options](detailer_advanced_options.md#configure-vae-tiling-on-its-own) sets other tile sizes.
* `scheduler_func_opt`: a function that makes the noise schedule, such as the one from `GITSScheduler Func Provider` or `SIGMAS Scheduler Func Provider`. While it is connected, the `scheduler` widget is not used.
* `model`: with `ImpactDummyInput` in place of the model, or as the model of the pipe, nothing is sampled and each crop goes back as it was. `FaceDetailer` still returns the `mask` of what it detected. See [Logic and flow control](logic.md#info-and-debug-nodes).

### GITSScheduler Func Provider

`GITSScheduler Func Provider` (`GITSSchedulerFuncProvider`) gives a noise schedule for `scheduler_func_opt`. The Detailer then takes its schedule from ComfyUI's `GITSScheduler` in place of `scheduler`. The second pass of [detailer-segs-pipe.png](../workflow/detailer-segs-pipe.png) uses it.

* `coeff`: the `coeff` of `GITSScheduler`, from 0.80 to 1.50.
* `denoise`: the denoise of the schedule. Leave it at 1.0 in a Detailer, which applies its own `denoise` to the schedule it gets.
* The same output goes to `scheduler_func_opt` of `KSampler (pipe)` ([Pipes](pipes.md#samplers-that-take-a-basic-pipe)) and of the iterative upscalers ([Iterative upscale](upscale.md)).

### SIGMAS Scheduler Func Provider

`SIGMAS Scheduler Func Provider` (`SigmasSchedulerFuncProvider`) makes a schedule for `scheduler_func_opt` of the `SIGMAS` of another node, such as `BasicScheduler`, `BetaSamplingScheduler` or `AlignYourStepsScheduler` of ComfyUI. Any schedule that a `SIGMAS` node makes then works in the Detailers and samplers of this pack.

* `sigmas`: the whole schedule, from the first step to the last. Do not cut it for a denoise.
* The given schedule has its own number of steps. The node that samples does not use its `steps` and `scheduler` then, and shows a mark that says so.
* `denoise` of that node takes that share of the given steps from their end: with a schedule of 30 steps, `denoise` 0.5 samples the last 15.
* `start_at_step` and `end_at_step`, in a node that has them, count the steps of the given schedule.
* For the Regional Samplers, give a schedule that ends at 0.
* [A SIGMAS node](segs_sampling.md#a-sigmas-node) shows it at `KSampler (Advanced/SEGS)`.

[![Detailer (SEGS) samples with the schedule of BetaSamplingScheduler through SIGMAS Scheduler Func Provider](../workflow/detailer-sigmas.png)](../workflow/detailer-sigmas.png)

* `BetaSamplingScheduler` of ComfyUI makes a schedule of 30 steps with `alpha` and `beta` 1.0, and `SIGMAS Scheduler Func Provider` gives it to `scheduler_func_opt` of `Detailer (SEGS)`.
* The Detailer has `steps` 20, `scheduler` `simple` and `denoise` 0.5. It does not use the first two: it samples the last 15 of the 30 given steps. The mark on the node says so: `steps is ignored: denoise 0.5 takes the last 15 of the 30 steps in the given sigmas`.
* It refines the face of [segs-sampling-fisherman.png](../images/inputs/segs-sampling-fisherman.png) with `SDXL/aetherverseXL_v10.safetensors` and `bbox/face_yolov8m.pt`.

### Preview in a window

While a Detailer samples, ComfyUI draws the sampling preview on the node, and the node makes room for it. `Impact: Preview in a window` shows that preview in a window of its own, so the node keeps its size while it runs.

![The button Impact: Preview in a window in the selection toolbox of Detailer (SEGS)](../images/detailer-preview-window-button.jpg)

* Select a Detailer, and the selection toolbox above it has the button `Impact: Preview in a window`. Every Detailer node of this page has it. Other sampling nodes, such as `KSampler`, do not, and preview on the node.
* A click opens a window beside the node, with the title and the ID of the node. The sampling preview of that node shows there, and nothing is drawn on the node.
* Drag the title bar to move the window, and its lower right corner to resize it. The place and the size are saved with the workflow.
* Each Detailer has a window of its own. Selecting a node outlines its window, and a click on a window selects its node.
* A Detailer inside a subgraph previews in its window too.
* The `✕` of the window, or the button again, closes the window, and the preview shows on the node.

[![Two Detailers preview in their windows while one window is resized and moved](../video/detailer-preview-window.gif)](../video/detailer-preview-window.mp4)

* Two `Detailer (SEGS)` nodes of one workflow have the option on. The first previews in its window while the window is resized and moved, then the second previews in its own window. Both nodes keep their size.
* The linked video shows the whole use: the preview on the node without the option, the button, the windows of two Detailers, a workflow tab left and opened again, a window closed, and a Detailer in a subgraph.
* The dot at the pointer and the caption at the bottom are added to the recording.

## FaceDetailer / FaceDetailer (pipe)

`FaceDetailer` detects areas with `bbox_detector` and refines them as `Detailer (SEGS)` does. With `bbox/face_yolov8m.pt` the areas are faces. Any other detection model works the same way.

* `bbox_threshold`, `bbox_dilation`, `bbox_crop_factor` and `drop_size` set the detection, as `threshold`, `dilation`, `crop_factor` and `drop_size` do in `BBOX Detector (SEGS)` ([Detectors](detectors.md)).
  * `bbox_threshold`: the confidence a detection needs.
  * `bbox_dilation`: grows the mask of each detection, so more of its surroundings is refined.
  * `bbox_crop_factor`: the size of the crop region, as a multiple of the bbox.
  * `drop_size`: a detection that is not both wider and taller than this many pixels is dropped.
* `sam_model_opt`: a model from `SAMLoader (Impact)`. The mask of each detection is cut to the SAM silhouette inside it, so the rest of its box is not pasted over.
* `segm_detector_opt`: a `SEGM_DETECTOR` cuts the masks to its silhouettes in the same way. It detects with the same `bbox_*` values. When both are connected, SAM is used.
* `sam_*`: the settings of `SAMDetector (combined)` for `sam_model_opt` ([Detectors](detectors.md)). Without a SAM model they do nothing.
  * `sam_detection_hint`: the points inside each bbox that SAM gets as its prompt, such as `center-1` for the center.
  * `sam_threshold`: the score a SAM mask needs to be kept. When no mask reaches it, the best one is kept.
  * `sam_dilation`: grows the SAM mask, or shrinks it with a negative value.
  * `sam_bbox_expansion`: widens the bbox that SAM gets by this many pixels on each side.
  * `sam_mask_hint_threshold`: with `mask-area`, the mask value above which a point becomes part of the prompt.
  * `sam_mask_hint_use_negative`: `Outter` adds negative points outside the crop region. `Small` makes small detections (`mask-points`) or empty parts of the mask (`mask-area`) negative points.
* A batch of images: each image is detected and refined on its own, with `seed` plus its place in the batch. A warning in the log says that the node is not meant for video.
* When nothing is detected, the image comes back unchanged.

The outputs:

* `image`: the refined image, or the refined batch.
* `cropped_refined`: a list of the refined crops.
* `cropped_enhanced_alpha`: the same crops, with the mask they were pasted with as alpha.
* `mask`: all areas of an image in one mask, after SAM or SEGM. There is one mask for each image.
* `detailer_pipe`: the models, prompts, `wildcard`, detectors and `detailer_hook` of the node. Connect it to `FaceDetailer (pipe)` for a second pass.
* `cnet_images`: as for [Detailer (SEGS)](#detailer-segs-and-its-variants).
* A crop output with no crop holds a 64x64 black image.

`FaceDetailer (pipe)` takes the models, prompts, `wildcard`, detectors and `detailer_hook` from `detailer_pipe` ([Pipes](pipes.md)). Its widgets are those of `FaceDetailer` without `wildcard`, plus `refiner_ratio`.

* It returns the `detailer_pipe` it got, for the next pass.
* `refiner_ratio` applies when the pipe holds a refiner, as one from `ToDetailerPipeSDXL` or `BasicPipe -> DetailerPipe (SDXL)` does. The `detailer_pipe` of `FaceDetailer` holds none.

[![FaceDetailer and a second pass in FaceDetailer (pipe)](../workflow/face-detailer-two-pass.png)](../workflow/face-detailer-two-pass.png)

* epiCRealism (an SD1.5 fine-tune) makes a photo of a man and a woman walking on a park path at 768x512. At this size their faces are about 35 pixels wide and come out rough, with crooked mouths. `ToBasicPipe` and `KSampler (pipe)` carry the checkpoint and the prompts, and `FromBasicPipe` hands them to `FaceDetailer`.
* `UltralyticsDetectorProvider` loads `bbox/face_yolov8m.pt`. The red mark at its `SEGM_DETECTOR` output is not an error: a `bbox/` model has no segmentation output.
* `FaceDetailer` finds the two faces at the size of the picture, cuts their masks to the SAM silhouette and redraws them with `guide_size` 512, `max_size` 768 and `denoise` 0.5. The faces come out whole and clean.
* `Upscale Image By` makes the picture twice as large, and the faces turn soft.
* `FaceDetailer (pipe)` takes the large picture and the `detailer_pipe` of the first pass, so it works with the same checkpoint, prompts and detectors. It refines the faces again with `guide_size` 768, `max_size` 1024 and `denoise` 0.35, and adds the detail the larger picture has room for: the eyes, lips and hair come out sharp.
* The detailers take the prompt of the whole picture. At `denoise` 0.5 and 0.35, each face stays the person it was. For a stronger change, give each face a prompt of its own, as in [The wildcard of a Detailer](#the-wildcard-of-a-detailer).
* The three previews show the faces before, after the first pass and after the second, at the same size. A second `Upscale Image By` makes a large copy of the picture before. `BBOX Detector (SEGS)` finds the faces in it, and `Remove Image from SEGS` takes the crops out of the SEGS, so that each `SEGSPreview` cuts the faces from the picture at its `fallback_image_opt`.

### SDXL with a refiner

[![FaceDetailer (pipe) with an SDXL refiner pipe](../workflow/sdxl-detailer.png)](../workflow/sdxl-detailer.png)

* `juggernautXL_juggernautX` (an SDXL fine-tune) makes a photo of a woman standing in a forest at 832x1216. `Upscale Image By` makes it twice as large, and her small face turns soft.
* A second `ToBasicPipe` holds `sd_xl_refiner_1.0` with its own prompts from `CLIPTextEncodeSDXLRefiner`. `BasicPipe -> DetailerPipe (SDXL)` joins the pipe of the base model, this refiner pipe and the face detector into one detailer pipe ([Pipes](pipes.md#sdxl-refiner)).
* `FaceDetailer (pipe)` refines the face with `denoise` 0.45 and `refiner_ratio` 0.3: the base model samples the first 70% of the steps, the refiner the last 30%.
* The two previews show the face before and after at the same size: the soft face comes back sharp, with the same features and hair.

### FLUX.1

[![FaceDetailer (pipe) with FLUX.1 dev and Negative Cond Placeholder](../workflow/flux-detailer-v2.png)](../workflow/flux-detailer-v2.png)

* FLUX.1 takes no negative prompt. Give the Detailer `Negative Cond Placeholder` where the negative prompt would go. It then samples without one, and its `cfg` becomes the FLUX guidance, such as 3.5. The same holds for `KSampler (pipe)`. See [Negative Cond Placeholder](pipes.md#negative-cond-placeholder).
* In the workflow, `Load Checkpoint` loads `FLUX1/flux1-dev-fp8.safetensors`, which holds the model, its text encoders and the VAE. `ToBasicPipe` takes `Negative Cond Placeholder` as its negative, so `KSampler (pipe)` and the detailer both sample with the FLUX guidance: `cfg` 3.5, `euler`, `simple`, 20 steps.
* FLUX.1 makes a photo of a young woman jumping in a city street at 1024x768, and `Upscale Image By` makes it twice as large. Her face is small and soft, and one eye is half shut.
* `BasicPipe -> DetailerPipe` adds the face detector to the pipe. `FaceDetailer (pipe)` refines the face with `denoise` 0.45: both eyes come out open and the face sharp, and she keeps her smile and her hair.

### A list of images

* [multibatch.png](../workflow/multibatch.png): one `FaceDetailer (pipe)` refines each image of a list of images in different sizes, each at its own size. [Lists and batches](lists.md#converting-between-list-and-batch) explains the workflow.

## Detailer (SEGS) and its variants

`Detailer (SEGS)` (`DetailerForEach`) refines each SEG of `segs` and pastes it into `image`. The `SEGS` can come from a detector, from `MASK to SEGS` or from any node that changes a `SEGS` ([Detectors](detectors.md)).

* Each SEG is cropped from `image` when its turn comes. A `SEGS` from an earlier pass therefore works on the refined image.
* A `SEGS` detected on a copy of the image in another size, with the same aspect ratio, is scaled to `image`.
* A SEG with an empty mask is skipped.
* It returns the refined `image`.

The variants have the widgets of `Detailer (SEGS)`. They differ in where the models come from and in what they return:

| Node | Models from | Outputs |
| --- | --- | --- |
| `Detailer (SEGS)` | `model`, `clip`, `vae`, `positive`, `negative` | `image` |
| `Detailer (SEGS) with auto retry` (`DetailerForEachAutoRetry`) | the same, and the widget `max_retries` | `image` |
| `DetailerDebug (SEGS)` (`DetailerForEachDebug`) | the same | `image`, `cropped`, `cropped_refined`, `cropped_refined_alpha`, `cnet_images` |
| `Detailer (SEGS/pipe)` (`DetailerForEachPipe`) | `basic_pipe`, `refiner_basic_pipe_opt` | `image`, `segs`, `basic_pipe`, `cnet_images` |
| `DetailerDebug (SEGS/pipe)` (`DetailerForEachDebugPipe`) | `basic_pipe`, `refiner_basic_pipe_opt` | `image`, `segs`, `basic_pipe`, `cropped`, `cropped_refined`, `cropped_refined_alpha`, `cnet_images` |

* The pipe variants also have `refiner_ratio`, which applies when `refiner_basic_pipe_opt` is connected. See [Pipes](pipes.md).
* `segs`: the `SEGS`, each SEG with its refined crop. Give it to the next Detailer for a second pass on the same areas.
* `basic_pipe`: the `basic_pipe` that came in, for the next node.
* `cropped`: a list of the crops before sampling.
* `cropped_refined`: a list of the crops after sampling.
* `cropped_refined_alpha`: the refined crops, with the mask they were pasted with as alpha.
* `cnet_images`: the control images of a ControlNet that was applied to the SEGS. Without one it holds a 64x64 black image.
* The crop lists are sorted by the height of the crop, the tallest first, and not in the order of the `SEGS`. With `force_inpaint` off, a SEG that is skipped because it is large enough already is in `cropped` but not in the other two lists.
* `Detailer Advanced Options Hook` returns `cropped` and `cropped_refined` at the size they were sampled at ([Detailer Advanced Options](detailer_advanced_options.md#return-the-crops-at-the-sampled-size)).

`Detailer (SEGS) with auto retry` samples a SEG again when its `detailer_hook` rejects the result. `BlackPatchRetryHookProvider` rejects a dark, flat patch ([Retry a black patch](detailer_hooks.md#retry-a-black-patch)).

* Each new try uses the next seed. `max_retries` counts all tries, the first included.
* When the last try is rejected too, the run stops with `Max retries reached`. With `max_retries` 1 that happens at the first rejected try.
* Without a hook that rejects patches, it works as `Detailer (SEGS)`.

[![Detailer (SEGS) and DetailerDebug (SEGS) on the faces of a picture made twice as large](../workflow/detailer-segs.png)](../workflow/detailer-segs.png)

* epiCRealism makes the picture of the FaceDetailer example at 768x512: a man and a woman walking on a park path, with small, rough faces. `Upscale Image By` makes it twice as large, and `BBOX Detector (SEGS)` finds the two faces in it.
* `Detailer (SEGS)` takes the model, the CLIP and the VAE from `Load Checkpoint` and the two prompts from `CLIP Text Encode`. It refines the faces with `denoise` 0.5, and the large preview shows its `image`: the faces come out clean, and the man and the woman stay who they were.
* `DetailerDebug (SEGS)` has the same inputs and settings and refines the faces in the same way. Its `cropped` and `cropped_refined` show the two faces before and after.

[![Detailer (SEGS) with auto retry and BlackPatchRetryHookProvider on the same faces](../workflow/detailer-auto-retry.png)](../workflow/detailer-auto-retry.png)

* The picture, the detector and the settings are those of the example above. `Detailer (SEGS) with auto retry` takes the place of `Detailer (SEGS)`, with `max_retries` 3, and `BlackPatchRetryHookProvider` with its defaults, `mean_thresh` 10 and `var_thresh` 5, is at its `detailer_hook`.
* A crop that comes out black is sampled again with the next seed, up to `max_retries` tries in all. In this run no crop came out black, and the result is the picture of `Detailer (SEGS)` above, pixel for pixel.

[![DetailerDebug (SEGS/pipe) and a second pass in Detailer (SEGS/pipe)](../workflow/detailer-segs-pipe.png)](../workflow/detailer-segs-pipe.png)

* The picture is the one of the FaceDetailer example: a man and a woman on a park path, made with epiCRealism at 768x512 and made twice as large, with small, rough faces. `ToBasicPipe` puts the checkpoint and the prompts into one `basic_pipe`, which `KSampler (pipe)` passes on. `BBOX Detector (SEGS)` finds the two faces.
* `SEGS Filter (ordered)` sorts the SEGS by height, the largest first, the order of the crop lists. The previews then show the faces in the same order.
* `DetailerDebug (SEGS/pipe)` refines the faces with `denoise` 0.5. `cropped` shows the faces before, with a crooked mouth and a blurred jaw, and `cropped_refined` the clean faces after.
* Its `image`, `segs` and `basic_pipe` go into `Detailer (SEGS/pipe)`, which refines the same faces again with `denoise` 0.3 and a larger `guide_size`. Its `scheduler_func_opt` gets the noise schedule of `GITSScheduler Func Provider`.
* The `segs` of the second pass carry the refined crops, and `SEGSPreview` shows them: the low `denoise` keeps the faces of the first pass.

## SEGSDetailer and SEGSPaste

`SEGSDetailer` refines the SEGs as `Detailer (SEGS)` does, but does not paste them. It returns the `SEGS` with the refined crop in each SEG. `SEGSPaste` pastes the crops of a `SEGS` into an image. Between the two, `SEGSPreview` shows the crops and `Picker (SEGS)` keeps the ones you choose.

`Prepare SEGS for Sampling` and `KSampler (Advanced/SEGS)` split the work of `SEGSDetailer` further: one node enlarges and encodes, and one or several sample ranges of steps, each with its own model. See [Sampling SEGS step by step](segs_sampling.md).

* `SEGSDetailer` takes its models from `basic_pipe`, and a refiner from `refiner_basic_pipe_opt`. It has no `feather`, `wildcard`, `detailer_hook` or tiled VAE. `max_size` starts at 768.
* When a SEG already carries an image, `SEGSDetailer` refines that image and not the crop of `image`. The SEGS of the Ultralytics detectors and of an earlier `SEGSDetailer` carry one. `Remove Image from SEGS` takes it out.
* `batch_size`: makes that many candidates of each SEG. The first round samples every SEG with `seed + 1`, the second with `seed + 2`, and so on. The output holds the SEGs of the first round, then those of the second, and so on.
* `cnet_images`: as for `Detailer (SEGS)`.
* `SEGSDetailer` uses the ControlNet or IPAdapter that `ControlNetApply (SEGS)` (`ImpactControlNetApplyAdvancedSEGS`) or `IPAdapterApply (SEGS)` gave the SEGS ([Working with SEGS](segs.md#give-segs-a-controlnet-or-an-ipadapter)). The SEGS it returns keep them.
* A SEG with an empty mask comes back unchanged.

`SEGSPaste`:

* `feather`: blurs the edge of each SEG's mask.
* `alpha`: how much the crops cover the image, from `0` (not at all) to `255` (fully).
* `ref_image_opt`: when connected, the crops are cut from this image at the place of each SEG, and the images in the `SEGS` are not used. It must have the size of `image`.
* Without `ref_image_opt`, a SEG that carries no image is left out.
* An image of another size than the crop region of its SEG, such as one of `KSampler (Advanced/SEGS)`, is brought back to the size of the crop region first.
* It pastes every SEG in order. With a `batch_size` above 1 the later candidates cover the earlier ones, so pick the ones to keep first.
* On a batch of images it pastes frame by frame. That is how it pastes the result of `SEGSDetailer For Video (SEGS/pipe)`, whose SEGs carry an image for each frame. The mask of a SEG can hold one mask for each frame too.

[![SEGSDetailer with batch_size 2, Picker (SEGS) and SEGSPaste](../workflow/segs-detailer-candidates.png)](../workflow/segs-detailer-candidates.png)

* The picture is the one of the FaceDetailer example: a man and a woman, made twice as large, with small, rough faces.
* `SEGSDetailer` with `batch_size` 2 and `denoise` 0.6 refines each of the two faces twice. `the faces before` shows the crops that `BBOX Detector (SEGS)` cut. `the candidates` shows the four results: both faces of the first round, then both of the second. The two rounds differ in the details of the faces, as each has a seed of its own.
* `Picker (SEGS)` keeps candidates 1 and 4: the woman from the first round and the man from the second. After a run, its `pick` button opens a dialog to choose others.
* `SEGSPaste` pastes the two picked faces into the picture, which the last preview shows at 1536x1024.

[![SEGSDetailer, SEGSPreview and SEGSPaste](../workflow/segs-detailer.png)](../workflow/segs-detailer.png)

* epiCRealism makes a photo of a woman in a long black gothic gown in a dark room full of monitors at 512x768, and `Upscale Image By` makes it twice as large. Her small face comes out uneven: one eye larger than the other, a crooked mouth.
* The plain case: `Simple Detector (SEGS)` finds the face and cuts it to the SAM silhouette. `SEGSDetailer` refines it with `denoise` 0.4 and returns it in the SEGS, not yet pasted. `the face before` and `SEGSDetailer: the face refined, not pasted yet` show the crop before and after.
* `SEGSPaste` pastes the refined face into the picture, which the large preview shows at 1024x1536.

## MaskDetailer (pipe)

`MaskDetailer (pipe)` refines the areas of `mask`. Each separate area becomes a SEG, as with `MASK to SEGS` and `combined` off, and is refined as in `Detailer (SEGS)`.

* `mask_mode` takes the place of `noise_mask`. `masked only` samples only the masked area. `whole` samples the whole crop region around it. In both cases only the masked area is pasted back.
* `guide_size_for`: `mask bbox` or `crop region`, the `bbox` and `crop_region` of the other Detailers.
* `crop_factor`: the size of the crop region, as a multiple of the bbox of each area.
* `drop_size`: an area that is not both wider and taller than this many pixels is dropped.
* `bbox_fill`: the mask of each area becomes its whole bbox.
* `contour_fill` (on by default): the mask of each area is filled up to its outline, holes included. When it is off, the mask keeps its own values inside the outline.
* `batch_size`: refines the image that many times, with `seed`, `seed + 1` and so on, and returns a batch of the results.
* It always inpaints. It has no `force_inpaint`, `wildcard` or tiled VAE switches. VAE tiling works through `Detailer Advanced Options Hook`.
* `basic_pipe` and `refiner_basic_pipe_opt` come out as they went in.
* An empty mask returns the image unchanged.

[![MaskDetailer (pipe) redraws the girl inside a mask as a fox girl](../workflow/maskdetailer.png)](../workflow/maskdetailer.png)

* `realcartoon3d_v13` (an SD1.5 fine-tune) makes a girl in a green dress standing in a meadow at 512x768.
* `SEGM Detector (combined)` with `segm/person_yolov8m-seg.pt` makes a mask of the girl, grown by 24 pixels with `dilation`. A mask from any node works, such as one painted in the mask editor of `Load Image`.
* `Edit BasicPipe` gives the pipe a new positive prompt: `fox girl with orange hair, orange fox ears, fluffy fox tail, green dress`.
* `MaskDetailer (pipe)` with `mask_mode` `masked only`, `denoise` 0.75 and `crop_factor` 1.5 redraws the girl inside the mask as a fox girl, with orange hair, fox ears and a tail. The meadow and the sky outside the mask stay as they were.

## Detailers for video

`Detailer For Video (SEGS/pipe)` (`DetailerForEachPipeForAnimateDiff`) and `SEGSDetailer For Video (SEGS/pipe)` (`SEGSDetailerForAnimateDiff`) take a batch of frames in `image_frames`. For each SEG they crop every frame and sample the crops of all frames together in one latent batch, so a motion model such as AnimateDiff sees the frames together.

* `Detailer For Video (SEGS/pipe)` pastes each refined SEG into the frames, with `feather`. It returns the frames, the `SEGS` with the refined crops, the `basic_pipe` and `cnet_images`.
* `SEGSDetailer For Video (SEGS/pipe)` returns the `SEGS` only and has no `feather`. Paste it with `SEGSPaste`, which has one.
* Each frame is cropped from `image_frames`. Only a SEG that carries an image for every frame, such as one an earlier `SEGSDetailer For Video (SEGS/pipe)` returned, is refined from those images.
* The mask of a SEG can hold one mask for each frame, as the SEGS of `Simple Detector for Video (SEGS)`, `SAM2 Video Detector (SEGS)`, `SAM3 Video Detector (SEGS)` and `MASK to SEGS for Video` do ([Detectors](detectors.md)). A single mask applies to every frame.
* When a SEG holds more than one mask but not one for each frame, its masks are combined into one mask for every frame, and a warning is logged.
* They always inpaint inside the mask. They have no `force_inpaint`, `noise_mask`, `cycle`, `wildcard`, `inpaint_model` or tiled VAE. A crop is never skipped for its size.
* Every SEG is sampled with the same `seed`.
* `max_size` starts at 1024 in `Detailer For Video (SEGS/pipe)` and at 768 in `SEGSDetailer For Video (SEGS/pipe)`.
* `Detailer For Video (SEGS/pipe)` samples with the sampler of its `detailer_hook`, such as the one of `CustomSamplerDetailerHookProvider`, in place of `sampler_name`. It calls the hook after each paste as well, where a preview hook such as `PreviewDetailerHookProvider` shows the first frame. The other hooks do nothing there. `SEGSDetailer For Video (SEGS/pipe)` has no hook input.

[![SEGSDetailer For Video and Detailer For Video on four frames of a video](../workflow/detailer-for-video.png)](../workflow/detailer-for-video.png)

* `Load Video` and `Get Video Components` of ComfyUI read [sam-video-example.mp4](../images/sam-video-example.mp4). Put it in the `input` folder of ComfyUI. `Get Image from Batch` keeps the first 4 frames.
* `Simple Detector for Video (SEGS)` finds the two faces in the 4 frames ([Detectors](detectors.md#simple-detector-for-animatediff)).
* The faces of the video are small and soft, and in the first frame blurred by motion. `SEGSDetailer For Video (SEGS/pipe)` refines each face in the 4 frames with epiCRealism, the prompt `photo of a man in his thirties and a woman in her late twenties walking in a park, detailed face, sharp eyes, natural light` and `denoise` 0.35. `SEGSPaste` pastes the faces into the frames.
* The two upper previews show the faces in the 4 frames before and after: each face comes out sharp in every frame, the blurred one included, and stays the same person.
* `Detailer For Video (SEGS/pipe)` does both in one node. Its frames are the same as those of `SEGSPaste`, pixel for pixel.
* The workflow loads no motion model, so each frame gets noise of its own. At a low `denoise` such as 0.35 the faces stay alike from frame to frame. For a larger change, put a motion model such as AnimateDiff into the model of the pipe, so that it sees the frames of the batch together.
* [detailer-for-animatediff.png](../workflow/detailer-for-animatediff.png): AnimateDiff makes 16 frames. `Simple Detector for Video (SEGS)` finds the face, `SEGSDetailer For Video (SEGS/pipe)` refines it in all frames and `SEGSPaste` pastes it. A second `SEGSDetailer For Video (SEGS/pipe)` turns the skirt into pants inside a mask painted on one frame and made into SEGS by `MASK to SEGS`. The workflow needs nodes of other packs: `ADE_AnimateDiffLoaderGen1` of ComfyUI-AnimateDiff-Evolved, `VHS_VideoCombine` of ComfyUI-VideoHelperSuite and `ChangeImageBatchSize //Inspire` of the Inspire Pack. The mask of the second part is painted in the mask editor of `Load Image`: paint your own after you load the workflow.

### MASK to SEGS for Video

`MASK to SEGS for Video` (`MaskToSEGS_for_AnimateDiff`) makes the `SEGS` for the Detailers for video from a mask, as `MASK to SEGS` does for one image ([Detectors](detectors.md#mask-to-segs)).

* A batch of masks, one for each frame: the masks of all frames are joined into one. Each separate area of the joined mask becomes a SEG, or the whole of it with `combined` on. Each SEG holds the mask of every frame, cut to its crop region.
  * An area that shows in only some frames still becomes a SEG. Its mask is empty in the other frames.
  * The cut keeps any other area of the mask that lies inside the crop region. With a large `crop_factor`, the mask of one face can hold a part of the face next to it.
* A single mask: each separate area becomes a SEG, or all areas one SEG with `combined` on. The mask of a SEG applies to every frame. The mask becomes binary.
* `crop_factor` and `drop_size` work as in `MASK to SEGS`.

[![MASK to SEGS for Video turns the face masks of 4 frames into SEGS for Detailer For Video](../workflow/mask-to-segs-for-video.png)](../workflow/mask-to-segs-for-video.png)

* `Load Video` reads [sam-video-example.mp4](../images/sam-video-example.mp4). Put it in the `input` folder of ComfyUI. `Sample Video Frame` of ComfyUI takes 4 frames spread evenly over its 3 seconds, and `Get Video Components` returns them as a batch. Without `Sample Video Frame` the same workflow refines the faces in all 25 frames. The 4 frames here keep the previews small.
* `Image Batch to Image List` makes `BBOX Detector (combined)` run once for each frame. With `bbox/face_yolov8m.pt` it returns, for each frame, a mask with the boxes of the two faces. `Mask List to Mask Batch` joins the 4 masks into a batch.
* `MASK to SEGS for Video` with `crop_factor` 2 returns 2 SEGs, one for each face. The crop region of each SEG holds the face in all 4 frames, and its mask holds the box of the face in each frame.
* `MASK to SEGS for Video: each face in each frame, with its mask` shows the woman in the upper row and the man in the lower row. With `alpha_mode` on, the box of each frame's mask is bright and the rest of the crop is faded. The box follows the face as the two walk toward the camera. These SEGS carry no image, so `fallback_image_opt` gets the frames.
* `Detailer For Video (SEGS/pipe)` refines both faces in the 4 frames with epiCRealism, the prompt `photo of a man and a woman walking in a park, detailed face, sharp eyes, natural light` and `denoise` 0.35.
* In the video the faces are soft, and the man's face in the first frame and the woman's face in the third frame are blurred by motion. `Detailer For Video: each face in each frame, refined` sits beside the preview of the SEGS at the same size: each face comes out sharp in every frame, the blurred ones included. `Detailer For Video: the 4 frames` shows the frames with the refined faces pasted in.

## Feathering the noise mask

[![FaceDetailer with noise_mask_feather 0 and 20 at denoise 0.9: the head before and after each](../workflow/detailer-noise_mask_feather-v2.png)](../workflow/detailer-noise_mask_feather-v2.png)

* epiCRealism makes a full-body photo of a young woman with long wavy auburn hair, a cream knitted sweater, blue jeans and brown boots in an autumn park, at 512x768. Her face is small: the detector finds it in a box of 52x73 pixels.
* Both `FaceDetailer` nodes redraw the face at `denoise` 0.9 with the face prompt `photo of the face of a young woman, detailed skin` in `wildcard`. They have no SAM, so the mask is the rectangle of the bbox. The upper one has `noise_mask_feather` 0, the lower one 20. `feather` is 5 in both.
* `Crop Image` cuts the same 180x180 place around the head from the picture before and from both results, and `Upscale Image By` makes each three times as large. The three previews show the head before, with 0 and with 20. The preview under the crops shows the whole result with 20.
* With 0, the new face ends at the rectangle. Its edge shows as a straight line through the hair above the forehead and down the left side of the face, where the new face meets the old hair.
* With 20, the change fades out across the edge of the rectangle, and the new face runs into the hair around it.

How it works:

* `noise_mask_feather` acts only with `noise_mask` on. It blurs the mask of each crop at the crop's own size, before the Detailer enlarges it. Here the crop is 156x219 and is sampled about 4.7 times as large.
* Differential Diffusion starts to sample a pixel the later, the lower its value in the blurred mask, so the edge changes less than the inside.
* The blur is measured in pixels of the picture, so it is wide in the sampled crop of a small face, which the Detailer enlarges several times, and narrow in that of a large face. On a face of about 200 pixels, which the Detailer hardly enlarges, 0 and 20 give the same result.
* A hard edge shows where the Detailer changes much at the edge of its mask: a high `denoise` with a rectangle mask, as here. At `denoise` 0.6 or lower the Detailer changes little at the edge, and the paste `feather` hides the edge with either value.

## The wildcard of a Detailer

[![A prompt for each face in the wildcard of FaceDetailer](../workflow/detailer-wildcard.png)](../workflow/detailer-wildcard.png)

* epiCRealism makes a photo of two young women in sportswear in a city park at 768x512, with calm faces.
* The `wildcard` of `FaceDetailer` holds a prompt for each face. `[ASC]` sorts the faces from left to right, and `[SEP]` separates their prompts. See [Special syntax for Detailer wildcard](ImpactWildcard.md#special-syntax-for-detailer-wildcard).
* The left face gets `photo of the face of a young woman, (angry:1.2), frowning`, the right face `photo of the face of a young woman, laughing, open mouth`, in place of `positive`. `denoise` is 0.6.
* `before` and `after` show the whole picture, made twice as large by `Upscale Image By` so the faces can be seen: the left woman now frowns, the right one laughs. Their hair, clothes and the park stay as they were.
* `the faces before` and `the faces after` show the two faces side by side. `BBOX Detector (SEGS)` finds them, and `Remove Image from SEGS` lets each `SEGSPreview` cut them from the picture at its `fallback_image_opt`.
* A detailer that redraws several people with one prompt can give them each other's features. A prompt for each face, as here, keeps each person who they are.

## A ControlNet in the conditioning

[![DetailerDebug (SEGS/pipe) with and without a canny ControlNet in the conditioning](../workflow/detailer-controlnet.png)](../workflow/detailer-controlnet.png)

* The picture is the one of the wildcard example: epiCRealism makes two young women in sportswear in a city park at 768x512.
* `Detect Edges (Canny)` makes the hint from the picture. `Apply ControlNet` adds it with `control_v11p_sd15_canny` to the `positive` and `negative` that `FromBasicPipe_v2` takes from the pipe, and `Edit BasicPipe` puts the two into a copy of the pipe.
* Both `DetailerDebug (SEGS/pipe)` nodes redraw the two faces with `denoise` 0.9. The upper one gets the pipe with the ControlNet, the lower one the plain pipe.
* The Detailer gives each face the part of the hint inside its crop region. The hint can have another size than `image`: it is cut at the same place, at its own resolution.
* Without the ControlNet, `denoise` 0.9 draws the faces anew: the left woman looks down, with a second head above her, and the right one tilts her head. With it, both keep the pose, the features and the hair of the faces before.

## Detailer hooks

The hook nodes of the `ImpactPack/Detailer` category, `DenoiseSchedulerDetailerHookProvider`, `NoiseInjectionDetailerHookProvider`, `UnsamplerDetailerHookProvider`, `VariationNoiseDetailerHookProvider`, `CustomSamplerDetailerHookProvider`, `CoreMLDetailerHookProvider` and `Detailer Advanced Options Hook`, are explained in [Detailer Hooks](detailer_hooks.md) and [Detailer Advanced Options](detailer_advanced_options.md).
