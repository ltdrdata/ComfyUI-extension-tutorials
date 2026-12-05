# Evidence for Inspire Pack #307, #308 and Impact Pack #1366

Measured on 2026-12-05 with ComfyUI 0.46.0 (a20552b), frontend 1.59.15, Chrome 158, on isolated test servers.
"main" is the released commit of each pack (Inspire a575e90, Impact e41e6cd7), "branch" is the head of the pull request.

- `inspire-307/`: Load Image (Inspire) and the colors of transparent pixels (bdf1be9).
- `inspire-308/`: Foreach List over one item, List Counter and Random Generator for List across prompts (77f53a5).
- `impact-1366/`: the schedule hooks on the tiled upscaler providers (5d0219f4).

Each folder holds the screenshots of the page on main and on the branch, the text the script printed next to each
screenshot, the scripts, and the output of the new tests on main (red) and on the branch (green).
The scripts drive the page with the driver `tests/e2e_ui.py` of the Impact Pack.
