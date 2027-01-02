# BASIC_PIPE and DETAILER_PIPE

A pipe carries several inputs on one link. A `BASIC_PIPE` holds what a sampler needs besides the latent, and a `DETAILER_PIPE` adds what a detailer needs to find the areas it redraws. Use a pipe when the same model and prompts go to a sampler, a detailer and further passes: one link replaces five or more, and every node that takes the pipe gets the same parts.


## What a pipe holds

* `BASIC_PIPE`: `model`, `clip`, `vae`, `positive`, `negative`.
* `DETAILER_PIPE`: the same five, then `wildcard`, `bbox_detector`, `segm_detector_opt`, `sam_model_opt`, `detailer_hook`, and the four refiner entries `refiner_model`, `refiner_clip`, `refiner_positive`, `refiner_negative`.

| Entry | What uses it |
| --- | --- |
| `model`, `positive`, `negative` | Sampling, in the samplers and the detailers. |
| `vae` | `KSampler (pipe)` returns it for decoding. The detailers encode and decode the areas with it. |
| `clip` | The detailers encode the `wildcard` with it. `KSampler (pipe)` does not use it. |
| `wildcard` | The prompt of the detailer. A text here replaces `positive` for the detailed areas, or is added to it when it starts with `[CONCAT]`. See the [wildcard syntax of the detailers](ImpactWildcard.md#special-syntax-for-detailer-wildcard). |
| `bbox_detector` | Finds the areas to detail. |
| `sam_model_opt`, `segm_detector_opt` | Optional. They make the mask of each area follow its outline. With both, the SAM model is used. See [Detectors](detectors.md). |
| `detailer_hook` | Optional. See [Detailer Hooks](detailer_hooks.md). |
| `refiner_model`, `refiner_clip`, `refiner_positive`, `refiner_negative` | The SDXL refiner. They are empty unless an [SDXL node](#sdxl-refiner) sets them. |

* A `DETAILER_PIPE` has no refiner VAE. Its `vae` serves both models.
* A `BASIC_PIPE` has no wildcard. `Detailer (SEGS/pipe)` has a `wildcard` widget of its own.


## One pipe for the sampler and the detailer

[![A basic pipe for KSampler (pipe) and Detailer (SEGS/pipe)](../workflow/pipes-basic-pipe.png)](../workflow/pipes-basic-pipe.png)

* `ToBasicPipe` puts the model, CLIP and VAE of the checkpoint and the two prompts into one pipe.
* `KSampler (pipe)` generates the image from the pipe. Its `VAE` output goes to `VAE Decode`, so no link goes back to the checkpoint.
* Its `BASIC_PIPE` output passes the pipe on to `Detailer (SEGS/pipe)`. The detailer redraws the faces that `BBOX Detector (SEGS)` finds, with the same model and prompts. Its own `wildcard` is empty.


## Make a pipe

* `ToBasicPipe` takes the five entries, all required, and returns `basic_pipe`.
* `ToDetailerPipe` takes the five entries, a `bbox_detector` and the `wildcard` text. `sam_model_opt`, `segm_detector_opt` and `detailer_hook` are optional. The refiner entries stay empty.
* `BasicPipe -> DetailerPipe` (`BasicPipeToDetailerPipe`) does the same with a `basic_pipe` in place of the five entries.
* `Select to add LoRA` and `Select to add Wildcard`, on every node of this page with a `wildcard` text, only write into that text. A LoRA you pick is added at the end as `<lora:name>`, with the file name without `.safetensors`. A wildcard is added after a comma. The value of the two lists is always their label and does nothing in a run.
* The Inspire Pack's `Make Basic Pipe (Inspire)` makes a `BASIC_PIPE` from a checkpoint and two wildcard prompts in one node.
* `FaceDetailer` returns a `detailer_pipe` as well. It holds the model, prompts, wildcard, detectors and hook the node was given, without a refiner, so the next pass can be a `FaceDetailer (pipe)`. See [Detailers](detailers.md).

[![ToBasicPipe for KSampler (pipe), BasicPipe -> DetailerPipe and ToDetailerPipe for two FaceDetailer (pipe) nodes](../workflow/pipes-make.png)](../workflow/pipes-make.png)

* `ToBasicPipe` holds the checkpoint and the scene prompt. `KSampler (pipe)` makes a photo of a red-haired woman in a cafe from it, at 512x768, and passes the pipe on.
* `BasicPipe -> DetailerPipe` adds the face detector to that pipe. The upper `FaceDetailer (pipe)` redraws her face with the scene prompt.
* `ToDetailerPipe` takes the model, CLIP and VAE of the checkpoint, a face prompt of its own with bright red lipstick, the negative and the face detector. The lower `FaceDetailer (pipe)` redraws the same face with it: the same woman, with red lipstick.
* The `cropped_refined` previews on the right show each redrawn face larger.
* The model is `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`, with 28 steps of `dpmpp_2m_sde` and `karras`. The detailers redraw at `denoise` 0.5.


## Read a pipe

* `FromBasicPipe` returns the five entries of a basic pipe.
* `FromDetailerPipe` returns `model`, `clip`, `vae`, `positive`, `negative`, `bbox_detector`, `sam_model_opt`, `segm_detector_opt` and `detailer_hook`.
* `FromBasicPipe_v2` and `FromDetailerPipe_v2` return the pipe itself first, then the same entries. Use them to take one entry out and pass the pipe on, for example to `Edit BasicPipe`, without a second link from where the pipe was made.
* None of these nodes returns the `wildcard`. Pass the pipe itself on to keep it.
* An entry that was not given comes out empty, such as `sam_model_opt` of a pipe made without a SAM model.

[![FromBasicPipe for ComfyUI's KSampler, FromBasicPipe_v2 for a second pass at 1.5x](../workflow/pipes-read-basic-pipe.png)](../workflow/pipes-read-basic-pipe.png)

* `ToBasicPipe` holds the checkpoint and the prompt of an old fisherman on a wooden pier.
* `FromBasicPipe` gives the model and the two prompts to ComfyUI's `KSampler` and the VAE to `VAE Decode`: the first pass at 512x768.
* `Upscale Image By` makes the picture 1.5 times as large. `FromBasicPipe_v2` gives the VAE of the same pipe to `VAE Encode`, and passes the pipe on to `KSampler (pipe)`, which samples the larger picture again at `denoise` 0.5.
* The second pass is 768x1152, with sharper detail in the face, the beard and the boats.

[![FromDetailerPipe_v2 for KSampler and FaceDetailer (pipe), FromDetailerPipe for Simple Detector (SEGS)](../workflow/pipes-read-detailer-pipe.png)](../workflow/pipes-read-detailer-pipe.png)

* `ToDetailerPipe` holds the checkpoint, the prompts, the face detector and the SAM model.
* `FromDetailerPipe_v2` gives the model and the prompts to ComfyUI's `KSampler` and the VAE to `VAE Decode`: a photo of a young man with curly hair on a city street at dusk. It passes the detailer pipe on to `FaceDetailer (pipe)`, which redraws his face.
* `FromDetailerPipe` gives the face detector and the SAM model of the same pipe to `Simple Detector (SEGS)`, which finds the face in the picture before the detailer. `SEGSPreview` shows it, dim outside the SAM mask. `cropped_refined` shows the face after the detailer.


## Edit a pipe

* `Edit BasicPipe` takes a `basic_pipe` and five optional inputs. Each connected input replaces that entry. The other entries stay as they are.
* `Edit DetailerPipe` does the same for a detailer pipe, with the optional inputs `model`, `clip`, `vae`, `positive`, `negative`, `bbox_detector`, `sam_model`, `segm_detector` and `detailer_hook`.
  * A `wildcard` text replaces the wildcard of the pipe. An empty text keeps it, so this node cannot clear a wildcard.
  * No entry can be removed: an input left unconnected keeps the entry. To drop the SAM model or the hook from a pipe, make a new pipe.
  * The refiner entries pass through unchanged. `Edit DetailerPipe (SDXL)` changes them.

[![FromBasicPipe_v2, a canny ControlNet and Edit BasicPipe](../workflow/pipes-edit-basic-pipe.png)](../workflow/pipes-edit-basic-pipe.png)

* `FromBasicPipe_v2` takes the two prompts and the VAE out of the pipe of `ToBasicPipe`. `Apply ControlNet` adds the edges that `Canny` finds in [sam-two-people.png](../images/sam-two-people.png) to both prompts, with the ControlNet `control_v11p_sd15_canny_fp16.safetensors`.
* `Edit BasicPipe` puts the two new prompts into the pipe. The model, CLIP and VAE stay as they are.
* `KSampler (pipe)` samples with the edited pipe at 1024x576. The prompt asks for a man and a woman in knitted sweaters on a snowy path in a park. The edges keep the two people where they stand in the photo, with the same outlines.

[![A detailer pipe through two FaceDetailer (pipe) passes](../workflow/pipes-detailer-pipe.png)](../workflow/pipes-detailer-pipe.png)

* `BasicPipe -> DetailerPipe` adds the face detector, the SAM model and a `wildcard` to a basic pipe. The wildcard holds one prompt for each face, from left to right (`[ASC]` and `[SEP]`): a man in his thirties with stubble, and a young woman with a ponytail.
* The first `FaceDetailer (pipe)` finds the faces in [sam-two-people.png](../images/sam-two-people.png) and redraws each one with its prompt, at `denoise` 0.4. It returns the pipe unchanged.
* `Edit DetailerPipe` replaces the wildcard of that pipe with the same two prompts and "with a big smile". Every other entry stays.
* The second `FaceDetailer (pipe)` finds the faces again in the picture of the first pass and redraws them with the new wildcard, at `denoise` 0.5: the same two people, smiling.


## Convert between pipes

* `DetailerPipe -> BasicPipe` (`DetailerPipeToBasicPipe`) returns two basic pipes.
  * `base_basic_pipe`: the five base entries.
  * `refiner_basic_pipe`: `refiner_model`, `refiner_clip`, the `vae` of the pipe, `refiner_positive` and `refiner_negative`. For a detailer pipe without a refiner it holds only the VAE. A sampler cannot run with it, and a detailer that gets it at `refiner_basic_pipe_opt` runs without a refiner.
* `Any PIPE -> BasicPipe` (`AnyPipeToBasic`) takes a value of any type and returns its first five entries as a basic pipe.
  * A `DETAILER_PIPE` starts with these five, so for one it gives the same as `base_basic_pipe`.
  * It is meant for the pipes of other extensions that start with `model`, `clip`, `vae`, `positive` and `negative`, in this order. The node does not check this.

[![DetailerPipe -> BasicPipe and Any PIPE -> BasicPipe for two KSampler (pipe) passes](../workflow/pipes-convert.png)](../workflow/pipes-convert.png)

* `ToDetailerPipe` holds the checkpoint, the prompts and the face detector.
* `DetailerPipe -> BasicPipe` gives its `base_basic_pipe` to the first `KSampler (pipe)`: a woman in a white summer dress in a lavender field, at 512x768. Its `refiner_basic_pipe` is not connected: this pipe has no refiner.
* `Upscale Latent By` makes the latent 1.5 times as large. `Any PIPE -> BasicPipe` gives the first five entries of the same detailer pipe to the second `KSampler (pipe)`, which samples the larger latent again at `denoise` 0.55: 768x1152.


## SDXL refiner

These nodes fill the four refiner entries of a detailer pipe, or read and change them.

* `ToDetailerPipeSDXL` is `ToDetailerPipe` with four more required inputs: `refiner_model`, `refiner_clip`, `refiner_positive` and `refiner_negative`.
* `BasicPipe -> DetailerPipe (SDXL)` (`BasicPipeToDetailerPipeSDXL`) takes a `base_basic_pipe` and a `refiner_basic_pipe`. The VAE of the refiner pipe is dropped: the detailer pipe keeps the VAE of the base pipe.
* `FromDetailer (SDXL/pipe)` (`FromDetailerPipeSDXL`) returns what `FromDetailerPipe_v2` returns, then the four refiner entries.
* `Edit DetailerPipe (SDXL)` (`EditDetailerPipeSDXL`) is `Edit DetailerPipe` with four optional refiner inputs.
* A detailer runs the refiner for the last part of its steps, set by its `refiner_ratio`, and only when all four refiner entries are set. Otherwise the base model takes all steps. See [Detailers](detailers.md).
* The detailers that take a `BASIC_PIPE` get the refiner from a second basic pipe at `refiner_basic_pipe_opt`. They do not use its VAE.

[![ToDetailerPipeSDXL, FromDetailer (SDXL/pipe) and Edit DetailerPipe (SDXL) with FaceDetailer (pipe)](../workflow/pipes-sdxl.png)](../workflow/pipes-sdxl.png)

* `ToDetailerPipeSDXL` holds `juggernautXL_juggernautX` (an SDXL fine-tune) with its prompts, `sd_xl_refiner_1.0` with prompts of its own from `CLIPTextEncodeSDXLRefiner`, and the face detector.
* `FromDetailer (SDXL/pipe)` gives the base model and its prompts to ComfyUI's `KSampler`: a woman in a yellow raincoat on a city street in the rain, at 832x1216. It also gives the CLIP of the base model and the CLIP of the refiner to two face prompts, and passes the pipe on.
* `Edit DetailerPipe (SDXL)` puts the face prompt into `positive` and the refiner's face prompt into `refiner_positive`. The other entries stay.
* `FaceDetailer (pipe)` redraws the face at `refiner_ratio` 0.3, so the refiner samples the last 30% of the steps. Both prompts ask for a wide smile: the same woman, smiling.
* The workflow [sdxl-detailer.png](../workflow/sdxl-detailer.png) builds a detailer pipe with `BasicPipe -> DetailerPipe (SDXL)` from the basic pipe of `juggernautXL_juggernautX` (an SDXL fine-tune), a basic pipe of `sd_xl_refiner_1.0` with two prompts of its own, and the face detector. `FaceDetailer (pipe)` details the face with it at `refiner_ratio` 0.3, so the refiner samples the last 30% of the steps. It needs both checkpoints. See [Detailers](detailers.md#sdxl-with-a-refiner).


## Samplers that take a basic pipe

* `KSampler (pipe)` (`ImpactKSamplerBasicPipe`) has the widgets of ComfyUI's `KSampler`, with `basic_pipe` in place of the model and the two prompts.
* `KSampler (Advanced/pipe)` (`ImpactKSamplerAdvancedBasicPipe`) has those of `KSampler (Advanced)`: `add_noise`, `noise_seed`, `start_at_step`, `end_at_step` and `return_with_leftover_noise`.
* Both return the pipe unchanged as `BASIC_PIPE`, the `LATENT`, and the `VAE` of the pipe.
* The `scheduler` list has the schedulers of ComfyUI and those of the pack: `AYS SDXL`, `AYS SD1`, `AYS SVD`, `GITS[coeff=1.2]`, `LTXV[default]`, `OSS FLUX`, `OSS Wan` and `OSS Chroma`.
* A function at `scheduler_func_opt`, such as the one of `GITSScheduler Func Provider` or of [SIGMAS Scheduler Func Provider](detailers.md#sigmas-scheduler-func-provider), replaces the `scheduler`.
* When the `scheduler` is linked from a node that gives ComfyUI's schedulers, put [`Impact Scheduler Adapter`](upscale.md#impact-scheduler-adapter) in between. Its `extra_scheduler` can select one of the pack's schedulers instead.

[![Two KSampler (Advanced/pipe) nodes: the base model for 24 steps, the refiner for the last 6](../workflow/pipes-ksampler-advanced.png)](../workflow/pipes-ksampler-advanced.png)

* Two `ToBasicPipe` nodes hold `juggernautXL_juggernautX` and `sd_xl_refiner_1.0`, each with its prompts of a wooden cabin by a lake in autumn.
* The first `KSampler (Advanced/pipe)` samples steps 0 to 24 of 30 with the base model and returns the latent with its leftover noise (`return_with_leftover_noise` enabled).
* The second takes that latent and samples steps 24 to 30 with the refiner, without adding noise (`add_noise` disabled).
* The upper preview decodes the latent after step 24: the cabin, the lake and the mountains are there, with noise in every surface. The lower preview is the result after step 30, with the noise gone.

### Negative Cond Placeholder

* `Negative Cond Placeholder` (`ImpactNegativeConditioningPlaceholder`) stands for the negative of a model that uses none, such as FLUX.1. It has no inputs.
* Connect it to the `negative` of `ToBasicPipe`, or of a detailer. The samplers and detailers of the pack then sample without a negative, and `cfg` sets the `guidance` of the positive instead of a CFG scale.
* ComfyUI's `KSampler` cannot use it and stops with `IndexError: string index out of range`.

[![FLUX.1 through KSampler (pipe), with Negative Cond Placeholder as the negative of the pipe](../workflow/flux-impact-ksampler.png)](../workflow/flux-impact-ksampler.png)

* The placeholder is the negative of the pipe. The model is `flux1-dev-fp8.safetensors`, a FLUX.1 checkpoint with its text encoders and VAE.
* `KSampler (pipe)` samples 768x1200 with 20 steps of `euler` and `simple` at `cfg` 3.5. FLUX.1 takes it as its guidance; 3.5 is the default `guidance` of ComfyUI's `FluxGuidance`.
* The rabbit wears a blue cap with "FLUX IS GOOD" on it, a yellow jacket and red pants, and rides a cloud above a city street.


## Detailers that take a pipe

These nodes are explained in [Detailers](detailers.md).

* `FaceDetailer (pipe)` takes a `DETAILER_PIPE`. It finds the areas with the detectors of the pipe and details them with the model, prompts, wildcard and hook of the pipe. It returns the same pipe as `detailer_pipe`, for the next pass.
* `Detailer (SEGS/pipe)`, `DetailerDebug (SEGS/pipe)`, `Detailer For Video (SEGS/pipe)` and `MaskDetailer (pipe)` take a `BASIC_PIPE` and return it unchanged. `SEGSDetailer` and `SEGSDetailer For Video (SEGS/pipe)` take one too.
* `Simple Detector (SEGS/pipe)` takes a `DETAILER_PIPE` and uses only its `bbox_detector`, `sam_model_opt`, `segm_detector_opt` and `detailer_hook`. See [Detectors](detectors.md#simple-detector-segspipe).


## Other nodes that take a basic pipe

* `KSamplerProvider` and `TiledKSamplerProvider` make a sampler from a basic pipe for `TwoSamplersForMask` and `TwoSamplersForMask Upscaler Provider`. See [Sampler providers](#sampler-providers).
* `KSamplerAdvancedProvider` makes one for `RegionalPrompt`, `RegionalSampler`, `RegionalSamplerAdvanced` and `TwoAdvancedSamplersForMask`. See [Sampler providers](#sampler-providers) and [Regional Sampler](regional_sampler.md).
* `PixelKSampleUpscalerProviderPipe`, `PixelTiledKSampleUpscalerProviderPipe`, `TwoSamplersForMask Upscaler Provider (pipe)`, `Upscaler (SEGS/pipe)` and `Reencode Latent (pipe)` take a basic pipe as well. See [Iterative upscale](upscale.md).
* The Inspire Pack has more nodes that take a basic pipe, such as `KSampler [pipe] (inspire)` and `Regional Prompt Simple (Inspire)`.


## Sampler providers

A sampler provider holds a model, two prompts and sampler settings as one value. The node that takes it decides which part of the latent the sampler works on, and when.

* `KSamplerProvider` takes the widgets of `KSampler (pipe)` without the latent: `seed`, `steps`, `cfg`, `sampler_name`, `scheduler` and `denoise`, a `basic_pipe`, and `scheduler_func_opt`. It returns a `KSAMPLER`, which samples a whole run with these settings.
* `TiledKSamplerProvider` returns a `KSAMPLER` that samples in tiles of `tile_width` x `tile_height` pixels, so that a large latent needs less VRAM. `tiling_strategy` is `random`, `padded` or `simple`, as for the [tiled upscaler](upscale.md#pixeltiledksampleupscalerprovider-pixeltiledksampleupscalerproviderpipe). Its `scheduler` lists only the schedulers of ComfyUI, and it has no `scheduler_func_opt`.
* `KSamplerAdvancedProvider` takes `cfg`, `sampler_name`, `scheduler`, `sigma_factor` and a `basic_pipe`, with `sampler_opt` and `scheduler_func_opt`. It returns a `KSAMPLER_ADVANCED`, which samples single steps: the node that takes it sets the seed, the steps and where in the schedule each step lies. See [Regional Sampler](regional_sampler.md).
* All three take the model and the two prompts of the pipe. Its CLIP and VAE are not used.
* The tiled sampler is part of the Impact Pack. The `ComfyUI_TiledKSampler` extension is not needed.

### Nodes that take a KSAMPLER

* `TwoSamplersForMask` samples `latent_image` with `base_sampler` where `mask` is below 1, and then with `mask_sampler` inside `mask`. Each sampler runs all its steps on its part, with its own `denoise`. It returns the latent without a noise mask. See [TwoSamplersForMask](TwoSamplers.md).
* `TwoSamplersForMask Upscaler Provider` and its pipe variant do the same in each step of an iterative upscale. See [Iterative upscale](upscale.md#twosamplersformask-upscaler-provider-twosamplersformask-upscaler-provider-pipe).

[![KSampler (pipe) makes a lake picture; TwoSamplersForMask with two KSamplerProvider samplers turns its meadow into wildflowers](../workflow/pipes-two-samplers.png)](../workflow/pipes-two-samplers.png)

* Two `ToBasicPipe` nodes hold the same model with two prompts: a grassy lakeshore with a calm blue lake, white clouds and a forest on the far shore, and yellow wildflowers in green grass.
* `KSampler (pipe)` makes the 768x512 picture from the pipe of the lake prompt.
* Each `KSamplerProvider` makes a sampler of one pipe: the base sampler at `denoise` 0.3, the mask sampler at `denoise` 0.7.
* `Mask Rect Area (Advanced)` gives the grass in the front of the picture, from y 352 down, as the mask. Its `blur_radius` 24 softens the border, which lies in the grass.
* `TwoSamplersForMask` samples the picture again: the sky, the forest and most of the lake stay, and the grass in front fills with yellow wildflowers. The two previews show the picture before and after.
* The model is `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`, with 28 steps of `dpmpp_2m_sde` and `karras`.

### Nodes that take a KSAMPLER_ADVANCED

These nodes sample one step at a time and switch between the samplers in every step, so the areas blend at their borders.

* `TwoAdvancedSamplersForMask` samples `samples` with `base_sampler` outside `mask` and with `mask_sampler` inside it, for `steps` steps with `seed` and `denoise`. `overlap_factor` widens the area of `mask_sampler` at its border, so that the two areas overlap. It is a `RegionalSampler` with one region. See [TwoAdvancedSamplersForMask](TwoAdvancedSamplers.md).
* `RegionalPrompt` pairs a `mask` with an `advanced_sampler` and returns them as `REGIONAL_PROMPTS`. `CombineRegionalPrompts` joins several of them.
  * `variation_seed` and `variation_strength` mix the noise of another seed into the starting noise inside the mask, by `linear` or `slerp` (`variation_method`). The default `variation_strength` 0 changes nothing.
* `RegionalSampler` samples `samples` with `base_sampler` outside all regions and with the sampler of each region inside its mask. Its widgets are explained in [Regional Sampler](regional_sampler.md#basic).
* `RegionalSamplerAdvanced` does the same with the widgets of `KSampler (Advanced)`: `add_noise`, `noise_seed`, `steps`, `start_at_step`, `end_at_step` and `return_with_leftover_noise`. It has no `denoise`, `seed_2nd` and `base_only_steps`. `overlap_factor`, `restore_latent` and the three `additional_` widgets work as on `RegionalSampler`.
