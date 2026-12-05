# Pictures of named-weight lines: qwen

Qwen-Image 2512 (GGUF Q3_K_M), character LoRA elsa_v1 (Elsa of Frozen) after Qwen-Image-Lightning-4steps-V1.0. Seed 123, 4 steps, euler simple, cfg 1, shift 3.1, 1024x1024. One run each. Only `block_vector` changes.

- Every line against its own `populated_vector` given back as `block_vector`: same pixels in **10 of 10**.
- Different pictures among the 10 lines: **9**.
- Whole LoRA against LoRA off: mean difference of a pixel value 45.34 (0 to 255).
- The sampler ran for every picture (none came from the cache): **True**.
- The first picture after the model was loaded against the same line run again: same pixels **True**, mean difference of a pixel value 0.00. It is not among the 10 lines.

- The node bypassed (LoRA not applied) against `%default=0`: same pixels **True**, mean difference of a pixel value 0.00. Whole LoRA against the node bypassed: 45.34.

- Positive prompt: a woman standing on a pier at dusk, a lighthouse and fishing boats behind, upper body, looking at the viewer
- Negative prompt: (the positive prompt, zeroed)

![sheet](sheet.jpg)

| what | block_vector | populated_vector | same pixels as its vector | diff from LoRA off | diff from whole LoRA |
| --- | --- | --- | --- | --- | --- |
| whole LoRA | `%default=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 45.34 | 0.00 |
| LoRA off | `%default=0` | `0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 0.00 | 45.34 |
| front half of the model | `%default=0, base=1, all1of2=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 26.04 | 46.14 |
| back half of the model | `%default=0, base=1, all2of2=1` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 43.84 | 28.90 |
| the preset ALL-BACK-HALF | `ALL-BACK-HALF` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 43.84 | 28.90 |
| weaker toward the end | `%all=~[1,0.5,0]` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0,0,0,0,0,0,0,0,0,0,0,0,0,0,...` | True | 32.93 | 40.90 |
| first third | `%default=0, base=1, double1of3=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 16.30 | 45.11 |
| last third | `%default=0, base=1, double3of3=1` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 27.57 | 38.62 |
| text side off | `%double.text=0` | `1,1 1 1 0 0 0 1 1 1 0 0 0 1 0,1 1 1 0 0 0 1 1 1 0 0 0 1 0,1 1 1 0 0 0 1 1 1 0 0 0 1 0,1 1 1 0 0 0 1 1 1 0 0 0 1 0,1 1 1 0 0 0 1 1 1 0 0 0 1 0,1 1 1 0 ...` | True | 38.67 | 30.00 |
| image side off | `%double.image=0` | `1,0 0 0 1 1 1 0 0 0 1 1 1 0 1,0 0 0 1 1 1 0 0 0 1 1 1 0 1,0 0 0 1 1 1 0 0 0 1 1 1 0 1,0 0 0 1 1 1 0 0 0 1 1 1 0 1,0 0 0 1 1 1 0 0 0 1 1 1 0 1,0 0 0 1 ...` | True | 26.27 | 39.77 |
