# Sampling SEGS step by step

A Detailer does four things in one node: it enlarges each detected region,
samples it, brings it back to its size and pastes it. Three nodes do the same
work apart:

| Node | Its part of the work |
| --- | --- |
| `Prepare SEGS for Sampling` (`ImpactPrepareSEGSForSampling`) | Enlarges the picture of each SEG and encodes it. |
| `KSampler (Advanced/SEGS)` (`ImpactKSamplerAdvancedSEGS`) | Samples a range of steps of each SEG, as `KSampler (Advanced)` samples a range of steps of a latent. |
| `SEGSPaste` | Brings each picture back to the size of its region and pastes it into the image. |

What goes from one node to the next is an ordinary `SEGS`. So several samplers
can follow each other, each with its own model, prompt and sampler. Any node
that takes SEGS can stand between two of them. And the latent and the picture
of each SEG can pass through the latent and image nodes of ComfyUI on the way.

This page is for users who know the [Detailers](detailers.md),
[SEGS](segs.md) and `KSampler (Advanced)` of ComfyUI. Start with
[The three stages](#the-three-stages), then go to the task you have.

| What you want to do | Section |
| --- | --- |
| Get what `SEGSDetailer` gives, in three nodes | [The three stages](#the-three-stages), [The settings of SEGSDetailer in these nodes](#the-settings-of-segsdetailer-in-these-nodes) |
| Choose the size each region is sampled at | [The size a SEG is sampled at](#the-size-a-seg-is-sampled-at) |
| Sample only the mask, or the whole crop region | [What is sampled: the noise mask](#what-is-sampled-the-noise-mask) |
| Choose how much a region changes | [The range of steps](#the-range-of-steps) |
| Sample the first steps with one model and the rest with another | [A model for each part of the steps](#a-model-for-each-part-of-the-steps) |
| Sample a region several times, weaker each time | [Several samplings in a row](#several-samplings-in-a-row) |
| Give each detection its own prompt or model | [A prompt for each SEG](#a-prompt-for-each-seg) |
| Prepare detections with different settings | [Prepare SEGS apart and sample them together](#prepare-segs-apart-and-sample-them-together) |
| Sample each region at a resolution the model was trained on | [Sample at listed resolutions](#sample-at-listed-resolutions) |
| Put a latent or image node between two stages | [Work on the latent or the picture of a SEG](#work-on-the-latent-or-the-picture-of-a-seg) |
| Use a NOISE, SAMPLER or SIGMAS node | [Noise, sampler and schedule from other nodes](#noise-sampler-and-schedule-from-other-nodes) |
| Hold the shapes of a region while it is redrawn | [A ControlNet for the SEGS](#a-controlnet-for-the-segs) |
| Change crop regions and masks | [Hooks at the detector](#hooks-at-the-detector) |
| Sample again when a picture comes out black | [Sample again in a loop](#sample-again-in-a-loop) |
| Do what a detailer hook does | [Each detailer hook, with these nodes](#each-detailer-hook-with-these-nodes) |

Click a workflow picture to open the original PNG, then save it and drag it onto
ComfyUI to load its nodes, connections and settings. Put the example image that
a section names in the `input` folder of ComfyUI. Where a loader names a model
you do not have, select one of yours.

## The three stages

[![Prepare SEGS for Sampling, KSampler (Advanced/SEGS) and SEGSPaste detail a small face](../workflow/segs-sampling-basic.png)](../workflow/segs-sampling-basic.png)

* The example image is [segs-sampling-fisherman.png](../images/inputs/segs-sampling-fisherman.png), 832 x 480: a fisherman far from the camera, with a small, soft face.
* `BBOX Detector (SEGS)` finds the face with `bbox/face_yolov8m.pt`. The box is 46 x 49 pixels, and with `crop_factor` 3 the crop region is 135 x 142.
* `Prepare SEGS for Sampling` enlarges that crop to 728 x 768 and encodes it with the VAE of the checkpoint. The preview `the picture of the SEG as it is prepared` shows the enlarged crop: the same soft face, larger.
* `KSampler (Advanced/SEGS)` samples the steps 20 to 40 of a schedule of 40, with the model and the prompts of `basic_pipe`. The preview `the picture of the SEG as it is sampled` shows the face at 728 x 768 with skin, eyes and beard drawn.
* `SEGSPaste` brings the sampled picture back to 135 x 142 and pastes it into the image through the mask of the SEG.
* `basic_pipe` holds `SDXL/aetherverseXL_v10.safetensors` and its prompts. `ToBasicPipe` makes it.

![The face in the image before and after, and the crop as it is prepared and as it is sampled](../images/segs-sampling-basic.jpg)

### What a SEG carries at each stage

| The SEGS of | Picture of the SEG | Latent of the SEG |
| --- | --- | --- |
| a detector | The crop of the image, at the size of the crop region. Some nodes give none. | none |
| `Prepare SEGS for Sampling` | The crop, enlarged to the size it is sampled at | The encoded picture, with the noise mask |
| `KSampler (Advanced/SEGS)` that returns with leftover noise | As it came in | The latent with the noise that is left |
| `KSampler (Advanced/SEGS)` that returns without leftover noise | The sampled picture, at the size it was sampled at | The sampled latent |

* `SEGSPreview`, `SEGSToImageList` and `Picker (SEGS)` show the picture. Between `Prepare SEGS for Sampling` and `SEGSPaste` they show it at the size it is sampled at.
* A node that returns with leftover noise does not decode. Put the preview after the node that ends the sampling.
* `SEGSPaste` pastes the picture of each SEG. It brings a picture of another size back to the size of its region first.

### The settings of SEGSDetailer in these nodes

The three nodes give the picture of `SEGSDetailer` and `SEGSPaste`, pixel for pixel, with these settings:

| `SEGSDetailer` | These nodes |
| --- | --- |
| `guide_size`, `guide_size_for`, `max_size`, `force_inpaint`, `noise_mask`, `noise_mask_feather` | The same widgets of `Prepare SEGS for Sampling` |
| `seed` | `noise_seed` of the sampler, one higher: `SEGSDetailer` samples with `seed + 1` |
| `steps` and `denoise` | `steps` is `steps / denoise`, rounded down, and `start_at_step` is that number less `steps`. 20 steps at `denoise` 0.5 are `steps` 40 and `start_at_step` 20. 20 steps at `denoise` 0.4 are `steps` 50 and `start_at_step` 30. |
| `cfg`, `sampler_name`, `scheduler`, `basic_pipe`, `inpaint_model`, `scheduler_func_opt` | The same inputs of the sampler |
| `cycle` 2 | Two samplers in a row with the same settings, the second with the next seed. See [Several samplings in a row](#several-samplings-in-a-row). |
| `refiner_basic_pipe_opt` and `refiner_ratio` | A second sampler with the pipe of the refiner. See [A model for each part of the steps](#a-model-for-each-part-of-the-steps). With `refiner_ratio` 0.5 of the 20 steps above, the first sampler ends at step 30 and the second starts there. |
| `batch_size` 2 | Two samplers side by side on the same prepared SEGS, with two seeds, joined by `SEGS Concat` |

## Prepare SEGS for Sampling

* `image`: the image that the SEGS belong to. `SEGSPaste` gets the same image.
* `segs`: the SEGS to prepare. A SEG that carries a picture is prepared from that picture. A SEG without one is prepared from its crop of `image`.
  * The SEGS of the Ultralytics detectors carry the crop of the image they detected on. When `image` is another picture than that one, such as an upscaled copy, give the SEGS its crops with `Set Default Image for SEGS`, or take the old ones out with `Remove Image from SEGS` ([The image a SEG carries](segs.md#the-image-a-seg-carries)).
* `vae`: encodes the enlarged pictures. Use the VAE of the `basic_pipe` that samples them.
* `resolutions`: see [Sample at listed resolutions](#sample-at-listed-resolutions). It is an advanced input. With Nodes 2.0 it is folded away with the advanced inputs of the node.

### The size a SEG is sampled at

`guide_size`, `guide_size_for` and `max_size` set the size, as in the Detailers:

1. `guide_size_for` `bbox`: the crop is enlarged until the short side of the box is `guide_size`. `crop_region`: until the short side of the crop region is `guide_size`.
2. When the long side of the enlarged crop is then above `max_size`, the crop is enlarged less, until its long side is `max_size`.
3. Both sides are rounded down to what the VAE takes, a multiple of 8 for most models.

A larger size gives the model more pixels to draw detail in, and takes more time and memory.

[![Three Prepare SEGS for Sampling nodes give one face three sizes](../workflow/segs-sampling-size.png)](../workflow/segs-sampling-size.png)

* The face of the fisherman has a box of 46 x 49 and a crop region of 135 x 142.
* `guide_size` 512 for the `crop_region`: the short side of the crop region, 135, becomes 512. The picture is 512 x 536.
* `guide_size` 512 for the `bbox`, `max_size` 768: the short side of the box, 46, would become 512, and the crop about 1500 pixels wide. `max_size` stops it at 728 x 768.
* The same with `max_size` 1024: 968 x 1024.
* The three samplers have the same settings. The larger the picture, the finer the skin and the beard come out.

![One face sampled at 512 x 536, 728 x 768 and 968 x 1024](../images/segs-sampling-size.jpg)

### What is sampled: the noise mask

* `noise_mask` enabled: the latent of each SEG gets the mask of the SEG as its noise mask. The sampler changes the masked part and keeps the rest of the crop region as it is. The rest still counts: the model sees it while it draws the masked part.
* `noise_mask` disabled: the sampler changes the whole crop region.
* `noise_mask_feather`: blurs the edge of the noise mask by that many pixels. Above 0 the sampler also gives its model Differential Diffusion for these SEGS, as the Detailers do, so the change fades out across the blurred edge. At 0 the edge is hard.
* `SEGSPaste` pastes through the mask of the SEG in both cases. Without a noise mask, what is sampled outside the mask is not pasted.

[![The same face prepared with and without a noise mask](../workflow/segs-sampling-noise-mask.png)](../workflow/segs-sampling-noise-mask.png)

* Both `Prepare SEGS for Sampling` nodes enlarge the face to 728 x 768. The samplers have the same settings.
* With `noise_mask` enabled, the face is drawn again, and the jacket and the sky around it stay the enlarged crop.
* With `noise_mask` disabled, the whole crop is drawn again: the jacket gets another cut, and a horizon appears behind the man.
* `the result of noise_mask disabled` pastes that picture. Only the part under the mask of the SEG, the face, goes into the image.

![The crop as it is prepared, sampled with a noise mask and sampled without one](../images/segs-sampling-noise-mask.jpg)

### SEGs that are not sampled

* `force_inpaint` enabled: every SEG is prepared. One that is already larger than `guide_size` asks for is prepared at its own size.
* `force_inpaint` disabled: such a SEG is left out. It passes through the samplers as it is, and `SEGSPaste` pastes the picture it has.
* A SEG with an empty mask is left out too.

### Nodes between Prepare and the sampler

* Nodes that filter, pick or join SEGS keep what is prepared: the `SEGS Filter` nodes, `Picker (SEGS)`, `SEGS Concat`.
* Nodes that change the mask, the box or the ControlNet of a SEG keep it too, such as `Dilate Mask (SEGS)` and `ControlNetApply (SEGS)`. The noise mask follows a mask that is changed.
* A node that gives a SEG another picture or another crop region drops what is prepared, such as `Set Default Image for SEGS` and `Apply Crop Region Hook (SEGS)`. Put such a node before `Prepare SEGS for Sampling`, or prepare again after it.

## KSampler (Advanced/SEGS)

* `segs`: SEGS of `Prepare SEGS for Sampling`, or of another `KSampler (Advanced/SEGS)`.
* `basic_pipe`: the model and the prompts of the steps of this node. Its VAE decodes the pictures when the node returns without leftover noise.
  * When a conditioning holds a mask or a ControlNet of ComfyUI, each SEG gets the part inside its crop region, as in the Detailers ([Inputs the Detailers share](detailers.md#inputs-the-detailers-share)).
* `noise_seed`: every SEG of the SEGS is sampled with this seed.
* `cfg`, `sampler_name`, `scheduler`: as in `KSampler (Advanced)`.
* `inpaint_model`: enable it when the model of `basic_pipe` is an inpainting model. The node then gives the model the picture and the noise mask of each SEG, as the Detailers do. It needs SEGS that were prepared with `noise_mask` enabled.
* `scheduler_func_opt`, `sampler_opt`, `noise_opt`: see [Noise, sampler and schedule from other nodes](#noise-sampler-and-schedule-from-other-nodes).
* The node does not scale. The size was set by `Prepare SEGS for Sampling`.

### The range of steps

`steps`, `start_at_step` and `end_at_step` work as in `KSampler (Advanced)`:

* `steps` is the length of the whole schedule, from pure noise to a clean picture.
* The node samples the steps from `start_at_step` to `end_at_step`. `end_at_step` 10000 means to the end.
* `start_at_step` takes the place of `denoise`. A sampling that starts at step 0 draws a new picture. The later it starts, the more of the prepared picture stays. Starting at step 20 of 40 changes as much as `denoise` 0.5, at step 30 as much as `denoise` 0.25.
* A `start_at_step` at or after `steps` samples nothing.

[![One prepared face sampled from step 10, from step 20 and from step 30](../workflow/segs-sampling-start-steps.png)](../workflow/segs-sampling-start-steps.png)

* Three samplers take the same prepared SEGS, with `steps` 40 and the same seed. Only `start_at_step` differs.
* From step 10 the face is drawn anew: sharp, and with other features than the man in the picture had.
* From step 20 the features stay, and skin and beard get detail.
* From step 30 the picture stays close to the enlarged crop, and soft.

![The prepared crop, and the crop sampled from step 10, 20 and 30](../images/segs-sampling-start-steps.jpg)

### Begin a sampling, go on with it, or end it

`add_noise` and `return_with_leftover_noise` say how the node joins the nodes around it:

| The node | `add_noise` | `return_with_leftover_noise` |
| --- | --- | --- |
| does a whole sampling alone | enable | disable |
| begins a sampling that another node goes on with | enable | enable |
| goes on with it, and another node follows | disable | enable |
| ends it | disable | disable |

* `add_noise` enable: a sampling begins here. The node adds the noise of its `start_at_step` to the latent. That also holds for SEGS that were sampled before: the node begins another sampling on their result.
* `add_noise` disable: the node adds no noise and goes on from its `start_at_step`. The latent must hold the noise of that step already: the leftover noise of the node before, or noise that you put in ([Add noise between two samplings](#add-noise-between-two-samplings)).
* `return_with_leftover_noise` enable: the node stops at `end_at_step` and keeps the noise that is left in the latent. It does not decode, and the picture of each SEG stays as it came in.
* `return_with_leftover_noise` disable: the latent has no noise left after the node, and the node decodes it into the picture of each SEG. When `end_at_step` is before the end of the schedule, the last step of the node takes out all the noise that is left.
* The nodes of one sampling share `steps` and `scheduler`, and each starts at the step where the one before ended.
* The part of the crop outside the noise mask stays the prepared picture through all nodes of a row.

### Seeds in a row of samplers

* Give each node of a row another `noise_seed`. Samplers that draw noise in each step, such as `euler_ancestral`, would draw the same noise again with the seed of the node before.
* The `dpmpp` SDE samplers are the exception: give the nodes of one sampling the same seed with them.

## A model for each part of the steps

[![Two KSampler (Advanced/SEGS) nodes share one sampling: model A for steps 20 to 30, model B from step 30](../workflow/segs-sampling-two-models.png)](../workflow/segs-sampling-two-models.png)

* `Prepare SEGS for Sampling` prepares the face of the fisherman as in [The three stages](#the-three-stages).
* The first sampler has `basic_pipe` with model A, `SDXL/aetherverseXL_v10.safetensors`. It begins the sampling: `add_noise` enable, `start_at_step` 20, `end_at_step` 30, `return_with_leftover_noise` enable.
* The second has a pipe with model B, `SDXL/juggernautXL_juggernautX.safetensors`. `Edit BasicPipe` makes it from the first pipe by replacing the model. It ends the sampling: `add_noise` disable, `start_at_step` 30, `end_at_step` 10000, `return_with_leftover_noise` disable. It has its own `cfg`, 4, and its own seed.
* Both have `steps` 40 and the same `scheduler`. The two models must share a latent space: here both are SDXL models.
* A preview between the two nodes would show the prepared picture, because the first node does not decode.
* Each node can have its own prompts, `cfg`, `sampler_name`, `sampler_opt` and seed. More than two nodes can share one sampling the same way.

![The face sampled by model A alone, and by model A then model B](../images/segs-sampling-two-models.jpg)

## Several samplings in a row

Each sampler of the row begins a sampling of its own on the result of the one before: `add_noise` enable and `return_with_leftover_noise` disable in every node. The latent goes from node to node as it is, without a decode and an encode in between.

[![Three samplings in a row, from step 16, 22 and 28, with a preview after each](../workflow/segs-sampling-cycles.png)](../workflow/segs-sampling-cycles.png)

* The three samplers start at step 16, 22 and 28 of 40: each changes less than the one before. That is the work of a Detailer with `cycle` 3 and a denoise schedule from 0.6 to 0.3.
* Their seeds are 1103, 1104 and 1105.
* `SEGSToImageList` and `Preview Image` after each node show the picture after that sampling. Every node of such a row decodes, so every stage can be seen, kept or pasted.
* Each node of the row can have another model, prompt or sampler as well.

![The face after the first, the second and the third sampling](../images/segs-sampling-cycles.jpg)

## A prompt for each SEG

A sampler gives all its SEGS one prompt. To give detections their own prompts, models or LoRAs, split the prepared SEGS, sample each part with its own `basic_pipe`, and join the parts before `SEGSPaste`.

[![Prepared SEGS split by a filter, each part sampled with its own prompt, joined with SEGS Concat](../workflow/segs-sampling-prompts.png)](../workflow/segs-sampling-prompts.png)

* The example image is [segs-sampling-pier.png](../images/inputs/segs-sampling-pier.png), 1216 x 832: an old man and a young woman on a pier, with small faces.
* `Prepare SEGS for Sampling` prepares both faces. `SEGS Filter (ordered)` with `target` `x1`, `ascending`, `take_start` 0 and `take_count` 1 gives the face at the left, the man's, at `filtered_SEGS` and the other at `remained_SEGS`. The filter keeps what is prepared.
* Two `Edit BasicPipe` nodes make a pipe for each face from the first one by replacing the positive prompt. The man's prompt names a white beard, a flat cap and round glasses. The woman's names long dark hair, red lipstick and freckles.
* Each part goes through its own sampler, from step 14 of 40. `SEGS Concat` joins the two results, and `SEGSPaste` pastes them.
* With a prompt for each face, the man gets the round glasses and stays the man he was, and the woman gets the red lipstick.
* The third sampler takes both faces with one prompt, `close-up photo of a face`, from the same step. There the man comes out as another man.

![The two faces sampled with one prompt, and with a prompt for each](../images/segs-sampling-prompts.jpg)

## Prepare SEGS apart and sample them together

SEGS that were prepared with different settings can be joined with `SEGS Concat` and go through one sampler. Each SEG is sampled at the size it was prepared at.

[![Two Prepare SEGS for Sampling nodes with different sizes, joined with SEGS Concat before one sampler](../workflow/segs-sampling-apart.png)](../workflow/segs-sampling-apart.png)

* `SEGS Filter (ordered)` splits the two faces of [segs-sampling-pier.png](../images/inputs/segs-sampling-pier.png) before they are prepared: the face at the left, and the rest.
* The first `Prepare SEGS for Sampling` has `guide_size` 512 and `max_size` 768 and prepares the man's face at 632 x 768. The second has `guide_size` 768 and `max_size` 1024 and prepares the woman's smaller face at 632 x 1024.
* `SEGS Concat` joins the two, one `KSampler (Advanced/SEGS)` samples both, and `SEGSPaste` pastes both.
* The same way, one part can have a noise mask and the other none, or one part its own `resolutions`.

## Sample at listed resolutions

`resolutions` of `Prepare SEGS for Sampling` makes each SEG be sampled at one of the sizes that you list, such as the sizes a model was trained on.

* Write each resolution as `WIDTHxHEIGHT`. New lines, spaces and commas separate the entries. An entry of another form stops the node with an error that names it.
* Left empty, `guide_size` and `max_size` set the size.
* For each SEG the node takes the listed resolution whose shape is closest to the crop region. It grows the crop region on one side until it has that shape, inside the image, and scales the crop to that resolution. The crop is not stretched.
* `guide_size` and `max_size` then no longer set the size. With `force_inpaint` disabled they still decide which SEGs are left out.
* With one resolution in the list, every SEG is sampled at it.

[![Two faces, each sampled at the SDXL resolution closest to its crop region, and both at one resolution](../workflow/segs-sampling-resolutions.png)](../workflow/segs-sampling-resolutions.png)

* The upper `Prepare SEGS for Sampling` holds five resolutions of SDXL: `1024x1024`, `896x1152`, `1152x896`, `832x1216` and `1216x832`.
* The crop region of the woman is 90 x 145 and gets the shape of `832x1216`. The crop region of the man is 135 x 163 and gets the shape of `896x1152`. `SEGSPreview` shows both prepared crops, with the mask in full light.
* The sampler samples the woman's face at 832 x 1216 and the man's at 896 x 1152.
* The lower `Prepare SEGS for Sampling` holds one resolution, `768x768`. Both crop regions grow to squares, and both faces are prepared at 768 x 768.

## Work on the latent or the picture of a SEG

The latent and the picture of a SEG can leave the SEGS, pass through other nodes and come back:

1. `Decompose (SEGS)` gives one element (`SEG_ELT`) for each SEG. The nodes after it run once for each SEG.
2. `From SEG_ELT` returns the parts of an element: among them `cropped_image`, `cropped_mask` and `latent`.
3. Other nodes change the latent or the picture.
4. `Edit SEG_ELT` puts a latent back at `latent_opt` and a picture at `cropped_image_opt`.
5. `Assemble (SEGS)` makes SEGS of the elements again.

[Single SEGs](segs.md#single-segs) describes these nodes. What counts for sampling:

* The sampler samples the latent. It reads the picture only for `inpaint_model` and for a ControlNet of the SEG.
* A latent at `latent_opt` keeps the noise mask that the SEG was prepared with, unless the latent brings a noise mask of its own.
* A new picture at `cropped_image_opt` without a latent at `latent_opt` drops what is prepared. Do that before `Prepare SEGS for Sampling`, or give both inputs.
* The `latent` output of a SEG that is not prepared is empty.
* A node that puts noise into a latent puts it into the whole latent, and a sampler with a noise mask leaves the part outside the mask as it gets it. So prepare with `noise_mask` disabled for the next two sections: the sampler then samples the whole crop, and `SEGSPaste` still pastes only the mask of the SEG.

### Add noise between two samplings

[![The latent of a sampled SEG gets the noise of a NOISE node and goes on in a second sampler](../workflow/segs-sampling-noise-injection.png)](../workflow/segs-sampling-noise-injection.png)

* `Prepare SEGS for Sampling` has `noise_mask` disabled.
* The first sampler samples the crop from step 20 to the end.
* `From SEG_ELT` gives the sampled `latent`. `AddNoise` of ComfyUI adds noise to it: the noise of `RandomNoise`, as strong as step 28 of the schedule. `BasicScheduler` with `steps` 40 makes the schedule, and `SplitSigmas` at `step` 28 gives its part from that step at `low_sigmas`.
* `Edit SEG_ELT` takes the noised latent at `latent_opt`, and `Assemble (SEGS)` makes SEGS again.
* The second sampler has `add_noise` disable and `start_at_step` 28: it goes on from the step whose noise the latent holds.
* Add as much noise as the step that the next sampler starts at has. More noise than that stays in the picture as speckles.
* The NOISE node can be any one, and the noise can be of any seed and kind. A sampler with `add_noise` enable does the plain case alone: it adds the noise of its own `start_at_step`.

![The face after the first sampling, and after noise and a second sampling](../images/segs-sampling-noise-injection.jpg)

### Sample backwards before sampling

[![The latent of a prepared SEG is sampled backwards to step 12 and then forwards](../workflow/segs-sampling-unsampler.png)](../workflow/segs-sampling-unsampler.png)

* `Prepare SEGS for Sampling` has `noise_mask` disabled.
* `From SEG_ELT` gives the `latent` of the prepared SEG.
* `SamplerCustom` of ComfyUI samples it backwards: `FlipSigmas` turns the part of the schedule from step 12 around, so the sampling runs from the clean picture up to the noise of step 12. It has `add_noise` false and `cfg` 1.0, and `KSamplerSelect` gives it `euler`.
* `Edit SEG_ELT` takes its `output` at `latent_opt`.
* `KSampler (Advanced/SEGS)` goes on from there: `add_noise` disable, `start_at_step` 12.
* The noise comes from the picture itself and not from a seed. Sampled forwards again, the man keeps his face and his wide beard, with skin and hair drawn.
* The other sampler starts at the same step with added noise, `add_noise` enable. There another man comes out.
* `SamplerCustom` has its own model and prompts. They need not be those of the sampler after it.

![The prepared crop, sampled from step 12 with added noise, and sampled backwards to step 12 and forwards](../images/segs-sampling-unsampler.jpg)

### Encode and decode with a tiled VAE

[![VAE Encode (Tiled) gives the latent of a SEG, and VAE Decode (Tiled) its picture](../workflow/segs-sampling-tiled-vae.png)](../workflow/segs-sampling-tiled-vae.png)

* Before the sampler: `cropped_image` of `From SEG_ELT` is the enlarged crop. `VAE Encode (Tiled)` encodes it, and `Edit SEG_ELT` takes the latent at `latent_opt`. The SEG keeps its noise mask.
* The sampler has `return_with_leftover_noise` enable, so it does not decode. It samples to the end, so no noise is left.
* After the sampler: `VAE Decode (Tiled)` decodes the `latent` of `From SEG_ELT`, and `Edit SEG_ELT` takes the picture at `cropped_image_opt`.
* Any node that encodes or decodes fits the same two places.
* Tiles save VAE memory on large crops. They do not improve the picture.

### Change the picture before it is prepared

A node that takes an image and returns an image can work on the picture of each SEG before `Prepare SEGS for Sampling`.

[![An upscale model enlarges the crop of each SEG before it is prepared](../workflow/segs-sampling-picture-node.png)](../workflow/segs-sampling-picture-node.png)

* `From SEG_ELT` gives the `cropped_image` of the detected face, 135 x 142. `Upscale Image (using Model)` with `RealESRGAN_x4.pth` makes it four times as large.
* `Edit SEG_ELT` takes that picture at `cropped_image_opt`. The picture of a SEG may be larger than its crop region.
* `Prepare SEGS for Sampling` then prepares the SEG from the picture of the upscale model. The other `Prepare SEGS for Sampling` prepares it from the plain crop. Both pictures are 728 x 768, and the one of the upscale model has sharper edges.
* Both are sampled from step 28 of 40, a weak sampling that keeps the picture. The face from the upscale model comes out sharper.
* A node that takes a mask as well, such as a node that removes an object, gets `cropped_mask` from the same `From SEG_ELT`.

![The crop prepared plainly and with the upscale model, and both sampled from step 28](../images/segs-sampling-picture-node.jpg)

## Noise, sampler and schedule from other nodes

### A NOISE node

`noise_opt` takes the noise of a NOISE node in place of the noise of `noise_seed`. The node reads it when `add_noise` is enabled.

[![RandomNoise (inspire) gives KSampler (Advanced/SEGS) its noise, with a variation seed](../workflow/segs-sampling-variation.png)](../workflow/segs-sampling-variation.png)

* `RandomNoise (inspire)` of the Inspire Pack makes noise with a variation seed. Both nodes have `noise_seed` 1103, `noise_mode` `CPU` and `variation_seed` 100.
* At `variation_strength` 0 the noise is that of seed 1103. With `noise_mode` `CPU` the sampler gives the picture it gives with `noise_seed` 1103 and no `noise_opt`.
* At `variation_strength` 0.6 the noise is mixed with that of seed 100. The face stays the same man, with other details.
* `RandomNoise` of ComfyUI fits `noise_opt` too.

![The face with variation_strength 0 and 0.6](../images/segs-sampling-variation.jpg)

### A SAMPLER node

`sampler_opt` takes a `SAMPLER` and samples with it in place of `sampler_name`.

[![SamplerEulerAncestral gives KSampler (Advanced/SEGS) its sampler](../workflow/segs-sampling-custom-sampler.png)](../workflow/segs-sampling-custom-sampler.png)

* `SamplerEulerAncestral` of ComfyUI sets `eta` 0.5, a value that the `sampler_name` list does not offer.
* The sampler node keeps its `steps`, `scheduler` and range of steps.

![The face sampled with sampler_name euler, and with the SAMPLER of SamplerEulerAncestral](../images/segs-sampling-custom-sampler.jpg)

### A SIGMAS node

`scheduler_func_opt` takes a schedule in place of `scheduler`. `SIGMAS Scheduler Func Provider` makes one of the `SIGMAS` of any node ([SIGMAS Scheduler Func Provider](detailers.md#sigmas-scheduler-func-provider)).

[![BetaSamplingScheduler gives KSampler (Advanced/SEGS) its schedule through SIGMAS Scheduler Func Provider](../workflow/segs-sampling-sigmas.png)](../workflow/segs-sampling-sigmas.png)

* `BetaSamplingScheduler` of ComfyUI makes a schedule of 30 steps with its own `alpha` and `beta`, both 1.0.
* The sampler takes it through `SIGMAS Scheduler Func Provider`. Its `steps` and `scheduler` are then not used, and the node shows a mark that says so: `steps is ignored: the given sigmas have 30 steps`.
* `start_at_step` and `end_at_step` count the steps of the given schedule: `start_at_step` 15 starts in the middle of its 30 steps.

## A ControlNet for the SEGS

`ControlNetApply (SEGS)` and `IPAdapterApply (SEGS)` give SEGS a ControlNet or an IPAdapter ([Give SEGS a ControlNet or an IPAdapter](segs.md#give-segs-a-controlnet-or-an-ipadapter)). `KSampler (Advanced/SEGS)` applies them to each SEG, as `SEGSDetailer` does. The ControlNet reads the picture of the SEG at the size it is sampled at.

[![A tile ControlNet holds the face while it is sampled from step 4](../workflow/segs-sampling-controlnet.png)](../workflow/segs-sampling-controlnet.png)

* Both samplers start at step 4 of 40, which draws nearly a new face.
* Without a ControlNet the man comes out as another man: a narrower beard, other eyes.
* `ControlNetApply (SEGS)` gives the prepared SEGS `SDXL/TTPLANET_Controlnet_Tile_realistic_v2_fp16.safetensors` with `strength` 1.0 and `end_percent` 0.5. The ControlNet holds the shapes of the prepared picture in the first half of the schedule, and the second half is free to draw detail. The man keeps his face and his beard, and comes out sharp.
* The node stands after `Prepare SEGS for Sampling` here. It can stand before it as well.

![The prepared crop, and the crop sampled from step 4 without and with the ControlNet](../images/segs-sampling-controlnet.jpg)

## Hooks at the detector

The hooks that filter detections, set crop regions and round masks act where the detections are made, at the `detailer_hook` input of a detector node ([Detailer hooks](detailer_hooks.md)). They work with these nodes unchanged, because the detector stands before `Prepare SEGS for Sampling`.

[![Two hooks at BBOX Detector (SEGS) set the crop region and round the mask of the SEG that is prepared and sampled](../workflow/segs-sampling-detector-hook.png)](../workflow/segs-sampling-detector-hook.png)

* `DetailerHookCombine` joins `CropRegionEqualMarginDetailerHookProvider` and `SEGSRoundCornersDetailerHookProvider` with `radius` 40 at the `detailer_hook` of `BBOX Detector (SEGS)`.
* The first gives the crop region the same margin on all sides: 135 x 137 in place of 135 x 142. The second rounds the corners of the mask. `SEGSPreview` shows the crop region with the mask in full light, and the preview below it shows the same three times as large.
* `Prepare SEGS for Sampling` makes the noise mask of the rounded mask, so the sampler draws inside the round shape, and `SEGSPaste` pastes through it.
* For SEGS of a node without a `detailer_hook` input, `Apply Crop Region Hook (SEGS)` gives the crop region of a hook. Put it before `Prepare SEGS for Sampling`.

## Sample again in a loop

The loop nodes of ComfyUI can repeat a sampler until its pictures pass a test. This example samples again, with another seed, while the picture is black.

[![A loop samples the SEGS again with the next seed while their picture is black](../workflow/segs-sampling-retry-loop.png)](../workflow/segs-sampling-retry-loop.png)

* `Start Loop` runs up to 3 times and carries SEGS from one turn to the next. It starts with the prepared SEGS at `initial_iteration_value`.
* The test: `SEGSToImageList` gives the pictures of the carried SEGS, `Convert Image to Mask` takes their red channel, and `ThresholdMask` keeps the pixels above 0.04. `MASK isn't Empty` is true when any pixel is left: the picture is not black.
* In the first turn the carried SEGS are the prepared ones, which are not black either. So the test counts only after the first turn: `ImpactNeg` turns `is_first` of `Start Loop` around, and `ImpactLogicalOperators` with `and` joins the two.
* `Math Expression` with `1103 + a` makes the seed of the turn from `iteration_index`: 1103, 1104, 1105.
* `If/Else Switch` of ComfyUI passes the carried SEGS on when they were sampled and are not black. Otherwise it passes the SEGS of `KSampler (Advanced/SEGS)` on, and only then the sampler runs.
* `End Loop` gives the SEGS to the next turn, and after the last turn to `SEGSPaste`.
* In this run the first picture was not black, so the sampler ran once, with seed 1103.
* Any test that ends in a boolean fits in place of this one.

## Each detailer hook, with these nodes

The Detailers take hooks at `detailer_hook` ([Detailer hooks](detailer_hooks.md)). `Prepare SEGS for Sampling` and `KSampler (Advanced/SEGS)` have no such input: what a hook does inside a Detailer, a node does between the stages here. Each hook name links to its section, with the Detailer workflow, for a comparison.

| Detailer hook | In a Detailer | With these nodes |
| --- | --- | --- |
| [`DenoiseSchedulerDetailerHookProvider`](detailer_hooks.md#change-denoise-across-cycles) | Changes `denoise` from cycle to cycle | A sampler for each cycle, each with its `start_at_step`: [Several samplings in a row](#several-samplings-in-a-row) |
| [`NoiseInjectionDetailerHookProvider`](detailer_hooks.md#inject-noise-between-cycles) | Adds noise to the latent before a cycle | `AddNoise` with a NOISE node on the latent of the SEG between two samplers: [Add noise between two samplings](#add-noise-between-two-samplings) |
| [`UnsamplerDetailerHookProvider`](detailer_hooks.md#use-unsampler-before-a-cycle) | Samples the latent backwards before a cycle | `SamplerCustom` with flipped sigmas on the latent of the SEG: [Sample backwards before sampling](#sample-backwards-before-sampling) |
| [`VariationNoiseDetailerHookProvider`](detailer_hooks.md#apply-a-variation-seed) | Mixes the noise of a second seed into the noise of the sampling | A NOISE node with a variation seed at `noise_opt`: [A NOISE node](#a-noise-node) |
| [`CustomSamplerDetailerHookProvider`](detailer_hooks.md#use-a-custom-sampler) | Gives the Detailer a `SAMPLER` | `sampler_opt`: [A SAMPLER node](#a-sampler-node) |
| [`PreviewDetailerHookProvider`](detailer_hooks.md#watch-detailing-progress) | Shows the image after each paste | `SEGSPaste` and `Preview Image` after any sampler that returns without leftover noise show the image at that stage. `SEGSToImageList` shows the crops. |
| [`SEGSOrderedFilterDetailerHookProvider`, `SEGSRangeFilterDetailerHookProvider`, `SEGSLabelFilterDetailerHookProvider`](detailer_hooks.md#choose-which-detections-to-refine) | Keep detections by order, size or label, at the detector | The same hooks at the detector, or the `SEGS Filter` nodes before or after `Prepare SEGS for Sampling`: [A prompt for each SEG](#a-prompt-for-each-seg) |
| [`CropRegionEqualMarginDetailerHookProvider`, `CropRegionXYFactorDetailerHookProvider`, `CropRegionMultipleDetailerHookProvider`](detailer_hooks.md#set-the-crop-region-of-each-detection) | Set the crop region of each detection, at the detector | The same hooks at the detector, or `Apply Crop Region Hook (SEGS)` before `Prepare SEGS for Sampling`: [Hooks at the detector](#hooks-at-the-detector) |
| [`SEGSRoundCornersDetailerHookProvider`](detailer_hooks.md#round-the-corners-of-the-mask) | Rounds the corners of each mask, at the detector | The same hook at the detector: [Hooks at the detector](#hooks-at-the-detector) |
| [`SamplingSizeDetailerHookProvider`](detailer_hooks.md#sample-each-crop-at-a-listed-resolution) | Samples each crop at a listed resolution | `resolutions` of `Prepare SEGS for Sampling`: [Sample at listed resolutions](#sample-at-listed-resolutions) |
| [`CoreMLDetailerHookProvider`](detailer_hooks.md#match-a-coreml-models-resolution) | Samples each crop at the one size of a CoreML model | `resolutions` with that one size. The crop region grows to that shape, where the hook cuts it. |
| [`LamaRemoverDetailerHookProvider`](detailer_hooks.md#remove-regions-with-lama) | Fills the masked part of the crop before it is sampled | A node that removes an object, on the `cropped_image` and `cropped_mask` of each SEG before `Prepare SEGS for Sampling`: [Change the picture before it is prepared](#change-the-picture-before-it-is-prepared). Without a sampler after it, `SEGSPaste` pastes the filled picture. |
| [`BlackPatchRetryHookProvider`](detailer_hooks.md#retry-a-black-patch) | Makes an auto retry Detailer sample a black crop again | The loop nodes of ComfyUI around the sampler: [Sample again in a loop](#sample-again-in-a-loop) |
| [`Detailer Advanced Options Hook`](detailer_hooks.md#return-cycle-images-and-set-vae-options): `return_by_cycle_step` | Returns the image of each cycle | `SEGSToImageList` after each sampler of the row: [Several samplings in a row](#several-samplings-in-a-row) |
| `Detailer Advanced Options Hook`: the VAE options | Encodes and decodes in tiles | `VAE Encode (Tiled)` and `VAE Decode (Tiled)` on each SEG: [Encode and decode with a tiled VAE](#encode-and-decode-with-a-tiled-vae) |
| `Detailer Advanced Options Hook`: `return_upscaled_crops` | Returns the crops at the size they were sampled at | The SEGS hold their pictures at the sampled size until `SEGSPaste` |
| [`DetailerHookCombine`](detailer_hooks.md#connect-and-combine-hooks) | Joins hooks, which then act in its order | The order of the nodes on the canvas |

Two things a Detailer has without a hook:

| In a Detailer | With these nodes |
| --- | --- |
| `refiner_basic_pipe_opt` and `refiner_ratio` | A second sampler with its own `basic_pipe`: [A model for each part of the steps](#a-model-for-each-part-of-the-steps) |
| A `wildcard` with a prompt for each SEG | A part of the SEGS for each prompt: [A prompt for each SEG](#a-prompt-for-each-seg) |

## Messages and what they mean

| What you see | Why | What to do |
| --- | --- | --- |
| `a SEG of these SEGS is not prepared` | The SEGS did not come from `Prepare SEGS for Sampling`, or a node after it gave a SEG another picture or crop region. | Connect prepared SEGS, and prepare again after such a node. |
| `a SEG of these SEGS has a latent but no picture` | A SEG got a latent at `latent_opt` and carries no picture, and `inpaint_model` or a ControlNet of the SEG needs one. | Give the SEG its picture at `cropped_image_opt` of the same `Edit SEG_ELT`. |
| `'...' is not a resolution as WIDTHxHEIGHT` | An entry of `resolutions` has another form. | Write entries such as `1024x1024`. |
| A mark on the sampler: `steps is ignored` | `scheduler_func_opt` holds the schedule of a `SIGMAS` node, which has its own number of steps. | Count `start_at_step` and `end_at_step` in that schedule. |
| A preview shows the picture from before the sampler | The sampler returned with leftover noise and did not decode. | Put the preview after the node that ends the sampling. |
| Speckles in the sampled region | The latent held more noise than the step the sampler went on from. | Match the noise to `start_at_step`. |
| Noise or fine lines at the edge of the sampled region | A latent node put noise into the whole latent, and the sampler has a noise mask. | Prepare with `noise_mask` disabled for such a node. |
| A region comes back unchanged | `force_inpaint` is disabled and the region is large enough, its mask is empty, or `start_at_step` is at or after `steps`. | Enable `force_inpaint`, or lower `start_at_step`. |

## Example validation

What each example of this page needs to run:

| Example | Models | Example image | Other node pack |
| --- | --- | --- | --- |
| [segs-sampling-basic.png](../workflow/segs-sampling-basic.png), [segs-sampling-size.png](../workflow/segs-sampling-size.png), [segs-sampling-noise-mask.png](../workflow/segs-sampling-noise-mask.png), [segs-sampling-start-steps.png](../workflow/segs-sampling-start-steps.png), [segs-sampling-cycles.png](../workflow/segs-sampling-cycles.png), [segs-sampling-noise-injection.png](../workflow/segs-sampling-noise-injection.png), [segs-sampling-unsampler.png](../workflow/segs-sampling-unsampler.png), [segs-sampling-tiled-vae.png](../workflow/segs-sampling-tiled-vae.png), [segs-sampling-custom-sampler.png](../workflow/segs-sampling-custom-sampler.png), [segs-sampling-sigmas.png](../workflow/segs-sampling-sigmas.png), [segs-sampling-detector-hook.png](../workflow/segs-sampling-detector-hook.png), [segs-sampling-retry-loop.png](../workflow/segs-sampling-retry-loop.png) | `SDXL/aetherverseXL_v10.safetensors`, `bbox/face_yolov8m.pt` | [segs-sampling-fisherman.png](../images/inputs/segs-sampling-fisherman.png) | Impact Subpack, for the detector |
| [segs-sampling-two-models.png](../workflow/segs-sampling-two-models.png) | the same, and `SDXL/juggernautXL_juggernautX.safetensors` | [segs-sampling-fisherman.png](../images/inputs/segs-sampling-fisherman.png) | Impact Subpack |
| [segs-sampling-prompts.png](../workflow/segs-sampling-prompts.png), [segs-sampling-apart.png](../workflow/segs-sampling-apart.png), [segs-sampling-resolutions.png](../workflow/segs-sampling-resolutions.png) | `SDXL/aetherverseXL_v10.safetensors`, `bbox/face_yolov8m.pt` | [segs-sampling-pier.png](../images/inputs/segs-sampling-pier.png) | Impact Subpack |
| [segs-sampling-variation.png](../workflow/segs-sampling-variation.png) | `SDXL/aetherverseXL_v10.safetensors`, `bbox/face_yolov8m.pt` | [segs-sampling-fisherman.png](../images/inputs/segs-sampling-fisherman.png) | Impact Subpack, Inspire Pack |
| [segs-sampling-controlnet.png](../workflow/segs-sampling-controlnet.png) | the same, and `SDXL/TTPLANET_Controlnet_Tile_realistic_v2_fp16.safetensors` | [segs-sampling-fisherman.png](../images/inputs/segs-sampling-fisherman.png) | Impact Subpack |
| [segs-sampling-picture-node.png](../workflow/segs-sampling-picture-node.png) | the same, and `RealESRGAN_x4.pth` | [segs-sampling-fisherman.png](../images/inputs/segs-sampling-fisherman.png) | Impact Subpack |
