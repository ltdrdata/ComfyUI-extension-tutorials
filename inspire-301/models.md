# populated_vector against what load_lbw applies, on 254 LoRAs

`measure_models.py` runs `load_lbw` on every LoRA of one machine with vectors made for the blocks of that LoRA, and builds the expected string from the ratio each weight got. CPU, one run for each vector. `main` is `74cd563`.

| family | LoRAs | block layouts | sub-blocks in a block | vectors with sub-block values that show what was applied: `main` | this branch | vectors without, same string on both |
| --- | --- | --- | --- | --- | --- | --- |
| SD1.5 | 81 | 5 | 1 to 17 | 87 of 646 | 646 of 646 | 162 of 162 |
| SDXL | 117 | 7 | 1 to 107 | 138 of 835 | 835 of 835 | 234 of 234 |
| FLUX.1 | 53 | 7 | 1 to 14 | 52 of 402 | 402 of 402 | 106 of 106 |
| Z-Image | 2 | 1 | 8 | 2 of 16 | 16 of 16 | 4 of 4 |
| SD3 | 1 | no blocks | | | | 2 of 2 |

- The vectors `main` gets right give all sub-blocks of the block one value, or weight a block with one sub-block.
- SD1.5, SDXL and SD3 were loaded whole. FLUX.1 and Z-Image were built without their weights, with CLIP-L as the text encoder. No key of a LoRA was left unloaded.
- One SDXL file with a broken header is left out.
