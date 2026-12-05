# Evidence for LoRA Block Weight: several LoRAs in one `LBW_MODEL`

For the Inspire Pack change that lets one `LBW_MODEL` hold several LoRAs, each with its own block weights: `prev_lbw_model` on `Make LoRA Block Weight` and `Load LoRA Block Weight`, and the node `Stack LoRA Block Weight`.

What every comparison asks: does the one `LBW_MODEL` give what one `Apply LoRA Block Weight` for each LoRA gives?

| file | what it shows |
| --- | --- |
| [workflows/](workflows) | Six workflows as they ran in the page (ComfyUI frontend, Run button), each as a screenshot and as the `.json` the page saves. `scripts/ui_pr.py` made them. |
| [sheet-example.jpg](sheet-example.jpg) | The pictures of workflows 1, 2 and 3 side by side with those of workflow 6: no LoRA, each LoRA alone, and both LoRAs without block weights. The sha256 of the pixels is under each title. |
| [sheet-stack-example.jpg](sheet-stack-example.jpg) | The pictures of workflows 4 and 5: one `LBW_MODEL` in two stacks, against one Apply for each LoRA. |
| [ui-run.json](ui-run.json) | What that run read back: the sha256 of the pixels of every preview, and the file `Save LoRA Block Weight` wrote. |
| [sheet-make-families.jpg](sheet-make-families.jpg) | `prev_lbw_model` on 8 model families: Apply after Apply, Make into Make, that `LBW_MODEL` saved and loaded, and a saved file read by Load on a Make. |
| [stack-families/](stack-families) | `Stack LoRA Block Weight` on 28 model families, one sheet each: the first LoRA alone, Apply after Apply, the stack, the stack saved and loaded. |
| [measured.md](measured.md) | The tables: every patch entry on 29 real base models (CPU), and the pictures of every family (GPU). |
| [scripts/](scripts) | `ui_pr.py` is the journey of the workflows, `stack_pictures.py` drew the families, `example_sheet.py` and `family_sheet.py` laid the sheets out, `summarize.py` wrote `measured.md`. |

## The workflows

| workflow | what it is |
| --- | --- |
| [1-apply-after-apply](workflows/1-apply-after-apply.png) | Works without the change: two `Make LoRA Block Weight`, one `Apply LoRA Block Weight` for each. |
| [2-make-into-make](workflows/2-make-into-make.png) | The second Make takes the first as `prev_lbw_model`. One Apply, and one `Save LoRA Block Weight`. |
| [3-saved-file](workflows/3-saved-file.png) | The file of workflow 2 through `Load LoRA Block Weight` and one Apply. The LoRA files are not read. |
| [4-stack](workflows/4-stack.png) | `Stack LoRA Block Weight`: the `LBW_MODEL` of a coat LoRA goes on two others, at strength 1 and at 0.6. |
| [5-stack-reference](workflows/5-stack-reference.png) | The two pictures of workflow 4 with one Apply for each LoRA. |
| [6-for-comparison](workflows/6-for-comparison.png) | No LoRA, each LoRA of workflow 1 alone with its block weights, and both LoRAs through two `Load LoRA` nodes, without block weights. |

## Notes on the family pictures

- The sheets in `stack-families/` and the first picture table of `measured.md` were made before `prev_lbw_model` became the first input of the Stack node and before Make and Load got `prev_lbw_model`. Apply, and Save and Load of a stack, are the same code since.
- Three families (Qwen-Image, HiDream I1, Krea 2) do not give the same pixels for Apply after Apply itself from one run to the next on the GPU used (16 GB), so their pictures cannot tell. `measured.md` has the repeat runs. Their patches are in the CPU table.
- FLUX.2 dev is not drawn: Apply after Apply runs out of memory on that GPU. Its patches are in the CPU table.
- SD3 medium has no saved picture: `Save LoRA Block Weight` refuses that LoRA (a patch applied through a function), as it does for one LoRA.

ComfyUI 0.46.0. Patches on the CPU, pictures on an RTX 4080 (16 GB).
