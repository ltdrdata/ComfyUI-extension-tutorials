# Pictures of named-weight lines: zimage

Z-Image turbo (GGUF Q5_K_M), character LoRA MistyPokemon_ZIT (Misty of Pokemon). Seed 123, 8 steps, res_multistep simple, cfg 1, shift 3, 1024x1024. One run each. Only `block_vector` changes.

- Every line against its own `populated_vector` given back as `block_vector`: same pixels in **9 of 9**.
- Different pictures among the 9 lines: **8**.
- Whole LoRA against LoRA off: mean difference of a pixel value 60.44 (0 to 255).
- The sampler ran for every picture (none came from the cache): **True**.
- The first picture after the model was loaded against the same line run again: same pixels **True**, mean difference of a pixel value 0.00. It is not among the 9 lines.

- The node bypassed (LoRA not applied) against `%default=0`: same pixels **True**, mean difference of a pixel value 0.00. Whole LoRA against the node bypassed: 60.44.

- Positive prompt: Misty, a girl standing on a pier at dusk, a lighthouse and fishing boats behind, upper body, looking at the viewer
- Negative prompt: (the positive prompt, zeroed)

![sheet](sheet.jpg)

| what | block_vector | populated_vector | same pixels as its vector | diff from LoRA off | diff from whole LoRA |
| --- | --- | --- | --- | --- | --- |
| whole LoRA | `%default=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 60.44 | 0.00 |
| LoRA off | `%default=0` | `0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 0.00 | 60.44 |
| front half of the model | `%default=0, base=1, all1of2=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 30.65 | 65.11 |
| back half of the model | `%default=0, base=1, all2of2=1` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 53.01 | 32.27 |
| the preset ALL-BACK-HALF | `ALL-BACK-HALF` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 53.01 | 32.27 |
| weaker toward the end | `%all=~[1,0.5,0]` | `1,1,1,1,1,1,1,1,1,1,1,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0,0,0,0,0,0,0,0,0,0` | True | 25.27 | 57.98 |
| first third | `%default=0, base=1, single1of3=1` | `1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 16.76 | 63.11 |
| middle third | `%default=0, base=1, all2of3=1` | `1,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0` | True | 25.38 | 48.76 |
| feed-forward off | `%all.ff=0` | `1,1 1 1 1 0 0 0 1,1 1 1 1 0 0 0 1,1 1 1 1 0 0 0 1,1 1 1 1 0 0 0 1,1 1 1 1 0 0 0 1,1 1 1 1 0 0 0 1,1 1 1 1 0 0 0 1,1 1 1 1 0 0 0 1,1 1 1 1 0 0 0 1,1 1 ...` | True | 40.07 | 39.40 |
