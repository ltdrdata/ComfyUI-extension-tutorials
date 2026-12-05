# Changes from V8.31 to V9.4

What changed in the Impact Pack in V8.31 and the versions after it, up to V9.4, and on `Main` after V9.4. **Since** is the first version that has the change. A change with **after V9.4** is on `Main` and in no release yet. **Tutorial** is the page that describes the node or the behaviour.

## New

| Change | Since | Tutorial |
| --- | --- | --- |
| `Detailer Advanced Options Hook`: an image for each cycle, VAE tiling for encode and decode, crop outputs at the sampled size | V8.31 | [Detailer Advanced Options](detailer_advanced_options.md), [Detailer Hooks](detailer_hooks.md#return-cycle-images-and-set-vae-options) |
| `Decompose (SEGS list)` and `Assemble (SEGS list)` | V8.31 | [Decompose (SEGS list) / Assemble (SEGS list)](segs_list.md) |
| `alpha_as_mask` of `Preview Bridge (Image)` | V8.31 | [PreviewBridge](previewbridge.md#rgba-images-alpha_as_mask) |
| Simplified Chinese translation of the nodes | V8.31 | [Language of the nodes](locale.md) |
| Korean translation of the 51 nodes that moved to the V3 schema | V8.33 | [Language of the nodes](locale.md) |
| SAM models from `.safetensors` files | V9.0.2 | [Detectors](detectors.md#sam-sam2-and-sam3-models) |
| SAM3 models in `SAMLoader (Impact)` and the SAM detectors, `SAM3 Video Detector (SEGS)` | V9.1 | [Detectors](detectors.md#sam-sam2-and-sam3-models), [video detectors](detectors.md#sam2-video-detector--sam3-video-detector) |
| SAM2 models in `SAMDetector (segmented)` | V9.1 | [Detectors](detectors.md#sam-sam2-and-sam3-models) |
| With the Nodes 2.0 renderer, a `Switch (Any)` that returned `None` is marked in the page when a run ends with an error at a node that got that `None`. The log of the switch says why it returned `None`. | V9.2 | [Switch](switch.md) |
| `SEGS to Bounding Boxes`: the boxes of SEGS for nodes of ComfyUI that take a `BOUNDING_BOX` | V9.3 | [Working with SEGS](segs.md#segs-to-bounding-boxes) |
| `Bounding Boxes to SEGS`: SEGS from the `BOUNDING_BOX` that nodes of ComfyUI give | V9.3 | [Detectors](detectors.md#bounding-boxes-to-segs) |
| `ONNXDetectorProvider` takes a detection model that Ultralytics YOLO exported to ONNX. The labels of its SEGS are the class names of the model. | V9.3.1 | [ONNX](ONNX.md#models-exported-by-ultralytics-yolo) |
| `Text Wildcard Source / Modes` (`TextWildcardSource`): the lines of a `.txt` wildcard file as prompts, picked with the modes `fixed`, `random`, `sequential` and `batch`. It gives the line as written, without processing the wildcard syntax in it. | V9.4 | [ImpactWildcard](ImpactWildcard.md#text-wildcard-source--modes) |
| MobileSAM models (`mobile_sam.pt`) in `SAMLoader (Impact)` and the SAM editor | V9.4 | [Detectors](detectors.md#sam-sam2-and-sam3-models) |
| `CropRegionEqualMarginDetailerHookProvider`: the long side of a crop region gets the margin of the short side | V9.4 | [Detailer Hooks](detailer_hooks.md#give-the-long-side-the-margin-of-the-short-side) |
| `CropRegionXYFactorDetailerHookProvider`: one crop factor for the width and one for the height | V9.4 | [Detailer Hooks](detailer_hooks.md#use-a-crop-factor-per-side) |
| `SEGSRoundCornersDetailerHookProvider`: rounded corners on the mask of each detected area | V9.4 | [Detailer Hooks](detailer_hooks.md#round-the-corners-of-the-mask) |
| `CropRegionMultipleDetailerHookProvider`: crop regions whose sides are multiples of a size | V9.4 | [Detailer Hooks](detailer_hooks.md#make-crop-regions-a-multiple-of-a-size) |
| `Apply Crop Region Hook (SEGS)`: gives each SEG the crop region that a detailer hook makes, for SEGS made without a detector, such as those of `Make Tile SEGS` | V9.4 | [Detailer Hooks](detailer_hooks.md#apply-a-crop-region-hook-to-existing-segs) |
| The preview methods `Latent2RGB-Mochi`, `Latent2RGB-Wan2.1`, `Latent2RGB-Wan2.2` and `None` of `LatentSender` | V9.4 | [Image Sender, Latent Sender](sender_receiver.md) |
| The SAM Detector takes SAM2 and SAM3 models, and has settings for its model | after V9.4 | [Interactive SAM + PreviewBridge](sam_with_preview_bridge.md#the-model-of-the-sam-detector) |
| `attn_mask` of `ControlNetApply (SEGS)`: keeps the ControlNet inside a mask | after V9.4 | [Working with SEGS](segs.md#controlnetapply-segs) |
| A bar after the input that `Switch (Any)` passes on, and before the output that `Inversed Switch (Any)` sends to | after V9.4 | [Logic](logic.md#switches) |
| The setting **Name inputs after the connected node** of `Switch (Any)` | after V9.4 | [Logic](logic.md#switches) |
| A button in the selection toolbox that selects a node in the switches it is linked to | after V9.4 | [Switch](switch.md#select-a-branch-from-one-of-its-nodes) |
| An `ImpactInt` linked to the `select` of a switch takes the range of that switch | after V9.4 | [Logic](logic.md#impactint-on-the-select-of-a-switch) |
| `SamplingSizeDetailerHookProvider`: each crop is sampled at one of the listed resolutions, with presets for SD1.5, SDXL, FLUX Kontext, Qwen-Image, Z-Image, HiDream-I1 and CoreML | after V9.4 | [Detailer Hooks](detailer_hooks.md#sample-each-crop-at-a-listed-resolution) |
| `Dilate Mask` takes a batch of masks | after V9.4 | [Mask nodes](masks.md#dilate-mask) |

## Changed

| Change | Since | Tutorial |
| --- | --- | --- |
| `ImpactWildcardProcessor` and `ImpactWildcardEncode` in `fixed` mode keep their seed when `control after generate` would change it, so they and the nodes after them stay cached. With a linked text that holds no wildcard syntax, they reuse the seed of the last run for the same text. | V8.31 | [ImpactWildcard](ImpactWildcard.md) |
| 51 nodes are defined on the V3 schema of ComfyUI. Names, inputs, outputs and results are the same. | V8.33 | [Language of the nodes](locale.md) |
| The tiled sampler of `TiledKSamplerProvider`, `PixelTiledKSampleUpscalerProvider` and `PixelTiledKSampleUpscalerProviderPipe` is included. The `ComfyUI_TiledKSampler` extension is not needed. | V8.33 | [Iterative upscale](upscale.md#pixeltiledksampleupscalerprovider-pixeltiledksampleupscalerproviderpipe), [Sampler providers](pipes.md#sampler-providers) |
| `CLIPSegDetectorProvider` names `time-river/ComfyUI-CLIPSeg` as the extension to install. | V8.33 | [CLIPSeg](clipseg.md) |
| `sam2` is installed from `requirements-sam2.txt`, not with `requirements.txt`. | V9.1 | [Detectors](detectors.md#sam-sam2-and-sam3-models) |
| 19 more nodes are defined on the V3 schema of ComfyUI. Names, inputs, outputs and results are the same. | V9.2 | [Language of the nodes](locale.md) |
| The ONNX detector refuses a model of another format with an error that names the formats it takes. An `onnxruntime` that cannot be imported is reported at the detector node, with its cause. | V9.3.1 | [ONNX](ONNX.md) |
| `MediaPipe FaceMesh to SEGS` with a batch gives the SEGS of the first image and says so in the log, and with the Nodes 2.0 renderer on the node. It stopped with an error before. | V9.4 | [MediaPipe](mediapipe.md) |
| `LatentSender` sends a latent that its `preview_method` does not fit. It draws the thumbnail with the one method that fits, or shows only the label, and says so in the log, and with the Nodes 2.0 renderer on the node. It stopped before and sent nothing. | V9.4 | [Image Sender, Latent Sender](sender_receiver.md) |
| `install.py` prints a line before it downloads the SAM model. | V9.4 | |
| `feather` and `noise_mask_feather` of the Detailer nodes go to 1024. A `feather` above 30 widens the blend. Before, it gave the edge of 30. | after V9.4 | [Detailers](detailers.md#inputs-the-detailers-share) |
| `List Bridge` is deprecated. Link the two nodes directly. | after V9.4 | [Lists and batches](lists.md) |
| `Combine neighboring frames` of `Simple Detector for Video (SEGS)` joins the frame before and the frame after. Before, it joined the frame before twice. | after V9.4 | [Detectors](detectors.md#simple-detector-for-animatediff) |
| `overlap_factor` of the regional samplers grows a mask that is not square by the same amount in both directions. | after V9.4 | [Regional Sampler](regional_sampler.md#regionalsampler) |
| `<lora:name:1.0:LOADER=nunchaku>` without ComfyUI-nunchaku loads the LoRA with the default loader. Before, the run stopped. | after V9.4 | [ImpactWildcard](ImpactWildcard.md) |
| The noise injection of `NoiseInjectionHookProvider` and `NoiseInjectionDetailerHookProvider` is included. The `ComfyUI_Noise` extension is not needed. Before, the run stopped without it. | after V9.4 | [Iterative upscale](upscale.md#noiseinjectionhookprovider), [Detailer Hooks](detailer_hooks.md#inject-noise-between-cycles) |
| `Make Tile SEGS` is in the `ImpactPack/Util` menu. Before, it was in `ImpactPack/__for_testing`. | after V9.4 | [Iterative upscale](upscale.md#make-tile-segs) |

## Fixed

| Fix | Since | Tutorial |
| --- | --- | --- |
| A Detailer stretched its patch against the image around it at sizes that the VAE cuts. The same for `Upscaler (SEGS)`. | V8.31 | [Detailers](detailers.md) |
| The `tiled_encode` of the Detailers did not reach the encode of the inpaint conditioning when `inpaint_model` is enabled. | V8.31 | [Detailers](detailers.md#inputs-the-detailers-share) |
| A `VariationNoiseDetailerHookProvider` inside `DetailerHookCombine` did not change the noise. | V8.31 | [Detailer Hooks](detailer_hooks.md#apply-a-variation-seed) |
| `Detailer (SEGS) with auto retry` with a retry hook stopped with an error on an area that it skipped. | V8.31 | [Detailer Hooks](detailer_hooks.md#retry-a-black-patch) |
| `ImpactConditionalStopIteration` did not end Run (Instant) and Run (On Change). | V8.31 | [Conditional Stop Iteration](stop_iteration.md) |
| `Preview Bridge (Image)` wrote a restored mask into an RGBA input. | V8.31 | [PreviewBridge](previewbridge.md#rgba-images-alpha_as_mask) |
| `Preview Bridge (Image)` and `Preview Bridge (Latent)` did not always take the mask drawn in the mask editor with ComfyUI frontend 1.34 or later. | V8.31 | [PreviewBridge](previewbridge.md) |
| `Image List to Image Batch` with an empty list stopped the run. It now gives no batch, and only the nodes that need it do not run. | V8.31 | [Lists and batches](lists.md#converting-between-list-and-batch) |
| Loading a workflow did not restore the input type of `Control Bridge`, the conditional branches, `ImpactCompare` and `Select Nth Item (Any list)` when they took an output that the page makes while it loads, such as the second output of `Inversed Switch (Any)`. | V8.31 | |
| On Windows, under a path of the form `\\?\...`, the pack did not find `impact-pack.ini` and `custom_wildcards`, and `install.py` ignored the `skip_download_model` file. | V8.31 | |
| Descriptions and tooltips that named an option that does not exist, and Korean labels on the wrong socket. | V8.31, V8.33 | [Language of the nodes](locale.md) |
| `TwoSamplersForMask` left its mask on the latent it was given. | V8.32 | [TwoSamplersForMask](TwoSamplers.md) |
| `GITSScheduler Func Provider` failed on ComfyUI 0.3.63 or later with `'GITSScheduler' object has no attribute 'get_sigmas'`. | V8.32 | [Detailers](detailers.md#gitsscheduler-func-provider) |
| `Concat Conditionings` failed with one conditioning linked. It now returns that conditioning. | V8.32 | [Lists and batches](lists.md#combining-conditionings) |
| `String List to String` changed the separator string it was given for the other nodes that read it. | V8.32 | |
| `FaceDetailer` left its default prompt on a CLIPSeg detector when the detection failed or was interrupted. | V8.32 | [CLIPSeg](clipseg.md) |
| Regional prompts that went through `Remove ControlNet [RegionalPrompts] (Inspire)` were sampled with a `sigma_factor` of 1.0 and without the `scheduler_func_opt` of their `KSamplerAdvancedProvider`. | V8.32 | [Regional Sampler](regional_sampler.md) |
| `TwoSamplersForMask` with a `TiledKSamplerProvider`, and `PixelTiledKSampleUpscalerProvider` with `tile_cnet_opt`, could not run on current ComfyUI. GLIGEN boxes in the conditioning stopped the tiled sampler. | V8.33 | [Sampler providers](pipes.md#sampler-providers) |
| A new installation logged an error on every start because `impact-pack.ini` was missing. The pack now creates the file. | V9.0.1 | [ImpactWildcard](ImpactWildcard.md) |
| `Open in MaskEditor` and `Open in SAM Detector` did nothing on a Preview Bridge without an image. They now show a notice. | V9.0.2 | [PreviewBridge](previewbridge.md#a-preview-bridge-without-an-image) |
| `MASK to SEGS` with `combined` gave a bbox that was one pixel short, and `bbox_fill` did not fill the box of the mask. | V9.1.1 | [Detectors](detectors.md#mask-to-segs) |
| The `[ALL]` prefix of a `[LAB]` wildcard was joined to the prompt of the label with nothing between them. | V9.1.1 | [ImpactWildcard](ImpactWildcard.md#special-syntax-for-detailer-wildcard) |
| The Regional Samplers and `TwoAdvancedSamplersForMask` returned noise with a sampler that draws its own noise, such as `euler_ancestral`. | V9.1.1 | [Regional Sampler](regional_sampler.md#samplers-that-draw-their-own-noise) |
| The `device_mode` of `SAMLoader (Impact)` did not work for a SAM2 model. | V9.1.1 | [Detectors](detectors.md#sam-sam2-and-sam3-models) |
| A `POST /prompt` without a `prompt`, such as a prompt posted as the body itself, logged `Error on prompt - several features will not work` with a traceback. ComfyUI answers such a request with `400 no_prompt` as before. | V9.1.1 | |
| `Preview Bridge` refused to queue a workflow of its first versions, which holds the image of the bridge as an object, with `Preview Bridge: no image to register`. The run gives such a bridge its image again. | V9.2 | |
| `Impact Scheduler Adapter` was refused with `Return type mismatch between linked nodes` when a nodepack that ComfyUI imports after the Impact Pack adds a scheduler. | V9.2 | [Impact Scheduler Adapter](upscale.md#impact-scheduler-adapter) |
| The ONNX detector stopped with `index 0 is out of bounds for axis 0 with size 0` when the NudeNet model `detector_v2_base_checkpoint.onnx` found 300 objects, as many as it can return. | V9.3.1 | [ONNX](ONNX.md) |
| `BBOX Detector (SEGS)` with an ONNX detector stopped with `'NoneType' object is not subscriptable` when a `detailer_hook` was linked and the model found something. An error of the ONNX detector is now shown at the node, not only in the log. | V9.3.1 | [Detectors](detectors.md#onnx-detector-segslegacy) |
| `CoreMLDetailerHookProvider` cut the crop region of a detection to the shape of its `mode` from one side. A box in the middle of its crop region lay at the edge of the region or partly outside it. The box now stays where it was in the region. | V9.3.1 | [Detailer Hooks](detailer_hooks.md#match-a-coreml-models-resolution) |
| `SEGS to MASK (combined)` and the other nodes that combine SEGS stopped with `'Tensor' object has no attribute 'astype'` on the SEGS of `SEGS Merge` and `MASK to SEGS for Video`. | V9.3.1 | [Working with SEGS](segs.md) |
| A new `Mask Rect Area (Advanced)` had other defaults in the page than the server listed. | V9.3.1 | [Mask nodes](masks.md#drawing-a-rectangle) |
| The `detected_labels` of `SEGS Classify` came in another order after each start of ComfyUI. They come in the order the classifier gave them. | V9.3.1 | [Detectors](detectors.md#segs-classify) |
| `Control Bridge` with `Mute` or `Bypass` failed inside a subgraph, inside a loop, and with an output that was never linked. | V9.3.1 | [Logic](logic.md#control-bridge) |
| With on-demand loading, YAML wildcards below the second level and `*` patterns over YAML keys stayed in the prompt as text. | V9.3.1 | [ImpactWildcard](ImpactWildcard.md#progressive-on-demand-loading) |
| Options whose weights sum to 1 or less all came out, such as both of `{0.3::A\|0.7::B}`. A wildcard whose name holds a character such as `!`, `&` or `%` was never replaced. | V9.3.1 | [ImpactWildcard](ImpactWildcard.md#syntax) |
| `Flatten Mask Batch`, the `batch_masks` of `SAMDetector (segmented)`, the SAM2 and SAM3 video detectors and the ONNX detector gave masks that were not float32 from 0 to 1. | V9.3.1 | [Mask nodes](masks.md#flatten-mask-batch) |
| `Pixelwise(MASK + MASK)`, `Pixelwise(MASK - MASK)` and `Pixelwise(MASK & MASK)` returned `mask1` unchanged for a single mask with a batch and for masks of two sizes. Two batches of different lengths still give `mask1`, with a warning in the log, and with the Nodes 2.0 renderer a mark on the node. | V9.3.1 | [Mask nodes](masks.md#combining-two-masks) |
| The same three nodes failed on a mask that is not float32, such as a mask of another nodepack. | V9.4 | [Mask nodes](masks.md#combining-two-masks) |
| `Upscaler (SEGS)` failed with a video VAE, such as that of Wan or Qwen-Image. | V9.4 | [Iterative upscale](upscale.md#upscaler-segs) |
| An `Image Receiver`, `LatentReceiver` or `ImpactValueReceiver` whose `link_id` is linked did not go by the value of the linked node. A receiver inside a subgraph did not take what was sent to it. | V9.4 | [Image Sender, Latent Sender](sender_receiver.md), [Logic](logic.md#impactvaluesender-and-impactvaluereceiver) |
| `SAM2 Video Detector (SEGS)` marked a line at the border of the frame. | V9.4 | [Detectors](detectors.md#sam2-video-detector--sam3-video-detector) |
| The irregular masks of `Make Tile SEGS` changed after every start of ComfyUI, and so did the picture of `Upscaler (SEGS)` behind it. | V9.4 | [Iterative upscale](upscale.md#upscaler-segs) |
| `HF Transformers Classifier Provider` failed when TensorFlow with Keras 3 is installed, and on transformers 5 with repos that name a feature extractor class. | V9.4 | [Detectors](detectors.md#hf-transformers-classifier-provider) |
| `Control Bridge` ran the nodes before it while its `mode` was off. | V9.4 | [Logic](logic.md#control-bridge) |
| The step text of `RegionalSampler` with a `denoise` below 1, and of `RegionalSamplerAdvanced` with a `start_at_step`, showed the wrong step. | V9.4 | [Regional Sampler](regional_sampler.md) |
| `Inversed Switch (Any)` inside a loop gave only its first output. | V9.4 | [Switch](switch.md#inversedswitch-any) |
| `TwoSamplersForMask Upscaler Provider` and its pipe variant sampled with the first row of their `mask` in place of the whole mask. | V9.4 | [Iterative upscale](upscale.md#twosamplersformask-upscaler-provider-twosamplersformask-upscaler-provider-pipe) |
| The `full_sample_schedule` values `last1`, `last2`, `interleave2+last1` and `interleave3+last1` of the TwoSamplersForMask upscaler did not sample in full where their names say. A workflow that uses one of them gives another picture now. | V9.4 | [Advanced Iterative Upscale](TwoSamplersUpscale.md) |
| The thumbnail of `LatentSender` with a TAE method used the colours of SD1.5 and failed for a latent of 16 channels, and its Latent2RGB thumbnails were clipped. | V9.4 | [Image Sender, Latent Sender](sender_receiver.md) |
| The tiled sampler gave soft, pale pictures with a flow model such as FLUX, and failed on a latent with frames. Its `padded` strategy failed with a noise mask. | V9.4 | [Sampler providers](pipes.md#sampler-providers) |
| A `Remote Int (on prompt)` or `Remote Boolean (on prompt)` aimed at a widget of another type stopped the remote nodes after it. | V9.4 | [Logic](logic.md#remote-boolean-on-prompt-and-remote-int-on-prompt) |
| The Detailers and `Upscaler (SEGS)` gave each SEG the ControlNet hint of the whole picture, not of its crop. | after V9.4 | [Detailers](detailers.md#inputs-the-detailers-share) |
| `1st frame mask` of `Simple Detector for Video (SEGS)` stopped the run. | after V9.4 | [Detectors](detectors.md#simple-detector-for-animatediff) |
| `SEGSDetailer For Video (SEGS/pipe)` failed with `ImpactDummyInput` as its model, and `SEGSPreview (CNET Image)` failed on the SEGS of `IPAdapterApply (SEGS)`. | after V9.4 | |
| SEGS used on a picture of another aspect ratio were scaled with the factors of width and height mixed up, so the crop landed beside the detection. | after V9.4 | |
| `PreviewDetailerHookProvider` stayed empty while the Detailer ran and showed only the last picture after the run ended. | after V9.4 | [Detailer Hooks](detailer_hooks.md#watch-detailing-progress) |
| With `upscale_model_opt` connected, the TwoSamplersForMask upscaler gave the enlarged latent to the hook at `pk_hook_mask_opt`, and a hook at `pk_hook_base_opt` that acts on that latent, such as `UnsamplerHookProvider`, did nothing. | after V9.4 | [Advanced Iterative Upscale](TwoSamplersUpscale.md#the-two-samplers) |
| A LoRA tag whose `LBW=` vector uses `A` or `B` stopped the run with a `TypeError` when the tag did not set that value. Each is 1.0 when the tag does not set it. | after V9.4 | [ImpactWildcard](ImpactWildcard.md#lora-block-weight-support) |
