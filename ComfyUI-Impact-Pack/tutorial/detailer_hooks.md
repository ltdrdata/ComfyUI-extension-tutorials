# Detailer hooks

A hook adds behavior to a Detailer through its `detailer_hook` input. Use one to
change denoise across cycles, inject noise, supply a custom sampler, choose
which detections to refine, set the shape of the crop regions and the size
they are sampled at, round the corners of the masks, or watch the image as
regions are pasted back.
`DetailerHookCombine` lets several hooks share that input.

Start with a working [Detailer workflow](detailers.md), then choose the behavior
you need. Each section below explains where to connect the hook, which settings
to change, and how to combine it with another hook.

| What you want to do | Hook and instructions |
| --- | --- |
| Gradually change refinement strength | [Denoise scheduler](#change-denoise-across-cycles) |
| Add noise before a sampling cycle | [Noise injection](#inject-noise-between-cycles) |
| Prepare the latent with reverse sampling | [Unsampler](#use-unsampler-before-a-cycle) |
| Explore variations while keeping a base seed | [Variation noise](#apply-a-variation-seed) |
| Use a sampler supplied by another node | [Custom sampler](#use-a-custom-sampler) |
| Watch regions being pasted into the image | [Preview](#watch-detailing-progress) |
| Keep detections by size, position or label | [SEGS filters](#choose-which-detections-to-refine) |
| Give a tall or wide detection the same margin on all sides | [Equal margin](#give-the-long-side-the-margin-of-the-short-side) |
| Set the crop factor of width and height apart | [Crop factor per side](#use-a-crop-factor-per-side) |
| Make the sides of each crop region a multiple of a size | [Multiple](#make-crop-regions-a-multiple-of-a-size) |
| Give SEGS from a node without a hook input the crop region of a hook | [Apply Crop Region Hook (SEGS)](#apply-a-crop-region-hook-to-existing-segs) |
| Round the corners of each mask | [Round corners](#round-the-corners-of-the-mask) |
| Remove a masked region with Lama | [Lama Remover](#remove-regions-with-lama) |
| Retry a dark, nearly uniform patch | [Black-patch retry](#retry-a-black-patch) |
| Sample each crop at a size the model was trained on | [Sampling size](#sample-each-crop-at-a-listed-resolution) |
| Match a CoreML model's fixed dimensions | [CoreML](#match-a-coreml-models-resolution) |
| Return cycle images or control VAE tiles | [Advanced Options](#return-cycle-images-and-set-vae-options) |

## Connect and combine hooks

For a single hook, connect its `DETAILER_HOOK` output directly to the Detailer's
`detailer_hook` input. Keep the image, model, conditioning and detector/mask
connections in your existing workflow.

To add a second behavior, connect the existing hook to `DetailerHookCombine.hook1`
and the new hook to `hook2`. Connect the Combine output to the Detailer. For a
third hook, feed the first Combine into `hook1` of another Combine.

For example, connect a denoise scheduler to `hook1` and a Preview hook to
`hook2`. The scheduler adjusts sampling strength for each cycle, and Preview
shows the image when a processed region is pasted back. The same arrangement
works when your existing hook is already a combination of several hooks.

[![DetailerHookCombine joins an ordered filter and round corners at FaceDetailer](../workflow/hooks-combine.png)](../workflow/hooks-combine.png)

* `FaceDetailer` refines the faces of [sam-two-people.png](../images/sam-two-people.png) with `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`, `bbox/face_yolov8m.pt`, `denoise` 0.65 and the prompt `photo of the face of a smiling clean-shaven man in his thirties wearing round sunglasses, detailed skin`.
* `DetailerHookCombine` joins two hooks at its `detailer_hook` input. `hook1` is `SEGSOrderedFilterDetailerHookProvider` with `target` `x1`, `ascending`, `take_start` 0 and `take_count` 1: it keeps the leftmost face, the man's. `hook2` is `SEGSRoundCornersDetailerHookProvider` with `radius` 40: it rounds the corners of the mask of the face that is left.
* The `mask` output shows one face with round corners, and `cropped_enhanced_alpha` the refined face through that mask. In the result the man wears round sunglasses and stays the man he was. The woman's face is not refined.

Combine order matters:

| Behavior | Rule |
| --- | --- |
| Transforming latents, images, crop regions or detections | `hook1` runs first; `hook2` receives its result. Two filters therefore operate in sequence. |
| Custom sampler | The first hook that supplies a sampler wins. A second sampler does not replace it. |
| Advanced Options | For duplicate explicit settings, `hook2` wins, including `False`. VAE `inherit` contributes no override. |
| Skipping sampling | All processing hooks must request a skip. Advanced Options is neutral; adding an ordinary scheduler or Preview hook to Lama enables sampling again. |
| Retrying a patch | Either hook can request a retry from an AutoRetry Detailer. |

Each node uses the parts of a hook that fit what it does:

* The Detailers that sample and paste use the sampling hooks and the Preview hook: `FaceDetailer`, `FaceDetailer (pipe)`, `Detailer (SEGS)` with its pipe, debug and auto retry variants, and `MaskDetailer (pipe)`.
* The hooks that filter detections, set crop regions or round masks act where the detections are made. [Set the crop region of each detection](#set-the-crop-region-of-each-detection) lists those nodes. `FaceDetailer` and `FaceDetailer (pipe)` detect as well, so these hooks work there too.
* `Detailer For Video (SEGS/pipe)` uses its hook only after pasting. Only the Preview hook does something there.
* `SEGSDetailer` has no `detailer_hook` input.

The socket type matters too. `DenoiseSchedulerDetailerHookProvider` supplies a
`DETAILER_HOOK`; the similarly named `DenoiseScheduleHookProvider` supplies a
`PK_HOOK` for iterative upscalers. Use [PK_HOOK](pk_hook.md) and
`PixelKSampleHookCombine` for those upscalers. The
[pixel-sampling workflow](../workflow/pk_hook-v2.png) shows CFG and denoise
schedules applied during iterative upscaling.

<details>
<summary>Workflow PNG: CFG and denoise schedules for iterative upscaling</summary>

[![CFG and denoise hooks combined for iterative upscaling](../workflow/pk_hook-v2.png)](../workflow/pk_hook-v2.png)

</details>

Click a workflow picture to open the original PNG, then save it and drag it onto
ComfyUI to load its nodes, connections and settings. Put the example image that
a section names in the `input` folder of ComfyUI. Where a loader names a model
you do not have, select one of yours. A section whose example needs another node
pack names it.

## Change denoise across cycles

Use `DenoiseSchedulerDetailerHookProvider` when you want stronger changes early
and gentler refinement later in the same Detailer run.

1. Connect its output to the Detailer's `detailer_hook` input.
2. Set the Detailer's `cycle=3` and `denoise=0.5`.
3. Set the hook's `schedule_for_cycle=simple` and `target_denoise=0.3`.
4. Run with a fixed seed. The three cycles use denoise 0.5, 0.4 and 0.3.

With `cycle=1`, the hook keeps the Detailer's denoise value. Each subsequent
cycle samples the preceding latent, without a VAE roundtrip between cycles.
The scheduler changes sampling strength; the Detailer normally returns only
the final image.

[![MaskDetailer (pipe) with three cycles on a knight's armor: the denoise schedule alone, and with Unsampler before each cycle](../workflow/detailer-hook-v2.png)](../workflow/detailer-hook-v2.png)

* The example image is [hooks-armor.png](../images/inputs/hooks-armor.png), a woman knight in steel plate armor in the ruins of a city. Put it in the `input` folder of ComfyUI.
* The mask is the alpha channel of that picture, as the mask editor of ComfyUI saves it. `Load Image` gives it at its `MASK` output and shows the masked armor as a gray hole. The face and the hair are outside the mask and stay as they are.
* Two `MaskDetailer (pipe)` nodes redraw the armor with `SDXL/juggernautXL_juggernautX.safetensors`, the prompt `photo of steel plate armor, (rusty:1.3), mud stains, detailed`, `cycle` 3, `denoise` 0.6 and 25 steps of `dpmpp_2m` and `karras`.
* The lower one, titled `denoise schedule only`, has only `DenoiseSchedulerDetailerHookProvider` with `target_denoise` 0.3. Its three cycles sample at denoise 0.6, 0.45 and 0.3. The polished armor comes out rusty: patches of rust on the thigh plates, a rust stain at the waist, and boots stained with mud and rust.
* The upper one, titled `denoise schedule + Unsampler`, joins the same scheduler on `hook1` and a `Switch (Any)` on `hook2` with `DetailerHookCombine`. The Switch selects input 1, `UnsamplerDetailerHookProvider`, and the bar after `input1` shows it. That hook takes the latent back towards noise before each cycle. The armor comes out rustier: rust covers most of the thigh plates, and the lower edge of the waist plates is rusty too.
* The three previews at the bottom right show the picture before, the result of the schedule alone and the result with Unsampler, side by side at the same size.
* Input 2 of the Switch is `NoiseInjectionDetailerHookProvider`. Up to V9.4 it needs the ComfyUI_Noise node pack; without it, `select` 2 stops the run with the error `'BNK_NoisyLatentImage', 'BNK_InjectNoise' nodes are not installed.` After V9.4 it runs without that pack.

Combine the scheduler with noise injection or Unsampler using the next two
sections. Add [Advanced Options](detailer_advanced_options.md) when you also
want to compare or select the completed cycle images.

## Inject noise between cycles

Use `NoiseInjectionDetailerHookProvider` to add noise to the current latent
before sampling a cycle. This can give a later pass more room to change the
region while a denoise scheduler gradually reduces refinement strength.
Up to V9.4 the hook requires the ComfyUI_Noise node pack. After V9.4 the Impact Pack
carries that code, and the hook needs no other node pack.

1. Keep the denoise scheduler on `DetailerHookCombine.hook1`.
2. Connect the noise-injection hook to `hook2`, then the Combine to the Detailer.
3. Choose `schedule_for_cycle=skip_start` to leave the first cycle untouched,
   or `from_start` to inject noise before the first cycle as well.
4. Set `source` to CPU or GPU and keep the hook's `seed` fixed while comparing
   settings. `start_strength` controls the first injection; `end_strength`
   sets the target toward which subsequent injections progress.

In the [cycle hook example](../workflow/detailer-hook-v2.png), set `select` of the
`Switch (Any)` to 2 to take this branch. The hook there uses `from_start`, CPU
noise, `start_strength` 9 and `end_strength` 1, with three cycles of denoise 0.6,
0.45 and 0.3. The strengths of the three cycles are 9, about 6.33 and about 3.67:
the injection does not reach `end_strength` on the last cycle. Those are the
settings of the example, not defaults for every model. Up to V9.4 that branch does
not run without the ComfyUI_Noise node pack.

With `skip_start` and `cycle=1`, no injection occurs. When comparing the noise
and Unsampler branches, keep the input, Detailer seed and denoise schedule fixed.
Use a Preview hook to monitor pasting, or Advanced Options to return the cycle
images for downstream comparison.

## Use Unsampler before a cycle

Use `UnsamplerDetailerHookProvider` to run reverse sampling on the current latent
before the Detailer's next sampling pass. Its own model and conditioning inputs
let you control that preparation separately from the following refinement.

1. Connect `model`, `positive` and `negative` to the hook. A `FromBasicPipe` node
   can expose the model and conditioning from an existing basic pipe.
2. Set the hook's `steps`, `cfg`, `sampler_name` and `scheduler` for unsampling.
   `start_end_at_step` and `end_end_at_step` schedule its stopping point across
   cycles. `normalize` controls normalization of the unsampled latent.
3. Choose `skip_start` or `from_start` as with noise injection.
4. Combine its output with the denoise scheduler, then connect the result to
   the Detailer's `detailer_hook` input.

In the [cycle hook example](../workflow/detailer-hook-v2.png), `select` 1 of the
`Switch (Any)` takes the Unsampler hook. The hook there uses `steps` 20,
`start_end_at_step` 16, `end_end_at_step` 20, `cfg` 8, `euler`, `normal`,
`normalize` disable and `from_start`. It stops at step 16, 17 and 18 in the three
cycles. It uses the model and the negative prompt of the `MaskDetailer (pipe)`,
and its own positive prompt `perfect armor, clean, glossy, polished`.

* The Unsampler is part of the Impact Pack. It needs no other node pack.
* It runs the sampler backwards with its own prompts. In the example the positive
  prompt describes the clean armor that the next cycle should take away, and the
  result shows more rust than the scheduler alone.
* A lower `start_end_at_step` and `end_end_at_step` take the latent further back
  towards noise, so the next cycle changes more.

The Switch chooses one preparation hook while keeping the denoise scheduler
connected. It does not run noise injection and Unsampler together. To compare
their effects, run each selection with the same input and fixed seeds. Like
noise injection, Unsampler with `skip_start` does nothing when `cycle=1`.

## Apply a variation seed

Use `VariationNoiseDetailerHookProvider` to mix a second noise seed into the
Detailer's sampling noise. This is useful for exploring related alternatives
while keeping the Detailer's base seed fixed.

1. Connect the variation hook to `detailer_hook`, or combine it with your
   existing denoise scheduler.
2. Fix the Detailer's seed and set the hook's `seed` to a different value.
3. Compare `strength=0` with, for example, `strength=0.2`. Change only the
   variation seed to explore alternatives at that strength.

`strength=0` uses the base noise; `strength=1` uses the variation noise. Values
between them blend the two with variance correction. This hook controls the
noise supplied to sampling; use Noise Injection when you want to modify the
current latent before a cycle.

You can combine multiple variation hooks. They mix in order, so later hooks
receive the noise already mixed by earlier ones. Add Preview for progress or
Advanced Options for cycle-image selection using the same Combine connection.

[![FaceDetailer (pipe) with the variation hook at strength 0 and 0.6](../workflow/hooks-variation-seed.png)](../workflow/hooks-variation-seed.png)

* `ToDetailerPipe` holds `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`, the prompts, `bbox/face_yolov8m.pt`, the wildcard and a `VariationNoiseDetailerHookProvider` at `strength` 0. `Edit DetailerPipe` makes a copy of that pipe with a second variation hook at `strength` 0.6. Both hooks use `seed` 100.
* Two `FaceDetailer (pipe)` nodes, one with each pipe, refine the faces of [sam-two-people.png](../images/sam-two-people.png) with the same seed 1, `denoise` 0.7 and 25 steps of `dpmpp_2m` and `karras`.
* The `wildcard` of the pipe gives each face its own prompt, from left to right: `[ASC]` sorts the faces by their left edge and `[SEP]` separates the prompts. The wildcard prompt replaces the positive prompt. With one prompt for both faces, `denoise` 0.6 already turned the man into a woman. His prompt also names his age and a clean-shaven face, and the negative prompt has `beard, stubble`, so that he stays as he was.
* `Crop Image` cuts the two faces out of each result, and `Upscale Image By` doubles them for the preview. The upper preview shows the faces at `strength` 0, the lower one at `strength` 0.6.
* At `strength` 0 the faces come from the noise of the Detailer seed.
* At `strength` 0.6 the noise is mostly that of seed 100. The faces stay the same people, in the same light and pose, and their details change: the man's smile is wider, and the woman has more freckles.

## Use a custom sampler

Use `CustomSamplerDetailerHookProvider` when a node produces a `SAMPLER` you want
the Detailer to use.

1. Connect that node's `SAMPLER` output to the hook's `sampler` input.
2. Connect the hook's `DETAILER_HOOK` output to the Detailer's `detailer_hook`.
3. Configure the sampler on its source node. Keep the Detailer's steps, CFG,
   denoise and cycle settings appropriate for your model.

The example below connects `KSamplerSelect` to Detail Daemon's sampler, then
through `CustomSamplerDetailerHookProvider` to `FaceDetailer`. It requires the
Detail Daemon node pack and the detector/model assets used by the workflow.
Its FaceDetailer uses one cycle, so this hook also works without a cycle loop.

<details>
<summary>Workflow PNG: Detail Daemon custom sampler with FaceDetailer</summary>

[![Detail Daemon sampler connected to FaceDetailer through a hook](../workflow/detailer-with-detail-daemon.png)](../workflow/detailer-with-detail-daemon.png)

</details>

To add a denoise schedule, connect the custom-sampler hook and scheduler through
Combine. If both inputs supply custom samplers, the sampler from `hook1` wins;
use a Switch upstream when you want to choose between samplers. Advanced Options
can be added to return cycle images without replacing the chosen sampler.

## Watch detailing progress

Use `PreviewDetailerHookProvider` when a Detailer processes many faces or tiles
and you want to see the image as each processed region is pasted back.

1. Connect its `DETAILER_HOOK` output to the Detailer's `detailer_hook` input.
2. Leave `quality=95` initially. This controls the preview image's compression
   quality, not the sampling quality or the saved output.
3. Run the workflow and watch the image displayed on the hook node.

[![The picture on the Preview hook node after Detailer (SEGS/pipe) pasted the last tile](../workflow/PreviewDetailerHookProvider-v2.png)](../workflow/PreviewDetailerHookProvider-v2.png)

* `KSampler (pipe)` samples a 512 x 768 photo of a woman in a white linen shirt, black jeans and white sneakers walking in a white room, with `SD1.5/epicrealism_naturalSinRC1VAE.safetensors` and 30 steps of `dpmpp_2m_sde` and `karras`. `Upscale Image By` enlarges it to 1024 x 1536.
* `Make Tile SEGS` cuts the enlarged picture into tiles of 512 pixels with `crop_factor` 1.5. `Detailer (SEGS/pipe)` takes the models and prompts from the `basic_pipe` of `KSampler (pipe)` and redraws the crop region of each tile at `denoise` 0.35 with the prompt of the picture.
* The picture is taken after the run. `PreviewDetailerHookProvider` shows the whole image as it was after the last paste. During the run it changes after each tile.
* Up to V9.4 the node stays empty while the Detailer runs and shows only the last picture when the run ends. After V9.4 it shows each paste while the Detailer runs, as in the video.
* The picture on the hook node is a WebP file of `quality` 95, so it is close to the Detailer's output, not equal to it.

[![The Preview hook node shows the picture after each of the 12 tiles while Detailer (SEGS/pipe) runs](../video/preview-detailer-hook.gif)](../video/preview-detailer-hook.mp4)

* The video is the run of the workflow above on a version after V9.4. The node shows each of the 12 tiles about 0.3 seconds after it is sampled.

Combine Preview with a scheduler or a custom sampler to keep both behaviors.
Preview updates after pasting; it does not select a cycle or provide an `IMAGE`
output for Save Image. Use the Detailer's image output for downstream work.
One Preview hook can go to several Detailers: each of them updates the same
picture. `SEGSDetailer` has no `detailer_hook` input, and it does not paste.
On `Detailer For Video (SEGS/pipe)` the hook shows the first frame.

The second output, `UPSCALER_HOOK`, goes to the `upscaler_hook_opt` input of
`Upscaler (SEGS)` and `Upscaler (SEGS/pipe)`. There the hook shows the image
after each SEG is pasted. See [Upscaler (SEGS)](upscale.md#upscaler-segs).

## Choose which detections to refine

Use the SEGS filter hooks at a detection stage, such as `FaceDetailer` or a
Detector node with a `detailer_hook` input. They select regions before refinement.
For an existing SEGS output, place ordinary SEGS filter nodes between that output
and the Detailer instead.

| Hook | Example settings | Effect |
| --- | --- | --- |
| `SEGSOrderedFilterDetailerHookProvider` | `target=area(=w*h)`, `order=descending`, `take_start=0`, `take_count=1` | Keep the region with the largest crop area. With `target=x1` and ascending order, keep the leftmost crop. |
| `SEGSRangeFilterDetailerHookProvider` | `target=width`, `mode=inside`, `min_value=100`, `max_value=500` | Keep crops whose width is from 100 through 500 pixels. `outside` keeps those outside the range. |
| `SEGSLabelFilterDetailerHookProvider` | Put the detector's desired labels in `labels`, separated by commas | Keep matching labels. Picking an entry of `preset` appends it to `labels`; the `labels` text determines the filter. |

Connect the chosen hook to the detection consumer's `detailer_hook` input. Size
and position filters measure the crop region, so `crop_factor` can affect the
selection. See [Detectors](detectors.md) for how bounding boxes and crops differ.
The range filter also takes `length_percent`: the long side of the crop region in
percent of its short side, 100 for a square. Label filtering uses the labels produced by your detector; it does not detect
new categories from a text prompt.

For example, to refine only the largest region of a particular label, connect
the label filter to Combine's `hook1` and the area-order filter to `hook2`.
Reversing them first selects the largest region overall, then checks its label,
which can leave no regions. Combine that result with a scheduler if you also
want several refinement cycles on the selected region.

[![The ordered and the range filter hook at BBOX Detector (SEGS)](../workflow/hooks-segs-filters.png)](../workflow/hooks-segs-filters.png)

* Three `BBOX Detector (SEGS)` nodes with `bbox/face_yolov8m.pt` find the faces of [combination-original.png](../images/combination-original.png), with `crop_factor` 3. `SEGSPreview` shows the crop region of each face that the detector keeps, with the box in full light.
* Without a hook the detector keeps all three faces.
* `SEGSOrderedFilterDetailerHookProvider` with `area(=w*h)`, `descending`, `take_start` 0 and `take_count` 1 keeps the largest crop region: the face in front.
* `SEGSRangeFilterDetailerHookProvider` with `width` `inside` 0 to 200 keeps the two faces whose crop regions are at most 200 pixels wide.

A detector node can keep labels with its own `labels` widget. `FaceDetailer` has
none, so there the label filter hook chooses what it refines:

[![FaceDetailer with a clothes model and the label filter hook redraws only the skirt](../workflow/hooks-label-filter.png)](../workflow/hooks-label-filter.png)

* epiCRealism makes a 512 x 768 photo of a young woman on a cafe terrace in a pink jacket over a white shirt and a yellow pleated skirt.
* `UltralyticsDetectorProvider` loads `segm/deepfashion2_yolov8s-seg.pt`, a model of clothes. `BBOX Detector (SEGS)` with it finds two pieces, labeled `long_sleeved_outwear` (the jacket) and `skirt`, and `SEGSPreview` shows them.
* `FaceDetailer` takes the same model as `bbox_detector` and `segm_detector_opt`, the prompt `photo of a light blue pleated skirt, detailed fabric`, `denoise` 0.75 and `bbox_dilation` 16. `SEGSLabelFilterDetailerHookProvider` with `labels` `skirt` at its `detailer_hook` keeps the skirt and drops the jacket.
* The `mask` output holds the skirt only. In the result the skirt is light blue, and the jacket, the shirt and the face are as they were. Without the hook, `FaceDetailer` would redraw the jacket with the skirt prompt too.
* At `denoise` 0.75 the new skirt keeps the lightness of the old one: with `black` in the prompt it came out white, with `navy blue` light blue.

## Set the crop region of each detection

A detector gives each detection a crop region: the part of the image that the
Detailer cuts out, enlarges and samples. By default the crop region is
`crop_factor` times the box in width and in height, and stays inside the image.
The hooks of this section change it.

* They act where the detections are made: at `BBOX Detector (SEGS)`,
  `SEGM Detector (SEGS)` and `ONNX Detector (SEGS/legacy)`, at `FaceDetailer`
  and `FaceDetailer (pipe)`, and at `Simple Detector (SEGS/pipe)`, which takes the
  hook of its `DETAILER_PIPE`.
* `Detailer (SEGS)` takes crop regions that are already made, and
  `MaskDetailer (pipe)` makes them from its mask without the hook, so these hooks
  change nothing there. For SEGS from a node without a
  `detailer_hook` input, use
  [Apply Crop Region Hook (SEGS)](#apply-a-crop-region-hook-to-existing-segs).
* The detector applies the hook before the filter hooks, so a size or position
  filter measures the new crop region.
* Two crop region hooks joined by `DetailerHookCombine` act in order: `hook2`
  changes the crop region that `hook1` made.
* The mask and the box of a detection stay as they are. The Detailer samples
  the larger or smaller crop region around them.

### Give the long side the margin of the short side

`CropRegionEqualMarginDetailerHookProvider` came with V9.4. It has no options.

* `crop_factor` multiplies both sides of the box, so a tall or wide box gets a
  much larger margin on its long side. With `crop_factor` 3, a box of 100 x 300
  gets a crop region of 300 x 900: 100 pixels on the left and right, 300 above
  and below.
* The hook gives the long side the margin of the short side. The same box gets
  a crop region of 300 x 500, with 100 pixels on every side.
* Only the long side changes. A square box keeps the crop region that the
  detector made.
* The hook reads the `crop_factor` back from the crop region. Where the image
  cut the long side short, the long side still gets the margin of the short side.

[![The crop region of a standing person without a hook and with the same margin on all sides](../workflow/hooks-crop-equal-margin.png)](../workflow/hooks-crop-equal-margin.png)

* The example image is [hooks-hiker.png](../images/inputs/hooks-hiker.png), a hiker in a red jacket on a beach. Put it in the `input` folder of ComfyUI.
* Two `BBOX Detector (SEGS)` nodes find the hiker with the `BBOX_DETECTOR` of `segm/person_yolov8m-seg.pt`, both with `crop_factor` 2. The box is 53 x 162 pixels.
* `Dilate Mask (SEGS)` fills each crop region with the mask, and `SEGSPaste` pastes the crop regions in full light onto a dark copy of the picture. The bright rectangle is the crop region.
* Without a hook the crop region is 106 x 324, twice the box in each direction, so most of its margin lies above and below the hiker.
* With `CropRegionEqualMarginDetailerHookProvider` it is 106 x 215: the width stays, and the margin above and below is as wide as the margin at the sides.

### Use a crop factor per side

`CropRegionXYFactorDetailerHookProvider` came with V9.4.

* `crop_factor_x` sets the width of the crop region as a multiple of the width
  of the box, and `crop_factor_y` the height as a multiple of its height. Both
  are 3.0 by default, and at least 1.0.
* The hook replaces the crop region of the detector, so the `crop_factor` of
  the detector no longer counts.
* At the edge of the image the crop region moves inward, as it does without
  the hook. It is cut only where the image is smaller than the crop region.

[![The crop region of a standing person without a hook and with a crop factor per side](../workflow/hooks-crop-region.png)](../workflow/hooks-crop-region.png)

* The example image, the detector and the bright crop region are those of the example above.
* `CropRegionXYFactorDetailerHookProvider` with `crop_factor_x` 4.0 and `crop_factor_y` 1.2 makes a wide, low crop region of 213 x 194: four times the width of the box and 1.2 times its height.

### Make crop regions a multiple of a size

`CropRegionMultipleDetailerHookProvider` came with V9.4.

* `multiple` is 64 by default, from 8 to 1024 in steps of 8. The width and the
  height of each crop region become a multiple of it.
* The crop region grows on both sides and stays inside the image.
* Where the image is too small for the grown size, the crop region takes the
  largest multiple that fits, and can become smaller than before. A side of the
  image shorter than `multiple` keeps its size.

[![The crop region of a standing person without a hook and in multiples of 64](../workflow/hooks-crop-multiple.png)](../workflow/hooks-crop-multiple.png)

* The example image, the detector and the bright crop region are those of [the equal margin example](#give-the-long-side-the-margin-of-the-short-side).
* Without a hook the crop region is 106 x 324.
* `CropRegionMultipleDetailerHookProvider` with `multiple` 64 makes it 128 x 384.

### Apply a crop region hook to existing SEGS

`Apply Crop Region Hook (SEGS)` (`ImpactSEGSApplyCropRegionHook`) came with V9.4.
It gives each SEG of `segs` the crop region that `detailer_hook` makes of it, as a
detector with that hook does.

* Use it on SEGS from nodes that take no hook, such as `Make Tile SEGS` and
  `MASK to SEGS`. With `CropRegionMultipleDetailerHookProvider`, the tiles of
  `Make Tile SEGS` get sides that are multiples of 64.
* Only the crop region part of the hook acts here. A filter, the round corners
  or a sampling hook in the same hook does nothing in this node.
* A SEG whose crop region changes keeps its mask at the same place in the image.
  It loses its cropped image: the Detailer crops the image it details, and
  `SEGSPreview` needs its `fallback_image_opt`.
* `ControlNetApply (SEGS)` cuts its control image to the crop region that the SEG
  has at that point. Apply the crop region hook before it.

[![Apply Crop Region Hook (SEGS) gives the SEG of a painted mask a tighter crop region](../workflow/hooks-apply-crop-region.png)](../workflow/hooks-apply-crop-region.png)

* The example image is [hooks-armor.png](../images/inputs/hooks-armor.png), the picture of [the cycle hook example](#change-denoise-across-cycles). Its alpha channel is a mask painted over the armor, and `Load Image` gives it at `MASK`.
* `MASK to SEGS` makes a SEG of the mask with `crop_factor` 3. Its `drop_size` 50 drops two specks of the mask outside the armor. Three times the size of the mask is more than the picture, so the crop region is the whole picture, 832 x 1216.
* `Apply Crop Region Hook (SEGS)` with `CropRegionXYFactorDetailerHookProvider` (`crop_factor_x` 1.5, `crop_factor_y` 1.1) gives the SEG a crop region of 532 x 973 around the mask. A Detailer that takes these SEGS samples the armor larger than it would sample the whole picture.
* Each `SEGSPreview` shows the crop region, with the mask in full light and the size below. Both take the picture at `fallback_image_opt`: the SEGS of `MASK to SEGS` carry no cropped image.

## Round the corners of the mask

`SEGSRoundCornersDetailerHookProvider` came with V9.4. It rounds the corners of
the mask of each detection. A box detector gives a rectangular mask, and the
Detailer pastes the refined crop through it, so the corners of the box can show.

* `radius` is the radius of the corners in pixels, 16 by default, from 0 to 512.
  It is limited to half the shorter side of the mask.
* The hook rounds the mask at the bounds of what it covers, after the
  `dilation` of the detector. The Detailer then samples inside the rounded mask
  when `noise_mask` is on, and feathers it by `feather` when it pastes.
* It acts where the detections are made, like the crop region hooks: at the
  detector nodes and at `FaceDetailer`. On `Detailer (SEGS)` it does nothing.
* A mask that is not a rectangle, such as a SEGM silhouette, also gets its
  bounds rounded: the parts of it that lie in the corners are cut.

[![FaceDetailer without and with rounded mask corners](../workflow/hooks-round-corners.png)](../workflow/hooks-round-corners.png)

* Two `FaceDetailer` nodes refine the faces of [sam-two-people.png](../images/sam-two-people.png) with `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`, `bbox/face_yolov8m.pt`, `denoise` 0.75, `feather` 3 and `noise_mask_feather` 0. Their `wildcard` gives the man and the woman each a prompt for blue face paint, as in [the variation example](#apply-a-variation-seed).
* The `mask` output of the first one holds two boxes. With `SEGSRoundCornersDetailerHookProvider` at `radius` 40 the boxes have round corners.
* `cropped_enhanced_alpha` shows each refined crop through its mask: a rectangle without the hook, a rounded rectangle with it. The Detailer pastes the crop into the image through the same mask.

## Remove regions with Lama

Use `LamaRemoverDetailerHookProvider` to fill a masked region with Lama during
crop processing. Install the `comfyui-lama-remover` node pack first.

1. Start with a masked image Detailer workflow, or a detector that selects the
   region you want to remove, and connect the hook to `detailer_hook`.
2. Start with `mask_threshold=250` and `gaussblur_radius=8`; these control the
   mask sent to Lama and its blur.
3. Keep `skip_sampling=True` for the Lama result alone. Set it to `False` when
   you want the Detailer's sampler to refine the filled crop afterward.

For example, use Lama alone for a removal pass, then compare it with a run that
samples afterward using your chosen prompt and denoise. Ensure the region is
actually processed by the Detailer; its normal size/skip conditions still apply.
This hook does nothing on `Detailer For Video (SEGS/pipe)`.

When combined, every processing hook must allow skipping. Adding a denoise
scheduler or Preview hook therefore causes sampling to run, even if Lama's own
`skip_sampling` is True. Combining Lama only with Advanced Options preserves
its skip choice; cycle output then repeats the processed Lama result in each
cycle slot because no sampling cycles occurred.

[![Detailer (SEGS) with the Lama hook removes a hiker and his shadow: the Lama fill alone, and sampled afterwards](../workflow/hooks-lama.png)](../workflow/hooks-lama.png)

* The example image is [hooks-hiker.png](../images/inputs/hooks-hiker.png). `Mask Rect Area (Advanced)` draws a rectangle over the hiker and his shadow, as a mask painted in the mask editor would cover them, and `MASK to SEGS` makes a SEG of it.
* Two `Detailer (SEGS)` nodes take that SEG with `guide_size` 384 and `max_size` 768, each with a `LamaRemoverDetailerHookProvider` at `mask_threshold` 250 and `gaussblur_radius` 8.
* With `skip_sampling` on, Lama fills the rectangle with the sand, the shore and the sea around it, and the Detailer pastes the fill back without sampling. The hiker and his shadow are gone.
* With `skip_sampling` off, the Detailer then samples the filled crop at `denoise` 0.35 with the prompt `photo of an empty sandy beach, sea, sunny day, detailed`. The beach stays empty, and the sand of the fill is redrawn.
* Lama fills the crop at the size the Detailer enlarges it to. With `guide_size` 512 the fill of this example came out as a mottled patch; 384 keeps it clean.

## Retry a black patch

Use `BlackPatchRetryHookProvider` with `Detailer (SEGS) with auto retry`
(`DetailerForEachAutoRetry`) when sampling sometimes produces a dark, almost
uniform crop.

1. Connect the hook to the AutoRetry Detailer's `detailer_hook` input.
2. Start with `mean_thresh=10` and `var_thresh=5`. A patch must meet both the
   low-brightness and low-variance conditions to be rejected.
3. Set the Detailer's `max_retries` to allow multiple attempts, for example 3.
   This value limits the total attempts, including the first attempt.

A rejected patch is sampled again with an incremented seed. If every permitted
attempt is rejected, the run stops with the error `Max retries reached`.
Keep the thresholds low enough to accept intentionally dark image regions.
Connecting the hook to an ordinary Detailer does not give it extra attempts.

Combine it with a denoise scheduler to keep the cycle schedule on each attempt.
With Advanced Options, the returned cycle images come from the successful
attempt; rejected attempts are excluded.

[![Detailer (SEGS) with auto retry and BlackPatchRetryHookProvider](../workflow/detailer-auto-retry.png)](../workflow/detailer-auto-retry.png)

* epiCRealism makes a photo of a man and a woman on a park path, `Upscale Image By` makes it twice as large, and `BBOX Detector (SEGS)` finds the two faces, as in [the Detailer (SEGS) example](detailers.md#detailer-segs-and-its-variants).
* `Detailer (SEGS) with auto retry` refines the faces with `denoise` 0.5 and `max_retries` 3. `BlackPatchRetryHookProvider` with its defaults, `mean_thresh` 10 and `var_thresh` 5, is at its `detailer_hook`.
* A crop that comes out black is sampled again with the next seed, up to three tries in all. In this run no crop came out black, so both faces were kept from the first try.

## Sample each crop at a listed resolution

`SamplingSizeDetailerHookProvider` came after V9.4. It makes the Detailer sample
each crop at one of the resolutions that you list, such as the sizes a model was
trained on. `guide_size` and `max_size` then no longer set the size of a crop.

* `resolutions` is a text with one `WIDTHxHEIGHT` on each line. Spaces and
  commas separate entries too. An entry of another form, or an empty list,
  stops the node with an error that names the entry.
* `preset` fills `resolutions` with the set of a model: `SD1.5`, `SDXL`,
  `FLUX Kontext`, `Qwen-Image`, `Z-Image` or `HiDream-I1`, or with the one size
  of a CoreML model. It only types the list for you. The node reads
  `resolutions`, and a workflow saves that text, so you can edit the list after
  a pick.
* At a detector, the hook takes for each detection the listed resolution whose
  aspect ratio is closest to its crop region, and grows the short side of the
  crop region to that ratio. The crop is then not stretched when it is sampled.
  Of two resolutions that are equally close, the one listed first is taken.
* The crop region stays inside the image. Where the image stops the short
  side, the other side shrinks to keep the ratio, but not below the box.
* While sampling, the hook samples each crop at that resolution. A crop that is
  larger than the resolution is scaled down to it.
* With one resolution in the list, every crop is sampled at it. The
  [CoreML hook](#match-a-coreml-models-resolution) does that too, but it cuts
  the crop region to the shape, where this hook grows it.
* `FaceDetailer` and `FaceDetailer (pipe)` give the hook to their detector and
  to their sampling, so one link is enough. With `Detailer (SEGS)`, connect the
  hook to the detector as well, or apply it to the SEGS with
  [Apply Crop Region Hook (SEGS)](#apply-a-crop-region-hook-to-existing-segs).
* Without `force_inpaint`, `guide_size` still decides which detections are
  skipped because they are large enough.

[![Picking a preset fills in the resolutions](../video/sampling-size-preset.gif)](../video/sampling-size-preset.mp4)

* The video picks `SDXL`, `Z-Image`, `CoreML 512x768` and `SD1.5` in `preset`. Each pick replaces the text of `resolutions`, and `preset` goes back to its first entry. Click the picture for the video file.

[![Two faces, each sampled at the SD1.5 resolution closest to its crop region](../workflow/hooks-sampling-size.png)](../workflow/hooks-sampling-size.png)

* The example image is [sam-two-people.png](../images/sam-two-people.png). The model is `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`.
* `SamplingSizeDetailerHookProvider` holds the `SD1.5` preset: `512x512`, `512x640`, `640x512`, `512x768` and `768x512`.
* `BBOX Detector (SEGS)` finds the two faces with `bbox/face_yolov8m.pt` and `crop_factor` 3, with the hook at its `detailer_hook`. The box of the man is 87 x 133 pixels, and his crop region is 265 x 398, the shape of `512x768`. The box of the woman is 90 x 119, and her crop region is 285 x 356, the shape of `512x640`. `SEGSPreview` shows both crop regions.
* `DetailerDebug (SEGS)` gets the same hook through `DetailerHookCombine`, joined with `Detailer Advanced Options Hook` with `return_upscaled_crops` on, so that its crop outputs keep the size they were sampled at. `cropped_refined` shows the face of the man at 512 x 768 and the face of the woman at 512 x 640, after sampling at `denoise` 0.4. The `wildcard` gives the man and the woman each a prompt, as in [the variation example](#apply-a-variation-seed).
* The last preview shows the picture with both faces pasted back.

## Match a CoreML model's resolution

Use `CoreMLDetailerHookProvider` with a CoreML model that needs fixed sampling
dimensions.

1. Connect the hook to the Detailer's `detailer_hook` input.
2. Select the model's required `mode`: `512x512`, `768x768`, `512x768` or `768x512`.
3. Check that the intended region is being processed. The Detailer's normal
   size/skip conditions still apply before the hook sets its sampling dimensions.

The selected dimensions determine the processed crop size, overriding the usual
scaled size for regions that reach that stage. For example, choose `512x768` for
a model compiled for that portrait resolution. Combine with a denoise scheduler
when the same fixed-size crop needs several refinement cycles.

What the hook does:

* At a detector, it cuts the crop region of each detection to the aspect ratio
  of `mode`, so that the crop is not stretched. The box keeps its place in the
  region. Before V9.3.1 the region was cut from one side, and a box in the middle
  of its region could end up at the edge of the new region or partly outside it.
* While sampling, it samples each crop at the size of `mode`, whatever
  `guide_size` and `max_size` say. It samples a batch of two latents and keeps
  the first.
* `FaceDetailer` and `FaceDetailer (pipe)` give the hook to their detector and
  to their sampling, so both happen there. With `Detailer (SEGS)`, connect the
  hook to the detector as well, or apply it to the SEGS with
  [Apply Crop Region Hook (SEGS)](#apply-a-crop-region-hook-to-existing-segs).
* The hook does not check that the model is a CoreML model. Any model samples
  with it.

[![The CoreML hook at a detector and in DetailerDebug (SEGS): a crop region of the shape 512 x 768, sampled at 512 x 768](../workflow/hooks-coreml.png)](../workflow/hooks-coreml.png)

* The example image is [hooks-hiker.png](../images/inputs/hooks-hiker.png), the picture of [the crop region examples](#give-the-long-side-the-margin-of-the-short-side). The model is `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`.
* `BBOX Detector (SEGS)` finds the hiker with `segm/person_yolov8m-seg.pt` and `crop_factor` 3, with `CoreMLDetailerHookProvider` in `512x768` at its `detailer_hook`. The hook cuts the tall crop region to 160 x 240, the shape of 512 x 768. `SEGSPreview` shows it.
* `DetailerDebug (SEGS)` gets the same hook through `DetailerHookCombine`, joined with `Detailer Advanced Options Hook` with `return_upscaled_crops` on, so that its crop outputs keep the size they were sampled at. `cropped` shows the crop enlarged to 512 x 768, and `cropped_refined` the same crop after sampling at `denoise` 0.5 with the prompt `photo of a hiker in a red hooded jacket and dark trousers standing on a sandy beach, seen from behind, sea, sunny day, detailed`: the hiker comes out sharp.
* The last preview shows the refined hiker pasted back into the picture.

## Return cycle images and set VAE options

Use `Detailer Advanced Options Hook` to return intermediate cycle results or choose
VAE encoding and decoding modes.

1. Put your existing hook on Combine's `hook1` and Advanced Options on `hook2`.
   Connect the Combine to the Detailer. If there is no existing hook, connect
   Advanced Options directly.
2. For comparison, set `cycle=3` on the Detailer and enable
   `return_by_cycle_step`. For one input image, the main image output contains
   cycles 1, 2 and 3.
3. Connect that output to `ImageFromBatch` with `batch_index=1`, `length=1` to
   select cycle 2 for Save Image or another processing stage.

For VAE tiling, start with `return_by_cycle_step=False` and one Detailer cycle. Compare ordinary encode/decode
with tiled encode/decode on the same crop. The useful comparison is VAE memory,
processing time and output fidelity. Tiling is not a visual enhancement setting.

The [Advanced Options tutorial](detailer_advanced_options.md) separates
[cycle selection](detailer_advanced_options.md#select-a-result-from-each-cycle) and
[VAE tiling](detailer_advanced_options.md#configure-vae-tiling-on-its-own).
It also explains [combining them](detailer_advanced_options.md#combine-options-after-checking-them-separately)
after checking each feature separately, and has an example workflow for cycle
selection, one for VAE tiling and one for crops at the sampled size.

## Example validation

What each example of this page needs to run:

| Example | Models | Example image | Other node pack |
| --- | --- | --- | --- |
| [detailer-hook-v2.png](../workflow/detailer-hook-v2.png) | `SDXL/juggernautXL_juggernautX.safetensors` | [hooks-armor.png](../images/inputs/hooks-armor.png) | ComfyUI_Noise, only for Switch input 2 and only up to V9.4 |
| [hooks-variation-seed.png](../workflow/hooks-variation-seed.png) | `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`, `bbox/face_yolov8m.pt` | [sam-two-people.png](../images/sam-two-people.png) | none |
| [detailer-with-detail-daemon.png](../workflow/detailer-with-detail-daemon.png) | an SD1.5 model, `bbox/face_yolov8m.pt`, `sam_vit_b_01ec64.pth` | none | Detail Daemon |
| [PreviewDetailerHookProvider-v2.png](../workflow/PreviewDetailerHookProvider-v2.png) | `SD1.5/epicrealism_naturalSinRC1VAE.safetensors` | none | none |
| [hooks-segs-filters.png](../workflow/hooks-segs-filters.png) | `bbox/face_yolov8m.pt` | [combination-original.png](../images/combination-original.png) | none |
| [hooks-combine.png](../workflow/hooks-combine.png) | `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`, `bbox/face_yolov8m.pt` | [sam-two-people.png](../images/sam-two-people.png) | none |
| [hooks-label-filter.png](../workflow/hooks-label-filter.png) | `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`, `segm/deepfashion2_yolov8s-seg.pt` | none | none |
| [hooks-crop-equal-margin.png](../workflow/hooks-crop-equal-margin.png), [hooks-crop-region.png](../workflow/hooks-crop-region.png), [hooks-crop-multiple.png](../workflow/hooks-crop-multiple.png) | `segm/person_yolov8m-seg.pt` | [hooks-hiker.png](../images/inputs/hooks-hiker.png) | none |
| [hooks-apply-crop-region.png](../workflow/hooks-apply-crop-region.png) | none | [hooks-armor.png](../images/inputs/hooks-armor.png) | none |
| [hooks-sampling-size.png](../workflow/hooks-sampling-size.png) | `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`, `bbox/face_yolov8m.pt` | [sam-two-people.png](../images/sam-two-people.png) | none |
| [hooks-coreml.png](../workflow/hooks-coreml.png) | `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`, `segm/person_yolov8m-seg.pt` | [hooks-hiker.png](../images/inputs/hooks-hiker.png) | none |
| [detailer-auto-retry.png](../workflow/detailer-auto-retry.png) | `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`, `bbox/face_yolov8m.pt` | none | none |
| [hooks-lama.png](../workflow/hooks-lama.png) | `SD1.5/epicrealism_naturalSinRC1VAE.safetensors` | [hooks-hiker.png](../images/inputs/hooks-hiker.png) | comfyui-lama-remover, with `big-lama.pt` in its `ckpts` folder |
| [hooks-round-corners.png](../workflow/hooks-round-corners.png) | `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`, `bbox/face_yolov8m.pt` | [sam-two-people.png](../images/sam-two-people.png) | none |
| [detailer-advanced-options-v2.png](../workflow/detailer-advanced-options-v2.png), [detailer-vae-tiled.png](../workflow/detailer-vae-tiled.png), [detailer-upscaled-crops.png](../workflow/detailer-upscaled-crops.png) | `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`, `bbox/face_yolov8m.pt` | none | none |
