# Coverage of this run

Work directory: `<work>`. Journeys: front_bridge (passed), front_canvas (passed), front_commands (passed), front_feedback (passed), front_preview (passed), front_queue (passed), front_sam (passed), front_sam_models (passed), front_slots (passed), front_status (passed), front_switch_none (passed), front_switches (passed), front_widgets (passed), node (passed), node_catalog (passed), results (passed).

- Nodes: 212. Found by search: 212. Widgets as recorded: 212. Slots as served: 212.
- Result as recorded: 211 ok, 0 failed, 0 blocked on this machine, 1 not run in this work directory.
- Front features: 53. Shown by a journey of this run: 53.

## Nodes

| Node | search | widgets | slots | result | run |
| --- | --- | --- | --- | --- | --- |
| `AddMask` | ok | ok | ok | ok |  |
| `AnyPipeToBasic` | ok | ok | ok | ok |  |
| `BasicPipeToDetailerPipe` | ok | ok | ok | ok |  |
| `BasicPipeToDetailerPipeSDXL` | ok | ok | ok | ok |  |
| `BboxDetectorCombined_v2` | ok | ok | ok | ok |  |
| `BboxDetectorSEGS` | ok | ok | ok | ok |  |
| `BitwiseAndMask` | ok | ok | ok | ok |  |
| `BitwiseAndMaskForEach` | ok | ok | ok | ok |  |
| `BlackPatchRetryHookProvider` | ok | ok | ok | ok |  |
| `CLIPSegDetectorProvider` | ok | ok | ok | ok |  |
| `CfgScheduleHookProvider` | ok | ok | ok | ok |  |
| `CombineRegionalPrompts` | ok | ok | ok | ok |  |
| `CoreMLDetailerHookProvider` | ok | ok | ok | ok |  |
| `CropRegionEqualMarginDetailerHookProvider` | ok | ok | ok | ok |  |
| `CropRegionMultipleDetailerHookProvider` | ok | ok | ok | ok |  |
| `CropRegionXYFactorDetailerHookProvider` | ok | ok | ok | ok |  |
| `CustomSamplerDetailerHookProvider` | ok | ok | ok | ok |  |
| `DenoiseScheduleHookProvider` | ok | ok | ok | ok |  |
| `DenoiseSchedulerDetailerHookProvider` | ok | ok | ok | ok |  |
| `DetailerAdvancedOptionsHook` | ok | ok | ok | ok |  |
| `DetailerForEach` | ok | ok | ok | ok |  |
| `DetailerForEachAutoRetry` | ok | ok | ok | ok |  |
| `DetailerForEachDebug` | ok | ok | ok | ok |  |
| `DetailerForEachDebugPipe` | ok | ok | ok | ok |  |
| `DetailerForEachPipe` | ok | ok | ok | ok |  |
| `DetailerForEachPipeForAnimateDiff` | ok | ok | ok | ok |  |
| `DetailerHookCombine` | ok | ok | ok | ok |  |
| `DetailerPipeToBasicPipe` | ok | ok | ok | ok |  |
| `EditBasicPipe` | ok | ok | ok | ok |  |
| `EditDetailerPipe` | ok | ok | ok | ok |  |
| `EditDetailerPipeSDXL` | ok | ok | ok | ok |  |
| `EmptySegs` | ok | ok | ok | ok |  |
| `FaceDetailer` | ok | ok | ok | ok |  |
| `FaceDetailerPipe` | ok | ok | ok | ok |  |
| `FromBasicPipe` | ok | ok | ok | ok |  |
| `FromBasicPipe_v2` | ok | ok | ok | ok |  |
| `FromDetailerPipe` | ok | ok | ok | ok |  |
| `FromDetailerPipeSDXL` | ok | ok | ok | ok |  |
| `FromDetailerPipe_v2` | ok | ok | ok | ok |  |
| `GITSSchedulerFuncProvider` | ok | ok | ok | ok |  |
| `ImageListToImageBatch` | ok | ok | ok | ok |  |
| `ImageMaskSwitch` | ok | ok | ok | ok |  |
| `ImageReceiver` | ok | ok | ok | ok |  |
| `ImageSender` | ok | ok | ok | ok |  |
| `ImpactAssembleSEGS` | ok | ok | ok | ok |  |
| `ImpactAssembleSEGSList` | ok | ok | ok | ok |  |
| `ImpactBoolean` | ok | ok | ok | ok |  |
| `ImpactBoundingBoxesToSEGS` | ok | ok | ok | ok |  |
| `ImpactCombineConditionings` | ok | ok | ok | ok |  |
| `ImpactCompare` | ok | ok | ok | ok |  |
| `ImpactConcatConditionings` | ok | ok | ok | ok |  |
| `ImpactConditionalBranch` | ok | ok | ok | ok |  |
| `ImpactConditionalBranchSelMode` | ok | ok | ok | ok |  |
| `ImpactConditionalStopIteration` | ok | ok | ok | ok |  |
| `ImpactControlBridge` | ok | ok | ok | ok |  |
| `ImpactControlNetApplyAdvancedSEGS` | ok | ok | ok | ok |  |
| `ImpactControlNetApplySEGS` | ok | ok | ok | ok |  |
| `ImpactControlNetClearSEGS` | ok | ok | ok | ok |  |
| `ImpactConvertDataType` | ok | ok | ok | ok |  |
| `ImpactCount_Elts_in_SEGS` | ok | ok | ok | ok |  |
| `ImpactDecomposeSEGS` | ok | ok | ok | ok |  |
| `ImpactDecomposeSEGSList` | ok | ok | ok | ok |  |
| `ImpactDilateMask` | ok | ok | ok | ok |  |
| `ImpactDilateMaskInSEGS` | ok | ok | ok | ok |  |
| `ImpactDilate_Mask_SEG_ELT` | ok | ok | ok | ok |  |
| `ImpactDummyInput` | ok | ok | ok | ok |  |
| `ImpactEdit_SEG_ELT` | ok | ok | ok | ok |  |
| `ImpactExecutionOrderController` | ok | ok | ok | ok |  |
| `ImpactFlattenMask` | ok | ok | ok | ok |  |
| `ImpactFloat` | ok | ok | ok | ok |  |
| `ImpactFrom_SEG_ELT` | ok | ok | ok | ok |  |
| `ImpactFrom_SEG_ELT_bbox` | ok | ok | ok | ok |  |
| `ImpactFrom_SEG_ELT_crop_region` | ok | ok | ok | ok |  |
| `ImpactGaussianBlurMask` | ok | ok | ok | ok |  |
| `ImpactGaussianBlurMaskInSEGS` | ok | ok | ok | ok |  |
| `ImpactHFTransformersClassifierProvider` | ok | ok | ok | ok |  |
| `ImpactIPAdapterApplySEGS` | ok | ok | ok | ok |  |
| `ImpactIfNone` | ok | ok | ok | ok |  |
| `ImpactImageBatchToImageList` | ok | ok | ok | ok |  |
| `ImpactImageInfo` | ok | ok | ok | ok |  |
| `ImpactInt` | ok | ok | ok | ok |  |
| `ImpactInversedSwitch` | ok | ok | ok | ok |  |
| `ImpactIsNotEmptyMask` | ok | ok | ok | ok |  |
| `ImpactIsNotEmptySEGS` | ok | ok | ok | ok |  |
| `ImpactKSamplerAdvancedBasicPipe` | ok | ok | ok | ok |  |
| `ImpactKSamplerBasicPipe` | ok | ok | ok | ok |  |
| `ImpactLatentInfo` | ok | ok | ok | ok |  |
| `ImpactListBridge` | ok | ok | ok | ok |  |
| `ImpactLogger` | ok | ok | ok | ok |  |
| `ImpactLogicalOperators` | ok | ok | ok | ok |  |
| `ImpactMakeAnyList` | ok | ok | ok | ok |  |
| `ImpactMakeImageBatch` | ok | ok | ok | ok |  |
| `ImpactMakeImageList` | ok | ok | ok | ok |  |
| `ImpactMakeMaskBatch` | ok | ok | ok | ok |  |
| `ImpactMakeMaskList` | ok | ok | ok | ok |  |
| `ImpactMakeTileSEGS` | ok | ok | ok | ok |  |
| `ImpactMinMax` | ok | ok | ok | ok |  |
| `ImpactNeg` | ok | ok | ok | ok |  |
| `ImpactNegativeConditioningPlaceholder` | ok | ok | ok | ok |  |
| `ImpactNodeSetMuteState` | ok | ok | ok | ok |  |
| `ImpactQueueTrigger` | ok | ok | ok | ok |  |
| `ImpactQueueTriggerCountdown` | ok | ok | ok | ok |  |
| `ImpactRemoteBoolean` | ok | ok | ok | ok |  |
| `ImpactRemoteInt` | ok | ok | ok | ok |  |
| `ImpactSAM2VideoDetectorSEGS` | ok | ok | ok | ok |  |
| `ImpactSAM3VideoDetectorSEGS` | ok | ok | ok | ok |  |
| `ImpactSEGSApplyCropRegionHook` | ok | ok | ok | ok |  |
| `ImpactSEGSClassify` | ok | ok | ok | ok |  |
| `ImpactSEGSConcat` | ok | ok | ok | ok |  |
| `ImpactSEGSIntersectionFilter` | ok | ok | ok | ok |  |
| `ImpactSEGSLabelAssign` | ok | ok | ok | ok |  |
| `ImpactSEGSLabelFilter` | ok | ok | ok | ok |  |
| `ImpactSEGSMerge` | ok | ok | ok | ok |  |
| `ImpactSEGSNMSFilter` | ok | ok | ok | ok |  |
| `ImpactSEGSOrderedFilter` | ok | ok | ok | ok |  |
| `ImpactSEGSPicker` | ok | ok | ok | ok |  |
| `ImpactSEGSRangeFilter` | ok | ok | ok | ok |  |
| `ImpactSEGSToBoundingBoxes` | ok | ok | ok | ok |  |
| `ImpactSEGSToMaskBatch` | ok | ok | ok | ok |  |
| `ImpactSEGSToMaskList` | ok | ok | ok | ok |  |
| `ImpactScaleBy_BBOX_SEG_ELT` | ok | ok | ok | ok |  |
| `ImpactSchedulerAdapter` | ok | ok | ok | ok |  |
| `ImpactSegsAndMask` | ok | ok | ok | ok |  |
| `ImpactSegsAndMaskForEach` | ok | ok | ok | ok |  |
| `ImpactSelectNthItemOfAnyList` | ok | ok | ok | ok |  |
| `ImpactSetWidgetValue` | ok | ok | ok | ok |  |
| `ImpactSimpleDetectorSEGS` | ok | ok | ok | ok |  |
| `ImpactSimpleDetectorSEGSPipe` | ok | ok | ok | ok |  |
| `ImpactSimpleDetectorSEGS_for_AD` | ok | ok | ok | ok |  |
| `ImpactSleep` | ok | ok | ok | ok |  |
| `ImpactStringSelector` | ok | ok | ok | ok |  |
| `ImpactSwitch` | ok | ok | ok | ok |  |
| `ImpactValueReceiver` | ok | ok | ok | ok |  |
| `ImpactValueSender` | ok | ok | ok | ok |  |
| `ImpactWildcardEncode` | ok | ok | ok | ok |  |
| `ImpactWildcardProcessor` | ok | ok | ok | ok |  |
| `IterativeImageUpscale` | ok | ok | ok | ok |  |
| `IterativeLatentUpscale` | ok | ok | ok | ok |  |
| `KSamplerAdvancedProvider` | ok | ok | ok | ok |  |
| `KSamplerProvider` | ok | ok | ok | ok |  |
| `LamaRemoverDetailerHookProvider` | ok | ok | ok | ok |  |
| `LatentPixelScale` | ok | ok | ok | ok |  |
| `LatentReceiver` | ok | ok | ok | ok |  |
| `LatentSender` | ok | ok | ok | ok |  |
| `LatentSwitch` | ok | ok | ok | ok |  |
| `LoraWildcardSource` | ok | ok | ok |  |  |
| `MaskDetailerPipe` | ok | ok | ok | ok |  |
| `MaskListToMaskBatch` | ok | ok | ok | ok |  |
| `MaskRectArea` | ok | ok | ok | ok |  |
| `MaskRectAreaAdvanced` | ok | ok | ok | ok |  |
| `MaskToSEGS` | ok | ok | ok | ok |  |
| `MaskToSEGS_for_AnimateDiff` | ok | ok | ok | ok |  |
| `MasksToMaskList` | ok | ok | ok | ok |  |
| `MediaPipeFaceMeshToSEGS` | ok | ok | ok | ok |  |
| `NoiseInjectionDetailerHookProvider` | ok | ok | ok | ok |  |
| `NoiseInjectionHookProvider` | ok | ok | ok | ok |  |
| `ONNXDetectorProvider` | ok | ok | ok | ok |  |
| `ONNXDetectorSEGS` | ok | ok | ok | ok |  |
| `PixelKSampleHookCombine` | ok | ok | ok | ok |  |
| `PixelKSampleUpscalerProvider` | ok | ok | ok | ok |  |
| `PixelKSampleUpscalerProviderPipe` | ok | ok | ok | ok |  |
| `PixelTiledKSampleUpscalerProvider` | ok | ok | ok | ok |  |
| `PixelTiledKSampleUpscalerProviderPipe` | ok | ok | ok | ok |  |
| `PreviewBridge` | ok | ok | ok | ok |  |
| `PreviewBridgeLatent` | ok | ok | ok | ok |  |
| `PreviewDetailerHookProvider` | ok | ok | ok | ok |  |
| `ReencodeLatent` | ok | ok | ok | ok |  |
| `ReencodeLatentPipe` | ok | ok | ok | ok |  |
| `RegionalPrompt` | ok | ok | ok | ok |  |
| `RegionalSampler` | ok | ok | ok | ok |  |
| `RegionalSamplerAdvanced` | ok | ok | ok | ok |  |
| `RemoveImageFromSEGS` | ok | ok | ok | ok |  |
| `RemoveNoiseMask` | ok | ok | ok | ok |  |
| `SAMDetectorCombined` | ok | ok | ok | ok |  |
| `SAMDetectorSegmented` | ok | ok | ok | ok |  |
| `SAMLoader` | ok | ok | ok | ok |  |
| `SEGSDetailer` | ok | ok | ok | ok |  |
| `SEGSDetailerForAnimateDiff` | ok | ok | ok | ok |  |
| `SEGSLabelFilterDetailerHookProvider` | ok | ok | ok | ok |  |
| `SEGSOrderedFilterDetailerHookProvider` | ok | ok | ok | ok |  |
| `SEGSPaste` | ok | ok | ok | ok |  |
| `SEGSPreview` | ok | ok | ok | ok |  |
| `SEGSPreviewCNet` | ok | ok | ok | ok |  |
| `SEGSRangeFilterDetailerHookProvider` | ok | ok | ok | ok |  |
| `SEGSRoundCornersDetailerHookProvider` | ok | ok | ok | ok |  |
| `SEGSSwitch` | ok | ok | ok | ok |  |
| `SEGSToImageList` | ok | ok | ok | ok |  |
| `SEGSUpscaler` | ok | ok | ok | ok |  |
| `SEGSUpscalerPipe` | ok | ok | ok | ok |  |
| `SamplingSizeDetailerHookProvider` | ok | ok | ok | ok |  |
| `SegmDetectorCombined_v2` | ok | ok | ok | ok |  |
| `SegmDetectorSEGS` | ok | ok | ok | ok |  |
| `SegsToCombinedMask` | ok | ok | ok | ok |  |
| `SetDefaultImageForSEGS` | ok | ok | ok | ok |  |
| `StepsScheduleHookProvider` | ok | ok | ok | ok |  |
| `StringListToString` | ok | ok | ok | ok |  |
| `SubtractMask` | ok | ok | ok | ok |  |
| `SubtractMaskForEach` | ok | ok | ok | ok |  |
| `TextWildcardSource` | ok | ok | ok | ok |  |
| `TiledKSamplerProvider` | ok | ok | ok | ok |  |
| `ToBasicPipe` | ok | ok | ok | ok |  |
| `ToBinaryMask` | ok | ok | ok | ok |  |
| `ToDetailerPipe` | ok | ok | ok | ok |  |
| `ToDetailerPipeSDXL` | ok | ok | ok | ok |  |
| `TwoAdvancedSamplersForMask` | ok | ok | ok | ok |  |
| `TwoSamplersForMask` | ok | ok | ok | ok |  |
| `TwoSamplersForMaskUpscalerProvider` | ok | ok | ok | ok |  |
| `TwoSamplersForMaskUpscalerProviderPipe` | ok | ok | ok | ok |  |
| `UnsamplerDetailerHookProvider` | ok | ok | ok | ok |  |
| `UnsamplerHookProvider` | ok | ok | ok | ok |  |
| `VariationNoiseDetailerHookProvider` | ok | ok | ok | ok |  |
| `WildcardPromptFromString` | ok | ok | ok | ok |  |

## Front features

| Feature | shown |
| --- | --- |
| `front-1` | ok |
| `front-2` | ok |
| `front-3` | ok |
| `front-4` | ok |
| `front-5` | ok |
| `front-6` | ok |
| `front-7` | ok |
| `front-8` | ok |
| `front-9` | ok |
| `front-10` | ok |
| `front-11` | ok |
| `front-12` | ok |
| `front-13` | ok |
| `front-14` | ok |
| `front-15` | ok |
| `front-16` | ok |
| `front-17` | ok |
| `front-18` | ok |
| `front-19` | ok |
| `front-20` | ok |
| `front-21` | ok |
| `front-22` | ok |
| `front-23` | ok |
| `front-24` | ok |
| `front-25` | ok |
| `front-26` | ok |
| `front-27` | ok |
| `front-28` | ok |
| `front-29` | ok |
| `front-30` | ok |
| `front-31` | ok |
| `front-32` | ok |
| `front-33` | ok |
| `front-34` | ok |
| `front-35` | ok |
| `front-36` | ok |
| `front-37` | ok |
| `front-38` | ok |
| `front-39` | ok |
| `front-40` | ok |
| `front-41` | ok |
| `front-42` | ok |
| `front-43` | ok |
| `front-44` | ok |
| `front-45` | ok |
| `front-46` | ok |
| `front-47` | ok |
| `front-48` | ok |
| `front-49` | ok |
| `front-50` | ok |
| `front-51` | ok |
| `front-52` | ok |
| `front-53` | ok |
