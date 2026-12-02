# TwoAdvancedSamplersForMask

`TwoAdvancedSamplersForMask` samples the area of a mask with `mask_sampler` and the rest with `base_sampler`, as [TwoSamplersForMask](TwoSamplers.md) does. The difference is the order. `TwoSamplersForMask` samples the mask area only after the base area is finished. `TwoAdvancedSamplersForMask` samples both areas in turn at each step, so they blend even with `denoise` 1.0. With it, each area can have its own model or LoRA.

* `samples`: the latent. An `Empty Latent Image` for a new picture, or a latent from `VAE Encode`.
* `base_sampler` and `mask_sampler`: a `KSAMPLER_ADVANCED` each, from [KSamplerAdvancedProvider](regional_sampler.md#ksampleradvancedprovider). The providers set the model, the prompts, cfg, sampler and scheduler of each area.
* `mask`: the area of `mask_sampler`.
* `seed`, `steps` and `denoise` apply to both areas.
* `overlap_factor` grows the mask, so that `mask_sampler` also samples a border around it. See [RegionalSampler](regional_sampler.md#regionalsampler).
* The node returns the sampled `LATENT`.
* It is `RegionalSampler` with the mask as its only region, `base_only_steps` 1, `seed_2nd_mode` `ignore`, `restore_latent` enabled, `additional_mode` `ratio between`, `additional_sampler` `AUTO` and `additional_sigma_ratio` 0.3. For other settings, or for more areas, use the [Regional Sampler](regional_sampler.md).
* Since V9.1.1, samplers that draw their own noise, such as `euler_ancestral` or `lcm`, can be used in both sampler providers. Up to V9.1 the result with such a sampler was noise. See [Regional Sampler](regional_sampler.md#samplers-that-draw-their-own-noise).

[![TwoAdvancedSamplersForMask: blonde hair from the mask prompt, the rest as the base prompt draws it](../workflow/TwoAdvancedSamplersForMask.png)](../workflow/TwoAdvancedSamplersForMask.png)

* The picture is 768x1024, from an `Empty Latent Image`. The base prompt asks for a photo of a woman with long black hair and a denim shirt who walks a small dog on a city street.
* `Mask Rect Area (Advanced)` covers her head and her hair down to the chest. The prompt of the mask sampler describes the same scene with long platinum blonde hair and red lipstick.
* `TwoAdvancedSamplersForMask` takes two `KSamplerAdvancedProvider` nodes with cfg 7, `euler` and `karras`, and samples 25 steps with `denoise` 1.0 and `overlap_factor` 10.
* `KSampler (pipe)` samples the base prompt alone with the same seed, steps and sampler, for comparison.
* Both pictures have the same composition and pose, a denim shirt, denim shorts and the dog. With the mask prompt her head has long platinum blonde hair and red lipstick, and no edge of the mask shows.
* The rest is not the same to the pixel: at each step the base sampler samples the whole picture with her new head in it, so the street and the clothes come out somewhat different.
* The checkpoint is `epicrealism_naturalSinRC1VAE.safetensors`.

* This [video](https://www.youtube.com/watch?v=S1ksTNs5VX0) shows the difference in the operation methods between TwoSamplersForMask and TwoAdvancedSamplersForMask. The video shows an older version of ComfyUI and of the nodes.
