# Iterative upscale

The iterative upscale nodes enlarge a picture in several steps and sample it again after each step. Use them to take a sampled latent or an existing picture to a larger size and sample it there, rather than only resizing it. [Extreme Highresolution Upscale](extreme-upscale.md) shows a larger setup for very high resolutions.

The page also covers `Upscaler (SEGS)`, which enlarges a picture once and samples only the areas of a `SEGS` again, `Make Tile SEGS`, which makes such areas in tiles, and two helpers for latents, `Latent Scale (on Pixel Space)` and `Reencode Latent`.

## How the parts fit

* An upscaler provider makes an `UPSCALER`. It holds what one step does: how to resize the picture, the VAE, the model, the prompts and the sampler settings.
* `Iterative Upscale (Latent/on Pixel Space)` and `Iterative Upscale (Image)` divide the `upscale_factor` into `steps` and apply the `UPSCALER` once in each step.
* In each step the upscaler decodes the latent, resizes the picture to the size of that step, encodes it again and samples it.
* A `PK_HOOK` on the `pk_hook_opt` of the provider changes the settings from step to step, such as a denoise that goes down. See [Hooks (PK_HOOK)](#hooks-pk_hook).
* The examples under [Iterative Upscale](#iterative-upscale-latenton-pixel-space-iterative-upscale-image) show both nodes.

## Iterative Upscale (Latent/on Pixel Space), Iterative Upscale (Image)

[![A plain resize and Iterative Upscale (Latent/on Pixel Space), with a cut of the same place from each](../workflow/iterative-upscale.png)](../workflow/iterative-upscale.png)

* `ToBasicPipe` puts the checkpoint and the two prompts into one `BASIC_PIPE`. `KSampler (pipe)` makes a 768x512 photo of two women in yellow blazers on a city street with the SD1.5 checkpoint `epicrealism_naturalSinRC1VAE.safetensors`, 25 steps of `dpmpp_2m_sde` and `karras`.
* `Upscale Image By` only resizes the picture to 1536x1024.
* `Iterative Upscale (Latent/on Pixel Space)` takes the latent of `KSampler (pipe)` to 1536x1024 in 2 steps: 1.5 times, then 2 times. `PixelKSampleUpscalerProviderPipe` takes the same pipe and samples each step with 25 sampling steps at `denoise` 0.25.
* The preview `Iterative Upscale: 1536x1024` shows the result. The two women and the man behind them are the people of the 768x512 picture.
* Two `Crop By Bounding Boxes` nodes cut the same 256x256 area, the face of the woman on the right, out of both pictures and enlarge it 2 times. Each cut has its own preview.
  * Resized only, the eyes, the lashes and the hair are soft.
  * After `Iterative Upscale`, the lashes, the irises and the single hairs are sharp. They were sampled at 1536x1024.
* A higher `denoise` adds more detail but repaints more. At 0.5 the picture is drawn again, as the example of [the plain providers](#pixelksampleupscalerprovider-pixelksampleupscalerproviderpipe) shows. Keep it low when the people must stay who they are, or use a tile ControlNet.

* `Iterative Upscale (Latent/on Pixel Space)` (`IterativeLatentUpscale`) takes a `LATENT`. It returns the upscaled `latent` and the `vae` of the upscaler, for the `VAE Decode` after it.
* `Iterative Upscale (Image)` (`IterativeImageUpscale`) takes an `IMAGE`. It encodes it with its `vae`, runs the same steps, and decodes the result with the same `vae`.
  * With a tiled provider it encodes and decodes in tiles.
* `upscale_factor` is the final size as a multiple of the input. `steps` is the number of steps, and the upscaler samples once in each.
* `step_mode` sets the size of each step:
  * `simple`: each step adds the same amount to the scale. 2 times in 4 steps gives 1.25, 1.5, 1.75 and 2.
  * `geometric`: each step multiplies the scale by the same factor. 2 times in 4 steps gives 1.19, 1.41, 1.68 and 2.
  * With `simple` the first steps enlarge the picture by a larger ratio than the last ones. With `geometric` every step enlarges it by the same ratio.
* `vae_compression` is the number of pixels that one latent cell covers, 8 for SD1.5 and SDXL. The node computes the size of each step from it, so a wrong value gives a wrong size.
* `temp_prefix`: when it is not empty, the picture at the start of each step is saved in the temp folder of ComfyUI under this prefix.
* While the node runs, a badge above its title shows the step and the scale, such as `1/2 steps | x1.25` and then `Final step | x1.50`.
* A noise mask on the input latent is given to every step. `PixelKSampleUpscalerProvider` and its pipe variant then sample only inside the mask. The TwoSamplersForMask providers do not use it: they give their samplers masks of their own. The tiled providers do not use it either. This is a defect.

[![Iterative Upscale (Image) on a picture from Load Image, with a cut of the same place from a plain resize](../workflow/iterative-upscale-image.png)](../workflow/iterative-upscale-image.png)

* `Load Image` loads [stone-cottage.png](../images/inputs/stone-cottage.png), a 768x512 photo of an old stone cottage with a red door by a mountain lake. Put it into `ComfyUI/input`.
* `Iterative Upscale (Image)` takes the picture itself, so it needs no `VAE Encode` before it and no `VAE Decode` after it. It takes it to 1536x1024 in 2 steps.
* `PixelKSampleUpscalerProvider` takes the model and the VAE of `Load Checkpoint` and the two prompts. It samples each step with 25 steps of `dpmpp_2m_sde` and `karras` at `denoise` 0.35. `4x-UltraSharp.pth` at `upscale_model_opt` enlarges the picture in each step.
* Two `Crop By Bounding Boxes` nodes cut the same 384x384 area, the door, out of the plain resize and the result. Each cut has its own preview.
  * Resized only, the stones, the door and the window are soft.
  * After `Iterative Upscale (Image)`, the joints of the stones, the panels of the door and the window frames are sharp. The cottage keeps its build, its red door and its flowers.

## Upscaler providers

All providers take `scale_method`, the method that resizes the picture in each step, and `upscale_model_opt`.

* `upscale_model_opt` takes a model from `Load Upscale Model`. In each step the model enlarges the picture until it is at least as wide as the size of the step, and `scale_method` then brings it down to that size. Without a model, `scale_method` resizes the picture directly.
* The model runs in every step, also in a step that enlarges the picture only 1.25 times. A 4x model in a run of 4 steps runs 4 times.

### PixelKSampleUpscalerProvider, PixelKSampleUpscalerProviderPipe

* The plain upscaler. It samples each step like a KSampler, with `seed`, `steps`, `cfg`, `sampler_name`, `scheduler` and `denoise`.
* `denoise` is the strength of the sampling in each step. The default 1.0 starts each step at the full noise level, as a KSampler does for a new picture. For an upscale, use a lower value, such as the 0.25 of the example.
* `use_tiled_vae` decodes and encodes the picture of each step in tiles of `tile_size`.
* `scheduler` also lists the extra schedulers of the pack: `AYS SDXL`, `AYS SD1`, `AYS SVD`, `GITS[coeff=1.2]`, `LTXV[default]`, `OSS FLUX`, `OSS Wan` and `OSS Chroma`.
* `scheduler_func_opt` takes a `SCHEDULER_FUNC`, such as the output of `GITSScheduler Func Provider`. Its noise schedule replaces `scheduler`.
* `PixelKSampleUpscalerProviderPipe` takes the model, the VAE and both prompts from a `BASIC_PIPE`. Only the pipe variant has `tile_cnet_opt` and `tile_cnet_strength`.
* `tile_cnet_opt` takes a tile ControlNet. In each step the enlarged picture goes through the `TilePreprocessor` node of [comfyui_controlnet_aux](https://github.com/Fannovel16/comfyui_controlnet_aux), and the ControlNet is applied with the result at `tile_cnet_strength`. That pack must be installed for this input. With a batch of more than one picture the ControlNet is left out and a warning is printed.
* The tile ControlNet holds each step to the picture it starts from, so a step can sample at a higher `denoise` without changing what the picture shows. [Extreme Highresolution Upscale](extreme-upscale.md) uses it in both of its stages.

[![PixelKSampleUpscalerProvider without a ControlNet and PixelKSampleUpscalerProviderPipe with the tile ControlNet, both at denoise 0.5](../workflow/pixel-ksample-upscaler-provider.png)](../workflow/pixel-ksample-upscaler-provider.png)

* Two `Iterative Upscale (Latent/on Pixel Space)` nodes take the 768x512 street picture of the first example to 1536x1024 in 2 steps. Both providers sample each step with 25 steps of `dpmpp_2m_sde` and `karras` at `denoise` 0.5.
* `PixelKSampleUpscalerProvider` takes the model, the VAE and the prompts from `FromBasicPipe`. Without a ControlNet, `denoise` 0.5 draws the picture again: the two women stand larger in the frame, the blouse of the woman on the left loses its buttons, and the people behind them change.
* `PixelKSampleUpscalerProviderPipe` takes the pipe of `KSampler (pipe)` and the tile ControlNet `SD1.5/control_v11f1e_sd15_tile_fp16.safetensors` at `tile_cnet_strength` 1.0. At the same `denoise`, the result is the picture of the 768x512 step, with sharp faces, hair and blazers.

### PixelTiledKSampleUpscalerProvider, PixelTiledKSampleUpscalerProviderPipe

* Samples the latent of each step in tiles of `tile_width` x `tile_height` pixels, so that a large picture needs less VRAM. The decode and the encode of each step also work in tiles, of the larger of the two sizes.
* Since V8.33 the tiled sampler is included in the Impact Pack. The `ComfyUI_TiledKSampler` extension is not needed.
* `tiling_strategy`:
  * `random`: the grid of tiles moves by a random offset at every sampling step, so the borders of the tiles change from step to step.
  * `padded`: adds grids moved by half a tile and blends the tiles with masks.
  * `simple`: one fixed grid.
* `scheduler` lists only the schedulers of ComfyUI, and there is no `scheduler_func_opt`.
* `tile_cnet_opt` and `tile_cnet_strength` work as for `PixelKSampleUpscalerProviderPipe`.
* `overlap` (only on `PixelTiledKSampleUpscalerProvider`) is the overlap of the VAE tiles where `Iterative Upscale (Image)` encodes its input. The tiles of the steps overlap by 64, whatever the value. This is a defect.
* `PixelTiledKSampleUpscalerProviderPipe` takes the model, the VAE and both prompts from a `BASIC_PIPE`.
* Each tile is sampled with the whole prompt, so at a high `denoise` a tile can paint the subject of the prompt again. Keep the `denoise` low, about 0.35. In a run at 0.55, tiles of the sky painted small houses, also with the tile ControlNet at `tile_cnet_strength` 1.0.
* Every hook works on the tiled providers. A `DenoiseScheduleHookProvider` lets the first, small step sample at the `denoise` of the provider and takes the larger steps down to `target_denoise`. In a run from 512x512 to 1536x1536 in 3 steps at `denoise` 0.45, each step painted more cabins into the picture. With `target_denoise` 0.15 the steps sampled at 0.45, 0.3 and 0.15, and the two larger steps kept the picture of the first.

[![The two tiled providers take the cottage to 2304x1536 in tiles of 512](../workflow/pixel-tiled-upscaler-provider.png)](../workflow/pixel-tiled-upscaler-provider.png)

* `VAE Encode` makes the latent of [stone-cottage.png](../images/inputs/stone-cottage.png). Two `Iterative Upscale (Latent/on Pixel Space)` nodes take it 3 times larger, to 2304x1536, in 2 steps.
* Both providers sample in tiles of 512x512 with `tiling_strategy` `random`, 25 steps of `dpmpp_2m_sde` and `karras` at `denoise` 0.35, and enlarge each step with `4x-UltraSharp.pth`.
* `PixelTiledKSampleUpscalerProvider` takes the model, the VAE and the prompts from `FromBasicPipe_v2`. `PixelTiledKSampleUpscalerProviderPipe` takes the `BASIC_PIPE` that `FromBasicPipe_v2` passes on, and here also the tile ControlNet `SD1.5/control_v11f1e_sd15_tile_fp16.safetensors`.
* Both results are the cottage of the 768x512 picture at 2304x1536. The cuts of the door show sharp stones, door panels and flowers in both. At this low denoise the ControlNet changes little.

### TwoSamplersForMask Upscaler Provider, TwoSamplersForMask Upscaler Provider (pipe)

* `TwoSamplersForMask Upscaler Provider` samples the area of `mask` with `mask_sampler` and the rest with `base_sampler`, in each step. Both are `KSAMPLER`s from `KSamplerProvider` or `TiledKSamplerProvider`. [Advanced Iterative Upscale](TwoSamplersUpscale.md) has a workflow and explains `full_sample_schedule`.
* The mask is resized to the size of each step. The base sampler samples first, everywhere the mask is below 1.0, and the mask sampler then samples the mask.
* In a step that `full_sample_schedule` selects, the whole picture is sampled with `base_sampler`, and then again with `full_sampler_opt`, or with `base_sampler` when `full_sampler_opt` is not connected.
* `pk_hook_base_opt`, `pk_hook_mask_opt` and `pk_hook_full_opt` are the hooks of the three samplers.
* `TwoSamplersForMask Upscaler Provider (pipe)` (`TwoSamplersForMaskUpscalerProviderPipe`) takes only the VAE from its `BASIC_PIPE`. The model and the prompts come with the samplers.

[![TwoSamplersForMask Upscaler Provider: the woman stays, the trees around her bloom](../workflow/two-samplers-upscaler-provider.png)](../workflow/two-samplers-upscaler-provider.png)

* `Load Image` loads [park-woman.png](../images/inputs/park-woman.png), a 512x768 photo of a woman in a white summer dress on the lawn of a park. Put it into `ComfyUI/input`. `Iterative Upscale (Image)` takes it to 1024x1536 in 2 steps.
* `Simple Detector (SEGS)` with SAM finds the woman, `Invert Mask` turns her outline into the area around her, and `Pixelwise(MASK & MASK)` keeps the part of it that `Mask Rect Area (Advanced)` covers above the lawn: the trees and the sky.
* `base_sampler` is a `TiledKSamplerProvider` with the prompt of the picture at `denoise` 0.3, in tiles of 512x512. It samples the woman and the lawn: she keeps her face, her hair and her dress, and gets sharper.
* `mask_sampler` is a `KSamplerProvider` whose pipe `Edit BasicPipe` gives a spring prompt. At `denoise` 0.7 the trees bloom with pink cherry blossoms.
* `TwoSamplersForMask Upscaler Provider` takes its `vae` from `FromBasicPipe_v2`. All samplers use the checkpoint `epicrealism_naturalSinRC1VAE.safetensors` with 25 steps of `dpmpp_2m_sde` and `karras`.

[![TwoSamplersForMask Upscaler Provider (pipe): the trees around the same woman turn to autumn](../workflow/TwoSamplersUpscale-workflow.png)](../workflow/TwoSamplersUpscale-workflow.png)

* `TwoSamplersForMask Upscaler Provider (pipe)` takes its VAE from the `BASIC_PIPE` of `ToBasicPipe`, with the same picture and mask. Its two `KSamplerProvider`s turn the trees to autumn at `denoise` 0.7 and keep the woman at 0.25. [Advanced Iterative Upscale](TwoSamplersUpscale.md) explains this workflow.

## Hooks (PK_HOOK)

A hook goes into the `pk_hook_opt` of a provider and acts in every step of the iterative upscale.

### DenoiseScheduleHookProvider, CfgScheduleHookProvider, StepsScheduleHookProvider

* Each one moves one setting of the provider from its own value in the first step to the target in the last step, in equal parts. With 1 step, the target is used.
* `DenoiseScheduleHookProvider` changes `denoise` to `target_denoise`. In an upscale, a high denoise in the first steps adds new detail, and a low denoise in the last steps keeps the picture from changing further.
* `CfgScheduleHookProvider` changes `cfg` to `target_cfg`. The cfg of each step is cut to a whole number, the first step included: a provider cfg of 7.5 samples the first step with 7. This is a defect.
* `StepsScheduleHookProvider` changes the sampling `steps` to `target_steps`. Provider steps 10 and a target of 20 give 10, 15 and 20 in 3 steps.
* The three hooks work on every provider.
* [PK_HOOK](pk_hook.md) shows schedules of denoise and cfg together.
* `schedule_for_iteration` has one option, `simple`.

[![No hook, the denoise schedule, and the denoise schedule joined to the cfg schedule or to the steps schedule](../workflow/iterative-upscale-hooks.png)](../workflow/iterative-upscale-hooks.png)

* `VAE Encode` makes the latent of [stone-cottage.png](../images/inputs/stone-cottage.png), a 768x512 photo of an old stone cottage with a red door on the shore of a mountain lake. Put it into `ComfyUI/input`.
* Four `Iterative Upscale (Latent/on Pixel Space)` nodes take it 2 times larger, to 1536x1024, in 3 steps. Each `PixelKSampleUpscalerProviderPipe` samples with 25 sampling steps of `dpmpp_2m_sde` and `karras` at `denoise` 0.7 and `cfg` 6, with the checkpoint `epicrealism_naturalSinRC1VAE.safetensors`.
* Every branch samples the first step at `denoise` 0.7, which draws the cottage anew.
* Without a hook, the larger steps sample at 0.7 as well and draw the scene again: a long stone house with two dormers stands on a path beside the lake.
* With `DenoiseScheduleHookProvider` the steps sample at 0.7, 0.45 and 0.2. The large steps only add detail: the cottage stands on the stone edge of the lake, with its red door, red window frames and flowers.
* The third branch joins the denoise schedule and `CfgScheduleHookProvider` with a `PixelKSampleHookCombine`: cfg 6, 9 and 12. The cottage is the one of the second branch, and its stones and roof get a rougher, more detailed surface.
* The fourth branch joins the denoise schedule and `StepsScheduleHookProvider`: 25, 17 and 10 sampling steps. The picture is almost the one of the second branch, with fewer sampling steps in the last and largest step.

### NoiseInjectionHookProvider

* Adds noise to the latent of each step after it is encoded, before it is sampled. The provider then adds its own noise for `denoise` on top, so the step starts from a noisier latent than its `denoise` alone gives. A higher strength adds more noise.
* Since V9.5 the hook needs no other nodepack: the pack carries the noise code. Up to V9.4 it needs the [ComfyUI_Noise](https://github.com/BlenderNeko/ComfyUI_Noise) extension, and without it the run stops with `'BNK_NoisyLatentImage', 'BNK_InjectNoise' nodes are not installed.` The picture is the same either way.
* The first step uses `start_strength`. Each later step moves towards `end_strength` but does not reach it: from 2 to 1 in 2 steps gives 2, then 1.5. This is a defect. Both are 1.0 by default.
* `seed` is the seed of the noise in the first step. Each later step adds 2 to it. This is a defect: it was meant to add 1.
* `source` makes the noise on the `CPU` or the `GPU`.

[![The same upscale without and with NoiseInjectionHookProvider, with a cut of the same place from each](../workflow/noise-injection-hook.png)](../workflow/noise-injection-hook.png)

* `VAE Encode` makes the latent of [stone-cottage.png](../images/inputs/stone-cottage.png). Two `Iterative Upscale (Latent/on Pixel Space)` nodes take it to 1536x1024 in 2 steps.
* Both `PixelKSampleUpscalerProviderPipe` nodes sample each step with the same seed and 25 steps of `dpmpp_2m_sde` and `karras` at `denoise` 0.35.
* The second provider has a `NoiseInjectionHookProvider` with `start_strength` 1.0 and `end_strength` 0.5, so it adds noise of strength 1.0, then 0.75.
* Without the hook, the stones, the roof and the door are soft. With it, the joints of the stones, the roof tiles and the panels of the door are sharp, and the cottage keeps its build. The two cuts of the door show it.
* A higher strength adds more than the sampler can remove at this denoise. In runs with strength 2.0 the stones and the sky turned grainy, and with 4.0 the picture turned into colored specks.

### UnsamplerHookProvider

* Runs a sampler backwards on the latent of each step after it is encoded, which takes it back towards noise. The provider then samples the result. The step then repaints more of the picture than its `denoise` alone would.
* Its own `model`, `positive`, `negative`, `steps`, `cfg`, `sampler_name` and `scheduler` drive this reverse sampling. The Unsampler is part of the Impact Pack, so no other extension is needed.
* The reverse sampling stops at a step of `steps`, counted as in a forward schedule. A lower step goes further back towards noise.
* The first step stops at `start_end_at_step`. Each later step moves towards `end_end_at_step` but does not reach it: from 21 to 24 in 2 steps gives 21, then 22. This is a defect.
* `normalize` `enable` shifts and scales the result to a mean of 0 and a standard deviation of 1.

[![The Unsampler in an upscale, without and with the hook](../workflow/iterative-upscale-unsampler-steps.png)](../workflow/iterative-upscale-unsampler-steps.png)

* The same cottage picture is upscaled to 1536x1024 in 3 steps, each with a `PixelKSampleUpscalerProviderPipe` at `denoise` 0.6 and 25 sampling steps.
* At this denoise both branches draw the cottage anew. Without a hook, it stands on the shore by a path, with flower pots beside the door.
* With `UnsamplerHookProvider` the latent of each step is sampled back to step 12, 13 and 14 of 20 before the provider samples it. The steps repaint more of the picture: the cottage gets a second gable, and a red flowering bush grows beside it.
* The provider adds its own noise on top of the Unsampler. With a low `denoise` the step cannot remove both: in runs at `denoise` 0.35 with the Unsampler back to step 10 or 6 of 20, the result was colored noise. Keep the `denoise` of the provider at about 0.6, or stop the Unsampler at a later step.

### PixelKSampleHookCombine

* Joins two `PK_HOOK`s into one. At each point where hooks act, `hook1` runs first and `hook2` works on its result.
* For a third hook, connect the combine to `hook1` of a second `PixelKSampleHookCombine`.
* `DetailerHookCombine` is in the same menu, but it joins two `DETAILER_HOOK`s for the Detailers. See [Detailer hooks](detailer_hooks.md).

## Upscaler (SEGS)

`Upscaler (SEGS)` (`SEGSUpscaler`) and `Upscaler (SEGS/pipe)` (`SEGSUpscalerPipe`) enlarge the picture in one step and sample again only the areas of a `SEGS`.

* The whole picture is enlarged by `rescale_factor`, first with `upscale_model_opt` when it is connected, then with bicubic resampling. `resampling_method` has no effect. This is a defect. `supersample` `true` resizes to 8 times the size first and then down. `true` is the default, and at a large size this needs much memory and time.
* `rounding_modulus` has no effect. This is a defect. The new size is the old size times `rescale_factor`.
* The node scales the `SEGS` to the enlarged picture, so make them from the picture that you give it.
* The crop region of each SEG is then sampled again at its new size and pasted back through the mask of the SEG, blurred by `feather`. Each SEG uses `seed` plus its index.
* There is no `guide_size` as in the Detailers. A crop region of 300 pixels at `rescale_factor` 2 is sampled at 600 pixels. Choose SEGS whose crop regions, enlarged, suit the model.
* `inpaint_model` and `noise_mask_feather` work as in the [Detailers](detailers.md).
* `upscaler_hook_opt` takes the `UPSCALER_HOOK` output of `PreviewDetailerHookProvider`, which shows the picture on that node after each SEG is pasted. It fits only these two nodes.
* The pipe variant takes the model, the CLIP, the VAE and both prompts from a `BASIC_PIPE`.

[![Upscaler (SEGS) with tiles and with the face, and a plain resize, with a cut of the same place from each](../workflow/MakeTileSEGS_upscale.png)](../workflow/MakeTileSEGS_upscale.png)

* `KSampler (pipe)` makes an 832x1216 picture of a cyborg girl with metallic robotic arms and a white winter jacket, kneeling in a snow field at sunrise. The checkpoint is the SDXL model `juggernautXL_juggernautX.safetensors`, with 25 steps of `dpmpp_2m_sde` and `karras` at `cfg` 5.
* All three branches take this picture 2 times larger, to 1664x2432. `Upscale Image By` only resizes it.
* `Upscaler (SEGS)` gets tiles of 384 pixels from `Make Tile SEGS`, 768 pixels at the new size, so it samples the whole picture again. `FromBasicPipe_v2` gives it the model, the CLIP, the VAE and the prompts. It samples at `denoise` 0.35. The preview `Upscaler (SEGS), all tiles: 1664x2432` shows its result.
* `Upscaler (SEGS/pipe)` gets the face that `BBOX Detector (SEGS)` finds with `bbox/face_yolov8m.pt`, so it samples only the face again, at `denoise` 0.45.
* Both upscalers enlarge the picture with `4x-UltraSharp.pth` at `upscale_model_opt` and sample with 25 sampling steps and `supersample` `false`.
* Three `Crop By Bounding Boxes` nodes cut the same 440x440 area, the face of the girl, out of the three pictures. Each cut has its own preview.
  * Resized only, the face and the hair are soft.
  * With all tiles, the eyes, the lashes and the single hairs are sharp, and the jacket and the snow around her are sampled again as well.
  * With the face only, the face is as sharp, with freckles. The rest of the picture is what the upscale model made.
  * In both, the girl keeps her face, her hair and her jacket.

## Make Tile SEGS

`Make Tile SEGS` (`ImpactMakeTileSEGS`) cuts a picture into square tiles and returns them as `SEGS`, for `Upscaler (SEGS)` or a Detailer that samples a large picture tile by tile. The node is in the `ImpactPack/Util` menu. Up to V9.4 it is in `ImpactPack/__for_testing`.

* `bbox_size` is the size of a tile in pixels. When the picture is smaller, the tiles take the size of its shorter side.
* `min_overlap` is the least overlap of two tiles. The node spreads the tiles evenly over the picture, so they can overlap more. The tiles of the last column and row end at the edge of the picture.
* `crop_factor` sets the crop region of each tile, as for the detectors. The mask covers only the tile, and the crop region around it gives the sampler context.
* `mask_irregularity` above 0 gives the masks of the tiles irregular edges, so that the seams between the tiles are less straight. The tiles then grow and are fewer. An edge of a tile that lies on the edge of its crop region, as at the border of the picture, stays straight.
* `irregular_mask_mode`: `Reuse fast` and `Reuse quality` give all tiles the same edges, drawn at 128 and at 512 pixels. `All random fast` and `All random quality` give each tile edges of its own. Both draw at 512 pixels and give the same masks, so `All random fast` is not faster. This is a defect.
* `filter_out_segs_opt` takes SEGS to leave out, such as people. Their masks are cut out of the tiles, and a tile left without mask is dropped.
* `filter_in_segs_opt` takes SEGS to keep. The tiles cover only the area of these SEGS, and each mask is cut to them.
* `filter_segs_dilation` grows the masks of both filters before they are applied, by about half its value on each side. A negative value shrinks them.
* The SEGS carry no picture of their own. A node that shows them, such as `SEGSPreview`, needs the picture at its `fallback_image_opt`. The `segs` output of a Detailer carries the sampled crop of each tile, and `SEGSPreview` shows those without it.

[![Make Tile SEGS cuts an enlarged photo into 12 tiles, and Detailer (SEGS/pipe) refines it tile by tile](../workflow/make-tile-segs.png)](../workflow/make-tile-segs.png)

* `Load Image` loads [tulip-street.png](../images/inputs/tulip-street.png), a 768x512 photo of a young woman in a straw hat and a white blouse in an old town street with flowers in pots. Put it into `ComfyUI/input`.
* `Upscale Image (using Model)` enlarges it 4 times with `4x-UltraSharp.pth`, and `Upscale Image By` takes that down by half, to 1536x1024. This is the picture the tiles refine.
* `Make Tile SEGS` cuts it into 12 tiles of 512 pixels, 3 rows of 4, with `crop_factor` 1.5 and `min_overlap` 64. The node spreads them evenly, so the tiles of a row overlap by about 170 pixels and the rows by 256.
* `Detailer (SEGS/pipe)` samples the 768x768 crop region of each tile again and pastes the tile back through its mask, blurred by `feather` 10. `guide_size` 512 is the size of a tile, so each crop region is sampled at its own size. The sampling is 25 steps of `dpmpp_2m_sde` and `karras` at `cfg` 6 and `denoise` 0.35, with `epicrealism_naturalSinRC1VAE.safetensors`.
* The positive prompt, "photo, detailed, sharp focus, high quality", names no subject, since each tile holds another part of the picture.
* `SEGSPreview` takes the `segs` output of the Detailer and shows the 12 tiles as they were sampled, each dim outside its mask.
* Two `Crop By Bounding Boxes` nodes cut the same 384x384 area, the flower pots left of the woman, out of the picture before and the result. Each cut has its own preview.
  * Before, the flowers are smeared blobs of colour and the paving looks cracked.
  * After the tiles, the flowers have petals and leaves, the pots have rims, and the paving stones have joints and a curb.
* The tiles have straight edges (`mask_irregularity` 0), and no seam shows between them. Each tile starts from the picture as the tiles before it left it, and its paste is blurred.
* In the whole result the stones, the balconies and the flowers have detail, and the woman keeps her pose, her hat and her blouse. Her face comes out clearer.

[![Make Tile SEGS three times: straight edges, irregular edges that all tiles share, and irregular edges of their own](../workflow/make-tile-segs-irregularity.png)](../workflow/make-tile-segs-irregularity.png)

* The picture above shows what `mask_irregularity` does to the tiles. It samples nothing.
* `Upscale Image By` enlarges the same photo to 1536x1024, and three `Make Tile SEGS` nodes cut it into 6 tiles each, with `bbox_size` 640, `crop_factor` 1.3 and `min_overlap` 64.
* Each `SEGSPreview` has `min_alpha` 0, so it shows only the part of the picture inside the mask of each tile.
  * With `mask_irregularity` 0 every tile is a square with straight edges.
  * With `mask_irregularity` 0.7 and `Reuse fast` the edges are wavy, and every tile has the same waves.
  * With `mask_irregularity` 0.7 and `All random fast` every tile has waves of its own, and the tiles are larger.
* The edge of a tile at the border of the picture stays straight in all three.
* A Detailer pastes each tile through this mask, so with irregular edges the seams between the tiles are not straight lines.

[![Make Tile SEGS with the woman at filter_out_segs_opt: the street is refined, and the woman keeps every pixel](../workflow/make-tile-segs-people.png)](../workflow/make-tile-segs-people.png)

* The picture, the tiles and the Detailer are those of the example above. `SEGM Detector (SEGS)` finds the woman with `segm/person_yolov8m-seg.pt`, and her SEGS go to `filter_out_segs_opt` of `Make Tile SEGS`, with `filter_segs_dilation` 30.
* `SEGS to MASK (combined)` joins the masks of the tiles, and `Preview Mask` shows them: they cover the whole picture except the woman and a band of about 15 pixels around her.
* In the result the street, the houses and the flowers are refined as above, and not one pixel of the woman differs from the picture before.
* The cut of the same 384x384 area holds her face and the flowers beside her. Her face and her hat are the same in both cuts, and the flowers get petals and leaves.
* Keep `filter_segs_dilation` above twice the `feather` of the Detailer. The blur of the paste reaches as far as `feather`, so with a smaller dilation the outline of the people takes on a little of the refined street.
* Use this to refine the background around people who are already done, for example by a face Detailer. To refine the people with settings of their own, give the same SEGS to `filter_in_segs_opt` of a second `Make Tile SEGS` and run a second Detailer on its tiles.

## Latent Scale (on Pixel Space)

* `Latent Scale (on Pixel Space)` (`LatentPixelScale`) resizes a latent once through pixel space, without sampling: it decodes it, resizes the picture by `scale_factor` with `scale_method`, and encodes it again. A `scale_factor` below 1 makes it smaller.
* It returns the new `LATENT` and the resized `IMAGE`, so the picture needs no decode of its own.
* `upscale_model_opt` and `use_tiled_vae` work as for the providers. The VAE tiles are 512 pixels.
* Use it before a second `KSampler` at a low denoise. ComfyUI's `Upscale Latent By` resizes the latent itself, and the sampler then needs a high denoise to repair it.

[![Upscale Latent By and Latent Scale (on Pixel Space), each followed by a KSampler at denoise 0.25](../workflow/latent-pixel-scale.png)](../workflow/latent-pixel-scale.png)

* Both branches take the latent of the 768x512 street picture of the first workflow 1.5 times larger, to 1152x768, and sample it again with `KSampler (pipe)` at `denoise` 0.25, with 25 steps of `dpmpp_2m_sde` and `karras`.
* Two `Crop By Bounding Boxes` nodes cut the same 256x256 area, the face of the woman on the right, out of both results and enlarge it 2 times. Each cut has its own preview.
  * After `Upscale Latent By` the faces are broken: the eyes, the nose and the mouth show twice, shifted against each other. A denoise of 0.25 does not repair them.
  * After `Latent Scale (on Pixel Space)` the face is clean, and the people are the ones of the 768x512 picture.

## Reencode Latent, Reencode Latent (pipe)

* `Reencode Latent` decodes a latent with `input_vae` and encodes the picture with `output_vae`. Use it to give a latent to a model that has another VAE.
* `tile_mode` selects which side works in tiles of `tile_size`, with `overlap`: `None`, `Both`, `Decode(input) only` or `Encode(output) only`.
* `Reencode Latent (pipe)` (`ReencodeLatentPipe`) takes the two VAEs from `input_basic_pipe` and `output_basic_pipe`. It has no `tile_size` or `overlap`: its tiles are 512 pixels with an overlap of 64.
* A noise mask on the input latent is not kept. This is a defect.

[![An SDXL photo handed to an SD1.5 model of 3D animation and back to SDXL, through Reencode Latent (pipe) and Reencode Latent](../workflow/reencode-latent.png)](../workflow/reencode-latent.png)

* `KSampler (pipe)` makes an 832x1216 photo of an old fisherman on a pier with the SDXL checkpoint `juggernautXL_juggernautX.safetensors`, 30 steps of `dpmpp_2m_sde` and `karras` at `cfg` 5.
* `Reencode Latent (pipe)` decodes that latent with the VAE of the SDXL pipe and encodes it with the VAE of the SD1.5 pipe, whose checkpoint `realcartoonPixar_v8.safetensors` draws 3D animation. Its `KSampler (pipe)` samples it at `denoise` 0.6 with a prompt for a 3D animation render: the fisherman becomes an animated character, in the same pose and harbor.
* `Reencode Latent` hands the latent back. It decodes with the SD1.5 VAE from the `VAE` output of the SD1.5 `KSampler (pipe)` and encodes with the SDXL VAE from the first `KSampler (pipe)`.
* The last `KSampler (pipe)` samples it with Juggernaut XL at `denoise` 0.35. `Edit BasicPipe` gives the SDXL pipe the 3D animation prompt for this pass. The character keeps its look and gets the finer detail of an SDXL picture at its own size.
* The three previews show the photo, the SD1.5 pass and the last pass. A latent of one of these models decoded with the VAE of the other gives wrong colors and blotches, so each hand-over goes through a reencode.

## Impact Scheduler Adapter

* The `scheduler` of many Impact nodes, such as `PixelKSampleUpscalerProvider`, lists the extra schedulers of the pack as well as those of ComfyUI. A scheduler value made for the nodes of ComfyUI therefore does not connect to it directly.
* `Impact Scheduler Adapter` takes that value at its `scheduler` input and returns it in the type of the Impact nodes.
* With `extra_scheduler` set to anything other than `None`, it returns that extra scheduler instead.

[![Impact Scheduler Adapter with and without an extra scheduler](../workflow/impact-scheduler-adapter.png)](../workflow/impact-scheduler-adapter.png)

* A Primitive set to `karras` gives a scheduler value of the type of ComfyUI's own `scheduler` inputs. It goes into two adapters.
* With `extra_scheduler` `None` the adapter returns `karras`. With `AYS SD1` it returns `AYS SD1`. The previews show both values.
* Connect the output to the `scheduler` input of an Impact node, such as `PixelKSampleUpscalerProvider` or `KSamplerProvider`. The workflow does not sample, so it needs no model.
