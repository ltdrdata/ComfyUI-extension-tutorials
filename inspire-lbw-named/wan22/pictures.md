# Pictures of named-weight lines: wan22

Wan 2.2 TI2V-5B (GGUF Q4_K_M), character LoRA tifa-ff7-wan2.2_5b-v1.0-epoch100-vfxai (Tifa Lockhart). One frame. Seed 123, 20 steps, uni_pc simple, cfg 5, shift 8, 1280x704. One run each. Only `block_vector` changes.

- Every line against its own `populated_vector` given back as `block_vector`: same pixels in **10 of 10**.
- Different pictures among the 10 lines: **9**.
- Whole LoRA against LoRA off: mean difference of a pixel value 35.68 (0 to 255).
- The sampler ran for every picture (none came from the cache): **True**.
- The first picture after the model was loaded against the same line run again: same pixels **True**, mean difference of a pixel value 0.00. It is not among the 10 lines.

- The node bypassed (LoRA not applied) against `%default=0`: same pixels **True**, mean difference of a pixel value 0.00. Whole LoRA against the node bypassed: 35.68.

- Positive prompt: a woman standing on a pier at dusk, a lighthouse and fishing boats behind, upper body, looking at the viewer
- Negative prompt: blurry, low quality, static, text, watermark

![sheet](sheet.jpg)

| what | block_vector | populated_vector | same pixels as its vector | diff from LoRA off | diff from whole LoRA |
| --- | --- | --- | --- | --- | --- |
| whole LoRA | `%default=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 35.68 | 0.00 |
| LoRA off | `%default=0` | `0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 0.00 | 35.68 |
| front half of the model | `%default=0, base=1, all1of2=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 30.16 | 19.61 |
| back half of the model | `%default=0, base=1, all2of2=1` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 22.98 | 26.31 |
| the preset ALL-BACK-HALF | `ALL-BACK-HALF` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 22.98 | 26.31 |
| weaker toward the end | `%all=~[1,0.5,0]` | `1,1,1,1,1,1,1,1,1,1,1,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0,0,0,0,0,0,0,0,0,0` | True | 22.94 | 26.56 |
| middle third | `%default=0, base=1, all2of3=1` | `1,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0` | True | 20.06 | 32.23 |
| cross attention off | `%all.cross=0` | `1,1 1 1 1 0 0 0 0 1 1,1 1 1 1 0 0 0 0 1 1,1 1 1 1 0 0 0 0 1 1,1 1 1 1 0 0 0 0 1 1,1 1 1 1 0 0 0 0 1 1,1 1 1 1 0 0 0 0 1 1,1 1 1 1 0 0 0 0 1 1,1 1 1 1 ...` | True | 27.03 | 18.47 |
| self attention off | `%all.self=0` | `1,0 0 0 0 1 1 1 1 1 1,0 0 0 0 1 1 1 1 1 1,0 0 0 0 1 1 1 1 1 1,0 0 0 0 1 1 1 1 1 1,0 0 0 0 1 1 1 1 1 1,0 0 0 0 1 1 1 1 1 1,0 0 0 0 1 1 1 1 1 1,0 0 0 0 ...` | True | 28.07 | 23.06 |
| feed-forward off | `%all.ff=0` | `1,1 1 1 1 1 1 1 1 0 0,1 1 1 1 1 1 1 1 0 0,1 1 1 1 1 1 1 1 0 0,1 1 1 1 1 1 1 1 0 0,1 1 1 1 1 1 1 1 0 0,1 1 1 1 1 1 1 1 0 0,1 1 1 1 1 1 1 1 0 0,1 1 1 1 ...` | True | 22.49 | 25.44 |
