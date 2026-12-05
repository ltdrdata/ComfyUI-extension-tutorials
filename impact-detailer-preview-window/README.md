# Evidence for the preview window of a Detailer

For the Impact Pack change that adds `Impact: Preview in a window` to the selection toolbox of the Detailer nodes: the sampling preview of such a node goes to a window of its own instead of on the node, so the node keeps its size while it runs.

| file | what it shows |
| --- | --- |
| [detailer-preview-window-canvas.mp4](detailer-preview-window-canvas.mp4) | The whole use in one recording with captions, 168 s, with canvas nodes. Two Detailers in one workflow. |
| [detailer-preview-window-vue.mp4](detailer-preview-window-vue.mp4) | The same journey with Vue nodes, 169 s. |
| [walkthrough/](walkthrough) | The canvas recording cut into its seven chapters, one GIF each, at the speed of the recording. |
| [steps/canvas/](steps/canvas), [steps/vue/](steps/vue) | One sharp screenshot for each step of the use, with canvas nodes and with Vue nodes. |
| [red.txt](red.txt), [green.txt](green.txt) | What the tests gave on `Main` and on the change. |
| [measured.md](measured.md) | The same as tables, the run of each of the 11 Detailer nodes, and the size of a node with and without the option. |
| [scripts/](scripts) | `record.py` made the recordings, `walkthrough.py` the step screenshots. Both use the graph of `tests/test_e2e_detailer_preview_window.py` of the Impact Pack. |

## The recordings

Each ran in Chrome on a ComfyUI server with the Run button, with real sampling (SD1.5, 512 x 512, preview method `latent2rgb`). The dot that follows the pointer and the caption at the bottom are added by the scripts. They are not part of the feature. `record.py` stops when a scene does not give what its caption says: no window after another workflow is opened, the same windows at the same place after coming back, no window after the button is pressed again, one window after the Detailer goes into a subgraph.

| chapter | what happens |
| --- | --- |
| [1-without-the-option](walkthrough/1-without-the-option.gif) | Run without the option: each Detailer shows its sampling preview on the node, and the wildcard box gives up its room. |
| [2-turn-it-on](walkthrough/2-turn-it-on.gif) | A Detailer is selected and the button `Impact: Preview in a window` of the selection toolbox is pressed. A window opens beside the node, and the preview that the run left on the node is gone. The same for the second Detailer. |
| [3-which-window-is-whose](walkthrough/3-which-window-is-whose.gif) | Each window carries the title and the ID of its node. A node is selected and its window is outlined. A window is clicked and its node is selected. |
| [4-run-resize-move](walkthrough/4-run-resize-move.gif) | Run: the first Detailer previews in its window and the node keeps its size. The window is resized by its corner and moved by its title bar while the previews come. Then the second Detailer previews in its own window. |
| [5-the-windows-stay-with-their-workflow](walkthrough/5-the-windows-stay-with-their-workflow.gif) | Another workflow tab is opened and the windows are gone. Back in the workflow, they are where they were left, with their size. |
| [6-turn-it-off](walkthrough/6-turn-it-off.gif) | A window is closed with its `✕`, and in the next run that Detailer previews on its node while the other still previews in its window. Then the button is pressed again on the other Detailer, and its window closes. |
| [7-in-a-subgraph](walkthrough/7-in-a-subgraph.gif) | The option is turned on, and the Detailer is converted to a subgraph. Its window stays, and in the next run the Detailer inside the subgraph previews in it. |

ComfyUI 0.46.0, frontend 1.59.15, an RTX 4080 (16 GB).
