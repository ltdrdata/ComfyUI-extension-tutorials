# Node catalog of the Impact Pack

Every node of the Impact Pack, under the menu it is in. The name of a node leads to the part of the tutorial that explains it.

* The name in the first column is the one the node shows on the canvas. The second column is the ID of the node: node search finds a node by either.
* To find a node on this page, search the page for the name on the node's title bar.

## Impact Pack/Wildcard

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [Lora Wildcard Source / Modes](ImpactWildcard.md#lora-wildcard-source--modes) | `LoraWildcardSource` | Takes a line with a LoRA tag from a wildcard file, applies the LoRA and encodes the prompt | [ImpactWildcardProcessor/ImpactWildcardEncode](ImpactWildcard.md) |
| [Text Wildcard Source / Modes](ImpactWildcard.md#text-wildcard-source--modes) | `TextWildcardSource` | Gives the lines of a wildcard file as prompts: a chosen line, a random one, in order, or all | [ImpactWildcardProcessor/ImpactWildcardEncode](ImpactWildcard.md) |

## ImpactPack

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [ONNXDetectorProvider](ONNX.md#onnxdetectorprovider) | `ONNXDetectorProvider` | Loads an ONNX detection model from models/onnx and gives a BBOX_DETECTOR | [ONNX detection models](ONNX.md) |
| [SAMLoader (Impact)](detectors.md#sam-sam2-and-sam3-models) | `SAMLoader` | Loads a SAM, SAM2, SAM3 or MobileSAM model for the SAM detectors, the Simple Detector and the detailers | [Detectors](detectors.md) |

## ImpactPack/Debug

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [ImpactDummyInput](logic.md#impactdummyinput) | `ImpactDummyInput` | Return a placeholder that makes a Detailer skip sampling when given as its model | [Logic and flow control](logic.md) |
| [ImpactLogger](logic.md#impactlogger) | `ImpactLogger` | Writes a value and the prompt to the server log, and shows the value on the node. | [Logic and flow control](logic.md) |

## ImpactPack/Detailer

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [CoreMLDetailerHookProvider](detailer_hooks.md#match-a-coreml-models-resolution) | `CoreMLDetailerHookProvider` | Fits crop regions to a fixed aspect and samples each crop at a fixed size, for CoreML models. | [Detailer hooks](detailer_hooks.md) |
| [CropRegionEqualMarginDetailerHookProvider](detailer_hooks.md#give-the-long-side-the-margin-of-the-short-side) | `CropRegionEqualMarginDetailerHookProvider` | Gives the long side of each crop region the margin that crop_factor gives the short side. | [Detailer hooks](detailer_hooks.md) |
| [CropRegionMultipleDetailerHookProvider](detailer_hooks.md#make-crop-regions-a-multiple-of-a-size) | `CropRegionMultipleDetailerHookProvider` | Grows the width and height of each crop region to a multiple of a size. | [Detailer hooks](detailer_hooks.md) |
| [CropRegionXYFactorDetailerHookProvider](detailer_hooks.md#use-a-crop-factor-per-side) | `CropRegionXYFactorDetailerHookProvider` | Makes each crop region with one crop factor for the width and another for the height. | [Detailer hooks](detailer_hooks.md) |
| [CustomSamplerDetailerHookProvider](detailer_hooks.md#use-a-custom-sampler) | `CustomSamplerDetailerHookProvider` | Makes the Detailers sample with a SAMPLER from another node. | [Detailer hooks](detailer_hooks.md) |
| [DenoiseSchedulerDetailerHookProvider](detailer_hooks.md#change-denoise-across-cycles) | `DenoiseSchedulerDetailerHookProvider` | Moves the Detailer's denoise to a target over its cycles. | [Detailer hooks](detailer_hooks.md) |
| [Detailer (SEGS)](detailers.md#detailer-segs-and-its-variants) | `DetailerForEach` | Refine each SEG of a SEGS with a model and prompts and paste it back into the image | [Detailers](detailers.md) |
| [Detailer (SEGS) with auto retry](detailers.md#detailer-segs-and-its-variants) | `DetailerForEachAutoRetry` | Refine each SEG like Detailer (SEGS) and sample it again with the next seed when a hook rejects the patch | [Detailers](detailers.md) |
| [Detailer (SEGS/pipe)](detailers.md#detailer-segs-and-its-variants) | `DetailerForEachPipe` | Refine each SEG with the models of a basic pipe, an optional refiner, and return the refined SEGS | [Detailers](detailers.md) |
| [Detailer Advanced Options Hook](detailer_advanced_options.md#detailer-advanced-options) | `DetailerAdvancedOptionsHook` | Give a Detailer an image per cycle, VAE tiling settings and crop outputs at the sampled size | [Detailer advanced options](detailer_advanced_options.md) |
| [Detailer For Video (SEGS/pipe)](detailers.md#detailers-for-video) | `DetailerForEachPipeForAnimateDiff` | Refine each SEG in all frames of a video in one latent batch and paste it into the frames | [Detailers](detailers.md) |
| [DetailerDebug (SEGS)](detailers.md#detailer-segs-and-its-variants) | `DetailerForEachDebug` | Refine each SEG like Detailer (SEGS) and also return the crops before and after sampling | [Detailers](detailers.md) |
| [DetailerDebug (SEGS/pipe)](detailers.md#detailer-segs-and-its-variants) | `DetailerForEachDebugPipe` | Refine each SEG from a basic pipe and return the SEGS, the pipe and the crops before and after | [Detailers](detailers.md) |
| [KSampler (Advanced/SEGS)](segs_sampling.md#ksampler-advancedsegs) | `ImpactKSamplerAdvancedSEGS` | Samples a range of steps of each prepared SEG, as KSampler (Advanced) does for a latent, and returns the SEGS | [Sampling SEGS step by step](segs_sampling.md) |
| [MaskDetailer (pipe)](detailers.md#maskdetailer-pipe) | `MaskDetailerPipe` | Refine each separate area of a mask with the models of a basic pipe | [Detailers](detailers.md) |
| [NoiseInjectionDetailerHookProvider](detailer_hooks.md#inject-noise-between-cycles) | `NoiseInjectionDetailerHookProvider` | Adds noise to the latent before each Detailer cycle. | [Detailer hooks](detailer_hooks.md) |
| [Prepare SEGS for Sampling](segs_sampling.md#prepare-segs-for-sampling) | `ImpactPrepareSEGSForSampling` | Enlarges the picture of each SEG and encodes it, so that KSampler (Advanced/SEGS) can sample it | [Sampling SEGS step by step](segs_sampling.md) |
| [SamplingSizeDetailerHookProvider](detailer_hooks.md#sample-each-crop-at-a-listed-resolution) | `SamplingSizeDetailerHookProvider` | Samples each crop at the listed resolution closest to its shape, and fits the crop region to that shape. | [Detailer hooks](detailer_hooks.md) |
| [SEGSDetailer](detailers.md#segsdetailer-and-segspaste) | `SEGSDetailer` | Refine each SEG of a SEGS without pasting it, and return the SEGS with the refined crops | [Detailers](detailers.md) |
| [SEGSDetailer For Video (SEGS/pipe)](detailers.md#detailers-for-video) | `SEGSDetailerForAnimateDiff` | Refine each SEG in all frames of a video and return the SEGS without pasting | [Detailers](detailers.md) |
| [SEGSPaste](detailers.md#segsdetailer-and-segspaste) | `SEGSPaste` | Paste the crops of a SEGS into an image at the size of their regions, frame by frame for a batch | [Detailers](detailers.md) |
| [UnsamplerDetailerHookProvider](detailer_hooks.md#use-unsampler-before-a-cycle) | `UnsamplerDetailerHookProvider` | Runs a sampler backwards on the latent before each Detailer cycle. | [Detailer hooks](detailer_hooks.md) |
| [VariationNoiseDetailerHookProvider](detailer_hooks.md#apply-a-variation-seed) | `VariationNoiseDetailerHookProvider` | Mixes the noise of a second seed into the Detailer's sampling noise. | [Detailer hooks](detailer_hooks.md) |

## ImpactPack/Detector

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [BBOX Detector (combined)](detectors.md#bbox-detector-combined-and-segm-detector-combined) | `BboxDetectorCombined_v2` | Finds objects with a BBOX_DETECTOR and returns their boxes as one mask | [Detectors](detectors.md) |
| [BBOX Detector (SEGS)](detectors.md#bbox-detector-segs-and-segm-detector-segs) | `BboxDetectorSEGS` | Finds objects with a BBOX_DETECTOR and returns them as SEGS whose masks are their boxes | [Detectors](detectors.md) |
| [ONNX Detector (SEGS/legacy) - use BBOXDetector](detectors.md#onnx-detector-segslegacy) | `ONNXDetectorSEGS` | Keeps old workflows loading: BBOX Detector (SEGS) under an old name | [Detectors](detectors.md) |
| [SAM2 Video Detector (SEGS)](detectors.md#sam2-video-detector--sam3-video-detector) | `ImpactSAM2VideoDetectorSEGS` | Tracks the objects of the first frame through a video with SAM2 and returns SEGS with a mask per frame | [Detectors](detectors.md) |
| [SAM3 Video Detector (SEGS)](detectors.md#sam2-video-detector--sam3-video-detector) | `ImpactSAM3VideoDetectorSEGS` | Tracks the objects of the first frame through a video with SAM3 and returns SEGS with a mask per frame | [Detectors](detectors.md) |
| [SAMDetector (combined)](detectors.md#sam-detector) | `SAMDetectorCombined` | Finds the shape of the object in each SEG with SAM and returns all shapes as one mask | [Detectors](detectors.md) |
| [SAMDetector (segmented)](detectors.md#sam-detector) | `SAMDetectorSegmented` | Finds the shape in each SEG with SAM and returns one mask and a mask for each SEG | [Detectors](detectors.md) |
| [SEGM Detector (combined)](detectors.md#bbox-detector-combined-and-segm-detector-combined) | `SegmDetectorCombined_v2` | Finds objects with a SEGM_DETECTOR and returns their silhouettes as one mask | [Detectors](detectors.md) |
| [SEGM Detector (SEGS)](detectors.md#bbox-detector-segs-and-segm-detector-segs) | `SegmDetectorSEGS` | Finds objects with a segmentation model and returns them as SEGS with their shapes | [Detectors](detectors.md) |
| [Simple Detector (SEGS)](detectors.md#simple-detector) | `ImpactSimpleDetectorSEGS` | Detects with a BBOX_DETECTOR and narrows each SEG to the shape SAM or a SEGM model finds | [Detectors](detectors.md) |
| [Simple Detector (SEGS/pipe)](detectors.md#simple-detector-segspipe) | `ImpactSimpleDetectorSEGSPipe` | Runs the Simple Detector with the detectors and SAM model of a DETAILER_PIPE | [Detectors](detectors.md) |
| [Simple Detector for Video (SEGS)](detectors.md#simple-detector-for-animatediff) | `ImpactSimpleDetectorSEGS_for_AD` | Detect areas in every frame of a video and return one SEGS for all frames | [Detectors](detectors.md) |

## ImpactPack/HuggingFace

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [HF Transformers Classifier Provider](detectors.md#hf-transformers-classifier-provider) | `ImpactHFTransformersClassifierProvider` | Loads an image classification model from Hugging Face for SEGS Classify | [Detectors](detectors.md) |
| [SEGS Classify](detectors.md#segs-classify) | `ImpactSEGSClassify` | Splits SEGS in two by a condition on the scores of an image classifier, such as #Female > #Male | [Detectors](detectors.md) |

## ImpactPack/Logic

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [Control Bridge](logic.md#control-bridge) | `ImpactControlBridge` | Passes a value on, or stops, mutes or bypasses the nodes behind it. | [Logic and flow control](logic.md) |
| [ImpactBoolean](logic.md#values) | `ImpactBoolean` | Holds true or false and returns it. | [Logic and flow control](logic.md) |
| [ImpactCompare](logic.md#impactcompare) | `ImpactCompare` | Compares a with b and returns a BOOLEAN. | [Logic and flow control](logic.md) |
| [ImpactConditionalBranch](logic.md#impactconditionalbranch-and-impactconditionalbranchselmode) | `ImpactConditionalBranch` | Returns tt_value or ff_value by a BOOLEAN, and runs only the value it returns. | [Logic and flow control](logic.md) |
| [ImpactConditionalBranchSelMode](logic.md#impactconditionalbranch-and-impactconditionalbranchselmode) | `ImpactConditionalBranchSelMode` | Returns tt_value or ff_value by a BOOLEAN; both are optional and both run. | [Logic and flow control](logic.md) |
| [ImpactConditionalStopIteration](stop_iteration.md#conditional-stop-iteration) | `ImpactConditionalStopIteration` | Ends Run (Instant) or Run (On Change) when its condition is true. | [Conditional Stop Iteration](stop_iteration.md) |
| [ImpactConvertDataType](logic.md#impactconvertdatatype) | `ImpactConvertDataType` | Turns any value into a STRING, a FLOAT, an INT and a BOOLEAN at once. | [Logic and flow control](logic.md) |
| [ImpactFloat](logic.md#values) | `ImpactFloat` | Holds a decimal number and returns it. | [Logic and flow control](logic.md) |
| [ImpactIfNone](logic.md#impactifnone) | `ImpactIfNone` | Tells whether a value exists, and passes a signal on. | [Logic and flow control](logic.md) |
| [ImpactInt](logic.md#values) | `ImpactInt` | Holds a whole number from 0 up and returns it. Linked to the select of a switch, it takes the range of that switch. | [Logic and flow control](logic.md) |
| [ImpactLogicalOperators](logic.md#impactlogicaloperators-and-impactneg) | `ImpactLogicalOperators` | Combines two BOOLEANs with and, or or xor. | [Logic and flow control](logic.md) |
| [ImpactNeg](logic.md#impactlogicaloperators-and-impactneg) | `ImpactNeg` | Returns the opposite of a BOOLEAN. | [Logic and flow control](logic.md) |
| [ImpactValueReceiver](logic.md#impactvaluesender-and-impactvaluereceiver) | `ImpactValueReceiver` | Gives the value that an ImpactValueSender sent last, as the type in typ. | [Logic and flow control](logic.md) |
| [ImpactValueSender](logic.md#impactvaluesender-and-impactvaluereceiver) | `ImpactValueSender` | Sends a number, text or boolean to every ImpactValueReceiver with the same link_id. | [Logic and flow control](logic.md) |
| [MASK isn't Empty](logic.md#mask-isnt-empty) | `ImpactIsNotEmptyMask` | Returns true when a mask has a pixel that is not 0. | [Logic and flow control](logic.md) |
| [SEGS isn't Empty](logic.md#segs-isnt-empty) | `ImpactIsNotEmptySEGS` | Returns true when a SEGS holds at least one SEG. | [Logic and flow control](logic.md) |

## ImpactPack/Logic/_for_test

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [ImpactImageInfo](logic.md#impactimageinfo-and-impactlatentinfo) | `ImpactImageInfo` | Returns the batch size, height, width and channels of an image. | [Logic and flow control](logic.md) |
| [ImpactLatentInfo](logic.md#impactimageinfo-and-impactlatentinfo) | `ImpactLatentInfo` | Returns the batch size, the size in pixels and the channels of a latent. | [Logic and flow control](logic.md) |
| [ImpactMinMax](logic.md#impactminmax) | `ImpactMinMax` | Returns the greater or the smaller of two values. | [Logic and flow control](logic.md) |
| [Queue Trigger](logic.md#queue-trigger-and-queue-trigger-countdown) | `ImpactQueueTrigger` | Queues the workflow again each time it runs. | [Logic and flow control](logic.md) |
| [Queue Trigger (Countdown)](logic.md#queue-trigger-and-queue-trigger-countdown) | `ImpactQueueTriggerCountdown` | Queues the workflow again until it ran total times, and numbers the prompts. | [Logic and flow control](logic.md) |
| [Remote Boolean (on prompt)](logic.md#remote-boolean-on-prompt-and-remote-int-on-prompt) | `ImpactRemoteBoolean` | Sets a boolean widget of another node when the prompt is queued. | [Logic and flow control](logic.md) |
| [Remote Int (on prompt)](logic.md#remote-boolean-on-prompt-and-remote-int-on-prompt) | `ImpactRemoteInt` | Sets a number widget of another node when the prompt is queued. | [Logic and flow control](logic.md) |
| [Set Mute State](logic.md#set-widget-value-and-set-mute-state) | `ImpactNodeSetMuteState` | Mutes another node by its ID, or makes it active again. | [Logic and flow control](logic.md) |
| [Set Widget Value](logic.md#set-widget-value-and-set-mute-state) | `ImpactSetWidgetValue` | Sets a widget of another node by its ID, for the next prompt. | [Logic and flow control](logic.md) |
| [Sleep](logic.md#execution-order-controller-and-sleep) | `ImpactSleep` | Waits a number of seconds, then passes a signal on. | [Logic and flow control](logic.md) |

## ImpactPack/Operation

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [Flatten Mask Batch](masks.md#flatten-mask-batch) | `ImpactFlattenMask` | Joins all masks of a batch into one mask. | [Mask nodes](masks.md) |
| [Image List to Image Batch](lists.md#converting-between-list-and-batch) | `ImageListToImageBatch` | Joins a list of images into one batch, scaling images of another size | [Lists and batches](lists.md) |
| [Mask Batch to Mask List](lists.md#converting-between-list-and-batch) | `MasksToMaskList` | Splits a batch of masks into a list of single masks | [Lists and batches](lists.md) |
| [Mask List to Mask Batch](lists.md#converting-between-list-and-batch) | `MaskListToMaskBatch` | Joins a list of masks into one batch, scaling masks of another size | [Lists and batches](lists.md) |
| [Mask Rect Area](masks.md#drawing-a-rectangle) | `MaskRectArea` | Makes a 512 x 512 mask with one rectangle, placed in percent. | [Mask nodes](masks.md) |
| [Mask Rect Area (Advanced)](masks.md#drawing-a-rectangle) | `MaskRectAreaAdvanced` | Makes a mask of a size you set with one rectangle, placed in pixels. | [Mask nodes](masks.md) |
| [MASK to SEGS](detectors.md#mask-to-segs) | `MaskToSEGS` | Turn a mask into SEGS, one SEG for each separate area or one for the whole mask | [Detectors](detectors.md) |
| [MASK to SEGS for Video](detailers.md#mask-to-segs-for-video) | `MaskToSEGS_for_AnimateDiff` | Turn a batch of masks into SEGS whose masks hold one mask for each frame | [Detailers](detailers.md) |
| [MediaPipe FaceMesh to SEGS](mediapipe.md#mediapipe-facemesh-to-segs) | `MediaPipeFaceMeshToSEGS` | Makes SEGS of the face, mouth, eyebrows, eyes and pupils from a MediaPipe face mesh picture | [MediaPipe FaceMesh to SEGS](mediapipe.md) |
| [Pixelwise(MASK & MASK)](masks.md#combining-two-masks) | `BitwiseAndMask` | Keeps the pixels that are set in both of two masks. | [Mask nodes](masks.md) |
| [Pixelwise(MASK + MASK)](masks.md#combining-two-masks) | `AddMask` | Adds two masks into one, with values above 1 cut to 1. | [Mask nodes](masks.md) |
| [Pixelwise(MASK - MASK)](masks.md#combining-two-masks) | `SubtractMask` | Takes the second mask away from the first. | [Mask nodes](masks.md) |
| [Pixelwise(SEGS & MASK)](masks.md#masks-inside-segs) | `ImpactSegsAndMask` | Cuts the mask of every SEG to one mask at the size of the image. | [Mask nodes](masks.md) |
| [Pixelwise(SEGS & MASKS ForEach)](masks.md#masks-inside-segs) | `ImpactSegsAndMaskForEach` | Cuts the mask of each SEG to its own mask of a batch, in order. | [Mask nodes](masks.md) |
| [Pixelwise(SEGS & SEGS)](masks.md#masks-inside-segs) | `BitwiseAndMaskForEach` | Keeps, in each mask of base_segs, only the part that overlaps the masks of mask_segs. | [Mask nodes](masks.md) |
| [Pixelwise(SEGS - SEGS)](masks.md#masks-inside-segs) | `SubtractMaskForEach` | Removes, from each mask of base_segs, the part that overlaps the masks of mask_segs. | [Mask nodes](masks.md) |
| [SEGS to MASK (combined)](segs.md#segs-to-masks) | `SegsToCombinedMask` | Returns one mask that holds the masks of all SEGs | [Working with SEGS](segs.md) |
| [ToBinaryMask](masks.md#tobinarymask) | `ToBinaryMask` | Sets every mask value above a threshold to 1 and every other value to 0. | [Mask nodes](masks.md) |

## ImpactPack/Pipe

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [Any PIPE -> BasicPipe](pipes.md#convert-between-pipes) | `AnyPipeToBasic` | Takes the first five entries of any pipe as a BASIC_PIPE | [BASIC_PIPE and DETAILER_PIPE](pipes.md) |
| [BasicPipe -> DetailerPipe](pipes.md#make-a-pipe) | `BasicPipeToDetailerPipe` | Adds detectors, a wildcard and a hook to a BASIC_PIPE to make a DETAILER_PIPE | [BASIC_PIPE and DETAILER_PIPE](pipes.md) |
| [BasicPipe -> DetailerPipe (SDXL)](pipes.md#sdxl-refiner) | `BasicPipeToDetailerPipeSDXL` | Makes a DETAILER_PIPE with an SDXL refiner from a base and a refiner BASIC_PIPE | [BASIC_PIPE and DETAILER_PIPE](pipes.md) |
| [DetailerPipe -> BasicPipe](pipes.md#convert-between-pipes) | `DetailerPipeToBasicPipe` | Splits a DETAILER_PIPE into a base and a refiner BASIC_PIPE | [BASIC_PIPE and DETAILER_PIPE](pipes.md) |
| [Edit BasicPipe](pipes.md#edit-a-pipe) | `EditBasicPipe` | Replaces the entries of a BASIC_PIPE whose inputs are connected | [BASIC_PIPE and DETAILER_PIPE](pipes.md) |
| [Edit DetailerPipe](pipes.md#edit-a-pipe) | `EditDetailerPipe` | Replaces the entries and the wildcard of a DETAILER_PIPE whose inputs are given | [BASIC_PIPE and DETAILER_PIPE](pipes.md) |
| [Edit DetailerPipe (SDXL)](pipes.md#sdxl-refiner) | `EditDetailerPipeSDXL` | Replaces entries of a DETAILER_PIPE, the four SDXL refiner entries included | [BASIC_PIPE and DETAILER_PIPE](pipes.md) |
| [FromBasicPipe](pipes.md#read-a-pipe) | `FromBasicPipe` | Returns the model, CLIP, VAE and both prompts of a BASIC_PIPE. | [BASIC_PIPE and DETAILER_PIPE](pipes.md) |
| [FromBasicPipe_v2](pipes.md#read-a-pipe) | `FromBasicPipe_v2` | Takes the five entries out of a BASIC_PIPE and passes the pipe on | [BASIC_PIPE and DETAILER_PIPE](pipes.md) |
| [FromDetailer (SDXL/pipe)](pipes.md#sdxl-refiner) | `FromDetailerPipeSDXL` | Takes the entries and the four SDXL refiner entries out of a DETAILER_PIPE | [BASIC_PIPE and DETAILER_PIPE](pipes.md) |
| [FromDetailerPipe](pipes.md#read-a-pipe) | `FromDetailerPipe` | Takes the model, prompts, detectors and hook out of a DETAILER_PIPE | [BASIC_PIPE and DETAILER_PIPE](pipes.md) |
| [FromDetailerPipe_v2](pipes.md#read-a-pipe) | `FromDetailerPipe_v2` | Takes the entries out of a DETAILER_PIPE and passes the pipe on | [BASIC_PIPE and DETAILER_PIPE](pipes.md) |
| [ToBasicPipe](pipes.md#make-a-pipe) | `ToBasicPipe` | Packs a model, CLIP, VAE and two prompts into one BASIC_PIPE link | [BASIC_PIPE and DETAILER_PIPE](pipes.md) |
| [ToDetailerPipe](pipes.md#make-a-pipe) | `ToDetailerPipe` | Packs a model, CLIP, VAE, prompts, detectors, wildcard and hook into a DETAILER_PIPE | [BASIC_PIPE and DETAILER_PIPE](pipes.md) |
| [ToDetailerPipeSDXL](pipes.md#sdxl-refiner) | `ToDetailerPipeSDXL` | Make a detailer pipe that also holds an SDXL refiner model, clip and prompts | [BASIC_PIPE and DETAILER_PIPE](pipes.md) |

## ImpactPack/Prompt

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [ImpactWildcardEncode](ImpactWildcard.md#behavior) | `ImpactWildcardEncode` | Turns a wildcard prompt into a conditioning and applies the LoRAs that its tags name | [ImpactWildcardProcessor/ImpactWildcardEncode](ImpactWildcard.md) |
| [ImpactWildcardProcessor](ImpactWildcard.md#behavior) | `ImpactWildcardProcessor` | Turns a wildcard prompt into a text, with each choice made by a seed | [ImpactWildcardProcessor/ImpactWildcardEncode](ImpactWildcard.md) |

## ImpactPack/Regional

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [CombineRegionalPrompts](regional_sampler.md#combineregionalprompts) | `CombineRegionalPrompts` | Joins several REGIONAL_PROMPTS into one, in the order the regions are sampled | [Regional Sampler](regional_sampler.md) |
| [RegionalPrompt](regional_sampler.md#regionalprompt) | `RegionalPrompt` | Binds a mask to a KSamplerAdvancedProvider sampler as one region for the Regional Sampler | [Regional Sampler](regional_sampler.md) |
| [RegionalSampler](regional_sampler.md#regionalsampler) | `RegionalSampler` | Samples each masked region with its own sampler and the rest with a base sampler, step by step | [Regional Sampler](regional_sampler.md) |
| [RegionalSamplerAdvanced](regional_sampler.md#regionalsampleradvanced) | `RegionalSamplerAdvanced` | Samples regions like RegionalSampler over a range of steps, as KSampler (Advanced) does | [Regional Sampler](regional_sampler.md) |

## ImpactPack/Sampler

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [KSamplerAdvancedProvider](regional_sampler.md#ksampleradvancedprovider) | `KSamplerAdvancedProvider` | Makes a step-by-step sampler from a basic pipe for the regional and TwoAdvanced samplers | [Regional Sampler](regional_sampler.md) |
| [KSamplerProvider](TwoSamplers.md#ksamplerprovider) | `KSamplerProvider` | Makes a sampler from a basic pipe for TwoSamplersForMask and its upscaler provider | [TwoSamplersForMask](TwoSamplers.md) |
| [TiledKSamplerProvider](TwoSamplers.md#tiledksamplerprovider) | `TiledKSamplerProvider` | Makes a sampler that samples in tiles, from a basic pipe, for TwoSamplersForMask and upscaling | [TwoSamplersForMask](TwoSamplers.md) |
| [TwoAdvancedSamplersForMask](TwoAdvancedSamplers.md#twoadvancedsamplersformask) | `TwoAdvancedSamplersForMask` | Samples inside and outside a mask with two samplers in turn at each step | [TwoAdvancedSamplersForMask](TwoAdvancedSamplers.md) |
| [TwoSamplersForMask](TwoSamplers.md#twosamplersformask) | `TwoSamplersForMask` | Samples a latent outside a mask with one sampler, then inside the mask with another | [TwoSamplersForMask](TwoSamplers.md) |

## ImpactPack/Simple

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [FaceDetailer](detailers.md#facedetailer--facedetailer-pipe) | `FaceDetailer` | Detect faces or other areas with a detector and refine each in one node, image by image | [Detailers](detailers.md) |
| [FaceDetailer (pipe)](detailers.md#facedetailer--facedetailer-pipe) | `FaceDetailerPipe` | Detect and refine like FaceDetailer with the models, prompts and detectors of a detailer pipe | [Detailers](detailers.md) |

## ImpactPack/Upscale

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [CfgScheduleHookProvider](upscale.md#denoiseschedulehookprovider-cfgschedulehookprovider-stepsschedulehookprovider) | `CfgScheduleHookProvider` | Move the cfg of an upscaler from its own value to a target over the iterative upscale steps | [Iterative upscale](upscale.md) |
| [DenoiseScheduleHookProvider](upscale.md#denoiseschedulehookprovider-cfgschedulehookprovider-stepsschedulehookprovider) | `DenoiseScheduleHookProvider` | Move the denoise of an upscaler from its own value to a target over the iterative upscale steps | [Iterative upscale](upscale.md) |
| [DetailerHookCombine](detailer_hooks.md#connect-and-combine-hooks) | `DetailerHookCombine` | Joins two DETAILER_HOOKs into one; hook1 acts first. | [Detailer hooks](detailer_hooks.md) |
| [Iterative Upscale (Image)](upscale.md#iterative-upscale-latenton-pixel-space-iterative-upscale-image) | `IterativeImageUpscale` | Enlarge an image in several steps, resizing and sampling it with an UPSCALER in each step | [Iterative upscale](upscale.md) |
| [Iterative Upscale (Latent/on Pixel Space)](upscale.md#iterative-upscale-latenton-pixel-space-iterative-upscale-image) | `IterativeLatentUpscale` | Enlarge a latent in several steps, resizing and sampling it with an UPSCALER in each step | [Iterative upscale](upscale.md) |
| [Latent Scale (on Pixel Space)](upscale.md#latent-scale-on-pixel-space) | `LatentPixelScale` | Resize a latent through pixel space by decoding, resizing and encoding it, without sampling | [Iterative upscale](upscale.md) |
| [NoiseInjectionHookProvider](upscale.md#noiseinjectionhookprovider) | `NoiseInjectionHookProvider` | Adds noise to the latent of each iterative upscale step. | [Iterative upscale](upscale.md) |
| [PixelKSampleHookCombine](pk_hook.md#join-two-hooks) | `PixelKSampleHookCombine` | Joins two PK_HOOKs into one for an iterative upscaler; hook1 acts first. | [PK_HOOK (Pixel KSample Hook)](pk_hook.md) |
| [PixelKSampleUpscalerProvider](upscale.md#pixelksampleupscalerprovider-pixelksampleupscalerproviderpipe) | `PixelKSampleUpscalerProvider` | Make an upscaler that resizes each step of an iterative upscale and samples it like a KSampler | [Iterative upscale](upscale.md) |
| [PixelKSampleUpscalerProviderPipe](upscale.md#pixelksampleupscalerprovider-pixelksampleupscalerproviderpipe) | `PixelKSampleUpscalerProviderPipe` | Make the KSampler upscaler from a BASIC_PIPE, with an optional tile ControlNet | [Iterative upscale](upscale.md) |
| [PixelTiledKSampleUpscalerProvider](upscale.md#pixeltiledksampleupscalerprovider-pixeltiledksampleupscalerproviderpipe) | `PixelTiledKSampleUpscalerProvider` | Make an upscaler that samples each step of an iterative upscale in tiles, for less VRAM | [Iterative upscale](upscale.md) |
| [PixelTiledKSampleUpscalerProviderPipe](upscale.md#pixeltiledksampleupscalerprovider-pixeltiledksampleupscalerproviderpipe) | `PixelTiledKSampleUpscalerProviderPipe` | Makes an upscaler that samples each step in tiles, with the model and prompts of a BASIC_PIPE | [Iterative upscale](upscale.md) |
| [StepsScheduleHookProvider](upscale.md#denoiseschedulehookprovider-cfgschedulehookprovider-stepsschedulehookprovider) | `StepsScheduleHookProvider` | Move the sampling steps of an upscaler from its own value to a target over the upscale steps | [Iterative upscale](upscale.md) |
| [TwoSamplersForMask Upscaler Provider](upscale.md#twosamplersformask-upscaler-provider-twosamplersformask-upscaler-provider-pipe) | `TwoSamplersForMaskUpscalerProvider` | Makes an upscaler that samples a mask and the rest with two KSAMPLERs in each step | [Iterative upscale](upscale.md) |
| [TwoSamplersForMask Upscaler Provider (pipe)](upscale.md#twosamplersformask-upscaler-provider-twosamplersformask-upscaler-provider-pipe) | `TwoSamplersForMaskUpscalerProviderPipe` | Make an upscaler that samples a mask and the rest with two samplers, VAE from a BASIC_PIPE | [Iterative upscale](upscale.md) |
| [UnsamplerHookProvider](upscale.md#unsamplerhookprovider) | `UnsamplerHookProvider` | Runs a sampler backwards on the latent of each iterative upscale step before it is sampled. | [Iterative upscale](upscale.md) |
| [Upscaler (SEGS)](upscale.md#upscaler-segs) | `SEGSUpscaler` | Enlarge a picture once and sample only the areas of a SEGS again at the new size | [Iterative upscale](upscale.md) |
| [Upscaler (SEGS/pipe)](upscale.md#upscaler-segs) | `SEGSUpscalerPipe` | Enlarge a picture once and sample the areas of a SEGS again, with a BASIC_PIPE | [Iterative upscale](upscale.md) |

## ImpactPack/Util

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [Apply Crop Region Hook (SEGS)](detailer_hooks.md#apply-a-crop-region-hook-to-existing-segs) | `ImpactSEGSApplyCropRegionHook` | Gives each SEG of a SEGS the crop region that a crop region hook makes of it. | [Detailer hooks](detailer_hooks.md) |
| [Assemble (SEGS list)](segs_list.md#decompose-segs-list--assemble-segs-list) | `ImpactAssembleSEGSList` | Puts the elements back into the SEGS they came from, keeping the list | [Decompose (SEGS list) / Assemble (SEGS list)](segs_list.md) |
| [Assemble (SEGS)](segs.md#decompose-and-assemble) | `ImpactAssembleSEGS` | Puts a header and a list of SEG_ELT elements together into one SEGS | [Working with SEGS](segs.md) |
| [BlackPatchRetryHookProvider](detailer_hooks.md#retry-a-black-patch) | `BlackPatchRetryHookProvider` | Makes Detailer (SEGS) with auto retry sample again a dark, flat patch. | [Detailer hooks](detailer_hooks.md) |
| [Bounding Boxes to SEGS](detectors.md#bounding-boxes-to-segs) | `ImpactBoundingBoxesToSEGS` | Makes SEGS from the BOUNDING_BOX of ComfyUI nodes such as SAM3 Detect, for the Detailer | [Detectors](detectors.md) |
| [CLIPSegDetectorProvider](clipseg.md#clipsegdetectorprovider) | `CLIPSegDetectorProvider` | Gives a BBOX_DETECTOR that finds what a text names with CLIPSeg; needs the CLIPSeg node | [Combination with CLIPSeg](clipseg.md) |
| [Combine Conditionings](lists.md#combining-conditionings) | `ImpactCombineConditionings` | Puts the entries of several conditionings side by side into one | [Lists and batches](lists.md) |
| [Concat Conditionings](lists.md#combining-conditionings) | `ImpactConcatConditionings` | Appends the tokens of further conditionings to each entry of the first | [Lists and batches](lists.md) |
| [ControlNetApply (SEGS)](segs.md#controlnetapply-segs) | `ImpactControlNetApplyAdvancedSEGS` | Attaches a ControlNet to every SEG, with the control image cut to each crop region | [Working with SEGS](segs.md) |
| [ControlNetApply (SEGS) - DEPRECATED](segs.md#deprecated-controlnetapply-node) (deprecated) | `ImpactControlNetApplySEGS` | Deprecated: attaches a ControlNet to every SEG; use ControlNetApply (SEGS) | [Working with SEGS](segs.md) |
| [Count Elts in SEGS](segs.md#count-elts-in-segs) | `ImpactCount_Elts_in_SEGS` | Returns the number of SEGs in a SEGS | [Working with SEGS](segs.md) |
| [Decompose (SEGS list)](segs_list.md#decompose-segs-list--assemble-segs-list) | `ImpactDecomposeSEGSList` | Takes a list of SEGS apart and notes on each element which SEGS it came from | [Decompose (SEGS list) / Assemble (SEGS list)](segs_list.md) |
| [Decompose (SEGS)](segs.md#decompose-and-assemble) | `ImpactDecomposeSEGS` | Takes a SEGS apart into its header and a list of SEG_ELT elements | [Working with SEGS](segs.md) |
| [Dilate Mask](masks.md#dilate-mask) | `ImpactDilateMask` | Grows a mask, or each mask of a batch, by a number of pixels, or shrinks it with a negative number. | [Mask nodes](masks.md) |
| [Dilate Mask (SEG_ELT)](segs.md#change-the-mask-or-the-bbox-of-one-seg) | `ImpactDilate_Mask_SEG_ELT` | Grows or shrinks the mask of one SEG_ELT | [Working with SEGS](segs.md) |
| [Dilate Mask (SEGS)](segs.md#masks) | `ImpactDilateMaskInSEGS` | Grows or shrinks the mask of every SEG in a SEGS | [Working with SEGS](segs.md) |
| [Edit SEG_ELT](segs.md#edit-a-seg) | `ImpactEdit_SEG_ELT` | Replaces the parts of a SEG_ELT that you connect and keeps the others | [Working with SEGS](segs.md) |
| [EmptySegs](segs.md#emptysegs) | `EmptySegs` | Returns a SEGS without SEGs, the empty choice for a switch | [Working with SEGS](segs.md) |
| [Execution Order Controller](logic.md#execution-order-controller-and-sleep) | `ImpactExecutionOrderController` | Passes a value on only after the node that gives its signal has run. | [Logic and flow control](logic.md) |
| [From SEG_ELT](segs.md#read-the-parts-of-a-seg) | `ImpactFrom_SEG_ELT` | Returns the image, mask, crop region, bbox, ControlNet, confidence, label and latent of a SEG_ELT | [Working with SEGS](segs.md) |
| [From SEG_ELT bbox](segs.md#the-coordinates-of-a-seg) | `ImpactFrom_SEG_ELT_bbox` | Returns left, top, right and bottom of the bbox of a SEG as numbers | [Working with SEGS](segs.md) |
| [From SEG_ELT crop_region](segs.md#the-coordinates-of-a-seg) | `ImpactFrom_SEG_ELT_crop_region` | Returns left, top, right and bottom of the crop region of a SEG as numbers | [Working with SEGS](segs.md) |
| [Gaussian Blur Mask](masks.md#gaussian-blur-mask) | `ImpactGaussianBlurMask` | Softens the edges of a mask with a Gaussian blur, for feathering. | [Mask nodes](masks.md) |
| [Gaussian Blur Mask (SEGS)](segs.md#masks) | `ImpactGaussianBlurMaskInSEGS` | Softens the edges of the mask of every SEG in a SEGS | [Working with SEGS](segs.md) |
| [Image Batch to Image List](lists.md#converting-between-list-and-batch) | `ImpactImageBatchToImageList` | Splits a batch of images into a list of single images | [Lists and batches](lists.md) |
| [Image Receiver](sender_receiver.md#image-receiver) | `ImageReceiver` | Gives the picture that an Image Sender with the same link_id sent last. | [Image Sender, Image Receiver, Latent Sender Latent Receiver](sender_receiver.md) |
| [Image Sender](sender_receiver.md#image-sender) | `ImageSender` | Shows images and sends them to every Image Receiver with the same link_id. | [Image Sender, Image Receiver, Latent Sender Latent Receiver](sender_receiver.md) |
| [Impact Scheduler Adapter](upscale.md#impact-scheduler-adapter) | `ImpactSchedulerAdapter` | Turns a scheduler value of ComfyUI's nodes into the scheduler type of the Impact nodes | [Iterative upscale](upscale.md) |
| [ImpactControlNetClearSEGS](segs.md#impactcontrolnetclearsegs) | `ImpactControlNetClearSEGS` | Removes every ControlNet and IPAdapter from the SEGs | [Working with SEGS](segs.md) |
| [Inversed Switch (Any)](switch.md#inversedswitch-any) | `ImpactInversedSwitch` | Sends its input to the output that select names; the nodes behind the other outputs do not run. | [Switch (Any) / InversedSwitch (Any)](switch.md) |
| [IPAdapterApply (SEGS)](segs.md#ipadapterapply-segs) | `ImpactIPAdapterApplySEGS` | Attaches an IPAdapter with a reference image to each SEG, for the Detailer. | [Working with SEGS](segs.md) |
| [LamaRemoverDetailerHookProvider](detailer_hooks.md#remove-regions-with-lama) | `LamaRemoverDetailerHookProvider` | Fills the masked region of each crop with Lama; needs comfyui-lama-remover. | [Detailer hooks](detailer_hooks.md) |
| [LatentReceiver](sender_receiver.md#latent-sender-and-latent-receiver) | `LatentReceiver` | Gives the latent that a LatentSender with the same link_id sent last. | [Image Sender, Image Receiver, Latent Sender Latent Receiver](sender_receiver.md) |
| [LatentSender](sender_receiver.md#latent-sender-and-latent-receiver) | `LatentSender` | Saves a latent with a preview and sends it to every LatentReceiver with the same link_id. | [Image Sender, Image Receiver, Latent Sender Latent Receiver](sender_receiver.md) |
| List Bridge (deprecated) | `ImpactListBridge` | Deprecated: passes a list on unchanged. Link the two nodes directly | |
| [Make Image Batch](lists.md#making-a-list-or-a-batch) | `ImpactMakeImageBatch` | Joins its image inputs into one batch at the size of the first | [Lists and batches](lists.md) |
| [Make Image List](lists.md#making-a-list-or-a-batch) | `ImpactMakeImageList` | Puts its image inputs into a list, each at its own size | [Lists and batches](lists.md) |
| [Make List (Any)](lists.md#making-a-list-or-a-batch) | `ImpactMakeAnyList` | Puts values of any type from its inputs into a list | [Lists and batches](lists.md) |
| [Make Mask Batch](lists.md#making-a-list-or-a-batch) | `ImpactMakeMaskBatch` | Joins its mask inputs into one batch at the size of the first | [Lists and batches](lists.md) |
| [Make Mask List](lists.md#making-a-list-or-a-batch) | `ImpactMakeMaskList` | Puts its mask inputs into a list, each at its own size | [Lists and batches](lists.md) |
| [Make Tile SEGS](upscale.md#make-tile-segs) | `ImpactMakeTileSEGS` | Cut a picture into overlapping square tiles as SEGS, with optional irregular edges and filters | [Iterative upscale](upscale.md) |
| [Picker (SEGS)](segs.md#by-hand) | `ImpactSEGSPicker` | Passes on the SEGs you pick in a gallery of their pictures | [Working with SEGS](segs.md) |
| [Preview Bridge (Image)](previewbridge.md#painting-a-mask) | `PreviewBridge` | Shows a picture and passes it on with a mask that you paint on it in the MaskEditor | [PreviewBridge: Nodes for supporting 'Clipspace' utilization](previewbridge.md) |
| [Preview Bridge (Latent)](masks.md#painting-a-noise-mask) | `PreviewBridgeLatent` | Shows a latent as a picture and puts a mask painted on it on the latent as its noise mask. | [Mask nodes](masks.md) |
| [PreviewDetailerHookProvider](detailer_hooks.md#watch-detailing-progress) | `PreviewDetailerHookProvider` | Shows the image on the node each time a Detailer or Upscaler (SEGS) pastes a region. | [Detailer hooks](detailer_hooks.md) |
| [Reencode Latent](upscale.md#reencode-latent-reencode-latent-pipe) | `ReencodeLatent` | Decode a latent with one VAE and encode it with another, to hand it to a model with another VAE | [Iterative upscale](upscale.md) |
| [Reencode Latent (pipe)](upscale.md#reencode-latent-reencode-latent-pipe) | `ReencodeLatentPipe` | Decode a latent with the VAE of one BASIC_PIPE and encode it with the VAE of another | [Iterative upscale](upscale.md) |
| [Remove Image from SEGS](segs.md#the-image-a-seg-carries) | `RemoveImageFromSEGS` | Take the image out of every SEG, so nodes crop the picture they are given | [Working with SEGS](segs.md) |
| [Remove Noise Mask](masks.md#remove-noise-mask) | `RemoveNoiseMask` | Removes the noise mask from a latent, so that a sampler changes the whole picture. | [Mask nodes](masks.md) |
| [ScaleBy BBOX (SEG_ELT)](segs.md#change-the-mask-or-the-bbox-of-one-seg) | `ImpactScaleBy_BBOX_SEG_ELT` | Scales the bbox of a SEG_ELT around its middle and clears the mask outside it | [Working with SEGS](segs.md) |
| [SEGS Assign (label)](segs.md#labels) | `ImpactSEGSLabelAssign` | Gives the SEGs new labels, in their order | [Working with SEGS](segs.md) |
| [SEGS Concat](segs.md#segs-concat) | `ImpactSEGSConcat` | Puts the SEGs of several SEGS into one SEGS | [Working with SEGS](segs.md) |
| [SEGS Filter (intersection)](segs.md#by-overlap) | `ImpactSEGSIntersectionFilter` | Removes the SEGs of segs1 that a SEG of segs2 mostly covers | [Working with SEGS](segs.md) |
| [SEGS Filter (label)](segs.md#by-label) | `ImpactSEGSLabelFilter` | Keeps the SEGs with the labels you list and returns the others apart | [Working with SEGS](segs.md) |
| [SEGS Filter (non max suppression)](segs.md#by-overlap) | `ImpactSEGSNMSFilter` | Removes SEGs that overlap a SEG of higher confidence | [Working with SEGS](segs.md) |
| [SEGS Filter (ordered)](segs.md#by-size-and-place) | `ImpactSEGSOrderedFilter` | Sorts the SEGs by size, place or confidence and takes some of them | [Working with SEGS](segs.md) |
| [SEGS Filter (range)](segs.md#by-size-and-place) | `ImpactSEGSRangeFilter` | Keeps the SEGs whose size, place or confidence lies in a range | [Working with SEGS](segs.md) |
| [SEGS Merge](segs.md#segs-merge) | `ImpactSEGSMerge` | Makes one SEG of all SEGs, so that a Detailer refines them in one crop | [Working with SEGS](segs.md) |
| [SEGS to Bounding Boxes](segs.md#segs-to-bounding-boxes) | `ImpactSEGSToBoundingBoxes` | Gives the box of each SEG to ComfyUI nodes that take a BOUNDING_BOX | [Working with SEGS](segs.md) |
| [SEGS to Mask Batch](segs.md#segs-to-masks) | `ImpactSEGSToMaskBatch` | Returns a batch with a full-size mask for each SEG | [Working with SEGS](segs.md) |
| [SEGS to Mask List](segs.md#segs-to-masks) | `ImpactSEGSToMaskList` | Returns a list with a full-size mask for each SEG | [Working with SEGS](segs.md) |
| [SEGSLabelFilterDetailerHookProvider](detailer_hooks.md#choose-which-detections-to-refine) | `SEGSLabelFilterDetailerHookProvider` | Keeps the detections whose label is in a list, at the detector. | [Detailer hooks](detailer_hooks.md) |
| [SEGSOrderedFilterDetailerHookProvider](detailer_hooks.md#choose-which-detections-to-refine) | `SEGSOrderedFilterDetailerHookProvider` | Keeps the detections that rank in a range by size or position, at the detector. | [Detailer hooks](detailer_hooks.md) |
| [SEGSPreview](segs.md#segspreview) | `SEGSPreview` | Shows a picture of each SEG, see-through outside its mask | [Working with SEGS](segs.md) |
| [SEGSPreview (CNET Image)](segs.md#segspreview-cnet-image) | `SEGSPreviewCNet` | Shows the ControlNet control image of each SEG | [Working with SEGS](segs.md) |
| [SEGSRangeFilterDetailerHookProvider](detailer_hooks.md#choose-which-detections-to-refine) | `SEGSRangeFilterDetailerHookProvider` | Keeps the detections whose crop region size or position lies in a range, at the detector. | [Detailer hooks](detailer_hooks.md) |
| [SEGSRoundCornersDetailerHookProvider](detailer_hooks.md#round-the-corners-of-the-mask) | `SEGSRoundCornersDetailerHookProvider` | Rounds the corners of the mask of each detection, at the detector. | [Detailer hooks](detailer_hooks.md) |
| [SEGSToImageList](segs.md#segstoimagelist) | `SEGSToImageList` | Returns the picture of each SEG as a list of images | [Working with SEGS](segs.md) |
| [Select Nth Item (Any list)](lists.md#select-nth-item-any-list) | `ImpactSelectNthItemOfAnyList` | Returns one item of a list by its index, counting from the end for negative values | [Lists and batches](lists.md) |
| [Set Default Image for SEGS](segs.md#the-image-a-seg-carries) | `SetDefaultImageForSEGS` | Puts the crop of an image into every SEG, for the previews and SEGSDetailer | [Working with SEGS](segs.md) |
| [String List to String](detectors.md#string-list-to-string) | `StringListToString` | Joins the items of a list of strings into one string | [Detectors](detectors.md) |
| [String Selector](logic.md#string-selector) | `ImpactStringSelector` | Returns one line or one #-block of a text, picked by a number. | [Logic and flow control](logic.md) |
| [Switch (Any)](switch.md#switch-any) | `ImpactSwitch` | Passes on the input that select names, and runs only that input. | [Switch (Any) / InversedSwitch (Any)](switch.md) |
| [Switch (images, mask)](logic.md#switch-images-mask) | `ImageMaskSwitch` | Passes on one of four pairs of an image and a mask, chosen by select. | [Logic and flow control](logic.md) |
| [Switch (latent/legacy)](logic.md#legacy-switches) | `LatentSwitch` | Passes on the input that select names; the same node as Switch (Any) under an older ID. | [Logic and flow control](logic.md) |
| [Switch (SEGS/legacy)](logic.md#legacy-switches) | `SEGSSwitch` | Passes on the input that select names; the same node as Switch (Any) under an older ID. | [Logic and flow control](logic.md) |
| [Wildcard Prompt from String](ImpactWildcard.md#wildcard-prompt-from-string) | `WildcardPromptFromString` | Turns one line of tags for each SEG into a [LAB] wildcard for a Detailer | [ImpactWildcardProcessor/ImpactWildcardEncode](ImpactWildcard.md) |

## ImpactPack/sampling

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [GITSScheduler Func Provider](detailers.md#gitsscheduler-func-provider) | `GITSSchedulerFuncProvider` | Give a Detailer or sampler a GITSScheduler noise schedule in place of its scheduler | [Detailers](detailers.md) |
| [KSampler (Advanced/pipe)](pipes.md#samplers-that-take-a-basic-pipe) | `ImpactKSamplerAdvancedBasicPipe` | Samples a latent with a BASIC_PIPE and the step range of KSampler (Advanced) | [BASIC_PIPE and DETAILER_PIPE](pipes.md) |
| [KSampler (pipe)](pipes.md#samplers-that-take-a-basic-pipe) | `ImpactKSamplerBasicPipe` | Samples a latent with the model and prompts of a BASIC_PIPE, like KSampler | [BASIC_PIPE and DETAILER_PIPE](pipes.md) |
| [Negative Cond Placeholder](pipes.md#negative-cond-placeholder) | `ImpactNegativeConditioningPlaceholder` | Stands for the negative of a model without one, such as FLUX.1, in the pack's samplers | [BASIC_PIPE and DETAILER_PIPE](pipes.md) |
| [SIGMAS Scheduler Func Provider](detailers.md#sigmas-scheduler-func-provider) | `SigmasSchedulerFuncProvider` | Give a Detailer or sampler the SIGMAS of another node as its noise schedule, in place of its scheduler and steps | [Detailers](detailers.md) |
