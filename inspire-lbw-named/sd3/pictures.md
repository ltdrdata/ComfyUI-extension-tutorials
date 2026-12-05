# Pictures of named-weight lines: sd3

SD3 medium, style LoRA Yarn_art_SD3_LoRA (things made of yarn). Seed 123, 28 steps, euler sgm_uniform, cfg 4.5, shift 3, 1024x1024. One run each. Only `block_vector` changes.

- Every line against its own `populated_vector` given back as `block_vector`: same pixels in **10 of 10**.
- Different pictures among the 10 lines: **7**.
- Whole LoRA against LoRA off: mean difference of a pixel value 53.59 (0 to 255).
- The sampler ran for every picture (none came from the cache): **True**.
- The first picture after the model was loaded against the same line run again: same pixels **True**, mean difference of a pixel value 0.00. It is not among the 10 lines.

- The node bypassed (LoRA not applied) against `%default=0`: same pixels **True**, mean difference of a pixel value 0.00. Whole LoRA against the node bypassed: 53.59.

- Positive prompt: a girl standing on a pier at dusk, a lighthouse and fishing boats behind, upper body, looking at the viewer, yarn art style
- Negative prompt: worst quality, blurry

![sheet](sheet.jpg)

| what | block_vector | populated_vector | same pixels as its vector | diff from LoRA off | diff from whole LoRA |
| --- | --- | --- | --- | --- | --- |
| whole LoRA | `%default=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 53.59 | 0.00 |
| LoRA off | `%default=0` | `0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 0.00 | 53.59 |
| front half of the model | `%default=0, base=1, all1of2=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0` | True | 53.79 | 32.15 |
| back half of the model | `%default=0, base=1, all2of2=1` | `1,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1` | True | 40.57 | 45.07 |
| the preset ALL-BACK-HALF | `ALL-BACK-HALF` | `1,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1` | True | 40.57 | 45.07 |
| weaker toward the end | `%all=~[1,0.5,0]` | `1,1,1,1,1,1,1,1,1,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0,0,0,0,0,0,0,0` | True | 52.49 | 31.52 |
| first third | `%default=0, base=1, double1of3=1` | `1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 43.66 | 48.52 |
| last third | `%default=0, base=1, double3of3=1` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1` | True | 29.86 | 47.96 |
| text side off | `%double.text=0` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 53.59 | 0.00 |
| image side off | `%double.image=0` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 0.00 | 53.59 |
