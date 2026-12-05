# Pictures of named-weight lines: hidreamo1

HiDream-O1 Image (fp8 checkpoint), character LoRA SamusAran_HiDreamO1_c1-st2000 (Samus Aran). Seed 123, 40 steps, dpmpp_2m_sde_gpu normal, cfg 5, noise scale 8, 1024x1024. One run each. Only `block_vector` changes.

- Every line against its own `populated_vector` given back as `block_vector`: same pixels in **9 of 9**.
- Different pictures among the 9 lines: **8**.
- Whole LoRA against LoRA off: mean difference of a pixel value 59.91 (0 to 255).
- The sampler ran for every picture (none came from the cache): **True**.
- The first picture after the model was loaded against the same line run again: same pixels **True**, mean difference of a pixel value 0.00. It is not among the 9 lines.

- The node bypassed (LoRA not applied) against `%default=0`: same pixels **True**, mean difference of a pixel value 0.00. Whole LoRA against the node bypassed: 59.91.

- Positive prompt: s4mus, a woman standing on a pier at dusk, a lighthouse and fishing boats behind, upper body, looking at the viewer
- Negative prompt: 

![sheet](sheet.jpg)

| what | block_vector | populated_vector | same pixels as its vector | diff from LoRA off | diff from whole LoRA |
| --- | --- | --- | --- | --- | --- |
| whole LoRA | `%default=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 59.91 | 0.00 |
| LoRA off | `%default=0` | `0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 0.00 | 59.91 |
| front half of the model | `%default=0, base=1, all1of2=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 41.11 | 55.56 |
| back half of the model | `%default=0, base=1, all2of2=1` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 52.21 | 57.03 |
| the preset ALL-BACK-HALF | `ALL-BACK-HALF` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 52.21 | 57.03 |
| weaker toward the end | `%all=~[1,0.5,0]` | `1,1,1,1,1,1,1,1,1,1,1,1,1,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0,0,0,0,0,0,0,0,0,0,0,0` | True | 41.89 | 56.31 |
| first third | `%default=0, base=1, single1of3=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 40.29 | 56.58 |
| middle third | `%default=0, base=1, all2of3=1` | `1,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0` | True | 37.14 | 59.50 |
| feed-forward off | `%all.ff=0` | `1,1 1 1 1 0 0 0,1 1 1 1 0 0 0,1 1 1 1 0 0 0,1 1 1 1 0 0 0,1 1 1 1 0 0 0,1 1 1 1 0 0 0,1 1 1 1 0 0 0,1 1 1 1 0 0 0,1 1 1 1 0 0 0,1 1 1 1 0 0 0,1 1 1 1 ...` | True | 36.82 | 57.43 |
