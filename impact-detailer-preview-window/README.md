# Evidence for the preview window of a Detailer

For the Impact Pack change that adds `Impact: Preview in a window` to the selection toolbox of the Detailer nodes: the sampling preview of such a node goes to a window of its own instead of on the node, so the node keeps its size while it runs.

| file | what it shows |
| --- | --- |
| [detailer-preview-window-canvas.mp4](detailer-preview-window-canvas.mp4) | The recording with canvas nodes, 117 s, with captions. Two Detailers in one workflow. |
| [detailer-preview-window-vue.mp4](detailer-preview-window-vue.mp4) | The same journey with Vue nodes. |
| [two-detailers-run.gif](two-detailers-run.gif) | 24 s of the canvas recording at 1.5 times the speed: a window is clicked and its node is selected, then Run, and each Detailer previews in its own window while one window is resized and moved. |
| [1-preview-on-the-node.jpg](1-preview-on-the-node.jpg) | Without the option: the preview is on the node, and the wildcard box has given up its room. |
| [2-selected-together.jpg](2-selected-together.jpg) | A window for each Detailer, with the title and the ID of its node. The second node is selected, and its window is outlined. |
| [3-two-windows.jpg](3-two-windows.jpg) | During a run: both windows hold a preview, the nodes keep their size. The first window was resized and moved. |
| [4-one-window-closed.jpg](4-one-window-closed.jpg) | The first window was closed: that Detailer previews on its node again, the second still in its window. |
| [5-two-windows-vue-nodes.jpg](5-two-windows-vue-nodes.jpg) | The run with Vue nodes. |
| [measured.md](measured.md) | What the tests gave before and after the change. |
| [scripts/record.py](scripts/record.py) | The journey of the recordings. It uses the graph of `tests/test_e2e_detailer_preview_window.py` of the Impact Pack. |

## The recordings

Each ran in Chrome on a ComfyUI server with the Run button, with real sampling (SD1.5, 512 x 512, preview method `latent2rgb`). The dot that follows the pointer and the caption at the bottom are added by `scripts/record.py` for the recording. They are not part of the feature.

1. Without the option, each Detailer shows its sampling preview on the node.
2. A Detailer is selected. The selection toolbox has the button `Impact: Preview in a window`.
3. The preview gets a window. The preview that the first run left on the node is gone.
4. The same for the second Detailer. Each window carries the title and the ID of its node.
5. A node is selected and its window is outlined. A window is clicked and its node is selected.
6. Run: each Detailer previews in its own window, and the nodes keep their size.
7. A window is resized by its corner and moved by its title bar. Its place and size are saved with the workflow.
8. A window is closed, and that Detailer previews on its node again.

ComfyUI 0.46.0, frontend 1.59.15, an RTX 4080 (16 GB).
