# Pictures of named-weight lines: ssd1b

SSD-1B, character LoRA 2b_nier_automata (2B of NieR: Automata, an SDXL LoRA) after pytorch_lora_weights. Seed 123, 6 steps, lcm sgm_uniform, cfg 1, 1024x1024. One run each. Only `block_vector` changes.

- Every line against its own `populated_vector` given back as `block_vector`: same pixels in **11 of 11**.
- Different pictures among the 11 lines: **7**.
- Whole LoRA against LoRA off: mean difference of a pixel value 24.95 (0 to 255).
- The sampler ran for every picture (none came from the cache): **True**.
- The first picture after the model was loaded against the same line run again: same pixels **False**, mean difference of a pixel value 0.58. It is not among the 11 lines.

- The node bypassed (LoRA not applied) against `%default=0, base=1`: same pixels **False**, mean difference of a pixel value 21.00. Whole LoRA against the node bypassed: 30.82.

- Positive prompt: 2b, a woman standing on a pier at dusk, a lighthouse and fishing boats behind, upper body, looking at the viewer
- Negative prompt: worst quality, blurry

![sheet](sheet.jpg)

| what | block_vector | populated_vector | same pixels as its vector | diff from LoRA off | diff from whole LoRA |
| --- | --- | --- | --- | --- | --- |
| whole LoRA | `%default=1` | `1,1,1,1,1,1,1,1,1,1,1` | True | 24.95 | 0.00 |
| blocks off, text encoder on | `%default=0, base=1` | `1,0,0,0,0,0,0,0,0,0,0` | True | 0.00 | 24.95 |
| front half of the model | `%default=0, base=1, all1of2=1` | `1,1,1,1,1,0,0,0,0,0,0` | True | 17.81 | 17.30 |
| back half of the model | `%default=0, base=1, all2of2=1` | `1,0,0,0,0,1,1,1,1,1,1` | True | 18.14 | 17.68 |
| the preset ALL-BACK-HALF | `ALL-BACK-HALF` | `1,0,0,0,0,1,1,1,1,1,1` | True | 18.14 | 17.68 |
| weaker toward the end | `%all=~[1,0.5,0]` | `1,1,1,0.5,0.5,0.5,0.5,0.5,0,0,0` | True | 15.98 | 17.47 |
| IN blocks only: the preset IN-ALL | `IN-ALL` | `1,1,1,1,1,0,0,0,0,0,0` | True | 17.81 | 17.30 |
| OUT blocks only | `%default=0, base=1, out=1` | `1,0,0,0,0,1,1,1,1,1,1` | True | 18.14 | 17.68 |
| MID halved | `%mid=0.5` | `1,1,1,1,1,1,1,1,1,1,1` | True | 24.95 | 0.00 |
| cross attention off | `%all.cross=0` | `1,1 1 1 1 1 1 1 0 0 0 0 1 1 1 1 1 1 0 0 0 0 1,1 1 1 1 1 1 1 0 0 0 0 1 1 1 1 1 1 0 0 0 0 1,1 1 1 1 1 1 1 0 0 0 0 1 1 1 1 1 1 0 0 0 0 1 1 1 1 1 1 0 0 0 ...` | True | 24.70 | 8.85 |
| self attention off | `%all.self=0` | `1,1 0 0 0 0 1 1 1 1 1 1 0 0 0 0 1 1 1 1 1 1 1,1 0 0 0 0 1 1 1 1 1 1 0 0 0 0 1 1 1 1 1 1 1,1 0 0 0 0 1 1 1 1 1 1 0 0 0 0 1 1 1 1 1 1 0 0 0 0 1 1 1 1 1 ...` | True | 20.32 | 14.96 |
