# Evidence for the named weights of LoRA Block Weight (ComfyUI-Inspire-Pack)

| file | what it shows |
| --- | --- |
| [measured.md](measured.md) | The roles the pack reads on each base model, every line against a second reading of the grammar (`oracle.py`, `differential.py`), and the lines on real weights (`real_weights.py`). |
| [pictures.md](pictures.md) | 267 lines on 29 model families of pictures and 1 of sound, each against its own `populated_vector`, with a picture of the model without the LoRA. A folder for each family holds its sheet, its table and `record.json`. `pictures.py` made them. |
| `manifest.tsv`, `more*.tsv`, `fetch.sh` | The files fetched from Hugging Face for this, with size and sha256. |
| `civitai-characters.tsv`, `fetch_civitai.sh` | The character LoRAs fetched from Civitai, with the id of the version, size and sha256. |
| `civitai-measure.tsv`, `fetch_civitai_to.sh` | The LoRAs fetched from Civitai for the models that had no real LoRA file in the measurements, with the id of the version, size and sha256. The two files of YuE2 are `yue2_1980s_eurodisco_*.safetensors` of `jamespetts/yue2-1980s-eurodisco-lora` on Hugging Face. |

ComfyUI 0.46.0. Structure and weights on the CPU, pictures on an RTX 4080.
