# Image Sender, Image Receiver, Latent Sender Latent Receiver
-----

A sender passes what it got to every receiver with the same `link_id`. The receiver gives it out in the next run, not in the run in which it was sent. The two nodes therefore carry a picture or a latent from one run to the next.

* Run a workflow again and again on its own result: the receiver gives the result of the last run, and the sender sends the new result.
* Split a long workflow into two parts that you run one after the other: the second part starts from what the first part sent.
* `ImpactValueSender` and `ImpactValueReceiver` do the same for numbers and texts. See [Logic and flow control](logic.md#impactvaluesender-and-impactvaluereceiver).
* The videos show an older version of the nodes: [Image Sender/Image Receiver](https://www.youtube.com/watch?v=AccoxDZIg3Y), [Latent Sender/Latent Receiver](https://www.youtube.com/watch?v=8Qh5n3hTUcg).

## How a picture gets from the sender to the receiver

1. `Image Sender` runs. It saves its pictures in the temp folder of ComfyUI, as `Preview Image` does, and shows them.
2. The page writes the file name of the first picture into the `image` box of each `Image Receiver` with the same `link_id`, and shows the picture on the receiver.
3. The next time you click **Run**, the receiver reads that file.

* The page does step 2, so a receiver gets nothing while the page is closed.
* A sender that ComfyUI takes from its cache, because nothing before it changed, does not run and sends nothing.
* A sender sends only the first picture of a batch.
* The sender reaches the receivers of the main graph, and in V9.4 or later also the receivers inside subgraphs.
* ComfyUI empties its temp folder when it starts. After a restart, a receiver that holds the name of a sent file stops the run with `Invalid image file`. `save_to_workflow` keeps the picture in the workflow instead.

## Image Sender

`Image Sender` (`ImageSender`) previews its pictures and sends the first one.

* `images`: the pictures to send.
* `filename_prefix`: the start of the file names in the temp folder. Default `ImgSender`.
* `link_id`: the number that pairs it with receivers. Every receiver with the same number gets the picture.
* The `images` output passes the pictures on unchanged, as ComfyUI's `Preview Image` does.

[![Image Sender sends the candidate picked from a batch, and the lower row enlarges it in the next run](../workflow/image-sender-batch.png)](../workflow/image-sender-batch.png)

* `ToBasicPipe` puts the checkpoint `SD1.5/epicrealism_naturalSinRC1VAE.safetensors` and the two prompts into one pipe. The upper row samples four candidates of an old fisherman in a yellow raincoat on a harbor pier at 512 x 768, and shows them in `four candidates, 512 x 768`.
* `Get Image from Batch` with `batch_index` 2 takes the third candidate, bottom left. `Image Sender` with `link_id` 1 shows it and sends it. Given the whole batch, the sender would send the first candidate.
* The lower row starts at `Image Receiver` with `link_id` 1. `Upscale Image By` enlarges the picture by 1.5, and `KSampler (pipe)` samples it again with `denoise` 0.45. `the picked candidate, enlarged to 768 x 1152` shows the third candidate with more detail in the face, the beard and the raincoat.
* To make it yourself:
  1. Mute the lower row (Ctrl+M) and click **Run**. The upper row makes the four candidates, and the sender sends the one that `batch_index` picks.
  2. To pick another candidate, set `batch_index` and click **Run**. Only `Get Image from Batch` and the sender run again; the candidates come from the cache.
  3. Turn `save_to_workflow` of the receiver on, unmute the lower row and click **Run**. The lower row enlarges the candidate that the receiver holds.
* The receiver holds the third candidate in `image_data`, so the workflow in the picture does not need the sent file. Dropped on the canvas and run, also after a restart of ComfyUI, it gives the same four candidates, sends the third one again, and gives the same enlarged picture.
* To enlarge another candidate, set `batch_index`, click **Run**, and click **Run** once more: the receiver gives the new candidate in the run after the one that sent it.

## Image Receiver

`Image Receiver` (`ImageReceiver`) gives the picture it holds as `IMAGE` and `MASK`.

* `image`: a picture of the input folder of ComfyUI, as in `Load Image`. A sender replaces it with the file it sent, as `<file name> [temp]`. Pick the picture that the receiver gives in the first run.
* `link_id`: the number of the sender. You can link a node to it. The receiver then uses the first widget of that node as its number (V9.4 or later).
* `save_to_workflow`:
  * `false` (default): the receiver reads the file named in `image`.
  * `true`: the receiver reads the picture from `image_data` and never reads `image`. The picture then is a part of the workflow. It is saved with the workflow and with the pictures that the workflow makes, and the temp folder no longer matters.
* `image_data`: the received picture as text. The page fills it whenever the receiver gets a picture, with `save_to_workflow` on or off, and puts it into the workflow only with `save_to_workflow` on. Do not edit it.
  * With `save_to_workflow` set to `true` before any picture was received, `image_data` is empty. The receiver then gives a black 64 x 64 picture, also when `image` names a picture, and writes `ImageReceiver - invalid 'image_data'` to the log. Turn `save_to_workflow` on after the first picture arrived.
* `trigger_always`:
  * `disable` (default): the receiver runs again only when `image`, or with `save_to_workflow` the stored picture, changed.
  * `enable`: the receiver runs in every run, also when it holds the same picture.
* `IMAGE`: the picture, without alpha.
* `MASK`: the transparent area of the picture, as `Load Image` gives it. A picture without alpha gives an empty 64 x 64 mask.

[![Image Receiver and Image Sender in a loop: each run enlarges the picture of the last run by 1.5](../workflow/image-sender-receiver.png)](../workflow/image-sender-receiver.png)

* `Image Receiver` with `link_id` 1 gives the picture it holds, and `what the receiver gave in this Run` shows it.
* `Upscale Image By` enlarges it by 1.5, and `KSampler (pipe)` samples it again with `denoise` 0.35 and a prompt that describes the picture. `Image Sender` with `link_id` 1 shows the result and sends it back to the receiver. Each run therefore takes the picture of the last run and makes it 1.5 times larger, with more detail.
* To start the loop yourself:
  1. Put [park-woman.png](../images/inputs/park-woman.png) (512 x 768) into the `input` folder of ComfyUI, pick it in `image` of the receiver, leave `save_to_workflow` off and click **Run**. The receiver gives `park-woman.png`, and the sender sends the 768 x 1152 result.
  2. Turn `save_to_workflow` on and click **Run** again. From now on the receiver keeps the picture it gets in the workflow, and each run enlarges the picture of the last run by 1.5. Stop when it is as large as you need.
* In the picture, `what the receiver gave in this Run` shows the 768 x 1152 picture of the run before, and the sender shows the 1152 x 1728 result of this run. The receiver already shows that result and gives it in the next run, which makes 1728 x 2592.
* The workflow in the picture holds the 768 x 1152 picture in `image_data`. Dropped on the canvas and run, it gives the 1152 x 1728 picture that the sender shows, also after a restart of ComfyUI and without `park-woman.png`.

## Latent Sender and Latent Receiver

`LatentSender` (`LatentSender`) and `LatentReceiver` (`LatentReceiver`) do the same with a `LATENT`.

`LatentSender`:

* `samples`: the latent to send.
* `filename_prefix`: the start of the file name. Default `latents/LatentSender`, a folder `latents` in the temp folder of ComfyUI.
* `link_id`: as for `Image Sender`.
* `preview_method`: how the thumbnail of the latent is drawn.
  * The `Latent2RGB-...` methods are quick, coarse approximations, one for each model family. The `TAE...` methods decode with a small model and draw a clean thumbnail. `TAESD15` needs `taesd_encoder.pth` and `taesd_decoder.pth` in `models/vae_approx`, the other `TAE...` methods the files of their family. Without them, the sender draws the `Latent2RGB` thumbnail and says so in the log and on the node.
  * `None` draws no thumbnail, only the label.
  * For a method that does not fit the channels of the latent, the sender uses the one method that fits, or draws only the label when none or several fit, and says so in the log and on the node. A new sender starts with `Latent2RGB-FLUX.1`, which draws only the label for an SD1.5 or SDXL latent: pick the method of your model.
* The sender saves a `.latent.png` file: the thumbnail, with the latent stored inside the file.

`LatentReceiver`:

* `latent`: a `.latent` or `.latent.png` file of the input folder of ComfyUI. A sender replaces it with the file it sent. ComfyUI's `Save Latent` writes `.latent` files into the output folder: move such a file into the input folder to load it here.
* `link_id`: as for `Image Receiver`.
* `trigger_always`: `enable` runs the receiver in every run. `disable` (default) runs it again only when the file changed.
* `LATENT`: the latent of the file. The receiver shows its thumbnail.

[![Latent Sender and Latent Receiver: the second pass runs on the latent of the last run](../workflow/latent-sender-receiver.png)](../workflow/latent-sender-receiver.png)

* `ToBasicPipe` puts the checkpoint `SD1.5/epicrealism_naturalSinRC1VAE.safetensors` and the two prompts into one pipe. `KSampler (pipe)` gives the pipe, the latent and the VAE, so both rows take what they need from it.
* The upper row samples a red and white lighthouse on a rocky island at 768 x 512, shows it in `the first pass, 768 x 512`, and sends the latent with `link_id` 2.
* The lower row takes the latent from `LatentReceiver`, scales it by 1.5 and samples it again with `denoise` 0.55. `the second pass on the received latent, 1152 x 768` is the same lighthouse at 1152 x 768, with finer rock, waves and clouds. The thumbnails of the sender and the receiver show the same latent.
* When you build this workflow yourself, mute the lower row (Ctrl+M) for the first run: the receiver has no latent of this workflow yet. Unmute it for the next run.
* The workflow in the picture names [latent-sender-example.latent.png](../images/inputs/latent-sender-example.latent.png), the latent that the first run sent. Put the file into the `input` folder of ComfyUI before you run the picture. The first run then gives the same second pass, and from then on the receiver takes what the sender sends.
