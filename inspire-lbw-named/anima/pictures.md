# Pictures of named-weight lines: anima

Anima base v1.0, character LoRA nami_elbaf (Nami of One Piece) after anima_turboV10_extracted_lora_rank_016-fp16. Seed 123, 8 steps, euler simple, cfg 1, 1024x1024. One run each. Only `block_vector` changes.

- Every line against its own `populated_vector` given back as `block_vector`: same pixels in **10 of 10**.
- Different pictures among the 10 lines: **9**.
- Whole LoRA against LoRA off: mean difference of a pixel value 62.02 (0 to 255).
- The sampler ran for every picture (none came from the cache): **True**.
- The first picture after the model was loaded against the same line run again: same pixels **True**, mean difference of a pixel value 0.00. It is not among the 10 lines.

- The node bypassed (LoRA not applied) against `%default=0`: same pixels **True**, mean difference of a pixel value 0.00. Whole LoRA against the node bypassed: 62.02.

- Positive prompt: n4m1, 1girl, solo, standing on a pier at dusk, a lighthouse and fishing boats behind, upper body, looking at the viewer
- Negative prompt: worst quality, low quality, score_1, score_2, score_3, blurry, jpeg artifacts, sepia

![sheet](sheet.jpg)

| what | block_vector | populated_vector | same pixels as its vector | diff from LoRA off | diff from whole LoRA |
| --- | --- | --- | --- | --- | --- |
| whole LoRA | `%default=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 62.02 | 0.00 |
| LoRA off | `%default=0` | `0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 0.00 | 62.02 |
| front half of the model | `%default=0, base=1, all1of2=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 49.38 | 64.12 |
| back half of the model | `%default=0, base=1, all2of2=1` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 55.86 | 41.57 |
| the preset ALL-BACK-HALF | `ALL-BACK-HALF` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 55.86 | 41.57 |
| weaker toward the end | `%all=~[1,0.5,0]` | `1,1,1,1,1,1,1,1,1,1,1,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0,0,0,0,0,0,0,0,0` | True | 48.57 | 60.94 |
| middle third | `%default=0, base=1, all2of3=1` | `1,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0` | True | 40.66 | 48.12 |
| cross attention off | `%all.cross=0` | `1,1 1 1 1 0 0 0 0 1 1 1 1 0 0 1 1,1 1 1 1 0 0 0 0 1 1 1 1 0 0 1 1,1 1 1 1 0 0 0 0 1 1 1 1 0 0 1 1,1 1 1 1 0 0 0 0 1 1 1 1 0 0 1 1,1 1 1 1 0 0 0 0 1 1 ...` | True | 65.83 | 16.82 |
| self attention off | `%all.self=0` | `1,0 0 0 0 1 1 1 1 1 1 0 0 1 1 1 1,0 0 0 0 1 1 1 1 1 1 0 0 1 1 1 1,0 0 0 0 1 1 1 1 1 1 0 0 1 1 1 1,0 0 0 0 1 1 1 1 1 1 0 0 1 1 1 1,0 0 0 0 1 1 1 1 1 1 ...` | True | 37.30 | 54.94 |
| feed-forward off | `%all.ff=0` | `1,1 1 1 1 1 1 1 1 0 0 1 1 1 1 0 0,1 1 1 1 1 1 1 1 0 0 1 1 1 1 0 0,1 1 1 1 1 1 1 1 0 0 1 1 1 1 0 0,1 1 1 1 1 1 1 1 0 0 1 1 1 1 0 0,1 1 1 1 1 1 1 1 0 0 ...` | True | 48.14 | 52.32 |
