## Batching with Detailer

A batch holds several images in one value, and a node gets the whole batch in one run. A list holds separate values, and a node runs once for each of them. [Lists and batches](lists.md#a-list-or-a-batch) explains both. A `SEGS` belongs to one image, so most Detailer nodes take one image at a time. Turn a batch into a list, and such a node runs once for each image.

* These nodes stop with the error `does not allow image batches` on a batch of more than one image: `Detailer (SEGS)`, `Detailer (SEGS) with auto retry`, `DetailerDebug (SEGS)`, `Detailer (SEGS/pipe)`, `DetailerDebug (SEGS/pipe)`, `MaskDetailer (pipe)` and `SEGSDetailer`. The error links to this page.
* The detector nodes, such as `BBOX Detector (SEGS)`, take one image as well ([Detectors](detectors.md#bbox-detector-segs-and-segm-detector-segs)).
* `FaceDetailer` and `FaceDetailer (pipe)` take a batch. They detect and refine each image on its own, with `seed` plus the place of the image in the batch, and return a batch. A warning in the log says that they are not meant for video.
* `Detailer For Video (SEGS/pipe)` and `SEGSDetailer For Video (SEGS/pipe)` take a batch as the frames of one video ([Detailers for video](detailers.md#detailers-for-video)).

### Rebatch Latents

* ComfyUI's `Rebatch Latents` with `batch_size` 1 splits a batch of latents into a list of single latents.
* Put it right before `VAE Decode`. The sampler still samples the whole batch at once, and `VAE Decode` runs once for each latent and gives a list of images.
* Every node after it runs once for each image.

### Image Batch to Image List

* `Image Batch to Image List` (`ImpactImageBatchToImageList`) splits a batch of images into a list. Put it after `VAE Decode`, just before the detector and the Detailer.

[![A batch of two pictures through a detector and DetailerDebug (SEGS/pipe)](../workflow/batching-detailer.png)](../workflow/batching-detailer.png)

* `KSampler (pipe)` samples a batch of two pictures with epiCRealism (an SD1.5 fine-tune): a man in a grey suit and a woman in a white summer dress walking on a park path, at 768x512. `Upscale Image (using Model)` with `RealESRGAN_x2.pth` makes both twice as large, and `Image Batch to Image List` turns the batch into a list of two images.
* `BBOX Detector (SEGS)` and `DetailerDebug (SEGS/pipe)` then run once for each picture. The detector finds the faces of that picture only, and the Detailer refines them in it with `denoise` 0.5.
* The crop outputs of the two runs form one list: `cropped` holds the four faces of both pictures before, `cropped_refined` the same faces after. The faces, rough and blurred at this size, come out sharp, with clean eyes and mouths.
* `Image List to Image Batch` joins the two refined pictures into one batch again, which the large preview shows.


## Image List to Image Batch

* `Image List to Image Batch` joins the items of a list into one batch, for a node that wants a batch, such as one that saves an animation.
* An image of another size than the first is cropped and scaled to the size of the first. See [Lists and batches](lists.md#converting-between-list-and-batch).
