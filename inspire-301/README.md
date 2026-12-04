# Evidence for ltdrdata/ComfyUI-Inspire-Pack#301

Sub-block values of `block_vector` in the weights of a real model, in pictures, and in `populated_vector`.

| file | what it shows |
| --- | --- |
| [weights.md](weights.md) | The weights of SD1.5 after the LoRA, sub-block by sub-block, on four ways of applying: the loader, Make + Apply, the hook, a saved file. `measure_weights.py` made it. |
| [pictures.md](pictures.md) | 39 sampled pictures: each block alone, each of the 12 sub-blocks of `IN8` alone, and pairs of entries that must give the same pixels. `proof_pictures.py` made them on a ComfyUI server, `proof_sheets.py` laid them out. |
| [sheet-sub-blocks.jpg](sheet-sub-blocks.jpg) | The 12 sub-blocks of `IN8`, each alone. |
| [sheet-same-pictures.jpg](sheet-same-pictures.jpg) | Entries that weight the sub-blocks the same way, side by side. |
| [sheet-blocks.jpg](sheet-blocks.jpg) | Each of the 16 blocks alone. |
| [models.md](models.md) | `populated_vector` against the applied ratios on 254 LoRAs of five model families. `measure_models.py` and `summarize.py` made it. |

ComfyUI 0.46.0. Weights on the CPU, pictures on an RTX 4080.
