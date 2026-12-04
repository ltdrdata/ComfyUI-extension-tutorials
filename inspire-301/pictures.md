# Pictures of sub-block weights

epiCRealism, `SD1.5/cloth/EuropeanStyleDress.safetensors`, seed 123, 30 steps, dpmpp_2m_sde karras, 560x864, one run each. Only `block_vector` changes, and its base entry is always 1.
`diff` is the mean difference of a pixel value (0 to 255) from the picture with the base only.

- The same vector run twice, with the models unloaded in between: same pixels **True**, and the sampler ran again **True**.
- Whole LoRA against base only: diff 69.71.
- Block with the largest effect alone: **IN8**, diff 69.82. All blocks: IN1 55.12, IN2 37.73, IN4 37.96, IN5 35.98, IN7 48.96, IN8 69.82, MID1 49.22, OUT3 49.93, OUT4 46.63, OUT5 43.18, OUT6 35.03, OUT7 39.11, OUT8 41.28, OUT9 34.75, OUT10 34.08, OUT11 39.13.
- The 12 sub-blocks of IN8, each alone at 1: 12 different pictures of 12, none equal to the base-only picture: **True**.
- First 6 sub-blocks against last 6: different pictures **True**, diff from base only 59.33 and 62.86.

| sub-block of IN8 alone | diff from base only | diff from IN8 alone |
| --- | --- | --- |
| 1 | 36.42 | 69.90 |
| 2 | 34.96 | 74.10 |
| 3 | 37.51 | 74.48 |
| 4 | 24.13 | 69.31 |
| 5 | 34.15 | 73.34 |
| 6 | 36.65 | 68.59 |
| 7 | 44.24 | 64.93 |
| 8 | 40.63 | 70.47 |
| 9 | 34.12 | 72.88 |
| 10 | 34.42 | 72.71 |
| 11 | 31.58 | 72.29 |
| 12 | 38.89 | 68.39 |

| claim | entry of IN8 | other entry | same pixels | `populated_vector` of the first | given back as `block_vector`: same pixels |
| --- | --- | --- | --- | --- | --- |
| one value is every sub-block | `0.5` | `0.5 0.5 0.5 0.5 0.5 0.5 0.5 0.5 0.5 0.5 0.5 0.5` | **True** | `0.5` | **True** |
| the last value holds for the rest | `0 1` | `0 1 1 1 1 1 1 1 1 1 1 1` | **True** | `0 1 1 1 1 1 1 1 1 1 1 1` | **True** |
| values past the last sub-block are not used | `0.2 0.25 0.3 0.35 0.4 0.45 0.5 0.55 0...` | `0.2 0.25 0.3 0.35 0.4 0.45 0.5 0.55 0.6 0.65 0.7 0.75` | **True** | `0.2 0.25 0.3 0.35 0.4 0.45 0.5 0.55 0.6 0.65 0.7 0.75` | **True** |
| all sub-blocks at 1 is the block at 1 | `1 1 1 1 1 1 1 1 1 1 1 1` | `1` | **True** | `1` | **True** |

Sheets: `sheet-blocks.jpg`, `sheet-sub-blocks.jpg`, `sheet-same-pictures.jpg`. Every picture is in `pictures/`, and `pictures.json` has its vector, its `populated_vector` and the hash of its pixels.
