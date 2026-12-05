# Pictures of named-weight lines: sdxl

SDXL base 1.0, character LoRA DQSage (the Sage of Dragon Quest III). Seed 123, 25 steps, dpmpp_2m karras, cfg 7, 1024x1024. One run each. Only `block_vector` changes.

- Every line against its own `populated_vector` given back as `block_vector`: same pixels in **11 of 11**.
- Different pictures among the 11 lines: **9**.
- Whole LoRA against LoRA off: mean difference of a pixel value 42.69 (0 to 255).
- The sampler ran for every picture (none came from the cache): **True**.
- The first picture after the model was loaded against the same line run again: same pixels **True**, mean difference of a pixel value 0.00. It is not among the 11 lines.

- The node bypassed (LoRA not applied) against `%default=0, base=1`: same pixels **False**, mean difference of a pixel value 25.44. Whole LoRA against the node bypassed: 45.83.

- Positive prompt: dqsage, a woman standing on a city street at dusk, looking at the viewer, upper body
- Negative prompt: worst quality, blurry, nsfw

![sheet](sheet.jpg)

| what | block_vector | populated_vector | same pixels as its vector | diff from LoRA off | diff from whole LoRA |
| --- | --- | --- | --- | --- | --- |
| whole LoRA | `%default=1` | `1,1,1,1,1,1,1,1,1,1,1,1` | True | 42.69 | 0.00 |
| blocks off, text encoder on | `%default=0, base=1` | `1,0,0,0,0,0,0,0,0,0,0,0` | True | 0.00 | 42.69 |
| front half of the model | `%default=0, base=1, all1of2=1` | `1,1,1,1,1,1,0,0,0,0,0,0` | True | 29.80 | 35.96 |
| back half of the model | `%default=0, base=1, all2of2=1` | `1,0,0,0,0,0,1,1,1,1,1,1` | True | 29.86 | 31.97 |
| the preset ALL-BACK-HALF | `ALL-BACK-HALF` | `1,0,0,0,0,0,1,1,1,1,1,1` | True | 29.86 | 31.97 |
| weaker toward the end | `%all=~[1,0.5,0]` | `1,1,1,0.5,0.5,0.5,0.5,0.5,0,0,0,0` | True | 34.41 | 31.13 |
| IN blocks only: the preset IN-ALL | `IN-ALL` | `1,1,1,1,1,0,0,0,0,0,0,0` | True | 29.49 | 36.97 |
| OUT blocks only | `%default=0, base=1, out=1` | `1,0,0,0,0,0,1,1,1,1,1,1` | True | 29.86 | 31.97 |
| MID halved | `%mid=0.5` | `1,1,1,1,1,0.5,1,1,1,1,1,1` | True | 41.99 | 9.87 |
| cross attention off | `%all.cross=0` | `1,1 1 1 1 1 1 1 0 0 0 0 1 1 1 1 1 1 0 0 0 0 1,1 1 1 1 1 1 1 0 0 0 0 1 1 1 1 1 1 0 0 0 0 1,1 1 1 1 1 1 1 0 0 0 0 1 1 1 1 1 1 0 0 0 0 1 1 1 1 1 1 0 0 0 ...` | True | 39.55 | 22.26 |
| self attention off | `%all.self=0` | `1,1 0 0 0 0 1 1 1 1 1 1 0 0 0 0 1 1 1 1 1 1 1,1 0 0 0 0 1 1 1 1 1 1 0 0 0 0 1 1 1 1 1 1 1,1 0 0 0 0 1 1 1 1 1 1 0 0 0 0 1 1 1 1 1 1 0 0 0 0 1 1 1 1 1 ...` | True | 40.28 | 13.64 |
