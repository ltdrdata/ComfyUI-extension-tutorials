# Regional LoRA

The nodes on this page give each region of a picture a prompt and LoRAs of its own, in one sampling of an ordinary `KSampler`. `Regional Wildcard Encode (Inspire)` reads the LoRAs from `<lora:...>` tags in the prompt of the region. `Regional LoRA Block Weight (Inspire)` takes them as an `LBW_MODEL`. `Apply Regional Adapters (Inspire)` puts the regions together for the sampler. Use them to make [one figure from several setups](#one-figure-from-several-setups), such as the head of one character with the outfit of another. Use them also to keep a LoRA on [the background](#a-lora-for-the-background-only) or on [a small part](#a-lora-for-a-small-part) of the picture. They also mix with reference adapters such as IPAdapter Plus in one sampling: see [IPAdapter and LoRA regions together](#ipadapter-and-lora-regions-together).

Three other ways are close to this one:

* `Load LoRA (Model and CLIP)` puts a LoRA on the whole picture. Two LoRAs loaded this way both act everywhere, and what they draw can mix, as the smallest example shows.
* [Regional prompts](RegionalPrompts.md) with a `KSampler` give each region a prompt and no LoRA. Take them when the prompts alone are enough. One picture can have both: see [With regional prompts](#with-regional-prompts).
* The [Regional Sampler](../../ComfyUI-Impact-Pack/tutorial/regional_sampler.md) of the Impact Pack samples the regions one after the other, each with a sampler of its own. Take it when a region needs its own checkpoint, ControlNet, `cfg` or sampler.

What the nodes need:

* `Regional Wildcard Encode (Inspire)` and its `By Color Mask` form need the [Impact Pack](https://github.com/ltdrdata/ComfyUI-Impact-Pack). Without it the run stops with `[ERROR] To use 'Regional Wildcard Encode (Inspire)', you need to install 'Impact Pack'`.
* `Regional LoRA Block Weight (Inspire)` and its `By Color Mask` form need no other pack.
* The nodes are in **Add Node** > `InspirePack` > `Regional`.

The workflows on this page use SDXL LoRAs and the SDXL checkpoint `juggernautXL_juggernautX.safetensors`. Only [One figure from several setups](#one-figure-from-several-setups) has another checkpoint. Every `KSampler` samples 25 steps with `dpmpp_2m` and `karras` at `cfg` 6. The seed is 1 and each LoRA has strength 1.0, unless the example names other values. Select a checkpoint and LoRAs that you have. These are the LoRAs of the examples and the words that the prompts use for them:

| LoRA | What it draws | Words in the prompt |
| --- | --- | --- |
| `WoolifySDXLv1` | things made of wool | `w00len, made of wool` |
| `Ice` | things made of ice | `made of ice` |
| `LowpolySDXL` | things built of flat facets, like a low poly model | `lowpoly` |
| `SDXL_under_water_Sa_May_V1` | scenes under water | `under the water` |
| `Dhevv-AncientTotemStyle-Gold` | a style of ornate gold | `wearing an ornate golden mask over the eyes` |
| `2b_nier_automata` | a character, 2B of NieR:Automata | `2b, nier automata, white hair, short bob cut, bangs, black hairband, blue eyes, mole under mouth` |
| `chun-li_xl_v1` | a character, Chun-Li of Street Fighter | `chun-li, street fighter, blue qipao with gold trim, white sash` |
| `DQSage` | a character, the Sage of Dragon Quest III | `dqsage, modest long white robe with a high collar and long sleeves, blue cape` |

## The smallest example

One elephant, the left half made of wool and the right half made of ice.

1. Install the [Impact Pack](https://github.com/ltdrdata/ComfyUI-Impact-Pack).
2. Save the picture below and drag the file onto the canvas.
3. Select a checkpoint that you have, and a LoRA in each of the two `Load LoRA (Model and CLIP)`.
4. Set `mode` of both `Regional Wildcard Encode (Inspire)` to `populate`. In the upper text box of each, the `<lora:...>` tag names the LoRA file with a folder, `SDXL/style/`. Make it name a file that you have: remove the tag, and let `Select to add LoRA` add the tag of your LoRA at the end of the text. A LoRA that is not found is skipped without an error, and the log says `LORA NOT FOUND: <name>`. For other LoRAs, replace the words of the LoRA too, and write the words of both LoRAs into `Usual way: one prompt with both materials`.
5. Click **Run**.

[![Both LoRAs on the model, and one LoRA in each half of the elephant](../workflow/regional-lora.png)](../workflow/regional-lora.png)

* Upper picture: the usual way. Two `Load LoRA (Model and CLIP)` put both LoRAs on the model, and one prompt names both materials. The materials mix: the whole elephant is grey wool, with thin icy ears and white threads over its body and its legs.
* `Create Solid Mask` and `Combine Masks`, titled `The left half` and `The right half`, draw the two halves of the 1024 x 1024 picture as masks.
* Each `Regional Wildcard Encode (Inspire)` takes the model and the CLIP of the checkpoint, one half as `mask`, and the whole prompt of its half. Both texts begin with `photo of one large elephant sculpture on a wooden table in a bright kitchen, front view`. The left one goes on with `w00len, made of wool <lora:SDXL/style/WoolifySDXLv1:1.0>`, the right one with `made of ice <lora:SDXL/style/Ice:1.0>`.
* `Apply Regional Adapters (Inspire)` takes the model without a LoRA, the prompt without a material as `positive`, the `negative` that both halves share, and the two regions. The lower `KSampler` takes its three outputs.
* Lower picture: one elephant of two materials. The head, the trunk and the front leg on the left are knitted of grey wool. The ear, the body and the other legs are ice.
* The two halves cover the whole picture, so each half of the kitchen is drawn with the LoRA of its half too. The [three regions](#three-regions-on-one-thing) below leave the upper part of the picture and its margins to `positive`.

## How a region is sampled

In each step, every region with LoRAs has a model call of its own, and the part that no region covers has one too. The mask of a region decides where the picture takes the result of its call.

* The model call of a region has the prompt and the LoRAs of that region only.
* Each call sees the whole picture. A region therefore follows what lies around it, and the parts come out as one picture. For the same reason, the parts outside a region can differ from those of a run without the region.
* The negative prompt is shared. In the call of a region it is sampled with the LoRAs of that region.

### Draw the regions

* Inside the mask, the text of the region takes the place of `positive`, for everything that the mask covers, the background included.
* Let the mask cover the thing that the region is for and little else. The rest is drawn from `positive`, without the LoRAs of the regions.
* When the mask also covers a part of the scene, name the scene in the text of the region.
* Where the mask is between 0 and 1, the picture takes that share from the region and the rest from what lies around it: `positive`, or a region beside it. With a soft edge the two mix along the edge. With a hard edge the picture goes from one to the other at once. `Blur Image/Mask` of ComfyUI or [Gaussian Blur Mask](../../ComfyUI-Impact-Pack/tutorial/masks.md#gaussian-blur-mask) of the Impact Pack softens the edges of a mask.
* Where two regions overlap, each counts by the value of its mask. Two masks of 1 give half and half.
* The sampler scales a mask to the size of the latent. Draw it at the size of the picture, or at least at its aspect ratio.
* With several people in one picture, the sampler decides where each of them stands. With some seeds a region does not hold the person it is meant for.
* For a region on a part of a figure, such as the head, run the workflow once, look where the figure stands, and draw the region there.

The next workflow draws one region in two ways, as a box with a hard edge and as the outline of the thing with a soft edge.

[![A rabbit of ice between two dogs, by a hard box and by a soft outline](../workflow/regional-lora-mask-shape.png)](../workflow/regional-lora-mask-shape.png)

* The picture is 1216 x 832, with the seed 2. `positive` is `photo of two golden retrievers sitting on a grey sofa in a living room`.
* Both regions have the text `photo of a rabbit sculpture made of ice on a grey sofa in a living room <lora:SDXL/style/Ice:1.0>`. Only the mask differs.
* Upper picture: a box of 400 x 620. The sofa inside the box is drawn with the Ice LoRA too. The seat shines teal at the feet of the rabbit, and the front of the sofa below it is a dark blue patch that ends on straight lines, at the right side and at the bottom of the box.
* Lower picture: the outline of the rabbit. The rabbit is ice, and the sofa keeps its grey under the rabbit and in front of it.
* The dogs, the sofa and the wall differ between the two pictures, because they are drawn together with the region.

This is how the workflow makes the soft outline:

* `Load Image (Inspire)` holds the outline, painted white on black. See [Keep a picture in the workflow](ImagesAndBatches.md#keep-a-picture-in-the-workflow).
* `Convert Image to Mask` turns one `channel` of it into a mask, and `Blur Image/Mask` softens the edge, with `blur_radius` 31 and `sigma` 10.
* One picture can hold three regions this way: paint them in pure red, green and blue on black, and take each `channel` with a `Convert Image to Mask` of its own. [One figure from several setups](#one-figure-from-several-setups) does this with two regions.

## Regional Wildcard Encode

`Regional Wildcard Encode (Inspire)` (`RegionalWildcardEncode //Inspire`) makes the entry of one region from a mask and a text. It works as `ImpactWildcardEncode` of the Impact Pack does, for that region.

* `model` takes the model that also goes to `Apply Regional Adapters (Inspire)`, and `clip` the CLIP of the same checkpoint. The node changes neither.
  * A LoRA that is already on that model covers the whole picture, the regions included.
* `mask` is the region.
* `wildcard_text` is the text you write. It is the whole prompt of the region, not an addition to `positive`.
  * `<lora:name:1.0>` gives the region a LoRA, on the model and on the text encoder. A text can hold several tags. The [syntax of the tags](../../ComfyUI-Impact-Pack/tutorial/ImpactWildcard.md#special-syntax-for-impactwildcardencodedetailer-wildcardinspire-wildcard) explains the name and the two strengths, and [LBW=](../../ComfyUI-Impact-Pack/tutorial/ImpactWildcard.md#lora-block-weight-support) gives a tag block weights.
  * The name in a tag is the file name of the LoRA, with or without its folder. A tag with a folder finds the file in that folder only. Write the folder the way `Select to add LoRA` writes it: the separator of folders differs between systems. A LoRA that is not found is skipped, and the log says `LORA NOT FOUND: <name>`.
  * Write the trigger words of a LoRA into the same text. The other regions then do not read them.
  * `{a|b}` and `__name__` are filled in with `seed`. See the [wildcard syntax](../../ComfyUI-Impact-Pack/tutorial/ImpactWildcard.md#syntax).
  * Without a tag, the region gets a prompt of its own only.
* `populated_text` is the text that is encoded. `mode` decides whether it is filled in from `wildcard_text` (`populate`), kept as you typed it (`fixed`), or used once more as it is (`reproduce`). [Wildcard Encode](Prompts.md#wildcard-encode) explains the three.
* `Select to add LoRA` adds `<lora:name>` to the end of `wildcard_text`, and `Select to add Wildcard` adds `__name__`.
* `seed` fills in the text. It does not change the noise of the sampler.
* The node returns `REGIONAL_ADAPTER`, which goes to `Apply Regional Adapters (Inspire)`.

The run stops at a LoRA that cannot be limited to a region. The first message is for a tag with `LOADER=nunchaku` when ComfyUI-nunchaku is installed, the second for a LoRA file that replaces a part of the model.

```text
[Inspire Pack] Regional Wildcard Encode: a LoRA with `LOADER=` in its tag cannot be limited to a region, because that loader gives another model. Remove the tag and load the LoRA on the MODEL for Apply Regional Adapters. It then covers the whole picture.
[Inspire Pack] Regional Wildcard Encode: a LoRA of the tags cannot be limited to a region, because its file replaces a part of the model. Remove its tag and load the LoRA on the MODEL for Apply Regional Adapters. It then covers the whole picture.
```

### Three regions on one thing

[![Wool, ice and low poly on one car, by three masks](../workflow/regional-lora-three-regions.png)](../workflow/regional-lora-three-regions.png)

* The picture is 1216 x 832. The prompt is `side view of a vintage car parked on a city street, daylight`.
* `Create Solid Mask`, titled `One region`, makes a box of 365 x 520. Three `Combine Masks` put it side by side, at `x` 60, 425 and 790 and `y` 220. The three `Preview Mask` show the regions.
* The text of each region is the prompt with a material and its LoRA: wool on the left, ice in the middle, low poly on the right.
* `Apply Regional Adapters (Inspire)` takes the three entries. It shows an input for a fourth.
* Upper picture: the same seed without the regions gives a red-brown car.
* Lower picture: one car of three materials. White wool covers its front. The windscreen is white with frost, and the side with the front wheel is blue ice, with icicles below it. The back of the roof and the rear are built of flat facets.
* No region covers the upper part of the picture and its margins. There the street is drawn from `positive`, which names no material: a stone facade with windows and doors, as in the upper picture.

### A text that rolls with the seed

[![One text for the region at three seeds: a horse of ice, of wool and of low poly](../workflow/regional-lora-wildcard.png)](../workflow/regional-lora-wildcard.png)

* The three `Regional Wildcard Encode (Inspire)` have the same mask, a box of 624 x 700 around the object, and the same `wildcard_text`:
  ```text
  photo of a rocking horse in the middle of a bright room, side view, {w00len, made of wool <lora:SDXL/style/WoolifySDXLv1:1.0>|made of ice <lora:SDXL/style/Ice:1.0>|lowpoly <lora:SDXL/style/LowpolySDXL:1.0>}
  ```
* Each option holds the words of a material together with the tag of its LoRA, so the two are always chosen together. Only the LoRA of the chosen option is loaded.
* `populated_text`, the lower box of each node, shows the choice. The `seed` 1 gives ice, 2 gives wool and 4 gives low poly.
* The three `KSampler` have the same seed. From top to bottom, the results are a rocking horse of clear blue ice, one knitted of white wool with a yellow mane, and one of flat brown facets.
* The room around the box has the plain prompt. It differs between the three pictures, because it is drawn together with the horse.
* For another choice at each run, set `control after generate` of the node to `randomize`. A loaded picture has `mode` `reproduce`: its first run gives the texts of the picture again, and the runs after it choose again.

## Regional Wildcard Encode By Color Mask

`Regional Wildcard Encode By Color Mask (Inspire)` (`RegionalWildcardEncodeColorMask //Inspire`) is `Regional Wildcard Encode (Inspire)` with a colour map in place of `mask`.

* `color_mask` is the colour map, a picture with one flat colour for each region.
* `mask_color` is the colour of the region: a hex code such as `#FF0000`, a colour name such as `red`, or a decimal number. The default is `#FFFFFF`. [Color masks](RegionalPrompts.md#color-masks) has the rules for painting a map.
* The other inputs are those of `Regional Wildcard Encode (Inspire)`.
* The node returns the entry and `MASK`, the region it found. Link `MASK` to `Preview Mask` to check the region.
* The region of a colour has a hard edge: a pixel has the colour or it does not. For a soft edge, link a blurred mask to `Regional Wildcard Encode (Inspire)`, as in [Draw the regions](#draw-the-regions).

### The three regions from one colour map

[![The same three regions from a colour map](../workflow/regional-lora-color-mask.png)](../workflow/regional-lora-color-mask.png)

* `Load Image (Inspire)` holds the colour map in the workflow: a red, a green and a blue box side by side on black. See [Keep a picture in the workflow](ImagesAndBatches.md#keep-a-picture-in-the-workflow).
* Three `Regional Wildcard Encode By Color Mask (Inspire)` take the same map. `#FF0000` gets wool, `#00FF00` ice and `#0000FF` low poly, with the texts of [Three regions on one thing](#three-regions-on-one-thing).
* No node takes black, so that part keeps the plain prompt.
* The boxes are those of the three masks, and so is the result: the two workflows give the same picture, pixel for pixel.

## Regional LoRA Block Weight

`Regional LoRA Block Weight (Inspire)` (`RegionalLBW //Inspire`) makes the entry of one region from a mask, a text and an `LBW_MODEL`: one or more LoRAs with a weight for each block of the model. Use it when a region should get only a part of what a LoRA does. [LoRA Block Weight](LoraBlockWeight.md#what-a-block-weight-does) explains the weights.

* `lbw_model` takes the output of `Make LoRA Block Weight`, `Load LoRA Block Weight` or `Stack LoRA Block Weight`. See [Make and Apply LoRA Block Weight](LoraBlockWeight.md#make-and-apply-lora-block-weight). With [several LoRAs in one LBW_MODEL](LoraBlockWeight.md#several-loras-in-one-lbw_model), the region gets all of them.
* `clip` takes the CLIP of the checkpoint, without these LoRAs. The node puts them on a copy of it, for this text only.
* `mask` is the region.
* `strength_model` is the strength of the LoRAs on the diffusion model inside the region, `strength_clip` their strength on the text encoder that encodes `text`. Both multiply the block weights. They go from -20 to 20, and the default is 1.0.
* `text` is the whole prompt of the region, with the trigger words of its LoRAs. It is encoded as `CLIP Text Encode (Prompt)` does it.
  * An empty `text` gives the region an empty prompt, not `positive`.
  * `{a|b}` is filled in at random, as in `CLIP Text Encode (Prompt)`. `<lora:...>` tags and `__name__` are not read.
* The node has no `model` input. The LoRAs go on the model that is linked to `Apply Regional Adapters (Inspire)`. Link a model without these LoRAs there, or they are applied twice.
* The node returns `REGIONAL_ADAPTER`. One `Apply Regional Adapters (Inspire)` takes entries of this node and of `Regional Wildcard Encode (Inspire)` together.

### A part of a LoRA in one region

[![The left chair with all blocks of the Ice LoRA, and with its input blocks only](../workflow/regional-lora-block-weight.png)](../workflow/regional-lora-block-weight.png)

* The picture is 1216 x 832. `positive` is `photo of two armchairs side by side in a bright living room, front view`. It draws the room around the chairs.
* `Load Image (Inspire)` holds a colour map with the outlines of the chairs, the left one red and the right one green.
* Left chair: `Regional LoRA Block Weight (Inspire)` takes the red outline as `mask`, with a soft edge. Its `text` is the prompt with `made of ice`.
* Right chair: `Regional LoRA Block Weight By Color Mask (Inspire)` takes the colour map and `mask_color` `#00FF00`. Its `text` is the prompt with `w00len, made of wool`.
* Each `LBW_MODEL` comes from a `Make LoRA Block Weight`. The two runs differ in the `preset` of the Ice LoRA only. The wool LoRA has all its blocks, and its entry goes to both `Apply Regional Adapters (Inspire)`.
* Compare the left chair. Upper picture: with `SDXL-ALL`, all blocks, it is a chair of ice, with icicles under the seat.
* Lower picture: with `SDXL-INALL`, the base and the input blocks, it is a chair of pale blue, curly fabric with clear legs.
* The right chair is of olive green wool in both pictures. The rug, the small table and the light differ, because the room is drawn together with the chairs.

### Regional LoRA Block Weight By Color Mask

`Regional LoRA Block Weight By Color Mask (Inspire)` (`RegionalLBWColorMask //Inspire`) takes `color_mask` and `mask_color` in place of `mask`, as [Regional Wildcard Encode By Color Mask](#regional-wildcard-encode-by-color-mask) does. It also returns the `MASK` of the region. The other inputs are those of `Regional LoRA Block Weight (Inspire)`. The right chair [above](#a-part-of-a-lora-in-one-region) is such a region.

## Apply Regional Adapters with LoRA regions

`Apply Regional Adapters (Inspire)` (`ApplyRegionalAdapters //Inspire`) takes the entries of all regions. [Regional adapters](RegionalAdapters.md#apply-regional-adapters) describes the whole node. For the regions of this page:

* `model` takes the model without the LoRAs of the regions. The `MODEL` output stays without them too: they come with `positive` and `negative`. Sample with all three outputs.
* `positive` is the prompt of the part that no region covers.
* `negative` is the negative prompt of the whole picture. The region nodes have no negative prompt of their own.
* Link both, also when the regions cover the whole picture. Without them the run stops:
  ```text
  [Inspire Pack] Apply Regional Adapters: regional_adapter1 needs `positive` and `negative` linked, because it changes the prompt.
  ```
* `regional_adapter1` takes the first region. When you link it, `regional_adapter2` appears, and so on.
* `adapter_scope` is for entries with a reference picture, such as those of IPAdapter Plus or PuLID. It changes nothing for a LoRA region, which is sampled in a model call of its own with either value. See [adapter_scope](RegionalAdapters.md#adapter_scope).
* Put nodes that set something on a prompt, such as `FluxGuidance` or `Apply ControlNet`, after this node, on its `positive` and `negative` outputs. Set on `positive` before it, they do not reach the prompt of a LoRA region.

## IPAdapter and LoRA regions together

`Apply Regional Adapters (Inspire)` takes two kinds of entries at once: regions that follow a reference picture, such as those of IPAdapter Plus, and regions with a prompt and LoRAs of their own. Regional prompts join them through `positive`. One `KSampler` samples all of them together, so the head of a figure can follow a reference while its outfit comes from a LoRA. [Regional adapters](RegionalAdapters.md) describes the reference side: the helpers, their presets and the other kinds of adapters.

| A region that gets | Node of the region | Where it goes |
| --- | --- | --- |
| a reference picture | `Regional Adapter (Inspire)` or its `By Color Mask` form, with the pipe of a helper such as `IPAdapter Model Helper (Inspire)` | a `regional_adapter` input |
| a prompt and LoRAs | `Regional Wildcard Encode (Inspire)`, `Regional LoRA Block Weight (Inspire)` or their `By Color Mask` forms | a `regional_adapter` input |
| a prompt only | `Regional Conditioning Simple (Inspire)` or its `By Color Mask` form: see [Regional prompts](RegionalPrompts.md) | `positive`, through `Conditioning (Combine)` |

* The reference regions of the two workflows below need [ComfyUI IPAdapter Plus](https://github.com/cubiq/ComfyUI_IPAdapter_plus) and the files of the preset `SDXL Plus Face ViT-H`. [IPAdapter Model Helper](RegionalAdapters.md#ipadapter-model-helper) lists them.
* `model` takes the model of the checkpoint, without the LoRAs of the regions. With a FaceID preset, link the `MODEL` output of the helper instead: see [Apply Regional Adapters](RegionalAdapters.md#apply-regional-adapters).
* Link `positive` and `negative`: a LoRA entry needs both.
* A reference region has no text of its own. Where no LoRA region covers it, it is drawn from `positive`, and inside a LoRA region from the text of that region. The reference is added inside its mask in both.
* A LoRA region has the whole prompt of its region in its own text. Name there what the rest of the picture names, as in [Draw the regions](#draw-the-regions).
* Keep `adapter_scope` at `model`, the default. The adapter then runs in the model calls of the LoRA regions too, and its mask limits where it adds its reference. A reference and a LoRA can share one region this way. [adapter_scope](RegionalAdapters.md#adapter_scope) describes the other value.

### A head by a reference and an outfit by a LoRA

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

### Five regions in one scene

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
* The text of the background names the two people in the words of the prompt for the whole picture, and another place: `side by side in a hall made of ice, walls, arches and columns of ice, icicles`, with `<lora:SDXL/style/Ice:1.0>`. [A LoRA for the background only](#a-lora-for-the-background-only) does the same with one person.
* `negative` is one for the whole picture. Besides the usual words it has `three people, crowd`, and the prompt for the whole picture says `two people`, to keep a third person out of the picture.
* `adapter_scope` is `model`, the default. Each step has four model calls: one for each of the three LoRA regions, and one for the part that none of them covers, here the two heads. The two references add no call.
* Upper picture: the prompt for the whole picture alone, with the same seed. A woman with dark hair in a grey jacket and a man with short grey hair and a stubble beard, in a blue pullover, stand in a stone library.
* Lower picture: the woman has the red hair and the freckles of reference 1, and wears a white robe with a blue cape. The man has the older face, the silver hair and the full white beard of reference 2, and wears a light brown coat of knitted wool. Behind both is a hall of ice, with arches, icicles and snow on the floor.

For a scene with this many regions:

* Run the prompt for the whole picture alone first, and draw the heads and the outfits near where the people stand. A person moves a little with the regions: here the left head and outfit lie higher than the woman of the upper picture, and she stands higher in the lower one.
* The places can change with the seed. With the seed 3 the prompt for the whole picture alone has the man on the left: draw the regions for the seed that you use.
* A region can add a thing where the scene has room for it, like the rabbit between the two dogs in [Draw the regions](#draw-the-regions). Laid on a body that another region draws, it can change that body instead: with a region for a rabbit of ice in front of the man's coat, in place of the hall of ice, this scene has a sleeve of ice and no rabbit.
* Let a region be the outline of a thing, or the whole background. With a region on a part of the wall behind the man, in place of the hall of ice, this scene has ice that ends at the edge of the mask, and stone below it.
* The width of the picture matters for the number of people. The prompt for the whole picture alone gives a third person at 1344 x 768 with the seeds 1 and 3, and two people at 1216 x 832 with the seeds 1, 3 and 4.

## One figure from several setups

Here two LoRAs of two characters make one woman: the head comes from one LoRA and the outfit from the other. With both LoRAs on the model, it is hard to steer which of them draws what. With a region for each, the masks decide it.

[![Both character LoRAs on the model, and the head of one with the outfit of the other](../workflow/regional-lora-one-figure.png)](../workflow/regional-lora-one-figure.png)

* The checkpoint is `animagineXLV3_v30.safetensors`, an SDXL model for anime pictures. The picture is 1024 x 1024, with the seed 3. Both LoRAs have strength 0.8.
* `Load Image (Inspire)` holds a colour map with a red ellipse for the head and a green shape for the body. `Blur Image/Mask` softens the edges. Two `Convert Image to Mask` take the red and the green channel as the two masks.
* The ellipse covers the face and the hair, except its lowest tips. The two regions meet at the neck.
* Head region: the words of 2B with `<lora:SDXL/person/2b_nier_automata:0.8>`. Body region: the words of Chun-Li's outfit with `<lora:SDXL/person/chun-li_xl_v1:0.8>`.
* The rest of both texts is `positive`: `solo, adult woman` at the start and `temple courtyard, daylight, upper body, front view, facing viewer` at the end. The two regions and the background then describe one woman in one place.
* `negative` is shared by the head, the body and the background. Besides the usual words it names things that neither part should bring in: `hair ribbon, hair bun` from the character of the outfit, and details of the dress of the character of the head.
* Upper picture: the usual way, with both LoRAs on the model and the words of both in one prompt. The outfit is a mix: the long puffy sleeves of 2B's dress, in the blue of the qipao, with a white sash.
* Lower picture: the head is 2B's, with the short white hair, the black hairband and the blue eyes. The outfit is Chun-Li's, a blue qipao with gold trim, short puffy sleeves and a white sash.
* The usual way can come close too when the prompt describes every garment. The regions keep each LoRA on its part without that.

## A LoRA for the background only

A region need not be the subject. Here a LoRA for scenes under water gets the background, and the woman in front of it stays without it.

[![The under water LoRA on the whole picture, and on the background only](../workflow/regional-lora-background.png)](../workflow/regional-lora-background.png)

* The colour map in `Load Image (Inspire)` is blue, with the shape of a person in black. `Regional Wildcard Encode By Color Mask (Inspire)` takes the blue, `#0000FF`. The black shape gets no entry.
* `positive` is the prompt for the subject: `photo of a woman in a yellow raincoat, short dark hair, upper body, front view, looking at the camera, on a city street in daylight`.
* The text of the region names the same woman in the same words, and another place: `under the water, deep blue sea, coral reef, fish and air bubbles`, with `<lora:SDXL/style/SDXL_under_water_Sa_May_V1:1.0>`.
* Upper picture: the LoRA on the whole model, with its words for the whole picture. The woman is under water too: her face is pale and greenish, with ripples of light on it, and the yellow of her raincoat is dull.
* Lower picture: the LoRA on the background only. Behind the woman are the deep blue sea, the coral reef and the bubbles. Her face has the colours of daylight, and her raincoat is bright yellow.
* The street of `positive` does not show, because the black shape leaves room for the woman only.

## A LoRA for a small part

A region can be as small as the eyes of a portrait. Here a LoRA for ornate gold gets only that part.

[![A portrait without the region, and with the gold LoRA on the eyes](../workflow/regional-lora-detail.png)](../workflow/regional-lora-detail.png)

* The picture is 1024 x 1024, with the seed 2. `positive` is `photo of a 40 year old woman with dark hair tied back, black coat with a high collar, head and shoulders portrait, looking at the camera, plain grey background, studio light`.
* `Load Image (Inspire)` holds a white ellipse over the eyes. `Convert Image to Mask` and `Blur Image/Mask` make a mask with a soft edge of it.
* The text of the region is the same prompt with `wearing an ornate golden mask over the eyes <lora:SDXL/style/Dhevv-AncientTotemStyle-Gold:1.0>` at the end.
* Upper picture: the same seed without the region.
* Lower picture: the woman wears an ornate golden mask around her eyes. Her mouth, her hair, the coat and the grey background look much the same, with small changes such as the pullover and the button of the coat.
* The point of the golden mask reaches above the ellipse. The part outside a region follows what the region draws.
* The words alone can already give a golden mask, and the LoRA changes its ornament. The example shows where the region acts.

The two faces side by side, in full size:

![The face without the region, and with the golden mask](../images/regional-lora-detail-crop.jpg)

## With regional prompts

[Regional prompts](RegionalPrompts.md) go on `positive`, beside the LoRA regions. A part that needs words of its own and no LoRA can stay a regional prompt.

[![A cat and a dog by regional prompts, and a rabbit of ice between them by a LoRA region](../workflow/regional-lora-regional-prompts.png)](../workflow/regional-lora-regional-prompts.png)

* The picture is 1216 x 832, with the seed 2. The colour map has a red box on the left, a blue box on the right, and the outline of a rabbit in green between them.
* Two `Regional Conditioning Simple (Inspire)` make the regional prompts: `photo of a ginger tabby cat sitting on a grey sofa in a living room` for the red box, and `photo of a golden retriever sitting on a grey sofa in a living room` for the blue one. `strength` is 1.0.
* Two `Conditioning (Combine)` join them with the prompt for the whole picture, `photo of a ginger tabby cat on the left and a golden retriever on the right, sitting on a grey sofa in a living room`. It names both animals and their places too. The result goes to `positive` of `Apply Regional Adapters (Inspire)`.
* `Regional Wildcard Encode (Inspire)` takes the outline of the rabbit, with a soft edge, and the text `photo of a rabbit sculpture made of ice on a grey sofa in a living room <lora:SDXL/style/Ice:1.0>`.
* The result has a ginger cat on the left, a golden retriever on the right, and a rabbit of clear ice between them. The grey sofa goes on behind the rabbit.
* Inside a LoRA region, the regional prompts of `positive` do not act. Draw the regions side by side.
* A `Regional Wildcard Encode (Inspire)` without a `<lora:...>` tag also gives a region a prompt only. Its text takes the place of `positive` there, while a regional prompt shares its region with the prompt for the whole picture.

## What a region costs, and the limits

* Each region with LoRAs adds a model call to every step. With three such regions and a part that none of them covers, a step has four model calls where the plain prompt has one.
* ComfyUI also keeps the weights that the LoRAs of each region change, on the GPU or in RAM. Every region with LoRAs adds memory as well as time.
* The LoRAs of a region need a checkpoint that is not quantized.
  * On a mixed precision checkpoint, for example an fp8 scaled one, the sampling stops with an `AssertionError`.
  * On a GGUF model of [ComfyUI-GGUF](https://github.com/city96/ComfyUI-GGUF), the quantized weights stay without the LoRAs, and the log has a line `ERROR lora ...` for each of them.
* A LoRA that changes the shape of a weight cannot be limited to a region. The sampling stops with a size error.
* Entries that give the same region a prompt each share it: a LoRA entry and an InstantID entry on one region count half each.
