# Regional Sampler

## Basic

The Regional Sampler samples each region of a picture with a sampler of its own, and the rest of the picture with a base sampler. Each region can have its own prompt, model, LoRA, ControlNet, sampler, scheduler, cfg and strength. Unlike [TwoSamplersForMask](TwoSamplers.md), which has two areas, it takes any number of regions. It loses the harmony of the picture more easily than other regional methods.

It is strongly recommended to use it with a ControlNet that fixes the composition. When the picture that forms does not fit the regions, each region is sampled with a prompt that does not fit what is there, and the result is blurry.

The nodes:

* [KSamplerAdvancedProvider](#ksampleradvancedprovider) makes a sampler, a `KSAMPLER_ADVANCED`, from the model and the prompts of a `BASIC_PIPE`.
* [RegionalPrompt](#regionalprompt) binds a mask to such a sampler. Its output is `REGIONAL_PROMPTS`.
* [CombineRegionalPrompts](#combineregionalprompts) joins several `REGIONAL_PROMPTS` into one.
* [RegionalSampler](#regionalsampler) takes the `REGIONAL_PROMPTS`, a `base_sampler` for the rest of the picture and a latent, and returns the sampled latent. [RegionalSamplerAdvanced](#regionalsampleradvanced) does the same over a range of steps.

How `RegionalSampler` samples:

1. The base region is the part of the picture that no region mask covers. A pixel where any region mask is above 0 belongs to a region.
    * Each region mask is grown by `overlap_factor`. So a region also samples a border into the base region and into its neighbours, which hides the seams.
2. Base only stage: `base_sampler` samples the whole picture for `base_only_steps` steps. This sets the composition.
3. Regional stage: then, in each further step,
    1. `base_sampler` samples the base region,
    2. the sampler of each region samples its grown mask, one region after the other, in the order of the `regional_prompts`.


## regional prompts

[![Regional prompts: a pink jacket, a green tie and a yellow skirt, each from its own region](../workflow/regionalsampling.png)](../workflow/regionalsampling.png)

* The picture is 768x1104. The base prompt asks for a photo of a girl with black hair and a white collared shirt on a cafe terrace.
* Three `Mask Rect Area (Advanced)` nodes draw the regions at the size of the picture: the upper body for the jacket, the lower body for the skirt, and a narrow strip down the middle of the shirt for the tie. Each node shows its rectangle.
* Each region prompt asks for one piece of clothing in one color: a pink jacket, a `(yellow pleated skirt:1.2)` and a `(dark green necktie:1.2)`. It goes into an `Edit BasicPipe`, which takes the pipe of the base and replaces its positive prompt, and from there into its own `KSamplerAdvancedProvider` with cfg 7. The base provider has cfg 5.
* `RegionalPrompt` binds each mask to its sampler, and `CombineRegionalPrompts` joins the three in the order jacket, skirt, tie. The tie comes after the jacket, so it is sampled over it.
* `RegionalSampler` samples 25 steps with `base_only_steps` 2. The girl wears a pink jacket over the white shirt, a green tie and a yellow pleated skirt, on a terrace with tables, chairs and a plant.
* `KSampler (pipe)`, on the left, gets one prompt with all four pieces of clothing, with the same seed, steps and sampler. It mixes up the colors: the jacket comes out yellow, the skirt cream, and there is no tie.
* The checkpoint is `epicrealism_naturalSinRC1VAE.safetensors`. Every sampler uses `dpmpp_2m` and `karras`.
* If a region keeps a color that the base only stage gave it, such as a dark skirt under the yellow one, lower `base_only_steps`. The regions then start earlier.

`Regional Prompt Simple (Inspire)` and `Regional Prompt By Color Mask (Inspire)` of the [Inspire Pack](https://github.com/ltdrdata/ComfyUI-Inspire-Pack) make the prompt, the sampler and the `RegionalPrompt` of a region in one node. The second takes the regions from the colors of one picture.


## RegionalSampler

`RegionalSampler` has these inputs:

* `samples`: the latent. An `Empty Latent Image` for a new picture, or a latent from `VAE Encode` for img2img.
* `base_sampler`: the sampler of the base region, from `KSamplerAdvancedProvider`. It also samples the whole picture in the base only stage.
* `regional_prompts`: the regions, from `RegionalPrompt` or `CombineRegionalPrompts`.

Its widgets:

* `seed`: the seed of the noise.
* `steps`: the number of steps it samples. `denoise`: as in `KSampler`. Below 1.0 it starts from the latent with less noise, for img2img. At 0 the node returns the latent it was given.
* `base_only_steps`: how many of the `steps` the base only stage takes. It sets a stable composition before the regions are sampled.
* `seed_2nd` and `seed_2nd_mode`: a second noise after the base only stage.
    * **ignore** (the default): no second noise. The base only stage returns its latent with the noise that is left, and the regional stage samples it on.
    * Every other mode: the base only stage removes all noise, then new noise with a second seed is added and the regional stage starts.
        * **fixed**: the second seed is `seed_2nd`.
        * **seed+seed_2nd**: the second seed is `seed` + `seed_2nd`.
        * **seed-seed_2nd**: the second seed is `seed` - `seed_2nd`.
        * **increment**: the second seed is `seed_2nd`, and the pack adds 1 to the `seed_2nd` widget for the next run.
        * **decrement**: the second seed is `seed_2nd`, and the pack subtracts 1 from the `seed_2nd` widget for the next run.
        * **randomize**: the second seed is `seed_2nd`, and the pack puts a random value into the `seed_2nd` widget for the next run.
* `overlap_factor`: grows each region mask with a square of this size. The mask grows by about half of `overlap_factor` on every side, in pixels of the mask.
    * A mask at the size of the picture grows by about 5 pixels with the default 10. That is less than one pixel of the latent. Raise it for a wider border.
* `restore_latent`: **enabled** (the default) keeps, after the step of each region, only the part inside its grown mask. The rest is put back as it was before that step. Keep it enabled; the option is there for old workflows.
    * With a sampler that draws its own noise, the area outside the mask is put back after every step, whatever this option is set to. See [Samplers that draw their own noise](#samplers-that-draw-their-own-noise).
* `additional_mode`, `additional_sampler` and `additional_sigma_ratio`: a second sampling of each step for the samplers `uni_pc`, `uni_pc_bh2`, `dpmpp_sde`, `dpmpp_sde_gpu`, `dpmpp_2m_sde`, `dpmpp_2m_sde_gpu`, `dpmpp_3m_sde` and `dpmpp_3m_sde_gpu`. With any other sampler these three widgets do nothing.
    * `additional_mode`:
        * **DISABLE**: no second sampling.
        * **ratio additional**: the sampler of the region samples the step, then `additional_sampler` samples it again with the noise levels times `additional_sigma_ratio`. The total denoise grows.
        * **ratio between** (the default): the two samplers share the step.
            * With a `..._sde` sampler, the sampler of the region samples the first part of the step and `additional_sampler` the rest. `additional_sigma_ratio` is the share of the second part: with the default 0.30, a step from the noise level 1.75 to 0.91 is sampled from 1.75 to 1.17 and then from 1.17 to 0.91. The total denoise stays the same.
            * With `uni_pc` and `uni_pc_bh2`, the sampler of the region samples the step with the noise levels times 1 - `additional_sigma_ratio`, then `additional_sampler` with the noise levels times `additional_sigma_ratio`.
    * `additional_sampler`: **AUTO** takes `dpm_fast` for `uni_pc`, `uni_pc_bh2`, `dpmpp_sde` and `dpmpp_sde_gpu`, and `dpmpp_2m` for the four `..._2m_sde` and `..._3m_sde` samplers. The other options take that sampler.
    * The second sampling takes more time. The base only stage has none.
* While it runs, the node shows the step and the region it samples.


### img2img

For img2img, encode the picture with `VAE Encode` and give the latent to `samples`, with a `denoise` below 1.0. Each region is sampled with its prompt, and the composition of the picture stays.

[![Regional prompts on an existing picture](../workflow/regional-sampler-img2img-v2.png)](../workflow/regional-sampler-img2img-v2.png)

* `Load Image` loads [hugging-girls.png](../images/inputs/hugging-girls.png), a 768x576 illustration of two girls who hug on a street. Put it into `ComfyUI/input`.
* `Upscale Image By` scales it 1.5 times, to 1152x864, before `VAE Encode`, so the photo is sampled at that size. The masks are drawn at 768x576; a region mask is scaled to the size of the latent.
* The checkpoint is `epicrealism_naturalSinRC1VAE.safetensors`. The base prompt asks for a photo of two girls who hug, close up, on a street.
* Two rectangles cover the girls. The prompt of the left girl asks for a green beret, dark green hair and a dark green school uniform, the prompt of the right girl for a black beret, red hair, a white blouse and a black ribbon.
* `RegionalSampler` samples with `denoise` 0.6, 25 steps and `base_only_steps` 1. Every sampler uses `dpmpp_2m` and `karras`, with cfg 8 for the base and 10 for the girls.
* The illustration becomes a photo with the same composition: the two girls cheek to cheek on the same street. Each girl comes out as her prompt asks: the left one in a green beret and a dark green uniform, with black and dark green hair, the right one with red hair, a black beret and a white blouse with a black ribbon.
* At a lower `denoise` more of the drawing stays. A region needs enough denoise to follow its prompt.


## KSamplerAdvancedProvider

`KSamplerAdvancedProvider` makes a `KSAMPLER_ADVANCED` from a `BASIC_PIPE`: a sampler that the regional samplers call one step at a time.

* It takes the model and the two prompts of the pipe. A pipe of its own for each region gives each region its own prompt, model and LoRA.
* `cfg`, `sampler_name` and `scheduler` work as in `KSampler`. `scheduler` also lists the extra schedulers of the pack: `AYS SDXL`, `AYS SD1`, `AYS SVD`, `GITS[coeff=1.2]`, `LTXV[default]`, `OSS FLUX`, `OSS Wan` and `OSS Chroma`.
* `sigma_factor` multiplies the noise levels of the steps that this sampler samples. See [sigma factor](#sigma-factor).
* Give the base sampler and the regions the same `scheduler`, unless a region needs another one. In an SDXL img2img with `normal` for the base sampler and `karras` for the regions, small specks stayed in the area of the base sampler; with `karras` for both, the picture was clean.
* `sampler_opt` takes a `SAMPLER`, such as the output of ComfyUI's `KSamplerSelect`. It replaces `sampler_name`.
* `scheduler_func_opt` takes a `SCHEDULER_FUNC`, such as the output of `GITSScheduler Func Provider` or of [SIGMAS Scheduler Func Provider](detailers.md#sigmas-scheduler-func-provider). Its noise schedule replaces `scheduler`.
* There is no seed, steps or denoise. The node that samples sets them.
* `RegionalPrompt`, the `base_sampler` of the regional samplers and both samplers of `TwoAdvancedSamplersForMask` take its output. `TwoSamplersForMask` takes a `KSAMPLER` from [KSamplerProvider](TwoSamplers.md#ksamplerprovider) instead.


### sigma factor

`sigma_factor` of `KSamplerAdvancedProvider` changes how much noise the sampler of a region removes.

`denoise`, `steps` and `scheduler` set the noise schedule: the noise level, sigma, at each step. `sigma_factor` multiplies the noise levels of each step that its sampler samples.

* 1.0: No effect
* Less than 1.0: the sampler removes less noise than there is, and noise stays in the region.
* More than 1.0: the region is sampled with more noise than the rest of the picture, and changes more. A region can follow its prompt at a `denoise` that keeps the rest of the picture.
    * The base only stage leaves the whole latent with the noise of the base sampler. Before the first step of such a region, `RegionalSampler` adds the noise that is missing in it, so the region stays a sharp picture.
    * Use a high factor with a low `denoise`. The base sampler samples its area next to regions that carry more noise: in an SDXL img2img at `denoise` 0.7, a factor of 2 left coloured specks in the area of the base sampler, and at `denoise` 0.4 a factor of 4.5 left none.

[![sigma_factor 1.0, and 4.5 and 6.5 on two regions, at denoise 0.4](../workflow/regional-sampler-img2img-sigma_factor.png)](../workflow/regional-sampler-img2img-sigma_factor.png)

* `Load Image` loads [sitting-girl.png](../images/inputs/sitting-girl.png), an illustration of a girl with light blue hair, a pink t-shirt and blue jeans. Put it into `ComfyUI/input`.
* The checkpoint is `epicrealism_naturalSinRC1VAE.safetensors`. The base prompt asks for a photo of a girl who sits and holds a bag.
* Two regions: her head, with a prompt that asks for `red hair`, and her legs, with a prompt that asks for a `simple yellow (pencil skirt:1.2)`.
* Both `RegionalSampler` nodes sample with `denoise` 0.4, 25 steps and `base_only_steps` 1. They differ only in the `sigma_factor` of the two region samplers.
* With `sigma_factor` 1.0 in every region, the illustration turns into a photo, but the hair stays light blue and the skirt comes out grey, not yellow. `denoise` 0.4 is too low for the regions to follow their prompts.
* With `sigma_factor` 4.5 on the head and 6.5 on the legs, the hair turns red and the jeans become a yellow pencil skirt.
* `Upscale Image By` shows both results at 1.5 times their size. It is there only for the preview.


## RegionalPrompt

`RegionalPrompt` binds a `mask` to an `advanced_sampler` from `KSamplerAdvancedProvider`. The result is `REGIONAL_PROMPTS` with one region.

* The mask can have any size. It is scaled to the size of the latent.
* `variation_seed`, `variation_strength` and `variation_method` give the region another variation of the noise, while the noise of the rest stays the same.
    * `variation_strength` 0 (the default) changes nothing. At 1.0 the noise inside the mask is the noise of `variation_seed`.
    * `variation_method`: **linear** mixes the two noises and scales the result back to the strength of a noise. **slerp** blends them along a sphere.
    * The variation is mixed in where the noise is made: in the base only stage of `RegionalSampler`, and in the first step of `RegionalSamplerAdvanced` with `add_noise` enabled. With `add_noise` disabled it does nothing.

[![The right girl of the img2img example with a variation of the noise of her region](../workflow/regional-prompt-variation.png)](../workflow/regional-prompt-variation.png)

* The graph is that of [img2img](#img2img). The two `RegionalPrompt` nodes bind the mask of each girl to her sampler, and `CombineRegionalPrompts` joins them for the first `RegionalSampler`, whose result is the left preview.
* A third `RegionalPrompt` binds the mask of the right girl to the same sampler with `variation_strength` 1.0 and `variation_seed` 1. A second `CombineRegionalPrompts` takes it in place of the first right-girl region, and the second `RegionalSampler` samples with the same seed. Its result is the right preview.
* The left preview is the picture of the img2img example. In the right one the right girl is another take of her prompt, in the same black beret, red hair and white blouse with a black ribbon: the blouse now covers her shoulder, the ribbon is a large bow at the collar, and two small red buttons show on the blouse.
* The left girl and the street stay nearly the same. They change a little, because each sampler samples the whole picture and keeps only its region.


## CombineRegionalPrompts

`CombineRegionalPrompts` joins several `REGIONAL_PROMPTS` into one.

* It starts with `regional_prompts1`. Connecting the last input adds the next one.
* An input can itself hold several regions, such as the output of another `CombineRegionalPrompts`.
* The regions are sampled in the order of the inputs. Where grown masks overlap, the later region samples over the earlier one.
    * In each step the later region starts from what the earlier one left, so the earlier region still shows. With the order tie, skirt, jacket the example of [regional prompts](#regional-prompts) still has its green tie.

[![Two CombineRegionalPrompts nodes: the jacket and the skirt, then the tie](../workflow/regional-combine-nested.png)](../workflow/regional-combine-nested.png)

* The graph is that of [regional prompts](#regional-prompts), without the `KSampler (pipe)`.
* The first `CombineRegionalPrompts` joins the jacket and the skirt. The second takes its output on `regional_prompts1` and the tie on `regional_prompts2`, and gives `RegionalSampler` the three regions in the order jacket, skirt, tie.
* The result is the picture of regional prompts, pixel for pixel: a pink jacket, a green tie and a yellow pleated skirt.


## RegionalSamplerAdvanced

`RegionalSamplerAdvanced` samples as `RegionalSampler` does, over a range of steps, with the widgets of `KSampler (Advanced)`: `add_noise`, `noise_seed`, `steps`, `start_at_step`, `end_at_step` and `return_with_leftover_noise`. `overlap_factor`, `restore_latent` and the three `additional_` widgets work as in `RegionalSampler`.

* It has no base only stage, no `denoise` and no second seed. Every step from `start_at_step` on is a regional step.
* Give it a latent that another sampler has started. Run the first steps on the whole picture with `KSampler (Advanced/pipe)` and `return_with_leftover_noise` enabled, then continue with `RegionalSamplerAdvanced` with `add_noise` disabled.
* To finish the picture with one prompt, stop at an `end_at_step` with `return_with_leftover_noise` enabled, and sample the rest with `KSampler (Advanced/pipe)` and `add_noise` disabled.

[![RegionalSamplerAdvanced between two KSampler (Advanced/pipe) nodes](../workflow/regional-sampler-advanced.png)](../workflow/regional-sampler-advanced.png)

* The masks, prompts and providers are those of [regional prompts](#regional-prompts). All three samplers take 25 steps with seed 5.
* The first `KSampler (Advanced/pipe)` samples steps 0 to 2 with the base prompt on the whole picture and returns the latent with the noise that is left.
* `RegionalSamplerAdvanced` samples steps 2 to 22 in the regions, with `add_noise` disabled and `return_with_leftover_noise` enabled.
* The second `KSampler (Advanced/pipe)` takes the pipe of the first and samples from step 21 to the end, with `add_noise` disabled. The last steps run with the base prompt alone.
* The result is nearly the same picture as in [regional prompts](#regional-prompts), which uses the same seed and 2 base only steps: the pink jacket, the green tie and the yellow pleated skirt.


## Samplers that draw their own noise

Samplers such as `euler_ancestral`, `dpmpp_2s_ancestral` and `lcm` add new noise in every step. The Regional Sampler samples one step at a time, first the base region and then each region, so such a sampler is called once for every step.

* Such a sampler gets a seed of its own for each step, and the latent outside its mask is put back after the step. These samplers can be used in `KSamplerAdvancedProvider` like any other.
* The `..._sde` samplers add noise in every step too. They keep the seed, because their noise is made once for the whole schedule, and the latent outside their mask is put back after the step in the same way. With the default `additional_mode` they also share each step with a second sampler, see [RegionalSampler](#regionalsampler).

The workflow below is the workflow of [regional prompts](#regional-prompts) with `euler_ancestral` in every `KSamplerAdvancedProvider` and in the `KSampler (pipe)`.

[![Regional sampling with euler_ancestral](../workflow/regionalsampling-ancestral.png)](../workflow/regionalsampling-ancestral.png)

* `RegionalSampler`, on the right, returns a picture: the girl wears the pink jacket, the dark green tie and the yellow pleated skirt, among the tables and chairs of the cafe.
* `KSampler (pipe)`, on the left, with all colors in one prompt mixes them up: the jacket comes out yellow, the tie pink and the skirt pale green.


## regional lora

If you apply a LoRA to the model of the basic pipe of one region only, the LoRA works in that region only. Encode the prompt of that region with the CLIP of the LoRA as well, so that its trigger word means what the LoRA learned.

[![The same picture with the checkpoint alone, with a LoRA on the whole picture, and with the LoRA on the dress only](../workflow/regional-loras.png)](../workflow/regional-loras.png)

* The workflow makes one picture three times with the same seed: with the checkpoint alone, with a LoRA on the whole picture, and with the LoRA in one region.
* The LoRA is `ElementalMagicAIv2-000008`, an SD1.5 LoRA that draws things of fire when the prompt holds its trigger word `firemagicai`. `Load LoRA` (`LoraLoader`) applies it to the model and the CLIP of the checkpoint.
* **1. The checkpoint alone.** `KSampler (pipe)` samples the base prompt with the pipe of the checkpoint: a young woman in a long white dress in a dark forest.
* **2. The LoRA on the whole picture.** `Edit BasicPipe` puts the model and the CLIP of the LoRA into the pipe, with the base prompt and the trigger word. The LoRA changes all of the picture: the woman stands further away, her dress glows, and veils of light rise around her.
* **3. Regional LoRA.** `RegionalSampler` takes the pipe of the checkpoint for its base sampler, so the picture starts as the first one.
  * `Mask Rect Area (Advanced)` covers the dress: a rectangle of 384x438 at x 64, y 330 of the 512x768 picture.
  * A second `Edit BasicPipe` takes the pipe of the LoRA and the prompt of the region, a dress made of fire with the trigger word. It goes through `KSamplerAdvancedProvider` to the `RegionalPrompt` of the mask.
  * The dress becomes a bodice of glowing copper with flames at its edges and a skirt of blue fire. The woman, her pose and the forest are those of the first picture, lit by the fire.
* Look at the picture of the checkpoint alone before you place the mask. The region has to lie where the base prompt draws the thing that the LoRA changes.
* The checkpoint is `epicrealism_naturalSinRC1VAE.safetensors`. All three sample 25 steps with `dpmpp_2m` and `karras` at `cfg` 6, and `RegionalSampler` has `base_only_steps` 5.


## regional prompt with ControlNet

A ControlNet fixes the composition of the whole picture, so that each region is sampled where its prompt belongs.

* The ControlNet is part of the conditioning. Put ComfyUI's `Apply ControlNet` between the prompt and the pipe of every sampler: the `ToBasicPipe` of the base sampler and the `Edit BasicPipe` of each region.
* Give all of them the same ControlNet image, made for the whole picture. Each sampler works on the whole latent and keeps the part inside its mask.
* A region whose conditioning has no ControlNet is sampled without one, also when the base sampler has it.

[![Regional prompts with one ControlNet for the whole picture](../workflow/regional-sampler-controlnet.png)](../workflow/regional-sampler-controlnet.png)

* `Upscale Image By` scales the 1024x576 [example image](../images/sam-two-people.png) 1.5 times, to 1536x864, the size of the latent. Put the image into `ComfyUI/input`. `Detect Edges (Canny)` makes the ControlNet image from it. The three `Apply ControlNet` nodes give the ControlNet image to the base prompt and to the prompts of the man and the woman, with `strength` 0.8.
* The two masks cover the man and the woman. The base sampler samples the park around them.
* The result keeps the pose, the path and the trees of the example image. The man has a beard and a red leather jacket, the woman blonde hair and a blue blouse.
* The checkpoint is `epicrealism_naturalSinRC1VAE.safetensors`, the ControlNet `control_v11p_sd15_canny_fp16.safetensors`. `RegionalSampler` samples 25 steps with `dpmpp_2m` and `karras`, `base_only_steps` 3.
