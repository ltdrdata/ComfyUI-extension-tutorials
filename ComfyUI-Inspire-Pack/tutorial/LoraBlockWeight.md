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
* `populated_vector` is the vector as the node applied it to this LoRA: an entry for the base and for each block of the LoRA that the vector reaches, with the letters turned into numbers and `inverse` worked out. See [What populated_vector shows](#what-populated_vector-shows). With `bypass` it is empty.
* The default of `block_vector` is `1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1`, the vector of `SD-OUTALL`. It is written for an SD1.5 LoRA and does not apply the whole LoRA: select `SD-ALL` for that, or write `%default=1`, which applies the whole LoRA of any model.
* When the weights do not fit the LoRA, the node still runs. After V1.25 it gets a bubble that says so, see [When the weights do not fit the LoRA](#when-the-weights-do-not-fit-the-lora).

[![Load LoRA, SD-ALL and the default block_vector](../workflow/lbw-loader.png)](../workflow/lbw-loader.png)

* The three samplers get the prompt of the smallest example with another seed.
* `Load LoRA` of ComfyUI applies the LoRA at strength 1, in the upper preview: a shiny blue gown with ruffles and pearl trims.
* `LoRA Loader (Block Weight)` with `SD-ALL` gives the same pixels, in the middle preview.
* The same loader with the default `block_vector` applies the base and the output blocks only. The lower preview is a light blue dress with frilled sleeves and pearl buttons, less shiny and less ornate than the whole LoRA.

## What a block weight does

A LoRA is a set of changes, one for each weight of the model that it was trained to change. The LoRA Block Weight nodes sort these changes into groups and give each group a strength of its own.

* The **base** is everything of the LoRA outside the blocks: the text encoder, and the weights of the model that are in no block. For the LoRA of the examples, that is the text encoder: 72 changes.
* A **block** is one numbered part of the model: an input, middle or output block of the UNet of SD1.5 and SDXL, a double or single block of FLUX, a layer of Z-Image. After V1.25 the nodes find the blocks of every other model that ComfyUI loads as well, such as SD3, Qwen-Image or Wan: see [The blocks of each model](#the-blocks-of-each-model). The LoRA of the examples has 16 blocks: `IN1`, `IN2`, `IN4`, `IN5`, `IN7`, `IN8`, `MID1` and `OUT3` to `OUT11`.
* A **sub-block** is one change inside a block. Each block of that LoRA has 12.
* [LoRA Block Info](#lora-block-info) lists the base, the blocks and the number of sub-blocks of any LoRA.

A weight says how much of the LoRA a group gets.

| weight | what the group gets |
| --- | --- |
| `0` | nothing of the LoRA |
| `1` | the LoRA as `Load LoRA` applies it |
| `0.5` | half of it |
| `2` | twice as much |
| `-0.5` | half of it, with the opposite sign |

* `strength_model` multiplies every weight for the model, and `strength_clip` for the text encoder.
* The weights are in the model, not only in the text that the node returns. Measured on SD1.5 after the node: a block at `0.5` holds 0.50 of each of its 12 changes, a block at `2` holds 2.00, a block at `-0.5` holds -0.50.

There are three ways to write the weights.

| way | what it is for | example |
| --- | --- | --- |
| [The block vector](#the-block-vector) | a weight for each block, by its place | `1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1` |
| [Named weights](#named-weights) | blocks by their name, by their place in the model or by a part of the model, for a LoRA of any model | `%default=0, base=1, out=1` |
| [Sub-blocks](#sub-blocks) | a weight for each change inside one block | `0 0 0 0 0 0 1 0 0 0 0 0` as one entry |

The two lines of the first two rows give the same weights for the LoRA of the examples. Most uses need no more than the first two ways.

A block vector is written for one kind of LoRA: its entries go by place, so it fits a LoRA with the same blocks. A line of named weights says which blocks it means, so the same line can be given to a LoRA with other blocks, and to a LoRA of another model.

## The block vector

`block_vector` is a list of weights separated by commas. The first entry is the base, and each further entry is one block of the LoRA.

For the LoRA of the examples:

| entry | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| weights | base | `IN1` | `IN2` | `IN4` | `IN5` | `IN7` | `IN8` | `MID1` | `OUT3` | `OUT4` | `OUT5` | `OUT6` | `OUT7` | `OUT8` | `OUT9` | `OUT10` | `OUT11` |

* The blocks come in the order of the model: the input blocks, the middle blocks and the output blocks of a UNet such as SD1.5 and SDXL, the double blocks and then the single blocks of FLUX, the layers of Z-Image. For any other model, they are its blocks from the first to the last. See [The blocks of each model](#the-blocks-of-each-model).
* The entries follow the blocks that the LoRA has, not the blocks of the model. The LoRA of the examples has no `IN3`, so the fourth entry is `IN4`. [LoRA Block Info](#lora-block-info) lists the blocks of a LoRA.
* A vector written for one LoRA fits another LoRA only when both have the same blocks. A FLUX LoRA trained on its single blocks alone has no double blocks, so the entries after the base are its single blocks, also in a vector written for 19 double and 38 single blocks. [Named weights](#named-weights) avoid this.
* Up to V1.25, the nodes know only the blocks of a UNet and of FLUX. A LoRA for another model, such as SD3, has no blocks there: all its weights fall under the base, and only the first entry of the vector counts. After V1.25 such a LoRA has an entry for each of its blocks.
* **A workflow that gave such a LoRA a vector gets another picture after V1.25 when the entries of the vector differ from the first one.** The default vector applies a whole SD3 LoRA up to V1.25. After V1.25 it leaves out the first seven blocks of that LoRA, and the node says that the vector does not fit.
* In V1.25 the loader left out part of the weights of an SD3 LoRA. After V1.25 it applies all of them.
* Up to V1.25 a vector needs at least 12 entries. With fewer, the node stops with `invalid block_vector`. After V1.25 a shorter vector runs.
* When the vector is shorter than the blocks of the LoRA, the last entry holds for the remaining blocks. Entries past the last block are not used. After V1.25 the node says so, see [When the weights do not fit the LoRA](#when-the-weights-do-not-fit-the-lora).
* Text before a colon is a name, and the node ignores it: `MYTEST:1,0,0,...` is the vector `1,0,0,...`.
* The name of a preset alone, such as `SD-OUTALL`, gives the vector of that preset.

![Each block of the LoRA alone](../images/lbw-blocks.jpg)

* The 18 pictures come from the workflow of [the smallest example](#the-smallest-example), with one prompt and one seed. The base is 1 in all of them.
* With the base only, the checkpoint draws a plain sleeveless dress. With the whole LoRA it draws a gown with long frilled sleeves and trims.
* In each other picture one entry is 1 and the other blocks are 0. No block gives the gown alone. `IN8` gives sleeves off the shoulder and buttons, `OUT3` a laced bodice, and most other blocks leave the plain dress.
* Which block carries what differs from LoRA to LoRA. A sheet like this one, or [XY Input LoRA Block Weight](#xy-input-lora-block-weight), shows it for yours.

An entry is a number or a letter.

| entry | weight |
| --- | --- |
| a number | that number. It may be above 1 or below 0. |
| `A`, `B` | the value of the widget `A` or `B` |
| `a`, `b` | half of the widget `A` or `B` |
| `R`, `r` | a random number from 0 to 3, rounded to two places |
| `U`, `u` | a random number from -1.5 to 1.5, rounded to two places |

* The letters let you change many entries with one widget: write `A` in the entries of the blocks you want to tune, and turn `A`.
* The random numbers follow `seed`. The same seed gives the same numbers.
* `inverse` turns every weight, the base too, into 1 minus the weight: 1 becomes 0, 0 becomes 1, 2 becomes -1. A vector that keeps some blocks then drops exactly those blocks.

[![What each block vector becomes](../workflow/lbw-vectors.png)](../workflow/lbw-vectors.png)

* Each row is one `LoRA Loader (Block Weight)` with another `block_vector`, and `Preview as Text` on its right shows its `populated_vector`: the weights the node applied. The workflow samples nothing.
* `1,A,A,A,a,a,a,B,B,B,b,b,b,0,0,0,0` with `A` 2 and `B` 0.6 gives `1,2.0,2.0,2.0,1,1,1,0.6,0.6,0.6,0.3,0.3,0.3,0,0,0,0`.
* `1,R,R,R,R,R,R,R,R,U,U,U,U,U,U,U,U` with the seed 5 gives numbers from 0 to 3 for `R` and from -1.5 to 1.5 for `U`. The same seed gives the same numbers again.
* `inverse` turns the vector of `SD-INALL`, `1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0`, into `0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1`.
* The preset name `SD-OUTALL` gives the vector of the preset.
* The last four rows are explained below: two lines of [named weights](#named-weights), the [sub-block](#sub-blocks) vector `B7.SUB7`, and `Make LoRA Block Weight` with `bypass` on.

### Presets

`preset` lists the presets of the files `resources/lbw-preset.txt` and `resources/lbw-preset.custom.txt` in the folder of the pack. Picking one copies its vector into `block_vector`.

[![LoRA Loader (Block Weight) after picking SD-INALL](../workflow/lbw-preset.png)](../workflow/lbw-preset.png)

* The picture shows the node after picking `SD-INALL`: `preset` shows the name and the vector, and `block_vector` holds the vector.
* Type in the list to filter it.
* The node uses only `block_vector`. After you edit `block_vector`, `preset` still shows the last pick.
* The names start with the model they are for: `SD-` for SD1.5 (17 entries), `SDXL-` (12 entries), `FLUX-` (58 entries) and, after V1.25, `ZIMAGE-` (31 entries). The `LyC` presets are for LoRAs with more blocks: 27 entries for SD1.5 and 21 for SDXL.
* `SD-ALL` applies all blocks and `SD-NONE` none. `SD-INALL` and `SD-OUTALL` apply the base and the input or the output blocks. `SD-ROUT`, `SD-AOUT` and `SD-AB` use the letters `R`, `A` and `B`.
* After V1.25, ten presets fit a LoRA of any model. See [Presets for any model](#presets-for-any-model).
* To add your own presets, copy `resources/lbw-preset.custom.txt.example` to `resources/lbw-preset.custom.txt` and edit it. Each line is a name, a colon and a vector: `MYPRESET:1,1,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1`. The example file holds presets such as `SD-FACE` and `SD-PALETTE`.
* After V1.25 the value of a preset may also be a line of [named weights](#named-weights): `MYHALF:%default=0, base=1, all2of2=1`. Up to V1.25 such a preset stops the run.
* Keep your presets in `lbw-preset.custom.txt`. `lbw-preset.txt` comes with the pack.
* The list is made when the page loads. After you edit the file, press `R` on the canvas.
* Lines that start with `@` are test presets. Only `XY Input: LoRA Block Weight` lists them. See [XY Input LoRA Block Weight](#xy-input-lora-block-weight).

### Named weights

A vector that starts with `%` names the blocks it weights: all input blocks, the back half of the model, the fourth output block, the cross attention of every block. The same line fits a LoRA whatever blocks it has and, after V1.25, a LoRA of any model.

The node turns the line into a block vector with one value for each block that the LoRA has, and applies that vector. `populated_vector` shows it.

The line is a list of items separated by commas. An item is `<target>=<value>`, or the name of a preset.

| item | what it weights | where it works |
| --- | --- | --- |
| `default=<value>` | every block that no other item weights, and the base when there is no `base` item. Without `default`, these get 1. | every model |
| `base=<value>` | the base | every model |
| `all=<value>` | every block | every model |
| `all1of2=<value>`, `all3of3=<value>` | a part of the model by place: the front half, the last third | every model |
| `in=<value>`, `mid=<value>`, `out=<value>` | all input, middle or output blocks | a UNet, such as SD1.5 and SDXL |
| `double=<value>` | all double blocks: the blocks with a text side and an image side | FLUX, SD3, Qwen-Image and others |
| `single=<value>` | all single blocks. `layer` is the same name. | FLUX, Z-Image, Wan and others |
| `in2=<value>`, `in1-3=<value>` | the second block of that name that the LoRA has, the first to the third | a model with such blocks |
| `IN7=<value>`, `OUT3-5=<value>` | the block with this ID in the model, the blocks from one ID to another | a model with such blocks |
| `out1of2=<value>`, `double2of3=<value>` | a part of the blocks of one name | a model with such blocks |
| `all.cross=<value>`, `IN8.attn2.to_v=<value>` | of the blocks before the dot, only the sub-blocks whose name has the word after the dot | a block with such sub-blocks |
| `SD-OUTALL` | a preset, as the values to start from | as the preset |

* Up to V1.25 a line knows `default`, `base` and the names `in`, `mid`, `out`, `double` and `single`, alone or with a number as in `in2` and `in1-3`. The rest of the table is after V1.25.
* The items may stand in any order. Spaces before and after an item do not matter.
* `default` and `base` are read first, wherever they stand. The other items are applied from left to right, and a later item overrides an earlier one: `%out=1, out2=0.5` leaves the second output block at 0.5, and `%out2=0.5, out=1` leaves all output blocks at 1.
* An item for blocks or sub-blocks that the LoRA does not have changes nothing, and the other items apply. After V1.25 the node says which item it was and why, see [When the weights do not fit the LoRA](#when-the-weights-do-not-fit-the-lora). Up to V1.25 it says nothing.

#### Names for every model

`all` is every block of the model, whatever the model calls them. `<n>of<m>` after a name cuts its blocks into `m` parts and takes part `n`: `all1of2` is the front half, `all2of3` the middle third, `all2-3of3` the last two thirds.

* A part goes by the place of a block in the model, not by the blocks that the LoRA has. SD1.5 has 12 input, 3 middle and 12 output blocks. Its front half is the first 14 of these 27: the input blocks and two middle blocks. For the LoRA of the examples that is its 6 input blocks and `MID1`, and the back half is `OUT3` to `OUT11`.
* `default=0, base=1` before the name keeps the base and turns off the rest, so that the line applies the named part alone. Without them, every block that the line does not name gets 1.

The same line on LoRAs of four models:

| line | LoRA of the examples: 12 in, 3 mid, 12 out | a FLUX.1 LoRA: 19 double, 38 single | an SD3 medium LoRA: 24 double | a Wan 2.1 14B LoRA: 40 single |
| --- | --- | --- | --- | --- |
| `%default=0, base=1, all2of2=1` | `OUT3` to `OUT11` | `SINGLE10` to `SINGLE37` | `DOUBLE12` to `DOUBLE23` | `SINGLE20` to `SINGLE39` |
| `%default=0, base=1, all1of3=1` | the 6 input blocks | `DOUBLE0` to `DOUBLE18` | `DOUBLE0` to `DOUBLE7` | `SINGLE0` to `SINGLE13` |
| `%default=0, base=1, double=1` | no block | the 19 double blocks | all 24 blocks | no block |
| `%default=0, base=1, IN7-8=1, MID=1, OUT3-5=1` | `IN7`, `IN8`, `MID1`, `OUT3`, `OUT4`, `OUT5` | no block | no block | no block |
| `%all.cross=0.5` | `attn2` of every block | no sub-block | no sub-block | `cross_attn` of every block |

![The LoRA off, whole, and by halves on five models](../images/lbw-any-model.jpg)

* Each row is one model with one LoRA, one prompt and one seed. Only `block_vector` changes: the node bypassed, `%default=1`, and the presets `ALL-FRONT-HALF` and `ALL-BACK-HALF`, which are `%default=0, base=1, all1of2=1` and `%default=0, base=1, all2of2=1`.
* The LoRAs are of a character, and of a drawing style for SD3.5 large: the Sage of Dragon Quest III on SDXL, Elsa on Qwen-Image, Misty on Z-Image, Makima on Chroma.
* On Qwen-Image and Z-Image the back half alone gives the character, and the front half leaves the picture close to the one without the LoRA. On Chroma it is the other way round: the red hair comes with the front half. On SDXL the back half gives the hair and the circlet of the character, and the front half gives neither.
* Which part carries what differs from model to model and from LoRA to LoRA. These lines are a quick way to find out for yours.

#### Names of one kind of block

`in`, `mid` and `out` are the input, middle and output blocks of a UNet. `double` is the blocks that keep the text and the image apart, each with weights of its own, and `single` the blocks that do not. `layer` is another word for `single`.

* The nodes read the kind of each block from the model. [The blocks of each model](#the-blocks-of-each-model) lists which models have which.
* The names go by the kind of block, not by what the model calls its blocks. `double=1` weights the `joint_blocks` of SD3 and the `transformer_blocks` of Qwen-Image. `single=1` weights the `layers` of Z-Image and the `blocks` of Wan. On a FLUX LoRA, `layer=0.5` weights the 38 single blocks.
* A model that has no block of that kind gives the name nothing to weight: `double=1` on an SD1.5 or a Wan LoRA, `in=1` on a FLUX LoRA.

#### A number after a name

A lowercase name with a number counts the blocks that the LoRA has. An uppercase name with a number is the ID of a block in the model.

| item | what it weights for the LoRA of the examples |
| --- | --- |
| `in3=1` | the third input block that the LoRA has: `IN4` |
| `IN4=1` | the block with the ID `IN4`: the same block |
| `IN3=1` | nothing: this LoRA has no `IN3` |
| `out1=1`, `OUT3=1` | the first output block that the LoRA has, which is `OUT3` |
| `in1-3=1` | `IN1`, `IN2` and `IN4` |
| `OUT3-5=1` | `OUT3`, `OUT4` and `OUT5` |

* The lowercase numbers start at 1. A number past the last block of that name weights nothing: `in7` for the LoRA of the examples, which has 6 input blocks.
* The IDs are those that [LoRA Block Info](#lora-block-info) lists, and they start at 0: `IN0` to `IN11`, `MID0` to `MID2` and `OUT0` to `OUT11` on SD1.5, `DOUBLE0` to `DOUBLE18` and `SINGLE0` to `SINGLE37` on FLUX.1, `LAYER0` to `LAYER29` on Z-Image.
* An ID is the same block in every LoRA of a model, so a line with IDs means the same for a LoRA and for a LoCon with more blocks. A lowercase number depends on which blocks the LoRA has.
* An uppercase name without a number is the same as the lowercase one: `MID=1` is `mid=1`.

#### Values

A value is a number of 0 or more, and it weights each block of the item as a whole. A list in square brackets gives several values.

| value | what the blocks of the item get | example, for the LoRA of the examples |
| --- | --- | --- |
| `0.5` | each block 0.5 | `%all=0.5` gives `1,0.5,0.5,...` |
| `[1,0.8,0.6]` | a value for each block in turn. The last value holds for the rest. | `%default=0, base=1, out=[1,0.8,0.6]` gives `1,0,0,0,0,0,0,0,1,0.8,0.6,0.6,0.6,0.6,0.6,0.6,0.6` |
| `~[1,0.5,0]` | the values stretched over the blocks: the first third of them gets 1, the second 0.5, the last 0 | `%all=~[1,0.5,0]` gives `1,1,1,1,1,1,1,0.5,0,0,0,0,0,0,0,0,0` |
| `[0 0 0 0 0 0 1 0 0 0 0 0]` | values separated by spaces are the [sub-blocks](#sub-blocks) of one block | `%default=0, base=1, IN8=[0 0 0 0 0 0 1 0 0 0 0 0]` applies the 7th sub-block of `IN8` alone |

* `~[...]` goes by place in the model, as a part does. `%all=~[1,0.5,0]` gives 1 to the input blocks of an SD1.5 LoRA, 0.5 to `MID1` and 0 to the output blocks from `OUT3`. On a FLUX.1 LoRA it gives 1 to the 19 double blocks, 0.5 to `SINGLE0` to `SINGLE18` and 0 to `SINGLE19` to `SINGLE37`.
* The letters `A`, `B`, `R` and `U` and a minus sign belong to the block vector. An item whose value is not a number of 0 or more is left out, and its blocks keep the default: `%default=0, out=A` and `%default=0, out=-1` both leave the output blocks at 0. After V1.25 the node says that it did not read the item. Up to V1.25 it says nothing, and it reads `out=1abc` as 1.
* For a negative weight, turn `inverse` on and write 1 minus the weight. With `inverse`, `%default=1, out=2` gives 0 for the base and the other blocks, and -1 for the output blocks.
* Up to V1.25, the vector that the node builds needs 12 entries, as every block vector does. For a LoRA with fewer than 11 blocks, named weights then stop the run with `invalid block_vector`. After V1.25 they run.

#### Sub-blocks by name

A word after a dot picks the sub-blocks whose name has that word, in the blocks that the item names. The other sub-blocks of those blocks keep what they had.

| after the dot | the sub-blocks it picks | measured on |
| --- | --- | --- |
| `.self` | the self attention: names with `attn1`, `self_attn` or `self_attention` | SD1.5, SDXL, Wan |
| `.cross` | the cross attention, which reads the prompt: names with `attn2` or `cross_attn` | SD1.5, SDXL, Wan |
| `.ff` | the feed-forward part: names with `ff.`, `ff_`, `ffn`, `mlp` or `feed_forward` | SD1.5, SDXL, SD3, Qwen-Image, Z-Image, Wan |
| `.text` | the text side of a double block | FLUX.1, SD3, Qwen-Image |
| `.image` | the image side of a double block: its sub-blocks that are not of the text side | FLUX.1, SD3, Qwen-Image |
| any other word | the sub-blocks whose name has the word: `.attn2.to_v`, `.proj_in`, `.linear1`, `.attention` | every model, by its names |

For the LoRA of the examples, whose blocks have the 12 sub-blocks listed in [Sub-blocks](#sub-blocks):

| line | what each named block becomes |
| --- | --- |
| `%all.cross=0` | `1 1 1 1 1 1 1 0 0 0 0 1` in every block: the LoRA without its cross attention |
| `%default=0, base=1, IN8.cross=1` | `IN8` is `0 0 0 0 0 0 0 1 1 1 1 0`, the other blocks 0 |
| `%all.attn2.to_v=0` | `1 1 1 1 1 1 1 1 1 0 1 1` in every block |
| `%default=0, base=1, IN8.to_v=1` | `IN8` is `0 0 0 1 0 0 0 0 0 1 0 0`: `to_v` is in the names of two sub-blocks, of `attn1` and of `attn2` |
| `%default=0, base=1, IN8.attn2=[1 0.5]` | `IN8` is `0 0 0 0 0 0 0 1 0.5 0.5 0.5 0`: the picked sub-blocks take the values in turn |

* Not every model has every kind. FLUX and SD3 have one attention for the text and the image together, so `.self` and `.cross` pick nothing there: use `.text` and `.image`. Z-Image calls its attention `attention`: write `.attention`.
* On a FLUX.1 LoRA, `%double.text=0` turns off the five sub-blocks of the text side in each double block and leaves the five of the image side.
* When a word picks nothing, the node says so, and its Details list the names of the sub-blocks of the first block it looked in. Take the word from there.

#### A preset to start from

The name of a preset as an item, without `=`, sets the base and every block as the preset alone would. The items after it change single parts.

| line | block vector the node applies, for the LoRA of the examples |
| --- | --- |
| `%SD-OUTALL, MID=0.5` | `1,0,0,0,0,0,0,0.5,1,1,1,1,1,1,1,1,1` |
| `%SD-INALL, base=0` | `0,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0` |

* The letters of a preset stay: `%SD-ROUT, in=0` keeps the random weights of the output blocks.
* A preset whose value is itself a line of named weights puts its items in that place: `%IN-ALL, MID=0.5` is `%default=0, base=1, in=1, MID=0.5`.

#### Presets for any model

After V1.25, `preset` lists ten presets whose values are lines of named weights. One name then gives each LoRA a vector of its own length.

| preset | value | block vector for the LoRA of the examples |
| --- | --- | --- |
| `ALL-FRONT-HALF` | `%default=0, base=1, all1of2=1` | `1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0` |
| `ALL-BACK-HALF` | `%default=0, base=1, all2of2=1` | `1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1` |
| `ALL-1of3` | `%default=0, base=1, all1of3=1` | `1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0` |
| `ALL-2of3` | `%default=0, base=1, all2of3=1` | `1,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0` |
| `ALL-3of3` | `%default=0, base=1, all3of3=1` | `1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1` |
| `IN-ALL` | `%default=0, base=1, in=1` | `1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0` |
| `MID-ALL` | `%default=0, base=1, mid=1` | `1,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0` |
| `OUT-ALL` | `%default=0, base=1, out=1` | `1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1` |
| `DOUBLE-ALL` | `%default=0, base=1, double=1` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0`: SD1.5 has no double blocks |
| `SINGLE-ALL` | `%default=0, base=1, single=1` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0`: SD1.5 has no single blocks |

* On a FLUX.1 LoRA with 57 blocks, `ALL-BACK-HALF` gives 58 entries: the base, 0 for the 19 double blocks and `SINGLE0` to `SINGLE9`, and 1 for `SINGLE10` to `SINGLE37`. `DOUBLE-ALL` applies its 19 double blocks, and `SINGLE-ALL` its 38 single blocks.
* On a Z-Image LoRA, `ALL-2of3` is the vector of `ZIMAGE-11to20`.
* The presets written for one model (`SD-`, `SDXL-`, `FLUX-`, `ZIMAGE-`) are as they were.
* The test presets of [XY Input LoRA Block Weight](#xy-input-lora-block-weight), which start with `@`, exist for SD1.5, SDXL and FLUX alone.

#### Lines and what they become

[![What each line of named weights becomes](../workflow/lbw-percent.png)](../workflow/lbw-percent.png)

* Each row is one `LoRA Loader (Block Weight)` with a line of named weights, and `Preview as Text` on its right shows its `populated_vector`. The workflow samples nothing. It needs the Inspire Pack after V1.25.

| named weights | block vector the node applies, for the LoRA of the examples |
| --- | --- |
| `%default=0, base=1, all2of2=1` | `1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1` |
| `%all=~[1,0.5,0]` | `1,1,1,1,1,1,1,0.5,0,0,0,0,0,0,0,0,0` |
| `%default=0, base=1, IN7-8=1, MID=1, OUT3-5=1` | `1,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,0` |
| `%default=0, base=1, out=[1,0.8,0.6]` | `1,0,0,0,0,0,0,0,1,0.8,0.6,0.6,0.6,0.6,0.6,0.6,0.6` |
| `%SD-OUTALL, MID=0.5` | `1,0,0,0,0,0,0,0.5,1,1,1,1,1,1,1,1,1` |
| `%default=0, base=1, IN8=[0 0 0 0 0 0 1 0 0 0 0 0]` | `1,0,0,0,0,0,0 0 0 0 0 0 1 0 0 0 0 0,0,0,0,0,0,0,0,0,0,0` |
| `%default=0, base=1, IN8.cross=1` | `1,0,0,0,0,0,0 0 0 0 0 0 0 1 1 1 1 0,0,0,0,0,0,0,0,0,0,0` |
| `ALL-FRONT-HALF` | `1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0` |

Two lines of the picture of [The block vector](#the-block-vector), which also read in V1.25:

| named weights | block vector the node applies |
| --- | --- |
| `%default=0, base=0.5, in=0.3, in1-3=1.0` | `0.5,1,1,1,0.3,0.3,0.3,0,0,0,0,0,0,0,0,0,0` |
| `% mid=0.4, default=0.2, in1-3=0.7, out4=1.0` | `0.2,0.7,0.7,0.7,0.2,0.2,0.2,0.4,0.2,0.2,0.2,1,0.2,0.2,0.2,0.2,0.2` |

* In the first line the base is 0.5, the three first input blocks are 1 because `in1-3` stands after `in`, the other input blocks are 0.3, and the rest is the default 0.
* In the second line no `base` item is given, so the base takes the default 0.2. `mid` is the eighth entry, and `out4` is the fourth output block, `OUT6`, the twelfth entry.

A name goes to the right blocks whatever the LoRA lacks.

* The node builds the vector from the blocks of the LoRA that it loads. `%default=0, base=1, single=1` weights the single blocks of a FLUX LoRA at 1, for a LoRA with 19 double and 38 single blocks and for a LoRA with 19 single blocks alone.
* A block vector goes by place, and so does a preset that is a vector, whose name only describes it. On the LoRA with 19 single blocks alone, a FLUX vector that keeps the double blocks and drops the single blocks applies the 19 single blocks.

[![The input blocks only against the output blocks only](../workflow/named-lbw.png)](../workflow/named-lbw.png)

* `%default=0, base=1, in=1` keeps the base and the input blocks. Its `populated_vector` is the vector of `SD-INALL`, and the upper preview is the lower preview of the smallest example.
* `%default=0, base=1, out=1` keeps the base and the output blocks, the vector of `SD-OUTALL`.
* With the input blocks only, the dress is plain. With the output blocks only, in the lower preview, it has frills on the neckline and the sleeves and a pearl trim, the style of the LoRA.

### Sub-blocks

An entry with one value weights its whole block, and most vectors need no more. An entry can also weight the sub-blocks of its block one by one. [LoRA Block Info](#lora-block-info) shows how many each block has.

* Commas separate the blocks. To weight the sub-blocks of one block, write their weights in its entry, separated by spaces.
* This vector applies only the 7th sub-block of the 7th entry, with the weight `A`. The 7th entry is the 6th block of the LoRA, `IN8` of the LoRA of the examples.
  ```text
  B7.SUB7:0,0,0,0,0,0, 0 0 0 0 0 0 A 0 0 0 0 0 ,0,0,0,0,0,0,0,0,0,0
  ```
* `B7.SUB7` is a name and does nothing.
* The sub-blocks follow the order of the weights in the model. Each block of the LoRA of the examples has these 12:

  | place | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
  | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
  | sub-block | `proj_in` | `attn1.to_q` | `attn1.to_k` | `attn1.to_v` | `attn1.to_out.0` | `ff.net.0.proj` | `ff.net.2` | `attn2.to_q` | `attn2.to_k` | `attn2.to_v` | `attn2.to_out.0` | `proj_out` |

* The 7th sub-block, which the vector above applies, is `ff.net.2`. `attn1` is the self attention and `attn2` the cross attention, which reads the prompt.
* Up to V1.25 the order of the sub-blocks of an SD1.5 or SDXL LoRA can differ from one start of ComfyUI to the next, so the same values do not always reach the same sub-blocks. After V1.25 the order is that of the model, as in the table. **A workflow that gives sub-block values in a vector can get another picture after V1.25.**
* After V1.25, [named weights](#sub-blocks-by-name) pick sub-blocks by their name: `%default=0, base=1, IN8.ff.net.2=1` is the vector above with `A` 1 and the base at 1.
* When an entry has fewer values than the block has sub-blocks, the last value holds for the rest. `0 1` for a block of 12 sub-blocks gives 0 to the first and 1 to the other eleven.
* When an entry has more values than the block has sub-blocks and another entry follows it, the values past the last sub-block are not used. Of 30 values for a block with one sub-block, only the first is applied.

![The 12 sub-blocks of IN8, each alone](../images/lbw-sub-blocks.jpg)

* The pictures come from the workflow of [the smallest example](#the-smallest-example), with the same prompt and seed, on the code after V1.25. Only the 7th entry of `block_vector` changes, the one of `IN8`. The base is 1 and the other blocks are 0.
* With the entry `1`, all 12 sub-blocks of `IN8` are applied, and the dress gets sleeves and buttons. Each sub-block alone gives another picture, and none gives the picture of the whole block.
* The third and the fourth picture apply the four sub-blocks of `attn1` and the four of `attn2`, written as named weights: `IN8.self=1` and `IN8.cross=1`.
* The same weights written as an entry and as named weights give the same picture, pixel for pixel: `0 1 1 1 1 0 0 0 0 0 0 0` and `IN8.self=1`, `0 0 0 0 0 0 1 0 0 0 0 0` and `IN8.ff.net.2=1`.
* The weights of the model get these values: with `0 1`, the first sub-block of the block gets nothing of the LoRA and the other eleven get all of it.
* Entries that weight the 12 sub-blocks the same way give the same picture, pixel for pixel: `0.5` and twelve times `0.5`, `0 1` and `0 1 1 1 1 1 1 1 1 1 1 1`, 30 values and the first 12 of them.

### What populated_vector shows

`populated_vector` describes the LoRA as the node weighted it, not the text of `block_vector`. For a line of named weights it is the block vector that the node made of the line.

* Its entries follow the blocks of the LoRA. A vector of 17 entries on an SDXL LoRA of 11 blocks gives 12 entries: the base and the 11 blocks.
* A block past the end of the vector has no entry. The default vector, 17 entries, on a FLUX LoRA of 57 blocks gives 17 entries, and the other 41 blocks take the last value without being listed.
* A block whose sub-blocks all got the same value shows that one value. A vector without sub-block values comes back with one number for each block.
* After V1.25, a block whose sub-blocks got different values shows the value of each of its sub-blocks, separated by spaces. It shows as many values as the block has sub-blocks, however many the entry held: `0 1` for a block of 12 sub-blocks shows `0 1 1 1 1 1 1 1 1 1 1 1`, and 30 values for a block with one sub-block show the first.
* For the vector `B7.SUB7` above with `A` 1, the 7th entry is `0 0 0 0 0 0 1 0 0 0 0 0`, as the picture of [The block vector](#the-block-vector) shows.
* Up to V1.25, a block shows only the value of its first sub-block. For `B7.SUB7` it shows 0 in every entry, although the 7th sub-block of `IN8` is applied.

### When the weights do not fit the LoRA

A block vector, a preset and a line of named weights are written for a LoRA with certain blocks. Given to a LoRA with other blocks, the node applies what fits and goes on. After V1.25 it says what it did: a bubble on the node in the page, and a line in the log of the server. Up to V1.25 it says nothing.

![Three loaders with a bubble, and one whose weights fit](../images/lbw-marks.jpg)

* The four loaders apply the LoRA of the examples. The first has the preset `FLUX-ALL`, a vector of 58 entries for a LoRA of 16 blocks. The second names blocks that the LoRA does not have. The third has 14 values for a block of 12 sub-blocks, and 9 entries for 16 blocks. The fourth has `%default=0, base=1, out=1`, which fits, and gets no bubble.
* The bubble says only `The block weights do not fit this LoRA`. **Details** opens the reasons. The cross takes the bubble away.
* The run does not stop for any of this. `populated_vector` shows the weights that were applied.

![Details of the second loader](../images/lbw-details.jpg)

* **What does not fit** has a part for each thing that does not fit: a short line, which is also the line in the log, and the reason with the facts of this LoRA and its model.
* **Blocks of this LoRA** lists the blocks that the LoRA has, under the name of each kind: the entry of the vector that weighted the block, its ID, the number of its sub-blocks and the weight it got. The title of each table says how many blocks of the model the LoRA has.
* A block that the vector did not reach shows `last entry`: it got the value of the last entry.
* The last table is the base.

What the node says, for the LoRA of the examples:

| what the node got | the short line | the reason in Details |
| --- | --- | --- |
| the preset `FLUX-ALL`, 58 entries | `used 17 of 58 entries: the LoRA has 16 blocks` | `The vector has 58 entries, the base and 57 blocks, and this LoRA has 16 blocks. The node used the first 17 and left out 18 to 58.` |
| a vector of 10 entries | `the last entry weights 7 more blocks: 10 entries for the base and 16 blocks` | `... The last entry, 1, weights OUT4 and also the 7 blocks after it: OUT5 to OUT11.` |
| the base alone: `1` | `no entry for the 16 blocks: they get 1` | `This LoRA has 16 blocks, and the vector has the base entry alone: no block has an entry, and each gets 1.` |
| 14 values in the entry of a block with 12 sub-blocks | `more values than sub-blocks in entry 2` | `entry 2: 14 values for IN1, which has 12 sub-blocks; it used the first 12.` |
| `%double=1` | `the LoRA has no block for double=1` | `double stands for the two-stream blocks, with a text side and an image side, of a model such as FLUX or SD3, and this model has none: its body is 12 in, 3 mid and 12 out blocks. Here use in, mid or out, or all, which works on every model, also in parts such as all1of2.` |
| `%in9=1` | `the LoRA has no block for in9=1` | `this LoRA changes 6 in blocks, IN1, IN2, IN4, IN5, IN7, IN8, and in counts them from 1 to 6.` |
| `%IN3=1` | `the LoRA has no block for IN3=1` | `of the IN blocks this LoRA changes IN1, IN2, IN4, IN5, IN7, IN8, and none in IN3.` |
| `%IN99=1` | `the LoRA has no block for IN99=1` | `IN99 is past the IN blocks of the model, IN0 to IN11.` |
| `%all.text=0` | `no weight for .text in all` | `.text needs a two-stream block, with a text side and an image side, and the blocks all picks here are in, mid and out blocks.` |
| `%out=[...]` with 11 values for 9 output blocks | `used 9 of 11 entries of out` | `out picks 9 blocks of this LoRA and has 11 entries in [ ], one for each block in turn. The node used the first 9 and left out 10 to 11.` |
| `%mid=-1` | `not read: mid=-1` | `'-1' is not a number of 0 or more, nor such numbers in [ ] or ~[ ].` |
| `%bogus=1` | `not read: bogus=1` | `'bogus' is none of the names all, in, IN, mid, MID, out, OUT, double, DOUBLE, single, SINGLE, LAYER, layer, default or base, ...` |

And for a FLUX.1 LoRA with 19 double and 38 single blocks:

| what the node got | the short line | the reason in Details |
| --- | --- | --- |
| the default vector, 17 entries | `the last entry weights 41 more blocks: 17 entries for the base and 57 blocks` | `... The last entry, 1, weights DOUBLE15 and also the 41 blocks after it: DOUBLE16 to SINGLE37.` |
| `%in=1` | `the LoRA has no block for in=1` | `in stands for the input blocks of a UNet (SD1.5, SDXL and the like), and this model has none: its body is 19 double and 38 single blocks. Here use double or single, or all, which works on every model, also in parts such as all1of2.` |
| `%all.cross=0.5` | `no weight for .cross in all` | `.cross looks for attn2, cross_attn in the names of the weights. The weights of DOUBLE0, the first block it looked in, are img_mod.lin.weight, img_attn.qkv.weight, ...` |
| `%single.text=0` | `no weight for .text in single` | `.text needs a two-stream block, with a text side and an image side, and the blocks single picks here are single blocks.` |

* Weights that fit leave no bubble. Fewer values in an entry than its block has [sub-blocks](#sub-blocks) fit: the last value holds for the rest.
* The line in the log starts with `[Inspire Pack] LoRA Block Weight:` and holds the short lines, separated by `;`.
* The bubble is the pack's own. It shows in the classic renderer and in Nodes 2.0, and it does not need the Impact Pack.
* A new Run takes the bubbles away. A node that is taken from the cache shows its bubble again.
* After the page is loaded again, a node that is taken from the cache shows no bubble: the server does not run it, so it sends nothing. Change a widget of the node, such as `seed`, to run it again.
* An entry that the node cannot read, such as `x`, and the name of a preset that does not exist still stop the run with `invalid block_vector`.

### The blocks of each model

After V1.25 the nodes read the blocks from the model that the LoRA is applied to, so a LoRA of every model that ComfyUI loads has blocks. Up to V1.25 only the blocks of a UNet and of FLUX are known, and every weight of another LoRA goes with the base.

| kind of block | name in [named weights](#named-weights) | IDs | models it was read on |
| --- | --- | --- | --- |
| the input, middle and output blocks of a UNet | `in`, `mid`, `out` | `IN0`, `MID0`, `OUT0` and up | SD1.5, SD2.1, SDXL, SSD-1B, SVD. Stable Cascade has input and output blocks alone. |
| double blocks: each has a text side and an image side | `double` | `DOUBLE0` and up | With single blocks after them: FLUX.1, FLUX.2 dev and Klein, Chroma, Hunyuan Video, HiDream I1, AuraFlow, Boogu. Double blocks alone: SD3, SD3.5, Qwen-Image, Qwen-Image-Edit, Mochi, MageFlow, Lens. |
| single blocks | `single`, `layer` | `SINGLE0` and up, or `LAYER0` and up where the model calls them `layers` | Single blocks alone: Z-Image, Lumina Image 2.0, Wan 2.1, Wan 2.2, LTXV, LTX-2.3, Anima, Krea 2, FLUX.3 Klein, Qwen-Image 2.1, PixArt-Sigma, HunyuanDiT, OmniGen2, Cosmos 1.0, MiniMax H3, Ideogram 4.0, MOSS Image, ERNIE Image, HiDream-O1, ACE-Step 1.5, YuE2. |

* The table is what the nodes read on 44 models with ComfyUI 0.46.0. A model that ComfyUI comes to support later is read in the same way, without a change of the pack.
* The blocks are the numbered parts of the body of the model, from the first to the last. What lies outside the body goes with the base: the text encoder, the embedders, the final layer, and a part such as the refiners of Z-Image.
* A model with the blocks that the nodes knew before, `input_blocks`, `middle_block`, `output_blocks`, `double_blocks`, `single_blocks` and `layers`, keeps those alone, in that order. The vectors and presets written for it mean what they meant.
* [LoRA Block Info](#lora-block-info) shows the blocks that the nodes found for a LoRA, with their IDs.
* The nodes tell a double block from a single block by the names in the model. A new model with names of a new kind can be read as single blocks: `double` then weights nothing there, and `all`, `single`, the IDs and a word after a dot still work. The next part shows how to tell the nodes.

#### Teaching the nodes a model

After V1.25, `resources/lbw-blocks.yaml` in the folder of the pack holds what the nodes know about the blocks of models. To change how a model is read, copy `resources/lbw-blocks.custom.yaml.example` to `resources/lbw-blocks.custom.yaml`, write your lines there, and start ComfyUI again.

| section | what a line says | example |
| --- | --- | --- |
| `stacks` | the kind of the blocks of one part of the model, by the name of the part: `in`, `mid`, `out`, `double` or `single`. `none` keeps the part with the base. | `my_model.blocks: double`, `my_model.context_refiner: none` |
| `elements` | one more word for `.text`, `.self`, `.cross` or `.ff` | `cross: [my_cross_attention]` |
| `rules` | the words by which every model without a line of its own is read | a word in one of its lists |

* The name of a part is the name before the number of its blocks in the weights of the model, whole or its last piece: `joint_blocks` for the weights `joint_blocks.0...` of SD3. `LoRA Block Info` shows it as the title of the list.
* A key that you give adds to its section, or replaces the key of the same name there. A list that you give adds its words to the list of the same name.
* `lbw-blocks.yaml` explains each section. An update of the pack replaces that file and keeps yours.
* Nothing in these files stops the pack or a run. A line that cannot be read is left out, the other lines apply, and the log names the line when ComfyUI starts: `[Inspire Pack] LoRA Block Weight: .../lbw-blocks.custom.yaml: stacks: my_blocks is left out: 'doubel' is not in, mid, out, double, single or none`.
* The files are read once, when ComfyUI starts. Run `LoRA Block Info` after the restart to see the blocks that the nodes now find.

### Z-Image layers

After V1.25, each of the 30 layers of a Z-Image LoRA, `layers.0` to `layers.29`, is a block of its own. In V1.25 every weight of such a LoRA takes the first entry of the vector, and the other entries do nothing.

* A Z-Image vector has 31 entries: the base, then one for each layer. The base weights what lies outside the layers: the refiners, the embedders and the final layer.
* The presets `ZIMAGE-ALL`, `ZIMAGE-1to10`, `ZIMAGE-11to20` and `ZIMAGE-21to30` apply the base and all layers, or the base and ten of the layers.
* In [named weights](#named-weights), `layer=<value>` sets all layers, `layer3=<value>` the third one and `layer1-10=<value>` the first ten: `%default=0, base=1, layer11-20=1` is the vector of `ZIMAGE-11to20`. So are `%default=0, base=1, LAYER10-19=1`, by the IDs, and the preset `ALL-2of3`.
* `layer` and `single` are the same name: `single=1` sets all layers of a Z-Image LoRA, and `layer=0.5` the single blocks of a FLUX LoRA.
* [LoRA Block Info](#lora-block-info) lists the layers in a section `[Layers(DiT)]`, as `LAYER0` to `LAYER29`.
* The default `block_vector` of the node, `1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1`, turns the first seven layers off and applies the others: the last entry holds for the remaining layers. Pick `ZIMAGE-ALL` to apply the whole LoRA. A workflow that used the node with the default vector as a plain loader of a Z-Image LoRA gives another picture after V1.25.
* The same holds for other models whose diffusion model keeps its blocks as `layers.N`, such as Lumina Image 2.0. Of these, only Z-Image was sampled for this page.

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
* The IDs of the list are the ones that an uppercase name of [named weights](#a-number-after-a-name) takes: `IN7=1`, `OUT3-5=1`.
* After V1.25 the node lists the blocks of a LoRA of any model. A FLUX.1 LoRA shows `[Double blocks(MMDiT)]` with `DOUBLE0` to `DOUBLE18` and `[Single blocks(DiT)]` with `SINGLE0` to `SINGLE37`. A model whose blocks the nodes did not know before shows them under its own name for them: `[joint_blocks]` with `DOUBLE0` to `DOUBLE23` for an SD3 medium LoRA, `[transformer_blocks]` with `DOUBLE0` to `DOUBLE59` for a Qwen-Image LoRA, `[blocks]` with `SINGLE0` to `SINGLE39` for a Wan 2.1 14B LoRA.
* What the LoRA changes outside the blocks is under `[Base blocks]`, by its name in the model, such as `x_embedder.proj.weight` for an SD3 LoRA.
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
* After V1.25, `prev_lbw_model` of `Make LoRA Block Weight` takes an `LBW_MODEL` made before, and the output holds both LoRAs. See [Several LoRAs in one LBW_MODEL](#several-loras-in-one-lbw_model).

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
* After V1.25 a file can hold several LoRAs. See [Several LoRAs in one LBW_MODEL](#several-loras-in-one-lbw_model).

[![The block weights loaded from the file](../workflow/save-load-lbw.png)](../workflow/save-load-lbw.png)

* Run the workflow above first, press `R`, then drag this picture onto the canvas.
* The upper sampler takes the model and the CLIP of the checkpoint alone. Its preview shows what the word `ice` does without the LoRA: a sequined, silver-blue top on a frosty runway.
* `Load LoRA Block Weight` reads `ice-runway_00001_.lbw.safetensors`, and `Apply LoRA Block Weight` applies it at strength 1.
* The lower preview has the same pixels as the preview of the workflow above: the file holds the same block weights.

## Several LoRAs in one LBW_MODEL

After V1.25 an `LBW_MODEL` can hold several LoRAs, each with its own block weights. `Make LoRA Block Weight` and `Load LoRA Block Weight` have an optional input `prev_lbw_model`: the LoRA of the node goes on the `LBW_MODEL` that comes in there, and the output holds both. Up to V1.25 an `LBW_MODEL` holds one LoRA.

[![Two Make LoRA Block Weight nodes in a chain, one Apply and one Save](../workflow/lbw-make-into-make.png)](../workflow/lbw-make-into-make.png)

* This workflow is for SD1.5: the checkpoint `V07_v07.safetensors`, a character LoRA of Alice (`aliceInWonderlandDisney_v10.safetensors`) and a clothing LoRA of a plastic raincoat (`Plastic raincoat_V1.0.safetensors`). Select a checkpoint and two LoRAs that you have.
* The first `Make LoRA Block Weight` reads the character LoRA with `1,0,0,0,0,0,0,1,1,1,1,0,0,0,0,0,0`: the base, `MID1` and `OUT3` to `OUT5`.
* The second reads the raincoat LoRA with `1,1,1,1,1,1,1,0.5,0.5,0.5,0.5,1,1,1,1,1,1`: half on those four blocks and whole on the others. The face then comes from one LoRA and the clothes from the other.
* The `lbw_model` of the first goes into `prev_lbw_model` of the second. The `lbw_model` of the second holds both LoRAs, in that order.
* One `Apply LoRA Block Weight` applies both. It patches the model as one `Apply LoRA Block Weight` for each LoRA does, in the same order.
* One `Save LoRA Block Weight` writes both into one file, `alice-raincoat_00001_.lbw.safetensors` on the first run. `Load LoRA Block Weight` reads it back as one `LBW_MODEL`, without the LoRA files. V1.25 does not read a file of several LoRAs.
* `Create Hook LoRA Block Weight` takes such an `LBW_MODEL` as well.
* `bypass` on a `Make LoRA Block Weight` with `prev_lbw_model` leaves its own LoRA out and passes on what came in.

`Stack LoRA Block Weight` (`StackLBW //Inspire`) puts an `LBW_MODEL` that exists on another one, with a `strength_model` and a `strength_clip` of its own. One `LBW_MODEL` can go into several stacks.

[![The LBW_MODEL of the raincoat in two stacks, at 1 and at 0.6](../workflow/lbw-stack.png)](../workflow/lbw-stack.png)

* Three `Make LoRA Block Weight` nodes read the Alice LoRA, the raincoat LoRA and a second character LoRA, Chun-Li (`ChunLi_v1.safetensors`), each once.
* The upper `Stack LoRA Block Weight` puts the raincoat on Alice at strength 1. The lower one puts the same `LBW_MODEL` of the raincoat on Chun-Li at 0.6.
* The strengths of the node multiply the block weights of the `LBW_MODEL` at `lbw_model`. What comes in at `prev_lbw_model` keeps its weights.
* The upper preview is Alice in a blue plastic raincoat. The lower one is Chun-Li in a blue plastic outfit, with the raincoat at 0.6.

## Several LoRAs in one file

After V1.25, one `.lbw.safetensors` file holds a stack of LoRAs with their block weights and gives back exactly what was saved: see [Several LoRAs in one LBW_MODEL](#several-loras-in-one-lbw_model). There are two other ways to keep a stack. The whole stack can be saved as one ordinary LoRA file, which the core node `Extract and Save Lora` writes and `Load LoRA (Model and CLIP)` reads without the Inspire Pack, and which is close to the stack but not the same. And up to V1.25, where an `LBW_MODEL` and its file hold one LoRA, each LoRA is saved to a `.lbw.safetensors` file of its own.

[![Two LoRAs with block weights saved as one LoRA](../workflow/merge-loras-extract-save.png)](../workflow/merge-loras-extract-save.png)

* This workflow is for SDXL: the checkpoint RealCartoon-XL (`realcartoonXL_v6.safetensors`) and two character LoRAs, Chun-Li (`chun_li_xl.safetensors`) and D.Va (`dva_xl.safetensors`). The prompt is `chun-li, d.va, 1girl, full body, standing, looking at viewer, plain grey background, simple background`.
* Two `LoRA Loader (Block Weight)` nodes in a chain apply the LoRAs. The first has `1,1,1,1,1,1,0.5,0.5,1,1,1,1`: it halves OUT0 and OUT1, the two blocks that carry Chun-Li's white bun covers. The second applies D.Va with every block at 1. The preview shows the stack: Chun-Li's hair in two buns over D.Va's blue and pink suit.
* `ModelMergeSubtract` takes the model of the stack as `model1` and the model of the checkpoint as `model2`, and `CLIPMergeSubtract` does the same for the two CLIPs. What is left is what the two LoRAs added.
* `Extract and Save Lora` (`LoraSave`, a core node) turns that difference into one LoRA of the given `rank` and writes it to `output/loras`, `chun_li_dva_00001_.safetensors` on the first run. It has no output and shows nothing on the canvas.
* Turn `bias_diff` off. With `bias_diff` on, which is the default, the file that ComfyUI 0.46.0 writes turns every picture into noise when it is loaded. This is an open fault of ComfyUI ([#15907](https://github.com/Comfy-Org/ComfyUI/issues/15907)); with `bias_diff` off the file of this SDXL stack loads as shown below.
* `rank` sets the size of the file: 64 MB at 8 and 512 MB at 64 for this stack. A higher rank was not closer to the stack here.
* Move the file from `output/loras` to `models/loras`, and press `R` on the canvas to see it in the list.

[![The merged LoRA loaded with Load LoRA](../workflow/merged-lora-loaded.png)](../workflow/merged-lora-loaded.png)

* `Load LoRA (Model and CLIP)` of the core reads the merged file, `chun_li_dva_00001_.safetensors`, at strength 1, with the same checkpoint, prompt and seed. No block vector is needed: the block weights are in the file.
* The preview is close to the preview of the stack and not the same: the pose and the mix of the two characters are kept, and details such as the emblem on the shoulder guard and the ribbons differ.

For the same pixels as the stack up to V1.25, save each LoRA on its own:

[![Two saved block weights loaded and applied in a chain](../workflow/load-two-lbw.png)](../workflow/load-two-lbw.png)

* One `Make LoRA Block Weight` and one `Save LoRA Block Weight` for each LoRA write `chun_li_xl_00001_.lbw.safetensors` and `dva_xl_00001_.lbw.safetensors`.
* One `Load LoRA Block Weight` and one `Apply LoRA Block Weight` for each file, chained model to model and CLIP to CLIP, in the order of the stack.
* The preview has the same pixels as the preview of the stack.
* Up to V1.25 there is no node that joins two `LBW_MODEL`s into one. After V1.25, `prev_lbw_model` and `Stack LoRA Block Weight` do, and one file holds the stack.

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
* Picking a preset in `preset` adds a line `<preset>/<preset name>`: the preset written out as a vector, a slash, and the name of the preset. Both sides are the same preset, so `Diff` shows nothing until you edit the vector before the slash or change the reference after it.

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
