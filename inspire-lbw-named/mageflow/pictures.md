# Pictures of named-weight lines: mageflow

MageFlow (int8), character LoRA theWeevilMageFlow4B_v1 (The Weevil) after mage-flow-turbo-4-steps. Seed 123, 4 steps, euler simple, cfg 1, 1024x1024. One run each. Only `block_vector` changes.

- Every line against its own `populated_vector` given back as `block_vector`: same pixels in **10 of 10**.
- Different pictures among the 10 lines: **9**.
- Whole LoRA against LoRA off: mean difference of a pixel value 44.09 (0 to 255).
- The sampler ran for every picture (none came from the cache): **True**.
- The first picture after the model was loaded against the same line run again: same pixels **True**, mean difference of a pixel value 0.00. It is not among the 10 lines.

- The node bypassed (LoRA not applied) against `%default=0`: same pixels **True**, mean difference of a pixel value 0.00. Whole LoRA against the node bypassed: 44.09.

- Positive prompt: W33vil, a person standing on a pier at dusk, a lighthouse and fishing boats behind, upper body, looking at the viewer
- Negative prompt: 

![sheet](sheet.jpg)

| what | block_vector | populated_vector | same pixels as its vector | diff from LoRA off | diff from whole LoRA |
| --- | --- | --- | --- | --- | --- |
| whole LoRA | `%default=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 44.09 | 0.00 |
| LoRA off | `%default=0` | `0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 0.00 | 44.09 |
| front half of the model | `%default=0, base=1, all1of2=1` | `1,1,1,1,1,1,1,0,0,0,0,0,0` | True | 34.08 | 21.28 |
| back half of the model | `%default=0, base=1, all2of2=1` | `1,0,0,0,0,0,0,1,1,1,1,1,1` | True | 18.84 | 33.12 |
| the preset ALL-BACK-HALF | `ALL-BACK-HALF` | `1,0,0,0,0,0,0,1,1,1,1,1,1` | True | 18.84 | 33.12 |
| weaker toward the end | `%all=~[1,0.5,0]` | `1,1,1,1,1,0.5,0.5,0.5,0.5,0,0,0,0` | True | 37.64 | 17.97 |
| first third | `%default=0, base=1, double1of3=1` | `1,1,1,1,1,0,0,0,0,0,0,0,0` | True | 36.61 | 23.50 |
| last third | `%default=0, base=1, double3of3=1` | `1,0,0,0,0,0,0,0,0,1,1,1,1` | True | 13.18 | 38.78 |
| text side off | `%double.text=0` | `1,1 1 1 0 0 0 1 1 1 0 0 0 1 0,1 1 1 0 0 0 1 1 1 0 0 0 1 0,1 1 1 0 0 0 1 1 1 0 0 0 1 0,1 1 1 0 0 0 1 1 1 0 0 0 1 0,1 1 1 0 0 0 1 1 1 0 0 0 1 0,1 1 1 0 ...` | True | 14.03 | 39.09 |
| image side off | `%double.image=0` | `1,0 0 0 1 1 1 0 0 0 1 1 1 0 1,0 0 0 1 1 1 0 0 0 1 1 1 0 1,0 0 0 1 1 1 0 0 0 1 1 1 0 1,0 0 0 1 1 1 0 0 0 1 1 1 0 1,0 0 0 1 1 1 0 0 0 1 1 1 0 1,0 0 0 1 ...` | True | 39.45 | 15.48 |
