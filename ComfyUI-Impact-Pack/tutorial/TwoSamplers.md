# TwoSamplersForMask

`TwoSamplersForMask` samples a latent with two samplers: `base_sampler` outside a mask and `mask_sampler` inside it. Each sampler has its own prompts, model, seed, steps, cfg, sampler and denoise. Use it to sample one part of a picture with other settings than the rest, such as a low denoise on the whole picture and a high one on a part that should change.

* `latent_image`: the latent to sample. For an existing picture, encode it with `VAE Encode`.
* `base_sampler` and `mask_sampler`: a `KSAMPLER` each, from [KSamplerProvider](#ksamplerprovider) or [TiledKSamplerProvider](#tiledksamplerprovider).
* `mask`: the area of `mask_sampler`. It is scaled to the size of the latent.
* The node returns the sampled `LATENT`.

How it samples:

* First `base_sampler` samples the whole latent, all its steps, and keeps only the area outside the mask. Every pixel where the mask is below 1 counts as outside.
* Then `mask_sampler` samples the result, all its steps, and keeps only the area of the mask. Where the mask is between 0 and 1, its result is blended with the result of `base_sampler`.
* With an empty mask only `base_sampler` changes the picture.
* The mask area is sampled only after the base is finished. So the two areas are not sampled together, and from an empty latent the border between them can show. [TwoAdvancedSamplersForMask](TwoAdvancedSamplers.md) samples both areas in each step instead.
* Before V8.32, TwoSamplersForMask left its mask on the latent it was given. Another sampler that used the same latent, such as a second sampler on the same `Empty Latent Image`, then sampled under the inverse of that mask. Since V8.32 the node sets the mask on a copy, and the latent it is given stays as it was.

[![TwoSamplersForMask: the jeans become a yellow skirt, the rest of the picture stays](../workflow/TwoSamplersForMask.png)](../workflow/TwoSamplersForMask.png)

* `Load Image` loads [sitting-girl.png](../images/inputs/sitting-girl.png), an illustration of a girl in a pink t-shirt and blue jeans. Put it into `ComfyUI/input`. `VAE Encode` makes the latent.
* The checkpoint is `V07_v07.safetensors`, an SD1.5 model for semi-realistic illustrations. The input picture was made with it.
* `Mask Rect Area (Advanced)` covers her legs, with `blur_radius` 24 for a soft edge.
* `base_sampler` samples the whole picture with `denoise` 0.4 and the prompt of the picture. Her face, the t-shirt and the steps change little.
* `mask_sampler` samples the mask with `denoise` 1.0 and a prompt with `(yellow pencil skirt:1.2), bare legs`. The jeans become a yellow pencil skirt. The bag, partly inside the mask, turns paler.
* Both samplers take 25 steps with `dpmpp_2m_sde` and `karras`.
* `Upscale Image By` shows the result at twice its size. It is there only for the preview.
* The mask sampler sees the picture under the mask and the finished picture around it, as in inpainting. In a run with `denoise` 0.85 on the mask, the jeans became a skirt but kept their light blue: a new color needs a `denoise` close to 1.0.


## KSamplerProvider

`KSamplerProvider` makes a `KSAMPLER` from a `BASIC_PIPE`: a sampler that samples a latent in one go, as `KSampler` does.

* It takes the model and the two prompts of the pipe.
* `seed`, `steps`, `cfg`, `sampler_name`, `scheduler` and `denoise` work as in `KSampler`.
* `scheduler` also lists the extra schedulers of the pack: `AYS SDXL`, `AYS SD1`, `AYS SVD`, `GITS[coeff=1.2]`, `LTXV[default]`, `OSS FLUX`, `OSS Wan` and `OSS Chroma`.
* `scheduler_func_opt` takes a `SCHEDULER_FUNC`, such as the output of `GITSScheduler Func Provider`. Its noise schedule replaces `scheduler`.
* `TwoSamplersForMask` and `TwoSamplersForMask Upscaler Provider` take its output. The regional samplers and `TwoAdvancedSamplersForMask` take a `KSAMPLER_ADVANCED` from [KSamplerAdvancedProvider](regional_sampler.md#ksampleradvancedprovider) instead.

[![Two KSamplerProviders: the girl gets round glasses, the rest of the picture stays](../workflow/ksampler-provider.png)](../workflow/ksampler-provider.png)

* The picture is [sitting-girl.png](../images/inputs/sitting-girl.png) again, with `V07_v07.safetensors`. `Upscale Image By` takes it to 1024x1536 before `VAE Encode`, so that her face is about 200 pixels wide when the glasses are drawn.
* `Mask Rect Area (Advanced)` covers her eyes in the 1024x1536 picture, with `blur_radius` 16.
* The `KSamplerProvider` of `base_sampler` takes the pipe of `ToBasicPipe` and samples the whole picture with the prompt of the picture at `denoise` 0.35. It draws the detail that the enlarged picture lacks.
* The `KSamplerProvider` of `mask_sampler` takes the same pipe through `Edit BasicPipe`, whose prompt adds `(round glasses:1.3)`. It samples her eyes at `denoise` 0.65.
* She gets round glasses with pink frames. Her hair, the t-shirt, the jeans, the bag and the steps stay as they were.
* Both providers sample with 25 steps of `dpmpp_2m_sde` and `karras` at `cfg` 7. Two `Crop By Bounding Boxes` cut her face out of the enlarged picture and out of the result at full size, for the previews `Her face before` and `Her face after`.


## TiledKSamplerProvider

`TiledKSamplerProvider` makes a `KSAMPLER` that samples the latent in tiles. A large picture then needs less VRAM.

* It takes the model and the two prompts of its `BASIC_PIPE`, and has `seed`, `steps`, `cfg`, `sampler_name`, `scheduler` and `denoise` as `KSamplerProvider` has.
* `tile_width` and `tile_height` are the size of a tile in pixels, from 320 in steps of 64.
* `tiling_strategy`:
  * `random`: the grid of tiles moves by a random offset at every sampling step, so the borders of the tiles change from step to step.
  * `padded`: adds three grids moved by half a tile, and keeps the middle of each tile.
  * `simple`: one fixed grid.
* `scheduler` lists only the schedulers of ComfyUI, and there is no `scheduler_func_opt`.
* Since V8.33 the tiled sampler is included in the Impact Pack. The `ComfyUI_TiledKSampler` extension is not needed.
* Each tile is sampled with the whole prompt, so keep its `denoise` low.

[![A TiledKSamplerProvider as the base_sampler of an upscale: the woman stays, the trees around her bloom](../workflow/two-samplers-upscaler-provider.png)](../workflow/two-samplers-upscaler-provider.png)

* `Iterative Upscale (Image)` applies a `TwoSamplersForMask Upscaler Provider` in 2 steps and takes the 512x768 picture [park-woman.png](../images/inputs/park-woman.png) to 1024x1536. Put the picture into `ComfyUI/input`.
* Its `base_sampler` is a `TiledKSamplerProvider` with the prompt of the picture, `denoise` 0.3 and tiles of 512x512 with `tiling_strategy` `random`. It samples the woman and the lawn: she keeps her face, her hair and her white dress with its lace hem, and gets sharper.
* Its `mask_sampler` is a `KSamplerProvider` with a spring prompt at `denoise` 0.7. The mask is the trees and the sky around her, above the lawn, so the trees bloom with pink cherry blossoms.
* [Advanced Iterative Upscale](TwoSamplersUpscale.md) explains how the mask is made, and [Iterative upscale](upscale.md#twosamplersformask-upscaler-provider-twosamplersformask-upscaler-provider-pipe) the rest of the workflow.
