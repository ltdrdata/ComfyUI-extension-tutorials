"""The two LoRAs of each family that the pictures and the patch measurement stack, and the base model of lbw-26/named/common.py a family stands for."""
# a second LoRA of the family; a family without one stacks its LoRA twice, with the two vectors
SECOND_LORA = {
    "sd15": "SD1.5/person/ChunLi_v1.safetensors", "sdxl": "SDXL/person/2b_nier_automata.safetensors", "flux1": "FLUX1/AntiBlur.safetensors",
    "zimage": "z_image_turbo_childrens_drawings.safetensors", "klein4b": "FLUX2-Klein-4B/pixelart_lora.safetensors",
    "klein9b": "FLUX2-Klein-9B/dever_arcane_f2k_9b (arcane_visual_style).safetensors", "flux2dev": "FLUX2-dev/flux_2_dev_lora_comfy.safetensors",
    "hidream": "HiDream-I1/pytorch_lora_weights.safetensors", "hidreamo1": "HiDream-O1/ClearAnime_HiDreamO1_c1-st6000.safetensors",
    "hunyuanvideo": "HunyuanVideo/hyv_pixelart_e12.safetensors", "ideogram4": "Ideogram-4-style/Hammershoi_ideogram4.safetensors",
    "krea2": "Krea-2/krea2_softwatercolor.safetensors", "ltx23": "LTX-2.3/3DREAL-light.safetensors", "moss": "MOSS-Image/moss_image_edit_lora_rank_64_bf16.safetensors",
    "chroma": "Chroma/Chroma1-HD_r64.safetensors", "boogu": "Boogu/boogu_image_turbo_lora_rank_128_bf16.safetensors", "ernie": "ERNIE-Image/studio_ghibli_style_lora.safetensors",
    "wan14b": "Wan2.1-14B/anime-style-lora-m1-wan2.1-t2v-14b.safetensors", "wan22": "Wan2.2-5B/HSTcolorWan225b_000000600.safetensors",
    "minimaxh3": "MiniMax-H3/h3-realism-people-t2v-i2v-r2v.safetensors",
}
# family of the pictures: base model of common.py
BASE_OF = {"sd15": "SD1.5", "sdxl": "SDXL", "ssd1b": "SSD-1B", "sd3": "SD3 medium", "sd35": "SD3.5 large (GGUF)", "auraflow": "AuraFlow", "flux1": "FLUX.1", "flux2dev": "FLUX.2 dev (GGUF)",
           "klein9b": "FLUX.2 Klein 9B (GGUF)", "klein4b": "FLUX.2 Klein 4B (GGUF)", "flux3klein": "FLUX.3 Klein", "chroma": "Chroma (GGUF)", "hidream": "HiDream", "qwen": "Qwen-Image",
           "qwen21": "Qwen-Image 2.1 (GGUF)", "zimage": "Z-Image", "anima": "Anima", "krea2": "Krea 2 (GGUF)", "moss": "MOSS Image (GGUF)", "ernie": "ERNIE Image (GGUF)", "boogu": "Boogu (GGUF)",
           "mageflow": "MageFlow", "ideogram4": "Ideogram 4.0 (GGUF)", "hidreamo1": "HiDream-O1 (GGUF)", "wan14b": "Wan 2.1 T2V 14B (GGUF)", "wan22": "Wan 2.2 TI2V-5B (GGUF)",
           "hunyuanvideo": "Hunyuan Video", "ltx23": "LTX-2.3 (GGUF)", "minimaxh3": "MiniMax H3 (GGUF)"}
