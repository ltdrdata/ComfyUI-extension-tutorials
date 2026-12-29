# Node catalog of the Inspire Pack

Every node of the Inspire Pack, under the menu it is in. The name of a node leads to the part of the tutorial that explains it.

* The name in the first column is the one the node shows on the canvas. The second column is the ID of the node: node search finds a node by either.
* To find a node on this page, search the page for the name on the node's title bar.

## InspirePack/Backend

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [Cache Backend Data (Inspire)](BackendCache.md#cache-backend-data) | `CacheBackendData //Inspire` | Keeps any data in the server's cache under a text key, for other workflows to take | [Backend cache](BackendCache.md) |
| [Cache Backend Data [NumberKey] (Inspire)](BackendCache.md#number-keys) | `CacheBackendDataNumberKey //Inspire` | Keeps any data in the server's cache under a number key | [Backend cache](BackendCache.md) |
| [Cache Backend Data List (Inspire)](BackendCache.md#lists) | `CacheBackendDataList //Inspire` | Keeps a whole list in the server's cache under one text key | [Backend cache](BackendCache.md) |
| [Cache Backend Data List [NumberKey] (Inspire)](BackendCache.md#lists) | `CacheBackendDataNumberKeyList //Inspire` | Keeps a whole list in the server's cache under one number key | [Backend cache](BackendCache.md) |
| [Cache Bridge (Inspire)](BackendCache.md#cache-bridge) | `CacheBridge //Inspire` | Keeps the data that passes through it in the server's cache and gives it out on later runs, so the nodes before it run only after a flip of trigger | [Backend cache](BackendCache.md) |
| [Is Cached (Inspire)](BackendCache.md#is-cached) | `IsCached //Inspire` | Returns True when a text key is in the cache | [Backend cache](BackendCache.md) |
| [Remove Backend Data (Inspire)](BackendCache.md#removing-data) | `RemoveBackendData //Inspire` | Removes a text key from the cache, or every key with * | [Backend cache](BackendCache.md) |
| [Remove Backend Data [NumberKey] (Inspire)](BackendCache.md#number-keys) | `RemoveBackendDataNumberKey //Inspire` | Removes a number key from the cache | [Backend cache](BackendCache.md) |
| [Retrieve Backend Data (Inspire)](BackendCache.md#retrieve-backend-data) | `RetrieveBackendData //Inspire` | Returns the data cached under a text key, or None when the key is not there | [Backend cache](BackendCache.md) |
| [Retrieve Backend Data [NumberKey] (Inspire)](BackendCache.md#number-keys) | `RetrieveBackendDataNumberKey //Inspire` | Returns the data cached under a number key, or None when the key is not there | [Backend cache](BackendCache.md) |
| [Shared Checkpoint Loader (Inspire)](BackendCache.md#shared-checkpoint-loader) | `CheckpointLoaderSimpleShared //Inspire` | Loads a checkpoint once and shares it with other workflows through the cache | [Backend cache](BackendCache.md) |
| [Shared Diffusion Model Loader (Inspire)](BackendCache.md#shared-diffusion-model-loader-and-shared-text-encoder-loader) | `LoadDiffusionModelShared //Inspire` | Loads a diffusion model once and shares it with other workflows through the cache | [Backend cache](BackendCache.md) |
| [Shared Text Encoder Loader (Inspire)](BackendCache.md#shared-diffusion-model-loader-and-shared-text-encoder-loader) | `LoadTextEncoderShared //Inspire` | Loads one to three text encoders once and shares them with other workflows through the cache | [Backend cache](BackendCache.md) |
| [Show Cached Info (Inspire)](BackendCache.md#show-cached-info) | `ShowCachedInfo //Inspire` | Lists the cached keys and tag sizes, with buttons to remove keys, clear and set sizes | [Backend cache](BackendCache.md) |
| [Stable Cascade Checkpoint Loader (Inspire)](BackendCache.md#stable-cascade-checkpoint-loader) | `StableCascade_CheckpointLoader //Inspire` | Loads the stage B and stage C checkpoints of Stable Cascade, optionally through the cache | [Backend cache](BackendCache.md) |

## InspirePack/Detector

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [MediaPipeFaceMesh Detector Provider](SEGSControlNet.md#mediapipefacemesh-detector-provider) | `MediaPipeFaceMeshDetectorProvider //Inspire` | Give BBOX and SEGM detectors that find faces and face parts with MediaPipe | [SEGS ControlNet](SEGSControlNet.md) |

## InspirePack/List

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [Drop Items (Inspire)](Lists.md#drop-items) | `DropItems //Inspire` | Empties the remaining items of a Foreach loop, so that the loop stops after this turn | [Lists and loops](Lists.md) |
| [Float Range (Inspire)](Lists.md#float-range) | `FloatRange //Inspire` | Makes a list of FLOAT values from start to stop, step apart | [Lists and loops](Lists.md) |
| [Foreach List◀ (Inspire)](Lists.md#foreach-list) | `ForeachListEnd //Inspire` | Ends a Foreach loop, hands each turn's result to the next turn and returns the last one | [Lists and loops](Lists.md) |
| [Worklist To Item List (Inspire)](Lists.md#worklist-to-item-list) | `WorklistToItemList //Inspire` | Puts all items of a list into one ITEM_LIST for a Foreach loop | [Lists and loops](Lists.md) |
| [▶Foreach List (Inspire)](Lists.md#foreach-list) | `ForeachListBegin //Inspire` | Starts a loop that runs the nodes up to Foreach List◀ once per item, carrying the result | [Lists and loops](Lists.md) |

## InspirePack/LoraBlockWeight

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [Apply LoRA Block Weight](LoraBlockWeight.md#make-and-apply-lora-block-weight) | `ApplyLBW //Inspire` | Applies an LBW_MODEL to a model and a CLIP at a strength | [LoRA Block Weight](LoraBlockWeight.md) |
| [Create Hook LoRA Block Weight](LoraBlockWeight.md#create-hook-lora-block-weight) | `CreateHookLBW //Inspire` | Turns an LBW_MODEL into HOOKS that apply the LoRA only to the prompts that carry them | [LoRA Block Weight](LoraBlockWeight.md) |
| [Load LoRA Block Weight](LoraBlockWeight.md#save-and-load-lora-block-weight) | `LoadLBW //Inspire` | Loads an LBW_MODEL from a .lbw.safetensors file in models/lbw_models | [LoRA Block Weight](LoraBlockWeight.md) |
| [LoRA Block Info](LoraBlockWeight.md#lora-block-info) | `LoraBlockInfo //Inspire` | Lists the blocks of a LoRA and the sub-blocks of each in its text box after a Run | [LoRA Block Weight](LoraBlockWeight.md) |
| [LoRA Loader (Block Weight)](LoraBlockWeight.md#lora-loader-block-weight) | `LoraLoaderBlockWeight //Inspire` | Loads a LoRA and applies each of its blocks with its own weight | [LoRA Block Weight](LoraBlockWeight.md) |
| [Make LoRA Block Weight](LoraBlockWeight.md#make-and-apply-lora-block-weight) | `MakeLBW //Inspire` | Reads a LoRA with a block vector into an LBW_MODEL without applying it | [LoRA Block Weight](LoraBlockWeight.md) |
| [Save LoRA Block Weight](LoraBlockWeight.md#save-and-load-lora-block-weight) | `SaveLBW //Inspire` | Saves an LBW_MODEL as a .lbw.safetensors file in models/lbw_models | [LoRA Block Weight](LoraBlockWeight.md) |
| [Stack LoRA Block Weight](LoraBlockWeight.md#several-loras-in-one-lbw_model) | `StackLBW //Inspire` | Puts an LBW_MODEL on another one with strengths of its own, as one LBW_MODEL | [LoRA Block Weight](LoraBlockWeight.md) |
| [XY Input: LoRA Block Weight](LoraBlockWeight.md#xy-input-lora-block-weight) | `XY Input: Lora Block Weight //Inspire` | Makes the X and Y inputs that compare block vectors in the XY Plot of Efficiency Nodes | [LoRA Block Weight](LoraBlockWeight.md) |

## InspirePack/Prompt

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [Bind [ImageList, PromptList] (Inspire)](PromptsFromFiles.md#bind-imagelist-promptlist) | `BindImageListPromptList //Inspire` | Pairs a list of pictures with a list of prompts, with a default prompt for pictures left over | [Prompts from files](PromptsFromFiles.md) |
| [Composite Noise (Inspire)](Samplers.md#composite-noise) | `CompositeNoise //Inspire` | Pastes one noise into another at a position, for the noise input of the advanced samplers. | [Samplers and noise](Samplers.md) |
| [Global Sampler (Inspire)](GlobalSeed.md#global-sampler) | `GlobalSampler //Inspire` | Sets sampler_name and scheduler of every sampler of the workflow at Run, with no link | [Global Seed, Seed Logger and Global Sampler](GlobalSeed.md) |
| [Global Seed (Inspire)](GlobalSeed.md#global-seed) | `GlobalSeed //Inspire` | Sets every seed and noise_seed widget of the workflow at Run, with no link | [Global Seed, Seed Logger and Global Sampler](GlobalSeed.md) |
| [Load Prompts From Dir (Inspire)](PromptsFromFiles.md#load-prompts-from-dir) | `LoadPromptsFromDir //Inspire` | Reads the prompts of every .txt file in a folder of prompt files as one list | [Prompts from files](PromptsFromFiles.md) |
| [Load Prompts From File (Inspire)](PromptsFromFiles.md#load-prompts-from-file) | `LoadPromptsFromFile //Inspire` | Reads all prompts of one prompt file, or of a typed text, as a list | [Prompts from files](PromptsFromFiles.md) |
| [Load Single Prompt From File (Inspire)](PromptsFromFiles.md#load-single-prompt-from-file) | `LoadSinglePromptFromFile //Inspire` | Reads one prompt of a prompt file, chosen by its number | [Prompts from files](PromptsFromFiles.md) |
| [Make Basic Pipe (Inspire)](Prompts.md#make-basic-pipe) | `MakeBasicPipe //Inspire` | Loads a checkpoint and encodes two wildcard texts into a BASIC_PIPE; needs ComfyUI_ADV_CLIP_emb | [Prompts and conditioning](Prompts.md) |
| [Prompt Builder (Inspire)](Prompts.md#prompt-builder) | `PromptBuilder //Inspire` | Adds ready-made presets from category lists to a text box and returns the text | [Prompts and conditioning](Prompts.md) |
| [Prompt Extractor (Inspire)](Prompts.md#prompt-extractor) | `PromptExtractor //Inspire` | Lists the prompt texts saved in a picture and returns the two you pick by ID | [Prompts and conditioning](Prompts.md) |
| [Prompt Extractor From Dir (Inspire)](Prompts.md#prompt-extractor-from-dir) | `PromptExtractorFromDir //Inspire` | Reads the prompt texts saved in every picture of a folder and returns the two you pick by ID as lists | [Prompts and conditioning](Prompts.md) |
| [Seed Explorer (Inspire)](Samplers.md#seed-explorer) | `SeedExplorer //Inspire` | Makes noise from a seed prompt: a seed and the variation seeds mixed into it. | [Samplers and noise](Samplers.md) |
| [Seed Logger (Inspire)](GlobalSeed.md#seed-logger) | `SeedLogger //Inspire` | Keeps a list of the seeds of the last runs in a text box | [Global Seed, Seed Logger and Global Sampler](GlobalSeed.md) |
| [Unzip Prompt (Inspire)](PromptsFromFiles.md#unzip-prompt-and-zip-prompt) | `UnzipPrompt //Inspire` | Splits a prompt of a loader into its positive text, negative text and name | [Prompts from files](PromptsFromFiles.md) |
| [Wildcard Encode (Inspire)](Prompts.md#wildcard-encode) | `WildcardEncode //Inspire` | Fills in wildcards, applies LoRA tags and encodes the text; needs ComfyUI_ADV_CLIP_emb | [Prompts and conditioning](Prompts.md) |
| [Zip Prompt (Inspire)](PromptsFromFiles.md#unzip-prompt-and-zip-prompt) | `ZipPrompt //Inspire` | Puts a positive text, a negative text and a name into one prompt for Bind or Unzip Prompt | [Prompts from files](PromptsFromFiles.md) |

## InspirePack/Regional

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [Apply Regional Adapters (Inspire)](RegionalAdapters.md#apply-regional-adapters) | `ApplyRegionalAdapters //Inspire` | Applies Regional Adapter entries of any kind to a model and the prompt before the sampler | [Regional adapters](RegionalAdapters.md) |
| [Apply Regional IPAdapters (Inspire)](RegionalAdapters.md#the-deprecated-regional-ipadapter-nodes) (deprecated) | `ApplyRegionalIPAdapters //Inspire` | Deprecated: applies Regional IPAdapter entries to the model of a pipe; use Apply Regional Adapters | [Regional adapters](RegionalAdapters.md) |
| [Color Mask To Depth Mask (Inspire)](RegionalPrompts.md#color-mask-to-depth-mask) | `ColorMaskToDepthMask //Inspire` | Turns the colors of a color mask into one mask of values from 0 to 1, by a list of color:value lines. | [Regional prompts](RegionalPrompts.md) |
| [InstantID Pipe Options (Inspire)](RegionalAdapters.md#instantid-pipe-options) | `InstantIDPipeOptions //Inspire` | Sets ControlNet strength, noise and a pose picture on an InstantID pipe | [Regional adapters](RegionalAdapters.md) |
| [IPAdapter Pipe Options (Inspire)](RegionalAdapters.md#ipadapter-pipe-options) | `IPAdapterPipeOptions //Inspire` | Sets weight type, FaceID v2 weight, embeds and negative image on an IPAdapter pipe | [Regional adapters](RegionalAdapters.md) |
| [PuLID Pipe Options (Inspire)](RegionalAdapters.md#pulid-pipe-options) | `PulidPipeOptions //Inspire` | Sets the PuLID method (fidelity, style, neutral) on a PuLID pipe | [Regional adapters](RegionalAdapters.md) |
| [Regional Adapter (Inspire)](RegionalAdapters.md#regional-adapter) | `RegionalAdapter //Inspire` | Makes an entry that gives a masked region the look or the face of a reference picture | [Regional adapters](RegionalAdapters.md) |
| [Regional Adapter By Color Mask (Inspire)](RegionalAdapters.md#regional-adapter-by-color-mask) | `RegionalAdapterColorMask //Inspire` | Makes a Regional Adapter entry whose region is one colour of a colour map | [Regional adapters](RegionalAdapters.md) |
| [Regional CFG (Inspire)](RegionalPrompts.md#regional-cfg) | `RegionalCFG //Inspire` | Multiplies the cfg of a model by a mask, so the prompt is followed less where the mask is low. | [Regional prompts](RegionalPrompts.md) |
| [Regional Conditioning By Color Mask (Inspire)](RegionalPrompts.md#regional-conditioning-simple-and-regional-conditioning-by-color-mask) | `RegionalConditioningColorMask //Inspire` | Encodes a prompt that applies inside one color of a color mask, for a KSampler. | [Regional prompts](RegionalPrompts.md) |
| [Regional Conditioning Simple (Inspire)](RegionalPrompts.md#regional-conditioning-simple-and-regional-conditioning-by-color-mask) | `RegionalConditioningSimple //Inspire` | Encodes a prompt that applies inside a mask, for a KSampler. | [Regional prompts](RegionalPrompts.md) |
| [Regional IPAdapter By Color Mask (Inspire)](RegionalAdapters.md#the-deprecated-regional-ipadapter-nodes) (deprecated) | `RegionalIPAdapterColorMask //Inspire` | Deprecated: applies IPAdapter Plus to a colour of a map; use Regional Adapter By Color Mask | [Regional adapters](RegionalAdapters.md) |
| [Regional IPAdapter Encoded By Color Mask (Inspire)](RegionalAdapters.md#the-deprecated-regional-ipadapter-nodes) (deprecated) | `RegionalIPAdapterEncodedColorMask //Inspire` | Deprecated: applies IPAdapter embeds to a colour of a map; use Regional Adapter By Color Mask | [Regional adapters](RegionalAdapters.md) |
| [Regional IPAdapter Encoded Mask (Inspire)](RegionalAdapters.md#the-deprecated-regional-ipadapter-nodes) (deprecated) | `RegionalIPAdapterEncodedMask //Inspire` | Deprecated: applies IPAdapter embeds to a masked region; use Regional Adapter | [Regional adapters](RegionalAdapters.md) |
| [Regional IPAdapter Mask (Inspire)](RegionalAdapters.md#the-deprecated-regional-ipadapter-nodes) (deprecated) | `RegionalIPAdapterMask //Inspire` | Deprecated: applies IPAdapter Plus to a masked region; use Regional Adapter | [Regional adapters](RegionalAdapters.md) |
| [Regional LoRA Block Weight (Inspire)](RegionalLoRA.md#regional-lora-block-weight) | `RegionalLBW //Inspire` | Makes a Regional Adapter entry that gives a masked region its own prompt and the LoRAs of an LBW_MODEL with their block weights | [Regional LoRA](RegionalLoRA.md) |
| [Regional LoRA Block Weight By Color Mask (Inspire)](RegionalLoRA.md#regional-lora-block-weight-by-color-mask) | `RegionalLBWColorMask //Inspire` | Makes a Regional LoRA Block Weight entry whose region is one colour of a colour map | [Regional LoRA](RegionalLoRA.md) |
| [Regional Prompt By Color Mask (Inspire)](RegionalPrompts.md#regional-prompt-simple-and-regional-prompt-by-color-mask) | `RegionalPromptColorMask //Inspire` | Makes a region for the RegionalSampler of the Impact Pack from one color of a color mask. | [Regional prompts](RegionalPrompts.md) |
| [Regional Prompt Simple (Inspire)](RegionalPrompts.md#regional-prompt-simple-and-regional-prompt-by-color-mask) | `RegionalPromptSimple //Inspire` | Makes a region for the RegionalSampler of the Impact Pack from a mask, a pipe and a prompt. | [Regional prompts](RegionalPrompts.md) |
| [Regional Seed Explorer By Color Mask (Inspire)](RegionalPrompts.md#regional-seed-explorer-by-mask-and-by-color-mask) | `RegionalSeedExplorerColorMask //Inspire` | Mixes the noise of other seeds into a noise image inside one color of a color mask only. | [Regional prompts](RegionalPrompts.md) |
| [Regional Seed Explorer By Mask (Inspire)](RegionalPrompts.md#regional-seed-explorer-by-mask-and-by-color-mask) | `RegionalSeedExplorerMask //Inspire` | Mixes the noise of other seeds into a noise image inside a mask only. | [Regional prompts](RegionalPrompts.md) |
| [Regional Wildcard Encode (Inspire)](RegionalLoRA.md#regional-wildcard-encode) | `RegionalWildcardEncode //Inspire` | Makes a Regional Adapter entry that gives a masked region its own prompt, with wildcards, and the LoRAs of its tags | [Regional LoRA](RegionalLoRA.md) |
| [Regional Wildcard Encode By Color Mask (Inspire)](RegionalLoRA.md#regional-wildcard-encode-by-color-mask) | `RegionalWildcardEncodeColorMask //Inspire` | Makes a Regional Wildcard Encode entry whose region is one colour of a colour map | [Regional LoRA](RegionalLoRA.md) |

## InspirePack/SEGS/ControlNet

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [AnimeLineArt Preprocessor Provider (SEGS)](SEGSControlNet.md#lineart-animelineart-and-manga2anime-lineart) | `AnimeLineArt_Preprocessor_Provider_for_SEGS //Inspire` | Make anime line art of each SEG crop as the ControlNet hint of a Detailer | [SEGS ControlNet](SEGSControlNet.md) |
| [Canny Preprocessor Provider (SEGS)](SEGSControlNet.md#canny) | `Canny_Preprocessor_Provider_for_SEGS //Inspire` | Make Canny edges of each SEG crop as the ControlNet hint of a Detailer | [SEGS ControlNet](SEGSControlNet.md) |
| [Color Preprocessor Provider (SEGS)](SEGSControlNet.md#color) | `Color_Preprocessor_Provider_for_SEGS //Inspire` | Make color blocks of each SEG crop as the T2I-Adapter color hint of a Detailer | [SEGS ControlNet](SEGSControlNet.md) |
| [DepthAnything Preprocessor Provider (SEGS)](SEGSControlNet.md#midas-leres-zoe-and-depthanything) | `DepthAnything_Preprocessor_Provider_for_SEGS //Inspire` | Make a Depth Anything v1 or v2 depth map of each SEG crop as the ControlNet hint of a Detailer | [SEGS ControlNet](SEGSControlNet.md) |
| [DWPreprocessor Provider (SEGS)](SEGSControlNet.md#openpose-and-dwpose) | `DWPreprocessor_Provider_for_SEGS //Inspire` | Make a DWPose stick figure of each SEG crop as the ControlNet hint of a Detailer | [SEGS ControlNet](SEGSControlNet.md) |
| [Fake Scribble Preprocessor Provider (SEGS)](SEGSControlNet.md#hed-and-fake-scribble) | `FakeScribblePreprocessor_Provider_for_SEGS //Inspire` | Make scribble lines of each SEG crop as the ControlNet hint of a Detailer | [SEGS ControlNet](SEGSControlNet.md) |
| [HED Preprocessor Provider (SEGS)](SEGSControlNet.md#hed-and-fake-scribble) | `HEDPreprocessor_Provider_for_SEGS //Inspire` | Make HED soft edges of each SEG crop as the ControlNet hint of a Detailer | [SEGS ControlNet](SEGSControlNet.md) |
| [Inpaint Preprocessor Provider (SEGS)](SEGSControlNet.md#inpaint) | `InpaintPreprocessor_Provider_for_SEGS //Inspire` | Cut the SEG mask out of each crop as the inpaint ControlNet hint of a Detailer | [SEGS ControlNet](SEGSControlNet.md) |
| [LeReS Depth Map Preprocessor Provider (SEGS)](SEGSControlNet.md#midas-leres-zoe-and-depthanything) | `LeRes_DepthMap_Preprocessor_Provider_for_SEGS //Inspire` | Make a LeReS depth map of each SEG crop as the ControlNet hint of a Detailer | [SEGS ControlNet](SEGSControlNet.md) |
| [LineArt Preprocessor Provider (SEGS)](SEGSControlNet.md#lineart-animelineart-and-manga2anime-lineart) | `LineArt_Preprocessor_Provider_for_SEGS //Inspire` | Make a line drawing of each SEG crop as the ControlNet hint of a Detailer | [SEGS ControlNet](SEGSControlNet.md) |
| [Manga2Anime LineArt Preprocessor Provider (SEGS)](SEGSControlNet.md#lineart-animelineart-and-manga2anime-lineart) | `Manga2Anime_LineArt_Preprocessor_Provider_for_SEGS //Inspire` | Make manga line art of each SEG crop as the ControlNet hint of a Detailer | [SEGS ControlNet](SEGSControlNet.md) |
| [MediaPipe FaceMesh Preprocessor Provider (SEGS)](SEGSControlNet.md#mediapipe-facemesh) | `MediaPipe_FaceMesh_Preprocessor_Provider_for_SEGS //Inspire` | Make a MediaPipe face mesh of each SEG crop as the ControlNet hint of a Detailer | [SEGS ControlNet](SEGSControlNet.md) |
| [MeshGraphormer Depth Map Preprocessor Provider (SEGS)](SEGSControlNet.md#meshgraphormer-depth-map) | `MeshGraphormerDepthMapPreprocessorProvider_for_SEGS //Inspire` | Make a depth map of the hands in each SEG crop as the hand-refiner ControlNet hint | [SEGS ControlNet](SEGSControlNet.md) |
| [MiDaS Depth Map Preprocessor Provider (SEGS)](SEGSControlNet.md#midas-leres-zoe-and-depthanything) | `MiDaS_DepthMap_Preprocessor_Provider_for_SEGS //Inspire` | Make a MiDaS depth map of each SEG crop as the ControlNet hint of a Detailer | [SEGS ControlNet](SEGSControlNet.md) |
| [NormalMap Preprocessor Provider (SEGS)](SEGSControlNet.md#normalmap) | `NormalMap_Preprocessor_Provider_for_SEGS //Inspire` | Make a DSINE, BAE or Metric3D normal map of each SEG crop as the ControlNet hint of a Detailer | [SEGS ControlNet](SEGSControlNet.md) |
| [OpenPose Preprocessor Provider (SEGS)](SEGSControlNet.md#openpose-and-dwpose) | `OpenPose_Preprocessor_Provider_for_SEGS //Inspire` | Make an OpenPose stick figure of each SEG crop as the ControlNet hint of a Detailer | [SEGS ControlNet](SEGSControlNet.md) |
| [Tile Preprocessor Provider (SEGS)](SEGSControlNet.md#tile) | `TilePreprocessor_Provider_for_SEGS //Inspire` | Blur each SEG crop as the tile ControlNet hint of a Detailer | [SEGS ControlNet](SEGSControlNet.md) |
| [Zoe Depth Map Preprocessor Provider (SEGS)](SEGSControlNet.md#midas-leres-zoe-and-depthanything) | `Zoe_DepthMap_Preprocessor_Provider_for_SEGS //Inspire` | Make a Zoe depth map of each SEG crop as the ControlNet hint of a Detailer | [SEGS ControlNet](SEGSControlNet.md) |

## InspirePack/Util

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [Change Image Batch Size (Inspire)](ImagesAndBatches.md#change-the-batch-size) | `ChangeImageBatchSize //Inspire` | Cuts an image batch to batch_size pictures or fills it up by repeating the last picture. | [Images and batches](ImagesAndBatches.md) |
| [Change Latent Batch Size (Inspire)](ImagesAndBatches.md#change-the-batch-size) | `ChangeLatentBatchSize //Inspire` | Cuts a latent batch to batch_size latents or fills it up by repeating the last latent. | [Images and batches](ImagesAndBatches.md) |
| [CLIPTextEncodeWithWeight (Inspire)](Prompts.md#cliptextencodewithweight) | `CLIPTextEncodeWithWeight //Inspire` | Encodes a text with every token weight scaled by strength and shifted by add_weight | [Prompts and conditioning](Prompts.md) |
| [Color Map To Masks (Inspire)](ImagesAndBatches.md#masks-from-a-color-map) | `ColorMapToMasks //Inspire` | Makes one mask for each color of a color map, the color with the most pixels first. | [Images and batches](ImagesAndBatches.md) |
| [FromIPAdapterPipe (Inspire)](RegionalAdapters.md#toipadapterpipe-and-fromipadapterpipe) | `FromIPAdapterPipe //Inspire` | Takes an IPAdapter pipe apart into IPAdapter, model, CLIP vision and InsightFace | [Regional adapters](RegionalAdapters.md) |
| [Image Batch Splitter (Inspire)](ImagesAndBatches.md#image-batch-splitter) | `ImageBatchSplitter //Inspire` | Puts each of the first split_count pictures of a batch on its own output, and the rest on remained. | [Images and batches](ImagesAndBatches.md) |
| [Latent Batch Splitter (Inspire)](ImagesAndBatches.md#latent-batch-splitter) | `LatentBatchSplitter //Inspire` | Puts each of the first split_count latents of a batch on its own output, and the rest on remained. | [Images and batches](ImagesAndBatches.md) |
| [List Counter (Inspire)](Lists.md#list-counter-and-random-generator-for-list) | `ListCounter //Inspire` | Gives each item of a list its number, counting up from base_value | [Lists and loops](Lists.md) |
| [Random Generator for List (Inspire)](Lists.md#list-counter-and-random-generator-for-list) | `RandomGeneratorForList //Inspire` | Gives each item of a list a random whole number, for example a seed | [Lists and loops](Lists.md) |
| [Remove ControlNet (Inspire)](Prompts.md#remove-controlnet) | `RemoveControlNet //Inspire` | Takes the ControlNet out of a conditioning and keeps the prompt | [Prompts and conditioning](Prompts.md) |
| [Remove ControlNet [RegionalPrompts] (Inspire)](Prompts.md#remove-controlnet-regionalprompts) | `RemoveControlNetFromRegionalPrompts //Inspire` | Takes the ControlNet out of both conditionings of every regional prompt | [Prompts and conditioning](Prompts.md) |
| [RGB Hex To HSV (Inspire)](Lists.md#rgb-hex-to-hsv) | `RGB_HexToHSV //Inspire` | Turns a colour code such as #FFD500 into hue, saturation and value | [Lists and loops](Lists.md) |
| [Select Nth Mask (Inspire)](ImagesAndBatches.md#masks-from-a-color-map) | `SelectNthMask //Inspire` | Takes the mask at idx out of a batch of masks. | [Images and batches](ImagesAndBatches.md) |
| [ToIPAdapterPipe (Inspire)](RegionalAdapters.md#toipadapterpipe-and-fromipadapterpipe) | `ToIPAdapterPipe //Inspire` | Makes an IPAdapter pipe from the IPAdapter, model and CLIP vision of IPAdapter Plus loaders | [Regional adapters](RegionalAdapters.md) |

## InspirePack/__for_testing

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [Concat Conditionings with Multiplier (Inspire)](Prompts.md#concat-conditionings-with-multiplier) | `ConcatConditioningsWithMultiplier //Inspire` | Concatenates conditionings, each scaled by its multiplier; experimental, needs comfy_PoP | [Prompts and conditioning](Prompts.md) |
| [HyperTile (Inspire)](Samplers.md#hypertile) | `HyperTile //Inspire` | Patches the model to attend in tiles, like HyperTile of ComfyUI, with a seed for the tile choice. | [Samplers and noise](Samplers.md) |

## InspirePack/a1111_compat

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [KSampler (inspire)](Samplers.md#ksampler-and-ksampleradvanced) | `KSampler //Inspire` | Samples like KSampler, with GPU or CPU noise, seeds per batch picture and a variation seed. | [Samplers and noise](Samplers.md) |
| [KSampler [pipe] (inspire)](Samplers.md#the-pipe-samplers) | `KSamplerPipe //Inspire` | Samples like KSampler (inspire), with the model and prompts of a BASIC_PIPE; returns the VAE too. | [Samplers and noise](Samplers.md) |
| [KSamplerAdvanced (inspire)](Samplers.md#ksampler-and-ksampleradvanced) | `KSamplerAdvanced //Inspire` | Samples like KSampler (Advanced), with the noise options of KSampler (inspire) and a noise input. | [Samplers and noise](Samplers.md) |
| [KSamplerAdvanced [pipe] (inspire)](Samplers.md#the-pipe-samplers) | `KSamplerAdvancedPipe //Inspire` | Samples like KSamplerAdvanced (inspire), with the model and prompts of a BASIC_PIPE. | [Samplers and noise](Samplers.md) |
| [RandomNoise (inspire)](Samplers.md#randomnoise) | `RandomNoise //Inspire` | Makes the NOISE of SamplerCustomAdvanced with GPU or CPU noise and a variation seed. | [Samplers and noise](Samplers.md) |

## InspirePack/analysis

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [KSampler Advanced Progress (Inspire)](Samplers.md#ksampler-progress-and-ksampler-advanced-progress) | `KSamplerAdvancedProgress //Inspire` | Samples like KSamplerAdvanced (inspire) and returns the latents of the steps, joined to an earlier progress. | [Samplers and noise](Samplers.md) |
| [KSampler Progress (Inspire)](Samplers.md#ksampler-progress-and-ksampler-advanced-progress) | `KSamplerProgress //Inspire` | Samples like KSampler (inspire) and returns the latents of the steps as a batch. | [Samplers and noise](Samplers.md) |

## InspirePack/conditioning

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [Conditioning Stretch (Inspire)](Prompts.md#conditioning-upscale-and-conditioning-stretch) | `ConditioningStretch //Inspire` | Moves the areas of a conditioning from one picture size to another | [Prompts and conditioning](Prompts.md) |
| [Conditioning Upscale (Inspire)](Prompts.md#conditioning-upscale-and-conditioning-stretch) | `ConditioningUpscale //Inspire` | Scales the areas of a conditioning by a whole factor for an upscaled picture | [Prompts and conditioning](Prompts.md) |

## InspirePack/image

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [Load Image (Inspire)](ImagesAndBatches.md#keep-a-picture-in-the-workflow) | `LoadImage //Inspire` | Loads a picture and keeps it inside the workflow, so the workflow runs without the file. | [Images and batches](ImagesAndBatches.md) |

## InspirePack/models

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [InstantID Model Helper (Inspire)](RegionalAdapters.md#instantid-model-helper) | `InstantIDModelHelper //Inspire` | Loads the InstantID model, its ControlNet and the face analysis into a pipe | [Regional adapters](RegionalAdapters.md) |
| [IPAdapter Model Helper (Inspire)](RegionalAdapters.md#ipadapter-model-helper) | `IPAdapterModelHelper //Inspire` | Loads the IPAdapter, CLIP vision, LoRA and InsightFace files of a preset into a pipe | [Regional adapters](RegionalAdapters.md) |
| [IPAdapter Model Helper [Manual] (Inspire)](RegionalAdapters.md#ipadapter-model-helper-manual) | `IPAdapterModelHelperManual //Inspire` | Loads IPAdapter, CLIP vision and LoRA files picked by name into a pipe | [Regional adapters](RegionalAdapters.md) |
| [PuLID Model Helper (Inspire)](RegionalAdapters.md#pulid-model-helper) | `PulidModelHelper //Inspire` | Loads a PuLID model for SDXL or FLUX.1, EVA-CLIP and the face analysis into a pipe | [Regional adapters](RegionalAdapters.md) |
| [Redux Model Helper (Inspire)](RegionalAdapters.md#redux-model-helper) | `ReduxModelHelper //Inspire` | Loads the FLUX.1 Redux style model and its CLIP vision model into a pipe | [Regional adapters](RegionalAdapters.md) |

## image

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [Load Image Batch From Dir (Inspire)](ImagesAndBatches.md#load-pictures-from-a-folder) | `LoadImagesFromDir //Inspire` | Loads the pictures of a folder, with every frame of an animated file, as one batch at the size of the first, with masks, count and paths. | [Images and batches](ImagesAndBatches.md) |
| [Load Image List From Dir (Inspire)](ImagesAndBatches.md#load-pictures-from-a-folder) | `LoadImageListFromDir //Inspire` | Loads the pictures of a folder as a list, each at its own size and an animated file as one item, with masks and file paths. | [Images and batches](ImagesAndBatches.md) |

## sampling/custom_sampling/guiders

| Node | ID | What it does | Page |
| --- | --- | --- | --- |
| [Scheduled CFGGuider (Inspire)](Samplers.md#scheduled-cfgguider-and-scheduled-perpneg-cfgguider) | `ScheduledCFGGuider //Inspire` | Makes a CFGGuider whose CFG changes from from_cfg to to_cfg over the steps. | [Samplers and noise](Samplers.md) |
| [Scheduled PerpNeg CFGGuider (Inspire)](Samplers.md#scheduled-cfgguider-and-scheduled-perpneg-cfgguider) | `ScheduledPerpNegCFGGuider //Inspire` | Makes a PerpNegGuider whose CFG changes from from_cfg to to_cfg over the steps. | [Samplers and noise](Samplers.md) |
