# LoRA Block Weight

A LoRA changes many blocks of a model at once. The LoRA Block Weight nodes apply a LoRA with a weight for each block, so that you keep the part of its effect that you want, or find out which blocks carry it. The idea and the form of the weights come from [sd-webui-lora-block-weight](https://github.com/hako-mikan/sd-webui-lora-block-weight).

There is a [video](https://www.youtube.com/watch?v=X9v0xQrInn8) of this tutorial. The video shows an older version.

## The smallest example

1. Save the picture below and drag the file onto the canvas.
2. The workflow uses the SD1.5 checkpoint epiCRealism (`epicrealism_naturalSinRC1VAE.safetensors`) and the SD1.5 clothing LoRA European Style Dress (`EuropeanStyleDress.safetensors`). With the words `european style dress` in the prompt, this LoRA dresses the subject in a European-style gown with frills, lace and sleeves. Select a checkpoint and a LoRA that you have.
3. Click **Run**.

[![The same prompt with SD-NONE, SD-ALL and SD-INALL](../workflow/lora-block-weight.png)](../workflow/lora-block-weight.png)

* The three samplers get the same prompt, a blond woman in a blue european style dress at a table in a cafe with a cup of coffee, and the same seed.
* Each sampler has its own `VAE Decode` and preview. The title of each preview names its preset.
* `LoRA Loader (Block Weight)` (`LoraLoaderBlockWeight //Inspire`) with the preset `SD-NONE` sets every weight to 0, so it applies nothing of the LoRA. The upper preview is what the checkpoint makes alone: a plain sleeveless blue summer dress.
* The preset `SD-ALL` applies every block of the LoRA. The middle preview is a shiny blue gown with puffed, frilled sleeves and pearl trims.
* The preset `SD-INALL` keeps the base and the input blocks, and drops the middle and output blocks. The lower preview is a plain dark blue dress with short sleeves: the frills and the trims of the LoRA are gone.
* The loader returns `model` and `clip` as the core `Load LoRA (Model and CLIP)` node does. Encode the prompt with its `clip`.

## LoRA Loader Block Weight

`LoRA Loader (Block Weight)` loads a LoRA and applies each block of it with its own weight.

* `lora_name` selects the LoRA. `category_filter` shows only the LoRAs of one subfolder of `models/loras` in the list of `lora_name`. `All` shows every LoRA.
* `lora_name` also takes a link. Connect the output of a `Primitive` node to the `lora_name` input of the loader: the `Primitive` then lists the LoRAs and selects one. A `STRING` output, such as that of the core `Text` node, does not connect to `lora_name`.
* `strength_model` and `strength_clip` work as in `Load LoRA (Model and CLIP)`. They multiply the weight of every block.
* `block_vector` holds the weight of each block. See [The block vector](#the-block-vector).
* `preset` copies the vector of a preset into `block_vector`. See [Presets](#presets).
* `A` and `B` are the values of the letters `A` and `B` in the vector. The defaults are 4 and 1.
* `seed` sets the random numbers of the letters `R` and `U`. On a new node, `control_after_generate` is `randomize`: the seed changes after each Run, and so do the numbers. Set it to `fixed` to keep them.
* `inverse` turns each weight into 1 minus the weight.
* `bypass` returns `model` and `clip` unchanged. `strength_model` and `strength_clip` both at 0 do the same.
* `populated_vector` is the vector as the node applied it: one entry for the base and each block of the LoRA, with the letters turned into numbers and `inverse` worked out. With `bypass` it is empty.
* The default of `block_vector` is `1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1`, the vector of `SD-OUTALL`. It does not apply the whole LoRA: select `SD-ALL` for that.

[![Load LoRA, SD-ALL and the default block_vector](../workflow/lbw-loader.png)](../workflow/lbw-loader.png)

* The three samplers get the prompt of the smallest example with another seed.
* `Load LoRA` of ComfyUI applies the LoRA at strength 1, in the upper preview: a shiny blue gown with ruffles and pearl trims.
* `LoRA Loader (Block Weight)` with `SD-ALL` gives the same pixels, in the middle preview.
* The same loader with the default `block_vector` applies the base and the output blocks only. The lower preview is a light blue dress with frilled sleeves and pearl buttons, less shiny and less ornate than the whole LoRA.

## The block vector

`block_vector` is a list of weights separated by commas.

* The first entry is the **base**. It weights everything of the LoRA outside the blocks, such as the text encoder.
* Each further entry weights one block of the LoRA, in this order: the input blocks, the middle blocks and the output blocks of the UNet of SD1.5 and SDXL, then the double blocks and the single blocks of FLUX, then the layers of Z-Image. The layers are blocks of their own after V1.25, see [Z-Image layers](#z-image-layers).
* The entries follow the blocks that the LoRA has, not the blocks of the model. [LoRA Block Info](#lora-block-info) lists them. The LoRA of the examples has 16 blocks, so its vector has 17 entries, as the `SD-` presets have.
* A LoRA for another model, such as SD3, has none of these blocks. All its weights then fall under the base. In V1.25 the loader left out part of the weights of an SD3 LoRA. After V1.25 it applies all of them.
* A vector needs at least 12 entries. With fewer, the node stops with `invalid block_vector`.
* When the vector is shorter than the blocks of the LoRA, the last entry holds for the remaining blocks. Entries past the last block are not used.
* Text before a colon is a name, and the node ignores it: `MYTEST:1,0,0,...` is the vector `1,0,0,...`.
* The name of a preset alone, such as `SD-OUTALL`, gives the vector of that preset.

An entry is a number or a letter.

* A number is the weight. 0 turns the block off, and 1 applies it at full strength. A negative number applies it with a negative strength.
* `A` is the value of the widget `A`, and `a` is half of it. `B` and `b` do the same with `B`.
* `R` is a random number from 0 to 3. `U` is a random number from -1.5 to 1.5. Both are rounded to two places. `r` and `u` are the same as `R` and `U`.

[![What each block vector becomes](../workflow/lbw-vectors.png)](../workflow/lbw-vectors.png)

* Each row is one `LoRA Loader (Block Weight)` with another `block_vector`, and `Preview as Text` on its right shows its `populated_vector`. The workflow samples nothing.
* `1,A,A,A,a,a,a,B,B,B,b,b,b,0,0,0,0` with `A` 2 and `B` 0.6 gives `1,2.0,2.0,2.0,1,1,1,0.6,0.6,0.6,0.3,0.3,0.3,0,0,0,0`.
* `1,R,R,R,R,R,R,R,R,U,U,U,U,U,U,U,U` with the seed 5 gives numbers from 0 to 3 for `R` and from -1.5 to 1.5 for `U`. The same seed gives the same numbers again.
* `inverse` turns the vector of `SD-INALL`, `1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0`, into `0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1`.
* The preset name `SD-OUTALL` gives the vector of the preset.
* The last four rows are explained below: two named weights (`%default=0, base=0.5, in=0.3, in1-3=1.0` and `%default=0, base=1, out=-1`), the sub-block vector `B7.SUB7`, and `Make LoRA Block Weight` with `bypass` on.

### Sub-blocks

A block of a LoRA holds several weights, its sub-blocks. [LoRA Block Info](#lora-block-info) shows how many each block has.

* To weight the sub-blocks of one block, write their weights in its entry, separated by spaces.
* This vector applies only the 7th sub-block of the 7th entry, with the weight `A`. The 7th entry is the 6th block of the LoRA, `IN8` of the LoRA of the examples.
  ```text
  B7.SUB7:0,0,0,0,0,0, 0 0 0 0 0 0 A 0 0 0 0 0 ,0,0,0,0,0,0,0,0,0,0
  ```
* `B7.SUB7` is a name and does nothing.
* The sub-blocks follow the order of the weights in the model. When an entry has fewer weights than the block has sub-blocks, the last one holds for the rest.
* `populated_vector` shows the weight of the first sub-block of each block. For this vector it shows 0 in every entry, although the 7th sub-block of `IN8` is applied.

### Named weights

A vector that starts with `%` names the blocks instead of listing them.

* The items are separated by commas: `default`, `base`, `in`, `mid`, `out`, `double` and `single`, and after V1.25 `layer` for the [layers of Z-Image](#z-image-layers).
* `default=<value>` sets every block that no other item sets. Without it, the default is 1.
* `base=<value>` sets the base. Without it, the base gets the default.
* `in=<value>` sets all input blocks. `mid`, `out`, `double` and `single` do the same for theirs.
* `in2=<value>` sets the second input block of the LoRA. The number counts the blocks of the LoRA from 1. It is not the number of the block in the model.
* `in1-3=<value>` sets the first to the third input block.
* The items are applied from left to right, so a later item overrides an earlier one. `default` and `base` are read first, wherever they stand.
* A number past the last block of its kind is ignored.
* A value must be a number of 0 or more. A minus sign or a letter such as `A` makes the node skip the item without a message: `%default=0, base=1, out=-1` leaves the output blocks at 0.
* `%default=0, base=0.5, in=0.3, in1-3=1.0` gives `0.5,1,1,1,0.3,0.3,0.3,0,0,0,0,0,0,0,0,0,0`: the base 0.5, the first three input blocks 1, the other input blocks 0.3 and the rest 0.

[![The input blocks only against the output blocks only](../workflow/named-lbw.png)](../workflow/named-lbw.png)

* `%default=0, base=1, in=1` keeps the base and the input blocks. Its `populated_vector` is the vector of `SD-INALL`, and the upper preview is the lower preview of the smallest example.
* `%default=0, base=1, out=1` keeps the base and the output blocks, the vector of `SD-OUTALL`.
* With the input blocks only, the dress is plain. With the output blocks only, in the lower preview, it has frills on the neckline and the sleeves and a pearl trim, the style of the LoRA.

### Presets

`preset` lists the presets of the files `resources/lbw-preset.txt` and `resources/lbw-preset.custom.txt` in the folder of the pack. Picking one copies its vector into `block_vector`.

[![LoRA Loader (Block Weight) after picking SD-INALL](../workflow/lbw-preset.png)](../workflow/lbw-preset.png)

* The picture shows the node after picking `SD-INALL`: `preset` shows the name and the vector, and `block_vector` holds the vector.
* Type in the list to filter it.
* The node uses only `block_vector`. After you edit `block_vector`, `preset` still shows the last pick.
* The names start with the model they are for: `SD-` for SD1.5 (17 entries), `SDXL-` (12 entries), `FLUX-` (58 entries) and, after V1.25, `ZIMAGE-` (31 entries). The `LyC` presets are for LoRAs with more blocks: 27 entries for SD1.5 and 21 for SDXL.
* `SD-ALL` applies all blocks and `SD-NONE` none. `SD-INALL` and `SD-OUTALL` apply the base and the input or the output blocks. `SD-ROUT`, `SD-AOUT` and `SD-AB` use the letters `R`, `A` and `B`.
* To add your own presets, copy `resources/lbw-preset.custom.txt.example` to `resources/lbw-preset.custom.txt` and edit it. Each line is a name, a colon and a vector: `MYPRESET:1,1,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1`. The example file holds presets such as `SD-FACE` and `SD-PALETTE`.
* Keep your presets in `lbw-preset.custom.txt`. `lbw-preset.txt` comes with the pack.
* The list is made when the page loads. After you edit the file, press `R` on the canvas.
* Lines that start with `@` are test presets. Only `XY Input: LoRA Block Weight` lists them. See [XY Input LoRA Block Weight](#xy-input-lora-block-weight).

### Z-Image layers

After V1.25, each of the 30 layers of a Z-Image LoRA, `layers.0` to `layers.29`, is a block of its own. In V1.25 every weight of such a LoRA takes the first entry of the vector, and the other entries do nothing.

* A Z-Image vector has 31 entries: the base, then one for each layer. The base weights what lies outside the layers: the refiners, the embedders and the final layer.
* The presets `ZIMAGE-ALL`, `ZIMAGE-1to10`, `ZIMAGE-11to20` and `ZIMAGE-21to30` apply the base and all layers, or the base and ten of the layers.
* In [named weights](#named-weights), `layer=<value>` sets all layers, `layer3=<value>` the third one and `layer1-10=<value>` the first ten: `%default=0, base=1, layer11-20=1` is the vector of `ZIMAGE-11to20`.
* [LoRA Block Info](#lora-block-info) lists the layers in a section `[Layers(DiT)]`, as `LAYER0` to `LAYER29`.
* The default `block_vector` of the node, `1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1`, turns the first seven layers off and applies the others: the last entry holds for the remaining layers. Pick `ZIMAGE-ALL` to apply the whole LoRA. A workflow that used the node with the default vector as a plain loader of a Z-Image LoRA gives another picture after V1.25.
* The same holds for other models whose diffusion model keeps its blocks as `layers.N`, such as Lumina Image 2.0. Only Z-Image was run for this page.

[![A Z-Image LoRA with all layers, and with ten layers at a time](../workflow/lbw-zimage.png)](../workflow/lbw-zimage.png)

* The model is Z-Image Turbo: `z_image_turbo_bf16.safetensors` in `Load Diffusion Model`, `qwen_3_4b.safetensors` with the type `lumina2` in `Load CLIP`, and `ae.safetensors` in `Load VAE`. `ModelSamplingAuraFlow` has `shift` 3. Each `KSampler` samples 8 steps with `cfg` 1, `res_multistep` and `simple`, with the same seed.
* The LoRA is `z_image_turbo_childrens_drawings.safetensors`, which draws in the style of a child's drawing. `LoRA Block Info` lists its 30 layers, `LAYER0` to `LAYER29`, with 8 sub-blocks each, and nothing under `[Base blocks]`.
* The first picture has no LoRA: a photo of a fox in front of a cabin.
* `ZIMAGE-ALL` gives a crayon drawing on white paper.
* `ZIMAGE-1to10` and `ZIMAGE-21to30` leave the photo nearly as it is. `ZIMAGE-11to20` gives a marker drawing: with this LoRA, the style sits in the middle layers.
* Each `block_vector` holds the name of the preset alone, which stands for its vector.


## LoRA Block Info

`LoRA Block Info` (`LoraBlockInfo //Inspire`) lists the blocks of a LoRA and the number of sub-blocks of each.

[![The blocks of the LoRA after a Run](../workflow/lora-block-info.png)](../workflow/lora-block-info.png)

* Connect the `MODEL` and `CLIP` of a checkpoint of the family of the LoRA, select the LoRA and click **Run**. The box of the node fills with the list.
* The LoRA of the examples has 6 input blocks (`IN1`, `IN2`, `IN4`, `IN5`, `IN7`, `IN8`), 1 middle block (`MID1`) and 9 output blocks (`OUT3` to `OUT11`), with 12 sub-blocks each.
* `[Base blocks]` lists what the base entry weights: here the 12 layers of the text encoder (`TXT_ENC0` to `TXT_ENC11`), with 6 sub-blocks each.
* The vector of this LoRA has 17 entries: the base, then `IN1` to `IN8`, `MID1` and `OUT3` to `OUT11` in the order of the list.
* The node has no output. The box is not read: what you type there is replaced at the next Run.
* A second Run without a change shows nothing new: the node is taken from the cache. Select another LoRA, or change the box, to list again.

## Make and Apply LoRA Block Weight

`Make LoRA Block Weight` (`MakeLBW //Inspire`) does the first half of the loader: it reads the LoRA and the vector and returns them as an `LBW_MODEL`, without applying them. `Apply LoRA Block Weight` (`ApplyLBW //Inspire`) applies an `LBW_MODEL` to a model and a CLIP.

[![Make LoRA Block Weight applied at three strengths](../workflow/make-apply-lbw.png)](../workflow/make-apply-lbw.png)

* This workflow is for SDXL: the checkpoint epiCRealism XL (`epicrealismXL_v10.safetensors`) and the SDXL LoRA Ice (`Ice.safetensors`). With the word `ice` in the prompt, this LoRA turns a thing into ice. The prompt is `ice, a photograph of a woman, runway, upper body`.
* `Make LoRA Block Weight` reads the LoRA once, with the preset `SDXL-OUTALL`: the base and the output blocks. Its widgets work as in the loader, without the strengths.
* Three `Apply LoRA Block Weight` nodes apply it at `strength_model` and `strength_clip` 1, 0.5 and 0.25. The three samplers have the same prompt and seed.
* Each sampler has its own preview, titled with its strength. At strength 1, in the upper preview, the woman wears a frosted top of ice with an icy collar and belt. At 0.5 she wears a jacket of clear ice. At 0.25, in the lower preview, only a glossy, icy sheen is left on a pale blue suit.
* `Save LoRA Block Weight` writes the `LBW_MODEL` to a file. See the next section.
* After V1.25, `bypass` of `Make LoRA Block Weight` gives an `LBW_MODEL` without weights: `populated_vector` is empty, and `Apply LoRA Block Weight` returns the model as it is without the LoRA. Up to V1.25 `bypass` does nothing: the node returns the block weights also with `bypass` on, and the last node of [the vectors picture](#the-block-vector) shows it. To run without the LoRA there, connect the model and the CLIP of the checkpoint past `Apply LoRA Block Weight`.
* Apply an `LBW_MODEL` to a model of the family it was made with.

## Save and Load LoRA Block Weight

`Save LoRA Block Weight` (`SaveLBW //Inspire`) writes an `LBW_MODEL` to a file, and `Load LoRA Block Weight` (`LoadLBW //Inspire`) reads it back. Both work after V1.25. In V1.25, saving failed for every LoRA, and a loaded file applied nothing.

[![Save LoRA Block Weight writes the block weights of Make LoRA Block Weight](../workflow/save-lbw.png)](../workflow/save-lbw.png)

* `Make LoRA Block Weight` reads the Ice LoRA with `SDXL-OUTALL`, as in the section above. `Save LoRA Block Weight` writes its `LBW_MODEL` to a file, `ice-runway_00001_.lbw.safetensors` on the first run.
* `Apply LoRA Block Weight` applies the same block weights at strength 1. The preview shows what the file holds: the frosted top of ice of the section above.
* `Save LoRA Block Weight` has no output and shows nothing on the canvas. The file is in `models/lbw_models`.
* The file is named `<filename_prefix>_00001_.lbw.safetensors`. The number grows with each file.
* The file holds the weights of the blocks that are not 0, with their block weights. It does not need the LoRA file to be applied.
* Unless ComfyUI runs with `--disable-metadata`, the file also holds the workflow that saved it.
* A weight that ComfyUI applies through a function, such as the scale and shift of an SD3 or FLUX modulation in a diffusers LoRA, cannot be written. Save then stops with a message that names the weight.
* `Load LoRA Block Weight` lists the files of `models/lbw_models`. After a save, press `R` on the canvas to see the new file.

[![The block weights loaded from the file](../workflow/save-load-lbw.png)](../workflow/save-load-lbw.png)

* Run the workflow above first, press `R`, then drag this picture onto the canvas.
* The upper sampler takes the model and the CLIP of the checkpoint alone. Its preview shows what the word `ice` does without the LoRA: a sequined, silver-blue top on a frosty runway.
* `Load LoRA Block Weight` reads `ice-runway_00001_.lbw.safetensors`, and `Apply LoRA Block Weight` applies it at strength 1.
* The lower preview has the same pixels as the preview of the workflow above: the file holds the same block weights.

## Create Hook LoRA Block Weight

`Create Hook LoRA Block Weight` (`CreateHookLBW //Inspire`) turns an `LBW_MODEL` into `HOOKS` for the hook nodes of ComfyUI, such as `Set CLIP Hooks`, `Cond Set Props` and `Set Hook Keyframes`. The hooks apply the LoRA only to the prompts that carry them. The node is new after V1.25.

[![One model, sampled with the plain prompts and with the prompts that carry the hooks](../workflow/hook-lbw.png)](../workflow/hook-lbw.png)

* `Make LoRA Block Weight` reads the whole LoRA (`SD-ALL`), and `Create Hook LoRA Block Weight` turns it into hooks.
* `Set CLIP Hooks` gives the hooks to a CLIP. A prompt encoded with that CLIP carries them.
* Both samplers take the model of the checkpoint, without the LoRA, and the prompt of the smallest example with another seed. The upper sampler gets the prompt and the negative prompt from the plain CLIP, the lower one gets both from the CLIP with the hooks.
* The upper preview is a plain sleeveless blue summer dress. The lower preview is a light blue gown with puffed, frilled sleeves and a pearl brooch: the LoRA comes with the prompts, not with the model. It is not the picture that `LoRA Loader (Block Weight)` with `SD-ALL` gives for this seed.
* Give the hooks to the negative prompt as well. With the hooks on the positive prompt only, the negative prompt is sampled without the LoRA, and the picture comes out harsh, with burnt colours.
* `strength_model` and `strength_clip` multiply the block weights, as in `Apply LoRA Block Weight`. Both at 0 return `prev_hooks` unchanged.
* `prev_hooks` takes hooks made before, such as those of another LoRA, and returns them together with the new ones.
* Use the hooks with a model and a CLIP that the LoRA is not applied to. With `LoRA Loader (Block Weight)` or `Apply LoRA Block Weight` for the same LoRA, the LoRA is applied twice.

## XY Input LoRA Block Weight

`XY Input: LoRA Block Weight` (`XY Input: Lora Block Weight //Inspire`) compares block vectors in the `XY Plot` of [Efficiency Nodes](https://github.com/LucianoCirino/efficiency-nodes-comfyui). It needs that pack: without it, the node can be placed, but its outputs have nowhere to go.

* Connect `X (vectors)` to `X` and `Y (effect_compares)` to `Y` of `XY Plot`, and the plot to `KSampler (Efficient)`.
* Each line of `block_vectors` is one column of the plot, in the form `<target vector>/<reference vector>`. Each side is a preset name, `<label>:<vector>` or a vector.
* The label of a column is the preset name, the text before the colon, or else the vector itself.
* `xyplot_mode` sets the rows.
  * `Simple`: `target`, the picture with the target vector.
  * `Diff`: `target`, `reference`, the picture with the reference vector, and `diff`, the difference of the two.
  * `Diff+Heatmap`: also `heatmap`, the difference as colours of `heatmap_palette` laid over the target picture. `heatmap_strength` scales the colours and `heatmap_alpha` sets how much they cover.
* The other widgets work as in `LoRA Loader (Block Weight)`. `A` and `B` are 1 by default here.
* The default lines compare a preset of each part of an SD1.5 LoRA with `SD-ALL`.
* Picking a preset in `preset` adds a line `<preset>/<preset name>`: the target and the reference are the same preset. Change the reference after the slash.

[![SD-NONE, SD-INALL and SD-OUTALL against SD-ALL in an XY Plot](../workflow/xyplot-lbw-v2.png)](../workflow/xyplot-lbw-v2.png)

* The workflow needs Efficiency Nodes. `Efficient Loader` loads epiCRealism and encodes the prompt, a blond woman in a blue european style dress in a rose garden, and its `dependencies` go to `XY Plot`. `KSampler (Efficient)` samples every cell with seed 1081.
* `XY Input: LoRA Block Weight` applies the LoRA of the examples with three lines: `SD-NONE/SD-ALL`, `SD-INALL/SD-ALL` and `SD-OUTALL/SD-ALL`. `xyplot_mode` is `Diff+Heatmap`.
* The plot has one column for each line. The `target` row shows a plain light blue dress without the LoRA, a plain dark blue dress with the input blocks, and a light blue dress with frilled sleeves with the output blocks.
* The `reference` row is the whole LoRA, the same gown with puffed sleeves and ruffles in each column. The `diff` and `heatmap` rows show where each target differs from it.

The test presets, which start with `@`, write one line for each block, so that each column applies one block alone with the weight `A`.

[![The test preset @SD-BLOCK7-TEST fills block_vectors](../workflow/lbw-test-preset.png)](../workflow/lbw-test-preset.png)

* The picture shows the node after picking `@SD-BLOCK7-TEST:17,12,7`: twelve lines `B7.SUB1` to `B7.SUB12`, each with `A` in one sub-block of the 7th entry. Picking a test preset replaces the lines that were in the box.
* `@<name>:<entries>` writes a line for each entry: `@SD-FULL-TEST:17` gives `B1` to `B17`.
* `@<name>:<entries>,<sub-blocks>,<entry>` writes a line for each sub-block of one entry.
* You can add such lines to `lbw-preset.custom.txt`.
* These lines have no reference vector. Use them with `xyplot_mode` `Simple`.

These two older workflows need Efficiency Nodes and also the custom scripts of pythongosssss (`ShowText|pysssss`). They were made with an older version of the nodes.

* [xyplot-lbw.png](../workflow/xyplot-lbw.png) compares the default lines with `Diff+Heatmap`. The plot below is a result of this kind: the `diff` row is the difference to the reference, and the heatmap shows the changed areas in yellow.
* [xyplot-lbw2.png](../workflow/xyplot-lbw2.png) applies each of the 17 entries alone with `@SD-FULL-TEST:17`, for three seeds.

![An XY Plot of block vectors with Diff+Heatmap](../images/lora-block-weight-xyplot.jpg)

## Wildcards

The `<lora:...>` tags of the Impact Pack wildcards take a block vector with `LBW=`, and apply the LoRA through `LoRA Loader (Block Weight)`. See [Lora Block Weight support](../../ComfyUI-Impact-Pack/tutorial/ImpactWildcard.md#lora-block-weight-support).

* The nodes that load the LoRAs of a wildcard text do this: `ImpactWildcardEncode`, the Detailer nodes with a wildcard, `Wildcard Encode (Inspire)` and `Make Basic Pipe (Inspire)`.
* `ImpactWildcardProcessor` returns text, so it applies no LoRA.
