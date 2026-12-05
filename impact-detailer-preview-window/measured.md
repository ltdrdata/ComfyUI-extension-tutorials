# What the tests gave

The change is commit `626a7d75` of the Impact Pack branch `feat/detailer-preview-window`, on `Main` `e41e6cd7`. ComfyUI 0.46.0, frontend 1.59.15, Chrome through Playwright, an RTX 4080 (16 GB).

## Before and after the change

| tests | `Main` | with the change |
| --- | --- | --- |
| `tests/test_detailer_preview_window.py` (8, Python) | 3 failed, 5 errors | 8 passed |
| `tests/test_e2e_detailer_preview_window.py` (28, Chrome with the Run button and real sampling) | 28 failed: the button is not in the selection toolbox | 28 passed |
| all Python tests of the pack that need no server | 2060 passed, 23 failed, 44 errors | 2068 passed, 23 failed, 44 errors |
| JavaScript tests (`node --test`) | | 171 passed |
| `tests/test_e2e_widget_catalog.py` (Chrome) | | 14 passed |

- The 23 failures and the 44 errors are the same tests by name on both sides. They need files that the machine of the run does not have (the tutorial workflows and SAM models).
- The widget catalog gave 14 passed on the commit. On an earlier tree of the change, the first run of the widget catalog gave 13 passed and one test stopped by `TargetClosedError` (the page of Chrome closed) while the recording ran in another Chrome on the same machine. Run alone, it gave 14 passed.

## What the Chrome tests check

Each test runs with canvas nodes and with Vue nodes. The checkpoint is an SD1.5 model, the picture 512 x 512, and the preview method `latent2rgb`.

| test | what it does and checks |
| --- | --- |
| one Detailer | Runs once without the option: the node shows a preview. Presses `Impact: Preview in a window` and runs again: the node shows no preview, its height and the height of its wildcard box are the same before, during and after the run, and the window gets one preview for each step. Resizes the window by its corner and moves it by its title bar, exports the workflow and loads it again: the window has the same place and size. The KSampler of the workflow keeps its preview on its node and has no such button. Presses the button again: the window is gone and the node previews again. |
| two Detailers | 12 steps in one and 18 in the other. Each window gets the previews of its own Detailer only: 12 and 18. Selecting a node outlines its window and no other, clicking a window selects its node and no other. Closing one window leaves the other, and the Detailer of the closed one previews on its node again. |
| a Detailer in a subgraph | The Detailer with the option is converted to a subgraph. Its window gets the previews of the run. |
| every Detailer (11 nodes) | Runs once without the option: the node shows a preview. Presses the button: the window has the title and the ID of the node. Runs again: the window gets previews, a multiple of the steps, and shows a picture, and the node shows no preview and keeps its height through the run. |

## Every Detailer node

One Detailer of 12 steps on a 512 x 512 picture, with canvas nodes and with Vue nodes. `FaceDetailer` and `FaceDetailerPipe` find the face with `bbox/face_yolov8m.pt` of the Impact Subpack. The two nodes for video get the one picture as their frames.

| node | previews in the window, canvas / Vue | picture in the window |
| --- | --- | --- |
| `DetailerForEach` | 12 / 12 | 512 x 512 |
| `DetailerForEachDebug` | 12 / 12 | 512 x 512 |
| `DetailerForEachAutoRetry` | 12 / 12 | 512 x 512 |
| `DetailerForEachPipe` | 12 / 12 | 512 x 512 |
| `DetailerForEachDebugPipe` | 12 / 12 | 512 x 512 |
| `FaceDetailer` | 12 / 12 | the crop of the face, 384 x 512 and 512 x 512 |
| `FaceDetailerPipe` | 12 / 12 | the crop of the face, 416 x 512 and 480 x 512 |
| `MaskDetailerPipe` | 12 / 12 | 512 x 512 |
| `SEGSDetailer` | 12 / 12 | 512 x 512 |
| `SEGSDetailerForAnimateDiff` | 12 / 12 | 512 x 512 |
| `DetailerForEachPipeForAnimateDiff` | 12 / 12 | 512 x 512 |

In all 22 runs the node showed no preview and kept its height.

The first form of this test counted the `load` events of the picture in the window and failed in 4 of the 22 runs with 10 or 11 for 12 steps. Counted both ways in one run, the window was given 12 previews in all 22, and the browser gave 11 `load` events in one of them: it drops the event of a picture that is replaced before it has loaded. The tests count what the window is given.

## The size of the node without the option

Measured with one Detailer node made 900 px tall, on an earlier build of this change with the option off, which is what `Main` does. Heights are in the units of the graph.

| | before the run | while it samples |
| --- | --- | --- |
| canvas nodes: height of the wildcard box | 262 px | 36 px |
| Vue nodes: height of the wildcard box | 154 px | 64 px |
| Vue nodes: height of the node | 930 px | 1088 px |

With the option on, that build kept 262 px, 154 px and 930 px through the run. The Chrome tests of the change check the same on the commit: the heights before, during and after the run are equal.
