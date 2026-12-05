## Patches on real base models (CPU)

`real_stack.py`. Each base model is built from its real file, two LBW_MODELs are made from real LoRA files and applied as two Apply nodes (the reference), as a stack, and as the stack saved and loaded. Every patch entry the ways leave on the model and on the text encoder is compared with the reference, in its order. The control is the stack with the strengths of the two LoRAs swapped. The last two columns are `prev_lbw_model`: Make of the second LoRA on the first, and the second saved alone and read by Load on the first, each against two Apply nodes at one pair of strengths.

| base model | LoRA files | patch entries | keys both patch | stack: different | saved and loaded: different | hooks: different | control: different | real weights sampled | largest weight difference, stack / file | control | first LoRA alone | file MB | Make on prev: different | Load on prev: different |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SD1.5 | 2 | 444 | 192 | 0 | 0 | 0 of 8 | 444 | 24 | 0.0 / 0.0 | 0.0208 | 0.0054 | 145.8 | 0 of 444 | 0 of 444 |
| SDXL | 2 | 1238 | 444 | 0 | 0 | 0 of 8 | 1238 | 24 | 0.0 / 0.0 | 0.00349 | 0.00213 | 265.6 | 0 of 1238 | 0 of 1238 |
| SSD-1B | 2 | 542 | 140 | 0 | 0 | 0 of 7 | 542 | 24 | 0.0 / 0.0 | 0.00333 | 0.000525 | 268.8 | 0 of 542 | 0 of 542 |
| SD3 medium | 2 | 678 | 243 | 0 | 0 | 0 of 2 | 678 | 24 | 0.0 / 0.0 | 0.00155 | 0.00209 | 895.9 (without the keys Save refuses) | 0 of 682 | not saved: Save refuses a patch of this LoRA |
| SD3.5 large (GGUF) | 1, two vectors | 754 | 377 | 0 | 0 | 0 of 2 | 754 | 24 | 0.0 / 0.0 | 0.0363 | 0.049 | 257.2 | 0 of 754 | 0 of 754 |
| AuraFlow | 1, two vectors | 528 | 264 | 0 | 0 | 0 of 2 | 528 | 24 | 0.0 / 0.0 | 0.00104 | 0.0014 | 68.3 | 0 of 528 | 0 of 528 |
| FLUX.1 | 2 | 607 | 190 | 0 | 0 | 0 of 7 | 607 | 24 | 0.0 / 0.0 | 0.00824 | 0.00478 | 541.7 | 0 of 607 | 0 of 607 |
| FLUX.2 dev (GGUF) | 2 | 232 | 76 | 0 | 0 | 0 of 8 | 232 | 24 | 0.0 / 0.0 | 0.00691 | 0.00139 | 536.5 | 0 of 232 | 0 of 232 |
| FLUX.2 Klein 9B (GGUF) | 2 | 172 | 62 | 0 | 0 | 0 of 7 | 172 | 24 | 0.0 / 0.0 | 0.00673 | 0.0024 | 122.3 | 0 of 172 | 0 of 172 |
| FLUX.2 Klein 4B (GGUF) | 2 | 118 | 40 | 0 | 0 | 0 of 7 | 118 | 24 | 0.0 / 0.0 | 0.00729 | 0.00112 | 280.5 | 0 of 118 | 0 of 118 |
| FLUX.3 Klein | 1, two vectors | 438 | 186 | 0 | 0 | 0 of 8 | 438 | 24 | 0.0 / 0.0 | 0.00807 | 0.0095 | 149.7 | 0 of 438 | 0 of 438 |
| Chroma (GGUF) | 2 | 350 | 134 | 0 | 0 | 0 of 7 | 350 | 24 | 0.0 / 0.0 | 0.0102 | 0.00609 | 400.8 | 0 of 350 | 0 of 350 |
| HiDream | 2 | 1264 | 192 | 0 | 0 | 0 of 2 | 1264 | 24 | 0.0 / 0.0 | 0.105 | 0.0628 | 592.6 | 0 of 1264 | 0 of 1264 |
| Hunyuan Video | 2 | 496 | 192 | 0 | 0 | 0 of 7 | 496 | 24 | 0.0 / 0.0 | 0.0227 | 0.00282 | 476.8 | 0 of 496 | 0 of 496 |
| Qwen-Image | 2 | 1560 | 720 | 0 | 0 | 0 of 2 | 1560 | 24 | 0.0 / 0.0 | 0.0286 | 0.00188 | 951.1 | 0 of 1560 | 0 of 1560 |
| Z-Image | 2 | 368 | 114 | 0 | 0 | 0 of 7 | 368 | 24 | 0.0 / 0.0 | 0.0334 | 0.0106 | 248.8 | 0 of 368 | 0 of 368 |
| Wan 2.1 T2V 14B (GGUF) | 2 | 800 | 400 | 0 | 0 | 0 of 2 | 800 | 24 | 0.0 / 0.0 | 0.00285 | 0.00168 | 585.2 | 0 of 800 | 0 of 800 |
| Wan 2.2 TI2V-5B (GGUF) | 2 | 600 | 300 | 0 | 0 | 0 of 2 | 600 | 24 | 0.0 / 0.0 | 0.0068 | 0.00156 | 384.5 | 0 of 600 | 0 of 600 |
| Qwen-Image 2.1 (GGUF) | 2 | 448 | 192 | 0 | 0 | 0 of 2 | 448 | 24 | 0.0 / 0.0 | 0.0117 | 0.000467 | 360.1 | 0 of 448 | 0 of 448 |
| LTX-2.3 (GGUF) | 2 | 1824 | 480 | 0 | 0 | 0 of 2 | 1824 | 24 | 0.0 / 0.0 | 0.0115 | 0.0069 | 744.5 | 0 of 1824 | 0 of 1824 |
| Anima | 2 | 796 | 280 | 0 | 0 | 0 of 2 | 796 | 24 | 0.0 / 0.0 | 0.000817 | 0.000481 | 160.4 | 0 of 796 | 0 of 796 |
| Krea 2 (GGUF) | 2 | 520 | 256 | 0 | 0 | 0 of 2 | 520 | 24 | 0.0 / 0.0 | 0.00789 | 0.00457 | 665.6 | 0 of 520 | 0 of 520 |
| MiniMax H3 (GGUF) | 2 | 312 | 104 | 0 | 0 | 0 of 2 | 312 | 24 | 0.0 / 0.0 | 0.0144 | 0.00255 | 199.1 | 0 of 312 | 0 of 312 |
| Boogu (GGUF) | 2 | 1389 | 448 | 0 | 0 | 0 of 2 | 1389 | 24 | 0.0 / 0.0 | 0.0782 | 0.0469 | 1580.8 | 0 of 1389 | 0 of 1389 |
| Ideogram 4.0 (GGUF) | 2 | 312 | 120 | 0 | 0 | 0 of 7 | 312 | 24 | 0.0 / 0.0 | 0.00265 | 0.00157 | 924.8 | 0 of 312 | 0 of 312 |
| MOSS Image (GGUF) | 2 | 390 | 150 | 0 | 0 | 0 of 7 | 390 | 24 | 0.0 / 0.0 | 0.0663 | 0.0401 | 295.4 | 0 of 390 | 0 of 390 |
| ERNIE Image (GGUF) | 2 | 392 | 154 | 0 | 0 | 0 of 7 | 392 | 24 | 0.0 / 0.0 | 0.0109 | 0.00244 | 212.6 | 0 of 392 | 0 of 392 |
| HiDream-O1 (GGUF) | 2 | 720 | 360 | 0 | 0 | 0 of 2 | 720 | 24 | 0.0 / 0.0 | 0.0119 | 0.00723 | 685.8 | 0 of 720 | 0 of 720 |
| MageFlow | 2 | 561 | 164 | 0 | 0 | 0 of 2 | 561 | 24 | 0.0 / 0.0 | 0.00218 | 0.00116 | 326.1 | 0 of 561 | 0 of 561 |

29 base models measured.

## Pictures (GPU)

`stack_pictures.py`. One run each, seed 123. The pictures of a family differ only in how the two LBW_MODELs reach the model.

| family | LoRA 1 (model, clip strength) | LoRA 2 | stack = two Apply nodes | saved and loaded = two Apply nodes | first LoRA alone, mean difference | every sampler ran |
| --- | --- | --- | --- | --- | --- | --- |
| anima | alisa_mikhailovna_kujou-roshidere_s1-ana-anime-soralz (0.9, 0.8) | the same file, second vector (0.6, 0.5) | True | True | 33.366 | True |
| auraflow | aura-pvc-2-_00010e_074520s (0.9, 0.8) | the same file, second vector (0.6, 0.5) | True | True | 41.041 | True |
| boogu | sulleytest3_boogu_3470712_epoch_9 (0.9, 0.8) | boogu_image_turbo_lora_rank_128_bf16 (0.6, 0.5) | True | True | 40.358 | True |
| chroma | ChromaTestMak10 (0.9, 0.8) | Chroma1-HD_r64 (0.6, 0.5) | True | True | 13.92 | True |
| ernie | LightningFF (0.9, 0.8) | studio_ghibli_style_lora (0.6, 0.5) | True | True | 7.33 | True |
| flux1 | GC Mai Shiranui (0.9, 0.8) | AntiBlur (0.6, 0.5) | True | True | 7.773 | True |
| flux2dev | | | not drawn: RuntimeError: Allocation on device 0 would exceed allowed memory. (out of memory). Drawn before it: 0-cold, 1-first | | | |
| flux3klein | Hammershoi_flux3_klein (0.9, 0.8) | the same file, second vector (0.6, 0.5) | True | True | 18.789 | True |
| hidream | Elsa_Hidream_08 (0.9, 0.8) | pytorch_lora_weights (0.6, 0.5) | False | False | 128.635 | True |
| hidreamo1 | SamusAran_HiDreamO1_c1-st2000 (0.9, 0.8) | ClearAnime_HiDreamO1_c1-st6000 (0.6, 0.5) | True | True | 63.913 | True |
| hunyuanvideo | meguimin-30 (0.9, 0.8) | hyv_pixelart_e12 (0.6, 0.5) | True | True | 7.842 | True |
| ideogram4 | 4rtcl0wn_id4 (0.9, 0.8) | Hammershoi_ideogram4 (0.6, 0.5) | True | True | 45.033 | True |
| klein4b | Neytiri-merge01 (0.9, 0.8) | pixelart_lora (0.6, 0.5) | True | True | 5.082 | True |
| klein9b | Gwen_Stacy-klein-9B (0.9, 0.8) | dever_arcane_f2k_9b (arcane_visual_style) (0.6, 0.5) | True | True | 12.146 | True |
| krea2 | Tifa-L-800_000003200 (0.9, 0.8) | krea2_softwatercolor (0.6, 0.5) | False | True | 29.054 | True |
| ltx23 | LTX2.3_Fr0z3nElsa_V1_000007000 (0.9, 0.8) | 3DREAL-light (0.6, 0.5) | True | True | 7.878 | True |
| mageflow | theWeevilMageFlow4B_v1 (0.9, 0.8) | the same file, second vector (0.6, 0.5) | True | True | 22.874 | True |
| minimaxh3 | Skeletor_1.5_H3 (0.9, 0.8) | h3-realism-people-t2v-i2v-r2v (0.6, 0.5) | True | True | 18.147 | True |
| moss | Emilia-Base-Moss-V2 (0.9, 0.8) | moss_image_edit_lora_rank_64_bf16 (0.6, 0.5) | True | True | 20.795 | True |
| qwen | qwen_frieren_v1 (0.9, 0.8) | the same file, second vector (0.6, 0.5) | True | False | 17.1 | True |
| qwen21 | Qmar (0.9, 0.8) | the same file, second vector (0.6, 0.5) | True | True | 30.795 | True |
| sd15 | aliceInWonderlandDisney_v10 (0.9, 0.8) | ChunLi_v1 (0.6, 0.5) | True | True | 63.997 | True |
| sd3 | Hyper-SD3-16steps-CFG-lora (0.1125, 0.8) | the same file, second vector (0.075, 0.5) | True | not saved: Save refuses a patch of this LoRA, as for one LoRA | 24.876 | True |
| sd35 | SD3.5-Large-Anime-LoRA (0.9, 0.8) | the same file, second vector (0.6, 0.5) | True | True | 38.763 | True |
| sdxl | DQSage (0.9, 0.8) | 2b_nier_automata (0.6, 0.5) | True | True | 23.434 | True |
| ssd1b | SailorJupiter (0.9, 0.8) | the same file, second vector (0.6, 0.5) | True | True | 19.651 | True |
| wan14b | wan_frieren_v1 (0.9, 0.8) | anime-style-lora-m1-wan2.1-t2v-14b (0.6, 0.5) | True | True | 42.265 | True |
| wan22 | tifa-ff7-wan2.2_5b-v1.0-epoch100-vfxai (0.9, 0.8) | HSTcolorWan225b_000000600 (0.6, 0.5) | True | True | 11.718 | True |
| zimage | MistyPokemon_ZIT (0.9, 0.8) | z_image_turbo_childrens_drawings (0.6, 0.5) | True | True | 59.3 | True |

Same pixels three ways in 25 of 28 families drawn.

A family without the same pixels was drawn again in repeat mode: after the first picture, two Apply nodes and the stack three times each in turn, then the saved file once. Nothing but a text the node drops changes between the three.

| family | different pictures among the three of two Apply nodes | among the three of the stack | among all seven | pictures the stack or the file shares with two Apply nodes |
| --- | --- | --- | --- | --- |
| hidream | 2 | 2 | 2 | 4 of 4 |
| krea2 | 3 | 2 | 6 | 0 of 4 |
| qwen | 2 | 3 | 5 | 1 of 4 |

`prev_lbw_model` of Make and Load, `stack_pictures.py <family> make`: both LoRAs at one pair of strengths. The reference is two Apply nodes.

| family | Make into Make = two Apply nodes | that stack saved and loaded | the second LoRA's file read by Load on the first Make | every sampler ran |
| --- | --- | --- | --- | --- |
| anima | True | True | True | True |
| chroma | True | True | True | True |
| flux1 | True | True | True | True |
| klein4b | True | True | True | True |
| sd15 | True | True | True | True |
| sdxl | True | True | True | True |
| wan14b | True | True | True | True |
| zimage | True | True | True | True |
