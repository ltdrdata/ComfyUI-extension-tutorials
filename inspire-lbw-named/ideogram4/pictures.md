# Pictures of named-weight lines: ideogram4

Ideogram 4.0 (fp8, with its unconditional model), character LoRA 4rtcl0wn_id4 (Art the Clown). Seed 123, 20 steps, euler, Ideogram4Scheduler mu 0 std 1.75 (the preset Default of its template), cfg 7 with cfg 3 from 70%, 1024x1024. The prompt is a caption in JSON, as the model is trained. One run each. Only `block_vector` changes.

- Every line against its own `populated_vector` given back as `block_vector`: same pixels in **9 of 9**.
- Different pictures among the 9 lines: **8**.
- Whole LoRA against LoRA off: mean difference of a pixel value 64.70 (0 to 255).
- The sampler ran for every picture (none came from the cache): **True**.
- The first picture after the model was loaded against the same line run again: same pixels **True**, mean difference of a pixel value 0.00. It is not among the 9 lines.

- The node bypassed (LoRA not applied) against `%default=0`: same pixels **True**, mean difference of a pixel value 0.00. Whole LoRA against the node bypassed: 64.70.

- Positive prompt: {"aspect_ratio":"1:1","high_level_description":"A photograph of a clown standing on a pier at dusk, a lighthouse and fishing boats behind.","compositional_deconstruction":{"background":"A harbor at dusk with a lighthouse and fishing boats behind the pier.","elements":[{"type":"obj","bbox":[150,250,1000,750],"desc":"A clown standing on the pier, looking at the camera."}]}}
- Negative prompt: (the positive prompt, zeroed)

![sheet](sheet.jpg)

| what | block_vector | populated_vector | same pixels as its vector | diff from LoRA off | diff from whole LoRA |
| --- | --- | --- | --- | --- | --- |
| whole LoRA | `%default=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 64.70 | 0.00 |
| LoRA off | `%default=0` | `0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 0.00 | 64.70 |
| front half of the model | `%default=0, base=1, all1of2=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 26.77 | 58.97 |
| back half of the model | `%default=0, base=1, all2of2=1` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 59.60 | 18.05 |
| the preset ALL-BACK-HALF | `ALL-BACK-HALF` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | True | 59.60 | 18.05 |
| weaker toward the end | `%all=~[1,0.5,0]` | `1,1,1,1,1,1,1,1,1,1,1,1,1,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0,0,0,0,0,0,0,0,0,0,0` | True | 32.05 | 59.99 |
| first third | `%default=0, base=1, single1of3=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | True | 29.72 | 71.61 |
| middle third | `%default=0, base=1, all2of3=1` | `1,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0` | True | 31.38 | 54.40 |
| feed-forward off | `%all.ff=0` | `1,1 1 0 0 0 1,1 1 0 0 0 1,1 1 0 0 0 1,1 1 0 0 0 1,1 1 0 0 0 1,1 1 0 0 0 1,1 1 0 0 0 1,1 1 0 0 0 1,1 1 0 0 0 1,1 1 0 0 0 1,1 1 0 0 0 1,1 1 0 0 0 1,1 1 ...` | True | 44.93 | 33.10 |
