# Prompts and conditioning

The nodes on this page build and read prompt texts, and change a conditioning before it reaches a sampler. `Prompt Builder (Inspire)`, `Prompt Extractor (Inspire)` and `Prompt Extractor From Dir (Inspire)` work on text. `Wildcard Encode (Inspire)` and `Make Basic Pipe (Inspire)` turn a text with wildcards and LoRA tags into a conditioning. The other nodes change a conditioning: the weight of its tokens, its ControlNet or its areas.

## The smallest example

1. Save the picture below and drag the file onto the canvas. The workflow uses the SD1.5 checkpoint epiCRealism, `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`. Select a checkpoint that you have.
2. Click **Run**.

[![Prompt Builder adds two presets to a typed text](../workflow/prompt-builder.png)](../workflow/prompt-builder.png)

* `Prompt Builder (Inspire)` (`PromptBuilder //Inspire`) holds the text `photo of an old man with a gray beard and a flat cap, wool coat, standing on a city street, Neon Glow Lighting, Bokeh`. The first part was typed. `Neon Glow Lighting` was picked in `preset` with the category `Lighting`, and `Bokeh` with the category `Shot`.
* Its `STRING` output goes into `text` of a `CLIP Text Encode (Prompt)`. Drag the link onto the `text` box of the encoder.
* `Preview as Text` shows the text that the node returns.
* Both samplers use the same seed. The upper picture gets the text of `Prompt Builder (Inspire)`: the two presets turn the street into an evening street with glowing signs and lights, blurred behind the man. The lower one is sampled with the typed text only: the man stands on a gray street in daylight, with a sharp background.

## Prompt Builder

`Prompt Builder (Inspire)` is a text box with two lists that add ready-made words to the text.

* `category` selects a group of presets, such as `Lighting`, `Style` or `Angle of View`.
* `preset` lists the presets of that category. Picking one adds it to the end of `text`, after `, ` when the text is not empty. The list then shows `#PRESET` again.
* `text` can be typed into at any time. The node returns this text as `STRING`, and nothing else.
* The first time you open `preset` after you changed `category`, it can offer only `#PRESET`. Close the list and open it again: the presets are there the second time.
* `category` and `preset` change only the text box. They have no effect when the workflow runs.

[![The preset list of the category Angle of View](../workflow/prompt-builder-presets.png)](../workflow/prompt-builder-presets.png)

* A picture of the page: the preset list of the category `Angle of View`, open on the node.

[![The typed text, and the same text with a Lighting preset](../workflow/prompt-builder-lighting.png)](../workflow/prompt-builder-lighting.png)

* Both `Prompt Builder (Inspire)` nodes hold the typed text `photo of a young woman in a yellow raincoat standing on a wet city street`. In the lower one, `Night Photography Lighting` was picked in `preset` with the category `Lighting`, which added `, Night Photography Lighting` to the text.
* Each text goes into `text` of a `CLIP Text Encode (Prompt)`, and both samplers get the same seed.
* The upper preview, from the typed text only, shows the street in grey daylight. The preset turns it into a night street with lit windows and street lamps in the lower preview.

The presets come from the file `resources/prompt-builder.yaml` in the folder of the Inspire Pack.

* The pack makes this file from `prompt-builder.yaml.example` when it starts and the file is missing. Edit `prompt-builder.yaml`, not the example. The file is not part of the pack's repository, so an update of the pack keeps your changes.
* Each key is a category, and its list holds the presets. A preset in the form `label: text` adds only the part after the colon.
  ```yaml
  My Lighting:
    - soft morning light
    - "neon: neon signs, wet street at night"
  ```
* Save the file as UTF-8 and start ComfyUI again. The file is read when the pack loads.

## Prompt Extractor

`Prompt Extractor (Inspire)` (`PromptExtractor //Inspire`) reads the prompt that ComfyUI saved into a picture, and lists its texts in the `info` box.

1. Put the picture into the `input` folder of ComfyUI, or click **choose file to upload** on the node.
2. Select it in `image` and click **Run**. `info` then lists each text of the prompt in the form `<node id>.<input> [<node type>] ==> <text>`.
3. Type the IDs of the texts you want into `positive_id` and `negative_id`, such as `3.text`, and click **Run** again.

[![Prompt Extractor reads the prompts of a picture, and a sampler uses them again](../workflow/prompt-extractor.png)](../workflow/prompt-extractor.png)

* To run it, save [remove-controlnet.png](../workflow/remove-controlnet.png), the picture of the workflow in [Remove ControlNet](#remove-controlnet), into the `input` folder of ComfyUI.
* `info` lists the two texts of that workflow: `3.text [CLIPTextEncode] ==> full body photo of a young woman with long black hair sitting on stone steps, ...` and `4.text [CLIPTextEncode] ==> cartoon, painting, illustration, blurry, ...`.
* `positive_id` is `3.text` and `negative_id` is `4.text`. `positive` and `negative` return the two texts as `STRING`, and the two `Preview as Text` nodes show them.
* Each text goes into `text` of a `CLIP Text Encode (Prompt)`: drag the link onto the `text` box of the encoder.
* The sampler has the checkpoint, the size, the seed and the settings of the workflow in the picture. The preview shows the woman of the prompt, full body, with long black hair, a dark red leather jacket, black jeans and ankle boots, sitting on stone steps. It has the same pixels as the lower preview of [Remove ControlNet](#remove-controlnet), which samples the same prompts without the ControlNet.

More about `info`:

* It lists only the text inputs of nodes that this ComfyUI knows, and leaves out `filename_prefix`.
* A text that comes from another node shows as its link, such as `4.text [CLIPTextEncode] ==> ['2', 0]` in [prompt-builder.png](../workflow/prompt-builder.png). Such an ID gives an empty text. Use the ID of the node that the text comes from: in prompt-builder.png, `2.text` gives the text of `Prompt Builder (Inspire)`.
* For a picture without a workflow in it, `info` shows `There is no prompt information within the image.`, and both outputs are empty.
* An ID that `info` does not list gives an empty output.
* The node is an output node: **Run** runs it also when nothing is linked to its outputs.

### Prompt Extractor From Dir

`Prompt Extractor From Dir (Inspire)` (`PromptExtractorFromDir //Inspire`) reads the prompts of every picture in a folder, as `Prompt Extractor (Inspire)` does for one picture. Use it to work through a folder of pictures that ComfyUI saved, each with its own prompt.

* `directory` takes the full path of the folder. `image_load_cap`, `start_index`, `load_always` and `sort_method` work as in `Load Image List From Dir (Inspire)`: see [Load pictures from a folder](ImagesAndBatches.md#load-pictures-from-a-folder).
* With the same values, `Load Image List From Dir (Inspire)` and this node read the same pictures in the same order, so each text lines up with its picture. With other values in one of the two nodes, a picture can get the prompt of another picture.
* `positive_id` and `negative_id` take one ID each, the same for every picture. They fit pictures saved by one workflow, in which the prompt nodes keep their IDs.
* `positive` and `negative` are lists with one text for each picture. The nodes after them run once for each picture.
* A picture without prompt information, or without the ID, gives an empty text. The empty text keeps the place of that picture in the lists.
* `info` shows the texts of each picture under its file name, in the form of `Prompt Extractor (Inspire)`.
* The node is an output node: **Run** runs it also when nothing is linked to its outputs.

1. Save [chef.png](../images/inputs/saved-prompts/chef.png), [fisherman.png](../images/inputs/saved-prompts/fisherman.png) and [woman-reading.png](../images/inputs/saved-prompts/woman-reading.png) into one folder, such as `D:\pictures\saved-prompts`. ComfyUI saved the three photos with one workflow and the SD1.5 checkpoint epiCRealism, so each holds its prompt: the positive text under `2.text`, the negative text under `3.text`.
2. Save the picture below and drag it onto the canvas. The workflow uses the SDXL checkpoint Juggernaut X, `SDXL/juggernautXL_juggernautX.safetensors`. Select an SDXL checkpoint that you have.
3. Type the full path of your folder into `directory` of both nodes. The picture shows `/path/to/saved-prompts` there.
4. Click **Run**.

[![Each picture of a folder sampled again with its own prompt](../workflow/prompt-extractor-from-dir.png)](../workflow/prompt-extractor-from-dir.png)

* `Load Image List From Dir (Inspire)` and `Prompt Extractor From Dir (Inspire)` read the folder with the same values and `sort_method` `Alphabetical (ASC)`: chef.png, fisherman.png, woman-reading.png. The upper preview, `the pictures of the folder`, shows the three photos in that order.
* `info` shows the two texts of each picture under its file name. `positive_id` is `2.text` and `negative_id` is `3.text`.
* `positive` and `negative` are lists of three texts in the same order. The two `Preview as Text` nodes show them: the prompts of the chef, the fisherman and the young woman, and three times the same negative text.
* `Upscale Image` scales each picture to 832 x 1216, a size that SDXL is made for, and `VAE Encode` turns it into a latent. The text encoders and the sampler run once for each picture, so each latent is sampled with the texts of its own picture.
* The sampler samples each latent again at `denoise` 0.6. The lower preview shows the three photos made again by Juggernaut X: the smiling chef with a plate of pasta in the restaurant kitchen, the old fisherman with a white beard in a yellow raincoat on the pier, with a fishing boat behind him, and the young woman with curly red hair in a green wool coat and blue jeans, reading a book on a bench in the autumn park. Each keeps the place and the pose of its picture, with the detail of SDXL.
* At `denoise` 0.6 the sampler draws faces anew: the chef of the result is another person than the chef of the picture. A lower `denoise` keeps more of each picture, faces included, and adds less detail.

## Wildcard Encode

`Wildcard Encode (Inspire)` (`WildcardEncode //Inspire`) turns a text with wildcards and LoRA tags into a conditioning. It applies the LoRAs of the text to `model` and `clip`, and encodes the rest of the text.

* It needs two other packs.
  * The [Impact Pack](https://github.com/ltdrdata/ComfyUI-Impact-Pack) fills in the wildcards and applies the LoRAs. The [ImpactWildcard](../../ComfyUI-Impact-Pack/tutorial/ImpactWildcard.md#syntax) tutorial explains `{a|b}` and `__name__`, and [its special syntax](../../ComfyUI-Impact-Pack/tutorial/ImpactWildcard.md#special-syntax-for-impactwildcardencodedetailer-wildcardinspire-wildcard) explains `<lora:name:weight>` and `BREAK`.
  * [ComfyUI_ADV_CLIP_emb](https://github.com/BlenderNeko/ComfyUI_ADV_CLIP_emb) encodes the text. `token_normalization` and `weight_interpretation` are its options.
* Without ComfyUI_ADV_CLIP_emb every run stops in the node, whatever `weight_interpretation` says, `comfy` included, with `[ERROR] To use 'Wildcard Encode (Inspire)' or 'Make Basic Pipe (Inspire)', you need to install 'Advanced CLIP Text Encode'`. Up to V1.25 the message is `[ERROR] To use WildcardEncodeInspire, you need to install 'Advanced CLIP Text Encode'`.
* To encode wildcards without that pack, use `ImpactWildcardEncode` of the Impact Pack. It has the same text boxes, `mode` and lists, and encodes with ComfyUI's own encoder.

[![Two seeds fill the same wildcard text](../workflow/wildcard-encode.png)](../workflow/wildcard-encode.png)

* Both `Wildcard Encode (Inspire)` nodes hold the same `wildcard_text`: `photo of a young woman in a blue european style dress holding a bouquet of __samples/flower__ in a garden <lora:SD1.5/cloth/EuropeanStyleDress:0.8>`. `mode` is `populate`, `weight_interpretation` is `comfy`, and the seeds are 0 and 1.
* `__samples/flower__` is one of the sample wildcards that come with the Impact Pack. Seed 0 fills it with `daisy`, and seed 1 with `lily`. The two `Preview as Text` nodes show the populated texts.
* `<lora:SD1.5/cloth/EuropeanStyleDress:0.8>` applies the LoRA European Style Dress at 0.8 to the `model` and `clip` that each node returns. The sampler takes that model and the node's `conditioning`, and the negative prompt is encoded with that clip.
* Both samplers get the same seed. The upper preview shows a woman in a light blue gown with a bouquet of daisies, the lower one a woman in a dark blue gown with a bouquet of white lilies, both in a garden.
* The picture holds the two populated texts with `mode` `reproduce`, so a run of the loaded picture gives the same pictures.

The two text boxes and `mode` decide which text is encoded.

* `wildcard_text` is the text you write. `populated_text` is the text that is encoded.
* `mode`
  * `populate`: at each click on **Run**, the server fills in the wildcards of `wildcard_text` with `seed` and writes the result into `populated_text`. Before the first run, the box cannot be typed into.
  * `fixed`: `wildcard_text` is not used. The text you type into `populated_text` is encoded as it is.
  * `reproduce`: like `fixed` for one run. After that run, `mode` shows `populate` again.
* The same text and the same `seed` give the same populated text. Set `control after generate` to `fixed` to keep it.
* The workflow that a run saves into its pictures holds the populated text with `mode` `reproduce`. Loading such a picture uses the same text for one run, then populates again.
* While `mode` is `populate`, the box cannot be typed into, before a run and after it. Up to V1.25 it can be typed into after a run, although `mode` still shows `populate`, and a text typed there is replaced at the next run. Use `fixed` to keep your own text.
* `Select to add LoRA` lists the LoRAs of ComfyUI. Picking one adds `<lora:name>` to the end of `wildcard_text`, without a space or a comma, and without `.safetensors`. Add `:weight` before the `>` to change its weight.
* `Select to add Wildcard` lists the wildcards of the Impact Pack. Picking one adds `, __name__` to the end of `wildcard_text`.
* Both lists show their label again after a pick, and send only the label when the workflow runs.
* `wildcard_text` can also come from a `Text` or `Text (Multiline)` node, and `seed` from `ImpactInt` or `Seed (rgthree)`. The box is then filled at the click on **Run** as for a typed text. A text from any other node is filled in when the node runs.
* The outputs are `model` and `clip` with the LoRAs of the text applied, `conditioning`, and `populated_text`, the text with the wildcards filled in and the LoRA tags still in it.

## Make Basic Pipe

`Make Basic Pipe (Inspire)` (`MakeBasicPipe //Inspire`) loads a checkpoint, encodes a positive and a negative text as `Wildcard Encode (Inspire)` does, and returns all of it as one `BASIC_PIPE`. A pipe carries the model, CLIP, VAE and both conditionings along one link: see [Pipes](../../ComfyUI-Impact-Pack/tutorial/pipes.md#what-a-pipe-holds).

* It needs the Impact Pack and [ComfyUI_ADV_CLIP_emb](https://github.com/BlenderNeko/ComfyUI_ADV_CLIP_emb), as `Wildcard Encode (Inspire)` does. Without ComfyUI_ADV_CLIP_emb every run stops in the node with the same message, after the checkpoint was loaded.
* `ckpt_name` selects the checkpoint. The node keeps it in the cache of the Inspire Pack under `ckpt_key_opt`, or under the name of the checkpoint when `ckpt_key_opt` is empty. The `cache_key` output returns that key.
  * When the key is already in the cache, the node uses the model stored under it and does not load `ckpt_name`.
  * The cache is the one of `Shared Checkpoint Loader (Inspire)`. See [Backend cache](BackendCache.md).
* `stop_at_clip_layer` is the setting of `CLIP Set Last Layer`. The default, -2, skips the last layer of the CLIP.
* `positive_wildcard_text` and `negative_wildcard_text` are the two texts you write. `positive_populated_text` and `negative_populated_text` are the texts that are encoded.
* `wildcard_mode` works as `mode` of `Wildcard Encode (Inspire)`, for both texts. Both are filled in with the same `seed`.
* `Add selection to` decides where the two lists add their pick: **Positive** or **Negative**.
* The LoRAs of both texts are applied to the model and CLIP of the pipe.
* `vae_opt` replaces the VAE of the checkpoint in the pipe.

[![Make Basic Pipe sampled by KSampler (pipe)](../workflow/make-basic-pipe.png)](../workflow/make-basic-pipe.png)

* `Make Basic Pipe (Inspire)` loads epiCRealism and encodes `photo of a young woman in a blue european style dress reading a book in an old library <lora:SD1.5/cloth/EuropeanStyleDress:0.8>` and a negative text. The LoRA tag applies European Style Dress at 0.8 to the model and the CLIP of the pipe.
* `KSampler (pipe)` of the Impact Pack samples with the model and the two conditionings of the pipe, and returns the `VAE` of the pipe for `VAE Decode`. The preview shows the woman in a blue gown, reading a book in a library.
* `cache_key` returns `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`, the name of the checkpoint, because `ckpt_key_opt` is empty.
* `wildcard_mode` is `fixed`, and the texts are typed into both populated boxes. A picture saved by a run in `populate` mode with V1.25 or before holds wrong values for this node: load it, and `wildcard_mode` shows the positive populated text, `positive_populated_text` shows the negative one, and `negative_populated_text` is empty. Set the three widgets again before you run such a picture. After V1.25 such a run saves `reproduce` in `wildcard_mode` and the two populated texts in their boxes.

## CLIPTextEncodeWithWeight

`CLIPTextEncodeWithWeight (Inspire)` (`CLIPTextEncodeWithWeight //Inspire`) encodes a text as `CLIP Text Encode (Prompt)` does, and makes the whole prompt weaker or stronger.

* Each token gets the weight `weight × strength + add_weight`. `weight` is 1.0, or the weight you wrote in the text, such as 1.2 for `(red:1.2)`.
* The start, end and padding tokens get the new weight too.
* `strength` 1.0 with `add_weight` 0.0 gives the same conditioning as `CLIP Text Encode (Prompt)`.
* In a text without weights, `strength` 1.3 and `add_weight` 0.3 give the same weight to every token. With `(red:1.2)` in the text, `strength` multiplies the 1.2 as well, and `add_weight` adds the same amount to every token.

[![One text at three strengths](../workflow/clip-text-encode-with-weight.png)](../workflow/clip-text-encode-with-weight.png)

* The three samplers get the same text, `photo of a young woman with long red hair and freckles, green knit sweater, autumn park, soft daylight`, and the same seed.
* `CLIP Text Encode (Prompt)` gives the middle picture: long red hair, freckles and a light green knit sweater in an autumn park.
* `strength` 0.7 makes the prompt weaker. In the upper picture the hair is brown, the sweater is a cream cardigan, and the freckles are gone.
* `strength` 1.2 makes it stronger. In the lower picture the hair is a brighter red, the freckles are darker, and the sweater is a dark green cable knit.
* Keep `strength` near 1.0. At 1.2 the freckles already turn into dots, and with this text `strength` 1.4 breaks the picture up into colored dots.

## Remove ControlNet

`Remove ControlNet (Inspire)` (`RemoveControlNet //Inspire`) takes the ControlNet out of a conditioning, and keeps the prompt. Use it when a later sampler, such as a second pass, should get the same prompt without the ControlNet.

* `Apply ControlNet` puts the ControlNet on both the positive and the negative conditioning. Use one `Remove ControlNet (Inspire)` on each. Removed from the positive only, the negative keeps its ControlNet.
* A conditioning without a ControlNet passes unchanged.

[![A ControlNet sampled, and the same prompts after Remove ControlNet](../workflow/remove-controlnet.png)](../workflow/remove-controlnet.png)

* To run it, save [prompts-woman-on-steps.png](../images/inputs/prompts-woman-on-steps.png) into the `input` folder of ComfyUI. It is a photo of a woman who sits on stone steps and hugs her knees.
* `Detect Edges (Canny)` turns the photo into the outlines that `the edge map` shows.
* `Apply ControlNet` puts the outlines, through the SD1.5 ControlNet `control_v11p_sd15_canny_fp16.safetensors`, on both prompts. `strength` is 0.9 and `end_percent` 0.9.
* With the ControlNet, the sampler draws the woman of the prompt, with long black hair, a red leather jacket, black jeans and ankle boots, in the pose of the photo: she sits on the steps and hugs her knees.
* `Remove ControlNet (Inspire)` takes it out of the positive and the negative. The second sampler gets the same prompts and seed, and draws her in another pose: she sits upright on the steps, one hand on her knee and one on the step. This is the same picture as the prompts give without a ControlNet.

### Remove ControlNet RegionalPrompts

`Remove ControlNet [RegionalPrompts] (Inspire)` (`RemoveControlNetFromRegionalPrompts //Inspire`) does the same for `REGIONAL_PROMPTS`, the output of regional prompt nodes such as `Regional Prompt Simple (Inspire)`: see [Regional prompts](RegionalPrompts.md).

* It removes the ControlNet from the positive and the negative conditioning of every regional prompt, and keeps the other settings of each region.
* A region whose pipe carries a Canny ControlNet draws the edges of its edge map. After the node, the region draws only its prompt.
* Put it between the regional prompts and `RegionalSampler` of the Impact Pack. See [regional prompt with ControlNet](../../ComfyUI-Impact-Pack/tutorial/regional_sampler.md#regional-prompt-with-controlnet) for regional prompts that carry a ControlNet.
* It needs Impact Pack V8.32 or later.

[![A region with a ControlNet, sampled before and after Remove ControlNet RegionalPrompts](../workflow/remove-controlnet-regional.png)](../workflow/remove-controlnet-regional.png)

* To run it, save [prompts-woman-on-steps.png](../images/inputs/prompts-woman-on-steps.png) into the `input` folder of ComfyUI, as for the picture above.
* The base prompt, `photo of the stone steps of an old building in a city at dusk, street lights`, goes through `ToBasicPipe` into `KSamplerAdvancedProvider`. It carries no ControlNet.
* `Apply ControlNet` puts the Canny edges of the photo on the same prompts, and a second `ToBasicPipe` takes them. `Regional Prompt Simple (Inspire)` makes a region of that pipe: `wildcard_prompt` holds the prompt of the woman of the section above, and `controlnet_in_pipe` on **Keep** gives that prompt the ControlNet of the pipe.
* The mask of the region covers the picture except 64 pixels at the left, the top and the right.
* The upper `RegionalSampler` gets the region as it is. The upper preview shows the woman of the region prompt, with long black hair, a red leather jacket and ankle boots, in the pose of the photo: she hugs her knees.
* `Remove ControlNet [RegionalPrompts] (Inspire)` takes the ControlNet out of the region. The lower `RegionalSampler` gets the same regions and seed. In the lower preview the woman of the same prompt sits upright on the steps under a street lamp, in a pose of her own.

## Conditioning Upscale and Conditioning Stretch

`Conditioning (Set Area)` of ComfyUI places a prompt in an area of the picture, given in pixels. When the picture is made larger, the area keeps its pixels and covers a smaller part of the picture. `Conditioning Upscale (Inspire)` (`ConditioningUpscale //Inspire`) and `Conditioning Stretch (Inspire)` (`ConditioningStretch //Inspire`) move the areas of a conditioning to the new size.

* `Conditioning Upscale (Inspire)` multiplies the position and the size of each area by `scalar`, a whole number.
* `Conditioning Stretch (Inspire)` scales the areas from `resolutionX` x `resolutionY`, the size they were set for, to `newWidth` x `newHeight`. The width and the height can change by different factors.
* Both round each value up to a multiple of 64 pixels.
* An entry of the conditioning without an area, such as the base prompt, passes unchanged. A mask of `Conditioning (Set Mask)` is not changed.
* An area of `Conditioning (Set Area with Percentage)` follows the size of the picture by itself and needs neither node. After V1.25 both nodes pass such an area on as it is. Up to V1.25 both stop on it with an error: `can only concatenate str (not "int") to str` and `unsupported operand type(s) for /: 'str' and 'int'`.

[![Two areas set for 512x512, sampled at 1024x1024 without and with Conditioning Upscale](../workflow/conditioning-upscale.png)](../workflow/conditioning-upscale.png)

* The checkpoint is the SDXL model Juggernaut X, `SDXL/juggernautXL_juggernautX.safetensors`. It samples at 1024x1024, twice the size of a 512x512 SD1.5 picture.
* The base prompt `landscape photo of a mountain valley at golden hour, highly detailed` covers the whole picture. `Conditioning (Set Area)` puts `a forest of red and orange autumn trees` into the left half and `a turquoise mountain lake` into the right half of a 512x512 picture.
* Without the node, the areas keep their pixels and cover only the top-left quarter of the 1024x1024 picture. The upper picture shows a golden valley with a river, and neither the forest nor the lake.
* `Conditioning Upscale (Inspire)` with `scalar` 2 makes the areas 512x1024 at x 0 and x 512. In the lower picture an orange autumn forest covers the left slope, and a turquoise lake lies on the right.
* Both samplers use the same seed.

[![Two areas moved from 512x512 to 1152x896](../workflow/conditioning-stretch.png)](../workflow/conditioning-stretch.png)

* The same two areas, set for 512x512, are used for a picture of 1152x896: the width grows 2.25 times and the height 1.75 times. `Conditioning Upscale (Inspire)` cannot do that.
* Without a node, the sampler makes a golden valley again, in the upper picture.
* `Conditioning Stretch (Inspire)` from 512x512 to 1152x896 makes the areas 576x896 at x 0 and x 576. In the lower picture the autumn forest fills the left half, and a turquoise lake lies in the valley on the right.

## Concat Conditionings with Multiplier

`Concat Conditionings with Multiplier (Inspire)` (`ConcatConditioningsWithMultiplier //Inspire`) is an experimental node, in the menu category `InspirePack/__for_testing`.

* It multiplies each conditioning by its `multiplier`, then appends the tokens of `conditioning2`, `conditioning3` and so on to `conditioning1`, as `Conditioning (Concat)` of ComfyUI does. Of each further conditioning only the first entry is used.
* Linking the last `conditioning` input adds the next one. Each linked `conditioning` input has its own multiplier widget: `multiplier1` for `conditioning1`, `multiplier2` for `conditioning2`, and so on. Type each multiplier into its widget.
* With only `conditioning1` linked, the node returns it multiplied by `multiplier1`.
* A saved workflow loads back with the same links, multiplier widgets and values.
* The multiplication is done by `ConditioningMultiplier_PoP` of [comfy_PoP](https://github.com/picturesonpictures/comfy_PoP). Without that pack every run stops in the node, also with one conditioning and `multiplier1` 1.0. The message is `'comfy_PoP' node isn't installed.`
* To join conditionings without multipliers, use `Concat Conditionings` of the Impact Pack: see [Combining conditionings](../../ComfyUI-Impact-Pack/tutorial/lists.md#combining-conditionings).

[![A night prompt appended at multiplier2 1 and 0.3](../workflow/concat-conditionings-with-multiplier.png)](../workflow/concat-conditionings-with-multiplier.png)

* Both nodes get the same two conditionings. `conditioning1` is the scene, `photo of a wooden cottage by a lake in the mountains, pine trees, reflections in the water`. `conditioning2` is `at night, starry sky, full moon, moonlight`.
* The multipliers are typed into the widgets of the nodes. `multiplier1` is 1.00 in both. `multiplier2` is 1.00 in the upper node and 0.30 in the lower one, and the title of each node names its `multiplier2`.
* Both samplers get the same seed. With `multiplier2` 1, in the upper preview, the cottage stands under a starry sky with the moon, its windows lit and mirrored in the lake.
* With `multiplier2` 0.3, in the lower preview, the night prompt is too weak to show: the same cottage, lake and mountains are in daylight.
