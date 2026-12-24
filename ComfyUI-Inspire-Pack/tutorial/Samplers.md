# Samplers and noise

The samplers of the Inspire Pack sample as the `KSampler` of ComfyUI does, with more control over the noise that a picture starts from. Use them to make a picture of the A1111 WebUI again from its seed, to make a batch whose pictures you can make again one by one, or to make small changes to a picture that you like. This page also covers the progress samplers, the scheduled CFG guiders, `Seed Explorer (Inspire)`, `Composite Noise (Inspire)` and `HyperTile (Inspire)`.

* The six samplers on this page need the [Impact Pack](https://github.com/ltdrdata/ComfyUI-Impact-Pack): they sample through it. Without it they stop with `You need to install 'ComfyUI-Impact-Pack'`. The other nodes of this page work without it.
* The workflows on this page use three checkpoints: Juggernaut XL (`juggernautXL_juggernautX.safetensors`, SDXL), epiCRealism (`epicrealism_naturalSinRC1VAE.safetensors`, SD1.5) and darkSushi 2.5D (`darkSushi25D25D_v40.safetensors`, SD1.5). Each section names its checkpoint. Select a checkpoint of the same family that you have.

## The smallest example

1. Save the picture below and drag the file onto the canvas.
2. Select your SDXL checkpoint in `Load Checkpoint`.
3. Click **Run**.

[![The same seed with the noise of ComfyUI and with GPU noise](../workflow/reproduce-a1111.png)](../workflow/reproduce-a1111.png)

* The workflow samples a goth hacker at her desk in a room full of cables and neon light, with Juggernaut XL at 832 x 1216, 30 steps of `dpmpp_2m` with `karras` and CFG 5.
* The three samplers get the same prompts, the same seed 1 and the same settings.
* `KSampler (inspire)` (`KSampler //Inspire`) with `noise_mode` `CPU` gives the same pixels as the `KSampler` of ComfyUI: the upper and the middle preview.
* With `noise_mode` `GPU(=A1111)` it gives another picture of the same prompt, in the lower preview: the noise of the seed is made on the GPU.
* Each sampler has its own `VAE Decode` and `Preview Image`, titled with what it shows.
* In the workflows of this page, the nodes that the section explains are green.

## The noise options

`KSampler (inspire)` has the widgets of the `KSampler` of ComfyUI, and these widgets for the noise.

### noise_mode

`noise_mode` decides two things: where the start noise of a picture is made, and which noise a sampler such as `euler_ancestral` adds in each step.

* `CPU` makes the noise on the CPU, as the `KSampler` of ComfyUI does. With `batch_seed_mode` set to `comfy` and no variation, `KSampler (inspire)` gives the picture of the `KSampler` of ComfyUI. The exception is a `denoise` below 1 with `dpmpp_sde`, `dpmpp_2m_sde`, `dpmpp_3m_sde` or one of their `_gpu` forms.
* `GPU(=A1111)` makes the noise on the GPU, the way the A1111 WebUI makes it. The same seed then gives other noise, and another picture.
  * With a sampler that adds noise in each step, such as `euler_ancestral`, the noise of the steps continues the random sequence of the start noise, as A1111 does with an `Eta noise seed delta` of 0. The SDE samplers of DPM++ are the only exception.
  * The SDE samplers of DPM++ are `dpmpp_sde`, `dpmpp_2m_sde`, `dpmpp_2m_sde_heun`, `dpmpp_3m_sde` and their `_gpu` forms. They get the step noise that `CPU` gives them.
* `CPU(=A1111)` does the same on the CPU, for an A1111 whose random number generator source is `CPU`. With a sampler that adds no noise in its steps, such as `dpmpp_2m`, it gives the picture of `CPU`. The six samplers of this page have this value.
* On a machine where ComfyUI runs on the CPU only, `GPU(=A1111)` follows the seed and gives the picture of `CPU(=A1111)`. With a sampler that adds no noise in its steps, such as `dpmpp_2m`, and with the SDE samplers of DPM++, that is the picture of `CPU`. With a sampler such as `euler_ancestral`, it is another picture. On a device that is neither CUDA nor the CPU, such as a Mac, the pack seeds the start noise with `torch.cuda.manual_seed`, which seeds the CUDA device only, so the seed does not set the start noise of `GPU(=A1111)`. Use `CPU` or `CPU(=A1111)` there.
* `GPU+internal_seed` and `CPU+internal_seed` make the noise in the same places, and read `internal_seed`. See [internal_seed](#internal_seed).

To make a picture of the A1111 WebUI again, match these things too.

* Set `noise_mode` to `GPU(=A1111)`, or to `CPU(=A1111)` when the random number generator source of that A1111 is `CPU`.
* With a sampler whose step noise continues the random sequence of the start noise, such as `euler_ancestral`, the A1111 picture must come from an `Eta noise seed delta` of 0, its default.
* For a picture of a batch, set `batch_seed_mode` to `incremental`.
* Write an embedding in the prompt as `embedding:name`, such as `embedding:easynegative`.
* The A1111 WebUI weighs `(word:1.2)` in another way than ComfyUI. `CLIP Text Encode (Advanced)` (`BNK_CLIPTextEncodeAdvanced`) of [ComfyUI_ADV_CLIP_emb](https://github.com/BlenderNeko/ComfyUI_ADV_CLIP_emb), with `weight_interpretation` set to `A1111`, weighs as A1111 does. The workflow above uses `CLIP Text Encode (Prompt)` of ComfyUI, so that it runs without that pack.

### batch_seed_mode

`batch_seed_mode` decides the noise of each picture of a batch.

[![One batch of 4 in three batch_seed_modes](../workflow/batch-seed-mode.png)](../workflow/batch-seed-mode.png)

* The workflow samples a woman in armor and a red cape in a ruined building with Juggernaut XL at 832 x 1216, seed 1 and `CPU` noise. The four samplers get the same prompts and settings. Each has its own preview, which shows its batch. From the upper preview to the lower one: `incremental`, `comfy`, `variation str inc:0.05`, and seed 3 alone.
* `incremental` gives picture 1 of the batch the seed, picture 2 the seed + 1, and so on, as the A1111 WebUI does. To make one picture of the batch again, sample a batch of 1 with its seed: seed 3 alone, in the lower preview, gives picture 3 of the batch from seed 1. The pixel values can differ a little: by less than 1 in 255 on average in this workflow. With a sampler that adds noise in each step, such as `euler_ancestral`, a batch of 1 gives that picture again only with `GPU(=A1111)` and `CPU(=A1111)`, where each picture continues its own random sequence. With the SDE samplers of DPM++, a batch of 1 gives only picture 1 again, in every `noise_mode`.
* `comfy` makes the noise of the whole batch from the seed at once, as the `KSampler` of ComfyUI does. With a sampler that adds no noise in its steps, such as `dpmpp_2m`, picture 1 is the picture of the seed, the same as picture 1 of `incremental`. The other pictures have no seed of their own, so a batch of 1 cannot make them again.
* `variation str inc:0.05` gives every picture of the batch the noise of the seed, and mixes in the noise of `variation_seed`. The strength starts at `variation_strength` and grows by 0.05 for each picture: 0.1, 0.15, 0.2 and 0.25 with seed 101 in the workflow. The four pictures of the third preview keep her pose, the cape and the ruin, and the armor changes from picture to picture.
* `variation str inc:0.01` does the same in steps of 0.01.
* A latent that carries batch indexes, such as the output of `Get Latent From Batch`, gets the start noise that those pictures have in the whole batch: with `incremental` the latent at `batch_index` 2 gets the seed + 2, as picture 3 of the batch does, and with `variation str inc` it gets the strength of picture 3. With `comfy` it gets the start noise of ComfyUI for those indexes. The variation is mixed in, in each mode.

The next workflow makes one picture of a batch again with `euler_ancestral`, a sampler that adds noise in each step.

[![A batch of 2 sampled with euler_ancestral, and its second picture made again from seed 2 alone](../workflow/ksampler-a1111-step-noise.png)](../workflow/ksampler-a1111-step-noise.png)

* The workflow samples hot air balloons over a mountain valley at sunrise with Juggernaut XL at 1216 x 832, 30 steps of `euler_ancestral` with `karras`, CFG 5 and `GPU(=A1111)` noise. The two samplers get the same prompts, and `batch_seed_mode` is `incremental` in both.
* The upper sampler makes a batch of 2 from seed 1. In its preview, the left picture is a wide green valley with one large balloon, and the right picture is a river beside a dark wooded hill, with small balloons.
* The lower sampler makes a batch of 1 from seed 2. Its preview shows the hill, the river and the balloons of the right picture: seed 2 alone gives picture 2 of the batch from seed 1. The pixel values can differ a little: by less than 1 in 255 on average in this workflow.

### variation_seed and variation_strength

`variation_strength` mixes the noise of `variation_seed` into the noise of the seed. Use it to keep the layout of a picture you like and change its details.

[![variation_strength from 0 to 1](../workflow/variation-seed.png)](../workflow/variation-seed.png)

* The workflow samples a woman at a cafe terrace with Juggernaut XL at 1216 x 832, seed 1 and `variation_seed` 2, with `CPU` noise.
* `Float Range (Inspire)` gives the list 0, 0.25, 0.5, 0.75 and 1. Its link to `variation_strength` runs the sampler once for each value. See [Lists and batches](../../ComfyUI-Impact-Pack/tutorial/lists.md#a-list-or-a-batch).
* At 0 the picture is the picture of seed 1. At 0.25 the terrace, the light and the framing stay, and her pose and her top change. From 0.5 on, the picture moves toward seed 2.
* At 1 the picture is the picture of `variation_seed`: the same pixels as seed 2 alone, at the bottom.
* The second row mixes with `slerp`. It gives the same pictures at 0 and 1 and another picture at 0.25: her top is white there. At 0.5 and 0.75 the two rows are close.
* `variation_method` decides how the two noises are mixed.
  * `linear` adds the two noises by their strengths, and scales the sum back to the strength of one noise.
  * `slerp` mixes them by spherical interpolation.
* Without a variation, `variation_seed` is not read.

### internal_seed

Samplers such as `euler_ancestral` and the `sde` samplers add new noise in every step. `internal_seed` is the seed of that noise.

* With `CPU`, the seed of that noise is `seed`. With `GPU(=A1111)` and `CPU(=A1111)`, that noise continues the random sequence of the start noise, except with the SDE samplers of DPM++, which get the noise of `CPU` there too: see [noise_mode](#noise_mode). None of these three modes reads `internal_seed`.
* With `GPU+internal_seed` and `CPU+internal_seed`, the seed of that noise is `internal_seed`.
* Samplers that add no noise in their steps, such as `euler` and `dpmpp_2m`, do not read it.
* The tooltip of `internal_seed` on the samplers says that only `GPU+internal_seed` and `CPU+internal_seed` use it, and that `GPU+internal_seed` may give a distorted picture when `internal_seed` is the same as `seed`. Give `internal_seed` another value than `seed`.

## KSampler and KSamplerAdvanced

`KSampler (inspire)` and `KSamplerAdvanced (inspire)` (`KSamplerAdvanced //Inspire`) take the inputs of `KSampler` and `KSampler (Advanced)` of ComfyUI, and the noise options above. They are in **InspirePack** > **a1111_compat**, with the pipe samplers and `RandomNoise (inspire)`.

* `scheduler` lists the schedulers of ComfyUI and eight more that the Impact Pack computes: `AYS SDXL`, `AYS SD1`, `AYS SVD`, `GITS[coeff=1.2]`, `LTXV[default]`, `OSS FLUX`, `OSS Wan` and `OSS Chroma`.
* `scheduler_func_opt` takes a `SCHEDULER_FUNC` of the Impact Pack, such as the one of `GITSScheduler Func Provider`. It replaces `scheduler`.
* `KSamplerAdvanced (inspire)` has `noise_opt`, which takes the `NOISE_IMAGE` of `Seed Explorer (Inspire)` or `Composite Noise (Inspire)`. That noise replaces the noise of `noise_seed`. See [Seed Explorer](#seed-explorer).
* `start_at_step`, `end_at_step`, `add_noise` and `return_with_leftover_noise` work as in `KSampler (Advanced)`. Two of them can share the steps of one picture, each with its own prompt. With `GPU(=A1111)` or `CPU(=A1111)` and a sampler whose step noise continues the random sequence of the start noise, such as `euler_ancestral`, give both the same `noise_seed`, `sampler_name` and `steps`, and for a batch the same `batch_seed_mode`. The second then goes on with the noise after that of the first.

[![A winter prompt for the first steps, then a summer prompt](../workflow/ksampler-advanced-inspire.png)](../workflow/ksampler-advanced-inspire.png)

* The workflow samples a street of an old European village with Juggernaut XL at 1216 x 832, 30 steps of `dpmpp_2m` with `karras`, CFG 5, seed 4 and `GPU(=A1111)` noise. All four samplers are `KSamplerAdvanced (inspire)` with these settings.
* The upper preview is the winter prompt for all 30 steps: snow on the roofs and the cobblestones, lit windows, an evening sky.
* The middle preview is the summer prompt for all 30 steps: the same seed gives another picture, a stone wall with a flower box.
* For the lower preview, one sampler runs steps 0 to 6 with the winter prompt and returns its latent with the noise left in it (`return_with_leftover_noise`). The next sampler runs steps 6 to 30 on it with the summer prompt, without new noise (`add_noise` off).
* The first steps set the layout, and the last steps set the details. The lower preview has the street and the houses of the winter picture, with flowers on the windowsills, green trees and a sunny sky of summer, and no snow.
* The samplers work with other model families and the `Empty Latent Image` of ComfyUI. This workflow samples FLUX.1 with GPU noise and a variation seed at 0.3.

[![KSampler (inspire) with FLUX.1](../workflow/flux-ksampler-inspire.png)](../workflow/flux-ksampler-inspire.png)

* The workflow loads `flux1-dev-fp8.safetensors` with `Load Diffusion Model`, the two text encoders with `Load CLIP (Dual)` and the FLUX.1 VAE. Select the files that you have.
* FLUX.1 takes no negative prompt: `Negative Cond Placeholder` of the Impact Pack fills `negative`.
* `Preview Bridge (Latent)` of the Impact Pack decodes and shows the result.

## The pipe samplers

`KSampler [pipe] (inspire)` (`KSamplerPipe //Inspire`) and `KSamplerAdvanced [pipe] (inspire)` (`KSamplerAdvancedPipe //Inspire`) take the model and the two prompts from a `BASIC_PIPE`. See [Pipes](../../ComfyUI-Impact-Pack/tutorial/pipes.md) in the tutorial of the Impact Pack.

[![The two pipe samplers](../workflow/ksampler-pipe-inspire.png)](../workflow/ksampler-pipe-inspire.png)

* The workflow uses epiCRealism at 512 x 768. `ToBasicPipe` of the Impact Pack puts the checkpoint and the two prompts into one `BASIC_PIPE`.
* Both samplers get seed 6 with `CPU` noise and the same settings, and give the same picture: an old fisherman who ties a knot in a rope on his boat in a harbor at dawn.
* They return the `VAE` of the pipe next to the `LATENT`, for `VAE Decode`.
* They have no `variation_method`: their variation is always `linear`.
* `KSamplerAdvanced [pipe] (inspire)` has `noise_opt`, as `KSamplerAdvanced (inspire)` has.

## RandomNoise

`RandomNoise (inspire)` (`RandomNoise //Inspire`) is the `RandomNoise` of ComfyUI with the noise options above. Its `NOISE` goes into `noise` of `SamplerCustomAdvanced`.

* `noise_mode` has `GPU(=A1111)` and `CPU` only.
* `internal_seed` is the seed of the noise that a sampler adds in its steps. It is always read, also with `GPU(=A1111)` and `CPU`, and a new node has 0. Its tooltip says that with GPU noise the picture may be distorted when `internal_seed` is the same as the seed. Give it another value than `noise_seed`.
* That noise is the one of ComfyUI for `internal_seed`, with both values of `noise_mode`. With a sampler such as `euler_ancestral`, it is not the noise of the A1111 WebUI, which continues the random sequence of the start noise: see [noise_mode](#noise_mode).

[![RandomNoise with and without a variation seed](../workflow/random-noise-inspire.png)](../workflow/random-noise-inspire.png)

* The workflow samples a young man with curly brown hair in a denim jacket on a park bench in autumn, with Juggernaut XL at 832 x 1216, 30 steps of `dpmpp_2m` with `karras`, through `CFG Guider` with CFG 5, `KSamplerSelect` and `BasicScheduler`.
* Two `SamplerCustomAdvanced` nodes get the same guider, sampler and steps. Each takes its `NOISE` from its own `RandomNoise (inspire)`, with seed 2 and `GPU(=A1111)` noise.
* The upper preview has no variation: `variation_strength` is 0.
* The lower `RandomNoise (inspire)` mixes the noise of `variation_seed` 102 into it at 0.3. The lower preview keeps his pose, his jacket and the bench, and the trees and the building behind him change.
* The workflow in [Scheduled CFGGuider and Scheduled PerpNeg CFGGuider](#scheduled-cfgguider-and-scheduled-perpneg-cfgguider) also uses it.

## Seed Explorer

`Seed Explorer (Inspire)` (`SeedExplorer //Inspire`) makes noise from a seed prompt: a seed, and the variations to mix into it, one after the other. It returns a `NOISE_IMAGE`, which goes into `noise_opt` of `KSamplerAdvanced (inspire)` or `KSamplerAdvanced [pipe] (inspire)`. The node is in **InspirePack** > **Prompt**.

[![Seed Explorer: a seed and two small variations of its noise](../workflow/seed-explorer.png)](../workflow/seed-explorer.png)

* The workflow samples the woman in armor of the batch example with Juggernaut XL at 832 x 1216 and `GPU(=A1111)` noise.
* The upper preview is `KSampler (inspire)` with seed 1. The seed prompt `1` alone gives the same picture.
* `1, 20:0.03`, in the middle preview, mixes the noise of seed 20 into the noise of seed 1 at 0.03. Her pose, the cape and the ruin stay, and the armor changes.
* `1, 20:0.03, 33:0.02`, in the lower preview, mixes the noise of seed 33 into that at 0.02, and the armor changes again.
* The `noise_mode` of `KSamplerAdvanced (inspire)` does not make the start noise here: that noise comes from `noise_opt`. With a sampler such as `euler_ancestral`, it still decides the noise of the steps, with `noise_seed` or `internal_seed` as without `noise_opt`: see [internal_seed](#internal_seed).

### The seed prompt

* The first item is the seed, such as `3`. The items after it are `seed:strength`, separated by commas, such as `3, 8:0.1, 12:0.05`.
* Each `seed:strength` mixes the noise of that seed into the noise so far, at that strength, as `variation_strength` of the samplers does, with `variation_method`: `3, 8:0.3` gives the picture of `KSampler (inspire)` with seed 3, `variation_seed` 8, `variation_strength` 0.3 and the same `noise_mode`. See [variation_seed and variation_strength](#variation_seed-and-variation_strength). At strength 1 the noise is the noise of that seed: `3, 8:1.0` gives the picture of seed 8. Both hold with a sampler that adds no noise in its steps: the noise of the steps follows the sampler node, not the seed prompt.
* Line breaks are removed before the prompt is read.
* Every item after the first needs a strength. There is no default: at strength 1 an item replaces the noise so far, so a default of 1 would drop every item before it. Only the first item, the seed that the others are mixed into, has no strength.
* An item after the first that is not `seed:strength`, such as `8` or `8:0.1:1`, is skipped, and the log of ComfyUI names it: `[Inspire Pack] Seed Explorer: skipped '8' of seed_prompt. A variation needs a strength: write it as 'seed:strength', such as '8:0.1'.`
* An item with a word in place of a number, such as `eight:0.1`, is skipped, and the log of ComfyUI shows one line: `[Inspire Pack] Seed Explorer: skipped 'eight:0.1' of seed_prompt. The seed and the strength of a variation must be numbers, such as '8:0.1'.`
* `initial_batch_seed_mode` is the `batch_seed_mode` of the first seed: `incremental` or `comfy`.
* `latent` gives the size and the batch of the noise. Connect `model` when the model is not SD1.5 or SDXL, such as FLUX.1: the noise then gets the channels of that model. Without it, `KSamplerAdvanced (inspire)` stops with `The type of latent input for noise generation does not match the model's latent type`.

### Add to prompt

* `enable_additional` adds `additional_seed:additional_strength` to the end of the seed prompt for the run. Use it to try one more variation before you keep it.
* **Add to prompt** writes the additional seed into the seed prompt.
  * When the seed prompt is empty, it writes `additional_seed` as the first seed, and leaves `additional_seed` as it is.
  * Otherwise it adds `, additional_seed:additional_strength` and adds 1 to `additional_seed`, so that the next run tries the next seed.
* With an empty seed prompt and `enable_additional` on, `additional_seed` is the first seed, and `additional_strength` is not used.
* With an empty seed prompt and `enable_additional` off, the node returns noise of zeros, and the log shows `IGNORED: SeedExplorer failed`. The picture is a flat color.

[![Seed Explorer after two clicks on Add to prompt](../workflow/seed-explorer-add-to-prompt.png)](../workflow/seed-explorer-add-to-prompt.png)

* The node starts with an empty seed prompt, `additional_seed` 3 and `additional_strength` 0.10.
* Click 1 writes `3` as the first seed. `additional_seed` stays 3.
* Then `additional_seed` is set to 8. Click 2 adds `8:0.10`, and `additional_seed` becomes 9.
* The picture shows the page only: it holds no workflow.

## Composite Noise

`Composite Noise (Inspire)` (`CompositeNoise //Inspire`) pastes the noise `source` into the noise `destination` and returns the result as a `NOISE_IMAGE`. The noises come from `Seed Explorer (Inspire)`, and the result goes into `noise_opt` of `KSamplerAdvanced (inspire)`. The node is in **InspirePack** > **Prompt**.

* `mode` decides where the source goes: `center`, `left-top`, `right-top`, `left-bottom`, `right-bottom`, or `xy` at `x` and `y`.
* `x` and `y` count cells of the latent, and a cell is 8 x 8 pixels of the picture: `x` 32 is 256 pixels from the left, and `x` 3 is 24. On a 512 x 512 destination, a 256 x 256 source at `xy` 32, 32 gives the pixels of `right-bottom`.
* A source that reaches past the destination is cut at its edge.
* On a destination that is not square, `right-top`, `left-bottom` and `right-bottom` paste at their corners: on a 384 x 320 destination with a 256 x 256 source, `right-top` gives the pixels of `xy` at 16, 0, and `right-bottom` those of `xy` at 16, 8.

[![The noise of seed 2 pasted into the noise of seed 1](../workflow/composite-noise.png)](../workflow/composite-noise.png)

* The workflow uses Juggernaut XL. `Seed Explorer (Inspire)` makes the noise of seed 1 at 1024 x 1024 and the noise of seed 2 at 512 x 512, with `CPU` noise and no variation.
* Seed 1 alone, in the upper preview, gives a log cabin on the shore of a mountain lake at sunrise, with its reflection in the water.
* With the noise of seed 2 in the middle, two cabins stand side by side in the middle of the shore.
* With the noise of seed 2 at the left top, in the lower preview, a sunlit mountain peak and a bank of mist fill the left top, and the cabin moves to the right.
* The pasted noise changes the picture most where it lies, and the rest changes with it: the model draws the whole picture again from the new noise.

## KSampler Progress and KSampler Advanced Progress

`KSampler Progress (Inspire)` (`KSamplerProgress //Inspire`) and `KSampler Advanced Progress (Inspire)` (`KSamplerAdvancedProgress //Inspire`) sample as `KSampler (inspire)` and `KSamplerAdvanced (inspire)` do, and also return the latents of the steps on the way. Use them to see how a picture forms, or to make a video of it. The nodes are in **InspirePack** > **analysis**.

* `latent` is the result.
* `progress_latent` is a batch: the latent at the start of every `interval`-th step, the latent at the start of the last step, and then the result.
  * The latent of a step is its input, so the first is the noise, and the latent of the last step still holds some noise.
  * `omit_start_latent` leaves out the latent that the sampler was given. The latent of an `Empty Latent Image` decodes to a flat brown picture.
  * `omit_final_latent` leaves out the result.
* `KSampler Progress (Inspire)` has `omit_start_latent` on by default, and `KSampler Advanced Progress (Inspire)` has it off.
* The two nodes have no `batch_seed_mode` and no variation. They make the noise of a batch as `comfy` does, so with `GPU(=A1111)` or `CPU(=A1111)` their noise is that of A1111 for a single picture, not for a batch. The SDE samplers of DPM++ get the step noise of `CPU` here too: see [noise_mode](#noise_mode).
* They have no `internal_seed`. With `GPU+internal_seed` and `CPU+internal_seed`, the seed of the noise in the steps is `seed`, or `noise_seed` in `KSampler Advanced Progress (Inspire)`.
* With `denoise` below 1, `KSampler Progress (Inspire)` runs the last steps of a longer schedule, as `KSampler` does, and the progress counts those steps only.
* With a FLUX.1 model, or another model with 16 latent channels, `KSampler Advanced Progress (Inspire)` with `omit_start_latent` off runs on an `Empty Latent Image` of ComfyUI too.

[![The steps of a sampling](../workflow/ksampler-progress.png)](../workflow/ksampler-progress.png)

* The workflow samples a girl with light blue hair in a pink T-shirt, torn jeans shorts and a pink bag, among pink blossoms, with darkSushi 2.5D at 640 x 864, 30 steps of `dpmpp_2m` with `karras` and seed 2.
* `interval` 5 keeps steps 1, 6, 11, 16, 21 and 26 of 30, then the last step and the result: 8 latents.
* `VAE Decode` decodes the whole batch. `Preview Image` shows the 8 pictures: noise at first, a faint figure at step 16, and a clear picture from step 21 on.
* `Save Animated WEBP` of ComfyUI saves the 8 pictures as an animated WEBP in the `output` folder, 2 frames a second.
* `latent` gives the same pixels as `KSampler (inspire)` with the same widgets, `batch_seed_mode` `comfy` and no variation.

### Two samplers, one progress

`prev_progress_latent_opt` of `KSampler Advanced Progress (Inspire)` takes the `progress_latent` of an earlier sampler and puts it before its own.

[![One progress for two samplers](../workflow/ksampler-advanced-progress.png)](../workflow/ksampler-advanced-progress.png)

* The workflow takes the scene of the workflow above, with seed 2 and `interval` 5.
* The first sampler runs steps 1 to 15 and returns its latent with the noise left in it (`return_with_leftover_noise`). The second runs steps 16 to 30 on it, without new noise (`add_noise` off).
* The second takes the `progress_latent` of the first in `prev_progress_latent_opt`. Its `progress_latent` holds steps 1, 6, 11 and 15 of the first, steps 16, 21, 26 and 30 of its own, and the result: 9 pictures in the preview on the right.
* `omit_final_latent` is on in the first sampler and `omit_start_latent` is on in the second. Otherwise the latent after step 15 would be in the progress twice: as the result of the first, and as the start of the second.

## Scheduled CFGGuider and Scheduled PerpNeg CFGGuider

`Scheduled CFGGuider (Inspire)` (`ScheduledCFGGuider //Inspire`) is the `CFG Guider` (`CFGGuider`) of ComfyUI with a CFG that changes from `from_cfg` at the first step to `to_cfg` at the last. `Scheduled PerpNeg CFGGuider (Inspire)` (`ScheduledPerpNegCFGGuider //Inspire`) does the same for the `Perp-Neg Guider` (`PerpNegGuider`) of ComfyUI. Their `GUIDER` goes into `SamplerCustomAdvanced`. The two nodes are in **sampling** > **custom_sampling** > **guiders**.

* `sigmas` gives the steps. The node returns the `sigmas` it was given: pass them on to `SamplerCustomAdvanced`.
* `schedule` decides the CFG of each step. This table gives the CFG of each step for `from_cfg` 12, `to_cfg` 3 and 10 steps.

  | step | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
  |---|---|---|---|---|---|---|---|---|---|---|
  | `linear` | 12.0 | 11.1 | 10.2 | 9.3 | 8.4 | 7.5 | 6.6 | 5.7 | 4.8 | 3.9 |
  | `log` | 12.0 | 9.4 | 7.9 | 6.8 | 6.0 | 5.3 | 4.7 | 4.2 | 3.8 | 3.0 |
  | `exp` | 12.0 | 10.4 | 9.1 | 7.9 | 6.9 | 6.0 | 5.2 | 4.5 | 4.0 | 3.0 |
  | `cos` | 12.0 | 3.9 | 6.1 | 8.9 | 11.1 | 12.0 | 11.1 | 8.9 | 6.1 | 12.0 |

  * `linear` does not reach `to_cfg`: it would reach it one step after the last.
  * `log` and `exp` fall fast at first and slowly at the end, and reach `to_cfg` at the last step.
  * `cos` does not go from `from_cfg` to `to_cfg`. The first step and the last step use `from_cfg`. The second step is near `to_cfg`, the CFG is back at `from_cfg` halfway, and then it moves toward `to_cfg` again. The last but one step has the CFG of the third: 6.1 in the table, where the second has 3.9.
* With `from_cfg` equal to `to_cfg`, the guider gives the picture of `CFG Guider` with that CFG.
* `empty_conditioning` and `neg_scale` of the PerpNeg guider work as in `Perp-Neg Guider`.
* A sampler that calls the model between two steps, such as `dpm_2`, gets the CFG of a step next to it.

[![A plain CFG against a CFG that falls from 12 to 3](../workflow/scheduled-cfg-guider.png)](../workflow/scheduled-cfg-guider.png)

* The workflow samples a red vintage car in an old street with epiCRealism at 768 x 512, 30 steps of `dpmpp_2m` with `karras`. `RandomNoise (inspire)` gives all four samplers the noise of seed 1, with `CPU` noise.
* Each sampler has its own preview, titled with its guider, from the upper preview to the lower one in the order of the bullets.
* `CFG Guider` with CFG 12 gives speckled, oversaturated paint and gold panels on the front of the car. CFG 3 gives a duller car, closer to the camera.
* `Scheduled CFGGuider (Inspire)` falls from 12 to 3 with `log`. Its picture has the street and the car of CFG 12, with cleaner paint and less gold.
* `Scheduled PerpNeg CFGGuider (Inspire)` with the same schedule gives the layout of CFG 12 again, with gold panels. Its `empty_conditioning` is an empty prompt.

This workflow raises the CFG on SDXL from 1 to 4 with `exp`. It uses the SDXL checkpoint `MOHAWK_v20BackedVAE`: select an SDXL checkpoint that you have.

[![Scheduled CFGGuider on SDXL](../workflow/Scheduled_CFGGuider.png)](../workflow/Scheduled_CFGGuider.png)

* `RandomNoise`, `KSamplerSelect` with `dpmpp_2m_sde_gpu` and `BasicScheduler` are nodes of ComfyUI.
* `Preview Bridge (Latent)` of the Impact Pack decodes and shows the result.

## HyperTile

`HyperTile (Inspire)` (`HyperTile //Inspire`) is the `HyperTile` of ComfyUI with a `seed`. It splits the self-attention of the largest layers of the model into tiles, which makes the sampling of large pictures faster. The node is in **InspirePack** > **__for_testing**.

* `tile_size` is in pixels of the picture. A tile is at least 32 pixels.
* The node splits only the queries of the attention into tiles. The keys stay whole and are cut in the order of the rows, so a tile reads its own part of the picture only when it is a band of the full width. Narrower tiles read mostly other parts, and the result comes out softer and paler than without the node.
* A tile is a band of the full width when `tile_size` is more than half the height of the picture. With `tile_size` above half the width too, the node makes no tiles at all. Set `tile_size` between half the height and half the width, in a picture wider than tall: at 1824 x 1024, `tile_size` 576 makes three or two bands.
* For each attention call, the node picks one of the `swap_size` largest numbers of tiles that divide the size. `seed` decides the picks, where the `HyperTile` of ComfyUI picks at random.
* With `swap_size` 1 there is one choice, and `seed` changes nothing.
* `max_depth` and `scale_depth` work as in the `HyperTile` of ComfyUI.
* The picks start from `seed` at every sampling: with seed 3, then 4, then 3 again in the sampler, the two pictures of seed 3 are equal.

[![HyperTile on the second pass of a hires fix](../workflow/hypertile-inspire.png)](../workflow/hypertile-inspire.png)

* The workflow samples a young woman in a white linen dress and a straw hat in a lavender field at sunset with epiCRealism at 912 x 512, in 30 steps of `dpmpp_2m` with `karras` at `cfg` 6 and the seed 1.
* `Latent Scale (on Pixel Space)` of the Impact Pack decodes the latent, scales the picture by 2 with `lanczos` to 1824 x 1024, and encodes it again. Two second passes sample it at `denoise` 0.45 with the same seed.
* The lower second pass samples with the model of `HyperTile (Inspire)` at `tile_size` 576 and `swap_size` 2.
* The left preview shows the pass without HyperTile, the right one the pass with it. At full size the two are equally sharp: the face, the straw hat and the linen of the dress keep their detail, and only small details differ.
* On an RTX 4080, the second pass with its `VAE Decode` took 11.2 seconds without HyperTile and 8.9 seconds with it.
