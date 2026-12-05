# ImpactWildcardProcessor/ImpactWildcardEncode

A wildcard prompt is a prompt with parts that change from run to run. `__flower__` stands for a random line of the file `flower.txt`, and `{red|green|blue}` for one of the three words. A seed decides each choice, so the same text and the same seed give the same prompt again.

* `ImpactWildcardProcessor` turns a wildcard prompt into a text.
* `ImpactWildcardEncode` does the same, loads the LoRAs that the text names, and encodes the text into a conditioning.
* The `wildcard` text of the Detailers and of `ToDetailerPipe`, `EditDetailerPipe` and `BasicPipeToDetailerPipe` takes the same syntax, and more. See [Special Syntax for Detailer Wildcard](#special-syntax-for-detailer-wildcard).
* `Lora Wildcard Source / Modes` and `Text Wildcard Source / Modes` take whole lines of a wildcard file. `Wildcard Prompt from String` writes a wildcard for a Detailer.
* [Wildcard Directories](#wildcard-directories) says where the wildcard files go.
* The [YouTube video](https://www.youtube.com/watch?v=joNVYSIzA4k) shows an older version of the nodes.


## HOW TO USE

### Behavior

`ImpactWildcardProcessor` has two text boxes: `wildcard_text` for the wildcard prompt, and `populated_text` for the text that the node gives out.

* `mode` decides where the text comes from:
  * `populate` (default): when you click **Run**, the server processes `wildcard_text` with `seed`, before any node runs, and writes the result into `populated_text`. You cannot edit `populated_text` in this mode.
  * `fixed`: `wildcard_text` is ignored. You can edit `populated_text`, and the node uses it as it is. The seed stays as it is, even when `control_after_generate` is set to `increment` or `randomize`.
  * `reproduce`: the next run uses `populated_text` as `fixed` does. After that run, `mode` returns to `populate`.
* When the node runs, it processes `populated_text` once more with `seed`. Wildcard syntax that you type into `populated_text` in `fixed` mode is therefore processed too.
* `seed`: the same text with the same seed gives the same result. With `control_after_generate` set to `increment` or `randomize`, each run in `populate` mode gives another text.
* `Select to add Wildcard` lists the wildcards. Choosing one adds it at the end of `wildcard_text`, after a comma. The value of this list does nothing in a run. Its label shows how the wildcards are loaded, `Select Wildcard 🟢 Full Cache` or `Select Wildcard 🔵 On-Demand: <n> loaded` (see [Progressive On-Demand Loading](#progressive-on-demand-loading)).
* The output `processed text` is the text after processing.
* A picture that a workflow saves holds the workflow with the populated text and `mode` set to `reproduce`. Drop the picture on the canvas and click **Run**: the first run uses the same text again, and the runs after it populate new texts.

[![ImpactWildcardProcessor in populate mode, and the photo of its text](../workflow/wildcard-processor.png)](../workflow/wildcard-processor.png)

* `wildcard_text` is `photo of a {red|green|blue} front door of a white cottage, __color__ flowers in pots beside the door`, with `seed` 21. `color.txt` is the file of [Writing a wildcard file](#writing-a-wildcard-file).
* The run wrote `photo of a blue front door of a white cottage, yellow flowers in pots beside the door` into `populated_text`.
* `processed text` goes to the `text` input of `CLIP Text Encode`, and `KSampler` makes the photo: a blue door with pots of yellow flowers on both sides.
* The checkpoint is `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`.

`ImpactWildcardEncode` has the same widgets, plus `Select to add LoRA`, and takes a `model` and a `clip`.

* It applies the LoRAs that the text names with `<lora:...>` to `model` and `clip`, removes the tags, and encodes the rest of the text with `clip`. See [Special Syntax for ImpactWildcardEncode/Detailer Wildcard](#special-syntax-for-impactwildcardencodedetailer-wildcardinspire-wildcard).
* `Select to add LoRA` adds `<lora:name>` at the end of `wildcard_text`, without a comma, with the file name of the LoRA without `.safetensors`.
* Outputs: `model` and `clip` with the LoRAs applied, `conditioning`, and `populated_text`. `populated_text` is the processed text, with the LoRA tags still in it.

[![ImpactWildcardEncode with a LoRA tag, and with LBW](../workflow/wildcard-encode-lora.png)](../workflow/wildcard-encode-lora.png)

* All three samplers get the same seed and the prompt `firemagicai, photo of a sports car on a city street at night`.
* The first `ImpactWildcardEncode` has no LoRA tag. The car is an ordinary red sports car on a wet street at night.
* The second adds `<lora:ElementalMagicAIv2-000008:1.0>`. ElementalMagicAIv2 is an SD1.5 LoRA that draws an object made of fire when the prompt holds `firemagicai`. The car is made of fire.
* The third loads the same LoRA with `LBW=SD-INALL;`, which needs the Inspire Pack. The LoRA then acts in the input blocks of the model only: the car stays an ordinary car, and flames burn on the road behind it. See [Lora Block Weight support](#lora-block-weight-support).
* The checkpoint is `SD1.5/dreamshaper_7.safetensors`.


### Seeds, batches and lists

* The text is processed once for each run. Every picture of a batch, such as the `batch_size` of `Empty Latent Image`, gets the same text. A `__color__` in the prompt then gives the same colour in every picture of the batch.
* Each wildcard and each `{...}` in a text is chosen on its own. `__color__ and __color__` can give `green and green` as well as `yellow and green`.
* To get another text for each picture, use one of these:
  * Run the workflow several times in `populate` mode, with `control_after_generate` set to `increment` or `randomize`. The count next to **Run** queues several runs.
  * Give the node a list of seeds. Write the wildcard prompt into `populated_text`, set `mode` to `fixed`, and link a list of integers to `seed`. The node runs once for each seed and gives a list of texts. A sampler after it samples once for each text. See [Lists and batches](lists.md).

[![Five wildcard prompts over the seeds 0 to 9](../workflow/wildcard-syntax-seeds.png)](../workflow/wildcard-syntax-seeds.png)

* `Float Range (Inspire)` of the [Inspire Pack](https://github.com/ltdrdata/ComfyUI-Inspire-Pack) makes the list 0, 1, ... 9, and `Convert Number` turns it into integers.
* Each `ImpactWildcardProcessor` in `fixed` mode processes its `populated_text` once for each seed. `String List to String` joins the ten texts, one on each line.
* A text gives the same results with `populate` and the same seeds.

The picture gives these texts:

| seed | `a {red\|green\|blue} door` | `a {5::red\|4::green\|7::blue\|black} door` | `{2$$apple\|banana\|orange}` | `{1-3$$, $$apple\|banana\|orange\|melon}` | `{2$$ and $$__color__}` |
|---|---|---|---|---|---|
| 0 | a green door | a blue door | banana apple | banana, apple, melon | yellow and green |
| 1 | a green door | a green door | banana orange | melon, apple | blue and purple |
| 2 | a red door | a red door | apple orange | banana, melon, apple | green and purple |
| 3 | a red door | a red door | apple orange | apple, melon, orange | red and green |
| 4 | a blue door | a black door | orange banana | orange, melon, apple | purple and blue |
| 5 | a blue door | a blue door | orange banana | melon, orange, banana | purple and blue |
| 6 | a green door | a blue door | banana apple | banana, orange | blue and green |
| 7 | a green door | a blue door | banana orange | melon, apple, banana | yellow and purple |
| 8 | a red door | a green door | apple orange | melon, banana, orange | green and purple |
| 9 | a blue door | a blue door | orange apple | banana, orange | purple and green |


### Syntax

#### Options

* `{a|b|c}` is replaced by one of the options. Options can hold further options: `{blue apple|red {cherry|berry}|green melon}` gives `blue apple`, `red cherry`, `red berry` or `green melon`.
* A number and `::` in front of an option give it a weight: `{5::red|4::green|7::blue|black}`. An option without a number has the weight 1. An option is chosen with its weight divided by the sum of the weights. Over 1000 seeds, this text gave `blue` 420 times, `red` 279 times, `green` 231 times and `black` 70 times.
  * Weights that sum to 1 or less work the same way (V9.3.1 or later). Over 1000 seeds, `{0.3::red|0.7::blue}` gave `red` 281 times.
  * A weight takes two colons. `{5:red|4:green}` has the options `5:red` and `4:green`, each with the weight 1.
* `\{` and `\}` are not read as options. They stay in the text with their backslashes.
* `{^1}`, a reference to an earlier choice as other wildcard tools write it, is not supported. It gives `^1`.
* The pack has no variables or parameterized templates, as sd-dynamic-prompts has.
* `<lora:...>` and `BREAK` stay in the text of `ImpactWildcardProcessor`. Only `ImpactWildcardEncode` and the Detailers read them.

#### Wildcards

* `__name__` is replaced by one line of the wildcard file `name.txt`, or by one entry of a YAML key `name`. See [Writing a wildcard file](#writing-a-wildcard-file).
* The name is not case-sensitive: `__COLOR__` and `__color__` are the same.
* A file in a subfolder is named with the folder: `custom_wildcards/animal/pet.txt` is `__animal/pet__`.
  * `__pet__` finds `animal/pet.txt` as well, when there is no `pet.txt` at the top. `__*/pet__` does the same.
  * `__animal__` takes one line of all the files in `animal/`. `__animal/*__` does the same.
  * A YAML key with keys below it works the same way: `__fruit__` takes one entry of `fruit/red` and `fruit/yellow`.
* A space in a file name becomes a hyphen: `light color.txt` is `__light-color__`. `__light color__` stays in the text as it is.
* A line of a wildcard file can hold wildcard syntax of its own, such as `a __color__ house`. It is processed too.
* A name that matches no file stays in the text, changed to `__*/name__`: `__nothing-here__` gives `__*/nothing-here__`.

#### Several options at once

`$$` chooses several different options, joined with a space.

* `{2$$apple|banana|orange}` gives two options, such as `banana apple`. Over 1000 seeds it always gave two.
* `{1-2$$apple|banana|orange}` gives one or two options. `{-2$$apple|banana|orange}` is the same.
* A number larger than the number of options gives every option once: `{5$$apple|banana}` gives `apple banana` or `banana apple`.
* A text between two `$$` is the separator: `{2$$, $$apple|banana|orange}` gives `banana, apple`. `{2$$ and $$apple|banana|orange}` gives `banana and apple`. Without it the separator is a space, so add `, ` when you want commas.
* A single wildcard as the only option chooses among the lines of its file: `{2$$, $$__color__}` gives two different colours, such as `yellow, green`.
* `3#__color__` repeats the wildcard as options: `{2$$, $$3#__color__}` is `{2$$, $$__color__|__color__|__color__}`. Each of these wildcards chooses its colour on its own, so the two colours can be the same, such as `red, red`. Outside of `{}`, `3#__color__` gives three colours joined with `|`, such as `yellow|green|red`. Write `{2$$, $$__color__}` for two different colours.

[![Wildcard files over the seeds 0 to 9](../workflow/wildcard-files-seeds.png)](../workflow/wildcard-files-seeds.png)

* The same setup with the wildcard files of [Writing a wildcard file](#writing-a-wildcard-file): `color.txt`, `weather.txt` with its weights, `animal/pet.txt` and `animal/farm.txt`, and `fruit.yaml`.
* `__farm__` finds `animal/farm.txt`, and `__animal__` takes from both files of `animal/`.

| seed | `__color__ and __color__` | `__weather__` | `__animal/pet__ or __farm__` | `__animal__` | `__fruit/red__, __fruit/yellow__` |
|---|---|---|---|---|---|
| 0 | yellow and green | sunny | dog or horse | rabbit | cherry, banana |
| 1 | blue and purple | sunny | dog or sheep | sheep | cherry, lemon |
| 2 | green and green | sunny | cat or cow | rabbit | apple, banana |
| 3 | red and green | sunny | cat or cow | dog | apple, banana |
| 4 | purple and blue | rainy | rabbit or sheep | dog | cherry, lemon |
| 5 | purple and purple | sunny | rabbit or cow | dog | cherry, lemon |
| 6 | blue and green | sunny | dog or horse | sheep | cherry, banana |
| 7 | yellow and purple | sunny | dog or sheep | rabbit | cherry, lemon |
| 8 | green and purple | sunny | cat or cow | dog | apple, lemon |
| 9 | purple and green | sunny | rabbit or sheep | sheep | cherry, banana |

#### Comments

A line that starts with `#` is removed. The line after it is joined to the line before it with a space. A `#` inside a line is kept.

input:
```
first {a|b|c} second # not a comment,
# this is a comment
trailing text
newline text
```

populated:
```
first a second # not a comment, trailing text
newline text
```


### Limitation
* In `populate` mode the server processes `wildcard_text` before any node runs. It cannot use what another node computes in the run.
  * A linked `wildcard_text` works only from ComfyUI's `String` and `String (Multiline)` nodes. With a link from any other node, `populated_text` is not filled, and the log says `wildcard_text requires text or a core string constant`.
  * A linked `seed` works from `ImpactInt`, `Seed (rgthree)`, and nodes whose number widget is named `int`, `seed` or `value`, such as ComfyUI's `Int`. The server reads the number in that widget, not a number that the node computes.
* To process text or a seed that another node computes, link it to `populated_text` or `seed`, and set `mode` to `fixed`. The node then processes it when it runs.


### Special Syntax for ImpactWildcardEncode/Detailer Wildcard/Inspire Wildcard
This syntax works in `ImpactWildcardEncode`, in the `wildcard` of the Detailers, and in the wildcard nodes of the Inspire Pack, such as `Wildcard Encode (Inspire)`, which use the code of the Impact Pack.

* `<lora:name:model_weight:clip_weight>` loads a LoRA. The tag is removed from the text before it is encoded.
  * The weights are 1.0 when you leave them out. Without `clip_weight`, the CLIP gets `model_weight`.
  * `name` is the file name of the LoRA, with or without `.safetensors`, with or without its subfolder: `<lora:ElementalMagicAIv2-000008>` finds `SD1.5/obj/ElementalMagicAIv2-000008.safetensors`.
  * A LoRA that is not found is skipped, and the log says `LORA NOT FOUND: <name>`.
  * When the same name comes twice, only the first tag is used.
  * `LOADER=nunchaku`, as in `<lora:name:1.0:LOADER=nunchaku>`, loads a FLUX LoRA with `NunchakuFluxLoraLoader` of ComfyUI-nunchaku, for the model only. Without that pack, the default loader loads the LoRA. Up to V9.4 the run stops there with the error `'NunchakuFluxLoraLoader'`.
* `BREAK` splits the text into parts that are encoded one by one and joined with `Conditioning (Concat)`. The log shows the parts, such as `CLIP: [firemagicai a car] + [a road]`.


### Special Syntax for Detailer Wildcard

The `wildcard` text of a Detailer is the prompt for the SEGs that it details.

* When `wildcard` is empty, the Detailer details every SEG with its `positive`.
* When it holds a text, the Detailer encodes the text with its `clip` and details with it in place of `positive`. LoRA tags and `BREAK` work as above.
* The Detailer processes the text without a seed, separately for each SEG. `{red|green|blue} apple` gives each SEG its own colour, and another set of colours in each run, whatever the seed of the Detailer.

A tag at the very beginning of `wildcard` changes this:

* `[CONCAT]`: the text is added to `positive` with `Conditioning (Concat)`, in place of replacing it. `[CONCAT]` comes first, before any of the tags below. Written after another tag, it is not read and stays in the prompt as text.
* `[ASC]`, `[DSC]`, `[ASC-SIZE]`, `[DSC-SIZE]`, `[RND]`: `[SEP]` splits the text into one prompt for each SEG, and the tag sets the order of the SEGs that the prompts go to.
  - ASC: Ascending order (x, y)
  - DSC: Descending order (x, y)
  - ASC-SIZE: Ascending order (area size)
  - DSC-SIZE: Descending order (area size)
  - RND: Random
  - `[ASC]` and `[DSC]` sort by the left edge of the bbox, and by the top edge when two left edges are equal. The SIZE tags sort by the area of the bbox. `[RND]` gives the prompts to the SEGs in a random order.
* `[LAB]`: each line `[label] prompt` is the prompt for the SEGs with that label. See below.

`[SEP]` and the order tags:

* `[SEP]` works only after one of the order tags. Without one, the whole text, `[SEP]` included, is the prompt of every SEG.
* With fewer prompts than SEGs, the prompts start over: with two prompts, the third SEG gets the first prompt again.
* A prompt of nothing at all, such as `[SEP][SEP]`, details its SEG with `positive`.
* A `[SEP]` and a line break at the end of the text add one more prompt, which holds only the line break. A SEG that gets it is detailed with an empty prompt, not with `positive`. Do not end the text with `[SEP]`.
* `[SKIP]` as the prompt of a SEG leaves that SEG as it is.
* `[STOP]` as the prompt of a SEG leaves that SEG and every SEG after it as they are.
* `[SEP:123]` in place of `[SEP]` samples the SEG of the next prompt with the seed 123. `[SEP:R]` gives it a random seed. Otherwise a SEG gets the seed of the Detailer plus its place in the order, from 0.

  **e.g.**
  ```
  [ASC]
  1girl, blue eyes, smile [SEP]
  1boy, brown eyes
  ```

  - Detection regions are sorted in ascending order based on x, y coordinates, and Detailing is performed sequentially from left to right using the prompts `1girl, blue eyes, smile` and `1boy, brown eyes`.

  **e.g.**
  ```
  [DSC-SIZE]
  sun glasses[SEP]
  [SKIP][SEP]
  blue glasses[SEP]
  [STOP]
  ```

  - Multiple faces are sorted in descending order based on the area of their detection regions. The second largest face is skipped. The largest face and the third largest face are Detailed using the prompts `sun glasses` and `blue glasses` respectively. The remaining faces are not Detailed.

[![The order tags with SEP, SKIP and STOP](../workflow/multiface-control.png)](../workflow/multiface-control.png)

* `KSampler (pipe)` makes a group photo of four friends in medieval costumes with `SDXL/juggernautXL_juggernautX.safetensors` at 1024 x 768: from left to right a young man with brown hair, a young woman with blonde hair, a young man with wavy brown hair in armor, and a young woman with red hair. `BBOX Detector (SEGS)` with `face_yolov8m.pt` finds the four faces.
* Each prompt names the person it goes to, because it replaces the positive: with `sun glasses` alone, the man in armor got a woman's face.
* The first Detailer has `[ASC]` and four prompts. The faces get them from left to right: red, yellow, green and blue sunglasses. `[SEP:5]` before the last prompt samples the fourth face with the seed 5, the seed of the first face.
* The second Detailer has `[DSC-SIZE]`, `[SKIP]` and `[STOP]`, as in the example above. The largest face, the man on the left, gets sun glasses, and the third largest, the man in armor, blue glasses. `[SKIP]` leaves the second largest face as it is, and `[STOP]` the smallest.
* `the photo before the Detailer` shows the faces before. In the `[DSC-SIZE]` result the faces of the two women are unchanged, pixel for pixel.

[![An empty wildcard, a wildcard, and the same wildcard with CONCAT](../workflow/wildcard-detailer-concat.png)](../workflow/wildcard-detailer-concat.png)

* `KSampler (pipe)` makes a portrait with `SD1.5/epicrealism_naturalSinRC1VAE.safetensors` from the positive `photo of a young woman with red hair, freckles and bright red lipstick, wearing a green knit sweater, ...`. The three Detailers get the same face, the same positive and `denoise` 0.7.
* With an empty `wildcard`, the face is detailed with the positive: the freckles and the red lipstick stay.
* `photo of a woman wearing sunglasses` replaces the positive: the face gets sunglasses, and the freckles and the lipstick, which only the positive asked for, are gone.
* `[CONCAT]photo of a woman wearing sunglasses` is added to the positive: the face gets sunglasses and keeps the freckles and the red lipstick.
* Text added with `[CONCAT]` acts less strongly than text that replaces the positive. Write it without `[CONCAT]` when it must show.

`[LAB]` gives a prompt to the SEGs of each label. Each label can appear only once, and `[ALL]` functions as a prefix.

  **e.g.**
  ```
  [LAB]
  [ALL] laugh, detailed eyes
  [Female] blue eyes
  [Male] brown eyes
  ```

  - A SEG with the label `Female` is detailed with `laugh, detailed eyes blue eyes`. A SEG whose label is not listed gets the prefix alone.
  - The prefix and the prompt of the label are joined with one space (V9.1.1 or later; before, they were joined with nothing between them). No comma is added: to have one, end the `[ALL]` line with a comma.
  - Without an `[ALL]` line, a SEG whose label is not listed is detailed with `positive`.
  - A label holds letters, digits, `_`, `.` and spaces. A prompt of a label cannot hold `[`.
  - The label of a SEG comes from the detector, or from `SEGS Assign (label)`. `Wildcard Prompt from String` writes such a wildcard with the labels `1`, `2`, `3`, ... See [Wildcard Prompt from String](#wildcard-prompt-from-string).

  **e.g.**
  ```
  [CONCAT]detailed eyes, faint smile face
  ```

  - Every SEG is detailed with `positive` and `detailed eyes, faint smile face` joined.

[![LAB: a prompt for each label](../workflow/wildcard-detailer-lab.png)](../workflow/wildcard-detailer-lab.png)

* `KSampler (pipe)` makes a photo of a woman in a knit sweater holding a cup of coffee, with `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`.
* `face_yolov8m.pt` finds the face and gives its SEG the label `face`. `hand_yolov8s.pt` finds the hands and gives their SEGs the label `hand`. `SEGS Concat` puts the SEGs of both detectors into one SEGS for one Detailer.
* The `[LAB]` wildcard has the prefix `photo of a woman,`, a prompt for `face` and one for `hand`. The face is detailed with `photo of a woman, smiling, red lipstick`, and each hand with `photo of a woman, hand with red nail polish holding a white coffee cup`.
* The box of each hand holds a part of the cup, so the hand prompt names the cup too. Without it, the redraw can turn the handle into a shapeless white piece.
* The photo before the Detailer and the result stand side by side. In the result she smiles widely with red lips, and her nails are red on the cup. Outside the boxes of the face and the hands the photo is unchanged.


### Lora Block Weight support
* With the [Inspire Pack](https://github.com/ltdrdata/ComfyUI-Inspire-Pack) installed, a LoRA tag takes a block weight spec, `LBW=spec;`, after its weights. The Inspire Pack's `Lora Loader (Block Weight)` then loads the LoRA. Without the Inspire Pack, the spec is ignored, the LoRA is loaded with its weights alone, and the log says so.
* `spec` is a block vector or the name of a preset of the Inspire Pack, such as `SD-MIDD` or `SD-INALL`. `A=` and `B=` set the values `A` and `B` that a vector can use.
  * Since V9.5, `A` and `B` are each 1.0 when the tag does not set them. Up to V9.4, a vector that uses `A`, `a`, `B` or `b` stops the run with a `TypeError` unless the tag sets that value.
  * The parts of the spec are separated by semicolons. End the spec with a semicolon.
  * A vector may start with a name and a colon, such as `B11:`, as the presets of the Inspire Pack do. The name is dropped.
  * [Lora Block Weight](../../ComfyUI-Inspire-Pack/tutorial/LoraBlockWeight.md) of the Inspire Pack tutorial explains the vectors.
* EX)
  * `<lora:ElementalMagicAIv2-000008:1.0:1.0:LBW=B11:0,0,0,0,0,0,0,0,0,0,A,0,0,0,0,0,0;A=0.;>`
  * `<lora:ElementalMagicAIv2-000008:1.0:1.0:LBW=0,0,0,0,0,0,0,0,0,0,A,B,0,0,0,0,0;A=0.5;B=0.2;>`
  * `<lora:ElementalMagicAIv2-000008:1.0:1.0:LBW=SD-MIDD;>`
* The picture of [Behavior](#behavior) loads the same LoRA with and without `LBW=SD-INALL;`.


### Application
* A wildcard file can hold a part of a prompt that you use often. Save the line `photorealistic:1.4, best quality:1.4` as `ppos.txt` in the `custom_wildcards` directory, and write the prompt as `__ppos__, beautiful nature`.

## Lora Wildcard Source / Modes

`Lora Wildcard Source / Modes` (`LoraWildcardSource`, V8.30 or later) takes a line with a LoRA tag from a wildcard file, applies the LoRA to `model` and `clip`, and encodes the prompt.

* `category` lists the `.txt` files directly in the `custom_wildcards` directory, the path that `custom_wildcards` in `impact-pack.ini` names. See [Wildcard Directories](#wildcard-directories). Files in subfolders, `.yaml` files and the `wildcards` directory are not listed.
  * The list comes with the node definitions. A file that you add appears after a reload of the page.
* `lora_wildcard` lists the lines of that file that hold a `<lora:...>` tag, by the name of their LoRA. A name that comes again gets ` (1)`, ` (2)` and so on. Choosing another `category` reloads the list.
  * For the line `90s_melancholy, retro, <lora:90s Anime Melancholy [Illustrious - Style - 1738546]:0.8>`, the entry is `90s Anime Melancholy [Illustrious - Style - 1738546]`.
  * Lines without a LoRA tag and lines that start with `#` are left out.
  * The pack has sample lines in `example_workflows/wildcards/styles.txt`. To use them, copy the file into the directory under a name that none of your wildcard files has.
* `mode` selects the line:
  * `fixed`: the line chosen in `lora_wildcard`. When that line is no longer in the file, the run stops with an error.
  * `random`: a line chosen at random from `seed`. The same seed gives the same line.
  * `sequential`: the line at position `seed` modulo the number of lines, counted from 0. With `control_after_generate` set to `increment`, each run takes the next line.
  * `batch`: every line, in one run.
  * `random`, `sequential` and `batch` take only lines whose tag has a single weight of 0 or more, such as `<lora:name:0.7>`. A line such as `<lora:name>` or `<lora:name:0.7:0.5>` works with `fixed` only. When no line qualifies, these modes encode `base_prompt` alone.
* `strength` replaces the weight of the line's LoRA, for the model and the CLIP alike. When the line has several LoRA tags, the others keep their weights.
* The prompt is `base_prompt` and the line, joined with a comma. The node applies its LoRA tags in order, removes them and encodes the rest. `BREAK` splits the prompt into parts that are encoded separately and concatenated.
  * Wildcards and dynamic prompts such as `__flower__` or `{a|b}` are not processed. The encoder gets them as written. `LBW=` specs are ignored.
  * A LoRA is looked up by its name in the LoRA folders of ComfyUI, and else by its file name in any subfolder. `.safetensors` is added to a name that does not end in `.safetensors`, `.ckpt` or `.pt`. A LoRA that is not found is skipped, with a warning in the log.
* Outputs: `model` and `clip` with the LoRAs applied, `conditioning`, `text`, `lora_name` and `name`.
  * `text` is the prompt without the LoRA tags. `lora_name` is the name of the LoRA, made safe for a file name. `name` is the entry of the line.
  * Every output is a list. In `batch` mode it has an item for each line, and the nodes after it run once for each LoRA. See [Lists and batches](lists.md).
  * `lora_name` or `name` can be the `filename_prefix` of `Save Image`.
  * When no line is used, `lora_name` is `no_lora` and `name` is `no_` followed by the category.
* The pack's [LORA_WILDCARD_SOURCE.md](https://github.com/ltdrdata/ComfyUI-Impact-Pack/blob/Main/docs/LORA_WILDCARD_SOURCE.md) describes the node in full, and [7-LoraWildcardSource.json](https://github.com/ltdrdata/ComfyUI-Impact-Pack/blob/Main/example_workflows/7-LoraWildcardSource.json) is an example workflow.

The example uses this file as `custom_wildcards/elements.txt`:

```
fire, firemagicai <lora:ElementalMagicAIv2-000008:1.0>
ice, icemagicai <lora:ElementalMagicAIv2-000008:1.0>
night town, xsarchitectural, night <lora:xsarchitectural-13Nightmagictown:0.8>
# a line without a LoRA is not listed
plain, no lora
```

[![Lora Wildcard Source in batch mode](../workflow/lora-wildcard-source.png)](../workflow/lora-wildcard-source.png)

* `base_prompt` is `photo of a small wooden house on a grassy hill`. `mode` is `batch`, so the node gives three prompts, one for each line with a LoRA tag. `strength` 0.6 replaces the weight of each tag.
* `KSampler` runs three times, once with each model and conditioning, from the same seed. The house burns in the first picture, stands in frost with snow on its roof and an icy blue door in the second, and is lit at night among the houses of the hillside in the third.
* `text` shows each prompt without its tag. `name` shows the entries: the second line with the same LoRA got ` (1)`.
* The LoRAs are `ElementalMagicAIv2-000008` and `xsarchitectural-13Nightmagictown` for SD1.5. The checkpoint is `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`. With `strength` 1.0, ElementalMagicAIv2 turns the photo into a painted illustration; 0.6 keeps a photo.

## Text Wildcard Source / Modes

`Text Wildcard Source / Modes` (`TextWildcardSource`, V9.4) gives the lines of a wildcard file as prompts. It loads no model and processes no syntax.

* `category` lists the `.txt` files directly in the `custom_wildcards` directory, as for `Lora Wildcard Source / Modes`.
* `text_wildcard` lists every line of that file. Empty lines and lines that start with `#` are left out.
  * A line of more than 60 characters is shown cut to 59 characters and `…`. A line that comes again gets ` (1)`, ` (2)` and so on.
  * Choosing another `category` reloads the list.
* `mode` and `seed` select the line as for `Lora Wildcard Source / Modes`: `fixed` the line of `text_wildcard`, `random` a line from `seed`, `sequential` the line at `seed` modulo the number of lines, and `batch` every line.
  * When the line of `text_wildcard` is no longer in the file, `fixed` stops with `Text wildcard '...' not found in category '...'`. Choose the line again.
  * The node reads the file each time it runs. `random`, `sequential` and `batch` take an edited file as it is.
* Outputs, both lists:
  * `text`: the line as it is written. `{a|b}`, `__name__` and `<lora:...>` stay in it. To process them, link `text` to `populated_text` of `ImpactWildcardProcessor` or `ImpactWildcardEncode`, in `fixed` mode.
  * `name`: the entry of `text_wildcard`. It can be the `filename_prefix` of `Save Image`.
* A category without a file gives an empty `text` and the `name` `no_` followed by the category.
* The pack's [TEXT_WILDCARD_SOURCE.md](https://github.com/ltdrdata/ComfyUI-Impact-Pack/blob/Main/docs/TEXT_WILDCARD_SOURCE.md) describes the node.

The example uses this file as `custom_wildcards/scenes.txt`:

```
photo of a red vintage car parked in the desert
photo of a {white|red} wooden rowing boat on a mountain lake
photo of __color__ tulips in a glass vase on a wooden table
```

[![Text Wildcard Source in batch mode, a picture for each line](../workflow/text-wildcard-source.png)](../workflow/text-wildcard-source.png)

* `mode` is `batch`, so `Text Wildcard Source / Modes` gives the three lines as a list, as they are written.
* `ImpactWildcardProcessor` in `fixed` mode takes the list at `populated_text` and runs once for each line, with `seed` 0. It chooses `red` in the boat line and `yellow` for `__color__`. The first line has no wildcard and stays as it is.
* `CLIP Text Encode` and `KSampler` run once for each line: a red vintage car in the desert, a red rowing boat on a mountain lake, and yellow tulips in a glass vase on a wooden table. `the processed lines` shows the three prompts, joined by `String List to String`.
* In `fixed`, `random` or `sequential` mode the node gives one line, and the sampler makes one picture.
* The checkpoint is `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`.

## Wildcard Prompt from String

`Wildcard Prompt from String` (`WildcardPromptFromString`) turns a text with one prompt for each SEG into a `[LAB]` prompt for the `wildcard` of a Detailer. See [Special Syntax for Detailer Wildcard](#special-syntax-for-detailer-wildcard).

* `string` is an input that another node fills, not a text field. `delimiter` splits it into parts. The default `\n` splits it at each line break.
* The parts get the labels `1`, `2`, `3` and so on, in order. The `wildcard` output is `[LAB]` and then a line `[n] prefix_all tags postfix_all` for each part.
* `segs_labels` lists the labels, as `1, 2, 3`. Connect it to `labels` of `SEGS Assign (label)`, so that the first SEG gets the label `1` and with it the first prompt.
* A part is read as tags separated by `, `, a comma and a space. Only the tags that `restrict_to_tags` lists stay, and the tags that `exclude_tags` lists are removed. Both take tags separated by `, `. Leave them empty to keep all tags.
  * When either is set, the tags of a part can come out in another order, and a tag that appears twice comes out once. The order can change each time ComfyUI starts.
* `prefix_all` and `postfix_all` go before and after the tags of every part. Double spaces and double commas are cleaned up.

[![Wildcard Prompt from String gives each face of a photo its own tags](../workflow/wildcard-prompt-from-string.png)](../workflow/wildcard-prompt-from-string.png)

* `BBOX Detector (SEGS)` finds the two faces of [sam-two-people.png](../images/sam-two-people.png), and `SEGS Filter (ordered)` with `target` `x1` in ascending order puts them from left to right.
* `Text (Multiline)` holds a line of tags for each face, as a tagger would give them: `man, smiling, sunglasses, blurry` and `woman, laughing, red lipstick, blurry`.
* `prefix_all` is `photo,`, `postfix_all` is `, detailed face`, and `exclude_tags` is `blurry`. `wildcard` shows `[1] photo, sunglasses, man, smiling, detailed face` and `[2] photo, laughing, woman, red lipstick, detailed face`: `blurry` is gone, and the other tags came out in another order.
* `segs_labels` is `1, 2`. `SEGS Assign (label)` gives the left face the label `1` and the right face `2`, so `Detailer (SEGS)` details each face with its own line.
* In the result the man smiles behind sunglasses, and the woman laughs with red lipstick. The photo before the Detailer is below it.

[![Wildcard Prompt from String in the prompt per tile workflow](../workflow/prompt-per-tile.png)](../workflow/prompt-per-tile.png)

* `Make Tile SEGS` cuts the upscaled image into tiles. `SEGSToImageList` gives a picture of each tile, and the tagger of [ComfyUI-WD14-Tagger](https://github.com/pythongosssss/ComfyUI-WD14-Tagger) tags each one. `String List to String` joins the tags into one text, a line for each tile.
* The tags of the whole image go to `restrict_to_tags`, so that a tile gets no tag the whole image does not have. `exclude_tags` removes tags such as `1girl` and `1boy` from every tile.
* `wildcard` goes to `Detailer (SEGS)`, and `segs_labels` to `SEGS Assign (label)` on the tiles. Each tile is detailed with its own tags.
* [Prompt per Tile Upscale](PromptPerTileUpscale.md) explains the workflow step by step.

## SETUP

### Wildcard Directories
The pack reads wildcard files from two directories, and from all their subfolders:

```
ComfyUI/custom_nodes/ComfyUI-Impact-Pack/
├── impact-pack.ini
├── wildcards/            the pack's own files: samples/flower.txt, samples/jewel.txt
└── custom_wildcards/     your files
```

* Put your files into `custom_wildcards`. An update of the pack can change `wildcards`.
* `custom_wildcards` in `impact-pack.ini` can name another directory. When that directory does not exist, the pack uses `custom_wildcards` and writes a warning to the log.
* `impact-pack.ini` is in the Impact Pack directory. The pack creates it with the default values at the first start (V9.0.1 or later), and reads it only when ComfyUI starts.

The pack has two sample files in `wildcards/samples`. `__samples/flower__`, or `__flower__`, takes a line of `flower.txt`:

![file](wildcard-file.png)

![content](wildcard-content.png)

### Writing a wildcard file
* A `.txt` file holds one item on each line. A line with commas is one item: `red, green` is one item, not two.
* Empty lines and lines that start with `#` are left out.
* A line can start with a weight: with the lines `9::sunny` and `1::rainy`, `__weather__` gave `sunny` 887 times over 1000 seeds.
* The file name is the wildcard name, without `.txt`, in lower case, with each space changed to a hyphen.
* Save the file as UTF-8. A byte order mark at the start is ignored.
  * A file that is not valid UTF-8 is read as ISO-8859-1 (Latin-1), and the log says `wildcard file '...' is not valid UTF-8; decoded via ISO-8859-1 fallback`. A Latin-1 file therefore gives `café` and `crème brûlée` correctly. A file in another encoding can give wrong letters. Save it as UTF-8 again.
* A `.yaml` or `.yml` file holds several wildcards. Each key with a list is a wildcard, and keys below keys are joined with `/`:
  ```
  fruit:
    red:
      - apple
      - cherry
    yellow:
      - banana
      - lemon
  ```
  This file gives `__fruit/red__` and `__fruit/yellow__`, and `__fruit__` takes from both. The file name does not matter. [Wildcard YAML](https://civitai.com/models/138970/billions-of-wildcards-all-in-one) files have this form.

The examples of this page use these files in `custom_wildcards`:

```
color.txt           red, green, blue, yellow, purple (one on each line)
weather.txt         9::sunny and 1::rainy (one on each line)
animal/pet.txt      cat, dog, rabbit
animal/farm.txt     cow, horse, sheep
fruit.yaml          the YAML file above
```

### Refreshing the wildcards
The pack reads the wildcard files when ComfyUI starts. It does not see a file that you add, edit or delete after that until you refresh:

* Choose **Edit** > **Impact: Refresh Wildcard** in the menu of ComfyUI. The pack reads both directories again, and `Select to add Wildcard` lists the new set. A notice `Impact Wildcard List is refreshed!!` confirms it.
* Until the refresh, a new file is not listed and its wildcard stays in the text as `__*/name__`. An edited file gives its old lines. A deleted file is still listed and still gives its lines.
* Restarting ComfyUI reads the files again as well. Reload the page after the restart, since the page keeps the old list.
* The text in `populated_text` changes only when the node populates again. In `fixed` mode it keeps the old text.
* `Lora Wildcard Source / Modes` and `Text Wildcard Source / Modes` read their file each time they run, without a refresh. Their `category` list comes with the node definitions: reload the page to see a new file.

### Progressive On-Demand Loading
* The pack chooses how to load the wildcards by their total size, counting the `.txt`, `.yaml` and `.yml` files of both directories:
  - **Full Cache Mode**: if the total size is below `wildcard_cache_limit_mb`, all wildcards are read when ComfyUI starts.
  - **On-Demand Mode**: otherwise, only the names of the `.txt` files are read at the start. A `.txt` file is read the first time a prompt uses it, and stays in memory.

* **Configuration** (in `impact-pack.ini`):
  ```ini
  [default]
  wildcard_cache_limit_mb = 50
  ```
  - Write the number alone on its line. A comment after it makes the value invalid, and the pack uses 50.
  - Lower limit → More likely to use on-demand mode
  - Higher limit → More likely to use full cache mode

* **How to Check Current Mode**:

  **Method 1 - UI Indicator**: Check the wildcard selector dropdown in ComfyUI interface:
  - 🟢 **Full Cache**: `Select Wildcard 🟢 Full Cache` - All wildcards loaded
  - 🔵 **On-Demand**: `Select Wildcard 🔵 On-Demand: X loaded` - Shows how many wildcards are currently loaded
  - In on-demand mode, `Select to add Wildcard` lists only the wildcards loaded so far. The page reads the list again after each run.

  **Method 2 - Startup Logs**: Check ComfyUI console output:
  ```
  [Impact Pack] Wildcard total size (45.32 MB) is within cache limit (50.00 MB). Using full cache mode.
  ```
  or
  ```
  [Impact Pack] Wildcard total size (125.67 MB) exceeds cache limit (50.00 MB). Using on-demand loading mode (TXT files loaded dynamically).
  ```

* **YAML vs TXT Files**:
  - **TXT files**: Fully support on-demand loading (loaded only when used)
  - **YAML files**: Always pre-loaded at startup (because wildcard keys are embedded in file content)
  - For large wildcard collections with true on-demand loading, prefer TXT file structure over YAML

* **Wildcard Refresh Behavior**:
  - Using the wildcard refresh function clears **all cached data** (both full cache and on-demand loaded wildcards)
  - After refresh, the system re-scans wildcard directories and re-determines the loading mode
  - In on-demand mode: Previously loaded wildcards are cleared and will be loaded again when accessed

* **Important Note**: YAML files are always pre-loaded at startup even in on-demand mode, because the wildcard keys exist inside the file content rather than in the file path. For truly on-demand loading with large collections, consider converting YAML wildcards to TXT file structure:
    ```
    # YAML structure (pre-loaded)
    colors.yaml:
      warm: [red, orange, yellow]
      cold: [blue, green, purple]

    # Convert to TXT structure (on-demand)
    colors/warm.txt:
      red
      orange
      yellow

    colors/cold.txt:
      blue
      green
      purple
    ```

### Performance Tips for Large Wildcard Collections

* In on-demand mode, a `.txt` file is read whole the first time a prompt uses it. Several small files load less than one large file.
* `.yaml` files are read at the start in either mode.
* Adjust `wildcard_cache_limit_mb` based on available system memory
