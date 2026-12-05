# Pictures of named-weight lines: klein4b

FLUX.2 Klein 4B (GGUF Q4_K_M), character LoRA Neytiri-merge01 (Neytiri of Avatar). Seed 123, 4 steps, euler, Flux2Scheduler, cfg 1, 1024x1024. One run each. Only `block_vector` changes.

- Every line against its own `populated_vector` given back as `block_vector`: same pixels in **11 of 11**.
- Different pictures among the 11 lines: **10**.
- Whole LoRA against LoRA off: mean difference of a pixel value 28.76 (0 to 255).
- The sampler ran for every picture (none came from the cache): **True**.
- The first picture after the model was loaded against the same line run again: same pixels **True**, mean difference of a pixel value 0.00. It is not among the 11 lines.

- The node bypassed (LoRA not applied) against `%default=0`: same pixels **True**, mean difference of a pixel value 0.00. Whole LoRA against the node bypassed: 28.76.

- Positive prompt: NEYTIRI, a woman standing on a pier at dusk, a lighthouse and fishing boats behind, upper body, looking at the viewer
- Negative prompt: (the positive prompt, zeroed)

![sheet](sheet.jpg)

| what | block_vector | populated_vector | same pixels as its vector | diff from LoRA off | diff from whole LoRA |
| --- | --- | --- | --- | --- | --- |
| whole LoRA | `%default=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 28.76 | 0.00 |
| LoRA off | `%default=0` | `0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 0.00 | 28.76 |
| front half of the model | `%default=0, base=1, all1of2=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0` | True | 29.31 | 6.80 |
| back half of the model | `%default=0, base=1, all2of2=1` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1` | True | 6.35 | 26.52 |
| the preset ALL-BACK-HALF | `ALL-BACK-HALF` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1` | True | 6.35 | 26.52 |
| weaker toward the end | `%all=~[1,0.5,0]` | `1,1,1,1,1,1,1,1,1,1,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0,0,0,0,0,0,0,0` | True | 27.34 | 7.68 |
| two-stream blocks only | `%default=0, base=1, double=1` | `1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 23.38 | 15.29 |
| one-stream blocks only: the preset SINGLE-ALL | `SINGLE-ALL` | `1,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 11.31 | 25.14 |
| text side of the two-stream blocks off | `%double.text=0` | `1,1 1 1 1 0 0 0 0,1 1 1 1 0 0 0 0,1 1 1 1 0 0 0 0,1 1 1 1 0 0 0 0,1 1 1 1 0 0 0 0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 13.43 | 25.67 |
| image side of the two-stream blocks off | `%double.image=0` | `1,0 0 0 0 1 1 1 1,0 0 0 0 1 1 1 1,0 0 0 0 1 1 1 1,0 0 0 0 1 1 1 1,0 0 0 0 1 1 1 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 29.18 | 5.11 |
| first third of the two-stream blocks | `%default=0, base=1, double1of3=1` | `1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 12.93 | 22.04 |
