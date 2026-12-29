# SEGS ControlNet

The Preprocessor Provider nodes let a Detailer of the [Impact Pack](https://github.com/ltdrdata/ComfyUI-Impact-Pack) use a ControlNet whose hint picture is made from each area that it refines. The Detailer crops a SEG, enlarges it, makes the hint from the crop and samples it with the ControlNet, so a face or a figure keeps its pose, its lines or its depth even at a high denoise. `MediaPipeFaceMesh Detector Provider` gives the Impact Pack a detector for faces and for parts of a face.

* Every node on this page needs the Impact Pack.
* All but `Canny Preprocessor Provider (SEGS)` also need [ComfyUI's ControlNet Auxiliary Preprocessors](https://github.com/Fannovel16/comfyui_controlnet_aux) (`comfyui_controlnet_aux`). Without it, the workflow loads and runs up to the Detailer, which stops with an error that names the missing pack.
* Most preprocessors of `comfyui_controlnet_aux` load their model files from its `ckpts` folder and download a missing file at their first run. MiDaS, Zoe and v1 of DepthAnything load theirs from the Hugging Face cache and download a missing one into it.
* The [tutorial video](https://www.youtube.com/watch?v=RoWzBo9I0MQ) shows an older version of the nodes.

## A face that keeps its expression

[![An anime face redrawn at denoise 1.0 without ControlNet and with the Canny hint](../workflow/segs-controlnet.png)](../workflow/segs-controlnet.png)

* `Load Image` loads [segs-controlnet-face1.png](../images/inputs/segs-controlnet-face1.png): an anime girl in a sailor school uniform under cherry blossoms, close up, with a gentle smile. Save it into the `input` folder of ComfyUI first. `Upscale Image By` halves it to 512x768.
* `Simple Detector (SEGS)` finds the face with `bbox/face_yolov8m.pt` of `UltralyticsDetectorProvider` and cuts out its shape with `sam_vit_b_01ec64.pth` of `SAMLoader (Impact)`. `crop_factor` 3.0 takes the hair and the shoulders into the crop.
* `Switch (Any)` picks the provider: `OpenPose Preprocessor Provider (SEGS)` with only `detect_face` enabled on `input1`, and `Canny Preprocessor Provider (SEGS)` with the thresholds 0.7 and 0.8 on `input2`. `select` 2 takes Canny, whose hint goes to `SD1.5/control_v11p_sd15_canny_fp16.safetensors` through `ControlNetApply (SEGS)` at `strength` 1.0.
* With `select` 1, load an openpose ControlNet as well: the canny ControlNet reads the points of the OpenPose face as edges and paints them on the face as white dots.
* Two `SEGSDetailer` nodes redraw the face at `denoise` 1.0 with the SD1.5 anime checkpoint `darkSushi25D25D_v40.safetensors`, seed 1001, 20 steps of `dpmpp_3m_sde_gpu` and `karras`, `guide_size` 256, `max_size` 768 and the prompt `detailed face, (clean:1.2), clear skin,`.
* `Without ControlNet (baseline)`: the face is drawn anew inside its mask, and white patches cover the nose and the cheeks.
* `With the Canny hint`: the same face with the same gentle smile, turned the same way and looking at the viewer, drawn clean. Only the color of the eyes changes, from brown to violet.
* `Hint: Canny Preprocessor Provider (SEGS)` is the `cnet_images` output of the upper `SEGSDetailer`: the edges of the face, the hair and the collar in the crop.
* `SEGSDetailer` returns the redrawn SEGS, not a picture. `SEGSPreview` shows the crop of each SEG, which here holds nearly the whole picture. Give the SEGS and the picture to `SEGSPaste` to put the face back into the picture.

## How a provider works

* A provider gives a `SEGS_PREPROCESSOR` and does nothing else. It goes into `segs_preprocessor` of `ControlNetApply (SEGS)` (`ImpactControlNetApplyAdvancedSEGS`) of the Impact Pack. No other node of the Impact Pack takes it, except the deprecated node of the [last section](#moving-an-old-workflow-over).
* `ControlNetApply (SEGS)` puts the ControlNet and the provider on every SEG. [Give SEGS a ControlNet or an IPAdapter](../../ComfyUI-Impact-Pack/tutorial/segs.md#give-segs-a-controlnet-or-an-ipadapter) in the Impact Pack tutorial explains its inputs.
* The Detailer runs the preprocessor when it refines the SEG. The preprocessor gets the crop of the SEG at the size the Detailer samples it at: enlarged until the SEG reaches `guide_size`, and at most `max_size`.
* The Detailers that take `SEGS` do this: `Detailer (SEGS)`, `Detailer (SEGS) with auto retry`, `Detailer (SEGS/pipe)`, `DetailerDebug (SEGS)`, `DetailerDebug (SEGS/pipe)` and `SEGSDetailer`. The video Detailers do it too, with the ComfyUI-Advanced-ControlNet extension. `FaceDetailer` makes its own SEGS, so it has no place for a provider.
* The preprocessors work at the short side of the crop, rounded up to a multiple of 64. Most return the hint at that size, so a hint can be a little larger than the crop. The ControlNet scales the hint to the size it samples at.
* A `control_image` linked to `ControlNetApply (SEGS)` goes before the provider: the provider is then not used.
* Several `ControlNetApply (SEGS)` nodes in a row add up. The Detailer applies each ControlNet of the chain with its own hint.
* The `cnet_images` output of `Detailer (SEGS/pipe)`, `DetailerDebug (SEGS)`, `DetailerDebug (SEGS/pipe)` and `SEGSDetailer` returns the hints as a list: one for each SEG and each ControlNet, in the order of the chain. Connect it to `Preview Image` to see what a provider made of a SEG.
* `SEGSPreview (CNET Image)` does not show these hints. It shows the `control_image` of a SEG, and a black square for a SEG with a provider.
* A SEG that the Detailer skips gets no hint. With `force_inpaint` disabled, the Detailer skips a SEG that is already as large as `guide_size`.

## Which provider for which ControlNet

Each hint suits one kind of ControlNet. The column of SD1.5 ControlNets follows the list in the README of `comfyui_controlnet_aux`; Tile and Inpaint go with the tile and inpaint ControlNets of the same ControlNet 1.1 set, and MediaPipe FaceMesh with a ControlNet trained on its hints.

| Provider | Its hint | SD1.5 ControlNet |
|---|---|---|
| `OpenPose Preprocessor Provider (SEGS)` | a stick figure of the body, the hands and the face | `control_v11p_sd15_openpose` |
| `DWPreprocessor Provider (SEGS)` | the same stick figure, found by the DWPose models | `control_v11p_sd15_openpose` |
| `MediaPipe FaceMesh Preprocessor Provider (SEGS)` | the outlines of the face, the eyes, the brows and the mouth | `control_v2p_sd15_mediapipe_face`, trained on MediaPipe face meshes |
| `MeshGraphormer Depth Map Preprocessor Provider (SEGS)` | a depth map of each hand | `control_sd15_inpaint_depth_hand_fp16` |
| `HED Preprocessor Provider (SEGS)` | soft edges | `control_v11p_sd15_softedge` |
| `Fake Scribble Preprocessor Provider (SEGS)` | thick white lines, like a scribble | `control_v11p_sd15_scribble` |
| `LineArt Preprocessor Provider (SEGS)` | a line drawing | `control_v11p_sd15_lineart` |
| `AnimeLineArt Preprocessor Provider (SEGS)` | a line drawing in the style of anime | `control_v11p_sd15s2_lineart_anime` |
| `Manga2Anime LineArt Preprocessor Provider (SEGS)` | a line drawing of a manga page | `control_v11p_sd15s2_lineart_anime` |
| `MiDaS Depth Map Preprocessor Provider (SEGS)` | a depth map: near is white, far is black | `control_v11f1p_sd15_depth` |
| `LeReS Depth Map Preprocessor Provider (SEGS)` | a depth map | `control_v11f1p_sd15_depth` |
| `Zoe Depth Map Preprocessor Provider (SEGS)` | a depth map | `control_v11f1p_sd15_depth` |
| `DepthAnything Preprocessor Provider (SEGS)` | a depth map | the ControlNet of Depth-Anything |
| `NormalMap Preprocessor Provider (SEGS)` | a normal map: the direction of each surface as a color | `control_v11p_sd15_normalbae` |
| `Canny Preprocessor Provider (SEGS)` | thin white edges | `control_v11p_sd15_canny` |
| `Color Preprocessor Provider (SEGS)` | blocks of the average color | the T2I-Adapter `t2iadapter_color` |
| `Tile Preprocessor Provider (SEGS)` | a blurred copy of the crop | `control_v11f1e_sd15_tile` |
| `Inpaint Preprocessor Provider (SEGS)` | the crop with the masked area cut out | `control_v11p_sd15_inpaint` |

Each provider has a workflow in its own section below. The pose, hand and face workflows load their own pictures. The others load [segs-controlnet-person.png](../images/inputs/segs-controlnet-person.png): a girl in a sailor school uniform under cherry blossom trees, who raises her right arm high to wave. Save it into the `input` folder of ComfyUI first. They work alike:

* `SEGM Detector (SEGS)` with `segm/person_yolov8m-seg.pt` finds the girl, and `Detailer (SEGS/pipe)` redraws her at `denoise` 1.0 with the SD1.5 anime checkpoint `darkSushi25D25D_v40.safetensors`, 28 steps of `dpmpp_3m_sde_gpu` and `karras`.
* The provider goes into `ControlNetApply (SEGS)` with a ControlNet for its hint, at `strength` 1.0 unless the section says otherwise.
* In most of them the prompt asks for something the girl does not wear, so the result shows what the hint keeps.
* The preview titled `Hint:` is the `cnet_images` output of the Detailer: what the provider made of the crop. The preview titled `Result:` is the whole picture after the Detailer.
* The table names the ControlNet that each hint is made for. Where a workflow uses another one, its section says so.

## Pose providers

### OpenPose and DWPose

`OpenPose Preprocessor Provider (SEGS)` (`OpenPose_Preprocessor_Provider_for_SEGS //Inspire`) runs `OpenposePreprocessor` of `comfyui_controlnet_aux` on the crop. `DWPreprocessor Provider (SEGS)` (`DWPreprocessor_Provider_for_SEGS //Inspire`) runs `DWPreprocessor`. Both draw a stick figure for an openpose ControlNet: `control_v11p_sd15_openpose` for SD1.5, or an SDXL one such as `controlnet-openpose-sdxl-1.0` of xinsir. The three workflows of this section redraw a dancer at denoise 1.0 in another outfit.

[![A dancer redrawn in a red top and blue jeans at denoise 1.0 without and with an openpose ControlNet](../workflow/segs-controlnet-pose.png)](../workflow/segs-controlnet-pose.png)

* `Load Image` loads [segs-controlnet-dancer.png](../images/inputs/segs-controlnet-dancer.png): a photo of a dancer in a black top and gray leggings in a bright studio, her right arm raised high, her left arm stretched out to the side and her legs apart. Save it into the `input` folder of ComfyUI first.
* `UltralyticsDetectorProvider` with `segm/person_yolov8m-seg.pt` and `SEGM Detector (SEGS)` find the dancer. Her SEG has the shape of her figure, and `dilation` 30 widens it, so the Detailers redraw the dancer and leave the studio as it is.
* Two `Detailer (SEGS/pipe)` nodes of the Impact Pack redraw her at `denoise` 1.0, with the same seed and the prompt of a young woman dancing in a red long-sleeved top and blue jeans. The checkpoint is the SDXL model `juggernautXL_juggernautX.safetensors`, with 30 steps of `dpmpp_2m_sde` and `karras`.
* `guide_size` 1024 and `max_size` 1216 make the Detailer sample the crop of the whole figure 1216 pixels high, a size that an SDXL model is made for, so her face and hands get enough pixels.
* The lower Detailer gets the SEGS as they are. At denoise 1.0 nothing of the old figure is left: the preview `Without ControlNet (baseline)` shows her in another pose, her arms lower and one leg drawn up, with blurred limbs.
* The upper Detailer gets the SEGS through `ControlNetApply (SEGS)`, with the SDXL ControlNet `controlnet-openpose-sdxl-1.0` of xinsir and `DWPreprocessor Provider (SEGS)` in `segs_preprocessor`. The preview `With DWPose and the openpose ControlNet` shows her redrawn as much, in a red long-sleeved top and blue jeans, but in her pose: one arm raised high, the other stretched out to the side with an open hand, the legs apart.
* `Hint: DWPreprocessor Provider (SEGS)`, under the baseline, is the `cnet_images` output of the upper Detailer: the stick figure that DWPose made of the crop, with the points of her face and the fingers of both hands.
* Both Detailers paste the redrawn dancer back and return the whole picture.
* Select a checkpoint and a ControlNet that you have. An SDXL checkpoint needs an SDXL ControlNet. With an SD1.5 checkpoint, take `control_v11p_sd15_openpose`.

[![OpenPose: the dancer redrawn in a red top and blue jeans in the pose of its stick figure](../workflow/segs-controlnet-openpose.png)](../workflow/segs-controlnet-openpose.png)

* The workflow uses the checkpoint, the ControlNet, the prompt and the Detailer values of the workflow above.
* `OpenPose Preprocessor Provider (SEGS)` with its defaults draws her body, the points of her face in profile and both hands with their fingers. It draws the hand of the outstretched arm a little apart from the wrist.
* The result is a red long-sleeved top and blue jeans in her pose: the raised arm, the outstretched arm with its open hand and the legs apart, with her face in profile as in the photo.

[![DWPose: the dancer redrawn in a red top and blue jeans in her pose](../workflow/segs-controlnet-dwpose.png)](../workflow/segs-controlnet-dwpose.png)

* `DWPreprocessor Provider (SEGS)` with its defaults draws the same body, face and hands, with the hand of the outstretched arm at the wrist.
* The result is the one of the first workflow of this section, which uses the same nodes and values.
* A pose ControlNet fixes where the head, the arms, the legs and the fingers are. Everything the stick figure has no points for is left to the prompt and the seed: the face, the hair, the clothes and the shoes change from seed to seed, and at full size two fingers can still merge, since the hint places the fingers but does not draw them. A crop sampled large, as here, gives the fingers more pixels.

Options:

* `detect_body`, `detect_hand` and `detect_face` choose what the hint draws.
* `resolution_upscale_by` enlarges the crop with bilinear scaling before the preprocessor runs, and the hint is that much larger. A larger crop helps the preprocessor find small hands and faces. 1.0 leaves the crop as it is. In these workflows the Detailer has already brought the crop to 1216 pixels high, and at 1.0 both providers find the fingers of both hands.
* `bbox_detector` of DWPose is the model that finds the person, and `pose_estimator` the model that finds the points of the body. `yolox_l.torchscript.pt` and `yolox_l.onnx` are the same model in two formats, and so are `dw-ll_ucoco_384_bs5.torchscript.pt` and `dw-ll_ucoco_384.onnx`: they give the same hint.
* OpenPose reads `body_pose_model.pth`, `hand_pose_model.pth` and `facenet.pth` from `ckpts/lllyasviel/Annotators/` of `comfyui_controlnet_aux`.

## Hand provider

### MeshGraphormer Depth Map

`MeshGraphormer Depth Map Preprocessor Provider (SEGS)` (`MeshGraphormerDepthMapPreprocessorProvider_for_SEGS //Inspire`) runs `MeshGraphormer-DepthMapPreprocessor` of `comfyui_controlnet_aux`. It finds the hands in the crop with MediaPipe, fits a 3D mesh of a hand to each and draws the depth of the mesh.

[![MeshGraphormer: a hand redrawn at denoise 1.0 without and with the depth of its mesh](../workflow/segs-controlnet-meshgraphormer.png)](../workflow/segs-controlnet-meshgraphormer.png)

* `Load Image` loads [segs-controlnet-hands.png](../images/inputs/segs-controlnet-hands.png): a girl in a sailor school uniform who touches her hair with her right hand and holds her left hand open at her skirt. Save it into the `input` folder of ComfyUI first.
* `BBOX Detector (SEGS)` with `bbox/hand_yolov8s.pt` finds the hand at her skirt. `crop_factor` 2.5 adds room around it.
* The red X on `SEGM_DETECTOR` of `UltralyticsDetectorProvider` is normal for a `bbox/` model: such a model finds boxes only, and its `SEGM_DETECTOR` output is not used.
* Two `DetailerDebug (SEGS/pipe)` nodes redraw the hand at `denoise` 1.0 with the same seed. The upper one gets the hint through `ControlNetApply (SEGS)` with `control_sd15_inpaint_depth_hand_fp16.safetensors`.
* The hint is the depth of a hand mesh, open with the fingers down as in the picture. Near is white.
* `Upscale Image By` enlarges the redrawn crops (`cropped_refined`) 4 times, only so that they show in the previews. The crop is 128x187.
* `Without ControlNet (baseline)`: at denoise 1.0 the Detailer draws what the prompt describes into the crop, a small girl in a sailor uniform, where the hand was.
* `With the hint`: the Detailer draws an open hand with the fingers down along the skirt, in the shape of the mesh.

Options:

* It has no options.
* It pairs with `control_sd15_inpaint_depth_hand_fp16`, the ControlNet of HandRefiner.
* Give it SEGs of hands, such as from `bbox/hand_yolov8s.pt` of `UltralyticsDetectorProvider`.
* It reads `graphormer_hand_state_dict.bin` and `hrnetv2_w64_imagenet_pretrained.pth` from `ckpts/hr16/ControlNet-HandRefiner-pruned/` and needs the Python package `mediapipe`.

## Line providers

The line providers keep the outlines. In their workflows the prompt asks for a red sailor uniform: long red sleeves, a white front, a red sailor collar, a red neckerchief and a red pleated skirt.

### HED and Fake Scribble

`HED Preprocessor Provider (SEGS)` (`HEDPreprocessor_Provider_for_SEGS //Inspire`) runs `HEDPreprocessor`, and `Fake Scribble Preprocessor Provider (SEGS)` (`FakeScribblePreprocessor_Provider_for_SEGS //Inspire`) runs `FakeScribblePreprocessor` of `comfyui_controlnet_aux`.

[![HED: the girl redrawn in a red uniform along the soft edges](../workflow/segs-controlnet-hed.png)](../workflow/segs-controlnet-hed.png)

* `HED Preprocessor Provider (SEGS)` with `safe` enabled gives thick soft edges in two or three levels of gray: the girl, her hair, the bow, the branches and the shadows on the path.
* The workflow gives the hint to the softedge ControlNet `control_v11p_sd15_softedge_fp16.safetensors`.
* The result keeps her outlines and the folds of the skirt, in the red uniform with the white front that the prompt asks for.

[![Fake Scribble: the girl redrawn in a red uniform along thick lines](../workflow/segs-controlnet-fake-scribble.png)](../workflow/segs-controlnet-fake-scribble.png)

* `Fake Scribble Preprocessor Provider (SEGS)` gives pure white lines of even width, thicker than those of HED, and fewer lines inside the figure.
* The workflow gives this hint to the softedge ControlNet too. `control_v11p_sd15_scribble` is the one made for it.
* The result keeps her figure and her raised arm, in the red uniform. Inside the thick lines the model is freer: her other arm comes up to her hair, where in the picture it hangs down.

Options:

* HED gives soft edges in shades of gray, for `control_v11p_sd15_softedge`.
* Fake Scribble takes the same edges, thins them and turns them into pure white lines of even width, for `control_v11p_sd15_scribble`.
* `safe` rounds the strength of the edges to a few levels before that, which drops the faintest edges.
* Both read `ControlNetHED.pth` from `ckpts/lllyasviel/Annotators/`.

### LineArt, AnimeLineArt and Manga2Anime LineArt

`LineArt Preprocessor Provider (SEGS)` (`LineArt_Preprocessor_Provider_for_SEGS //Inspire`), `AnimeLineArt Preprocessor Provider (SEGS)` (`AnimeLineArt_Preprocessor_Provider_for_SEGS //Inspire`) and `Manga2Anime LineArt Preprocessor Provider (SEGS)` (`Manga2Anime_LineArt_Preprocessor_Provider_for_SEGS //Inspire`) run `LineArtPreprocessor`, `AnimeLineArtPreprocessor` and `Manga2Anime_LineArt_Preprocessor` of `comfyui_controlnet_aux`. All three workflows give the hint to the line art ControlNet `SD1.5/control_v11p_sd15_lineart_fp16.safetensors`.

[![LineArt: the girl redrawn in a red uniform along its lines](../workflow/segs-controlnet-lineart.png)](../workflow/segs-controlnet-lineart.png)

* `LineArt Preprocessor Provider (SEGS)` draws fine lines: strands of hair, the folds of the skirt, the twigs of the trees and the shadows on the path.
* The result keeps her outlines, her hair and the folds of the skirt, in a red uniform with long red sleeves, a white front, a red collar, a red neckerchief and a red pleated skirt.

[![AnimeLineArt: the girl redrawn in a red uniform along its lines](../workflow/segs-controlnet-anime-lineart.png)](../workflow/segs-controlnet-anime-lineart.png)

* `AnimeLineArt Preprocessor Provider (SEGS)` draws fine lines too, fainter, and shades the hair and the skirt in gray.
* The result keeps her outlines, her hair and the folds of the skirt, in a red uniform.
* `control_v11p_sd15s2_lineart_anime` is the ControlNet made for this hint.

[![Manga2Anime LineArt: the girl redrawn in a red uniform along clean outlines](../workflow/segs-controlnet-manga2anime-lineart.png)](../workflow/segs-controlnet-manga2anime-lineart.png)

* `Manga2Anime LineArt Preprocessor Provider (SEGS)` keeps clean outlines of the face, the hair and the uniform, and drops most of the trees. Its hint is 512x1214, larger than the 448x1062 of LineArt.
* The result keeps her outlines and pose, in a red uniform.
* `control_v11p_sd15s2_lineart_anime` is the ControlNet made for this hint.

Options:

* LineArt draws the lines of a photo or a painting, for `control_v11p_sd15_lineart`. `coarse` uses its second model, which draws fewer and thicker lines.
* AnimeLineArt and Manga2Anime LineArt are made for anime pictures and manga pages, for `control_v11p_sd15s2_lineart_anime`. They have no options.
* Manga2Anime LineArt works at a multiple of 256, so on some crops its hint is larger than the hints of the others; the ControlNet scales it like any hint.
* LineArt reads `sk_model.pth` and `sk_model2.pth`, AnimeLineArt `netG.pth` and Manga2Anime LineArt `erika.pth`, all from `ckpts/lllyasviel/Annotators/`.

## Depth and normal providers

The depth and normal providers keep the shape of the figure, not its lines. In their workflows the prompt asks for a red dress with long sleeves instead of the uniform.

### MiDaS, LeReS, Zoe and DepthAnything

`MiDaS Depth Map Preprocessor Provider (SEGS)` (`MiDaS_DepthMap_Preprocessor_Provider_for_SEGS //Inspire`), `LeReS Depth Map Preprocessor Provider (SEGS)` (`LeRes_DepthMap_Preprocessor_Provider_for_SEGS //Inspire`), `Zoe Depth Map Preprocessor Provider (SEGS)` (`Zoe_DepthMap_Preprocessor_Provider_for_SEGS //Inspire`) and `DepthAnything Preprocessor Provider (SEGS)` (`DepthAnything_Preprocessor_Provider_for_SEGS //Inspire`) give depth maps for a depth ControlNet. The workflows use `SD1.5/control_v11f1p_sd15_depth_fp16.safetensors`.

[![MiDaS: the girl redrawn in a red dress on the same figure](../workflow/segs-controlnet-midas.png)](../workflow/segs-controlnet-midas.png)

* `MiDaS Depth Map Preprocessor Provider (SEGS)` shows the girl white and the park dark gray, with little detail.
* The result is a red dress with long sleeves and a white collar on the same figure: her raised arm, her hair and her legs stay where they were.

[![LeReS: the girl redrawn in a red dress on the same figure](../workflow/segs-controlnet-leres.png)](../workflow/segs-controlnet-leres.png)

* `LeReS Depth Map Preprocessor Provider (SEGS)` also shades the park: the trunks of the trees stand out dark against it.
* The result is a red dress with long sleeves, a white collar and a black belt, on the same figure.

[![Zoe: the girl redrawn in a red dress on the same figure](../workflow/segs-controlnet-zoe.png)](../workflow/segs-controlnet-zoe.png)

* `Zoe Depth Map Preprocessor Provider (SEGS)` shows the girl white and the park behind her almost black, with the locks of her hair and the bow of her uniform. The path turns lighter toward the front.
* The result is a red dress with long sleeves, a white collar and a red bow, with red knee socks, on the same figure.

[![DepthAnything: the girl redrawn in a red dress on the same figure](../workflow/segs-controlnet-depthanything.png)](../workflow/segs-controlnet-depthanything.png)

* `DepthAnything Preprocessor Provider (SEGS)` with its defaults, `version` auto and `depth_anything_v2_vitl.pth`, gives the finest map of the four: the strands of hair, the folds of the skirt and the branches show, the trees behind her are black, and the path in front of her turns white.
* The result is a red dress with long sleeves, a white collar and a red bow, on the same figure.

Options:

* MiDaS runs `MiDaS-DepthMapPreprocessor` with `Intel/dpt-hybrid-midas` of Hugging Face, through the `transformers` package.
* `a` and `bg_threshold` of MiDaS do not change the depth map. `comfyui_controlnet_aux` uses them only for the normal map of MiDaS, which this provider does not make.
* LeReS runs `LeReS-DepthMapPreprocessor` with `res101.pth` and `latest_net_G.pth`.
* `rm_nearest` turns the nearest part of the LeReS map flat white, and `rm_background` turns the farthest part black. Both are a percent of the depth range, and 0 turns them off.
* `boost` of LeReS adds finer detail to the map and takes longer.
* Zoe runs `Zoe-DepthMapPreprocessor` and has no options. At its first run, `comfyui_controlnet_aux` downloads the model `Intel/zoedepth-nyu-kitti` (1.4 GB) from Hugging Face.
* DepthAnything runs `DepthAnythingV2Preprocessor` for `version` v2 and `DepthAnythingPreprocessor` for v1, with the file of `ckpt_name`.
* `version` auto takes v2 for a `ckpt_name` that starts with `depth_anything_v2_` and v1 for the others.
* v2 reads `ckpt_name` from `ckpts/depth-anything/` of `comfyui_controlnet_aux`. v1 does not read the `.pth` file: it loads `LiheYoung/depth-anything-large-hf`, `-base-hf` or `-small-hf` of Hugging Face through the `transformers` package, and `ckpt_name` only picks the size.
* With the Python package `xformers` installed, this provider can give a gray relief of the crop instead of a depth map. The picture above was made with ComfyUI running without `xformers`.

### NormalMap

`NormalMap Preprocessor Provider (SEGS)` (`NormalMap_Preprocessor_Provider_for_SEGS //Inspire`) gives a normal map for `control_v11p_sd15_normalbae`.

[![NormalMap: the girl redrawn in a red dress on the same figure](../workflow/segs-controlnet-normalmap.png)](../workflow/segs-controlnet-normalmap.png)

* `NormalMap Preprocessor Provider (SEGS)` with `model_type` BAE colors each surface by the direction it faces: the girl and the trees, which face the camera, are blue and violet, and the path, which faces up, is green.
* The workflow uses the ControlNet `control_v11p_sd15_normalbae_fp16.safetensors`.
* The result is a red dress with long sleeves, a white collar and a red bow, on the same figure.

Options:

* `model_type` picks the model: `DSINE` runs `DSINE-NormalMapPreprocessor`, `BAE` runs `BAE-NormalMapPreprocessor` and `Metric3D` runs `Metric3D-NormalMapPreprocessor` of `comfyui_controlnet_aux`.
* `fov (DSINE)` and `iterations (DSINE)` count only for DSINE. `backbone (Metric3D)`, `fx (Metric3D)` and `fy (Metric3D)` count only for Metric3D. BAE has no options.
* BAE reads `scannet.pt` from `ckpts/lllyasviel/Annotators/`. DSINE reads `dsine.pt` and Metric3D `metric_depth_vit_small_800k.pth` or the file of its other backbones.

## Canny, Color, Tile and Inpaint

### Canny

`Canny Preprocessor Provider (SEGS)` (`Canny_Preprocessor_Provider_for_SEGS //Inspire`) runs the `Canny` node of ComfyUI on the crop, for `control_v11p_sd15_canny`. It is the only provider that does not need `comfyui_controlnet_aux`.

[![Canny: the girl redrawn in a red uniform along its edges](../workflow/segs-controlnet-canny.png)](../workflow/segs-controlnet-canny.png)

* `Canny Preprocessor Provider (SEGS)` with its default thresholds, 0.4 and 0.8, finds thin white edges: the outlines of the girl, her face, the bow, the branches and the shadows on the path.
* The workflow uses the ControlNet `SD1.5/control_v11p_sd15_canny_fp16.safetensors`, and the prompt asks for the uniform in red, as for the [line providers](#line-providers).
* The result keeps her outlines, her face and the folds of the skirt, in a red uniform with long red sleeves, a white front, a red collar, a red neckerchief and a red pleated skirt.

Options:

* `low_threshold` and `high_threshold` are the thresholds of the edge detector, from 0.01 to 0.99. Lower values find more edges.
* The hint has the size of the crop.

### Color

`Color Preprocessor Provider (SEGS)` (`Color_Preprocessor_Provider_for_SEGS //Inspire`) runs `ColorPreprocessor` of `comfyui_controlnet_aux`. It shrinks the crop to 1/64 of its width and height and enlarges it again, so the hint is a grid of blocks of 64 by 64 pixels, each of one color. It has no options and pairs with the T2I-Adapter `t2iadapter_color`.

[![Color: the girl redrawn in a kimono in the colors of her uniform](../workflow/segs-controlnet-color.png)](../workflow/segs-controlnet-color.png)

* The hint shows the navy of the sleeves and the skirt, the white of the blouse, the pink of the bow and of the blossoms, and the green of the grass.
* The workflow gives the hint to the tile ControlNet `SD1.5/control_v11f1e_sd15_tile_fp16.safetensors` at `strength` 0.6, which reads the blocks as a very blurred picture.
* The prompt asks for a kimono and names no color. The result is a kimono in navy, white and pink, the colors of her uniform, with yellow toward the hem. She keeps her raised arm.

### Tile

`Tile Preprocessor Provider (SEGS)` (`TilePreprocessor_Provider_for_SEGS //Inspire`) runs `TilePreprocessor` of `comfyui_controlnet_aux`, for `control_v11f1e_sd15_tile`. It shrinks the crop by 2 to the power of `pyrUp_iters` and enlarges it again, so the hint is a blurred copy of the crop. A higher `pyrUp_iters` blurs more.

[![Tile: the girl redrawn at denoise 1.0 without and with the tile ControlNet](../workflow/segs-controlnet-tile.png)](../workflow/segs-controlnet-tile.png)

* The prompt describes the girl as she is: a sailor school uniform with a navy collar, a pink neckerchief and a navy pleated skirt.
* Two `Detailer (SEGS/pipe)` nodes redraw her at `denoise` 1.0 with the same seed. The upper one gets the hint through `ControlNetApply (SEGS)` with `SD1.5/control_v11f1e_sd15_tile_fp16.safetensors`.
* `Without ControlNet (baseline)`: the girl takes another pose, with a hand at her head.
* `Result`: from the blurred copy, the Detailer draws the same girl again, in her uniform and her pose, with new sharp lines. This is the use of the tile ControlNet: a high denoise adds detail and keeps what is there.

### Inpaint

`Inpaint Preprocessor Provider (SEGS)` (`InpaintPreprocessor_Provider_for_SEGS //Inspire`) runs `InpaintPreprocessor` of `comfyui_controlnet_aux`, for `control_v11p_sd15_inpaint`. The hint is the crop with the mask of the SEG cut out.

[![Inpaint: the girl removed from the park path](../workflow/segs-controlnet-inpaint.png)](../workflow/segs-controlnet-inpaint.png)

* The hint is the crop with the silhouette of the girl, widened by `dilation` 30, cut out in black.
* The workflow uses `SD1.5/control_v11p_sd15_inpaint_fp16.safetensors`, and the prompt asks for the scenery with no person: cherry blossom trees and the park path.
* The result has no girl. The inpaint ControlNet sees the picture around the hole, so the path, the grass and the trees go on where she stood.

Options:

* The masked pixels get the value -1, which ComfyUI shows as black. `black_pixel_for_xinsir_cn` gives them 0 instead, which also shows as black. The option is meant for the inpaint ControlNets of xinsir.
* The mask comes from the Detailer. With `noise_mask` of the Detailer disabled, there is no mask, and the whole crop is masked.

## Faces with MediaPipe

Save the input picture of each workflow into the `input` folder of ComfyUI first.

### MediaPipe FaceMesh

`MediaPipe FaceMesh Preprocessor Provider (SEGS)` (`MediaPipe_FaceMesh_Preprocessor_Provider_for_SEGS //Inspire`) runs `MediaPipe-FaceMeshPreprocessor` of `comfyui_controlnet_aux`. Its hint draws the outlines of each face that MediaPipe finds in the crop.

[![MediaPipe FaceMesh: a face redrawn at denoise 0.85 without and with the face mesh](../workflow/segs-controlnet-mediapipe-facemesh.png)](../workflow/segs-controlnet-mediapipe-facemesh.png)

* `Load Image` loads [segs-controlnet-fisherman.png](../images/inputs/segs-controlnet-fisherman.png): a photo of a man in a knitted cap at a harbor, who laughs with his mouth wide open and his eyes almost shut.
* `BBOX Detector (SEGS)` with `bbox/face_yolov8m.pt` finds the face, with `crop_factor` 2.0. The red X on `SEGM_DETECTOR` is normal for a `bbox/` model, as in the [hand workflow](#meshgraphormer-depth-map).
* The hint draws the outline of the face, the brows, the narrow eyes and the open lips.
* The workflow gives the hint to `control_v2p_sd15_mediapipe_face.safetensors`, an SD1.5 ControlNet trained on these face meshes, at `strength` 1.0 and `end_percent` 0.6.
* Two `Detailer (SEGS/pipe)` nodes redraw the face at `denoise` 0.85 with the same seed, the SD1.5 checkpoint `epicrealism_naturalSinRC1VAE.safetensors` and the prompt of a fisherman who laughs with his mouth wide open, with gray stubble, wrinkles and a knitted cap.
* `Without ControlNet (baseline)`: the head tilts back, the laugh changes, and a scarf appears around his neck.
* `Result`: the face follows the mesh. The head is turned as in the photo, and the open laugh with the teeth, the narrowed eyes and the brows are in their places.
* With this ControlNet the redrawn face comes out smoother and younger than the photo, and the wrinkles and the gray stubble of the prompt stay faint. `strength` 0.8 or `end_percent` 1.0 give the same face.

Options:

* `max_faces` is the largest number of faces it draws.
* `min_confidence` is the confidence below which MediaPipe drops a face.
* `resolution_upscale_by` works as in OpenPose.
* Give it SEGs of faces. When MediaPipe finds no face in the crop, the hint is black, and the log of ComfyUI shows `No faces detected in controlnet image for Mediapipe face annotator.`
* Look at the hint in `cnet_images` before you rely on it. The provider runs on the crop that the Detailer enlarged: on the girl of [segs-controlnet-person.png](../images/inputs/segs-controlnet-person.png) it drew the face of a SEG of `bbox/face_yolov8m.pt`, where `MediaPipeFaceMesh Detector Provider` found no face in the whole picture.
* It needs the Python package `mediapipe` and the model file `face_landmarker.task` in `ckpts/mediapipe/` of `comfyui_controlnet_aux`. That file is not downloaded by itself: without it, the Detailer stops with an error that gives the address to download it from.

### MediaPipeFaceMesh Detector Provider

`MediaPipeFaceMesh Detector Provider` (`MediaPipeFaceMeshDetectorProvider //Inspire`) gives a `BBOX_DETECTOR` and a `SEGM_DETECTOR` that find faces and parts of faces with MediaPipe. They go wherever the Impact Pack takes a detector: `BBOX Detector (SEGS)`, `SEGM Detector (SEGS)`, `Simple Detector (SEGS)`, `FaceDetailer` and `ToDetailerPipe`. [SEGS From MediaPipe FaceMesh](../../ComfyUI-Impact-Pack/tutorial/mediapipe.md) in the Impact Pack tutorial explains the node of the Impact Pack that this detector uses.

[![MediaPipeFaceMesh Detector Provider: the eyes found in their shapes and redrawn alone](../workflow/segs-controlnet-mediapipe.png)](../workflow/segs-controlnet-mediapipe.png)

* `Load Image` loads [segs-controlnet-portrait.png](../images/inputs/segs-controlnet-portrait.png): a photo of a young woman with long auburn hair in a white blouse, in a sunlit old town street.
* `MediaPipeFaceMesh Detector Provider` looks for the left and the right eye. `face` and the other parts are disabled.
* `SEGM Detector (SEGS)` takes its `SEGM_DETECTOR` and keeps `left_eye,right_eye`, with `dilation` 4 and `crop_factor` 3.0. Each SEG has the shape of one eye.
* `SEGS to MASK (combined)`, `EmptyImage` and `ImageCompositeMasked` paint the masks cyan over the photo: the preview `SEGM_DETECTOR, left_eye and right_eye` shows that they cover the eyes between the lids, and not the lashes, the brows or the skin.
* `DetailerDebug (SEGS/pipe)` redraws the two eyes at `denoise` 0.5 with the SDXL checkpoint `juggernautXL_juggernautX.safetensors` and the prompt of the eyes of a young woman: green eyes, a detailed iris and eyelashes. `guide_size` 768 and `max_size` 1024 enlarge each small crop to 1024 pixels wide before it is sampled.
* `Result`: green eyes with a sharp iris. The rest of the picture keeps its pixels, since the masks have the shapes of the eyes.
* `The eyes before` and `The eyes after` are the `cropped` and `cropped_refined` outputs of the Detailer, enlarged 4 times by `Upscale Image By` only so that they show in the previews.
* The `Reroute` only carries the photo past the other nodes.

Options:

* `face`, `mouth`, `left_eyebrow`, `left_eye`, `left_pupil`, `right_eyebrow`, `right_eye` and `right_pupil` choose the parts to find. Each part found is one SEG, and its label is the name of the part, so `labels` of `BBOX Detector (SEGS)` can pick parts by name.
* `max_faces` is the largest number of faces it looks at.
* The detector runs `MediaPipe-FaceMeshPreprocessor` of `comfyui_controlnet_aux` on the whole picture, at its short side rounded up to a multiple of 64, and gives the result to `MediaPipe FaceMesh to SEGS` of the Impact Pack.
* `threshold` of the detector node is the confidence below which MediaPipe drops a face. `dilation`, `crop_factor` and `drop_size` work as for any detector.
* The `BBOX_DETECTOR` gives each part a box as its mask. The `SEGM_DETECTOR` gives it the shape of the part.
* It needs the Impact Pack, `comfyui_controlnet_aux`, the Python package `mediapipe` and `face_landmarker.task`, as `MediaPipe FaceMesh Preprocessor Provider (SEGS)` does.
* It misses small faces: on the girl of [segs-controlnet-person.png](../images/inputs/segs-controlnet-person.png) it found no face. For such faces, take a face detector such as `bbox/face_yolov8m.pt` of `UltralyticsDetectorProvider`, and the MediaPipe FaceMesh provider for the hint.
* A `detailer_hook` linked to `BBOX Detector (SEGS)` or `SEGM Detector (SEGS)` changes the crop regions and the SEGS of this detector as it does for the detectors of the Impact Pack. A hook that filters SEGS, such as `SEGSOrderedFilterDetailerHookProvider`, filters them.
* This needs Impact Pack V9.4 or later. With an older Impact Pack, a linked hook stops the run:
  ```text
  [ERROR] To use a detailer_hook with MediaPipeFaceMeshDetector, update 'ComfyUI-Impact-Pack' to V9.4 or later
  ```

## Moving an old workflow over

* `ControlNetApply (SEGS) - DEPRECATED` (`ImpactControlNetApplySEGS`) of the Impact Pack also takes a provider in `segs_preprocessor`. It has only `strength`. Replace it with `ControlNetApply (SEGS)` and link the same `segs`, `control_net`, `segs_preprocessor` and `control_image`; set `strength` as before, `start_percent` 0.0 and `end_percent` 1.0.
* The [first workflow](#a-face-that-keeps-its-expression) ends in `SEGSPreview` after `SEGSDetailer`, as the earlier example of this page did. `SEGSPreview` shows the crop of each SEG, so on a picture where the face is small it shows a zoomed-in crop of the face, not the whole picture.
* To get the whole picture, give the refined SEGS and the same picture to `SEGSPaste`, or use `Detailer (SEGS/pipe)` as in the [pose workflows](#openpose-and-dwpose), which pastes the refined SEGs back by itself.
