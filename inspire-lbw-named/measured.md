# Named weights of LoRA Block Weight on real models

ComfyUI 0.46.0, CPU. Each base model is built from its real file: a safetensors file is opened, of a GGUF file the header gives the structure. `common.py` lists the files, `manifest.tsv` the ones fetched for this.

## The roles of the stacks

The body of each model as the pack reads it, against a reading by hand (`common.py`): the same stacks, roles and block counts on **44 of 44** models.

| model | class in ComfyUI | body as the pack reads it: stack, role, blocks |
| --- | --- | --- |
| SD1.5 | BaseModel | `input_blocks` in 12, `middle_block` mid 3, `output_blocks` out 12 |
| SD2.1 | BaseModel | `input_blocks` in 12, `middle_block` mid 3, `output_blocks` out 12 |
| SDXL | SDXL | `input_blocks` in 9, `middle_block` mid 3, `output_blocks` out 9 |
| SSD-1B | SDXL | `input_blocks` in 9, `middle_block` mid 1, `output_blocks` out 9 |
| Stable Cascade C | StableCascade_C | `down_blocks` in 2, `up_blocks` out 2 |
| SVD | SVD_img2vid | `input_blocks` in 12, `middle_block` mid 3, `output_blocks` out 12 |
| SD3 medium | SD3 | `joint_blocks` double 24 |
| SD3.5 large (GGUF) | SD3 | `joint_blocks` double 38 |
| AuraFlow | AuraFlow | `double_layers` double 4, `single_layers` single 32 |
| FLUX.1 | Flux | `double_blocks` double 19, `single_blocks` single 38 |
| FLUX.2 dev (GGUF) | Flux2 | `double_blocks` double 8, `single_blocks` single 48 |
| FLUX.2 Klein 9B (GGUF) | Flux2 | `double_blocks` double 8, `single_blocks` single 24 |
| FLUX.2 Klein 4B (GGUF) | Flux2 | `double_blocks` double 5, `single_blocks` single 20 |
| FLUX.3 Klein | Flux3 | `single_blocks` single 28 |
| Chroma (GGUF) | Chroma | `double_blocks` double 19, `single_blocks` single 38 |
| HiDream | HiDream | `double_stream_blocks` double 16, `single_stream_blocks` single 32 |
| Hunyuan Video | HunyuanVideo | `double_blocks` double 20, `single_blocks` single 40 |
| Cosmos 1.0 | CosmosVideo | blocks.block0.blocks to blocks.block27.blocks: 28 stacks, all single, 84 blocks |
| Qwen-Image | QwenImage | `transformer_blocks` double 60 |
| Qwen-Image-Edit 2511 (GGUF) | QwenImage | `transformer_blocks` double 60 |
| Lumina 2 | Lumina2 | `layers` single 26 |
| Z-Image | Lumina2 | `layers` single 30 |
| LTXV | LTXV | `transformer_blocks` single 28 |
| Mochi | GenmoMochi | `blocks` double 48 |
| OmniGen2 | Omnigen2 | `layers` single 32 |
| Wan 2.1 T2V 1.3B (GGUF) | WAN21 | `blocks` single 30 |
| PixArt-Sigma | PixArt | `blocks` single 28 |
| ACE-Step 1.5 | ACEStep15 | `decoder.layers` single 32 |
| YuE2 | YuE2 | `model.layers` single 28 |
| Wan 2.2 TI2V-5B (GGUF) | WAN22 | `blocks` single 30 |
| Qwen-Image 2.1 (GGUF) | QwenImage21 | `transformer_blocks` single 32 |
| Anima | Anima | `blocks` single 28 |
| Krea 2 (GGUF) | Krea2 | `blocks` single 28 |
| Boogu (GGUF) | Boogu | `double_stream_layers` double 8, `single_stream_layers` single 32 |
| Ideogram 4.0 (GGUF) | Ideogram4 | `layers` single 34 |
| MOSS Image (GGUF) | MOSSImage | `layers` single 42 |
| HiDream-O1 (GGUF) | HiDreamO1 | `language_model.layers` single 36 |
| MageFlow | MageFlow | `transformer_blocks` double 12 |
| Lens (GGUF) | Lens | `transformer_blocks` double 48 |
| LTX-2.3 (GGUF) | LTXAV | `transformer_blocks` single 48 |
| MiniMax H3 (GGUF) | MiniMaxH3 | `blocks` single 50 |
| HunyuanDiT | HunyuanDiT | `blocks` single 40 |
| Wan 2.1 T2V 14B (GGUF) | WAN21 | `blocks` single 40 |
| ERNIE Image (GGUF) | ErnieImage | `layers` single 36 |

## Every line against a second reading of the grammar

`differential.py` gives each LoRA 58 lines, one at a time, and compares the value `load_lbw` gave each weight with the value `oracle.py` expects. `oracle.py` shares no code with the pack; it comes from the prototype the grammar was proposed with. LoRAs with the same blocks are tried twice at most. Of a LoRA from Civitai only the names and shapes of its weights are used: the values of a LoRA do not change its block weights.

| model | LoRAs tried: real files / Civitai headers | lines | lines with a weight that differs | lines that stopped | blocks and sub-blocks in the order of the model |
| --- | --- | --- | --- | --- | --- |
| SD1.5 | 10 / 1 | 638 | 0 | 0 | 11 of 11 |
| SD2.1 | 0 / 4 | 232 | 0 | 0 | 4 of 4 |
| SDXL | 13 / 4 | 986 | 0 | 0 | 17 of 17 |
| SSD-1B | 1 / 0 | 58 | 0 | 0 | 1 of 1 |
| Stable Cascade C | 0 / 4 | 232 | 0 | 0 | 4 of 4 |
| SD3 medium | 1 / 0 | 58 | 0 | 0 | 1 of 1 |
| FLUX.1 | 14 / 6 | 1160 | 0 | 0 | 20 of 20 |
| FLUX.2 dev (GGUF) | 0 / 3 | 174 | 0 | 0 | 3 of 3 |
| FLUX.2 Klein 9B (GGUF) | 0 / 4 | 232 | 0 | 0 | 4 of 4 |
| FLUX.2 Klein 4B (GGUF) | 1 / 1 | 116 | 0 | 0 | 2 of 2 |
| FLUX.3 Klein | 0 / 3 | 174 | 0 | 0 | 3 of 3 |
| Chroma (GGUF) | 1 / 2 | 174 | 0 | 0 | 3 of 3 |
| HiDream | 0 / 2 | 116 | 0 | 0 | 2 of 2 |
| Hunyuan Video | 0 / 3 | 174 | 0 | 0 | 3 of 3 |
| Qwen-Image | 2 / 3 | 290 | 0 | 0 | 5 of 5 |
| Lumina 2 | 0 / 4 | 232 | 0 | 0 | 4 of 4 |
| Z-Image | 2 / 3 | 290 | 0 | 0 | 5 of 5 |
| LTXV | 0 / 2 | 116 | 0 | 0 | 2 of 2 |
| Mochi | 0 / 1 | 58 | 0 | 0 | 1 of 1 |
| Wan 2.1 T2V 1.3B (GGUF) | 0 / 2 | 116 | 0 | 0 | 2 of 2 |
| ACE-Step 1.5 | 0 / 3 | 174 | 0 | 0 | 3 of 3 |
| Wan 2.2 TI2V-5B (GGUF) | 1 / 1 | 116 | 0 | 0 | 2 of 2 |
| Qwen-Image 2.1 (GGUF) | 1 / 2 | 174 | 0 | 0 | 3 of 3 |
| Anima | 1 / 6 | 406 | 0 | 0 | 7 of 7 |
| Krea 2 (GGUF) | 1 / 7 | 464 | 0 | 0 | 8 of 8 |
| Boogu (GGUF) | 1 / 2 | 174 | 0 | 0 | 3 of 3 |
| Ideogram 4.0 (GGUF) | 1 / 2 | 174 | 0 | 0 | 3 of 3 |
| MOSS Image (GGUF) | 1 / 5 | 348 | 0 | 0 | 6 of 6 |
| HiDream-O1 (GGUF) | 1 / 3 | 232 | 0 | 0 | 4 of 4 |
| MageFlow | 1 / 2 | 174 | 0 | 0 | 3 of 3 |
| Lens (GGUF) | 0 / 1 | 58 | 0 | 0 | 1 of 1 |
| LTX-2.3 (GGUF) | 1 / 5 | 348 | 0 | 0 | 6 of 6 |
| MiniMax H3 (GGUF) | 1 / 7 | 464 | 0 | 0 | 8 of 8 |
| HunyuanDiT | 0 / 1 | 58 | 0 | 0 | 1 of 1 |
| Wan 2.1 T2V 14B (GGUF) | 1 / 1 | 116 | 0 | 0 | 2 of 2 |
| ERNIE Image (GGUF) | 1 / 3 | 232 | 0 | 0 | 4 of 4 |
| **all** | 161 | 9338 | **0** | **0** | |

3,130,376 weight values were compared. The models without a row have no LoRA in this survey; their roles are in the table above.

### The lines

`<vector>` is a vector made for each LoRA with 1, 0.5, 0 and 0.25 in turn. The last lines are ones that do not fit: they must warn and not stop.

| line | times tried | times every weight had the expected value |
| --- | --- | --- |
| `%default=0.5, base=1` | 161 | 161 |
| `%default=0, base=1, all2of2=1` | 161 | 161 |
| `%all1of3=1, all2of3=0.6, all3of3=0.2` | 161 | 161 |
| `%all=~[1,0.6,0.2]` | 161 | 161 |
| `%default=0, base=1, double=1` | 161 | 161 |
| `%single=0.5` | 161 | 161 |
| `%layer=0.5` | 161 | 161 |
| `%default=0, base=1, double1of3=1` | 161 | 161 |
| `%all4of4=0.5` | 161 | 161 |
| `%default=0, base=1, in=1` | 161 | 161 |
| `%out=0.3, mid=0.6` | 161 | 161 |
| `%all2-3of4=0.25` | 161 | 161 |
| `%default=0, base=1, IN7-8=1, MID=1, OUT3-5=1` | 161 | 161 |
| `%DOUBLE0-6=0.2, SINGLE12=0.4` | 161 | 161 |
| `%SINGLE20=0.1` | 161 | 161 |
| `%LAYER3-5=0.3` | 161 | 161 |
| `%IN04=0.3, MID1=0.2` | 161 | 161 |
| `%default=0, OUT=1` | 161 | 161 |
| `%in2=0.5, out1-3=0.2` | 161 | 161 |
| `%all3=0.3` | 161 | 161 |
| `%double2-4=0.1` | 161 | 161 |
| `%single1=0, layer2=0.5` | 161 | 161 |
| `%double.text=0` | 161 | 161 |
| `%double.image=0.3` | 161 | 161 |
| `%all.cross=0.5` | 161 | 161 |
| `%all.self=0.2, all.ff=0.7` | 161 | 161 |
| `%default=0.7, base=1, IN8.attn2.to_v=1.5` | 161 | 161 |
| `%all.to_q=0.1` | 161 | 161 |
| `%all3of3.cross=0.5` | 161 | 161 |
| `%default=0, base=1, all3of3=1, all3of3.cross=0.5` | 161 | 161 |
| `%single.linear1=0.3, double.img_attn=0.6` | 161 | 161 |
| `%in=[0.2,0.4,0.6,0.8,1,1]` | 161 | 161 |
| `%all=[0 0.2 0.5 1]` | 161 | 161 |
| `%default=0.7, base=1, IN8=[0 0.2 0.3 0.4 0.5 0.6 0.8 1 1.1 1.2 0.9 0.1]` | 161 | 161 |
| `%all=[0.1,0.2,0.3]` | 161 | 161 |
| `%double=[1 0, 0 1]` | 161 | 161 |
| `%all.cross=[1 0.5 0.2 0]` | 161 | 161 |
| `%single=~[1,0.5,0]` | 161 | 161 |
| `%OUT3-8=~[1,0]` | 161 | 161 |
| `%all2of2=~[0.2,0.8]` | 161 | 161 |
| `%double=~[0 1,1 0]` | 161 | 161 |
| `%all=~[1,0.6,0.2], IN8=0, SINGLE5=0.9` | 161 | 161 |
| `%SD-OUTALL, MID=0.5` | 161 | 161 |
| `%ALL-BACK-HALF, all.cross=0.5` | 161 | 161 |
| `%DOUBLE-ALL, double.text=0` | 161 | 161 |
| `%default=0.3, SDXL-OUTALL, base=0.5` | 161 | 161 |
| `%mid=-1, in=A, out=0.5` | 161 | 161 |
| `%bogus=1, in=0.5` | 161 | 161 |
| `%IN99=0.5, double9of3=1` | 161 | 161 |
| `%all=[0.5` | 161 | 161 |
| `%default=0.2, base=0.9, default=0.4` | 161 | 161 |
| `<vector>` | 161 | 161 |
| `1,0.5` | 161 | 161 |
| `0.5` | 161 | 161 |
| `ALL-BACK-HALF` | 161 | 161 |
| `DOUBLE-ALL` | 161 | 161 |
| `MINE:%default=0.5, base=1` | 161 | 161 |
| `MINE:<vector>` | 161 | 161 |

### What one line becomes on each model

`populated_vector` of the first LoRA tried on each model.

`%default=0, base=1, all2of2=1`

```
SD1.5                        1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1
SDXL                         1,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1
FLUX.1                       1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
FLUX.2 Klein 4B (GGUF)       1,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1
SD3 medium                   1,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1
Qwen-Image                   1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Qwen-Image 2.1 (GGUF)        1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Wan 2.1 T2V 14B (GGUF)       1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Krea 2 (GGUF)                1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Z-Image                      1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
```

`%all=~[1,0.6,0.2]`

```
SD1.5                        1,1,1,1,1,1,1,0.6,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2
SDXL                         1,1,1,1,1,1,1,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.2,0.2,0.2,0.2,0.2,0.2,0.2
FLUX.1                       1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2
FLUX.2 Klein 4B (GGUF)       1,1,1,1,1,1,1,1,1,1,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2
SD3 medium                   1,1,1,1,1,1,1,1,1,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2
Qwen-Image                   1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2
Qwen-Image 2.1 (GGUF)        1,1,1,1,1,1,1,1,1,1,1,1,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2
Wan 2.1 T2V 14B (GGUF)       1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2
Krea 2 (GGUF)                1,1,1,1,1,1,1,1,1,1,1,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2
Z-Image                      1,1,1,1,1,1,1,1,1,1,1,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.6,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2,0.2
```

`%default=0, base=1, double=1`

```
SD1.5                        1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
SDXL                         1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
FLUX.1                       1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
FLUX.2 Klein 4B (GGUF)       1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
SD3 medium                   1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Qwen-Image                   1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Qwen-Image 2.1 (GGUF)        1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
Wan 2.1 T2V 14B (GGUF)       1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
Krea 2 (GGUF)                1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
Z-Image                      1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
```

`%single=0.5`

```
SD1.5                        1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
SDXL                         1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
FLUX.1                       1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5
FLUX.2 Klein 4B (GGUF)       1,1,1,1,1,1,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5
SD3 medium                   1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Qwen-Image                   1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Qwen-Image 2.1 (GGUF)        1,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5
Wan 2.1 T2V 14B (GGUF)       1,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5
Krea 2 (GGUF)                1,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5
Z-Image                      1,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5
```

`%default=0, base=1, double1of3=1`

```
SD1.5                        1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
SDXL                         1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
FLUX.1                       1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
FLUX.2 Klein 4B (GGUF)       1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
SD3 medium                   1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
Qwen-Image                   1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
Qwen-Image 2.1 (GGUF)        1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
Wan 2.1 T2V 14B (GGUF)       1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
Krea 2 (GGUF)                1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
Z-Image                      1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
```

`%default=0, base=1, IN7-8=1, MID=1, OUT3-5=1`

```
SD1.5                        1,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,0
SDXL                         1,0,0,0,0,0,0,1,1,1,1,1,0,0,0,1,1,1,0,0,0
FLUX.1                       1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
FLUX.2 Klein 4B (GGUF)       1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
SD3 medium                   1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
Qwen-Image                   1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
Qwen-Image 2.1 (GGUF)        1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
Wan 2.1 T2V 14B (GGUF)       1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
Krea 2 (GGUF)                1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
Z-Image                      1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0
```

`%DOUBLE0-6=0.2, SINGLE12=0.4`

```
SD1.5                        1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
SDXL                         1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
FLUX.1                       1,0.2,0.2,0.2,0.2,0.2,0.2,0.2,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0.4,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
FLUX.2 Klein 4B (GGUF)       1,0.2,0.2,0.2,0.2,0.2,1,1,1,1,1,1,1,1,1,1,1,1,0.4,1,1,1,1,1,1,1
SD3 medium                   1,0.2,0.2,0.2,0.2,0.2,0.2,0.2,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Qwen-Image                   1,0.2,0.2,0.2,0.2,0.2,0.2,0.2,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Qwen-Image 2.1 (GGUF)        1,1,1,1,1,1,1,1,1,1,1,1,1,0.4,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Wan 2.1 T2V 14B (GGUF)       1,1,1,1,1,1,1,1,1,1,1,1,1,0.4,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Krea 2 (GGUF)                1,1,1,1,1,1,1,1,1,1,1,1,1,0.4,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Z-Image                      1,1,1,1,1,1,1,1,1,1,1,1,1,0.4,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
```

`%double.text=0`

```
SD1.5                        1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
SDXL                         1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
FLUX.1                       1,1 1 1 1 1 1 1 0 0 0 0 0 0 0,1 1 1 1 1 1 1 0 0 0 0 0 0 0,1 1 1 1 1 1 1 0 0 0 0 0 0 0,1 1 1 1 1 1 1 0 0 0 0 0 0 0,1 1 1 1 1 1 1 0 0 0 0 0 0 0,1 1 1 1 1 1 1 0 0 0 0 0 0 0,1 1 1 1 1 1 1 0 0 0 0 0 0 0,1 1 1 1 1 1 1 0 0 0 0 0 0 0,1 1 1 1 1 1 1 0 0 0 0 0 0 0,1 1 1 1 1 1 1 0 0 0 0 0 0 0,1 1 1 1 1 1 1 0 0 0 0 0 0 0,1 1 1 1 1 1 1 0 0 0 0 0 0 0,1 1 1 1 1 1 1 0 0 0 0 0 0 0,1 1 1 1 1 1 1 0 0 0 0 0 0 0,1 1 1 ...
FLUX.2 Klein 4B (GGUF)       1,1 1 1 1 0 0 0 0,1 1 1 1 0 0 0 0,1 1 1 1 0 0 0 0,1 1 1 1 0 0 0 0,1 1 1 1 0 0 0 0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
SD3 medium                   1,0 0 0 0 0 0 0 1 1 1 1 1 1 1,0 0 0 0 0 0 0 1 1 1 1 1 1 1,0 0 0 0 0 0 0 1 1 1 1 1 1 1,0 0 0 0 0 0 0 1 1 1 1 1 1 1,0 0 0 0 0 0 0 1 1 1 1 1 1 1,0 0 0 0 0 0 0 1 1 1 1 1 1 1,0 0 0 0 0 0 0 1 1 1 1 1 1 1,0 0 0 0 0 0 0 1 1 1 1 1 1 1,0 0 0 0 0 0 0 1 1 1 1 1 1 1,0 0 0 0 0 0 0 1 1 1 1 1 1 1,0 0 0 0 0 0 0 1 1 1 1 1 1 1,0 0 0 0 0 0 0 1 1 1 1 1 1 1,0 0 0 0 0 0 0 1 1 1 1 1 1 1,0 0 0 0 0 0 0 1 1 1 1 1 1 1,0 0 0 ...
Qwen-Image                   1,1 1 0 0 1 1 1 0 0 0 1 0,1 1 0 0 1 1 1 0 0 0 1 0,1 1 0 0 1 1 1 0 0 0 1 0,1 1 0 0 1 1 1 0 0 0 1 0,1 1 0 0 1 1 1 0 0 0 1 0,1 1 0 0 1 1 1 0 0 0 1 0,1 1 0 0 1 1 1 0 0 0 1 0,1 1 0 0 1 1 1 0 0 0 1 0,1 1 0 0 1 1 1 0 0 0 1 0,1 1 0 0 1 1 1 0 0 0 1 0,1 1 0 0 1 1 1 0 0 0 1 0,1 1 0 0 1 1 1 0 0 0 1 0,1 1 0 0 1 1 1 0 0 0 1 0,1 1 0 0 1 1 1 0 0 0 1 0,1 1 0 0 1 1 1 0 0 0 1 0,1 1 0 0 1 1 1 0 0 0 1 0,1 1 0 0 1 1 1 ...
Qwen-Image 2.1 (GGUF)        1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Wan 2.1 T2V 14B (GGUF)       1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Krea 2 (GGUF)                1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Z-Image                      1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
```

`%all.cross=0.5`

```
SD1.5                        1,1 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1,1 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1,1 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1,1 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1,1 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1,1 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1,1 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1,1 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1,1 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1,1 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1,1 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1,1 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1,1 1 1 1 1 1 1 ...
SDXL                         1,1,1,1,1 1 1 1 1 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1,1 1 1 1 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1,1,1 1 1 1 1 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1 1 1 1 1 1 0.5 0.5 0.5 0.5 1 1 1 1 1 1 0.5 0.5 0....
FLUX.1                       1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
FLUX.2 Klein 4B (GGUF)       1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
SD3 medium                   1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Qwen-Image                   1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Qwen-Image 2.1 (GGUF)        1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Wan 2.1 T2V 14B (GGUF)       1,1 1 1 1 0.5 0.5 0.5 0.5 1 1,1 1 1 1 0.5 0.5 0.5 0.5 1 1,1 1 1 1 0.5 0.5 0.5 0.5 1 1,1 1 1 1 0.5 0.5 0.5 0.5 1 1,1 1 1 1 0.5 0.5 0.5 0.5 1 1,1 1 1 1 0.5 0.5 0.5 0.5 1 1,1 1 1 1 0.5 0.5 0.5 0.5 1 1,1 1 1 1 0.5 0.5 0.5 0.5 1 1,1 1 1 1 0.5 0.5 0.5 0.5 1 1,1 1 1 1 0.5 0.5 0.5 0.5 1 1,1 1 1 1 0.5 0.5 0.5 0.5 1 1,1 1 1 1 0.5 0.5 0.5 0.5 1 1,1 1 1 1 0.5 0.5 0.5 0.5 1 1,1 1 1 1 0.5 0.5 0.5 0.5 1 1,1 1 1 ...
Krea 2 (GGUF)                1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Z-Image                      1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
```

`%SD-OUTALL, MID=0.5`

```
SD1.5                        1,0,0,0,0,0,0,0.5,1,1,1,1,1,1,1,1,1
SDXL                         1,0,0,0,0,0,0,0,1,0.5,0.5,0.5,1,1,1,1,1,1,1,1,1
FLUX.1                       1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
FLUX.2 Klein 4B (GGUF)       1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
SD3 medium                   1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Qwen-Image                   1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Qwen-Image 2.1 (GGUF)        1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Wan 2.1 T2V 14B (GGUF)       1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Krea 2 (GGUF)                1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
Z-Image                      1,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1
```

## The lines on real weights

`real_weights.py`: for each base model with a real LoRA file, LoRA Loader (Block Weight) patches a ModelPatcher of the model with each of six lines. Four weights of each block, a different four from block to block, are read from the model file, dequantized, and patched by ComfyUI's `calculate_weight` with the patches the node left. `share = <patched - base, full - base> / <full - base, full - base>`, where `full` is the weight with the whole LoRA from ComfyUI's own loader. A cell is the largest gap between the share and the value `oracle.py` expects, and the number of weights measured. ⚠ marks a line that does not fit that LoRA: the node warned and the values are the expected ones.

| model (file) | LoRA | blocks / weights / sampled | base weights read as | line 1 | line 2 | line 3 | line 4 | line 5 | line 6 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SD1.5 (`v1-5-pruned-emaonly-fp16.safetensors`) | a LoRA of this machine | 16 / 192 / 64 | float16 64 | 0.0000 (64) | 0.0000 (64) | 0.0000 (64) | 0.0000 (64) ⚠ | 0.0000 (64) | 0.0000 (64) ⚠ |
| SDXL (`sd_xl_base_1.0.safetensors`) | a LoRA of this machine | 20 / 788 / 70 | float16 70 | 0.0000 (63) | 0.0000 (63) | 0.0000 (63) ⚠ | 0.0000 (63) ⚠ | 0.0000 (63) | 0.0000 (63) ⚠ |
| SSD-1B (`SSD-1B.safetensors`) | a LoRA of this machine | 18 / 423 / 63 | float16 63 | 0.0000 (63) | 0.0000 (63) | 0.0000 (63) ⚠ | 0.0000 (63) ⚠ | 0.0000 (63) | 0.0000 (63) ⚠ |
| SD3 medium (`sd3_medium.safetensors`) | a LoRA of this machine | 24 / 333 / 96 | float16 74 | 0.0000 (96) | 0.0000 (96) | 0.0000 (96) | 0.0000 (96) | 0.0000 (96) ⚠ | 0.0000 (96) ⚠ |
| FLUX.1 (`flux1-dev-fp8.safetensors`) | a LoRA of this machine | 57 / 494 / 228 | float8_e4m3fn 136 | 0.0000 (228) | 0.0000 (228) | 0.0000 (228) | 0.0000 (228) | 0.0000 (228) ⚠ | 0.0000 (228) ⚠ |
| FLUX.2 Klein 4B (GGUF) (`flux-2-klein-4b-Q4_K_M.gguf`) | `pixelart_lora.safetensors` | 25 / 80 / 60 | GGUF Q5_K 19, GGUF Q4_K 41 | 0.0000 (60) | 0.0000 (60) | 0.0000 (60) ⚠ | 0.0000 (60) | 0.0000 (60) ⚠ | 0.0000 (60) ⚠ |
| Chroma (GGUF) (`Chroma1-HD-Q4_K_M.gguf`) | `Chroma1-HD_r64.safetensors` | 57 / 228 / 152 | GGUF Q5_K 19, GGUF Q4_K 133 | 0.0000 (152) | 0.0000 (152) | 0.0000 (152) | 0.0000 (152) | 0.0000 (152) ⚠ | 0.0000 (152) ⚠ |
| Qwen-Image (`qwen_image_2512_fp8_e4m3fn.safetensors`) | a LoRA of this machine | 60 / 720 / 240 | float8_e4m3fn 240 | 0.0000 (239) | 0.0000 (239) | 0.0000 (239) | 0.0000 (239) | 0.0000 (239) ⚠ | 0.0000 (239) ⚠ |
| Z-Image (`z_image_turbo_int8_convrot.safetensors`) | a LoRA of this machine | 30 / 240 / 120 | comfy_quant, dequantized 96 | 0.0000 (120) | 0.0000 (120) | 0.0000 (120) | 0.0000 (120) ⚠ | 0.0000 (120) ⚠ | 0.0000 (120) ⚠ |
| Wan 2.1 T2V 14B (GGUF) (`wan2.1-t2v-14b-Q4_K_M.gguf`) | `anime-style-lora-m1-wan2.1-t2v-14b.safetensors` | 40 / 400 / 160 | GGUF Q4_K 112, GGUF Q6_K 48 | 0.0000 (160) | 0.0000 (160) | 0.0000 (160) | 0.0000 (160) ⚠ | 0.0000 (160) | 0.0000 (160) ⚠ |
| Wan 2.2 TI2V-5B (GGUF) (`Wan2.2-TI2V-5B-Q4_K_M.gguf`) | `HSTcolorWan225b_000000600.safetensors` | 30 / 300 / 120 | GGUF Q4_K 84, GGUF Q6_K 36 | 0.0000 (120) | 0.0000 (120) | 0.0000 (120) | 0.0000 (120) ⚠ | 0.0000 (120) | 0.0000 (120) ⚠ |
| LTX-2.3 (GGUF) (`ltx-2.3-22b-dev-Q3_K_S.gguf`) | `3DREAL-light.safetensors` | 48 / 480 / 192 | GGUF Q4_K 16, GGUF Q3_K 176 | 0.0000 (192) | 0.0000 (192) | 0.0000 (192) | 0.0000 (192) ⚠ | 0.0000 (192) | 0.0000 (192) ⚠ |
| Anima (`anima-base-v1.0.safetensors`) | `anima_turboV10_extracted_lora_rank_016-fp16.safetensors` | 28 / 448 / 112 | bfloat16 112 | 0.0000 (112) | 0.0000 (112) | 0.0000 (112) | 0.0000 (112) ⚠ | 0.0000 (112) | 0.0000 (112) ⚠ |
| Krea 2 (GGUF) (`Krea-2-Turbo-Q4_K_M.gguf`) | `krea2_softwatercolor.safetensors` | 28 / 224 / 112 | GGUF Q4_K 112 | 0.0000 (112) | 0.0000 (112) | 0.0000 (112) | 0.0000 (112) ⚠ | 0.0000 (112) ⚠ | 0.0000 (112) ⚠ |
| MiniMax H3 (GGUF) (`minimax_h3_fl2va_pruned-Q3_K.gguf`) | `h3-realism-people-t2v-i2v-r2v.safetensors` | 50 / 100 / 100 | GGUF Q3_K 100 | 0.0000 (100) | 0.0000 (100) | 0.0000 (100) ⚠ | 0.0000 (100) ⚠ | 0.0000 (100) ⚠ | 0.0000 (100) ⚠ |
| Boogu (GGUF) (`boogu-turbo-dit-Q4_0.gguf`) | `boogu_image_turbo_lora_rank_128_bf16.safetensors` | 40 / 840 / 160 | GGUF F32 66, GGUF Q4_0 94 | 0.0000 (160) | 0.0000 (160) | 0.0000 (160) | 0.0000 (160) | 0.0000 (160) ⚠ | 0.0000 (160) ⚠ |
| Ideogram 4.0 (GGUF) (`ideogram4-Q4_0.gguf`) | `ideogram_4_unconditional_lora_r16.safetensors` | 34 / 204 / 136 | GGUF Q4_0 136 | 0.0000 (136) | 0.0000 (136) | 0.0000 (136) | 0.0000 (136) ⚠ | 0.0000 (136) ⚠ | 0.0000 (136) ⚠ |
| MOSS Image (GGUF) (`MOSS-Image-SFT-Q4_K_M.gguf`) | `moss_image_edit_lora_rank_64_bf16.safetensors` | 42 / 252 / 168 | GGUF Q4_K 147, GGUF Q6_K 21 | 0.0000 (168) | 0.0000 (168) | 0.0000 (168) | 0.0000 (168) ⚠ | 0.0000 (168) ⚠ | 0.0000 (168) ⚠ |
| MageFlow (`mage_flow_int8_convrot.safetensors`) | `mage-flow-turbo-4-steps.safetensors` | 12 / 380 / 48 | float32 27, comfy_quant, dequantized 21 | 0.0000 (43) | 0.0000 (43) | 0.0000 (43) | 0.0000 (43) | 0.0000 (43) ⚠ | 0.0000 (43) ⚠ |
| Qwen-Image 2.1 (GGUF) (`qwen-image-2.1-Q4_K_M.gguf`) | `p_q_image_2.1_8_steps_v0.1_comfyui_bf16.safetensors` | 32 / 224 / 128 | GGUF Q5_K 14, GGUF Q4_K 100 | 0.0000 (128) | 0.0000 (128) | 0.0000 (128) | 0.0000 (128) ⚠ | 0.0000 (128) ⚠ | 0.0000 (128) ⚠ |
| ERNIE Image (GGUF) (`ernie-image-turbo-Q4_K_M.gguf`) | `studio_ghibli_style_lora.safetensors` | 36 / 252 / 144 | GGUF Q5_K 14, GGUF Q6_K 21, GGUF Q4_K 109 | 0.0000 (144) | 0.0000 (144) | 0.0000 (144) | 0.0000 (144) ⚠ | 0.0000 (144) ⚠ | 0.0000 (144) ⚠ |
| HiDream-O1 (GGUF) (`hidream_o1_image_q5_0_akv.gguf`) | `ClearAnime_HiDreamO1_c1-st6000.safetensors` | 36 / 252 / 144 | GGUF Q6_K 144 | 0.0000 (144) | 0.0000 (144) | 0.0000 (144) | 0.0000 (144) ⚠ | 0.0000 (144) ⚠ | 0.0000 (144) ⚠ |

Largest gap: **0.0000** over 16,824 measured values, on 22 base models. The patch of a LoRA is added to the weight, so a right strength gives a gap of 0. The same lines on the branch below this one, which does not read them, give gaps of 1.0, 0.8 and 0.5 on SD3.

The lines:

1. `%default=0, base=1, all2of2=1`
2. `%all=~[1,0.6,0.2]`
3. `%default=0.7, base=0.4, all1of3=[0.2 0.5 1]`
4. `%double.text=0, double.image=0.5`
5. `%all.cross=0.25, all.self=0.75`
6. `%default=0.5, base=1, DOUBLE0-3=0.9, SINGLE0-3=0.1, IN4-8=0.9, OUT0-3=0.1`
