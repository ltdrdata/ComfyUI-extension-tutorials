# Pictures of named-weight lines: auraflow

AuraFlow v0.3, style LoRA auraflow-v0.3-pvc-style (PVC figure). Seed 123, 25 steps, euler normal, cfg 3.5, shift 1.73, 1024x1024. One run each. Only `block_vector` changes.

- Every line against its own `populated_vector` given back as `block_vector`: same pixels in **11 of 11**.
- Different pictures among the 11 lines: **10**.
- Whole LoRA against LoRA off: mean difference of a pixel value 45.53 (0 to 255).
- The sampler ran for every picture (none came from the cache): **True**.
- The first picture after the model was loaded against the same line run again: same pixels **True**, mean difference of a pixel value 0.00. It is not among the 11 lines.

- The node bypassed (LoRA not applied) against `%default=0`: same pixels **True**, mean difference of a pixel value 0.00. Whole LoRA against the node bypassed: 45.53.

- Positive prompt: pvc figure, a close-up of the face of a girl standing on a pier at dusk, a lighthouse and fishing boats behind, looking at the viewer
- Negative prompt: worst quality, blurry

![sheet](sheet.jpg)

| what | block_vector | populated_vector | same pixels as its vector | diff from LoRA off | diff from whole LoRA |
| --- | --- | --- | --- | --- | --- |
| whole LoRA | `%default=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 45.53 | 0.00 |
| LoRA off | `%default=0` | `0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 0.00 | 45.53 |
| front half of the model | `%default=0, base=1, all1of2=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 36.41 | 21.69 |
| back half of the model | `%default=0, base=1, all2of2=1` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 16.20 | 38.44 |
| the preset ALL-BACK-HALF | `ALL-BACK-HALF` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 16.20 | 38.44 |
| weaker toward the end | `%all=~[1,0.5,0]` | `1,1,1,1,1,1,1,1,1,1,1,1,1,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0,0,0,0,0,0,0,0,0,0,0,0` | True | 30.80 | 27.64 |
| two-stream blocks only | `%default=0, base=1, double=1` | `1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 17.00 | 41.34 |
| one-stream blocks only: the preset SINGLE-ALL | `SINGLE-ALL` | `1,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 35.90 | 22.21 |
| text side of the two-stream blocks off | `%double.text=0` | `1,0 1 0 0 0 0 1 1 1 1,0 1 0 0 0 0 1 1 1 1,0 1 0 0 0 0 1 1 1 1,0 1 0 0 0 0 1 1 1 1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 38.68 | 19.83 |
| image side of the two-stream blocks off | `%double.image=0` | `1,1 0 1 1 1 1 0 0 0 0,1 0 1 1 1 1 0 0 0 0,1 0 1 1 1 1 0 0 0 0,1 0 1 1 1 1 0 0 0 0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 43.31 | 12.92 |
| first third of the two-stream blocks | `%default=0, base=1, double1of3=1` | `1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 12.30 | 44.69 |
