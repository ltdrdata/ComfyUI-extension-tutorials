# What the tutorial of LoRA Block Weight says, measured

For the rewrite of `ComfyUI-Inspire-Pack/tutorial/LoraBlockWeight.md` (tutorial pull request #93). ComfyUI 0.46.0, Inspire Pack at the head of ltdrdata/ComfyUI-Inspire-Pack#302, which holds #305 and #306.

- `measure.py <Inspire checkout> <out.json>`: runs every line the page quotes through `load_lbw` on a real model and a real LoRA file, on the CPU, and keeps the vector, the notes the node would send and the text of LoRA Block Info. `measured.json` is its result: the example LoRA of the page on epiCRealism, and a LoRA each of FLUX.1, Z-Image, SD3 medium, Wan 2.1 14B, Qwen-Image and SDXL.
- `check_page.py <page.md> measured.json`: reads the page and compares each row that gives a line with its vector. 22 rows, none differs.
- `subs_pictures.py <base-url> <out-dir>`: the 16 pictures of `images/lbw-sub-blocks.jpg`, one run each on an RTX 4080. `sub-block-pictures.json` has the vector, the `populated_vector` and the hash of the pixels of each, and the four pairs of an entry and a line of named weights that gave the same pixels.
- `make_workflows.py`, `marks_e2e.py <base-url> <workflow.json> <out-dir>`: the workflows of `workflow/lbw-percent.png` and `images/lbw-marks.jpg`, and the run in Chrome that took the pictures of the bubbles and of Details. `details-text.json` is the text of the three Details views.
- `any_model_sheet.py <catalog pictures> <out.jpg>`: lays `images/lbw-any-model.jpg` out from the pictures of `inspire-lbw-named/`. `any-model-pictures.json` names the pictures it used.
