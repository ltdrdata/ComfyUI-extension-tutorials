# Regional prompts

The nodes on this page give each part of the picture its own prompt: the hair, the jacket, the tie and the skirt of one woman, or two people side by side, each with her own clothes. A part is a region, given as a mask or as one color of a color mask. Other nodes on this page change the noise or the cfg of one region only.

* The nodes are in **Add Node** > `InspirePack` > `Regional`.
* The regional IPAdapter, PuLID and InstantID nodes have their own page: [Regional adapters](RegionalAdapters.md).

## Two ways to prompt regions

A color mask is a picture painted in flat colors, one color for each region. The two workflows below use the same color mask and the same four prompts for a young woman in a cafe.

* Red is the head and the hair: `a young woman with long black hair`. Blue is the upper body: `a young woman wearing a pink jacket over a white blouse`. Yellow is a small spot in the blue: `a young woman wearing a green tie`. Cyan is the lower half: `a young woman wearing a tight yellow pencil skirt`. Each prompt also says `in a cafe, upper knee`.
* The workflows hold the color mask in `Load Image (Inspire)`, which keeps the picture inside the workflow. They need no input file. See [Keep a picture in the workflow](ImagesAndBatches.md#keep-a-picture-in-the-workflow).
* To use a color mask of your own, paint it in any paint program, save it as PNG, and load it with `Load Image` of ComfyUI. See [Color masks](#color-masks) for the rules.
* The SD1.5 workflows on this page use the checkpoint `SD1.5/epicrealism_naturalSinRC1VAE.safetensors` (epiCRealism), except the second Regional CFG workflow. Select a checkpoint that you have.

### With a KSampler

`Regional Conditioning By Color Mask (Inspire)` encodes the prompt of one region. `Conditioning (Combine)` puts the regions together for one `KSampler`.

[![Regional Conditioning By Color Mask with a KSampler](../workflow/regional-conditioning.png)](../workflow/regional-conditioning.png)

* Each `Regional Conditioning By Color Mask (Inspire)` takes the color mask, one `mask_color` and one prompt.
* Three `Conditioning (Combine)` nodes join the four regions into one positive prompt for `KSampler`.
* The picture is 768 x 1104, sampled in 30 steps with `dpmpp_2m_sde` and `karras` at `cfg` 7, with the seed 7.
* The result follows the four prompts: long black hair, a pink jacket open over a white blouse, a green tie, and a tight yellow pencil skirt, in a cafe.

### With the Regional Sampler

`Regional Prompt By Color Mask (Inspire)` makes one region for the `RegionalSampler` of the [Impact Pack](https://github.com/ltdrdata/ComfyUI-Impact-Pack). Each region gets its own sampler.

[![Regional Prompt By Color Mask with the RegionalSampler](../workflow/regional-sampling.png)](../workflow/regional-sampling.png)

* The four `Regional Prompt By Color Mask (Inspire)` nodes take the pipe and the color mask, each with one `mask_color` and its prompt in `wildcard_prompt`. `CombineRegionalPrompts` joins them for `regional_prompts` of `RegionalSampler`.
* `cfg`, `sampler_name`, `scheduler` and `sigma_factor` of each region are its own. Here the regions have `cfg` 8 with `sgm_uniform`, and the samplers `dpmpp_sde`, `dpmpp_3m_sde`, `dpmpp_sde` and `dpmpp_2m_sde`.
* `KSamplerAdvancedProvider` is the base sampler, with `cfg` 5, `dpmpp_3m_sde` and `sgm_uniform`. Its prompt is `a photograph of a young woman standing on a cafe terrace, looking at viewer, upper knee`.
* `RegionalSampler` samples 25 steps with the seed 3. In the first `base_only_steps`, 3 here, the base sampler samples the whole picture and sets the woman in her place. After them, each region samples its part of the picture.
* The regions of this color mask cover the whole picture, so after the first 3 steps the base sampler has no part of its own. Keep `base_only_steps` at 1 or more: with 0, the regions start with no picture to agree on. This workflow then still gives a picture, but the yellow of the skirt also covers the blouse as a top.
* The result follows the four prompts: long black hair, a pink jacket over a white blouse, a green tie, and a tight yellow pencil skirt, in a cafe.

### Which way to take

* Take regional conditioning when one model and one set of sampler settings fit the whole picture. It needs only ComfyUI and the Inspire Pack. One `KSampler` samples the picture and places each prompt in its region.
* Take [Regional LoRA](RegionalLoRA.md) when the regions also need LoRAs of their own, and one `KSampler` with one `cfg` fits the whole picture.
* Regional conditioning, reference adapters and LoRA regions go into one sampling together: see [Regional mixing](RegionalMixing.md).
* Take the Regional Sampler when a region needs its own model, ControlNet, `cfg`, sampler or noise, with or without LoRAs of its own. It needs the Impact Pack.
* The Regional Sampler does not place the parts by itself. Each region continues the picture that the base sampler starts. Give the base sampler a prompt that fits the regions, as above, or a ControlNet, as in [Regions with a ControlNet](#regions-with-a-controlnet).
* After `base_only_steps`, each step of the Regional Sampler samples the base and then each region once. With four regions, a step samples five times.
* [Regional Sampler](../../ComfyUI-Impact-Pack/tutorial/regional_sampler.md) in the tutorial of the Impact Pack explains the sampler and its widgets.

### FLUX.1

The workflow of the Regional Sampler works with FLUX.1 dev too.

[![Regional Prompt By Color Mask with FLUX.1](../workflow/flux-regional-sampling.png)](../workflow/flux-regional-sampling.png)

* `Load Diffusion Model` loads `FLUX1/flux1-dev-fp8.safetensors`. `Load CLIP (Dual)` loads `t5xxl_fp8_e4m3fn.safetensors` and the CLIP-L text encoder `flux_clip_l.safetensors` with `type` `flux`. `Load VAE` loads `ae.safetensors`.
* FLUX.1 has no negative prompt. `Negative Cond Placeholder` of the Impact Pack goes into `negative` of `ToBasicPipe`. The samplers then give `cfg` to FLUX.1 as its guidance, here 3.5.
* The color mask has the parts of the SD1.5 workflow, but the yellow part is painted as a tie, from the collar down to the waist. With the small yellow spot of the SD1.5 color mask, FLUX.1 drew a dotted necklace or a scarf there.
* The prompts are written as sentences, as FLUX.1 reads them. The base prompt is `A photograph of a young woman standing in a cafe, yellow skirt.` The regions ask for a black ponytail, a pink jacket and a white formal blouse, a green polka dot necktie, and a yellow pencil skirt with a flower pattern. Each prompt ends with `camera shot: upper knee`.
* The base sampler and every region use `euler` and `simple`. `RegionalSampler` samples 25 steps with the seed 12121212, the first 2 with the base sampler alone.
* The result follows every prompt: a young woman standing in a cafe, with a black ponytail, a pink jacket over a white blouse, a green polka dot necktie, and a yellow pencil skirt with pink and white flowers.

## Regions with a ControlNet

A ControlNet sets the composition of the whole picture, so that each region is sampled where its prompt belongs. With the Regional Sampler, the ControlNet must reach the sampler of every region, not only the base sampler.

[![Regions with an OpenPose ControlNet](../workflow/regional-sampling-controlnet.png)](../workflow/regional-sampling-controlnet.png)

* `Load Image (Inspire): the pose` holds an OpenPose picture of two women who stand side by side: the one on the left with her elbows out and her hands at her hips, the one on the right with a hand at her chest.
* The color mask has a wide outline of each body: red for the woman on the left, blue for the woman on the right. The black around them belongs to the base sampler.
* `Apply ControlNet` puts the OpenPose ControlNet `SD1.5/control_v11p_sd15_openpose_fp16.safetensors` on the base prompt and the negative prompt, before `ToBasicPipe`. The pipe then carries the ControlNet.
* The two `Regional Prompt By Color Mask (Inspire)` nodes take that pipe, with `controlnet_in_pipe` set to **Keep**. Each region puts the ControlNet of the pipe on its own prompt.
* The base prompt is `photograph of two young women standing side by side on a city street in autumn`. The red region asks for long wavy red hair, a green knit sweater and blue jeans. The blue region asks for short black hair and a yellow raincoat.
* The negative prompt is `umbrella, black jacket, black coat, blurry, deformed, bad hands, nsfw`. Without the first three words, the model put a floating umbrella or a black jacket over the yellow raincoat.
* `RegionalSampler` samples 25 steps at 1104 x 768, the first 3 with the base sampler alone, with `dpmpp_2m_sde` and `karras`.
* The result has the woman on the left with long wavy red hair, a green knit sweater and blue jeans, her hands in her pockets, and the woman on the right with short black hair and a yellow raincoat with its hood up, a hand at her chest. Both stand on one street with autumn trees.
* With `controlnet_in_pipe` at **Override**, or with regions made from a pipe without the ControlNet, a region is sampled without the pose after the `base_only_steps`. Only the base sampler and the negative prompt keep it.
* `Remove ControlNet [RegionalPrompts] (Inspire)` takes the ControlNet out of regions that have it. It is explained in [Remove ControlNet RegionalPrompts](Prompts.md#remove-controlnet-regionalprompts).
* The Impact Pack shows the same setup with `RegionalPrompt` nodes: [regional prompt with ControlNet](../../ComfyUI-Impact-Pack/tutorial/regional_sampler.md#regional-prompt-with-controlnet).

## Regional Prompt Simple and Regional Prompt By Color Mask

`Regional Prompt Simple (Inspire)` (`RegionalPromptSimple //Inspire`) and `Regional Prompt By Color Mask (Inspire)` (`RegionalPromptColorMask //Inspire`) make one region for `RegionalSampler` and `RegionalSamplerAdvanced` of the Impact Pack. They need the Impact Pack.

* `Regional Prompt Simple (Inspire)` takes the region as a `MASK`. Any mask works: one painted in the mask editor of `Load Image`, one from a detector, or one made by other nodes.
* `Regional Prompt By Color Mask (Inspire)` takes a color mask and `mask_color`. It also returns the `MASK` of the region. See [Color masks](#color-masks).

[![Regional Prompt Simple with two rectangles](../workflow/regional-prompt-simple.png)](../workflow/regional-prompt-simple.png)

* `Create Solid Mask` makes an empty mask of 768 x 512 and a full rectangle for each animal. `Combine Masks` adds each rectangle at its place: the cat at x 40, y 150, the dog at x 400, y 90.
* One `Regional Prompt Simple (Inspire)` gives the left rectangle the prompt `a photograph of a ginger tabby cat sitting on a grey sofa`. The other gives the right rectangle `a photograph of a golden retriever sitting on a grey sofa`.
* The base prompt is `a photograph of a ginger tabby cat and a golden retriever sitting side by side on a grey sofa in a cozy living room`.
* `RegionalSampler` samples 25 steps with the seed 3, the first 8 with the base sampler alone. In those steps the base sampler sets both animals in the picture, and then each region works on its own animal. With only 3 base steps and a base prompt that names no animal, most seeds give one animal, or a dog with the stripes of a cat.
* `Upscale Image By` makes the 768 x 512 result 1.5 times larger, for the preview only.
* The result has a ginger tabby cat on the left and a golden retriever on the right, sitting side by side on a grey sofa in a living room.

The same regions can come from a color mask: paint each rectangle in its own color and select it with `Regional Prompt By Color Mask (Inspire)`.

[![Regional Prompt By Color Mask with two painted rectangles](../workflow/regional-prompt-color-mask.png)](../workflow/regional-prompt-color-mask.png)

* `Load Image (Inspire): the color mask` holds the two rectangles of the workflow above, painted on black: red for the cat, blue for the dog.
* One `Regional Prompt By Color Mask (Inspire)` takes `mask_color` `#FF0000` and the cat prompt, the other `#0000FF` and the dog prompt. The base prompt, the sampler settings and the seed are those of the workflow above.
* The regions are the same pixels as the two masks above, so the result is the same picture: the tabby cat on the left and the golden retriever on the right, both sitting.

The two nodes have these inputs.

* `basic_pipe` gives the model, the CLIP, the VAE and the negative prompt of the region.
* `wildcard_prompt` is the prompt of the region. The CLIP of the pipe encodes it, and it takes the place of the positive prompt of the pipe.
  * An empty `wildcard_prompt` keeps the positive prompt of the pipe.
  * The text takes the [wildcard syntax](../../ComfyUI-Impact-Pack/tutorial/ImpactWildcard.md) of the Impact Pack. A choice such as `{red|blue}` has no seed: it is random.
  * A LoRA written as `<lora:name:1.0>` is loaded into the model of this region only.
* `controlnet_in_pipe` decides what happens to a ControlNet on the positive prompt of the pipe.
  * **Keep** puts the ControlNet on the encoded `wildcard_prompt`.
  * **Override**, the default, leaves it out. The negative prompt of the pipe keeps its ControlNet in both cases.
  * With an empty `wildcard_prompt`, the region uses the positive prompt of the pipe as it is, with its ControlNet.
* `cfg`, `sampler_name`, `scheduler` and `sigma_factor` are the sampler settings of the region. The node makes a `KSamplerAdvancedProvider` of the Impact Pack with them.
  * `sigma_factor` multiplies the noise schedule of the region. Below 1.0 the region is denoised less, above 1.0 more.
  * `scheduler_func_opt` takes a noise schedule from a node of the Impact Pack, in place of `scheduler`.
* `variation_seed` and `variation_strength` mix the noise of another seed into the start noise inside the region. `variation_strength` 0, the default, changes nothing. `variation_method` is `linear` or `slerp`.
* The output is `REGIONAL_PROMPTS`. `CombineRegionalPrompts` of the Impact Pack joins several of them into one input for the sampler.

## Regional Conditioning Simple and Regional Conditioning By Color Mask

`Regional Conditioning Simple (Inspire)` (`RegionalConditioningSimple //Inspire`) and `Regional Conditioning By Color Mask (Inspire)` (`RegionalConditioningColorMask //Inspire`) encode a prompt with `clip` and limit it to a region. They do in one node what `CLIP Text Encode (Prompt)` and `Conditioning (Set Mask)` of ComfyUI do in two. They need no other pack.

* `Regional Conditioning Simple (Inspire)` takes the region as a `MASK`. `Regional Conditioning By Color Mask (Inspire)` takes a color mask and `mask_color`, and also returns the `MASK` of the region.

[![Regional Conditioning Simple with two rectangles](../workflow/regional-conditioning-simple.png)](../workflow/regional-conditioning-simple.png)

* The masks are the two rectangles of [Regional Prompt Simple](#regional-prompt-simple-and-regional-prompt-by-color-mask), made by `Create Solid Mask` and `Combine Masks`.
* One `Regional Conditioning Simple (Inspire)` gives the left rectangle `a photograph of a ginger tabby cat sitting on a grey sofa`, the other gives the right rectangle `a photograph of a golden retriever sitting on a grey sofa`.
* `Conditioning (Combine)` joins the two regions, and a second one adds the prompt for the whole picture, `a photograph of a cat and a dog sitting side by side on a grey sofa in a cozy living room`. Give the part outside the regions a prompt too: a run of the workflow below without a prompt for the street came out black.
* `KSampler` samples 30 steps with `dpmpp_2m_sde` and `karras` at `cfg` 7, with the seed 1. `Upscale Image By` makes the preview 1.5 times larger, as above.
* The result has a ginger tabby cat on the left and a golden retriever on the right, side by side on a grey sofa in a living room.

The workflow below changes a picture that you have: it gives two women new hair and new clothes, each her own.

[![Regional Conditioning By Color Mask on a picture](../workflow/regional-conditioning-img2img.png)](../workflow/regional-conditioning-img2img.png)

* `Load Image (Inspire): the picture to change` holds a photo of two young women cheek to cheek on a street, both with brown hair and white shirts. For a picture of your own, use `Load Image`.
* The color mask is painted over that picture: green on the hair of the woman on the left, red on the rest of her, blue on the woman on the right, and black on the street.
* `VAE Encode` turns the picture into the latent that `KSampler` starts from. `denoise` 0.7 keeps the two women where they are and lets the prompts change their hair and their clothes. The faces change a little too.
* The green region asks for green hair, the red region for a white school shirt with a navy blue necktie, the blue region for long red hair and a white blouse with a red ribbon. The black region asks for `photograph of a blurred city street`.
* Give every part of the picture a region. In a run where the street had no region, the result was a black picture.
* `Combine Conditionings` of the Impact Pack joins the four regions. The picture before is in `Load Image (Inspire)`, the result in the preview.
* `KSampler` samples 30 steps with `dpmpp_2m_sde` and `karras` at `cfg` 7.
* In the result, the woman on the left has green hair and a white school shirt with a navy necktie with white stripes. The woman on the right has red hair with a white bow, and a red ribbon at her blouse. No color crosses over to the other woman.

The two nodes have these inputs.

* `prompt` is the text of the region.
* `strength` is the weight of the prompt inside its region. Where regions overlap, the prompt with the larger strength counts more.
* `set_cond_area` decides where the model reads the prompt.
  * `default` reads it over the whole picture and applies it inside the mask.
  * `mask bounds` reads it only in the rectangle around the mask, as if that rectangle were a picture of its own.
* `dilation` of `Regional Conditioning By Color Mask (Inspire)` grows the region by that many pixels, or shrinks it with a negative value. The `MASK` output is the region after the dilation.
* `Conditioning (Combine)` of ComfyUI joins two regions. Chain it for more, or use `Combine Conditionings` of the Impact Pack, which takes any number of inputs.

## Color masks

`Regional Prompt By Color Mask (Inspire)`, `Regional Conditioning By Color Mask (Inspire)` and `Regional Seed Explorer By Color Mask (Inspire)` select their region by `mask_color`.

[![A mountain lake from a color mask of four colors](../workflow/color-masks.png)](../workflow/color-masks.png)

* `Load Image` loads [color-mask-mountain-lake.png](../images/inputs/color-mask-mountain-lake.png), a color mask of 768 x 512 painted in four flat colors: sky blue for the sky, grey for the mountains, green for the forest and blue for the lake. Save it into the `input` folder of ComfyUI first.
* Each `Regional Conditioning By Color Mask (Inspire)` takes one color, and `mask_color` is written in all three ways: the color names `skyblue` and `forestgreen`, the hex code `#808080`, and `255`, the decimal number of `#0000FF`.
* The `MASK` output of each node goes to a mask preview titled with its region and its `mask_color`. The white part is the region.
* The regions ask for `a clear blue sky with a few white clouds`, `a high wall of snow-capped rocky mountain peaks`, `a dense pine forest on the lake shore` and `a calm turquoise lake`, each followed by `, landscape photograph of a mountain lake`.
* `Combine Conditionings` of the Impact Pack joins the four regions and the prompt for the whole picture, `landscape photograph of a mountain lake in the alps, summer, sunny day`.
* `KSampler` samples 30 steps with `dpmpp_2m_sde` and `karras` at `cfg` 7, with the seed 3.
* The result follows the color mask: a blue sky with a few white clouds above a high wall of snow-capped rocky peaks, a dense pine forest along the shore, and a calm turquoise lake that mirrors the mountains.

* `mask_color` takes a hex code such as `#0000FF` or `#0000ff`, a color name such as `blue`, or the decimal number of the color, such as `255` for `#0000FF`.
* A pixel belongs to the region only when its color, rounded to 8 bits for each channel, equals `mask_color` exactly. One step off, such as `#FE0000` for red, selects nothing. A pixel of a mixed color belongs to no region.
* Paint with a hard brush, turn anti-aliasing off, and save the file as PNG. JPEG changes the colors a little: saved as JPEG, the color mask above gives empty masks for the sky and the lake, and masks with holes along the edges for the mountains and the forest. A soft brush or a blurred edge leaves pixels of mixed colors at the edges.
* Each pixel has one color, so the regions of one color mask cannot overlap. For regions that overlap, give a mask of its own to each Simple node.
* A text that is no color, such as `#GG0000` or `reddish`, stops the node with `Invalid mask_color value. mask_color should be a color value for RGB`.
* The samplers scale a mask to the size of the latent. Paint the color mask at the size of the picture, or at least at its aspect ratio.
* `Color Map To Masks (Inspire)` turns every color of a color map into a mask of its own. See [Masks from a color map](ImagesAndBatches.md#masks-from-a-color-map).

## Regional Seed Explorer By Mask and By Color Mask

`Regional Seed Explorer By Mask (Inspire)` (`RegionalSeedExplorerMask //Inspire`) and `Regional Seed Explorer By Color Mask (Inspire)` (`RegionalSeedExplorerColorMask //Inspire`) mix the noise of other seeds into a noise picture, inside a region only. Use them to try other versions of one part of a picture that you like, such as the pose of the legs, and keep the rest.

* `Regional Seed Explorer By Mask (Inspire)` takes the region as a `MASK`. `Regional Seed Explorer By Color Mask (Inspire)` takes a color mask and `mask_color`.
* `noise` takes a `NOISE_IMAGE` from `Seed Explorer (Inspire)` or from another Regional Seed Explorer.
* The result goes to `noise_opt` of `KSamplerAdvanced (inspire)` or `KSamplerAdvanced [pipe] (inspire)`. See [Seed Explorer](Samplers.md#seed-explorer) and [KSampler and KSamplerAdvanced](Samplers.md#ksampler-and-ksampleradvanced).

[![Regional Seed Explorer on the legs of a picture](../workflow/regional-seed.png)](../workflow/regional-seed.png)

* The checkpoint is the SDXL model `SDXL/MOHAWK_v18VAEBaked.safetensors`. The picture is 768 x 1344, sampled in 28 steps with `dpmpp_sde` and `karras` at `cfg` 3.5.
* `Seed Explorer (Inspire)` makes the noise of the seed 265017402 with `noise_mode` `GPU(=A1111)`. `ToBasicPipe` of the Impact Pack carries the model and the prompts to four `KSamplerAdvanced [pipe] (inspire)` nodes, which sample through `noise_opt` with the same settings.
* `Load Image (Inspire): the picture, the region erased` holds the picture of the seed at half size, with the legs and the puddle cut out, as the mask editor of `Load Image` leaves it. Its `MASK` output is 1 where the picture is transparent. The mask preview shows it.
* Three `Regional Seed Explorer By Mask (Inspire)` nodes take that mask. `enable_additional` is true, so each mixes its `additional_seed`, 1, 2 or 4, at `additional_strength` 0.4 into the noise of the legs.
* Each picture has its own preview, from the left: the seed alone, then the seeds 1, 2 and 4.
* In each variation the legs take another pose: with seed 1 one foot steps behind the other in the splash, with seed 2 the other leg kicks back, with seed 4 she takes a long stride. Her face, her clothes and the street stay as they were.
* The variation changes the noise inside the mask only, but the model draws the whole picture from that noise, so the rest changes a little too: the arms move a bit and people in the street come and go. A larger mask or a larger strength changes the rest more. In runs with the upper body or the street around her head as the region, the whole picture changed as much as the region.

`Regional Seed Explorer By Color Mask (Inspire)` works the same, with a color mask and `mask_color` in place of the mask.

[![Regional Seed Explorer By Color Mask on the legs of a picture](../workflow/regional-seed-color-mask.png)](../workflow/regional-seed-color-mask.png)

* The scene, the model and the noise are those of the workflow above.
* `Load Image (Inspire): the color mask` holds a color mask of the size of the picture: red above, blue over the legs and the puddle.
* `Regional Seed Explorer By Color Mask (Inspire)` takes `mask_color` `#0000FF`, and mixes the seed 1 at 0.4 into the noise of the blue part. Its `MASK` output, at the size of the color mask, goes to the mask preview.
* The left preview is the seed alone, the right one the variation: the legs take another pose, one foot behind the other in the splash, and the rest of the picture stays.

The two nodes have these inputs.

* `seed_prompt` lists `seed:strength` items, separated by commas, such as `7:0.30, 12:0.10`. Each item mixes the noise of its seed into the noise inside the mask, in the order of the list.
  * Line breaks are removed.
  * Every item needs a strength, the first one too: these nodes have no first seed, because the noise comes in through `noise`. There is no default, because at strength 1 an item replaces the noise of the region so far.
  * An item that is not `seed:strength`, such as `7`, is skipped, and the log of ComfyUI names it: `[Inspire Pack] Seed Explorer: skipped '7' of seed_prompt. A variation needs a strength: write it as 'seed:strength', such as '8:0.1'.`
  * An item with a word in place of a number is skipped too, and the log shows one line: `[Inspire Pack] Seed Explorer: skipped 'seven:0.3' of seed_prompt. The seed and the strength of a variation must be numbers, such as '8:0.1'.`
* `enable_additional` true adds `additional_seed:additional_strength` after the list.
* The **Add to prompt** button writes `additional_seed:additional_strength` at the end of `seed_prompt`, and adds 1 to `additional_seed`. Click it to keep a variation that you liked and try the next seed.
* `noise_mode` decides where the noise of the seeds is made: `CPU`, or `GPU(=A1111)` on the GPU as A1111 makes it. The two give different noise.
* `variation_method` is `linear` or `slerp`.
* The mask is scaled to the size of the latent, which is 8 times smaller than the picture. Where the scaled mask lies between 0 and 1, such as along a blurred edge, the variation is mixed in by the value of the mask: at 0.5 the noise there is half the noise with the variation and half the noise without it. A blurred mask varies the region as a hard mask does.

## Regional CFG

`Regional CFG (Inspire)` (`RegionalCFG //Inspire`) gives each part of the picture its own cfg. It takes a `MODEL` and a `MASK`, and returns the model with a cfg that the mask multiplies at each pixel. A part with a low cfg follows its prompt less.

Both workflows below sample a picture at `cfg` 15 twice with the same seed, with and without Regional CFG. The color mask has a red arch in the middle, a green band around it and black around both.

* `ToBasicPipe` of the Impact Pack carries the model, the CLIP, the VAE and the prompts. `KSampler (pipe)` samples that pipe as it is: the picture without Regional CFG.
* `FromBasicPipe_v2` takes the model out of the pipe, `Regional CFG (Inspire)` changes it, and `Edit BasicPipe` puts it back into the pipe of the second `KSampler (pipe)`: the picture with Regional CFG.
* `Color Mask To Depth Mask (Inspire)` and `Gaussian Blur Mask` of the Impact Pack make the mask from the color mask. The mask preview next to them shows it.
* Each result has its own preview: on the left with Regional CFG, on the right without it.

[![Regional CFG with regional conditioning](../workflow/RegionalCFG-RegionalConditioning.png)](../workflow/RegionalCFG-RegionalConditioning.png)

* The checkpoint is the SDXL model `SDXL/MOHAWK_v20BackedVAE.safetensors`. The picture is 768 x 1152, sampled in 25 steps with `euler` and `karras`.
* Three `Regional Conditioning By Color Mask (Inspire)` nodes give the black `starry night`, the red arch `photograph of a girl` and the green band `fire`. `Combine Conditionings` of the Impact Pack joins them for the pipe.
* The `spec` lines of `Color Mask To Depth Mask (Inspire)` are `#000000:0.5`, `#FF0000:0.6` and `#00FF00:0.2`. `Gaussian Blur Mask` softens the edges, with `sigma` 20.
* `Regional CFG (Inspire)` takes the model and that mask. The girl gets `cfg` 9, the fire 3 and the night 7.5.
* On the left, with Regional CFG, the girl stands in a painted starry night, with thin flames around her hair.
* On the right, with `cfg` 15 everywhere, the fire becomes large flat flames, the colors burn, and the picture turns into a poster.

[![Regional CFG with a mask from Color Mask To Depth Mask](../workflow/RegionalCFG-ColorMaskToDepthMask.png)](../workflow/RegionalCFG-ColorMaskToDepthMask.png)

* The checkpoint is `SD1.5/realcartoonRealistic_v13.safetensors`. The picture is 512 x 768, sampled in 25 steps with `euler` and `karras`, with the one prompt `(best quality:1.4), 1girl, fashionable`.
* The `spec` lines are `#000000:0.2`, `#FF0000:1.0` and `#00FF00:0.6`, with `base_value` 0.2, and `Gaussian Blur Mask` has `sigma` 9. The girl in the middle gets `cfg` 15, the band around her 9 and the rest 3.
* On the left, with Regional CFG, the girl stands in front of a street with a shop window.
* On the right, with `cfg` 15 everywhere, the same girl stands on a flat grey background, with harder colors.
* Use Regional CFG to keep a high `cfg` where the subject is and let the rest of the picture follow the prompt less.

The node works as follows.

* Where the mask is 1, the sampler uses its `cfg` in full. Where the mask is 0.5, it uses half of it.
* Where the mask is 0, the model follows the negative prompt only.
* The mask is scaled to the size of the latent.
* The node has no widgets. Put it between the model and the sampler.
* It sets the cfg function of the model. `RescaleCFG` of ComfyUI sets the same function, so of the two only the one applied last works.

## Color Mask To Depth Mask

`Color Mask To Depth Mask (Inspire)` (`ColorMaskToDepthMask //Inspire`) turns the colors of a color mask into one mask with a value for each color. Its mask suits `Regional CFG (Inspire)` and any other node that reads a mask as a strength.

[![Color Mask To Depth Mask: the lake of Color masks turned to winter, region by region](../workflow/color-mask-to-depth-mask.png)](../workflow/color-mask-to-depth-mask.png)

* `Load Image: the lake in summer` loads [mountain-lake-summer.png](../images/inputs/mountain-lake-summer.png), the result of [Color masks](#color-masks). `Load Image: the color mask` loads its color mask, [color-mask-mountain-lake.png](../images/inputs/color-mask-mountain-lake.png). Save both into the `input` folder of ComfyUI first.
* The `spec` lines give the lake `#0000FF:1.0`, the forest `#228B22:0.8`, the mountains `#808080:0.3` and the sky `#87CEEB:0.1`. The mask preview shows the lake white, the forest light grey, the mountains dark grey and the sky nearly black.
* `Differential Diffusion` and `Set Latent Noise Mask` of ComfyUI read the mask as how much of the sampling each part gets: the lake is sampled from the first step, and the sky joins only at the end and keeps nearly all of its look.
* `KSampler` samples the summer picture with epiCRealism at `denoise` 0.8, in 30 steps of `dpmpp_2m_sde` with `karras` at `cfg` 7, with the seed 2 and the prompt `landscape photograph of a mountain lake in the alps in winter, deep snow on the lake shore, snow-covered pine trees, sunny day`.
* In the result, the lake changes most: deep snow covers the near shore, with snow-covered pine trees in it. The forest keeps its place, with snow on the trees near the water. The peaks keep their shape and their rocks and get a little more snow, and the sky keeps the clouds of the summer picture.

* `spec` has one line for each color, in the form `#RRGGBB:value`, such as `#FF0000:1.0`.
  * A line such as `red:1.0`, `#FF0000 1.0` or `#FF0000:.5` does not have that form. It is skipped, and the log of ComfyUI names it: `[Inspire Pack] Color Mask To Depth Mask: skipped 'red:1.0' of spec, which is not '#RRGGBB:value'.` An empty line is skipped without a message.
  * The value is a number of 0 or more. A value above 1 becomes 1.
* `base_value` is the value where none of the colors of `spec` is.
* `dilation` grows each color of `spec` by that many pixels, or shrinks it with a negative value.
* `flatten_method` decides how the lines of `spec` and `base_value` come together.
  * `override`: each line covers `base_value` and the lines above it, except where its value is 0.
  * `max`: the largest value counts.
  * `sum`: the values add up, `base_value` included, up to 1.
  * The colors of a color mask do not overlap. The three methods differ only where `dilation` makes colors overlap, and in how `base_value` counts.
* The default `spec`, `#FF0000:1.0` and `#000000:1.0`, gives 1.0 to red and to black.
* The output is one mask at the size of the color mask.
* For soft edges between the values, blur the mask, for example with `Gaussian Blur Mask` of the Impact Pack, as both Regional CFG workflows above do.
