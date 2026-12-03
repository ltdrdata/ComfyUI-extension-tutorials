## Advanced Iterative Upscale (TwoSamplersUpscaleProvider, KSampleProvider, TiledKSampleProvider)

* `TwoSamplersForMask Upscaler Provider` (`TwoSamplersForMaskUpscalerProvider`) and `TwoSamplersForMask Upscaler Provider (pipe)` (`TwoSamplersForMaskUpscalerProviderPipe`) make an `UPSCALER` for the [iterative upscale nodes](upscale.md). In each step it samples the area of a mask with one sampler and the rest of the picture with another, as [TwoSamplersForMask](TwoSamplers.md) does for one picture.
* Use it to give a part of the picture its own prompt, denoise or cfg while the picture grows.

[![TwoSamplersForMask Upscaler Provider (pipe) keeps the woman and turns the trees around her to autumn](../workflow/TwoSamplersUpscale-workflow.png)](../workflow/TwoSamplersUpscale-workflow.png)

* `Load Image` loads [park-woman.png](../images/inputs/park-woman.png), a 512x768 photo of a young woman in a white summer dress on the lawn of a park. Put it into `ComfyUI/input`. The checkpoint is the SD1.5 model `epicrealism_naturalSinRC1VAE.safetensors`.
* `Simple Detector (SEGS)` finds the woman with the bbox detector of `segm/person_yolov8m-seg.pt` and traces her outline with SAM (`sam_vit_b_01ec64.pth`). Its `post_dilation` 8 widens the outline a little. `SEGS to MASK (combined)` makes a mask of it, and `Invert Mask` turns it into the area around her.
* `Mask Rect Area (Advanced)` covers the picture down to the edge of the lawn, y 466, with `blur_radius` 16. `Pixelwise(MASK & MASK)` keeps what both masks cover: the trees and the sky around her.
* `mask_sampler` is a `KSamplerProvider` at `denoise` 0.7. `Edit BasicPipe` gives it an autumn prompt: a park in autumn, trees with orange and red leaves.
* `base_sampler` is a `KSamplerProvider` with the prompt of the picture at `denoise` 0.25. It samples the woman and the lawn: she keeps her face, her hair, her pose and her dress with its dark buttons, and gets sharper.
* `Iterative Upscale (Image)` takes the picture to 1024x1536 in 2 steps with this upscaler, and `full_sample_schedule` is `none`. `FromBasicPipe_v2` gives it the VAE of the pipe. Both samplers take 25 steps of `dpmpp_2m_sde` and `karras`.
* After the upscale, the trees around her are red, orange and yellow, and the lawn is still green.
* The mask leaves out the lawn because her legs reach the bottom of the picture: where a mask sampler at this denoise surrounds them, it tends to paint more legs, feet or a longer hem beside them.
* The base sampler samples every pixel whose mask value is not exactly 1.0, the soft edge of a blurred mask included, and the mask sampler then samples that edge again. Give the area that must stay to `base_sampler` at a low denoise, as here.

### The two samplers

* `base_sampler` and `mask_sampler` are `KSAMPLER`s. `KSamplerProvider` makes one that samples like a KSampler, and `TiledKSamplerProvider` makes one that samples in tiles. See [Sampler providers](pipes.md#sampler-providers).
* Each sampler takes the model and the prompts of its own `BASIC_PIPE`. The provider takes only the VAE from its own `basic_pipe`, or from `vae` on the variant without a pipe.
* In each step, the base sampler first samples everything where the mask is below 1.0. The mask sampler then samples the mask. The mask is resized to the size of each step.
* `pk_hook_base_opt` and `pk_hook_mask_opt` are hooks for the two samplers. See [Hooks (PK_HOOK)](upscale.md#hooks-pk_hook).
* A hook that works on the whole latent before the samplers, such as `UnsamplerHookProvider`, acts from `pk_hook_base_opt`. Up to V9.4, with `upscale_model_opt` connected, it acts from `pk_hook_mask_opt` instead, and one at `pk_hook_base_opt` does nothing.
* Since V8.33 the tiled sampler is included in the Impact Pack. The `ComfyUI_TiledKSampler` extension does not need to be installed, and a tiled sampler as the base sampler works on current ComfyUI again.
* A `TiledKSamplerProvider` samples each tile with the whole prompt, so at a high denoise a tile can paint the subject of the prompt again. Keep its denoise low.

### full_sample_schedule

* In a step that `full_sample_schedule` selects, the provider samples the whole picture instead of the two areas: first with `base_sampler`, then again with `full_sampler_opt`. Without `full_sampler_opt` the second pass uses `base_sampler` too. `pk_hook_full_opt` is the hook of that second pass.
* In a whole pass, the base sampler samples the area of the mask too, with its own prompt. The two areas are sampled together, without a border between them.
* The options count the steps from 1:
  * `none`: no step is sampled as a whole.
  * `interleave1`: every second step, the 2nd, 4th, 6th and so on.
  * `interleave2`: every third step.
  * `interleave3`: every fourth step.
  * `last1`: the last step.
  * `last2`: the last two steps.
  * `interleave1+last1`, `interleave2+last1`, `interleave3+last1`: the steps of the interleave, and the last step as well.
* Up to V9.3.1, `last1` never sampled a step as a whole, `last2` sampled only the last step, and `interleave2+last1` and `interleave3+last1` did what `interleave1+last1` does. Since V9.4 every option does what its name says.
* Up to V9.3.1, the steps that are not sampled as a whole used the first row of the mask for every row. Since V9.4 they use the mask as it is given.
