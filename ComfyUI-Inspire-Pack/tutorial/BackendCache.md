# Backend cache

The backend cache keeps data in the memory of the ComfyUI server, under a key that you choose. A workflow that runs later takes the data by its key, also when it is another workflow in another tab. Use it when you switch between workflows that need the same model, or when one workflow makes a picture, a latent or a model that another workflow works on, so that it is not loaded or made again.

## The smallest example: two workflows

1. Save the first picture below and drag it onto the canvas. It uses the SD1.5 checkpoint `epicrealism_naturalSinRC1VAE.safetensors`. Select a checkpoint that you have.
2. Click **Run**.
3. Open a new tab with **+** above the canvas, drag the second picture onto it, and click **Run**. Loading it into the same tab works too.

[![Workflow 1 caches its picture under the key bottle](../workflow/cache-workflow1.png)](../workflow/cache-workflow1.png)

* `Cache Backend Data (Inspire)` (`CacheBackendData //Inspire`) keeps the picture of `VAE Decode` under the key `bottle`, with the tag `image`.
* `Preview Image` shows the picture: a corked glass bottle with a glowing nebula inside, on a wooden desk at night. It is 512 x 768, sampled in 28 steps with `dpmpp_2m_sde` and `karras`.

[![Workflow 2 takes the picture of workflow 1 from the cache](../workflow/cache-workflow2.png)](../workflow/cache-workflow2.png)

* Workflow 2 has no checkpoint and no sampler. `Retrieve Backend Data (Inspire)` (`RetrieveBackendData //Inspire`) returns the picture under `bottle`, and `Preview Image` shows the bottle of workflow 1.
* `Is Cached (Inspire)` (`IsCached //Inspire`) returns `True` for `bottle` and `False` for `jar`.
* Nothing cached `jar`, so `Retrieve Backend Data (Inspire)` returns `None` for it. The log of ComfyUI shows `[RetrieveBackendData] 'jar' is unregistered key.`
* `Show Cached Info (Inspire)` lists the keys in the cache: `bottle: image`.

### When the key is not there

Run workflow 2 before workflow 1, or after ComfyUI started again, and `bottle` is not in the cache.

* `Retrieve Backend Data (Inspire)` returns `None`, and the node that needs a picture stops. The page shows `Preview Image: bottle, the picture of workflow 1 failed`, and **View details** shows `'NoneType' object is not subscriptable`.
* The cache lives in the memory of the server. It is empty after ComfyUI starts, and a workflow file does not hold it.
* Run workflow 1, then workflow 2 again. `Retrieve Backend Data (Inspire)` runs again and returns the picture of workflow 1.

## Keys and data

* The cache belongs to the server, not to a workflow. Every workflow and every tab that uses the server reads and writes the same keys.
* A key holds data of any type: a picture, a latent, a model, a text or a pipe.
* Caching under a key that holds data replaces that data.
* Data stays until a node or a button removes it, until its tag is full, or until ComfyUI stops. See [Tags and their sizes](#tags-and-their-sizes).
* In one workflow, only a link decides which of two nodes runs first. A `Retrieve Backend Data (Inspire)` that is not linked to the `Cache Backend Data (Inspire)` of its key can run before it, and returns `None` or the old data. Read a key in another workflow, or link the nodes as in [Removing data](#removing-data).

### Cache Backend Data

`Cache Backend Data (Inspire)` keeps `data` under `key`.

* `key` is a text. `tag` is a short word that says what the data is, such as `image` or `ckpt`. The tag also decides how many keys of its kind the cache keeps: see [Tags and their sizes](#tags-and-their-sizes).
* `data opt` passes `data` on, so the node can sit between two nodes. The node runs also when nothing is connected to `data opt`.
* `*` is not a key. With `key` `*`, the node caches nothing, passes `None` on, and the log shows `[Inspire Pack] CacheBackendData: '*' is reserved key. Cannot use that key`.
* Given a list, the node runs once for each item and keeps only the last item. Use [Cache Backend Data List](#lists) for a list.
* ComfyUI can take the result of the last run in place of running the node. A text was cached under `pear`, **Remove Key** removed `pear`, and the same workflow ran again at once: the node did not run, and `pear` stayed out of the cache.

[![Cache Backend Data with the key subject and with the key *](../workflow/cache-backend-data.png)](../workflow/cache-backend-data.png)

* `the data` holds the text `a red apple on a wooden table`.
* The upper `Cache Backend Data (Inspire)` keeps the text under `subject`, with the tag `text`. Its `data opt` passes the text on to the preview.
* The lower one has the key `*`. It caches nothing, and its `data opt` gives `None`.
* After **Run** and **Refresh**, `Show Cached Info (Inspire)` lists `subject: text`. The tag `text` gets the size 20.
* The workflows of [Retrieve Backend Data](#retrieve-backend-data) and [Is Cached](#is-cached) read `subject`. Run this one first.

### Retrieve Backend Data

`Retrieve Backend Data (Inspire)` returns the data under `key`.

* A key that is not there gives `None`, with `[RetrieveBackendData] '<key>' is unregistered key.` in the log.
* The output is a list. Data that `Cache Backend Data (Inspire)` cached comes as a list of one item, and works as a single value. A list that `Cache Backend Data List (Inspire)` cached comes as that list, and the next node runs once for each item.
* ComfyUI runs the node again when its key was cached or left the cache since the last run. A workflow read the text `a green pear` under `pear`, **Remove Key** removed `pear`, and the same workflow ran again: `Retrieve Backend Data (Inspire)` returned `None`, and `Is Cached (Inspire)` showed `False`.

[![Retrieve Backend Data reads subject and jar](../workflow/cache-retrieve.png)](../workflow/cache-retrieve.png)

* Run it after the workflow of [Cache Backend Data](#cache-backend-data), while `subject` is in the cache.
* The upper `Retrieve Backend Data (Inspire)` returns the text under `subject`. `Format Text` of ComfyUI puts it into a prompt: `photo of a red apple on a wooden table, soft window light`. The list of one item works as a single text.
* Nothing cached `jar`, so the lower `Retrieve Backend Data (Inspire)` returns `None`.

### Is Cached

`Is Cached (Inspire)` returns `True` when `key` is in the cache, and `False` when it is not.

* It checks the cache each time the workflow runs, also after a key was removed without a run.
* It takes text keys only. A number key is not found: see [Number keys](#number-keys).

[![Is Cached for subject and for jar](../workflow/cache-is-cached.png)](../workflow/cache-is-cached.png)

* Run it after the workflow of [Cache Backend Data](#cache-backend-data).
* `subject` is in the cache: `True`. Nothing cached `jar`: `False`.

## Show Cached Info

`Show Cached Info (Inspire)` (`ShowCachedInfo //Inspire`) shows what the cache holds, and changes it with four buttons.

The box lists the text keys, the number keys and the size of each tag, in this form.

```text
---- [String Key Caches] ----
bottle: image

---- [Number Key Caches] ----

---- [TagCache Settings] ----
ckpt: 5
latent: 100
image: 100
```

* Each key line is `key: tag`. A key cached with an empty tag shows `N/A(tag)`.
* The settings list the sizes of `cache_settings.json`, then the size of each other tag in use, such as `list: 20`.
* The box fills when the node is placed or loaded, when the node runs, and when you click **Refresh**. The text that a workflow file holds is replaced.
* **Refresh** shows the cache as it is now.
* **Remove Key** removes the key typed into `key`, and empties `key`. Digits remove the number key of those digits when no text key of the same digits is cached: with both cached, the first click removes the text key and the second the number key. A key that is not in the cache writes `[Inspire Pack] ShowCachedInfo: invalid data key <key>` into the log.
* **Save Settings** sends the box to the server. The lines after `---- [TagCache Settings] ----` become the sizes of the tags. Each of those lines must be `tag: number`. Empty lines are skipped.
* **Clear** removes every key of the cache. The sizes stay.
* The node returns nothing. Its run only fills the box.

### Tags and their sizes

Each tag has a store of its own with a size. When a store is full, the next key of that tag pushes out the key that was read or written longest ago.

* The sizes come from `cache_settings.json` in the folder of the pack: `ckpt` 5, `latent` 100 and `image` 100.
* A tag that the file does not list gets 5 when its name holds `ckpt`, 100 when it is `latent` or `image`, and 20 otherwise.
* Edit `cache_settings.json` and start ComfyUI again to change the sizes for good. **Save Settings** changes them until ComfyUI stops.

[![A tag of size 2 keeps two of three keys](../workflow/cache-tags.png)](../workflow/cache-tags.png)

* Before **Run**, the line `fruit: 2` was typed at the end of the box and **Save Settings** clicked.
* The three `Cache Backend Data (Inspire)` nodes cache the same text under `red`, `green` and `yellow`, with the tag `fruit`. Each passes the text on to the next, so they run in this order.
* The third key pushes `red` out. After the run, **Refresh** lists `green` and `yellow`.
* `Show Cached Info (Inspire)` ran before the three cache nodes, so after the run its box still showed no key. Click **Refresh** after a run that changes the cache.

## Removing data

`Remove Backend Data (Inspire)` (`RemoveBackendData //Inspire`) removes `key` from the cache when it runs.

* `*` removes every key, of every workflow. The sizes set with **Save Settings** stay.
* A key that is not there writes `[Inspire Pack] RemoveBackendData: invalid data key <key>` into the log. The run goes on.
* `signal_opt` takes any value and passes it on as `signal` after the removal. Link it to make the removal wait for a node, and link `signal` to make other nodes wait for the removal.
* Removal takes the data out of the cache. A model stays in memory while another node or ComfyUI still holds it.

[![Remove Backend Data, then Is Cached and Retrieve Backend Data](../workflow/cache-remove.png)](../workflow/cache-remove.png)

* Run it after workflow 1, while `bottle` is in the cache.
* `the key` holds `bottle` and goes into `key` and `signal_opt` of `Remove Backend Data (Inspire)`.
* `signal` passes `bottle` on to `Is Cached (Inspire)` and `Retrieve Backend Data (Inspire)`, so they run after the removal: `False` and `None`.

**Remove Key** and **Clear** of [Show Cached Info](#show-cached-info) do the same without a run.

## Cache Bridge

`Cache Bridge (Inspire)` (`CacheBridge //Inspire`) sits on a link, keeps the data that passes through it under `key`, and on later runs gives that data out without running the nodes before it. Use it to hold the result of a slow part of a workflow, such as a sampled picture, while you work on the nodes after it.

* `key` and `tag` are those of [Cache Backend Data](#cache-backend-data). The data is an entry of the backend cache, so `Show Cached Info (Inspire)`, `Retrieve Backend Data (Inspire)` and `Remove Backend Data (Inspire)` see it as any other.
* `data` is the input. The output `data` gives what is cached under `key`.
* The first run with a key that is not in the cache takes the input: the nodes before the bridge run, and their result is cached and passed on.
* After that, a run gives the cached data, and the nodes before the bridge do not run, also when their widgets changed. A new seed there changes nothing.
* `trigger` asks for the input again. A flip in either direction is the trigger: neither position means "refresh", only the change counts, and nothing has to be set back. The run after a flip runs the nodes before the bridge, replaces the cached data with their result and passes it on.
* The triggered run takes what the nodes before the bridge make on that run. When nothing there changed since their last run, ComfyUI gives their last result again.
* While the bridge gives the cached data, you can mute the nodes before it (Ctrl+M) or unlink `data`. Mute at least the node that is linked to `data`. With only an earlier node muted, the node at `data` misses an input, and ComfyUI refuses the prompt with `Required input is missing`.
* With nothing cached under `key` and `data` unlinked or muted, the run stops at the bridge with ``[CacheBridge] Nothing is cached under '<key>'. Connect `data` to a node that is not muted and run again.``
* A list is kept as a whole.
* The cache lives in the memory of the server. After ComfyUI starts again, the first run takes the input again.

[![Five runs: the picture is kept, a flip of trigger takes a new one, and the node at data is muted](../video/cache-bridge.gif)](../video/cache-bridge.mp4)

The video runs the workflow below five times. The `seed` of `KSampler` is on `randomize` there, so it changes after every **Run**.

1. The first **Run** samples a lighthouse, and the bridge keeps the picture under `lighthouse`.
2. The second **Run** has another seed. The bridge gives the kept picture, and the sampler does not run: the run ends at once.
3. A click on `trigger`, then **Run**: the sampler runs, and the bridge keeps and gives the new picture.
4. **Run** without another flip gives that picture again.
5. `VAE Decode`, the node at `data`, is muted. **Run** still gives the kept picture.

Click the picture for the video file.

[![A sampler, Cache Bridge and a preview after the first run](../workflow/cache-bridge.png)](../workflow/cache-bridge.png)

* `KSampler` samples a lighthouse on a cliff at 768 x 512 with `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`, and `VAE Decode` gives the picture to `data` of `Cache Bridge (Inspire)`.
* The bridge has the key `lighthouse` and the tag `image`. Nothing was cached under that key, so this run took the picture and passed it on to the preview.

[![The same workflow with every node before the bridge muted](../workflow/cache-bridge-muted.png)](../workflow/cache-bridge-muted.png)

* The checkpoint, the prompts, the latent, the sampler and `VAE Decode` are muted. The prompt of this run holds only the bridge and the preview.
* The preview shows the picture of the run above, pixel for pixel. No checkpoint is loaded for it.
* Run the first workflow before this one: after a start of ComfyUI, the key is not in the cache.


## Lists

`Cache Backend Data List (Inspire)` (`CacheBackendDataList //Inspire`) and `Cache Backend Data List [NumberKey] (Inspire)` (`CacheBackendDataNumberKeyList //Inspire`) keep a whole list under one key.

* They take the list in one run. `data opt` passes the list on.
* `Retrieve Backend Data (Inspire)` returns the list, and the next node runs once for each item.
* `Cache Backend Data (Inspire)` is not for lists: it runs once for each item, and the key keeps the last item.
* `*` is not a key of a list form either. The node caches nothing with it, passes `None` on, and the log shows `[Inspire Pack] CacheBackendDataList: '*' is reserved key. Cannot use that key`.

The two workflows below cache lists and number keys, and read them back. Run the first, then the second. They need no model.

[![Lists and number keys go into the cache](../workflow/cache-lists1.png)](../workflow/cache-lists1.png)

* `Float Range (Inspire)` makes the list `0.25`, `0.5`, `0.75`.
* `Cache Backend Data List (Inspire)` keeps the list under `range`, and `Cache Backend Data List [NumberKey] (Inspire)` under the number `8`.
* `Cache Backend Data (Inspire)` gets the same list under `range item`.
* `Cache Backend Data [NumberKey] (Inspire)` keeps the text `a blue boat on a lake` under the number `7`.

[![Lists and number keys come out of the cache](../workflow/cache-lists2.png)](../workflow/cache-lists2.png)

* `range` and the number `8` return the whole list.
* `range item` returns only `0.75`, the last item of the list.
* The number `7` returns the text. The text `7` is another key: `Retrieve Backend Data (Inspire)` returns `None`, and `Is Cached (Inspire)` returns `False`.
* `Show Cached Info (Inspire)` lists `range` and `range item` under the text keys, and `7` and `8` under the number keys.

## Number keys

`Cache Backend Data [NumberKey] (Inspire)` (`CacheBackendDataNumberKey //Inspire`), `Retrieve Backend Data [NumberKey] (Inspire)` (`RetrieveBackendDataNumberKey //Inspire`) and `Remove Backend Data [NumberKey] (Inspire)` (`RemoveBackendDataNumberKey //Inspire`) take a number as the key, from 0 to 18446744073709551615. Use them when a workflow counts its keys, such as the number of a loop.

* They work as the nodes with a text key. The workflows below and those in [Lists](#lists) use them.
* A number key and a text of the same digits are two keys.
* `Is Cached (Inspire)` takes text keys only, so it does not find a number key.
* **Remove Key** of `Show Cached Info (Inspire)` removes a number key typed as its digits. A text key of the same digits goes first.
* `Remove Backend Data [NumberKey] (Inspire)` has no `*`.

The two workflows below cache three texts under the numbers 1, 2 and 3, then read and remove them by number. Run the first, then the second. They need no model.

[![List Counter numbers three texts, and each text is cached under its number](../workflow/cache-number-keys1.png)](../workflow/cache-number-keys1.png)

* `Create List` of ComfyUI makes a list of three texts: `a red apple`, `a yellow banana` and `purple grapes`.
* [List Counter (Inspire)](Lists.md#list-counter) numbers the items 1, 2 and 3, from `base_value` 1. The preview on its right shows the numbers.
* `Cache Backend Data [NumberKey] (Inspire)` takes the list as `data` and the numbers as `key`. It runs once for each item and keeps each text under its number.
* After **Run** and **Refresh**, `Show Cached Info (Inspire)` lists `1: text`, `2: text` and `3: text` under the number keys.

[![Number keys read back and removed](../workflow/cache-number-keys2.png)](../workflow/cache-number-keys2.png)

* `Retrieve Backend Data [NumberKey] (Inspire)` with `key` 2 returns `a yellow banana`.
* `Retrieve Backend Data (Inspire)` with the text `2` returns `None`, and `Is Cached (Inspire)` with `2` returns `False`: the text `2` is another key.
* `the number key` holds 3 and goes into `key` and `signal_opt` of `Remove Backend Data [NumberKey] (Inspire)`. `signal` passes 3 on to the `Retrieve Backend Data [NumberKey] (Inspire)` on the right, so it runs after the removal and returns `None`.
* After **Run** and **Refresh**, `Show Cached Info (Inspire)` lists `1: text` and `2: text`.

## Shared loaders

These loaders keep what they load in the cache. A loader of another workflow with the same key takes the model from the cache and does not read the file again.

They share two options.

* `key_opt` is the key. When it is empty, the loader makes a key from the names of its files. The `cache key` output returns the key, for `Remove Backend Data (Inspire)`.
* `mode` decides when the loader reads its file.
  * `Auto`: when the key is in the cache, the loader returns what the key holds, also when that is another model than its file. Otherwise it reads the file and caches it under the key.
  * `Override Cache`: the loader reads its file when it runs, and replaces what the key holds.
  * `Read Only`: the loader only reads the cache. It returns what the key holds, reads no file and caches nothing.
    * `key_opt` must not be empty. An empty `key_opt` stops the run with `[CheckpointLoaderSimpleShared] key_opt cannot be omit if mode is 'Read Only'`.
    * When the loader runs and the key is not in the cache, the run stops with `[CheckpointLoaderSimpleShared] Nothing is cached under '<key>', and mode 'Read Only' loads no checkpoint. Run the workflow that caches it, or set mode to 'Auto'.` The other two loaders say `loads no diffusion model` and `loads no text encoder`.
    * A key that newer keys of its tag pushed out is not in the cache either: see [Tags and their sizes](#tags-and-their-sizes).
    * In one workflow with an `Auto` and a `Read Only` loader of a key that is not cached yet, the `Read Only` loader can run first, and then the run stops. Cache the key in another workflow, or set both loaders to `Auto`.
* When the loader takes the model from the cache, the log shows a line such as `[Inspire Pack] CheckpointLoaderSimpleShared: Cached ckpt 'main model' is loaded. (Loading skip)`.

### Shared Checkpoint Loader

`Shared Checkpoint Loader (Inspire)` (`CheckpointLoaderSimpleShared //Inspire`) loads a checkpoint as `Load Checkpoint` does, and returns `model`, `clip`, `vae` and `cache key`.

* With `key_opt` empty, the key is `ckpt_name`. Two workflows that load the same file with this loader share it without a `key_opt`.
* The tag is `ckpt`, so the cache keeps five checkpoints by default.

The two workflows below use two SD1.5 checkpoints with a different look: `epicrealism_naturalSinRC1VAE.safetensors`, made for photographs, and `dreamshaper_7.safetensors`, whose pictures look painted. Select two SD1.5 checkpoints that you have. Run the first, then the second.

[![A Shared Checkpoint Loader caches epiCRealism under main model](../workflow/cache-shared-checkpoint1.png)](../workflow/cache-shared-checkpoint1.png)

* `Shared Checkpoint Loader (Inspire)` reads `epicrealism_naturalSinRC1VAE.safetensors` and caches it under `main model`, with `mode` `Auto`.
* The preview shows its picture: a photo of a young woman with a red scarf, reading a book by a cafe window.
* `cache key` returns `main model`.

[![A second workflow takes the model under main model](../workflow/cache-shared-checkpoint2.png)](../workflow/cache-shared-checkpoint2.png)

* `Shared Checkpoint Loader (Inspire)` names `dreamshaper_7.safetensors`, with `key_opt` `main model` and `mode` `Read Only`. It returns the epiCRealism of the first workflow and does not read its file: the upper picture is the photo of the first workflow.
* `Load Checkpoint` reads `dreamshaper_7.safetensors`. With the same prompt and seed, the lower picture shows what that model makes: the same scene with a painted look, darker hair and a softer face.
* Run the second workflow alone, after ComfyUI started, and `main model` is not in the cache. The run then stops at `Shared Checkpoint Loader (Inspire)` with the message for a key that is not in the cache. Run the first workflow, then this one.
* Set `mode` to `Override Cache` in the second workflow, and the loader reads `dreamshaper_7.safetensors` and puts it under `main model`. Both pictures are then the dreamshaper_7 picture, and the first workflow, run again, gets dreamshaper_7 from `main model` too.

### Shared Diffusion Model Loader and Shared Text Encoder Loader

`Shared Diffusion Model Loader (Inspire)` (`LoadDiffusionModelShared //Inspire`) loads a diffusion model as `Load Diffusion Model` does, and returns `model` and `cache key`.

* `weight_dtype` has the choices of `Load Diffusion Model`: `default`, `fp8_e4m3fn`, `fp8_e4m3fn_fast` and `fp8_e5m2`.
* With `key_opt` empty, the key is the file name and `weight_dtype`, such as `FLUX1/flux1-dev-fp8.safetensors_default`. The same file with two `weight_dtype` gives two keys.

`Shared Text Encoder Loader (Inspire)` (`LoadTextEncoderShared //Inspire`) loads one, two or three text encoders, as `Load CLIP`, `DualCLIPLoader` and `TripleCLIPLoader` do, and returns `clip` and `cache key`.

* `model_name1` is always used. Set `model_name2` and `model_name3` to `None` for one file.
* `type` lists the types of `Load CLIP` and of `DualCLIPLoader` of your ComfyUI, so a type that ComfyUI adds shows up here too. The type must fit the number of files:
  * one file: a type of `Load CLIP`, such as `stable_diffusion`, `sd3`, `lumina2`, `qwen_image` or `flux2`.
  * two files: a type of `DualCLIPLoader`, such as `sdxl`, `sd3`, `flux`, `hunyuan_video` or `hidream`.
  * three files: `sd3`.
  * A type that does not fit stops the run with an error that names the types for that number of files, such as ``[LoadTextEncoderShared] The type `flux` does not take one text encoder. Types for one text encoder: stable_diffusion, stable_cascade, sd3, ...`` for one file with `flux`.
  * The same file twice stops the run with `You have selected the same model for both.`
* `device` is `default` or `cpu`, as in `Load CLIP`.
* With `key_opt` empty, the key is the three file names, `type` and `device`, with `None` for an unused file, such as `clip_l.safetensors_None_None_stable_diffusion_default`.

`Shared Diffusion Model Loader (Inspire)` caches under the tag `diffusion`, and `Shared Text Encoder Loader (Inspire)` under the tag `clip`. Each tag keeps 20 keys by default.

[![FLUX.1 dev through the two shared loaders](../workflow/cache-shared-flux.png)](../workflow/cache-shared-flux.png)

* The workflow needs `flux1-dev-fp8.safetensors` in `models/diffusion_models`, `clip_l.safetensors` and `t5xxl_fp8_e4m3fn.safetensors` in `models/text_encoders`, and `ae.safetensors` in `models/vae`. Select the files that you have.
* `Shared Diffusion Model Loader (Inspire)` caches the model under `FLUX1/flux1-dev-fp8.safetensors_default`.
* `Shared Text Encoder Loader (Inspire)` loads the two text encoders with `type` `flux`, and caches them under `clip_l.safetensors_t5xxl_fp8_e4m3fn.safetensors_None_flux_default`.
* Another workflow with the same two loaders and the same files takes both from the cache.
* After **Refresh**, `Show Cached Info (Inspire)` lists the key of the model with the tag `diffusion` and the key of the text encoders with the tag `clip`.

[![Qwen-Image through the two shared loaders, with the type qwen_image](../workflow/cache-shared-qwen-image.png)](../workflow/cache-shared-qwen-image.png)

* The workflow needs `qwen_image_2512_fp8_e4m3fn.safetensors` in `models/diffusion_models`, `qwen_2.5_vl_7b_fp8_scaled.safetensors` in `models/text_encoders`, and `qwen_image_vae.safetensors` in `models/vae`. Select the files that you have.
* `Shared Text Encoder Loader (Inspire)` loads the one text encoder of Qwen-Image with `type` `qwen_image`, and caches it under `qwen_2.5_vl_7b_fp8_scaled.safetensors_None_None_qwen_image_default`.
* `Shared Diffusion Model Loader (Inspire)` caches the model under `qwen_image_2512_fp8_e4m3fn.safetensors_default`. `ModelSamplingAuraFlow` with `shift` 3.1 takes its `model` as it takes the model of `Load Diffusion Model`.
* The sampler makes a picture of 1328 x 1328 in 30 steps at `cfg` 4. The preview shows a small bookshop on a rainy evening: the hand-painted wooden sign above the door and the windows reads `Inspire Books`, the windows glow with warm light over stacks of books, and the wet cobblestone street reflects the lights.

### Stable Cascade Checkpoint Loader

`Stable Cascade Checkpoint Loader (Inspire)` (`StableCascade_CheckpointLoader //Inspire`) loads the stage B and the stage C checkpoints of Stable Cascade in one node.

* `stage_b` is loaded as `Load Checkpoint` does, and `stage_c` as `unCLIPCheckpointLoader` does. The node does not check that the files are Stable Cascade checkpoints.
* By default `stage_b` and `stage_c` select the first file whose name holds `cascade` and `stage_b` or `stage_c`.
* It returns `b_model`, `b_vae`, `c_model`, `c_vae`, `c_clip_vision`, `clip`, `key_b` and `key_c`. `clip` comes from the `stage_b` file.
* `cache_mode` decides what goes into the cache: `none`, `stage_b`, `stage_c` or `all`. A stage that is not cached is read from its file each time the node runs.
* `key_opt_b` and `key_opt_c` are the keys. Empty, they are the file names.
* The node has no `mode`. A key that is in the cache is used, as with `Auto`.
* The tags are `ckpt` for stage B and `unclip_ckpt` for stage C. Both names hold `ckpt`, so each keeps five keys by default.

[![Stable Cascade with both stages in the cache](../workflow/cache-stable-cascade.png)](../workflow/cache-stable-cascade.png)

* The workflow needs `stable_cascade_stage_b.safetensors` and `stable_cascade_stage_c.safetensors` in `models/checkpoints`.
* `cache_mode` `all` keeps both stages in the cache. `key_b` and `key_c` return the file names, the keys for an empty `key_opt_b` and `key_opt_c`.
* `KSampler: stage C` samples with `c_model` and the two prompts, encoded with `clip`. `StableCascade_StageB_Conditioning` passes its result on to `KSampler: stage B`, which samples with `b_model`. `VAE Decode` decodes with `b_vae`.
* The workflow has no `Show Cached Info (Inspire)`. One placed in another workflow, after **Refresh**, lists the two keys of this run as `stable_cascade_stage_b.safetensors: ckpt` and `stable_cascade_stage_c.safetensors: unclip_ckpt`.

## Other nodes that use the cache

* [Make Basic Pipe (Inspire)](Prompts.md#make-basic-pipe) loads its checkpoint through `Shared Checkpoint Loader (Inspire)`, in `Auto`, with its `ckpt_key_opt` as `key_opt`.
* `cache_mode` of the [model helpers](RegionalAdapters.md#the-kinds-of-adapters) `IPAdapter Model Helper (Inspire)`, `PuLID Model Helper (Inspire)`, `InstantID Model Helper (Inspire)` and `Redux Model Helper (Inspire)` keeps their CLIP vision model, EVA-CLIP or face analysis in the cache. `Show Cached Info (Inspire)` lists those keys, and `Remove Backend Data (Inspire)` removes them.
