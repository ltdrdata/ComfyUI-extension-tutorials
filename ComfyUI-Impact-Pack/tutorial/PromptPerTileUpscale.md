# Prompt per Tile Upscale (Highres img2img / I2I)

This workflow upscales a picture and then samples it again in tiles. Unlike Ultimate SD Upscale or Multi Diffusion, it gives each tile a prompt of its own, made from what a tagger sees in that tile. A tile then gets no prompt for things it does not show, which keeps the model from painting them into it.

## Requirements

* The tagger is the `WD14 Tagger` node of [ComfyUI-WD14-Tagger](https://github.com/pythongosssss/ComfyUI-WD14-Tagger) by pythongosssss. Install that pack before you run the workflow. Without it, the two `WD14 Tagger` nodes load as missing nodes and the workflow does not run.
* All other nodes are nodes of ComfyUI and of the Impact Pack.
* The workflow loads `SD1.5/noosphere_v42.safetensors`. Select an SD1.5 checkpoint that you have.
* A tile ControlNet helps as well, but this workflow does not use one.

## Workflow

[![Prompt per Tile Upscale](../workflow/prompt-per-tile.png)](../workflow/prompt-per-tile.png)

The tagger writes a list of tags for each tile. `Wildcard Prompt from String` turns these lists into one wildcard prompt with a label for each tile, and `SEGS Assign (label)` gives each tile its label. The Detailer then samples each tile with the line of its label. [Special Syntax for Detailer Wildcard](ImpactWildcard.md#special-syntax-for-detailer-wildcard) explains labels in a Detailer wildcard.

With a prompt for each tile, the Detailer can use a higher denoise for more new detail, or the same denoise with fewer things painted where they do not belong.

The headings below are the groups of the workflow.

### Base Image

* A `KSampler` makes a 512x768 picture of two people to work with.

### Upscale and Create Tiles

* `Upscale Image By` enlarges the picture 2.5 times with `bicubic`, to 1280x1920.
* `Make Tile SEGS` (`ImpactMakeTileSEGS`) cuts the enlarged picture into tiles of 704x704 pixels (`bbox_size` 704), with `crop_factor` 1.1 and `min_overlap` 4. [Make Tile SEGS](upscale.md#make-tile-segs) explains these options.
* A tile with its crop region is close to 768 pixels, a size that SD1.5 handles well. For SDXL or another model, set `bbox_size` to the size that model handles well.
* `SEGSToImageList` returns the picture of each tile, for the tagger. `Preview Tiles` shows them.

### Tag Base Image

* The tagger tags the 512x768 picture first. These tags limit the tags of the tiles: a tile keeps only tags that the whole picture has as well.
* `String List to String` (`StringListToString`) joins the tags into one string for `restrict_to_tags` of `Wildcard Prompt from String`.

### Tag Tiles

* The tagger runs once for each tile and returns a list with the tags of each tile.
* `String List to String` joins them into one string, with a line for each tile (`join_with` is `\n`).

### Assign Prompt to Tiles

* `Wildcard Prompt from String` (`WildcardPromptFromString`) splits its `string` at `delimiter`, `\n` here, so that each line is the tags of one tile.
  * The tiles get the labels `1`, `2`, `3` and so on, in order.
  * The `wildcard` output starts with `[LAB]`, followed by a line `[n] prefix_all tags postfix_all` for each tile.
  * `restrict_to_tags` takes the tags of the whole picture by a link. In today's ComfyUI, a widget takes a link directly. Older versions had to convert the widget to an input first.
  * `postfix_all` adds the style to every line, here `, realistic, high details, high saturation`.
  * `exclude_tags` removes tags that would mislead the model in a single tile, here `1girl, 1boy, 2girls, multiple girls, realistic`.
  * [Wildcard Prompt from String](ImpactWildcard.md#wildcard-prompt-from-string) describes the node.
* `SEGS Assign (label)` (`ImpactSEGSLabelAssign`) takes the `segs_labels` output, `1, 2, 3, ...`, and gives the tiles these labels in order.

### Add Details

* `Detailer (SEGS)` (`DetailerForEach`) samples each tile with the line of its label and pastes it back. It samples with `dpmpp_2m_sde_gpu`, `cfg` 3.5 and `denoise` 0.5.
* A denoise of 0.5 is more than Ultimate SD Upscale or Multi Diffusion take without a ControlNet. The prompt of each tile keeps the model from adding things that the tile does not show.
* For a realistic picture, the author of this workflow suggests `denoise` 0.35 with `dpmpp_2m_sde` and a `cfg` of 2 to 3. Anime and comic pictures need tests of their own.
* With a tile ControlNet, the author suggests a strength of 0.4 to 0.75, depending on the picture.
