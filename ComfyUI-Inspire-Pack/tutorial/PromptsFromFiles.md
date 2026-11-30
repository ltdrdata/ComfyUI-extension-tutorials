# Prompts from files

`Load Prompts From File (Inspire)`, `Load Prompts From Dir (Inspire)` and `Load Single Prompt From File (Inspire)` read prompts from text files. Each prompt has a positive text, a negative text and a name, and the nodes after the loader run once for each prompt.

## The smallest example

1. Make a text file with this text and save it as `fruit.txt`, in UTF-8.
   ```text
   positive: a red apple on a wooden table, photo
   negative: blurry, text, watermark
   name: apple
   ---
   positive: a yellow banana on a wooden table, photo
   negative: blurry, text, watermark
   name: banana
   ---
   positive: a bunch of purple grapes on a wooden table, photo
   negative: blurry, text, watermark
   name: grapes
   ```
2. Put the file into the `prompts` folder of the Inspire Pack: `ComfyUI/custom_nodes/ComfyUI-Inspire-Pack/prompts/fruit.txt`. Use the name of the pack's folder on your disk, such as `comfyui-inspire-pack`.
3. When ComfyUI is open, press `R` on the canvas, so that the nodes list the new file.
4. Save the picture below and drag the file onto the canvas. The workflow uses the SD1.5 checkpoint `v1-5-pruned-emaonly-fp16.safetensors`. Select a checkpoint that you have.
5. Click **Run**.

[![Three prompts from a file](../workflow/prompts-from-file.png)](../workflow/prompts-from-file.png)

* `Load Prompts From File (Inspire)` (`LoadPromptsFromFile //Inspire`) reads the three prompts of `fruit.txt` and returns them as a list.
* `Unzip Prompt (Inspire)` splits each prompt into `positive`, `negative` and `name`.
* The two `CLIP Text Encode (Prompt)` nodes, `KSampler`, `VAE Decode` and `Save Image` run once for each prompt. A list runs the next node once for each item: see [Lists and batches](../../ComfyUI-Impact-Pack/tutorial/lists.md#a-list-or-a-batch).
* `name` goes into `filename_prefix` of `Save Image`. The pictures are saved as `apple_00001_.png`, `banana_00001_.png` and `grapes_00001_.png` in the `output` folder.
* All three pictures use the same seed.

## The form of a prompt file

A prompt file holds one or more prompts. A prompt has up to three parts, and each part starts with its key.

* `positive:` starts the positive text, `negative:` the negative text and `name:` the name of the prompt.
* A line that holds only dashes, such as `---`, separates two prompts. One dash is enough. Spaces around the dashes and empty lines around the line do not matter.
* Each part can be left out. A missing `positive:` or `negative:` gives an empty text.
* A missing `name:` gives the name of the file as the `prompt_file` widget shows it, such as `fruit.txt` or `example/prompt1.txt`.
* The parts can come in any order.
* A text can run over several lines. The line breaks stay in the text.
* The keys can be in any letter case: `Positive:` and `POSITIVE:` work too.
* Spaces after the colon and at the end of a text are removed.
* A prompt must start with a key. A prompt that starts with any other line is skipped, and the log of ComfyUI shows `invalid prompt format`.
* There are no comment lines. A line that starts with `#` or `//` skips the prompt when it is the first line, and becomes part of the text in any other place.
* A key starts a new part wherever it stands, also in the middle of a line. `positive: a sign that says negative: no entry` gives the positive text `a sign that says` and the negative text `no entry`.
* When a prompt has the same key twice, the last one counts.
* Save the file as UTF-8. A byte order mark at the start of the file and Windows line ends work.
* The name of the file must end in `.txt`, in lower case.

This file shows the rules.

```text
positive: a red apple on a wooden table, photo
negative: blurry, text, watermark
name: apple
---
name: banana
positive: a yellow banana on a wooden table,
photo, soft light

-----

POSITIVE: a bunch of purple grapes on a wooden table, photo
```

Saved as `rules.txt`, it gives three prompts.

* `apple`: the positive text `a red apple on a wooden table, photo` and the negative text `blurry, text, watermark`.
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
* A file with five prompts gives these results.
  * `load_cap` 2, `start_index` 0: prompts 0 and 1, `remaining_count` 3.
  * `load_cap` 2, `start_index` 2: prompts 2 and 3, `remaining_count` 1.
  * `load_cap` 2, `start_index` 4: prompt 4, `remaining_count` 0.
  * `load_cap` 0, `start_index` -1: prompt 4.
* A `start_index` of 5 or more gives an empty list, and the next node fails. See [Other errors](#other-errors).

### Prompts typed in the workflow

`text_data_opt` takes a text in the form of a prompt file. The node then reads that text and not the file.

[![Prompts typed in the workflow](../workflow/prompts-from-text.png)](../workflow/prompts-from-text.png)

* `Text (Multiline)` of ComfyUI holds three prompts and goes into `text_data_opt`.
* `prompt_file` must still select a file that exists, but its text is not read. A prompt without `name:` gets the name of that file. The workflow selects `example/prompt1.txt`, the example that comes with the pack.
* The workflow needs no prompt file of your own. It saves `car_00001_.png`, `boat_00001_.png` and `house_00001_.png`.
* `Load Single Prompt From File (Inspire)` has `text_data_opt` too.

### Load Single Prompt From File

`Load Single Prompt From File (Inspire)` (`LoadSinglePromptFromFile //Inspire`) returns one prompt of a file.

[![One prompt of a file](../workflow/single-prompt-from-file.png)](../workflow/single-prompt-from-file.png)

* `index` 1 selects the second prompt of `fruit.txt`, the banana. The first prompt is 0.
* The picture is the second picture of the first workflow: the same prompt and the same seed give the same pixels.
* An `index` past the last prompt selects the last prompt.
* `index` counts every part between two separator lines. A separator line at the end of the file adds an empty part, so an `index` past the end then selects that empty part, and the node stops with an error.
* The node has no `reload`. It reads the file again only when a widget of the node changes.

### Load Prompts From Dir

`Load Prompts From Dir (Inspire)` (`LoadPromptsFromDir //Inspire`) reads all `.txt` files of a folder and returns their prompts as one list.

* `prompt_dir` lists the folders directly in the `prompts` folder, and in the folders of `inspire_prompts`.
* The node also reads the files in the subfolders of the selected folder. It reads the files in the order of their paths.
* A prompt without `name:` gets the full path of its file on your disk as its name. Give each prompt a `name:` line when the name goes into `filename_prefix`: `Save Image` does not take a full path. See [Other errors](#other-errors).
* With `reload` set to `if file changed`, the node reads the files at every run.
* `load_cap`, `start_index`, `count` and `remaining_count` work as in `Load Prompts From File (Inspire)`, over the prompts of all files. With `load_cap` 0, `remaining_count` is `False`.
* [List Bridge](../../ComfyUI-Impact-Pack/tutorial/lists.md#list-bridge) in the tutorial of the Impact Pack shows a workflow with this node.

## Unzip Prompt and Zip Prompt

* The loaders return a `ZIPPED_PROMPT`, which holds the three parts of a prompt.
* `Unzip Prompt (Inspire)` (`UnzipPrompt //Inspire`) returns the three parts as `positive`, `negative` and `name`.
* `Zip Prompt (Inspire)` (`ZipPrompt //Inspire`) puts a positive text, a negative text and the optional `name_opt` into one `ZIPPED_PROMPT`. Without `name_opt` the name is empty.
* `name` can go into `filename_prefix` of `Save Image`, as in the workflows above.
  * A name with a slash saves into a subfolder of `output`: `fruit/banana` gives `output/fruit/banana_00001_.png`.
  * The name of the file, the default, does the same: `example/prompt1.txt` gives `output/example/prompt1.txt_00001_.png`.

## A file with one prompt per line

A file that holds one prompt on each line has no prompt in the form.

```text
a red apple on a wooden table, photo
a yellow banana on a wooden table, photo
a bunch of purple grapes on a wooden table, photo
```

* **Run** stops at the loader. The page shows `Load Prompts From File (Inspire) failed`, and **View details** shows the message.
  ```text
  [Inspire Pack] LoadPromptsFromFile: no prompt was read from 'one-per-line.txt'. Write a prompt as `positive:<text>`, `negative:<text>` and `name:<text>`, separate prompts with a line of `---`, and save the file as UTF-8.
  ```
* Put `positive:` before each prompt and a line of `---` between them.
  ```text
  positive: a red apple on a wooden table, photo
  ---
  positive: a yellow banana on a wooden table, photo
  ---
  positive: a bunch of purple grapes on a wooden table, photo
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
