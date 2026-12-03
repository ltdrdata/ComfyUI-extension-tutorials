# Lists and batches

Several images, masks or other values can travel along one link in two forms: as a batch or as a list. The nodes on this page make lists and batches, turn one into the other, and take single items out of a list. A workflow needs them when images of different sizes go through one node, or when a node takes only one of the two forms.

## A list or a batch

* A **batch** is one value that holds several images or masks. A node gets the whole batch in one run.
  * All images of a batch have the same size. The nodes below that make a batch scale an image of another size to the size of the first.
* A **list** holds separate values. A node runs once for each item, and its results form a list again.
  * The items of a list can differ in size. A list can hold values of any type, such as conditionings, strings or `SEGS`.
  * When a node gets two lists of different lengths, it runs as often as the longer list has items. The shorter list repeats its last item.
  * A single value counts as a list of one item, so it goes with every item of a list.
* Some nodes take a whole list in one run: `Image List to Image Batch`, `Mask List to Mask Batch`, `Select Nth Item (Any list)`, `String List to String`, and the SEGS nodes `Assemble (SEGS)`, `Decompose (SEGS list)` and `Assemble (SEGS list)`.
* [Batching with Detailer](batching-detailer.md) explains which Detailer nodes take a batch, and how to give the others a list.

## Making a list or a batch

`Make Image List` (`ImpactMakeImageList`), `Make Image Batch` (`ImpactMakeImageBatch`), `Make Mask List` (`ImpactMakeMaskList`), `Make Mask Batch` (`ImpactMakeMaskBatch`) and `Make List (Any)` (`ImpactMakeAnyList`) put the values of their inputs together.

* Each starts with one input. Connecting the last input adds the next one: `image1`, `image2`, and so on. Disconnecting an input removes it.
* The list nodes make each input one item, in the order of the inputs. An input that is a batch stays one item.
* The batch nodes join all inputs into one batch. An input that is a batch adds all its images.
  * An image or mask of another size than the first is cropped at the center to the aspect ratio of the first, then scaled to its size.
* `Make List (Any)` takes values of any type. The first link sets the type of its inputs and its output.

[![A list and a batch of two images](../workflow/image-list-batch.png)](../workflow/image-list-batch.png)

* `Make Image List` and `Make Image Batch` get the same two images, one of 1024x576 and one of 768x512.
* The list keeps both sizes. In the batch, the second image is cropped and scaled to 1024x576.
* `Select Nth Item (Any list)` with `index` -1 takes the last image of the list. The batch is a single item, so on the batch the node returns the whole batch.
* The example images are [sam-two-people.png](../images/sam-two-people.png) and [combination-original.png](../images/combination-original.png).

[![The people of two photos cut out, as lists and as batches](../workflow/make-mask-list-batch.png)](../workflow/make-mask-list-batch.png)

* The two images of the example above each go through `SEGM Detector (combined)` with `segm/person_yolov8m-seg.pt`, which gives the mask of the people, and `InvertMask`, which turns it into the mask of the background.
* `Join Image with Alpha` makes the masked part of an image transparent, so each result holds the people of its image without the background.
* With `Make Image List` and `Make Mask List`, `Join Image with Alpha` runs once for each pair, and each cut-out keeps the size of its image.
* With `Make Image Batch` and `Make Mask Batch`, it runs once on the two batches. The second image and its mask are cropped and scaled to 1024x576 in the same way, so the mask still fits the image: the second cut-out loses its top and bottom edges, and its people come out larger.

[![Make List (Any) with three prompts, a picture for each](../workflow/make-any-list.png)](../workflow/make-any-list.png)

* `Make List (Any)` gets three prompts from ComfyUI's `Text` nodes and gives them as a list of strings. A fourth input `value4` waits for the next link.
* `CLIP Text Encode`, `KSampler` and `VAE Decode` run once for each item, and the preview shows a picture for each prompt: a lighthouse on a rocky island, a wooden cabin in a snowy forest, and a sailboat at sunset.
* The checkpoint is `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`.

## Converting between list and batch

* `Image Batch to Image List` (`ImpactImageBatchToImageList`) splits a batch into a list of single images.
* `Image List to Image Batch` joins all items of a list into one batch, with the same scaling as `Make Image Batch`.
  * When RGB and RGBA images are mixed, the batch is RGB.
  * An empty list gives no batch, and the nodes that need it do not run.
* `Mask Batch to Mask List` (`MasksToMaskList`) and `Mask List to Mask Batch` do the same for masks.

[![Two batches of different sizes in one list](../workflow/multibatch.png)](../workflow/multibatch.png)

* Two `KSampler (pipe)` nodes sample a batch of two images each from the same pipe, one at 512x768 and the other at 768x512: a young man and a young woman on a bench in a city street.
* `Image Batch to Image List` turns each batch into a list of two, and `Make Image List` puts both lists into one list of four images.
  * `Make Image List` takes no whole list. It runs once for each pair of items, so the list holds the images in the order 512x768, 768x512, 512x768, 768x512.
* `FaceDetailer (pipe)` then runs once for each image, at the size of that image, and refines the small faces. Its detailer pipe is the same basic pipe with the face detector, made by `BasicPipe -> DetailerPipe`.
* The model is `epicrealism_naturalSinRC1VAE` (an SD1.5 fine-tune).

[![Image List to Image Batch on the faces of two photos](../workflow/image-list-to-batch.png)](../workflow/image-list-to-batch.png)

* `Make Image List` puts two photos of different sizes into a list. `BBOX Detector (SEGS)` and `SEGSToImageList` run once for each photo and give one list with a crop of each face, each at its own size.
* `Image List to Image Batch` joins the crops into one batch. Every crop is cropped and scaled to the size of the first.
* The example images are [sam-two-people.png](../images/sam-two-people.png) and [combination-original.png](../images/combination-original.png).

[![Dilate Mask on each mask of a batch](../workflow/dilate-mask-each.png)](../workflow/dilate-mask-each.png)

* `SAMDetector (segmented)` returns in `batch_masks` a batch with the mask of each face. `Mask Batch to Mask List` turns the batch into a list of two masks.
* `Dilate Mask` runs once for each mask. `Mask List to Mask Batch` joins the two grown masks into a batch again.
* Up to V9.4, [Dilate Mask](masks.md#dilate-mask) takes one mask and needs the list. After V9.4 it takes the batch itself. The list is still the way to run a node that takes one mask once for each mask of a batch.

## Select Nth Item (Any list)

`Select Nth Item (Any list)` (`ImpactSelectNthItemOfAnyList`) returns one item of a list.

* `index` counts from 0. A negative `index` counts from the end: -1 is the last item.
* An `index` out of range returns the last item, without an error.
* A batch is a single item, so the node returns the whole batch. To take one image out of a batch, convert it with `Image Batch to Image List` first, or use ComfyUI's `Get Image from Batch`.
* The result is a single value, and the nodes after it run once.

[![Select Nth Item (Any list) on a list of faces](../workflow/select-nth-item.png)](../workflow/select-nth-item.png)

* `SEGSToImageList` gives a list with a crop of each face that `BBOX Detector (SEGS)` finds.
* With `index` 0, `Select Nth Item (Any list)` returns the first crop, the woman. With `index` -1 it returns the last, the man.
* The example image is [sam-two-people.png](../images/sam-two-people.png).

## Lists from SEGS

* `SEGSToImageList` returns a list with a picture of each SEG of a `SEGS`. The pictures can differ in size, so they come as a list.
  * The picture is the image that the SEG carries, or else the crop of `fallback_image_opt`. With neither, it is a black 64x64 image.
  * When `fallback_image_opt` has another size than the image of the `SEGS`, the SEGS are scaled to it first.
  * A `SEGS` without SEGs gives one black 64x64 image.
* `SEGS to Mask List` returns a list with a mask for each SEG. See [Working with SEGS](segs.md#segs-to-masks).
* For a list of `SEGS`, one for each image of a list, see [Decompose (SEGS list) / Assemble (SEGS list)](segs_list.md).

[![The crops and masks of SEGS as lists and as batches](../workflow/segs-lists.png)](../workflow/segs-lists.png)

* The `BBOX Detector (SEGS)` finds the two faces. `SEGSToImageList` returns a crop of each face, each at its own size.
* `Image List to Image Batch` joins the crops into a batch. The second crop is cropped and scaled to the size of the first.
* `SEGS to Mask List` returns a mask of each face, and `Mask List to Mask Batch` joins them into one batch.
* The example image is [sam-two-people.png](../images/sam-two-people.png).

## Combining conditionings

`Combine Conditionings` (`ImpactCombineConditionings`) and `Concat Conditionings` (`ImpactConcatConditionings`) put several conditionings into one. As with the Make nodes, connecting the last input adds the next one.

* `Combine Conditionings` puts the entries of all inputs side by side into one conditioning, as ComfyUI's `Conditioning (Combine)` does for two. Each prompt stays an entry of its own.
* `Concat Conditionings` appends the tokens of each further input to every entry of `conditioning1`, as ComfyUI's `Conditioning (Concat)` does. Each entry becomes one longer prompt. Everything else comes from `conditioning1`.
* `Concat Conditionings` uses only the first entry of each further input. When an input has more, the rest is dropped with a warning in the log.
* With one input connected, both nodes return it unchanged.

[![Combine Conditionings with three prompts, and Concat Conditionings adding a fourth to each](../workflow/combine-concat-conditionings.png)](../workflow/combine-concat-conditionings.png)

* `Prompt 1` is the whole room: `photo of a cozy living room with two armchairs, white walls, wooden floor`. ComfyUI's `Conditioning (Set Area)` gives `Prompt 2`, `a red velvet armchair`, the left half of the picture, and `Prompt 3`, `a blue velvet armchair`, the right half.
* `Combine Conditionings` joins the three into one conditioning of three entries, and each entry keeps its area: the red armchair stands on the left, the blue one on the right.
* `Concat Conditionings` appends `Prompt 4`, `at night, dark room lit by a warm floor lamp`, to every entry of that conditioning. The areas come from `conditioning1` and stay: the red armchair is still on the left and the blue one on the right, now in a dark room at night, lit by floor lamps.
* Both samplers use the same seed. The model is `SD1.5/epicrealism_naturalSinRC1VAE.safetensors`, with 28 steps of `dpmpp_2m_sde` and `karras`.
