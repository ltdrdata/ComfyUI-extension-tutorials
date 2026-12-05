# Pictures of named-weight lines: boogu

Boogu Image Turbo (GGUF Q4_0), character LoRA Senko-san_NAI-V5-Curated_ORIGINAL-ANIME_ULTRA________boogu_3386846_epoch_10 (Senko of The Helpful Fox Senko-san). Seed 123, 4 steps, lcm sgm_uniform, cfg 1, 1024x1024. One run each. Only `block_vector` changes.

- Every line against its own `populated_vector` given back as `block_vector`: same pixels in **11 of 11**.
- Different pictures among the 11 lines: **10**.
- Whole LoRA against LoRA off: mean difference of a pixel value 25.01 (0 to 255).
- The sampler ran for every picture (none came from the cache): **True**.
- The first picture after the model was loaded against the same line run again: same pixels **True**, mean difference of a pixel value 0.00. It is not among the 11 lines.

- The node bypassed (LoRA not applied) against `%default=0`: same pixels **True**, mean difference of a pixel value 0.00. Whole LoRA against the node bypassed: 25.01.

- Positive prompt: senko_san, a girl standing on a pier at dusk, a lighthouse and fishing boats behind, upper body, looking at the viewer
- Negative prompt: (the positive prompt, zeroed)

![sheet](sheet.jpg)

| what | block_vector | populated_vector | same pixels as its vector | diff from LoRA off | diff from whole LoRA |
| --- | --- | --- | --- | --- | --- |
| whole LoRA | `%default=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 25.01 | 0.00 |
| LoRA off | `%default=0` | `0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 0.00 | 25.01 |
| front half of the model | `%default=0, base=1, all1of2=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 16.98 | 20.48 |
| back half of the model | `%default=0, base=1, all2of2=1` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 10.09 | 25.22 |
| the preset ALL-BACK-HALF | `ALL-BACK-HALF` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 10.09 | 25.22 |
| weaker toward the end | `%all=~[1,0.5,0]` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 16.02 | 20.99 |
| two-stream blocks only | `%default=0, base=1, double=1` | `1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 13.68 | 22.22 |
| one-stream blocks only: the preset SINGLE-ALL | `SINGLE-ALL` | `1,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 11.47 | 23.71 |
| text side of the two-stream blocks off | `%double.text=0` | `1,1 1 1 1 0 0 0 0 1 1 1 1 1 1 1 1 0 0 0 1 1 1 0 0,1 1 1 1 0 0 0 0 1 1 1 1 1 1 1 1 0 0 0 1 1 1 0 0,1 1 1 1 0 0 0 0 1 1 1 1 1 1 1 1 0 0 0 1 1 1 0 0,1 1 ...` | True | 11.90 | 24.35 |
| image side of the two-stream blocks off | `%double.image=0` | `1,0 0 0 0 1 1 1 1 0 0 0 0 0 0 0 0 1 1 1 0 0 0 1 1,0 0 0 0 1 1 1 1 0 0 0 0 0 0 0 0 1 1 1 0 0 0 1 1,0 0 0 0 1 1 1 1 0 0 0 0 0 0 0 0 1 1 1 0 0 0 1 1,0 0 ...` | True | 22.96 | 13.02 |
| first third of the two-stream blocks | `%default=0, base=1, double1of3=1` | `1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 11.08 | 23.82 |
