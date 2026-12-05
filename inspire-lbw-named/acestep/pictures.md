# Sounds of named-weight lines: acestep

ACE-Step 1.5 XL SFT, a model of sound, style LoRA ACE-step_1.5_XL_Ph0NK (phonk music). 20 seconds. Seed 123, 50 steps, euler simple, cfg 7, shift 3. The picture of a sound is its spectrogram, low notes at the bottom, with the hash of its samples in the last rows: two pictures are the same exactly when the sounds are. One run each. Only `block_vector` changes.

This model run twice with the same weights does not give the same samples to the last bit: the node bypassed and the line `%default=0`, which leave the same model, differ by 0.00115. So sounds are compared by the level of their difference over the level of the sound (RMS over RMS): 0 for the same samples, about 1.4 for two unrelated sounds.

- Every line against its own `populated_vector` given back as `block_vector`: the same sound (below 0.01) in **10 of 10**, the largest difference 0.00152.
- Two lines with different vectors: the smallest difference **0.88272**.
- Whole LoRA against the node bypassed (LoRA not applied): 1.34204.
- The first sound after the model was loaded against the same line run again: 0.00121.
- The sampler ran for every sound (none came from the cache): **True**.

- Positive prompt (tags): instrumental, drums, bass, synthesizer
- Negative prompt: (the positive prompt, zeroed)

The sheet shows the spectrogram of each line, and below it the difference from the spectrogram of LoRA off. The sounds are in `sound/`.

![sheet](sheet.jpg)

| what | block_vector | populated_vector | difference from its vector | difference from LoRA off | difference from whole LoRA |
| --- | --- | --- | --- | --- | --- |
| whole LoRA | `%default=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | 0.00121 | 1.34204 | 0.00000 |
| LoRA off | `%default=0` | `0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | 0.00113 | 0.00000 | 1.34201 |
| front half of the model | `%default=0, base=1, all1of2=1` | `1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0` | 0.00152 | 1.28785 | 1.14238 |
| back half of the model | `%default=0, base=1, all2of2=1` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | 0.00108 | 1.15176 | 1.28671 |
| the preset ALL-BACK-HALF | `ALL-BACK-HALF` | `1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1` | 0.00108 | 1.15176 | 1.28671 |
| weaker toward the end | `%all=~[1,0.5,0]` | `1,1,1,1,1,1,1,1,1,1,1,1,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0.5,0,0,0,0,0,0,0,0,0,0` | 0.00079 | 1.28514 | 1.21531 |
| middle third | `%default=0, base=1, all2of3=1` | `1,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0` | 0.00083 | 1.14013 | 1.14780 |
| cross attention off | `%all.cross=0` | `1,1 1 1 1 0 0 0 0 1 1 1,1 1 1 1 0 0 0 0 1 1 1,1 1 1 1 0 0 0 0 1 1 1,1 1 1 1 0 0 0 0 1 1 1,1 1 1 1 0 0 0 0 1 1 1,1 1 1 1 0 0 0 0 1 1 1,1 1 1 1 0 0 0 0 ...` | 0.00090 | 1.30881 | 1.03272 |
| self attention off | `%all.self=0` | `1,0 0 0 0 1 1 1 1 1 1 1,0 0 0 0 1 1 1 1 1 1 1,0 0 0 0 1 1 1 1 1 1 1,0 0 0 0 1 1 1 1 1 1 1,0 0 0 0 1 1 1 1 1 1 1,0 0 0 0 1 1 1 1 1 1 1,0 0 0 0 1 1 1 1 ...` | 0.00140 | 1.34570 | 1.07646 |
| feed-forward off | `%all.ff=0` | `1,1 1 1 1 1 1 1 1 0 0 0,1 1 1 1 1 1 1 1 0 0 0,1 1 1 1 1 1 1 1 0 0 0,1 1 1 1 1 1 1 1 0 0 0,1 1 1 1 1 1 1 1 0 0 0,1 1 1 1 1 1 1 1 0 0 0,1 1 1 1 1 1 1 1 ...` | 0.00100 | 0.88274 | 1.31279 |
