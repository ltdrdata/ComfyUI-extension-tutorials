# Prompts from files

`Load Prompts From File (Inspire)`, `Load Prompts From Dir (Inspire)` and `Load Single Prompt From File (Inspire)` read prompts from text files. Each prompt has a positive text, a negative text and a name, and the nodes after the loader run once for each prompt. `Unzip Prompt (Inspire)` takes a prompt apart, `Zip Prompt (Inspire)` puts one together, and `Bind [ImageList, PromptList] (Inspire)` gives each picture of a list its own prompt.

## The smallest example

1. Make a text file with this text and save it as `fruit.txt`, in UTF-8.
   ```text
   positive: photo of a red apple on a rustic wooden table, soft window light
   negative: blurry, lowres, text, watermark
   name: apple
   ---
   positive: photo of a yellow banana on a rustic wooden table, soft window light
   negative: blurry, lowres, text, watermark
   name: banana
   ---
   positive: photo of a bunch of purple grapes on a rustic wooden table, soft window light
   negative: blurry, lowres, text, watermark
   name: grapes
   ```
2. Put the file into the `prompts` folder of the Inspire Pack: `ComfyUI/custom_nodes/ComfyUI-Inspire-Pack/prompts/fruit.txt`. Use the name of the pack's folder on your disk, such as `comfyui-inspire-pack`.
3. When ComfyUI is open, press `R` on the canvas, so that the nodes list the new file.
4. Save the picture below and drag the file onto the canvas. The workflow uses the SDXL checkpoint `juggernautXL_juggernautX.safetensors` (Juggernaut XL) at 1216 x 832, with 30 steps of `dpmpp_2m_sde` and `karras`. Select a checkpoint that you have. For an SD1.5 checkpoint, set `Empty Latent Image` to 768 x 512.
5. Click **Run**.

[![Three prompts from a file](../workflow/prompts-from-file.png)](../workflow/prompts-from-file.png)

* `Load Prompts From File (Inspire)` (`LoadPromptsFromFile //Inspire`) reads the three prompts of `fruit.txt` and returns them as a list.
* `Unzip Prompt (Inspire)` splits each prompt into `positive`, `negative` and `name`.
* The two `CLIP Text Encode (Prompt)` nodes, `KSampler`, `VAE Decode` and `Save Image` run once for each prompt. A list runs the next node once for each item: see [Lists and batches](../../ComfyUI-Impact-Pack/tutorial/lists.md#a-list-or-a-batch).
* `name` goes into `filename_prefix` of `Save Image`. The pictures are saved as `apple_00001_.png`, `banana_00001_.png` and `grapes_00001_.png` in the `output` folder.
* All three pictures use the same seed.
* `Save Image` shows the pictures in the order of the file: an apple, a banana and a bunch of grapes, each on a rustic wooden table.

## The form of a prompt file

A prompt file holds one or more prompts. A prompt has up to three parts, and each part starts with its key.

* `positive:` starts the positive text, `negative:` the negative text and `name:` the name of the prompt.
* A line that holds only dashes, such as `---`, separates two prompts. One dash is enough. Spaces around the dashes and empty lines around the line do not matter.
* Each part can be left out. A missing `positive:` or `negative:` gives an empty text.
* A missing `name:` gives the name of the file as the `prompt_file` widget shows it, such as `fruit.txt` or `example/prompt1.txt`. `Load Prompts From Dir (Inspire)` gives the full path of the file instead: see [Load Prompts From Dir](#load-prompts-from-dir).
* The parts can come in any order.
* A text can run over several lines. The line breaks stay in the text.
* The keys can be in any letter case: `Positive:` and `POSITIVE:` work too.
* Spaces after the colon and at the end of a text are removed.
* A prompt must start with a key. A prompt that starts with any other line is skipped, and the log of ComfyUI shows `invalid prompt format`.
* There are no comment lines. A line that starts with `#` or `//` skips the prompt when it is the first line, and becomes part of the text in any other place.
* A key starts a new part wherever it stands, also in the middle of a line. `positive: a sign that says negative: no entry` gives the positive text `a sign that says` and the negative text `no entry`.
* This holds inside a word too. `positive: a cat with a username: tag` gives the positive text `a cat with a user` and the name `tag`.
* A line of dashes at the very end of the file, with no line end after it, does not separate. It stays in the text of the last prompt.
* When a prompt has the same key twice, the last one counts.
* Save the file as UTF-8. A byte order mark at the start of the file and Windows line ends work.
* The name of the file must end in `.txt`, in lower case.

This file shows the rules.

```text
positive: photo of a red apple on a rustic wooden table, soft window light
negative: blurry, lowres, text, watermark
name: apple
---
name: banana
positive: photo of a yellow banana on a rustic wooden table,
soft window light

-----

POSITIVE: photo of a bunch of purple grapes on a rustic wooden table, soft window light
```

Saved as `rules.txt`, it gives three prompts.

* `apple`: the positive text `photo of a red apple on a rustic wooden table, soft window light` and the negative text `blurry, lowres, text, watermark`.
* `banana`: a positive text of two lines and an empty negative text.
* `rules.txt`: the positive text of the grapes and an empty negative text.

Some of these rules need a version after V1.25: a prompt without `negative:` or `positive:`, keys in capital letters in `Load Prompts From File (Inspire)` and `Load Single Prompt From File (Inspire)`, and a file that starts with a byte order mark or an empty line. The errors on this page that say `no prompt was read` are new there too. In V1.25, a prompt without `negative:` is dropped together with the prompts after it, so give every prompt both keys.

## Where the files go

* The nodes read the `prompts` folder of the Inspire Pack and its subfolders. The pack comes with `example/prompt1.txt` and `example/prompt2.txt` in that folder.
* A file in a subfolder shows with its subfolder, such as `example/prompt1.txt`.
* The `input` folder of ComfyUI is not read. A file there is not in the list.
* The list of files is made when the page loads. After you add a file or a folder, press `R` on the canvas (**Refresh Node Definitions**) or load the page again.

To keep your files in another folder, add an `inspire_prompts` entry to `extra_model_paths.yaml` in the ComfyUI folder, and start ComfyUI again. Replace the path with your folder.

```yaml
my_prompts:
    inspire_prompts: /path/to/my/prompt-files
```

* The nodes then list the files of that folder and the files of the `prompts` folder of the pack.

## Which loader to use

* `Load Prompts From File (Inspire)` reads all prompts of one file. Use it for a set of prompts that you run together.
* `Load Prompts From Dir (Inspire)` reads all prompts of all files in one folder. Use it when your prompts are spread over several files.
* `Load Single Prompt From File (Inspire)` reads one prompt of a file, chosen by its number. Use it to run one prompt of a file again.

### Load Prompts From File

`Load Prompts From File (Inspire)` returns the prompts of one file as a list.

* `prompt_file` selects the file.
* `reload` decides when the node reads the file again.
  * With `if value changed`, the node reads the file only when a widget of the node changes. After you edit the file, **Run** still uses the prompts that the node read before, and the workflow makes no new picture.
  * With `if file changed`, the node reads the file again when its text changed since the last run.
* `load_cap` is the largest number of prompts to return. 0 returns all.
* `start_index` is the number of the first prompt to return. The first prompt is 0, and -1 is the last prompt.
* `load_cap` and `start_index` show on the node. The side panel of the node lists them under **Advanced inputs**.
* `count` is the number of prompts in the file.
* `remaining_count` is the number of prompts after the ones returned. With `load_cap` 0 it is 0.

[![load_cap and start_index over five prompts](../workflow/prompts-load-cap.png)](../workflow/prompts-load-cap.png)

* `Text (Multiline)` of ComfyUI holds five prompts, named apple, banana, grapes, pear and lemon. It goes into `text_data_opt` of four loaders, so the workflow needs no prompt file of your own. See [Prompts typed in the workflow](#prompts-typed-in-the-workflow).
* Each `Unzip Prompt (Inspire)` gives the names of the prompts that its loader returns.
  * `load_cap` 2, `start_index` 0: apple and banana, `remaining_count` 3.
  * `load_cap` 2, `start_index` 2: grapes and pear, `remaining_count` 1.
  * `load_cap` 2, `start_index` 4: lemon, `remaining_count` 0.
  * `load_cap` 0, `start_index` -1: lemon, the last prompt, `remaining_count` 0.
* `count` is 5 for every setting. The workflow shows it once.
* A `start_index` of 5 or more gives an empty list, and the next node fails. See [Other errors](#other-errors).

### Prompts typed in the workflow

`text_data_opt` takes a text in the form of a prompt file. The node then reads that text and not the file.

[![Prompts typed in the workflow](../workflow/prompts-from-text.png)](../workflow/prompts-from-text.png)

* `Text (Multiline)` of ComfyUI holds three prompts and goes into `text_data_opt`.
* `prompt_file` must still select a file that exists, but its text is not read. A prompt without `name:` gets the name of that file. The workflow selects `example/prompt1.txt`, the example that comes with the pack.
* The workflow needs no prompt file of your own. It saves `car_00001_.png`, `boat_00001_.png` and `house_00001_.png`.
* It uses the checkpoint and the settings of the first workflow. `Save Image` shows a red car on a road through green hills, a sailing boat on a calm sea at sunset and a wooden house in a pine forest.
* An empty text in `text_data_opt` counts as no text: the node reads the file of `prompt_file`.
* `Load Single Prompt From File (Inspire)` has `text_data_opt` too.

### Load Single Prompt From File

`Load Single Prompt From File (Inspire)` (`LoadSinglePromptFromFile //Inspire`) returns one prompt of a file.

[![One prompt of a file](../workflow/single-prompt-from-file.png)](../workflow/single-prompt-from-file.png)

* `index` 1 selects the second prompt of `fruit.txt`, the banana. The first prompt is 0.
* The picture is the second picture of the first workflow: the same prompt and the same seed give the same pixels.
* An `index` past the last prompt selects the last prompt.
* `index` counts every part between two separator lines. A separator line and a line end at the end of the file add an empty part, so an `index` past the end then selects that empty part, and the node stops with an error.
* The node has no `reload`. It reads the file again only when a widget of the node changes.

### Load Prompts From Dir

`Load Prompts From Dir (Inspire)` (`LoadPromptsFromDir //Inspire`) reads all `.txt` files of a folder and returns their prompts as one list.

* `prompt_dir` lists the folders directly in the `prompts` folder, and in the folders of `inspire_prompts`.
* The node also reads the files in the subfolders of the selected folder. It reads the files in the order of their paths.
* A prompt without `name:` gets the full path of its file on your disk as its name. Give each prompt a `name:` line when the name goes into `filename_prefix`: `Save Image` does not take a full path. See [Other errors](#other-errors).
* With `reload` set to `if file changed`, the node reads the files again only when one of them changed. Up to V1.25 it reads them at every run.
* `load_cap`, `start_index`, `count` and `remaining_count` work as in `Load Prompts From File (Inspire)`, over the prompts of all files. Up to V1.25, with `load_cap` 0, `remaining_count` is `False` in place of 0.

The workflow below reads a folder `still-life` with three files. Make the folder in the `prompts` folder of the pack, with a subfolder `more`, and save these three files in it, in UTF-8. Then press `R` on the canvas, so that `prompt_dir` lists the folder.

`still-life/fruit.txt`:

```text
positive: photo of a red apple on a rustic wooden table, soft window light
negative: blurry, lowres, text, watermark
name: apple
---
positive: photo of a yellow banana on a rustic wooden table, soft window light
negative: blurry, lowres, text, watermark
name: banana
```

`still-life/flowers.txt`:

```text
positive: photo of red roses in a glass vase on a rustic wooden table, soft window light
negative: blurry, lowres, text, watermark
name: roses
```

`still-life/more/bread.txt`:

```text
positive: photo of a loaf of bread on a rustic wooden table, soft window light
negative: blurry, lowres, text, watermark
name: bread
```

[![The prompts of three files in one folder](../workflow/prompts-from-dir.png)](../workflow/prompts-from-dir.png)

* `Load Prompts From Dir (Inspire)` reads `flowers.txt`, `fruit.txt` and `more/bread.txt`, in the order of their paths, and returns their four prompts as one list.
* `Unzip Prompt (Inspire)` gives the name and the positive text of each prompt: roses, apple, banana and bread.
* `count` is 4. With `load_cap` 0, `remaining_count` is 0 after V1.25 and `False` up to V1.25.

## Unzip Prompt and Zip Prompt

* The loaders return a `ZIPPED_PROMPT`, which holds the three parts of a prompt.
* `Unzip Prompt (Inspire)` (`UnzipPrompt //Inspire`) returns the three parts as `positive`, `negative` and `name`.
* `Zip Prompt (Inspire)` (`ZipPrompt //Inspire`) puts a positive text, a negative text and the optional `name_opt` into one `ZIPPED_PROMPT`. Without `name_opt` the name is empty.
  * Its inputs take links only, such as from `String` or `Text (Multiline)` of ComfyUI.
  * Use it to give `Unzip Prompt (Inspire)` or `Bind [ImageList, PromptList] (Inspire)` a prompt that does not come from a file. These two are the only nodes that take a `ZIPPED_PROMPT`.
  * Given lists of texts, it runs once for each item and returns a list of prompts.

[![Zip Prompt puts three texts into one prompt, and Unzip Prompt takes it apart](../workflow/zip-prompt.png)](../workflow/zip-prompt.png)

* Three `Text` nodes of ComfyUI hold the positive text, the negative text and the name.
* `Zip Prompt (Inspire)` puts them into one `ZIPPED_PROMPT`. `Unzip Prompt (Inspire)` takes it apart again, and the three previews show the texts that went in.

* `name` can go into `filename_prefix` of `Save Image`, as in the workflows above.
  * A name with a slash saves into a subfolder of `output`: `fruit/banana` gives `output/fruit/banana_00001_.png`.
  * The name of the file, the default, does the same: `example/prompt1.txt` gives `output/example/prompt1.txt_00001_.png`.

## Bind ImageList, PromptList

`Bind [ImageList, PromptList] (Inspire)` (`BindImageListPromptList //Inspire`) pairs a list of pictures with a list of prompts. Use it when each picture of a list goes on to img2img, a Detailer or another node with a prompt of its own.

[![Bind with more pictures than prompts, with fewer, and with a batch](../workflow/bind-image-prompt-list.png)](../workflow/bind-image-prompt-list.png)

* `Text (Multiline)` of ComfyUI holds four prompts. `Load Prompts From File: load_cap 2` reads the first two, and `Load Prompts From File: all 4` reads all four. The workflow needs no prompt file of your own.
* `Batch Images` of ComfyUI puts a red, a green and a blue square into one batch. `Rebatch Images` with `batch_size` 1 turns the batch into a list of three pictures.
* `Bind: 3 images, 2 prompts`: the red square gets `a red apple` and the green square `a green leaf`. The blue square has no prompt, so it gets `default_positive`, `a blue sky`, and `default_negative`, `text, watermark`.
* `Bind: 3 images, 4 prompts`: the three squares get the first three prompts. `a yellow lemon` has no picture and is dropped.
* `Bind: a batch of 3 images, 2 prompts`: the node counts a batch as one picture. The batch gets `a red apple`, and `a green leaf` is dropped.
* The image previews of the batch and of the list show the same three squares. The difference is in `positive`: one prompt for the batch, three for the list.

What the node takes and returns:

* `images` takes a list of pictures. Turn a batch into a list first, with `Rebatch Images` and `batch_size` 1, or with [Image Batch to Image List](../../ComfyUI-Impact-Pack/tutorial/lists.md#converting-between-list-and-batch) of the Impact Pack.
* `zipped_prompts` takes the list of a loader, or prompts made with `Zip Prompt (Inspire)`.
* `image`, `positive` and `negative` are lists with one item for each picture. The pictures come out unchanged.
* Link `image` to `VAE Encode` and `positive` and `negative` to two `CLIP Text Encode (Prompt)` nodes. The nodes after them run once for each picture, each picture with its own prompt. See [Lists and batches](../../ComfyUI-Impact-Pack/tutorial/lists.md#a-list-or-a-batch).
* `default_positive` and `default_negative` are used only when there are more pictures than prompts.
* After V1.25 `prompt_label` gives the name of each prompt, one for each picture.
* Up to V1.25 `prompt_label` gives nothing: the node returns only `image`, `positive` and `negative`, and the name of a prompt is lost. Leave `prompt_label` unlinked there.
  * A link to `prompt_label` stops the run at the node with `list index out of range`.
  * When the node already ran without that link, a run with the link never ends, and no later run starts until you start ComfyUI again.

## A file with one prompt per line

A file that holds one prompt on each line has no prompt in the form.

```text
photo of a red apple on a rustic wooden table, soft window light
photo of a yellow banana on a rustic wooden table, soft window light
photo of a bunch of purple grapes on a rustic wooden table, soft window light
```

* **Run** stops at the loader. The page shows `Load Prompts From File (Inspire) failed`, and **View details** shows the message.
  ```text
  [Inspire Pack] LoadPromptsFromFile: no prompt was read from 'one-per-line.txt'. Write a prompt as `positive:<text>`, `negative:<text>` and `name:<text>`, separate prompts with a line of `---`, and save the file as UTF-8.
  ```
* Put `positive:` before each prompt and a line of `---` between them.
  ```text
  positive: photo of a red apple on a rustic wooden table, soft window light
  ---
  positive: photo of a yellow banana on a rustic wooden table, soft window light
  ---
  positive: photo of a bunch of purple grapes on a rustic wooden table, soft window light
  ```
* Each of the three prompts then has an empty negative text and the name of the file.
* Put the file into the `prompts` folder of the pack, not into the `input` folder of ComfyUI. `example/prompt1.txt` in the list of `prompt_file` is the example of the pack, not a file of the `input` folder.

## Other errors

* A file in another encoding, such as UTF-16 or a Windows code page with a letter like `é`, stops the loader with the same `no prompt was read` message. The log of ComfyUI also shows `'utf-8' codec can't decode byte`. Save the file again as UTF-8.
* An empty file stops the loader with the same message.
* A prompt that is not in the form, among prompts that are, is skipped. The log shows `invalid prompt format`, and the other prompts run.
* A folder without a prompt in the form, or without a `.txt` file, stops `Load Prompts From Dir (Inspire)`.
  ```text
  [Inspire Pack] LoadPromptsFromDir: no prompt was read from the text files of 'my-folder'. Write a prompt as `positive:<text>`, `negative:<text>` and `name:<text>`, separate prompts with a line of `---`, and save the file as UTF-8.
  ```
* A `start_index` at or past the number of prompts gives an empty list. `Unzip Prompt (Inspire)` then stops with `UnzipPrompt.doit() missing 1 required positional argument: 'zipped_prompt'`.
* A workflow that selects a file you do not have stops before it runs. The page shows `Invalid input` and `The value fruit.txt for Load Prompts From File (Inspire)'s prompt_file is not available.` Make the file, or select one of yours.
* `Save Image` stops with `Saving image outside the output folder is not allowed.` when `filename_prefix` gets the full path that `Load Prompts From Dir (Inspire)` gives as a default name.
