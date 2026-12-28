# Regional adapters

`Regional Adapter (Inspire)` gives one region of the picture the look or the face of a reference picture. A model helper loads the models of one kind of adapter into a pipe, `Regional Adapter (Inspire)` makes an entry of a reference picture and a mask with that pipe, and `Apply Regional Adapters (Inspire)` puts all entries into the model and the prompt before the sampler. Use them when two people, or a person and the background, should each follow a picture of their own.

## The smallest example

The left half of the picture gets the look of one reference picture, with IPAdapter Plus on SD1.5.

1. Install the node pack [ComfyUI IPAdapter Plus](https://github.com/cubiq/ComfyUI_IPAdapter_plus).
2. Put `ip-adapter-plus_sd15.safetensors` into `models/ipadapter` and `CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors` into `models/clip_vision`. These are the files of the preset `SD1.5 Plus`. ComfyUI-Manager can download them.
3. Save the picture below and drag it onto the canvas. The workflow uses the SD1.5 checkpoint `epicrealism_naturalSinRC1VAE.safetensors`. Select a checkpoint that you have.
4. Click **Run**.

[![One region gets the look of the reference](../workflow/regional-adapter.png)](../workflow/regional-adapter.png)

* `Load Image (Inspire)` holds the reference picture in the workflow, so the workflow needs no input file. The references on this page are invented people and places, sampled with SDXL.
* `IPAdapter Model Helper (Inspire)` loads the files of the preset `SD1.5 Plus` and returns them as an `IPADAPTER_PIPE`.
* Two `Create Solid Mask` and a `Combine Masks`, titled `The left half`, draw the left half of the 768 x 512 picture as a mask. `Preview Mask` shows it.
* `Regional Adapter (Inspire)` makes an entry of the pipe, the reference and the mask, with `weight` 0.8.
* `Apply Regional Adapters (Inspire)` applies the entry to the `MODEL` output of the helper. The lower `KSampler` samples with the model it returns.
* The upper `KSampler` samples the same prompt and seed with the plain model. Both sample 768 x 512 in 28 steps with `dpmpp_2m_sde` and `karras` at cfg 5.5.
* The prompt asks for two people on a city street at golden hour. Without the adapter the seed gives two young women. With it, the woman on the left is an old woman with the short silver hair, the round red glasses and the grey raincoat with the yellow lining of the reference. The woman on the right, outside the mask, does not take that look.
* The reference also brings some of its framing: the woman on the left comes close to the camera, as the face fills the reference.
* To use a picture of your own, pick it in `image` of `Load Image (Inspire)`.

## Regional Adapter

`Regional Adapter (Inspire)` (`RegionalAdapter //Inspire`) makes one `REGIONAL_ADAPTER` entry: a reference picture, a region and the pipe of one kind of adapter.

* `adapter_pipe` takes the pipe of any model helper: `IPADAPTER_PIPE`, `PULID_PIPE`, `INSTANTID_PIPE` or `REDUX_PIPE`, directly or through the options node of its kind.
* `image` is the reference picture.
  * Without `image` the run stops in the node. The kind in the brackets follows the pipe.
    ```text
    [Inspire Pack] Regional Adapter (IPAdapter Plus): link `image`, the reference picture.
    ```
  * An IPAdapter pipe that holds `embeds` of `IPAdapter Pipe Options (Inspire)` does not read `image`.
* `mask` is the region. Without `mask` the entry covers the whole picture.
* `weight` goes from -1 to 5. The default is 1.0. The tooltip of the widget gives the values that suit each kind:
  * IPAdapter Plus 0.7, InstantID 0.8, IPAdapter SD3.5 0.5.
  * IPAdapter FLUX with the InstantX file 1.0, with `end_at` 0.7.
  * IPAdapter FLUX with an XLabs file 0.6 at cfg 1, or 0.92 at cfg 3.5 with an empty negative prompt.
* `start_at` and `end_at` are the part of the sampling in which the entry acts, from 0.0 (the first step) to 1.0 (the last).
* The node returns `REGIONAL_ADAPTER`. It loads nothing and samples nothing: the entry acts in `Apply Regional Adapters (Inspire)`.
* Entries of different kinds go into one `Apply Regional Adapters (Inspire)`.

### Two regions with two references

[![Two regions, each with its own reference](../workflow/regional-adapter-two-regions.png)](../workflow/regional-adapter-two-regions.png)

* A second `Combine Masks`, titled `The right half`, puts the half mask at `x` 384: the right half.
* Each `Regional Adapter (Inspire)` takes the same pipe, its own reference and its own half, at `weight` 0.8.
* `Apply Regional Adapters (Inspire)` applies both entries. Its input `regional_adapter2` appeared when `regional_adapter1` was linked.
* The prompt is that of the first example. The seed is 4.
* Without the adapters the seed gives two young women. With them, the person on the left is an older woman with greying hair, the red glasses and the yellow-lined raincoat of her reference, and the person on the right a young man with the red beard, the green beanie and the green sweater of his reference.

## Regional Adapter By Color Mask

`Regional Adapter By Color Mask (Inspire)` (`RegionalAdapterColorMask //Inspire`) is `Regional Adapter (Inspire)` with a colour map in place of `mask`.

* `color_mask` is the colour map, a picture.
* `mask_color` is the colour of the region: a hex code such as `#FF0000`, a colour name such as `red`, or a decimal number such as `16711680`. The default is `#FFFFFF`.
* The region is every pixel of exactly that colour. Draw the map with flat colours and save it as PNG: JPEG changes the colours at the edges.
* The node returns the entry and `MASK`, the region it found. Link `MASK` to `Preview Mask` to check the region.
* A `mask_color` that is not a colour stops the run with `[ERROR] Invalid mask_color value. mask_color should be a color value for RGB`.

### Regions by a colour map

[![Three colours of a colour map, each with its own reference](../workflow/regional-ipadapter.png)](../workflow/regional-ipadapter.png)

* The checkpoint is the SDXL fine-tune `MOHAWK_v20BackedVAE.safetensors`. The `KSampler` samples 1152 x 768 in 30 steps with `dpmpp_3m_sde_gpu` and `karras` at cfg 2.5. The prompt is `a photograph of two women, night, smile`.
* `IPAdapter Model Helper (Inspire)` loads the preset `SDXL`: `ip-adapter_sdxl` in `models/ipadapter` and `CLIP-ViT-bigG-14-laion2B-39B-b160k` in `models/clip_vision`.
* `Load Image (Inspire)` holds a colour map of 1152 x 768: a red and a green figure on blue.
* Three `Regional Adapter By Color Mask (Inspire)` take the same map, each with a reference of its own:
  * `#FF0000`: the woman with the long blue hair and the pink t-shirt, photographed at night, at `weight` 0.9, through `IPAdapter Pipe Options (Inspire)` with `weight_type` `ease in-out`.
  * `#00FF00`: the woman with the black bob and the red leather jacket, photographed at night, at `weight` 0.9, with the plain pipe (`linear`).
  * `#0000FF`, the rest of the picture: a bay at dusk seen from a hill, at `weight` 0.7, through `IPAdapter Pipe Options (Inspire)` with `weight_type` `style transfer`.
* The `MASK` output of each entry goes to a `Preview Mask`, which shows the region of its colour.
* `Apply Regional Adapters (Inspire)` applies the three entries to the model of the checkpoint. The `KSampler` samples with its three outputs.
* The result: a woman with long blue hair and a woman in a red leather jacket smile in front of a bay with a lit city at night.
* The preset `SDXL` takes the main colours of a reference more than its details. Here the pink t-shirt comes out light blue, the colour of her hair, and the bob comes out as long hair. In the six seeds we tried, the blue hair came through in three and the red leather jacket in three. The preset `SDXL Plus ViT-H` keeps more of each reference: with it, both women at `weight` 0.8 and `linear`, and dusk photos of the same two looks, the blue hair, the pink t-shirt and the red leather jacket came through in all twenty pictures we sampled.
* Take references whose light fits the scene. With studio portraits on a plain wall, the people of a colour map look cut out and pasted onto the background.
* Draw a map with flat colours in any paint program and save it as PNG. The region of a colour is every pixel of exactly that colour.

## Apply Regional Adapters

`Apply Regional Adapters (Inspire)` (`ApplyRegionalAdapters //Inspire`) applies all entries: to the model, to the prompts, or to both, as each kind needs it.

* `model` takes the model you sample with. With a FaceID preset of `IPAdapter Model Helper (Inspire)`, link the `MODEL` output of the helper, which holds the FaceID LoRA.
* `regional_adapter1` takes the first entry. When you link it, `regional_adapter2` appears, and so on. The entries act in the order of the inputs.
  * It takes the entries of `Regional Adapter (Inspire)` and its `By Color Mask` form, and LoRA entries, which give a region a prompt and LoRAs of its own. `Regional Wildcard Encode (Inspire)` and `Regional LoRA Block Weight (Inspire)` make those: see [Regional LoRA](RegionalLoRA.md). [IPAdapter and LoRA regions together](RegionalLoRA.md#ipadapter-and-lora-regions-together) has the workflows that mix them with reference regions.
* `positive` and `negative` are optional. An InstantID entry and a LoRA entry need both, and a Redux entry needs `positive`: these change the prompt. With `adapter_scope` `region`, an adapter with a mask needs both too. Without them such an entry stops the run.
  ```text
  [Inspire Pack] Apply Regional Adapters: regional_adapter1 needs `positive` and `negative` linked, because it changes the prompt.
  [Inspire Pack] Apply Regional Adapters: regional_adapter1 needs `positive` linked, because it changes the prompt.
  [Inspire Pack] Apply Regional Adapters: regional_adapter1 needs `positive` and `negative` linked, because with `adapter_scope` region the prompts carry its adapter.
  ```
* A Redux entry leaves `negative` as it came in, and the input may stay unlinked.
* `adapter_scope` sets the model calls in which an adapter with a mask runs. See [adapter_scope](#adapter_scope).
* The node returns `MODEL`, `positive` and `negative`. Sample with all three.
  * With `adapter_scope` `model`, IPAdapter Plus, PuLID and the IP-Adapters for FLUX.1 and SD3.5 change only the model. When all entries are of these kinds, `positive` and `negative` come out as they went in.
  * A Redux entry adds the tokens of its reference to the positive prompt.
  * An InstantID entry gives its region a copy of the prompt with the InstantID ControlNet.
  * A LoRA entry gives its region the prompt of its own text and a copy of `negative`, both with the LoRAs of the region. The `MODEL` output stays without these LoRAs. A Redux entry on the same node adds its tokens to the prompt of that region too.
  * With `adapter_scope` `region`, an adapter with a mask gives its region a copy of both prompts that carries the adapter.
  * The part of the picture that no such region covers keeps the plain prompt.

### adapter_scope

In each step, the region of a LoRA entry has a model call of its own, and so has the region of an adapter with a mask when `adapter_scope` is `region`. The widget decides whether an adapter also runs in the calls of the other regions.

* `model`, the default: an adapter with a mask runs in the model calls of all regions, and its mask limits where it adds its reference.
* `region`: the adapter adds its reference in the area of its mask too, but runs in the model call of its own region only.
  * Each such region adds a model call to every step.
  * Where the mask is between 0 and 1, the picture takes that share from the call of the region.
  * The run stops when the model already has an adapter on the same blocks, from a node before this one or from an entry without a mask:
    ```text
    [Inspire Pack] Apply Regional Adapters: regional_adapter1 cannot run in its region only, because the MODEL already replaces blocks that this adapter replaces, by an adapter from a node before this one or by an entry without a mask, and ComfyUI would use that one alone. Set `adapter_scope` to `model`, or link the other adapter to this node with a mask.
    ```
  * Link no other adapter node to the `MODEL` output. An adapter that a later node puts on the same blocks takes the place of the adapter of the region, without an error.
* An adapter without a mask runs in every model call with either value. The widget changes nothing for a Redux entry or a LoRA entry.
* With a FaceID preset, the FaceID LoRA is on the model, so it acts in the calls of all regions with either value.
* To give one region a LoRA and a reference, use `model`: the adapter then runs in the model call of the LoRA region too. With `region`, the two entries have a call each, and the picture takes half from each.
* With prompts of `Conditioning (Set Area)`, use `region`. An adapter stretches its mask to the area of such a prompt, so with `model` the reference lands in the wrong place.

### Mixing kinds of adapters

Entries of different kinds go into one `Apply Regional Adapters (Inspire)`. Here PuLID gives the person on the left one face and InstantID gives the person on the right another, on SDXL. The [PuLID](#pulid) and [InstantID](#instantid) sections list the files they need.

[![PuLID on the red figure and InstantID on the green figure](../workflow/regional-adapter-mixed.png)](../workflow/regional-adapter-mixed.png)

* The checkpoint is the SDXL fine-tune `juggernautXL_juggernautX.safetensors`. Both `KSampler` sample 1152 x 768 in 30 steps with `dpmpp_2m_sde` and `karras` at cfg 4.5.
* The colour map of the [colour map example](#regions-by-a-colour-map), a red and a green figure on blue, gives the two regions. Blue gets no entry.
* `PuLID Model Helper (Inspire)` and `InstantID Model Helper (Inspire)` each make the pipe of their kind. Each pipe goes into its own `Regional Adapter By Color Mask (Inspire)`: PuLID on red with the bald old man at `weight` 1.0, InstantID on green with the woman with the short curly black hair at `weight` 0.8.
* InstantID places the face by keypoints: those of the reference fitted to the box of the green figure, so the face comes out about as large as the man's.
* `Apply Regional Adapters (Inspire)` gets `positive` and `negative`, because an InstantID entry changes the prompt. The upper `KSampler` takes all three outputs.
* The prompt asks for an old man and a woman side by side in an autumn park and names no one. Lower picture: the same seed without the adapters gives an older woman with grey hair on the left and an old man with white hair on the right. Upper picture: the man on the left has the face, the wrinkles and the white moustache of his reference, and the woman on the right the face, the dark skin and the short curly black hair of hers.

### With LoRA regions

A region with a prompt and LoRAs of its own goes into the same `Apply Regional Adapters (Inspire)` as the reference regions, so one figure can have its head from a reference and its outfit from a LoRA. [IPAdapter and LoRA regions together](RegionalLoRA.md#ipadapter-and-lora-regions-together) shows how, with its workflows.

## The kinds of adapters

| Kind | Model helper | Options node | Base model | The region gets |
| --- | --- | --- | --- | --- |
| IPAdapter Plus | `IPAdapter Model Helper (Inspire)` or its `[Manual]` form | `IPAdapter Pipe Options (Inspire)` | SD1.5, SDXL, Kolors | the look of the reference; the face with a FaceID preset |
| PuLID | `PuLID Model Helper (Inspire)` | `PuLID Pipe Options (Inspire)` | SDXL, FLUX.1 | the face |
| InstantID | `InstantID Model Helper (Inspire)` | `InstantID Pipe Options (Inspire)` | SDXL | the face, in the pose of its keypoints |
| Redux | `Redux Model Helper (Inspire)` | none | FLUX.1 | the look |
| IP-Adapter for FLUX.1 and SD3.5 | `IPAdapter Model Helper (Inspire)`, three presets | none | FLUX.1, SD3.5 Large | the look |

* A model helper loads the models once. Every `Regional Adapter (Inspire)` linked to its pipe uses them.
* An options node sits between the helper and `Regional Adapter (Inspire)`. It sets what only its kind has, for every entry made with its pipe. It loads nothing: two options nodes on one helper share its models.
* A pipe that passes no options node has the defaults of the options node.
* `cache_mode` of a helper keeps some of its models in the backend cache of the Inspire Pack, so that another workflow does not load them again.

## IPAdapter Plus

The entries of IPAdapter Plus give their region the look of the reference: its colours, its clothes, its hair. They need the node pack [ComfyUI IPAdapter Plus](https://github.com/cubiq/ComfyUI_IPAdapter_plus). Each entry calls `IPAdapter Advanced` of that pack with the mask as `attn_mask`.

### IPAdapter Model Helper

`IPAdapter Model Helper (Inspire)` (`IPAdapterModelHelper //Inspire`) loads the files of a preset.

* `preset` selects the files. The helper looks for each file by its name without the extension, also in subfolders.

  | `preset` | `models/ipadapter` | `models/clip_vision` | `models/loras` |
  | --- | --- | --- | --- |
  | `SD1.5` | `ip-adapter_sd15` | `CLIP-ViT-H-14-laion2B-s32B-b79K` | |
  | `SD1.5 Light v11` | `ip-adapter_sd15_light_v11` | `CLIP-ViT-H-14-laion2B-s32B-b79K` | |
  | `SD1.5 Light` | `ip-adapter_sd15_light` | `CLIP-ViT-H-14-laion2B-s32B-b79K` | |
  | `SD1.5 Plus` | `ip-adapter-plus_sd15` | `CLIP-ViT-H-14-laion2B-s32B-b79K` | |
  | `SD1.5 Plus Face` | `ip-adapter-plus-face_sd15` | `CLIP-ViT-H-14-laion2B-s32B-b79K` | |
  | `SD1.5 Full Face` | `ip-adapter-full-face_sd15` | `CLIP-ViT-H-14-laion2B-s32B-b79K` | |
  | `SD1.5 ViT-G` | `ip-adapter_sd15_vit-G` | `CLIP-ViT-bigG-14-laion2B-39B-b160k` | |
  | `SDXL` | `ip-adapter_sdxl` | `CLIP-ViT-bigG-14-laion2B-39B-b160k` | |
  | `SDXL ViT-H` | `ip-adapter_sdxl_vit-h` | `CLIP-ViT-H-14-laion2B-s32B-b79K` | |
  | `SDXL Plus ViT-H` | `ip-adapter-plus_sdxl_vit-h` | `CLIP-ViT-H-14-laion2B-s32B-b79K` | |
  | `SDXL Plus Face ViT-H` | `ip-adapter-plus-face_sdxl_vit-h` | `CLIP-ViT-H-14-laion2B-s32B-b79K` | |
  | `Kolors Plus` | `Kolors-IP-Adapter-Plus` | `clip-vit-large-patch14-336` | |
  | `SD1.5 FaceID` | `ip-adapter-faceid_sd15` | `CLIP-ViT-H-14-laion2B-s32B-b79K` | `ip-adapter-faceid_sd15_lora` |
  | `SD1.5 FaceID Plus v2` | `ip-adapter-faceid-plusv2_sd15` | `CLIP-ViT-H-14-laion2B-s32B-b79K` | `ip-adapter-faceid-plusv2_sd15_lora` |
  | `SD1.5 FaceID Plus` | `ip-adapter-faceid-plus_sd15` | `CLIP-ViT-H-14-laion2B-s32B-b79K` | `ip-adapter-faceid-plus_sd15_lora` |
  | `SD1.5 FaceID Portrait v11` | `ip-adapter-faceid-portrait-v11_sd15` | `CLIP-ViT-H-14-laion2B-s32B-b79K` | |
  | `SD1.5 FaceID Portrait` | `ip-adapter-faceid-portrait_sd15` | `CLIP-ViT-H-14-laion2B-s32B-b79K` | |
  | `SDXL FaceID` | `ip-adapter-faceid_sdxl` | `CLIP-ViT-H-14-laion2B-s32B-b79K` | `ip-adapter-faceid_sdxl_lora` |
  | `SDXL FaceID Plus v2` | `ip-adapter-faceid-plusv2_sdxl` | `CLIP-ViT-H-14-laion2B-s32B-b79K` | `ip-adapter-faceid-plusv2_sdxl_lora` |
  | `SDXL FaceID Portrait` | `ip-adapter-faceid-portrait_sdxl` | `CLIP-ViT-H-14-laion2B-s32B-b79K` | |
  | `SDXL FaceID Portrait unnorm` | `ip-adapter-faceid-portrait_sdxl_unnorm` | `CLIP-ViT-H-14-laion2B-s32B-b79K` | |
  | `Kolors FaceID Plus` | `Kolors-IP-Adapter-FaceID-Plus` | `clip-vit-large-patch14-336` | |
  | `SD1.5 Plus Composition` | `ip_plus_composition_sd15` | `CLIP-ViT-H-14-laion2B-s32B-b79K` | |
  | `SDXL Plus Composition` | `ip_plus_composition_sdxl` | `CLIP-ViT-H-14-laion2B-s32B-b79K` | |

* The presets `FLUX.1 InstantX`, `FLUX.1 XLabs` and `SD3.5 Large InstantX` are another kind of adapter. See [IP-Adapter for FLUX.1 and SD3.5](#ip-adapter-for-flux1-and-sd35).
* A file that is not there stops the helper. The message names each missing file and its folder.
  ```text
  [Inspire Pack] IPAdapter Model Helper: the preset `FLUX.1 XLabs` needs files that are not there: the IP-Adapter `ip_adapter` in `models/xlabs/ipadapters`.
  ```
* `model` takes the model of your checkpoint. The `MODEL` output returns it with the LoRA of a FaceID preset, or unchanged.
* `clip` takes the CLIP of your checkpoint. The helper reads from it whether the checkpoint is SDXL, and applies the FaceID LoRA to it for the `CLIP` output.
  * A preset whose name holds `SDXL` needs `clip` linked to the CLIP of an SDXL checkpoint. The other presets must not get the CLIP of an SDXL checkpoint.
  * Otherwise the helper stops with `[ERROR] You cannot mix SDXL and SD1.5 in the checkpoint and IPAdapter.` An SDXL preset without `clip` stops the same way.
* `lora_strength_model` and `lora_strength_clip` are the strengths of the FaceID LoRA. A preset without a LoRA does not read them.
* `insightface_provider` and `insightface_model_name` load InsightFace for a FaceID preset, through the loader of IPAdapter Plus, from `models/insightface/models/buffalo_l` or `models/insightface/models/antelopev2`. The other presets do not load it.
* `cache_mode` keeps InsightFace (`insightface only`, the default), the CLIP vision model (`clip_vision only`), both (`all`) or neither (`none`) in the backend cache. The outputs `insightface_cache_key` and `clip_vision_cache_key` give the keys, or an empty text.
* `IPADAPTER_PIPE` goes to `Regional Adapter (Inspire)`. `IPADAPTER`, `CLIP_VISION`, `INSIGHTFACE`, `MODEL` and `CLIP` fit the nodes of IPAdapter Plus.
* After a run, the helper renames its outputs on the canvas: `INSIGHTFACE (N/A)` for a preset without InsightFace, `IPADAPTER (FAIL)` for a file that is not there.

[![The models of the helper in IPAdapter Advanced of IPAdapter Plus](../workflow/IPAdapterModelHelper.png)](../workflow/IPAdapterModelHelper.png)

* The checkpoint is the SD1.5 fine-tune `realisticVisionV60B1_v60B1VAE.safetensors`. Both `KSampler` sample 512 x 768 in 28 steps with `dpmpp_2m_sde` and `karras` at cfg 5.5.
* `IPAdapter Model Helper (Inspire)` loads the preset `SD1.5 Plus`. `IPAdapter Advanced` of IPAdapter Plus takes its `IPADAPTER`, `CLIP_VISION` and `MODEL` outputs, with `weight` 0.8 and no mask.
* The prompt asks for a portrait of a woman in a dark linen dress. Without the adapter the seed gives a woman with long brown hair by a window. With it, she has the long dark braids of the reference, and flames burn behind her.
* When the helper runs, it renames its `INSIGHTFACE` output to `INSIGHTFACE (N/A)`: `SD1.5 Plus` has no InsightFace. A helper whose result comes from the cache keeps the old name.

### IPAdapter Model Helper Manual

`IPAdapter Model Helper [Manual] (Inspire)` (`IPAdapterModelHelperManual //Inspire`) takes the files by name in place of a preset.

* `ipadapter_model` lists the files of `models/ipadapter`, then the IP-Adapters for FLUX.1 of `models/ipadapter-flux` and `models/xlabs/ipadapters`, marked `(FLUX.1)`.
* `clip_vision_model` lists the files of `models/clip_vision`, and `lora_model` those of `models/loras`. `None` loads no LoRA.
* `is_insightface` loads InsightFace, for a FaceID file.
* The other inputs and the outputs are those of `IPAdapter Model Helper (Inspire)`.
* The node does not check for SDXL. Pick files that fit your checkpoint.
* `ip-adapter-plus_sd15.safetensors` with `CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors` gives the same picture as the preset `SD1.5 Plus`.
* A file marked `(FLUX.1)`, or the InstantX file for SD3.5 Large in `models/ipadapter`, gives what its preset gives, with the LoRA of `lora_model` applied to `MODEL` and `CLIP`.
* The lists also hold the folders of the keys `ipadapter`, `clip_vision` and `loras` in `extra_model_paths.yaml`. The example file of ComfyUI has no `ipadapter` key. Add it to your own file in the ComfyUI folder:
  ```yaml
  my_models:
      base_path: /path/to/models
      ipadapter: ipadapter/
      clip_vision: clip_vision/
      loras: loras/
  ```

[![The face file of IPAdapter Plus, picked by name](../workflow/IPAdapterModelHelperManual.png)](../workflow/IPAdapterModelHelperManual.png)

* The checkpoint is `epicrealism_naturalSinRC1VAE.safetensors`. Both `KSampler` sample 512 x 768 in 28 steps with `dpmpp_2m_sde` and `karras` at cfg 5.5.
* `IPAdapter Model Helper [Manual] (Inspire)` loads `ip-adapter-plus-face_sd15.safetensors` and `CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors`, with `lora_model` `None`. These are the files of the preset `SD1.5 Plus Face`, which gives the face of the reference.
* `clip` is not linked: the helper uses it only for the LoRA of `lora_model`.
* `Regional Adapter (Inspire)` takes the pipe and the reference, the young woman with the freckles and the red hair in a bun, with no mask and `weight` 0.8. `Apply Regional Adapters (Inspire)` takes the `MODEL` output of the helper.
* The prompt asks for a close-up portrait of a woman in a white summer dress in a sunflower field. Without the adapter the seed gives a woman with long brown hair. With it, she has the freckles and the red hair of the reference, tied up under a crown of sunflowers, and keeps the white dress and the field of the prompt.

### IPAdapter Pipe Options

`IPAdapter Pipe Options (Inspire)` (`IPAdapterPipeOptions //Inspire`) sets the options of `IPAdapter Advanced` on an `IPADAPTER_PIPE`.

* `weight_type` is the weight type of IPAdapter Plus, such as `linear`, `ease in` or `style transfer`.
* `weight_v2` is the second weight of the FaceID Plus v2 presets.
* `combine_embeds` joins the embeds of a reference that holds several pictures: `concat`, `add`, `subtract`, `average` or `norm average`.
* `neg_image` is an optional negative reference picture.
* `embeds` and `neg_embeds` take the embeds of `IPAdapter Encoder` of IPAdapter Plus. With `embeds`, `Regional Adapter (Inspire)` reads no `image` and applies `IPAdapter Embeds`.
* A pipe without options has `linear`, `weight_v2` 1.0 and `concat`. Options with these values give the same picture as no options node.
* Given the pipe of a FLUX.1 or SD3.5 preset, the node passes the pipe on unchanged and writes `these are options of IPAdapter Plus; the FLUX.1 and SD3.5 presets do not use them.` to the log.

[![weight_type style transfer takes the style of the reference, not its content](../workflow/IPAdapterPipeOptions.png)](../workflow/IPAdapterPipeOptions.png)

* The checkpoint is the SDXL fine-tune `juggernautXL_juggernautX.safetensors`. Both `KSampler` sample 1024 x 1024 in 30 steps with `dpmpp_2m_sde` and `karras` at cfg 4.5.
* `IPAdapter Model Helper (Inspire)` loads the preset `SDXL Plus ViT-H`: `ip-adapter-plus_sdxl_vit-h` in `models/ipadapter` and `CLIP-ViT-H-14-laion2B-s32B-b79K` in `models/clip_vision`.
* The reference is a watercolour of a lighthouse on a rocky coast. The prompt asks for a red fox sitting in a snowy forest.
* The pipe goes into one `Regional Adapter (Inspire)` directly, and into another through `IPAdapter Pipe Options (Inspire)` with `weight_type` `style transfer`. Both entries have no mask and `weight` 1.0, and each goes into its own `Apply Regional Adapters (Inspire)`.
* Upper picture: the plain pipe, `linear`. The fox sits on the rocky coast of the reference, by its waves.
* Lower picture: `style transfer`. The fox sits in a snowy forest, as the prompt asks, painted in the watercolour of the reference.

### FaceID

A FaceID preset gives the region the face of the reference. It loads InsightFace. The presets with a file in the `models/loras` column of the table above also load a LoRA, which the helper applies to its `MODEL` and `CLIP` outputs.

* InsightFace needs the Python package `insightface` and one of `onnxruntime` or `onnxruntime-gpu`. Run `pip install -r additional_requirements.txt` in the folder of the Inspire Pack.

[![FaceID gives each person the face of its reference](../workflow/regional-ipadapter-faceid.png)](../workflow/regional-ipadapter-faceid.png)

* The checkpoint, the colour map, the prompt and the sampling are those of the colour map example above. The seed is 2.
* `IPAdapter Model Helper (Inspire)` loads the preset `SDXL FaceID`: `ip-adapter-faceid_sdxl` in `models/ipadapter`, `CLIP-ViT-H-14-laion2B-s32B-b79K` in `models/clip_vision`, `ip-adapter-faceid_sdxl_lora` in `models/loras`, and InsightFace `buffalo_l`, the first choice of `insightface_model_name`, from `models/insightface/models/buffalo_l`.
* Keep `buffalo_l` for FaceID. With `antelopev2` a FaceID workflow of this page gave two women without the faces of the references.
* The `MODEL` output of the helper, which holds the LoRA, goes to `model` of `Apply Regional Adapters (Inspire)`.
* Red gets the woman with the curly black hair, and green the young woman with the freckles and the red hair, both at `weight` 0.9. Two `Preview Mask` show the regions.
* The result: the woman on the left has the face and the curly black hair of her reference, and the woman on the right the face, the freckles and the red hair of hers. Both smile, in front of a bay with a lit city at night.
* FaceID gives a face, not a pose. In two of the four seeds we tried, the woman on the left turned away from the camera and took no face of the reference, and in a third neither face came through. Another seed gives another pose.

## PuLID

The entries of PuLID give their region the face of the reference. The Inspire Pack runs PuLID itself, on SDXL and on FLUX.1: it needs no other node pack.

### PuLID Model Helper

`PuLID Model Helper (Inspire)` (`PulidModelHelper //Inspire`) loads a PuLID model, EVA-CLIP and the face analysis.

* `pulid_file` lists the files of `models/pulid`. The helper tells from the file whether it is for SDXL, such as `ip-adapter_pulid_sdxl_fp16.safetensors`, or for FLUX.1, such as `pulid_flux_v0.9.1.safetensors`.
* `provider` is where the face analysis runs: `CPU`, `CUDA` or `ROCM`.
* `cache_mode` keeps the face analysis (`insightface only`), EVA-CLIP (`eva_clip only`), both (`all`) or neither (`none`) in the backend cache.
* What the helper needs:
  * The Python packages `insightface` and `facexlib`, and one of `onnxruntime` or `onnxruntime-gpu`. Run `pip install -r additional_requirements.txt` in the folder of the Inspire Pack. The file says why only one of the two `onnxruntime` packages may be installed.
  * The face analysis `antelopev2` in `models/insightface/models/antelopev2`.
  * `EVA02_CLIP_L_336_psz14_s6B.pt` of [QuanSun/EVA-CLIP](https://huggingface.co/QuanSun/EVA-CLIP) in `models/clip_vision`, or in the Hugging Face cache where PuLID_ComfyUI downloads it. The Inspire Pack does not download it.
* `pulid_pipe` goes to `Regional Adapter (Inspire)`. `pulid`, `eva_clip` and `face_analysis` fit the nodes of [PuLID_ComfyUI](https://github.com/cubiq/PuLID_ComfyUI). For a FLUX.1 file `pulid` gives nothing.
* An entry of PuLID needs a face in `image`. A reference without a face stops the run in `Regional Adapter (Inspire)`: `Regional Adapter (PuLID): no face was found in the reference image.`
* With several pictures in `image`, the entry takes the mean of their faces.
* PuLID for FLUX.2 klein is not covered.

[![PuLID gives the chef the face of the reference](../workflow/PulidModelHelper.png)](../workflow/PulidModelHelper.png)

* The checkpoint is the SDXL fine-tune `juggernautXL_juggernautX.safetensors`. Both `KSampler` sample 1024 x 1024 in 30 steps with `dpmpp_2m_sde` and `karras` at cfg 4.5.
* `PuLID Model Helper (Inspire)` loads `ip-adapter_pulid_sdxl_fp16.safetensors`, with `provider` `CPU` and `cache_mode` `all`.
* `Regional Adapter (Inspire)` takes the pipe and the reference, the bald old man with the white moustache, with no mask and `weight` 1.0.
* `Apply Regional Adapters (Inspire)` takes the model of the checkpoint and the prompt. The upper `KSampler` takes its three outputs.
* The prompt asks for a chef in a white jacket in a restaurant kitchen and names no one. Upper picture: the chef has the bald head, the wrinkles and the white moustache of the reference. Lower picture: the same seed without PuLID gives a younger chef with dark hair.

### PuLID Pipe Options

`PuLID Pipe Options (Inspire)` (`PulidPipeOptions //Inspire`) sets `method`, as `Apply PuLID` of PuLID_ComfyUI has it: `fidelity`, `style` or `neutral`. A pipe without options has `fidelity`.

* A FLUX.1 file has no `method`. The node passes its pipe on unchanged and writes ``PuLID FLUX has no `method`; it is not used.`` to the log.

#### PuLID example

[![PuLID with method fidelity and with method style, for a comic](../workflow/regional-adapter-pulid.png)](../workflow/regional-adapter-pulid.png)

* The checkpoint is the SDXL fine-tune `juggernautXL_juggernautX.safetensors`. Each `KSampler` samples 1024 x 1024 in 30 steps with `dpmpp_2m_sde` and `karras` at cfg 4.5.
* The prompt asks for a comic book illustration of a person who reads a book in a cozy cafe, with bold ink lines and flat colours. It names no one. The reference is the photo of the bald old man with the white moustache.
* `PuLID Model Helper (Inspire)` loads `ip-adapter_pulid_sdxl_fp16.safetensors`. Its pipe goes into one `Regional Adapter (Inspire)` directly, and into another through `PuLID Pipe Options (Inspire)` with `method` `style`.
* The two entries have no mask, so they cover the whole picture, at `weight` 1.0. Each goes into its own `Apply Regional Adapters (Inspire)`. PuLID changes only the model, so these need no prompt.
* Upper picture, `fidelity`, the plain pipe: the old man of the reference, with his wrinkles and his white moustache, drawn as a comic.
* Lower picture, `style`: also a comic, drawn more freely, and the face keeps less of the reference. He gets glasses and a scarf that neither the reference nor the prompt has.
* `neutral` does not suit a prompt for a drawing: with this prompt it gave a man who looks like a photo in a room drawn in lines. Use `fidelity` or `style` when the prompt asks for a drawing or a painting.

## InstantID

The entries of InstantID give their region the face of the reference, in the pose of a set of face keypoints. They need the node pack [ComfyUI InstantID](https://github.com/cubiq/ComfyUI_InstantID) and an SDXL checkpoint.

### InstantID Model Helper

`InstantID Model Helper (Inspire)` (`InstantIDModelHelper //Inspire`) loads the InstantID model, the face analysis `antelopev2` and the InstantID ControlNet, with the loaders of ComfyUI InstantID.

* `instantid_file` lists the files of `models/instantid`, such as `ip-adapter.bin` of InstantX/InstantID.
* `control_net_name` lists the files of `models/controlnet`. Select the ControlNet of InstantID.
* `provider` is where the face analysis runs: `CPU`, `CUDA`, `ROCM` or `CoreML`. The face analysis is read from `models/insightface/models/antelopev2`.
* `cache_mode` `insightface only` keeps the face analysis in the backend cache. `PuLID Model Helper (Inspire)` uses the same entry for the same provider.
* `instantid_pipe` goes to `Regional Adapter (Inspire)`. `instantid`, `insightface` and `control_net` fit the nodes of ComfyUI InstantID.
* `weight` of `Regional Adapter (Inspire)` is `ip_weight` of `Apply InstantID Advanced`.
* An entry of InstantID needs a face in `image`. A reference without a face stops the run: `Regional Adapter (InstantID): no face was found in the reference image.`
* `Apply Regional Adapters (Inspire)` needs `positive` and `negative` for an InstantID entry: the ControlNet goes into a copy of the prompt for its region.
* Without `image_kps`, the keypoints come from the reference placed in the bounding box of the mask: scaled to fit the box, centred across it, with its centre at a third of the box's height. Without a mask they come from the reference as it is.

[![InstantID gives the woman on the left the face of the reference](../workflow/InstantIDModelHelper.png)](../workflow/InstantIDModelHelper.png)

* The checkpoint is the SDXL fine-tune `juggernautXL_juggernautX.safetensors`. Both `KSampler` sample 1024 x 1024 in 30 steps with `dpmpp_2m_sde` and `karras` at cfg 4.5.
* `InstantID Model Helper (Inspire)` loads `ip-adapter.bin` of `models/instantid` and `instantid/diffusion_pytorch_model.safetensors`, the InstantID ControlNet, of `models/controlnet`.
* Two `Create Solid Mask` and a `Combine Masks`, titled `A band on the left`, draw a band 384 wide and 1024 high from `x` 64. `Preview Mask` shows it.
* `Regional Adapter (Inspire)` takes the pipe, the reference, the woman with the short curly black hair, and the band as `mask`, at `weight` 0.8. The keypoints come from the reference placed in the band: as wide as the band, with its centre at a third of the band's height. The face comes out at the size of a portrait, where the band is. Without a mask the face fills the picture, as the upper picture of the [InstantID example](#instantid-example) shows.
* `Apply Regional Adapters (Inspire)` gets `positive` and `negative`, because an InstantID entry changes the prompt. The upper `KSampler` takes its three outputs.
* The prompt asks for two smiling women in wool coats at a flower market. Lower picture: the same seed without InstantID gives two women with long brown hair, in a navy coat and a cream coat. Upper picture: the woman on the left, in the band, has the face, the dark skin and the curly black hair of the reference. The woman on the right, outside the band, keeps a face of her own: a young woman with long blonde hair in a cream coat.

### InstantID Pipe Options

`InstantID Pipe Options (Inspire)` (`InstantIDPipeOptions //Inspire`) sets the options of `Apply InstantID Advanced` on an `INSTANTID_PIPE`.

* `controlnet_strength` is the strength of the ControlNet, `cn_strength` there. The default is 0.8.
* `noise` is `noise` there. The default is 0.0.
* `image_kps` is a pose picture. The node takes the keypoints of its largest face. A picture without a face, such as the output of `Face Keypoints Preprocessor`, is taken as it is.
* `image_kps` applies to every entry made with this pipe. For a pose of its own in each region, use an options node for each region.

#### InstantID example

[![InstantID gives the person the face of the reference](../workflow/regional-adapter-instantid.png)](../workflow/regional-adapter-instantid.png)

* The checkpoint and the sampling are those of the PuLID example. The prompt asks for a woman who reads a book at a table in a cozy cafe by a window. The reference is the woman with the short curly black hair and the gold earrings.
* `InstantID Model Helper (Inspire)` loads `ip-adapter.bin` of `models/instantid` and the InstantID ControlNet. Both entries have `weight` 0.8 and no mask.
* Both `Apply Regional Adapters (Inspire)` get `positive` and `negative`, and each `KSampler` takes all three outputs of its own.
* Upper picture, the plain pipe: no `image_kps` and no mask, so the keypoints are those of the reference. The face fills the picture as it fills the reference: a close-up, with the book at the edge and no table.
* Lower picture: `InstantID Pipe Options (Inspire)` gives the pipe a pose picture in `image_kps`, a woman reading at a cafe table by a window. The woman with the face and the curly hair of the reference sits where the woman of the pose picture sits, and reads at the table by the window.

## Redux

The entries of Redux give their region the look of the reference with the Redux model of FLUX.1. They need no other node pack.

### Redux Model Helper

`Redux Model Helper (Inspire)` (`ReduxModelHelper //Inspire`) loads the Redux style model and its CLIP vision model with the loaders of ComfyUI.

* `style_model_file` lists the files of `models/style_models`. Select `flux1-redux-dev.safetensors`.
* `clip_vision_file` lists the files of `models/clip_vision`. Select `sigclip_vision_patch14_384.safetensors`.
* `cache_mode` `clip_vision only` keeps the CLIP vision model in the backend cache. `IPAdapter Model Helper (Inspire)` uses the same entry for the same file.
* `redux_pipe` goes to `Regional Adapter (Inspire)`. `style_model` and `clip_vision` fit `Apply Style Model` and `CLIP Vision Encode` of ComfyUI.
* An entry adds the Redux tokens of every picture of `image` to the positive prompt, as `CLIP Vision Encode` with `crop` `center` and `Apply Style Model` with `strength_type` `multiply` do. `weight` is the strength.
* Only the picture inside the mask attends to the tokens. `start_at` and `end_at` keep them to that part of the sampling.
* `Apply Regional Adapters (Inspire)` needs `positive` for a Redux entry. `negative` may stay unlinked.
* A style model that does not fit the base model stops the run: `Regional Adapter (Redux): the style model is not a Redux model for this base model`.

#### Redux example

[![Redux gives the left half the look of the reference](../workflow/regional-adapter-redux.png)](../workflow/regional-adapter-redux.png)

* The checkpoint is `flux1-dev-fp8.safetensors` of FLUX.1-dev. Select the one you have. `FluxGuidance` sets the guidance to 3.5. Both `KSampler` sample 1024 x 768 in 25 steps with `euler` and `simple` at cfg 1.0.
* A colour map, red on the left and blue on the right, gives the region. `Regional Adapter By Color Mask (Inspire)` gives the red half the reference, the man with the red beard and the green beanie photographed in a park, at `weight` 1.0.
* `Apply Regional Adapters (Inspire)` gets `positive` and `negative`: a Redux entry adds to the prompt. The negative prompt does nothing at cfg 1.0. `negative` may stay unlinked, with the `KSampler` taking the negative prompt from its text encoder, and the picture is the same. The upper `KSampler` takes its three outputs.
* The prompt asks for two people in a park and names no one. Lower picture: the same seed without Redux gives a blonde woman and a man in a denim shirt, both with crossed arms. Upper picture: the person on the left is the man of the reference, with his red beard, his green beanie and his green sweater. The person on the right does not take his look: she is a young woman with long brown hair. Both stand in the same park.
* Redux takes the whole reference, its background too. This reference shows the man in a park, so his half goes on with the park of the prompt. A reference on a plain studio background brings that background into its half: pick or make a reference whose background fits the scene.

## IP-Adapter for FLUX.1 and SD3.5

Three presets of `IPAdapter Model Helper (Inspire)` load IP-Adapters that the Inspire Pack runs itself. Their entries give their region the look of the reference. They need neither IPAdapter Plus nor `clip`.

| `preset` | IP-Adapter | CLIP vision model in `models/clip_vision` |
| --- | --- | --- |
| `FLUX.1 InstantX` | `models/ipadapter-flux/ip-adapter.bin` of InstantX/FLUX.1-dev-IP-Adapter | `sigclip_vision_patch14_384` |
| `FLUX.1 XLabs` | `models/xlabs/ipadapters/ip_adapter.safetensors` of XLabs-AI/flux-ip-adapter | `clip_vision_l`, or `clip-vit-large-patch14` |
| `SD3.5 Large InstantX` | `models/ipadapter/ip-adapter.bin` of InstantX/SD3.5-Large-IP-Adapter | `sigclip_vision_patch14_384` |

* The pipe of these presets goes to `Regional Adapter (Inspire)` only. `IPADAPTER` and `INSIGHTFACE` give nothing. `MODEL` and `CLIP` give what came in.
* The presets read neither the LoRA strengths nor `insightface_model_name`. `IPAdapter Pipe Options (Inspire)` does not apply to them.
* An entry uses only the first picture of `image`, and writes a warning to the log when there are more.
* Weights from the tooltip of `weight`: `FLUX.1 InstantX` 1.0 with `end_at` 0.7; `FLUX.1 XLabs` 0.6 at cfg 1, or 0.92 at cfg 3.5 with an empty negative prompt; `SD3.5 Large InstantX` 0.5.
* With `FLUX.1 InstantX`, an `end_at` above 0.7 lays vertical stripes over the picture. The page shows a warning under `Regional Adapter (Inspire)` when its pipe comes from that preset and its `end_at` is above 0.7. The × at the right end of the warning closes it. Once the setting no longer calls for the warning, a later `end_at` above 0.7 shows it again.

[![The warning under Regional Adapter for FLUX.1 InstantX](../workflow/regional-adapter-instantx-warning.png)](../workflow/regional-adapter-instantx-warning.png)

* The upper `Regional Adapter (Inspire)` has `end_at` 1.0 and shows the warning. The lower one has `end_at` 0.7 and shows none.
* The picture shows the page after the nodes were placed. It holds no sampler.

## ToIPAdapterPipe and FromIPAdapterPipe

`ToIPAdapterPipe (Inspire)` (`ToIPAdapterPipe //Inspire`) makes an `IPADAPTER_PIPE` from the loaders of IPAdapter Plus. `FromIPAdapterPipe (Inspire)` (`FromIPAdapterPipe //Inspire`) takes an `IPADAPTER_PIPE` apart again.

* `ToIPAdapterPipe (Inspire)` takes `ipadapter`, `model`, `clip_vision` and the optional `insightface`.
* `clip_vision` is optional: a pipe made without it gives `None` at `clip_vision` of `FromIPAdapterPipe (Inspire)`.
* `FromIPAdapterPipe (Inspire)` returns `ipadapter`, `model`, `clip_vision` and `insight_face`. `insight_face` is empty for a pipe without InsightFace.
* The `model` in the pipe is not the model that `Apply Regional Adapters (Inspire)` changes: that node changes the model linked to its own `model`.

[![The pipe drives the left half, its parts the right half](../workflow/ipadapter-pipe.png)](../workflow/ipadapter-pipe.png)

* `IPAdapter Model Loader` of IPAdapter Plus and `Load CLIP Vision` of ComfyUI load `ip-adapter-plus_sd15.safetensors` and `CLIP-ViT-H-14-laion2B-s32B-b79K.safetensors`. `ToIPAdapterPipe (Inspire)` makes a pipe of them and the model of the checkpoint.
* The checkpoint is `epicrealism_naturalSinRC1VAE.safetensors`. Both `KSampler` sample 768 x 512 in 28 steps with `dpmpp_2m_sde` and `karras` at cfg 5.5. The prompt and the seed are those of the [two regions example](#two-regions-with-two-references).
* `Regional Adapter (Inspire)` takes the pipe, the reference with the silver hair and the red glasses, and `The left half` as `mask`, at `weight` 0.8.
* `FromIPAdapterPipe (Inspire)` takes the pipe apart. `IPAdapter Advanced` of IPAdapter Plus takes its `ipadapter`, `model` and `clip_vision`, the reference with the red beard and the green beanie, and `The right half`, an `Invert Mask` of the left half, as `attn_mask`, at `weight` 1.0.
* `Apply Regional Adapters (Inspire)` applies the entry to the `MODEL` that comes out of `IPAdapter Advanced`. The lower `KSampler` samples with the model it returns.
* Upper picture: the same seed without the adapters gives two young women in white tops. Lower picture: on the left an older woman with greying hair, the red glasses and the grey raincoat with the yellow lining of her reference; on the right a young man with the red beard, the green beanie and the green sweater of his.
* A plain pipe applies `IPAdapter Advanced` with `linear`, `concat` and `V only`. An entry of `Regional Adapter (Inspire)` and `IPAdapter Advanced` with these values, the same weight and the same mask give the same picture, pixel for pixel.

## The deprecated Regional IPAdapter nodes

`Regional IPAdapter Mask (Inspire)`, `Regional IPAdapter By Color Mask (Inspire)`, `Regional IPAdapter Encoded Mask (Inspire)`, `Regional IPAdapter Encoded By Color Mask (Inspire)` and `Apply Regional IPAdapters (Inspire)` are deprecated. A saved workflow with them still loads and runs. Build new workflows with `Regional Adapter (Inspire)`.

| Deprecated node | Replaced by |
| --- | --- |
| `Regional IPAdapter Mask (Inspire)` (`RegionalIPAdapterMask //Inspire`) | `Regional Adapter (Inspire)` with `mask` and `image` |
| `Regional IPAdapter By Color Mask (Inspire)` (`RegionalIPAdapterColorMask //Inspire`) | `Regional Adapter By Color Mask (Inspire)` |
| `Regional IPAdapter Encoded Mask (Inspire)` (`RegionalIPAdapterEncodedMask //Inspire`) | `Regional Adapter (Inspire)` with `mask`, after `IPAdapter Pipe Options (Inspire)` with `embeds` and `neg_embeds` |
| `Regional IPAdapter Encoded By Color Mask (Inspire)` (`RegionalIPAdapterEncodedColorMask //Inspire`) | `Regional Adapter By Color Mask (Inspire)`, after `IPAdapter Pipe Options (Inspire)` with `embeds` and `neg_embeds` |
| `Apply Regional IPAdapters (Inspire)` (`ApplyRegionalIPAdapters //Inspire`) | `Apply Regional Adapters (Inspire)` |

To move a workflow over:

1. Keep `IPAdapter Model Helper (Inspire)`. Link its `IPADAPTER_PIPE` to each new `Regional Adapter (Inspire)`.
2. Give each `Regional Adapter (Inspire)` the `mask` or the colour map, the `image`, `weight`, `start_at` and `end_at` of the node it replaces. The old nodes default `weight` to 0.7, `Regional Adapter (Inspire)` to 1.0.
3. When an old node has a `weight_type`, `weight_v2`, `combine_embeds` or `neg_image` other than `linear`, 1.0, `concat` and none, put an `IPAdapter Pipe Options (Inspire)` with these values between the helper and the new node. Nodes with the same values share one options node.
4. `noise`, `unfold_batch` and `faceid_v2` of the old nodes are not passed to IPAdapter Plus. Drop them.
5. Link the entries to `Apply Regional Adapters (Inspire)` in the order they had on `Apply Regional IPAdapters (Inspire)`.
6. Link the `MODEL` output of the helper to `model` of `Apply Regional Adapters (Inspire)`. `Apply Regional IPAdapters (Inspire)` took the model from the pipe, which holds the FaceID LoRA of a FaceID preset too.

* With these steps, `Regional IPAdapter Mask (Inspire)` and `Apply Regional IPAdapters (Inspire)` gave the same picture as `Regional Adapter (Inspire)` and `Apply Regional Adapters (Inspire)`, with `weight` 0.7 and `linear`.
* `Apply Regional IPAdapters (Inspire)` stops for the pipe of a FLUX.1 or SD3.5 preset. Those presets work with `Apply Regional Adapters (Inspire)` only.

### Older pictures with other node packs

Two older workflow pictures need node packs that this page does not use. Without those packs the page marks their nodes as missing. Their `Load Image` nodes name pictures that do not come with them: pick pictures of your own.

* [IPAdapterModelHelper-Kolors.png](../workflow/IPAdapterModelHelper-Kolors.png) gives the outputs of `IPAdapter Model Helper (Inspire)` with the preset `Kolors Plus` to `IPAdapter Advanced` and `IPAdapter FaceID` of IPAdapter Plus, on Kolors. It needs the node types `MZ_KolorsUNETLoaderV2`, `MZ_ChatGLM3Loader` and `MZ_ChatGLM3_V2` of a Kolors node pack.
* [workflow-openpose-to-region-map-v2.png](../workflow/workflow-openpose-to-region-map-v2.png) makes a colour map of the people in a picture with OpenPose and gives each colour a reference with `Regional IPAdapter By Color Mask (Inspire)`. It needs the node types `Anything Everywhere?` and `KepStringLiteral` of two other node packs, and is built on the deprecated nodes. Move it over with the steps above.
