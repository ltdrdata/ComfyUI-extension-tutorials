# Lists and loops

The nodes on this page make a list of numbers, run a part of a workflow in a loop, and give each item of a list a number or a random value. A list runs the nodes after it once for each item. A loop also hands the result of each turn to the next turn, so that all items build one result, such as a strip of pictures or a photo enlarged in several passes.

## A list or a loop

* A list holds several values, and each node after it runs once for each value. [Lists and batches](../../ComfyUI-Impact-Pack/tutorial/lists.md#a-list-or-a-batch) in the tutorial of the Impact Pack explains lists.
* The runs of a list are separate. No run sees what another run made: a list of four cfg values gives four pictures.
* A loop runs the nodes between `▶Foreach List (Inspire)` and `Foreach List◀ (Inspire)` in turns. Each turn takes the next item and the result of the turn before.
* `Foreach List◀ (Inspire)` returns the result of the last turn: four pictures pasted in turn give one strip.

## The smallest example

This workflow makes a picture for each of three prompts and pastes the three pictures into one strip.

1. Save the picture below and drag the file onto the canvas.
2. Select a checkpoint that you have in `Load Checkpoint`, and click **Run**.

[![Three prompts, three pictures, and one strip made by a loop](../workflow/lists-loop-sum.png)](../workflow/lists-loop-sum.png)

* `Create List` of ComfyUI makes a list of three prompts for still life photographs: a single red apple, a bunch of ripe yellow bananas and a bunch of purple grapes, each on a linen cloth.
* `CLIP Text Encode (Prompt)`, `KSampler` and `VAE Decode` run once for each prompt. `the list` shows the three pictures.
* `Worklist To Item List (Inspire)` puts the three pictures into one `ITEM_LIST`.
* `▶Foreach List (Inspire)` gives the `item` of each turn and the `intermediate_output`, the strip so far.
* `Stitch Images` of ComfyUI pastes the item on the right of the strip.
* `Foreach List◀ (Inspire)` hands the new strip to the next turn. After the last item it returns the strip, and `the loop` shows it: the apple, the bananas and the grapes from left to right.
* The badge `2/2 steps` on `Foreach List◀ (Inspire)` counts the turns. Three pictures give two turns, because the first picture starts the strip. See [The starting value](#the-starting-value).
* The workflow uses the SDXL checkpoint `juggernautXL_juggernautX.safetensors` (Juggernaut XL) at 1216 x 832, with seed 5 and 30 steps of `dpmpp_2m_sde` and `karras`. For an SD1.5 checkpoint, set `Empty Latent Image` to 768 x 512.

## Float Range

`Float Range (Inspire)` (`FloatRange //Inspire`) makes a list of `FLOAT` values from `start` to `stop`, `step` apart.

[![Four denoise values from Float Range, and the picture each one gives](../workflow/lists-float-range.png)](../workflow/lists-float-range.png)

* `Load Image` loads [prompts-woman-on-steps.png](../images/inputs/prompts-woman-on-steps.png), a photo of a woman who sits on stone steps. Save it into the `input` folder of ComfyUI first.
* `Float Range (Inspire)` goes from 0.35 to 0.8 in steps of 0.15. `denoise values` shows the list: 0.35, 0.5, 0.65, 0.8.
* The list goes to `denoise` of `KSampler`, so `KSampler` and `VAE Decode` run once for each value, on the same photo with the same prompt and seed. The prompt asks for snowy steps in winter.
* `the list` shows the four pictures, 0.35 at the top left. At 0.35 and 0.5 the woman keeps her pose, snow lies on the steps and snowflakes fall. At 0.65 she sits with her hands on her knees on snow-covered steps, and at 0.8 she wears a grey hood and white fur cuffs in a new snowy scene. The higher the denoise, the less of the photo stays.
* The workflow uses the SD1.5 checkpoint `epicrealism_naturalSinRC1VAE.safetensors`, seed 1, cfg 7, 28 steps and `dpmpp_2m_sde` with `karras`.

The values that `Float Range (Inspire)` makes:

* 0 to 1 in steps of 0.25 gives 0.0, 0.25, 0.5, 0.75, 1.0.
* `ensure_end` makes `stop` the last value. 0 to 1 in steps of 0.3 gives 0.0, 0.3, 0.6, about 0.9 and 1.0 when `ensure_end` is enabled, and ends at about 0.9 when it is disabled. When `stop` falls on a step, as with 0.25, it is in the list either way.
* Each value is the one before plus `step`, so a step such as 0.1 or 0.3 gathers a small rounding error, and the later values are not exact: 0 to 1 in steps of 0.1 gives twelve values, a value just under 1.0 and then 1.0. Use a step such as 0.25 or 0.5 when exact values matter.
* A `start` above `stop` counts down, with the steps counted from the lower value: 1 to 0 in steps of 0.3 gives 1.0, about 0.9, 0.6, 0.3 and 0.0.
* `limit` is the largest number of values, from 2 to 4096. The default is 100. When `limit` cuts the list short and `ensure_end` is enabled, the list still ends with `stop`: 0 to 1 in steps of 0.25 with `limit` 3 gives 0.0, 0.25, 1.0.
* A `step` of 0, or `start` equal to `stop`, gives one value: `start`.
* `start` and `stop` go from -100 to 100, and `step` from 0 to 100.
* The values are `FLOAT`. Connect them to a `FLOAT` input, such as `cfg` or `denoise`.

### A row of pictures over cfg

[![Four cfg values, four pictures, and one strip made by a loop](../workflow/lists-cfg-strip.png)](../workflow/lists-cfg-strip.png)

* `Float Range (Inspire)` gives 2.0, 4.0, 6.0, 8.0 to the `cfg` input of `KSampler`.
* `KSampler` and `VAE Decode` run once for each value. All four runs use the same prompt and seed 7, so only cfg changes.
* `the list` shows the four pictures of the list, cfg 2 at the top left. cfg 2 gives soft light and pale fruit. Each higher cfg follows the prompt more strongly, with deeper colours and harder light, and at cfg 8 a jug and a cloth join the bowl.
* The nodes on the right paste the four pictures into one strip, from cfg 2 on the left to cfg 8 on the right. [Foreach List](#foreach-list) explains them.
* The workflow uses the SD1.5 checkpoint `epicrealism_naturalSinRC1VAE.safetensors`, 512 x 768, 28 steps and `dpmpp_2m_sde` with `karras`. Select a checkpoint that you have.

## Worklist To Item List

`Worklist To Item List (Inspire)` (`WorklistToItemList //Inspire`) puts all items of a list into one `ITEM_LIST`, the input of a loop.

* It takes a list of any type: numbers, texts, pictures.
* It runs once, when every item of the list is made, and returns one value.
* `Preview as Text` shows an `ITEM_LIST` as one text, with all items in brackets, as in the workflow below.
* A batch of pictures is one item. To loop over the pictures of a batch, turn the batch into a list first, for example with `Image Batch to Image List` of the [Impact Pack](../../ComfyUI-Impact-Pack/tutorial/lists.md#converting-between-list-and-batch).

[![Three texts as a list and as one ITEM_LIST, and a loop that joins them into one prompt](../workflow/lists-worklist-to-item-list.png)](../workflow/lists-worklist-to-item-list.png)

* `Create List` of ComfyUI makes a list of three texts: a single red apple, a bunch of ripe yellow bananas and a bunch of dark purple grapes.
* `the list: one text per item` gets the list, runs three times and shows three texts.
* `Worklist To Item List (Inspire)` runs once and returns one `ITEM_LIST` that holds the three texts. `the ITEM_LIST: one text` shows them as one text, in brackets.
* The loop joins the texts. `text so far, item` is a `Format Text` with `{a}, {b}`: the first text starts, and two turns add the other two.
* `the prompt` puts the joined text into a prompt for a still life, and `the prompt made by the loop` shows it. `KSampler` runs once and makes one picture: the apple, the bananas and the grapes together on a linen cloth.
* Where the list made three pictures in [The smallest example](#the-smallest-example), the `ITEM_LIST` makes one picture with all three items.
* The workflow uses Juggernaut XL at 1216 x 832, with seed 3 and 30 steps of `dpmpp_2m_sde` and `karras`.

## Foreach List

`▶Foreach List (Inspire)` (`ForeachListBegin //Inspire`) starts a loop, and `Foreach List◀ (Inspire)` (`ForeachListEnd //Inspire`) ends it. They are always used together.

### Connecting the loop

* `item_list` of `▶Foreach List (Inspire)` takes the `ITEM_LIST` of `Worklist To Item List (Inspire)`.
* `flow_control` of `▶Foreach List (Inspire)` goes straight to `flow_control` of `Foreach List◀ (Inspire)`. `Foreach List◀` finds the start of its loop through this link.
* `remained_list` goes to `remained_list` of `Foreach List◀ (Inspire)`, straight or through [Drop Items](#drop-items). It holds the items still to come.
* `item` is the item of the turn. `intermediate_output` is the result of the turn before. Connect both to the nodes that make the result of the turn.
* The result of the turn goes to `intermediate_output` of `Foreach List◀ (Inspire)`.
* `result` of `Foreach List◀ (Inspire)` is the result of the last turn.

In [A row of pictures over cfg](#a-row-of-pictures-over-cfg), `Stitch Images` of ComfyUI makes the result of each turn.

* `image1` gets `intermediate_output`, the strip so far, and `image2` gets `item`, the next picture. `direction` `right` pastes the picture on the right.
* The first picture starts the strip, and three turns paste the other three. `spacing_width` 16 puts a white line between them.
* `the loop` shows the strip that `Foreach List◀ (Inspire)` returns.

### The starting value

`initial_input` of `▶Foreach List (Inspire)` is optional.

* Without `initial_input`, the first item is the starting value, and the turns start with the second item. In [The smallest example](#the-smallest-example), the first picture starts the strip, so three pictures give two turns.
* With `initial_input`, it is the starting value, and the turns start with the first item. Give it what the loop works on when that is not one of the items, such as a photo that each turn changes.

[![A loop that starts from a photo and enlarges it in two passes](../workflow/lists-loop-initial.png)](../workflow/lists-loop-initial.png)

* `Load Image` loads the photo of [Float Range](#float-range), 512 x 768, and gives it to `initial_input`.
* `Float Range (Inspire)` gives the scale of each pass: 1.25 and 1.5. With `initial_input`, the two items give two turns, and the badge shows `2/2 steps`.
* In each turn, `Upscale Image By` enlarges the picture of the turn before by the item, and `KSampler` redraws it at denoise 0.4 with a prompt that describes the photo. This adds the detail that enlarging alone cannot give.
* The first turn makes 640 x 960, the second 960 x 1440. `after the loop` shows the result: the same woman on the same steps, with sharper eyes, hair and sneakers.
* Each pass redraws the picture, so small details drift from the photo: here the hair comes out a lighter brown. A lower denoise keeps more of the photo and adds less detail.
* The workflow uses the SD1.5 checkpoint `epicrealism_naturalSinRC1VAE.safetensors`, seed 1, 28 steps and `dpmpp_2m_sde` with `karras`.
* A list of one item without `initial_input` gives that item as the result, and the nodes inside the loop do not run. Up to V1.26 the run stopped with an error.

### What runs in each turn

* The nodes on a path from `▶Foreach List (Inspire)` to `Foreach List◀ (Inspire)` run once in each turn. In the workflow above, `Upscale Image By`, `VAE Encode`, `KSampler` and `VAE Decode` run twice.
* The nodes before the loop run once. In the cfg workflow, the checkpoint is loaded once, and the pictures are made once, before the loop starts.
* A node that takes an output of `▶Foreach List (Inspire)` but does not lead to `Foreach List◀ (Inspire)` runs in the first turn only. A `Preview as Text` on `item` shows the item of the first turn.
* `Foreach List◀ (Inspire)` shows the turns on a badge, such as `2/2 steps`. The badge stays after the run.

## Drop Items

`Drop Items (Inspire)` (`DropItems //Inspire`) empties the `remained_list` of a loop. When `Foreach List◀ (Inspire)` gets an empty `remained_list`, the loop ends and returns the result of that turn.

[![The enlarging loop stops once the picture is 960 pixels wide](../workflow/lists-loop-stop.png)](../workflow/lists-loop-stop.png)

* This is the loop of [The starting value](#the-starting-value) with a stop. `Float Range (Inspire)` allows four passes: 1.25, 1.5, 1.75 and 2.0.
* `Get Image Size` of ComfyUI measures the picture of each turn. `is it 960 pixels wide?` is a `Math Expression` with `a >= 960`. Its `BOOL` output goes to `switch` of `If/Else Switch` of ComfyUI.
* `If/Else Switch` passes `remained_list` on while the picture is narrower than 960 pixels, and the output of `Drop Items (Inspire)` once it is 960 pixels wide.
* The first pass makes 640 x 960 and the second 960 x 1440, so the loop stops after two of the four passes. The turn that reaches the size still counts: `after the loop` shows its picture, the same as in The starting value.
* The size decides how many passes run, so a smaller photo gets more of them. The check comes after each pass, so a photo that is already 960 pixels wide still gets one.
* After `Drop Items (Inspire)`, the badge shows the loop as done: `4/4 steps`, after two turns.
* Give `Drop Items (Inspire)` the `remained_list` of the `▶Foreach List (Inspire)` of the same loop.

## List Counter and Random Generator for List

`List Counter (Inspire)` (`ListCounter //Inspire`) and `Random Generator for List (Inspire)` (`RandomGeneratorForList //Inspire`) give each item of a list its own number. Connect the list to `signal`.

[![Three prompts, each with a random seed and a numbered file name](../workflow/lists-counter-random.png)](../workflow/lists-counter-random.png)

* `Create List` of ComfyUI makes a list of three prompts: a lighthouse on a rocky coast at sunset, a mountain lake at dawn with mist over the water, and a field of lavender in front of an old stone farmhouse.
* `Random Generator for List (Inspire)` gives a random whole number for each prompt. `random_value` goes to `seed` of `KSampler`, so each prompt gets its own random seed.
* `signal` passes the list on unchanged. Here it brings the prompts to `CLIP Text Encode (Prompt)`, so each prompt runs with its own seed.
* `List Counter (Inspire)` counts the prompts: 1, 2, 3 with `base_value` 1. With `base_value` 0 it counts 0, 1, 2.
* `file name` is a `Format Text` with `landscape_{a}_seed_{b}`: the count and the seed. `file names` shows the three names, and `Save Image` saves the pictures as `landscape_1_seed_…_00001_.png` and so on, so the seed of each picture is in its file name.
* The workflow uses the SD1.5 checkpoint `epicrealism_naturalSinRC1VAE.safetensors` at 768 x 512, with 28 steps of `dpmpp_2m_sde` and `karras`. The pictures are from V1.25, where every run gets other random seeds, so your pictures differ from these.

### List Counter

* The count starts at `base_value` and goes up by one for each item, in the order of the list.
* A single value, not a list, gives `base_value`.
* The count starts again when a run starts. Up to V1.26 it started again when a run was queued, so a run queued while another one ran went on from the count of that one.

[![Three prompts, each with its own seed and file name](../workflow/lists-seed-per-item.png)](../workflow/lists-seed-per-item.png)

* `Create List` holds three prompts for still life photographs: a single red apple, a bunch of bananas and a bunch of grapes, each on a linen cloth. `CLIP Text Encode (Prompt)`, `KSampler`, `VAE Decode` and `Save Image` run once for each.
* The upper `CLIP Text Encode (Prompt)` shows no text box. Its `text` input is linked to the list, so it gets one prompt in each run.
* `List Counter (Inspire)` with `base_value` 1 gives 1, 2, 3. They go to `seed` of `KSampler`, so each prompt has its own seed, and the same seed in every run.
* `Format Text` with `fruit_{a}` makes the file names `fruit_1`, `fruit_2`, `fruit_3` for `filename_prefix` of `Save Image`. The pictures are saved as `fruit_1_00001_.png` and so on.
* The workflow uses the SDXL checkpoint `juggernautXL_juggernautX.safetensors` (Juggernaut XL) at 1216 x 832, with 30 steps of `dpmpp_2m_sde` and `karras`. Select a checkpoint that you have. For an SD1.5 checkpoint, set `Empty Latent Image` to 768 x 512.

### Random Generator for List

* `random_value` can go to `seed` of a sampler, to give each item a random seed.
* Since V1.26 `seed` sets the values: the same `seed` gives the same values in every run and in every node. The item at place n gets the value of `seed` + n, so `seed` 8 gives the values of `seed` 7 moved by one item. Up to V1.25 `seed` does not change the values: each run of the node gives other values, also with the same `seed`, and two nodes with the same `seed` give different values.
* A run in which nothing before the node changed does not run it again, and the values stay.
* Up to V1.25, for seeds that you can repeat, use `List Counter (Inspire)` and set the first seed with `base_value`, or keep the seed in the file name, as in the [first workflow of this section](#list-counter-and-random-generator-for-list).

## RGB Hex To HSV

`RGB Hex To HSV (Inspire)` (`RGB_HexToHSV //Inspire`) turns a colour code such as `#FFD500` into hue, saturation and value.

[![Three colour codes turned into colour words of a prompt, and an armchair in each colour](../workflow/lists-rgb-hex-to-hsv.png)](../workflow/lists-rgb-hex-to-hsv.png)

* `Create List` of ComfyUI makes a list of three colour codes: `#FFD500`, `#3366CC` and `#C62828`. The nodes after it run once for each code.
* `RGB Hex To HSV (Inspire)` gives the hue of each code, and `hue of each code` shows them: about 50, 220 and 0 degrees.
* `hue to a colour number` is a `Math Expression` with `round(a / 30) % 12`. It turns the hue into a number from 0 to 11, one for each 30 degrees of the colour wheel.
* `String Selector` of the Impact Pack picks the line with that number, counted from 0, from twelve colour names: yellow, blue and red.
* `the prompt` puts the name into a prompt for a single velvet armchair in a bright living room, and `the prompts` shows the three prompts. `KSampler` makes one armchair in each colour: yellow, blue and red, each by a window on a wooden floor. The negative prompt adds `sofa, couch, two chairs`, so that each picture shows one piece.
* The colour word comes from the hue alone, so a dark or a pale code gets the same word as a bright one: `#2E7D32` (dark green), `#A5D6A7` (pale green) and `#43A047` all give `green`. A second `Math Expression` with `1 if b < 0.55 else (2 if a < 0.4 else 0)`, `saturation` as `a` and `value` as `b`, and a second `String Selector` with the lines `bright`, `dark` and `pale` add the missing word: the three codes then give dark green, pale green and bright green.
* The workflow uses the SD1.5 checkpoint `epicrealism_naturalSinRC1VAE.safetensors` at 768 x 512, seed 3, 28 steps and `dpmpp_2m_sde` with `karras`.
* `rgb_hex` is an input, not a widget. Connect a `Text` node or another text.
* `hue` is in degrees, from 0 up to 360. `saturation` and `value` go from 0 to 1. All three are `FLOAT`.
* `#FFD500` gives a hue of about 50, a saturation of 1.0 and a value of 1.0. `#3366CC` gives a hue of about 220, a saturation of about 0.75 and a value of 0.8.
* The `#` can be left out, and the letters can be in either case: `ffd500` gives the same result.
* The code needs six digits. A short code such as `#FD0` stops the run with an error.
