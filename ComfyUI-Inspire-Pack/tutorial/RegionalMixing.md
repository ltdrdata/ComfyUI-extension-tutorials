# Regional mixing: prompts, adapters and LoRAs in one sampling

Regional prompts, reference adapters such as IPAdapter Plus, and regional LoRAs mix in one sampling of an ordinary `KSampler`: each region of the picture gets a setup of its own, and the setups can be of different kinds. The reference regions and the LoRA regions are entries of `Apply Regional Adapters (Inspire)`, and the regional prompts join them through its `positive` input. In every step the sampler mixes the regions into one picture, so the parts fit together. Use this to make one figure or one scene from several setups: a head that follows a reference picture on an outfit from a LoRA, or two people who each follow a reference of their own, in outfits from two LoRAs, before a background from a third.

* Each kind of region has a page of its own: [Regional prompts](RegionalPrompts.md), [Regional adapters](RegionalAdapters.md) and [Regional LoRA](RegionalLoRA.md). This page shows how they go into one sampling together.
* This is another way than the Regional Sampler of the Impact Pack, which samples each region with a sampler of its own: see [One sampling, or the Regional Sampler](#one-sampling-or-the-regional-sampler).
* The reference regions of the workflows below need [ComfyUI IPAdapter Plus](https://github.com/cubiq/ComfyUI_IPAdapter_plus) and the files of the preset `SDXL Plus Face ViT-H`. [IPAdapter Model Helper](RegionalAdapters.md#ipadapter-model-helper) lists them. `Regional Wildcard Encode (Inspire)` needs the [Impact Pack](https://github.com/ltdrdata/ComfyUI-Impact-Pack).
* The workflows use the SDXL checkpoint `juggernautXL_juggernautX.safetensors` and sample 25 steps with `dpmpp_2m` and `karras` at `cfg` 6, with the seed 1. Each LoRA has strength 1.0, unless the example names another value. Select a checkpoint and LoRAs that you have. [Regional LoRA](RegionalLoRA.md) lists the LoRAs of the examples with their words, and [The smallest example](RegionalLoRA.md#the-smallest-example) tells how to make a `<lora:...>` tag name a file of yours.

## Three kinds of regions in one scene

Here the head of a woman follows a reference picture, her outfit comes from a LoRA, and the owl beside her comes from a regional prompt. One `Apply Regional Adapters (Inspire)` and one `KSampler` sample them together.

[![The plain prompt, and the head by a reference, the outfit by a LoRA, the owl by a prompt](../workflow/regional-lora-adapter.png)](../workflow/regional-lora-adapter.png)

| Region | Setup | Node of the region | Where it goes |
| --- | --- | --- | --- |
| head, red | a reference picture with IPAdapter Plus, `weight` 0.6 | `Regional Adapter (Inspire)` | `regional_adapter1` |
| outfit, green | the LoRA `DQSage` with strength 0.9, and its words | `Regional Wildcard Encode (Inspire)` | `regional_adapter2` |
| owl, blue | a prompt, `strength` 3.0 | `Regional Conditioning Simple (Inspire)` | `positive`, through `Conditioning (Combine)` |

* `IPAdapter Model Helper (Inspire)` loads the files of its preset and makes the pipe for `Regional Adapter (Inspire)`. `Load Image (Inspire)` holds the reference picture in the workflow, so the workflow needs no input file.
* One colour map holds the three regions. `Blur Image/Mask` softens it, and three `Convert Image to Mask` take its red, green and blue channel.
* The picture is 1216 x 832. The prompt for the whole picture is `photo of an adult woman, standing in a stone library, front view, upper body, looking at the camera, soft daylight`. Above the outfit region, the head is drawn from this prompt, with the reference added inside its mask.
* The text of the outfit is the same prompt with the words and the tag of the LoRA.
* The owl has the prompt `photo of a white owl perched on a wooden stand in a stone library, soft daylight`. `Conditioning (Combine)` joins it with the prompt for the whole picture, and the result goes to `positive` of `Apply Regional Adapters (Inspire)`.
* Upper picture: the prompt for the whole picture alone, with the same seed. A woman with dark hair wears a dark green cardigan.
* Lower picture: the woman has the red hair and the freckles of the reference. She wears a white robe and a blue cape. A white owl sits on a stone stand on the right.
* In the blue region, the prompt of the owl and the prompt for the whole picture both count. `strength` 3.0 gives the owl three parts of four.
* When the thing of a regional prompt does not appear, raise its `strength` or take another seed. This scene has no owl with `strength` 2.0 at the seeds 1 and 3. With 3.0 it has one at the seed 1 and none at the seed 3.

## Which node for which kind of region

Reference regions and LoRA regions are entries of `Apply Regional Adapters (Inspire)`. Regional prompts join them through `positive`.

| A region that gets | Node of the region | Where it goes |
| --- | --- | --- |
| a reference picture | `Regional Adapter (Inspire)` or its `By Color Mask` form, with the pipe of a helper such as `IPAdapter Model Helper (Inspire)` | a `regional_adapter` input |
| a prompt and LoRAs | `Regional Wildcard Encode (Inspire)`, `Regional LoRA Block Weight (Inspire)` or their `By Color Mask` forms | a `regional_adapter` input |
| a prompt only | `Regional Conditioning Simple (Inspire)` or its `By Color Mask` form: see [Regional prompts](RegionalPrompts.md) | `positive`, through `Conditioning (Combine)` |

* `model` takes the model of the checkpoint, without the LoRAs of the regions. With a FaceID preset, link the `MODEL` output of the helper instead: see [Apply Regional Adapters](RegionalAdapters.md#apply-regional-adapters).
* Link `positive` and `negative`: a LoRA entry needs both.
* A reference region has no text of its own. Where no LoRA region covers it, it is drawn from `positive`, and inside a LoRA region from the text of that region. The reference is added inside its mask in both.
* A LoRA region has the whole prompt of its region in its own text. Name there what the rest of the picture names, as in [Draw the regions](RegionalLoRA.md#draw-the-regions).
* Inside a LoRA region, the regional prompts of `positive` do not act. Draw a regional prompt beside the LoRA regions.
* Keep `adapter_scope` at `model`, the default. The adapter then runs in the model calls of the LoRA regions too, and its mask limits where it adds its reference. A reference and a LoRA can share one region this way. An InstantID entry is the exception: it and a LoRA entry on one region count half each. [adapter_scope](RegionalAdapters.md#adapter_scope) describes the other value.

## Five regions in one scene

Here five regions make one picture of two people. Each head follows a reference picture of its own, and the two outfits and the background come from three LoRAs. One `Apply Regional Adapters (Inspire)` takes the five entries, and one `KSampler` samples them together.

[![The plain prompt, and two heads by references with two outfits and the background by LoRAs](../workflow/regional-lora-five-regions.png)](../workflow/regional-lora-five-regions.png)

| Region | Setup | Node of the region | Where it goes |
| --- | --- | --- | --- |
| left head, red of map 1 | reference 1 with IPAdapter Plus, `weight` 0.6 | `Regional Adapter (Inspire)` | `regional_adapter1` |
| right head, green of map 1 | reference 2 with IPAdapter Plus, `weight` 0.6 | `Regional Adapter (Inspire)` | `regional_adapter2` |
| left outfit, red of map 2 | the LoRA `DQSage` with strength 0.9, and its words | `Regional Wildcard Encode (Inspire)` | `regional_adapter3` |
| right outfit, green of map 2 | the LoRA `WoolifySDXLv1`, and its words | `Regional Wildcard Encode (Inspire)` | `regional_adapter4` |
| background, blue of map 1 | the LoRA `Ice`, and its words | `Regional Wildcard Encode (Inspire)` | `regional_adapter5` |

* The picture is 1216 x 832. The prompt for the whole picture is `photo of two people, an adult woman on the left and an adult man on the right, side by side in a stone library, head and shoulders portrait, front view, looking at the camera, soft daylight`.
* One `IPAdapter Model Helper (Inspire)` with the preset `SDXL Plus Face ViT-H` makes the pipe for both `Regional Adapter (Inspire)`. Each of them has a reference picture of its own, in a `Load Image (Inspire)`.
* A colour map has three channels, so two maps hold the five regions. Map 1 has a red and a green ellipse for the two heads, and blue for all that no head and no outfit covers. Map 2 has a red and a green shape for the two outfits. A `Blur Image/Mask` softens each map, and five `Convert Image to Mask` take the channels.
* Above the outfits, the heads are drawn from the prompt for the whole picture, each with its reference added inside its mask.
* The text of each outfit names its person, the words of its LoRA and the place. The left one begins with `photo of an adult woman, dqsage, modest long white robe with a high collar and long sleeves, blue cape`, the right one with `photo of an adult man, w00len, wearing a thick knitted coat made of wool with a high collar`. Both go on with `in a hall made of ice`, the place of the background region, and not with the stone library of the prompt for the whole picture: the mask of an outfit also covers a little of what lies beside the body.
* The text of the background names the two people in the words of the prompt for the whole picture, and another place: `side by side in a hall made of ice, walls, arches and columns of ice, icicles`, with `<lora:SDXL/style/Ice:1.0>`. [A LoRA for the background only](RegionalLoRA.md#a-lora-for-the-background-only) does the same with one person.
* `negative` is one for the whole picture. Besides the usual words it has `three people, crowd`, and the prompt for the whole picture says `two people`, to keep a third person out of the picture.
* `adapter_scope` is `model`, the default. Each step has four model calls: one for each of the three LoRA regions, and one for the part that none of them covers, here the two heads. The two references add no call.
* Upper picture: the prompt for the whole picture alone, with the same seed. A woman with dark hair in a grey jacket and a man with short grey hair and a stubble beard, in a blue pullover, stand in a stone library.
* Lower picture: the woman has the red hair and the freckles of reference 1, and wears a white robe with a blue cape. The man has the older face, the silver hair and the full white beard of reference 2, and wears a light brown coat of knitted wool. Behind both is a hall of ice, with arches, icicles and snow on the floor.

For a scene with this many regions:

* Run the prompt for the whole picture alone first, and draw the heads and the outfits near where the people stand. A person moves a little with the regions: here the left head and outfit lie higher than the woman of the upper picture, and she stands higher in the lower one.
* The places can change with the seed. With the seed 3 the prompt for the whole picture alone has the man on the left: draw the regions for the seed that you use.
* A region can add a thing where the scene has room for it, like the rabbit between the two dogs in [Draw the regions](RegionalLoRA.md#draw-the-regions). Laid on a body that another region draws, it can change that body instead: with a region for a rabbit of ice in front of the man's coat, in place of the hall of ice, this scene has a sleeve of ice and no rabbit.
* Let a region be the outline of a thing, or the whole background. With a region on a part of the wall behind the man, in place of the hall of ice, this scene has ice that ends at the edge of the mask, and stone below it.
* The width of the picture matters for the number of people. The prompt for the whole picture alone gives a third person at 1344 x 768 with the seeds 1 and 3, and two people at 1216 x 832 with the seeds 1, 3 and 4.

## More ways to mix

* A LoRA region beside regional prompts: [With regional prompts](RegionalLoRA.md#with-regional-prompts) has a cat and a dog by regional prompts, and a rabbit of ice between them by a LoRA region.
* Two kinds of reference adapters: [Mixing kinds of adapters](RegionalAdapters.md#mixing-kinds-of-adapters) gives one person a face with PuLID and another person a face with InstantID.
* A reference and a LoRA on the same region: see `adapter_scope` in [Which node for which kind of region](#which-node-for-which-kind-of-region).

## One sampling, or the Regional Sampler

The [Regional Sampler](../../ComfyUI-Impact-Pack/tutorial/regional_sampler.md) of the Impact Pack is another way to sample regions, with other nodes.

| | Regions in one sampling | Regional Sampler |
| --- | --- | --- |
| What samples | one ordinary `KSampler` | `RegionalSampler`, with a base sampler and a sampler of its own for each region |
| A region can have of its own | a prompt, LoRAs, a reference picture through an adapter | a prompt, a model with its LoRAs and adapters, a ControlNet, `cfg`, a sampler, a scheduler and a `sigma_factor` |
| How the regions become one picture | in every step, the one sampler mixes the results of the regions by their masks | a base only stage sets the composition; then every step samples the base and each region one after the other, and each sampler keeps only its region |
| Nodes of a region | `Regional Conditioning Simple (Inspire)`, joined by `Conditioning (Combine)`; `Regional Adapter (Inspire)`, `Regional Wildcard Encode (Inspire)` and `Regional LoRA Block Weight (Inspire)`, as entries of `Apply Regional Adapters (Inspire)`; each has a `By Color Mask` form | `RegionalPrompt` with `KSamplerAdvancedProvider`, or `Regional Prompt Simple (Inspire)` and its `By Color Mask` form |
| Packs | the Inspire Pack, the Impact Pack for `Regional Wildcard Encode (Inspire)`, and the pack of the adapter where it needs one | the Impact Pack, and the Inspire Pack for `Regional Prompt Simple (Inspire)` and its `By Color Mask` form |

* Take one sampling when one checkpoint, one sampler and one scheduler fit the whole picture, and the regions differ in their prompts, LoRAs or reference pictures.
* Take the Regional Sampler when a region needs its own checkpoint, sampler or scheduler. Give its base sampler a prompt that fits the regions, or a ControlNet that fixes the composition.
* `Regional CFG (Inspire)` changes the `cfg` of a part of the picture for a `KSampler` too: see [Regional CFG](RegionalPrompts.md#regional-cfg).

## What mixing costs

* A regional prompt is one more prompt that the model computes in every step.
* Each region with LoRAs adds a model call to every step.
* A reference region adds no model call with `adapter_scope` `model`. An InstantID entry is the exception: its region has a copy of the prompt with the InstantID ControlNet.
* [What a region costs, and the limits](RegionalLoRA.md#what-a-region-costs-and-the-limits) lists what a LoRA region needs of the checkpoint and of the LoRA.
