"""Writes manifest.tsv: the files to fetch from Hugging Face for the LBW measurement, with size and sha256 from the hub.

    python -I make_manifest.py
"""
import json
import urllib.parse
import urllib.request
from pathlib import Path

# (family, kind, repo, path in the repo, folder under ComfyUI/models)
WANTED = [
    ("FLUX.2 Klein 4B", "model", "unsloth/FLUX.2-klein-4B-GGUF", "flux-2-klein-4b-Q4_K_M.gguf", "diffusion_models/FLUX2-Klein-4B"),
    ("FLUX.2 Klein 4B", "lora", "adirik/pixel-art-lora-flux.2-klein-4B", "pixelart_lora.safetensors", "loras/FLUX2-Klein-4B"),
    ("Lens", "model", "vantagewithai/Lens-Turbo-GGUF-ComfyUI", "lens_turbo-Q4_K_M.gguf", "diffusion_models/Lens"),
    ("MOSS Image", "model", "unsloth/MOSS-Image-SFT-GGUF", "MOSS-Image-SFT-Q4_K_M.gguf", "diffusion_models/MOSS-Image"),
    ("MOSS Image", "lora", "Comfy-Org/MOSS-Image", "loras/moss_image_edit_lora_rank_64_bf16.safetensors", "loras/MOSS-Image"),
    ("Wan 2.2 TI2V-5B", "model", "QuantStack/Wan2.2-TI2V-5B-GGUF", "Wan2.2-TI2V-5B-Q4_K_M.gguf", "diffusion_models/Wan2.2"),
    ("Wan 2.2 TI2V-5B", "lora", "AlekseyCalvin/HSToric_Color_Wan2.2_5B_LoRA_BySilverAgePoets", "HSTcolorWan225b_000000600.safetensors", "loras/Wan2.2-5B"),
    ("MageFlow", "model", "Comfy-Org/Mage-Flow", "diffusion_models/mage_flow_int8_convrot.safetensors", "diffusion_models/Mage-Flow"),
    ("MageFlow", "lora", "pwnyourace/mage-flow-LoRA", "mage-flow-turbo-4-steps.safetensors", "loras/Mage-Flow"),
    ("Anima", "model", "circlestone-labs/Anima", "split_files/diffusion_models/anima-base-v1.0.safetensors", "diffusion_models/Anima"),
    ("Anima", "lora", "AX1Y2JP/anima_extracted_lora", "anima_turboV10_extracted_lora_rank_016-fp16.safetensors", "loras/Anima"),
    ("Qwen-Image 2.1", "model", "unsloth/Qwen-Image-2.1-GGUF", "qwen-image-2.1-Q4_K_M.gguf", "diffusion_models/Qwen-Image-2.1"),
    ("Qwen-Image 2.1", "lora", "Comfy-Org/Qwen-Image-2.1", "loras/p_q_image_2.1_8_steps_v0.1_comfyui_bf16.safetensors", "loras/Qwen-Image-2.1"),
    ("ERNIE Image", "model", "unsloth/ERNIE-Image-Turbo-GGUF", "ernie-image-turbo-Q4_K_M.gguf", "diffusion_models/ERNIE-Image"),
    ("ERNIE Image", "lora", "neonforestmist/ernie-image-base-studio-ghibli-style-lora", "studio_ghibli_style_lora.safetensors", "loras/ERNIE-Image"),
    ("Chroma", "model", "silveroxides/Chroma1-HD-GGUF", "Chroma1-HD-Q4_K_M.gguf", "diffusion_models/Chroma"),
    ("Chroma", "lora", "Omnico/Chroma1_diff_loras", "Chroma1-HD_r64.safetensors", "loras/Chroma"),
    ("Ideogram 4.0", "model", "leejet/ideogram-4-GGUF", "ideogram4-Q4_0.gguf", "diffusion_models/Ideogram-4"),
    ("Ideogram 4.0", "lora", "ostris/ideogram_4_unconditional_lora", "ideogram_4_unconditional_lora_r16.safetensors", "loras/Ideogram-4"),
    ("Boogu", "model", "realrebelai/Boogu-Image-Turbo_GGUFs", "boogu-turbo-dit-Q4_0.gguf", "diffusion_models/Boogu"),
    ("Boogu", "lora", "Comfy-Org/Boogu-Image", "loras/boogu_image_turbo_lora_rank_128_bf16.safetensors", "loras/Boogu"),
    ("HiDream-O1", "model", "Solictous/HiDream-O1-Image-GGUF", "hidream_o1_image_q5_0_akv.gguf", "diffusion_models/HiDream-O1"),
    ("HiDream-O1", "lora", "Zabin/HiDream-O1-LoRAs", "ClearAnime_HiDreamO1_c1-st6000/ClearAnime_HiDreamO1_c1-st6000.safetensors", "loras/HiDream-O1"),
    ("Krea 2", "model", "realrebelai/KREA-2_GGUFs", "TURBO/Krea-2-Turbo-Q4_K_M.gguf", "diffusion_models/Krea-2"),
    ("Krea 2", "lora", "Comfy-Org/Krea-2", "loras/krea2_softwatercolor.safetensors", "loras/Krea-2"),
    ("HunyuanDiT", "model", "comfyanonymous/hunyuan_dit_comfyui", "hunyuan_dit_1.2.safetensors", "checkpoints/HunyuanDiT"),
    ("MiniMax H3", "model", "unsloth/MiniMax-H3-GGUF", "minimax_h3_fl2va_pruned-Q3_K.gguf", "diffusion_models/MiniMax-H3"),
    ("MiniMax H3", "lora", "fal/MiniMax-H3-Realism-People-LoRA", "h3-realism-people-t2v-i2v-r2v.safetensors", "loras/MiniMax-H3"),
    ("LTX-2.3", "model", "unsloth/LTX-2.3-GGUF", "ltx-2.3-22b-dev-Q3_K_S.gguf", "diffusion_models/LTX-2.3"),
    ("LTX-2.3", "lora", "fal/LTX-2.3-3DREAL-LoRA", "3DREAL-light.safetensors", "loras/LTX-2.3"),
    ("Wan 2.1 T2V 14B", "model", "city96/Wan2.1-T2V-14B-gguf", "wan2.1-t2v-14b-Q4_K_M.gguf", "diffusion_models/Wan2.1"),
    ("Wan 2.1 T2V 14B", "lora", "Muapi/anime-style-lora-m1-wan2.1-t2v-14b", "anime-style-lora-m1-wan2.1-t2v-14b.safetensors", "loras/Wan2.1-14B"),
]
trees, rows = {}, []
for family, kind, repo, path, folder in WANTED:
    if repo not in trees:
        url = f"https://huggingface.co/api/models/{repo}/tree/main?recursive=1&limit=1000"
        trees[repo] = {f["path"]: f for f in json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "curl/8"}), timeout=60))}
    entry = trees[repo][path]
    lfs = entry.get("lfs") or {}
    rows.append("\t".join([family, kind, repo, path, f"{folder}/{Path(path).name}", str(lfs.get("size", entry["size"])), lfs.get("oid", "")]))
Path(__file__).with_name("manifest.tsv").write_text("\n".join(rows) + "\n")
print(len(rows), "files,", round(sum(int(row.split("\t")[5]) for row in rows) / 2**30, 1), "GB")
