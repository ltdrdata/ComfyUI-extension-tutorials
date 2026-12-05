## PK_HOOK (Pixel KSample Hook)

A `PK_HOOK` changes the settings of an upscaler from step to step of an iterative upscale. [Iterative upscale](upscale.md) explains the upscalers and the iterative upscale nodes. This page shows what the hooks do.

* A `PK_HOOK` goes into the `pk_hook_opt` input of `PixelKSampleUpscalerProvider`, `PixelTiledKSampleUpscalerProvider` and their pipe variants. `TwoSamplersForMask Upscaler Provider` and its pipe variant take one hook for each of their samplers.
* `Iterative Upscale (Latent/on Pixel Space)` and `Iterative Upscale (Image)` tell the hook which step runs, so the hook sets the values of that step.
* `DenoiseScheduleHookProvider`, `CfgScheduleHookProvider` and `StepsScheduleHookProvider` move `denoise`, `cfg` or the sampling `steps` of the upscaler to a target value. See [their options](upscale.md#denoiseschedulehookprovider-cfgschedulehookprovider-stepsschedulehookprovider).
* `NoiseInjectionHookProvider` adds noise to the latent of each step before it is sampled. Up to V9.4 it needs the [ComfyUI_Noise](https://github.com/BlenderNeko/ComfyUI_Noise) extension; since V9.5 it needs no other nodepack. See [its options](upscale.md#noiseinjectionhookprovider).
* `UnsamplerHookProvider` runs a sampler backwards on the latent of each step before it is sampled, which takes it back towards noise. The Unsampler is part of the Impact Pack. See [its options](upscale.md#unsamplerhookprovider).
* `PixelKSampleHookCombine` joins two hooks. It is explained below.
* The tiled providers do not apply the three schedules: they keep their own `denoise`, `cfg` and `steps` in every step. Noise injection and Unsampler work on them.
* The Detailers take another type of hook, the `DETAILER_HOOK`. A `PK_HOOK` does not connect to them. See [Detailer hooks](detailer_hooks.md).

### Schedules of denoise and cfg

[![Two iterative upscales with opposite schedules of denoise and cfg, each result in its own preview](../workflow/pk_hook-v2.png)](../workflow/pk_hook-v2.png)

* `KSampler (pipe)` samples a 512 x 768 picture of a smiling girl with light blue and pink hair, a pink t-shirt with a print, torn jeans and a pink bag, sitting on a low wall among blooming flowers. The model is `SD1.5/realcartoon3d_v13.safetensors`, with 25 steps of `dpmpp_2m_sde` and `karras` at `cfg` 7.
* Two `Iterative Upscale (Latent/on Pixel Space)` nodes enlarge it 2 times in 3 steps, to 1024 x 1536. Each `PixelKSampleUpscalerProviderPipe` samples each step with 25 steps of `dpmpp_2m` and `karras`.
* The upper upscaler has `denoise` 0.6 and `cfg` 5. Its hooks move them to 0.3 and 9, so the three steps sample at denoise 0.6, 0.45 and 0.3 and at cfg 5, 7 and 9. Its result is the preview `1024 x 1536: denoise down, cfg up`.
* The lower upscaler has `denoise` 0.3 and `cfg` 9. Its hooks move them to 0.6 and 5: denoise 0.3, 0.45 and 0.6, cfg 9, 7 and 5. Its result is the preview below, `1024 x 1536: denoise up, cfg down`.
* Both results keep the girl, her pose, the bag and the flowers, with sharper hair, eyes and fabric than the original.
* The upper result takes its largest change in the first, smallest step: the girl is drawn a little larger and the print on the t-shirt is drawn again. The later steps only refine.
* The lower result takes its largest change in the last step, at full size: the print on the t-shirt becomes a picture of a girl with blue hair, and more flowers grow in her hair.

| Original | Denoise down, cfg up | Denoise up, cfg down |
| --- | --- | --- |
| <img src="../images/PK_HOOK-original.png" width="250"/> | <img src="../images/PK_HOOK-DecDenoise-IncCFG.png" width="250"/> | <img src="../images/PK_HOOK-IncDenoise-DecCFG.png" width="250"/> |

### Join two hooks

`PixelKSampleHookCombine` joins two `PK_HOOK`s into one, so that one upscaler gets both.

* `hook1` acts first, and `hook2` works on its result. Schedules of two different settings, such as denoise and cfg, do not interfere.
* Two schedules of the same setting both apply: the second starts from the value that the first set.
* For a third hook, connect the `PixelKSampleHookCombine` to `hook1` of another `PixelKSampleHookCombine`.
* The example above joins a `DenoiseScheduleHookProvider` and a `CfgScheduleHookProvider` for each upscaler.

[![One denoise schedule joined to a cfg schedule and to a steps schedule](../workflow/iterative-upscale-hooks.png)](../workflow/iterative-upscale-hooks.png)

* This is the example of [the schedule hooks](upscale.md#denoiseschedulehookprovider-cfgschedulehookprovider-stepsschedulehookprovider) of Iterative upscale: a stone cottage taken 2 times larger in 3 steps at `denoise` 0.7. One `DenoiseScheduleHookProvider` goes into the second upscaler and, as `hook1`, into two `PixelKSampleHookCombine` nodes. One hook can feed several combines and providers.
* The first combine adds a `CfgScheduleHookProvider` as `hook2`. Its upscaler samples at denoise 0.7, 0.45 and 0.2 and at cfg 6, 9 and 12. The cottage is the one of the denoise schedule alone, and its stones and roof get a rougher surface.
* The second combine adds a `StepsScheduleHookProvider`: denoise 0.7, 0.45 and 0.2 with 25, 17 and 10 sampling steps. The picture is almost the one of the denoise schedule alone.
