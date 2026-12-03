# Mask nodes

The mask nodes of the Impact Pack draw, combine and clean up masks, and cut the masks inside `SEGS`. Take them when one detector or the MaskEditor does not give the area you want, such as a face box narrowed to the silhouette, a body without its face, or a fixed rectangle of the picture. Two more nodes put a mask on a latent and take it off again, so that a sampler changes only part of a picture.

## Combining two masks

`Pixelwise(MASK & MASK)`, `Pixelwise(MASK - MASK)` and `Pixelwise(MASK + MASK)` take `mask1` and `mask2` and return one `MASK`. They have no options.

* `Pixelwise(MASK & MASK)` (`BitwiseAndMask`) keeps the pixels that are set in both masks.
  * It is meant for binary masks, with the values 0 and 1 only. For values in between the result is not always the smaller value. For example, 0.3 and 0.7 give about 0.14, and 1 and 0.7 give 0.5. Make a soft mask binary with `ToBinaryMask` first.
* `Pixelwise(MASK - MASK)` (`SubtractMask`) takes `mask2` away from `mask1`. Values below 0 become 0.
* `Pixelwise(MASK + MASK)` (`AddMask`) adds the two masks. Values above 1 become 1.
* The result has the size of `mask1`. A `mask2` of another size is stretched to the size of `mask1` first.
* A single mask goes with every mask of a batch. Two batches must hold the same number of masks. Otherwise the node returns `mask1` unchanged, and the ComfyUI log says so. With the Nodes 2.0 renderer, an orange note above the node says so too.
* Up to V9.3, the nodes returned `mask1` unchanged for masks of two sizes and for a single mask with a batch, without a warning. Up to V9.3.1, a mask that is not float32, such as a mask of another node pack, stopped them with an error.

[![Pixelwise(MASK & MASK), Pixelwise(MASK - MASK) and Pixelwise(MASK + MASK)](../workflow/mask-operations.png)](../workflow/mask-operations.png)

* `BBOX Detector (combined)` returns one mask with the box of each face, and `SEGM Detector (combined)` one mask with the silhouette of each person. `ToBinaryMask` makes the silhouettes binary for `Pixelwise(MASK & MASK)`.
* `Mask Rect Area (Advanced)` makes a mask of 1024 x 576, the size of the image, with a rectangle over its left half. So its mask has the size of the masks of the detectors, and nothing is stretched.
* `Pixelwise(MASK & MASK)` keeps the people inside the rectangle. `Pixelwise(MASK - MASK)` takes the face boxes away from the people. `Pixelwise(MASK + MASK)` puts the face boxes and the rectangle into one mask.
* The example image is [sam-two-people.png](../images/sam-two-people.png).
* The [hair restyling workflow](../workflow/hair-restyle.png) takes the SAM mask of the faces away from the CLIPSeg mask of the hair with `Pixelwise(MASK - MASK)`. `ToBinaryMask` makes the result binary, and `MASK to SEGS` turns it into `SEGS` for the Detailer.
  * It needs the `CLIPSeg` node, see [Combination with CLIPSeg](clipseg.md#clipsegdetectorprovider). Load a picture of your own in its `Load Image`, and select a checkpoint that you have.

## Drawing a rectangle

`Mask Rect Area` and `Mask Rect Area (Advanced)` make a mask with one rectangle. They have no input image.

* Each node draws its rectangle on a canvas below its widgets, on a grid with a line every 64 pixels of the mask. The bar under the canvas shows `blur_radius`, full at 255.
* `Mask Rect Area`: `x`, `y`, `width` and `height` are percent of the mask, from 0 to 100. The mask is always 512 x 512 pixels. For a mask at the size of your image, take `Mask Rect Area (Advanced)`.
  * As `mask2` of a `Pixelwise` mask node, the mask is stretched to the size of `mask1`, and the rectangle keeps its place in percent.
* `Mask Rect Area (Advanced)` (`MaskRectAreaAdvanced`): `x`, `y`, `width` and `height` are pixels. `image_width` and `image_height` set the size of the mask, and the canvas takes their shape.
  * A new node starts with a rectangle of 256 x 256 in a mask of 512 x 512.
* A rectangle that reaches over the edge of the mask is cut at the edge.
* `blur_radius` softens the edges of the rectangle with a Gaussian blur that reaches `blur_radius` pixels to each side. 0 gives hard edges.
* Each node keeps its values in its node properties and runs with them. A widget updates them when you change it.
  * A number linked to an input reaches the properties only from a node that shows the number in a widget, such as `ImpactInt`.
  * A number that another node computes during the run, such as a size from `ImpactImageInfo`, is ignored. The node keeps the value it had before the link. So type the size of your image into `image_width` and `image_height`.

[![Mask Rect Area and Mask Rect Area (Advanced)](../workflow/mask-rect-area.png)](../workflow/mask-rect-area.png)

* `Mask Rect Area` draws a rectangle 10 % from the left and 20 % from the top, 50 % wide and 60 % high, in a mask of 512 x 512.
* `Mask Rect Area (Advanced)` draws a rectangle of 352 x 448 pixels at `x` 480 and `y` 128, in a mask of 1024 x 576, the size of the photo. `blur_radius` 24 softens its edges.
* `Image Composite Masked` of ComfyUI puts the photo onto a black picture through that mask. The rectangle holds the woman, and its soft edges fade into the black.
* The example image is [sam-two-people.png](../images/sam-two-people.png).
* The pictures under [Combining two masks](#combining-two-masks) and [Flatten Mask Batch](#flatten-mask-batch) use these nodes too.

## Cleaning up a mask

These nodes take a `MASK` and return a `MASK` of the same size.

### ToBinaryMask

`ToBinaryMask` sets every value above `threshold` to 1 and every other value to 0.

* `threshold` counts from 1 to 255. The default 20 is 20/255. A value equal to `threshold` becomes 0.
* On a soft edge, a low `threshold` puts the hard edge further out, and a high one further in. Corners that a blur rounded stay round.
* Use it on a soft mask before `Pixelwise(MASK & MASK)` or `MASK to SEGS`, as the [CLIPSeg page](clipseg.md) does with the mask of CLIPSeg.

[![ToBinaryMask with threshold 20 and 230 on a soft mask](../workflow/to-binary-mask.png)](../workflow/to-binary-mask.png)

* `SEGM Detector (combined)` returns the silhouettes of the two people, and `Gaussian Blur Mask` makes their edges soft.
* With `threshold` 20, the edge is set where the blur has faded to about 8 %, so the silhouettes come out larger. With 230, it is set where the blur is still at about 90 %, so they come out smaller and the heads get thin.
* The example image is [sam-two-people.png](../images/sam-two-people.png).

### Dilate Mask

`Dilate Mask` (`ImpactDilateMask`) grows the mask with a square of `dilation` x `dilation` pixels, so each edge moves out by about half of `dilation`.

* A negative `dilation` shrinks the mask instead. 0 returns it unchanged.
* The square makes a grown mask boxy: a round shape such as a head gets square corners. A shrunk mask gets thin where it was narrow.
* Where the mask touches the edge of the picture, shrinking leaves it at the edge.
* After V9.4 it takes a batch too, and grows each mask of the batch. Up to V9.4 it takes one mask, and a batch of several masks stops it with `cannot select an axis to squeeze out which has size not equal to one`. There, turn the batch into a list with `Mask Batch to Mask List` first, as [Lists and batches](lists.md#converting-between-list-and-batch) shows.

[![Dilate Mask on a batch of two masks](../workflow/dilate-mask-batch.png)](../workflow/dilate-mask-batch.png)

* `SAMDetector (segmented)` returns in `batch_masks` a batch with the mask of each face, shown under `before`.
* `Dilate Mask` with 50 takes the batch and grows each of the two masks by about 25 pixels on each side, with square corners: the mask of the woman from 104 x 129 to 153 x 178 pixels, and the mask of the man from 108 x 168 to 157 x 217. The result is a batch of two masks again, shown under `after`.
* The example image is [sam-two-people.png](../images/sam-two-people.png).

### Gaussian Blur Mask

`Gaussian Blur Mask` (`ImpactGaussianBlurMask`) softens the edges of a mask with a Gaussian blur, for feathering.

* The blur is `kernel_size` x 2 + 1 pixels wide. A larger `sigma` blurs more strongly within that width. `kernel_size` 0 returns the mask unchanged.
* On a mask whose shorter side is not larger than that width, the width becomes about half of the shorter side.
* It blurs each mask of a batch.
* By default it runs on the CPU. With `gpu_gaussian_blur = True` in `impact-pack.ini` it runs on ComfyUI's compute device after a restart of ComfyUI. Keep it off when VRAM is short.

[![Dilate Mask and Gaussian Blur Mask on the mask of a person detector](../workflow/mask-dilate-blur.png)](../workflow/mask-dilate-blur.png)

* `SEGM Detector (combined)` returns the silhouettes of the two people. Each `Image Composite Masked` paints the red picture of `EmptyImage` onto the photo through one mask.
* `Dilate Mask` with 60 grows the silhouettes by about 30 pixels on each side. The heads get square corners.
* `Dilate Mask` with -60 shrinks them by about 30 pixels on each side. The heads become thin spikes. At the bottom of the picture the mask stays at the edge.
* `Gaussian Blur Mask` with a `kernel_size` of 50 and a `sigma` of 20 fades the red out over the edge.
* The example image is [sam-two-people.png](../images/sam-two-people.png).

### Flatten Mask Batch

`Flatten Mask Batch` (`ImpactFlattenMask`) joins all masks of a batch into one mask. A pixel is set when it is set in any mask of the batch.

* The result has values from 0 to 1, as its masks have. A soft edge stays soft.
* It is meant for binary masks. Values in between are joined bit by bit, so the result is not always the larger value.
* Up to V9.3, the result had values from 0 to 255, and a preview showed every value above 0 as white.

[![Flatten Mask Batch, Gaussian Blur Mask and ToBinaryMask make the mask that removes a hiker and his shadow from a photo](../workflow/mask-cleanup.png)](../workflow/mask-cleanup.png)

* The example image is [beach-hiker.png](../images/inputs/beach-hiker.png), a 768 x 512 photo of a hiker in a red jacket on a beach, made with epiCRealism. Put it in the `input` folder of ComfyUI.
* `SEGM Detector (combined)` with `segm/person_yolov8m-seg.pt` returns the silhouette of the hiker. His shadow, which runs from his feet to the bottom edge of the photo, is not part of it.
* `Mask Rect Area (Advanced)` draws a rectangle over the shadow: `x` 405, `y` 452, 160 x 60 pixels, in a mask of 768 x 512, the size of the photo.
* `Make Mask Batch` puts the two masks into one batch. `Flatten Mask Batch` joins them into one mask with the hiker and his shadow.
* `Gaussian Blur Mask` with a `kernel_size` of 30 and a `sigma` of 10 softens the edges. `ToBinaryMask` with a `threshold` of 20 makes them hard again further out. The mask grows by about 14 pixels on each side, with round corners, so that the inpaint also redraws the edge of the jacket and of the shadow.
* `SD1.5/epicrealism_v10-inpainting.safetensors`, the inpainting version of epiCRealism, redraws the photo inside that mask through `InpaintModelConditioning` and `KSampler` at `denoise` 1.0. The prompt is `photo of an empty sandy beach by the sea on a sunny day, footprints in the sand, calm blue sea, clear blue sky`, and the negative prompt starts with `person, people, man, woman, sign, flag, pole, post, object`.
* `the photo` and the result sit side by side at the same size. In the result the hiker and his shadow are gone, and the sand and the waves run on where he stood.
* Take an inpainting checkpoint to remove something. A plain checkpoint at `denoise` 1.0 tends to draw a new object in the shape of the mask, such as a wave or a sign.

`Dilate Mask (SEGS)` and `Gaussian Blur Mask (SEGS)` do what `Dilate Mask` and `Gaussian Blur Mask` do, to the mask of every SEG in a `SEGS`. See [Working with SEGS](segs.md#masks).

## Masks inside SEGS

A `SEGS` holds a mask for each SEG, together with its bbox, crop region, label and confidence. The four `Pixelwise` nodes with `SEGS` in their name change these masks one SEG at a time. Each SEG keeps its bbox, crop region, label and confidence, so the result goes to a Detailer as before. The plain mask nodes above take and return a `MASK`, which has no SEGs.

* `Pixelwise(SEGS & MASK)` (`ImpactSegsAndMask`) keeps, in the mask of every SEG, only the part that is also set in `mask`.
  * `mask` is a single mask at the size of the image of the `SEGS`. The same mask applies to every SEG. It is not stretched as in the plain mask nodes.
  * The [basic refine workflow](../workflow/basic-refine.png) narrows the face boxes of `BBOX Detector (SEGS)` to the mask of `SAMDetector (combined)` this way. `DetailerDebug (SEGS)` then redraws only the faces. The hair and the background inside the boxes stay as they were.
  * Its `wildcard` gives each face its own prompt, from left to right (`[ASC]` and `[SEP]`, see [Special syntax for Detailer wildcard](ImpactWildcard.md#special-syntax-for-detailer-wildcard)), so the man and the woman stay who they are at `denoise` 0.5.
* `Pixelwise(SEGS & MASKS ForEach)` (`ImpactSegsAndMaskForEach`) does the same with a batch of masks, one for each SEG. The first mask goes with the first SEG, the second with the second, and so on.
  * The `batch_masks` of `SAMDetector (segmented)` is such a batch, in the order of the SEGs it was given.
  * A SEG past the end of the batch is left out of the result.
* `Pixelwise(SEGS & SEGS)` (`BitwiseAndMaskForEach`) keeps, in each mask of `base_segs`, only the part that overlaps the masks of `mask_segs`.
* `Pixelwise(SEGS - SEGS)` (`SubtractMaskForEach`) removes, from each mask of `base_segs`, the part that overlaps the masks of `mask_segs`.
  * Both nodes join all masks of `mask_segs` into one mask first. A SEG of `base_segs` is not paired with one SEG of `mask_segs`.
  * Both `SEGS` must come from images of the same size.
* All four nodes keep every SEG, even one whose mask becomes empty. The only exception is a SEG past the end of the batch of `Pixelwise(SEGS & MASKS ForEach)`.
* All four nodes remove the ControlNet or IPAdapter that `ControlNetApply (SEGS)` or `IPAdapterApply (SEGS)` put on a SEG. Apply `ControlNetApply (SEGS)` or `IPAdapterApply (SEGS)` after the `Pixelwise` node.
* The three `&` nodes keep the values of one mask inside the other when the other mask is binary. Where both masks have values between 0 and 1, the result is not always the smaller value.
* To give a mask from the plain mask nodes to a Detailer, turn it into `SEGS` with [MASK to SEGS](detectors.md#mask-to-segs).

[![Pixelwise(SEGS & MASK), Pixelwise(SEGS & MASKS ForEach), Pixelwise(SEGS & SEGS) and Pixelwise(SEGS - SEGS)](../workflow/mask-segs-operations.png)](../workflow/mask-segs-operations.png)

* `BBOX Detector (SEGS)` finds the two faces, and `SEGM Detector (SEGS)` the two people. `SAMDetector (segmented)` makes a silhouette for each face. Its `combined_mask` holds both silhouettes, and its `batch_masks` holds one mask for each face.
* `Pixelwise(SEGS & MASK)` cuts each face SEG to `combined_mask`. `Pixelwise(SEGS & MASKS ForEach)` cuts each face SEG to its own mask of `batch_masks`.
  * With the two faces apart, both nodes give the same masks. They differ when the box of one face holds a part of the other face's silhouette. `Pixelwise(SEGS & MASK)` keeps that part, and `Pixelwise(SEGS & MASKS ForEach)` does not.
* `Pixelwise(SEGS & SEGS)` cuts the face SEGs to the silhouettes of the people. `Simple Detector (SEGS)` does the same inside when it gets a `segm_detector_opt`.
* `Pixelwise(SEGS - SEGS)` takes the face boxes away from the SEGs of the people.
* Each `SEGSPreview` shows the SEGs it gets, faded outside their masks.
* The example image is [sam-two-people.png](../images/sam-two-people.png).

## The noise mask of a latent

A `LATENT` can carry a noise mask. A sampler then changes only the masked area and keeps the rest of the picture. ComfyUI's `Set Latent Noise Mask` puts a `MASK` on a latent. `Preview Bridge (Latent)` puts on a mask that you paint.

### Painting a noise mask

`Preview Bridge (Latent)` (`PreviewBridgeLatent`) shows a latent as a picture. A mask that you paint on that picture goes out as the noise mask of the latent.

* Run the workflow once. The node shows the latent as a picture.
* Right-click the node, select `Open in MaskEditor`, paint the area to change, and click `Save`. Then run again.
* `LATENT` is then the input latent with the painted mask as its noise mask. `MASK` is the painted mask, at the size of the picture.
* Without a painted mask, `LATENT` is the input latent without a noise mask, and `MASK` is a white mask at the size of the latent, an eighth of the width and the height of the picture.
* `block`: `if_empty_mask` stops the nodes after the bridge until a mask is painted. `never` lets them run.
* The mask stays while the input latent stays the same. When the latent changes, such as with a new seed in the sampler before it, `restore_mask` decides:
  * `never` drops the mask.
  * `always` puts the last mask on the new latent.
  * `if_same_size` puts it on only when the new picture has the size of the mask.
* A latent that already has a noise mask, such as one from `Set Latent Noise Mask`, passes on with it. The picture shows the masked area transparent, and `MASK` is that noise mask.
* `vae_opt`: with a VAE linked, the picture is decoded with it. Without one, `preview_method` makes the picture.
  * The `Latent2RGB` methods compute a rough picture from the latent. The TAE methods decode it with the TAESD files of `models/vae_approx`.
  * Select the method of the model that made the latent. A method made for another number of latent channels, such as `Latent2RGB-SD15` on a FLUX.1 latent, stops the node with `The version of latent is not compatible with preview_method`.
* [PreviewBridge](previewbridge.md) explains the MaskEditor and `Preview Bridge (Image)`.

[![Preview Bridge (Latent) with a painted background, and Remove Noise Mask](../workflow/noise-mask-latent.png)](../workflow/noise-mask-latent.png)

* `Upscale Image` makes the photo 768 x 432, and `VAE Encode` turns it into a latent. `Preview Bridge (Latent)` shows the latent, decoded with the VAE of the checkpoint. Its `block` is `if_empty_mask`, so the first run stops there.
* Everything around the two people was painted in the MaskEditor before the second run. The bridge shows the painted area transparent, so the green of the node shows through around the people. Its `MASK` holds the painted area in white.
* Both samplers get a prompt of a park in autumn with red and orange leaves, the same seed and a `denoise` of 1.
* The sampler after the bridge redraws only the painted background: the two people now walk through an autumn park. They stay as they were.
* The sampler after `Remove Noise Mask` redraws the whole picture: an autumn park without the two people.
* The workflow uses the SD1.5 checkpoint `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`, with 28 steps of `dpmpp_2m_sde` and `karras`.
* The example image is [sam-two-people.png](../images/sam-two-people.png).
* The picture shows the page after the second run. The `image` widget of the bridge names the file that the MaskEditor saved, `clipspace-painted-masked-….png`, in the input folder of the machine that made the picture.
* The workflow inside the picture holds the `image` value of a new bridge instead, so it brings no painted mask. Dropped on ComfyUI, its first run shows the photo on the bridge and stops there. Paint the area around the people, save, and run it again.

### Remove Noise Mask

`Remove Noise Mask` (`RemoveNoiseMask`) takes a `LATENT`, not a mask. It returns the latent without the noise mask that `Set Latent Noise Mask` or `Preview Bridge (Latent)` put on it, so that a sampler after it is not limited to the mask.

* It has no options. A latent without a noise mask passes unchanged.

The workflow of [Painting a noise mask](#painting-a-noise-mask) shows a sampler with and without it:

[![Preview Bridge (Latent) with a painted background, and Remove Noise Mask](../workflow/noise-mask-latent.png)](../workflow/noise-mask-latent.png)

* The latent of `Preview Bridge (Latent)` carries the painted background as its noise mask. The sampler after the bridge redraws only the background, and the two people stay.
* `Remove Noise Mask` takes the noise mask off the same latent. The sampler after it redraws the whole picture, with the same prompt and seed: an autumn park without the two people.
