# PreviewBridge: Nodes for supporting 'Clipspace' utilization

`Preview Bridge (Image)` (`PreviewBridge`) shows the picture that reaches it and passes it on, together with a mask that you paint on the picture in the MaskEditor of ComfyUI. The mask stays with the node from one run to the next, so the nodes after the bridge can redraw, cut out or detail the painted area.

* `Preview Bridge (Latent)` does the same with a latent, and puts the mask on the latent as its noise mask. See [Painting a noise mask](masks.md#painting-a-noise-mask).
* [Interactive SAM + PreviewBridge](sam_with_preview_bridge.md) makes the mask with the SAM Detector in place of a brush.
* The [video](https://www.youtube.com/watch?v=O3EjONCS-rU) shows an older version of ComfyUI.

## Painting a mask

1. Click **Run**. The bridge shows the picture. With `block` set to `if_empty_mask`, the nodes after the bridge do not run yet.
2. Right-click the bridge and choose **Open in MaskEditor | Image Canvas**.
3. Paint the area with the brush.
4. Click **Save**. The bridge shows the picture with the painted area.
5. Click **Run** again. The `MASK` output is the painted area, and the nodes after the bridge run.

* The context menu of the bridge also has **Open in SAM Detector**, which makes the mask with SAM. See [Interactive SAM + PreviewBridge](sam_with_preview_bridge.md).
* The MaskEditor has a brush, an eraser, and the buttons **Invert**, **Clear**, **Save** and **Cancel**. **Cancel** closes it without a change.

[![The context menu of the bridge](../workflow/preview-bridge-menu.png)](../workflow/preview-bridge-menu.png)

[![The MaskEditor](../workflow/preview-bridge-mask-editor.png)](../workflow/preview-bridge-mask-editor.png)

[![Preview Bridge (Image) with a painted area, redrawn by a second sampler](../workflow/preview-bridge-image.png)](../workflow/preview-bridge-image.png)

* `KSampler (pipe)` makes a rabbit in a red sleigh in a snowy forest, at 896 x 1152 with `SDXL/juggernautXL_juggernautX.safetensors`. The bridge shows it. Its `block` is `if_empty_mask`, so the first run stops there.
* The ears and the top of the head were painted in the MaskEditor and saved, as above.
* In the second run, `MaskDetailer (pipe)` takes the picture and the `MASK` of the bridge. It crops the painted area with the space around it (`crop_factor` 3), samples it at a larger size with `denoise` 0.75, and pastes back only the painted area, with a soft edge.
* `Edit BasicPipe` gives `MaskDetailer (pipe)` the pipe with the prompt `close-up photograph of a rabbit wearing a black gentleman top hat, snowy forest, detailed fur` in place of the first positive. The rabbit now wears a black top hat. The rest of the picture is unchanged.
* `MaskPreview` shows the painted area.
* The picture holds the workflow with a bridge that has no mask yet. A run of it stops at the bridge: paint the area and run again.

## The inputs and outputs

* `images`: the picture to show and pass on.
* `image`: the file that the bridge shows. A new bridge holds `$<node id>-0`, and the bridge sets it after a run and after **Save** in the MaskEditor. Do not edit it.
* `block`:
  * `never` (default): the run goes on, also without a mask.
  * `if_empty_mask`: when the mask is empty, the nodes after the bridge do not run. The run ends without an error. The nodes after the bridge run once a mask is painted.
* `restore_mask` decides what happens to a saved mask when a new picture reaches the bridge:
  * `never` (default): the new picture comes with an empty mask.
  * `always`: the last saved mask is put on every new picture.
  * `if_same_size`: the last saved mask is put on a new picture of the same size only.
  * `restore_mask` comes before `block`: a restored mask is not empty, so the run goes on.
* `alpha_as_mask`: how the alpha channel of an RGBA picture is read. See [RGBA images: alpha_as_mask](#rgba-images-alpha_as_mask).
* `IMAGE`: the picture.
* `MASK`: the painted area. Without a mask it is ComfyUI's empty mask, 64 x 64.

## Copy (Clipspace) and Paste (Clipspace)

The context menu of every node with a picture has **Copy (Clipspace)**, and that of the bridge **Paste (Clipspace)**.

* **Copy (Clipspace)** on a node keeps its picture. **Paste (Clipspace)** on the bridge puts that picture into the bridge.
* The next run passes the pasted picture on in place of the picture at `images`, until a new picture reaches `images`.
* Copy the result of the nodes after the bridge and paste it into the bridge to edit the same picture again: paint the next area, save, and run.

* In the workflow above, **Copy (Clipspace)** on `the painted area redrawn: a gentleman hat` and **Paste (Clipspace)** on the bridge put the picture with the hat into the bridge. The next run passed that picture on, with an empty mask, ready for the next area.
* **Paste (Clipspace)** appears in the menu only after a **Copy (Clipspace)**.

## A Preview Bridge without an image

* A Preview Bridge gets its image when the node itself is executed. Until then it has no image to open.
* Since V9.0.2, `Open in MaskEditor` and `Open in SAM Detector` show a notice on such a bridge in place of failing without a word.
* A run of the workflow does not always reach the bridge. An unconnected input, a bypass or a switch that routes around the bridge leaves it empty. Check these when the notice comes after a run.

## RGBA images: `alpha_as_mask`

`Preview Bridge (Image)` keeps its mask in the alpha channel of its preview file. An image that brings an alpha channel of its own can therefore be read in two ways, and `alpha_as_mask` (V8.31 or later) selects one.

* `disabled` (default): the alpha is part of the image.
  * The `IMAGE` output is the input, with its alpha.
  * The `MASK` output is empty until a mask is painted in the MaskEditor.
  * The node and the MaskEditor show the image over a checkerboard where it is transparent. The checkerboard is only in the preview and never in the `IMAGE` output.
* `enabled`: the alpha is the mask that the image brings, as `noise_mask` is for `Preview Bridge (Latent)`.
  * The transparent area is the `MASK` output from the first run, and the MaskEditor opens with it.
  * A mask saved in the MaskEditor replaces it, and the `IMAGE` output carries the current mask as its alpha.
  * A new image brings its own alpha. `restore_mask` restores nothing over it.
  * An alpha without any transparency brings no mask. The bridge then behaves as for an RGB image.

[![alpha_as_mask of Preview Bridge (Image)](../workflow/preview-bridge-alpha-as-mask.png)](../workflow/preview-bridge-alpha-as-mask.png)

* `Load Image` returns the alpha of a file as its `MASK` output and an `IMAGE` without alpha. `Join Image with Alpha` puts the two together again. A node that removes a background returns such an RGBA image directly.
* The example image is [preview-bridge-rgba.png](../images/preview-bridge-rgba.png).
* A workflow that relied on the alpha of an RGBA input becoming the mask of the bridge has to enable `alpha_as_mask`. Before V8.31 the bridge picked that alpha up as its mask from the second run on.
* An RGB image gives the same outputs with either setting.
* With `restore_mask` set to `always` or `if_same_size`, the bridge restores a saved mask on a new image. Before V8.31 it wrote that mask into the alpha of an RGBA input itself, so every other node that read the same image saw the mask of the bridge in place of the image's own alpha. The restored mask now stays in the preview file of the bridge.

