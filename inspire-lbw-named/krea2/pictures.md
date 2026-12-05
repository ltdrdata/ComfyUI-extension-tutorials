# Pictures of named-weight lines: krea2

Krea 2 Turbo (fp8), character LoRA zy_Kerrigan_K2 (Kerrigan of StarCraft). Seed 123, 8 steps, euler simple, cfg 1, 1024x1024. One run each. Only `block_vector` changes.

- Every line against its own `populated_vector` given back as `block_vector`: same pixels in **5 of 9**.
- Different pictures among the 9 lines: **8**.
- Whole LoRA against LoRA off: mean difference of a pixel value 28.79 (0 to 255).
- The sampler ran for every picture (none came from the cache): **True**.
- The first picture after the model was loaded against the same line run again: same pixels **False**, mean difference of a pixel value 4.97. It is not among the 9 lines.

- The node bypassed (LoRA not applied) against `%default=0`: same pixels **True**, mean difference of a pixel value 0.00. Whole LoRA against the node bypassed: 28.79.

- Positive prompt: zy_kerrigan, a woman standing on a pier at dusk, a lighthouse and fishing boats behind, upper body, looking at the viewer
- Negative prompt: (the positive prompt, zeroed)

![sheet](sheet.jpg)

| what | block_vector | populated_vector | same pixels as its vector | diff from LoRA off | diff from whole LoRA |
| --- | --- | --- | --- | --- | --- |
| whole LoRA | `%default=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | False | 28.79 | 0.00 |
| LoRA off | `%default=0` | `0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 0.00 | 28.79 |
| front half of the model | `%default=0, base=1, all1of2=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | False | 23.23 | 26.87 |
| back half of the model | `%default=0, base=1, all2of2=1` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 24.36 | 23.82 |
| the preset ALL-BACK-HALF | `ALL-BACK-HALF` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 24.36 | 23.82 |
| weaker toward the end | `%all=~[1,0.5,0]` | `1,1,1,1,1,1,1,1,1,1,1,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0,0,0,0,0,0,0,0,0` | False | 23.79 | 27.28 |
| first third | `%default=0, base=1, single1of3=1` | `1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | False | 25.72 | 27.82 |
| middle third | `%default=0, base=1, all2of3=1` | `1,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0` | True | 21.59 | 23.36 |
| feed-forward off | `%all.ff=0` | `1,1 1 1 1 1 0 0 0,1 1 1 1 1 0 0 0,1 1 1 1 1 0 0 0,1 1 1 1 1 0 0 0,1 1 1 1 1 0 0 0,1 1 1 1 1 0 0 0,1 1 1 1 1 0 0 0,1 1 1 1 1 0 0 0,1 1 1 1 1 0 0 0,1 1 ...` | True | 22.06 | 24.61 |
