# Detailer advanced options

`Detailer Advanced Options Hook` (`DetailerAdvancedOptionsHook`) gives a Detailer three settings through its `detailer_hook` input:

* `return_by_cycle_step`: the Detailer returns a full picture for each `cycle`, not only the last one.
* `vae_encode_mode`, `vae_decode_mode`, `vae_tile_size`, `vae_tile_overlap`: the VAE encodes and decodes each crop in one piece or in tiles.
* `return_upscaled_crops`: `cropped` and `cropped_refined` come back at the size the Detailer sampled them at, not at the size of the crop.

The hook holds settings only. It does not change how the Detailer samples.

* It works with `Detailer (SEGS)`, its pipe, debug and auto-retry variants, `FaceDetailer`, `FaceDetailer (pipe)` and `MaskDetailer (pipe)`. `FaceDetailer (pipe)` takes it from the `detailer_hook` input of the node that makes its `DETAILER_PIPE`.
* The Detailers for video do not read it.
* To use it together with another hook, such as a denoise schedule or a preview, join the two with `DetailerHookCombine`. See [Combine options](#combine-options-after-checking-them-separately).

The three examples start from the same picture: epiCRealism makes a young woman with short brown hair in a yellow blazer, a white shirt and a blue tie on a city street, at 512x768 with seed 1. `FaceDetailer` finds her face with `bbox/face_yolov8m.pt`.

## Select a result from each cycle

[![FaceDetailer with cycle 3 and return_by_cycle_step: the head in each cycle, and cycle 2 taken on](../workflow/detailer-advanced-options-v2.png)](../workflow/detailer-advanced-options-v2.png)

* `Upscale Image By` makes the picture 1024x1536.
* `FaceDetailer` redraws the face three times (`cycle` 3), each time on the result of the time before, at `denoise` 0.35. Its `wildcard` holds the face prompt `photo of the face of a young woman, (smiling:1.2), detailed skin`, which replaces `positive` for the face.
* `return_by_cycle_step` is on, so the `image` output holds three pictures, one for each cycle. Without it, the output holds the last cycle only.
* `Crop Image` cuts the same place around the head from each picture of the batch, and from the picture before.
* `before: the head` shows the calm face of the picture before. `cycles 1, 2 and 3: the head` shows the smile growing from cycle to cycle: a slight smile, a smile that shows the teeth, a broad smile.
* `Get Image from Batch` (`ImageFromBatch`) with `batch_index` 1 takes cycle 2 on. The large preview shows the whole picture. Set `batch_index` to 0 or 2 to take another cycle, and connect the node where the final picture would go, such as `Save Image` or an upscaler.
* Connect the `image` output directly to `Save Image` to keep every cycle.
* With the option off, only the last cycle comes back. `Get Image from Batch` then returns that picture for any `batch_index`, because it holds the index to the size of the batch.

For several input pictures, the batch holds the cycles of the first picture, then those of the next: for two pictures A and B and three cycles, A1, A2, A3, B1, B2, B3. The index of a cycle is `input index * cycle + cycle index`, counted from 0, so B2 is 4. The `mask` output of `FaceDetailer` follows the same order, and the `batch_size` groups of `MaskDetailer (pipe)` take the place of input pictures.

## Configure VAE tiling on its own

[![FaceDetailer with the VAE untiled and tiled: the refined crop of each](../workflow/detailer-vae-tiled.png)](../workflow/detailer-vae-tiled.png)

* `Upscale Image By` makes the picture 1024x1536. Both `FaceDetailer` nodes redraw the face at `denoise` 0.4 with `guide_size` 768 and `max_size` 1536, so the VAE encodes and decodes a crop of 1096x1536.
* The upper `FaceDetailer` has no hook: the VAE takes the crop in one piece. The lower one gets the hook with `vae_encode_mode` and `vae_decode_mode` set to `tiled`: the VAE takes the crop in tiles of 512 pixels that overlap by 64.
* The previews show `cropped_refined` of each. The two look the same. They are not identical pixel for pixel, but the difference does not show.
* Tiling lowers the memory that the VAE needs for a large crop, because the memory follows the tile, not the crop. It is slower than one piece. Use it when the VAE runs out of GPU memory on a large crop, and take the largest tile your GPU holds.

The options:

* `vae_encode_mode`, `vae_decode_mode`: `inherit` (the default) sets nothing, and the Detailer's own `tiled_encode` and `tiled_decode` switches decide, with tiles of 512 and an overlap of 64. `disabled` takes the crop in one piece, also when a switch or another hook asks for tiles. `tiled` uses `vae_tile_size` and `vae_tile_overlap`.
* Encoding and decoding are set apart. `vae_encode_mode` `disabled` with `vae_decode_mode` `tiled` keeps the ordinary encode and tiles the decode.
* `vae_tile_size` and `vae_tile_overlap` are shared by encoding and decoding. They apply only when one of the two modes is `tiled`.
* The overlap is cut to a quarter of the tile, because the encoder also runs passes with tiles of half the size: 512 with 256 uses 128. An overlap of 0 stays 0.
* With `inpaint_model` on, tiled encoding tiles both encodes of the inpaint conditioning.
* A decode in one piece that fails is tried again in tiles.

## Return the crops at the sampled size

[![cropped_refined at the size of the crop and at the size it was sampled at](../workflow/detailer-upscaled-crops.png)](../workflow/detailer-upscaled-crops.png)

* Both `FaceDetailer` nodes redraw the face of the 512x768 picture at `denoise` 0.5 with the same settings. Only the lower one has the hook, with `return_upscaled_crops` on.
* The Detailer enlarges the crop to its working size, samples it there, and scales the result back to the size of the crop before it pastes it.
* The upper `cropped_refined` is 340x476, the size of the crop in the picture. The lower one is 728x1024, the size the face was sampled at: `guide_size` 512 for the bbox, held to `max_size` 1024.
* Take the option to see or save a refined area at the resolution it was made at.
* Only `cropped` and `cropped_refined` change. The pasted `image`, the alpha crops (`cropped_refined_alpha`, or `cropped_enhanced_alpha` on `FaceDetailer`), the mask and the `SEGS` are the same with and without the option. The crop lists keep their order.

## Combine options after checking them separately

One hook node can set all three options at once, for example `return_by_cycle_step` with a tiled VAE. To add the options to a Detailer that already has a hook, put the old hook on `hook1` of a `DetailerHookCombine`, the options hook on `hook2`, and connect the Combine to `detailer_hook`.

* When two options hooks meet in `DetailerHookCombine`, each value that both set comes from `hook2`, including an explicit `False` or `disabled`.
* `return_by_cycle_step` and `return_upscaled_crops` are always set, also when they are off. An options hook at `hook2` therefore decides both.
* A VAE mode at `inherit` sets nothing, so it leaves the mode of the other hook in place. The tile size and overlap are set only by a hook with a `tiled` mode.
* An ordinary hook sets no options and does not change those of an options hook.

## Output and execution behavior

With `return_by_cycle_step` on:

* Each picture of the batch holds the same-numbered cycle of every area. The areas are refined one after the other, and a later area starts from the last cycle of the areas before it. The pictures are not separate runs with a smaller `cycle`.
* `cropped_refined`, the alpha crops and the `SEGS` hold the last cycle only. `FaceDetailer` repeats its mask for each cycle.
* An empty detection, a skipped area or `ImpactDummyInput` in place of the model leaves the input picture in every cycle. A hook that skips sampling, such as the Lama hook, puts its result into every cycle. The batch always has one picture per cycle.
* `Detailer (SEGS) with auto retry` returns the cycles of the try it keeps. It decides on a retry by the last cycle of each try.
* Each cycle is sampled once. The latent of each earlier cycle is kept in CPU memory and decoded at the end, so the Detailer decodes more and holds more pictures than with the option off. Decode and paste hooks run for each cycle, so a preview hook shows more updates.
