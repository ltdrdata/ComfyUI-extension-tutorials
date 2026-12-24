# Images and batches

The nodes on this page bring pictures into a workflow and reshape batches. They load the pictures of a folder, keep a picture inside the workflow, change the number of items in a batch, split a batch into single items, and make masks from a color map. A workflow needs them to work through a folder of pictures, to share a workflow together with its input picture, or to treat one item of a batch apart from the others.

What a batch and a list are is explained in [Lists and batches](../../ComfyUI-Impact-Pack/tutorial/lists.md#a-list-or-a-batch) of the Impact Pack tutorial.

## The smallest example

1. Save the three pictures [1.png](../images/inputs/numbers/1.png), [2.png](../images/inputs/numbers/2.png) and [10.png](../images/inputs/numbers/10.png) into one folder, such as `D:\pictures\numbers`. They have three sizes, and 2.png has a transparent disc at the top.
2. Save the picture below and drag it onto the canvas.
3. Type the full path of your folder into `directory` of both loaders. The picture shows `/path/to/numbers` there.
4. Click **Run**.

[![A batch and a list from one folder](../workflow/load-image-dir.png)](../workflow/load-image-dir.png)

* `Load Image Batch From Dir (Inspire)` (`LoadImagesFromDir //Inspire`) loads the three pictures as one batch.
  * Every picture of the batch has the size of the first picture, 1.png: 512 x 512. A picture of another shape is cut at the center to the shape of the first and then scaled. 10.png loses its left and right edges, 2.png its top and bottom.
  * `count` shows 3.
* `Load Image List From Dir (Inspire)` (`LoadImageListFromDir //Inspire`) loads the same pictures as a list. Each picture keeps its size, and the nodes after the loader run once for each picture.
* Both loaders use `sort_method` `Numerical (ASC)`, so the order is 1.png, 2.png, 10.png.
* The masks are white where a picture is transparent. Only 2.png has transparent pixels.
  * In the list, 1.png and 10.png have an empty mask of 64 x 64, and 2.png a mask of its own size.
  * In the batch, every mask has the size of the batch. `batch masks` shows the three masks side by side, and only the middle one, of 2.png, has white. That mask is cut at the center and scaled like its picture, so its disc lies over the disc of the picture.

## Load pictures from a folder

`Load Image Batch From Dir (Inspire)` and `Load Image List From Dir (Inspire)` have the same widgets. Use the batch loader when the next node needs all pictures in one batch and the pictures have one size. Use the list loader when the pictures differ in size, or when each picture goes through the workflow on its own. The list loader keeps the frames of an animated file together as one batch, and the nodes after it run once for each file: see [Animated files](#animated-files).

### The folder

* `directory` takes the full path of a folder, such as `D:\pictures\numbers` on Windows or `/path/to/numbers` on Linux and macOS.
* A relative path is read from the folder in which ComfyUI was started, not from the `input` folder of ComfyUI.
* The loaders read the files that end in `.png`, `.jpg`, `.jpeg` and `.webp`, in any letter case. Other files and subfolders are skipped.
* The folder is read when the node runs. A workflow loaded on another computer needs the folder there, under the path that `directory` names.

### The order of the files

`sort_method` sets the order in which the pictures are loaded.

| `sort_method` | Order of 1.png, 2.png and 10.png |
| --- | --- |
| `None`, the default | the order in which the file system lists the files. It can differ from one computer to another. |
| `Alphabetical (ASC)` | 1.png, 10.png, 2.png |
| `Numerical (ASC)` | 1.png, 2.png, 10.png |
| `Datetime (ASC)` | the oldest file first, by the time the file was last modified |

* The `(DESC)` options give the reverse order.
* `Numerical` sorts by the first number in the name of a file. Files without a number in the name come last.
* Pick a sort when the order matters. With `None`, this folder can come as 2.png, 10.png, 1.png.

### Which pictures to load

`start_index` and `image_load_cap` select a part of the sorted files. The workflow below loads two photos of a folder and turns them into oil paintings.

1. Save the four photos [photo-1.png](../images/inputs/photos/photo-1.png), [photo-2.png](../images/inputs/photos/photo-2.png), [photo-3.png](../images/inputs/photos/photo-3.png) and [photo-10.png](../images/inputs/photos/photo-10.png) into one folder, such as `D:\pictures\photos`.
2. Drag the picture below onto the canvas, and type the full path of the folder into `directory` of both loaders. The picture shows `/path/to/photos` there.
3. Click **Run**.

[![Two photos of a folder as a list, turned into oil paintings, and the same two photos as a batch](../workflow/load-image-dir-order.png)](../workflow/load-image-dir-order.png)

* `sort_method` `Numerical (ASC)` puts the folder in the order photo-1.png, photo-2.png, photo-3.png, photo-10.png: a fox, a lighthouse, farmhouses in the hills and a woman in a sunflower field.
* `start_index` is the position of the first file to load, in the sorted order. The first file is 0, so `start_index` 2 starts at photo-3.png.
* `image_load_cap` is the largest number of files to load. With 2, both loaders load photo-3.png and photo-10.png. 0 loads all files from `start_index` on.
* With `Alphabetical (ASC)` the order is photo-1.png, photo-10.png, photo-2.png, photo-3.png, and the same settings load photo-2.png and photo-3.png.
* `Load Image List From Dir (Inspire)` gives the two photos as a list, each at its own size: the farmhouses at 768 x 512, the woman at 512 x 768. `VAE Encode`, `KSampler` and `VAE Decode` run once for each photo, and each comes out as an oil painting at its own size. The workflow uses the SD1.5 checkpoint `dreamshaper_7.safetensors` with `denoise` 0.55.
* `Load Image Batch From Dir (Inspire)` gives the same two photos as one batch. The first loaded picture sets the size of the batch, here the 768 x 512 of photo-3.png, so photo-10.png is cut at the center to that shape and loses its top and bottom. Use the list loader when the pictures of a folder differ in size.
* In the batch loader, `start_index` -1 loads only the last file. The list loader starts at 0.

### Animated files

The loaders load every frame of an animated WEBP or PNG file, as `Load Image` of ComfyUI does.

* The batch loader puts the frames into the batch in the place of their file.
* The list loader gives one item for each file. The item of an animated file is the batch of its frames.
* `start_index` and `image_load_cap` count files, not frames. In a folder of a still picture, an animated file of three frames and another still picture, `start_index` 1 and `image_load_cap` 2 give four pictures.

The workflow below loads a folder of a still picture, an animated file and another still picture with both loaders.

1. Save [1.png](../images/inputs/animated/1.png), [2.webp](../images/inputs/animated/2.webp) and [3.png](../images/inputs/animated/3.png) into one folder, such as `D:\pictures\animated`. 2.webp is an animation of three frames.
2. Save the picture below and drag it onto the canvas. Type the full path of your folder into `directory` of both loaders. The picture shows `/path/to/animated` there.
3. Click **Run**.

[![A folder with an animated file, as a batch of five pictures and as a list of three items](../workflow/load-image-dir-animated.png)](../workflow/load-image-dir-animated.png)

* `Load Image Batch From Dir (Inspire)` gives a batch of five pictures: 1.png, the three frames of 2.webp, and 3.png. `count` shows 5, and `image_paths_json` names the three files.
* `Load Image List From Dir (Inspire)` gives a list of three items. Its preview shows the same five pictures.
* `Get Image Size` of ComfyUI runs once for each item of the list. `batch_size of each item` shows 1, 3 and 1: the item of 2.webp holds its three frames.
* `FILE PATH` gives three paths, one for each file.

### Outputs

| Output | Batch loader | List loader |
| --- | --- | --- |
| pictures | `images`: one batch at the size of the first picture | `IMAGE`: a list with one item for each file, each at its own size |
| masks | `masks`: one batch of masks | `MASK`: a list of masks |
| number of pictures | `count`, with every frame counted | none |
| paths | `image_paths_json`: one text that holds a JSON list of the paths, one for each file | `FILE PATH`: a list of texts, one path for each file |

* A mask is white where the picture is transparent and black where it is opaque.
* A picture without an alpha channel gives an empty mask of 64 x 64.
* Each frame of an animated file has a mask of its own. In the list, the masks of an animated file are one batch of masks.
* In the batch loader, when one picture has an alpha channel, every mask is cut at the center and scaled to the size of the first picture, as its picture is. When no picture has one, the masks stay at 64 x 64.
* A path is `directory` and the name of the file. For the first example `image_paths_json` is this text:
  ```text
  ["/path/to/numbers/1.png", "/path/to/numbers/2.png", "/path/to/numbers/10.png"]
  ```

### load_always

* With `load_always` disabled, the loader reads the folder again only when one of its widgets changes. A picture that you add to the folder is not loaded by the next **Run**: ComfyUI reuses the result of the last run.
* With `load_always` enabled, the loader reads the folder at every **Run**.
* For example, after a fourth picture is added to the folder, the next **Run** gives `count` 3 with `load_always` disabled, and 4 with it enabled.

### Errors

* A folder that does not exist stops the run with `Directory '/path/to/numbers' cannot be found.`.
* A folder without any file stops the run with `No files in directory '/path/to/numbers'.`.
* A still picture that opens but cannot be read to its end, such as a PNG file that was cut short, stops both loaders. The message names the file: `Cannot read '/path/to/numbers/2.png': image file is truncated`.
* When no picture is left to load, because the folder holds no picture file or `start_index` is past the last file:
  * the batch loader stops with `No picture to load in directory '/path/to/numbers' from start_index 0.`.
  * the list loader returns an empty list, and the next node stops instead, such as `Preview Mask` with `MaskPreview.execute() missing 1 required positional argument: 'mask'`.

## Keep a picture in the workflow

`Load Image (Inspire)` (`LoadImage //Inspire`) loads a picture as ComfyUI's `Load Image` does, and keeps the picture inside the workflow. A workflow saved with it runs on another computer that does not have the file.

[![A picture held in the workflow](../workflow/load-image-inspire.png)](../workflow/load-image-inspire.png)

* Drop the picture above onto the canvas and click **Run**. The node returns a photo of a bowl of fruit, though your `input` folder has no such file.
* The node keeps the picture in `image_data`, as the text of a PNG file (a data URL). **Run** reads only `image_data`. The file that `image` names is not read.
* **Workflow** > **Export**, **Workflow** > **Save**, and the workflow that `Save Image` writes into its pictures keep `image_data`.
* `IMAGE` is the picture. `MASK` is white where the picture is transparent. A picture without an alpha channel gives an empty mask of 64 x 64.
* The page copies the picture through the browser. Transparent pixels keep their color in `IMAGE`, as with ComfyUI's `Load Image`. Where the browser has no WebGL or the picture is over the size limit of the GPU, fully transparent pixels come out black and almost transparent ones in a wrong color. A workflow saved with such a picture keeps those pixels as they are until you pick the file again.

### Putting a picture into the node

* A new node takes the first picture of the `input` folder, in the order of the file names, and holds it.
* The node takes another picture in two ways, and **Run** returns that picture:
  * Pick a file in `image`.
  * Click **choose file to upload** and choose a file. `image` then shows its name.
* With Nodes 2.0 the node keeps a picked picture at its own size.

### On another computer

* Where the `input` folder has no file of the name in `image`, the node returns the held picture. The page frames the node in red and shows **Media input missing**: `Load Image //Inspire is missing a required media file.` **Run** works all the same.
* Where the `input` folder has a file of the name in `image`, the node keeps the picture it holds.
* Pick `#DATA`, the last option of `image`, before you share the workflow. The node keeps the picture it holds, the page shows no warning on the other computer, and no file there replaces the picture. The examples on this page use `#DATA`.

### What it costs

* `image_data` is the PNG file that the browser makes of the picture, written as text. A photo of 768 x 512 that is 575 KB as a PNG file became 1,183,346 characters, twice the size of the file.
* The ComfyUI frontend writes the value of every widget twice into a saved workflow, so `image_data` is there twice. Exported with that photo, the workflow was 2.4 MB.
* A picture saved by a run holds the workflow and the prompt, so the photo three times. The example picture above is 3.1 MB.
* Every **Run** sends the held picture to the server with the prompt.

## Change the batch size

`Change Image Batch Size (Inspire)` (`ChangeImageBatchSize //Inspire`) and `Change Latent Batch Size (Inspire)` (`ChangeLatentBatchSize //Inspire`) give a batch the number of items that `batch_size` sets. A larger `batch_size` repeats the last item, and a smaller one keeps the first items: with `batch_size` 5 a batch 1, 2, 3 becomes 1, 2, 3, 3, 3, and with `batch_size` 2 it becomes 1, 2.

Save [photo-10.png](../images/inputs/photos/photo-10.png) into the `input` folder of ComfyUI, then drag the picture below onto the canvas.

[![Four variations of one photo in one run, and the first two of them upscaled](../workflow/change-batch-size.png)](../workflow/change-batch-size.png)

* `Load Image` loads the photo of a woman in a sunflower field, and `VAE Encode` turns it into one latent.
* `Change Latent Batch Size (Inspire)` with `batch_size` 4 repeats that latent, so that `KSampler` samples four latents in one run. Each latent gets its own noise, and `denoise` 0.65 makes four variations of the photo. The workflow uses the SD1.5 checkpoint `epicrealism_naturalSinRC1VAE.safetensors`.
* `Change Image Batch Size (Inspire)` with `batch_size` 2 keeps the first two of the four pictures, and only these two go through `Upscale Image (using Model)`. With `4x-UltraSharp.pth` they come out at 2048 x 3072. Select an upscale model that you have.
* `mode` has one option, `simple`, which works as above.
* `Change Latent Batch Size (Inspire)` also takes a video latent, such as that of `Empty Hunyuan Video 1.0 Latent`, and repeats or keeps whole videos.
* A noise mask with one mask for each latent changes with the latents: an added copy takes the mask of the latent it copies, and a smaller `batch_size` keeps the masks of the kept latents. One mask for the whole batch stays as it is.
* A smaller `batch_size` also keeps only the batch indexes of the kept latents, such as those of `Get Latent From Batch`, so each latent keeps the noise of its index.
* ComfyUI's `Repeat Image Batch` and `Repeat Latent Batch` repeat a whole batch. These nodes repeat only the last item.

## Split a batch

`Image Batch Splitter (Inspire)` (`ImageBatchSplitter //Inspire`) and `Latent Batch Splitter (Inspire)` (`LatentBatchSplitter //Inspire`) put the items of a batch on separate outputs, so that each item can go to other nodes.

### Image Batch Splitter

The workflow below reads the folder of photos from [Which pictures to load](#which-pictures-to-load). Type the path of that folder into `directory`.

[![Image Batch Splitter: the first two photos of a batch go two different ways](../workflow/image-batch-splitter.png)](../workflow/image-batch-splitter.png)

* `Load Image Batch From Dir (Inspire)` with `image_load_cap` 3 loads photo-1.png, photo-2.png and photo-3.png as one batch: the fox, the lighthouse and the farmhouses.
* The node has one output for each of the first `split_count` items, and one more output, `remained`. With `split_count` 2:
  * `image 1`, the fox, goes to a `KSampler` with a prompt of a snowy winter forest at `denoise` 0.75, and comes out as the fox in winter.
  * `image 2`, the lighthouse, goes to another `KSampler` with a prompt of a stormy sea at `denoise` 0.65, and comes out under storm clouds, with waves crashing on the rocks.
  * `remained` gives the rest of the batch as one batch, here photo-3.png.
* Every output shows its own name, the first one `image 1`.
* The outputs change on the canvas when you change `split_count`. A new node has `split_count` 4: four numbered outputs and `remained`.
* An output for which the batch has no picture, and `remained` when nothing remains, gives a black picture of 64 x 64. With `split_count` 3 on this batch of three, `image 3` gives photo-3.png and `remained` gives that black picture.
* With `split_count` 0, the node has only `remained`, and it gives the whole batch.
* An output can stay unconnected.
* When `split_count` grows, the new outputs are added before `remained`, and each link stays on its position. A link from `remained` then comes from the next numbered output and no longer carries the rest. When `split_count` shrinks, the outputs at the end are removed with their links.
* ComfyUI's `Get Image from Batch` takes one picture, or `length` pictures, out of a batch from `batch_index` on.

### Latent Batch Splitter

`Latent Batch Splitter (Inspire)` works the same way with a latent batch. Its outputs are `latent 1`, `latent 2`, and so on, and `remained`.

[![Latent Batch Splitter: sample one latent of a batch again](../workflow/latent-batch-splitter.png)](../workflow/latent-batch-splitter.png)

* The first `KSampler` makes a batch of three pictures of a small tree made of cloud in a glass ball, at 1024 x 768.
* `Latent Batch Splitter (Inspire)` with `split_count` 3 puts each latent on its own output.
* `Upscale Latent By` makes `latent 3` 1.5 times larger with `bislerp`, and the second `KSampler` samples it again at `denoise` 0.5. The result is the third picture of the batch at 1536 x 1152, with finer branches and bark.
* The workflow uses the SDXL checkpoint `MOHAWK_v20BackedVAE.safetensors`, 25 steps and `dpmpp_2m_sde` with `karras`. Select an SDXL checkpoint that you have.
* An output for which the batch has no latent, and `remained` when nothing remains, gives an empty latent of 8 x 8, the latent of a 64 x 64 picture.
* Each latent keeps its own noise mask and batch index on its output, and `remained` those of the latents it holds, as with `Get Latent From Batch`.
* ComfyUI's `Get Latent From Batch` takes one latent, or `length` latents, out of a batch from `batch_index` on.

## Masks from a color map

`Color Map To Masks (Inspire)` (`ColorMapToMasks //Inspire`) makes one mask for each color of a picture. `Select Nth Mask (Inspire)` (`SelectNthMask //Inspire`) takes one mask out of a batch of masks.

[![Color Map To Masks and Select Nth Mask: the mountain lake in autumn](../workflow/color-map-to-masks.png)](../workflow/color-map-to-masks.png)

* `Load Image` loads [color-mask-mountain-lake.png](../images/inputs/color-mask-mountain-lake.png), the color mask of [Color masks](RegionalPrompts.md#color-masks). Save it into the `input` folder of ComfyUI first.
* `Color Map To Masks (Inspire)` counts the pixels of each color, keeps the colors that have at least `min_pixels` pixels, takes up to `max_count` of them, the color with the most pixels first, and returns one mask for each color as one batch. Here the batch holds four masks: the lake (122880 pixels), the sky (116245), the mountains (110970) and the forest (43121).
* Four `Select Nth Mask (Inspire)` nodes take the masks at `idx` 0 to 3. Each mask goes to a mask preview titled with its region, and to a `Regional Conditioning Simple (Inspire)` with the prompt of that region.
* The regions ask for `a calm dark blue lake reflecting the golden trees`, `a clear blue sky with a few white clouds`, `a high wall of rocky mountain peaks with fresh snow` and `a forest of golden autumn larches on the lake shore`, each followed by `, landscape photograph of a mountain lake`. `Combine Conditionings` of the Impact Pack joins them with the prompt for the whole picture, `landscape photograph of a mountain lake in the alps in autumn, sunny day`.
* `KSampler` samples 768 x 512 with epiCRealism in 30 steps of `dpmpp_2m_sde` with `karras` at `cfg` 7, with the seed 1.
* The result is the lake of [Color masks](RegionalPrompts.md#color-masks) in autumn: golden larches along the shore, rocky peaks with fresh snow under a blue sky with a few white clouds, and a calm dark lake that mirrors the golden trees and the peaks.

* `Color Map To Masks (Inspire)` needs no color codes: it finds the colors itself, and `Select Nth Mask (Inspire)` picks a mask by its place in the batch.
* `Select Nth Mask (Inspire)` returns the mask at `idx`. The first mask is 0, the color with the most pixels. A white or black ground is a color like any other and gets a mask.
* An `idx` past the last mask stops the run with an `index ... is out of bounds` error.
* `min_pixels` is the number of pixels a color needs to get a mask. It leaves out colors of a few stray pixels.
* `max_count` is the largest number of masks. With `max_count` 2 the batch above would hold only the lake and the sky. `max_count` 0 keeps no color.
* A color counts only where the pixels have exactly that color. A picture with soft edges or JPEG noise holds many colors of a few pixels each, and `min_pixels` leaves them out. Draw color maps with hard edges and save them as PNG.
* The node uses only the first picture of `color_map`. A batch of two pictures with three colors gives three masks, those of the first picture.
* A batch of more than one picture writes a warning to the log that only the first picture is used. A single picture writes none. The warning changes nothing.
* When no color has `min_pixels` pixels, the node returns one empty mask.
* For regional prompts, `Regional Prompt By Color Mask (Inspire)` and `Regional Conditioning By Color Mask (Inspire)` take the color map and a color directly. See [Regional prompts](RegionalPrompts.md).
