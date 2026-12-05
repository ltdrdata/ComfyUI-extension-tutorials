# Pictures of named-weight lines: sd15

V07_v07 (SD1.5), character LoRA aliceInWonderlandDisney_v10 (Alice of Alice in Wonderland): 16 blocks (IN1 2 4 5 7 8, MID1, OUT3..11), 12 weights each. Seed 123, 30 steps, dpmpp_2m_sde karras, 560x864. One run each. Only `block_vector` changes.

- Every line against its own `populated_vector` given back as `block_vector`: same pixels in **12 of 12**.
- Different pictures among the 12 lines: **11**.
- Whole LoRA against LoRA off: mean difference of a pixel value 92.11 (0 to 255).
- The sampler ran for every picture (none came from the cache): **True**.
- The first picture after the model was loaded against the same line run again: same pixels **True**, mean difference of a pixel value 0.00. It is not among the 12 lines.

- The node bypassed (LoRA not applied) against `%default=0, base=1`: same pixels **False**, mean difference of a pixel value 65.21. Whole LoRA against the node bypassed: 96.84.

- Positive prompt: (best quality:1.2), 1girl, solo, standing in a street market, looking at viewer, upper body
- Negative prompt: (worst quality:1.4), (nsfw, nude, topless:1.4), cleavage, closeup

![sheet](sheet.jpg)

| what | block_vector | populated_vector | same pixels as its vector | diff from LoRA off | diff from whole LoRA |
| --- | --- | --- | --- | --- | --- |
| whole LoRA | `%default=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 92.11 | 0.00 |
| blocks off, text encoder on | `%default=0, base=1` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 0.00 | 92.11 |
| back half of the model | `%default=0, base=1, all2of2=1` | `1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1` | True | 95.82 | 79.12 |
| the preset SD-OUTALL (same blocks) | `SD-OUTALL` | `1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1` | True | 95.82 | 79.12 |
| deep blocks by ID | `%default=0, base=1, IN7-8=1, MID=1, OUT3-5=1` | `1,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,0` | True | 87.24 | 59.11 |
| weaker toward the end | `%all=~[1,0.6,0.2]` | `1,1,1,1,1,1,1,0.6,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2` | True | 92.76 | 79.80 |
| cross attention off | `%all.cross=0` | `1,1 1 1 1 1 1 1 0 0 0 0 1,1 1 1 1 1 1 1 0 0 0 0 1,1 1 1 1 1 1 1 0 0 0 0 1,1 1 1 1 1 1 1 0 0 0 0 1,1 1 1 1 1 1 1 0 0 0 0 1,1 1 1 1 1 1 1 0 0 0 0 1,1 1 ...` | True | 88.22 | 61.22 |
| self attention off | `%all.self=0` | `1,1 0 0 0 0 1 1 1 1 1 1 1,1 0 0 0 0 1 1 1 1 1 1 1,1 0 0 0 0 1 1 1 1 1 1 1,1 0 0 0 0 1 1 1 1 1 1 1,1 0 0 0 0 1 1 1 1 1 1 1,1 0 0 0 0 1 1 1 1 1 1 1,1 0 ...` | True | 92.76 | 77.56 |
| cross attention of the deep OUT blocks only | `%default=0, base=1, OUT3-5.cross=1` | `1,0,0,0,0,0,0,0,0 0 0 0 0 0 0 1 1 1 1 0,0 0 0 0 0 0 0 1 1 1 1 0,0 0 0 0 0 0 0 1 1 1 1 0,0,0,0,0,0,0` | True | 33.45 | 94.12 |
| one block, sub-block by sub-block | `%default=0.7, base=1, IN8=[0 0 0 0 0 0 0 1 1 1 1 0]` | `1,0.7,0.7,0.7,0.7,0.7,0 0 0 0 0 0 0 1 1 1 1 0,0.7,0.7,0.7,0.7,0.7,0.7,0.7,0.7,0.7,0.7` | True | 88.39 | 64.12 |
| a preset, then MID halved | `%SD-OUTALL, MID=0.5` | `1,0,0,0,0,0,0,0.5,1,1,1,1,1,1,1,1,1` | True | 92.65 | 81.20 |
| one weight alone | `%default=0, base=1, OUT4.attn2.to_v=1` | `1,0,0,0,0,0,0,0,0,0 0 0 0 0 0 0 0 0 1 0 0,0,0,0,0,0,0,0` | True | 11.72 | 92.55 |
