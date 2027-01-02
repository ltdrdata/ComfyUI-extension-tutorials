# comfyUI-extension-tutorials

## [ComfyUI-Impact-Pack](https://github.com/ltdrdata/ComfyUI-Impact-Pack)

ComfyUI-Impact-Pack provides various features such as detection, detailler, sender/receiver, etc., to enhance the workflow configuration of ComfyUI.

![Image](ComfyUI-Impact-Pack/images/faceswap.png)

* [workflow](ComfyUI-Impact-Pack/workflow) contains workflows for ComfyUI.
* You can download various [workflows](ComfyUI-Impact-Pack/workflow) for ComfyUI-Impact-Pack.
* Various tutorial videos are available on the [youtube playlist](https://www.youtube.com/playlist?list=PL_Ej2RDzjQLGfEeizq4GISeY3FtVyFmGP).  


* [Node catalog](ComfyUI-Impact-Pack/tutorial/nodes.md): every node of the pack, with a link to the part of the tutorial that explains it


* Detection and detailing
  * [Detectors](ComfyUI-Impact-Pack/tutorial/detectors.md)
  * [MediaPipe FaceMesh to SEGS](ComfyUI-Impact-Pack/tutorial/mediapipe.md)
  * [ONNX detection models](ComfyUI-Impact-Pack/tutorial/ONNX.md)
  * [Detailers](ComfyUI-Impact-Pack/tutorial/detailers.md)
  * [Detailer hooks](ComfyUI-Impact-Pack/tutorial/detailer_hooks.md)
  * [Sampling SEGS step by step](ComfyUI-Impact-Pack/tutorial/segs_sampling.md)
  * [Detailer advanced options](ComfyUI-Impact-Pack/tutorial/detailer_advanced_options.md)


* SEGS and masks
  * [Working with SEGS](ComfyUI-Impact-Pack/tutorial/segs.md)
  * [Decompose (SEGS list) / Assemble (SEGS list)](ComfyUI-Impact-Pack/tutorial/segs_list.md)
  * [Mask nodes](ComfyUI-Impact-Pack/tutorial/masks.md)
  * [PreviewBridge: Nodes for supporting 'Clipspace' utilization](ComfyUI-Impact-Pack/tutorial/previewbridge.md)


* Pipes, lists and logic
  * [BASIC_PIPE and DETAILER_PIPE](ComfyUI-Impact-Pack/tutorial/pipes.md)
  * [Lists and batches](ComfyUI-Impact-Pack/tutorial/lists.md)
  * [Logic and flow control](ComfyUI-Impact-Pack/tutorial/logic.md)
  * [Switch (Any) / InversedSwitch (Any)](ComfyUI-Impact-Pack/tutorial/switch.md)
  * [Conditional Stop Iteration](ComfyUI-Impact-Pack/tutorial/stop_iteration.md)
  * [Image Sender, Image Receiver, Latent Sender, Latent Receiver](ComfyUI-Impact-Pack/tutorial/sender_receiver.md)


* Sampling by region
  * [Regional Sampler](ComfyUI-Impact-Pack/tutorial/regional_sampler.md)
  * [TwoSamplersForMask](ComfyUI-Impact-Pack/tutorial/TwoSamplers.md)
  * [TwoAdvancedSamplersForMask](ComfyUI-Impact-Pack/tutorial/TwoAdvancedSamplers.md)


* Upscale
  * [Iterative upscale](ComfyUI-Impact-Pack/tutorial/upscale.md)
  * [PK_HOOK (Pixel KSample Hook)](ComfyUI-Impact-Pack/tutorial/pk_hook.md)
  * [Advanced Iterative Upscale (TwoSamplersUpscaleProvider, KSampleProvider, TiledKSampleProvider)](ComfyUI-Impact-Pack/tutorial/TwoSamplersUpscale.md)


* Prompts
  * [ImpactWildcardProcessor/ImpactWildcardEncode](ComfyUI-Impact-Pack/tutorial/ImpactWildcard.md)


* Examples
  * [Batching with Detailer](ComfyUI-Impact-Pack/tutorial/batching-detailer.md)
  * [Interactive SAM + PreviewBridge](ComfyUI-Impact-Pack/tutorial/sam_with_preview_bridge.md)
  * [Combination with CLIPSeg](ComfyUI-Impact-Pack/tutorial/clipseg.md)
  * [Prompt per Tile Upscale](ComfyUI-Impact-Pack/tutorial/PromptPerTileUpscale.md)
  * [Extreme Highresolution Upscale](ComfyUI-Impact-Pack/tutorial/extreme-upscale.md)


* Workflows
  * [Hair restyling](ComfyUI-Impact-Pack/workflow/hair-restyle.png) [[Demo video](https://www.youtube.com/watch?v=fsNBASZYDuA)]
  * [Auto Handfix](ComfyUI-Impact-Pack/workflow/dwpose-segs-handfix.png) [[Demo Video]](https://www.youtube.com/watch?v=DoyqCjKdojY)
  * [Crowd Control](ComfyUI-Impact-Pack/workflow/crowd-face.png) [[Demo Video](https://www.youtube.com/watch?v=9GSQlxZFrLI)]
  * [Gender Senstivie Detailer](ComfyUI-Impact-Pack/workflow/gender-senstivie-detailer.png) [[Demo Video](https://www.youtube.com/watch?v=Vs2r-MErJZw)]
  * [Prompt per Tile Upscale](ComfyUI-Impact-Pack/workflow/prompt-per-tile.png)


## [ComfyUI-Inspire-Pack](https://github.com/ltdrdata/ComfyUI-Inspire-Pack)

![Image](ComfyUI-Inspire-Pack/images/lora-block-weight-xyplot.jpg)

* [workflow](ComfyUI-Inspire-Pack/workflow) contains workflows for ComfyUI.

* [Node catalog](ComfyUI-Inspire-Pack/tutorial/nodes.md): every node of the pack, with a link to the part of the tutorial that explains it


* Sampling and seeds
  * [Samplers and noise](ComfyUI-Inspire-Pack/tutorial/Samplers.md)
  * [Global Seed, Seed Logger and Global Sampler](ComfyUI-Inspire-Pack/tutorial/GlobalSeed.md)


* Prompts
  * [Prompts and conditioning](ComfyUI-Inspire-Pack/tutorial/Prompts.md)
  * [Prompts from files](ComfyUI-Inspire-Pack/tutorial/PromptsFromFiles.md)


* Regions
  * [Regional mixing: prompts, adapters and LoRAs in one sampling](ComfyUI-Inspire-Pack/tutorial/RegionalMixing.md)
  * [Regional prompts](ComfyUI-Inspire-Pack/tutorial/RegionalPrompts.md)
  * [Regional adapters](ComfyUI-Inspire-Pack/tutorial/RegionalAdapters.md)
  * [Regional LoRA](ComfyUI-Inspire-Pack/tutorial/RegionalLoRA.md)


* LoRA
  * [LoRA Block Weight](ComfyUI-Inspire-Pack/tutorial/LoraBlockWeight.md)


* Detailing with the Impact Pack
  * [SEGS ControlNet](ComfyUI-Inspire-Pack/tutorial/SEGSControlNet.md)


* Images, lists and cache
  * [Images and batches](ComfyUI-Inspire-Pack/tutorial/ImagesAndBatches.md)
  * [Lists and loops](ComfyUI-Inspire-Pack/tutorial/Lists.md)
  * [Backend cache](ComfyUI-Inspire-Pack/tutorial/BackendCache.md)


## Archived

* [Archived tutorials and nodepacks](ARCHIVED.md): older Impact Pack tutorials and ComfyUI-Workflow-Component
